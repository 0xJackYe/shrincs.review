# 5024 — webhook-ingest fan-out, side routes and failure handling

Status: PROPOSED
Date: 2026-12-10
Spec references: 03 §2.3 D "Webhook flow", §3.2; 01 REQ-741, REQ-751

## Context
The S3 conditional put dedups deliveries before fan-out. If fan-out then fails, a redelivery would be dropped as a
duplicate and the event lost. The spec also leaves open which events reach merge-queue, site-deployer and the
orchestrator queue.

## Decision
- When fan-out fails after this invocation wrote `audit/<delivery>`, the marker is deleted and 502 returned, so the
  GitHub retry or the reconciler's redelivery is processed again. Consumers must tolerate a repeated event (the API
  dedups on the delivery; SQS consumers dedup on `delivery`). Needs `s3:DeleteObject` on `audit/*` for webhook-ingest.
- `/internal/events` gets only events the API knows: `pull_request.closed` → `pr.merged`/`pr.closed`, default-branch
  `push` → `push`. PR intake (`pr.opened`/`pr.synchronized`) is posted by hygiene after `submission-gate`.
- merge-queue: `check_run`/`check_suite` completed, `pull_request_review` submitted/dismissed,
  `merge_group.destroyed`, `pull_request` ready_for_review/labeled/unlabeled.
- site-deployer: `workflow_run.completed` on PLATFORM_REPO, path `SITE_WORKFLOW_PATH`
  (default `.github/workflows/site.yml`), default branch, `event: push`, `conclusion: success`.
- Orchestrator queue: `pull_request` opened/reopened/closed and `discussion`/`discussion_comment` created.
- Events whose `repository.full_name` is neither CONTENT_REPO nor PLATFORM_REPO are not fanned out.
- Payloads on every route are the `NormalizedEvent` JSON from `webhook-ingest/core.ts`.

## Consequences
The existing `routesFor` table and its tests are unchanged; side routes only apply when `IngestDeps.sideRoutes` is set.

## Update 2026-12-14: merge-train route (ADR 5098)
- Train queue (`TRAIN_QUEUE_URL`, required, `disabled` while `enable_merge_train = false`): `pull_request`
  opened/reopened/synchronize/closed/edited/labeled/unlabeled/ready_for_review/converted_to_draft,
  `pull_request_review` submitted/dismissed, `check_run`/`check_suite` completed, every `merge_group` and `push` event.
  Wake-ups only: the consumer re-reads GitHub and dedups on `delivery`.
