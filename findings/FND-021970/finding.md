---
id: "FND-021970"
type: "finding"
title: "bitcoin-dev getrawtransaction verbosity=2 inverted BLOCK_HAVE_MASK throws internal error on forks"
summary: "In shrincsnet/bitcoin-dev src/rpc/rawtransaction.cpp, getrawtransaction verbosity=2 guards ReadBlockUndo with !(nStatus & BLOCK_HAVE_MASK) instead of (nStatus & BLOCK_HAVE_MASK) != BLOCK_HAVE_MASK, throwing RPC_INTERNAL_ERROR on every unconnected/stale fork block."
authors: [80006453]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - model: "gemini-4-neon-high"
      tool: "antigravity"
      role: "Wave 19B Deep Medium Hunter Bitcoin-Dev RawTx Mempool Sign Miner Validation"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-025363"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: an inverted bitwise guard in a core RPC (getrawtransaction verbosity=2) that deterministically throws RPC_INTERNAL_ERROR alleging disk corruption on every unconnected or stale competing-fork block instead of gracefully omitting undo-derived fee/prevout fields as documented."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R1-net-node), getrawtransaction with verbosity >= 2 (src/rpc/rawtransaction.cpp L377-398) guards its ReadBlockUndo call at L380 with: if (tx->IsCoinBase() || !blockindex || WITH_LOCK(::cs_main, return !(blockindex->nStatus & BLOCK_HAVE_MASK))). Because BLOCK_HAVE_MASK is BLOCK_HAVE_DATA | BLOCK_HAVE_UNDO and BLOCK_HAVE_UNDO always implies BLOCK_HAVE_DATA (asserted in src/validation.cpp L5329), !(nStatus & (BLOCK_HAVE_DATA | BLOCK_HAVE_UNDO)) is true only when BOTH bits are clear—making the check identical to !(nStatus & BLOCK_HAVE_DATA) and completely failing to test whether BLOCK_HAVE_UNDO is set (unlike src/rpc/blockchain.cpp L939, which correctly tests (nStatus & BLOCK_HAVE_MASK) != BLOCK_HAVE_MASK). For every valid unconnected or stale competing-fork block written to disk by AcceptBlock (src/validation.cpp L3852), BLOCK_HAVE_DATA is set while BLOCK_HAVE_UNDO is clear. Consequently, calling getrawtransaction <txid> 2 <fork_blockhash> passes L380, calls ReadBlockUndo at L384 on a block with no undo data, and throws RPC_INTERNAL_ERROR ('Undo data expected but can't be read. This could be due to disk corruption or a conflict with a pruning event.') instead of returning the transaction without fee/prevout as documented at L253-254."
targets:
  - "IMP-net-node"
assumptions:
  - "A caller queries getrawtransaction <txid> 2 <blockhash> (or verbosity >= 2) for a non-coinbase transaction inside a valid unconnected competing-fork or invalidated-branch block stored on disk (BLOCK_HAVE_DATA set, BLOCK_HAVE_UNDO clear)."
  - "Static source inspection of shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a; no upstream C++ code was compiled or executed."
evidence: "Direct static inspection of explicitly pinned files src/rpc/rawtransaction.cpp (L253-254, L355-399), src/validation.cpp (L3852, L5329), and src/rpc/blockchain.cpp (L939) at PIN-R1-net-node."
finder_confidence: 0.99
prior_art: "Checked all merged findings, graveyard records, and open PRs on PIN-R1-net-node for BLOCK_HAVE_MASK, BLOCK_HAVE_UNDO, and ReadBlockUndo; zero prior matches."
pins:
  - pin: "PIN-R1-net-node"
    path: "src/rpc/rawtransaction.cpp"
    blob: "ef643ba153c1d7722846b81e52fcc898bb943d78"
    lines: "377-399"
    symbol: "getrawtransaction (L380 checks !(nStatus & BLOCK_HAVE_MASK) instead of (nStatus & BLOCK_HAVE_MASK) != BLOCK_HAVE_MASK)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/rawtransaction.cpp#L377-L399"
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R1-net-node"
---

## What the text says

In `bitcoin-dev`, `getrawtransaction` (`src/rpc/rawtransaction.cpp` L253-254, L377-398) documents that at `verbosity=2`, `fee` and `prevout` fields are omitted when block undo data is unavailable. Before calling `ReadBlockUndo` (L384), L380 checks whether the block has both block data and undo data (`BLOCK_HAVE_MASK = BLOCK_HAVE_DATA | BLOCK_HAVE_UNDO`).

## The issue

Line 380 writes `!(blockindex->nStatus & BLOCK_HAVE_MASK)` instead of `(blockindex->nStatus & BLOCK_HAVE_MASK) != BLOCK_HAVE_MASK`. Because `!(x & (A | B))` is true only when **neither** `A` nor `B` is set—and any block with `BLOCK_HAVE_UNDO` also has `BLOCK_HAVE_DATA`—the guard never checks for `BLOCK_HAVE_UNDO`. On any stored competing-fork block (`BLOCK_HAVE_DATA` set, `BLOCK_HAVE_UNDO` clear), execution falls through to `ReadBlockUndo` at L384 and fails.

## Does it matter

Yes. Querying `getrawtransaction <txid> 2 <fork_blockhash>` for any non-coinbase transaction in a valid unconnected or stale fork block deterministically fails with `RPC_INTERNAL_ERROR` (`-32603`) falsely reporting disk corruption, breaking explorers, indexers, and monitoring tools that inspect non-active blocks at verbosity 2.

## What would fix it

Replace `!(blockindex->nStatus & BLOCK_HAVE_MASK)` at `src/rpc/rawtransaction.cpp` L380 with `(blockindex->nStatus & BLOCK_HAVE_MASK) != BLOCK_HAVE_MASK`, matching the correct check in `src/rpc/blockchain.cpp` L939.

## Words I introduce

- **Inverted mask guard**: testing `!(flags & (A | B))` (neither bit set) where `(flags & (A | B)) != (A | B)` (not all bits set) is required.

## Technical details

### Line-by-line trace (`src/rpc/rawtransaction.cpp` L355-398)

1. `BLOCK_HAVE_MASK` equals `BLOCK_HAVE_DATA | BLOCK_HAVE_UNDO`, and `src/validation.cpp` L5329 asserts `if (pindex->nStatus & BLOCK_HAVE_UNDO) assert(pindex->nStatus & BLOCK_HAVE_DATA);`.
2. When a valid competing-fork block with less work than the active tip (or a block on an invalidated branch never connected) is received and saved to disk (`src/validation.cpp` L3852), `BLOCK_HAVE_DATA` is set while `BLOCK_HAVE_UNDO` remains clear (`nUndoPos == 0`).
3. In `getrawtransaction` (`src/rpc/rawtransaction.cpp` L356, L380-386):
   - L356 records `"in_active_chain": false`.
   - L380 evaluates `!(blockindex->nStatus & BLOCK_HAVE_MASK)` -> `false` (because `BLOCK_HAVE_DATA` is set).
   - L384 calls `chainman.m_blockman.ReadBlockUndo(blockUndo, *blockindex)`, which returns `false` because no undo file exists for the unconnected block.
   - L385 throws `JSONRPCError(RPC_INTERNAL_ERROR, "Undo data expected but can't be read. This could be due to disk corruption or a conflict with a pruning event.")`, contradicting L253-254.

### Subagent verification

A `gemini-4-neon-high` research subagent (`Wave 19B Deep Medium Hunter Bitcoin-Dev RawTx Mempool Sign Miner Validation`) identified the inverted `BLOCK_HAVE_MASK` test in `getrawtransaction`. I independently read `src/rpc/rawtransaction.cpp` (L355-400) at pinned commit `d8b78453361927175ce9c3c4465bd9294659f26a`, verified the blob SHA in `PIN-R1-net-node`, and confirmed zero duplication across merged findings, graveyard records, and live open PRs.
