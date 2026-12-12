# 3001 — Seed pack: points basis, point unit and priority bands

Status: ACCEPTED (owner, 2026-12-10)
Date: 2026-12-10
Spec references: 01 §3.1.1 (`points_basis`, `priority`), §9.1, §9.2, REQ-904, REQ-1215, REQ-545; policy/points.yaml

## Context
Tasks carry `points_basis`: fixed points for deliverable kinds, `by-outcome` for finding-producing kinds. §9.2 gives
deliverable points as a range 3–40 pts, while the ledger and `policy/points.yaml` use integer centipoints. `priority`
is "an integer set by policy, not by hand", but no policy defines seed priorities. `graph-curation` earns 0.5 pt per
accepted node and 0.2 per link, so its value depends on the outcome.

## Options considered
1. Fixed points for every seed task. 2. `by-outcome` for finding-producing kinds and graph curation, fixed points
only for the §9.2 "proof, proof-recheck, vectors, adapter, model section" row. 3. Centipoints in task files.

## Decision
Option 2. All seed tasks are `area-review` (by-outcome) or `graph-curation` (by-outcome, paid per accepted node and
link). When a task file uses a fixed `points_basis`, the unit is **whole points** (integer 3–40), matching how §9.2
states the range; the API multiplies by 100 into centipoints when it locks `points_locked` at lease time.
Priority uses fixed bands chosen by the generator from task category: 90 launch-scope items (CHECKSIGMUX, Bitcoin
state reuse, FXMSS edge cases, QROM/BUFF), 80 Tier-1 implementations, 70 core cryptographic sections and author-side
artifacts, 60 other spec sections, 50 curation. Seed tasks use IDs TASK-000001 upward; the API's `Reserve ID` must
start above the highest committed task ID.

## Consequences
A later `policy/` file may replace the bands; regenerating the pack is a `tasks/` PR (REQ-755).
Amended 2026-12-12 (ADR 0037, `points-4`): a vector set or adapter accepted under a `by-outcome` lease, which locks no
amount, is paid `vectors_by_outcome` or `adapter_by_outcome` from `policy/points.yaml`.
