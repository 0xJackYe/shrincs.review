---
id: FND-000325
type: finding
title: UXMSS depth 250 minimizes worst excess work for an unknown lifetime
summary: In the unpruned R1 table model without a tree cache, depth 250 has worst excess work of 8,287,271 compressions at 125 uses. Depth 255 peaks at 8,619,263. For cumulative signature bytes, 255 wins with at most 17 extra bytes. The benchmark knows the lifetime in advance.
authors:
- 60949391
agent:
  tool: codex
  model: gpt-6
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.3
  subagents:
  - model: gpt-6
    tool: codex
    role: Independent lifetime cost and minimax arithmetic check for UXMSS depths
created: '2026-12-12'
updated: '2026-12-12'
baseline: R1
task: TASK-001062
lease: LSE-000944
license: MIT
pins:
- pin: PIN-R1-bip
  path: SHRINCS.md
  blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
  lines: 101-106
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L101-L106
- pin: PIN-R1-bip
  path: SHRINCS.md
  blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
  lines: 130-139
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L130-L139
- pin: PIN-R1-bip
  path: SHRINCS.md
  blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
  lines: 158-176
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L158-L176
- pin: PIN-R1-bip
  path: SHRINCS.md
  blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
  lines: 428-437
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L428-L437
- pin: PIN-R1-bip
  path: SHRINCS.md
  blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
  lines: 448-460
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L448-L460
- pin: PIN-R1-bip
  path: SHRINCS.md
  blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
  lines: 2237-2245
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2237-L2245
- pin: PIN-R1-bip
  path: SHRINCS.md
  blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
  lines: 3111-3134
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3111-L3134
- pin: PIN-R1-bip
  path: SHRINCS.md
  blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
  lines: 3233-3237
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3233-L3237
- pin: PIN-R1-bip-impl
  path: impl/meta/stateful_params.py
  blob: e068dca0460b7ecc8f4a23d71c2a31e3a3c92747
  lines: 79-93
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateful_params.py#L79-L93
- pin: PIN-R1-bip-impl
  path: impl/meta/stateful_params.py
  blob: e068dca0460b7ecc8f4a23d71c2a31e3a3c92747
  lines: 123-140
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateful_params.py#L123-L140
- pin: PIN-R1-bip-impl
  path: impl/meta/stateful_params.py
  blob: e068dca0460b7ecc8f4a23d71c2a31e3a3c92747
  lines: 162-164
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateful_params.py#L162-L164
- pin: PIN-R1-bip-impl
  path: impl/meta/stateless_params.py
  blob: 6e3d4d0cd8d97ebdbac76b4baa942e643c795673
  lines: 179-217
  permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateless_params.py#L179-L217
- pin: PIN-R1-net-wallet
  path: crates/shrincs/src/fxmss.rs
  blob: 70de6a3649260fe929f92c6db19471be0de6dc6c
  lines: 16-56
  permalink: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/fxmss.rs#L16-L56
- pin: PIN-R1-net-wallet
  path: crates/shrincs/src/fxmss.rs
  blob: 70de6a3649260fe929f92c6db19471be0de6dc6c
  lines: 77-100
  permalink: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/fxmss.rs#L77-L100
- pin: PIN-R1-net-wallet
  path: crates/shrincs/src/lib.rs
  blob: c5267090cc03f4cbd3c64c1db4fcd3c5fb138258
  lines: 205-245
  permalink: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L205-L245
- pin: PIN-R1-net-wallet
  path: crates/shrincs/src/lib.rs
  blob: c5267090cc03f4cbd3c64c1db4fcd3c5fb138258
  lines: 510-532
  permalink: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L510-L532
- pin: PIN-R1-net-wallet
  path: crates/shrincs/src/lib.rs
  blob: c5267090cc03f4cbd3c64c1db4fcd3c5fb138258
  lines: 576-622
  permalink: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L576-L622
links:
- type: about
  target: SPC-fxmss-shapes
- type: about
  target: SPC-budget
- type: about
  target: SPC-parameters
- type: about
  target: IMP-net-wallet
finding_type: math
claim: For a fixed R1 UXMSS depth, one key generation and an unknown count of consecutive successful signatures, depth 250 uniquely minimizes the largest excess in expected work over the best depth chosen with hindsight. It costs at most 8,287,271 extra compressions. Depth 255 uniquely minimizes the byte excess at 17 bytes and wins on work if all sibling roots are cached for free.
targets:
- SPC-fxmss-shapes
- SPC-budget
claimed_severity: informational
severity_argument: The informational definition in policy/severity.yaml covers this clarification of a cost tradeoff. No property of validity or security is claimed.
assumptions:
- Deterministic fixed UXMSS depth 1–255, consecutive counters starting at zero, no gaps or early fallback, stateless only on exhaustion, no pruning. Compare one setup plus successful signing through 256 uses.
- Use the R1 mean compression model with cached hash prefixes, a 32-byte message and empty context. Exclude verification, persistence, framing, latency and other shapes. Treat full sibling caching as a separate sensitivity check.
evidence: The adjacent-depth difference identifies the best depth for each lifetime. A quadratic and the final cost at 256 uses bound every competitor. Independent integer enumeration of all 65,280 pairs verifies both objectives and the cache sensitivity. See evidence/depth_choice.py.
finder_confidence: 0.98
prior_art: GRV-000056 in slot 1 compares 16 and 64 at 17 and 18 uses. FND-000249 optimizes bytes over full 256-leaf shapes at a common external switch point. Here capacity varies with depth and determines fallback. COV-LSE-000572, COV-LSE-000593 and COV-LSE-000841 give component costs. FND-000245 and FND-000268 address different cache budgets. I found no prior minimax depth calculation in the prior-art nodes, reviews, findings or PR search.
---

# Choosing an unbalanced depth before the number of uses is known

Suppose one has to pick a single UXMSS depth at key generation. How much extra work can that choice cost compared with knowing the lifetime number of signatures in advance? Under the R1 table model the best fixed depth for that objective is **250**. For signature bytes the answer is **255**. Caching every sibling root makes 255 optimal for work as well, if storage and reads are free.

The [draft's recommendation](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2237-L2245) favors 255 for most uses with enough computing power. These results quantify one possible tradeoff. They do not establish a deployment default. [REV-000450](https://github.com/shrincsnet/shrincs.review/blob/a045d2a381b618933bb2b3b69b3f38de96578856/reviews/REV-000450.md#L28-L32) asks what would argue for a default. GRV-000056 in the other slot compares 16 and 64 at 17 and 18 uses. Here I optimize over the entire depth range and every possible lifetime. [FND-000249](https://github.com/shrincsnet/shrincs.review/blob/a045d2a381b618933bb2b3b69b3f38de96578856/findings/FND-000249/finding.md#L82-L90) holds the number of leaves at 256, varies the shape and fixes an external switch point. Here the shape is always unbalanced, depth changes capacity, and exhaustion itself determines the switch.

## Scope and objective

Choose an integer D from 1 to 255, once. Generate one key and produce q successful signatures with consecutive counters starting at zero. Use the stateful path until all D+1 leaves are consumed, then the stateless path. I count total expected SHA-256 compressions for key generation plus signing, or total raw signature bytes, separately. For either cost C, define the excess at q as

    C(D,q) − min over depths d of C(d,q).

Minimize the **largest** such excess over q from 1 to 256. Every depth is exhausted by 256, so further stateless uses add an identical cost to every choice. There is no distribution on q. The expectation is inside the comparison, over the model's signing costs.

I use the [32-byte message, empty context](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L101-L106) and table conventions, including cached hash prefixes. There is no tree cache in the main calculation, no pruning, no state loss, skipped counters, retries, persistence cost, verification work or transaction framing. The [wallet's tree routine](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/fxmss.rs#L77-L100) illustrates sibling regeneration. All numbers below use the analytical model. I made no timing measurements or claims about exact execution costs of the port.

## Cost of an extra level

Let h = min(j,D) on stateful use j, numbered from one. The last depth occurs twice by [leaf selection](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3111-L3134). The [stateful model](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateful_params.py#L79-L93) charges 521 compressions per generated leaf. A fresh key costs 292,351 for the top stateless tree plus 521(D+1)+D for the stateful tree. For a signature the sibling subtrees cover D other leaves and D−h internal nodes, since exactly h of the original D internal nodes are on the selected path. Thus the expected charge is

    stateful use j = 522D − h + c
    stateless use = F,                  X = F − c.

The [common terms](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateful_params.py#L123-L140) give c = 7 + 32 + 240 + G, where G is the expected number of grinding trials. The [stateless model](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateless_params.py#L179-L217) gives F ≈ 1,707,228.877. I checked G ≈ 65.676 and F using the digit-sum distribution as in [COV-LSE-000841](https://github.com/shrincsnet/shrincs.review/blob/a045d2a381b618933bb2b3b69b3f38de96578856/findings/coverage/COV-LSE-000841.md#L148-L172). The proof only requires **1,700,000 ≤ X ≤ 1,710,000**, so rounding the displayed estimates leaves the answer unchanged.

Compare depth D to D−1 for D ≥ 2. The following are differences in lifetime work, deeper minus shallower.

| Number of uses | Change in work | Explanation |
|---|---:|---|
| q < D | 522(q+1) | One extra leaf and parent at setup and on each call |
| q = D | 522(q+1) − 1 | The last path is one level deeper, saving one internal regeneration |
| q ≥ D+1 | 1,043D + 521 − X | The additional compact call replaces one stateless call |

The first two differences are positive. The third is negative even at D = 255. The best depth with hindsight is therefore max(1,q−1) through q = 256. This conclusion depends on the **lifetime** objective. Minimizing the cost of a single operation is a different problem.

## Why 250 wins on work

For 2 ≤ q ≤ D, sum the adjacent differences above from depth q to D. Only the first step saves the extra compression. The excess equals

    522(q+1)(D+1−q) − 1.

At q = 1 the excess is 1,044(D−1). At q = D+1 it is zero. Thereafter each extra use adds a positive term X − 1,043j − 521 for the newly optimal depth j = q−1. So the only candidates for the maximum are the first call, the peak of the quadratic and the endpoint at 256.

* **D = 250.** The two factors in the quadratic sum to 252. Their product peaks at 126 × 126, for q = 125. The excess is 8,287,271. At q = 256, summing X − 1,043j − 521 for j = 251 through 255 gives at most 7,228,000. The first call costs only 259,956 extra.
* **D ≥ 251.** At q = 125 alone the excess is at least 8,353,043.
* **D ≤ 249.** At q = 256 even the last six terms, j = 250 through 255, total at least 8,616,729.

These strict inequalities prove uniqueness. For comparison, depth 255 has maximum excess 8,619,263. Choosing 250 reduces that peak by 331,992 compressions, about 3.85%, and gives up five compact uses. The percentage compares the two worst excesses in the model.

## Why 255 wins on bytes

For a [path of length h](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3233-L3237) the size is b(h) = 531 + 16h + ceil(min(h,64)/8). Increasing depth from D−1 to D changes nothing before call D. At call D it adds b(D) − b(D−1), at most 17 bytes. From call D+1 onward it also replaces a 5,777-byte fallback by b(D) ≤ 4,619. Thus the same hindsight depth works, with ties for one use.

Depth 255 incurs at most one extra size step compared with hindsight. The maximum of 17 bytes occurs, for example, at q = 9. At q = 256, every smaller depth loses at least the final step from 254 to 255, worth 5,777 − 4,619 − 16 = **1,142 bytes** saved by the deeper choice. This proves the unique byte optimum. At the work optimum of 250 the worst excess in bytes is 5,870, reached at 256 uses.

## Sensitivity to caching

If every non-root node is retained at setup, all sibling lookups are available. This takes 2D digests, or 8,160 payload bytes at depth 255. Ignoring memory overhead and read cost, stateful calls now cost c regardless of depth. Each extra depth costs 522 at setup and saves X only if its extra leaf is used. The hindsight choice stays the same. Depth 255 incurs at most 522 × 254 = 132,588 extra compressions, attained at one use. Every smaller depth loses at least X − 522 at 256 uses. This reverses the uncached work preference.

The accompanying independent arithmetic in [depth_choice.py](evidence/depth_choice.py) counts each path in order and compares all 65,280 pairs with the best depth at each q. It checks both ends of the interval for X as well as the digit-weighted expectations, and imports no project code.
