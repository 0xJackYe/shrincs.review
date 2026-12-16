# images/web (placeholder: no baked image)

Owner decision (session 2, ADR 5001): the API host and the egress proxy boot **stock Ubuntu 24.04 LTS arm64** from Canonical (owner `099720109477`), found by `data.aws_ami.ubuntu` in `envs/prod` or set with `ubuntu_ami_id`. Nothing is baked for them. Everything host-specific comes from cloud-init (`modules/web-host/cloud-init.yaml.tftpl`, `modules/egress-proxy/cloud-init.yaml.tftpl`) and from the API host release artifact.

**API host release artifact contract** (built by another work package, uploaded by the operator):
- Built as `dist/api-host/api-host-<version>.tar.gz` (see [`infra/host/README.md`](../../host/README.md)), uploaded to `s3://<artifacts bucket>/releases/api-host/<version>.tar.gz`; its sha256 is the root variable `api_release_sha256`.
- Contents: `api-host-<version>/` with `host/install.sh` (idempotent, run as root, validates `/etc/shrincs/api.env`, installs itself to `/opt/shrincs/releases/<version>`), the systemd units, the Litestream config, bun for linux-arm64 and the Task API (`bin/shrincs-api`).
- `api.env` follows the `infra/host/README.md` contract; the API listens on `API_PORT` (default 8080) on `0.0.0.0` and CloudFront reaches it over HTTP through the VPC origin.
- Secret values are fetched at service start from Secrets Manager (`SECRET_ARNS`) through the egress proxy (`HTTPS_PROXY`); S3 is reached directly through the gateway endpoint (`NO_PROXY`).
- The 15-minute `VACUUM INTO` snapshots go to `backups/web-snapshots/` with a 30-day Governance Object Lock; the exports go to `s3://<site bucket>/data/api/`, then `data/api-manifest.json`.

`manifest.json` lists these inputs.
