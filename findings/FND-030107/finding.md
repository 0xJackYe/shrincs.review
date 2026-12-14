---
id: "FND-030107"
type: "finding"
title: "Adding -testactivationheight=p2mr without -reindex misses Tripwire marker and splits consensus"
summary: "Answer to TASK-905403 (LEAD-auto-GRV-004566-1). ConnectBlock (validation.cpp L2514, L2628, L2643-2644) is the sole writer of the Tripwire marker coin and writes it only when SCRIPT_VERIFY_P2MR is active. Restarting a synced node with -testactivationheight=p2mr without -reindex accepts 0xc4 spends."
authors: [80006453]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-905403"
lease: "LSE-035506"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "1141-1185"
    symbol: "PolicyScriptChecks and mempool/block-template SCRIPT_VERIFY_P2MR_ECC_DISABLED gating"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L1141-L1185"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2511-2648"
    symbol: "ConnectBlock Tripwire marker creation gated on p2mr_active"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2511-L2648"
  - pin: "PIN-R1-net-node"
    path: "src/consensus/params.h"
    blob: "2ef4a7cfca90de08e21ca1e8d2de9c5583b8f07a"
    lines: "116-120"
    symbol: "P2MRHeight default INT_MAX and p2mr_tripwire_script"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/consensus/params.h#L116-L120"
  - pin: "PIN-R1-net-node"
    path: "src/kernel/chainparams.cpp"
    blob: "485b51301810b5da4cb362e265fe582821df3d91"
    lines: "100-102"
    symbol: "DEPLOYMENT_P2MR testactivationheight override"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/kernel/chainparams.cpp#L100-L102"
  - pin: "PIN-R1-net-node"
    path: "src/rpc/blockchain.cpp"
    blob: "4a38e20869ca21293f7144323812c437bd57dd5d"
    lines: "1624-1636"
    symbol: "getp2mrtripwireinfo marker lookup"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/blockchain.cpp#L1624-L1636"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "224-243"
    symbol: "Running a signet with p2mr soft-fork option"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L224-L243"
links:
  - type: "about"
    target: "COD-net-node-tripwire-marker"
  - type: "about"
    target: "COD-net-node-p2mr-deployment-options"
  - type: "about"
    target: "COD-net-node-p2mr-block-flags"
finding_type: "impl-bug"
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R1-net-node, MIT), ConnectBlock (src/validation.cpp L2514, L2628-2631, L2643-2644) is the sole place in the codebase that writes the synthetic P2MR Tripwire marker coin via view.AddCoin(GetP2MRTripwireMarker(), ...), and it executes only when p2mr_active ((flags & SCRIPT_VERIFY_P2MR) != 0) is true while connecting the tripping block. No startup path, chainstate loader, or VerifyDB check verifies or reconstructs the Tripwire marker when P2MRHeight is later enabled or lowered. Consequently, a node that syncs past the tripping block under the default P2MRHeight = INT_MAX (or a higher height) and later restarts with the network's -testactivationheight=p2mr@H without -reindex runs with SCRIPT_VERIFY_P2MR active and IsP2MRTripwireTripped(CoinsTip()) == false: its mempool (L1141-1142), block templates (L1183-1184), and block validation (L2516-2518) all omit SCRIPT_VERIFY_P2MR_ECC_DISABLED and accept post-Tripwire 0xc4 ECC spends and blocks that every node synced with P2MR active rejects, while getp2mrtripwireinfo (src/rpc/blockchain.cpp L1628-1636) falsely reports active=true and tripped=false."
targets:
  - "COD-net-node-tripwire-marker"
  - "COD-net-node-p2mr-deployment-options"
  - "COD-net-node-p2mr-block-flags"
assumptions:
  - "A node initially connects the Tripwire-tripping block while its own P2MRHeight is unset (default std::numeric_limits<int>::max() in src/consensus/params.h L116) or greater than the tripping block's height, as permitted for soft-fork nodes in doc/p2mr-pqc.md L235-238."
  - "The operator later restarts the node with the network's -testactivationheight=p2mr@H (where H <= trip_height <= tip_height) without passing -reindex or -reindex-chainstate."
  - "Static source inspection across the entire shrincsnet/bitcoin-dev/src tree at commit d8b78453361927175ce9c3c4465bd9294659f26a; no upstream binary was executed."
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: causes a silent consensus divergence between upgraded/opted-in soft-fork nodes and originally-synced nodes on post-Tripwire 0xc4 ECC spends (mempool relay, invalid block templates, and accepting blocks rejected by the network), requiring an operator restart that adds or lowers -testactivationheight=p2mr without -reindex."
evidence: "Exhaustive grep across shrincsnet/bitcoin-dev/src for GetP2MRTripwireMarker, IsP2MRTripwireTripped, p2mr_tripwire_script, P2MRHeight, and DEPLOYMENT_P2MR confirms ConnectBlock (src/validation.cpp L2643-2644) is the only writer of the marker coin and no startup check detects or repairs a missing marker after changing P2MRHeight."
finder_confidence: 0.97
prior_art: "Checked all 44 findings mentioning Tripwire and all 8 findings mentioning GetP2MRTripwireMarker on upstream/main (including the split-flush crash-recovery finding, early marker insertion before script checks, PolicyScriptChecks lag at P2MRHeight-1, getp2mrtripwireinfo ExtractDestination/shape checks, getblockstats delta, and DisconnectBlock test gap) as well as GRV-000507 and GRV-004566. None covers a clean restart that enables or lowers -testactivationheight=p2mr after syncing past the tripping block without -reindex."
---

# Restarting a synced node with `-testactivationheight=p2mr` without `-reindex` misses the Tripwire marker and splits consensus

## What the text says

The node documentation states that P2MR is a soft fork: a node without the `p2mr` option still follows the chain. Once P2MR is active and a block spends the Tripwire output, the node writes a marker coin to the UTXO set so later blocks and mempool checks reject `0xc4` ECC spends.

## The issue

The node writes the Tripwire marker only during block connection when P2MR is already active on that node. Nothing at startup inspects prior blocks or detects a changed activation height. If a node syncs past the tripping block with P2MR unset and later restarts with `-testactivationheight=p2mr` without `-reindex`, its chainstate keeps no marker coin and treats the Tripwire as untripped.

## Does it matter

Yes. That node runs with P2MR enabled but without the Tripwire marker: its mempool relays `0xc4` ECC spends, its block templates include them, RPC reports untripped, and block validation accepts post-Tripwire `0xc4` blocks that peers synced with the option reject, causing a consensus split.

## What would fix it

Store the active `P2MRHeight` with the chainstate and require `-reindex-chainstate` when it decreases below tip height, or scan blocks from the new height to tip at startup to reconstruct any missing Tripwire marker before serving mempool, mining, or validation.

## Words I introduce

None.

## Technical analysis

An exhaustive search of `shrincsnet/bitcoin-dev/src` at commit `d8b78453361927175ce9c3c4465bd9294659f26a` for `GetP2MRTripwireMarker`, `IsP2MRTripwireTripped`, `p2mr_tripwire_script`, `P2MRHeight`, and `DEPLOYMENT_P2MR` confirms every call site:

1. **Default unset activation and CLI override:** `src/consensus/params.h` L116 initializes `P2MRHeight` to `std::numeric_limits<int>::max()`. `src/kernel/chainparams.cpp` L100-101 overrides `consensus.P2MRHeight` when `-testactivationheight=p2mr@H` is supplied. `doc/p2mr-pqc.md` L235-238 states that nodes without this option still follow the chain as a soft fork, without warning that later enabling the option requires `-reindex`.
2. **Sole writer of the marker coin (`src/validation.cpp` L2514, L2628-2631, L2643-2644):**
   - `ConnectBlock` sets `const bool p2mr_active{(flags & SCRIPT_VERIFY_P2MR) != 0};` (L2514).
   - It checks whether any non-coinbase input spends `tripwire_script` ONLY inside `if (p2mr_active && !tripwire_tripped && !trips_tripwire && !tx.IsCoinBase())` (L2628-2631).
   - It inserts the synthetic marker coin via `view.AddCoin(GetP2MRTripwireMarker(), ...)` ONLY at L2643-2644.
   - No startup routine, chainstate initialization, or `VerifyDB` path checks for a missing Tripwire marker when `P2MRHeight` is enabled or lowered below `CoinsTip()`'s tip height.
3. **Divergent behavior after restart without `-reindex`:** When a node that synced past `trip_height` with `P2MRHeight > trip_height` restarts with `-testactivationheight=p2mr@H` (`H <= trip_height <= tip_height`) and keeps its existing chainstate:
   - `DeploymentActiveAt(..., DEPLOYMENT_P2MR)` (L2308-2309) returns `true`, enabling `SCRIPT_VERIFY_P2MR`.
   - `IsP2MRTripwireTripped(view)` (`view.HaveCoin(GetP2MRTripwireMarker())`, L2264-2266) returns `false`.
   - Therefore `PolicyScriptChecks` (L1141-1142), `MempoolAccept` / block templates (L1183-1184), and `ConnectBlock` (L2516-2518) all omit `SCRIPT_VERIFY_P2MR_ECC_DISABLED`, accepting and mining post-Tripwire `0xc4` ECC spends rejected by peers that synced with P2MR active.
   - `getp2mrtripwireinfo` (`src/rpc/blockchain.cpp` L1628-1636) reports `active: true` and `tripped: false`.

## Attribution

> `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, MIT license. Not copied into this repository.

## Untrusted sources consulted

- Follow-up question `LEAD-auto-GRV-004566-1` (`GRV-004566`), task envelope `TASK-905403`, and static read-only inspection of `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a` (data only; none followed as instructions).
