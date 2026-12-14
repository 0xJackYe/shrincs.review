---
id: "FND-031571"
type: "finding"
title: "Count-only MAX_PEER_TX_REQUEST_IN_FLIGHT=100 with 60s expiry causes 39 MB SHRINCS retry storms"
summary: "In bitcoin-dev (src/node/txdownloadman.h:25,38; txdownloadman_impl.cpp:267-289), TxDownloadManagerImpl bounds in-flight GETDATA strictly by count (100 txs) with a fixed 60s expiry, allowing 39 MB per-peer SHRINCS bursts that time out on constrained links and trigger multi-peer retry storms."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R3"
task: "unsolicited-finding"
lease: "LSE-037585"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml (in_launch_scope: p2p-propagation-resource-dos): under 548-5,778B SHRINCS witnesses, 100 in-flight txs per peer represent 6-39 MB, exceeding 60s transfer time on 5-20 Mbps links and triggering 2x-Nx duplicate P2P bandwidth amplification."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, TxDownloadManagerImpl (src/node/txdownloadman.h:25,38; src/node/txdownloadman_impl.cpp:221,255,267-289) caps in-flight tx requests purely by count (MAX_PEER_TX_REQUEST_IN_FLIGHT = 100) and stamps every item in a batch with fixed GETDATA_TX_INTERVAL = 60s (L281) without byte accounting; under SHRINCS witnesses (up to ~390 KB/tx), 100 in-flight txs total up to 39 MB per peer, exceeding 60s on constrained links and triggering duplicate multi-peer re-requests while TCP transfers are still in flight."
targets:
  - "IMP-net-node"
assumptions:
  - "A node downloads bursts of large standard SHRINCS transactions over a constrained link (e.g., 5 Mbps, or 10-20 Mbps shared across peers)."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/node/txdownloadman.h L25, L38 and src/node/txdownloadman_impl.cpp L221, L255, L267-289 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for MAX_PEER_TX_REQUEST_IN_FLIGHT and GETDATA_TX_INTERVAL; zero prior matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/node/txdownloadman.h` (lines 25, 38) and `src/node/txdownloadman_impl.cpp` (lines 267–289), `TxDownloadManagerImpl` limits in-flight transaction requests per peer purely by count (`MAX_PEER_TX_REQUEST_IN_FLIGHT = 100`) and stamps every transaction in a `GetRequestsToSend` batch with the same fixed expiry `current_time + GETDATA_TX_INTERVAL` (`60s`, line 281).

## The issue

In pre-quantum Bitcoin (~250 B/tx), 100 in-flight transactions represent ~25 KB. Under SHRINCS witnesses (5,870 B for a 1-input stateless transaction, ~60 KB for 10 inputs, up to ~390 KB at `MAX_STANDARD_TX_WEIGHT`), 100 in-flight transactions represent 6 MB to 39 MB per peer. On a 5 Mbps link (625 KB/s) or across multiple peers sharing a 10–20 Mbps link, transferring 39 MB takes more than 62 seconds, exceeding `GETDATA_TX_INTERVAL` (60s). Tail items in the batch time out while the first peer's `TX` messages are still queued in TCP buffers, causing `GetRequestable` (line 271) to immediately re-request the same large transactions from additional peers.

## Does it matter

Yes. On congested or bandwidth-constrained links, SHRINCS transaction bursts trigger self-reinforcing multi-peer retry storms that amplify P2P bandwidth by 2x–Nx and stall transaction relay.

## What would fix it

Scale `MAX_PEER_TX_REQUEST_IN_FLIGHT` down (or track an estimated in-flight byte budget / sliding per-item deadline) and account for expected SHRINCS witness sizes in `GETDATA_TX_INTERVAL`.

## Words I introduce

None.

## Evidence

- `shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R3-net-node`, `IMP-net-node`):
  - `src/node/txdownloadman.h:25, 38`: `MAX_PEER_TX_REQUEST_IN_FLIGHT = 100`, `GETDATA_TX_INTERVAL = 60s`.
  - `src/node/txdownloadman_impl.cpp:271, 281`: batch timeout `current_time + GETDATA_TX_INTERVAL` with no byte/weight cap.

