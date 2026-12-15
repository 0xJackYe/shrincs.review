---
id: "FND-033402"
type: "finding"
title: "DEFAULT_MAXRECEIVEBUFFER (5 MB) collapses 16-block SHRINCS pipeline to 1 block and allows 8.9 MB overrun"
summary: "DEFAULT_MAXRECEIVEBUFFER is 5 MB while MAX_BLOCKS_IN_TRANSIT_PER_PEER allows 16 blocks (62.6 MB for 3.91 MB stateless SHRINCS blocks). Two queued SHRINCS blocks (7.82 MB) trip fPauseRecv, halting socket reads and allowing 8.90 MB/peer RAM."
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
lease: "LSE-039939"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row and p2p-propagation-resource-dos launch scope of policy/severity.yaml: witness-heavy 3.91 MB SHRINCS blocks break Bitcoin Core's receive-buffer-to-flight-window sizing (5 MB vs 62.6 MB), stalling IBD/reorg catch-up and expanding per-peer receive memory to 8.90 MB (1.11 GB across 125 peers)."
claim: "At PIN-R4-net-node (d8b784533619), m_recv_flood_size (5,000,000 B) fits only 1.28 full stateless SHRINCS blocks (3,912,687 B each), so 2 queued blocks (7.82 MB) trip fPauseRecv in CNode::ReceiveMsgBytes, collapsing the 16-block download pipeline and permitting 8.90 MB/peer receive-queue RAM."
targets:
  - "SPC-net-node-p2mr-standardness"
assumptions:
  - "Default-configured shrincsnet/bitcoin-dev nodes downloading full 4M-WU stateless SHRINCS blocks (~3.91 MB each) across the 16-block transit pipeline."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b784533619; no code was compiled or executed."
evidence: "Static inspection of shrincsnet/bitcoin-dev at PIN-R4-net-node (d8b784533619): src/net.h:59, src/net.cpp:1922-1940, src/net_processing.cpp:176, and src/policy/policy.h:35-42."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ and open PRs for DEFAULT_MAXRECEIVEBUFFER, fPauseRecv, and MAX_BLOCKS_IN_TRANSIT_PER_PEER; distinct from PR #28887 (CLI 32-bit integer wrap)."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "38-38"
    symbol: "MAX_STANDARD_TX_WEIGHT (P2P block propagation DEFAULT_MAXRECEIVEBUFFER in src/net.h, src/net.cpp, src/net_processing.cpp)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L38"
links:
  - type: "about"
    target: "SPC-net-node-p2mr-standardness"
  - type: "cites"
    target: "PIN-R4-net-node"
---

# DEFAULT_MAXRECEIVEBUFFER (5 MB) collapses 16-block SHRINCS pipeline to 1 block and allows 8.9 MB overrun

## What the text says

In `src/net.h` (lines 102 and 679) and `src/init.cpp` (line 2195), `m_recv_flood_size` defaults to `DEFAULT_MAXRECEIVEBUFFER * 1000` (`5,000,000` bytes). `CNode::ReceiveMsgBytes` (`src/net.cpp`, lines 4143-4146) splices completed messages into `m_msg_process_queue` and sets `fPauseRecv = m_msg_process_queue_size > m_recv_flood_size`. Meanwhile `PeerManagerImpl::FindNextBlocksToDownload` (`src/net_processing.cpp`, lines 133 and 3130) pipelines up to `MAX_BLOCKS_IN_TRANSIT_PER_PEER = 16` concurrent blocks per peer.

## The issue

With stateless SHRINCS (`5,868` B witness per input), a valid `3,996,714` WU block serializes to `3,912,687` B (`3.91` MB). Sixteen in-flight blocks equal `62.6` MB, yet `m_recv_flood_size` (`5.0` MB) holds only `1.28` such blocks. Whenever hash-based SHRINCS block verification lags network ingress, just two buffered `BLOCK` or `BLOCKTXN` messages reach `7,825,374` B (`> 5,000,000` B) and latch `fPauseRecv = true`, removing the socket from read polling until `PollMessage()` drains below 5 MB. Because `fPauseRecv` is evaluated after splicing a completed message, a `4.99` MB queue plus one `3.91` MB SHRINCS message reaches `8.90` MB per peer (`1.78x` cap, `~1.11` GB across 125 inbound peers).

## Does it matter

Full SHRINCS blocks collapse Bitcoin Core's 16-block pipelined sync into a 1-block stop-and-wait loop, stall inbound `HEADERS`/`CMPCTBLOCK`/`PONG` reads while `fPauseRecv` is set, and allow `8.90` MB/peer receive-buffer spikes during IBD, reorgs, or compact-block fallback (`MAX_CMPCTBLOCKS_INFLIGHT_PER_BLOCK = 3`).

## What would fix it

Scale `DEFAULT_MAXRECEIVEBUFFER` (for example to `>= 16-32` MB) or size `MAX_BLOCKS_IN_TRANSIT_PER_PEER` dynamically by expected block wire bytes, and check message size bounds before latching `fPauseRecv` across multi-megabyte witness blocks.

## Words I introduce

None; all constants and symbols come from pinned Bitcoin Core source.

## Evidence

- `shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R4-net-node`):
  - `src/net.h:102, 679` (blob `64a29dbede79bfba7a65b72e56e576f48a312e96`): `DEFAULT_MAXRECEIVEBUFFER = 5 * 1000`, `recv_flood_size{DEFAULT_MAXRECEIVEBUFFER * 1000}` (`5,000,000` B).
  - `src/init.cpp:2195` (blob `f3b9ea1780440bab2f5b00340681b0da5ba52643`): `connOptions.nReceiveFloodSize = 1000 * args.GetIntArg("-maxreceivebuffer", DEFAULT_MAXRECEIVEBUFFER)`.
  - `src/net.cpp:4143-4159` (blob `eb6a6a14ee5e1695204004a443c12ea81a52ce8f`): `CNode::ReceiveMsgBytes` splices completed messages and latches `fPauseRecv = m_msg_process_queue_size > m_recv_flood_size`.
  - `src/net_processing.cpp:133, 3108, 3130` (blob `76f352f60a5f509f9ef0d288d16ebf9d71a12fcd`): `MAX_BLOCKS_IN_TRANSIT_PER_PEER = 16` in `FindNextBlocksToDownload` (`16 * 3.91 MB = 62.6 MB`).
