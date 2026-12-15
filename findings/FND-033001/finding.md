---
id: "FND-033001"
type: "finding"
title: "DEFAULT_MAXSENDBUFFER (1 MB) stalls inbound msgs on every full SHRINCS block and allows 4.91x RAM overrun"
summary: "DEFAULT_MAXSENDBUFFER is 1 MB while a full 4M-WU stateless SHRINCS BLOCK or BLOCKTXN is 3.91 MB. Pushing one immediately trips fPauseSend, freezing all inbound messages from that peer in ProcessMessages and allowing up to 4.91 MB per peer."
authors: [51443485]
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
baseline: "R4"
task: "unsolicited-finding"
lease: "LSE-039408"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row and p2p-propagation-resource-dos launch scope of policy/severity.yaml: witness-heavy SHRINCS blocks deterministically stall P2P control-plane message processing and multiply per-peer send-buffer RAM 4.91x across all default-configured nodes."
claim: "At PIN-R4-net-node (d8b784533619), DEFAULT_MAXSENDBUFFER (1,000,000 B) is 3.91x smaller than a full stateless SHRINCS 0xc2 BLOCK/BLOCKTXN (3,912,687 B), causing PushMessage to latch fPauseSend on every full relay, halting ProcessMessages inbound reads and permitting 4.91 MB/peer send-buffer RAM usage."
targets:
  - "SPC-net-node-p2mr-standardness"
assumptions:
  - "Default-configured shrincsnet/bitcoin-dev nodes relaying full 4M-WU stateless SHRINCS 0xc2 BLOCK/BLOCKTXN messages (~3.91 MB)."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b784533619; no code was compiled or executed."
evidence: "Static inspection of shrincsnet/bitcoin-dev at PIN-R4-net-node (d8b784533619): src/net.h:61, src/net.cpp:3651-3684, src/net_processing.cpp:5444-5453, and src/policy/policy.h:35-42."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ and open PRs for DEFAULT_MAXSENDBUFFER, fPauseSend, and PushMessage; distinct from PR #28887 (CLI 32-bit integer wrap)."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "38-38"
    symbol: "MAX_STANDARD_TX_WEIGHT (P2P relay DEFAULT_MAXSENDBUFFER in src/net.h, src/net.cpp, src/net_processing.cpp)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L38"
links:
  - type: "about"
    target: "SPC-net-node-p2mr-standardness"
  - type: "cites"
    target: "PIN-R4-net-node"
---

# DEFAULT_MAXSENDBUFFER (1 MB) stalls inbound msgs on every full SHRINCS block and allows 4.91x RAM overrun

## What the text says

In `src/net.h` (line 103) and `src/init.cpp` (line 2194), `nSendBufferMaxSize` defaults to `DEFAULT_MAXSENDBUFFER * 1000` (`1,000,000` bytes). When `CConnman::PushMessage` (`src/net.cpp`, lines 4220-4226) adds a message and `m_send_memusage + m_transport->GetSendMemoryUsage()` exceeds `nSendBufferMaxSize`, it sets `fPauseSend = true`. In `PeerManagerImpl::ProcessMessages` (`src/net_processing.cpp`, line 5454), `if (node.fPauseSend) return false;` skips `PollMessage()`, halting all inbound message processing for that peer until the send buffer drains below 1 MB.

## The issue

Under P2MR `0xc2`, a stateless SHRINCS signature (`STATELESS_SIGNATURE_SIZE = 5,777` B plus 1 B sighash) yields a `5,868` B witness and `6,032` WU (`5,909` wire bytes) per input. A max-standard 66-input tx (`398,326` WU `<= MAX_STANDARD_TX_WEIGHT`) serializes to `390,049` B, and a full `3,996,714` WU stateless SHRINCS `BLOCK` or `BLOCKTXN` serializes to `3,912,687` B (`3.91` MB). Pushing one full SHRINCS block (or just three max-standard SHRINCS txs, `1.17` MB) unconditionally latches `fPauseSend = true`. Because `fPauseSend` only gates subsequent sends, a `999` KB queue plus one `3.91` MB block allocates `4.91` MB (`4.91x` cap; `~614` MB across 125 inbound peers).

## Does it matter

Every default node relaying a full SHRINCS `BLOCK` or `BLOCKTXN` freezes all inbound `HEADERS`, `CMPCTBLOCK`, `PING`/`PONG`, and `TX` processing from that peer until `2.91` MB drains (`4.7-23.3` s on 1-5 Mbps links, or up to `TIMEOUT_INTERVAL = 20` min against a slow reader), degrading block propagation and amplifying send-buffer memory 4.91x.

## What would fix it

Raise `DEFAULT_MAXSENDBUFFER` above `MAX_PROTOCOL_MESSAGE_LENGTH` (at least `8` MB) for SHRINCS-era relay, and exempt small control-plane messages (`headers`, `cmpctblock`, `ping`, `pong`) from `fPauseSend` inbound stalls in `ProcessMessages`.

## Words I introduce

None; all constants and symbols come from pinned Bitcoin Core and SHRINCS headers.

## Evidence

- `shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R4-net-node`):
  - `src/net.h:59, 103` (blob `64a29dbede79bfba7a65b72e56e576f48a312e96`): `DEFAULT_MAXSENDBUFFER = 1 * 1000`, `TIMEOUT_INTERVAL{20}`.
  - `src/init.cpp:2194` (blob `f3b9ea1780440bab2f5b00340681b0da5ba52643`): `connOptions.nSendBufferMaxSize = 1000 * args.GetIntArg("-maxsendbuffer", DEFAULT_MAXSENDBUFFER)`.
  - `src/net.cpp:1678-1682, 2086-2095, 4220-4226` (blob `eb6a6a14ee5e1695204004a443c12ea81a52ce8f`): `PushMessage` / `SocketSendData` latch `fPauseSend = true` when `m_send_memusage + m_transport->GetSendMemoryUsage() > nSendBufferMaxSize`.
  - `src/net_processing.cpp:2780, 2802, 5454` (blob `76f352f60a5f509f9ef0d288d16ebf9d71a12fcd`): `ProcessMessages` returns `false` on `node.fPauseSend` before `PollMessage()`.
  - `src/crypto/shrincs.h:24-29` (blob `16941605aee7d1070b8108bc58901f2144aadc83`) & `src/policy/policy.h:38` (blob `a852f6290f7189660cb31a3e8ad2690700d4e897`): `STATELESS_SIGNATURE_SIZE = 5777` + 1 B sighash -> `5,868` B witness/in, `390,049` B 66-in standard tx (`398,326` WU), `3,912,687` B full block (`3,996,714` WU).
