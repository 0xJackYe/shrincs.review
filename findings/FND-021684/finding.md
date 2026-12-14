---
id: "FND-021684"
type: "finding"
title: "bdk-dev Wallet::get_psbt_input silently omits witness_utxo and non_witness_utxo when prev_tx is absent from TxGraph"
summary: "In shrincsnet/bdk-dev src/wallet/mod.rs:2030-2080, Wallet::get_psbt_input populates witness_utxo and non_witness_utxo only inside if let Some(prev_tx) = get_tx(txid), ignoring utxo.txout and silently returning an unsignable UTXO-less psbt::Input when prev_tx is absent."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "supervised"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - model: "gemini-4-neon-medium"
      tool: "antigravity"
      role: "Wave 71 Sniper A Pinned-Paths Wallet & Miniscript Audit 4"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-024910"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low severity under policy/severity.yaml: Wallet::get_psbt_input silently produces an unsignable PSBT input lacking witness_utxo/non_witness_utxo when prev_tx is absent from TxGraph, causing signing failures without compromising unforgeability or key secrecy."
targets:
  - "IMP-net-wallet"
assumptions:
  - "A wallet holds a confirmed floating TxOut synced via TxUpdate { txouts, anchors } without the full prev_tx in TxGraph, or a caller invokes public Wallet::get_psbt_input directly."
evidence: "Static verification of src/wallet/mod.rs lines 1905-1920 and 2030-2082 in shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab."
finder_confidence: 0.90
prior_art: "Distinct from FND-004363 (Wallet::complete_transaction foreign P2MR UTXO is_p2tr check); no prior finding covers Wallet::get_psbt_input omitting witness_utxo/non_witness_utxo when prev_tx is absent from TxGraph."
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "1905-1920"
    symbol: "Wallet::filter_utxos accepting confirmed floating TxOuts"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L1905-L1920"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "2030-2082"
    symbol: "Wallet::get_psbt_input and Wallet::update_psbt_with_descriptor"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L2030-L2082"
links:
  - type: "about"
    target: "IMP-net-wallet"
claim: "In shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab, Wallet::get_psbt_input (src/wallet/mod.rs:2030-2073) receives utxo: LocalOutput (including utxo.txout) yet populates psbt_input.witness_utxo and psbt_input.non_witness_utxo exclusively inside `if let Some(prev_tx) = self.tx_graph.graph().get_tx(prev_output.txid)` (lines 2059-2071). When prev_tx is absent from TxGraph (for example, confirmed floating TxOuts admitted by filter_utxos at lines 1905-1920), get_psbt_input silently returns Ok(psbt_input) with neither UTXO field set, causing update_psbt_with_descriptor (lines 2075-2082) to skip the input and downstream signers to fail."
---

## What the text says

In `bdk-dev`, `Wallet::get_psbt_input` (`src/wallet/mod.rs` lines 2030–2073) builds a `psbt::Input` from a `LocalOutput` (`utxo`), and `Wallet::update_psbt_with_descriptor` (lines 2075–2082) updates PSBT inputs that have a UTXO populated. `Wallet::filter_utxos` (lines 1905–1920) treats confirmed outputs as spendable even when only floating `TxOut` data is present.

## The issue

`Wallet::get_psbt_input` only sets `psbt_input.witness_utxo` and `psbt_input.non_witness_utxo` inside `if let Some(prev_tx) = self.tx_graph.graph().get_tx(prev_output.txid)` (lines 2059–2071). When `prev_tx` is absent from `TxGraph`, `get_psbt_input` ignores `utxo.txout` and silently returns `Ok(psbt_input)` with both `witness_utxo: None` and `non_witness_utxo: None`. As a result, `update_psbt_with_descriptor` skips the input via `psbt.get_utxo_for(i)` (line 2079), and Taproot (`tr()`), P2MR (`mr()`), or `only_witness_utxo` SegWitv0 PSBTs fail at signing even though `utxo.txout` already contains everything needed for `witness_utxo`; Legacy wallets likewise receive an invalid UTXO-less PSBT instead of an explicit error.

## Does it matter

Low severity. Wallets spending confirmed floating `TxOut`s without full `prev_tx` data (or direct callers of `get_psbt_input`) receive an unsignable PSBT instead of either a populated `witness_utxo` (for Taproot/P2MR/witness inputs) or an explicit `Err` (for Legacy inputs requiring `non_witness_utxo`).

## What would fix it

Populate `psbt_input.witness_utxo = Some(utxo.txout)` directly for witness/Taproot/P2MR descriptors regardless of whether `prev_tx` is in `TxGraph`, and return `Err(CreateTxError::MissingNonWitnessUtxo)` when a non-witness (or non-`only_witness_utxo`) input lacks `prev_tx`.

## Words I introduce

None.

## Detailed Technical Analysis

In `shrincsnet/bdk-dev` (`88a2202a87c4cce92db474c5c0c4997ada2d4cab`), `src/wallet/mod.rs`:
- Lines 2059–2071 gate both `witness_utxo` and `non_witness_utxo` on `self.tx_graph.graph().get_tx(prev_output.txid)`.
- Line 2072 returns `Ok(psbt_input)` even when neither field was populated.
- Line 2079 (`update_psbt_with_descriptor`) skips inputs where `psbt.get_utxo_for(i)` is `None`.

## Method

A research subagent (`antigravity` using `gemini-4-neon-medium`) audited `src/wallet/mod.rs` in `shrincsnet/bdk-dev` and cross-checked all existing findings; the primary agent verified every cited line range and checked prior work.
