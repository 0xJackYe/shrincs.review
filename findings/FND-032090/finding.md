---
id: "FND-032090"
type: "finding"
title: "gettxoutproof holds cs_main across unbounded N * 111,111 LevelDB lookups via AccessByTxid"
summary: "In bitcoin-dev (src/rpc/txoutproof.cpp:61-95; src/coins.cpp:415-427), gettxoutproof accepts unbounded txids and, when blockhash is omitted, holds LOCK(cs_main) while calling AccessByTxid() (111,111 LevelDB lookups per missing txid) with no interrupt check, freezing the entire node."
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
lease: "LSE-038350"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: complete node-wide cs_main lock starvation / freeze for minutes to hours from a single small RPC call (1,000 missing txids = ~68 KB JSON triggers 111,111,000 LevelDB reads under cs_main), stalling block validation and P2P relay."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, gettxoutproof (src/rpc/txoutproof.cpp:61-95) imposes no cap on the txids array size and, when blockhash is omitted, holds LOCK(cs_main) while calling AccessByTxid(active_chainstate.CoinsTip(), tx) (src/coins.cpp:418-427) across every txid; each unspent-absent txid performs MAX_OUTPUTS_PER_BLOCK = 111,111 sequential LevelDB GetCoin lookups without releasing cs_main or checking m_interrupt."
targets:
  - "IMP-net-node"
assumptions:
  - "An RPC caller invokes gettxoutproof with N non-existent or spent txids (e.g., N = 1,000) and omits blockhash."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/rpc/txoutproof.cpp L61-95 and src/coins.cpp L415-427 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for gettxoutproof, AccessByTxid, and txoutproof; zero prior matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/rpc/txoutproof.cpp` (lines 61–95), `gettxoutproof` parses the caller-supplied `txids` JSON array into `std::set<Txid> setTxids` with no size bound. When `blockhash` is omitted (lines 84–95), it acquires `LOCK(cs_main)` and calls `AccessByTxid(active_chainstate.CoinsTip(), tx)` for each `tx` in `setTxids` until a coin is found. `AccessByTxid` (`src/coins.cpp`, lines 418–427) iterates `iter.n` from `0` to `MAX_OUTPUTS_PER_BLOCK - 1` (`111,111`), calling `view.AccessCoin(iter)` -> `base->GetCoin(iter)` on every index.

## The issue

Passing `N` non-existent or fully-spent txids (for instance, `N = 1,000`, only ~68 KB of JSON) forces `111,111,000` sequential LevelDB `Get()` calls while holding `cs_main` exclusively and never checking `m_interrupt`.

## Does it matter

Yes. A single small RPC request starves `cs_main` for minutes to hours, completely freezing block validation, mempool acceptance, P2P block/transaction processing, and all `cs_main`-dependent RPCs.

## What would fix it

Cap the `txids` array length (or require `blockhash` / `-txindex` for large lists), check `m_interrupt`, and avoid holding `cs_main` across unbounded `AccessByTxid` scans.

## Words I introduce

None.

## Evidence

- `shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R3-net-node`, `IMP-net-node`):
  - `src/rpc/txoutproof.cpp:61-95`, `src/coins.cpp:415-427`.

