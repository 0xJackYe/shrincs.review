---
id: "FND-000250"
type: "finding"
title: "Leaf version 0xc2 strips a mandatory non-zero hash_type while its BIP 340 entry reparses it, leading deployed wallets to emit invalid 0x00 witnesses"
summary: "At PIN-R1-csm, 0xc2 strips a mandatory non-zero hash_type and passes signature_data, while schnorr-bip340 expects 64 or 65 bytes and treats 64 bytes as 0x00: literal composition rejects every signature, and bdk-dev and rust-miniscript-dev follow schnorr-bip340 and emit invalid 0x00 witnesses."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "65-270"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L65-L270"
  - pin: "PIN-R1-csm"
    path: "schnorr-bip340.mediawiki"
    blob: "72bbfa07f77cc2fe78606b89ebe1ceaf16c27c5c51196e39798d5a2c3951350c"
    lines: "14-52"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/schnorr-bip340.mediawiki#L14-L52"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "48-72"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L48-L72"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "180-190"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L180-L190"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "386-423"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L386-L423"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "759-793"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L759-L793"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "1158-1174"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L1158-L1174"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/mod.rs"
    blob: "0eeab3a3b5d69661575eb517de06d19e8496aac3"
    lines: "61-137"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/mod.rs#L61-L137"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/sighash.rs"
    blob: "7ae0056f1f21b005f37f6477382342f3b8c001c3"
    lines: "40-122"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/sighash.rs#L40-L122"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "312-469"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L312-L469"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/verify.rs"
    blob: "65cf6b778df5f0a9b7d2ba64efe7195a052230d5"
    lines: "180-223"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/verify.rs#L180-L223"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "394-412"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L394-L412"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "1936-1950"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1936-L1950"
links:
  - type: "about"
    target: "SPC-checksigmux-bip340"
  - type: "about"
    target: "SPC-checksigmux-0xc2"
  - type: "about"
    target: "CON-checksigmux"
  - type: "about"
    target: "PIN-R1-csm"
  - type: "about"
    target: "PIN-R1-net-miniscript"
  - type: "about"
    target: "PIN-R1-net-wallet"
  - type: "cites"
    target: "PIN-R1-net-node"
  - type: "cites"
    target: "FND-000005"
finding_type: "discrepancy"
claim: "Under the condition that a non-empty signature is verified against a flag 0x02 (BIP 340 Schnorr) public key in a leaf version 0xc2 script at PIN-R1-csm (commit 81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6), the parent specification leaf-version-0xc2.mediawiki (L73-74, L95-96, L130-146, L266-269) requires every non-empty signature to end in an explicit non-zero hash_type byte (excluding SIGHASH_DEFAULT = 0x00), strips hash_type to form signature_data, and invokes the scheme verification procedure on signature_data, whereas schnorr-bip340.mediawiki (L28-35) expects the unstripped 64- or 65-byte stack signature, assigns hash_type = 0x00 whenever its input is 64 bytes, and computes the TapSighash message itself. Executed literally together, every honestly signed 65-byte stack signature r || s || ht (ht != 0x00) is stripped to 64 bytes by the parent and verified by schnorr-bip340 against SigMsg(0x00, 1) instead of SigMsg(ht, 1), failing BIP 340 Verify, while every 64-byte stack signature has its final byte stripped by the parent (failing either the parent's hash_type check or schnorr-bip340's 64/65-byte length check at 63 bytes). Resolving the contradiction in the two natural ways makes verifiers disagree on 64-byte SIGHASH_DEFAULT witnesses, and this split already exists across the R1 deployed code: PIN-R1-net-wallet (bdk-dev src/shrincs/mod.rs L64-67, L124-137; signer.rs L313, L349-351, L422-466; verify.rs L185-221) and PIN-R1-net-miniscript (rust-miniscript-dev src/descriptor/mux.rs L395-397, L759-793) adopt schnorr-bip340's unstripped convention for both BIP 340 and SHRINCS 0xc2 leaves—emitting 64-byte BIP 340 and bare SHRINCS SIGHASH_DEFAULT witnesses whenever PSBT sighash_type is unset—contrary to leaf-version-0xc2.mediawiki (L73, L130-136) and the parent-strips rule of PIN-R1-net-node (src/script/interpreter.cpp L1936-1949)."
targets: ["SPC-checksigmux-bip340", "SPC-checksigmux-0xc2", "CON-checksigmux", "PIN-R1-csm", "PIN-R1-net-miniscript", "PIN-R1-net-wallet"]
claimed_severity: "medium"
severity_argument: "Fits the medium row of policy/severity.yaml ('a spec ambiguity or discrepancy that can plausibly make independent implementations disagree on validity') and falls inside in_launch_scope item checksigmux ('CHECKSIGMUX (0xc2) integration', range medium to critical). The validity disagreement is both demonstrated mathematically in the pinned draft texts (literal composition rejects every honestly created 64- or 65-byte BIP 340 signature, and the two single-layer repairs disagree on every SIGHASH_DEFAULT witness) and realized in the R1 as-deployed repositories: PIN-R1-net-wallet (bdk-dev) explicitly uses schnorr-bip340.mediawiki as the template for both flag 0x02 and flag 0x01 (src/shrincs/mod.rs L64-67) and defaults unset PSBT sighash_type to TapSighashType::Default (0x00), emitting 64-byte BIP 340 witnesses (via PIN-R1-net-miniscript MuxLeaf::satisfy) and un-suffixed 548..5777-byte SHRINCS witnesses that its own verify_mux_input accepts but any verifier enforcing leaf-version-0xc2.mediawiki L73 and L130-136 (or the parent-strips P2MR_PQC path of PIN-R1-net-node interpreter.cpp L1936-1939) rejects. Not high: no cryptographic forgery or key-secrecy break occurs, PIN-R1-net-node does not enforce 0xc2 on P2TR or define flag 0x02 as BIP 340 (interpreter.cpp L395-412; GRV-000009), and two unmerged upstream pull requests on pqc-workgroup/CHECKSIGMUX (PRs 26 and 27) already propose aligning the two draft files on the parent-strips rule, although bdk-dev and rust-miniscript-dev remain on the incompatible SIGHASH_DEFAULT encoding."
assumptions:
  - "Verifiers and wallet signers implement leaf version 0xc2 and scheme flag 0x02 from the pinned R1 specification texts (PIN-R1-csm) and the pinned R1 wallet/descriptor crates (PIN-R1-net-wallet, PIN-R1-net-miniscript)."
  - "Standard Taproot SHA-256 tagged hashing (hash_TapSighash) does not collide between SigMsg(0x00, 1) and SigMsg(ht, 1) for ht in {0x01, 0x02, 0x03, 0x81, 0x82, 0x83}."
evidence: "Static inspection of the pinned R1 sources; no contributor code or network was executed (test_network: none). At PIN-R1-csm (commit 81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6): leaf-version-0xc2.mediawiki L73-74 (OP_CHECKSIG step 7 parses signature as signature_data || hash_type and fails on invalid hash_type; step 8 verifies signature_data against pubkey_data and the transaction data), L95-96 (identical steps 8-9 in OP_CHECKSIGADD), L130-146 (non-empty CHECKSIGMUX signature MUST be signature_data || hash_type; valid hash_type values exclude SIGHASH_DEFAULT = 0x00; message is hash_TapSighash(0x00 || SigMsg(hash_type, 1) || ext) with key_version = flag), L156-157 (scheme BIP verification procedure verifies signature_data over (signature_data, pubkey, message) tuples), L266-269 (rationale stating the sighash byte is mandatory and SIGHASH_DEFAULT is dropped); schnorr-bip340.mediawiki L28-35 (Verification Procedure takes signature and pubkey_data, checks length 64 or 65, sets hash_type = 0x00 for 64 bytes or reads final non-zero byte for 65 bytes, computes Tapscript sighash with key_version = 0x02, and runs BIP 340 Verify on the first 64 bytes). At PIN-R1-net-miniscript (commit 5365f5e14b8cd98ed564e226441faf93ed03565c): src/descriptor/mux.rs L66-69 and L180-190 (treats SHRINCS sighash byte as optional while budgeting 1 + 65 bytes for Schnorr), L395-397 (MuxLeaf::satisfy serializes taproot::Signature via sig.to_vec(), omitting the byte for TapSighashType::Default), L759-793 (unit tests construct TapSighashType::Default and assert 64-byte witness items vec![1u8; 64]); src/psbt/mod.rs L1158-1174 (omits 0xc2 leaf hash from tap_key_origins because key_version differs). At PIN-R1-net-wallet (commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab): src/shrincs/mod.rs L64-67 and L119-137 (explicitly models SHRINCS 0xc2 witnesses on the BIP 340 flag draft and treats bare signature length as TapSighashType::Default); src/shrincs/sighash.rs L49-83 and L108-122 (psbt_sighash_type defaults unset input.sighash_type to TapSighashType::Default); src/shrincs/signer.rs L313, L347-361 and L422-468 (both ShrincsSigner and sign_mux_schnorr sign TapSighashType::Default by default and omit the trailing sighash byte); src/shrincs/verify.rs L185-222 (verify_mux_input passes unstripped stack items to taproot::Signature::from_slice and split_sighash_type). At PIN-R1-net-node (commit d8b78453361927175ce9c3c4465bd9294659f26a): src/script/interpreter.cpp L395-412 (0xc2 under P2MR only recognizes key types 0x01, 0x03, 0x07, treating 0x02 as UNKNOWN) and L1936-1950 (CheckP2MRSignature on P2MR_PQC pops mandatory non-zero hashtype in the parent and computes SignatureHashSchnorr before scheme verification)."
finder_confidence: 0.92
prior_art: "Checked on main: all six CON-prior-art-* nodes, all 26 merged findings (FND-000004 through FND-000245), all 22 graveyard records (GRV-000001 through GRV-000025), and open pull requests on shrincsnet/shrincs.review. None files this discrepancy: FND-000005 covers missing normative ctx for SHRINCS under 0xc2, FND-000006 and FND-000187 cover sigops and hashing DoS, FND-000009 and FND-000021 cover P2TR key-path and sibling 0xc0 quantum exposure, and GRV-000009 shows the node restricts 0xc2 to P2MR. COV-LSE-000011 (L74-77) briefly noted as an unfiled open question that the two drafts disagree on 64-byte signatures, and REV-000082 raised follow-up task TASK-000647 (LEAD-auto-REV-000082-1) asking whether flag 0x02 receives the signature before or after parent stripping, which document computes the message, what the authors intended, and whether deployed implementations agree. Upstream git history and pull requests on `pqc-workgroup/CHECKSIGMUX` (read 2026-12-12): pull request 23 (merged 2026-12-07 at commit b94dcc30fb6624ed6c4dc7cb18eae9b89ac72ade93f1ca1bdf019c6913982ac2) added mandatory non-zero hash_type stripping to leaf-version-0xc2.mediawiki; commit 81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6 (the R1 pin, 2026-12-09) then added schnorr-bip340.mediawiki written against the pre-PR-23 unstripped interface; open, unmerged `pqc-workgroup/CHECKSIGMUX` pull requests 26 and 27 (opened 2026-12-09 after the pin) propose fixing the two draft files toward parent stripping and parent message computation, but neither is merged at R1 and neither addresses the deployed `shrincsnet/rust-miniscript-dev` and `shrincsnet/bdk-dev` implementations that followed schnorr-bip340.mediawiki's SIGHASH_DEFAULT convention."
task: "TASK-000647"
lease: "LSE-000664"
---

# Leaf version 0xc2 strips a mandatory non-zero hash_type while its BIP 340 entry reparses it, leading deployed wallets to emit invalid 0x00 witnesses

## Scope and answer to TASK-000647

This finding answers all four parts of `TASK-000647` (`LEAD-auto-REV-000082-1`) across the CHECKSIGMUX draft specification (`PIN-R1-csm`) and the three deployed SHRINCSNET integration repositories (`PIN-R1-net-miniscript`, `PIN-R1-net-wallet`, and `PIN-R1-net-node`):

1. **Before or after stripping at `PIN-R1-csm`?** In the pinned texts, **both layers strip or parse `hash_type`**, creating a direct interface contradiction. `leaf-version-0xc2.mediawiki` (`L73–74`, `L95–96`, `L130–136`) strips a mandatory non-zero `hash_type` byte first and passes only `signature_data` to the scheme, whereas `schnorr-bip340.mediawiki` (`L28–35`) expects the unstripped 64- or 65-byte witness signature and reparses `hash_type` (defaulting 64-byte inputs to `0x00`). Executed literally together, **every** honestly signed 64-byte or 65-byte BIP 340 signature fails verification.
2. **Which document computes the signature message?** At `PIN-R1-csm`, `leaf-version-0xc2.mediawiki` defines the message formula (`L138–146`) and states in its scheme-BIP requirements that a scheme verifies `(signature_data, pubkey, message)` tuples (`L156–157`), yet its opcode steps (`L74`, `L96`) tell the scheme to verify `signature_data` against `pubkey_data` and "the transaction data" without computing `message` or handling BIP 341's `SIGHASH_SINGLE` no-corresponding-output failure; meanwhile `schnorr-bip340.mediawiki` (`L34`) computes the message itself (including the "cannot be computed" failure check).
3. **Which reading did the authors intend?** Upstream commit history of `pqc-workgroup/CHECKSIGMUX` shows that the **parent-strips, parent-computes-message** layering (65-byte stack signatures mandatory, 64-byte `SIGHASH_DEFAULT` invalid) is the intended design: pull request 23 (`b94dcc30…`, merged `2026-12-07`) added mandatory `signature_data || hash_type` stripping to `leaf-version-0xc2.mediawiki`, and the pinned commit `81bcdb21…` (`2026-12-09`) then merged `schnorr-bip340.mediawiki` drafted against the older pre-PR-23 interface. Open, unmerged `pqc-workgroup/CHECKSIGMUX` pull requests 26 and 27 (opened later on `2026-12-09`) propose passing `(signature_data, pubkey_data, message)` from the parent and restricting flag `0x02` to 64-byte `signature_data` (65-byte stack signatures).
4. **Do the deployed implementations agree?** **No.** Because `schnorr-bip340.mediawiki` is the only concrete scheme BIP in `PIN-R1-csm`, `PIN-R1-net-wallet` (`bdk-dev`) and `PIN-R1-net-miniscript` (`rust-miniscript-dev`) adopted its unstripped, optional-sighash (`SIGHASH_DEFAULT = 0x00`) convention—and explicitly copied that convention to SHRINCS (`0x01`) as well (`bdk-dev` `src/shrincs/mod.rs` `L64–67`). Whenever a PSBT input leaves `sighash_type` unset (`None`), `bdk-dev` and `rust-miniscript-dev` sign `TapSighashType::Default` (`0x00`) and emit **64-byte BIP 340 witnesses and un-suffixed 548..5777-byte SHRINCS witnesses**, which `bdk-dev`'s own `verify_mux_input` accepts (`verify.rs` `L185–221`) but any verifier implementing `leaf-version-0xc2.mediawiki` `L73`, `L130–136` (and the parent-strips `0xc2` path of `PIN-R1-net-node`, `src/script/interpreter.cpp` `L1936–1949`) rejects.

---

## 1. The normative contradiction in `PIN-R1-csm`

At `PIN-R1-csm` (`pqc-workgroup/CHECKSIGMUX` commit `81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6`), the parent specification and its sole scheme specification assign incompatible responsibilities to the parent interpreter and the flag `0x02` verifier:

| Aspect | `leaf-version-0xc2.mediawiki` (parent) | `schnorr-bip340.mediawiki` (flag `0x02` entry) |
|:--|:--|:--|
| Signature encoding on stack | Mandatory `signature_data \|\| hash_type` for every non-empty signature (`L130–136`, `L266–269`). | 64 bytes (`SIGHASH_DEFAULT`) or 65 bytes (`r \|\| s \|\| hash_type`) (`L31–33`). |
| `SIGHASH_DEFAULT` (`0x00`) | Explicitly forbidden (`L136`, `L269`); `OP_CHECKSIG` step 7 (`L73`) and `OP_CHECKSIGADD` step 8 (`L95`) fail the script. | Explicitly permitted as a 64-byte input (`L32`); rejected only when written as an explicit `0x00` 65th byte (`L33`). |
| Byte passed to scheme verifier | `signature_data` (the stack element **after** stripping the final `hash_type` byte) (`L73–74`, `L95–96`, `L156`). | `signature` (expects 64 or 65 bytes **before** stripping) (`L28`, `L31–35`). |
| Sighash message computation | Formula defined in "Signature Message" (`L138–146`) and `message` named in scheme-BIP requirements (`L156–157`), but opcode steps (`L74`, `L96`) pass "the transaction data" and omit the BIP 341 `SIGHASH_SINGLE` bounds failure. | Entry computes the BIP 341/342 message itself with `key_version = 0x02` from its own parsed `hash_type` and returns `false` if the message cannot be computed (`L34`). |

### Why literal execution of both texts rejects every honest signature

Suppose a consensus interpreter executes `OP_CHECKSIG` (`leaf-version-0xc2.mediawiki` `L67–80`) or `OP_CHECKSIGADD` (`L88–101`) literally and invokes `schnorr-bip340.mediawiki` (`L28–35`) on `signature_data` when `flag == 0x02`:

1. **Honestly signed 65-byte stack signature `r || s || ht` (`ht` in `{0x01, 0x02, 0x03, 0x81, 0x82, 0x83}`):**
   - The signer signed `M_ht = hash_TapSighash(0x00 || SigMsg(ht, 1) || ext)` with `key_version = 0x02`, where BIP 341 `SigMsg(ht, 1)` begins with the byte `ht != 0x00`.
   - Parent step 7 (`L73`) / step 8 (`L95`) parses `ht`, confirms `ht` is a valid non-zero BIP 341 `hash_type`, and strips `ht`, leaving the 64-byte `signature_data = r || s`.
   - Parent step 8 (`L74`) / step 9 (`L96`) passes that 64-byte `signature_data` to `schnorr-bip340.mediawiki`.
   - `schnorr-bip340.mediawiki` step 2 (`L31`) sees a **64-byte** input, so step 3 (`L32`) sets `hash_type = 0x00` (`SIGHASH_DEFAULT`) instead of `ht`, and step 5 (`L34`) computes `M_00 = hash_TapSighash(0x00 || SigMsg(0x00, 1) || ext)`.
   - Because `SigMsg(0x00, 1)` commits to `0x00` while `SigMsg(ht, 1)` commits to `ht != 0x00`, `M_00 != M_ht`, so BIP 340 `Verify` at step 6 (`L35`) returns `false` and the script fails at parent step 10 (`L78`) / step 11 (`L100`).
2. **Honestly signed 64-byte stack signature `r || s` (`SIGHASH_DEFAULT`):**
   - Parent step 7 (`L73`) / step 8 (`L95`) interprets the 64th byte (`s[31]`) as `hash_type`.
   - For 250 of 256 byte values (including `0x00`), the parent immediately fails on an invalid `hash_type`.
   - For the 6 remaining byte values (`{0x01, 0x02, 0x03, 0x81, 0x82, 0x83}`), stripping `s[31]` leaves a **63-byte** `signature_data`, which `schnorr-bip340.mediawiki` step 2 (`L31`, requiring 64 or 65 bytes) rejects with `false`.
3. **Contrived 66-byte stack item `r || s || ht_inner || ht_outer`:**
   - Only an artificial 66-byte element carrying *two* valid non-zero `hash_type` bytes survives parent stripping with 65 bytes left for `schnorr-bip340.mediawiki` step 4 (`L33`), and even then `schnorr-bip340.mediawiki` verifies `r || s` against `ht_inner` while `ht_outer` is unchecked against the signature—making `ht_outer` malleable across all six valid non-zero `hash_type` bytes if a verifier actually ran both layers literally!

Because literal two-layer stripping breaks standard 64- and 65-byte signatures alike, any working implementation must drop one of the two rules—either letting the parent strip a mandatory non-zero `hash_type` and pass `(signature_data, pubkey_data, message)` (rejecting 64-byte signatures), or passing the unstripped stack item to the entry (accepting 64-byte `SIGHASH_DEFAULT` signatures). Those two single-layer readings accept different sets of witnesses.

---

## 2. Deployed implementation divergence across R1 pins

Inspection of the three R1 as-deployed repositories shows that this exact split has already occurred in code:

### A. `PIN-R1-net-wallet` (`bdk-dev`) and `PIN-R1-net-miniscript` (`rust-miniscript-dev`) follow `schnorr-bip340.mediawiki` (`SIGHASH_DEFAULT` / unstripped)

Both wallet-side crates implement the CHECKSIGMUX P2TR `0xc2` dialect (`TAPROOT_LEAF_MUX = 0xc2`, `MUX_FLAG_SHRINCS = 0x01`, `MUX_FLAG_BIP340 = 0x02`; `mux.rs` `L48–53`) and adopt `schnorr-bip340.mediawiki`'s optional-sighash, entry-parsed convention:

1. **Default PSBT signing emits 64-byte BIP 340 witnesses (`0x00` implied):**
   - `rust-miniscript-dev` omits `0xc2` leaf hashes from `tap_key_origins` so a BIP 342 `0xc0` signer does not sign with `key_version = 0x00` (`src/psbt/mod.rs` `L1158–1173`).
   - Instead, `bdk-dev`'s `sign_mux_schnorr` (`src/shrincs/signer.rs` `L396–472`) calls `psbt_sighash_type` (`src/shrincs/sighash.rs` `L108–122`), which returns `TapSighashType::Default` (`0x00`) whenever `psbt.inputs[i].sighash_type` is `None` (`L117`). It signs `mux_sighash(..., MUX_FLAG_BIP340, TapSighashType::Default)` (`signer.rs` `L450–458`) and stores `taproot::Signature { signature, sighash_type: TapSighashType::Default }` in `tap_script_sigs` (`L460–466`).
   - Although `MuxKey::max_sig_item_size` budgets `1 + 65` bytes (`mux.rs` `L185–186`), `MuxLeaf::satisfy` (`mux.rs` `L395–397`) serializes that `taproot::Signature` via `sig.to_vec()`, which omits the trailing byte for `TapSighashType::Default` and places a **64-byte** item in the finalized witness. `mux.rs`'s own unit tests (`L759–793`) construct `TapSighashType::Default` (`L763`) and assert 64-byte witness items (`vec![1u8; 64]`, `L784`, `L792`).
2. **`bdk-dev` explicitly propagates `schnorr-bip340.mediawiki`'s optional-sighash rule to SHRINCS (`0x01`):**
   - `bdk-dev` `src/shrincs/mod.rs` `L64–67` states that because no SHRINCS scheme BIP exists yet, it follows the draft rules for the BIP 340 flag as closely as possible: the witness element is the SHRINCS signature, whose length is fixed by its first byte, *optionally* followed by one non-zero sighash byte.
   - Accordingly, when `sighash_type == TapSighashType::Default`, `ShrincsSigner::sign_psbt_input` (`src/shrincs/signer.rs` `L313`, `L347–351`) signs `mux_sighash(..., MUX_FLAG_SHRINCS, TapSighashType::Default)` and **omits** the trailing sighash byte (`if sighash_type != TapSighashType::Default { signature.push(sighash_type as u8); }`), producing a bare 548..5777-byte witness element (`mux.rs` `L68`, `L181` likewise documents the SHRINCS sighash byte as optional).
3. **`bdk-dev`'s `0xc2` verifier (`verify_mux_input`) passes unstripped stack elements to per-scheme parsers:**
   - In `src/shrincs/verify.rs` `L185–222`, `verify_mux_input` does not strip `hash_type` in the parent loop. It passes the raw witness item `sig` to `taproot::Signature::from_slice(sig)` for `MuxKey::Schnorr` (`L186–201`) and to `split_sighash_type(sig)` (`src/shrincs/mod.rs` `L124–137`) for `MuxKey::Shrincs` (`verify.rs` `L202–221`), accepting `TapSighashType::Default` (`0x00`) without a trailing byte in both schemes.

### B. `PIN-R1-net-node` (`bitcoin-dev`) and `mr.rs` enforce mandatory parent stripping on `0xc2` (under P2MR only)

- `PIN-R1-net-node` (`shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`) runs leaf version `0xc2` only on P2MR witness v2 (`SigVersion::P2MR_PQC`), not on P2TR (`GRV-000009`), and uses bitmask key types `0x01`, `0x03`, `0x07` rather than CHECKSIGMUX's standalone flag `0x02` (`GetP2MRKeyType`, `src/script/interpreter.cpp` `L395–412`).
- On its `0xc2` (`P2MR_PQC`) path, `CheckP2MRSignature` (`src/script/interpreter.cpp` `L1936–1950`) implements the **parent-strips** contract of `leaf-version-0xc2.mediawiki` `L73`, `L130–136`: it pops the final byte unconditionally (`hashtype = SpanPopBack(sig)`, `L1938`), rejects `SIGHASH_DEFAULT` (`L1939`), computes `SignatureHashSchnorr` with `key_version = pubkey[0]` in the parent (`L1948`), and passes the stripped 64-byte `secp256k1_sig` (for hybrid `0x07` keys) and `sighash` to `VerifySchnorrSignature`. Only its separate `0xc4` (`P2MR_ECC`) leaf allows an optional `hash_type` byte with `SIGHASH_DEFAULT` (`L1907–1913`).

Consequently, **every default-sighash `0xc2` transaction signed today by `bdk-dev` (`ShrincsSigner` and `sign_mux_schnorr`) and finalized by `rust-miniscript-dev` (`MuxLeaf::satisfy`) passes `bdk-dev`'s `verify_mux_input` (`PIN-R1-net-wallet`) and fails `leaf-version-0xc2.mediawiki` (`PIN-R1-csm`)**.

---

## 3. Suggested resolution

1. **In `PIN-R1-csm` (`pqc-workgroup/CHECKSIGMUX`):**
   - Have `leaf-version-0xc2.mediawiki` (`OP_CHECKSIG` step 8 and `OP_CHECKSIGADD` step 9) explicitly compute `message` per "Signature Message"—failing immediately when BIP 341 leaves the sighash undefined (`SIGHASH_SINGLE` with `input_index >= outputs.len()`)—and pass `(signature_data, pubkey_data, message)` to the scheme's verification procedure, stating in "Digital Signature Scheme BIP Requirements" (`L156`) that scheme procedures neither parse `hash_type` nor recompute `message`. (Unmerged `pqc-workgroup/CHECKSIGMUX` pull request 27 proposes this change.)
   - Rewrite `schnorr-bip340.mediawiki` "Verification Procedure" (`L28–35`) to take `(signature_data, pubkey_data, message)` from `0xc2`, check `len(pubkey_data) == 32` and `len(signature_data) == 64`, and invoke BIP 340 `Verify(pubkey_data, message, signature_data)`, stating explicitly that on-stack flag `0x02` signatures are always 65 bytes and 64-byte `SIGHASH_DEFAULT` signatures are invalid. (Unmerged `pqc-workgroup/CHECKSIGMUX` pull request 26 proposes this change.)
2. **In `PIN-R1-net-wallet` (`shrincsnet/bdk-dev`) and `PIN-R1-net-miniscript` (`shrincsnet/rust-miniscript-dev`):**
   - Map unset PSBT `input.sighash_type` (`None`) on `0xc2` leaves to `TapSighashType::All` (`0x01`) instead of `TapSighashType::Default` (`0x00`), and reject `TapSighashType::Default` in `sign_mux_schnorr`, `ShrincsSigner::sign_psbt_input`, `MuxLeaf::satisfy`, `split_sighash_type`, and `verify_mux_input`, so every non-empty `0xc2` witness item ends in an explicit non-zero `hash_type` byte (65 bytes for flag `0x02`, `expected + 1` bytes for flag `0x01`).

## Not claimed

- No cryptographic break of BIP 340 Schnorr or SHRINCS is claimed.
- No consensus split on the live SHRINCSNET signet today is claimed from `tr(..., pk_mux(...))` / `multi_mux(...)` outputs: `PIN-R1-net-node` does not enforce `0xc2` on P2TR (`GRV-000009`), and its P2MR `0xc2` leaf uses `mr()` descriptors (`src/descriptor/mr.rs` `L64`), which already require a non-zero trailing `hash_type` byte. (Note, however, that if literal two-layer stripping were implemented naively without rejecting or binding an outer 66th byte, a 66-byte `r || s || ht_inner || ht_outer` witness would leave `ht_outer` unbound; neither reading intends two `hash_type` bytes.)
