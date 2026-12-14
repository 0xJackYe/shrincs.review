# modules/merge-train

The merge-train host (ADR 5098): record-only PRs are merged in batches by a host that pushes `main` directly, one
`--no-ff` merge commit per PR, so GitHub closes every PR as merged. GitHub's merge queue keeps platform and code PRs.
Exists only with `enable_merge_train = true`.

- **Host**: `m9g.large` (Graviton, 2 vCPU, 8 GiB, arm64; owner decision 2026-12-14, offered in all four us-east-1
  AZs), stock Ubuntu 24.04 arm64 (`local.ubuntu_ami`, the API host's image), 64 GiB encrypted gp3, IMDSv2 hop 1, no
  key pair, SSM only, in the **private** train subnet (`10.42.11.0/24`) with **no public IP** and **no ingress
  rule**. Egress: the egress proxy (`allowlist-train.txt`), the S3 and DynamoDB gateway endpoints, the resolver.
  Status-check auto-recover alarm (the root volume, and so the mirror, survives a recover). No DLM snapshots:
  the mirror and worktrees are rebuilt from GitHub, the state is in DynamoDB.
- **Boot**: the API host's steps and scripts (`../web-host/boot/`, ADR 5070 and 5071): ssh masked, wait for egress,
  pinned apt packages (`git` for `merge-tree --write-tree`, `nftables` for the checker's network rule), proxy
  environment for systemd and the SSM agent, then `shrincs-install-release <version> <sha256>` from
  `releases/merge-train/` (contract and units: [`infra/train-host/README.md`](../../train-host/README.md)). The
  instance ignores later `user_data` and AMI changes; upgrades go over SSM Run Command.
- **Events**: SQS `merge-train-events` (SSE, 1 day, 20-second long poll) with a dead-letter queue after 5 receives.
  `webhook-ingest` sends PR, review, check, merge-group and push events to it (`TRAIN_QUEUE_URL`). They are wake-ups:
  the train re-reads GitHub before acting, and scans every 60 seconds for anything lost. A message in the
  dead-letter queue raises an alarm on the alerts topic.
- **State**: DynamoDB `shrincs-review-merge-train` (`pk`/`sk`, on demand, TTL `expires_at`, no PITR): the
  single-writer lock, per-PR states and batch history. The status API (`/api/v1/merge-train/*`) gets read access in
  its own change.
- **IAM role**: the custom SSM agent policy (as the API host), its log group, `GetObject` on
  `releases/merge-train/*`, receive/delete on its queue, item reads and writes on its table, and
  `lambda:InvokeFunction` on `broker-train` and on `hygiene` (the `train.verdict` merge-group gate; hygiene's resource
  policy allows this role only while the switch is on). No EC2, KMS or Secrets Manager rights: the host holds no key and
  reads no secret. broker-train's scope is fixed in `modules/github-app-broker`: read-only in `dry-run`, contents and
  pull requests write only in `live`.

Implements: 03 §2.1 principles 2 and 5, §2.3 C (Network), §2.3 D (Apps, "Where private keys live"), §3.3. Threats:
T-08, T-19, T-20, and the merge-train entries in `THREAT-MODEL.md`.

Notes:
- `mode` is also written to `/etc/shrincs/train.env` at first boot. The instance ignores later user data, so the
  move to `live` is applied in place over SSM after the broker's scope changes (train-host README).
- A release must exist before the switch is turned on: the instance refuses an empty
  `merge_train_release_version` or `merge_train_release_sha256`.
