# Maintainer criteria and badge paths

Published under REQ-207 and REQ-214 (C20, C21, C35). These are the launch-phase values (owner decision of 2026-12-12,
ADR 0037; they can be tightened later); changing them is a platform PR that needs maintainer approval. Every grant, revocation and override is a file change in `governance/` with a reason, the
granting maintainer and a date (REQ-206).

## Maintainers (REQ-207, C20)

The owner is the sole initial maintainer (`governance/maintainers.yaml`). An existing maintainer may appoint a new one
when **all** of these hold:

1. The candidate holds tier **T3**, **or** holds the expert badge. There is no waiting period.
2. The candidate has **at least 20 reviews that matched final verdicts**.
3. The candidate has **no SHRINCS conflict**: not in `governance/conflicts.yaml` (REQ-204).
4. The appointing maintainer records a **public reason** in the PR that adds the roster entry.

**Owner appointments of 2026-12-12.** `portlandhodl` and `nhamilton1` were appointed by the owner two days after
launch, under the criteria then in force (T3 for at least 60 days or the expert badge, and at least 50 matched
reviews), which nobody could yet meet. These two appointments were made by owner decision outside criteria 1 and 2;
criteria 3 and 4 hold (neither is in `governance/conflicts.yaml`; the reason is in the roster and in the PR). Later
the same day the owner granted both the expert badge by owner discretion (path 4, `governance/badges.yaml`) and
loosened criteria 1 and 2 to the values above (ADR 0037); the appointments are not claimed to meet the 20 matched
reviews of criterion 2. The criteria above apply to later appointments.

Maintainers approve platform PRs, veto or reopen decisions with a public reason (C15, REQ-208), grant badges, set
caps and suspend identities with a public reason. They never veto, approve or adjudicate work they authored or
reviewed.

## Expert badge (REQ-214, C21, C35)

A badge holder counts as the required human reviewer on `high` and `critical` quorums (C19), approves explainer
modules (C24) and signs off `proved-by` links on security theorems. Four paths:

| Path | Requirement |
|---|---|
| 1. Published work | At least one linked publication, standard or audit in hash-based or post-quantum signatures, checked by a maintainer. |
| 2. Track record | At least 15 non-duplicate reviews matching final verdicts, including at least 3 on `medium`-or-higher findings, with 0 reversed verdicts. Once at least 3 people hold the badge, those 3 must have been co-reviewed alongside an existing human badge holder; until then that clause does not apply. `duplicate-of` reviews do not count toward the medium-or-higher threshold. |
| 3. Vouches | Public vouches from two current badge holders who did not themselves earn their badge via path 3, each giving at most 2 vouches per year. |
| 4. Owner discretion | Granted by the owner with a one-line public reason. |

A maintainer may revoke a badge with a public reason. A badge is suspended automatically, pending review, after an
independence violation. People in the conflicts register never hold a badge role that decides SHRINCS findings.

## Tier overrides (REQ-213)

A maintainer may raise or lower a contributor's tier with a public reason, recorded as an entry with an expiry date
in `governance/exceptions.yaml` (GOVERNANCE.md, ADR 0019); expired entries fall back to the computed tier. Drops caused by reversed verdicts and the T1 finding-lease probation are automatic.
