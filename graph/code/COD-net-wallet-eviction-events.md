---
id: "COD-net-wallet-eviction-events"
type: "code-location"
title: "Wallet eviction staging and TxDropped events"
summary: "apply_evicted_txs filters evictions to canonical transactions and stages evicted-at changes in the transaction graph; apply_evicted_txs_events emits TxDropped carrying the earlier canonical snapshot transaction when no direct conflict exists. Persistence uses take_staged."
authors: [40500387]
agent:
  tool: "pi"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "2448-2526"
    symbol: "apply_evicted_txs and apply_evicted_txs_events"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L2448-L2526"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "2565-2587"
    symbol: "events_helper: before/after snapshots and wallet_events call"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L2565-L2587"
links:
  - type: "part-of"
    target: "IMP-net-wallet"
license: "MIT"
---

# Wallet eviction staging and TxDropped events

`Wallet::apply_evicted_txs` (src/wallet/mod.rs L2486-2506) is the staging boundary. It lists canonical transaction ids from `self.tx_graph` with the current chain tip (L2488-2497), filters the supplied `(Txid, u64)` pairs to those canonical txids (L2499-2503), calls `batch_insert_relevant_evicted_at`, and merges the returned `ChangeSet` into `self.stage` (L2505). The doc says the eviction removes a transaction from the canonical `transactions` set while its data remains in the internal transaction graph for history, and the staged changes must be persisted with `Wallet::take_staged` (L2251-2254). `apply_evicted_txs` itself emits no event and does not touch the SHRINCS signer, `FileStateStore`, or any counter; a P2MR SHRINCS leaf consumed by signing is not restored by evicting the transaction.

`apply_evicted_txs_events` (L2517-2526) wraps that call in `events_helper` (L2565-2587). `events_helper` snapshots the chain tip and `map_transactions()` before and after the mutation, then calls `wallet_events`. In `src/wallet/event.rs` L166-183, a txid present in the earlier canonical snapshot but absent from the later one is classified by `direct_conflicts`: a nonempty conflict list emits `TxReplaced { txid, conflicts, .. }`; otherwise it emits `TxDropped { txid, tx: tx1.clone() }`. The `tx` field is therefore the earlier snapshot's `Arc<Transaction>` (tx1) carried into the event, not a fresh value reconstructed from the staged graph changes; the event has no timestamp field. `TxDropped` documents that the transaction may later reappear as `TxUnconfirmed` (event.rs L72-82).

Two existing tests cover these paths, with limits:

- `test_tx_dropped_event` (tests/wallet_event.rs L271-307) uses the generic witness-pubkey wallet fixture. It reaches the event through `apply_update_events` with `evicted_ats = [(new_txid, 220)]` after first adding the tx, and asserts exactly one `TxDropped` whose txid matches. It does not inspect the event's `tx` payload, staged changes/persistence, conflict versus dropped classification, reappearance, timestamps, P2MR/SHRINCS signing, or the counter store.
- `test_apply_evicted_txs_tx_dropped_event` (L511-524) uses the same generic fixture, applies `apply_unconfirmed_txs_events` and then `apply_evicted_txs_events([(txid, 1010)])`, and asserts one `TxDropped` whose `txid` matches and whose `tx` equals the earlier `unconfirmed_tx`. It verifies that the earlier transaction is carried through the event, but does not call `take_staged`, persist the graph, or test conflicts, reappearance, P2MR/SHRINCS inputs, or counter/signer boundaries.


## Sources (all at PIN-R1-net-wallet commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab)

- `src/wallet/event.rs` (blob `b53862db6467f70da9547ce4d6d139333b40c3d6`), L72-82 and L166-183: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/event.rs#L72-L82 and #L166-L183.
- `tests/wallet_event.rs` (blob `f4b395e73b7efd04dac598b0ea4faefc9f14169b`), L271-307 and L511-524: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/wallet_event.rs#L271-L307 and #L511-L524.
- `src/wallet/mod.rs` (blob `4c8fa002cf9702d5083f42ec304a3e9823705ce6`), L2448-2526 and L2565-2587, pinned above.
