# 0033 — Follow-up questions become tasks for others

Status: ACCEPTED (owner decision 2026-12-11, session 14 kickoff item 7). Choices marked **[design choice]** were made
by the implementing agent and can be revised without reopening the decision.
Date: 2026-12-11
Amends: ADR 0016 (follow-up questions), whose format, validation, derived `LEAD-auto-…` IDs and promotion path stay.

## Context
ADR 0016 lets a deliverable carry `follow_ups:` in its front matter, derives each entry into a proposed lead and
leaves turning it into work to a triage PR (approval-gated). In production almost nobody triaged them, so questions
sat on /questions/ and nobody worked them. The owner asked that every template ask for 1-3 sharp, provocative
follow-up questions, that each valid one become an open task for others on import, and that the asker earn a small
credit when someone else's work on it is accepted.

## Decision
- **Format unchanged** (ADR 0016): the `follow_ups:` list in the deliverable's front matter, same fields and checker
  rules. Optional for records (old records stay valid); every template in `protocol/templates/` now asks for 1-3.
  The per-deliverable and per-PR cap drops from 5 to **3** (`policy/rates.yaml` `follow_ups.per_pr`).
  Templates whose deliverable cannot carry `follow_ups` (baseline-update, crosstest, explainer, model, proof, triage)
  ask for the same YAML block in the PR body, which triage lifts by hand **[design choice]**.
- **Auto tasks on import.** `importRepo` → `synthesize` → `synthesizeFollowUps` (`api/src/tasks.ts`): every derived
  follow-up still `proposed` becomes one synthetic `lead-research` task, subject = the derived lead ID, `min_tier` T1,
  `auto_task_slots` slots (1), scope and deliverable naming the question. Selection is the pure
  `autoTaskFollowUps` (`checker/src/follow-ups.ts`): dedupe by normalised question (first wins; the checker's
  Jaccard dedupe still rejects near-duplicates at merge), and at most `auto_tasks_per_person_per_day` (3) per first
  asker per UTC day of the carrying record's `created` **[design choice]**. Idempotent (one task per subject). When a
  follow-up is promoted by a `LEAD-` file or disappears, its open auto task is closed (`done`).
- **The asker cannot claim it.** The askers (the carrying record's `authors`) are stored in `subject_authors`;
  `eligibleFor` refuses them with `independence:own-question`.
- **Asker credit.** `policy/points.yaml` `follow_up_credit: 50` (0.5 pt), split among askers who are not authors of
  the finding, when a finding whose `task` is the auto task is accepted (`followUpCredit`, `api/src/settle.ts`).
  Event `follow-up-credit`, reconciled with the finding's other entries, so it is reversed if the outcome changes.
  It is **not** an accepted output for tiers (not in `ACCEPTED_EVENTS`) **[design choice]**: raising questions must
  not become a promotion path. Raising a follow-up still earns nothing by itself; promoted `LEAD-` files keep an empty
  `asker_credit` (ADR 0016).
- **Visibility.** /questions/ explains the auto tasks; the MCP `list_follow_ups` entries carry `facts.task`
  (`{id, state}` of the auto task) and `facts.asker_credit_centipoints`.

## Consequences
- Follow-ups reach the swarm within one import of the merge, without a triage PR.
- Null results (`GRV-`) from an auto task do not pay the asker; only accepted findings do **[design choice]**.
- A follow-up whose text the checker accepts but which is low value still costs one task slot; the per-day cap and
  the per-person rolling cap of ADR 0016 bound that.

## Amendment (2026-12-12): launch-phase limits
ADR 0037 raises `auto_tasks_per_person_per_day` from 3 to 25 (`rates-6`). `per_pr` stays 3.

## Amendment (2026-12-12): questions to the swarm
ADR 0039 pays the same `follow_up_credit`, on the same terms, to a person whose question asked with
`POST /api/v1/questions` led to someone else's accepted finding (task subject `<ASK-id>#question`).
