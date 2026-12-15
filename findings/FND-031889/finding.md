---
id: "FND-031889"
type: "finding"
title: "PeerManagerImpl::FetchBlock cancels downloads and leaks phantom mapBlocksInFlight on ForNode false"
summary: "In bitcoin-dev (src/net_processing.cpp:2086-2124; net.cpp:4242-4255), FetchBlock cancels active block requests and inserts a new mapBlocksInFlight entry before calling ForNode(); when ForNode returns false (pre-VERACK or fDisconnect), FetchBlock returns error without removing the phantom entry."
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
lease: "LSE-038113"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml (in_launch_scope: p2p-propagation-resource-dos): an error-returning getblockfrompeer call cancels active downloads and leaves a phantom mapBlocksInFlight entry that stalls downloading that block from any peer for 10+ minutes."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, PeerManagerImpl::FetchBlock (src/net_processing.cpp:2086-2124) calls RemoveBlockRequest (L2104) and BlockRequested (L2107) before invoking m_connman.ForNode (L2114); when ForNode returns false (!fSuccessfullyConnected || fDisconnect at src/net.cpp:4254), L2119 returns error without calling RemoveBlockRequest(hash, peer_id), leaking a phantom mapBlocksInFlight/vBlocksInFlight entry."
targets:
  - "IMP-net-node"
assumptions:
  - "getblockfrompeer is called targeting a peer that has processed VERSION (so GetPeerRef and CanServeWitnesses succeed) before VERACK, or a peer with fDisconnect set before FinalizeNode."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/net_processing.cpp L2086-2124 and src/net.cpp L4242-4255 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for FetchBlock and 'Peer not fully connected'; zero prior matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/net_processing.cpp` (lines 2086–2124), `PeerManagerImpl::FetchBlock` (called by `getblockfrompeer`) checks `GetPeerRef(peer_id)` (line 2097) and `CanServeWitnesses(*peer)` (line 2101), then calls `RemoveBlockRequest(block_index.GetBlockHash(), std::nullopt)` (line 2104) and `BlockRequested(peer_id, block_index)` (line 2107). Next, line 2114 calls `m_connman.ForNode(peer_id, ...)` to push `GETDATA`, returning `"Peer not fully connected"` at line 2119 if `ForNode` returns `false`.

## The issue

`GetPeerRef` and `CanServeWitnesses` succeed as soon as `VERSION` is processed (before `VERACK`, while `fSuccessfullyConnected == false`) or after `fDisconnect` is set (before `FinalizeNode`). In those states, `ForNode` returns `false` (`src/net.cpp`, line 4254) without pushing `GETDATA`, yet `FetchBlock` returns an error without rolling back `BlockRequested` via `RemoveBlockRequest(hash, peer_id)`.

## Does it matter

Yes. The failed `getblockfrompeer` call cancels existing valid downloads and leaks a phantom entry in `mapBlocksInFlight` and `vBlocksInFlight`, blocking `FindNextBlocks` from downloading that block from any other peer until `BLOCK_DOWNLOAD_TIMEOUT_BASE` (10+ minutes) expires.

## What would fix it

Call `RemoveBlockRequest(block_index.GetBlockHash(), peer_id)` when `ForNode` returns `false`, or verify the peer is fully connected inside `ForNode` before mutating `mapBlocksInFlight`.

## Words I introduce

None.

## Evidence

- `shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R3-net-node`, `IMP-net-node`):
  - `src/net_processing.cpp:2104-2119`: `RemoveBlockRequest` + `BlockRequested` before `ForNode`, no rollback on `false`.
  - `src/net.cpp:4242-4255`: `ForNode` checks `NodeFullyConnected(found)`.

