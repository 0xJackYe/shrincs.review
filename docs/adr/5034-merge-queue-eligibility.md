# 5034 — merge-queue eligibility and API calls

Status: PROPOSED
Date: 2026-12-10
Spec references: 01 REQ-751, REQ-752, REQ-753, REQ-755, REQ-762, REQ-564; 03 §2.3 D step 6, §3.2 (merge-queue row), T-31

## Context
The spec says merge-queue adds PRs "whose required checks pass" to GitHub's merge queue and never merges
platform PRs (REQ-753), while REQ-755 says CODEOWNERS-approved `baseline/` PRs are enqueued. GitHub REST has no
merge-queue endpoint.

## Decision
- A PR is enqueued only when all of these hold: it is open, not a draft, and based on `main`. It carries none of
  `hygiene:lease-unverified` (held until the reconciler links it, REQ-564), `hygiene:conflict`,
  `hygiene:superseded` or `kind:platform`. The newest `shrincs-gate` check run on the head SHA from App
  `shrincs-review-bot` is `completed/success`. It is not already in the queue. GitHub reports `mergeable: true`
  (not `dirty`), and the head SHA is unchanged since the check was read. It touches no platform path from
  `policy/paths.yaml` other than `baseline/**`.
- No other check on the head SHA has failed. The read that finds the gate returns every check run on the commit;
  for each App and check name the newest run decides, and `failure`, `timed_out`, `startup_failure` or
  `action_required` holds the PR (`check-failed`). Pending, cancelled and skipped runs do not. The gate alone is
  not enough: on 2026-12-12 a PR with a passing gate and a failing `check` was queued twice, failed the same test
  in its merge group, and left about 70 entries behind it unmergeable for half an hour. `IGNORED_CHECKS`
  (comma-separated names, empty by default) exempts a check that is known to be unreliable.
- The gate finishes seconds after a push and `check` takes about five minutes, and only `shrincs-gate` and
  `ci-merge-group` are required for the queue. So a PR can be queued while `check` is still running. With
  `WAIT_FOR_CHECKS=true` a running check on the head holds the PR too (`check-pending`), and the completed
  suite's webhook brings it back. It is off by default: it adds the length of `check` to every PR that runs it.
- Enqueue uses GraphQL `enqueuePullRequest(pullRequestId, expectedHeadOid = checked SHA)`. Squash-only and
  batching (≤ 50 / 15 min) are repo merge-queue settings, not code. No approve, merge, push or ruleset call
  exists in the port.
- A typed `UNPROCESSABLE` refusal from the enqueue mutation skips only that PR. It counts toward the attempt cap.
  Other errors still surface. A refused PR never entered the queue: a relevant webhook or scheduled scan can try
  again when its missing check arrives.
- The existing queue-entry lookup also reads the PR's last two removal times. After one removal since the latest
  green gate, wait 15 minutes before retrying. After two, stop until a fresh gate passes (`queue-retry-limit`).
  The lookup reads GitHub's reason for each removal too. A removal for failed checks (`queue-failed-checks`) or
  by a person (`queue-removed-manually`) is not retried at all: the same head would fail its group again, or
  undo a maintainer's decision. Removals for any other reason, or with none given, keep the wait-then-stop rule.
  A new head or a fresh PR evaluation can clear every one of these holds. Check the group's per-PR reason codes first. PR gate runs carry `external_id: pr:<number>` so
  a different PR with the same commit cannot clear the hold. Older untagged gates remain eligible.
- Gate backstop for merge groups. Hygiene posts `shrincs-gate` on a merge group commit once, when GitHub sends
  `merge_group.checks_requested`. If that one evaluation is lost or late, the group never gets its required
  check; at the head of the queue it then blocks every entry behind it until the queue's 60-minute check timeout.
  On 2026-12-12 the head group of #1297 passed `ci-merge-group` at 23:31 UTC and still had no gate run at 23:43;
  nothing merged in between and about 100 entries waited. Each scheduled scan now reads the first three queue
  entries in one GraphQL call. For a group whose first check suite is at least three minutes old and that has no
  gate run from the gate App, it sends hygiene the same `merge_group.checks_requested` event again, rebuilt from
  the entry's base and head commits. Hygiene decides as it always does; the backstop posts no check itself and
  cannot make a group pass. Only the head is looked at, because only the head blocks merging and a rebuild is
  when hygiene is busiest. It needs `HYGIENE_FUNCTION_NAME` and permission to invoke hygiene; without them, or
  if the queue cannot be read, the scan runs as before.
- Review and check webhooks target the named PRs. A fork check carries no PR numbers, and GitHub lists no
  PRs for a commit that exists only in a fork, so a gate check names its PR through `external_id: pr:<number>`
  (carried in the normalized event). The tag is only a pointer: the gate, the head SHA and every other
  condition are read from GitHub as for any other PR. A gate tagged for a merge group names no PR and ends
  the run without a further call. Untagged checks normally fall back to the commit's open PRs. A successful
  `check_suite.completed` from `github-actions` with no PR numbers or tag instead looks up the live gate for
  the suite's SHA. Only the newest run matching the configured gate name, App slug and SHA can supply a
  candidate, and only if it completed successfully and carries a canonical `pr:<number>` tag. A successful
  matching legacy gate without a tag falls back to the commit's open PRs. The suite only triggers discovery:
  `consider()` reads the gate again and applies the existing eligibility checks, with enqueue pinned to the
  checked SHA. Misses can be picked up by the scheduled scan. Destroyed groups do not trigger scans or a new gate.
- GitHub computes `mergeable` in the background, after the first read and again whenever `main` moves. PRs
  that read as unknown are looked at again in the same run after 2, 4 and 6 seconds (amended 2026-12-13: one
  2-second wait missed most PRs once `main` moved every few seconds), each time with the same checks,
  call budget and enqueue cap. Still unknown: they wait for the next run.
- The schedule is the backstop for what the webhooks miss: every 5 minutes (`merge_queue_schedule`). The
  retry wait after a removal stays 15 minutes of real time and does not follow the schedule.
- A scan first lists every open PR on `main` with one GraphQL query per 100 PRs (`PAGE_SIZE`, 50 until 2026-12-13), oldest first:
  draft, base, labels, head SHA, `mergeable`, queue entry, the last two removals, and every `shrincs-gate` run
  on the head commit. The listing only leaves PRs out, and only where the rules above would skip them too:
  draft, other base, a hold label, no passing `shrincs-gate` run from any App on the head, already queued, the
  removal hold counted from the latest passing run, or a conflict. It never makes a PR eligible. Which App
  posted the gate, which run is newest, its `external_id`, the head SHA, mergeability and the files are read
  per PR as before, and the enqueue stays pinned to that SHA. If the listing cannot read all gate runs of a PR
  (more than 10 suites or 10 runs, or the token may not read checks through GraphQL: the query is repeated
  without them and `merge-queue.listing-without-gate` is logged), that PR is not left out for its gate.
- The PRs the listing leaves in are walked in creation order. One PR takes at most 8 calls: 3 to find
  `mergeable` unknown, 5 to go all the way to the enqueue. A PR that needs the later looks takes 3 more for
  each (14 at most); the window does not count those, so a scan with many such PRs can end `truncated`. With
  the default 300-call budget (120 until 2026-12-13) and 2,400 open PRs, 24 calls go to the listing and a scan
  is sure to finish 34 of them (the window). While they all fit, the start moves by one PR per scan, so a PR that uses up
  the HTTP budget (file pages, retries) cannot hide the ones after it. When they do not fit, the start moves
  by one window per scan: every one is looked at within ceil(candidates / window) scans, however many PRs are
  open. The rotation keeps no state; it assumes one scan per `merge_queue_schedule` interval.
- The first pass stops while enough calls remain for the second look at every PR that read as unknown, and
  the second look runs unless the enqueue cap was reached. Each run attempts at most 50 enqueues by default.

## Consequences
- Measured on 2026-12-12 with the 15-minute schedule and about 60 record PRs opened per hour: every enqueue
  happened in a scheduled scan, because all record PRs come from forks and the commit lookup found none of
  them. Scans also skipped 14 to 23 PRs each as `mergeable-unknown`, which cost those PRs another interval.
  A tagged gate or a later successful Actions suite can prompt reconsideration before the next scan. The
  scheduled scan remains the backstop when neither webhook leads to an enqueue.
- GitHub calls by merge-queue (same hour): about 300 for 4 scans and about 1,100 for 540 webhook runs that
  found nothing. The original estimate was 600 to 900 calls for 12 scans. For a successful Actions suite
  without PR numbers, the live gate lookup replaces the commit lookup unless the gate predates tags. A miss
  costs one call; a tagged recovery through enqueue costs seven, or ten with the second look, excluding
  the policy read, pagination and retries. The bot installation's budget is
  shared with hygiene (about 3,900 calls in that hour), so a shorter schedule than 5 minutes needs a
  cheaper scan first.
- `broker-merge` must allow GraphQL with its token (contents:write + pull_requests:write are enough for
  `enqueuePullRequest`; UNVERIFIED against GitHub docs).
- Measured later on 2026-12-12 (40 or more open PRs, the queue merging into `main` every few minutes): green
  PRs #610 to #620 were looked at by every scan from 18:45Z to 19:48Z and skipped as `mergeable-unknown` each
  time; #594 waited 71 minutes. Every merge resets `mergeable`, so each scan's first read found it unknown.
  Until the second look was deployed (19:42Z) that was the end of it. After, the scans still spent the 120
  calls on first looks (3 calls per unknown PR, 1 to 2 per PR with a failed gate, a hold or a queue entry),
  and the second look got what was left: 9 PRs at 19:43Z, 1 at 19:48Z. Page rotation was not the cause: the
  pages were visited.
- GitHub calls per scan. Before: up to 120 plus the policy read, reached by every scan in that hour, so up to
  1,452 per hour on the 5-minute schedule whatever the outcome. After: the policy read, one listing query per
  50 open PRs, and per-PR calls only for PRs the listing leaves in (5 for a PR that is enqueued, as in a
  webhook run). With 100 open PRs and nothing to enqueue that is 3 calls per scan, 36 per hour. The listing
  costs 7 GraphQL points per 50 PRs (measured), about 170 points per hour of the installation's separate
  5,000-point GraphQL budget. The 120-call cap stays as the bound.
- UNVERIFIED: that the `broker-merge` token (contents:write, pull_requests:write) may read check suites
  through GraphQL on this public repo. The REST read of check runs works with it. If GraphQL refuses, the
  fallback above applies: more calls per scan, same decisions, same bound.
