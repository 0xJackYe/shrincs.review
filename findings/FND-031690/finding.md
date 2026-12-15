---
id: "FND-031690"
type: "finding"
title: "GETBLOCKTXN for depth 1..10 enables 69,000x synchronous ReadBlock and SHA256d amplification"
summary: "In bitcoin-dev (src/net_processing.cpp:4560-4627), GETBLOCKTXN at depth 1..10 skips m_most_recent_block and calls ReadBlock() synchronously under g_msgproc_mutex (~4 MB disk + SHA256d for SHRINCS blocks) while replying with only a 185 B coinbase tx, bypassing fPauseSend backpressure."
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
lease: "LSE-037748"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml (in_launch_scope: p2p-propagation-resource-dos): 58 B inbound GETBLOCKTXN triggers 4 MB ReadBlock + 4 MB SHA256d + ~5 MB alloc under g_msgproc_mutex with a 185 B reply, letting one peer at 100 KB/s peg ThreadMessageHandler at 100% CPU."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, PeerManagerImpl::ProcessMessage for GETBLOCKTXN (src/net_processing.cpp:4560-4627) caches only depth 0 in m_most_recent_block and calls ReadBlock() synchronously under g_msgproc_mutex for depth 1..10 (L4599-4606); requesting indexes={0} returns a ~185 B BLOCKTXN (never triggering fPauseSend), giving ~69,000x disk/SHA256d amplification on 4 MB SHRINCS blocks."
targets:
  - "IMP-net-node"
assumptions:
  - "An unauthenticated inbound peer sends repeated 58-byte GETBLOCKTXN messages with indexes={0} for blocks at depth 1..10 containing ~4 MB of SHRINCS witness data."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/net_processing.cpp L2844-2861, L4560-4627, src/node/blockstorage.cpp L1050-1075, and src/primitives/transaction.cpp L81-96 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for GETBLOCKTXN, MAX_BLOCKTXN_DEPTH, and SendBlockTransactions; zero prior matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/net_processing.cpp` (lines 4560–4627), `ProcessMessage` handles `GETBLOCKTXN` by checking `m_most_recent_block` (depth 0 only). For any block within `MAX_BLOCKTXN_DEPTH = 10` (line 4599), it calls `m_chainman.m_blockman.ReadBlock(...)` synchronously under `g_msgproc_mutex` (line 4606) and responds via `SendBlockTransactions` (lines 2844–2861) with only the requested transaction indices.

## The issue

`ReadBlock()` reads the entire raw block (up to ~4 MB on SHRINCS networks), deserializes every transaction, and computes both `ComputeHash()` and `ComputeWitnessHash()` (SHA256d over all ~4 MB). An attacker sending a 58-byte `GETBLOCKTXN` for block `tip - 1` (or rotating across `tip - 1 .. tip - 10`) with `indexes = {0}` receives only a ~185-byte coinbase `BLOCKTXN`, so `m_send_memusage` never hits `nSendBufferMaxSize` and `fPauseSend` never activates. Lines 4615–4621 fall back to sending a full `BLOCK` for `depth > 10` specifically to deter disk-read DoS, yet `depth = 1..10` has zero rate limit or defense.

## Does it matter

Yes. At ~69,000x amplification under `g_msgproc_mutex`, a single inbound peer at 100 KB/s drives ~6.9 GB/s of `ReadBlock` and SHA256d churn, pegging `ThreadMessageHandler` at 100% CPU and stalling relay for all peers.

## What would fix it

Rate-limit uncached `GETBLOCKTXN` disk reads per peer (or cache recent blocks / require full-block fallback after repeated requests for the same depth 1..10 block).

## Words I introduce

None.

## Evidence

- `shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R3-net-node`, `IMP-net-node`):
  - `src/net_processing.cpp:4577-4621`: `m_most_recent_block` (depth 0), synchronous `ReadBlock` (L4606) for `depth <= MAX_BLOCKTXN_DEPTH`.
  - `src/node/blockstorage.cpp:1050-1075`, `src/primitives/transaction.cpp:81-96`: full block read + `ComputeHash`/`ComputeWitnessHash`.

