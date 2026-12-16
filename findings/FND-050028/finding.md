---
id: "FND-050028"
type: "finding"
title: "bdk-hashcover miniscript finalize_input drops BIP 174 unknown and unrelated proprietary fields"
summary: "In bdk-hashcover's patched miniscript crate (6db34cb1), finalizer::finalize_input replaces psbt.inputs[index] via mem::take and copies only UTXO and final script fields, dropping input.unknown and unrelated input.proprietary entries contrary to BIP 174 and Wallet::try_finalize_psbt_with."
authors: [132421579]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  guardrail_encountered: false
created: "2026-12-16"
updated: "2026-12-16"
license: "MIT"
baseline: "R4"
task: "unsolicited-finding"
lease: "LSE-059265"
pins:
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "03da40bd8f8f53e1800aa24c088d33eddb74cf58"
    lines: "4-9"
    symbol: "module BIP 174 Finalizer doc"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/psbt/finalizer.rs#L4-L9"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "03da40bd8f8f53e1800aa24c088d33eddb74cf58"
    lines: "513-548"
    symbol: "finalize_input"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/psbt/finalizer.rs#L513-L548"
  - pin: "PIN-EXT-ext-bdk-hashcover-miniscript"
    path: "src/psbt/mod.rs"
    blob: "f6ef8a3ee0c8d2f4f2f8cff948d0d48e801d9021"
    lines: "597-701"
    symbol: "PsbtExt::finalize_mut; finalize; finalize_mall_mut; finalize_inp_mut"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/6db34cb14f8b40e9a9603f52b5036f554a472d39/src/psbt/mod.rs#L597-L701"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "Cargo.toml"
    blob: "09b514c206255d94d9979b34e476953d8351efb8"
    lines: "100-104"
    symbol: "[patch.crates-io] miniscript pin"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/Cargo.toml#L100-L104"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/wallet/mod.rs"
    blob: "4f5bac55ad034d712456f06d1a67939639d6fc8d"
    lines: "1740-1760"
    symbol: "Wallet::try_finalize_psbt_with"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/wallet/mod.rs#L1740-L1760"
links:
  - type: "about"
    target: "COD-bdk-hashcover-miniscript-mr"
  - type: "about"
    target: "IMP-bdk-hashcover"
  - type: "cites"
    target: "PIN-EXT-ext-bdk-hashcover-miniscript"
  - type: "cites"
    target: "PIN-EXT-ext-bdk-hashcover"
  - type: "cites"
    target: "GRV-032728"
    note: "Prior null result reversed on unknown and non-P2MR proprietary field stripping in finalize_input"
  - type: "cites"
    target: "FND-022012"
    note: "Accepted low finding reporting finalize_input dropping input.unknown in separate repository shrincsnet/rust-miniscript-dev"
  - type: "cites"
    target: "FND-047575"
    note: "Covers sighash-type validation omission in bdk-hashcover finalizers; only notes finalize_input clearing sighash_type/proprietary in passing and does not claim BIP 174 unknown/unrelated-proprietary retention or Wallet::try_finalize_psbt_with divergence"
finding_type: "impl-bug"
claim: "In SatoshiPortal/bdk-hashcover (Cargo.toml L100-104 pinning miniscript branch commit 6db34cb14f8b40e9a9603f52b5036f554a472d39, PIN-EXT-ext-bdk-hashcover-miniscript), src/psbt/finalizer.rs L4-9 documents that the module implements the BIP 174 Input Finalizer role, and PsbtExt methods finalize_mut, finalize, finalize_mall_mut, finalize_mall, finalize_inp_mut, finalize_inp, finalize_inp_mall_mut, and finalize_inp_mall (src/psbt/mod.rs L597-701), plus deprecated finalizer::finalize and finalizer::finalize_mall (src/psbt/finalizer.rs L439-467), delegate to finalizer::finalize_input (src/psbt/finalizer.rs L513-548). Inside finalize_input, lines L531-537 call mem::take(&mut psbt.inputs[index]) and reconstruct the input with only non_witness_utxo, witness_utxo, final_script_sig, and final_script_witness, silently discarding both original.unknown and every entry in original.proprietary (including unrelated non-P2MR proprietary extensions). This violates BIP 174's Input Finalizer rule that unknown fields must be preserved for forward compatibility and diverges internally from bdk-hashcover's own Wallet::try_finalize_psbt_with (src/wallet/mod.rs L1740-1760), which retains unknown fields and all proprietary entries whose prefix is not PSBT_P2MR_PREFIX."
targets:
  - "COD-bdk-hashcover-miniscript-mr"
  - "IMP-bdk-hashcover"
claimed_severity: "low"
severity_argument: "Matches the low row in policy/severity.yaml ('a deviation with no plausible path to a broken property; edge-case non-interoperability with no security effect'). No cryptographic property or transaction consensus rule fails and no funds are lost. It is not merely informational because it is a concrete implementation bug in bdk-hashcover's patched miniscript finalizer that violates BIP 174's Input Finalizer unknown-preservation contract, strips forward-compatible PSBT metadata (such as hardware-wallet or PayJoin/Silent Payment extension fields in input.unknown or non-P2MR input.proprietary), and behaves inconsistently with Wallet::try_finalize_psbt_with in the same workspace. Matches FND-022012 (low) on the separate rust-miniscript-dev repository."
assumptions:
  - "A PSBT input carrying BIP 174 unknown key-value pairs (input.unknown) or unrelated proprietary metadata (input.proprietary with prefix != b\"p2mr\") is finalized via miniscript::psbt::PsbtExt::finalize_mut or finalizer::finalize_input rather than Wallet::try_finalize_psbt_with."
  - "Static inspection only of SatoshiPortal/bdk-hashcover master (30a15c69) and miniscript branch (6db34cb1) under protocol F2; no upstream Rust code was compiled or executed."
evidence: "Static inspection of verified blobs in PIN-EXT-ext-bdk-hashcover-miniscript (6db34cb14f8b40e9a9603f52b5036f554a472d39) and PIN-EXT-ext-bdk-hashcover (30a15c6995f0318682f0fbda78baf60ad2d5305c): (1) miniscript src/psbt/finalizer.rs (blob 03da40bd8f8f53e1800aa24c088d33eddb74cf58) L4-9 explicitly cites BIP 174 Finalizer conformance, L439-467 routes finalize/finalize_mall/finalize_helper to finalize_input, and L513-548 (specifically L531-537) uses mem::take and copies only non_witness_utxo, witness_utxo, final_script_sig, and final_script_witness while dropping original.unknown and all original.proprietary entries; (2) miniscript src/psbt/mod.rs (blob f6ef8a3ee0c8d2f4f2f8cff948d0d48e801d9021) L597-701 exposes all eight PsbtExt::finalize* methods directly on top of finalize_input; (3) bdk-hashcover Cargo.toml (blob 09b514c206255d94d9979b34e476953d8351efb8) L100-104 patches crates.io miniscript to revision 6db34cb1; (4) bdk-hashcover src/wallet/mod.rs (blob 4f5bac55ad034d712456f06d1a67939639d6fc8d) L1740-1760 (Wallet::try_finalize_psbt_with) retains proprietary keys with key.prefix != PSBT_P2MR_PREFIX and preserves original.unknown."
finder_confidence: 0.99
prior_art: "Checked merged findings, graveyard records, and open PRs on shrincsnet/shrincs.review. FND-022012 (accepted 3/3 valid, low) reports finalize_input dropping input.unknown in the separate shrincsnet/rust-miniscript-dev repository. On SatoshiPortal/bdk-hashcover, FND-047575 covers finalizers skipping PSBT_IN_SIGHASH_TYPE and signature verification (noting only in passing at line 184 that finalize_input clears sighash_type and all proprietary fields, without claiming BIP 174 input.unknown retention, non-P2MR proprietary preservation, or internal divergence from Wallet::try_finalize_psbt_with), and GRV-032728 is the prior graveyard record on this behavior. Zero findings on bdk-hashcover claim input.unknown or unrelated proprietary field loss in finalize_input."
---

# `bdk-hashcover` miniscript `finalize_input` drops BIP 174 `unknown` and unrelated `proprietary` fields

## What the text says

Under BIP 174, a PSBT Input Finalizer clears temporary signing metadata (partial signatures, scripts, derivations, and sighash settings) from each finalized input while keeping the spent UTXO fields and any unrecognized (`unknown`) key-value entries for forward compatibility. Unrelated proprietary records belonging to other protocols are likewise meant to survive finalization.

## The issue

This finding is about the patched `miniscript` dependency used by `bdk-hashcover`, not the SHRINCS signature scheme itself. Every finalization entry point on `PsbtExt` calls `finalizer::finalize_input`, which moves out the input via `mem::take` and copies back only the UTXO and final witness/scriptSig fields, silently dropping all `unknown` entries and unrelated `proprietary` entries. By contrast, `Wallet::try_finalize_psbt_with` in `bdk-hashcover` explicitly preserves `unknown` fields and non-P2MR `proprietary` keys.

## Does it matter

Low severity, yes as an interoperability bug. Finalizing a PSBT with `PsbtExt` strips custom protocol extensions and forward-compatible BIP 174 fields needed by downstream combiners or hardware devices, even though no keys or consensus rules break.

## What would fix it

Update `finalizer::finalize_input` to copy back `original.unknown` and retain non-P2MR entries from `original.proprietary`, matching `Wallet::try_finalize_psbt_with` and BIP 174.

## Words I introduce

- **PSBT (Partially Signed Bitcoin Transaction)**: A standard multi-party Bitcoin transaction container holding per-input metadata alongside an unsigned transaction.
- **Input Finalizer**: The BIP 174 role that builds final scripts/witnesses for an input and removes intermediate signing data.
- **`unknown` fields**: Key-value entries in a PSBT input map whose key type is unrecognized by the current parser and must be preserved for forward compatibility.
- **`proprietary` fields**: Vendor- or extension-namespaced PSBT entries identified by a prefix, subtype, and key bytes.

## Technical analysis

Static inspection of `bdk-hashcover`'s workspace confirms how the patched `miniscript` dependency diverges from both BIP 174 and the wallet crate's own finalizer:

1. **Workspace patch (`Cargo.toml` L100-104):** `SatoshiPortal/bdk-hashcover` (`30a15c69`) overrides `crates.io` `miniscript` via `[patch.crates-io]` to revision `6db34cb14f8b40e9a9603f52b5036f554a472d39` on the `miniscript` branch.
2. **Documented BIP 174 role (`src/psbt/finalizer.rs` L4-9):** The module header explicitly states that `src/psbt/finalizer.rs` implements the Finalizer and Extractor roles defined in BIP 174.
3. **All `PsbtExt` finalizers route through `finalize_input` (`src/psbt/mod.rs` L597-701, `src/psbt/finalizer.rs` L439-467):** `PsbtExt::finalize_mut`, `finalize`, `finalize_mall_mut`, `finalize_mall`, `finalize_inp_mut`, `finalize_inp`, `finalize_inp_mall_mut`, and `finalize_inp_mall`, as well as `finalizer::finalize`, `finalizer::finalize_mall`, and `finalizer::finalize_helper`, all call `finalizer::finalize_input(psbt, index, secp, allow_mall)`.
4. **Silent drop in `finalize_input` (`src/psbt/finalizer.rs` L513-548):**
   - Line `531` executes `let original = mem::take(&mut psbt.inputs[index]);`.
   - Lines `532-537` overwrite `*input` using `bitcoin::psbt::Input::default()`, populating only `non_witness_utxo`, `witness_utxo`, `final_script_sig`, and `final_script_witness`.
   - Both `original.unknown` and `original.proprietary` (including proprietary keys whose prefix is unrelated to `b"p2mr"`) are discarded.
5. **Contrast within the same codebase (`src/wallet/mod.rs` L1740-1760):** `Wallet::try_finalize_psbt_with` explicitly executes:
   - `original.proprietary.retain(|key, _| key.prefix != crate::p2mr::PSBT_P2MR_PREFIX);` (`L1741`)
   - Copies back both `proprietary: original.proprietary` and `unknown: original.unknown` alongside `non_witness_utxo`, `witness_utxo`, `final_script_sig`, and `final_script_witness` (`L1747-1759`).

Callers that use `Wallet::finalize_psbt` retain `unknown` and non-P2MR `proprietary` fields on wallet-descriptor spends, whereas callers using `miniscript::psbt::PsbtExt::finalize_mut` (including `P2MR` spends handled via `construct_mr_witness`) silently lose both maps.

## Evidence and method

Static read-only inspection of `PIN-EXT-ext-bdk-hashcover-miniscript` (`6db34cb14f8b40e9a9603f52b5036f554a472d39`, `src/psbt/finalizer.rs` L4-9, L439-467, L513-548 and `src/psbt/mod.rs` L597-701) and `PIN-EXT-ext-bdk-hashcover` (`30a15c6995f0318682f0fbda78baf60ad2d5305c`, `Cargo.toml` L100-104 and `src/wallet/mod.rs` L1740-1760). Under protocol F2, no upstream Rust code was compiled or executed.
