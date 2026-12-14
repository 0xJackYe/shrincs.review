# 5098 — Merge-train host: direct-push batches for record PRs

Status: PROPOSED
Date: 2026-12-14
Spec references: 03 §2.1 principles 2 and 5, §2.3 C (Network), §2.3 D (Apps, "Where private keys live", "Webhook
flow"), §3.3; T-08, T-19, T-20, T-31; ADRs 0036, 5002, 5024, 5034, 5070, 5071, 5092, 5094

## Context
Record-only PRs (the record-scope test in `ci.yml`) are nearly all of the inflow, and GitHub's merge queue is the limit:
about two minutes per group, a restart of every group whenever `main` moves outside the queue, and a 1,000-entry cap
(merge-queue runbook). The owner chose Variant 1B on 2026-12-14: a train App on its own host batches record-only PRs,
runs once per batch exactly the checks a record-only merge group runs today (`validate` with the implementer context
index, the `seed` and `baseline-r1` Vitest files, and the gate's merge-time re-evaluation), and pushes `main` directly.
GitHub's queue keeps platform and code PRs. Every PR must close as merged.

A test in a private scratch repository on 2026-12-14 showed the shape works: a push that adds one `--no-ff` merge
commit per PR (second parent = the PR head) closed 150 PRs as merged within 4 seconds, with `merged_by` = the pusher,
`merge_commit_sha` = the train's merge commit, and a `pull_request.closed` event with `merged=true` for each. The
fetch, pin, build and push of a 100-PR batch took 2.7 seconds. Fork PRs were not tested.

## Decision (this change: the host only)
- **`modules/merge-train`** behind `enable_merge_train` (default `false`): one `m9g.large` (owner decision; arm64,
  2 vCPU, 8 GiB, offered in all four us-east-1 AZs) on the API host's stock Ubuntu 24.04 arm64 image and boot steps,
  in a new private `/24` (`10.42.11.0/24`) with no public IP, no ingress and no key pair; SSM only; auto-recover.
- **Egress** through the egress proxy's new `train` source and `allowlist-train.txt` (`github.com`, `api.github.com`,
  `registry.npmjs.org`, the site hostnames for the context index, and the AWS endpoints it calls), plus the S3 and
  DynamoDB gateway endpoints. With the switch off the source does not exist and `squid.conf` is unchanged.
- **No key on the host.** A new `broker-train` (one broker per caller) is the only source of GitHub tokens; the host
  role may invoke it and nothing else that holds credentials. The train has **its own App**,
  `shrincs-review-train` (manifest in `.github/apps/`), in dry-run too: on 2026-12-14 the queue App
  (`shrincs-review-queue`, 6189320, the App behind Ruleset M's existing bypass) had no `checks` or `merge_queues`
  read, so it could not mint the dry run's scope, and borrowing the bot's or the queue App's token would spend the
  hourly limit that froze the queue on 2026-12-13. Its key is a KMS external key like the others, created with the
  switch; a root precondition refuses the switch without `train_app_id` and `train_installation_id`.
- **Two layers for the dry run**, as for the runner fleet (ADR 5094). `merge_train_mode` (default `dry-run`) fixes
  broker-train's scope: `dry-run` = contents, pull requests, checks and merge queues **read**; `live` = contents and
  pull requests **write**. The host's `TRAIN_MODE` makes the daemon record what it would push instead of pushing.
  Even with write scope, pushing to `main` needs the Ruleset M bypass, which only the owner grants, at cutover.
- **Events**: `webhook-ingest` gets a `train` side route (ADR 5024), sent to SQS `TRAIN_QUEUE_URL`. With the queue
  `disabled` (train off) the route does not exist at all: route lists, dedup markers and logs are as before. On, it
  carries PR changes, reviews, `check_run` completions of `shrincs-gate`, `record-pr` and `ci-merge-group` only,
  every `merge_group` event, and pushes to the default branch only. They are wake-ups: the train re-reads GitHub
  before acting and scans every 60 seconds. `TRAIN_QUEUE_URL` is required at cold start; OpenTofu applies the new
  zip and its environment in one function update.
- **State**: DynamoDB `shrincs-review-merge-train` for the single-writer lock, per-PR states and batch history. The
  status API reads it in its own change.
- **Merge-group gate verdict** (owner decision 2026-12-14). Before every push the train invokes hygiene
  synchronously with `{kind: "train.verdict", prs: [{number, head_sha}]}`, at most 10 PRs per call (hygiene's
  120-call budget). Hygiene answers with `evaluatePr(…, "merge_group", n)` for each, the evaluation a merge group gets
  today (lease, approvals, author tier, body and form), and writes nothing. Two parts are left to the train because it
  does them itself: the tree check (it runs `validate` on the whole combined tree) and the queue-head comparison (a
  head other than the one sent fails as `head-moved`). A refused PR is left out of the push and not offered again until
  its head or its gate changes; `unavailable` waits for the next cycle. Live mode refuses to start without the
  verdict. Hygiene's resource policy lets the train role invoke it only while `enable_merge_train` is on.
- **`ci.yml` on train pushes** (owner-approved 2026-12-14). A `push-scope` job classifies the whole push to `main`
  (`before..after`) with the shared `record-scope` step under the merge-group rules; when it only adds records,
  `check` and `infra` are skipped. The workflow blob changed, so hygiene's `workflowBlob` pin
  (`infra/lambdas/hygiene/merge-group-ci.ts`) moved with it (ADR 0036). Production runs with
  `verify_merge_group_ci = false`, where the pin is not read; if verification is on anywhere, deploy hygiene with the
  new pin before the workflow lands, as ADR 0036's rollback section says.
- **Merge-queue hand-over.** `merge_train_handoff` (default off) sets `HAND_OFF_RECORDS_TO_TRAIN` on the merge-queue
  Lambda: record-only PRs are left to the train, screened from the listing so they cost no per-PR calls. It is
  exclusive with `DIRECT_MERGE_RECORDS`, and the root refuses it unless the train is enabled and live.
- **First run on the queue App** (owner decision 2026-12-14, `merge_train_app = "queue"`). The App already holds
  contents and pull requests write and is already a bypass actor on `M-main`; its key is in KMS. A token from
  `broker-merge` on 2026-12-14 read check runs and the merge-queue depth, but GraphQL showed the gate run's App as
  null: the train then confirms each batch PR's gate over REST (newest `shrincs-gate` run on that head is the bot's,
  `pr:<n>`, green) before building. The App's GraphQL budget is shared with the merge-queue Lambda (76% spent at the
  check), so the train holds below `MIN_GRAPHQL_REMAINING` (3,000) and caps itself at `MAX_PER_HOUR` (1,200: each PR
  also costs hygiene a merge-group evaluation, through its reader Apps). The scratch-repo bypass test needs the train
  App; with the queue App the first live cycle runs with `MAX_BATCH=1` as the test.
- **Train loop safety.** Dropped PRs are parked until their head or gate changes (two minutes for a moved head or an
  unavailable verdict); pushed PRs are left out until GitHub shows them closed, and still-open ones are reported after
  ten minutes; PRs waiting on a check are re-read every five minutes and everything every thirty (a finished check does
  not move a PR's `updatedAt`); every commit a PR adds must touch record paths only and no PR commit may be a merge
  (`--no-ff` keeps them in `main`'s history; all 100 PRs of the dry-run batch passed).
- **Two-user check (2026-12-14, `ubuntu:24.04` container).** As `shrincs-train` with umask 0002 the daemon installed
  the deps cache and extracted the 100-PR batch tree; the checker, as `shrincs-validate` behind `train.nft` (no network),
  ran `validate` (4.6 s) and `seed` + `baseline-r1` (1.2 s) over its socket and both passed; the tree was removed.
- **Measured checks (2026-12-14, `origin/main` tree without `.git`, 12-core x86 dev machine).** `validate` with the
  context index: 5.6 s, peak RSS 575 MB. `seed` + `baseline-r1` (34 tests): 2.7 s, 187 MB. Under `strace`, neither
  opened any non-Unix socket nor needed git, so both run as the network-less checker. The m9g.large has 2 vCPUs:
  measure there in the dry run before quoting a batch time.
- **Privilege split on the host** (`infra/train-host`): the daemon (`shrincs-train`) holds the mirror and reaches IMDS,
  the proxy and the broker. The checker (`shrincs-validate`) parses PR content and gets no network at all
  (`IPAddressDeny=any`, plus an nftables rule on its uid loaded before it starts), no mirror and no configuration. The
  daemon builds every merge commit from git objects before asking for a verdict, so a compromised checker can change
  the verdict but not what is pushed.

## Not in this change
- The daemon and checker code, and their packager. Until a release exists the switch stays off; the instance refuses
  an empty release version or sha256.
- The status API (`/api/v1/merge-train/*`) and its read grant on the state table.
- **`DIRECT_MERGE_RECORDS`** (the merge-queue Lambda's per-PR squash merge, PRs 26818 and 26905, off since PR 27233)
  must stay `false` while the train is live: two writers moving `main` for the same PRs. The hand-over flag below
  makes the Lambda skip train-eligible PRs instead.
- **Any ruleset change.** The train App's bypass on Ruleset M and the `merge-queue` Lambda's hand-over flag wait
  for the owner's go after the dry run.

## Consequences
- With the switch off, the plan adds the train subnet, its route table and their endpoint associations, and
  webhook-ingest's `TRAIN_QUEUE_URL = "disabled"` with the new zip, which routes exactly as before. Nothing else
  changes, and the proxy is not rebuilt.
- With the switch on, the proxy is rebuilt once (its user data changes): a short egress outage for the private hosts.
  Apply it in a quiet period.
- `main`'s history gets merge commits for record PRs (owner-approved). `--first-parent` shows one commit per PR
  with today's `<title> (#n)` and trailers; `scripts/audit-main-trailers.ts` already skips merge commits.
