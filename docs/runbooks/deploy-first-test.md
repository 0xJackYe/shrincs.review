# First test deployment: `https://staging.shrincs.review`

This runbook is for the **operator on the admin machine**. It deploys the base platform (static site, Task API host,
egress proxy, webhook path, hygiene, merge-queue, reconciler, sweeper, site-deployer) and serves **only**
`staging.shrincs.review` and `artifacts.shrincs.review`. It does **not** touch the apex or `www`, which still point at
Squarespace (owner decision 8). The runner fleet and the orchestrator stay off (`enable_runner_fleet = false`,
`enable_orchestrator = false`).

Conventions:
- **OWNER** marks an owner action. The owner does it in a browser or by hand. Never hand it to an agent.
- Run every command from a fresh clone of the repository at the latest `ckpt-*` tag, in a shell with **no coding
  agent** attached, inside an MFA-backed `aws sso login` session (03 §3.3, Q-I14).
- `$REPO=shrincsnet/shrincs.review`, `$ACCOUNT=097610387654` (or the dedicated member account), region `us-east-1`.
- Secret values only ever pass through `/dev/shm` (tmpfs). Delete them right after use. They never go into tfvars,
  state, shell history or the repository.
- Stop at any failed check, and fix forward by PR. Don't edit infrastructure by hand in the console.

Time: about 2–3 hours, plus waiting for ACM validation and CloudFront propagation (15–30 minutes each).

---

## 0. Prerequisites (once)

| # | Who | Action |
|---|---|---|
| 0.1 | OWNER | Approve installing OpenTofu on the admin machine and approve each apply (03 §5.1 action 1) |
| 0.2 | OWNER | Set up an IAM Identity Center user with MFA for apply sessions (action 14) |
| 0.3 | OWNER | Alert and CAA `iodef` addresses (action 12): `ops+alerts@shrincs.review` and `ops+caa@shrincs.review` (inbound mail is Amazon SES, `infra/docs/runbooks/mail.md`). Never use a personal address in the repo or in a committed file |
| 0.4 | OWNER | The org `shrincsnet` exists (the `shrincsnet` GitHub organisation, on GitHub **Enterprise Cloud**), 2FA required, base permission Read, and `$REPO` exists. `main` may not exist yet: everything up to step 6's manual fallback works without it, and `docs/runbooks/creating-main.md` covers creating it, the rulesets, the attested site and the post-`main` phase-2 checks. Artifact Attestations on a private repo need Enterprise Cloud. Without it `site-publish` fails until the public flip, and step 6's manual fallback is the expected path |
| 0.5 | operator | Check that the API subnet's AZ supports CloudFront VPC origins: `aws ec2 describe-availability-zones --query "AvailabilityZones[?ZoneName=='us-east-1a'].ZoneId"`. If AWS's VPC-origin documentation excludes that zone ID, set `api_subnet_az` in the tfvars to a supported zone (changing it later replaces the subnet and the API host) |
| 0.6 | OWNER + operator | Readable mail: SES is in the sandbox, so verify the forwarder recipient (or request production access), then apply the small `infra/envs/mail` root and test forwarding: `infra/docs/runbooks/mail.md` steps 1–4. Independent of the steps below; keep the raw SNS email subscription until the forwarder works |

Tools on the admin machine, at these exact versions: OpenTofu **1.13.11**, Bun **1.4.5**, Node **22**, AWS CLI v2 with
the **Session Manager plugin**, `git`, `jq`, `curl`, `openssl`, `dig`, `sha256sum`, `unzip`, and `gh` (logged in as
the owner, read-only use, in steps 3.2 and 6).

```sh
tofu version            # OpenTofu v1.13.11
bun --version           # 1.4.5
aws sso login --profile shrincs-apply && export AWS_PROFILE=shrincs-apply
aws sts get-caller-identity   # must be the SSO role, not the instance role
git clone https://github.com/$REPO.git shrincs && cd shrincs
git checkout ckpt-<N>          # the latest checkpoint tag
bun install --frozen-lockfile
bun run check                  # optional but recommended: the full suite (about 1 minute)
```

## 1. Phase 0: bootstrap (once per account)

```sh
cd infra/bootstrap
tofu init -lockfile=readonly
tofu plan -var alert_email=ops+alerts@shrincs.review -out bootstrap.plan
```

Review the plan. It should contain the state bucket and its KMS key, the account-level S3 public access block, the
CloudTrail trail with a compliance Object-Lock bucket, budgets, EBS default encryption, IMDS defaults, GuardDuty,
Access Analyzer and the `shrincs-review-ec2-phase1` policy. Nothing else.

```sh
tofu apply bootstrap.plan
tofu output                                  # note state_bucket
```

Always pass `-lockfile=readonly` to `tofu init`. Without it, init adds hashes for the admin box's platform to the
committed `.terraform.lock.hcl`, and the tree is no longer clean (step 3.4 needs a clean tree). The committed locks
already cover `linux_amd64` and `linux_arm64`; if init says a hash is missing, stop and fix the lock by PR.

Move the bootstrap state into the bucket without editing a tracked file. OpenTofu merges `*_override.tf` files over
the configuration, and `infra/.gitignore` ignores them:

```sh
cp backend_override.tf.example backend_override.tf   # operator-local, gitignored; keep it on the admin box
grep bucket backend_override.tf ../envs/prod/backend.tf; tofu output -raw state_bucket   # all three must match
tofu init -migrate-state -lockfile=readonly
git status --porcelain                               # must be empty
cd ../..
```

| # | Who | Action |
|---|---|---|
| 1.1 | OWNER | Confirm the Budgets email subscription. The SNS alarm topic comes later, with step 5.1 |
| 1.2 | — | **Skipped by owner decision (2026-12-10).** The AWS management account is off-limits; all work stays inside `097610387654`. No org CloudTrail or SCPs (03 §3.3 action 13). The account trail from step 1 (compliance Object Lock) and the CloudTrail change alarms (step 5) are the compensating controls; see `infra/THREAT-MODEL.md` T-28 |
| 1.3 | OWNER | Attach `shrincs-review-ec2-phase1` to the admin box role and detach `shrincs-review-ec2-admin-use1` (only after 0.2 works) |

## 2. GitHub Apps (OWNER, before the first prod plan)

A precondition stops the prod plan while an enabled broker has no App ID, so the bot App must exist first.

1. **OWNER** Register `shrincs-review-login` and `shrincs-review-bot` from `.github/apps/*.json`, following
   `.github/apps/README.md`. Use `staging.shrincs.review` for `SITE_HOST`. Submit the bot with its webhook
   **inactive** (`"active": false`, `"url": "https://example.invalid/"`). The real function URL comes in step 5.4.
2. Write each manifest conversion to its own tmpfs file, under `umask 077`: `/dev/shm/app-login.json` and
   `/dev/shm/app-bot.json`. Extract the parts you need:
   ```sh
   umask 077
   jq -j .client_secret  /dev/shm/app-login.json > /dev/shm/github-client-secret
   jq -j .webhook_secret /dev/shm/app-bot.json   > /dev/shm/github-webhook-secret
   jq -r .pem            /dev/shm/app-bot.json   > /dev/shm/bot.pem
   jq -r '{login_client_id: .client_id}' /dev/shm/app-login.json; jq -r '{bot_app_id: .id}' /dev/shm/app-bot.json
   shred -u /dev/shm/app-login.json /dev/shm/app-bot.json
   ```
   Keep the three secret files in `/dev/shm` until step 5.4. Use the bot `pem` from the conversion for the first
   KMS import; don't generate a second key on github.com.
3. **OWNER** On the login App, turn on Device flow and keep user-token expiry on.
4. **OWNER** Install the bot on `$REPO` only. Note the installation ID
   (`https://github.com/organizations/shrincsnet/settings/installations/<id>`).
5. The orchestrator App isn't needed for this deploy (`enable_orchestrator = false`).

## 3. Pins (by PR), then build the artifacts

Three values must be settled by PR **before** packaging. The release must be built from a clean, merged commit
(a dirty tree gives a `-dirty` version).

### 3.1 Litestream checksum

The packager refuses to build the host release unless the asset matches the Litestream checksum in
`infra/host/pins.json` (ADR 5011). The pin was set on 2026-12-10; v0.3.13 publishes no checksums, so it is a
trust-on-first-use (TOFU) pin. There is no checksums file to fetch: the release has none, and the comparison
below is the whole check. Moving to 0.5.x, which publishes checksums, is PROPOSED in ADR 0013. Re-download and
compare to confirm:

```sh
cd /dev/shm
curl -fsSLO https://github.com/benbjohnson/litestream/releases/download/v0.3.13/litestream-v0.3.13-linux-arm64.tar.gz
sha256sum litestream-v0.3.13-linux-arm64.tar.gz   # must equal 9585f5a5…2f59 in pins.json (8,828,938 bytes)
cd -
```

If the pin is ever changed: check that the asset name, version and URL in `pins.json` match the official release,
put the hex digest in `sha256`, and record the date and source in `verified`.

### 3.2 Sigstore trust roots for the site-deployer

The site-deployer rejects every deploy until `infra/lambdas/site-deployer/trusted-roots.json` holds the trust roots
(ADR 5050):

```sh
gh attestation trusted-root > /dev/shm/trusted-root.jsonl   # one JSON trusted root per line
jq -s '{roots: .}' /dev/shm/trusted-root.jsonl > infra/lambdas/site-deployer/trusted-roots.json
```

Then run `bun run test`: `infra/lambdas/test/site-deployer.test.ts` checks that the pinned file is well-formed
(each entry a Sigstore `TrustedRoot`; once non-empty, at least one CA and one transparency log). It no longer
expects the file to be empty.

### 3.3 apt package versions

The pins for `squid`, `sqlite3` and `zstd` (root variables `proxy_apt_packages` and `api_apt_packages`) must be
the versions currently in `noble-updates`/`noble-security`. The archive keeps only the newest version, and a stale pin
breaks the proxy, and with it SSM, secrets and the API. On any Ubuntu 24.04 arm64 machine or container, run
`apt-get update && apt-cache policy squid sqlite3 zstd`, and update the defaults by PR (or set them in the tfvars).
The defaults were set on 2026-12-10 from the ports.ubuntu.com arm64 indexes (`sqlite3` `3.45.1-1ubuntu2.12`,
`zstd` `1.5.5+dfsg2-2ubuntu0.1`, `squid` `6.14-0ubuntu0.24.04.5`); re-check them on the day of the plan.

### 3.4 Merge, check out, package

Open one infra PR with 3.1–3.3. **OWNER** reviews and merges it (CODEOWNERS on `infra/**`). Then:

```sh
git fetch origin && git checkout <merged commit on main>
git status --porcelain          # must be empty
bun run package:rust-api        # the Task API for the host, in a container (Docker, about five minutes)
bun run package -- --litestream /dev/shm/litestream-v0.3.13-linux-arm64.tar.gz
ls dist/lambda/                 # broker, dispatcher, edge-not-found, hygiene, mail-forwarder, merge-queue,
                                # orchestrator, reaper, reconciler, result-collector, site-deployer, sweeper,
                                # webhook-ingest (.zip) + manifest.json. The plan refuses if a needed zip is missing.
jq '.functions // . | length' dist/lambda/manifest.json
VERSION=$(jq -r .version dist/api-host/manifest.json)
SHA=$(cut -d' ' -f1 dist/api-host/api-host-$VERSION.tar.gz.sha256)
echo "$VERSION $SHA"
```

The packager also downloads the Bun 1.4.5 arm64 binary from the npm registry and checks it against the pinned
integrity. It refuses to continue on any mismatch.

## 4. Phase 1, part A: buckets and secret containers, then fill them

```sh
cd infra/envs/prod
cp staging.tfvars.example staging.tfvars     # gitignored; never commit it
```

Edit `staging.tfvars`:
- `account_id` (the default is the current account; use the dedicated member account if there is one), `alert_email`
  and `caa_iodef_email`;
- `api_release_version = "<VERSION>"` and `api_release_sha256 = "<SHA>"`;
- `github_login_client_id`, `bot_app_id` and `bot_installation_id` (the plan fails while any is empty);
- optionally `bot_sender_ids` (the bot user's numeric ID, `gh api users/shrincs-review-bot%5Bbot%5D --jq .id`) and
  `min_site_sha` (a rollback floor for the site-deployer).

Leave `vpc_origin_service_sg_id = ""` for now. Check that `site_hostnames = ["staging.shrincs.review"]` and
`launch = false`. Then:

```sh
tofu init -lockfile=readonly
tofu apply -var-file=staging.tfvars \
  -target=module.web_host.aws_s3_bucket.artifacts \
  -target=module.web_host.aws_secretsmanager_secret.host \
  -target=module.github_app_broker.aws_secretsmanager_secret.internal_hmac \
  -target=module.github_app_broker.aws_secretsmanager_secret.webhook
```

A targeted apply does not write root outputs to the state, so `tofu output` has nothing yet at this point. The names
are fixed by the modules (`name_prefix = "shrincs-review"`), so use them directly; `put-secret-value` accepts a name
as `--secret-id`. Check that every container exists:

```sh
ART=shrincs-review-artifacts-$ACCOUNT
aws s3api head-bucket --bucket "$ART"
aws s3 cp ../../../dist/api-host/api-host-$VERSION.tar.gz "s3://$ART/releases/api-host/$VERSION.tar.gz"
declare -A SECRET=(
  [internal-hmac]=shrincs-review/internal-hmac
  [github-webhook-secret]=shrincs-review/github-webhook-secret
  [github-client-secret]=shrincs-review/api-host/github-client-secret
  [address-hash-key]=shrincs-review/api-host/address-hash-key
  [bot-request-key]=shrincs-review/api-host/bot-request-key
)
for k in "${!SECRET[@]}"; do aws secretsmanager describe-secret --secret-id "${SECRET[$k]}" --query Name --output text; done
```

(After the full apply in step 5.1, `tofu output -json secret_containers` lists the same containers by ARN.)

Fill each container from tmpfs. Never pass a value on the command line:

```sh
umask 077
openssl rand -hex 32 | tr -d '\n' > /dev/shm/internal-hmac
openssl rand -hex 32 | tr -d '\n' > /dev/shm/address-hash-key
openssl rand -hex 32 | tr -d '\n' > /dev/shm/bot-request-key
for k in internal-hmac address-hash-key bot-request-key github-client-secret github-webhook-secret; do
  aws secretsmanager put-secret-value --secret-id "${SECRET[$k]}" --secret-string "file:///dev/shm/$k"
done
shred -u /dev/shm/internal-hmac /dev/shm/address-hash-key /dev/shm/bot-request-key /dev/shm/github-client-secret
# keep /dev/shm/github-webhook-secret and /dev/shm/bot.pem until step 5.4
```

## 5. Phase 1, part B: everything else

### 5.1 Plan, review, apply

```sh
tofu plan -var-file=staging.tfvars -out prod.plan
tofu show -no-color prod.plan > /dev/shm/prod-plan.txt
grep -nE 'aws_route53_record' /dev/shm/prod-plan.txt
```

Review the plan, and stop if any of these fails:
- No `aws_route53_record` has the name `shrincs.review` or `www.shrincs.review`. Only `staging`, `artifacts`, their
  CAA records and the ACM `_…` validation names appear.
- There is no `aws_route53_zone` resource (the zone is a data source).
- The API host has `associate_public_ip_address = false` and is in the private subnet. Its security group has no
  `0.0.0.0/0` ingress.
- No `module.runner_fleet` or `module.orchestrator` resources.

Paste the plan summary into the infra PR. **OWNER** approves. Then:

```sh
tofu apply prod.plan
```

The ACM certificate validates through DNS in the existing zone (5–30 minutes). CloudFront takes 10–20 minutes. Do
step 5.4 (key import) right after this apply. Until the bot key is imported, the scheduled Lambdas (merge-queue and
reconciler every 15 minutes, the sweeper hourly, the site-deployer every 5 minutes) fail on every run, and the Lambda
error alarms go to the alert address. **OWNER** Now confirm the SNS alarm subscription email.

### 5.2 Allow the CloudFront VPC origin into the API host

AWS creates the `CloudFront-VPCOrigins-Service-SG` group in the main VPC with the VPC origin. Add it to the tfvars,
then plan and apply again:

```sh
VPC=$(aws ec2 describe-instances --instance-ids "$(tofu output -raw api_host_instance_id)" --query 'Reservations[0].Instances[0].VpcId' --output text)
aws ec2 describe-security-groups --filters Name=group-name,Values=CloudFront-VPCOrigins-Service-SG Name=vpc-id,Values="$VPC" \
  --query 'SecurityGroups[0].GroupId' --output text
# put the ID in staging.tfvars: vpc_origin_service_sg_id = "sg-..."
tofu plan -var-file=staging.tfvars -out prod2.plan   # expect the ingress rule; KMS keys still pending import may show as drift
tofu apply prod2.plan                                # after OWNER approval
```

### 5.3 API host comes up

The host boots from stock Ubuntu 24.04 arm64. cloud-init masks `ssh.socket`/`ssh.service`, then runs
`/usr/local/sbin/shrincs-first-boot` (ADR 5070). It waits (up to 10 minutes) until the egress proxy actually
**allows** every host the boot needs (apt mirror, Secrets Manager, SSM; a squid `403` or a refused connection counts
as not ready), installs and verifies the pinned packages, fetches `releases/api-host/<VERSION>.tar.gz`, checks its
sha256 and runs `host/install.sh`. `install.sh` starts Litestream and both timers before the API, so a slow first API
start no longer leaves the timers off. If no Litestream replica exists yet, `install.sh` creates a new database.
Progress: `journalctl -t shrincs-boot`.

```sh
API=$(tofu output -raw api_host_instance_id)
aws ssm start-session --target "$API"
#   sudo cloud-init status --long          -> status: done
#   systemctl status shrincs-api litestream shrincs-snapshot.timer shrincs-export.timer
#   curl -s localhost:8080/healthz
#   exit
```

If `cloud-init status` shows `error`, the first-boot script printed a `FAILED` summary naming the steps (for
example a stale apt pin, step 3.3). Fix the cause, then re-run the whole first boot in the session; every step is
safe to repeat:

```sh
sudo /usr/local/sbin/shrincs-first-boot <VERSION> <SHA>
sudo /usr/local/sbin/shrincs-check-no-ssh            # OK: nothing listens on :22, ssh units masked
```

### 5.4 Keys first, then the webhook

1. **OWNER + operator** Import the bot private key (`/dev/shm/bot.pem`, from the manifest conversion) into its KMS
   key (`tofu output app_key_ids`), following `infra/docs/runbooks/key-rotation.md` steps 3–4. Then
   `shred -u /dev/shm/bot.pem`. The owner deletes any downloaded copy.
2. Check that a broker mints a token. Only the token's expiry and permissions are printed, never the token:
   ```sh
   aws lambda invoke --function-name shrincs-review-broker-hygiene --payload '{"action":"token"}' \
     --cli-binary-format raw-in-base64-out /dev/shm/t.json >/dev/null
   jq '{expires_at, permissions}' /dev/shm/t.json; shred -u /dev/shm/t.json
   ```
3. Read the webhook URL. It is deliberately not a tofu output, and it never goes into the repo or a public PR:
   `aws lambda get-function-url-config --function-name shrincs-review-webhook-ingest --query FunctionUrl --output text`.
4. **OWNER** In the bot App settings (General → Webhook): paste that URL into **Webhook URL** and tick **Active**.
   Nothing else: GitHub generated the webhook secret when the App was created from the manifest, and that value is
   already in Secrets Manager (step 4). Don't type a new secret, or the signatures stop matching. The "Active"
   checkbox can't be set through the API, so this step stays manual. Then `shred -u /dev/shm/github-webhook-secret`.
   Check "Recent deliveries" for a `200` on the ping (redeliver it if the ping was sent while inactive).

## 6. Site: build, attest, deploy

### 6.1 Repository variables (OWNER, repo Settings → Variables → Actions)

| Variable | Value |
|---|---|
| `SITE_ORIGIN` | `https://staging.shrincs.review` |
| `CONTENT_REPO`, `PLATFORM_REPO` | `shrincsnet/shrincs.review` |
| `API_SNAPSHOT_URL` | `https://staging.shrincs.review/api/v1/snapshot` (production after launch: `https://shrincs.review/api/v1/snapshot`) |

No secrets and no cloud credentials are configured in GitHub (03 §2.3 D).

### 6.2 Publish and deploy

1. **OWNER** Push or merge a commit to `main`, or run the `site` workflow (`workflow_dispatch`, `main` only).
   `site.yml` builds with a read-only token, and `site-publish` attests `site.tgz` and updates the `site-current`
   release.
2. The `site-deployer` Lambda runs every 5 minutes, and also when webhook-ingest sees the completed `site` workflow.
   It verifies the attestation (workflow `.github/workflows/site.yml`, `refs/heads/main`, repo `$REPO`), checks that
   the SHA is ahead (or the same SHA with a new digest), syncs `site/` and invalidates the HTML paths. Watch it with
   `aws logs tail /aws/lambda/shrincs-review-site-deployer --follow`. Expect `site-deployer.deployed`.
3. Cross-check the attestation independently: `gh release download site-current -R $REPO -p site.tgz -D /dev/shm &&
   gh attestation verify /dev/shm/site.tgz -R $REPO`.

**Fallback (operator only, skips attestation):** if the deployer can't run yet (no Enterprise Cloud attestations
while private, bot not installed, or roots not pinned), deploy from your checkout of the merged commit by hand:

```sh
scripts/site/deploy-manual.sh --bucket "$(cd infra/envs/prod && tofu output -raw site_bucket)" \
  --distribution "$(cd infra/envs/prod && tofu output -raw distribution_id)" \
  --origin https://staging.shrincs.review
```

Record in the infra PR that this happened. The next attested `site-current` replaces it.

## 7. Verify (phase 1 and phase 2 exit criteria)

```sh
bun run smoke -- --base https://staging.shrincs.review
bun run smoke -- phase-exit --phase 1 --base https://staging.shrincs.review
bun run smoke -- phase-exit --phase 2 --base https://staging.shrincs.review --device-flow
```

Each command exits non-zero on any failure and prints a checklist of manual evidence. Capture that evidence into the
infra PR (`infra/evidence/phase-1/`, `phase-2/`). It includes:
- `dig +short staging.shrincs.review @1.1.1.1` (CloudFront) and the TLS certificate issuer (Amazon).
- `aws ssm start-session` works on the API host and the proxy. There is no port 22:
  `sudo /usr/local/sbin/shrincs-check-no-ssh` passes on both hosts (`ss -ltn` shows nothing on `:22`).
- `curl -sI https://staging.shrincs.review/nope-404` is `404` with `content-type: text/html` (the site's 404 page,
  not S3 XML). `bun run smoke` checks it too.
- Before `main` exists, hygiene, sweeper and merge-queue log `<function>.base-missing` warnings and return cleanly.
  These are expected; there are no Lambda errors from them. They stop once `main` exists (`creating-main.md` step 11).
- The reconciler logs `reconciler.done` every 15 minutes, with `redeliver_refused`, `redeliver_failed` and `errors`
  counts, and both reconciler error alarms are `OK`.
- The API host role is denied `ec2:*`, `sqs:*` and `kms:*`:
  `aws iam simulate-principal-policy --policy-source-arn <api host role> --action-names ec2:RunInstances sqs:SendMessage kms:Sign`.
- Proxy, from the API host (`HTTPS_PROXY` from `/etc/shrincs/api.env`): `curl -x $HTTPS_PROXY -sI https://api.github.com`
  is allowed, and `curl -x $HTTPS_PROXY -sI https://example.com` is denied (403).
- Backups: objects appear under `backups/web-wal/` within a minute and under `backups/web-snapshots/` within 15
  minutes. Restore test: `infra/docs/runbooks/restore.md`.
- The data export appears at `https://staging.shrincs.review/data/api-manifest.json` within 15 minutes.
- The apex is unchanged: `dig +short shrincs.review` still returns the four Squarespace addresses, and
  `dig +short www.shrincs.review` returns `ext-sq.squarespace.com.`.
- Sign-in: the device flow works with a test account (`--device-flow` prints the steps).
- A test PR from a T0 account gets `shrincs-gate` failed with `no-lease`, and no intake page appears. While the repo
  is private, only collaborators can open PRs, so use a T0 test account added as a collaborator, or defer this
  check until after the public flip.
- `dig CAA staging.shrincs.review` shows only `amazon.com` (the apex has no CAA until launch).

## 8. Rollback and stop switches

- **Site:** the deployer refuses older commits by design, so to roll back, run `scripts/site/deploy-manual.sh` from a
  checkout of the older commit. Then fix forward on `main`.
- **API host:** `aws ssm send-command` with `sudo /usr/local/sbin/shrincs-install-release <old version> <old sha256>`.
- **Webhooks:** deactivate the bot App webhook. GitHub keeps the failed deliveries, and the reconciler redelivers them.
- **Everything:** `infra/docs/runbooks/kill-switches.md`. The apex and `www` were never touched, so DNS needs no rollback.

## 9. What this deploy deliberately leaves out

| Not deployed | Turn on when | How |
|---|---|---|
| Runner fleet (dispatcher, collector, reaper, job VMs) | A baked runner AMI passes `infra/tests/isolation` (phase 4) | `enable_runner_fleet = true`, `runner_ami_id` |
| Orchestrator | Bedrock model access is enabled, the orchestrator App exists, and a week of dry runs is clean (phase 5) | `enable_orchestrator = true`, `orchestrator_app_id`, `orchestrator_installation_id`; `ORCHESTRATOR_DRY_RUN` stays `true` at first |
| Apex and `www` | The launch checklist | `docs/runbooks/launch.md` |
| GitHub rulesets as code | Optional | `enable_github = true` with the offline admin App, or the manual checklist in `infra/modules/github/README.md` |

## Egress proxy replacement window

Any plan that **replaces** `module.egress_proxy.aws_instance.proxy` (its allow-list and boot script are in
`user_data`, `user_data_replace_on_change = true`) causes an egress outage for the private hosts.

- **Expected length:** up to **20 minutes**. Observed on production 2026-12-10: ~17 minutes, mostly
  `apt-get update`/`install` from `ports.ubuntu.com` (bootcmd waits up to 10 min for the archive, then the
  pinned `squid` install). Since `ckpt-15` the boot writes `/etc/apt/apt.conf.d/90shrincs-boot` (no translation,
  AppStream or command-not-found indexes; 5 retries, 30 s timeout per request), which should shorten the apt
  part; the gain is not yet measured. The pins are unchanged.
- **What stops:** the API host has no egress (GitHub, Secrets Manager, SES); the API keeps serving from its local
  database and Litestream keeps replicating (S3 gateway endpoint, not the proxy). **The private hosts (both
  dropped off on 2026-12-10) are unreachable through SSM** until squid is up, because their SSM agents connect
  through the proxy.
- **How to watch it:** `aws ec2 get-console-output --instance-id <new proxy> --latest --output text | tail -40`
  (look for `egress-proxy: squid started with the shrincs allow-list`), then `aws ssm describe-instance-information`
  until both hosts show `Online`.
- **Schedule it:** apply in a quiet hour; announce it on the status page if the API host's GitHub calls matter at
  that moment. If 25 minutes pass without the squid line, read the console output; a failed pin check leaves squid
  stopped on purpose (the pinned version may have left the archive: re-check the pins, step 3.3).

