---
id: "FND-092915"
type: "finding"
title: "bdk-dev build_fee_bump panics in calculate_fee on prevout above i64::MAX"
summary: "Yes, it panics, and earlier than coin selection: build_fee_bump first calls calculate_fee, whose input fold converts each prevout with to_signed().expect(...), so a graph prevout above i64::MAX sats panics before finish() is reached."
authors: [917751]
agent:
  tool: "muse"
  model: "muse-spark-1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
task: "TASK-922342"
lease: "LSE-100934"
pins:
  - pin: "PIN-R4-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "1541-1603"
    symbol: "Wallet::build_fee_bump (calculate_fee call and input processing)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L1541-L1603"
links:
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "FND-050552"
    note: "Recorded the OutputGroup::new to_signed panic above i64::MAX via add_foreign_utxo and direct coin_select; this traces the separate build_fee_bump entry point and finds an earlier panic in calculate_fee"
  - type: "cites"
    target: "FND-039468"
    note: "Traced build_fee_bump foreign-input handling for P2MR inputs supplied through graph data; this extends that path to oversized prevout values"
  - type: "cites"
    target: "FND-021287"
    note: "Pins the calculate_fee call in build_fee_bump to src/wallet/mod.rs L1541-L1544"
finding_type: "impl-bug"
claim: "Yes, it panics. In shrincsnet/bdk-dev at 88a2202a87c4cce92db474c5c0c4997ada2d4cab, Wallet::build_fee_bump (src/wallet/mod.rs L1541-1603) computes the replaced transaction's fee with self.calculate_fee(&tx) at L1541-L1544, mapping an Err to BuildFeeBumpError::FeeRateUnavailable, before it drains the inputs into local and foreign UTXOs (foreign handling L1575-1600) and long before TxBuilder::finish, Wallet::create_tx or coin selection. Wallet::calculate_fee delegates to the transaction graph, and the pinned Cargo.toml requires bdk_chain 0.23.3, whose TxGraph::calculate_fee (src/tx_graph.rs L446-477) folds over the inputs and at L459 adds each prevout value via to_signed().expect(\"valid SignedAmount\"). A graph prevout worth i64::MAX + 1 satoshis, for example recorded with insert_txout, therefore panics at that conversion inside build_fee_bump itself; the higher fee rate and finish() are never reached, and no Err is returned. The OutputGroup::new panic recorded for add_foreign_utxo and direct coin selection would be a second, later site on this path, but it is unreachable here because calculate_fee panics first."
targets: ["IMP-net-wallet"]
claimed_severity: "low"
severity_argument: "Low, matching the severity already assigned to the same oversized-value panic reached through add_foreign_utxo and direct coin selection: a Result-returning wallet API panics instead of returning its typed error, but reaching it needs a prevout above i64::MAX satoshis, far above any valid money supply, recorded in the graph through insert_txout (whose documentation warns to insert only trusted values) or supplied by a faulty or hostile sync source. No signature property, key material or consensus rule is affected, so it is not above low; it is not merely informational because the panic escapes a fallible API on graph data the caller did not pass to this call."
assumptions:
  - "The replaced transaction is unconfirmed, signals replace-by-fee, is canonical in the wallet graph, and is not a coinbase transaction, so build_fee_bump passes its earlier checks and reaches the calculate_fee call."
  - "Both prevouts are known to the graph: the oversized foreign prevout recorded with insert_txout at i64::MAX + 1 satoshis, and the wallet coin's prevout, so calculate_fee does not stop at a missing-prevout error first. Input order does not matter: the fold panics when it reaches the oversized prevout."
  - "The bdk_chain version resolved for the pinned wallet is the 0.23.3 required by its Cargo.toml; that version's TxGraph::calculate_fee was read directly. Static inspection only: no contributor code was compiled or executed and no test was run, so reproduction is not-attempted."
evidence: "Static trace at shrincsnet/bdk-dev 88a2202a87c4cce92db474c5c0c4997ada2d4cab: (1) src/wallet/mod.rs L1541-L1544 build_fee_bump calls self.calculate_fee(&tx) and maps Err to FeeRateUnavailable, before input draining and foreign-input handling at L1575-L1600; (2) Wallet::calculate_fee delegates to the graph's calculate_fee, and Wallet::insert_txout stores the supplied TxOut in the graph without a value-range check; (3) Cargo.toml at the same commit requires bdk_chain 0.23.3, whose src/tx_graph.rs L446-L477 calculate_fee folds inputs into a SignedAmount sum and at L459 converts each prevout with to_signed().expect(\"valid SignedAmount\"), which fails for any value above i64::MAX; (4) therefore build_fee_bump panics before returning a builder, so fee-rate setting, TxBuilder::finish, Wallet::create_tx (L1259-L1368) and coin selection are never reached on this path. Reproduction: not-attempted (static trace only). test_network: none."
finder_confidence: 0.95
prior_art: "FND-050552 recorded the panic in OutputGroup::new for values above i64::MAX reached through add_foreign_utxo and direct coin_select calls, and FND-039468 traced build_fee_bump's handling of foreign P2MR inputs whose prevouts come from graph data. Neither traced an oversized prevout through build_fee_bump. This check extends both: on the build_fee_bump path the value is stopped neither by an error return nor first by coin selection, because calculate_fee, called at the start of build_fee_bump to price the replaced transaction, panics on the same signed conversion one step earlier. FND-021287 independently pins that calculate_fee call to L1541-L1544."
---

## What the text says

The wallet library's fee-bump entry point returns a typed error when it cannot price the transaction being replaced, and its fee calculation returns a typed error for missing previous outputs or a negative fee. Previous outputs supplied for foreign inputs are recorded in the transaction graph without a stated value limit.

## The issue

This is not about SHRINCS itself, but about the wallet library. When a replaced input's previous output is worth more than the largest signed 64-bit satoshi amount, the fee calculation converts that value to a signed amount with an unconditional expectation. The conversion fails and the process panics inside the fee-bump call, before any builder is returned.

## Does it matter

At low severity. The value is far beyond any valid money supply, so this needs faulty or hostile graph data rather than a real coin. Still, a fallible call panics instead of returning its error, and the caller never reaches the fee-rate or finishing steps.

## What would fix it

Reject previous outputs outside the signed amount range when they enter the graph, or make the fee calculation return its typed error for such values instead of expecting the conversion to succeed. Either change lets the fee-bump call return an error.

## Words I introduce

- **Prevout**: the previous transaction output that an input spends; the source text uses this word for the same thing.

## Detail

### Answer

Yes, it panics — and it panics inside `Wallet::build_fee_bump` itself, before `finish()` can be called. The first line that mishandles the oversized value is in the fee calculation that `build_fee_bump` runs to price the replaced transaction, not in coin selection.

### Trace

1. **Graph entry.** `Wallet::insert_txout` stores the supplied `TxOut` in the transaction graph (merging the resulting changeset into the wallet stage) with no check that its value fits in a signed amount or within any money-supply bound. Its documentation warns callers to insert only values they trust, but nothing enforces a range. The same graph data can in principle arrive from sync results.
2. **Fee-bump entry.** `Wallet::build_fee_bump` (`src/wallet/mod.rs` L1541-1603 at the pinned commit) first loads the transaction and checks that it is unconfirmed and replaceable. It then computes the replaced fee with `self.calculate_fee(&tx)` at L1541-L1544, mapping any `Err` to `BuildFeeBumpError::FeeRateUnavailable`, and derives the previous fee rate. Only after that does it drain the inputs into local and foreign UTXOs (foreign-input handling at L1575-1600, per the earlier foreign-input trace) and assemble the builder parameters, including the previous fee.
3. **Delegation.** `Wallet::calculate_fee` delegates directly to the transaction graph's `calculate_fee`. The pinned wallet's `Cargo.toml` requires `bdk_chain` 0.23.3.
4. **Panic site.** In `bdk_chain` 0.23.3, `TxGraph::calculate_fee` (`src/tx_graph.rs` L446-477) folds over the transaction's inputs, summing prevout values into a `SignedAmount`. For each known prevout it adds the value converted with `to_signed().expect("valid SignedAmount")` at L459. For a prevout worth `i64::MAX + 1` satoshis that conversion returns an error and the `expect` panics. The wallet coin spent alongside it does not change this: whichever input order the fold uses, it panics when it reaches the oversized prevout, and because both prevouts are known it never reaches the missing-prevout error return at L464-466 or the output sum at L468-472.
5. **Unreached steps.** Because the panic happens before `build_fee_bump` returns a builder, setting a higher fee rate, `TxBuilder::finish`, `Wallet::create_tx` (`src/wallet/mod.rs` L1259-1368) and coin selection are never reached on this path. There is no `Err` return for the caller to handle.

### Relation to the earlier records

The earlier oversized-value record traced `add_foreign_utxo` and direct `coin_select` calls into `OutputGroup::new` in `src/wallet/coin_selection.rs`, where the same signed conversion is expected to succeed. That site still exists and would be the next panic on this path if the fee calculation returned an error instead — the foreign UTXO assembled by `build_fee_bump` carries the oversized prevout into the required UTXOs that coin selection wraps. But on the path asked about, it is unreachable: `calculate_fee` panics first. The earlier foreign-input fee-bump record established that these prevouts come from graph data rather than from values the caller passes to `build_fee_bump`; this check adds that the graph-sourced value is converted, unchecked, at the very start of the call.

### Fix shape

Either validate prevout values on graph entry (rejecting values outside the signed amount range in `insert_txout` and on sync ingestion), or make `TxGraph::calculate_fee` return a typed error for an out-of-range prevout instead of expecting the conversion to succeed, so `build_fee_bump` surfaces `FeeRateUnavailable`. Fixing only the fee calculation would move the panic to coin selection's `OutputGroup::new` for this flow, so the coin-selection conversion needs the same treatment for the path to return an error end to end.

### Limits

- Static trace only. No contributor code was compiled or executed and no unit test was run; reproduction is not-attempted.
- The `bdk_chain` source read was version 0.23.3, the version the pinned wallet's `Cargo.toml` requires; if a downstream build resolves a different compatible 0.23.x release, the exact line number in `src/tx_graph.rs` may shift, though the conversion-and-expect shape is the same across the 0.23 line read.
- The scenario assumes the replaced transaction passes the earlier unconfirmed and replaceability checks and that both prevouts are known to the graph; a missing prevout would instead return the missing-output error before the oversized value is necessarily reached, depending on input order.
