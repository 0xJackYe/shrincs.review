# Runbook: keeping the merge queue moving

For maintainers. It covers how to tell whether the queue is stalled, what has stalled it so far, and what to do
in each case. The rules for what may enter the queue are in ADR 5034; the queue settings are in ADR 5092; the
maintainer merge path is in [creating-main.md](creating-main.md) section C.

## 1. How the queue behaves

- The `merge-queue` Lambda adds a record PR once `shrincs-gate` is green on its head. Platform PRs are added by a
  maintainer.
- GitHub builds one merge group per entry. Each group holds its own PR and every PR ahead of it, and up to 50
  groups build at once. A group merges when `ci-merge-group` and `shrincs-gate` are green on it and on every
  group ahead of it.
- `ci-merge-group` takes about two minutes (2026-12-12, 638 green runs: median 114 s, slowest 142 s).
- **Anything that changes what is ahead of an entry throws that entry's group away and builds it again.** Three
  things do that: a PR ahead of it fails and is removed, a PR ahead of it is removed by hand, or a commit reaches
  `main` without going through the queue. The last one restarts every group in the queue.
- So the queue moves only if it gets about two and a half quiet minutes between restarts. Two or three restarts
  in a row are enough to stop it, whatever its length.

## 2. Check it

```sh
scripts/maintainer/queue-health.sh                 # report; exit 1 if stalled
scripts/maintainer/queue-health.sh --json | jq .   # the same as data
```

The script only reads. It needs `gh` with any login that can read the repository, and `jq`.

```text
merge queue of shrincsnet/shrincs.review (main): 124 queued, 42 building
last merge: 1 min ago; 30 merged in the last 60 min
  #1 PR #1304 awaiting_checks, queued 53 min, ci-merge-group in_progress, shrincs-gate none
  ...
3 of the first 5 groups passed ci-merge-group and have no shrincs-gate: PR #1304, #1307, #1306
merged without the queue in the last 60 min: 13 (every one restarts all running merge groups)
  PR #1289 at 2026-12-12T23:09:00Z by <maintainer>
  ...
held outside the queue: 11
  PR #1173: merge conflict with the base branch
  PR #1297: removed from the queue (manual); the bot will not retry it until the head or the gate changes
  PR #1397: workflow run waits for a maintainer to approve it
  PR #1461: no shrincs-gate on its head, committed 21 minutes ago
STALLED: the head group (PR #1304) passed ci-merge-group 211 seconds ago and has no shrincs-gate from shrincs-review-bot; it blocks the queue until the check timeout
```

It reports `STALLED:` and exits 1 in three cases, and `OK:` otherwise:

| Line | Meaning |
| --- | --- |
| `nothing merged for N minutes and PR #n has been at the head for M minutes` | Both are past `QUEUE_STALL_MINUTES` (15). Look at the head's checks and at the merges without the queue. |
| `the head group (PR #n) passed ci-merge-group … and has no shrincs-gate` | Hygiene did not post the gate on the group. Nothing merges until the 60-minute check timeout. See 3.3. |
| `the head group (PR #n) has shrincs-gate failure and is still at the head` | GitHub has not removed it yet. If it stays, remove it (3.2). |

To watch during a busy period: `watch -n 120 scripts/maintainer/queue-health.sh`.

## 3. What stops the queue, and what to do

### 3.1 Merges that do not go through the queue

A merge with the Ruleset M admin bypass moves `main`, so GitHub discards every running group and starts again.
The PRs are not lost, but the work is. On 2026-12-12 between 21:10 and 23:50 UTC there were 25 such merges. The
one at 23:47:59 discarded 48 groups that had already passed CI and had not merged yet.

- Merge an approved platform PR through the queue: `scripts/maintainer/enqueue-pr.sh <n> --sha <head>`
  (creating-main.md section C). It waits its turn and restarts nothing.
- The bypass stays what section C says it is: the fallback for the owner's own PR when no other maintainer can
  approve.
- If a fix cannot wait for the queue, merge every pending bypass PR in one go, within a few seconds. Six merges
  in 30 seconds cost one restart; six merges spread over ten minutes stop the queue for ten minutes.
- Before a bypass merge, run `queue-health.sh`. If many groups are building and the last merge was more than a
  minute ago, they are about to land: wait for them.

### 3.2 A PR that fails in its merge group

Its group fails, and so does every group behind it, because they contain it. GitHub removes the PR
(`failed_checks`) once the groups ahead of it have settled, and rebuilds the rest. One such PR costs every entry
behind it one extra build, about two minutes. The damage comes from repeats:

- The same PR queued again. Since PR 1406 the bot does not retry after a `failed_checks` or `manual` removal,
  and does not queue a PR whose own checks have failed. **This only holds once the merge-queue Lambda is
  redeployed**: Lambdas are deployed by hand, so a merged change is not a live one. Before PR 1406 the bot
  re-queued PRs 1212, 1219 and 1232 after their removals, and each one failed again.
- Several PRs with the same defect. One bug in a test or in the site build fails every record PR that trips it.
  Fix the cause on `main` first, then let the PRs back in.

What to do:

1. Find the first failing entry: `queue-health.sh` shows the first five; the failing run's log names the test.
2. If the PR itself is wrong, leave it out and tell the author. If `main` is wrong (a test that rejects valid
   records, a page that cannot render a valid record), fix `main`.
3. Remove a PR from the queue by hand only when it is the cause. Removing an entry rebuilds every group behind
   it, so removing healthy entries makes a stall worse.
4. A PR that was removed and is now fine stays out until its head or its gate result changes. The author can
   push, or a maintainer can add it with the `enqueuePullRequest` call in creating-main.md section C.
   `queue-health.sh` lists these under "held outside the queue".

### 3.2a A PR pushed to while it waits in the queue

GitHub builds a merge group from the head the PR had when it entered the queue. On 2026-12-13 PRs 11591 and
13174, both from forks, were pushed to while queued (18 minutes and 51 seconds after they entered). GitHub
recorded the pushes on the PR, started no `ci` run and sent hygiene nothing for the new heads, kept the entries,
and merged the commits from before the pushes (issues 13838 and 13912). Whether GitHub does this for every push
to a queued PR was not established; it did for all four pushes on those two.

- The gate on a merge group now compares the group commit with the PR's current head
  (`infra/lambdas/hygiene/queue-head.ts`). When the group holds an older version of a file the PR adds, lacks a
  file it adds, or changes a path it no longer changes, the gate fails with `queue-head-changed`. GitHub removes
  the PR (`failed_checks`); the scan asks hygiene for a gate on the new head, and the PR is queued again with it.
- Not covered: a later push that only edits files that already exist on `main`. The merged text of such a file
  can differ from the PR's for good reasons, so the check leaves it alone.
- **This only holds once the hygiene Lambda is redeployed.**
- A record that already merged in an older version needs a correction PR; the queue cannot repair it.

### 3.3 The bot stops posting gates

`shrincs-gate` is required on every merge group and on every PR head, and only hygiene posts it. Hygiene posts
it once, on the event that asks for it. If that evaluation fails, nothing asks again.

Measured on 2026-12-12 on merge groups that passed `ci-merge-group`:

| Groups created | Sampled | With a gate from the bot |
| --- | --- | --- |
| 21:30 to 21:40 | 23 | 23 |
| 22:45 to 22:56 | 16 | 16 |
| 23:45 to 00:06 | 110 | 15 |

Each of these gates covers one PR (`prs: <n>` in its summary), so the cost of a group does not grow with its
place in the queue. At 00:20, 2 of the 12 groups that had passed CI had a gate, and the head did not.

PR heads lost gates too, for a shorter time: PRs 1461 and 1465, pushed at 23:50 and 23:52, still had none at
00:12, while all 48 PRs opened after 00:00 had one. So the path for PR heads recovered and the path for merge
groups did not. **The cause is not known.** It was not read from hygiene's logs. The `hygiene.failed` lines for
`merge_group.checks_requested` events from 23:40 on will say what fails. The 120-call limit per invocation, the
60-second function timeout and GitHub's limits on the bot are candidates and nothing more.

What it does to the queue: a group without a gate at the head blocks everything behind it until the check
timeout, which is 60 minutes. On 2026-12-12 the head group of PR 1297 passed CI at 23:31 and had no gate at
23:43; at 00:04 the same was true of PR 1304, and at 00:11 of PR 1316.

- `queue-health.sh` reports the head case as `STALLED`, counts the first five groups without a gate, and lists
  open PRs whose head has had no gate for 10 minutes.
- Stop the restarts first (3.1, 3.2). Each one makes up to 50 new groups that need a gate.
- A head group without a gate: removing that PR from the queue lets the rest rebuild, and it can be added
  again. This is itself a restart for everything behind it, so do it for the head only, and once.
- A PR head without a gate: any `pull_request` event makes hygiene evaluate it again. The author can push; a
  maintainer can add and remove a label.
- PR 1460 makes the merge-queue Lambda ask hygiene again for the first three groups without a gate, every scan.
  That covers the head. It does not cover PR heads, and three groups per scan is far below a miss rate like the
  one above.

### 3.4 PRs that never reach the queue

They do not stall the queue, but they sit unmerged and nobody is told.

- **No gate on the head.** See 3.3.
- **Workflow runs waiting for approval.** A first-time contributor's `ci` run needs a maintainer's click. Until
  then the PR has no `ci-merge-group` status and cannot be queued. Approve the run in the Actions tab, or change
  the repository's fork approval setting. 39 runs were waiting at the end of 2026-12-12, four of them on open PRs.
- **Merge conflicts.** The author has to rebase.
- **Removed and not retried.** See 3.2 step 4.

## 4. Incidents, 2026-12-10 to 2026-12-12 (UTC)

Counts are from GitHub's queue events for every PR and from the merge-group runs of `ci.yml`. The causes rest
on samples (one page of 100 runs, two to four logs or gate results per incident), not on every run.

| When | What was seen | Cause | Status |
| --- | --- | --- | --- |
| 12-10 20:04 to 20:15 | PRs 3, 7, 8 and 9 removed 15 times each (`branch_protection_failure`), re-queued about every 20 seconds | The groups could not meet the ruleset. Not looked into further here. The bot retried without limit. | Retries bounded by PR 455. |
| 12-11 20:10 to 20:40 | PR 328 removed 15 times (`failed_checks`) | Its gate passed on the PR head and failed on every merge group (`failing: 328`), with CI green. The bot re-queued it on the green head each time. | Retries bounded by PR 455. PR 667 made the PR gate validate the merge result. |
| 12-12 03:10 to 04:35 | 130 `failed_checks` removals; PRs 374 to 385 removed 11 or 12 times each | The same as PR 328: CI green (99 of 100 sampled runs), the gate green on each PR head and `failure` on its merge group (four of four sampled). The bot re-queued every scan. | Retries bounded by PR 455, stopped by PR 1406. PR 667 as above. |
| 12-12 18:00 to 19:10 | 74 of 100 merge-group runs failed `validate` | `follow-up.rate-limit`: one author's reviews each passed alone and together went over 10 follow-ups in 7 days. | Open: a rule over all records can only fail in the queue. |
| 12-12 22:15 to 22:35 | Groups failed `bun run build` | The findings page could not render a finding whose `assumptions` was a string, which the schema allows. Finding PRs run no build before the queue. | Page fixed. The gap is open (section 5). |
| 12-12 22:40 to 23:35 | Groups failed `api/test/mcp.test.ts`, three different PRs (1219, 1212, 1232) | The leak test treated a record title equal to a baseline title as a leak. The `check` runs on PRs 1212 and 1219 themselves were green. | Test fixed by PR 1363 at 23:28. |
| 12-12 23:31 to 00:11 and after | Head groups of PRs 1297, 1304 and 1316 green in CI with no gate; 95 of 110 sampled green groups had none; PR heads without a gate | Section 3.3. Hygiene does not post the gate on most merge groups. Why is not known. | Open, and the queue's main blocker. PR 1460 covers the head group only. |
| 12-12 23:34 to 23:39 | PR 1209 failed in its groups | It conflicted in behaviour with PR 1299, merged six minutes earlier. This is the queue doing its job. | Closed. |
| 12-12 21:10 to 00:05 | 27 merges without the queue and 7 removals by hand; 24 PRs merged between 23:00 and 23:50, against 155 in the hour before | Section 3.1. Together with the failures above, restarts came more often than a group takes to build. | Open: practice, section 3.1. |

Of the last 1,000 merge-group runs on 2026-12-12 (21:11 to 23:49), 638 passed and 316 failed. In the same period
about 430 PRs got a merge group. PRs first queued after 23:00 were built 4.2 times each on average.

## 5. Open gaps

Each is a decision for the owner.

0. **Build fewer groups at once.** `max_entries_to_build` is 50, so every restart throws away up to 50 CI runs
   and asks hygiene for up to 50 new gates. A group takes about two and a half minutes with its gate, so 15
   at once still merges up to 360 PRs an hour; the busiest hour so far merged 206. This is the cheapest way to
   make a restart cost less (PR 1569). It does not fix the missing gates: for those, read hygiene's logs
   (3.3), and give hygiene a sweep that evaluates again what it missed, PR heads and groups.
1. **Confirm PR 1406 is live, and set `WAIT_FOR_CHECKS=true`.** PR 1297 was removed by hand at 23:43 and the
   bot had not re-queued it 35 minutes later, which the old rule would have done after 15. That fits PR 1406
   being deployed; it is one PR, not proof. Without the setting the bot can queue a PR before its own `check`
   has failed.
2. **Record-only PRs run `validate` and nothing else before the queue** (reviews, coverage records, a finding's
   `finding.md`, graph code nodes: the `record-pr` job in `ci.yml`). The unit tests over the real repository and
   the site build first see them in a merge group, where a failure costs everyone behind. Running
   `bun run test` and `bun run build` in `record-pr` adds about two minutes to each record PR and would have kept
   the 22:15 build failures out of the queue. Editing `ci.yml` changes the workflow blob that hygiene pins
   (`infra/lambdas/hygiene/merge-group-ci.ts`); the pin and the hygiene deploy have to go with it, in that order,
   or every merge group fails its gate.
3. **The 60-minute check timeout** (`check_response_timeout_minutes`). A head group that never gets a required
   check holds the queue for all of it. In the 638 green runs above, the longest from creation to finish was
   142 seconds, runner wait included. PR 1460 reports waits for a runner of more than 15 minutes during
   congestion, so measure that before shortening it. Also find out which reason GitHub gives a removal for a
   timeout: if it is `failed_checks`, the bot will not retry those PRs.
4. **Nothing raises an alarm.** `queue-health.sh` has to be run by someone. The same three conditions could be
   checked by the merge-queue Lambda's five-minute scan and sent to the operator channel.
5. **Rules over all records** (`follow-up.rate-limit`) pass on each PR and fail in the queue. Either the gate
   evaluates them against `main` plus the queue, or they flag instead of fail.
