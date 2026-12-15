---
id: "FND-031568"
type: "finding"
title: "InvToSendBucket debits raw SHRINCS wire bytes against 20 kB/s cap with unclamped TokenBucket::decrement"
summary: "In shrincsnet/bitcoin-dev (src/net_processing.cpp:522-554, 2389; src/util/tokenbucket.h:54), InvToSendBucket debits undiscounted ComputeTotalSize() against SIZE_REFILL=20 kB/s without clamping TokenBucket::decrement, enabling 3.9x-discounted INV starvation and permanent signet backlog saturation."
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
lease: "LSE-037577"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml (in_launch_scope: p2p-propagation-resource-dos): enables 3.9x fee-discounted INV relay starvation (~513 sat/s at min relay fee) and causes permanent inbound INV backlog saturation on 150s SHRINCS signet blocks (26.7 kB/s > 20 kB/s), cascading into BIP 152 compact-block misses."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, InvToSendBucket::TakeForProcessing (src/net_processing.cpp:2389) debits full undiscounted ComputeTotalSize() (including 548-5,778B SHRINCS witnesses) against SIZE_REFILL=20,000 B/s (L522-554), while util::TokenBucket::decrement (src/util/tokenbucket.h:54) executes m_value -= n without clamping to floor, allowing a single 390 KB standard SHRINCS tx to stall inbound INV relay for 19.5s and enabling 3.9x-discounted relay starvation."
targets:
  - "IMP-net-node"
assumptions:
  - "A node relays standard P2MR 0xc2 SHRINCS transactions (548-5,778B witnesses, up to 400,000 WU / ~390 KB raw size) over P2P."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/net_processing.cpp L522-554, L2375-2405, src/util/tokenbucket.h L52-56, and doc/p2mr-pqc.md L232 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for InvToSendBucket, SIZE_REFILL, TakeForProcessing, and size_bucket; zero prior matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/net_processing.cpp` (lines 522–554, 2389), `InvToSendBucket` rate-limits transaction `INV` announcements using a `size_bucket` refilled at `SIZE_REFILL = 20,000` bytes/second for inbound peers (`50,000` B/s for outbound) and debits `txiter->GetTx().ComputeTotalSize()` (full serialized bytes including witnesses) on each announcement. In `src/util/tokenbucket.h` (line 54), `TokenBucket::decrement(n)` subtracts `n` from `m_value` without clamping to a floor.

## The issue

Mempool fees are priced in witness-discounted virtual bytes (`weight / 4`), yet `InvToSendBucket` debits full undiscounted SHRINCS witness bytes and never clamps `decrement` to the `-50 kB` floor. A single standard `400,000` WU (`~390 KB`) SHRINCS transaction drives `m_value` to `-389,999`, halting all inbound `INV` relay for 19.5 seconds. Attackers drain the bucket at a 3.9x fee discount (~513 sat/s at minimum relay fee), and even benign traffic on a 150-second SHRINCS signet (`26.7 kB/s` for full 4 MB blocks) permanently exceeds `SIZE_REFILL = 20 kB/s`.

## Does it matter

Yes. Global transaction relay stalls under SHRINCS witness workloads, growing the inbound `INV` backlog and cascading into BIP 152 compact-block reconstruction misses (`GETBLOCKTXN`/`BLOCKTXN` round-trips).

## What would fix it

Debit virtual size (`GetVirtualTransactionSize`) or scale `SIZE_REFILL` for SHRINCS witness budgets, and clamp `TokenBucket::decrement` to the configured floor.

## Words I introduce

None.

## Evidence

- `shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R3-net-node`, `IMP-net-node`):
  - `src/net_processing.cpp:522-554, 2389`: `SIZE_REFILL = 20'000` and `decrement(txiter->GetTx().ComputeTotalSize())`.
  - `src/util/tokenbucket.h:52-56`: unclamped `m_value -= n`.

