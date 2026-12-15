---
id: "FND-032049"
type: "finding"
title: "Signed overflow and 32-bit narrowing on -maxsendbuffer and -maxreceivebuffer disable P2P DoS caps"
summary: "In bitcoin-dev (src/init.cpp:2194-2195; src/net.h:1100-1101), AppInitMain multiplies unbounded int64_t -maxsendbuffer/-maxreceivebuffer by 1000 and narrows to uint32_t; -1 wraps to ~4 GiB/peer (disabling memory DoS caps), 4294968 wraps to 704 bytes (breaking P2P), and >INT64_MAX/1000 triggers UB."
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
lease: "LSE-038299"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml (in_launch_scope: p2p-propagation-resource-dos): silent disabling of per-peer P2P memory DoS limits (~4 GiB/peer), complete P2P communication failure via modulo-2^32 truncation, or C++ signed-overflow UB."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, AppInitMain (src/init.cpp:2194-2195) computes 1000 * args.GetIntArg(\"-maxsendbuffer\" / \"-maxreceivebuffer\", ...) and assigns the int64_t product to 32-bit unsigned int nSendBufferMaxSize / nReceiveFloodSize (src/net.h:1100-1101) with zero bounds checks, causing negative values (-1 -> ~4 GiB/peer) to disable DoS caps, 4294968 to wrap to 704 bytes, and values > INT64_MAX/1000 to invoke signed-overflow UB."
targets:
  - "IMP-net-node"
assumptions:
  - "A node is configured with a negative, >=4294968, or >INT64_MAX/1000 value for -maxsendbuffer or -maxreceivebuffer."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/init.cpp L2194-2195, src/net.h L1100-1101, L1651-1652, and src/net.cpp L548, L1678, L1877, L4221 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for maxsendbuffer, maxreceivebuffer, nSendBufferMaxSize, and nReceiveFloodSize; zero prior matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/init.cpp` (lines 2194–2195), `AppInitMain` sets `connOptions.nSendBufferMaxSize = 1000 * args.GetIntArg("-maxsendbuffer", DEFAULT_MAXSENDBUFFER);` and `connOptions.nReceiveFloodSize = 1000 * args.GetIntArg("-maxreceivebuffer", DEFAULT_MAXRECEIVEBUFFER);`. Both fields in `CConnman::Options` (`src/net.h`, lines 1100–1101) are 32-bit `unsigned int`, while `GetIntArg` returns an unbounded `int64_t`.

## The issue

No range validation is performed on either option. Three failure modes follow directly: (1) `-maxsendbuffer=-1` or `-maxreceivebuffer=-1` computes `-1000`, silently narrowing to `4,294,966,296` (~4 GiB per peer) and disabling per-peer `fPauseSend`/`recv_flood_size` DoS protection; (2) `4294968` computes `4,294,968,000`, silently wrapping modulo `2^32` to `704` bytes and disconnecting/stalling all normal P2P traffic; (3) any value `>= 9223372036854776` (`> INT64_MAX / 1000`) triggers signed 64-bit overflow (C++ undefined behavior).

## Does it matter

Yes. Misconfigured or large buffer options silently disable P2P memory DoS protection (~4 GiB/peer), break all P2P traffic, or trigger undefined behavior.

## What would fix it

Validate `-maxsendbuffer` and `-maxreceivebuffer` to `[1, UINT32_MAX / 1000]` (or use `size_t` with explicit checked bounds) and return `InitError` on out-of-range values.

## Words I introduce

None.

## Evidence

- `shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R3-net-node`, `IMP-net-node`):
  - `src/init.cpp:2194-2195`, `src/net.h:1100-1101, 1651-1652`.

