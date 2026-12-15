---
id: "FND-039926"
type: "finding"
title: "bdk-dev build_fee_bump prices foreign P2MR inputs by prior witness weight without signature headroom"
summary: "In shrincsnet/bdk-dev, Wallet::build_fee_bump weights foreign inputs from their old serialized witness, and shrincs_signature_size / p2mr_ecc_spend update Utxo::Local only. A stateful-to-stateless external P2MR re-sign adds +5,229 WU per input while fee targeting ignores it."
authors: [132421579]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.7"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-R4-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "1547-1600"
    symbol: "Wallet::build_fee_bump"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L1547-L1600"
  - pin: "PIN-R4-net-wallet"
    path: "src/wallet/tx_builder.rs"
    blob: "6a1ab40796e481416528f9042deca892b236aa26"
    lines: "735-779"
    symbol: "TxBuilder::shrincs_signature_size; TxBuilder::p2mr_ecc_spend"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs#L735-L779"
links:
  - type: "about"
    target: "IMP-net-wallet"
  - type: "about"
    target: "COD-net-wallet-psbt"
  - type: "cites"
    target: "FND-029897"
    note: "Covers Bitcoin Core C++ psbtbumpfee budgeting zero P2MR headroom; does not cover bdk-dev build_fee_bump foreign inputs"
  - type: "cites"
    target: "FND-014289"
    note: "Covers bdk-dev build_fee_bump local-input FeeRate absolute fee drop when witness size shrinks"
  - type: "cites"
    target: "GRV-024386"
    note: "Prior null result asserting only smaller caller hints or node psbtbumpfee can underpay"
finding_type: "impl-bug"
claim: "Under conditions where Wallet::build_fee_bump in shrincsnet/bdk-dev (PIN-R4-net-wallet at 88a2202a87c4cce92db474c5c0c4997ada2d4cab, src/wallet/mod.rs L1547-1600 and L2003-2020) constructs a replacement PSBT for a collaborative transaction containing an external P2MR input (classified as Utxo::Foreign at L1575-1600), the builder sets that input's satisfaction_weight to the byte weight of the replaced transaction's serialized script_sig and witness (L1586-1589) rather than the worst-case stateless P2MR witness weight, and neither TxBuilder::shrincs_signature_size nor TxBuilder::p2mr_ecc_spend (src/wallet/tx_builder.rs L735-779) updates Utxo::Foreign entries because both filter on `if let Utxo::Local(output)`. When the replaced transaction spent a depth-1 stateful SHRINCS signature (639 WU serialized witness for a 51-byte pure SHRINCS script, 33-byte control block, and 549-byte signature witness item) and the external cosigner re-signs the replacement using a 5,778-byte stateless signature (5,868 WU), the final replacement transaction grows by 5,229 WU (+1,307.25 vB) per foreign P2MR input above the weight budgeted during fee calculation and coin selection, underpaying both target feerate and BIP 125 incremental relay fee."
targets:
  - "IMP-net-wallet"
  - "COD-net-wallet-psbt"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' Also calibrated to match accepted finding FND-029897 (low), which covers the analogous missing P2MR weight headroom in Bitcoin Core psbtbumpfee. Signatures remain cryptographically unforgeable, but collaborative fee bumps containing foreign P2MR inputs can underpay the target feerate or fail RBF relay after local SHRINCS inputs have already consumed one-time stateful leaves."
assumptions:
  - "A fee-bumped unconfirmed transaction contains at least one foreign P2MR input (classified as Utxo::Foreign in Wallet::build_fee_bump because its scriptPubKey is not in the caller's txout_index) whose prior witness used a compact stateful SHRINCS signature or ECC leaf."
  - "The foreign input's owner registers only the previous output via insert_txout or apply_update and later re-signs the replacement PSBT with a larger stateless SHRINCS witness (up to 5,778 bytes with sighash byte)."
  - "Static source inspection of shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab plus clean-room Python 3 witness weight verification; no Rust crate was compiled or executed."
evidence: "Primary-source citations in src/wallet/mod.rs (L1547-1600, L2003-2020) and src/wallet/tx_builder.rs (L735-779) at shrincsnet/bdk-dev 88a2202a87c4cce92db474c5c0c4997ada2d4cab, plus standalone Python 3 verification script findings/FND-039926/evidence/verify_foreign_p2mr_fee_bump.py confirming old witness weight = 639 WU, stateless witness weight = 5,868 WU, and +5,229 WU (+1,307.25 vB) unbudgeted growth per pure SHRINCS foreign input."
finder_confidence: 0.94
prior_art: "Checked upstream/main findings/, graveyard/, and open PRs on shrincsnet/shrincs.review. FND-029897 covers zero signature weight headroom in Bitcoin Core C++ psbtbumpfee (src/wallet/feebumper.h). FND-014289 covers bdk-dev build_fee_bump in FeeRate mode underpaying previous_fee.absolute when local SHRINCS witness size shrinks. FND-004363 covers Wallet::complete_transaction rejecting foreign non-Taproot P2MR UTXOs without non_witness_utxo or only_witness_utxo. GRV-024386 concluded only smaller caller hints or node psbtbumpfee can underpay. None of these covers bdk-dev Wallet::build_fee_bump pricing Utxo::Foreign P2MR inputs from the prior serialized witness while TxBuilder::shrincs_signature_size skips Utxo::Foreign."
task: "unsolicited-finding"
lease: "LSE-048358"
follow_ups: []
---

# `bdk-dev` `build_fee_bump` prices foreign P2MR inputs by prior witness weight without signature headroom

## What the text says

In `shrincsnet/bdk-dev` (`src/wallet/mod.rs`, lines 1547 to 1600), `Wallet::build_fee_bump` computes each input's satisfaction weight when preparing a replacement transaction. For wallet-owned inputs (`Utxo::Local`), it calls `self.satisfaction_weight` (`src/wallet/mod.rs`, lines 1790 to 1808), which defaults SHRINCS spends to maximum stateless signature size unless overridden. In `src/wallet/tx_builder.rs` (lines 735 to 751), `TxBuilder::shrincs_signature_size` documents that caller hints apply to the original inputs of a fee-bumped transaction.

## The issue

When `Wallet::build_fee_bump` encounters an external P2MR input not in the wallet's descriptor index, it creates a `Utxo::Foreign` entry (`src/wallet/mod.rs`, lines 1575 to 1600) and sets its `satisfaction_weight` solely to the byte weight of the replaced transaction's serialized `script_sig` and `witness` (lines 1586 to 1589). Because `TxBuilder::shrincs_signature_size` (lines 741 to 749) and `TxBuilder::p2mr_ecc_spend` (lines 769 to 777) iterate only `Utxo::Local` entries, callers have no builder API to adjust foreign input weight headroom.

## Does it matter

Yes. In a collaborative bump where an external P2MR participant originally spent a small stateful signature (549 bytes) and later re-signs statelessly (5,778 bytes), the witness grows by 5,229 weight units (1,307.25 vbytes) per foreign input without being reflected in fee estimation or coin selection, risking RBF rejection after local stateful counters are consumed.

## What would fix it

Reserve worst-case stateless P2MR witness weight for foreign witness-v2 inputs in `Wallet::build_fee_bump` when creating `Utxo::Foreign`, or add a `TxBuilder` method allowing callers to override foreign input satisfaction weights.

## Words I introduce

None.

## Technical verification

At `PIN-R4-net-wallet` (`shrincsnet/bdk-dev` commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`):

1. `Wallet::build_fee_bump` (`src/wallet/mod.rs` L1575-1600) classifies any input missing from `txout_index` as `Utxo::Foreign`, setting:
   - `satisfaction_weight = Weight::from_wu_usize(serialize(&txin.script_sig).len() * 4 + serialize(&txin.witness).len())` (L1586-1589).
2. `Wallet::finish` (`src/wallet/mod.rs` L2003-2020) copies the `psbt::Input` (`witness_utxo`, `non_witness_utxo`) unchanged (requiring `only_witness_utxo()` or full parent tx registration per `FND-004363`).
3. `TxBuilder::shrincs_signature_size` (`src/wallet/tx_builder.rs` L735-751) and `TxBuilder::p2mr_ecc_spend` (L767-779) both filter with `if let Utxo::Local(output) = &weighted.utxo`, leaving `Utxo::Foreign` untouched.
4. For a pure SHRINCS `0xc2` input (`51`-byte leaf script, `33`-byte two-leaf control block, empty `script_sig`):
   - Prior depth-1 stateful witness (`549` B with `0x01` sighash byte): `1 + (3 + 549) + (1 + 51) + (1 + 33) = 639 WU`.
   - Stateless replacement witness (`5,778` B with `0x01` sighash byte): `1 + (3 + 5778) + 52 + 34 = 5,868 WU`.
   - Unbudgeted weight delta: `+5,229 WU` (`+1,307.25 vB`) per foreign P2MR input. In a two-input (1 P2WPKH local + 1 P2MR foreign) collaborative RBF example targeting `10 sat/vB`, total fee (`3,660 sat` over budgeted `366 vB`) drops to `2.19 sat/vB` across the actual `1,673 vB` finalized transaction.

## Evidence

Run the zero-dependency clean-room Python 3 verification script:

```sh
python3 findings/FND-039926/evidence/verify_foreign_p2mr_fee_bump.py
```

## Attribution

- `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `src/wallet/mod.rs` lines `1547-1600`, `2003-2020` and `src/wallet/tx_builder.rs` lines `735-779`, `https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab`, license `MIT OR Apache-2.0` (`Cargo.toml`). Not copied into this repository.
