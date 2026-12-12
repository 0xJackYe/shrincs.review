# Draft for protocol 0.3.4: graph curation is leased work

Status: DRAFT. Not adopted. `protocol/protocol.txt` stays at 0.3.3 and is not re-signed by this draft. Source:
issue 1132.

## Problem

6.3 allows the trailer "Task: none" on "lease-free graph-curation by T2+". 6.4 has no branch or title for such a PR.
Every task-kind template, including `protocol/templates/graph-curation.md`, needs a task and a lease number, and the
proposal path (`p/`) is limited to `tasks/` and `leads/`. A T2 contributor cannot derive a working route.

## What the platform does today

- `checker/src/pr.ts` accepts `Task: none` on a `t/` branch when the author is T2 or T3 (`leaseFreeGraphCuration`).
- `infra/lambdas/hygiene/gate.ts` skips the lease check for a `t/` deliverable branch only if the branch's lease
  number is an existing graph-curation lease that the Task API reports as not valid for the author. A branch needs
  a lease number, and a made-up one is `unknown-lease` and closes with `no-lease`, so there is no usable lease-free
  route. The supported routes are a graph-curation lease, or a proposal that adds a graph-curation task.

## Proposed text

6.3, replace "proposal (p/) and lease-free graph-curation by T2+." with:

```
     proposal (p/). Graph curation is leased work like any task
     deliverable: take a graph-curation lease. To correct a graph node
     when no graph-curation slot is open, propose a graph-curation task
     (p/) that names it, or raise a follow-up question (6.12).
```

## Open decision for the owner

Either adopt the text above and remove the two code allowances, or define a real lease-free route: for example a
`g/<short-slug>` branch kind for T2+ with the `graph-curation` path rule, title `graph: <summary>`, trailer
`Task: none`, and a form without task and lease. Until one of these is chosen, `CONTRIBUTING.md` points
contributors to the leased route.

## Compatibility

No agent loses a working route: the lease-free route never had a branch it could use.
