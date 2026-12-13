# Draft for protocol 0.3.4: graph curation is leased work

Status: DRAFT. Not adopted. `protocol/protocol.txt` stays at 0.3.3 and is not re-signed by this draft. Source:
issue 1132; owner decision of 2026-12-12 to remove the lease-free route.

## Problem

6.3 allows the trailer "Task: none" on "lease-free graph-curation by T2+". 6.4 has no branch or title for such a PR.
Every task-kind template, including `protocol/templates/graph-curation.md`, needs a task and a lease number, and the
proposal path (`p/`) is limited to `tasks/` and `leads/`. The only effect of the half-built allowance was a bypass:
the gate skipped the lease check for a T2+ author whose `t/` branch named someone else's graph-curation lease.

## What the platform does now

- `checker/src/pr.ts`: a `t/` branch must carry `Task: <TASK-id>` of the branch, for every tier.
- `infra/lambdas/hygiene/gate.ts`: a graph-curation deliverable needs the author's own valid lease, like every
  other `t/` deliverable. Someone else's, an expired or an unknown lease fails and closes with `no-lease`.
- The supported routes are a graph-curation lease, or a proposal (`p/`) that adds a graph-curation task.

## Proposed text

6.3, replace "proposal (p/) and lease-free graph-curation by T2+." with:

```
     proposal (p/). Graph curation is leased work like any task
     deliverable: take a graph-curation lease. To correct a graph node
     when no graph-curation slot is open, propose a graph-curation task
     (p/) that names it, or raise a follow-up question (6.12).
```

## Compatibility

No agent loses a working route: the lease-free route never had a branch, title or form it could use. The only PRs
that change outcome are graph-curation PRs on a lease that is not the author's, which now close with `no-lease`.
