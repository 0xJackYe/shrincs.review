#!/usr/bin/env bash
# bake.sh - bake the runner AMI (03 §2.3 B "Image & SquashFS toolchains", "Image supply chain"; CONTRACT.md §5).
#
# Run by the operator from the deploy box with AWS credentials (bash, aws CLI v2, jq, tar, gzip, sha256sum, git).
# It launches ONE temporary VM in the bake subnet of the main VPC (never the runner VPC, never the admin box), with
# no instance profile, no key pair and no inbound rule, feeds it a bundle built from this checkout, waits for the
# VM to power itself off, reads the result from the serial console and only then creates the AMI.
# Whatever happens (success, failure, Ctrl-C, TERM) the bake VM is terminated, the temporary security group and the
# bundle object are deleted, and an AMI that did not pass every check is deregistered.
#
# Usage:
#   infra/images/runner/bake.sh [--subnet subnet-...] [--base-ami ami-...] [--bucket NAME] [--account ID]
#                               [--instance-type t3.medium] [--timeout-minutes 60] [--allow-dirty] [--dry-run]
# --dry-run builds the bundle locally and prints every aws call instead of running it (nothing is created).
set -euo pipefail

REGION=us-east-1
CANONICAL_OWNER=099720109477
PROJECT_TAG=shrincs-review
MAX_ROOTFS_BYTES=3221225472 # 3 GiB (03 §2.3 B)
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../../.." && pwd)"
PINS="$HERE/pins.json"
TOFU_BIN="${SHRINCS_BAKE_TOFU:-tofu}"
POLL="${BAKE_POLL_SECONDS:-15}"
CONSOLE_ATTEMPTS="${BAKE_CONSOLE_ATTEMPTS:-20}"

SUBNET=""
BASE_AMI_ARG=""
BUCKET=""
EXPECT_ACCOUNT=""
INSTANCE_TYPE=t3.medium
TIMEOUT_MIN=60
ALLOW_DIRTY=0
DRY_RUN=0

# Bundle inputs: path in the repo -> path in the bundle. The agent files are owned by the host-agent work.
BUNDLE_FILES=(
  "infra/images/runner/provision.sh:provision.sh"
  "infra/images/runner/pins.json:pins.json"
  "infra/images/runner/agent/shrincs-agent.py:agent/shrincs-agent.py"
  "infra/images/runner/agent/run-harness.sh:agent/run-harness.sh"
  "crosstest/harness/run_tvs.py:harness/run_tvs.py"
  "scripts/runner/check-lean-axioms.py:harness/check-lean-axioms.py"
  "infra/images/runner/agent/shrincs-agent.service:agent/shrincs-agent.service"
  "infra/images/runner/agent/nftables.conf:agent/nftables.conf"
  "infra/tests/isolation/check-isolation.sh:tests/check-isolation.sh"
)

log() { printf 'bake: %s\n' "$*" >&2; }
die() { printf 'bake: ERROR: %s\n' "$*" >&2; exit 1; }

usage() { sed -n '2,16p' "$0" | sed 's/^# \{0,1\}//'; }

while [ $# -gt 0 ]; do
  case "$1" in
    --subnet) SUBNET="${2:?}"; shift 2 ;;
    --base-ami) BASE_AMI_ARG="${2:?}"; shift 2 ;;
    --bucket) BUCKET="${2:?}"; shift 2 ;;
    --account) EXPECT_ACCOUNT="${2:?}"; shift 2 ;;
    --instance-type) INSTANCE_TYPE="${2:?}"; shift 2 ;;
    --timeout-minutes) TIMEOUT_MIN="${2:?}"; shift 2 ;;
    --allow-dirty) ALLOW_DIRTY=1; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; die "unknown argument: $1" ;;
  esac
done

# ---------------------------------------------------------------- aws wrapper and cleanup

# Every AWS call goes through awsc. In --dry-run it prints the call and answers "{}".
awsc() {
  if [ "$DRY_RUN" = 1 ]; then
    { printf 'DRY-RUN: aws --region %s --output json' "$REGION"; printf ' %q' "$@"; printf '\n'; } >&2
    echo '{}'
    return 0
  fi
  aws --region "$REGION" --output json "$@"
}

# In dry-run, a value the API would have returned is replaced by a placeholder.
dry() { if [ "$DRY_RUN" = 1 ] && { [ -z "$1" ] || [ "$1" = null ]; }; then echo "$2"; else echo "$1"; fi; }

WORK="$(mktemp -d "${TMPDIR:-/tmp}/shrincs-bake.XXXXXX")"
INSTANCE_ID=""
SG_ID=""
BUNDLE_URI=""
BUCKET_KEY="" # bucket/key pair of the bundle, set before the upload
BUNDLE_VERSION=""
IMAGE_ID=""
BAKE_ID=""
DISCOVER=0 # set once a resource tagged shrincs:bake-id=$BAKE_ID may exist
SUCCESS=0
CLEANED=0

# Every resource is tagged shrincs:bake-id=$BAKE_ID at creation, so the trap finds what an interrupted call created
# even when its id never came back. Prints unique ids (the known one first).
uniq_ids() { printf '%s\n' "$@" | awk 'NF && !seen[$0]++'; }
by_tag() { printf 'Name=tag:shrincs:bake-id,Values=%s' "$BAKE_ID"; }

cleanup() {
  local rc=$?
  [ "$CLEANED" = 1 ] && return 0
  CLEANED=1
  trap '' INT TERM # cleanup itself must not be interrupted
  set +e
  local images=() instances=() sgs=() img s
  # AMIs: the known one plus any tagged with this bake id; all of them unless the bake succeeded (then only the
  # recorded IMAGE_ID survives).
  read -r -a images <<<"$(uniq_ids "$IMAGE_ID" $([ "$DISCOVER" = 1 ] && awsc ec2 describe-images --owners self --filters "$(by_tag)" | jq -r '.Images[]?.ImageId // empty' 2>/dev/null) | tr '\n' ' ')"
  for img in "${images[@]}"; do
    [ "$SUCCESS" = 1 ] && [ "$img" = "$IMAGE_ID" ] && continue
    log "cleanup: deregistering unfinished AMI $img"
    local snaps
    snaps="$(awsc ec2 describe-images --image-ids "$img" | jq -r '.Images[0].BlockDeviceMappings[]?.Ebs.SnapshotId // empty' 2>/dev/null)"
    awsc ec2 deregister-image --image-id "$img" >/dev/null || log "cleanup: WARNING deregister-image $img failed; remove it by hand"
    for s in $snaps; do
      awsc ec2 delete-snapshot --snapshot-id "$s" >/dev/null || log "cleanup: WARNING delete-snapshot $s failed; remove it by hand"
    done
  done
  # Instances in any state but terminated.
  read -r -a instances <<<"$(uniq_ids "$INSTANCE_ID" $([ "$DISCOVER" = 1 ] && awsc ec2 describe-instances --filters "$(by_tag)" \
    Name=instance-state-name,Values=pending,running,stopping,stopped,shutting-down \
    | jq -r '.Reservations[]?.Instances[]?.InstanceId // empty' 2>/dev/null) | tr '\n' ' ')"
  if [ "${#instances[@]}" -gt 0 ]; then
    log "cleanup: terminating bake VM ${instances[*]}"
    awsc ec2 terminate-instances --instance-ids "${instances[@]}" >/dev/null || log "cleanup: WARNING terminate-instances ${instances[*]} failed; TERMINATE BY HAND"
    awsc ec2 wait instance-terminated --instance-ids "${instances[@]}" || log "cleanup: WARNING ${instances[*]} not yet terminated"
  fi
  # Security groups, once the instances are gone.
  read -r -a sgs <<<"$(uniq_ids "$SG_ID" $([ "$DISCOVER" = 1 ] && awsc ec2 describe-security-groups --filters "$(by_tag)" | jq -r '.SecurityGroups[]?.GroupId // empty' 2>/dev/null) | tr '\n' ' ')"
  for s in "${sgs[@]}"; do
    local i ok=0
    for i in 1 2 3 4 5 6 7 8 9 10; do
      if awsc ec2 delete-security-group --group-id "$s" >/dev/null; then ok=1; break; fi
      log "cleanup: security group $s still in use (try $i/10)"
      sleep "$POLL"
    done
    [ "$ok" = 1 ] && log "cleanup: deleted security group $s" || log "cleanup: WARNING security group $s left behind; delete it by hand"
  done
  # Bundle: the bucket is versioned, so delete the object version itself (a plain delete only adds a delete marker).
  # If the upload was interrupted before its VersionId came back, delete every version under this bake's key.
  if [ -n "$BUCKET_KEY" ]; then
    local b="${BUCKET_KEY%%/*}" k="${BUCKET_KEY#*/}" versions v
    if [ -n "$BUNDLE_VERSION" ]; then versions="$BUNDLE_VERSION"
    else
      versions="$(awsc s3api list-object-versions --bucket "$b" --prefix "$k" \
        | jq -r --arg k "$k" '[(.Versions // [])[], (.DeleteMarkers // [])[]] | .[] | select(.Key == $k) | .VersionId' 2>/dev/null)"
    fi
    for v in $versions; do
      awsc s3api delete-object --bucket "$b" --key "$k" --version-id "$v" >/dev/null \
        && log "cleanup: deleted $BUNDLE_URI (version $v)" || log "cleanup: WARNING $BUNDLE_URI version $v left behind"
    done
  fi
  rm -rf "$WORK"
  if [ "$SUCCESS" = 1 ]; then log "cleanup: done"; else log "cleanup: done; NO AMI was produced (exit $rc)"; fi
  return 0
}
trap cleanup EXIT
trap 'log "interrupted (INT)"; exit 130' INT
trap 'log "interrupted (TERM)"; exit 143' TERM

# sleep that a signal interrupts at once (bash defers traps until a foreground child exits).
nap() { sleep "$1" & wait $! || true; }

# ---------------------------------------------------------------- preflight

for t in jq tar gzip sha256sum base64 git; do command -v "$t" >/dev/null || die "missing tool: $t"; done
if [ "$DRY_RUN" != 1 ]; then
  command -v aws >/dev/null || die "missing tool: aws (CLI v2)"
  case "$(aws --version 2>&1)" in aws-cli/2.*) ;; *) die "aws CLI v2 required (got: $(aws --version 2>&1))" ;; esac
fi
for v in AWS_REGION AWS_DEFAULT_REGION; do
  val="${!v:-}"
  [ -z "$val" ] || [ "$val" = "$REGION" ] || die "$v=$val: the bake runs in $REGION only"
done
[[ "$TIMEOUT_MIN" =~ ^[0-9]+$ ]] || die "--timeout-minutes must be a number"
jq -e '.schema == "shrincs-runner-pins-1"' "$PINS" >/dev/null || die "$PINS: not a shrincs-runner-pins-1 file"
[ "$(jq -r .base_ami.owner "$PINS")" = "$CANONICAL_OWNER" ] || die "pins.json base_ami.owner must be $CANONICAL_OWNER"
NAME_PATTERN="$(jq -r .base_ami.name_pattern "$PINS")"
ARCH="$(jq -r .base_ami.architecture "$PINS")"
PIN_AMI="$(jq -r '.base_ami.ami_id // ""' "$PINS")"

log "region $REGION$([ "$DRY_RUN" = 1 ] && echo ' (DRY RUN: no AWS call is made)')"
IDENT="$(awsc sts get-caller-identity)"
ACCOUNT="$(dry "$(jq -r '.Account // empty' <<<"$IDENT")" 000000000000)"
CALLER_ARN="$(dry "$(jq -r '.Arn // empty' <<<"$IDENT")" arn:aws:iam::000000000000:user/dry-run)"
log "caller $CALLER_ARN (account $ACCOUNT)"
[ -z "$EXPECT_ACCOUNT" ] || [ "$EXPECT_ACCOUNT" = "$ACCOUNT" ] || die "caller account $ACCOUNT is not --account $EXPECT_ACCOUNT"

# Source revision. The manifest names the commit, so the bundled files must be committed.
SOURCE_SHA="$(git -C "$REPO" rev-parse HEAD 2>/dev/null || true)"
[ -n "$SOURCE_SHA" ] || die "$REPO is not a git checkout"
SHORT_SHA="${SOURCE_SHA:0:7}"
DIRTY_PATHS=()
for f in "${BUNDLE_FILES[@]}"; do DIRTY_PATHS+=("${f%%:*}"); done
DIRTY="$(git -C "$REPO" status --porcelain -- "${DIRTY_PATHS[@]}")"
SOURCE_DIRTY=false
if [ -n "$DIRTY" ]; then
  SOURCE_DIRTY=true
  if [ "$ALLOW_DIRTY" = 1 ] || [ "$DRY_RUN" = 1 ]; then log "WARNING: bundled files differ from $SHORT_SHA:"; printf '%s\n' "$DIRTY" >&2
  else printf '%s\n' "$DIRTY" >&2; die "bundled files are not committed (commit them, or --allow-dirty for a throw-away bake)"; fi
fi

tofu_out() {
  [ "$DRY_RUN" = 1 ] && return 1
  command -v "$TOFU_BIN" >/dev/null 2>&1 || return 1
  "$TOFU_BIN" -chdir="$REPO/infra/envs/prod" output -raw "$1" 2>/dev/null
}

# Subnet: --subnet, else `tofu output bake_subnet_id`, else the single subnet tagged shrincs:role=bake.
if [ -z "$SUBNET" ]; then
  SUBNET="$(tofu_out bake_subnet_id || true)"
  [[ "$SUBNET" =~ ^subnet-[0-9a-f]+$ ]] || SUBNET=""
  [ -n "$SUBNET" ] && log "subnet $SUBNET (tofu output bake_subnet_id)"
fi
if [ -z "$SUBNET" ]; then
  FOUND="$(awsc ec2 describe-subnets --filters Name=tag:shrincs:role,Values=bake | jq -r '[.Subnets[]?.SubnetId] | join(" ")')"
  read -r -a FOUND_ARR <<<"$FOUND"
  if [ "$DRY_RUN" = 1 ] && [ "${#FOUND_ARR[@]}" = 0 ]; then FOUND_ARR=(subnet-DRYRUN); fi
  [ "${#FOUND_ARR[@]}" = 1 ] || die "expected exactly one subnet tagged shrincs:role=bake, found ${#FOUND_ARR[@]} (${FOUND:-none}); pass --subnet"
  SUBNET="${FOUND_ARR[0]}"
  log "subnet $SUBNET (tag shrincs:role=bake)"
fi
[[ "$SUBNET" =~ ^subnet-[0-9a-zA-Z]+$ ]] || die "bad subnet id: $SUBNET"
SUBNET_JSON="$(awsc ec2 describe-subnets --subnet-ids "$SUBNET")"
SUBNET_ROLE="$(dry "$(jq -r '.Subnets[0].Tags[]? | select(.Key=="shrincs:role") | .Value' <<<"$SUBNET_JSON")" bake)"
VPC_ID="$(dry "$(jq -r '.Subnets[0].VpcId // empty' <<<"$SUBNET_JSON")" vpc-DRYRUN)"
[ "$SUBNET_ROLE" = bake ] || die "subnet $SUBNET has shrincs:role=${SUBNET_ROLE:-<none>}; the bake only runs in the bake subnet (03 §3.1)"
VPC_JSON="$(awsc ec2 describe-vpcs --vpc-ids "$VPC_ID")"
VPC_ROLE="$(jq -r '.Vpcs[0].Tags[]? | select(.Key=="shrincs:role") | .Value' <<<"$VPC_JSON")"
VPC_NAME="$(jq -r '.Vpcs[0].Tags[]? | select(.Key=="Name") | .Value' <<<"$VPC_JSON")"
VPC_CIDR="$(dry "$(jq -r '.Vpcs[0].CidrBlock // empty' <<<"$VPC_JSON")" 10.42.0.0/16)"
if [ "$VPC_ROLE" = runner-network ] || [ "$VPC_NAME" = shrincs-runners ] || [ "$VPC_CIDR" = 10.43.0.0/16 ]; then
  die "subnet $SUBNET is in the runner VPC ($VPC_ID); the bake never runs there (03 §2.3 B, C4)"
fi
[ "$DRY_RUN" = 1 ] || [ "$VPC_ROLE" = network ] || die "VPC $VPC_ID is not the main VPC (shrincs:role=${VPC_ROLE:-<none>})"
# Amazon DNS server = VPC base + 2 (e.g. 10.42.0.2).
IFS=./ read -r o1 o2 o3 o4 _ <<<"$VPC_CIDR"
RESOLVER="$o1.$o2.$o3.$((o4 + 2))"
log "VPC $VPC_ID ($VPC_CIDR), resolver $RESOLVER"

# Base AMI: owner and name pattern always enforced; pins.json ami_id enforced when set (TOFU otherwise).
if [ -n "$BASE_AMI_ARG" ] && [ -n "$PIN_AMI" ] && [ "$BASE_AMI_ARG" != "$PIN_AMI" ]; then
  die "--base-ami $BASE_AMI_ARG differs from the pinned $PIN_AMI (pins.json base_ami.ami_id); change the pin in an infra PR first"
fi
if [ -n "$BASE_AMI_ARG" ] || [ -n "$PIN_AMI" ]; then
  WANT="${BASE_AMI_ARG:-$PIN_AMI}"
  IMG="$(awsc ec2 describe-images --image-ids "$WANT" | jq -c '.Images[0] // {}')"
else
  IMG="$(awsc ec2 describe-images --owners "$CANONICAL_OWNER" \
    --filters "Name=name,Values=$NAME_PATTERN" "Name=architecture,Values=$ARCH" Name=state,Values=available \
    | jq -c '(.Images // []) | sort_by(.CreationDate) | last // {}')"
fi
BASE_AMI="$(dry "$(jq -r '.ImageId // empty' <<<"$IMG")" ami-DRYRUN)"
BASE_NAME="$(dry "$(jq -r '.Name // empty' <<<"$IMG")" "${NAME_PATTERN%\*}DRYRUN")"
BASE_OWNER="$(dry "$(jq -r '.OwnerId // empty' <<<"$IMG")" "$CANONICAL_OWNER")"
BASE_ARCH="$(dry "$(jq -r '.Architecture // empty' <<<"$IMG")" "$ARCH")"
BASE_STATE="$(dry "$(jq -r '.State // empty' <<<"$IMG")" available)"
ROOT_DEV="$(dry "$(jq -r '.RootDeviceName // empty' <<<"$IMG")" /dev/sda1)"
BASE_VOL="$(jq -r --arg d "$ROOT_DEV" '[.BlockDeviceMappings[]? | select(.DeviceName==$d) | .Ebs.VolumeSize] | first // 8' <<<"$IMG")"
[ -n "$BASE_AMI" ] || die "no Canonical image matches $NAME_PATTERN ($ARCH)"
[ "$BASE_OWNER" = "$CANONICAL_OWNER" ] || die "base AMI $BASE_AMI is owned by ${BASE_OWNER:-unknown}, not Canonical ($CANONICAL_OWNER)"
# shellcheck disable=SC2053 # glob match on purpose
[[ "$BASE_NAME" == $NAME_PATTERN ]] || die "base AMI $BASE_AMI name '$BASE_NAME' does not match $NAME_PATTERN"
[ "$BASE_ARCH" = "$ARCH" ] || die "base AMI $BASE_AMI architecture $BASE_ARCH is not $ARCH"
[ "$BASE_STATE" = available ] || die "base AMI $BASE_AMI is $BASE_STATE"
if [ -n "$PIN_AMI" ]; then BASE_PIN_STATUS=verified; else BASE_PIN_STATUS=tofu-recorded; fi
[ "$BASE_VOL" -ge 8 ] 2>/dev/null || BASE_VOL=8
log "base AMI $BASE_AMI ($BASE_NAME, owner $BASE_OWNER, $BASE_PIN_STATUS)"

# Bucket for the bundle (private; bake/ is not readable by CloudFront or runners).
if [ -z "$BUCKET" ]; then BUCKET="$(tofu_out artifacts_bucket || true)"; fi
[ -n "$BUCKET" ] || BUCKET="$PROJECT_TAG-artifacts-$ACCOUNT"
awsc s3api head-bucket --bucket "$BUCKET" >/dev/null || die "bucket $BUCKET not reachable"

# ---------------------------------------------------------------- bundle

BAKE_ID="$(date -u +%Y%m%dt%H%M%Sz)-$SHORT_SHA"
AMI_NAME="shrincs-runner-$BAKE_ID"
STAGE="$WORK/bundle"
mkdir -p "$STAGE"
for f in "${BUNDLE_FILES[@]}"; do
  src="$REPO/${f%%:*}" dst="$STAGE/${f#*:}"
  [ -f "$src" ] || die "bundle input missing: ${f%%:*}"
  mkdir -p "$(dirname "$dst")"
  cp "$src" "$dst"
done
(cd "$STAGE" && find . -type f ! -name FILES.sha256 | LC_ALL=C sort | sed 's|^\./||' | xargs sha256sum >FILES.sha256)
# No operator identity in anything uploaded or sent to the VM (the caller ARN carries the SSO session name).
jq -n --arg id "$BAKE_ID" --arg sha "$SOURCE_SHA" --argjson dirty "$SOURCE_DIRTY" --arg ami "$BASE_AMI" \
  --arg name "$BASE_NAME" --arg pin "$BASE_PIN_STATUS" \
  '{bake_id:$id, source_sha:$sha, source_dirty:$dirty, base_ami:{id:$ami, name:$name, pin_status:$pin}}' \
  >"$STAGE/bake-info.json"
tar --sort=name --owner=0 --group=0 --numeric-owner --mtime=@0 -C "$STAGE" -cf - . | gzip -n -9 >"$WORK/bundle.tar.gz"
BUNDLE_SHA="$(sha256sum "$WORK/bundle.tar.gz" | cut -d' ' -f1)"
log "bake id $BAKE_ID; bundle sha256 $BUNDLE_SHA ($(wc -c <"$WORK/bundle.tar.gz") bytes)"

BUNDLE_KEY="bake/$BAKE_ID/bundle.tar.gz"
BUNDLE_URI="s3://$BUCKET/$BUNDLE_KEY"
BUCKET_KEY="$BUCKET/$BUNDLE_KEY" # set before the upload: the trap removes an upload whose response never came back
PUT_JSON="$(awsc s3api put-object --bucket "$BUCKET" --key "$BUNDLE_KEY" --body "$WORK/bundle.tar.gz")"
BUNDLE_VERSION="$(jq -r '.VersionId // empty' <<<"$PUT_JSON")"
if [ -z "$BUNDLE_VERSION" ] && [ "$DRY_RUN" != 1 ]; then
  BUNDLE_VERSION="$(awsc s3api head-object --bucket "$BUCKET" --key "$BUNDLE_KEY" | jq -r '.VersionId // empty')"
fi
[ "$DRY_RUN" = 1 ] || [ -n "$BUNDLE_VERSION" ] || die "bucket $BUCKET returned no VersionId for the bundle (bucket versioning expected)"
URL="$(awsc s3 presign "$BUNDLE_URI" --expires-in 3600)"
[ "$DRY_RUN" = 1 ] && URL="https://$BUCKET.s3.$REGION.amazonaws.com/$BUNDLE_KEY?X-Amz-DRYRUN"
[[ "$URL" =~ ^https://[^\'[:space:]]+$ ]] || die "unexpected presigned URL"

# User data: download by presigned URL, check the sha256, unpack, run provision.sh. Markers go to the serial
# console; the full log stays in /run/shrincs-bake.log (tmpfs, not in the image).
cat >"$WORK/user-data.sh" <<EOF
#!/bin/bash
# shrincs runner bake $BAKE_ID (infra/images/runner/bake.sh). No credentials on this VM.
set -u
con() { echo "\$*" >/dev/console 2>/dev/null; echo "\$*"; }
fail() { con "SHRINCS-BAKE-FAILED \$1"; sync; poweroff; exit 1; }
con "SHRINCS-BAKE-STEP bootstrap"
mkdir -p /root/bake && chmod 700 /root/bake || fail bootstrap-mkdir
curl -fsS --proto =https --retry 5 --retry-connrefused --max-time 300 -o /root/bake.tar.gz '$URL' || fail bootstrap-download
echo '$BUNDLE_SHA  /root/bake.tar.gz' | sha256sum -c --quiet - || fail bootstrap-sha256
tar -xzf /root/bake.tar.gz -C /root/bake --no-same-owner --no-same-permissions || fail bootstrap-unpack
rm -f /root/bake.tar.gz
(cd /root/bake && sha256sum -c --quiet FILES.sha256) || fail bootstrap-files
bash /root/bake/provision.sh --bundle-sha256 '$BUNDLE_SHA' >>/run/shrincs-bake.log 2>&1
rc=\$?
[ "\$rc" = 0 ] || fail "provision-exit-\$rc"
EOF

# ---------------------------------------------------------------- temporary security group: no inbound

TAGS_JSON() { jq -nc --arg t "$1" --arg n "$2" --arg id "$BAKE_ID" \
  '{ResourceType:$t, Tags:[{Key:"Name",Value:$n},{Key:"shrincs:role",Value:"bake"},{Key:"project",Value:"shrincs-review"},{Key:"shrincs:bake-id",Value:$id}]}'; }

DISCOVER=1
SG_JSON="$(awsc ec2 create-security-group --group-name "shrincs-bake-$BAKE_ID" --vpc-id "$VPC_ID" \
  --description "shrincs runner bake $BAKE_ID: no inbound, egress 80/443 and DNS only" \
  --tag-specifications "$(TAGS_JSON security-group "shrincs-bake-$BAKE_ID")")"
SG_ID="$(dry "$(jq -r '.GroupId // empty' <<<"$SG_JSON")" sg-DRYRUN)"
[ -n "$SG_ID" ] || die "create-security-group returned no GroupId"
log "security group $SG_ID"
awsc ec2 revoke-security-group-egress --group-id "$SG_ID" \
  --ip-permissions '[{"IpProtocol":"-1","IpRanges":[{"CidrIp":"0.0.0.0/0"}]}]' >/dev/null
EGRESS="$(jq -nc --arg r "$RESOLVER/32" '[
  {IpProtocol:"tcp",FromPort:443,ToPort:443,IpRanges:[{CidrIp:"0.0.0.0/0",Description:"https: bundle, apt"}]},
  {IpProtocol:"tcp",FromPort:80,ToPort:80,IpRanges:[{CidrIp:"0.0.0.0/0",Description:"http: apt (signed InRelease)"}]},
  {IpProtocol:"udp",FromPort:53,ToPort:53,IpRanges:[{CidrIp:$r,Description:"DNS: VPC resolver"}]},
  {IpProtocol:"tcp",FromPort:53,ToPort:53,IpRanges:[{CidrIp:$r,Description:"DNS: VPC resolver"}]}]')"
awsc ec2 authorize-security-group-egress --group-id "$SG_ID" --ip-permissions "$EGRESS" >/dev/null
SG_NOW="$(awsc ec2 describe-security-groups --group-ids "$SG_ID")"
[ "$(jq '[.SecurityGroups[0].IpPermissions[]?] | length' <<<"$SG_NOW")" = 0 ] || die "security group $SG_ID has inbound rules"

# ---------------------------------------------------------------- bake VM

NIC="$(jq -nc --arg s "$SUBNET" --arg g "$SG_ID" '[{DeviceIndex:0,SubnetId:$s,Groups:[$g],AssociatePublicIpAddress:true,DeleteOnTermination:true}]')"
BDM="$(jq -nc --arg d "$ROOT_DEV" --argjson v "$BASE_VOL" '[{DeviceName:$d,Ebs:{VolumeSize:$v,VolumeType:"gp3",Encrypted:true,DeleteOnTermination:true}}]')"
# --client-token: a retried call never starts a second VM; the tags let the trap find the VM if we never see its id.
RUN_JSON="$(awsc ec2 run-instances --image-id "$BASE_AMI" --instance-type "$INSTANCE_TYPE" --count 1 \
  --client-token "shrincs-bake-$BAKE_ID" \
  --network-interfaces "$NIC" \
  --metadata-options HttpEndpoint=enabled,HttpTokens=required,HttpPutResponseHopLimit=1,InstanceMetadataTags=disabled \
  --block-device-mappings "$BDM" \
  --instance-initiated-shutdown-behavior stop \
  --user-data "file://$WORK/user-data.sh" \
  --tag-specifications "$(TAGS_JSON instance "shrincs-bake-$BAKE_ID")" "$(TAGS_JSON volume "shrincs-bake-$BAKE_ID")")"
INSTANCE_ID="$(dry "$(jq -r '.Instances[0].InstanceId // empty' <<<"$RUN_JSON")" i-DRYRUN)"
[ -n "$INSTANCE_ID" ] || die "run-instances returned no InstanceId"
log "bake VM $INSTANCE_ID ($INSTANCE_TYPE) launched"
[ "$(jq -r '.Instances[0].IamInstanceProfile // empty' <<<"$RUN_JSON")" = "" ] || die "bake VM got an instance profile; it must hold no credentials"

# Transient API errors while waiting are retried, not fatal.
state() {
  local j
  j="$(awsc ec2 describe-instances --instance-ids "$INSTANCE_ID")" || { echo unknown; return 0; }
  jq -r '.Reservations[0].Instances[0].State.Name // "unknown"' <<<"$j"
}
DEADLINE=$(($(date +%s) + TIMEOUT_MIN * 60))
if [ "$DRY_RUN" != 1 ]; then
  log "waiting for the bake VM to power off (up to $TIMEOUT_MIN min)"
  while :; do
    S="$(state)"
    case "$S" in
      stopped) break ;;
      shutting-down|terminated) die "bake VM $INSTANCE_ID is $S" ;;
    esac
    [ "$(date +%s)" -lt "$DEADLINE" ] || die "bake VM still '$S' after $TIMEOUT_MIN min"
    nap "$POLL"
  done
  log "bake VM stopped"
else
  state >/dev/null
fi

# ---------------------------------------------------------------- result from the serial console

CONSOLE=""
for i in $(seq 1 "$CONSOLE_ATTEMPTS"); do
  OUT="$(awsc ec2 get-console-output --instance-id "$INSTANCE_ID" --latest | jq -r '.Output // empty')" || OUT=""
  # CLI v2 normally decodes Output; decode here if it is still base64.
  if [ -n "$OUT" ] && ! grep -q 'SHRINCS-BAKE-' <<<"$OUT"; then
    DEC="$(base64 -d 2>/dev/null <<<"$OUT" || true)"
    grep -q 'SHRINCS-BAKE-' <<<"$DEC" && OUT="$DEC"
  fi
  OUT="$(tr -d '\r' <<<"$OUT")"
  if grep -Eq '^SHRINCS-BAKE-(OK|FAILED)' <<<"$OUT"; then CONSOLE="$OUT"; break; fi
  [ "$DRY_RUN" = 1 ] && break
  log "console: no result marker yet (try $i/$CONSOLE_ATTEMPTS)"
  nap "$POLL"
done
if [ "$DRY_RUN" = 1 ]; then
  log "DRY-RUN: would parse SHRINCS-BAKE-OK and the manifest, then:"
  awsc ec2 create-image --instance-id "$INSTANCE_ID" --name "$AMI_NAME" --description "shrincs runner $BAKE_ID" \
    --tag-specifications "$(TAGS_JSON image "$AMI_NAME")" "$(TAGS_JSON snapshot "$AMI_NAME")" >/dev/null
  awsc ec2 describe-images --image-ids ami-DRYRUN >/dev/null
  awsc ec2 describe-snapshots --snapshot-ids snap-DRYRUN >/dev/null
  log "DRY-RUN: would write infra/images/runner/manifests/$AMI_NAME.json"
  exit 0
fi
if [ -z "$CONSOLE" ]; then
  tr -d '\r' <<<"$OUT" | tail -n 30 | sed 's/^/  console: /' >&2
  die "no SHRINCS-BAKE-OK / SHRINCS-BAKE-FAILED on the serial console"
fi
grep '^SHRINCS-BAKE-STEP ' <<<"$CONSOLE" | sed 's/^/  console: /' >&2 || true
if grep -q '^SHRINCS-BAKE-FAILED' <<<"$CONSOLE"; then
  STEP="$(grep '^SHRINCS-BAKE-FAILED' <<<"$CONSOLE" | head -n1 | cut -d' ' -f2-)"
  grep '^SHRINCS-BAKE-LOG ' <<<"$CONSOLE" | sed 's/^SHRINCS-BAKE-LOG /  log: /' >&2 || true
  die "bake failed at step: $STEP"
fi

MANIFEST="$WORK/image-manifest.json"
sed -n '/^SHRINCS-BAKE-MANIFEST-BEGIN/,/^SHRINCS-BAKE-MANIFEST-END/p' <<<"$CONSOLE" | sed '1d;$d' | tr -d ' \t' \
  | base64 -d 2>/dev/null | gunzip -c >"$MANIFEST" 2>/dev/null || die "manifest missing or corrupt on the console"
jq -e . "$MANIFEST" >/dev/null || die "manifest is not JSON"
MANIFEST_SHA="$(sha256sum "$MANIFEST" | cut -d' ' -f1)"

# The manifest must describe this bake.
check() { jq -e "$1" "$MANIFEST" >/dev/null || die "manifest check failed: $2"; }
check '.schema == "shrincs-runner-image-manifest-1"' "schema"
jq -e --arg a "$BASE_AMI" '.base_ami.id == $a' "$MANIFEST" >/dev/null || die "manifest base AMI differs from $BASE_AMI"
jq -e --arg s "$BUNDLE_SHA" '.bundle.sha256 == $s' "$MANIFEST" >/dev/null || die "manifest bundle sha256 differs"
check '.cgroup.ok == true' "cgroup v2 delegation"
jq -e --argjson m "$MAX_ROOTFS_BYTES" '.rootfs.used_bytes < $m' "$MANIFEST" >/dev/null || die "root fs used >= 3 GiB"
check '.harness.tag | test("^localhost/shrincs-harness:[0-9a-f]{12}$")' "harness image tag"
while read -r sum path; do
  case "$path" in agent/*|tests/*)
    jq -e --arg p "$path" --arg s "$sum" '.agent_files[$p].sha256 == $s' "$MANIFEST" >/dev/null \
      || die "manifest sha256 of $path differs from the bundle" ;;
  esac
done <"$STAGE/FILES.sha256"
log "bake OK; manifest sha256 $MANIFEST_SHA"

# ---------------------------------------------------------------- AMI

IMG_TAGS="$(TAGS_JSON image "$AMI_NAME" | jq -c --arg m "$MANIFEST_SHA" --arg b "$BASE_AMI" --arg s "$SOURCE_SHA" \
  --arg h "$(jq -r .harness.tag "$MANIFEST")" \
  '.Tags = [.Tags[] | if .Key == "shrincs:role" then .Value = "runner-ami" else . end] + [{Key:"shrincs:manifest-sha256",Value:$m},{Key:"shrincs:base-ami",Value:$b},{Key:"shrincs:source-sha",Value:$s},{Key:"shrincs:harness-image",Value:$h}]')"
SNAP_TAGS="$(jq -c '.ResourceType = "snapshot"' <<<"$IMG_TAGS")"
IMAGE_ID="$(awsc ec2 create-image --instance-id "$INSTANCE_ID" --name "$AMI_NAME" \
  --description "shrincs runner AMI $BAKE_ID (base $BASE_AMI, manifest $MANIFEST_SHA)" \
  --tag-specifications "$IMG_TAGS" "$SNAP_TAGS" | jq -r '.ImageId // empty')"
[ -n "$IMAGE_ID" ] || die "create-image returned no ImageId"
log "AMI $IMAGE_ID ($AMI_NAME) pending"
DEADLINE=$(($(date +%s) + 60 * 60))
while :; do
  IMG_NOW="$(awsc ec2 describe-images --image-ids "$IMAGE_ID")"
  S="$(jq -r '.Images[0].State // empty' <<<"$IMG_NOW")"
  [ "$S" = available ] && break
  case "$S" in failed|invalid|error|deregistered) die "AMI $IMAGE_ID is $S" ;; esac
  [ "$(date +%s)" -lt "$DEADLINE" ] || die "AMI $IMAGE_ID still '$S' after 60 min"
  nap "$POLL"
done
SNAP_ID="$(jq -r --arg d "$ROOT_DEV" '.Images[0].BlockDeviceMappings[] | select(.DeviceName==$d) | .Ebs.SnapshotId' <<<"$IMG_NOW")"
SNAP_JSON="$(awsc ec2 describe-snapshots --snapshot-ids "$SNAP_ID")"
SNAP_FULL="$(jq -r '.Snapshots[0].FullSnapshotSizeInBytes // empty' <<<"$SNAP_JSON")"
SNAP_ENC="$(jq -r '.Snapshots[0].Encrypted' <<<"$SNAP_JSON")"
[ "$SNAP_ENC" = true ] || die "snapshot $SNAP_ID is not encrypted"
if [ -n "$SNAP_FULL" ]; then
  [ "$SNAP_FULL" -lt "$MAX_ROOTFS_BYTES" ] || die "snapshot $SNAP_ID holds $SNAP_FULL bytes (>= 3 GiB)"
  SNAP_STATUS=verified
else
  SNAP_STATUS="UNVERIFIED (FullSnapshotSizeInBytes not reported; rootfs.used_bytes from the VM is the check)"
fi
log "snapshot $SNAP_ID data size: ${SNAP_FULL:-unknown} ($SNAP_STATUS)"

mkdir -p "$HERE/manifests"
# The record is committed to a public repo: keep the role, drop the session name (often a person's login/e-mail).
OUT_FILE="$HERE/manifests/$AMI_NAME.json"
jq --arg id "$IMAGE_ID" --arg name "$AMI_NAME" --arg region "$REGION" --arg snap "$SNAP_ID" --arg full "$SNAP_FULL" \
  --arg snapst "$SNAP_STATUS" --arg msha "$MANIFEST_SHA" --arg bake "$BAKE_ID" --arg sha "$SOURCE_SHA" \
  --argjson dirty "$SOURCE_DIRTY" --arg arn "${CALLER_ARN%/*}" --arg bsha "$BUNDLE_SHA" --arg subnet "$SUBNET" \
  --arg itype "$INSTANCE_TYPE" --arg bpin "$BASE_PIN_STATUS" \
  '{schema:"shrincs-runner-bake-record-1",
    ami:{id:$id, name:$name, region:$region, snapshot_id:$snap,
         snapshot_full_size_bytes:(if $full == "" then null else ($full|tonumber) end), snapshot_size_status:$snapst},
    bake:{id:$bake, source_sha:$sha, source_dirty:$dirty, operator:$arn, bundle_sha256:$bsha, subnet:$subnet,
          instance_type:$itype, base_ami_pin_status:$bpin},
    image_manifest_sha256:$msha,
    image_manifest:.}' "$MANIFEST" >"$OUT_FILE"
SUCCESS=1

log "wrote ${OUT_FILE#"$REPO"/}"
TOFU="$(jq -r '.pins | to_entries[] | select(.value.status == "tofu-recorded") | "  \(.key): \(.value.value)"' "$MANIFEST")"
if [ -n "$TOFU" ]; then
  log "TOFU values recorded by this bake (promote into pins.json in the infra PR, see README.md):"
  printf '%s\n' "$TOFU" >&2
fi
echo "runner_ami_id = \"$IMAGE_ID\""
