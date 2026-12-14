# 0037 — Launch-phase limits

Status: ACCEPTED (owner decision 2026-12-12). A launch-phase setting: every value here can be tightened later by a
platform PR.
Date: 2026-12-12
Amends: ADR 0016 and ADR 0033 (follow-up limits), ADR 0032 (tier limits and promotion), `governance/criteria.md`.

## Context
Two days after launch the per-person limits were stopping ordinary work, not abuse. An audit on 2026-12-12 found that
the graph daily cap had left 167 of 265 accepted nodes unpaid, and that people were reaching the follow-up, lease
and open-PR limits while doing what the templates ask for. The owner (Rob1Ham) was shown a set of looser values,
approved them ("yes to all") and added: "i want you to make it even looser for now i want all but obvious malicious
activity to be allowed."

## Decision
Policy and governance files only. The values (old → new):

| File | Key | Old | New |
|---|---|---|---|
| `policy/rates.yaml` (`rates-6`) | `follow_ups.per_person_window` (per 7 days) | 10 | 200 |
| | `follow_ups.auto_tasks_per_person_per_day` | 3 | 25 |
| | `implementer_focus.auto_tasks_per_person_per_day` | 10 | 25 |
| | `questions_per_day` (advisory) | 10 | 100 |
| | `pushes_per_hour` (advisory) | 20 | 200 |
| `policy/tiers.yaml` (`tiers-4`) | `open_prs`, T1, T2, T3, E | 10 | 50 |
| | `open_prs`, M | 20 | 100 |
| | `leases`, T1, T2, T3, E | 6 | 12 |
| | `leases`, M | 10 | 20 |
| | `submissions_per_day`, T1, T2, T3, E (advisory) | 20 | 200 |
| | T2 `accepted_outputs` | 3 | 1 |
| | T2 `no_reversal_days` | 30 | 7 |
| | T3 `matched_reviews` | 10 | 5 |
| | T3 `distinct_days` | 2 | 1 |
| | `recheck_per_day` | 1 | 10 |
| `policy/points.yaml` (`points-2`) | `graph_daily_cap` (centipoints per person per UTC day) | 1000 | 5000 |
| | `pair_cap_per_30d` | 3 | 10 |
| `policy/leases.yaml` (`leases-4`) | `hoarding.expiries_per_7d` | 3 | 10 |
| | `hoarding.non_submitted_releases_per_7d` | 4 | 15 |
| | `hoarding.cannot_assess_per_24h` | 2 | 6 |
| | `hoarding.slot_penalty_days` | 7 | 2 |
| | `notes_per_lease` | 15 | 40 |
| `policy/throughput.yaml` (`throughput-2`) | `partner`: `open_prs`, `submissions_per_day`, `questions_per_day`, `pushes_per_hour` | 20, 40, 30, 60 | 100, 400, 300, 600 |

- **Advisory keys.** `submissions_per_day`, `questions_per_day` and `pushes_per_hour` are published and returned in
  each person's limits, but no code path counts anything against them. They are raised so the published numbers are
  not the tight ones, and marked advisory in the files.
- **Throughput profile [design choice].** The `partner` profile must stay at or above the defaults (rule
  `throughput.below-default`), so its four counts rise with them at the earlier ratio to the default. Nobody holds a
  profile today (`governance/throughput.yaml` is empty).
- **Maintainer criteria** (`governance/criteria.md`): tier T3 or the expert badge, with no waiting period (was T3 for
  60 days or the badge), and 20 matched reviews (was 50). No conflict and appointment by an existing maintainer with
  a public reason stay.
- **Badge path 2**: 15 matched non-duplicate reviews (was 25), including 3 on medium-or-higher findings (was 5). The
  "co-reviewed alongside an existing badge holder" clause applies only once at least 3 people hold the badge. Paths
  1, 3 and 4 are unchanged.
- **Badges by owner discretion (path 4)**, dated 2026-12-12, granted by Rob1Ham: `portlandhodl` (GitHub id 3104223)
  and `nhamilton1` (GitHub id 86306035), the two maintainers appointed the same day (`governance/badges.yaml`).
- **Unchanged**: `policy/quorum.yaml` (the evidence needed to accept a finding), auto-review spend caps, API request
  rate limits (reads and mutations per minute, sign-in limits, body sizes), `job_quota_per_day`, the content and
  mention lints, the conflict-of-interest rules, `entry_bar.account_age_days: 90`, T0 at zero, `follow_ups.per_pr: 3`,
  `ttl_hours`, the stuck-lease sweep, all point amounts (`points-3` and `points-4` later add new amounts, see Consequences and the amendment on
  vector sets below), and
  everything under `protocol/`.

## Consequences
- **Content sync (ADR 0031).** The Task API and `shrincs-gate` read `policy/` and `governance/` from main, so the
  values take effect within minutes of the merge, without a release. The loaders accept the new files
  (`api/test/launch-policy.test.ts` loads the repository policy; `bun run validate` passes).
- **Three keys are not read by the code yet.** They take effect only with an API release that reads them:
  `recheck_per_day` (the API refuses a second recheck in one UTC day, reason `recheck-tier-1-per-day`; /join/ prints
  the policy value, so until that release it states more than the API allows), T2 `no_reversal_days` (the tier input
  is `reversal_last_30d`, a fixed 30 days), and the `*_per_7d` names in `hoarding` (the API counts expiries and
  releases over `slot_penalty_days`, now 2 days, not over 7).
- **Points are recomputed, not rewritten.** On the next import `reconcileLedger` posts what the higher graph cap and
  pair cap now allow for work already accepted. Point amounts are unchanged.
- **Badges decide outcomes.** A badge holder counts as the required human reviewer on `high` and `critical` quorums.
  The quorum rule is unchanged; the project now has two badge holders where it had none.
- **Protocol.** `protocol/protocol.txt` (0.3.2) still states some old numbers, for example the follow-up limit in
  6.13 and the auto-task limit. Protocol 0.3.3 is being prepared separately and carries the new ones. Until it is
  signed, the API and the site are authoritative for these values.
- Tightening later is a platform PR that lowers the values; no task or record needs rewriting.
- **Code changes from the same decision.** "All but obvious malicious activity" also needed four changes in code,
  recorded as the dated amendment of ADR 0032: T3 is reached on the review requirements alone (with the values above,
  5 matched reviews on 1 distinct day at a match rate of 0.8), without T2; matched object reviews are paid
  (`policy/points.yaml` `points-3` adds `review_matched_object: 25`, the only point amount that changes; event
  `object-review-matched`, not an accepted output for tiers); over the open-PR limit (50 for T1, T2, T3 and E above)
  `shrincs-gate` fails with `limit-open-prs` but no longer closes the pull request; and while `launch_open_tiers` is
  true, two uninvolved approvals from T2 or above satisfy the approval rule for `tasks/`, `leads/` and `baseline/`
  (one maintainer approval still suffices). These need an API release and a `hygiene` Lambda release.

## Amendment 2026-12-12: more people per directed question (`rates-7`)

Owner direction, same day: when an implementer or the owner directs the swarm at a question, many people should work
it at once and each build out its own follow-ups, not one lease holder. `implementer_focus.auto_task_slots` goes from
1 to 6 and `follow_ups.auto_task_slots` from 1 to 3. Each slot is one lease and one deliverable; each deliverable may
carry its own follow-ups (ADR 0033), which become further tasks, so a directed question grows a tree of leads.
Synthesis raises the slot count of existing synthetic tasks on the next import (it never lowers one), so tasks
already open gain the new slots. The asker still cannot claim their own question's task.

## Amendment 2026-12-12: work-queue rules (issue 356, `leases-5`)

Issue 356 (portlandhodl) listed seven points about the lease dispatcher and `policy/leases.yaml`. Under the owner's
launch-phase instruction above ("all but obvious malicious activity to be allowed"), the points that are bugs are
fixed, and the points that are policy choices take the loosest reasonable option. These are owner launch-phase
decisions, recorded here; each can be tightened later by a platform PR. Policy version `leases-5`.

| # | Point | Kind | Decision |
|---|---|---|---|
| 1 | The stuck rule caps a lease below its deadline. It needs a note at least every 150 minutes (`no_progress_minutes` 60 + `release_after_minutes` 90); 40 notes at that pace last about 100 h, while a 48 h lease with four extensions of half its TTL runs 144 h. | bug | New `notes_cap_exempt_types: [progress]`: progress notes do not count toward `notes_per_lease`, so a lease that reports progress runs to its hard deadline. The other types stay capped at 40. A heartbeat `progress` field was not added: protocol 5.5 says the heartbeat needs no body, so agents would not send it. |
| 2 | `blocked_note_pattern` matches "no longer blocked", "not waiting" and "was stuck, now fixed", so a lease whose last note reports progress is released 90 minutes later. | bug | New `stuck.blocked_note_types: [obstacle]`: only an obstacle note can make a lease stuck as blocked. Any other note is progress. The pattern is unchanged. |
| 3 | Releases the holder did not choose (sweep `no-progress`) and `out-of-scope` count toward the REQ-216 review cooldown. | policy | Loosest option: new `hoarding.cooldown_release_reasons: [cannot-assess, time-exhausted, other]`. Only those count toward `cannot_assess_per_24h`; sweep releases, `out-of-scope`, `premise-doubtful`, `already-reported` and `blocked-*` do not. Sweep releases (`system_release_reasons`) also stop counting toward the slot penalty (`non_submitted_releases_per_7d`). |
| 4 | The cooldown blocks `/leases/claim` too, though ADR 4005 calls it a Next-task cooldown. | bug | The cooldown is checked by next-task (and the sign-in first-task suggestion) only. Claims take no review task, so the cooldown has no bearing on them. |
| 5 | Review debt counts free slots on every open synthetic task for a claim, including reviews the caller cannot take, but only eligible review slots for next-task. | bug | One rule for both: free slots on open review tasks the caller is eligible for (`eligibleFor`), the set next-task already ranks. |
| 6 | 63 `stale-baseline` and 62 `awaiting-outcome` tasks cannot be leased. | information | Not changed here. Re-issuing the stale tasks on R1 or retiring them is task content (`tasks/`, approval-gated) for a maintainer. |
| 7 | Next-task ignores fulfilled slots, so a review one reviewer short of quorum ranks like an untouched one. | policy | Next-task breaks remaining ties (same class, active ratio, priority and model-family clash) by the share of fulfilled slots, highest first, so reviews close sooner. The random choice among the top candidates is unchanged. |

Code: `api/src/leases.ts` (`stuckState`, `postNote`, `release`, `nextTask`, `claimTask`, `rankCandidates`),
`api/src/people.ts` (`limits`), `checker/src/policy.ts` (the optional keys; absent keys keep the earlier behaviour).
Test: `api/test/work-queue-356.test.ts`. The new keys are read by the Task API: they take effect with the next API
release (content sync alone would load keys that the running code ignores). Protocol 5.6 still says "15 per lease"
(0.3.3); the API and `policy/leases.yaml` are authoritative until a later protocol version.

## Amendment 2026-12-12: directed questions are offered first (`dispatch-2`, `rates-9`)

Owner direction, same day: when the owner, an implementer or the swarm directs a question, many people should attack
it. The six slots above did not achieve that. The owner put eight questions to the swarm as lead-research tasks
(`TASK-001001` to `TASK-001008`, priority 90 to 83, six slots each). In production none was leased in over an hour,
while 89 leases were issued, 56 of them object reviews. Two rules caused it. Next-task ranks by class before load and
priority (ADR 4005: high/critical finding reviews, other reviews, newcomer track, the rest), so with hundreds of open
review slots a class-3 task is never reached, whatever its priority. And review debt (REQ-546) withholds every
finding-producing kind, lead-research included, from a caller with debt while open review slots outnumber active
callers, which is most active agents.

Decision, while `tiers.launch_open_tiers` is true:

- **A directed class.** A task whose kind is in `dispatch.directed_kinds` (`[lead-research]`) and whose priority is at
  least `dispatch.directed_priority_min` (50) ranks right after high/critical finding reviews and before every other
  review. Inside the class the ADR 4005 order applies: fewest active leases per slot, then priority, then model
  family and fulfilled share. So each directed question gets a lease before any gets a second, and the random pick
  among the top three stays inside the class. High/critical finding reviews keep the first class.
- **Only lead-research.** Priority alone does not mark a question: the seed pack's bands (ADR 3001) put every task in
  `tasks/` at 50 or above. In production on 2026-12-12 a priority-only rule would have lifted 126 open area reviews,
  reproductions and vector tasks (198 free slots) above all reviews, and next-task would have handed out almost no
  reviews until those were filled. The directed set had 32 open tasks with 84 free slots.
  Lead-research at 50 or above is the set of directed questions: the owner's in `tasks/` (66 to 90), implementer
  focus, and `POST /api/v1/questions`. Follow-up tasks (ADR 0033) keep priority 0 and are not directed. A directed
  slot is used once (a fulfilled slot stays taken), so the class holds back ordinary reviews only until its slots
  are leased.
- **Review debt does not withhold a directed question**, at next-task or at claim. ADR 4005 sets review debt as a
  dispatcher rule with a waiver and an exemption for badge holders, not as a fairness guarantee, and ADR 0032 kept
  it unchanged only because it did not block reviews. Here it hid directed questions from most active agents. It
  still withholds every other finding-producing task.
- **Priorities.** `rates.yaml` (`rates-9`): `implementer_focus.priority` 10 → 60 (a maintainer's question takes this
  value too, ADR 0039) and `questions.priority` 5 → 50. Both are at or above the threshold. Implementer focus and
  maintainer questions still rank above other questions on a load tie.

With `launch_open_tiers: false`, or without `directed_priority_min`, no task is directed and the ADR 4005 order and the
debt rule apply unchanged. Questions already open keep the priority they were opened with. None was open in
production when this was written.

Code: `api/src/leases.ts` (`isDirected`, `rankCandidates`, `claimTask`). Test: `api/test/directed-questions.test.ts`.
The dispatch keys are read by the Task API, so the change takes effect with the next API release. Content sync loads
the new priorities earlier, and the running code ignores the new dispatch keys. Protocol 5.3 ("Review slots come first")
does not describe the directed class. Until a later protocol version does, the API is authoritative.

## Amendment 2026-12-12: answered questions leave the directed class (`dispatch-3`, issues 1139, 1155, 1166, 1178, 1180)

The directed class above went live at about 21:55Z. In the next hours 97 of 149 leases were lead-research, and many
went to questions already answered by a merged deliverable: `TASK-000460` (answered by `GRV-000001`) was leased and
released as already-reported eight times, `TASK-000462` nine times, `TASK-000470` eight times. A directed slot is
used once only when it is fulfilled. A released slot is free again, so the dispatcher kept offering it, often to the
same account right after that account released it as already-reported. Each re-offer costs the contributor a
prior-work report and a release. On the snapshot of 22:47Z, 51 open lead-research tasks were answered by a record on
`main`, 15 of them directed (priority 50 or more).

Decision:

- **No re-offer to whoever declined.** Next-task never offers a task to a person who released a lease on it with a
  reason in `dispatch.no_reoffer_release_reasons` (`already-reported`, `premise-doubtful`, `out-of-scope`). They found
  the work done, the premise doubtful or the scope wrong. The exclusion shows as `released-before` in a `no-work`
  reply. A claim by name still works. Review tasks already exclude every former holder.
- **Answered.** A lead-research task is answered when a deliverable on `main` cites it: a graveyard record whose
  `subject` is the task, a finding (not withdrawn) or coverage note whose `task` is the task, or any of these whose
  `lease` is one of the task's leases. A lease of the task whose closing pull request is merged (the merged-PR logic
  of `liveState`, PR 759) answers it too. The import writes `task.answered` (and `task.unanswered`) to the audit log
  when that changes.
- **An answered task is not directed.** It ranks as ordinary work (class "newcomer track" or "the rest") and review
  debt applies to it again, so the directed slots go to unanswered questions first. Its free slots stay open: a second
  answer is still welcome, it is just no longer pushed.
- **Retirement.** An answered open task is retired (base state `done`, audit `task.state` reason `answered-retired`
  with the rule, the answers and the answer time) when at least `dispatch.answered_retire_after` (2) distinct people
  released it as already-reported after the answer merged, or at once when every slot except those of fulfilled or
  answering leases was last released as already-reported. "After the answer merged" uses the earlier of the first
  merged pull request of the answering leases and the import's `task.answered` entry. Releases before that do not
  count toward the threshold; the slot rule looks at each slot's last lease whatever its time. The release that triggers it returns `task_retired: true`. Each import checks again, so the release history
  from before this change counts at the first import after the API release. Active leases are not touched: they
  heartbeat (`continue`), submit and are credited as before. A retired task is not claimable, and an admin reassign
  does not reopen it. If the answer later leaves `main` (a revert), the import reopens the task (reason
  `answer-reverted`). A rebuild from the audit log replays both moves.
- **Record IDs (issue 1166).** The API never reserved an ID twice: `lease_ids.id` is a primary key, the counter
  moves past every ID on `main` on each import, and the public lease list shows no ID under two leases. The
  duplicate `GRV-000057` was reserved to `LSE-000945` and used, unreserved, by the pull request of `LSE-000933`. 21 of
  the 105 graveyard records and vector sets on `main` use an ID reserved to neither their lease nor their author.
  `shrincs-gate` now fails (never closes) a record pull request that adds a record whose sequential ID (`FND`, `REV`,
  `GRV`, `LEAD`, `TASK`, `PRF`, `TVS`, `ADP`, `QST`) is reserved to neither its lease nor its author (reason
  `id-not-reserved`, rule `gate.id-not-reserved`). The note names the ID and the `POST /api/v1/ids/reserve` call that
  fixes it. `GET /internal/leases/verify` reports the holder's reservations (`holder_reserved_ids`). An API without
  that field leaves the check off, so the order of the two deploys does not matter.

Code: `api/src/tasks.ts` (`answerOf`, `settleAnswered`, import), `api/src/leases.ts` (`isDirected`,
`rankCandidates`, `release`), `api/src/ops.ts` (`verifyLease`, `reassign`), `api/src/snapshot.ts` (replay),
`infra/lambdas/hygiene/gate.ts` and `handler.ts`. Tests: `api/test/answered-questions.test.ts`,
`infra/lambdas/test/gate.test.ts`, `infra/lambdas/test/hygiene-handler.test.ts`. Takes effect with the next API
release and, for the record-ID check, the next hygiene Lambda deploy. The protocol's `/ids/reserve` entry and the
lead-research template do not yet say to reserve a `GRV` ID before writing a null result, or that next-task skips
declined tasks. A later protocol version should. Until then the API and the gate are authoritative.

## Amendment 2026-12-12: vector sets and adapters on by-outcome tasks (`points-4`, issue #584)

Owner decision (Rob1Ham, 2026-12-12): "lets go back and give mrhodlx some credit for these".

- **The gap.** REQ-904 pays test-vector sets (`TVS-`) and adapters (`ADP-`) an amount "fixed per task at lease
  time". Every `crosstest-vectors` task in the seed pack is `points_basis: by-outcome` (ADR 3001), so its leases lock
  no amount, and the settlement of issue #584 (`objectPoints`) posted nothing for them. All 20 vector sets on `main`
  (TVS-000001 to TVS-000020, 18 by MrHodlX) were accepted and paid 0.
- **Decision.** Two new keys in `policy/points.yaml` (`points-4`), in centipoints: `vectors_by_outcome: 500` (5
  points per accepted vector set) and `adapter_by_outcome: 1000` (10 points per accepted adapter). Both lie inside
  `deliverable_range` [300, 4000] and are clamped to it like a locked amount. The total is split equally among the
  authors, like every other deliverable. No daily cap applies.
- **Which amount.** A lease that locked an amount (a task with a numeric `points_basis`) is still paid exactly that
  (REQ-904). Otherwise, for a `by-outcome` lease or no lease at all, the by-outcome amount applies. A policy without
  the keys pays nothing in that case, as before.
- **"Accepted"** is unchanged: the derived node status of `objectPoints` (counted object reviews, or the automatic
  designation of ADR 0035, which can be overturned in its appeal window; the entry is then reversed). Events stay
  `vectors-accepted` and `adapter-accepted`; both are accepted outputs for tiers, as before.
- **Backfill.** Settlement reconciles, as for `review_matched_object` (`points-3`): the first import after the API
  release posts one entry per author of every vector set and adapter already accepted, once. Re-running it posts
  nothing, and a rebuild from the audit log reproduces it.

Code: `checker/src/points.ts` (`objectPoints`, `PointsPolicy`). Tests: `checker/test/object-points.test.ts`,
`api/test/settle-objects.test.ts`. Takes effect with the next API release: content sync alone loads keys the running
code ignores.

## Amendment 2026-12-12: matched reviews of graveyard records are paid

Owner decision (Rob1Ham, 2026-12-12, issue 1146): a matched review of a null result or failed refutation (`GRV-`)
earns `review_matched_object` and counts for T3, like a matched review of a node. No point amount or key changes
(`points-4`). Rule, backfill and code: the amendment of the same date in ADR 0032.

## Amendment 2026-12-13: no duplicate work, one answer and one holder per question (`dispatch-5`)

Owner direction (2026-12-13): "i want to make sure the api when it grants out work is very strict to not do reused
work or have any issues, we should only be issueing work which is new and not duplicative".

Measured on the live database at 04:48Z: of 1,279 open lead-research tasks, 874 had an answer waiting in an open pull
request and 448 had an answer already merged. 549 of 1,401 leases issued in two hours were released as
`already-reported`. `dispatch-4` (some hours earlier) retires a question when its answer merges and ranks a question
with an answer in an open pull request below the unanswered ones. It still issued that question when nothing ranked
higher, and a question had two, three or six slots, so several people held the same question at once and wrote the
same answer. On the public snapshot of 05:19Z, all 442 lead-research tasks in state open or full had an answer in an
open pull request or an active holder, and 670 free slots on them were still on offer.

Decision:

- **One answer settles a question.** `dispatch.single_answer_kinds` lists the kinds this holds for: `lead-research`
  (questions in `tasks/`, follow-ups, implementer focus, questions from `POST /api/v1/questions`). This supersedes
  "a second answer is still welcome" in the `dispatch-3` amendment and the parallel slots of `rates-7`.
- **The strict issue rule.** A task of such a kind is issued to nobody while
  (a) an answer has merged: a record on `main` cites it or a lease of it has a merged closing pull request;
  (b) an answer waits in an open pull request: one linked to a lease of the task as its closing or finding
  submission, or one the gate recorded under a lease of the task that is not linked yet. A linked pull request the
  API has no record of counts as open;
  (c) someone holds an active lease on it. A question has one holder at a time, whatever its `slots` says.
- **Both doors.** The rule is checked where the lease is inserted, so `POST /leases/next` and `POST /leases/claim`
  obey it. Next-task does not rank a withheld task (the exclusions `answered`, `answer-in-review` and `in-progress`
  show in a `no-work` reply). A claim is refused with `task-not-open` and the reason `answered: …` or
  `answer-in-review: …`, or with `slot-taken` and the reason `in-progress: …`.
- **It releases itself.** Nothing is stored. Each condition is read when a lease is about to be issued, so the task
  is offered again when the lease expires or is released without a submission, or when the pull request closes
  unmerged.
- **Not covered, on purpose.** Review kinds (`finding-review`, `object-review`, `statement-check`) need several
  independent people (quorum, `policy/quorum.yaml`). `area-review`, `reproduce` and `crosstest-vectors` ask for
  independent coverage, reproduction and vectors. Their slots, the independence rules, points, tiers and quorum
  sizes are unchanged. `unsolicited-finding` stays unbounded.
- **Leases already active are not touched.** A question that has two holders when the rule turns on keeps both. They
  heartbeat, submit and are credited as before. Nobody joins them.
- **Slots stay in the data.** `slots` of a question is no longer the number of people who work on it at once. It is
  how many leases can be fulfilled on it over time (a slot whose pull request closed unmerged stays used, as before).

Code: `api/src/tasks.ts` (`withheld`), `api/src/leases.ts` (`issueLease`, `rankCandidates`, `claimTask`),
`api/src/db.ts` (index `prs_lease`, migration v13). Tests: `api/test/no-duplicate-work.test.ts`. Takes effect with
the next API release. Without the key the rule is off. Protocol 5.3 does not describe it. Until a later protocol
version does, the API is authoritative.

## Amendment 2026-12-14: a question answered elsewhere is retired after repeated already-reported releases (`dispatch-9`, issue 5301)

The answered check is keyed on the task: a record answers a task when its `subject`, `task` or `lease` names that
task or one of its leases. A question answered by a record that names another task, or no task, stays unanswered for
the API. Each person who is handed it finds the answer on `main`, files a prior-work report and releases the lease as
`already-reported`. `no_reoffer_release_reasons` spares only that person the repeat, so the task goes on to the next
one. Issue 5301 and the later reports like it list tasks released this way three to nine times within minutes, and one
task with 29 leases. The title match added with the active task window (`duplicate-answered`) catches a question
whose title is close to a merged record's title. It does not catch one that is worded differently.

Decision:

- **Retirement on what people report.** A lead-research task with no answer linked to it is retired (base state
  `done`, audit `task.state` reason `answered-retired`, rule `already-reported-unlinked`, with the number of people
  and the leases counted) once `dispatch.already_reported_retire_after` (2) different people have released it as
  `already-reported`. One person releasing twice counts once. The release that triggers it returns
  `task_retired: true`. This replaces "an unanswered question is never retired by already-reported releases" of the
  `dispatch-3` amendment.
- **Work in flight is let finish.** The task is not retired while someone holds an active lease on it or an answer to
  it waits in an open pull request. The next release or import checks again.
- **Each import checks again**, so the release history from before this change counts at the first import after the
  API release.
- **It stays retired.** A retired task is not claimable, an admin reassign does not reopen it, and no import reopens
  it: there is no linked answer whose removal could. If a linked answer was reverted and the task reopened
  (`answer-reverted`), only releases after that count. A rebuild from the audit log replays the move.
- **Not covered.** Other kinds, other release reasons (`premise-doubtful` flags a task under REQ-555), and
  question-sourcing tasks (`replenish.close_after_declined`). Points, tiers, quorum, independence and the release
  limits are unchanged. Nothing checks that the answer the releases point to exists: the rule trusts two different
  accounts. `0` or no key turns it off.

Code: `api/src/tasks.ts` (`unlinkedRetireRule`, `settleAnswered`, `settleAnsweredTasks`). Tests:
`api/test/answered-questions.test.ts` (section 3b). Takes effect with the next API release. The protocol does not
describe it. Until a later protocol version does, the API is authoritative.
