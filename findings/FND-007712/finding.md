---
id: "FND-007712"
type: "finding"
title: "Invalid PSBT_IN_SIGHASH_TYPE on a later input burns earlier inputs' stateful SHRINCS counters"
summary: "sign_pqc and ShrincsSigner::sign_psbt validate psbt_sighash_type and compute sighashes inside the per-input signing loop instead of pre-validating all inputs. An invalid PSBT_IN_SIGHASH_TYPE or unsignable SIGHASH_SINGLE on Input k permanently burns Input 0..k-1 stateful counters before failing."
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
    lines: "400-474"
    symbol: "sign_pqc"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L400-L474"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/sighash.rs"
    blob: "7ae0056f1f21b005f37f6477382342f3b8c001c3"
    lines: "108-122"
    symbol: "psbt_sighash_type"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/sighash.rs#L108-L122"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "242-356"
    symbol: "ShrincsSigner::sign_psbt"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L242-L356"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "36-52"
    symbol: "KeyState::after"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L36-L52"
links:
  - type: "about"
    target: "COD-net-wallet-psbt"
  - type: "about"
    target: "COD-net-wallet-p2mr-pqc"
  - type: "about"
    target: "COD-net-wallet-sighash"
  - type: "about"
    target: "TASK-025748"
finding_type: "impl-bug"
claim: "Under the condition that a multi-input PSBT has a signable PQC leaf on Input 0 (or Inputs 0..k-1) and a malformed PSBT_IN_SIGHASH_TYPE (or an unsignable SIGHASH_SINGLE without a matching output) on a later unfinalized P2MR/0xc2 input k, calling sign_pqc or ShrincsSigner::sign_psbt in shrincsnet/bdk-dev durably consumes stateful SHRINCS counters via StateStore::reserve for Inputs 0..k-1 before failing at Input k with SignError::Sighash(SighashError::InvalidSighashType) or SighashError::Unsignable. Because neither function pre-validates sighash types or sighash computability across all inputs before mutating persistent state, malformed or adversarially crafted PSBTs permanently burn stateful WOTS+C counters on a failed signing call."
targets: ["COD-net-wallet-psbt", "COD-net-wallet-p2mr-pqc", "COD-net-wallet-sighash"]
claimed_severity: "medium"
severity_argument: "Fits the medium row: a wallet state-management and PSBT-validation defect where a failing sign_pqc or sign_psbt call permanently burns stateful SHRINCS counters on earlier inputs due to missing upfront validation. An untrusted PSBT creator or co-signer can repeatedly submit malformed multi-input PSBTs (valid Input 0..k-1, invalid PSBT_IN_SIGHASH_TYPE on Input k) to drain a signer's finite stateful FXMSS budget and force fallback to 5,777-byte stateless signatures, while callers that discard a PSBT on Err also lose Input 0's signature. Not high: StateStore::reserve still issues unique counters, so no WOTS+C state reuse or forgery occurs."
assumptions:
  - "The PSBT has at least two unfinalized inputs with committed P2MR PQC leaves (or P2TR 0xc2 leaves for ShrincsSigner::sign_psbt), where Input 0 matches the signer's SHRINCS key and Input 1 carries a non-Taproot PSBT_IN_SIGHASH_TYPE (or SIGHASH_SINGLE with fewer than 2 outputs)."
  - "The ShrincsSigner uses a stateful StateStore with remaining stateful counters."
evidence: "Static code audit of shrincsnet/bdk-dev at PIN-R1-net-wallet (commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab), with all blob SHAs verified locally. In src/p2mr/mod.rs, sign_pqc (L400-474) loops over input_index (L413) and validates psbt_sighash_type(psbt, input_index)? (L418) and p2mr_sighash(...) (L432-440) only for the current input_index immediately before calling signer.sign_message(&shrincs_message)? (L456). On Input 0, signer.sign_message (src/shrincs/signer.rs L242-269) calls store.reserve(&self.public_key, structure) (L254-256), durably advancing KeyState::Next(c) in src/shrincs/state.rs (L38-43, L151-165). When the loop advances to Input 1, psbt_sighash_type(psbt, 1)? (src/shrincs/sighash.rs L108-122) fails with SighashError::InvalidSighashType on any non-Taproot sighash value (or mux_sighash at L70 fails with SighashError::Unsignable on SIGHASH_SINGLE without a matching output), aborting sign_pqc with Err after Input 0's counter is already permanently consumed. The identical per-input validation order exists in ShrincsSigner::sign_psbt (src/shrincs/signer.rs L275-285) calling sign_psbt_input (L288-356)."
finder_confidence: 0.95
prior_art: "Checked existing findings in shrincsnet/shrincs.review and pinned R1 targets. Distinct from FND-003430 (which covers multi-leaf burning within one valid input); TASK-025748 specifically asks whether an invalid PSBT_IN_SIGHASH_TYPE on Input 1 burns Input 0's stateful SHRINCS counter, and no merged finding documents this upfront-validation gap."
task: "TASK-025748"
lease: "LSE-009098"
---

# Invalid `PSBT_IN_SIGHASH_TYPE` on a later input burns earlier inputs' stateful SHRINCS counters

## Claim

In `shrincsnet/bdk-dev`, neither `sign_pqc` (`src/p2mr/mod.rs` L400-474) nor `ShrincsSigner::sign_psbt` (`src/shrincs/signer.rs` L275-285) validates per-input sighash types or sighash computability across all inputs before mutating persistent SHRINCS state. On a multi-input PSBT where Input 0 (or Inputs `0..k-1`) has a valid PQC leaf matching the signer's key and a later unfinalized input `k` has an invalid `PSBT_IN_SIGHASH_TYPE` (or an unsignable `SIGHASH_SINGLE` without a matching output), `sign_pqc` durably consumes stateful SHRINCS counters for Inputs `0..k-1` via `StateStore::reserve` before aborting with `Err(SignError::Sighash(...))` at Input `k`.

## Evidence

Static code inspection at `PIN-R1-net-wallet` (`shrincsnet/bdk-dev` commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`). All blob SHAs were verified locally.

1. **Per-input sighash validation happens inside the signing loop (`src/p2mr/mod.rs` L413-472):**
   - L413: `for input_index in 0..psbt.inputs.len().min(psbt.unsigned_tx.input.len())` iterates sequentially from Input 0.
   - L414-416: skips inputs where `is_finalized(psbt, input_index) || !has_leaves(psbt, input_index)`.
   - L417: `let prevouts = psbt_prevouts(psbt)?;` validates prevouts across all inputs, so missing prevouts fail before Input 0 is signed.
   - L418: `let sighash_type = pqc_sighash_type(psbt_sighash_type(psbt, input_index)?);` validates **only** the current `input_index`. Input 1's `sighash_type` is not inspected while signing Input 0.
   - L432-440: `p2mr_sighash(...)` computes the sighash for `input_index` only (failing with `SighashError::Unsignable` if `SIGHASH_SINGLE` has no matching output, `src/shrincs/sighash.rs` L70).
   - L456: `signer.sign_message(&shrincs_message)?` runs for Input 0, invoking `store.reserve(&self.public_key, structure)` (`src/shrincs/signer.rs` L254-256), which durably advances `KeyState::Next(c)` via `KeyState::after` (`src/shrincs/state.rs` L38-43, L151-165).
   - On the next iteration (`input_index = 1`), if Input 1 is unfinalized and `has_leaves(psbt, 1)` is true, L418 calls `psbt_sighash_type(psbt, 1)?` (`src/shrincs/sighash.rs` L108-122). Any non-Taproot `PSBT_IN_SIGHASH_TYPE` returns `Err(SighashError::InvalidSighashType)` via `ty.taproot_hash_ty().map_err(|_| SighashError::InvalidSighashType)` (L118-120), immediately aborting `sign_pqc` after Input 0's stateful counter has already been permanently consumed.

2. **Identical lack of upfront validation in `ShrincsSigner::sign_psbt` (`src/shrincs/signer.rs` L275-356):**
   - `sign_psbt` (L275-285) calls `self.sign_psbt_input(psbt, input_index, secp)?` in a sequential loop `0..psbt.inputs.len()`.
   - `sign_psbt_input` validates `psbt_sighash_type(psbt, input_index)?` at L313 and `mux_sighash(...)` at L321-328 only for the current `input_index`, then calls `self.sign_message` at L347. An invalid `PSBT_IN_SIGHASH_TYPE` on Input 1 with a `0xc2` tapscript leaf likewise fails after burning Input 0's stateful counter.

3. **Docstring acknowledges partial mutation, not pre-validation (`src/p2mr/mod.rs` L395-396; `src/shrincs/signer.rs` L273-274):**
   The docstrings note that *"if an error occurs, the signatures added so far remain in the PSBT"*, which is appropriate for runtime `StateStore` I/O failures mid-signing, but deterministic structural PSBT errors (`InvalidSighashType`, `Unsignable`) are fully checkable before touching `StateStore::reserve` at all.

## Impact

- **State burn on malformed PSBTs:** Calling `sign_pqc` or `sign_psbt` on a PSBT with an invalid `PSBT_IN_SIGHASH_TYPE` (or unsignable `SIGHASH_SINGLE`) on Input `k` permanently burns stateful WOTS+C counters on Inputs `0..k-1` even though the function returns `Err`.
- **Untrusted PSBT / co-signer budget-drain vector:** A co-signer or malicious PSBT builder can repeatedly send multi-input PSBTs with valid Inputs `0..k-1` and an invalid `PSBT_IN_SIGHASH_TYPE` on Input `k` (varying outputs or locktime each time so the existing-signature check does not apply), silently draining the victim's finite stateful FXMSS tree and forcing permanent fallback to 5,777-byte stateless signatures.
- **Double burn on caller retry:** Callers that treat `Err` as a failed transaction and discard the mutated PSBT (rather than salvaging partial proprietary signatures) lose Input 0's signature as well, burning a second counter once Input `k` is fixed and re-signed.

## Suggested resolution

1. **Two-phase plan-then-sign:** In both `sign_pqc` and `ShrincsSigner::sign_psbt`, run a read-only planning pass across **all** inputs first: validate `psbt_prevouts`, `psbt_sighash_type`, leaf parsing, and `p2mr_sighash` / `mux_sighash` for every input and collect the exact list of `(input_index, leaf_hash, key, sighash_type, message)` entries that need fresh signatures.
2. **Fail before reserving state:** Only after the planning pass succeeds for every input in the PSBT should the signer invoke `signer.sign_message` (and therefore `StateStore::reserve`). That guarantees zero stateful counter consumption on any structurally invalid or unsignable PSBT.

## Not claimed

- No WOTS+C one-time key reuse or signature forgery: `StateStore::reserve` still hands out distinct counters before signing.
- No counter burn when Input 1 is missing a prevout (`SighashError::MissingPrevout`), because `psbt_prevouts(psbt)?` (L417) already validates all inputs' prevouts before Input 0 is signed.
- No counter burn if Input 1 is already finalized or has no P2MR leaves (`is_finalized || !has_leaves`, L414), because `sign_pqc` skips Input 1 before calling `psbt_sighash_type`.
