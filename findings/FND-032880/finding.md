---
id: "FND-032880"
type: "finding"
title: "BlockFilterIndex::ReadFilterHeader ignores DBHashKey, aborting node on reorg restart"
summary: "In bitcoin-dev (src/index/blockfilterindex.cpp:125-132,244-258,305), BlockFilterIndex::ReadFilterHeader reads only DBHeightKey without falling back to DBHashKey. After a >=2-block reorg plus crash before DB_BEST_BLOCK commits, CustomRemove hits *Assert(std::nullopt) (SIGABRT) on restart."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R3"
task: "unsolicited-finding"
lease: "LSE-039252"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: permanent node-startup SIGABRT crash or unrecoverable index init failure on any -blockfilterindex=1 node after a >=2-block reorg and unclean shutdown, requiring full index wipe and rebuild."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, BlockFilterIndex::ReadFilterHeader (src/index/blockfilterindex.cpp:244-258) reads only DBHeightKey(height) without falling back to DBHashKey via index_util::LookUpOne, and CustomRemove (L305) executes *Assert(ReadFilterHeader(...)); after a >=2-block reorg and unclean shutdown before DB_BEST_BLOCK commits, restart either crashes with SIGABRT at L305 or fails CustomInit at L126."
targets:
  - "IMP-net-node"
assumptions:
  - "The node runs with -blockfilterindex=1, experiences a >=2-block reorg overwriting DBHeightKey(N-1) with the new fork, and suffers an unclean shutdown before BaseIndex::Commit() persists DB_BEST_BLOCK on the new fork."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/index/blockfilterindex.cpp L125-132, L244-258, L269-307, src/index/db_key.h L71-113, and src/index/base.cpp L287-293 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for ReadFilterHeader; distinct from coinstatsindex-revertblock-dbhashkey-mismatch and blockfilterindex-write-terminate."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/index/blockfilterindex.cpp` (lines 286–307), `BlockFilterIndex::CustomRemove()` preserves disconnected fork entries under `DBHashKey(block_hash)` via `index_util::CopyHeightIndexToHashIndex<DBVal>` (line 294) before `BlockFilterIndex::Write()` (line 280) overwrites `DBHeightKey(height)` with the new fork's blocks. However, `BlockFilterIndex::ReadFilterHeader()` (lines 244–258) reads *only* `DBHeightKey(height)` and returns `std::nullopt` if `read_out.first != expected_block_hash`, and `CustomRemove()` (line 305) executes `m_last_header = *Assert(ReadFilterHeader(block.height - 1, *Assert(block.prev_hash)));`.

## The issue

Unlike `CoinStatsIndex::CustomInit()` (`src/index/coinstatsindex.cpp:277`), which uses `index_util::LookUpOne()` to fall back to `DBHashKey`, `BlockFilterIndex::ReadFilterHeader()` ignores `DBHashKey` completely. When a node reorgs from Fork A (committed in `DB_BEST_BLOCK` at height `N`) to Fork B (forking at `<= N-2`), overwrites `DBHeightKey(N-1)` with `B_{N-1}`, and crashes before `BaseIndex::Commit()` updates `DB_BEST_BLOCK`, restart either hits `*Assert(std::nullopt)` (`SIGABRT`) at line 305 during `Rewind()`, or fails `CustomInit()` at line 126 even though `DBHashKey` holds the intact Fork A headers.

## Does it matter

A normal >=2-block reorg combined with an unclean shutdown permanently bricks startup for any `-blockfilterindex=1` node via `SIGABRT` or unrecoverable init error, forcing the operator to delete and rebuild the entire block filter index from genesis.

## What would fix it

Update `BlockFilterIndex::ReadFilterHeader()` (`src/index/blockfilterindex.cpp:244-258`) to query via `index_util::LookUpOne(*m_db, {expected_block_hash, height}, entry)` so it falls back to `DBHashKey(expected_block_hash)`, and handle `std::nullopt` gracefully in `CustomRemove()` (line 305) instead of `*Assert(...)`.

## Words I introduce

- **Height-key-only rewind lookup**: Querying only `DBHeightKey(height)` during reorg rewind and ignoring the `DBHashKey(block_hash)` backup populated by `CopyHeightIndexToHashIndex`.

## Detailed Analysis

### Code Path

1. `CustomRemove` (`src/index/blockfilterindex.cpp:294`) copies `A_{N-1}, A_N` to `DBHashKey`; `Write` (L280) overwrites `DBHeightKey(N-1)` with `B_{N-1}`.
2. After `SIGKILL` prior to `DB_BEST_BLOCK` commit, restart runs `BaseIndex::Sync()` -> `Rewind(A_N, fork)` -> `CustomRemove(A_N)`.
3. Line 305 calls `*Assert(ReadFilterHeader(N-1, A_{N-1}))`, which reads `B_{N-1} != A_{N-1}`, returns `std::nullopt`, and aborts with `SIGABRT`.

### Reproduction Steps

1. Run `bitcoind -blockfilterindex=1`, sync Fork A to height `N`, and flush chainstate so `DB_BEST_BLOCK` commits `A_N`.
2. Reorg >=2 blocks to Fork B so `DBHeightKey(N-1)` is overwritten with `B_{N-1}`, then `SIGKILL` before `DB_BEST_BLOCK` commits on Fork B.
3. Restart `bitcoind -blockfilterindex=1`: `CustomRemove(A_N)` aborts with `SIGABRT` at `src/index/blockfilterindex.cpp:305`.

