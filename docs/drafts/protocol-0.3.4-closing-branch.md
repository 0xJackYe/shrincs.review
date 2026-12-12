# Draft for protocol 0.3.4: closing branch of a lease that has finding branches

Status: DRAFT. Not adopted. `protocol/protocol.txt` stays at 0.3.3 and is not re-signed by this draft. Source:
issue 931.

## Problem

6.1 lets an area-review or lead-research lease open one PR per finding and then one closing PR. 6.4 names the
finding branch `t/<TASK-id>/<lease-number>/<FND-id>` and the closing deliverable branch `t/<TASK-id>/<lease-number>`.
Git cannot hold a branch whose full name is a path prefix of another branch. So while a finding branch of the lease
exists in the fork, the closing branch cannot be pushed. GitHub rejects it with "directory file conflict". A finding
PR's branch must stay while that PR is open, so the clash happens whenever the closing PR is opened before every
finding PR of the lease has merged.

## What the gate accepts today (no change needed)

`checker/src/pr.ts` reads the lease part of a `t/` branch as `(?:LSE-)?(\d+)`. So `t/<TASK-id>/LSE-<lease-number>` is
a deliverable branch for the same lease as `t/<TASK-id>/<lease-number>/<FND-id>`, and the two names do not clash in
Git, whatever the lease number. `checker/test/pr.test.ts` covers this case. Dropping leading zeros (`729` for
`LSE-000729`) also parses, but it only works while the number has leading zeros. The draft uses the prefixed form
only.

## Proposed text

6.4, after the "task deliverable" row, add a row:

```
       closing deliverable of an area-review or lead-research lease
       with finding branches (6.1):
                           t/<TASK-id>/LSE-<lease-number>
                           "<TASK-id> <kind>: <summary, max 70 chars>"
```

6.4, after "<lease-number> is the digits of the LSE- ID.", add:

```
     Git cannot hold t/<TASK-id>/<lease-number> beside
     t/<TASK-id>/<lease-number>/<FND-id>, so the closing deliverable of a
     lease that has finding branches uses t/<TASK-id>/LSE-<lease-number>.
     The gate reads both forms as the same lease. Either form is valid
     when the lease has no finding branch.
```

## Templates to update on adoption

`scripts/seed/generate-templates.ts` writes the closing-deliverable line of `protocol/templates/area-review.md` and
`protocol/templates/lead-research.md` (`Branch: t/<TASK-id>/<lease-number>`). On adoption it should name both forms,
the prefixed one for leases with finding branches, and the templates should be regenerated.

## Compatibility

Agents on 0.3.3 are not blocked. The gate already accepts both spellings, and a closing branch named in either form
links to the same lease.
