---
id: "FND-033012"
type: "finding"
title: "Unchecked -maxtipage causes int64 overflow (premature IBD exit) or permanent IBD lockup"
summary: "In bitcoin-dev (src/node/chainstatemanager_args.cpp:49; src/chain.h:431-437), -maxtipage accepts unbounded negative int64 values. Values near INT64_MIN overflow Now()-max_tip_age (UB, prematurely exiting IBD), while values < -7200s permanently trap the node in IBD."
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
lease: "LSE-039419"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: silent IBD state corruption causing either permanent IBD lockup (breaking mempool/tx relay, fee estimation, getblocktemplate, and wallet broadcast) or signed int64 overflow UB prematurely exiting IBD on a stale chain."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, node::ApplyArgsManOptions (src/node/chainstatemanager_args.cpp:49) stores raw int64_t -maxtipage into opts.max_tip_age without bounds checks, so CChain::IsTipRecent (src/chain.h:431-437) evaluates tip->Time() >= Now<NodeSeconds>() - max_tip_age, overflowing signed int64_t (prematurely exiting IBD) on values near INT64_MIN or permanently locking IBD on values < -7200s."
targets:
  - "IMP-net-node"
assumptions:
  - "bitcoind is started with a negative -maxtipage (e.g., -maxtipage=-86400 or -maxtipage=-9223372036854775808)."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/node/chainstatemanager_args.cpp L49, src/chain.h L431-437, and src/validation.cpp L3351-3359 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for maxtipage and IsTipRecent; zero matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/node/chainstatemanager_args.cpp` (line 49), `node::ApplyArgsManOptions()` assigns `opts.max_tip_age = std::chrono::seconds{*value}` directly from `args.GetIntArg("-maxtipage")` with no sign or range check. `ChainstateManager::UpdateIBDStatus()` (`src/validation.cpp:3351-3359`) calls `CChain::IsTipRecent()` (`src/chain.h:431-437`), which checks `tip->Time() >= Now<NodeSeconds>() - max_tip_age`.

## The issue

When `-maxtipage` is negative near `INT64_MIN` (e.g., `-9223372036854775808`), `Now<NodeSeconds>() - max_tip_age` overflows signed 64-bit `int64_t` (C++ UB) and wraps to a huge negative timestamp, making `IsTipRecent()` trivially `true` and latching `m_cached_is_ibd = false` on a stale chain. When `-maxtipage < -7200` (e.g., `-86400`), `Now - max_tip_age` exceeds `Now + MAX_FUTURE_BLOCK_TIME`, so no valid block can satisfy `IsTipRecent()`.

## Does it matter

The node suffers silent IBD state corruption: either permanent IBD lockup (disabling mempool/tx relay, fee estimation, `getblocktemplate`, and wallet broadcast) or UB-driven premature IBD exit on a stale chain.

## What would fix it

Reject negative or out-of-range `-maxtipage` values in `node::ApplyArgsManOptions()` (`src/node/chainstatemanager_args.cpp:49`) with `util::Error` and use overflow-safe subtraction in `CChain::IsTipRecent()`.

## Words I introduce

- **IBD lockup**: A state where `IsTipRecent()` can never return `true` because the required tip timestamp exceeds consensus `MAX_FUTURE_BLOCK_TIME`.

## Detailed Analysis

### Code Path

1. `ApplyArgsManOptions` (`src/node/chainstatemanager_args.cpp:49`) accepts arbitrary `int64_t` `-maxtipage`.
2. `CChain::IsTipRecent` (`src/chain.h:431-437`) computes `Now<NodeSeconds>() - max_tip_age`.
3. Near `INT64_MIN`, subtraction overflows signed `int64_t` negative -> premature IBD exit; for `value < -7200`, threshold exceeds `Now + 7200s` -> permanent IBD lockup.

### Reproduction Steps

1. Start `bitcoind -regtest -maxtipage=-86400` and mine blocks: `getblockchaininfo` permanently reports `"initialblockdownload": true`.
2. Start `bitcoind -regtest -maxtipage=-9223372036854775808` on an old chain: signed `int64_t` overflow wraps negative and exits IBD immediately.

