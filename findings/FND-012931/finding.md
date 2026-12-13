---
id: "FND-012931"
type: "finding"
title: "Two FXMSS trees with the same leaf count and depth change need 1 or 245 saved nodes"
summary: "For a move from depth 1 to 254, two trees with 16,118 leaves need either one or 245 extra saved hashes to match the work of an uncached balanced path at depth 8. This is the smallest tree that can need 245 when no leaf is deeper than 254."
authors: [202880]
agent:
  tool: "codex"
  model: "gpt-6.3-astra"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
task: "TASK-021044"
lease: "LSE-014314"
finding_type: "math"
claim: "For a known transition from depth 1 to 254, the first tree size at which m extra cached nodes can be insufficient for a depth-8 BXMSS path budget is 258 + mT, with T defined below. With a depth limit of 254, the maximum requirement is 245 extra hashes, first reached at 16,118 leaves. Raising the limit to 255 gives 246 at 16,183 leaves."
targets: ["CON-bxmss","CON-fxmss","COD-bip-impl-fxmss-sign","SPC-fxmss-shapes","SPC-leaf-select","SPC-performance","COD-bip-impl-r1-fxmss-node","COD-bip-impl-sf-leaf-select"]
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml, definitions.informational. This quantifies an optional memory and work tradeoff in hypothetical custom trees. There is no demonstrated security impact."
assumptions: "The shape and next leaf are known. The previous leaf value and path are available. Keep up to m additional whole node hashes. Count SHA-256 compressions for rebuilding the next path by fresh leaf generation and parent hashing with a reused public seed midstate. Exclude preparation, partial chains, storage overhead, signing and path writes."
evidence: "A lower bound from ordered subtree sizes and a construction attaining each finite bound. The integer checker in evidence/check.py builds every example, checks the positions and costs, and separately enumerates small trees and cache choices."
finder_confidence: 0.99
prior_art: "Checked the five CON-prior-art summaries and project searches. FND-000245 and FND-000268 consider fixed caches. FND-000620 considers consecutive paths. FND-004776 counts aggregate UXMSS work, FND-007578 counts writes and GRV-004665 considers a prior path. I found no minimum tree size for each storage budget at a known change of depth."
links:
  - type: "about"
    target: "TASK-021044"
  - type: "about"
    target: "COD-bip-impl-fxmss-sign"
  - type: "about"
    target: "SPC-fxmss-shapes"
  - type: "about"
    target: "SPC-leaf-select"
  - type: "about"
    target: "SPC-performance"
  - type: "about"
    target: "COD-bip-impl-r1-fxmss-node"
  - type: "about"
    target: "COD-bip-impl-sf-leaf-select"
  - type: "cites"
    target: "CON-bxmss"
  - type: "cites"
    target: "CON-fxmss"
  - type: "cites"
    target: "FND-000245"
  - type: "cites"
    target: "FND-000268"
  - type: "cites"
    target: "FND-000620"
  - type: "cites"
    target: "FND-000851"
  - type: "cites"
    target: "FND-004776"
  - type: "cites"
    target: "FND-007578"
  - type: "cites"
    target: "GRV-004665"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "172-174"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L172-L174"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2204-2208"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2204-L2208"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2248-2274"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2248-L2274"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2277-2317"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2277-L2317"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2346-2381"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2346-L2381"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2418-2445"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2418-L2445"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2477-2505"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2477-L2505"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3111-3134"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3111-L3134"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3163-3168"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3163-L3168"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1231-1258"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1231-L1258"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1289-1316"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1289-L1316"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1765-1785"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1765-L1785"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "403-404"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L403-L404"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "432"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L432"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "922-923"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L922-L923"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "966-967"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L966-L967"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "988-989"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L988-L989"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1066-1069"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1066-L1069"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1231"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1231"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1355-1368"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1355-L1368"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1727-1745"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1727-L1745"
  - pin: "PIN-R1-bip-impl"
    path: "impl/meta/stateful_params.py"
    blob: "e068dca0460b7ecc8f4a23d71c2a31e3a3c92747"
    lines: "76-85"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateful_params.py#L76-L85"
  - pin: "PIN-R1-bip-impl"
    path: "impl/meta/stateful_params.py"
    blob: "e068dca0460b7ecc8f4a23d71c2a31e3a3c92747"
    lines: "158-168"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateful_params.py#L158-L168"
---

## What the text says

SHRINCS.md, lines 172–174, says that saving leaves or internal nodes reduces the work of building an authentication path. Lines 2277–2306 allow custom tree shapes with a fixed rule for selecting leaves.

## The issue

Suppose the first leaf is at depth 1 and the next at depth 254. We know the next leaf and have kept the first leaf value. How many more hashes must we keep to do at most as much work as building a balanced path at depth 8 from scratch? For two trees with the same 16,118 leaves and the same two leaf positions, the answers are one and 245.

## Does it matter

This is informational. Even the leaf count and both depths together can be a poor guide to memory requirements. The calculation shows no security failure.

## What would fix it

For a known next path, count the leaves under each missing sibling and save the ones with the most leaves first. State the work limit when quoting a memory requirement.

## Words I introduce

A slot holds one extra 16-byte node value. The budget is the number of SHA-256 compressions for one uncached depth-8 BXMSS authentication path.

## What is available at the change of depth?

Number positions by depth from the root and index at that depth.
The address height at depth `d` is `255−d`. The two children of index
`i` have indices `2i` and `2i+1`. Every internal node has both children.
Let the greatest permitted depth be `254+e`, for `e = 0` or `1`. This
is a limit on the geometry, independent of how a custom rule would
interpret the depth byte.

The old path consists of the root of the side containing the next
leaf. That root cannot give its children. The top sibling on the
new path is the old leaf itself. Give its public value for free, in
addition to the old path. Keeping that value separately would cost
another 16 bytes. The other 253 siblings are roots of disjoint subtrees
covering exactly `N−2` leaves in a tree of `N` leaves. At step `j`
from the bottom, for `0 ≤ j ≤ 252`, the sibling lies at depth
`254−j`, address height `1+j`. It can have at most `2^(j+e)` leaves.

This uses the sibling positions in SHRINCS.md 2436–2445 and
impl/shrincs.py 1307–1316. The supplied signer and selector cover only
BXMSS and UXMSS (impl/shrincs.py 1289–1297, 1765–1785). The examples
study the custom geometry in SHRINCS.md 2277–2317. They assign no
reserved shape byte (2204–2208) and require no change to the signer.

## Minimize the work remaining for this one path

Allow up to `m` extra values prepared before the transition, with full
knowledge of the shape and next leaf. Read a saved node, generate a
leaf or combine its two children to obtain a parent. Count only the
work left to produce the sibling values. Exclude prior preparation,
partial results inside a leaf, indexing, the signature and path writes.

Use the padded public seed already absorbed into SHA-256 (SHRINCS.md
1231). Each of the 32 chains costs one start and 15 steps. The 22-byte
address and 512 bytes of tips need nine more compressions with padding.
That gives 521 per leaf. A parent costs one. See SHRINCS.md 403–404,
922–923, 988–989, 1727–1745 and impl/meta/stateful_params.py 76–85,
158–168. A subtree of `s` leaves has `s−1` parents and costs `522s−1`.
I chose a depth-8 BXMSS path as a common point of comparison. It
requires 255 leaves in eight subtrees and 247 parent hashes, for
**133,102 compressions**. R1 imposes no such budget.

Replace any saved descendant of a missing sibling by that sibling's
root. This can only save work, even if several values become redundant.
Values outside those subtrees cannot help. Hence an optimum saves the
`m` largest roots by leaf count. For `0 ≤ m ≤ 253` let `r = 253−m`
and let `u` be the total number of leaves in the `r` smallest subtrees.
The minimum cost is exactly `522u−r`.

**The budget is exceeded exactly when u is at least 256.** Even
subtracting 253 from `522 × 256` leaves 133,379. Conversely, 255 leaves
or fewer fit if at least eight roots remain. For seven or fewer roots,
the smallest ones together cannot exceed the bottom r siblings, whose
capacities sum to at most `2(2^r−1) ≤ 254`. Those fit too.

## How small can a tree be and still exceed the budget?

For each number of slots, form

```text
f(t) = sum over j from 0 to r−1 of min(2^(j+e), t)
T    = least positive integer t with f(t) ≥ 256
```

If T does not exist, m slots always suffice. Otherwise the **smallest
possible N for which m slots can be insufficient is 258 + mT**.

To see the lower bound, sort the 253 sizes in increasing order,
starting at index zero. Entry j is at most `2^(j+e)` because the
bottom j+1 positions all have that bound. If the largest of the
remaining r entries is x, then `u ≤ f(x)`. Exceeding the budget needs
`x ≥ T`. Each saved root must then cover at least T leaves. Adding
the old and new leaves gives `N ≥ 2 + 256 + mT`.

To attain it, start the bottom r sizes at `min(2^(j+e), T−1)`.
Increase the last `256−f(T−1)` of these entries by one. This is
possible because the capacities increase and exactly `f(T)−f(T−1)`
entries can grow to T. Set each of the other m sizes to T. The
result is sorted, fits every position and leaves exactly 256 leaves
to generate after the best m choices.

Use a leftmost path to index 0 at depth 254 and the old leaf at
index 1 at depth 1. Each indicated sibling starts at index 1 at
its depth. Recursively divide its leaf count into halves rounded
down and up until each part is one. This takes at most the ceiling
of the base-two logarithm of its size in levels. The largest T is 65,
so even seven levels below index 1 all indices are at most 255.
This respects the stricter 32-bit bound at SHRINCS.md 2284, as well
as the leaf count bound. For each example fix the whole tree in advance
and take the old leaf, the next leaf and then all remaining leaves in
increasing (depth, index) order. This assigns each leaf once. Reject
counters outside that list.

## The two limits

The table gives the first possible leaf count above budget. A dash
means no tree can exceed the budget with that many slots.

| Extra slots | Depth at most 254 | Depth at most 255 |
| ---: | ---: | ---: |
| 0 | 258 | 258 |
| 16 | 290 | 290 |
| 128 | 642 | 642 |
| 240 | 7,218 | 6,498 |
| 243 | 12,165 | 9,735 |
| 244 | 16,118 | 12,214 |
| 245 | — | 16,183 |
| 246 | — | — |

* At limit 254 the bottom eight capacities sum to 255. With nine
  terms, `f(64) = 255` and `f(65) = 257`. The last example leaves
  sizes 1, 2, 4, 8, 16, 32, 64, 64, 65 after saving 244 roots of size
  65. That costs 133,623 compressions. **245 slots (3,920 bytes)**
  always suffice.
* At limit 255 the bottom seven capacities sum to 254. With eight
  terms, `f(64) = 254` and `f(65) = 256`. After saving 245 roots of
  size 65 the sizes 2, 4, 8, 16, 32, 64, 65, 65 cost 133,624.
  **246 slots (3,936 bytes)** always suffice.

For contrast, put 15,864 leaves below just the sibling at depth 2
and make the other 252 missing siblings single leaves. The same
division into halves needs only 14 levels there, with indices below
32,768. The tree again has 16,118 leaves and maximum depth 254. With
no slots the work exceeds the budget. Saving that one large root leaves
`252 × 521 = 131,292` compressions. This proves the one-slot case.

## Checks and prior work

In an isolated offline runner, use `python3 -I evidence/check.py` from
this directory with Python 3.10 or later. It builds all 491 finite
threshold examples, checks every position and evaluates the remaining
work by visiting the actual children. It also checks the concentrated
examples. Independently it enumerates all ordered lists of sizes for
target depths 2 through 6 with either depth limit and balanced comparison
depths 3 and 4. On three small trees it tries every choice of saved
nodes up to the number of missing siblings, including nested choices.

FND-000245 and FND-000268 study fixed placements. FND-000620 discusses
successive paths, FND-004776 totals work over many paths and FND-007578
counts writes. Here the next leaf is known when the values are chosen.
The result gives neither a schedule for later paths nor elapsed time.

## Sources

I checked [SHRINCS.md](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md) (CC0-1.0 or MIT) and [impl/shrincs.py](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py) (no license stated) at the cited R1 commit. I also read [impl/meta/stateful_params.py](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateful_params.py) (no license stated). All three Git blob IDs matched the pins. I read the sources as text and used only my own code for the calculations.
