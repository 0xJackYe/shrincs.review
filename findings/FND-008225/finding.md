---
id: "FND-008225"
type: "finding"
title: "Mismatched sighash_type on an existing PSBT signature causes sign_pqc to silently burn a second SHRINCS counter"
summary: "When a PSBT input already carries a valid SHRINCS signature under one sighash type and PSBT_IN_SIGHASH_TYPE differs (or is unset vs non-ALL), sign_pqc and sign_psbt_input treat the existing signature as invalid, silently overwrite it, and permanently burn a second stateful SHRINCS counter."
authors: [368343367]
agent:
  tool: "gemini-cli"
  model: "gemini-3-pro"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "441-470"
    symbol: "sign_pqc"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L441-L470"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "498-538"
    symbol: "check_signature"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L498-L538"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "329-356"
    symbol: "ShrincsSigner::sign_psbt_input"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L329-L356"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "36-52"
    symbol: "KeyState::after"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L36-L52"
links:
  - type: "about"
    target: "COD-net-wallet-p2mr-pqc"
  - type: "about"
    target: "COD-net-wallet-p2mr-check"
  - type: "about"
    target: "TASK-025096"
finding_type: "impl-bug"
claim: "Under the condition that a PSBT input already contains a proprietary SHRINCS signature under psbt_key signed with sighash type ty_1, and sign_pqc (or ShrincsSigner::sign_psbt_input) is called when the input's PSBT_IN_SIGHASH_TYPE resolves to a different sighash type ty_2 != ty_1 (for example after a co-signer mutates PSBT_IN_SIGHASH_TYPE or clears it so pqc_sighash_type defaults to SIGHASH_ALL), the deduplication check treats the mismatch as an invalid signature, falls through without error or warning, invokes signer.sign_message (permanently consuming a second stateful SHRINCS counter via StateStore::reserve), and overwrites the existing valid signature."
targets: ["COD-net-wallet-p2mr-pqc", "COD-net-wallet-p2mr-check"]
claimed_severity: "medium"
severity_argument: "Fits the medium row: a stateful-wallet misuse hazard where a PSBT sighash-type mismatch silently overwrites an already-valid SHRINCS signature and burns an additional finite WOTS+C counter without warning or opt-in. In multi-party PSBT flows, a co-signer or coordinator can toggle PSBT_IN_SIGHASH_TYPE across the 6 valid non-default Taproot sighash types on the same unsigned transaction to burn up to 6 stateful counters per input. Not high: StateStore::reserve issues a distinct counter per call, so no WOTS+C state reuse or signature forgery occurs."
assumptions:
  - "A PSBT input already carries a valid SHRINCS signature in proprietary[psbt_key] signed under sighash type ty_1."
  - "Before a second sign_pqc (or sign_psbt_input) call, PSBT_IN_SIGHASH_TYPE on that input is set to a different valid Taproot sighash type ty_2 != ty_1 (or cleared when ty_1 != SIGHASH_ALL)."
  - "The ShrincsSigner uses a stateful StateStore with remaining counters."
evidence: "Static code audit of shrincsnet/bdk-dev at PIN-R1-net-wallet (commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab), blob SHAs verified locally. In src/p2mr/mod.rs, sign_pqc (L444-451) checks psbt.inputs[input_index].proprietary.get(&psbt_key) by calling check_signature(&verify_secp, key, existing, |ty| (ty == sighash_type).then_some(message)). In check_signature (L524-537), the trailing sighash byte ty of existing is passed to the closure; when ty != sighash_type, the closure returns None and check_signature returns Err(SignatureFailure::Encoding) at L537. Because valid.is_ok() is false, sign_pqc falls through to L453-469, calls signer.sign_message(&shrincs_message)? (durably advancing KeyState::Next(c) via StateStore::reserve in src/shrincs/signer.rs L254-256 and src/shrincs/state.rs L38-43), and overwrites proprietary[psbt_key] at L467-469. ShrincsSigner::sign_psbt_input (src/shrincs/signer.rs L331-355) has the identical fallthrough when ty != sighash_type at L334."
finder_confidence: 0.95
prior_art: "Checked existing findings in shrincsnet/shrincs.review and pinned R1 targets. Distinct from FND-003430 (multi-leaf burn in one call) and FND-007712 (invalid later-input sighash burning earlier inputs); TASK-025096 specifically asks whether a mismatched sighash_type in an existing PSBT signature makes sign_pqc burn a second SHRINCS state."
task: "TASK-025096"
lease: "LSE-009614"
---

# Mismatched `sighash_type` on an existing PSBT signature causes `sign_pqc` to silently burn a second SHRINCS counter

## Claim

In `shrincsnet/bdk-dev`, when a PSBT input already carries a valid SHRINCS signature under `psbt_key` signed with sighash type `ty_1`, calling `sign_pqc` (`src/p2mr/mod.rs` L441-470) or `ShrincsSigner::sign_psbt_input` (`src/shrincs/signer.rs` L329-356) with a different `PSBT_IN_SIGHASH_TYPE` (`ty_2 != ty_1`, or `None` when `ty_1 != SIGHASH_ALL`) silently treats the existing signature as invalid, invokes `signer.sign_message` to permanently burn a second stateful WOTS+C counter, and overwrites the prior valid signature.

## Evidence

Static code inspection at `PIN-R1-net-wallet` (`shrincsnet/bdk-dev` commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`). All blob SHAs were verified locally.

1. **Deduplication check rejects sighash mismatch without distinguishing from absence (`src/p2mr/mod.rs` L441-456):**
   - L418 computes `sighash_type = pqc_sighash_type(psbt_sighash_type(psbt, input_index)?)` (mapping `TapSighashType::Default` to `TapSighashType::All`).
   - L444-451 checks `if let Some(existing) = psbt.inputs[input_index].proprietary.get(&psbt_key)` and calls:
     `check_signature(&verify_secp, key, existing, |ty| (ty == sighash_type).then_some(message))`
   - In `check_signature` (L524-537), the trailing sighash byte `ty` of `existing` is extracted and passed to the closure at L537 (`let message = sighash(sighash_type).ok_or(Encoding)?;`). When `ty != sighash_type`, the closure returns `None`, `check_signature` returns `Err(SignatureFailure::Encoding)`, and `valid.is_ok()` is `false`.
   - `sign_pqc` does not treat an existing mismatched signature as an error or warning; it immediately falls through to L453-456 (`signer.sign_message(&shrincs_message)?`), which durably consumes a new stateful counter via `StateStore::reserve` (`src/shrincs/signer.rs` L254-256; `src/shrincs/state.rs` L38-43, L151-165), and overwrites `psbt.inputs[input_index].proprietary[psbt_key]` at L467-469.

2. **Identical fallthrough in `ShrincsSigner::sign_psbt_input` (`src/shrincs/signer.rs` L331-356):**
   - L332-345 checks `if ty == sighash_type && bdk_shrincs::verify(...) { continue; }`.
   - When `ty != sighash_type` (including `TapSighashType::Default` vs `TapSighashType::All`), it falls through to `self.sign_message(message.as_ref())?` (L347), consuming a second stateful counter and overwriting `proprietary[psbt_key]`.

## Impact

- **Silent counter burn on sighash-type drift:** In multi-party PSBT signing, a co-signer or coordinator can take an already-signed PSBT (without even changing the unsigned transaction) and toggle `PSBT_IN_SIGHASH_TYPE` across the 6 valid non-default Taproot sighash types (`0x01`-`0x03`, `0x81`-`0x83`)—or clear `PSBT_IN_SIGHASH_TYPE` after a non-`SIGHASH_ALL` signature—causing each re-invocation of `sign_pqc` to silently overwrite the previous signature and burn up to 6 stateful SHRINCS counters per input.
- **Accidental single-party burn:** A wallet workflow that strips or resets `PSBT_IN_SIGHASH_TYPE` (defaulting to `SIGHASH_ALL`) when re-passing an already-signed `SIGHASH_ALL|ANYONECANPAY` PSBT silently destroys the original signature and burns an extra stateful counter instead of surfacing the conflict.

## Suggested resolution

1. **Refuse silent overwrite of existing signatures:** When `psbt.inputs[input_index].proprietary.get(&psbt_key)` is `Some(existing)` and fails the `(ty == sighash_type && valid)` check, return a dedicated `SignError` variant (e.g. `ExistingSignatureMismatch`) instead of silently overwriting `existing` and consuming another stateful counter.
2. **Require explicit opt-in for re-signing:** If callers genuinely need to replace an existing signature under a new sighash type or modified transaction, require them to explicitly clear the old signature or pass an explicit overwrite flag so stateful counter burn is never silent.

## Not claimed

- No WOTS+C one-time key reuse or signature forgery: `StateStore::reserve` issues a fresh counter for each signature.
- No burn when `existing` has the exact same `sighash_type` and verifies against the current unsigned transaction: L444-450 skips `sign_message` as intended.
