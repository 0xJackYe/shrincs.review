---
id: "FND-029921"
type: "finding"
title: "bdk-dev TxBuilder::exclude_below_confirmations is wiped by unspendable and ignores current_height"
summary: "In shrincsnet/bdk-dev src/wallet/tx_builder.rs, TxBuilder::exclude_below_confirmations (and exclude_unconfirmed) eagerly snapshots outpoints into params.unspendable using latest_checkpoint().height(), so chaining unspendable() erases the confirmation filter and current_height() is ignored."
authors: [7635084]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-035289"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml and the bitcoin-state-reuse launch-scope area: TxBuilder::exclude_below_confirmations and exclude_unconfirmed are the primary confirmation-gating defenses against spending replaceable 0-conf or shallowly confirmed UTXOs, yet (1) chaining .unspendable(...) after .exclude_unconfirmed() or .exclude_below_confirmations(k) silently overwrites params.unspendable contrary to the method's documented union semantics, causing Wallet::filter_utxos to select 0-conf UTXOs whose eviction or replacement strands signed transactions after ShrincsSigner has irreversibly burned stateful SHRINCS leaf counters, and (2) exclude_below_confirmations ignores TxBuilder::current_height regardless of call order, either spending under-confirmed UTXOs or falsely excluding confirmed UTXOs (causing InsufficientFunds or forcing extra inputs that burn additional stateful SHRINCS counters)."
claim: "In shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab (PIN-R1-net-wallet), TxBuilder::exclude_below_confirmations (src/wallet/tx_builder.rs L627-643, also invoked by TxBuilder::exclude_unconfirmed at L650-652) eagerly queries self.wallet.list_unspent() against tip_height = self.wallet.latest_checkpoint().height() (L628) and inserts excluded outpoints into the shared self.params.unspendable HashSet (L639-641) rather than recording a minimum-confirmation predicate on TxParams (L248-270) evaluated during Wallet::filter_utxos (src/wallet/mod.rs L1872-1948). This eager shared-set design produces two defects: (1) although the documentation on exclude_below_confirmations (src/wallet/tx_builder.rs L625-626) specifies that chaining it with other filtering calls yields the union of all filters as the final unspendable set, calling .exclude_below_confirmations(k).unspendable(vec) or .exclude_unconfirmed().unspendable(vec) executes self.params.unspendable = unspendable.into_iter().collect() (L601-603), overwriting and discarding every unconfirmed and under-confirmed outpoint previously excluded; and (2) unlike anti-fee-sniping nLockTime and coinbase maturity in Wallet::create_tx and Wallet::filter_utxos (src/wallet/mod.rs L1193-1200, L1321, L1904), which honor params.current_height set via TxBuilder::current_height (src/wallet/tx_builder.rs L846-850), exclude_below_confirmations ignores params.current_height regardless of whether current_height(h) is called before or after exclude_below_confirmations(k), miscomputing confirmation depth whenever h != self.wallet.latest_checkpoint().height()."
targets:
  - "IMP-net-wallet"
assumptions:
  - "A caller building a transaction with Wallet::build_tx chains TxBuilder::exclude_below_confirmations (or TxBuilder::exclude_unconfirmed) with TxBuilder::unspendable, or supplies an explicit height via TxBuilder::current_height that differs from Wallet::latest_checkpoint().height()."
  - "Read-only static inspection of shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab; no upstream code was compiled or executed, and all source logic and docstrings are paraphrased in prose with zero verbatim quotes (license NOASSERTION)."
evidence: "Direct static inspection of src/wallet/tx_builder.rs (blob 6a1ab40796e481416528f9042deca892b236aa26, L248-270, L597-652, L835-850) and src/wallet/mod.rs (blob 4c8fa002cf9702d5083f42ec304a3e9823705ce6, L1193-1200, L1318-1330, L1872-1948) at PIN-R1-net-wallet."
finder_confidence: 0.98
prior_art: "Searched all merged findings, graveyard records, existing_findings_dedup.md, and open PRs on PIN-R1-net-wallet for exclude_below_confirmations, exclude_unconfirmed, unspendable, and current_height (zero prior findings on exclude_below_confirmations or exclude_unconfirmed). Distinct from FND-018014 (TxBuilder::current_height panicking when height >= 500_000_000) and FND-022094 (Wallet::build_fee_bump allowing manual add_utxo to spend replaced outputs)."
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/tx_builder.rs"
    blob: "6a1ab40796e481416528f9042deca892b236aa26"
    lines: "248-270"
    symbol: "TxParams (lacks dedicated min_confirmations field; shares single unspendable HashSet)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs#L248-L270"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/tx_builder.rs"
    blob: "6a1ab40796e481416528f9042deca892b236aa26"
    lines: "597-652"
    symbol: "TxBuilder::unspendable, TxBuilder::exclude_below_confirmations, TxBuilder::exclude_unconfirmed"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs#L597-L652"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/tx_builder.rs"
    blob: "6a1ab40796e481416528f9042deca892b236aa26"
    lines: "835-850"
    symbol: "TxBuilder::current_height (records params.current_height ignored by exclude_below_confirmations)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs#L835-L850"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "1193-1200"
    symbol: "Wallet::create_tx (resolves current_height from params.current_height or chain tip)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L1193-L1200"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "1872-1948"
    symbol: "Wallet::filter_utxos (evaluates coinbase maturity at current_height and filters by params.unspendable)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L1872-L1948"
links:
  - type: "about"
    target: "IMP-net-wallet"
  - type: "cites"
    target: "PIN-R1-net-wallet"
---

## What the text says

In `shrincsnet/bdk-dev` (`src/wallet/tx_builder.rs`, lines 615-649), `TxBuilder::exclude_below_confirmations` and `TxBuilder::exclude_unconfirmed` promise to exclude outputs with fewer than the requested confirmations and state that chaining with other filters yields the union of all exclusions. `TxBuilder::current_height` (lines 835-845) lets callers override the wallet's synced checkpoint height during transaction building.

## The issue

`exclude_below_confirmations` does not store a minimum confirmation threshold in `TxParams`. Instead, it eagerly scans `list_unspent()` against `latest_checkpoint().height()` and inserts matching outpoints into `params.unspendable`. Because `TxBuilder::unspendable` overwrites `params.unspendable` outright, chaining `.exclude_unconfirmed().unspendable(list)` silently wipes out the confirmation filter. Hardcoding `latest_checkpoint().height()` also ignores `TxBuilder::current_height` regardless of call order.

## Does it matter

Yes. Spending an unconfirmed parent with stateful SHRINCS signatures is hazardous: if the parent is replaced or evicted, the child becomes invalid while its consumed one-time SHRINCS leaves are permanently lost. Callers chaining `unspendable` silently spend unconfirmed coins, while `current_height` overrides either falsely reject confirmed UTXOs (causing `InsufficientFunds` or extra inputs) or spend under-confirmed outputs.

## What would fix it

Add `min_confirmations: Option<u32>` to `TxParams`, store the maximum threshold in `exclude_below_confirmations`, and enforce it inside `Wallet::filter_utxos` using the resolved `current_height`.

## Words I introduce

- **Eager shared-set snapshot**: computing excluded outpoints immediately during a builder method call and writing them into `TxParams.unspendable`, rather than storing the filter rule on `TxParams` and evaluating it when `finish()` runs `Wallet::filter_utxos`.

## Technical details

All source references below are paraphrased from `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab` (`PIN-R1-net-wallet`, `license: NOASSERTION`), with zero verbatim code quotes.

### Step-by-step call-path trace

1. **Shared `TxParams.unspendable` field with no confirmation-threshold state (`src/wallet/tx_builder.rs` L248-270)**:
   - `TxParams` holds `unspendable: HashSet<OutPoint>` (L255) and `current_height: Option<absolute::LockTime>` (L266), with no separate `min_confirmations` field.
2. **Eager snapshot in `exclude_below_confirmations` and `exclude_unconfirmed` (`src/wallet/tx_builder.rs` L615-652)**:
   - `TxBuilder::exclude_unconfirmed` (L650-652) calls `self.exclude_below_confirmations(1)`.
   - `TxBuilder::exclude_below_confirmations(&mut self, min_confirms: u32)` (L627-643) reads `tip_height = self.wallet.latest_checkpoint().height()` (L628), iterates `self.wallet.list_unspent()` (L629-631), computes each output's confirmation count from `chain_position.confirmation_height_upper_bound()` as `0` if unconfirmed or `tip_height.saturating_add(1).saturating_sub(h)` if confirmed at height `h` (L633-636), and inserts every outpoint whose count is strictly less than `min_confirms` into `self.params.unspendable` (L639-641).
   - Lines 625-626 explicitly document that chaining `exclude_below_confirmations` with other builder filters produces the union of all filters in the final unspendable outpoint set.
3. **Wholesale overwrite in `TxBuilder::unspendable` (`src/wallet/tx_builder.rs` L597-604)**:
   - `TxBuilder::unspendable(&mut self, unspendable: Vec<OutPoint>)` assigns `self.params.unspendable = unspendable.into_iter().collect()` (L602).
   - Because `exclude_below_confirmations` stored its output directly inside `self.params.unspendable`, any builder chain where `.unspendable(vec)` runs after `.exclude_below_confirmations(k)` or `.exclude_unconfirmed()` — including `.exclude_unconfirmed().unspendable(vec![])` or `.exclude_below_confirmations(6).unspendable(vec![frozen_op])` — discards every outpoint inserted at L640.
   - When `TxBuilder::finish` calls `Wallet::create_tx` -> `Wallet::filter_utxos` (`src/wallet/mod.rs` L1321, L1933), the check `!params.unspendable.contains(&local_output.outpoint)` tests only `vec`, admitting 0-conf and under-confirmed UTXOs into `optional_utxos` (or `required_utxos` when `drain_wallet` is set at L1324-1326).
4. **Inconsistency with `TxBuilder::current_height` (`src/wallet/tx_builder.rs` L835-850; `src/wallet/mod.rs` L1193-1200, L1321, L1904)**:
   - `TxBuilder::current_height(&mut self, height: u32)` stores `Some(LockTime::from_height(height).expect(...))` in `self.params.current_height` (L846-849).
   - In `Wallet::create_tx` (`src/wallet/mod.rs` L1193-1200), `current_height` defaults to `self.chain.tip().height()` only when `params.current_height` is `None`, and is then passed as `current_height.to_consensus_u32()` to `self.filter_utxos(...)` (L1321), where `full_txo.is_mature(current_height)` (L1904) evaluates coinbase maturity against the caller-supplied height.
   - By contrast, `exclude_below_confirmations` (L628) never reads `self.params.current_height`, even if `.current_height(h)` was called first:
     - **Case A (`h = 105`, `latest_checkpoint().height() = 100`, `min_confirms = 6`)**: a UTXO confirmed at block `100` has `105 + 1 - 100 = 6` confirmations at `current_height = 105`, yet L635 computes `100 + 1 - 100 = 1 < 6` and inserts it into `params.unspendable`, falsely excluding a 6-confirmation coin.
     - **Case B (`h = 102`, `latest_checkpoint().height() = 105`, `min_confirms = 6`)**: a UTXO confirmed at block `100` has only `102 + 1 - 100 = 3 < 6` confirmations at `current_height = 102`, yet L635 computes `105 + 1 - 100 = 6 >= 6` and leaves it spendable.
