---
id: "FND-004290"
type: "finding"
title: "multi_mux() skips BIP 389 multipath length check, so into_single_descriptors() silently drops extra paths"
summary: "In rust-miniscript-dev (5365f5e), MuxLeaf::multi, MuxLeaf::sanity_check, and Tr::new omit the BIP 389 multipath length check enforced by ScriptContext::top_level_type_check. Descriptor::into_single_descriptors reads only the first multipath key's length and silently drops extra paths."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "260-277"
    symbol: "MuxLeaf::multi"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L260-L277"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "339-360"
    symbol: "MuxLeaf::sanity_check; MuxLeaf::translate_pk"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L339-L360"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "489-520"
    symbol: "MuxLeaf::key_from_tree; MuxLeaf::from_tree"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L489-L520"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "260-270"
    symbol: "Tr::new"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L260-L270"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "673-683"
    symbol: "Tr::parse_tr_script_spend"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L673-L683"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "862-870"
    symbol: "ForEachKey for Tr"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L862-L870"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "870-931"
    symbol: "Descriptor::is_multipath; Descriptor::into_single_descriptors"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L870-L931"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "2067-2070"
    symbol: "tests::multipath_descriptors"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L2067-L2070"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/key.rs"
    blob: "a343a82c57763069d32664134a1aad17271e18da"
    lines: "698-722"
    symbol: "DescriptorPublicKey::into_single_keys"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/key.rs#L698-L722"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/key.rs"
    blob: "a343a82c57763069d32664134a1aad17271e18da"
    lines: "1019-1025"
    symbol: "MiniscriptKey::num_der_paths for DescriptorPublicKey"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/key.rs#L1019-L1025"
links:
  - type: "about"
    target: "PIN-R1-net-miniscript"
  - type: "about"
    target: "COD-net-miniscript-mux-leaf"
  - type: "about"
    target: "COD-net-miniscript-mux-keys"
  - type: "about"
    target: "IMP-net-miniscript"
finding_type: "impl-bug"
claim: "Under the condition that a tr() descriptor at PIN-R1-net-miniscript (shrincsnet/rust-miniscript-dev commit 5365f5e14b8cd98ed564e226441faf93ed03565c) contains a 0xc2 multi_mux leaf with two or more BIP 389 multipath DescriptorPublicKey expressions of different tuple lengths, where the first multipath key has fewer derivation paths N than a later multipath key M (N < M), Descriptor::from_str and Descriptor::sanity_check both accept the descriptor and Descriptor::into_single_descriptors() returns Ok with N single-path descriptors, silently discarding paths N..M of the longer key instead of returning Err(Error::MultipathDescLenMismatch). By contrast, a 0xc0 multi_a leaf with the same keys is rejected at parse time by ScriptContext::top_level_type_check (src/miniscript/context.rs L273-308), whose invariant Descriptor::into_single_descriptors (src/descriptor/mod.rs L882-930) relies on when exiting for_any_key after reading only the first multipath key's length. Reversing the key order (M before N) causes into_single_descriptors() to return Err(Error::MultipathDescLenMismatch) at index N."
targets: ["PIN-R1-net-miniscript", "COD-net-miniscript-mux-leaf", "COD-net-miniscript-mux-keys", "IMP-net-miniscript"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('a deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'). No cryptographic property (unforgeability or key secrecy) fails; however, it breaks BIP 389 multipath descriptor validation on 0xc2 multi_mux leaves relative to 0xc0 multi_a leaves, makes into_single_descriptors() silently truncate trailing derivation branches depending on key order, and creates wallet interoperability and address-scanning disagreement on malformed multipath descriptors."
assumptions:
  - "A caller parses a Taproot descriptor containing a 0xc2 multi_mux leaf with BIP 389 multipath xpub expressions of mismatched tuple lengths (first key shorter than a later key) and expands it with Descriptor::into_single_descriptors()."
evidence: "Static inspection of PIN-R1-net-miniscript (commit 5365f5e14b8cd98ed564e226441faf93ed03565c); test_network: none. (1) src/miniscript/context.rs L273-308 (ScriptContext::top_level_type_check) iterates every key in a Miniscript leaf via for_each_key, records key.num_der_paths() for each multipath key (n >= 2), and returns Err(Error::MultipathDescLenMismatch) on any mismatch; src/descriptor/mod.rs L2067-2070 tests that mismatched multipath descriptors are rejected at parse time in both (2, 5) and (4, 3) orders. (2) src/descriptor/tr.rs L673-683 (Tr::parse_tr_script_spend) dispatches 0xc2 leaves directly to MuxLeaf::from_str rather than Miniscript::<Pk, Tap>::from_str; src/descriptor/mux.rs L263-277 (MuxLeaf::multi), L340-346 (MuxLeaf::sanity_check), L501-520 (MuxLeaf::from_tree), and src/descriptor/tr.rs L261-270 (Tr::new) never inspect key.num_der_paths(). (3) src/descriptor/mod.rs L878-931 (Descriptor::into_single_descriptors) walks keys with for_any_key (via Tr::for_each_key at tr.rs L863-870, which visits leaf.iter_pk() in script order then internal_key), populates descriptors using only the first DescriptorPublicKey::MultiXPub's derivation_paths.paths().len() and returns early (L885-896), then translates index i in 0..N via IndexChoser(i) (L905-928), which calls pk.into_single_keys().get(i).ok_or(Error::MultipathDescLenMismatch). For tr(XPUB/0/*,multi_mux(2,XPUB/<0;1>/*,XPUB/<2;3;4>/*)), N = 2, so get(0) and get(1) both succeed on the 3-path key and branch 4 is silently dropped; reversing the two keys yields N = 3 and fails at i = 2."
finder_confidence: 0.99
prior_art: "Checked upstream/main findings mentioning PIN-R1-net-miniscript (all 19 merged records), all CON-prior-art-* nodes, and open PRs on shrincsnet/shrincs.review on 2026-12-13. Open PRs for FND-001916 and FND-002794 cover multi_mux duplicate detection across different representations of one x-only key (a separate issue). Open PR #3764 (GRV-002160, TASK-003413) examined MuxKey wildcard and multipath support and concluded there was no parser or derivation bug, without checking mismatched multipath tuple lengths or Descriptor::into_single_descriptors truncation. No merged finding, graveyard record, or open PR reports this bug."
task: "unsolicited-finding"
lease: "LSE-005303"
---

# `multi_mux()` skips BIP 389 multipath length check, so `into_single_descriptors()` silently drops extra paths

## What the text says

In `shrincsnet/rust-miniscript-dev`, `ScriptContext::top_level_type_check` (`src/miniscript/context.rs`, lines 273–308) requires every BIP 389 multipath key inside a Miniscript leaf to carry the same number of derivation paths, returning `MultipathDescLenMismatch` at parse time otherwise. `Descriptor::into_single_descriptors` (`src/descriptor/mod.rs`, lines 878–931) relies on that invariant—commenting at lines 883–884 that all multipath keys must share the same tuple length—so it reads the length of only the first multipath key and stops scanning.

## The issue

This issue is in the `shrincsnet/rust-miniscript-dev` implementation, not the SHRINCS signature scheme: `MuxLeaf::multi`, `MuxLeaf::from_tree`, `MuxLeaf::sanity_check` (`src/descriptor/mux.rs`), and `Tr::new` (`src/descriptor/tr.rs`) never check `key.num_der_paths()`. A `tr()` descriptor whose `multi_mux` leaf contains a 2-path key followed by a 3-path key therefore passes parsing and `sanity_check()`. When `into_single_descriptors()` expands it, the function reads length 2 from the first key, builds two single-path descriptors, and returns `Ok` while silently discarding the third path of the second key. Reversing the two keys returns `MultipathDescLenMismatch`.

## Does it matter

No cryptographic property breaks; the claimed severity is low. However, BIP 389 rejects mismatched multipath tuple lengths, and `0xc0` `multi_a` leaves in the same crate reject them at parse time. Accepting mismatched `multi_mux` descriptors and silently dropping trailing derivation branches causes order-dependent behavior and can make a wallet omit an entire derivation branch during scanning instead of failing loudly.

## What would fix it

Enforce equal `num_der_paths()` across all multipath keys in `MuxLeaf::multi` (and across all keys in `Tr::new`), and verify in `Descriptor::into_single_descriptors()` that every `MultiXPub` key has `paths().len() == descriptors.len()`.

## Words I introduce

None.

---

## Detailed technical analysis

### 1. The parse-time invariant assumed by `Descriptor::into_single_descriptors()`

In [`src/miniscript/context.rs` (`L273-308`)](https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/context.rs#L273-L308) (blob `584ff4adfe2e25245416282e11ba9ea7e16b74df`), `ScriptContext::top_level_type_check` walks every key in a parsed `Miniscript<Pk, Ctx>` leaf with `ms.for_each_key(...)` and enforces that all multipath keys (`key.num_der_paths() >= 2`, defined for `DescriptorPublicKey` at `src/descriptor/key.rs` `L1019-1025`) have identical tuple lengths, returning `Err(Error::MultipathDescLenMismatch)` on any discrepancy. The test suite (`src/descriptor/mod.rs` `L2067-2070`, `tests::multipath_descriptors`) explicitly asserts that descriptors with `(2, 5)` and `(4, 3)` multipath tuples fail to parse.

`Descriptor::into_single_descriptors()` (`src/descriptor/mod.rs` `L878-931`) directly depends on that parse-time check:

1. At `L882-898`, it calls `self.for_any_key(...)` to discover the path count `N`. As soon as it sees the **first** `DescriptorPublicKey::MultiXPub(xpub)`, it pushes `N = xpub.derivation_paths.paths().len()` clones of `self` into `descriptors` and returns `true`, short-circuiting the traversal (with the comment at `L883-884`: all multipath keys must have the same number of indexes, so it can return early).
2. At `L905-928`, it translates each clone `i` in `0..N` via `IndexChoser(i)`, which replaces every `MultiXPub` with `pk.clone().into_single_keys().get(i).cloned().ok_or(Error::MultipathDescLenMismatch)`.

Because `i` only ranges over `0..N`, `IndexChoser(i)` detects a mismatch **only** when a later multipath key has **fewer** than `N` paths (`M < N`, making `.get(i)` return `None`). Whenever a later multipath key has **more** than `N` paths (`M > N`), `.get(0)` through `.get(N - 1)` all succeed and the remaining `M - N` paths are silently discarded.

### 2. Why `0xc2` `multi_mux()` bypasses the check

Leaves of version `0xc2` (`TapTree::MuxLeaf`) are parsed outside the `Miniscript` AST and never invoke `ScriptContext::top_level_type_check`:

- `Tr::parse_tr_script_spend` (`src/descriptor/tr.rs` `L673-683`) routes `MuxLeaf::is_mux_str(name)` leaves directly to `MuxLeaf::from_str(name)?`, whereas `0xc0` leaves go through `Miniscript::<Pk, Tap>::from_str(name)?` (which runs `Tap::top_level_type_check`).
- `MuxLeaf::from_tree` (`src/descriptor/mux.rs` `L501-520`) parses each non-`shrincs(...)` argument via `Pk::from_str` (`MuxLeaf::key_from_tree`, `L489-498`) and passes the vector to `MuxLeaf::multi`.
- `MuxLeaf::multi` (`src/descriptor/mux.rs` `L263-277`) checks only `1 <= k <= keys.len() <= MUX_MAX_KEYS` and exact `PartialEq` duplicates. It never checks `key.num_der_paths()`.
- `MuxLeaf::sanity_check` (`src/descriptor/mux.rs` `L340-346`) delegates back to `MuxLeaf::multi`.
- `Tr::new` (`src/descriptor/tr.rs` `L261-270`) checks only `Tap::check_pk(&internal_key)?` and tree height `<= 128`, never inspecting `num_der_paths()` across leaves or the internal key.

### 3. Concrete trace (clean-room)

Let `X` be any valid BIP 32 `xpub` (for example `xpub6BgBgsespWvERF3LHQu6CnqdvfEvtMcQjYrcRzx53QJjSxarj2afYWcLteoGVky7D3UKDP9QyrLprQ3VCECoY49yfdDEHGCtMMj92pReUsQ`) and `S` be any 96-hex-character SHRINCS public key.

Consider the two descriptors:

- **Descriptor A (shorter tuple first):**
  ```text
  tr(X/9/*,multi_mux(2,X/<0;1>/*,X/<2;3;4>/*,shrincs(S)))
  ```
- **Descriptor B (longer tuple first):**
  ```text
  tr(X/9/*,multi_mux(2,X/<2;3;4>/*,X/<0;1>/*,shrincs(S)))
  ```

Tracing `Descriptor::<DescriptorPublicKey>::from_str`, `sanity_check`, and `into_single_descriptors`:

| Step | `0xc0` `multi_a` (A or B) | `0xc2` `multi_mux` (Descriptor A) | `0xc2` `multi_mux` (Descriptor B) |
|:--|:--|:--|:--|
| `Descriptor::from_str` | `Err(MultipathDescLenMismatch)` (`context.rs` L305) | `Ok(desc)` | `Ok(desc)` |
| `desc.sanity_check()` | n/a | `Ok(())` | `Ok(())` |
| `desc.is_multipath()` | n/a | `true` | `true` |
| `for_any_key` (`tr.rs` L863-870) | n/a | Visits `X/<0;1>/*` first -> `N = 2` | Visits `X/<2;3;4>/*` first -> `N = 3` |
| `desc.into_single_descriptors()` | n/a | **`Ok` of 2 descriptors** (`(0, 2)` and `(1, 3)`); **branch `4` silently dropped** | `Err(MultipathDescLenMismatch)` at `i = 2` |

Note that the same silent truncation also occurs when `Tr::for_each_key` (`src/descriptor/tr.rs` `L863-870`) visits a shorter multipath leaf before a longer multipath `internal_key` (because `Tr::new` lacks a descriptor-wide multipath length check), whereas inside a single leaf `0xc0` `multi_a` rejects the mismatch at parse time and `0xc2` `multi_mux` introduces a regression by omitting `top_level_type_check`.

### 4. Secondary gap in `MuxLeaf::translate_pk`

Because `MuxLeaf::translate_pk` (`src/descriptor/mux.rs` `L349-360`) constructs `Ok(MuxLeaf { k: self.k, keys })` directly without calling `MuxLeaf::multi`, translating overlapping multipath branches such as `multi_mux(2,X/<0;1>/*,X/<2;1>/*)` via `into_single_descriptors()` succeeds and returns a second descriptor `multi_mux(2,X/1/*,X/1/*)` containing two identical `DescriptorPublicKey`s that fails `sanity_check()` and fails to round-trip through `to_string()` -> `from_str()`. Re-running `MuxLeaf::multi` (when `self.k.is_some()`) inside `MuxLeaf::translate_pk` closes that gap alongside the multipath length check.

### 5. Recommended fix

1. In `MuxLeaf::multi` (`src/descriptor/mux.rs` `L263-277`) and `Tr::new` (`src/descriptor/tr.rs` `L261-270`), verify that all keys with `key.num_der_paths() > 1` share the same `num_der_paths()`, returning `Err(Error::MultipathDescLenMismatch)` on mismatch.
2. In `Descriptor::into_single_descriptors()` (`src/descriptor/mod.rs` `L878-931`), validate that every `DescriptorPublicKey::MultiXPub` has `paths().len() == descriptors.len()` instead of assuming equality from the first multipath key alone.
3. In `MuxLeaf::translate_pk` (`src/descriptor/mux.rs` `L349-360`), route `Some(k)` through `MuxLeaf::multi(k, keys)` (mapping the `Error` to `TranslateErr::OuterError`) so translation preserves all `MuxLeaf` invariants.
