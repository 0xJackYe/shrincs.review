---
id: "FND-022198"
type: "finding"
title: "bitcoin-dev unlocked ActiveChainstate() capture across snapshot switch crashes getdescriptoractivity"
summary: "In shrincsnet/bitcoin-dev src/rpc/blockchain.cpp and src/rpc/mempool.cpp, getdescriptoractivity, submitpackage, importmempool, and testmempoolaccept capture ActiveChainstate() outside cs_main, triggering InternalBug or cross-chainstate mempool validation after loadtxoutset."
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
      role: "Wave 19C Deep Medium Hunter Bitcoin-Dev Other RPCs Interpreter Crypto"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-025770"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: unlocked stale ActiveChainstate() reference held across AssumeUTXO snapshot activation causes CHECK_NONFATAL InternalBug crashes in getdescriptoractivity and cross-chainstate UTXO validation into the active mempool in submitpackage/importmempool."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R1-net-node), four RPC handlers bind Chainstate& references from chainman.ActiveChainstate() outside cs_main and later reuse them under cs_main after an AssumeUTXO loadtxoutset call can append a new snapshot chainstate and swap m_mempool onto it (ChainstateManager::AddChainstate, src/validation.cpp L6255-6264). Specifically: (1) getdescriptoractivity (src/rpc/blockchain.cpp L2943) captures active_chainstate outside cs_main before a multi-second unlocked block-reading loop (L2949-2977), then at L2986-3003 locks cs_main and mempool.cs, queries coins_view = &active_chainstate.CoinsTip() (now the stale historical chainstate!), and scans the newly swapped snapshot mempool—any mempool tx spending a UTXO created after the historical tip misses coins_view.GetCoin (L2997) and has no mempool parent, triggering CHECK_NONFATAL(mempool.get(txin.prevout.hash)) (InternalBug) at L3003; and (2) submitpackage (src/rpc/mempool.cpp L1479-1480), testmempoolaccept (L398-401), and importmempool (L1211-1227) similarly capture ActiveChainstate() outside cs_main before calling ProcessNewPackage(chainstate, mempool, ...) or LoadMempool(mempool, ..., chainstate, ...), validating transactions against the stale historical UTXO set while inserting them into the active snapshot chainstate's mempool."
targets:
  - "IMP-net-node"
assumptions:
  - "loadtxoutset completes AssumeUTXO snapshot activation (switching ActiveChainstate() and swapping m_mempool) while getdescriptoractivity, submitpackage, importmempool, or testmempoolaccept holds an unlocked Chainstate& reference."
  - "Static source inspection of shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a; no upstream C++ code was compiled or executed."
evidence: "Direct static inspection of explicitly pinned files src/rpc/blockchain.cpp (L2942-3012), src/rpc/mempool.cpp (L395-405, L1209-1230, L1477-1481), and src/validation.cpp (L6248-6265) at PIN-R1-net-node."
finder_confidence: 0.99
prior_art: "Checked all merged findings, graveyard records, and open PRs on PIN-R1-net-node for getdescriptoractivity and unlocked ActiveChainstate capture; zero prior matches (distinct from FND-022028, which covers the post-lock CHECK_NONFATAL(mempool.exists) at submitpackage L1491)."
pins:
  - pin: "PIN-R1-net-node"
    path: "src/rpc/blockchain.cpp"
    blob: "4a38e20869ca21293f7144323812c437bd57dd5d"
    lines: "2942-3012"
    symbol: "getdescriptoractivity (captures active_chainstate outside cs_main before disk loop, then pairs stale CoinsTip with snapshot mempool at L2988-3003)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/blockchain.cpp#L2942-L3012"
  - pin: "PIN-R1-net-node"
    path: "src/rpc/mempool.cpp"
    blob: "ab6ba0912ef9059d53d611a666fc209027b283ab"
    lines: "1477-1481"
    symbol: "submitpackage (captures ActiveChainstate() outside cs_main before ProcessNewPackage; same pattern at L398 and L1211)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/mempool.cpp#L1477-L1481"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "6248-6265"
    symbol: "ChainstateManager::AddChainstate (switches ActiveChainstate() to new snapshot and swaps m_mempool onto it)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L6248-L6265"
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R1-net-node"
---

## What the text says

In `bitcoin-dev`, `getdescriptoractivity`, `submitpackage`, `testmempoolaccept`, and `importmempool` look up `chainman.ActiveChainstate()` to query `CoinsTip()` or validate mempool transactions. When AssumeUTXO activates a snapshot, `AddChainstate` appends a new snapshot chainstate (making it the new active chainstate) and transfers the shared mempool to it.

## The issue

All four RPCs bind `Chainstate&` to `chainman.ActiveChainstate()` outside `cs_main` and reuse that reference later under `cs_main`. In `getdescriptoractivity` (`src/rpc/blockchain.cpp` L2943), an entire disk-reading block loop (L2949-2977) runs in between. If `loadtxoutset` activates a snapshot during the unlocked window, the bound reference stays pointing to the old historical chainstate while `mempool` belongs to the new snapshot chainstate.

## Does it matter

Yes. In `getdescriptoractivity`, checking a snapshot-mempool transaction against the stale historical `CoinsTip()` misses any UTXO created after the historical tip and triggers `CHECK_NONFATAL(mempool.get(...))` (`InternalBug`) at L3003. In `submitpackage` and `importmempool`, transactions validated against the old historical UTXO set can be inserted into the active snapshot mempool even if already spent before the snapshot height.

## What would fix it

Never store `Chainstate&` across unlocked gaps: fetch `chainman.ActiveChainstate()` inside `LOCK(::cs_main)` at the exact point of use (at `src/rpc/blockchain.cpp` L2988 and `src/rpc/mempool.cpp` L400, L1480), and pass `ChainstateManager&` into `LoadMempool` (`L1227`).

## Words I introduce

- **Stale chainstate pairing**: validating or inspecting transactions in the newly activated snapshot chainstate's mempool against a previously captured reference to the older historical chainstate's `CoinsTip()`.

## Technical details

### Affected RPC call sites

1. **`getdescriptoractivity` (`src/rpc/blockchain.cpp` L2943, L2986-3003)**: Captures `active_chainstate` outside `cs_main` (L2943), reads arbitrary blocks from disk unlocked (L2949-2977), then locks `cs_main` + `mempool.cs` (L2986-2987) and queries `active_chainstate.CoinsTip()` (L2988) for every input in `mempool`. Any input confirmed between the historical tip and snapshot height returns `std::nullopt` from `GetCoin` (L2997) and fails `CHECK_NONFATAL(mempool.get(txin.prevout.hash))` at L3003.
2. **`submitpackage` (`src/rpc/mempool.cpp` L1479-1480)**: Captures `chainstate` outside `cs_main` at L1479 before `WITH_LOCK(::cs_main, return ProcessNewPackage(chainstate, mempool, ...))` at L1480.
3. **`testmempoolaccept` (`src/rpc/mempool.cpp` L398-401)** and **`importmempool` (`src/rpc/mempool.cpp` L1211-1227)**: Capture `chainstate` outside `cs_main` prior to `ProcessNewPackage` / `LoadMempool`.

### Subagent verification

A `gemini-4-neon-high` research subagent (`Wave 19C Deep Medium Hunter Bitcoin-Dev Other RPCs Interpreter Crypto`) identified the unlocked `ActiveChainstate()` capture across `getdescriptoractivity`, `submitpackage`, `testmempoolaccept`, and `importmempool`. I independently read `src/rpc/blockchain.cpp` (L2940-3012), `src/rpc/mempool.cpp` (L395-408, L1208-1230, L1475-1486), and `src/validation.cpp` (L6245-6268) at pinned commit `d8b78453361927175ce9c3c4465bd9294659f26a`, confirmed their blob SHAs in `PIN-R1-net-node`, and confirmed zero duplication on `upstream/main` and live open PRs.
