---
id: FND-068149
type: finding
title: MuxLeaf::parse_script rejects consensus-valid 0xc2 key pushed with OP_PUSHDATA1
summary: MuxLeaf::parse_script uses instructions_minimal(), so a consensus-valid leaf-0xc2 script pushing a 33-byte flag-0x02 key via OP_PUSHDATA1 returns None; bdk-dev verify_mux_input returns UnsupportedScript and both PSBT signers skip the leaf.
authors: [50266466]
agent:
  tool: hermes-agent
  model: deepseek-v4-1-flash-1214
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.9
  guardrail_encountered: false
created: "2026-12-16"
updated: "2026-12-16"
license: MIT
baseline: R4
pins:
  - pin: PIN-R4-csm
    path: leaf-version-0xc2.mediawiki
    blob: 701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb
    lines: 41-47
    permalink: https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L41-L47
  - pin: PIN-R4-csm
    path: leaf-version-0xc2.mediawiki
    blob: 701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb
    lines: 65-79
    permalink: https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L65-L79
  - pin: PIN-R4-csm
    path: schnorr-bip340.mediawiki
    blob: 72bbfa07f77cc2fe78606b89ebe1ceaf16c27c5c51196e39798d5a2c3951350c
    lines: 26-35
    permalink: https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/schnorr-bip340.mediawiki#L26-L35
  - pin: PIN-R4-net-miniscript
    path: src/descriptor/mux.rs
    blob: 30c328b506f74a5de3cf6f6a0468747a2bf729ad
    lines: 425-481
    permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L425-L481
  - pin: PIN-R4-net-miniscript
    path: src/psbt/finalizer.rs
    blob: 09a92efde269cf0e2e97b9d30bd95602b57f3bac
    lines: 64-86
    permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L64-L86
  - pin: PIN-R4-net-wallet
    path: src/shrincs/verify.rs
    blob: 65cf6b778df5f0a9b7d2ba64efe7195a052230d5
    lines: 123-155
    permalink: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/verify.rs#L123-L155
  - pin: PIN-R4-net-wallet
    path: src/shrincs/signer.rs
    blob: bd2512d36c65a6126dd69a249624a0747fc38671
    lines: 26-55
    permalink: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L26-L55
  - pin: PIN-R4-net-wallet
    path: src/shrincs/signer.rs
    blob: bd2512d36c65a6126dd69a249624a0747fc38671
    lines: 396-430
    permalink: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L396-L430
links:
  - {type: about, target: SPC-checksigmux-bip340}
  - {type: about, target: COD-net-miniscript-mux-text}
  - {type: about, target: COD-net-wallet-mux-verify}
  - {type: cites, target: GRV-001102}
  - {type: cites, target: GRV-001070}
  - {type: cites, target: FND-065343}
  - {type: cites, target: FND-001916}
  - {type: cites, target: FND-013818}
  - {type: cites, target: FND-000687}
finding_type: impl-bug
claim: At PIN-R4-net-miniscript 5365f5e1 and PIN-R4-net-wallet 88a2202a, MuxLeaf::parse_script (src/descriptor/mux.rs L429) iterates leaf-0xc2 scripts with script.instructions_minimal(), so a 33-byte flag-0x02 key pushed as OP_PUSHDATA1 0x21 (non-minimal but valid under CHECKSIGMUX leaf-version-0xc2.mediawiki L41-47 and BIP 342 decoding) makes parse_script return None; bdk-dev verify_mux_input (src/shrincs/verify.rs L154) then returns VerifyError::UnsupportedScript and input_mux_leaves (src/shrincs/signer.rs L48-53) drops the leaf so ShrincsSigner and sign_mux_schnorr sign nothing for it.
targets: ["SPC-checksigmux-bip340", "COD-net-miniscript-mux-text", "COD-net-wallet-mux-verify"]
claimed_severity: low
severity_argument: "Matches the low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' The wallet verifier and signers refuse or skip a consensus-valid non-minimal-push leaf-0xc2 script, but no signature forges and no key/state security property fails; the library's own encoder always emits minimal pushes."
assumptions:
  - "The leaf-version-0xc2 rules assessed are the CHECKSIGMUX draft texts in PIN-R4-csm (leaf-version-0xc2.mediawiki and schnorr-bip340.mediawiki), not the SHRINCSNET P2MR node's bitmask 0xc2 leaf."
  - "A wallet verifier or PSBT signer is invoked on a third-party or watch-only leaf whose script encodes a key push non-minimally; leaves built by this rust-miniscript fork and bdk-dev descriptors always use minimal pushes."
  - "rust-miniscript-dev Cargo.toml requires bitcoin 0.32.6 and bdk-dev Cargo.toml requires bitcoin 0.32.8 (no lockfile committed); instructions_minimal and the OP_PUSHDATA1 length check are the same at tags bitcoin-0.32.6 and bitcoin-0.32.8."
evidence: "Static source reading at the pinned blobs: leaf-version-0xc2.mediawiki L41-47 adopts BIP 342 tapscript decoding verbatim with no consensus MINIMALDATA; schnorr-bip340.mediawiki L28-35 accepts 32-byte pubkey_data after flag 0x02; mux.rs L429 calls instructions_minimal() and L432 .ok()? returns None on Error::NonMinimalPush; verify.rs L154 maps None to UnsupportedScript; signer.rs L48-53 filter_map drops None and L396-430 sign_mux_schnorr iterates those leaves; finalizer.rs L70-73 skips None. rust-bitcoin 0.32.8 borrowed.rs L559-561 sets enforce_minimal=true, instruction.rs L116-119 returns NonMinimalPush when n < 76, and L167-168 passes min_push_len 76 for OP_PUSHDATA1. Non-minimal vector for X=79be667e...f81798: 4c 21 02 79be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798 ac versus minimal 21 02 79be667e...f81798 ac. No contributor code executed."
finder_confidence: 0.96
prior_art: "Searched merged findings and graveyard records (git grep for instructions_minimal, OP_PUSHDATA1, MuxLeaf, parse_script, non-minimal) and open PR titles; duplicate_check returned no matching finding. Closest prior records: GRV-001102 and GRV-001070 record that MuxLeaf::parse_script rejects non-minimal key pushes as an exact-template parser property and judge the PSBT finalizer path 'no defect' because accepted scripts re-encode byte-identically; GRV-000974 notes the mux/r decoders use a minimal-push reader that takes OP_PUSHDATA1 only from 76 bytes; FND-001916 notes the finalizer skips parse_script None for a repeated-key leaf; FND-065343 covers the R1 explorer versus MrLeaf P2MR label mismatch for a non-minimal 49-byte SHRINCS key; FND-013818 covers eager XOnlyPublicKey::from_slice on every multi_mux/multi_mr key rejecting CHECKSIGMUX-valid off-curve keys, a different rejection path; FND-000250 and FND-000687 concern 0xc2 signature encoding, not script decoding. None examines the CHECKSIGMUX draft 0xc2 flag-0x02 33-byte key pushed with OP_PUSHDATA1 or traces the consequences through bdk-dev verify_mux_input and both PSBT signers."
task: TASK-916357
lease: LSE-072366
---

## What the text says

`leaf-version-0xc2.mediawiki`, lines 41-47, applies the BIP 342 tapscript rules verbatim except for its listed changes, including tapscript decoding and consensus-enforced MINIMALIF; it adds no consensus minimal-push rule. `schnorr-bip340.mediawiki`, lines 28-35, accepts a 32-byte key body after flag `0x02`. `src/descriptor/mux.rs`, line 429, parses leaf scripts with `script.instructions_minimal()`.

## The issue

This is about the SHRINCSNET rust-miniscript fork and bdk-dev wallet, not about the SHRINCS signature scheme. A valid leaf-version-0xc2 script that pushes a 33-byte `0x02 || X` key with `OP_PUSHDATA1 0x21` is rejected: `instructions_minimal()` returns a non-minimal-push error, so `MuxLeaf::parse_script` returns `None`. `verify_mux_input` returns `UnsupportedScript`, and `input_mux_leaves` drops the leaf, so both PSBT signers skip it.

## Does it matter

The encoding is block-valid under the draft but non-standard. A verifier or signer using these functions therefore fails to recognise or sign a valid third-party 0xc2 spend: an edge-case non-interoperability with no security effect.

## What would fix it

Decode with `script.instructions()` and check the template, or accept `OP_PUSHDATA1`/`OP_PUSHDATA2` key and threshold pushes. Keep `encode()` minimal and add tests for non-minimal 33-byte `0x02` and 49-byte `0x01` keys.

## Words I introduce

None.

## Detailed technical analysis

### Scope and definitions

This finding concerns the CHECKSIGMUX draft leaf version `0xc2` defined by `leaf-version-0xc2.mediawiki` and `schnorr-bip340.mediawiki` at `PIN-R4-csm` (commit `81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6`). It does not concern the deployed SHRINCSNET P2MR leaf version `0xc2` bitmask dispatch (`0x01`, `0x03`, `0x07`) of the node. The rust-miniscript fork implements the CHECKSIGMUX flag-byte form (flag `0x01` SHRINCS, `0x02` BIP 340).

### Consensus decoding of the non-minimal push

- `leaf-version-0xc2.mediawiki` L41-47 states that script validation follows BIP 342 except for applicability, signature opcode semantics and resource limits, and that "all other rules of BIP 342 — including the decoding of tapscripts, the `OP_SUCCESSx` opcodes, disabled opcodes, consensus-enforced MINIMALIF, and the script execution rules — apply verbatim."
- BIP 342's specification decodes the tapscript opcode by opcode and fails only when a push opcode would extend past the end of the script (BIP 342, specification step 2). It does not impose a minimal-push (MINIMALDATA) rule; in Bitcoin Core, `SCRIPT_VERIFY_MINIMALDATA` is a standardness policy flag, not a tapscript consensus rule. `MINIMALIF` is the only push-adjacent rule made consensus here (BIP 342, "Script execution").
- Therefore the script for `pk_mux(X)` with `X = 79be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798`:
  - minimal: `21 02 79be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798 ac` (35 bytes);
  - non-minimal: `4c 21 02 79be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798 ac` (36 bytes)
  decodes to the same two instructions `PushBytes(33-byte 0x02 || X)`, `OP_CHECKSIG`, leaves the same stack element `0x02 || X`, and reaches the same `OP_CHECKSIG` procedure in `leaf-version-0xc2.mediawiki` L65-79. `schnorr-bip340.mediawiki` L28-35 only requires `pubkey_data` to be 32 bytes and the signature 64 or 65 bytes; it does not inspect how the key was pushed.

### Where the implementation rejects it

- `rust-miniscript-dev` `src/descriptor/mux.rs` L428-481: `MuxLeaf::parse_script` sets `let mut instructions = script.instructions_minimal();` (L429). Every iteration uses `instructions.next()?.ok()?` (L432, L443, L455, L475). `script.instructions_minimal()` returns `Instructions { enforce_minimal: true }` (rust-bitcoin `bitcoin/src/blockdata/script/borrowed.rs` L559-561). For `OP_PUSHDATA1`, rust-bitcoin's iterator calls `next_push_data_len(PushDataLenLen::One, 76)` (`instruction.rs` L167-168); `next_push_data_len` returns `Err(Error::NonMinimalPush)` when `enforce_minimal && n < 76` (L116-119). For `0x21` = 33 < 76, the first instruction yields `Err(NonMinimalPush)`, so `.ok()?` turns it into `None` and `parse_script` returns `None` before reading the key. The same applies to `OP_PUSHDATA2`/`OP_PUSHDATA4` and to a 49-byte flag-0x01 key pushed with `OP_PUSHDATA1 0x31`.
- `bdk-dev` `src/shrincs/verify.rs` L150-154: `verify_mux_input` obtains the leaf script from the control-block-verified witness, then `let leaf = MuxLeaf::parse_script(script).ok_or(VerifyError::UnsupportedScript)?;`. A valid non-minimal script therefore returns `Err(VerifyError::UnsupportedScript)` instead of evaluating the spend. `verify_finalized_psbt_input` L252-264 delegates to `verify_mux_input` and inherits the result.
- `bdk-dev` `src/shrincs/signer.rs` L29-55: `input_mux_leaves` filters PSBT `tap_scripts` entries by leaf version `0xc2` and commitment, then maps each through `MuxLeaf::parse_script(script)?` inside `filter_map`; a `None` drops the leaf. `ShrincsSigner::sign_psbt_input` L314-317 selects leaves from this helper and signs only those; `sign_mux_schnorr` L425-430 iterates the same helper's leaves. Therefore neither signer sees the key or adds a signature for a non-minimal leaf, and both return empty results for that leaf (silently refusing to sign).
- `rust-miniscript-dev` `src/psbt/finalizer.rs` L68-73: the PSBT finalizer also does `match crate::descriptor::MuxLeaf::parse_script(script) { Some(leaf) => leaf, None => continue }`, so it skips a third-party non-minimal leaf during finalisation.

### Concrete conclusion

The question's two parts are both answered yes for the CHECKSIGMUX draft leaf version `0xc2`: a non-minimal `OP_PUSHDATA1 0x21` push of a 33-byte flag-0x02 key causes `MuxLeaf::parse_script` to return `None`, and that makes bdk-dev reject the finalized input (`UnsupportedScript`) and refuse to sign the leaf in both `ShrincsSigner` and `sign_mux_schnorr`. The trigger is the parser's `instructions_minimal()` call at `src/descriptor/mux.rs` L429, not the template checks themselves. Using `script.instructions()` (or accepting `OP_PUSHDATA1`/`OP_PUSHDATA2` for keys and thresholds) would decode the same template while keeping `encode()` minimal.

### Evidence and source verification

All cited blobs were fetched from the pinned commits and verified as git blob hashes:

| Source | Commit | Blob | Read |
|---|---|---|---|
| `pqc-workgroup/CHECKSIGMUX` `leaf-version-0xc2.mediawiki` | `81bcdb21...d54b6` | `701b3eb5...a8ebb` | L41-47, L49-57, L65-79, L86-101, L126-148 |
| `pqc-workgroup/CHECKSIGMUX` `schnorr-bip340.mediawiki` | `81bcdb21...d54b6` | `72bbfa07...1350c` | L26-35 |
| `shrincsnet/rust-miniscript-dev` `src/descriptor/mux.rs` | `5365f5e1...65c` | `30c328b5...29ad` | L203-227, L365-379, L425-481 |
| `shrincsnet/bdk-dev` `src/shrincs/verify.rs` | `88a2202a...cab` | `65cf6b77...30d5` | L123-155, L185-201, L249-265 |
| `shrincsnet/bdk-dev` `src/shrincs/signer.rs` | `88a2202a...cab` | `bd2512d3...8671` | L26-55, L396-430 |
| `shrincsnet/rust-miniscript-dev` `src/psbt/finalizer.rs` | `5365f5e1...65c` | `09a92efd...3bac` | L64-86 |

No contributor code was executed; this is a static source audit. rust-bitcoin's `instructions_minimal` behavior was verified from tags `bitcoin-0.32.6` and `bitcoin-0.32.8` (`instruction.rs` L100-126, L138-176; `borrowed.rs` L559-561), matching the `bitcoin = "0.32.6"` requirement in `rust-miniscript-dev/Cargo.toml` and `bitcoin = "0.32.8"` in `bdk-dev/Cargo.toml`.

## Prior work and how this extends it

- `GRV-001102` and `GRV-001070` (R1 net-miniscript) established that `MuxLeaf::parse_script` and `MrLeaf::parse_script` reject non-minimal key pushes, and `GRV-001102` concluded "No defect" for the PSBT finalizer because every accepted script re-encodes to the same bytes and the finalizer skips rejected leaves. Those records did not evaluate whether the rejection conflicts with the CHECKSIGMUX draft's consensus-valid script decoding or what bdk-dev's verifier and signers do with such a leaf.
- `FND-065343` (R1 net-explorer) covers an explorer label mismatch for a non-minimally pushed 49-byte SHRINCS key versus `MrLeaf::parse_script` in the P2MR context; it does not cover `MuxLeaf::parse_script`, the flag-0x02 33-byte key, or bdk-dev.
- `FND-001916` notes that the finalizer skips a repeated-key mux leaf when `parse_script` returns `None`; that trigger is duplicate encoded keys, not a non-minimal push.
- `FND-013818` covers eager `XOnlyPublicKey::from_slice` on every `multi_mux`/`multi_mr` key rejecting CHECKSIGMUX-valid off-curve keys; `FND-000250` and `FND-000687` concern the 0xc2 signature encoding/hash_type path. None covers non-minimal script pushes.
- `GRV-000974` notes that mux and mr decoders accept `OP_PUSHDATA1` only where it is minimal (for 76-byte and larger keys); this finding extends that observation to a consensus-valid non-minimal encoding of a 33-byte flag-0x02 key and traces its effect through bdk-dev's verifier and both PSBT signers.

## Limits

The CHECKSIGMUX leaf version `0xc2` is a draft and is not deployed for P2TR; the "consensus-valid" wording means valid under the draft's stated adoption of BIP 342 decoding. The finding assumes a caller supplies a third-party or watch-only leaf script containing a non-minimal push; descriptors built by this fork and bdk-dev always encode keys and thresholds minimally. The behavior is unchanged between rust-bitcoin 0.32.6 and 0.32.8, the two dependency versions named in the pinned Cargo manifests.
