# GitHub App manifests (03 §2.3 D, Apps 0–2; 01 REQ-761)

These files are [GitHub App manifests](https://docs.github.com/en/apps/sharing-github-apps/registering-a-github-app-from-a-manifest).
Registering the Apps is an **owner action**. The org is `shrincsnet`. `scripts/test/workflows.test.ts` checks the
permissions and events against the table in 03 §2.3 D. The first deployment follows
`docs/runbooks/deploy-first-test.md` (step 2 registers the Apps; step 5.4 wires the webhook and keys).

| File | App | Permissions | Webhook | User sign-in |
|---|---|---|---|---|
| `shrincs-review-login.json` | App 0, sign-in only | none | none | yes: callback `https://<host>/auth/github/callback` |
| `shrincs-review-bot.json` | App 1, main automation | metadata R; contents, checks, pull requests, issues, discussions R&W; actions R; merge queues R; org members R | yes (shipped **inactive** with a placeholder URL) | **no** |
| `shrincs-review-orchestrator.json` | App 2, meta-orchestrator | metadata R; contents, pull requests, issues, discussions R&W | none | no |
| `shrincs-review-train.json` | Merge train (ADR 5098) | metadata R; contents, pull requests R&W; checks R; merge queues R. Write tokens only in `live` (broker-train); pushing to `main` also needs the Ruleset M bypass, an owner step at cutover | none (events come through the bot App's webhook) | no |
| `shrincs-mirror-bot.json` | Clean mirror bridge | metadata R; contents, issues, pull requests R&W (installed strictly on `shrincsnet/review-*` clean mirror forks only) | yes (shipped **inactive** with a placeholder URL; points to `mirror-webhook` Function URL) | **no** |

Each webhook event needs a permission: GitHub refuses a manifest whose `default_events` include an event that no
listed permission covers. The bot's `merge_group` event needs **Merge queues: Read** (manifest key
`merge_queues`; ADR 5090). `scripts/test/workflows.test.ts` holds the event → permission map and fails on any
uncovered event.

No App gets Administration, Workflows, Secrets or Environments. The optional `shrincs-review-admin` App (App 3)
has no manifest here: its key stays offline and it is created by hand only if the owner wants it.

## Placeholders

| Placeholder | Value |
|---|---|
| `SITE_HOST` | `staging.shrincs.review` for the first test deploy. At launch, add `https://shrincs.review/auth/github/callback` (and `www` if it serves sign-in) to the login App's callback URLs in its settings page; a manifest only seeds the first values |
| bot `hook_attributes` | Shipped as `{"url": "https://example.invalid/", "active": false}`: the `webhook-ingest` function URL does not exist until the first apply. Set the real URL and activate the webhook later (runbook step 5.4). The URL comes from `aws lambda get-function-url-config --function-name shrincs-review-webhook-ingest --query FunctionUrl --output text`; it is not a tofu output and never goes into the repo |
| `redirect_url` | Where GitHub sends the one-time `code` after you create the App. `http://127.0.0.1:8765/app-created` needs no server: the browser shows a connection error and you copy `code=` from the address bar. Do **not** point it at a public host, because the code can be exchanged for the App's private key and secrets. (Verified on 2026-12-10: GitHub accepted the loopback `http` redirect during the staging registration.) |

## Registering an App (repeat per file)

1. On your own workstation (no coding agent in the session), copy the manifest and replace `SITE_HOST`.
2. Save this page locally as `register.html`, paste the manifest JSON into the `value` attribute (HTML-escape the
   quotes), open it in a browser signed in as an org owner, and press the button:

   ```html
   <form action="https://github.com/organizations/shrincsnet/settings/apps/new?state=RANDOM" method="post">
     <input type="hidden" name="manifest" value="…manifest JSON…">
     <button type="submit">Create GitHub App</button>
   </form>
   ```
3. GitHub shows the App settings it will create. Check them against the table above, then confirm.
4. Copy `code` (and check that `state` matches) from the redirect URL. Within one hour, on the admin box, exchange
   it. Each App's conversion goes to **its own file** on tmpfs, created under `umask 077`:

   ```sh
   umask 077
   curl -fsS -X POST https://api.github.com/app-manifests/<login-code>/conversions > /dev/shm/app-login.json
   curl -fsS -X POST https://api.github.com/app-manifests/<bot-code>/conversions   > /dev/shm/app-bot.json
   ```
5. Extract what later steps need, still under `umask 077` (no trailing newlines in the secrets):

   ```sh
   umask 077
   jq -j .client_secret  /dev/shm/app-login.json > /dev/shm/github-client-secret
   jq -j .webhook_secret /dev/shm/app-bot.json   > /dev/shm/github-webhook-secret
   jq -r .pem            /dev/shm/app-bot.json   > /dev/shm/bot.pem
   jq '{id, slug, client_id}' /dev/shm/app-login.json /dev/shm/app-bot.json   # non-secret IDs to note
   ```

   **Keep these files until `docs/runbooks/deploy-first-test.md` step 5.4.** At registration time the KMS keys and
   the Secrets Manager containers don't exist yet (step 4 fills the secrets; step 5.4 imports the key).
   - `bot.pem`: this is the bot's key for the **first KMS import** (step 5.4, `infra/docs/runbooks/key-rotation.md`
     steps 2–4). Use this pem; do not generate a second key on github.com for the first import.
   - `github-webhook-secret`: the Secrets Manager secret read by `webhook-ingest`, and the App's webhook secret.
   - `github-client-secret` (+ the login `client_id`): the API host's `GITHUB_CLIENT_SECRET` / `GITHUB_CLIENT_ID`.
   - The login App's pem is not needed; delete that key on github.com.
   After step 5.4: `shred -u /dev/shm/app-login.json /dev/shm/app-bot.json /dev/shm/*.pem` and the remaining files.
6. Finish the settings the manifest format can't express, on the App's settings page:
   - **login:** enable **Device flow**; keep **Expire user authorization tokens** on; make sure the webhook is
     inactive.
   - **bot:** device flow off; no callback URL; webhook stays inactive until step 5.4. `installation` and
     `installation_repositories` events are delivered to every App with an active webhook, so they are not listed
     in `default_events` (UNVERIFIED against the current GitHub UI; tick them there if they are offered).
   - **orchestrator:** webhook inactive; device flow off.
7. Install: **bot** and **orchestrator** on `shrincsnet/shrincs.review` only (select repositories, not "All").
   The login App needs no installation.

## Adding Merge queues to an already registered bot (OWNER)

The first registration dropped `merge_group` because the manifest lacked the permission. Fix the live App by
hand; a manifest is only read at creation:

1. **OWNER** `https://github.com/organizations/shrincsnet/settings/apps/shrincs-review-bot/permissions` (org
   Settings → Developer settings → GitHub Apps → `shrincs-review-bot` → **Permissions & events**).
2. **Repository permissions → Merge queues: Read-only.** Leave every other permission as it is.
3. **Subscribe to events:** tick **Merge group** (it is offered only after step 2). **Save changes.**
4. **OWNER** (as an org owner, the installation owner) open the installation:
   `https://github.com/organizations/shrincsnet/settings/installations` → `shrincs-review-bot` → **Configure**.
   GitHub shows "shrincs-review-bot is requesting updated permissions"; **Review request** → **Accept new
   permissions**. Until this is accepted, installation tokens keep the old permissions and no `merge_group`
   deliveries arrive.
5. Check: `gh api /orgs/shrincsnet/installations --jq '.installations[] | select(.app_slug=="shrincs-review-bot") | {permissions, events}'`
   shows `"merge_queues": "read"` and `"merge_group"` in `events`.

## Pull request review events reach hygiene (OPERATOR check)

`hygiene` re-runs `shrincs-gate` on `pull_request_review.submitted` and `.dismissed` (a maintainer approval clears
`platform-approval-required` without a manual re-sync). `shrincs-review-bot.json` already lists
`pull_request_review` in `default_events`, but a manifest is only read at creation, so check the live App:

1. `gh api /orgs/shrincsnet/installations --jq '.installations[] | select(.app_slug=="shrincs-review-bot") | .events'`
   must include `"pull_request_review"`.
2. If it doesn't: App settings → **Permissions & events** → **Subscribe to events** → tick **Pull request review**
   (needs Pull requests: Read or more, which the bot has) → **Save changes**. No new permission, so no installation
   re-approval is needed.
3. After the next approval on a PR: the bot's recent deliveries show a `pull_request_review` delivery with 202, and
   `aws logs filter-log-events --log-group-name /aws/lambda/shrincs-review-hygiene --filter-pattern '"pull_request_review.submitted"'`
   shows `hygiene.done` with `evaluated: [<n>]`.

## Artifact Attestations need GitHub Enterprise Cloud while the repo is private

`site.yml`'s `site-publish` job creates a GitHub Artifact Attestation. On a **private** repository that only works
when the org is on GitHub Enterprise Cloud (03 §2.3 A/D assume it is). Without it, `site-publish` fails before the
public flip, and the operator-only fallback `scripts/site/deploy-manual.sh` (no attestation) is the way to update
the staging site until the repo is public or the plan changes.
