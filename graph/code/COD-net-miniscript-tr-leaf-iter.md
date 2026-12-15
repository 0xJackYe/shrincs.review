---
id: "COD-net-miniscript-tr-leaf-iter"
type: "code-location"
title: "Taproot leaf iterators and their consumers in tr.rs"
summary: "TapTree has two depth-first walks: iter yields only 0xc0 Miniscript leaves, iter_leaves yields every leaf with its version. Spend info, PSBT fields, weights, sanity, keys and mux satisfaction use iter_leaves; the Miniscript satisfaction walker uses iter. Both share one order."
authors: [106640670]
agent:
  tool: "claude-code"
  model: "claude-fable-5-1"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.7"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "35-62"
    symbol: "TapTree and TapLeaf"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L35-L62"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "188-214"
    symbol: "TapTree::combine, height, iter, iter_leaves"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L188-L214"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "282-306"
    symbol: "Tr::iter_scripts, Tr::iter_leaves, Tr::has_mux_leaf"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L282-L306"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "603-668"
    symbol: "TapTreeIter and TapTreeLeafIter"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L603-L668"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "313-358"
    symbol: "Tr::spend_info and Tr::sanity_check"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L313-L358"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "381-425"
    symbol: "Tr::max_weight_to_satisfy_with_shrincs_sig_size"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L381-L425"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "525-574"
    symbol: "Tr::get_mux_satisfaction and Tr::pick_satisfaction"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L525-L574"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "862-870"
    symbol: "ForEachKey for Tr"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L862-L870"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "900-968"
    symbol: "best_tap_spend"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L900-L968"
links:
  - type: "part-of"
    target: "IMP-net-miniscript"
  - type: "cites"
    target: "COD-net-miniscript-psbt-leaf-walk"
    note: "the PSBT updater pairs two iter_leaves walks of this kind"
  - type: "cites"
    target: "COD-net-miniscript-mux-leaf"
    note: "the 0xc2 leaf type the second iterator exposes"
  - type: "cites"
    target: "COD-net-miniscript-psbt-tree"
---

# Taproot leaf iterators and their consumers in tr.rs

`TapTree` (lines 35-53) is a binary tree whose leaves are either a `Leaf` holding a Tapscript
Miniscript (leaf version 0xc0) or a `MuxLeaf` holding a CHECKSIGMUX leaf (version 0xc2). `TapLeaf`
(lines 57-62) is a borrowed view over either kind; it reports the version, the encoded script, the
script size and the worst-case satisfaction for both (lines 64-122). A branch stores its height as
one plus the taller child; a leaf has height zero (lines 190-201).

## The two iterator contracts

Both iterators (lines 603-668) keep a stack of `(depth, node)` pairs seeded with `(0, root)`. On a
branch they push the right child and then the left child, both at depth plus one, so the left child
is visited first; on a leaf they return. The result is a pre-order, left-to-right walk in which the
depth of each leaf is the length of its Merkle path. The two differ in one arm only:

- `TapTree::iter` (line 208) yields `(depth, &Miniscript)` and silently skips every 0xc2 leaf (line
  634). `Tr::iter_scripts` (lines 287-292) wraps it and yields nothing when the descriptor has no tree.
- `TapTree::iter_leaves` (lines 212-214) yields `(depth, TapLeaf)` for every leaf of either version
  (lines 662-663). `Tr::iter_leaves` (lines 296-301) wraps it; `Tr::has_mux_leaf` (lines 304-306)
  asks it whether any leaf is a mux leaf.

The doc comments (lines 203-207, 641-643) state the contract this entry records: both walks are in
BIP 371 DFS order, and the leaf walk visits the Miniscript leaves in the same order as the
Miniscript-only walk, with the mux leaves interleaved at their positions.

## Who consumes which walk

| Consumer | Walk | Role |
| --- | --- | --- |
| `Tr::spend_info` (lines 313-347) | `iter_leaves` | Adds every leaf to a `TaprootBuilder` at its depth with its own version, then finalizes; the result is cached and is the source of the output key, the Merkle root and every control block. |
| `Tr::sanity_check` (lines 350-358) | `iter_leaves` | Delegates to the Miniscript or mux sanity check per leaf. |
| `max_weight_to_satisfy_with_shrincs_sig_size` (lines 381-425) and the deprecated `max_satisfaction_weight` (lines 440-472) | `iter_leaves` | Takes the maximum over all leaves of satisfaction size plus script plus a control block of 33 + 32 x depth bytes; a leaf that cannot be satisfied is dropped from the maximum. |
| `Tr::get_mux_satisfaction` (lines 525-543) | `iter_leaves`, mux leaves only | Builds a complete witness for every satisfiable 0xc2 leaf and keeps the smallest. |
| `ForEachKey for Tr` (lines 862-870) | `iter_leaves` | Visits the keys of every leaf, then the internal key. |
| `best_tap_spend` (lines 900-968) | `iter_scripts` | Tries the key path, then builds a satisfaction template for each Miniscript leaf and keeps the smallest. Mux leaves never enter this loop; `pick_satisfaction` (lines 547-574) later compares its result with `get_mux_satisfaction`. |
| `plan_satisfaction` (lines 581-600) | `iter_scripts` through `best_tap_spend` | Plans ignore 0xc2 leaves, as its comment says. |

`lift` (lines 818-848), `Display` and `Debug` recurse over the tree directly rather than through an
iterator; they are not part of the walk contract.

## Worked three-leaf trace

Take `tr(K,{pk_mux(S),{pk(A),pk(B)}})`: a mux leaf `S` on the left at depth 1 and a right branch
holding two Miniscript leaves `A` and `B` at depth 2. The tree height is 2.

- `iter_leaves` yields `(1, Mux S)`, `(2, Miniscript A)`, `(2, Miniscript B)`.
- `iter` yields `(2, A)`, `(2, B)`; `S` is skipped.
- `spend_info` adds `S` with version 0xc2 at depth 1 and `A`, `B` with version 0xc0 at depth 2. The
  control block for `S` is 65 bytes, for `A` and `B` 97 bytes.
- The weight bound is the maximum of three candidates; `S` enters it with the SHRINCS signature size
  the caller assumed.
- `best_tap_spend` considers only `A` and `B`; `get_mux_satisfaction` considers only `S`.
  `pick_satisfaction` takes the key path if a key-spend signature exists, otherwise the smaller of the
  two script-path results.
- `for_each_key` visits the keys of `S`, then `A`, then `B`, then `K`.

The PSBT descriptor updater runs two `iter_leaves` walks in lockstep; that pairing is described in
`COD-net-miniscript-psbt-leaf-walk`.

## Scope

Inventory of code at the pinned commit; no claim about network enforcement. P2MR trees (`mr.rs`),
signing and the finalizer are outside this entry. `shrincsnet/rust-miniscript-dev` is CC0-1.0; this
entry paraphrases and quotes no source text.
