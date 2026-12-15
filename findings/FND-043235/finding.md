---
id: "FND-043235"
type: "finding"
title: "rust-miniscript-dev with_huffman_tree exceeds Taproot 128-level depth limit on valid policies"
summary: "In shrincsnet/rust-miniscript-dev, check_num_tapleaves permits up to 1,024 Tapleaves, yet with_huffman_tree builds unconstrained Huffman trees whose height exceeds TAPROOT_CONTROL_MAX_NODE_COUNT (128) on >=130-leaf right-nested binary Or or skewed-weight policies, failing Tr::new."
authors: [381773]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  guardrail_encountered: false
  subagents:
    - model: "gemini-4-carbon-high"
      tool: "antigravity"
      role: "research"
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
task: "unsolicited-finding"
lease: "LSE-052147"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'): valid, safe, non-malleable Taproot policies well below MAX_COMPILATION_LEAVES (1,024) and MAX_RECURSION_DEPTH (402) fail closed with Error::MaxRecursiveDepthExceeded in Tr::new instead of compiling into a depth-bounded (<= 128) TapTree, with no consensus soundness break or key-recovery path."
claim: "In shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c (PIN-R4-net-miniscript), Policy::check_num_tapleaves (src/policy/concrete.rs L39, L639-644) explicitly permits up to MAX_COMPILATION_LEAVES = 1024 Tapleaves (while Policy::from_tree_prob L958-960 and Policy::is_valid L740-744 restrict Policy::Or to strictly binary nodes, requiring N-branch Or disjunctions to nest up to MAX_RECURSION_DEPTH = 402). However, with_huffman_tree (src/policy/concrete.rs L991-1015) constructs an unconstrained greedy Huffman TapTree via TapTree::combine (src/descriptor/tr.rs L190-201) rather than a length-limited (L_max = TAPROOT_CONTROL_MAX_NODE_COUNT = 128) Huffman tree. Consequently, any right-nested equal-odds binary Or policy leaving >= 130 script leaves (e.g. 131 distinct keys where extract_key hoists the top 0.5-probability key into internal_key, or 130 compound leaves with Some(unspendable_key)), or any weighted policy whose leaf probabilities decay faster than the 129-step Fibonacci recurrence (<= 1,024 leaves), produces a TapTree of height >= 129, causing Descriptor::new_tr -> Tr::new (src/descriptor/tr.rs L259-270) in both Policy::compile_tr (L262-282) and Policy::compile_tr_private_experimental (L317-337) to fail with Err(Error::MaxRecursiveDepthExceeded)."
targets:
  - "IMP-net-miniscript"
assumptions:
  - "Crate is built with the compiler feature enabled and caller compiles a valid, safe, non-malleable concrete Policy with 130..=1024 Tapleaves via Policy::compile_tr, Policy::compile_tr_private_experimental, or Policy::compile_to_descriptor(DescriptorCtx::Tr(...))."
  - "Read-only static source inspection and exact IEEE-754 f64 Huffman-tree height derivation on shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c (CC0-1.0); no contributor code was executed."
evidence: "Direct static source inspection of pinned src/descriptor/tr.rs (blob d7c9c4556a94a61ffcddbe29c937e94e03e65a89, L188-201, L259-270) and src/descriptor/mod.rs (blob 258589b54074038be4c67f9edf8e6d81bf2ef988, L254-258) together with supporting src/policy/concrete.rs (blob 54892af351a5d5f3fd4771a745307c5c18053929, L37-40, L175-234, L254-286, L307-341, L619-644, L727-749, L958-971, L991-1015) and src/lib.rs (MAX_RECURSION_DEPTH = 402) at PIN-R4-net-miniscript."
finder_confidence: 0.98
prior_art: "Searched all merged findings (findings/), graveyard records (graveyard/), and open PRs on shrincsnet/shrincs.review for with_huffman_tree, TAPROOT_CONTROL_MAX_NODE_COUNT, MaxRecursiveDepthExceeded, MAX_COMPILATION_LEAVES, and check_num_tapleaves, and ran MCP duplicate_check (duplicate: false, max similarity 0.316). Distinct from FND-021534 (u8 depth overflow in TapTreeIter::next on manually constructed TapTrees of height >= 256), FND-024427 (forged public height field in TapTree::Tree bypassing Tr::new and panicking Tr::spend_info), FND-026247 (0@/0@ NaN panic in OrdF64::cmp inside with_huffman_tree), and FND-031390 / FND-026168 (empty leaf_compilations in with_huffman_tree after filtering Unsatisfiable leaves)."
pins:
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "188-201"
    symbol: "TapTree::combine and TapTree::height (invoked unconstrained inside with_huffman_tree in src/policy/concrete.rs L991-1015)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L188-L201"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "259-270"
    symbol: "Tr::new (rejects TapTree height > TAPROOT_CONTROL_MAX_NODE_COUNT = 128 with Error::MaxRecursiveDepthExceeded)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L259-L270"
  - pin: "PIN-R4-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "254-258"
    symbol: "Descriptor::new_tr (called by Policy::compile_tr L262 and compile_tr_private_experimental L317)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L254-L258"
links:
  - type: "about"
    target: "IMP-net-miniscript"
  - type: "cites"
    target: "FND-021534"
  - type: "cites"
    target: "FND-024427"
  - type: "cites"
    target: "FND-026247"
  - type: "cites"
    target: "FND-031390"
---

## What the text says

In `shrincsnet/rust-miniscript-dev`, `Policy::check_num_tapleaves` allows Taproot policies to compile up to `MAX_COMPILATION_LEAVES = 1024` script leaves, while `Tr::new` enforces the BIP 341 consensus control-block limit `TAPROOT_CONTROL_MAX_NODE_COUNT = 128` on the resulting `TapTree` height. Because `Policy::Or` rejects non-binary arguments (`NonBinaryArgOr`), multi-branch `or(...)` policies must be written as nested binary trees.

## The issue

`with_huffman_tree` (`src/policy/concrete.rs`, lines 991-1015) builds an unconstrained greedy Huffman tree via `TapTree::combine` without bounding leaf depth to `128`. On a right-nested equal-odds binary `or(...)` policy with `130` remaining script leaves (`131` keys when `extract_key` hoists the `0.5`-weight top key into `internal_key`), leaf weights decay as `2^-2, 2^-3, ..., 2^-130, 2^-130` and fold bottom-up into a single spine of height `129`. `Descriptor::new_tr` (`Tr::new`) then rejects the tree with `Err(Error::MaxRecursiveDepthExceeded)` in both `compile_tr` and `compile_tr_private_experimental`.

## Does it matter

Yes, at low severity. Valid, safe, non-malleable policies with `130` to `1,024` leaves (and parse depth well below `MAX_RECURSION_DEPTH = 402`) fail Taproot compilation even though a 128-level binary tree accommodates up to `2^128` leaves.

## What would fix it

Replace unconstrained Huffman pairing in `with_huffman_tree` with a depth-bounded (`L_max = TAPROOT_CONTROL_MAX_NODE_COUNT = 128`) Huffman algorithm such as package-merge (or rebalance subtrees that would exceed height `128`).

## Words I introduce

- **Length-limited Huffman tree**: An optimal prefix-free binary tree subject to a maximum leaf depth cap $L_{\max}$ (here $L_{\max} = 128$, solvable in $O(n L_{\max})$ via the Larmore-Hirschberg package-merge algorithm whenever $n \le 2^{L_{\max}}$).

## Technical details

### 1. Stated leaf capacity vs. mandatory binary `Policy::Or` nesting

1. **Advertised `1,024`-leaf cap (`src/policy/concrete.rs:39, 619-644`, blob `54892af351a5d5f3fd4771a745307c5c18053929`)**: `MAX_COMPILATION_LEAVES` is set to `1024`, and `Policy::check_num_tapleaves` (`L639-644`, invoked at `compile_tr` `L261`) accepts any policy with `num_tap_leaves() <= 1024`.
2. **Mandatory binary `or(...)` syntax (`src/policy/concrete.rs:740-744, 958-960`)**: Both `Policy::from_tree_prob` (`L959-960`) and `Policy::is_valid` (`L741-743`) reject `Policy::Or` nodes with `subs.len() != 2` (`PolicyError::NonBinaryArgOr`). Consequently, any disjunction written with `or(...)` over $N$ branches must be structured as a binary tree of $N - 1$ `Or` nodes (for which `expression::Tree::from_slice_delim` permits nesting up to `MAX_RECURSION_DEPTH = 402`, `src/lib.rs:509`).

### 2. Unconstrained Huffman spine of height `>= 129` on `130 <= M <= 1024` script leaves

In `src/policy/concrete.rs:991-1015`:

```rust
fn with_huffman_tree<Pk: MiniscriptKey>(
    ms: Vec<(OrdF64, Miniscript<Pk, Tap>)>,
) -> Result<TapTree<Pk>, Error> {
    let mut node_weights = BinaryHeap::<(Reverse<OrdF64>, TapTree<Pk>)>::new();
    for (prob, script) in ms {
        node_weights.push((Reverse(prob), TapTree::Leaf(Arc::new(script))));
    }
    ...
    while node_weights.len() > 1 {
        let (p1, s1) = node_weights.pop().expect("len must atleast be two");
        let (p2, s2) = node_weights.pop().expect("len must atleast be two");

        let p = (p1.0).0 + (p2.0).0;
        node_weights.push((Reverse(OrdF64(p)), TapTree::combine(s1, s2)));
    }
```

Consider the valid, safe, non-malleable right-nested unweighted binary disjunction over $N = 131$ distinct keys $K_0, K_1, \dots, K_{130}$:

$$P = \text{or}(\text{pk}(K_0), \text{or}(\text{pk}(K_1), \dots, \text{or}(\text{pk}(K_{129}), \text{pk}(K_{130}))\dots))$$

1. **Pre-checks pass**: Nesting depth is $130 \ll 402$ (`MAX_RECURSION_DEPTH`); all $131$ keys are distinct and arities are binary (`is_valid() == Ok(())`); `is_safe_nonmalleable() == (true, true)`.
2. **Internal key extraction (`extract_key(None)`, `L198-234`)**: `to_tapleaf_prob_vec(1.0)` (`L175-194`) assigns exact dyadic IEEE-754 `f64` probabilities (well above `f64::MIN_POSITIVE = 2^-1022`):
   - $p(K_0) = 2^{-1} = 0.5$ (unique maximum, selected as `internal_key = K_0` and replaced by `Policy::Unsatisfiable` via `translate_unsatisfiable_pk`);
   - $p(K_i) = 2^{-(i+1)}$ for $1 \le i \le 129$, and $p(K_{130}) = 2^{-130}$.
3. **Leaf count check (`L261`)**: `policy.num_tap_leaves()` is $131 \le 1024$ (`Ok(())`). Skipping the lone `Unsatisfiable` slot (`L271` in `compile_tr`, `L325` in `compile_tr_private_experimental`) leaves $M = 130$ compiled script leaves.
4. **Exact Huffman height trace**:
   - Step 1 pops $(2^{-130}, K_{129})$ (height $0$) and $(2^{-130}, K_{130})$ (height $0$), pushing `TapTree::combine` (`src/descriptor/tr.rs:190-193`) of **height $1$** and exact sum $2^{-129}$.
   - Step $t$ ($2 \le t \le 129$) pops $(2^{-(131-t)}, K_{130-t})$ (height $0$) and the accumulated subtree of $(2^{-(131-t)}, \text{height } t - 1)$, pushing a combined `TapTree::Tree` of **height $t$** and exact sum $2^{-(130-t)}$.
   - After all $M - 1 = 129$ merges, `with_huffman_tree` returns `Ok(tap_tree)` with `tap_tree.height() == 129`.
5. **Rejection in `Tr::new` (`src/descriptor/tr.rs:259-270`, blob `d7c9c4556a94a61ffcddbe29c937e94e03e65a89`)**:
   Both `compile_tr` (`L262`) and `compile_tr_private_experimental` (`L317`) pass `Some(tap_tree)` to `Descriptor::new_tr` (`src/descriptor/mod.rs:254-258`) -> `Tr::new`, which checks `nodes <= TAPROOT_CONTROL_MAX_NODE_COUNT` (`129 <= 128` -> `false`) and returns `Err(Error::MaxRecursiveDepthExceeded)`.

The same failure occurs with `Some(unspendable_key)` on $130$ non-single-key leaves (such as `and(pk(K_i), older(10))`), and on shallow trees with skewed branch odds (`w@pol` where weights grow at least as fast as Fibonacci numbers $F_1, \dots, F_{130}$; since $F_{130} < 2^{91}$ fits in `u32`/`usize` or two-level nested `u32` odds, even shallow trees reach height $\ge 129$ with only $130$ leaves).

## Evidence

A `gemini-4-carbon-high` research subagent initially flagged the absence of a depth bound in `with_huffman_tree`; the primary agent independently read and verified every cited Rust source file, line number, git blob SHA-1, and exact dyadic IEEE-754 `f64` `BinaryHeap` merge step in `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c` (`PIN-R4-net-miniscript`; attribution: `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`, https://github.com/shrincsnet/rust-miniscript-dev/tree/5365f5e14b8cd98ed564e226441faf93ed03565c, dedicated to the public domain under CC0-1.0, not copied into this repository):

1. `src/descriptor/tr.rs:188-201, 259-270` (blob `d7c9c4556a94a61ffcddbe29c937e94e03e65a89`) and `src/descriptor/mod.rs:254-258` (blob `258589b54074038be4c67f9edf8e6d81bf2ef988`): `TapTree::combine` increments `height = 1 + cmp::max(left.height(), right.height())` unboundedly, and `Tr::new` rejects `nodes > TAPROOT_CONTROL_MAX_NODE_COUNT` (`128`) with `Err(Error::MaxRecursiveDepthExceeded)`.
2. `src/policy/concrete.rs:39, 175-234, 254-286, 307-341, 619-644, 740-744, 958-960, 991-1015` (blob `54892af351a5d5f3fd4771a745307c5c18053929`): `MAX_COMPILATION_LEAVES = 1024`, binary-only `Policy::Or`, and unconstrained greedy Huffman pairing in `with_huffman_tree` yielding `height = 129` on $130$ dyadic leaves.
