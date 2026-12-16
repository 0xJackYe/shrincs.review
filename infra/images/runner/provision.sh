#!/usr/bin/env bash
# provision.sh - runs as root on the temporary bake VM (started by bake.sh user data from /root/bake).
# 03 §2.3 B "Image & SquashFS toolchains" / "Image supply chain"; CONTRACT.md §5 (AMI layout).
#
# Every step prints `SHRINCS-BAKE-STEP <step>` to the serial console. Any failure prints
# `SHRINCS-BAKE-FAILED <step>` plus the last log lines (`SHRINCS-BAKE-LOG ...`) and powers off; bake.sh then makes
# no AMI. Success prints the manifest (gzip+base64) between SHRINCS-BAKE-MANIFEST-BEGIN/END, then SHRINCS-BAKE-OK,
# then powers off (instance-initiated shutdown = stop, so bake.sh can image the stopped VM).
#
# The file can be sourced for tests: the helpers below have no side effects until main runs.
set -Eeuo pipefail

BAKE_DIR="${BAKE_DIR:-/root/bake}"
STATE="${STATE:-/run/shrincs-bake-state}"
LOG_FILE="${LOG_FILE:-/run/shrincs-bake.log}"
CONSOLE="${CONSOLE:-/dev/console}"
POWEROFF="${POWEROFF:-poweroff}"
RUNNER_USER=runner
RUNNER_UID=1001
SUBID_START=100000
SUBID_COUNT=65536
MAX_ROOTFS_BYTES=3221225472 # 3 GiB
DELEGATE_CONTROLLERS="cpu cpuset io memory pids"
HARNESS_WORK=/var/tmp/shrincs-harness
CURRENT_STEP=start

# Agent files: bundle path -> installed path, mode (CONTRACT.md §5).
AGENT_FILES=(
  "agent/shrincs-agent.py:/opt/shrincs/agent/shrincs-agent.py:0755"
  "agent/run-harness.sh:/opt/shrincs/harness/run-harness.sh:0755"
  "harness/run_tvs.py:/opt/shrincs/harness/run_tvs.py:0755"
  "harness/check-lean-axioms.py:/opt/shrincs/harness/check-lean-axioms.py:0755"
  "tests/check-isolation.sh:/opt/shrincs/tests/check-isolation.sh:0755"
  "agent/shrincs-agent.service:/etc/systemd/system/shrincs-agent.service:0644"
  "agent/nftables.conf:/etc/nftables.conf:0644"
)

# ---------------------------------------------------------------- console and failure

con() {
  printf '%s\n' "$*"
  { printf '%s\n' "$*" >>"$CONSOLE"; } 2>/dev/null || true
}

step() {
  CURRENT_STEP="$1"
  con "SHRINCS-BAKE-STEP $1"
}

fail() {
  local why="${1:-$CURRENT_STEP}"
  trap - ERR
  con "SHRINCS-BAKE-FAILED $why"
  if [ -f "$LOG_FILE" ]; then
    tail -n 40 "$LOG_FILE" 2>/dev/null | while IFS= read -r l; do con "SHRINCS-BAKE-LOG $l"; done
  fi
  sync 2>/dev/null || true
  $POWEROFF
  exit 1
}

die() { echo "provision: ERROR: $*" >&2; fail "$CURRENT_STEP"; }

# ---------------------------------------------------------------- pure helpers (unit-tested)

# json_get FILE DOTTED.PATH -> value ("" for null/missing; objects and lists as JSON).
json_get() {
  python3 -I -c '
import json, sys
v = json.load(open(sys.argv[1]))
for k in sys.argv[2].split("."):
    v = v.get(k) if isinstance(v, dict) else None
if v is None: v = ""
print(v if isinstance(v, str) else json.dumps(v, sort_keys=True))
' "$1" "$2"
}

# apt_targets PINS SECTION -> one apt argument per line: "name" or "name=version" when pinned.
apt_targets() {
  python3 -I -c '
import json, sys
pk = json.load(open(sys.argv[1]))["apt"][sys.argv[2]]
for name in sorted(pk):
    print(f"{name}={pk[name]}" if pk[name] else name)
' "$1" "$2"
}

# pin_status PINNED OBSERVED -> verified | tofu-recorded | mismatch
pin_status() {
  if [ -z "$1" ]; then echo tofu-recorded
  elif [ "$1" = "$2" ]; then echo verified
  else echo mismatch; fi
}

# check_apt_config DIR -> fails when anything disables apt signature checks.
check_apt_config() {
  local dir="$1" hits
  hits="$(grep -RniE 'trusted[[:space:]]*=[[:space:]]*yes|Trusted:[[:space:]]*yes|allow-insecure|allow-weak|AllowInsecureRepositories|AllowWeakRepositories|AllowDowngradeToInsecureRepositories|AllowUnauthenticated|allow-unauthenticated|check-valid-until[[:space:]]*=[[:space:]]*no' "$dir" 2>/dev/null | grep -v ':[[:space:]]*#' || true)"
  if [ -n "$hits" ]; then
    echo "apt configuration weakens signature checks:" >&2
    printf '%s\n' "$hits" >&2
    return 1
  fi
}

# apt_output_ok FILE -> fails on any apt warning or error line (unsigned repo, NO_PUBKEY, failed fetch...).
apt_output_ok() {
  local re='^(W|E):|^Err:[0-9]*|NO_PUBKEY|is not signed|EXPKEYSIG|BADSIG|REVKEYSIG'
  if grep -Eq "$re" "$1"; then
    grep -E "$re" "$1" >&2
    return 1
  fi
}

# deb822_sources FILE... -> "URI SUITE SIGNED_BY" per suite of each `Types: deb` stanza.
deb822_sources() {
  python3 -I -c '
import sys
for path in sys.argv[1:]:
    for stanza in open(path).read().split("\n\n"):
        f = {}
        for line in stanza.splitlines():
            if line.startswith("#") or ":" not in line: continue
            k, v = line.split(":", 1)
            f[k.strip().lower()] = v.strip()
        if "deb" not in f.get("types", "").split() or f.get("enabled", "yes").lower() == "no": continue
        for uri in f.get("uris", "").split():
            for suite in f.get("suites", "").split():
                print(uri, suite, f.get("signed-by", "-"))
' "$@"
}

# harness_mirrors SUITE < deb822_sources output -> mmdebstrap "deb URI SUITE main" lines for
# SUITE, SUITE-updates and SUITE-security (no backports, no proposed).
harness_mirrors() {
  local want="$1" uri suite _
  while read -r uri suite _; do
    case "$suite" in "$want"|"$want-updates"|"$want-security") echo "deb $uri $suite main" ;; esac
  done
}

# controllers_ok TEXT -> all of DELEGATE_CONTROLLERS present.
controllers_ok() {
  local c
  for c in $DELEGATE_CONTROLLERS; do
    [[ " $1 " == *" $c "* ]] || { echo "missing controller: $c" >&2; return 1; }
  done
}

# cgroup_readback_ok TEXT -> lines memory.max, pids.max, cpu.max match --memory 64m --pids-limit 64 --cpus 0.5.
cgroup_readback_ok() {
  local mem pids cpu
  mem="$(sed -n 1p <<<"$1")" pids="$(sed -n 2p <<<"$1")" cpu="$(sed -n 3p <<<"$1")"
  [ "$mem" = 67108864 ] || { echo "memory.max=$mem (want 67108864)" >&2; return 1; }
  [ "$pids" = 64 ] || { echo "pids.max=$pids (want 64)" >&2; return 1; }
  [ "$cpu" = "50000 100000" ] || { echo "cpu.max=$cpu (want 50000 100000)" >&2; return 1; }
}

# bad_listeners < `ss -Htln` -> prints TCP listeners not bound to loopback (systemd-resolved 127.0.0.53/54 ok).
bad_listeners() {
  awk '{ a = $4; sub(/:[^:]*$/, "", a); gsub(/[\[\]]/, "", a); sub(/%.*/, "", a)
         if (a !~ /^127\./ && a != "::1") print }'
}

# ---------------------------------------------------------------- manifest

# write_manifest OUT -> assembles the image manifest from $STATE (see the files written by main).
write_manifest() {
  python3 -I - "$STATE" "$1" <<'PY'
import json, os, sys
st, out = sys.argv[1], sys.argv[2]
def rd(name, default=""):
    p = os.path.join(st, name)
    return open(p).read().strip() if os.path.exists(p) else default
def kv(name, sep="="):
    d = {}
    for line in rd(name).splitlines():
        if sep in line:
            k, v = line.split(sep, 1); d[k.strip()] = v.strip()
    return d
def sums(name):
    d = {}
    for line in rd(name).splitlines():
        parts = line.split()
        if len(parts) == 2: d[os.path.basename(parts[1])] = parts[0]
    return d
facts = kv("facts")
info = json.loads(rd("bake-info.json", "{}"))
agent = {}
for line in rd("agent-files").splitlines():
    rel, path, sha = line.split()
    agent[rel] = {"path": path, "sha256": sha}
cg = json.loads(rd("cgroup.json", "{}"))
used = int(facts.get("rootfs_used_bytes", "0"))
pinned = kv("apt-pinned")
m = {
  "schema": "shrincs-runner-image-manifest-1",
  "bake_id": info.get("bake_id", ""),
  "source_sha": info.get("source_sha", ""),
  "source_dirty": info.get("source_dirty", False),
  "created": facts.get("created", ""),
  "base_ami": {"id": info.get("base_ami", {}).get("id", ""), "name": info.get("base_ami", {}).get("name", ""),
               "pin_status": info.get("base_ami", {}).get("pin_status", "")},
  "os": {"pretty_name": facts.get("os_pretty", ""), "version_id": facts.get("os_version", ""),
         "codename": facts.get("os_codename", ""), "kernel": facts.get("kernel", "")},
  "bundle": {"sha256": facts.get("bundle_sha256", "")},
  "apt": {"sources": rd("apt-sources").splitlines(),
          "keyring": {"path": facts.get("keyring", ""), "sha256": facts.get("keyring_sha256", ""),
                      "status": facts.get("keyring_status", "")},
          "version_pins": pinned},
  "packages": kv("packages"),
  "debs": sums("debs.sha256"),
  "harness": {"tag": facts.get("harness_tag", ""), "rootfs_sha256": facts.get("harness_rootfs_sha256", ""),
              "image_id": facts.get("harness_image_id", ""), "graph_driver": facts.get("graph_driver", ""),
              "builder": facts.get("harness_builder", ""), "variant": "minbase",
              "include": rd("harness-include").split(), "mirrors": rd("harness-mirrors").splitlines(),
              "packages": kv("harness-packages"), "debs": sums("harness-debs.sha256")},
  "agent_files": agent,
  "cgroup": cg,
  "services": kv("services"),
  "listeners": rd("listeners").splitlines(),
  "rootfs": {"used_bytes": used, "max_bytes": 3221225472},
  "pins": {
    "base_ami": {"status": info.get("base_ami", {}).get("pin_status", ""), "value": info.get("base_ami", {}).get("id", "")},
    "apt_keyring": {"status": facts.get("keyring_status", ""), "value": facts.get("keyring_sha256", "")},
    "apt_packages": {"status": "apt-signed", "value": f"{len(kv('packages'))} installed, {len(pinned)} version-pinned"},
    "harness_rootfs": {"status": "apt-signed", "value": facts.get("harness_rootfs_sha256", ""),
                       "note": "tar sha256 recorded, not reproducible across days"},
    "bundle": {"status": "verified", "value": facts.get("bundle_sha256", "")},
    "agent_files": {"status": "verified", "value": "sha256 checked against the bundle FILES.sha256"},
    "lean": {"status": "out-of-scope (phase 7)", "value": ""},
    "rocq": {"status": "out-of-scope (phase 7)", "value": ""},
    "crosstest": {"status": "out-of-scope (phase 7)", "value": ""},
  },
}
with open(out, "w") as f:
    json.dump(m, f, indent=1, sort_keys=True)
    f.write("\n")
PY
}

# print_manifest FILE -> gzip+base64 between markers on the console.
print_manifest() {
  con "SHRINCS-BAKE-MANIFEST-BEGIN $(sha256sum "$1" | cut -d' ' -f1)"
  gzip -9n -c "$1" | base64 -w 76 | while IFS= read -r l; do con "$l"; done
  con "SHRINCS-BAKE-MANIFEST-END"
}

fact() { printf '%s=%s\n' "$1" "$2" >>"$STATE/facts"; }

# ---------------------------------------------------------------- runner helpers (bake VM only)

as_runner() {
  (cd / && runuser -u "$RUNNER_USER" -- env -i HOME="/home/$RUNNER_USER" USER="$RUNNER_USER" LOGNAME="$RUNNER_USER" \
    PATH=/usr/sbin:/usr/bin:/sbin:/bin XDG_RUNTIME_DIR="/run/user/$RUNNER_UID" \
    DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$RUNNER_UID/bus" "$@")
}

imds() {
  local tok
  tok="$(curl -fsS -X PUT -H 'X-aws-ec2-metadata-token-ttl-seconds: 60' http://169.254.169.254/latest/api/token)"
  curl -fsS -H "X-aws-ec2-metadata-token: $tok" "http://169.254.169.254/latest/$1"
}

# ---------------------------------------------------------------- main

main() {
  local bundle_sha=""
  while [ $# -gt 0 ]; do
    case "$1" in
      --bundle-sha256) bundle_sha="$2"; shift 2 ;;
      *) echo "provision: bad argument $1" >&2; exit 2 ;;
    esac
  done
  trap 'fail "$CURRENT_STEP"' ERR
  export DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8
  local PINS="$BAKE_DIR/pins.json" APT=(apt-get -o DPkg::Lock::Timeout=300 -q -y)

  step preflight
  [ "$(id -u)" = 0 ] || die "must run as root"
  [[ "$bundle_sha" =~ ^[0-9a-f]{64}$ ]] || die "--bundle-sha256 missing"
  rm -rf "$STATE"; mkdir -p "$STATE"; chmod 700 "$STATE"
  cp "$BAKE_DIR/bake-info.json" "$STATE/bake-info.json"
  # shellcheck disable=SC1091
  . /etc/os-release
  [ "$VERSION_ID" = 26.04 ] || die "base is $PRETTY_NAME, want Ubuntu 26.04"
  [ "$(uname -m)" = x86_64 ] || die "arch $(uname -m), want x86_64"
  local want_ami; want_ami="$(json_get "$STATE/bake-info.json" base_ami.id)"
  [ "$(imds meta-data/ami-id)" = "$want_ami" ] || die "IMDS ami-id differs from $want_ami"
  fact created "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  fact bundle_sha256 "$bundle_sha"
  fact os_pretty "$PRETTY_NAME"; fact os_version "$VERSION_ID"; fact os_codename "$VERSION_CODENAME"
  fact kernel "$(uname -r)"
  # The host agent must never run on the bake VM: its unit gets a condition on this file, removed last.
  mkdir -p /etc/shrincs /etc/systemd/system/shrincs-agent.service.d
  touch /etc/shrincs/baking
  printf '[Unit]\n# Set by the runner bake (infra/images/runner/provision.sh): never start on the bake VM.\nConditionPathExists=!/etc/shrincs/baking\n' \
    >/etc/systemd/system/shrincs-agent.service.d/10-not-during-bake.conf

  step apt-config
  check_apt_config /etc/apt || die "insecure apt configuration"
  local keyring keyring_pin keyring_sha keyring_status
  keyring="$(json_get "$PINS" apt.keyring)"
  keyring_pin="$(json_get "$PINS" apt.keyring_sha256)"
  [ -f "$keyring" ] || die "archive keyring $keyring missing"
  keyring_sha="$(sha256sum "$keyring" | cut -d' ' -f1)"
  keyring_status="$(pin_status "$keyring_pin" "$keyring_sha")"
  [ "$keyring_status" != mismatch ] || die "archive keyring sha256 $keyring_sha is not the pinned $keyring_pin"
  fact keyring "$keyring"; fact keyring_sha256 "$keyring_sha"; fact keyring_status "$keyring_status"
  local srcs=(/etc/apt/sources.list.d/*.sources)
  [ -e "${srcs[0]}" ] || die "no deb822 sources in the base AMI"
  deb822_sources "${srcs[@]}" >"$STATE/apt-sources"
  [ -s "$STATE/apt-sources" ] || die "no enabled apt sources"
  local k
  while read -r k; do
    [ "$k" = "$keyring" ] || die "apt source signed by '$k', not $keyring (every source needs Signed-By: $keyring)"
  done < <(awk '{ print $3 }' "$STATE/apt-sources" | sort -u)

  step apt-update
  "${APT[@]}" update >"$STATE/apt-update.log" 2>&1 || { cat "$STATE/apt-update.log"; die "apt-get update failed"; }
  cat "$STATE/apt-update.log"
  apt_output_ok "$STATE/apt-update.log" || die "apt-get update reported warnings (signatures or indexes)"

  step remove-unneeded
  # Runners have no SSM path (no endpoints, no IGW in the runner VPC) and no inbound rule: no sshd, no snapd/ssm.
  if command -v snap >/dev/null 2>&1; then
    snap list 2>/dev/null | awk 'NR > 1 { print $1 }' | grep -vE '^(core|core[0-9]+|snapd|bare)$' | while read -r s; do snap remove --purge "$s"; done || true
  fi
  local p
  for p in snapd openssh-server unattended-upgrades; do
    if dpkg-query -W -f='${db:Status-Abbrev}' "$p" 2>/dev/null | grep -q '^ii'; then "${APT[@]}" purge "$p"; fi
  done
  rm -rf /snap /var/snap /var/lib/snapd /var/cache/snapd /root/snap
  systemctl mask --now ssh.service ssh.socket apt-daily.timer apt-daily-upgrade.timer 2>/dev/null || true
  {
    echo "sshd=purged (openssh-server removed, ssh.service/ssh.socket masked)"
    echo "snapd=purged (amazon-ssm-agent snap removed: runners have no SSM path)"
    echo "unattended-upgrades=purged (runners have no internet; re-bake to update)"
  } >>"$STATE/services"

  step apt-install
  local targets=() build=()
  mapfile -t targets < <(apt_targets "$PINS" packages)
  mapfile -t build < <(apt_targets "$PINS" build_only_packages)
  printf '%s\n' "${targets[@]}" "${build[@]}" | grep '=' >"$STATE/apt-pinned" || true
  # autoremove after the build-tool purge is only safe when nothing was auto-removable before.
  local autoremove_safe=1
  if apt-get -s autoremove 2>/dev/null | grep -q '^Remv '; then autoremove_safe=0; fi
  "${APT[@]}" clean
  "${APT[@]}" install --no-install-recommends --download-only "${targets[@]}" "${build[@]}"
  (cd /var/cache/apt/archives && find . -maxdepth 1 -name '*.deb' -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum) >"$STATE/debs.sha256"
  "${APT[@]}" install --no-install-recommends "${targets[@]}" "${build[@]}"
  local t
  for t in "${targets[@]}" "${build[@]}"; do
    if [[ "$t" == *=* ]]; then
      [ "$(dpkg-query -W -f='${Version}' "${t%%=*}")" = "${t#*=}" ] || die "$t not installed at the pinned version"
    fi
  done

  step runner-user
  if ! id -u "$RUNNER_USER" >/dev/null 2>&1; then
    getent passwd "$RUNNER_UID" >/dev/null && die "uid $RUNNER_UID already taken"
    useradd --uid "$RUNNER_UID" --user-group --create-home --shell /usr/sbin/nologin "$RUNNER_USER"
  fi
  [ "$(id -u "$RUNNER_USER")" = "$RUNNER_UID" ] || die "user $RUNNER_USER is not uid $RUNNER_UID"
  sed -i "/^$RUNNER_USER:/d" /etc/subuid /etc/subgid
  echo "$RUNNER_USER:$SUBID_START:$SUBID_COUNT" >>/etc/subuid
  echo "$RUNNER_USER:$SUBID_START:$SUBID_COUNT" >>/etc/subgid
  mkdir -p /etc/systemd/system/user@.service.d
  printf '[Service]\nDelegate=%s\n' "$DELEGATE_CONTROLLERS" >/etc/systemd/system/user@.service.d/delegate.conf
  systemctl daemon-reload
  loginctl enable-linger "$RUNNER_USER"
  systemctl restart "user@$RUNNER_UID.service" || systemctl start "user@$RUNNER_UID.service"
  for _ in $(seq 1 30); do [ -S "/run/user/$RUNNER_UID/bus" ] && break; sleep 1; done
  [ -S "/run/user/$RUNNER_UID/bus" ] || die "user manager of $RUNNER_USER has no D-Bus socket"
  [ -f "/var/lib/systemd/linger/$RUNNER_USER" ] || die "linger not enabled"

  step harness-rootfs
  local include="bash,coreutils,tar,gzip,python3-minimal"
  echo "${include//,/ }" >"$STATE/harness-include"
  deb822_sources "${srcs[@]}" | harness_mirrors "$VERSION_CODENAME" >"$STATE/harness-mirrors"
  [ -s "$STATE/harness-mirrors" ] || die "no mirror for $VERSION_CODENAME"
  local mirrors=(); mapfile -t mirrors <"$STATE/harness-mirrors"
  rm -rf "$HARNESS_WORK"; mkdir -p "$HARNESS_WORK"; chmod 755 "$HARNESS_WORK"
  SOURCE_DATE_EPOCH="$(date -u -d "$(date -u +%F)" +%s)" mmdebstrap --variant=minbase --include="$include" \
    --components=main --keyring="$keyring" --skip=download/empty \
    --customize-hook="cd \"\$1/var/cache/apt/archives\" && find . -maxdepth 1 -name '*.deb' -print0 | LC_ALL=C sort -z | xargs -0 -r sha256sum >$STATE/harness-debs.sha256" \
    --customize-hook='rm -f "$1"/var/cache/apt/archives/*.deb' \
    --customize-hook="dpkg-query --admindir=\"\$1/var/lib/dpkg\" -W -f='\${Package}=\${Version}\n' >$STATE/harness-packages" \
    "$VERSION_CODENAME" "$HARNESS_WORK/rootfs.tar" "${mirrors[@]}"
  [ -s "$STATE/harness-packages" ] || die "harness package list empty"
  local rootfs_sha tag
  rootfs_sha="$(sha256sum "$HARNESS_WORK/rootfs.tar" | cut -d' ' -f1)"
  tag="localhost/shrincs-harness:${rootfs_sha:0:12}"
  chmod 644 "$HARNESS_WORK/rootfs.tar"
  fact harness_rootfs_sha256 "$rootfs_sha"; fact harness_tag "$tag"
  fact harness_builder "mmdebstrap $(dpkg-query -W -f='${Version}' mmdebstrap)"

  step harness-import
  as_runner podman import --change 'CMD ["/bin/sh"]' "$HARNESS_WORK/rootfs.tar" "$tag"
  as_runner podman image exists "$tag" || die "image $tag not in $RUNNER_USER's storage"
  fact harness_image_id "$(as_runner podman image inspect --format '{{.Id}}' "$tag")"
  fact graph_driver "$(as_runner podman info --format '{{.Store.GraphDriverName}}')"
  rm -rf "$HARNESS_WORK"

  step cgroup-check
  local fstype ctl readback
  fstype="$(stat -fc %T /sys/fs/cgroup)"
  [ "$fstype" = cgroup2fs ] || die "/sys/fs/cgroup is $fstype, not the cgroup v2 unified hierarchy"
  ctl="$(cat "/sys/fs/cgroup/user.slice/user-$RUNNER_UID.slice/user@$RUNNER_UID.service/cgroup.controllers")"
  controllers_ok "$ctl" || die "user@$RUNNER_UID.service controllers: '$ctl'"
  readback="$(as_runner podman run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
    --user 1000:1000 --memory 64m --memory-swap 64m --pids-limit 64 --cpus 0.5 "$tag" \
    /bin/sh -c 'cat /sys/fs/cgroup/memory.max /sys/fs/cgroup/pids.max /sys/fs/cgroup/cpu.max')"
  echo "$readback"
  cgroup_readback_ok "$readback" || die "container cgroup limits not applied"
  python3 -I -c 'import json,sys; print(json.dumps({"ok": True, "unified": True, "controllers": sys.argv[1].split(),
    "memory_max": sys.argv[2], "pids_max": sys.argv[3], "cpu_max": sys.argv[4],
    "probe": "podman run --rm --network none --memory 64m --pids-limit 64 --cpus 0.5"}))' \
    "$ctl" "$(sed -n 1p <<<"$readback")" "$(sed -n 2p <<<"$readback")" "$(sed -n 3p <<<"$readback")" >"$STATE/cgroup.json"

  step install-agent
  local f rel dst mode
  : >"$STATE/agent-files"
  for f in "${AGENT_FILES[@]}"; do
    IFS=: read -r rel dst mode <<<"$f"
    [ -f "$BAKE_DIR/$rel" ] || die "bundle lacks $rel"
    install -D -o root -g root -m "$mode" "$BAKE_DIR/$rel" "$dst"
    echo "$rel $dst $(sha256sum "$dst" | cut -d' ' -f1)" >>"$STATE/agent-files"
  done
  python3 -I -c 'import ast,sys; ast.parse(open(sys.argv[1]).read(), sys.argv[1])' /opt/shrincs/agent/shrincs-agent.py
  python3 -I -c 'import ast,sys; ast.parse(open(sys.argv[1]).read(), sys.argv[1])' /opt/shrincs/harness/run_tvs.py
  python3 -I -c 'import ast,sys; ast.parse(open(sys.argv[1]).read(), sys.argv[1])' /opt/shrincs/harness/check-lean-axioms.py
  bash -n /opt/shrincs/harness/run-harness.sh
  bash -n /opt/shrincs/tests/check-isolation.sh
  nft -c -f /etc/nftables.conf || die "/etc/nftables.conf does not parse"
  systemctl daemon-reload
  systemd-analyze verify /etc/systemd/system/shrincs-agent.service || echo "provision: WARNING systemd-analyze verify reported issues"
  systemctl enable nftables.service shrincs-agent.service # enable only: started on the job VM's first boot
  ! systemctl is-active --quiet shrincs-agent.service || die "shrincs-agent is running on the bake VM"
  {
    echo "nftables=enabled (not started during the bake)"
    echo "shrincs-agent=enabled (not started during the bake; ConditionPathExists=!/etc/shrincs/baking)"
  } >>"$STATE/services"

  step purge-build-tools
  if [ "$autoremove_safe" = 1 ]; then "${APT[@]}" purge --autoremove "${build[@]%%=*}"
  else "${APT[@]}" purge "${build[@]%%=*}"; echo "provision: base had auto-removable packages; build-tool deps kept"; fi
  dpkg-query -W -f='${db:Status-Abbrev} ${Package}=${Version}\n' | awk '$1 == "ii" { print $2 }' | LC_ALL=C sort >"$STATE/packages"

  step harden
  mkdir -p /etc/cloud/cloud.cfg.d
  printf '# runner AMI (infra/images/runner/provision.sh): no default user, no ssh keys, no password logins.\nusers: []\ndisable_root: true\nssh_pwauth: false\nssh_genkeytypes: []\n' \
    >/etc/cloud/cloud.cfg.d/99-shrincs-runner.cfg
  if id -u ubuntu >/dev/null 2>&1; then userdel -r ubuntu 2>/dev/null || userdel ubuntu; fi
  ss -Htln >"$STATE/listeners" || true
  if [ -n "$(bad_listeners <"$STATE/listeners")" ]; then
    bad_listeners <"$STATE/listeners" >&2
    die "TCP listeners outside loopback"
  fi

  step cleanup
  "${APT[@]}" clean
  rm -rf /var/lib/apt/lists/* /var/cache/apt/*.bin /var/cache/debconf/*-old
  rm -f /etc/ssh/ssh_host_* /root/.bash_history /home/*/.bash_history
  rm -rf /root/.cache /tmp/* /var/tmp/*
  cloud-init clean --logs --machine-id
  journalctl --rotate >/dev/null 2>&1 || true
  journalctl --vacuum-time=1s >/dev/null 2>&1 || true
  rm -rf /var/log/journal/*
  find /var/log -type f \( -name '*.gz' -o -name '*.[0-9]' -o -name '*.old' \) -delete
  find /var/log -type f -exec truncate -s 0 {} +
  rm -rf "$BAKE_DIR"
  fstrim -v / || true

  step disk-check
  local used
  used="$(df -B1 --output=used / | tail -n1 | tr -d ' ')"
  fact rootfs_used_bytes "$used"
  [ "$used" -lt "$MAX_ROOTFS_BYTES" ] || die "root fs uses $used bytes (>= 3 GiB)"

  step manifest
  write_manifest /etc/shrincs/image-manifest.json
  chmod 644 /etc/shrincs/image-manifest.json
  print_manifest /etc/shrincs/image-manifest.json
  rm -f /etc/shrincs/baking
  sync
  con "SHRINCS-BAKE-OK"
  $POWEROFF
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  main "$@"
fi
