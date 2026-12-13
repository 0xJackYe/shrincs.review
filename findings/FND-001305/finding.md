---
id: "FND-001305"
type: "finding"
title: "P2MR PSBT finalizer accepts malformed 0xc2/0xc4 signatures and strips valid entries"
summary: "In rust-miniscript-dev (PIN-R1-net-miniscript), lookup_mr_sig, MrLeaf::satisfy, construct_mr_witness, and mr_spend_commitment_check skip framing, length, and sighash checks on non-empty P2MR signatures, so Psbt::finalize_mut and extract accept invalid sigs and wipe input.proprietary."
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
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "370-455"
    symbol: "construct_mr_witness; mr_spend_commitment_check; interpreter_inp_check"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L370-L455"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "528-605"
    symbol: "finalize_input_helper; finalize_input"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L528-L605"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "24-65"
    symbol: "module documentation (P2MR signature layouts and non-zero sighash rule)"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L24-L65"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "621-656"
    symbol: "MrLeaf::satisfy"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L621-L656"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "283-288"
    symbol: "PsbtInputSatisfier::lookup_mr_sig"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L283-L288"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "398-440"
    symbol: "sanity_check"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L398-L440"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "714-735"
    symbol: "PsbtExt::extract"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L714-L735"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "1884-1951"
    symbol: "IsShrincsSignatureSize; GenericTransactionSignatureChecker::CheckP2MRSignature"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1884-L1951"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2093-2097"
    symbol: "ExecuteWitnessScript (MaxScriptElementSize check)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2093-L2097"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "101-161"
    symbol: "PQC leaf 0xc2 and ECC leaf 0xc4 signature rules"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L101-L161"
links:
  - type: "about"
    target: "PIN-R1-net-miniscript"
  - type: "about"
    target: "COD-net-miniscript-psbt-mr-witness"
  - type: "about"
    target: "COD-net-miniscript-psbt-signatures"
  - type: "about"
    target: "COD-net-miniscript-mr-leaf"
  - type: "about"
    target: "SPC-net-node-p2mr-pqc-leaf"
  - type: "cites"
    target: "PIN-R1-net-node"
  - type: "cites"
    target: "FND-000250"
  - type: "cites"
    target: "FND-000539"
  - type: "cites"
    target: "FND-000687"
finding_type: "impl-bug"
claim: "Under the condition that a P2MR PSBT input stores a non-empty proprietary signature entry under prefix 'p2mr', subtype 0x01 with an invalid trailing sighash byte (0x00 SIGHASH_DEFAULT, 0x04, 0x80, or 0xff on a 0xc2 key, or an explicit 0x00 on a 133- or 197-byte 0xc4 signature) or an invalid byte length (truncated/missing hybrid secp256k1 or P-521 prefix, missing mandatory 0xc2 sighash byte, SHRINCS component length in the invalid 4620..5776 gap, or exceeding the 6000-byte 0xc2 / 520-byte 0xc4 stack element limit), rust-miniscript-dev at PIN-R1-net-miniscript (commit 5365f5e14b8cd98ed564e226441faf93ed03565c) accepts the entry in lookup_mr_sig (src/psbt/mod.rs L283-288) and MrLeaf::satisfy (src/descriptor/mr.rs L624-656), prefers shorter malformed entries over valid signatures within multi_mr leaves and across sibling leaves in construct_mr_witness (src/psbt/finalizer.rs L372-407), passes interpreter_inp_check via mr_spend_commitment_check (L411-455), returns Ok from Psbt::finalize_mut and Psbt::extract while destructively wiping input.proprietary via mem::take in finalize_input (L588-602), and emits a witness that PIN-R1-net-node unconditionally rejects under both mempool and block consensus rules, contrary to the P2MR signature framing rules documented in doc/p2mr-pqc.md (L101-161) and src/descriptor/mr.rs (L24-30, L64)."
targets: ["COD-net-miniscript-psbt-mr-witness", "COD-net-miniscript-psbt-signatures", "COD-net-miniscript-mr-leaf", "SPC-net-node-p2mr-pqc-leaf", "PIN-R1-net-miniscript"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'). No cryptographic unforgeability or key-secrecy break occurs, and no permanent fund loss occurs because PIN-R1-net-node rejects every malformed witness at consensus (SCRIPT_ERR_SCHNORR_SIG_HASHTYPE, SCRIPT_ERR_P2MR_SIG_SIZE, or SCRIPT_ERR_PUSH_SIZE), leaving the UTXO spendable from a rebuilt PSBT. Unlike FND-000539 (medium, permanent fund burn on bad receive addresses), the impact here is operational: a malformed non-empty signature causes Psbt::finalize_mut and Psbt::extract to report Ok, discard valid partial signatures in input.proprietary, and—when shorter than valid signatures—hijack leaf or threshold selection in multi-leaf or multi_mr workflows, which can force stateful SHRINCS cosigners to consume an additional irreversible signing counter. Not informational: the finalizer actively destroys valid sibling/cosigner signatures while reporting success."
assumptions:
  - "A P2MR PSBT input receives a non-empty proprietary signature entry under prefix 'p2mr', subtype 0x01 whose length or trailing sighash byte violates the consensus framing rules for its MrKey variant, either from a buggy signer, a misconfigured sighash convention (such as 0x00 SIGHASH_DEFAULT on 0xc2), or a malicious cosigner/relay in a multi-party PSBT workflow."
  - "The caller finalizes the PSBT using rust-miniscript-dev's PsbtExt::finalize_mut / finalize / finalize_inp_mut (src/psbt/finalizer.rs) without cloning the pre-finalization proprietary map or running an independent verifier before discarding partial signatures."
evidence: "Static audit of PIN-R1-net-miniscript (commit 5365f5e14b8cd98ed564e226441faf93ed03565c: src/psbt/mod.rs L283-288, L398-440, L714-735; src/descriptor/mr.rs L24-65, L115-125, L621-656; src/psbt/finalizer.rs L370-455, L528-605) paired with live end-to-end execution of unmodified miniscript v12.3.8 (Psbt::finalize_mut + Psbt::extract) against a local regtest node built from PIN-R1-net-node (commit d8b78453361927175ce9c3c4465bd9294659f26a, -regtest -testactivationheight=p2mr@5 -acceptnonstdtxn=0). Across 20 malformed non-empty test cases spanning 0x07, 0x03, and 98-byte 0xc4 keys (trailing 0x00/0x04/0x80/0xff sighash, PSBT sighash_type=All mismatch, 1B/64B/196B/549B/744B/696B truncated or missing components, 4817B SHRINCS dead-zone length 4620, 6001B and 521B push-size overflows, cross-leaf 64B hijack over a valid 196B 0xc4 signature, and within-leaf multi_mr 64B eviction of a valid 745B 0x07 signature), Psbt::finalize_mut returned Ok(()), reduced input.proprietary from 3-4 entries to 0, and Psbt::extract returned Ok(tx); bitcoind rejected all 20 transactions under both testmempoolaccept and generateblock, while all 3 validly signed control transactions on the same descriptors and UTXOs were accepted and mined at heights 107, 108, and 109."
finder_confidence: 0.98
prior_art: "Checked upstream/main (1b2f43a): all five CON-prior-art-* nodes, merged findings FND-000250 (P2TR mux.rs and PIN-R1-csm SIGHASH_DEFAULT contradiction; its Not claimed section L198 assumed mr.rs already enforced non-zero trailing hash_type per L64), FND-000539 (off-curve P-521 keys in mr() parsing), FND-000687 (bdk-dev verify_mux_input accepting 65-byte BIP 340 sig ending 0x00), FND-000271 (ECC-only mr() trees), graveyard records GRV-000106 and GRV-000118, and open pull requests on shrincsnet/shrincs.review. Open PR 1937 (FND-001018, TASK-000303) specifically covers 0-byte empty proprietary PSBT signatures (where empty stack items trigger OP_CHECKSIG dissatisfaction and SCRIPT_ERR_EVAL_FALSE); this finding addresses the distinct defect that even after rejecting empty slices, finalizer.rs and mr.rs perform zero framing, length-window, stack-limit, or sighash-byte validation on non-empty P2MR signatures across 0xc2 (0x01/0x03/0x07) and 0xc4 (66B/98B) keys."
task: "TASK-003472"
lease: "LSE-002162"
follow_ups:
  - title: "Does PsbtExt::extract reject TapSighashType::Default on P2MR inputs and does sighash_msg compute legacy hashes?"
    question: "In rust-miniscript-dev src/psbt/mod.rs, sanity_check (L409-414, called by PsbtExt::extract at L718) parses input.sighash_type via ecdsa_hash_ty() unconditionally, which fails on 0x00 (TapSighashType::Default, valid on 0xc4 P2MR ECC leaves), while PsbtExt::sighash_msg (L847-915) branches only on inp_spk.is_p2tr() and falls through to legacy_signature_hash for witness v2 P2MR outputs. Do both helpers mishandle P2MR inputs whenever input.sighash_type is Default or callers ask PsbtExt::sighash_msg for a P2MR digest?"
    why: "Callers setting PSBT input.sighash_type to TapSighashType::Default for a 0xc4 P2MR spend could be blocked from extracting a valid finalized transaction, and any external signer calling PsbtExt::sighash_msg on a P2MR input would sign a legacy digest instead of a BIP 342 P2MR sighash."
    targets: ["COD-net-miniscript-psbt-signatures", "COD-net-miniscript-psbt-mr-witness", "IMP-net-miniscript"]
    severity_guess: "medium"
    suggested_kind: "lead-research"
  - title: "Does bdk-dev Wallet::finalize_psbt strip P2MR proprietary signatures without invoking verify_finalized_psbt_input?"
    question: "In PIN-R1-net-wallet (bdk-dev src/wallet/mod.rs L1727-1760), Wallet::try_finalize_psbt_with delegates P2MR satisfaction to Descriptor::satisfy (Mr::get_satisfaction -> MrLeaf::satisfy) and immediately deletes all PSBT_P2MR_PREFIX proprietary entries without calling p2mr::verify_finalized_psbt_input. Do library callers of Wallet::finalize_psbt outside examples/p2mr_signet.rs silently strip valid partial signatures whenever a malformed non-empty P2MR proprietary entry is present?"
    why: "Even if rust-miniscript-dev's finalizer.rs is fixed, bdk-dev's wallet finalizer calls Mr::get_satisfaction directly rather than finalizer.rs, so any framing validation added only inside finalizer.rs would leave bdk-dev's own Wallet::finalize_psbt path unprotected."
    targets: ["COD-net-wallet-p2mr-witness", "COD-net-miniscript-psbt-mr-witness", "IMP-net-wallet"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# P2MR PSBT finalizer accepts malformed 0xc2/0xc4 signatures and strips valid entries

## Direct answer to `TASK-003472`

**Yes.** At `PIN-R1-net-miniscript` (`shrincsnet/rust-miniscript-dev` commit `5365f5e14b8cd98ed564e226441faf93ed03565c`), `PsbtExt::finalize_mut` (as well as `finalize`, `finalize_inp_mut`, `finalize_mall_mut`, `PsbtExt::extract`, and `finalizer::interpreter_check`) **accepts, finalizes, and extracts P2MR witnesses carrying non-empty `0xc2` (`0x01`/`0x03`/`0x07`) and `0xc4` (`66B`/`98B`) signatures with forbidden or undefined trailing sighash bytes or invalid byte lengths**, returns `Ok`, and **destructively wipes `input.proprietary`** via `mem::take`. Furthermore, because witness selection minimizes byte length both within a `multi_mr` leaf and across sibling leaves, a shorter malformed non-empty signature (for example a 1-byte placeholder or a 64-byte secp256k1-only stub) actively evicts valid signatures and hijacks leaf selection before the proprietary map is erased.

---

## 1. Root cause in `PIN-R1-net-miniscript`

The P2MR wire framing rules are explicitly documented in both `PIN-R1-net-node` (`doc/p2mr-pqc.md` `L101–161`, `src/script/interpreter.cpp` `L1884–1951`, `L2093–2097`) and `PIN-R1-net-miniscript` itself (`src/descriptor/mr.rs` `L24–30`, `L64`, `L115–125`):

| `MrKey` variant | Leaf | Valid witness signature sizes (bytes) | Trailing `hash_type` rule | Max stack item |
|:--|:--|:--|:--|:--|
| `Shrincs` (`0x01`) | `0xc2` | `549..=4620` or `5778` | Mandatory; `{0x01..=0x03, 0x81..=0x83}` (`!= 0x00`) | `6000` |
| `Hybrid` (`0x03`) | `0xc2` | `681..=4752` or `5910` | Mandatory; `{0x01..=0x03, 0x81..=0x83}` (`!= 0x00`) | `6000` |
| `HybridSecp256k1` (`0x07`) | `0xc2` | `745..=4816` or `5974` | Mandatory; `{0x01..=0x03, 0x81..=0x83}` (`!= 0x00`) | `6000` |
| `P521` (`66B`) | `0xc4` | `132` or `133` | Optional; if `133` B, `{0x01..=0x03, 0x81..=0x83}` (`!= 0x00`) | `520` |
| `P521Secp256k1` (`98B`) | `0xc4` | `196` or `197` | Optional; if `197` B, `{0x01..=0x03, 0x81..=0x83}` (`!= 0x00`) | `520` |

Unlike Taproot (`bitcoin::taproot::Signature` in `tap_script_sigs`, which enforces 64/65-byte length and parses `TapSighashType`) and ECDSA (`bitcoin::ecdsa::Signature` in `partial_sigs`, checked against `input.sighash_type` in `sanity_check` at `src/psbt/mod.rs` `L407–436`), P2MR signatures travel as raw untyped `Vec<u8>` values in `input.proprietary` under prefix `b"p2mr"`, subtype `0x01`. Four consecutive stages fail to check any of these framing invariants:

1. **Untyped lookup (`src/psbt/mod.rs` `L283–288`):** `PsbtInputSatisfier::lookup_mr_sig` fetches the value from `input.proprietary.get(&key.psbt_sig_key(lh)).cloned()` and returns it verbatim without checking byte length, trailing hash-type byte, or `input.sighash_type`.
2. **Unvalidated shortest-`k` selection (`src/descriptor/mr.rs` `L624–656`):** `MrLeaf::satisfy` collects `(sig.len(), i)` for every `Some(sig)` without validating the slice against `self.keys[i]`, sorts ascending by byte length (`available.sort_unstable()`), and drops every signature ranked past `k`. Any non-empty malformed entry shorter than a valid `0x07` (`745..5974` B), `0x03` (`681..5910` B), `0x01` (`549..5778` B), or `0xc4` (`132..197` B) signature is therefore ranked **ahead** of valid cosigner signatures and evicts them from the `multi_mr` witness.
3. **Unvalidated smallest-leaf selection (`src/psbt/finalizer.rs` `L372–407`):** `construct_mr_witness` iterates over every committed `PSBT_P2MR_LEAF_SCRIPT_SUBTYPE` leaf in `input.proprietary`, calls `leaf.satisfy(sat)`, appends `script` and `control_block`, and keeps whichever leaf has the smallest `witness_size(&wit)`. A leaf carrying a truncated signature (for example a 64-byte secp256k1-only stub on a `0x07` leaf: `1 + 1 + 64 + 1 + 150 + 1 + 33 = 251` witness bytes) beats a sibling leaf carrying a valid 196-byte `0xc4` hybrid signature (`1 + 1 + 196 + 1 + 101 + 1 + 33 = 334` witness bytes) or a valid `0xc2` signature (`>= 638` bytes).
4. **Commitment-only post-check and destructive map erasure (`src/psbt/finalizer.rs` `L411–455`, `L562–605`; `src/psbt/mod.rs` `L714–735`):**
   - `finalize_input_helper` calls `interpreter_inp_check` (`L565`), which short-circuits for any P2MR output with an empty `scriptSig` into `mr_spend_commitment_check` (`L411–428`, `L444–455`). That helper verifies only `is_p2mr(spk)` and `verify_p2mr_commitment(spk, script, control_block).is_some()`. It checks neither witness element sizes (`6000` / `520`), nor key-type signature length bounds, nor mandatory non-zero sighash bytes, nor `SIGHASH_SINGLE` output-index bounds, nor `input.sighash_type` consistency.
   - Notably, the comment at `src/psbt/finalizer.rs` `L443` states that P2MR keys are not secp256k1 keys at all, which is outdated for `0x07` (`HybridSecp256k1`) and 98-byte `0xc4` (`P521Secp256k1`) keys: `interpreter_inp_check` already receives `secp: &Secp256k1<C>`, `utxos`, `index`, and `psbt.unsigned_tx`, so even cryptographic verification of the leading 64-byte BIP 340 component is available locally without adding SHRINCS or P-521 dependencies.
   - Once `interpreter_inp_check` returns `Ok(())`, `finalize_input` (`L588–602`) calls `mem::take(&mut psbt.inputs[index])` and copies back only `non_witness_utxo`, `witness_utxo`, `final_script_sig`, and `final_script_witness`, irreversibly discarding `input.proprietary` (all valid sibling/cosigner signatures and all P2MR leaf scripts).
   - Subsequent calls to `Psbt::extract(&secp)` (`src/psbt/mod.rs` `L714–735`) and `finalizer::interpreter_check(&psbt, &secp)` (`src/psbt/finalizer.rs` `L324–343`) invoke the same `interpreter_inp_check` short-circuit and return `Ok(tx)` / `Ok(())`.

Note on scope distinction: open pull request 1937 (`FND-001018`, `TASK-000303`) specifically covers **empty (0-byte)** proprietary signature values, which Bitcoin Script treats as non-signing placeholders (`SCRIPT_ERR_EVAL_FALSE` before `CheckP2MRSignature`). Every test case below uses **non-empty** signatures that would remain accepted even if empty slices were filtered out. `FND-000250` covered P2TR `mux.rs` (`PIN-R1-csm` discrepancy) and assumed in its `Not claimed` section (`L198`) that `mr.rs` enforced its documented non-zero trailing `hash_type` rule (`mr.rs` `L64`); this finding demonstrates that `mr.rs` and `finalizer.rs` do not enforce it.

---

## 2. Live reproduction on `PIN-R1-net-miniscript` and local regtest `PIN-R1-net-node`

### Test environment and setup

- **Miniscript library:** `PIN-R1-net-miniscript` (`shrincsnet/rust-miniscript-dev` commit `5365f5e14b8cd98ed564e226441faf93ed03565c`), unmodified `miniscript v12.3.8`, invoking `PsbtInputExt::update_with_descriptor_unchecked`, `PsbtExt::finalize_mut(&secp)`, and `PsbtExt::extract(&secp)`.
- **Regtest node:** `PIN-R1-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`) started with `-regtest -testactivationheight=p2mr@5 -acceptnonstdtxn=0`. After mining 105 blocks (tip `60053b0e1a91336b7ed5db48d53f7420d0319d97657bbbc1b23d0cb13f5f8a4b`), `getdeploymentinfo` confirmed `p2mr` active at height 5.
- **Funded P2MR outputs** (confirmed in block `162ea100c3309735905e4fa8a0fc00fcd6cc953b40ebfa1716193b7cfbd2c8b8`, height `106`), constructed with deterministic keys (`SHRINCS` depth 4, valid on-curve `P-521` and `secp256k1` keys via `test_framework/p2mr.py`):
  - **Descriptor 1 (`bcrt1zzs58cq33x6yc2fzffemyh7wq75u0egx7vkercxkgq8nyfrph62rq3d2f4c`):** `mr({pk_mr(hybrid(S1,P1,X1)),pk_mr(p521(P4,X4))})` — funded at `668fa1bcfa7af21d0f0d2a7080075a89550052f91c6e904698f74b20e90957ff:0` (`1.0` BTC, spend txid `11de63b7287c22c74dce4ab9ac96b6b528a8cd47defe50129ecd7050c01e2e96`, input `0`) and `f7be305fe70900f8205cd9214e79c243566e7f79c864f0c9e8b3d8efd52609b7:1` (`1.0` BTC, control 1b spend txid `02f1f6242e5d39267364558e288412c03a8faf24c74435337377c14f7a4583c3`, input `0`).
  - **Descriptor 2 (`bcrt1zqta0r4agwyxncdfyauv0cvxdl2e2yqlvqscr6g6sn8muslxr5tgqawd57e`):** `mr({multi_mr(1,hybrid(S1,P1,X1),hybrid(S2,P2,X2)),pk_mr(hybrid(S3,P3))})` — funded at `349ca2a19f0438d04accbf8710ae01fffc3b9d3b515086faee61a8f56851a0b9:0` (`1.0` BTC, spend txid `f8ada46f50eed6ecde7d81636eb1e5f8123bd51f46f1f4a5cd9ad945ea9dbea6`, input `0`).

### Results matrix

In every single malformed case below, `rust-miniscript-dev`'s `Psbt::finalize_mut(&secp)` returned `Ok(())`, wiped `input.proprietary` to `0` entries, and `Psbt::extract(&secp)` returned `Ok(tx)`. Every emitted transaction was then rejected by `bitcoind` under both `testmempoolaccept` and `generateblock` (error `-25`, `TestBlockValidity failed`), while all three validly signed controls mined cleanly:

| Case | Key / scenario | Proprietary entries (before -> after) | Emitted witness item lengths | `wtxid` (prefix) | Regtest block consensus error (`generateblock`) |
|:--|:--|:--|:--|:--|:--|
| `A1` | `0x07` signed over `0x00`, trailing `0x00` (`761` B) | `3 -> 0` | `[761, 150, 33]` | `b602fb44…` | `Invalid Schnorr signature hash type` |
| `A2` | `0x07` trailing undefined sighash `0x04` (`745` B) | `3 -> 0` | `[745, 150, 33]` | `fa95dc23…` | `Invalid Schnorr signature hash type` |
| `A3` | `0x07` trailing undefined sighash `0x80` (`745` B) | `3 -> 0` | `[745, 150, 33]` | `bbe1e12f…` | `Invalid Schnorr signature hash type` |
| `A4` | `0x07` trailing undefined sighash `0xff` (`745` B) | `3 -> 0` | `[745, 150, 33]` | `7621933b…` | `Invalid Schnorr signature hash type` |
| `A5` | `0x07` trailing `0x00` with `input.sighash_type = All` | `3 -> 0` | `[761, 150, 33]` | `b602fb44…` | `Invalid Schnorr signature hash type` |
| `B1` | `0x07` 1-byte stub `[0x01]` | `3 -> 0` | `[1, 150, 33]` | `1e411653…` | `Invalid signature size for the type of the public key` |
| `B2` | `0x07` 64-byte secp256k1-only stub | `3 -> 0` | `[64, 150, 33]` | `5a66007f…` | `Invalid signature size for the type of the public key` |
| `B3` | `0x07` 196-byte ECC-only stub (no SHRINCS/ht) | `3 -> 0` | `[196, 150, 33]` | `e52b6eca…` | `Invalid signature size for the type of the public key` |
| `B4` | `0x07` 549-byte `0x01`-sized SHRINCS+ht (no ECC) | `3 -> 0` | `[549, 150, 33]` | `a5a7dbfb…` | `Invalid signature size for the type of the public key` |
| `B5` | `0x07` 744-byte bare hybrid (missing trailing ht) | `3 -> 0` | `[744, 150, 33]` | `3ff0c4fe…` | `Invalid signature size for the type of the public key` |
| `B6` | `0x07` 4817-byte sig (SHRINCS `4620` B dead zone) | `3 -> 0` | `[4817, 150, 33]` | `add6ff4c…` | `Invalid signature size for the type of the public key` |
| `B7` | `0x07` 6001-byte sig (`> 6000` B `0xc2` limit) | `3 -> 0` | `[6001, 150, 33]` | `93c9b056…` | `Push value size limit exceeded` |
| `C1` | `0xc4` 98B hybrid, 197 B with explicit trailing `0x00` | `3 -> 0` | `[197, 101, 33]` | `099046be…` | `Invalid Schnorr signature hash type` |
| `C2` | `0xc4` 98B hybrid, truncated 195 B | `3 -> 0` | `[195, 101, 33]` | `52449852…` | `Invalid signature size for the type of the public key` |
| `C3` | `0xc4` 98B hybrid, oversized 198 B | `3 -> 0` | `[198, 101, 33]` | `ad918b8f…` | `Invalid signature size for the type of the public key` |
| `C4` | `0xc4` 98B hybrid, 521 B (`> 520` B `0xc4` limit) | `3 -> 0` | `[521, 101, 33]` | `61d5b369…` | `Push value size limit exceeded` |
| `E1` | `0x03` signed over `0x00`, trailing `0x00` (`681` B) | `3 -> 0` | `[681, 118, 33]` | `8337600d…` | `Invalid Schnorr signature hash type` |
| `E2` | `0x03` missing trailing ht (`696` B, SHRINCS counter 1) | `3 -> 0` | `[696, 118, 33]` | `2f731bfa…` | `Invalid Schnorr signature hash type` |
| `D1` | **Cross-leaf hijack:** valid 196B `0xc4` sig on leaf 1 + 64B stub on leaf 0 | `4 -> 0` | `[64, 150, 33]` | `5a66007f…` | `Invalid signature size for the type of the public key` (valid leaf 1 sig erased) |
| `D2` | **Within-leaf eviction:** `multi_mr(1, K1, K2)` valid 745B `0x07` sig for `K1` + 64B stub for `K2` | `4 -> 0` | `[64, 0, 302, 33]` | `f3dad7db…` | `Invalid signature size for the type of the public key` (valid `K1` sig evicted and erased) |

### Validly signed controls (mined on the same regtest chain)

- **Control 1a (valid `0x07` on Descriptor 1):** `Psbt::finalize_mut` + `extract` emitted `[745, 150, 33]` (`txid` `11de63b7287c22c74dce4ab9ac96b6b528a8cd47defe50129ecd7050c01e2e96`, `wtxid` `fa0bf1f1e5a8109c46c27559fd80dd08a643b11f2308c5f8922e47cad6f5d9e7`, input `0`), accepted by `sendrawtransaction` and mined in block `3bd45287f242b494a775074eb325b5365a05ba05e722e988d5f79535584d6e2b` at height `107`.
- **Control 1b (valid `0xc4` 98B on Descriptor 1, without `D1`'s 64-byte stub):** emitted `[196, 101, 33]` (`txid` `02f1f6242e5d39267364558e288412c03a8faf24c74435337377c14f7a4583c3`, `wtxid` `2b65ca6a630a443b379b46514c0262fc5e218ba109774db531ca0c53ae8c8e23`, input `0`), mined in block `1027ce444bd0d17893c341b119fcf5e187faf6e2a02807bfd90771d7f9618d8b` at height `108`.
- **Control 2 (valid `multi_mr(1, K1, K2)` on Descriptor 2, without `D2`'s 64-byte stub):** emitted `[0, 777, 302, 33]` (`txid` `f8ada46f50eed6ecde7d81636eb1e5f8123bd51f46f1f4a5cd9ad945ea9dbea6`, `wtxid` `e6da21b292812d3b4c978855dbf38757f7fc3b0471a33a3b100f768b3a691bfc`, input `0`), mined in block `26d02fcf03799939111e63932d36d8204d4ad3400bac077d4a524ffeb3517b54` at height `109`.

Note that in `C3` (`198` B) and `C4` (`521` B), `testmempoolaccept` rejected earlier at relay standardness (`bad-witness-nonstandard`, since `0xc4` standardness caps stack items at `197` bytes) while `generateblock` confirmed consensus failure (`Invalid signature size for the type of the public key` and `Push value size limit exceeded`).

---

## 3. Suggested fix

1. **Add per-key framing validation on `MrKey` (`src/descriptor/mr.rs`):** Add a pure framing validator `MrKey::is_valid_sig_encoding(&self, sig: &[u8]) -> bool` (requiring no new cryptographic dependencies) that checks:
   - For `0xc2` (`Shrincs`, `Hybrid`, `HybridSecp256k1`): non-empty, `sig.len() <= P2MR_PQC_MAX_STACK_ELEMENT_SIZE` (`6000`), trailing byte in `{0x01, 0x02, 0x03, 0x81, 0x82, 0x83}` (`!= 0x00`), and remaining byte length minus the fixed ECC prefix (`0`, `132`, or `196`) lies in `(548..=4619)` or equals `5777`.
   - For `0xc4` (`P521`, `P521Secp256k1`): length equals `base` (`132` or `196`) or `base + 1`, and if `base + 1` the trailing byte is in `{0x01, 0x02, 0x03, 0x81, 0x82, 0x83}` (`!= 0x00`).
2. **Filter invalid entries in `MrLeaf::satisfy` (`src/descriptor/mr.rs` `L624–656`) and `PsbtInputSatisfier::lookup_mr_sig` (`src/psbt/mod.rs` `L283–288`):** Ignore any proprietary entry that fails `key.is_valid_sig_encoding(sig)` (and reject entries whose trailing sighash contradicts `input.sighash_type`, or whose `SIGHASH_SINGLE` flag targets an out-of-range output index) before ranking by length, so malformed entries can neither satisfy a leaf nor evict valid signatures.
3. **Harden `mr_spend_commitment_check` / `interpreter_inp_check` (`src/psbt/finalizer.rs` `L411–455`):** Parse the leaf script via `MrLeaf::parse_script(script, version)`, verify witness stack item count equals `leaf.keys().len()`, verify every non-empty signature item passes `key.is_valid_sig_encoding` and satisfies the threshold `k`, and for `HybridSecp256k1` (`0x07`) and `P521Secp256k1` (`98B`) keys verify the leading 64-byte BIP 340 signature with the already-supplied `secp` context against the BIP 342 P2MR sighash.

## Attribution

- `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`, https://github.com/shrincsnet/rust-miniscript-dev/tree/5365f5e14b8cd98ed564e226441faf93ed03565c, dedicated to the public domain under CC0-1.0. Not copied into this repository.
- `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a, licensed under the MIT License (first party, ADR 0023).
