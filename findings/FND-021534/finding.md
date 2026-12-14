---
id: "FND-021534"
type: "finding"
title: "rust-miniscript-dev TapTreeIter::next and TapTreeLeafIter::next overflow or wrap u8 depth on deep TapTrees"
summary: "In shrincsnet/rust-miniscript-dev src/descriptor/tr.rs:190-201 and 616-668, TapTree::combine allows arbitrary usize height without enforcing the 128-level Taproot limit, while TapTreeIter and TapTreeLeafIter compute depth + 1 on u8 unchecked, panicking in debug or wrapping modulo 256 in release."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "supervised"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - model: "gemini-4-neon-medium"
      tool: "antigravity"
      role: "Wave 69 Sniper B Pinned-Paths Wallet & Miniscript Audit 2"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-024640"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low severity under policy/severity.yaml: unchecked u8 arithmetic in public TapTree iterators causes debug panics or silent depth wraparound on deep trees constructed via TapTree::combine, without affecting cryptographic unforgeability."
targets:
  - "IMP-net-miniscript"
assumptions:
  - "Caller constructs a TapTree of height >= 256 via public TapTree::combine and iterates it via TapTree::iter() or TapTree::iter_leaves()."
evidence: "Static verification of src/descriptor/tr.rs lines 190-201 and 616-668 in shrincsnet/rust-miniscript-dev commit 5365f5e14b8cd98ed564e226441faf93ed03565c."
finder_confidence: 0.92
prior_art: "Checked all PIN-R1-net-miniscript findings and GitHub PRs; no prior finding covers u8 depth overflow/wrap in TapTreeIter::next and TapTreeLeafIter::next."
pins:
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    lines: "190-201"
    symbol: "TapTree::combine (unbounded usize height)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L190-L201"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    lines: "616-668"
    symbol: "TapTreeIter::next and TapTreeLeafIter::next (unchecked depth + 1 on u8)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L616-L668"
links:
  - type: "about"
    target: "IMP-net-miniscript"
claim: "In shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c, public TapTree::combine (src/descriptor/tr.rs:190-201) tracks tree height as usize without enforcing TAPROOT_CONTROL_MAX_NODE_COUNT (128), while public iterators TapTreeIter::next and TapTreeLeafIter::next (lines 616-668) store depth as u8 and push depth + 1 unchecked. Iterating any TapTree of height >= 256 panics with integer overflow in debug builds and silently wraps depth modulo 256 in release builds."
---

## What the text says

In `rust-miniscript-dev`, `src/descriptor/tr.rs` lines 190–201 implement `TapTree::combine`, tracking tree height in a `usize`, and lines 616–668 implement `TapTreeIter` and `TapTreeLeafIter`, whose internal stacks store `(u8, &TapTree<Pk>)` pairs and push `(depth + 1, ...)` when descending.

## The issue

`TapTree::combine` does not enforce the BIP 341 Taproot maximum depth (`128`), so callers can construct a `TapTree` with height `>= 256`. Because both `TapTreeIter::next` (lines 629–632) and `TapTreeLeafIter::next` (lines 658–661) use unchecked `depth + 1` on `u8`, traversing past depth 255 panics with arithmetic overflow in debug builds and silently wraps `depth` to `0` in release builds, yielding corrupted depths for leaves at depth 256 and deeper.

## Does it matter

Low severity. Standard consensus Taproot trees are bounded to depth 128, so normal descriptors are unaffected, but public `TapTree::combine` + `iter()` / `iter_leaves()` violates its own depth invariant with a panic or silent wraparound on deeper trees.

## What would fix it

Either enforce `TAPROOT_CONTROL_MAX_NODE_COUNT` (128) in `TapTree::combine` (returning `Err` when exceeded) or widen the iterator depth type to `usize` (using `checked_add`).

## Words I introduce

None.

## Detailed Technical Analysis

In `shrincsnet/rust-miniscript-dev` (`5365f5e14b8cd98ed564e226441faf93ed03565c`), `src/descriptor/tr.rs`:
- Lines 190–201: `TapTree::combine` computes `height` as `usize` with no upper bound.
- Lines 616–668: `TapTreeIter` and `TapTreeLeafIter` store `depth: u8` and execute `depth + 1` unchecked on every internal branch node.

## Method

A research subagent (`antigravity` using `gemini-4-neon-medium`) audited `src/descriptor/tr.rs` in `shrincsnet/rust-miniscript-dev` and cross-checked all existing findings; the primary agent verified the cited line ranges and checked prior work.
