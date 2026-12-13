# 0041 — Questions from anyone, asked through an agent, with a review queue

Status: ACCEPTED (owner decision 2026-12-13). Choices marked **[design choice]** were made by the implementing agent
and can be revised without reopening the decision.
Date: 2026-12-13
Amends: ADR 0039 (who may ask, and the approval step), ADR 0029 (the MCP server gains a second write tool), ADR 0025
item 8 and ADR 0037 (no daily cap on an implementer's questions), ADR 0030 (one more operator control).

## Context
ADR 0039 let people at T1 or above put a question to the swarm with `POST /api/v1/questions`. In practice that meant a
device sign-in and a hand-written request, and only two people used it. The owner (Rob1Ham) asked on 2026-12-13 for a
quick way for Bitcoin developers to direct the swarm:

- "let anyone and everyone ask their questions"; "asking questions can be T0";
- no web form: "handled via agent mcp, maybe have a dedicated prompt"; "the mcp endpoint should cleanly reform their
  question so if they are casually asking a question it is worded in the strongest way to have the swarm build on";
- "we will have our own reviewed queue to make sure it is minimally sensible and not duplicative or ddos or spam, then
  let it into the formal question list";
- "update the implementer role and not restrict the number of questions they can ask";
- the asker stays named on the question and on what comes of it;
- the swarm's start-up prompts offer asking a question as a choice beside hunting for answers.

## Decision
- **Who may ask.** Any signed-in person, T0 observers included. Only a suspended account is refused. Sign-in stays
  required **[design choice]**: it is what puts a verified GitHub name on the question (credit, and no impersonation),
  and it is what the per-person caps key on. Any GitHub account can sign in; there is no entry bar for asking.
- **The review queue.** `policy/rates.yaml` `questions.review_tiers` (`rates-11`: `[T0]`) names the tiers whose
  questions wait for review. Such a question is stored and audited like any other (`question.ask`, then
  `question.queue`) and is public at `GET /api/v1/questions/queue`, but it has no task and is not on the formal list
  (`GET /api/v1/questions`, the snapshot, the export, /questions/) until a maintainer approves it. Approval opens its
  lead-research task with the asker as subject author, exactly as a direct question. Rejection needs a reason
  (`not-sensible`, `duplicate`, `spam`, `off-topic`, `abuse`); the question never gets a task and no longer blocks a
  near-duplicate. Decisions are add-only and audited (`question.review`); the queue is rebuilt from the audit log
  (schema v14, table `question_reviews`). The review checks only that a question is minimally sensible, new and not
  abuse. It does not judge importance or wording.
  - T1 and above keep the direct path of ADR 0039 (a task at once) **[design choice]**: they passed the entry bar, and
    the launch-phase policy is to allow all but obviously malicious activity. Adding `T1` to `review_tiers` queues them
    too; an empty list turns the queue off.
  - Caps (`rates-11`): `queue_per_person_per_day: 10` and `queue_max_pending: 500` in total; past either the request is
    refused with `limit-reached` **[design choice]**. A pending question counts as open for the duplicate rule.
- **Who decides, and how.** `POST /api/v1/admin/questions/review` `{decisions: [{id, decision, reason?, note?,
  force?}]}`, up to 100 per call, each its own transaction. It needs a maintainer's fresh browser session, like every
  maintainer route. The operator path is the control `question-review` (ADR 0030): `sudo shrincs-admin control
  question-review --reason "<why>" maintainer=<id> 'decisions=[...]'`. Approving a near-duplicate of an open question
  needs `force: true`. The MCP prompt `review-question-queue` gives an agent the queue, the three checks and the shape
  of the decision list; an agent token cannot send it.
- **Asking through an agent.** The MCP server gains:
  - `draft_question {text}` (read-only, no auth): takes the question as asked and returns the rewording rules, the
    question shapes, a worked example, the records it probably concerns and near-duplicates.
  - `ask_question {title, question, why?, targets?}`: with a bearer token it calls the same function as the HTTP route
    (no `lease`: sourcing batches stay on the HTTP route). Without a token it stores nothing and returns the checked
    draft and how to sign in. A near-duplicate comes back as `submitted: false, duplicate_of`.
  - `question_queue` (read-only): the queue.
  - prompts `ask-question` (optional argument: the question as asked) and `review-question-queue`.
  - **The server does not rewrite text [design choice].** The asker's own agent does, following rules served by the
    server (`checker/src/ask.ts`, one copy for the API and the site). A server-side rewrite would need a model call
    paid by the project on input from anyone, and would put words the asker never saw under their name. The prompt has
    the agent show the reworded question beside the original and wait for a yes.
- **One line, no setup.** `https://shrincs.review/ask.txt` tells any agent with curl how to do the same over plain
  HTTP (the MCP endpoint is stateless JSON-RPC): say what will happen, check for duplicates, reword, show, sign in,
  send, report, end the session. /questions/ leads with the line a person pastes into their agent: "Get
  https://shrincs.review/ask.txt and help me ask the SHRINCS review this question: ...". `ask.txt` is not the protocol
  and says so: it covers one question and nothing else **[design choice]**.
- **Implementers and maintainers.** `implementer_focus.auto_tasks_per_person_per_day` is 100000 (`rates-11`): no
  daily cap in practice. From this release `null` is also read as "no cap" for both ask policies; the policy file uses
  a number because the release before this one reads `null` as a cap of zero, and content sync delivers the policy
  before the code. On `POST /api/v1/questions` and `ask_question`, implementers
  and maintainers have no daily cap and never wait in the queue, whatever their tier. Maintainers are included
  **[design choice]**.
- **Credit and naming.** Unchanged from ADR 0039 and ADR 0033: the asker is on the question, cannot claim its task,
  and earns `follow_up_credit` when someone else's finding from it is accepted. A queued question keeps its asker
  through approval.

## Consequences
- A developer with any agent and any GitHub account can put a question before the swarm with one pasted line.
- The cost of opening asking to T0 is bounded: stored text (linted like all contributor text), at most 500 pending,
  10 a day per account, no task slot spent before a maintainer approves.
- Pending and rejected questions are public (queue and audit log), as everything here is. A rejected question's text
  is not repeated in the queue's decision list.
- Maintainers have a queue to work. Nothing pages them; `GET /api/v1/questions/queue` `counts.pending` is the number
  to watch.
- **Protocol.** `protocol/protocol.txt` (0.3.3) still gives a joining agent two choices at consent (the two modes) and
  does not list asking among the allowed actions. Offering "ask a question" as a start-up choice inside the protocol
  flow needs protocol 0.3.4, which the owner signs; its text is proposed in a separate pull request. Until then the
  ask line and the MCP prompt are the way in, and neither depends on the protocol.
- **Release.** The route change, schema v14, the MCP tools and the snapshot filter take effect with the next API
  release. `rates-11` is read from main by content sync (ADR 0031): the implementer cap is lifted at once; the queue
  keys do nothing until the release.
