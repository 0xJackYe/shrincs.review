# Runbook: GitHub App key import and rotation (03 §2.3 D "Where private keys live")

Use the admin box in an MFA-backed SSO session, with **no coding agent in the shell**.

**First import, or a rotation:**
1. If rotating, add `"bot-2" = { app = "bot" }` to `app_keys` (`modules/github-app-broker`), then plan and apply. Leave `active_keys` alone for now. The new key starts in the `PendingImport` state.
2. The owner generates a new private key on github.com and copies it over SSM to `/dev/shm/app.pem` (mode 0600). It must never touch the unencrypted EBS disk.
3. Fetch the import parameters with `aws kms get-parameters-for-import --key-id <id> --wrapping-algorithm RSA_AES_KEY_WRAP_SHA_256 --wrapping-key-spec RSA_4096`. Convert the PEM to PKCS#8 DER in `/dev/shm`, wrap it, and run `aws kms import-key-material ... --expiration-model KEY_MATERIAL_DOES_NOT_EXPIRE`. UNVERIFIED: the exact wrapping options for asymmetric import should be checked against the AWS documentation at the time.
4. Delete everything in `/dev/shm`, and confirm the downloaded file has been deleted on the owner's machine.
5. Set `active_keys.bot = "bot-2"`, then plan and apply. This switches the alias.
6. Check that a broker mints a token, for example by having the dispatcher fetch a tarball.
7. Delete the old key on GitHub, then remove `bot-1` from `app_keys` and apply. This schedules the KMS key for deletion.

**Asymmetric import, as run on 2026-12-13 for `queue-1`** (everything in `/dev/shm`):
`openssl pkcs8 -topk8 -nocrypt -outform DER` on the PEM; `openssl rand 32` for an AES key; wrap the DER with `openssl enc -id-aes256-wrap-pad -iv A65959A6`; wrap the AES key with `openssl pkeyutl -encrypt -pubin` and OAEP SHA-256 (`rsa_oaep_md` and `rsa_mgf1_md`) under the public key from `get-parameters-for-import`; concatenate wrapped AES key then wrapped key material; `import-key-material`. Compare `aws kms get-public-key` with `openssl rsa -pubout` before shredding the files.

**The queue App** (`shrincs-review-queue`): the `merge` broker signs with `queue-1` once `queue_app_id` and `queue_installation_id` are set. Import the key first, then set the IDs; with them empty the broker stays on the bot App.

**Other secrets** are refreshed with `aws secretsmanager put-secret-value` from the admin box:
- Webhook secret: set the new value on GitHub and in Secrets Manager at the same moment. Expect failed deliveries in between; the reconciler redelivers them.
- `/internal/events` HMAC key: update Secrets Manager and the web host's copy together.
- LLM keys: rotate at the provider, then update the secret.

**Compromise of the admin box** counts as compromise of the Apps (03 §2.3 D step 2). Revoke every App key on GitHub first, then rotate.

Rehearse this quarterly (phase 6).
