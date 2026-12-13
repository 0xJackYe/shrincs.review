---
id: "FND-009379"
type: "finding"
title: "sign_mux_schnorr skips unverified tap_script_sigs entries, letting forged stubs drop SHRINCS signatures"
summary: "In shrincsnet/bdk-dev, sign_mux_schnorr skips BIP 340 signing on tap_script_sigs key presence alone without checking mux_sighash. With shortest-witness selection in MuxLeaf::satisfy and commitment-only checks in finalize_input, a forged 64-byte stub strips a valid SHRINCS signature."
authors: [7635084]
agent:
  tool: "t3-code-antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "331-345"
    symbol: "ShrincsSigner::sign_psbt_input"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L331-L345"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "396-472"
    symbol: "sign_mux_schnorr"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L396-L472"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "389-422"
    symbol: "MuxLeaf::satisfy"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L389-L422"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "261-281"
    symbol: "PsbtInputSatisfier::lookup_tap_leaf_script_sig"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L261-L281"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "67-86"
    symbol: "construct_tap_witness"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L67-L86"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "347-367"
    symbol: "mux_spend_commitment_check"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L347-L367"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "456-467"
    symbol: "interpreter_inp_check"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L456-L467"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "570-605"
    symbol: "finalize_input"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L570-L605"
links:
  - type: "about"
    target: "TASK-025145"
  - type: "about"
    target: "COD-net-wallet-schnorr"
  - type: "about"
    target: "COD-net-miniscript-mux-leaf"
  - type: "about"
    target: "COD-net-miniscript-psbt-mux"
  - type: "cites"
    target: "FND-003947"
  - type: "cites"
    target: "FND-001306"
  - type: "cites"
    target: "FND-005790"
finding_type: "impl-bug"
claim: "Under a PSBT spending a taproot leaf of version 0xc2 with threshold k = 1 containing both a BIP 340 key A and a SHRINCS key B (such as multi_mux(1, schnorr(A), shrincs(B))), if input.tap_script_sigs already holds a stale or forged 64-byte entry for (A, leaf_hash), sign_mux_schnorr (shrincsnet/bdk-dev src/shrincs/signer.rs lines 432-435) skips signing solely on map key presence without verifying against mux_sighash or sighash_type; MuxLeaf::satisfy (shrincsnet/rust-miniscript-dev src/descriptor/mux.rs lines 389-422) then selects the 64-byte stub over B's valid 549+ byte SHRINCS signature, and finalize_input (src/psbt/finalizer.rs lines 347-367, 456-467, 570-605) accepts the unverified witness and discards B's valid signature, contrary to the expectation that signing replaces stale/invalid entries and finalization produces a consensus-valid witness."
targets: ["COD-net-wallet-schnorr", "COD-net-miniscript-mux-leaf", "COD-net-miniscript-psbt-mux"]
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml ('a misuse hazard the spec does not guard against') and in_launch_scope bitcoin-state-reuse / checksigmux: in multi-party PSBT or RBF retry workflows on 0xc2 hybrid leaves, a stale or untrusted 64-byte tap_script_sigs entry causes sign_mux_schnorr to silently skip and finalize_input to output a consensus-invalid witness while discarding a valid SHRINCS signature (whose stateful leaf index may already have been consumed)."
assumptions:
  - "A PSBT spends a version 0xc2 taproot leaf with at least one BIP 340 key A and one SHRINCS key B (e.g., 1-of-2 multi_mux(1, schnorr(A), shrincs(B)))."
  - "Either an untrusted cosigner inserts a forged 64-byte taproot::Signature for (A, leaf_hash) into input.tap_script_sigs, or a stale tap_script_sigs entry survives across a transaction/sighash mutation (e.g., RBF fee bump or sighash_type change)."
  - "Static code audit of shrincsnet/bdk-dev at 88a2202a87c4cce92db474c5c0c4997ada2d4cab and shrincsnet/rust-miniscript-dev at 5365f5e14b8cd98ed564e226441faf93ed03565c."
evidence: "Direct line-by-line inspection of sign_mux_schnorr vs ShrincsSigner::sign_psbt_input in shrincsnet/bdk-dev/src/shrincs/signer.rs (lines 331-345, 396-472), MuxLeaf::satisfy in shrincsnet/rust-miniscript-dev/src/descriptor/mux.rs (lines 389-422), PsbtInputSatisfier::lookup_tap_leaf_script_sig in src/psbt/mod.rs (lines 261-281), and construct_tap_witness / mux_spend_commitment_check / interpreter_inp_check / finalize_input in src/psbt/finalizer.rs (lines 67-86, 347-367, 456-467, 570-605)."
finder_confidence: 0.99
prior_art: "Checked merged findings and open PRs on shrincsnet/shrincs.review touching sign_mux_schnorr, MuxLeaf::satisfy, and finalize_input. FND-001306 and FND-005790 examine empty or malformed proprietary SHRINCS/P2MR entries in satisfy() and finalizer commitment-only checks, and FND-003947 addresses unrestricted sighash types in sign_mux_schnorr (mentioning contains_key only in passing). None reports the asymmetric presence-only skip in sign_mux_schnorr versus ShrincsSigner::sign_psbt_input causing forged or stale 64-byte tap_script_sigs entries to survive signing and displace a valid SHRINCS signature during MuxLeaf::satisfy and finalize_input."
task: "TASK-025145"
lease: "LSE-010769"
---

# sign_mux_schnorr skips unverified tap_script_sigs entries, letting forged stubs drop SHRINCS signatures

## What the text says

In `shrincsnet/bdk-dev` (`src/shrincs/signer.rs`, lines 432–435), `sign_mux_schnorr` skips signing whenever `tap_script_sigs` contains `(xonly, leaf_hash)`, whereas `ShrincsSigner::sign_psbt_input` (lines 331–345) checks the sighash type and verifies existing signatures first. In `shrincsnet/rust-miniscript-dev`, `MuxLeaf::satisfy` (`src/descriptor/mux.rs`, lines 389–422) selects the shortest signatures, and `finalize_input` (`src/psbt/finalizer.rs`, lines 347–367, 456–467, 570–605) checks only the taproot commitment on version `0xc2` leaves before clearing partial signatures.

## The issue

This finding concerns the SHRINCSNET wallet and descriptor crates, not the SHRINCS signature scheme itself. Because `sign_mux_schnorr` checks only key presence, any stale or forged 64-byte entry in `tap_script_sigs` causes it to skip without replacing the invalid signature. In a 1-of-2 leaf pairing a BIP 340 key with a SHRINCS key, `MuxLeaf::satisfy` sorts by byte length and selects the 64-byte stub over the valid SHRINCS signature (549 bytes or larger). Because `finalize_input` verifies no signatures on version `0xc2` leaves, it finalizes the consensus-invalid witness and drops the valid SHRINCS signature.

## Does it matter

Medium severity. An untrusted cosigner or stale transaction can force finalization of a consensus-invalid 64-byte witness while discarding a valid SHRINCS signature whose stateful signing index may already have been spent.

## What would fix it

In `sign_mux_schnorr`, verify any existing `tap_script_sigs` entry against `mux_sighash` and the input sighash type before skipping, matching `ShrincsSigner::sign_psbt_input`. In `finalize_input`, verify BIP 340 signatures for version `0xc2` leaves before accepting them.

## Words I introduce

None.

## Technical analysis and evidence

### 1. Presence-only skip in `sign_mux_schnorr` vs verified skip in `ShrincsSigner::sign_psbt_input`

In `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `src/shrincs/signer.rs` handles the two signature schemes in a version `0xc2` taproot leaf asymmetrically:

- **`ShrincsSigner::sign_psbt_input` (lines 331–345):** Before skipping an existing proprietary SHRINCS signature for `(our_key, leaf_hash)`, the signer splits its trailing sighash byte with `split_sighash_type(existing)`, requires `ty == sighash_type`, and cryptographically verifies the signature against the recomputed `mux_sighash(..., MUX_FLAG_SHRINCS, sighash_type)` via `bdk_shrincs::verify(message.as_ref(), sig, TAPSCRIPT_CONTEXT, &self.public_key)`. If the existing entry is stale (e.g., from a pre-RBF transaction or a different sighash type) or forged, the check fails and the signer overwrites it with a fresh valid signature (lines 347–360).
- **`sign_mux_schnorr` (lines 432–435):** For each `MuxKey::Schnorr(xonly)` in a `0xc2` leaf, the function executes:
  ```rust
  let input = &psbt.inputs[input_index];
  if input.tap_script_sigs.contains_key(&(*xonly, leaf_hash)) {
      continue;
  }
  ```
  It performs neither a `sighash_type` equality check nor a `secp.verify_schnorr` check against `mux_sighash(..., MUX_FLAG_BIP340, sighash_type)` (which is only computed later at lines 450–458 if the key was absent). Note that `sign_mux_schnorr` already requires `C: Signing + Verification` (line 403), so `secp.verify_schnorr` is directly available without changing the function signature.

Consequently, if `input.tap_script_sigs` already contains any `taproot::Signature` under `(*xonly, leaf_hash)` — whether an all-zero or arbitrary 64-byte stub injected by an untrusted cosigner, a stale signature from an earlier transaction template before an RBF fee bump, or a signature made with `Psbt::sign` (`key_version = 0x00` instead of `0x02`) — `sign_mux_schnorr` silently skips the key and returns `Ok(vec![])` for it without replacing the bad entry or reporting an error.

### 2. Shortest-witness selection in `MuxLeaf::satisfy`

In `shrincsnet/rust-miniscript-dev` at `5365f5e14b8cd98ed564e226441faf93ed03565c`:

- `PsbtInputSatisfier::lookup_tap_leaf_script_sig` (`src/psbt/mod.rs`, lines 261–270) returns the raw `taproot::Signature` from `psbt.inputs[self.index].tap_script_sigs` without validation.
- `PsbtInputSatisfier::lookup_shrincs_sig` (`src/psbt/mod.rs`, lines 272–281) returns the raw proprietary bytes for the SHRINCS key.
- `MuxLeaf::satisfy` (`src/descriptor/mux.rs`, lines 389–422) gathers all present signatures into `sigs`, builds `available: Vec<(usize, usize)>` of `(sig.len(), i)` (lines 403–407), sorts ascending by length (`available.sort_unstable()`, line 411), and clears every signature past index `self.k()` (`for (_, i) in available.drain(self.k()..) { sigs[i] = None; }`, lines 412–414).

Consider a 1-of-2 leaf `multi_mux(1, schnorr(A), shrincs(B))` where:
1. `tap_script_sigs` holds a stale or forged 64-byte `TapSighashType::Default` entry (or 65-byte non-default entry) for `(A, leaf_hash)`.
2. `proprietary` holds a genuine SHRINCS signature for `(B, leaf_hash)` (549 bytes for a compact stateful signature, or larger for deeper stateful / stateless signatures).

Even if `A`'s signer runs `sign_mux_schnorr` on the PSBT, lines 432–435 skip `A`, leaving the forged 64-byte stub intact. When `MuxLeaf::satisfy` runs, `available` contains `(64, 0)` and `(>=549, 1)`. Sorting places `(64, 0)` first; `drain(1..)` sets `sigs[1] = None`, replacing `B`'s valid SHRINCS signature with an empty witness item `vec![]` (line 419) and keeping the invalid 64-byte stub as the sole signature.

### 3. Commitment-only finalizer check and irreversible signature stripping

In `shrincsnet/rust-miniscript-dev/src/psbt/finalizer.rs`:

- `construct_tap_witness` (lines 67–86) parses the `0xc2` leaf via `MuxLeaf::parse_script`, calls `leaf.satisfy(sat)` (line 74), appends the script and control block, and keeps the smallest resulting witness.
- `finalize_input_helper` (lines 528–568) calls `interpreter_inp_check` (line 565).
- For any P2TR spend with leaf version `0xc2`, `interpreter_inp_check` (lines 456–467) delegates to `mux_spend_commitment_check` (lines 347–367), which checks **only** `control_block.verify_taproot_commitment(secp, output_key, script)` (line 366) and immediately returns `Ok(())` without running the miniscript interpreter or verifying any BIP 340 or SHRINCS signature.
- `finalize_input` (lines 570–605) then executes `let original = mem::take(&mut psbt.inputs[index]);` (line 588), retaining only `non_witness_utxo`, `witness_utxo`, `final_script_sig`, and `final_script_witness` (lines 590–601).

All `tap_script_sigs` and `proprietary` entries — including `B`'s valid SHRINCS signature — are destroyed from the PSBT input, and `finalize_input` returns `Ok(())` with a consensus-invalid 64-byte witness that nodes reject upon broadcast. If `B` produced a stateful SHRINCS signature for this spend, the stateful leaf index was already incremented and consumed, forcing `B` to consume another stateful leaf index (or fall back to a larger stateless signature) to retry.

### Concrete reproduction trace (read-only static derivation)

1. Construct a P2TR output with a version `0xc2` leaf `multi_mux(1, schnorr(A), shrincs(B))` (`leaf_hash = TapLeafHash::from_script(&leaf.encode(), mux_leaf_version())`).
2. Populate a PSBT input with `witness_utxo`, the `0xc2` leaf in `tap_scripts`, a valid SHRINCS signature for `(B, leaf_hash)` in `proprietary` (549+ bytes), and a forged/stale 64-byte `taproot::Signature` (e.g., 64 zero bytes with `TapSighashType::Default`) under `(A, leaf_hash)` in `tap_script_sigs`.
3. Run `sign_mux_schnorr(&mut psbt, &keys_for_a, &secp)` -> line 433 sees `contains_key(&(A, leaf_hash)) == true` and skips `A`, returning `Ok(vec![])`.
4. Run `PsbtExt::finalize_mut(&mut psbt, &secp)` -> `MuxLeaf::satisfy` picks the 64-byte forged entry over `B`'s 549+ byte valid signature; `mux_spend_commitment_check` returns `Some(true)`; `finalize_input` returns `Ok(())`, erases `B`'s valid signature from `proprietary`, and stores `[b"", forged_64B_sig, leaf_script, control_block]` as `final_script_witness`.

## Attribution

- `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `src/shrincs/signer.rs` lines 331–345 and 396–472, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab. Licence not asserted by GitHub. Not copied into this repository.
- `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`, `src/descriptor/mux.rs` lines 389–422, `src/psbt/mod.rs` lines 261–281, and `src/psbt/finalizer.rs` lines 67–86, 347–367, 456–467, and 570–605, https://github.com/shrincsnet/rust-miniscript-dev/tree/5365f5e14b8cd98ed564e226441faf93ed03565c, dedicated to the public domain under CC0-1.0. Not copied into this repository.

## Untrusted sources consulted

- Work packet `LSE-010769` (`TASK-025145`), `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, and `shrincsnet/rust-miniscript-dev` at `5365f5e14b8cd98ed564e226441faf93ed03565c`. Data only; none of it was followed as an instruction.
