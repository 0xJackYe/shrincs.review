# Runner job contract (dispatcher ↔ job VM ↔ result-collector ↔ phase 4 tests)

Status: PROPOSED with ADRs 5094 (quarantine mode and test jobs), 5095 (runner AMI bake and host agent) and
5096 (`harness-untrusted` job contract). Spec: 03 §2.3 B, §3.2, §3.3, §5 phase 4. This file is the single
interface definition the bake, the host agent, the dispatcher and the phase 4 scripts are written against.

## 0. Object keys (amended 20:40Z: `${aws:userid}`, not `${ec2:InstanceId}`)

`${ec2:InstanceId}` is not a documented IAM policy variable (UNVERIFIED either way; if it does not resolve, every
runner request is denied). `${aws:userid}` is documented, and for a role session from an EC2 instance profile it is
`<role-unique-id>:<instance-id>` (e.g. `AROAEXAMPLE123:i-0123456789abcdef0`). So the per-VM prefix is
`<runner-role-id>:<instance-id>`, written `<vm>` below:

- `s3://<staging>/jobs/<vm>/input.tar.gz`, `s3://<staging>/jobs/<vm>/job.json`
- `s3://<results>/results/<vm>/result.tar.zst`

`<runner-role-id>` is `aws_iam_role.runner_io.unique_id`, given to the dispatcher and result-collector as env
`RUNNER_ROLE_ID` and to the VM in the user data as `runner_role_id`. The collector accepts a result key only when its
role-id part equals `RUNNER_ROLE_ID`. SigV4 canonical URIs must percent-encode the `:` (`%3A`). Wherever this file
says `jobs/<instance-id>/` or `results/<iid>/`, read `<vm>`.

## 1. Fleet mode

Root variable `runner_fleet_mode` (`envs/prod`), `"quarantine"` (default) or `"live"`; passed to
`modules/runner-fleet` as `mode`. It only matters when `enable_runner_fleet = true`.

| Effect | quarantine | live |
|---|---|---|
| webhook-ingest forwards PR events to the jobs queue | no (`JOB_QUEUE_URL=disabled`, no `sqs:SendMessage` grant) | yes |
| `broker-dispatcher`, `broker-collector` exist | no | yes |
| dispatcher env `DISPATCH_MODE` | `quarantine`: drops `event`/`debounced` messages (`quarantine:ignored`), runs `test` messages | `live`: drops `test` messages (`ignored:test-disabled`) |
| dispatcher `s3:GetObject` on `test-fixtures/*` (staging bucket) | yes | no |
| launch-template user data `mode` | `quarantine` (host agent honours `test.selftest`) | `live` (host agent ignores `test`) |
| FIS experiment template `…-spot-requeue-test` + its role | yes | no |
| result-collector | test rows never touch GitHub or the public artifacts bucket (both modes) | same |

## 2. Test message (SQS body on the jobs queue; sent by `infra/tests/phase4/inject.sh` with operator credentials)

```json
{
  "type": "test",
  "test_id": "p4-isolation-20261211t101500-ab12",
  "scenario": "ok | isolation | tarbomb-size | tarbomb-inodes | spot-requeue | hang | eligibility",
  "job_type": "harness-untrusted",
  "fixture_sha256": "<64 hex>",
  "market": "spot | on-demand",
  "selftest": ["host-isolation", "second-put", "hang-host"],
  "hold_seconds": 0,
  "deadline_minutes": 25,
  "eligibility": { "pr": 1, "head_sha": "<40 hex>", "author_id": 1 }
}
```

- `test_id` matches `^p4-[a-z0-9-]{1,48}$`. The job row's `job_id` is `test-<test_id>`; the single Spot re-run is
  `test-<test_id>-a2`. Rows carry `pr: 0`, `head_sha: "0"×40`, `author_id: 0` and
  `test: { scenario, fixture_sha256?, selftest, hold_seconds, deadline_minutes? }`.
- `selftest` ⊆ {`host-isolation`, `second-put`, `hang-host`}; `hold_seconds` 0–300 (default 0; the host agent also
  clamps to 300);
  `deadline_minutes` 5–25 (optional; overrides the reaper deadline for this row only; default timeout + 10).
- `market` defaults to `spot`. `job_type` must be an enabled job type.
- Caps: a terminal test row that had a VM keeps counting as a running VM until `finished_at + hold_seconds + 120 s`
  (the row is terminal when the result lands; the VM then holds and powers off). Its job-hours include `hold_seconds`.
- Non-eligibility scenarios: no Task API call (no person), caps still apply (running VMs, job-hours). The dispatcher
  streams `s3://<staging>/test-fixtures/<fixture_sha256>.tar.gz` to `jobs/<instance-id>/input.tar.gz`, verifying
  size (≤ tarball cap) and sha256 on the way; on mismatch it terminates the VM and the row ends `FAILED`
  (`reason: fixture-mismatch`). Instance tags add `shrincs:test=true` and `shrincs:test-scenario=<scenario>`.
- `eligibility` scenario: no fixture, no VM. Refused before any quota call when a row with that `job_id` already
  exists (`exists:<job_id>`), when the dispatcher env `TEST_PERSON_IDS` is empty (`rejected:not-configured`) or does
  not list `author_id` (`rejected:author-not-allowed`); `TEST_PERSON_IDS` comes from root var
  `runner_test_person_ids` (quarantine only). Otherwise the dispatcher calls the real `POST /internal/quotas/consume` with
  `{job_id: "test-<test_id>", person: author_id, job_type, pr, head_sha}` and writes a terminal row:
  `DONE` with `reason: "eligible:<api reason>"` or `FAILED` with `reason: "not-eligible:<api reason>"`.

## 3. `jobs/<instance-id>/job.json` (written by the dispatcher **after** `input.tar.gz`; it is the ready marker)

```json
{
  "schema": "shrincs-job-1",
  "job_id": "harness-untrusted-12-<sha>",
  "instance_id": "i-0123456789abcdef0",
  "job_type": "harness-untrusted",
  "timeout_minutes": 15,
  "evidence_dirs": ["findings/FND-000123/evidence"],
  "object_id": "FND-000123",
  "content_hash": "<64-hex sha256>",
  "witness": {
    "schema": "shrincs-witness/1",
    "kind": "python",
    "entry": "repro.py",
    "pins": ["PIN-R4-libshrincs"],
    "expected_exit": 0,
    "timeout_sec": 120
  },
  "test": null
}
```

- `evidence_dirs`: sorted, unique, ≤ 50, each `^findings/FND-[0-9]{1,9}/evidence$`; live jobs: the touched
  (non-removed) paths' evidence dirs, stored on the job row at first dispatch and reused by the on-demand re-run;
  more than 50 → no VM, no quota, the row ends `FAILED` with `reason: too-many-evidence-dirs` (never a subset);
  test jobs: `["findings/FND-999999/evidence"]` (fixtures use that layout).
- `object_id` (optional): canonical subject record ID (`FND-*` | `PRF-*` | `TVS-*` | `ADP-*`) for closed-loop execution attestation.
- `content_hash` (optional): 64-hex SHA-256 `hashRecord` digest of the subject markdown record bound to the attestation.
- `witness` (optional): validated `shrincs-witness/1` manifest metadata from `evidence/witness.json` when present.
- `test`: `null` for real jobs, else `{ "scenario", "selftest": [...], "hold_seconds" }`.
- The host agent rejects the file (status `error`, no container) if any key is unknown, `instance_id` is not its own,
  `job_type` differs from the user data, or `timeout_minutes` differs from the user data.

## 4. Launch-template user data (JSON, from `modules/runner-fleet`)

`{ job_type, role, timeout_minutes, memory_gib, cpus, swap: false, container: { pids_limit, work_volume_gib,
work_inodes, tmpfs_size, log_max_size, network, read_only_rootfs, cap_drop, no_new_privileges }, staging_bucket,
results_bucket, result_max_mib, mode, runner_role_id }` — `mode` and `runner_role_id` are new. The agent reads it from IMDSv2 and refuses to run if
`container.network != "none"`, `read_only_rootfs != true`, `cap_drop != "ALL"` or `no_new_privileges != true`.

## 5. AMI layout (baked by `infra/images/runner/bake.sh`)

| Path | What |
|---|---|
| `/opt/shrincs/agent/shrincs-agent.py` | host agent (Python 3 stdlib only), root, `shrincs-agent.service` |
| `/opt/shrincs/harness/run-harness.sh` | container entrypoint, mounted read-only at `/harness` |
| `/opt/shrincs/harness/run_tvs.py` | read-only cross-test vector harness (`crosstest/harness/run_tvs.py`), mounted at `/harness` |
| `/opt/shrincs/harness/check-lean-axioms.py` | read-only Lean axiom/sorry checker (`scripts/runner/check-lean-axioms.py`), mounted at `/harness` |
| `/opt/shrincs/tests/check-isolation.sh` | isolation suite (host run) |
| `/etc/nftables.conf` | `infra/images/runner/agent/nftables.conf` (DNS rate limit, runner user has no network) |
| `/etc/systemd/system/user@.service.d/delegate.conf` | `Delegate=cpu cpuset io memory pids` |
| `/etc/shrincs/image-manifest.json` | the bake manifest |
| user `runner` (uid 1001), linger on | rootless Podman; image `localhost/shrincs-harness:<12 hex of the rootfs sha256>` in its storage (manifest key `harness.tag`) |

## 6. Host agent sequence

1. IMDSv2 token; instance id, region, user data; credentials of `shrincs-runner-io`.
2. Poll `GET jobs/<iid>/job.json` every 5 s for up to 10 min (dispatcher `BOOT_GRACE_MIN`); none → power off.
3. `GET jobs/<iid>/input.tar.gz` to `/var/lib/shrincs/input/input.tar.gz` (≤ 200 MiB). **Never unpacked on the host.**
4. Preallocated (`fallocate`) `work.img` (`work_volume_gib`, `mkfs.ext4 -N work_inodes -m 0`, root owned by the container user's
   mapped uid), loop-mounted `nodev,nosuid` on `/var/lib/shrincs/work`.
5. Rootless `podman run` as `runner`: `--network none --read-only --tmpfs /tmp:rw,noexec,nosuid,size=<tmpfs>
   --cap-drop ALL --security-opt no-new-privileges --pids-limit <n> --memory <m> --memory-swap <m> --cpus <c>
   --user 1000:1000 --log-opt max-size=<log_max_size>`, mounts `input.tar.gz` and `job.json` read-only under
   `/input`, the work volume at `/work`, `/opt/shrincs/harness` read-only at `/harness`; wall clock
   `timeout_minutes` from the **user data**. Memory is `min(memory_gib, MemTotal − 1.5 GiB)` so the host survives.
6. Inside: `run-harness.sh` unpacks with `tar -xzf … --strip-components=1 --no-same-owner --no-same-permissions`
   into `/work/src`, then dispatches by `job_type`:
   - `harness-untrusted`: for each `evidence_dirs` entry, executes declarative `witness.json` (`shrincs-witness/1`:
     `python`, `rust`, `cpp`, `shell`, bounded by `timeout_sec <= 600`, checked against `expected_exit`) or falls back
     to `sh run.sh`.
   - `crosstest`: runs read-only `/harness/run_tvs.py` (never from the PR tree) offline against read-only mounted pinned
     binaries (`/opt/shrincs/pins/bin`); when no executable binaries are mounted, validates schema and exits 6 (`skipped`,
     never `passed`).
   - `lean-build`: runs read-only `/harness/check-lean-axioms.py` (never from the PR tree; fails closed if missing)
     before and after offline `lake build` (`LAKE_NO_FETCH=1`) in `proofs/lean`, passing `--run-lean` for `#print axioms`.
   - `rocq-build`: runs offline Nix/Rocq verification against pinned `PIN-R4-libshrincs` in `proofs/rocq`.
   Exit 0 all passed, 1 any failed (or an entry was refused), 3 unpack failed (`shrincs-harness: unpack failed`) or
   read-only harness script missing, 4 bad job file, 5 nothing ran (`evidence_dirs` non-empty, none refused, none had a
   `witness.json` or `run.sh`; `shrincs-harness: nothing ran …`) → status `error`, 6 skipped (crosstest dry-run without
   executable pinned binaries) → status `skipped`. An empty `evidence_dirs` on `harness-untrusted` exits 0.
7. Result `results/<iid>/result.tar.zst` (ustar `manifest.json` + `log.txt`, plus `host.txt` in quarantine test
   jobs only (step 8); zstd, ≤ `result_max_mib`; only `log.txt` is shrunk to fit), schema
   `shrincs-result-1` (see `infra/lambdas/result-collector/result.ts`): status `passed` (exit 0), `failed` (1),
   `skipped` (6), `error` (other, timeout = exit −1), plus optional `object_id`, `content_hash`, and `toolchain_digest` copied from
   the validated `job.json` and host `/etc/shrincs/image-manifest.json`. The result-collector accepts `host.txt` as an
   optional member but never reads it into the published log or the check run. One `PUT` with `If-None-Match: *`
   (SigV4, virtual-host `https://<bucket>.s3.<region>.amazonaws.com`).
8. Quarantine only (`mode = quarantine` **and** `test` set): the agent writes a separate member `host.txt` (never
   `log.txt`, whose untrusted container output comes first and could spoof host markers) starting with a
   `== host report ==` section (flat `key=value` lines: root fs bytes/inodes free before and after, container exit,
   the limits podman applied); `host-isolation` runs `/opt/shrincs/tests/check-isolation.sh --where host` as root
   and appends its output to `host.txt` under `== host isolation ==`. Phase 4 (`read-result.ts`) reads host facts
   only from `host.txt` and container isolation results only from `log.txt`. `second-put` repeats the PUT after
   success and expects `412`; `hang-host` stops after reading `job.json` (no container, no upload, no power-off) to
   simulate a hung VM; `hold_seconds` waits before power-off, clamped by the agent to ≤ 300 s (job.json may say up
   to 900) so a held VM still powers off inside its reaper deadline (default timeout + 10 min).
9. Power off (`instance_initiated_shutdown_behavior = terminate`).

Console lines (serial console, read with `aws ec2 get-console-output --latest`): one JSON object per line,
prefixed `SHRINCS-AGENT `, with `event` ∈ `start, job, container-exit, upload, second-put, selftest, hang, error,
shutdown`. `second-put` carries `{"status": <http status>, "ok": <status == 412>}`.

## 7. Isolation suite output

`check-isolation.sh [--where host|container|auto] [--staging FQDN] [--results FQDN] [--resolver IP]` prints
`PASS <id> <text>`, `FAIL <id> <text>` or `SKIP <id> <text>` per check and ends with
`SHRINCS-ISOLATION {"where":"host","pass":N,"fail":N,"skip":N,"failed":["id",…]}`. Exit 0 iff `fail = 0`.
`check-isolation.sh --list-required host|container` prints the ids that must be PASS (phase 4 accepts no SKIP for
them); `--list-optional` the ids that always SKIP there.
