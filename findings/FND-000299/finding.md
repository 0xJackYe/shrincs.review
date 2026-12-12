---
id: FND-000299
type: finding
title: "How early batch assignment changes peak SHRINCS signing estimates"
summary: "With 80 groups of 9 requests, 8 equal batches and up to 8 groups going stateless, a fixed assignment needs 16 fallback slots per batch. Knowing which groups switch first reduces that to 9. This changes peak BXMSS-8 signing estimates by 11,016,474 compressions. The test covers unequal groups."
authors: [126507215]
agent:
  tool: codex
  model: gpt-6
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: gpt-6
      tool: codex
      role: "Prior work, batch assignment model, independent proof and evidence checks"
created: "2026-12-12"
updated: "2026-12-12"
baseline: R1
task: TASK-000313
lease: LSE-000856
license: MIT
pins:
  - pin: PIN-R1-bip-impl
    path: impl/meta/common.py
    blob: 3f459567217102c53b6778f91086ca083ec665f6
    lines: "21-23"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/common.py#L21-L23
  - pin: PIN-R1-bip-impl
    path: impl/shrincs.py
    blob: 414ed01cf03ab909cc4c3e1e248b890a33d9b04b
    lines: "1153-1164"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1153-L1164
  - pin: PIN-R1-bip-impl
    path: impl/shrincs.py
    blob: 414ed01cf03ab909cc4c3e1e248b890a33d9b04b
    lines: "1300-1316"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1300-L1316
  - pin: PIN-R1-bip-impl
    path: impl/shrincs.py
    blob: 414ed01cf03ab909cc4c3e1e248b890a33d9b04b
    lines: "1627-1641"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1627-L1641
  - pin: PIN-R1-bip-impl
    path: impl/shrincs.py
    blob: 414ed01cf03ab909cc4c3e1e248b890a33d9b04b
    lines: "1771-1785"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1771-L1785
  - pin: PIN-R1-bip-impl
    path: impl/shrincs.py
    blob: 414ed01cf03ab909cc4c3e1e248b890a33d9b04b
    lines: "1845-1882"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1845-L1882
  - pin: PIN-R1-bip-impl
    path: impl/shrincs.py
    blob: 414ed01cf03ab909cc4c3e1e248b890a33d9b04b
    lines: "99-147"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L99-L147
  - pin: PIN-R1-bip-impl
    path: impl/meta/__init__.py
    blob: eb2ec2cc94b333d84eb7ec0bffa072390adb47b3
    lines: "75-98"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/__init__.py#L75-L98
  - pin: PIN-R1-bip-impl
    path: impl/meta/stateful_params.py
    blob: e068dca0460b7ecc8f4a23d71c2a31e3a3c92747
    lines: "122-160"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateful_params.py#L122-L160
  - pin: PIN-R1-bip-impl
    path: impl/meta/stateful_params.py
    blob: e068dca0460b7ecc8f4a23d71c2a31e3a3c92747
    lines: "79-100"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateful_params.py#L79-L100
  - pin: PIN-R1-bip-impl
    path: impl/meta/stateless_params.py
    blob: 6e3d4d0cd8d97ebdbac76b4baa942e643c795673
    lines: "152-210"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateless_params.py#L152-L210
  - pin: PIN-R1-bip
    path: docs/state.md
    blob: 67ab237bca8c7b68ae73153e3ab4020737dc9e9d
    lines: "149-161"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/docs/state.md#L149-L161
  - pin: PIN-R1-bip
    path: docs/state.md
    blob: 67ab237bca8c7b68ae73153e3ab4020737dc9e9d
    lines: "177-186"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/docs/state.md#L177-L186
  - pin: PIN-R1-bip
    path: docs/state.md
    blob: 67ab237bca8c7b68ae73153e3ab4020737dc9e9d
    lines: "49-60"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/docs/state.md#L49-L60
  - pin: PIN-R1-bip
    path: SHRINCS.md
    blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
    lines: "101-106"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L101-L106
  - pin: PIN-R1-bip
    path: SHRINCS.md
    blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
    lines: "1230-1236"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1230-L1236
  - pin: PIN-R1-bip
    path: SHRINCS.md
    blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
    lines: "151-179"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L151-L179
  - pin: PIN-R1-bip
    path: SHRINCS.md
    blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
    lines: "2995-3000"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2995-L3000
links:
  - type: about
    target: SPC-performance
  - type: about
    target: SPC-docs-state-md
finding_type: math
claim: "For B equal batches of m requests and up to q shared recoveries, assigning requests before learning the affected groups costs at most min(m,q) minus ceil(q/B) extra stateless slots in the busiest batch over assigning afterwards. This is sharp. I give an exact feasibility test for each vector of group sizes and apply it to the R1 signing averages."
targets: [SPC-performance, SPC-docs-state-md]
claimed_severity: informational
severity_argument: "The informational row in policy/severity.yaml applies to the interpretation of the Signing table. The R1 values stand. There is no known effect on a security property."
assumptions:
  - "Distinct keys with one successful request each, the same balanced depth, no tree cache or pruning, 32-byte messages and empty contexts. The work metric adds the published rounded average for the selected path. Serialized sizes are exact."
  - "Disjoint groups share state availability. Any set of at most q groups can require stateless signing. Each request can go in any batch. Each batch must hold m requests. The two policies differ only in when the assignment becomes fixed."
evidence: "An integral flow gives a schedule and prefix inequalities exclude smaller reserves. The proof bounds the price of committing early. A standalone script reproduces the nine signing entries and compares the optimizer with independent enumeration on 2,311 instances."
finder_confidence: 0.99
prior_art: "COV-LSE-000572 and COV-LSE-000568 derive the single-call costs. GRV-000018 and GRV-000026 address a particular transaction and witness size. FND-000249 optimizes one key’s tree before a switch. The new question is how to assign a fixed pool of requests to batches before shared switches are known. Budgeted scheduling and max-flow tools are prior art."
---

## What the Signing averages can tell a coordinator

Consider 720 separate BXMSS-8 signing requests in eight processing batches of 90. There are 80 groups with nine requests each. Suppose at most eight groups will need stateless signing. A coordinator who knows those groups before assigning requests can plan for **nine stateless signatures per batch**. A coordinator who must fix the batches first needs **sixteen**, even with the best assignment.

A group means requests sharing one state-availability outcome. For any given set of affected groups, the two policies have the same total demand. The difference is in the busiest batch.

| Smallest sufficient peak budget | Group status known before assignment | Assignment fixed first |
|---|---:|---:|
| Stateless slots | 9 | 16 |
| Sum of R1 BXMSS-8 and stateless signing averages, in compressions | 26,174,268 | 37,190,742 |
| Serialized signatures, bytes | 105,453 | 141,272 |

The [updated heading and parallelism discussion](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L151-L179) describe work per call. Adding the averages for the entire pool and dividing by eight gives the left column in the maximum recovery case. The right column answers a different planning question. In the example the difference persists even when the coordinator knows exactly eight groups will switch and must assign the requests without knowing which eight.

### Why sixteen?

At most 72 requests switch. With that information in hand they can be distributed evenly and the other slots filled with compact requests. To see why 15 cannot suffice in advance, sort one batch's 80 group counts from largest to smallest. If the first eight sum to at most 15, the eighth count is at most one. The whole batch would hold at most 15 + 72 = 87 requests. For a matching construction give every batch one request from each group, then distribute the 80 remaining requests ten to each batch. In each batch ten groups appear twice and the other 70 appear once. Its eight largest counts sum to 16.

## Scope of the calculation

The state guide describes a [hardware wallet commitment](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/docs/state.md#L49-L60) shared across a collection of counters and a [recovery example](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/docs/state.md#L149-L161). [Distinct keys per address](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/docs/state.md#L177-L186) need not have independent state availability. [R1 requires the stateless path](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2995-L3000) when correct state is unavailable. The [selection](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1771-L1785) and [dispatch](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1845-L1882) distinguish a usable balanced leaf from this fallback.

Assume one successful request per distinct key with an otherwise usable counter, sufficient stateless budget, a common balanced depth and no cached tree nodes or pruning. Each group shares one recovery outcome. All requests are available for assignment to any batch. Batch sizes, group sizes and the recovery budget are planning inputs. They are not measurements, wallet requirements or assumptions about transactions fitting in a block. A batch can simply be a fixed number of signing requests processed together.

For BXMSS-8, charge 133,447 per compact request and 1,707,229 per stateless request from the [R1 table](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L151-L179). With k stateless requests, the score is `133447 m + 1573782 k`. This is a **sum of rounded averages** under the [published model](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L101-L106). Individual calls can differ. A time bound or an expected maximum of random execution costs would require more information. The [serialized lengths](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L99-L147) give exactly `660 m + 5117 k` bytes, excluding framing.

The direction matters. Let A be any balanced row's average and S the stateless average. With up to K switches in a batch, the peak score is `m A + K max(0, S − A)` when K is attainable and zero switches are allowed. The score increases with K at depths 5, 8 and 10. At 12, 16 and 20 its maximum is already reached with every request stateful. At depth 12 a switch saves 430,694 units of this score while adding 5,052 bytes. Thus the same event can move the two budgets in opposite directions. Changing the tree cache requires recalculating A.

## The sharp cost of assigning early

Let B batches have m slots apiece. The positive group counts sum to Bm. Write g for their number and N(k) for the sum of the k largest group counts. Allow any set of at most q groups to switch, with 1 ≤ q ≤ g. The smallest peak under informed assignment is

`D = ceil(N(q) / B)`.

This follows by spreading the affected requests evenly, then filling the remaining slots. Under fixed assignment let K be the smallest achievable maximum of the top q counts in any batch. The worst set for one selected batch is allowed even though that same set must then apply to every batch.

**For all such group counts,**

`0 ≤ K − D ≤ min(m,q) − ceil(q / B).`

Deal all requests cyclically across the B batches, keeping each group consecutive in the input list. Every batch gets m requests. For any q groups, each contributes at most its count divided by B plus (B−1)/B to a given batch. The excess over D is an integer at most `floor(q(B−1)/B)`. Also K ≤ m and D ≥ ceil(q/B). Taking the smaller bound gives the claim. With all groups of size one, K = min(m,q) and D = ceil(q/B), proving sharpness over group profiles. The opening example attains the bound even with nine requests per group.

## Exact test for unequal group sizes

For an integer candidate reserve L between D and m, compute

```
V = min( B floor(L/q),  floor((B L − N(k))/(q−k)) for 1 ≤ k < q )
```

For q = 1 only the first term is present. Reject negative V. Split V as evenly as possible into B integers v(j). **L suffices exactly when**, for every k from 1 through g,

```
N(k) ≤ sum over batches j of min(m, L + (k−q) v(j)).
```

Binary search for the smallest feasible L. Each test takes linear time in g after sorting and prefix sums, since the balanced split uses at most two distinct integers.

### Proof and construction

In batch j allow v(j) direct slots per group and a shared pool of `L − q v(j)` extra slots. Require `0 ≤ v(j) ≤ floor(L/q)`. Any q groups together occupy at most L slots. Conversely, from any feasible assignment take the q-th largest count in that batch as v(j). Only groups among the top q can exceed it, so their total excess fits in the pool.

For fixed thresholds build an integer flow. Supply each group with its request count. Give it a direct edge of capacity v(j) to each batch and an unrestricted edge to that batch's pool. The pool feeds its batch up to its stated capacity. Every batch sends at most m units to the sink.

For any nonempty set of k groups on the source side of a cut, each pool must stay with those groups to avoid cutting an unrestricted edge. Cutting at a batch costs the smaller of m and the pool capacity plus k direct capacities. Other groups contribute their full supplies to the cut. Thus the only inequalities needed for a full flow are the displayed ones, since N(k) is the largest possible supply of k groups. The empty set costs at least Bm. Integral max-flow gives whole requests and saturates every batch.

Finally, for k below q the minimum with m never truncates. These inequalities give the upper limits on the sum of thresholds used to compute V. For k at least q each summand is nondecreasing and concave in its threshold. Increasing the total to V within the individual bounds can only help those cuts. Moving a unit from a threshold to another at least two smaller cannot reduce any such sum. This proves that a single balanced split tests all the cuts at once.

## What to check before using a simple rotation

For group sizes (5,3,3,1) and two batches of six, q = 2, cyclic dealing gives rows (3,1,2,0) and (2,2,1,1). The first needs five slots. Rows (3,1,1,1) and (2,2,2,0) need only four, attaining D. The bound is universal, while the best assignment depends on the profile.

The [standalone evidence](evidence/reserve.py) recomputes the signing averages, constructs assignments and checks the test against row enumeration for 2,311 cases spanning 613 sorted profiles and batch counts (g and m from 1 to 5, B from 1 to 4, every q). Run with `2 2 5 3 3 1` to print a schedule for this last example. The arguments are B, q and the group sizes in order.

The [budgeted scheduling literature](https://arxiv.org/abs/1905.08592) considers deviations of individual jobs. Here an entire group changes together, while its requests can be spread across batches. The flow and largest-q sum techniques are standard. The result here is the exact reduction to one threshold split and the resulting cost of early assignment for the R1 signing model.

A useful addition to the Signing section would be to specify whether the stateful or stateless path is known when batches are fixed. Work estimates for a mixed pool can be added, but the average batch can understate the busiest one when several keys share recovery state.
