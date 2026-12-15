---
id: "FND-032633"
type: "finding"
title: "PrivateBroadcast::Add silently drops re-broadcasts of resolved txs while connections exist"
summary: "In bitcoin-dev (src/private_broadcast.cpp:13-39,176-181), PrivateBroadcast::Add only prunes resolved entries once !IsPending and all prior connections disconnect, and otherwise returns AlreadyPresent (mapped to OK) without clearing resolved, silently dropping explicit re-broadcasts."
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
lease: "LSE-038985"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: silent transaction broadcast loss where sendrawtransaction returns OK on explicit re-broadcast of a previously resolved tx while any prior connection is pending/active, leaving resolved=true so retries never run."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, PrivateBroadcast::Add (src/private_broadcast.cpp:18-33) fails to prune a state.resolved entry while IsPending(state) is true (L176-181 ignores resolved) or any prior connection has not disconnected, then returns AddResult::AlreadyPresent (L25, mapped to TransactionError::OK at src/net_processing.cpp:2505) without clearing state.resolved, causing GetStale/TryGrantRetry/GetBroadcastInfo to permanently skip the re-broadcast."
targets:
  - "IMP-net-node"
assumptions:
  - "A node with -privatebroadcast=1 marks a transaction resolved (e.g., transient echo or rejection) and the user or wallet explicitly re-submits it via sendrawtransaction while fewer than INITIAL_CONNECTION_COUNT (3) connections have picked it or any prior connection is still open (up to 60s)."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/private_broadcast.cpp L13-39, L55-62, L72-82, L137-181 and src/net_processing.cpp L2497-2513 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for PrivateBroadcast::Add and AddResult::AlreadyPresent; zero matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/private_broadcast.cpp` (lines 18–33), `PrivateBroadcast::Add()` prunes an existing entry only when `state.resolved && !IsPending(state) && std::ranges::all_of(state.send_statuses, disconnected)`, where `IsPending(state)` (lines 176–181) deliberately ignores `state.resolved`. Immediately afterward (lines 24–25), if the transaction is still in `m_transactions` and `send_statuses.size() < m_max_send_attempts`, `Add()` returns `AddResult::AlreadyPresent` without modifying `state.resolved`. In `src/net_processing.cpp` (lines 2505–2507), `InitiateTxBroadcastPrivate()` maps `AlreadyPresent` to `TransactionError::OK`.

## The issue

If a transaction was marked `state.resolved = true` and the user or wallet explicitly re-submits it via `sendrawtransaction` while either fewer than `INITIAL_CONNECTION_COUNT` (3) connections have picked it (`IsPending == true`) or any prior private-broadcast connection has not yet disconnected (up to 60s), `Add()` neither prunes the stale entry nor clears `state.resolved`.

## Does it matter

Because `state.resolved` stays `true`, `GetStale()` (line 144), `TryGrantRetry()` (line 77), and `GetBroadcastInfo()` (line 163) all skip the transaction. When a previously resolved transaction is evicted or reorged out and the user explicitly re-broadcasts it via `sendrawtransaction`, the RPC reports success (`OK`) while silently dropping the re-broadcast and never retrying it.

## What would fix it

In `PrivateBroadcast::Add()`, when `it != m_transactions.end()` and `it->second.resolved` is `true`, clear `it->second.resolved = false`, refresh `time_added = NodeClock::now()`, schedule fresh sends (at least `INITIAL_CONNECTION_COUNT`), and return `AddResult::Added`.

## Words I introduce

- **Sticky resolved entry**: A `PrivateBroadcast` transaction entry whose `resolved == true` flag prevents retries and status reporting yet cannot be pruned or reset by `Add()` while prior connections remain pending or connected.

## Detailed Analysis

### Code Path

1. `PrivateBroadcast::Add(tx)` (`src/private_broadcast.cpp:18-22`) skips pruning because `IsPending(state)` (L176–181) ignores `resolved` or a prior connection is not disconnected.
2. Line 25 returns `AddResult::AlreadyPresent` without resetting `state.resolved = false`.
3. `InitiateTxBroadcastPrivate` (`src/net_processing.cpp:2505-2507`) returns `TransactionError::OK` while `GetStale()`/`TryGrantRetry()` skip the entry permanently.

### Reproduction Steps

1. Call `PrivateBroadcast::Add(tx)` (`planned_sends = 3`), then `PickTxForSend(node1, addr1)` (`IsPending == true`, `node1` still connected).
2. Call `MarkResolved(tx)` (`resolved = true`), then call `Add(tx)` again to re-broadcast.
3. Observe `Add(tx)` returns `AlreadyPresent` (`OK`), while `GetBroadcastInfo()` and `GetStale()` omit `tx` and `TryGrantRetry(tx)` returns `false`.

