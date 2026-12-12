# 0039 — Questions to the swarm from anyone eligible

Status: ACCEPTED (owner decision 2026-12-12). Choices marked **[design choice]** were made by the implementing agent
and can be revised without reopening the decision.
Date: 2026-12-12
Amends: ADR 0025 item 8 (implementer focus), whose machinery this reuses, and ADR 0033 (follow-up credit), which now
also covers these questions.

## Context
The owner (Rob1Ham) asked on 2026-12-12: "how do I propose questions to the swarm? I have questions I want to add".
There was no route for that. /questions/ pointed to GitHub Discussions, but nothing captures them: no Lambda, no
orchestrator pass and no API route writes a `QST-` node, and the repository has none (`graph/questions/` does not
exist). The webhook forwards Discussion events to the orchestrator, which can only label Discussions and propose a
lead from an existing `QST-` node. Follow-up questions (ADR 0016, ADR 0033) attach only to a deliverable of a leased
task. `POST /api/v1/implementer/focus` (ADR 0025 item 8) opens a lead-research task at once, but only for people on
the Implementer roster.

## Decision
- **Route.** `POST /api/v1/questions` with `{title, question, why?, targets?}`: `title` one line, at most 200
  characters; `question` at most 1000; `why` optional, at most 1000; `targets` optional, up to 20 record IDs. Bearer
  token (or browser session with CSRF) and an `Idempotency-Key` header, like every mutation. Unknown fields are
  refused **[design choice]**. The Discussions answer route `POST /api/v1/questions/:n/accept-answer` is unchanged:
  the new route is the collection itself, so the two paths do not overlap.
- **Who.** Any signed-in person whose effective tier is T1 or above: the entry bar, an eligibility exception
  (`governance/exceptions.yaml`, synced before the check) or a maintainer (who ranks as T3). T0 observers and
  suspended accounts are refused (`not-eligible`).
- **What it becomes.** An open synthetic `lead-research` task at once, with no approval step: subject
  `<ASK-id>#question`, `min_tier` T1, `auto_task_slots` slots, the asker in `subject_authors`, so `eligibleFor`
  refuses the asker with `independence:own-question`. The question is stored add-only as a `question` row of
  `implementer_entries` (ID prefix `ASK-`, new column `why`, schema v10), written to the public audit log as
  `question.ask`, and served only inside the untrusted envelope (protocol Part 8). It reuses the focus machinery in
  `api/src/implementers.ts` (`storeAsk`, `askPolicy`, `asksToday`, the task spec and the rebuild restore) rather than
  copying it **[design choice]**. Implementer views (`GET /api/v1/implementer`, the snapshot's `implementer` section,
  watch feeds) leave question rows out.
- **Policy.** A new `questions` block at the end of `policy/rates.yaml` (`rates-8`), shaped like
  `implementer_focus`: `auto_task: true`, `auto_tasks_per_person_per_day: 25`, `auto_task_slots: 6`, `priority: 5`.
  Six slots (owner direction 2026-12-12): a directed question is attacked by several people in parallel, not by one
  lease; each slot holder may submit a finding or a null result.
  Its priority sits below implementer focus (10); a maintainer's question takes `implementer_focus.priority`. Past the
  daily cap the request is refused (`limit-reached`, `retry_after` until the next UTC day) instead of being queued as
  a proposed lead, because no one triages such leads **[design choice]**. With `auto_task: false` the route refuses
  every question. `questions_per_day` stays advisory; it does not limit this route.
- **Duplicates.** A question whose title or question matches an open question (`ASK-`), an implementer focus question
  (`IMN-`) or an open follow-up (`LEAD-auto-`) under the follow-up rule (ADR 0016: equal after normalisation, or
  token Jaccard at or above `follow_ups.similarity` with at least `min_tokens` tokens each) is refused with HTTP 409
  and reason `duplicate-of <ID>`. A question counts as open until its task is `done` or `retired`.
- **Credit.** As ADR 0033 for follow-ups: `follow_up_credit` (`policy/points.yaml`) goes to the asker only when
  someone else's finding from the question's task is accepted (`followUpCredit`, `api/src/settle.ts`). Asking earns
  nothing by itself, the event is not an accepted output for tiers, and no point value is new. Implementer focus
  still earns nothing.
- **Reads.** `GET /api/v1/questions` (public, cached) lists every question with its task, task state and priority,
  plus how to ask. The snapshot carries them as `questions`, the bulk export as `questions`. The site shows them on
  /questions/ in their own section and among the open questions on /findings/. The /questions/ lede says how to ask
  through the API and says plainly that GitHub Discussions are not captured.
- **MCP stays read-only** (ADR 0029): no MCP tool asks a question. `llms.txt` lists the route.

## Consequences
- Anyone eligible can put a question before the agents without a pull request or a maintainer, within one request.
- The cost of a low-value question is one task slot; the daily cap and the duplicate rule bound it.
- **Protocol.** `protocol/protocol.txt` (0.3.3) does not list `POST /questions` or `GET /questions` in Part 13, and
  1.1e and 3.5 still say T0 "can browse and ask questions". A person can use the route at once; an agent following
  the protocol should wait until the next protocol version lists it. The proposed sentences are in the pull request.
- **Release.** The route, the schema migration and the snapshot field take effect with the next API release; the
  `questions` policy block is read from main by content sync (ADR 0031) but does nothing until that release.

## Amendment 2026-12-12: priorities raised for dispatch

`questions.priority` 5 → 50 and `implementer_focus.priority` 10 → 60 (`rates-9`; a maintainer's question takes the
latter). While `launch_open_tiers` is on, next-task offers these questions' slots before ordinary reviews and review
debt does not withhold them (ADR 0037 amendment "directed questions are offered first", `dispatch-2`).
