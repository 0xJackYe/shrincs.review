---
id: "FND-001018"
type: "finding"
title: "Empty proprietary PSBT signatures break MuxLeaf and MrLeaf satisfaction and finalization"
summary: "In rust-miniscript-dev (PIN-R1-net-miniscript), MuxLeaf::satisfy and MrLeaf::satisfy treat a 0-byte proprietary PSBT signature as valid and rank it smallest, evicting real signatures, hijacking leaf selection, passing interpreter_inp_check, and finalizing consensus-invalid witnesses."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "386-423"
    symbol: "MuxLeaf::satisfy"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L386-L423"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "621-656"
    symbol: "MrLeaf::satisfy"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L621-L656"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1053-1070"
    symbol: "Mr::get_satisfaction"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1053-L1070"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "525-574"
    symbol: "Tr::get_mux_satisfaction; Tr::pick_satisfaction"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L525-L574"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "272-288"
    symbol: "PsbtInputSatisfier::lookup_shrincs_sig; lookup_mr_sig"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L272-L288"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "67-86"
    symbol: "construct_tap_witness (0xc2 branch)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L67-L86"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "372-467"
    symbol: "construct_mr_witness; mr_spend_commitment_check; interpreter_inp_check"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L372-L467"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "570-605"
    symbol: "finalize_input"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L570-L605"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "422-440"
    symbol: "EvalChecksigP2MR"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L422-L440"
links:
  - type: "about"
    target: "PIN-R1-net-miniscript"
  - type: "about"
    target: "COD-net-miniscript-mux-leaf"
  - type: "about"
    target: "COD-net-miniscript-mr-leaf"
  - type: "about"
    target: "COD-net-miniscript-psbt-signatures"
  - type: "about"
    target: "COD-net-miniscript-psbt-mr-witness"
  - type: "about"
    target: "COD-net-miniscript-psbt-mux"
  - type: "cites"
    target: "PIN-R1-net-node"
finding_type: "impl-bug"
claim: "Under the condition that a PSBT input or custom Satisfier stores an empty byte vector (length 0) under the proprietary signature key of a SHRINCS key in a 0xc2 MuxLeaf (prefix 'shrincs', subtype 0x00) or any MrKey in a P2MR 0xc2/0xc4 MrLeaf (prefix 'p2mr', subtype 0x01) at PIN-R1-net-miniscript (commit 5365f5e14b8cd98ed564e226441faf93ed03565c), PsbtInputSatisfier::lookup_shrincs_sig (src/psbt/mod.rs L272-281) and lookup_mr_sig (L283-288) return Some(vec![]), and MuxLeaf::satisfy (src/descriptor/mux.rs L389-422) and MrLeaf::satisfy (src/descriptor/mr.rs L624-656) fail to filter out empty slices before counting available signatures and sorting ascending by byte length. Consequently: (1) an empty entry satisfies pk_mux/pk_mr alone with an empty witness item; (2) in multi_mux/multi_mr, length 0 ranks strictly smaller than every genuine signature (64 to 5974 bytes), so available.drain(k..) evicts valid signatures and emits an empty witness item instead; (3) in multi-leaf tr() and mr() descriptors, the resulting tiny witness beats validly signed sibling 0xc0, 0xc2, or 0xc4 leaves in Tr::pick_satisfaction, construct_tap_witness, Mr::get_satisfaction, and construct_mr_witness; and (4) interpreter_inp_check (src/psbt/finalizer.rs L444-467) checks only the Merkle/Taproot commitment and returns Ok(()), so finalize_input (L588-602) strips all valid partial signatures and finalizes a consensus-invalid transaction that evaluates to false on PIN-R1-net-node."
targets: ["PIN-R1-net-miniscript", "COD-net-miniscript-mux-leaf", "COD-net-miniscript-mr-leaf", "COD-net-miniscript-psbt-signatures", "COD-net-miniscript-psbt-mr-witness", "COD-net-miniscript-psbt-mux"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('a deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'). No unforgeability or key secrecy property fails and no funds are permanently locked or stolen: the malformed witness is rejected by consensus on PIN-R1-net-node (SCRIPT_ERR_EVAL_FALSE), and the honest signer can recover by rebuilding the PSBT without the empty proprietary entry. It is not informational because it is a genuine implementation bug in the deployed descriptor/PSBT finalizer that lets a single empty proprietary entry silently override valid signatures, corrupt finalized PSBTs while passing interpreter_check, and waste a durably committed stateful SHRINCS signature index in multi-party signing flows."
assumptions:
  - "A PSBT input (e.g. from a multi-party combiner, untrusted co-signer, or buggy signer) contains a proprietary key matching psbt_sig_key with an empty byte value (length 0), or a Satisfier returns Some(vec![])."
  - "The caller finalizes the PSBT with rust-miniscript-dev's finalize_mut / get_satisfaction / interpreter_check."
evidence: "Static inspection of PIN-R1-net-miniscript (commit 5365f5e14b8cd98ed564e226441faf93ed03565c): src/psbt/mod.rs L272-288 (lookup_shrincs_sig and lookup_mr_sig return cloned Vec<u8> from input.proprietary without non-empty check, unlike lookup_tap_leaf_script_sig which returns bitcoin::taproot::Signature); src/descriptor/mux.rs L389-422 (MuxLeaf::satisfy builds available from sig.as_ref().map(|sig| (sig.len(), i)) with no !sig.is_empty() filter, sorts ascending, and drains index k..); src/descriptor/mr.rs L624-656 (identical bug in MrLeaf::satisfy); src/descriptor/tr.rs L525-574, src/descriptor/mr.rs L1055-1070, and src/psbt/finalizer.rs L67-86, L372-407 (minimum witness_size selection across leaves); src/psbt/finalizer.rs L430-467 and L570-605 (interpreter_inp_check checks only commitment for mr and 0xc2 mux leaves; finalize_input replaces input via mem::take, discarding all partial signatures). Confirmed live on local regtest (test_network: local-regtest, PIN-R1-net-node commit d8b78453361927175ce9c3c4465bd9294659f26a, -regtest -testactivationheight=p2mr@5 -acceptnonstdtxn=0): for a funded 2-leaf P2MR output with 0xc2 leaf multi_mr(1, pk1, pk2), the witness [b'', b'', script, control_block] emitted by MrLeaf::satisfy when pk2 has an empty proprietary entry (input 0 of txid 56190cd2398634264a83d8137bee9eccf47fe92ec0399a103d455953936546bb, wit 142 B) is rejected in both mempool (-26) and block consensus (-25) with 'Script evaluated without error but finished with a false/empty top stack element', whereas the control witness [b'', valid_sig_pk1, script, control_block] (input 0 of txid 6d07cde647a7cb5dd9e038f146aec25c9be6bd09caf18e4612f1a0d73059f3e0, wit 709 B) passes mempool and mines in block 469f21530e1589e8a03f252754e56efb1cedf36feb36080a10ad600015338382 (height 119)."
finder_confidence: 0.98
prior_art: "Checked upstream/main (d2b4ff1): all CON-prior-art-* nodes, all merged findings (including FND-000250, FND-000271, FND-000539), all graveyard records (including GRV-000029, GRV-000113, GRV-000118, GRV-000132, GRV-000144), and open pull requests on shrincsnet/shrincs.review. FND-000250 and GRV-000113 cover missing hash_type bytes on non-empty 0xc2 signatures; GRV-000144 confirms the node rejects empty signatures under OP_CHECKSIG; no record reports empty proprietary PSBT signature values corrupting MuxLeaf::satisfy, MrLeaf::satisfy, leaf selection, or PSBT finalization."
task: "TASK-000303"
lease: "LSE-001830"
follow_ups:
  - title: "Does bdk-dev's PSBT signer or verifier reject empty or oversized proprietary signatures before finalization?"
    question: "rust-miniscript-dev's MuxLeaf::satisfy and MrLeaf::satisfy accept zero-byte proprietary PSBT entries as valid signatures and select them ahead of longer valid signatures, and interpreter_inp_check skips script execution. Do bdk-dev's P2MR and mux signing/finalization callers strip or reject empty or over-6000-byte proprietary entries before finalizing?"
    why: "Because bdk-dev commits a SHRINCS stateful leaf counter durably before signing, a hostile or malformed zero-byte proprietary PSBT entry from a co-signer could make finalization discard a freshly created stateful SHRINCS signature and emit an unspendable transaction, burning stateful signing budget."
    targets: ["PIN-R1-net-miniscript", "PIN-R1-net-wallet", "COD-net-miniscript-psbt-mr-witness"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# Empty proprietary PSBT signatures break `MuxLeaf` and `MrLeaf` satisfaction and finalization

## Summary of the bug

In `PIN-R1-net-miniscript` (`shrincsnet/rust-miniscript-dev` at `5365f5e14b8cd98ed564e226441faf93ed03565c`), both `0xc2` CHECKSIGMUX leaves (`src/descriptor/mux.rs`) and P2MR `0xc2`/`0xc4` leaves (`src/descriptor/mr.rs`) store non-BIP-340 signatures as raw `Vec<u8>` values in PSBT proprietary input fields (`src/psbt/mod.rs` `L272–288`). Unlike BIP 340 signatures stored in `tap_script_sigs`—which are parsed into `bitcoin::taproot::Signature` and cannot be empty—a proprietary PSBT value may legitimately be serialized with length `0`.

Neither `PsbtInputSatisfier` nor `MuxLeaf::satisfy` (`mux.rs` `L389–422`) nor `MrLeaf::satisfy` (`mr.rs` `L624–656`) filters out empty signature vectors (`sig.is_empty()`), even though both functions state in their own inline comments (`mux.rs` `L402`, `mr.rs` `L636`) that an empty witness item means the key does **not** sign. Because both methods select the **`k` smallest** available signatures by ascending byte length, a 0-byte proprietary entry has length `0`, strictly beating every genuine signature (64–65 bytes for BIP 340, 132–197 bytes for P-521/hybrid ECC, 549–5974 bytes for SHRINCS/hybrid PQC).

---

## Step-by-step failure trace

1. **Unfiltered proprietary lookup (`src/psbt/mod.rs` `L272–288`):**
   - `lookup_shrincs_sig` returns `.get(&pk.psbt_sig_key(lh)).cloned()` directly.
   - `lookup_mr_sig` returns `.get(&key.psbt_sig_key(lh)).cloned()` directly.
   - When the proprietary map contains an empty value `[]`, both return `Some(vec![])`.
2. **Threshold satisfaction and active eviction of valid signatures (`src/descriptor/mux.rs` `L403–421`, `src/descriptor/mr.rs` `L637–655`):**
   - Both functions collect `(sig.len(), i)` for every `Some(sig)` without checking `!sig.is_empty()`.
   - In a single-key leaf (`pk_mux(shrincs(S))` or `pk_mr(K)`), `available.len() == 1 >= 1`, so `satisfy` returns `Some(vec![vec![]])`.
   - In a threshold leaf (`multi_mux(k, ...)` or `multi_mr(k, ...)`), `available.sort_unstable()` places every `(0, empty_idx)` entry *first*, ahead of every genuine signature. `available.drain(k..)` then zeroes out genuine signatures (`sigs[valid_idx] = None`), replacing a validly signed threshold with an empty-signature witness. For example, in `multi_mr(1, pk1, pk2)` where `pk1` has a valid 549-byte SHRINCS signature and `pk2` has a 0-byte proprietary entry, `available` sorts `[(0, 1), (549, 0)]`, drains `(549, 0)`, clears `sigs[0]`, and returns `[vec![], vec![]]`—two empty items.
3. **Cross-leaf hijacking (`src/descriptor/tr.rs` `L525–574`, `src/descriptor/mr.rs` `L1055–1070`, `src/psbt/finalizer.rs` `L67–86`, `L372–407`):**
   - `Tr::pick_satisfaction`, `construct_tap_witness`, `Mr::get_satisfaction`, and `construct_mr_witness` all pick the satisfying leaf with the minimum `witness_size`.
   - A 0-byte proprietary entry on a `0xc2` leaf produces a minimal witness (e.g. `1 + 1 + 51 + 1 + 33 = 87` bytes for a depth-1 `pk_mr(shrincs(S))`), which is strictly smaller than a valid `0xc4` P-521 spend (`~237` bytes), a valid `0xc0` tapscript spend (`~135` bytes), or a valid `0xc2` SHRINCS spend (`~638+` bytes). Finalization therefore discards the valid sibling leaf and chooses the broken empty-signature leaf.
4. **Silent bypass of `interpreter_inp_check` and destructive finalization (`src/psbt/finalizer.rs` `L430–467`, `L570–605`):**
   - `interpreter_inp_check` short-circuits for both `mr()` outputs (`mr_spend_commitment_check`, `L411–428`, `L445–454`) and `0xc2` `tr()` spends (`mux_spend_commitment_check`, `L347–367`, `L456–467`), verifying only the Merkle/Taproot control-block commitment and returning `Ok(())` without checking that signatures are non-empty.
   - `finalize_input` (`L588–602`) then moves out the original PSBT input via `mem::take`, erasing all valid partial signatures from `proprietary` and `tap_script_sigs` and writing the consensus-invalid empty witness into `final_script_witness`.

---

## Local regtest confirmation of consensus rejection

On a local regtest node built from source at `PIN-R1-net-node` (`shrincsnet/bitcoin-dev` `d8b78453361927175ce9c3c4465bd9294659f26a`, `-regtest -testactivationheight=p2mr@5 -acceptnonstdtxn=0`), we funded two identical 2-leaf P2MR outputs whose `0xc2` leaf is `multi_mr(1, shrincs(pk1), shrincs(pk2))` (`<0x01||pk1> OP_CHECKSIG <0x01||pk2> OP_CHECKSIGADD OP_1 OP_NUMEQUAL`):

- **Broken witness emitted by `MrLeaf::satisfy` (`[b"", b"", script, control_block]`):** input `0` of txid `56190cd2398634264a83d8137bee9eccf47fe92ec0399a103d455953936546bb` (wtxid `2f32e00b09319e610bba5401af18454532b91e178d3e32d17ba628e6ea1e7789`, 142 witness bytes) is **rejected** by both `sendrawtransaction` (`-26`) and `generateblock` (`-25`) with `Script evaluated without error but finished with a false/empty top stack element` (`EvalChecksigP2MR` `L422`, `L437–440` pushes false/0 for both empty signatures, so `0 1 OP_NUMEQUAL` evaluates to false).
- **Control witness with `pk1`'s valid signature (`[b"", sig_pk1, script, control_block]`):** input `0` of txid `6d07cde647a7cb5dd9e038f146aec25c9be6bd09caf18e4612f1a0d73059f3e0` (709 witness bytes) is **accepted** by `sendrawtransaction` and mined in block `469f21530e1589e8a03f252754e56efb1cedf36feb36080a10ad600015338382` (height `119`).

---

## Suggested fix

1. Filter out empty slices (and optionally oversized slices above `6000` bytes for `0xc2` or `197` bytes for `0xc4`) in `MuxLeaf::satisfy` (`mux.rs` `L403–407`), `MrLeaf::satisfy` (`mr.rs` `L637–641`), and `PsbtInputSatisfier::lookup_shrincs_sig` / `lookup_mr_sig` (`src/psbt/mod.rs` `L272–288`), returning `None` for any `sig.is_empty()`.
2. For `0xc2` leaves, additionally validate minimum signature byte length per key type (and non-zero trailing `hash_type` byte per `FND-000250`) before treating a proprietary entry as an available signature.

## Attribution

- `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`, https://github.com/shrincsnet/rust-miniscript-dev/tree/5365f5e14b8cd98ed564e226441faf93ed03565c, dedicated to the public domain under CC0-1.0. Not copied into this repository.
- `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a, licensed under the MIT License (first party, ADR 0023).
