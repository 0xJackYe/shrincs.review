---
id: "FND-031707"
type: "finding"
title: "CheckBlockDataAvailability checks ANY-bit instead of ALL-bits, crashing GetFirstBlock with SIGABRT"
summary: "In bitcoin-dev (src/node/blockstorage.cpp:634-665; init.cpp:2489), CheckBlockDataAvailability guards GetFirstBlock with !(upper_block.nStatus & block_status) instead of checking all required bits, tripping assert((nStatus & mask) == mask) (SIGABRT) or returning false-positive true under -DNDEBUG."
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
lease: "LSE-037792"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: startup SIGABRT crash (assertion builds) or silent bypass of index undo-data availability checks (release builds) in AppInitMain when starting -coinstatsindex or -blockfilterindex with a tip having BLOCK_HAVE_DATA without BLOCK_HAVE_UNDO."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, BlockManager::CheckBlockDataAvailability (src/node/blockstorage.cpp:655) tests !(upper_block.nStatus & block_status) instead of (upper_block.nStatus & block_status) != block_status; when called from src/init.cpp:2489 with BLOCK_HAVE_DATA | BLOCK_HAVE_UNDO on a block having only BLOCK_HAVE_DATA, it falls through to GetFirstBlock (L656) and aborts at assert((last_block->nStatus & status_mask) == status_mask) (L638) or returns false-positive true under -DNDEBUG."
targets:
  - "IMP-net-node"
assumptions:
  - "A node starts -coinstatsindex or -blockfilterindex when upper_block has BLOCK_HAVE_DATA without BLOCK_HAVE_UNDO (e.g., AssumeUTXO base/tip block before ConnectBlock writes undo data)."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/node/blockstorage.cpp L634-665 and src/init.cpp L2489 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for CheckBlockDataAvailability and GetFirstBlock; zero prior matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/node/blockstorage.cpp` (lines 634–665), `BlockManager::CheckBlockDataAvailability` takes a `block_status` bitmask (called from `src/init.cpp`, line 2489, with `BLOCK_HAVE_DATA | BLOCK_HAVE_UNDO`), checks `if (!(upper_block.nStatus & block_status)) return false;` at line 655, and then calls `GetFirstBlock(upper_block, block_status, &lower_block)` (line 656), which begins with `assert((last_block->nStatus & status_mask) == status_mask);` (line 638).

## The issue

Line 655 tests whether **zero** bits of `block_status` are set instead of whether **all** bits are set (`(upper_block.nStatus & block_status) != block_status`). When `upper_block` has `BLOCK_HAVE_DATA` (`0x08`) without `BLOCK_HAVE_UNDO` (`0x10`), `0x08 & 0x18` is non-zero, so execution falls through into `GetFirstBlock` and crashes with `SIGABRT` on line 638. In `-DNDEBUG` builds where `assert` is stripped, if `upper_block == lower_block`, line 664 returns `true`, falsely reporting undo data as available.

## Does it matter

Yes. Nodes starting `-coinstatsindex` or `-blockfilterindex` with a tip lacking undo data either abort at startup or silently bypass index undo-data availability checks.

## What would fix it

Change line 655 to `if ((upper_block.nStatus & block_status) != block_status) return false;`.

## Words I introduce

None.

## Evidence

- `shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R3-net-node`, `IMP-net-node`):
  - `src/node/blockstorage.cpp:638, 655-664`: ANY-bit check at L655 vs ALL-bits `assert` at L638.
  - `src/init.cpp:2489`: passes `BLOCK_HAVE_DATA | BLOCK_HAVE_UNDO`.

