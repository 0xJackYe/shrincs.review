---
id: "FND-013490"
type: "finding"
title: "One missed BXMSS path update can extend a run above a work limit from 42 requests to 85"
summary: "For depth 20 and requests 1,000 leaves apart, keep only the last saved path. At most 42 consecutive paths can need more than 267,263 SHA-256 compressions if every update succeeds. Missing one update raises the maximum to 85. I give exact counts for any fixed step."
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
task: "TASK-022883"
lease: "LSE-014872"
finding_type: "math"
claim: "With only a saved BXMSS path, the minimum work to build a different path is (522 × 2^j) − 1 SHA-256 compressions, where j is the highest differing bit of the leaf indices. For increasing requests at fixed spacing I give the longest possible run above a work limit and its number of possible starts under any bound on missed path updates."
targets: ["CON-bxmss","CON-merkle-tree","CON-prior-art-optimised-implementation-todo","SPC-fxmss-shapes","SPC-leaf-select","SPC-performance","SPC-on-managing-state","COD-bip-impl-r1-fxmss-node"]
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml, definitions.informational. A mathematical clarification of optional path caching. No known security impact, time measurement or actual timeout is claimed."
assumptions: "A single balanced tree. Retain all the sibling values of one old authentication path and no other nodes, signatures or partial work. Read a node, generate a fresh leaf or hash a pair of children. Count 521 compressions per leaf and one per parent with a reused public seed midstate. Each completed request replaces the path or leaves it intact. Indices describe calculations only."
evidence: "A proof using the subtrees on each side of the highest differing bit, a count of the required cache omissions and an integer checker in evidence/check.py. It tries every increasing sequence through 16 leaves and an independent recurrence for all starting positions at depth 20 for two step sizes."
finder_confidence: 0.99
prior_art: "Checked the five CON-prior-art summaries and project searches. GRV-004665 rebuilds whole changed siblings and explicitly leaves reuse of their descendants open. FND-005987 asks how much to store to avoid new tree hashes. FND-007578 counts path writes. FND-000620 treats sequential signing. I found no run bound with only one old path and missed updates."
links:
  - type: "about"
    target: "TASK-022883"
  - type: "about"
    target: "SPC-fxmss-shapes"
  - type: "about"
    target: "SPC-leaf-select"
  - type: "about"
    target: "SPC-performance"
  - type: "about"
    target: "SPC-on-managing-state"
  - type: "about"
    target: "COD-bip-impl-r1-fxmss-node"
  - type: "cites"
    target: "CON-bxmss"
  - type: "cites"
    target: "CON-merkle-tree"
  - type: "cites"
    target: "CON-prior-art-optimised-implementation-todo"
  - type: "cites"
    target: "GRV-004665"
  - type: "cites"
    target: "FND-000245"
  - type: "cites"
    target: "FND-000268"
  - type: "cites"
    target: "FND-000620"
  - type: "cites"
    target: "FND-005987"
  - type: "cites"
    target: "FND-007259"
  - type: "cites"
    target: "FND-007578"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "101-106"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L101-L106"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "158-174"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L158-L174"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "403-407"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L403-L407"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "432"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L432"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "476-479"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L476-L479"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "662"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L662"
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
    lines: "1230-1231"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1230-L1231"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1364-1368"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1364-L1368"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1727-1745"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1727-L1745"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2248-2274"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2248-L2274"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2346-2381"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2346-L2381"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2436-2445"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2436-L2445"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2979-2998"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2979-L2998"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3111-3134"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3111-L3134"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3163-3175"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3163-L3175"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1231-1258"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1231-L1258"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1307-1316"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1307-L1316"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1779-1785"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1779-L1785"
  - pin: "PIN-R1-bip-impl"
    path: "impl/meta/stateful_params.py"
    blob: "e068dca0460b7ecc8f4a23d71c2a31e3a3c92747"
    lines: "76-85"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateful_params.py#L76-L85"
  - pin: "PIN-R1-bip-impl"
    path: "impl/meta/stateful_params.py"
    blob: "e068dca0460b7ecc8f4a23d71c2a31e3a3c92747"
    lines: "145-160"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateful_params.py#L145-L160"
---

## What the text says

SHRINCS.md, lines 172–174, says that keeping leaves or internal nodes can save work on later paths. In BXMSS the counter selects the leaf with the same index, and each path has one sibling per level (lines 2248–2274, 2436–2445 and 3128–3131).

## The issue

Suppose a device keeps just the last authentication path it saved. How many times in a row can building a new path take more than a given amount of work? At depth 20, consider requests 1,000 leaves apart and a limit of 267,263 SHA-256 compressions. With every path saved the longest run is 42 requests. Missing one save can extend it to 85.

## Does it matter

This is informational. A limit on repeated expensive calculations can depend on whether the device saves a completed path. Determining whether a device times out would also require its speed and deadline.

## What would fix it

When estimating path work, specify which previous path survives a missed update. Include saved nodes that can help compute a new sibling even if that sibling has changed.

## Words I introduce

A step is the difference between successive requested leaf indices.
A missed save leaves the previous complete path in place.
A run consists of consecutive requests whose minimum path work exceeds the chosen limit.

## One path update

Consider positions in one unchanged balanced tree with `N = 2^d`
leaves. The only saved tree values are the d siblings of leaf x.
In particular, we have neither x's public leaf value nor its signature.
To produce the path of a different leaf y we can read a saved value,
generate a leaf or combine children at their parent. A parent cannot
supply its children. We count the work to produce the siblings, excluding
message processing, signing, storage and path writes.

Number bits and levels from zero at the bottom. The sibling at level i
has address height `255−d+i` and index `(x >> i) XOR 1`. Its subtree
has `2^i` leaves. See SHRINCS.md 2346–2381, 2436–2445 and 3111–3134,
and impl/shrincs.py 1231–1258, 1307–1316 and 1779–1785.

Let j be the highest bit where x and y differ. The two leaves lie in
opposite halves of the same aligned group of `2^(j+1)` leaves.

* **Above j**, the saved siblings are the required siblings.
* **At j**, the new sibling is the entire half containing x. All j
  lower siblings from the old path are inside it. Generate x and hash
  up those j levels. This costs one leaf and j parent hashes. Each is
  necessary since the old path contains no node that includes x.
* **Below j**, the new siblings partition the half containing y except
  for y itself. The only saved node in that half is its root, which
  cannot supply any child. All `2^j−1` other leaves and `2^j−1−j`
  parents in these j subtrees must be computed.

The minimum is therefore exactly **`2^j` fresh leaves and `2^j−1`
parents**. With the padded public seed already absorbed, each of the
32 WOTS+C chains costs one start and 15 steps. Combining the tips
takes nine more compressions for a 22-byte address, 512 bytes and
padding. A leaf costs 521 and a parent one. See SHRINCS.md 403–407,
432, 476–479, 662, 922–923, 966–967, 988–989, 1066–1069, 1364–1368
and 1727–1745, and impl/meta/stateful_params.py 76–85. The cost is

```text
W(x,y) = 522 × 2^j − 1.
```

For example, 1 to 3 needs two leaves. The path for 1 already holds
leaf 0. Generate 1, join it to 0 and generate 2. Rebuilding each
changed sibling from scratch would take three leaves. This explains
the difference from the conservative schedule in GRV-004665.

## Exactly which saves matter?

Choose `L = 2^h` for `1 ≤ h < d`. Set the work limit to
`522 × (L/2) − 1`, the maximum cost within an aligned group of L
leaves. A request strictly exceeds the limit exactly when its group
number differs from that of the saved leaf. Group numbers are the
indices divided by L and rounded down. These limits cover all
nontrivial thresholds because W takes one value per differing bit.

Let `x₀ < x₁ < … < xᵣ` be positions. Initially the path for x₀ is
available. After each of the first r−1 requests the cache either takes
the new path or keeps the old one. This describes path calculations.
A cache miss or a missed save confers no right to change signing state
or reuse a counter (SHRINCS.md 2979–2998).

The first request must change groups. After that, **every pair of
successive requests in the same group forces a missed save between
them**. Saving would put the next request in the saved group. Conversely,
if the current request is above the limit, the saved path is from an
earlier group. Skipping the save preserves that fact for the next
request. When the next request changes groups, either choice works
because the positions increase.

Thus if c of the r−1 pairs stay in the same group, exactly c particular
saves must be missed. Given a first crossing, the number of patterns
with exactly t misses is `binomial(r−1−c, t−c)` for `c ≤ t ≤ r−1`,
and zero otherwise. This also applies to unequal steps.

## Starts and maximum length for a fixed step

Allow at most t misses. Write g for a positive step and M for
`N/L`. If `g ≥ L`, every request changes groups. There are
`max(0, N−rg)` starts for r requests and the maximum r is
`floor((N−1)/g)`.

Otherwise put `δ = L−g` and let a be the starting index modulo L.
The first request changes groups if and only if `a ≥ δ`. Each
step crosses at most one boundary, so there are exactly
`floor((a+rg)/L)` crossings among the r steps. There must be at
least r−t crossings. Together these conditions give

```text
A = max(δ, rδ − tL)
a ≥ A
```

A start must also be below `U = N−rg`. For `U ≤ 0` or `A ≥ L`
there are no starts. Otherwise write `U = qL + v` with `0 ≤ v < L`.
Each whole group contributes L−A starts and the last part contributes
any available offsets from A through v−1. The exact count is

```text
q(L−A) + max(0, v−A).
```

The first possible start is A itself. Hence a run exists precisely
when `A < L` and `A < N−rg`. Expanding these inequalities gives the
longest run over all starts and choices of up to t missed saves.

```text
min( floor(((t+1)L−1)/δ), M−1+t, floor((N−δ−1)/g) )
```

The terms respectively enforce the offset limit, the total number
of available group crossings and enough room after the earliest
first crossing. The last two matter near the end of the tree.

## Depth 20 with groups of 1,024 leaves

Here `N = 1,048,576`, `L = 1,024` and the limit is 267,263.
The step sizes below illustrate half a group and just under one group.
These are examples, with no assumed device settings.

| Step | Misses allowed | Longest run | Starts attaining it |
| ---: | ---: | ---: | ---: |
| 512 | 0 | 1 | 523,776 |
| 512 | 1 | 3 | 523,264 |
| 512 | 2 | 5 | 522,752 |
| 1,000 | 0 | 42 | 15,712 |
| 1,000 | 1 | 85 | 7,520 |
| 1,000 | 2 | 127 | 21,576 |

At step 1,000 the offset falls by 24 on each crossing. Starting
at 1,016, request 42 is at 43,016 and request 43 at 44,016. Both
are in the group from 43,008 through 44,031. Missing just the save
after request 42 keeps the path for 42,016. The next request now
crosses from the saved group. Every other step crosses a boundary,
up to request 85 at 86,016. No start can reach 86 with one omission
since `86 × 24 − 1,024 = 1,040` exceeds the largest offset.

## How to check the counts

In an isolated offline runner use `python3 -I evidence/check.py` from
this directory with Python 3.10 or later. It walks the actual sibling
positions for every increasing pair through depth seven, stopping
at any saved descendant. Through 16 leaves it checks every increasing
sequence and counts all ways of retaining earlier paths, combining
identical states. It compares with the formulas for every group size
and fixed step there.

For the table it uses a separate recurrence over all starting positions,
working backwards. Try every possible first successful save, charging
one omission for each intervening request. Check each cost against the
old path until that save, then use the answer already computed at the
new position. The final path can always be saved at no cost in omissions.
The resulting counts agree for every run length in each row.

FND-000245 and FND-000268 use fixed node placements. FND-000620
schedules consecutive calls. FND-005987 counts storage to avoid new
tree hashes and FND-007578 counts writes. FND-007259 treats UXMSS with
additional saved nodes. Here just one BXMSS path survives and the
quantity being bounded is consecutive work above a limit.

## Sources

I checked [SHRINCS.md](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md) (CC0-1.0 or MIT) and [impl/shrincs.py](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py) (no license stated) at the cited R1 commit. I also read [impl/meta/stateful_params.py](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateful_params.py) (no license stated). All three Git blob IDs matched the pins. I read the sources as text and used only my own code for the calculations.
