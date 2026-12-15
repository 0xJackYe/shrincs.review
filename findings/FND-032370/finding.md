---
id: "FND-032370"
type: "finding"
title: "CoinStatsIndex::RevertBlock reads pair from DBHashKey, aborting node on reorg"
summary: "In bitcoin-dev (src/index/coinstatsindex.cpp:341), CoinStatsIndex::RevertBlock reads std::pair<uint256, DBVal> from index_util::DBHashKey, which stores only DBVal. After a reorg plus unclean shutdown, deserialization always fails with end-of-data and permanently aborts the node."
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
lease: "LSE-038691"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: permanent node-startup abort (FatalErrorf -> AbortNode) on any -coinstatsindex=1 node that experiences a reorg followed by an unclean shutdown before DB_BEST_BLOCK commits, requiring full index deletion and rebuild."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, index_util::CopyHeightIndexToHashIndex<DBVal> (src/index/db_key.h:91) stores only DBVal under DBHashKey(block_hash), but CoinStatsIndex::RevertBlock (src/index/coinstatsindex.cpp:328,341) reads into std::pair<uint256, DBVal> read_out instead of read_out.second, causing deterministic end-of-stream deserialization failure and AbortNode() during BaseIndex::Rewind."
targets:
  - "IMP-net-node"
assumptions:
  - "The node runs with -coinstatsindex=1 enabled and experiences a chain reorg followed by an unclean shutdown before BaseIndex::Commit() advances DB_BEST_BLOCK past the old fork."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/index/coinstatsindex.cpp L326-347, src/index/db_key.h L72-113, and src/index/base.cpp L246-249, L306-342, L379-383 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for RevertBlock, DBHashKey, and coinstatsindex; zero overlapping matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/index/db_key.h` (lines 72–93), `index_util::CopyHeightIndexToHashIndex<DBVal>()` copies height-indexed entries into `DBHashKey(block_hash)` storing only `DBVal` (without the 32-byte `uint256` hash prefix), and `index_util::LookUpOne<DBVal>()` (lines 96–113) reads `DBVal` back from `DBHashKey`. In `src/index/coinstatsindex.cpp` (lines 326–347), `CoinStatsIndex::RevertBlock()` declares `std::pair<uint256, DBVal> read_out;` (line 328) and, when `DBHeightKey(block.height - 1)` holds a different fork's hash, calls `m_db->Read(index_util::DBHashKey(expected_block_hash), read_out)` (line 341).

## The issue

Line 341 passes `read_out` (`std::pair<uint256, DBVal>`) instead of `read_out.second` (`DBVal`) to `m_db->Read()`. Because the LevelDB value stored under `DBHashKey` contains only `DBVal` and is 32 bytes shorter than `std::pair<uint256, DBVal>`, deserialization unconditionally throws `std::ios_base::failure` ("end of data") and `m_db->Read()` returns `false`.

## Does it matter

Whenever a `-coinstatsindex=1` node reorgs from Fork A to Fork B (overwriting `DBHeightKey(H-1)` with Fork B) and suffers an unclean shutdown before `BaseIndex::Commit()` updates `DB_BEST_BLOCK` past Fork A, every restart calls `BaseIndex::Sync()` -> `Rewind()` -> `RevertBlock()`. The fallback `DBHashKey` read deterministically fails and triggers `FatalErrorf` -> `node::AbortNode()`, bricking startup until the operator manually deletes and rebuilds the entire `coinstatsindex` database.

## What would fix it

In `src/index/coinstatsindex.cpp:341`, read into `read_out.second` (`m_db->Read(index_util::DBHashKey(expected_block_hash), read_out.second)`) or delegate to `index_util::LookUpOne(*m_db, {expected_block_hash, block.height - 1}, read_out.second)`.

## Words I introduce

- **DBHashKey**: The secondary LevelDB key keyed by block hash used to preserve stale-fork index records during reorgs when height-keyed entries are overwritten.
- **Unrecoverable rewind abort**: A startup crash loop where `BaseIndex::Sync()` repeatedly fails while attempting to rewind an uncommitted fork tip.

## Detailed Analysis

### Code Path

1. `CopyHeightIndexToHashIndex` (`src/index/db_key.h:91`) writes `batch.Write(DBHashKey(block_hash), value)` where `value` has type `DBVal`.
2. `CoinStatsIndex::RevertBlock` (`src/index/coinstatsindex.cpp:328`) declares `std::pair<uint256, DBVal> read_out;`.
3. When `read_out.first != expected_block_hash` (line 337), line 341 executes `if (!m_db->Read(index_util::DBHashKey(expected_block_hash), read_out))` — attempting to deserialize 32 extra bytes.
4. `CDBWrapper::Read` catches `std::ios_base::failure` and returns `false`, causing `RevertBlock()` to return `false` and `BaseIndex::Rewind()` (`src/index/base.cpp:337`) to abort the node.

### Reproduction Steps

1. Run `bitcoind -coinstatsindex=1` and sync Fork A to height `H` so `DB_BEST_BLOCK` commits `A_H`.
2. Reorg to Fork B (`B_{H-1}, B_H, B_{H+1}`): `CustomRemove` copies `A_{H-1}, A_H` to `DBHashKey` and `CustomAppend` overwrites `DBHeightKey(H-1)` with `(B_{H-1}, DBVal)`.
3. Kill the node (`SIGKILL`) before `BaseIndex::Commit()` updates `DB_BEST_BLOCK`.
4. Restart `bitcoind -coinstatsindex=1`: `BaseIndex::Sync()` invokes `Rewind(A_H, fork)` -> `RevertBlock(A_H)` -> fails at `coinstatsindex.cpp:341` and aborts startup.

