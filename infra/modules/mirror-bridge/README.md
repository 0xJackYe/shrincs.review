# `mirror-bridge` OpenTofu Module

Provisions the isolated AWS mediation layer (following 03 §2.3 D KMS broker and webhook isolation rules) between
`shrincs.review` and clean organizational mirror forks inside `shrincsnet/review-*` (see
[`config/mirrors.yaml`](../../../config/mirrors.yaml)).

## One-time owner onboarding checklist

1. **Create the Wave 1 clean mirror repositories** inside the `shrincsnet` organization:
   - `shrincsnet/review-bitcoin-dev`
   - `shrincsnet/review-bdk-dev`
   - `shrincsnet/review-rust-miniscript-dev`
   - `shrincsnet/review-libshrincs`
   - `shrincsnet/review-bdk-hashcover`
   - `shrincsnet/review-shrincs-bip`
   - `shrincsnet/review-aws-lc`
   - `shrincsnet/review-schnorr448`
   - `shrincsnet/review-libsecp521r1`
2. **Register the `shrincs-mirror-bot` GitHub App** using the manifest at
   [`.github/apps/shrincs-mirror-bot.json`](../../../.github/apps/shrincs-mirror-bot.json) (`metadata:R`, `contents:W`,
   `issues:W`, `pull_requests:W`; zero `administration`/`workflows`/`secrets`) and install it **only** on the clean
   mirror repositories above.
3. **Import credentials out-of-band** (never in Terraform state):
   - Import the App RSA-2048 private key into `aws_kms_external_key.mirror_app` (`alias/shrincs-review-mirror-github-app`).
   - Store the App webhook secret in Secrets Manager `shrincs-review/mirror-webhook-secret`.
4. **Enable the module** in `infra/envs/prod/` (`kms_key_imported = true`, `enabled = true`), run `tofu plan`, review,
   and apply.
