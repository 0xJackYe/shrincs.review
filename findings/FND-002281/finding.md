---
id: "FND-002281"
type: "finding"
title: "bdk-dev psbt_prevouts requires every input's UTXO under SIGHASH_ANYONECANPAY, rejecting valid multi-party PSBTs across all P2MR and 0xc2 mux signers and verifiers"
summary: "Answer to TASK-003362: mux_sighash fails cleanly with Unsignable on out-of-range SIGHASH_SINGLE and matches bitcoin-dev (70/70 vectors + regtest), but psbt_prevouts and all six PSBT callers force Prevouts::All under ANYONECANPAY, rejecting valid multi-party PSBTs where another input omits its UTXO."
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
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/sighash.rs"
    blob: "7ae0056f1f21b005f37f6477382342f3b8c001c3"
    lines: "40-122"
    symbol: "mux_sighash; psbt_prevouts; psbt_sighash_type"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/sighash.rs#L40-L122"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "275-363"
    symbol: "ShrincsSigner::sign_psbt; ShrincsSigner::sign_psbt_input"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L275-L363"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "396-472"
    symbol: "sign_mux_schnorr"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L396-L472"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/verify.rs"
    blob: "65cf6b778df5f0a9b7d2ba64efe7195a052230d5"
    lines: "252-265"
    symbol: "verify_finalized_psbt_input"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/verify.rs#L252-L265"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "173-191"
    symbol: "p2mr_sighash"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L173-L191"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "314-474"
    symbol: "sign_p521; pqc_sighash_type; sign_pqc"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L314-L474"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "799-818"
    symbol: "verify_finalized_psbt_input"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L799-L818"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "1598-1697"
    symbol: "SignatureHashSchnorr"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1598-L1697"
links:
  - type: "about"
    target: "COD-net-wallet-sighash"
  - type: "about"
    target: "COD-net-wallet-psbt"
  - type: "about"
    target: "COD-net-node-p2mr-sighash"
  - type: "about"
    target: "PIN-R1-net-wallet"
  - type: "about"
    target: "PIN-R1-net-node"
finding_type: "impl-bug"
claim: "Under the condition that a multi-input PSBT has a P2MR or Taproot 0xc2 mux input at index i requesting SIGHASH_ANYONECANPAY (0x81, 0x82, or 0x83) with its own witness_utxo or non_witness_utxo populated, while another input j != i lacks both witness_utxo and non_witness_utxo (a standard collaborative, CoinJoin, swap, or crowdfunding PSBT layout), all six PSBT signing and verification entry points in bdk-dev at PIN-R1-net-wallet (p2mr::sign_p521, p2mr::sign_pqc, ShrincsSigner::sign_psbt_input/sign_psbt, sign_mux_schnorr, p2mr::verify_finalized_psbt_input, and shrincs::verify_finalized_psbt_input) fail with SighashError::MissingPrevout(j). This happens because psbt_prevouts (src/shrincs/sighash.rs L86-105) unconditionally collects every unsigned transaction input's prevout and every PSBT caller passes Prevouts::All, contrary to BIP 341 (which omits sha_prevouts, sha_amounts, sha_scriptpubkeys, and sha_sequences under SIGHASH_ANYONECANPAY and commits only to input i's prevout), contrary to bdk-dev's own mux_sighash/p2mr_sighash helpers (which already accept Prevouts::One), and contrary to rust-bitcoin 0.32.102's Psbt::sign/sighash_taproot (which branches on is_anyone_can_pay and signs input i via Prevouts::One on the exact same PSBT)."
targets: ["COD-net-wallet-sighash", "COD-net-wallet-psbt", "COD-net-node-p2mr-sighash"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' Requiring all prevouts under SIGHASH_ANYONECANPAY fails closed with SighashError::MissingPrevout(j) before any signature is created or any SHRINCS counter is consumed, so no forgery, key-secrecy break, counter reuse, or consensus split occurs. Its concrete impact is PSBT-layer interoperability failure: bdk-dev refuses valid multi-party ANYONECANPAY PSBTs that BIP 341 consensus and rust-bitcoin's own Psbt::sign accept. Not medium: there is no loss of security margin, no consensus validity disagreement between independent implementations (when all prevouts are present, bdk-dev and bitcoin-dev match byte-for-byte across all 70 differential vectors and live regtest), and no unguarded misuse hazard that produces an invalid or dangerous signature. Not informational: this is a concrete functional defect in six public PSBT APIs accompanied by an inaccurate doc comment at src/shrincs/sighash.rs L85."
assumptions:
  - "The PSBT has at least two inputs: input i belongs to the P2MR or Taproot 0xc2 mux signer/verifier, has its own witness_utxo or txid-matching non_witness_utxo, and requests SIGHASH_ALL|ANYONECANPAY (0x81), SIGHASH_NONE|ANYONECANPAY (0x82), or SIGHASH_SINGLE|ANYONECANPAY (0x83); at least one other input j != i has neither witness_utxo nor a valid non_witness_utxo populated."
  - "The caller uses bdk-dev's PSBT entry points (p2mr::sign_p521, p2mr::sign_pqc, ShrincsSigner::sign_psbt_input, ShrincsSigner::sign_psbt, sign_mux_schnorr, p2mr::verify_finalized_psbt_input, or shrincs::verify_finalized_psbt_input) at PIN-R1-net-wallet (commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab). Direct callers of mux_sighash or p2mr_sighash passing Prevouts::One(i, &txout) are unaffected."
  - "Consensus verification at PIN-R1-net-node (d8b78453361927175ce9c3c4465bd9294659f26a) always holds all spent outputs from the UTXO set, so the defect is confined to PSBT construction, signing, and PSBT-level verification in the wallet layer."
evidence: "Static inspection of PIN-R1-net-wallet (shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab) and PIN-R1-net-node (shrincsnet/bitcoin-dev commit d8b78453361927175ce9c3c4465bd9294659f26a), live Rust integration tests against bdk-dev (bitcoin 0.32.102, rust-miniscript-dev 5365f5e), a 70-vector Rust-vs-Python differential digest check against bitcoin-dev test_framework/p2mr.py, and live local regtest bitcoind tests (PIN-R1-net-node d8b78453361927175ce9c3c4465bd9294659f26a, -testactivationheight=p2mr@1, run 2026-12-13 UTC). (1) Code path: src/shrincs/sighash.rs (blob 7ae0056f) L85-105 psbt_prevouts iterates over all psbt.unsigned_tx.input entries and returns Err(SighashError::MissingPrevout(i)) if any input lacks witness_utxo and matching non_witness_utxo; all six PSBT entry points (src/p2mr/mod.rs L329, L417, L804; src/shrincs/signer.rs L312, L419; src/shrincs/verify.rs L257) call psbt_prevouts(psbt)? and pass Prevouts::All. By contrast, rust-bitcoin 0.32.102 src/psbt/mod.rs L590-602 checks is_anyone_can_pay and selects Prevouts::One(input_index, spend_utxo). (2) Rust reproduction: on a 2-input P2MR PSBT and 2-input 0xc2 mux PSBT where input 0 sets AllPlusAnyoneCanPay (0x81), NonePlusAnyoneCanPay (0x82), or SinglePlusAnyoneCanPay (0x83) with witness_utxo present and input 1 omits witness_utxo/non_witness_utxo, p2mr::sign_p521, p2mr::sign_pqc, ShrincsSigner::sign_psbt_input(0), sign_mux_schnorr, p2mr::verify_finalized_psbt_input(0), and shrincs::verify_finalized_psbt_input(0) all fail with MissingPrevout(1), whereas rust-bitcoin Psbt::sign signs input 0 on an equivalent 2-input Taproot PSBT. Direct mux_sighash/p2mr_sighash tests confirm Prevouts::One matches Prevouts::All byte-for-byte under 0x81/0x82/0x83, out-of-range SIGHASH_SINGLE (0x03) and SIGHASH_SINGLE|ANYONECANPAY (0x83) return Err(SighashError::Unsignable) without panicking, and all non-BIP-341 PsbtSighashType values (including 0x80 and 0x04..=0xFF) return InvalidSighashType. Multi-input partial counter burn test confirms sign_pqc consumes stateful counter 0 on input 0 before failing with Unsignable on out-of-range SIGHASH_SINGLE input 1 (3 counters consumed after adding output 1 and retrying). (3) Differential check: 70/70 digests matched byte-for-byte between bdk-dev mux_sighash and bitcoin-dev p2mr_sighash across 2 input indices x 5 MrKey key_versions (0x00, 0x06 in 0xc4; 0x01, 0x03, 0x07 in 0xc2) x 7 TapSighashTypes (0x00, 0x01, 0x02, 0x03, 0x81, 0x82, 0x83). (4) Live local regtest (PIN-R1-net-node d8b78453361927175ce9c3c4465bd9294659f26a): 2-input spends where input 0 was signed under ANYONECANPAY before input 1 was appended were accepted and mined — PQC 0x81 txid 172ec3148590d1b0368f2481c9d04bc3c1b6fe6c7c7a83378941fd3305ab6853 input 0 (block 113, hash 1355aebef33209c67f89139e4a1405e479e81b125478effcbc70437382debd47), PQC 0x82 txid 12fcc04893deca0ec4ea94e15af54ddab2c4e781f68cd0cd8b23d3d68493a3e1 input 0 (block 116, hash 5b7cafaf005fa477b23b31a3066db97d209938e1028a44c34b6a5dcaa1cd4237), PQC 0x83 txid 85f0c54dee79e5ce6c61751cc415b17f664c5cae8853873dc38974eca258db20 input 0 (block 119, hash 3ce3465ffba7f8149897022608b5cc804b0bba85f61b6b92b7f0f68c7d20f709), ECC 0x03 txid c1355d995bf359d11fc1f8d8a5050643cbf2f7be43e0ee722948bdeadc89b2c6 input 0 (block 122, hash 7c195322a3650e49373c8e1c4bf9b23b405a071861cff8b3af1a734a2cb1a04e); out-of-range SIGHASH_SINGLE (0x03, 0x83) at input 1 with 1 output and invalid hashtypes (0x80, 0x04) were all rejected by testmempoolaccept with 'mempool-script-verify-flag-failed (Invalid Schnorr signature hash type)'."
finder_confidence: 0.95
prior_art: "Checked all findings/, graveyard/, findings/coverage/, CON-prior-art-* nodes, and open PRs on shrincsnet/shrincs.review at commit 3568f1b (2026-12-13). FND-000186 covers single-call stateful counter exhaustion via fabricated PSBT prevouts. FND-000250 and FND-000687 cover 0xc2 SIGHASH_DEFAULT (0x00) encoding and 65-byte verification. FND-001305 and FND-001343 cover rust-miniscript-dev PSBT finalization skipping signature framing and PSBT_IN_SIGHASH_TYPE checks. Open PR #2434 (FND-001523) covers the absence of a wallet policy guard refusing non-SIGHASH_ALL signing requests. GRV-000443 proves mux_sighash's data[len-5] key_version patch holds across all 7 TapSighashTypes. GRV-000523 confirms epoch, ext_flag, key_version, and codesep_pos alignment between bdk-dev and bitcoin-dev. Open PR #2207 (TASK-003364) checks sign_pqc's Default-to-All mapping on hybrid leaves. COV-LSE-000215 noted out-of-range SIGHASH_SINGLE and ANYONECANPAY with extra inputs as a test gap. None of the five CON-prior-art-* nodes or any prior finding/graveyard record covers psbt_prevouts forcing Prevouts::All under SIGHASH_ANYONECANPAY across bdk-dev's six PSBT entry points."
task: "TASK-003362"
lease: "LSE-003133"
follow_ups:
  - title: "Can Wallet::build_tx().sighash(Single) select more inputs than outputs, burning counters in sign_pqc?"
    question: "TxBuilder::sighash sets PSBT_IN_SIGHASH_TYPE identically on every selected input in src/wallet/mod.rs. If a caller sets TapSighashType::Single and coin selection picks more UTXOs than the transaction has outputs (e.g., 3 inputs and 2 outputs), does Wallet::build_tx().finish() succeed and hand sign_pqc a structurally unsignable PSBT that burns stateful SHRINCS counters on inputs 0..outputs.len()-1 before failing with SighashError::Unsignable?"
    why: "Because sign_pqc and ShrincsSigner::sign_psbt reserve stateful counters sequentially without pre-checking all inputs, any wallet-built PSBT with more inputs than outputs under SIGHASH_SINGLE would permanently waste compact SHRINCS signatures on an unsignable transaction."
    targets: ["COD-net-wallet-psbt", "PIN-R1-net-wallet"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does Wallet::finalize_psbt handle partial finalization of ANYONECANPAY P2MR PSBTs when counterparty inputs omit UTXOs?"
    question: "If bdk-dev's psbt_prevouts is fixed to allow Prevouts::One signing under SIGHASH_ANYONECANPAY when counterparty inputs lack witness_utxo/non_witness_utxo, does Wallet::finalize_psbt (and rust-miniscript-dev PsbtExt::finalize_mut) cleanly finalize only the owned P2MR input while leaving unpopulated counterparty inputs untouched, or does finalization abort or strip proprietary records?"
    why: "Multi-party ANYONECANPAY workflows (CoinJoin, crowdfunding, fee sponsorship) require both signing and per-input finalization/combination to tolerate incomplete counterparty inputs; a failure in finalization would still block collaborative P2MR PSBTs even after psbt_prevouts is fixed."
    targets: ["COD-net-wallet-psbt", "COD-net-miniscript-psbt-mr-witness"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# bdk-dev `psbt_prevouts` requires every input's UTXO under `SIGHASH_ANYONECANPAY`, rejecting valid multi-party PSBTs across all P2MR and `0xc2` mux signers and verifiers

## Direct answer to `TASK-003362`

`TASK-003362` asks how `src/shrincs/sighash.rs` (`PIN-R1-net-wallet`, commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`) behaves on:
1. `SIGHASH_ANYONECANPAY` (`0x81`, `0x82`, `0x83`) when other inputs' prevouts are absent from a PSBT, and
2. `SIGHASH_SINGLE` (`0x03`) or `SIGHASH_SINGLE|ANYONECANPAY` (`0x83`) when `input_index >= tx.output.len()`.

The audit reveals a **split result**—one confirmed PSBT-layer implementation bug and one clean consensus-aligned digest implementation (with a secondary multi-input counter-burn hazard in the PSBT signing loops):

| Layer / Operation | `SIGHASH_ANYONECANPAY` (`0x81`/`0x82`/`0x83`) with another input lacking UTXO | `SIGHASH_SINGLE` (`0x03`) & `SIGHASH_SINGLE\|ANYONECANPAY` (`0x83`) with `input_index >= tx.output.len()` |
|---|---|---|
| `mux_sighash` / `p2mr_sighash` (`sighash.rs:49-83`, `p2mr/mod.rs:175-191`) | **Works cleanly** when caller passes `Prevouts::One(i, &txout)`. Matches `Prevouts::All` and `bitcoin-dev` byte-for-byte (70/70 vectors). | **Fails cleanly** with `Err(SighashError::Unsignable)` via `rust-bitcoin` `TaprootError::SingleMissingOutput`. No panic, no legacy `uint256::ONE` digest. Matches BIP 341 and `bitcoin-dev`. |
| `psbt_prevouts` (`sighash.rs:86-105`) and all 6 PSBT signers/verifiers (`sign_p521`, `sign_pqc`, `ShrincsSigner::sign_psbt_input`, `sign_mux_schnorr`, `p2mr::verify_finalized_psbt_input`, `shrincs::verify_finalized_psbt_input`) | **DEFECT (`impl-bug`, low):** Unconditionally collects every input's UTXO and passes `Prevouts::All`, rejecting valid multi-party PSBTs with `Err(SighashError::MissingPrevout(j))`. `rust-bitcoin`'s `Psbt::sign` succeeds on input `i` of the exact same PSBT using `Prevouts::One`. | Single-input (`input_index = 0`, 0 outputs) fails cleanly with `Unsignable` before burning state. Multi-input (e.g., input 0 valid, input 1 `Single` with 1 output) permanently burns stateful SHRINCS counters on earlier inputs in `sign_pqc` and `ShrincsSigner::sign_psbt` before failing on input 1. |
| `bitcoin-dev` `SignatureHashSchnorr` (`interpreter.cpp:1598-1697`) | Omits `sha_prevouts`, `sha_amounts`, `sha_scriptpubkeys`, `sha_sequences`; commits only to `vin[in_pos]`, `spent_outputs[in_pos]`, `nSequence`. Verified live on regtest (2-input spends signed before input 1 was appended were mined). | Returns `false` (`interpreter.cpp:1677`) -> `SCRIPT_ERR_SCHNORR_SIG_HASHTYPE`. Verified live on regtest for `0x03`, `0x83`, and invalid bytes `0x80`, `0x04`. |

---

## 1. Confirmed defect: `psbt_prevouts` forces `Prevouts::All` under `SIGHASH_ANYONECANPAY`

### Root cause in `src/shrincs/sighash.rs`

In `shrincsnet/bdk-dev` (`88a2202a87c4cce92db474c5c0c4997ada2d4cab`), [`psbt_prevouts`](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/sighash.rs#L85-L105) carries the doc comment:

> The previous outputs of all inputs of a PSBT, which taproot signatures commit to.

Quoted from `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `src/shrincs/sighash.rs` line `85`, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab. Licence not asserted by GitHub. Not copied into this repository.

That premise is false whenever `SIGHASH_ANYONECANPAY` (`hash_type & 0x80 == 0x80`) is set. Under BIP 341 (`bip-0341.mediawiki` lines 106–119) and `bitcoin-dev`'s [`SignatureHashSchnorr`](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1649-L1670), when `input_type == SIGHASH_ANYONECANPAY`, the signature preimage omits `sha_prevouts`, `sha_amounts`, `sha_scriptpubkeys`, and `sha_sequences`, and commits exclusively to the spent input's own `outpoint`, `amount`, `scriptPubKey`, and `nSequence`.

Despite this, `psbt_prevouts(psbt)` (`src/shrincs/sighash.rs` lines 86–105) iterates over every `txin` in `psbt.unsigned_tx.input` and returns `Err(SighashError::MissingPrevout(i))` as soon as **any** input `i` lacks both `witness_utxo` and a txid-matching `non_witness_utxo`. All six PSBT entry points in `bdk-dev` call `psbt_prevouts(psbt)?` unconditionally and pass `&Prevouts::All(&prevouts)` to `mux_sighash` / `p2mr_sighash`:

1. [`p2mr::sign_p521`](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L329-L348) (`src/p2mr/mod.rs` L329, L343)
2. [`p2mr::sign_pqc`](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L417-L440) (`src/p2mr/mod.rs` L417, L435)
3. [`ShrincsSigner::sign_psbt_input`](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L312-L328) (and therefore `ShrincsSigner::sign_psbt`, `src/shrincs/signer.rs` L312, L324)
4. [`sign_mux_schnorr`](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L418-L458) (`src/shrincs/signer.rs` L419, L453)
5. [`p2mr::verify_finalized_psbt_input`](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L799-L818) (`src/p2mr/mod.rs` L804, delegating to `verify_p2mr_input` L744)
6. [`shrincs::verify_finalized_psbt_input`](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/verify.rs#L252-L265) (`src/shrincs/verify.rs` L257, delegating to `verify_mux_input` L174)

Even [`ShrincsSigner::sign_psbt_input(&mut psbt, 0, &secp)`](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L288-L328), which explicitly targets only input `0`, fails with `Err(SignError::Sighash(SighashError::MissingPrevout(1)))` if input `1` lacks UTXO data, even when input `0` requests `SIGHASH_SINGLE|ANYONECANPAY`!

### Contrast with `rust-bitcoin` and `bdk-dev`'s own digest helpers

`bdk-dev`'s own dependency `bitcoin 0.32.102` handles this properly in `Psbt::sighash_taproot` (`src/psbt/mod.rs` L590–602):
- It checks `let is_anyone_can_pay = PsbtSighashType::from(hash_ty).to_u32() & 0x80 != 0;`.
- When `is_anyone_can_pay` is true, it builds `Prevouts::One(input_index, spend_utxos[input_index]?)` and succeeds even when other PSBT inputs have neither `witness_utxo` nor `non_witness_utxo`.
- Only when `is_anyone_can_pay` is false does it require all inputs' UTXOs and build `Prevouts::All`.

Moreover, `bdk-dev`'s own [`mux_sighash`](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/sighash.rs#L49-L83) and [`p2mr_sighash`](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L175-L191) already accept a generic `&Prevouts<T>` parameter and work out of the box with `Prevouts::One(input_index, &txout)`. The restriction is introduced solely by `psbt_prevouts` and its six PSBT call sites.

Note that in `p2mr::verify_finalized_psbt_input` and `shrincs::verify_finalized_psbt_input`, the sighash type of each witness signature is carried inside the witness item itself (and `multi_mr` / `multi_mux` leaves may contain signatures with different sighash types), so a PSBT verifier only needs input `input_index`'s prevout when every non-empty witness signature in that input sets `ANYONECANPAY`, and all prevouts otherwise.

---

## 2. Behaviour on out-of-range `SIGHASH_SINGLE`, invalid sighash bytes, and multi-input counter burn

### Digest layer (`mux_sighash` / `p2mr_sighash`): consensus-aligned, fail-closed

1. **Out-of-range `SIGHASH_SINGLE` (`0x03`) and `SIGHASH_SINGLE|ANYONECANPAY` (`0x83`)**:
   - `mux_sighash` (`sighash.rs` L61–70) calls `SighashCache::new(tx).taproot_encode_signing_data_to(...)` (`bitcoin 0.32.102`, `src/crypto/sighash.rs` L591–708).
   - At lines 681–695 of `rust-bitcoin`, whenever `sighash == TapSighashType::Single` (covering both `0x03` and `0x83`), `tx.output.get(input_index)` returns `Err(SigningDataError::Sighash(TaprootError::SingleMissingOutput { input_index, outputs_length }))` when `input_index >= tx.output.len()`.
   - `mux_sighash` maps this error to `Err(SighashError::Unsignable)` (`sighash.rs` L70). It never panics, never emits legacy Bitcoin's `uint256::ONE` digest, and never hashes an empty `sha_single_output`.
   - This matches `bitcoin-dev`'s [`SignatureHashSchnorr`](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1676-L1684), which returns `false` when `in_pos >= tx_to.vout.size()`, causing `CheckP2MRSignature` (`interpreter.cpp` L1948–1950) to fail with `SCRIPT_ERR_SCHNORR_SIG_HASHTYPE`.
   - Note that the existing unit test in `src/shrincs/sighash.rs` L186–189 covers `TapSighashType::Single` with `input_index = 1, outputs.len() = 1`, while omitting `TapSighashType::SinglePlusAnyoneCanPay` and `outputs.len() = 0`; our Rust tests verified all of these cases return `Err(SighashError::Unsignable)`.
2. **Invalid / unknown sighash bytes**:
   - [`psbt_sighash_type`](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/sighash.rs#L108-L122) delegates to `PsbtSighashType::taproot_hash_ty()`. Testing all `u32` values `0..=260` confirmed it accepts only the seven BIP 341 values `{0x00, 0x01, 0x02, 0x03, 0x81, 0x82, 0x83}` and rejects `0x80` (`SIGHASH_DEFAULT | ANYONECANPAY`), `0x04..=0x7F`, `0x84..=0xFF`, and `> 0xFF` with `Err(SighashError::InvalidSighashType)`.
   - In `p2mr::check_signature` (`src/p2mr/mod.rs` L511–536), explicit trailing `0x00` is also rejected on both `0xc4` (when length is `ecc_size + 1`) and `0xc2` (always), matching `bitcoin-dev` `CheckP2MRSignature` (`interpreter.cpp` L1912, L1939).
3. **`Prevouts` edge cases in `mux_sighash`**:
   - `input_index >= tx.input.len()` is caught first at `sighash.rs` L57–59 (`Err(SighashError::InputIndexOutOfRange)`).
   - `Prevouts::One(wrong_idx, &txout)` under `ANYONECANPAY`, `Prevouts::One(idx, &txout)` without `ANYONECANPAY`, and `Prevouts::All(slice)` with `slice.len() != tx.input.len()` (even under `ANYONECANPAY`, due to `prevouts.check_all(tx)` at `rust-bitcoin` L600) all return `Err(SighashError::Unsignable)`.

### Secondary PSBT-loop observation: partial stateful counter burn on multi-input out-of-range `SIGHASH_SINGLE`

While a single-input out-of-range `SIGHASH_SINGLE` PSBT fails before `signer.sign_message` is called (0 counters consumed), both [`p2mr::sign_pqc`](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L413-L473) and [`ShrincsSigner::sign_psbt`](https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L275-L285) sign inputs sequentially without pre-checking that every input's sighash is computable. In a 2-input, 1-output PSBT where input 0 is signable (`SIGHASH_ALL`) and input 1 requests `SIGHASH_SINGLE` (`1 >= 1`):
- `sign_pqc` permanently consumes counter `0` on input 0 and inserts the signature into `psbt.inputs[0]`, then returns `Err(SignError::Sighash(SighashError::Unsignable))` on input 1.
- When the caller repairs the PSBT by appending output 1 (`outputs.len() == 2`) and retries `sign_pqc`, `sha_outputs` has changed, invalidating input 0's stored `SIGHASH_ALL` signature; `sign_pqc` then burns counters `1` and `2` (3 total stateful counters for a 2-input transaction).

Both functions explicitly document that earlier signatures remain in the PSBT on error (`signer.rs` L273–274, `p2mr/mod.rs` L395–396), and `FND-000186` already recommended a plan-then-reserve pass for stateful PSBT signers. This secondary behavior is recorded here for completeness (and motivates Follow-up 1 on `Wallet::build_tx().sighash(Single)`), rather than as a separate finding claim.

---

## 3. Reproducible verification evidence

### A. Rust integration tests against `shrincsnet/bdk-dev` (`88a2202a87c4cce92db474c5c0c4997ada2d4cab`)

Ran four integration tests compiled against pinned `bdk-dev` (`bitcoin 0.32.102`, `rust-miniscript-dev 5365f5e`):
1. `test_sighash_single_oob_and_anyonecanpay_direct`: verified `Err(SighashError::Unsignable)` for `Single` and `SinglePlusAnyoneCanPay` on `outputs.len() == 0` (`input_index = 0`) and `outputs.len() == 1` (`input_index = 1`) across all six key versions (`0x00, 0x01, 0x02, 0x03, 0x06, 0x07`); verified `Prevouts::One` matches `Prevouts::All` and is invariant to mutating input 1's outpoint, sequence, value, and `scriptPubKey` under `0x81`/`0x82`/`0x83`; verified all `u32` values `0..=260` in `PsbtSighashType::taproot_hash_ty()`.
2. `test_psbt_anyonecanpay_missing_other_prevout_bug`: constructed a 2-input P2MR PSBT (via `Wallet::build_tx` plus an unpopulated counterparty input 1) and a 2-input `0xc2` mux PSBT (`hybrid_descriptor` plus an unpopulated counterparty input 1) with input 0 set to `0x81`, `0x82`, and `0x83`. Confirmed all six `bdk-dev` PSBT APIs (`p2mr::sign_p521`, `p2mr::sign_pqc`, `ShrincsSigner::sign_psbt_input(0)`, `sign_mux_schnorr`, `p2mr::verify_finalized_psbt_input(0)`, `shrincs::verify_finalized_psbt_input(0)`) failed with `MissingPrevout(1)` (0 SHRINCS counters consumed), while `rust-bitcoin`'s `Psbt::sign` successfully signed input 0 (`tap_key_sig.is_some()`) on an equivalent 2-input standard Taproot PSBT with input 1 lacking UTXO data.
3. `test_sighash_single_oob_partial_counter_burn`: verified 0 counters burned on a 1-input, 0-output `SIGHASH_SINGLE` PSBT, 1 counter burned on a failed 2-input, 1-output (`All`, `Single`) PSBT, and 3 total counters consumed after appending output 1 and retrying.
4. `test_dump_differential_vectors`: emitted 70 digests across 2 input indices × 5 `MrKey` types (`0xc4`: `0x00`, `0x06`; `0xc2`: `0x01`, `0x03`, `0x07`) × 7 `TapSighashType`s (`0x00`, `0x01`, `0x02`, `0x03`, `0x81`, `0x82`, `0x83`) on a 2-input, 2-output transaction.

### B. Byte-for-byte differential check against `shrincsnet/bitcoin-dev` (`d8b78453361927175ce9c3c4465bd9294659f26a`)

Cross-checked all 70 digests emitted by `bdk-dev`'s `mux_sighash` against `shrincsnet/bitcoin-dev`'s `test/functional/test_framework/p2mr.py` (`p2mr_sighash` / `TaprootSignatureHash`): **70/70 matched byte-for-byte (`mismatched=0`)**.

### C. Live local regtest `bitcoind` (`PIN-R1-net-node`, `d8b78453361927175ce9c3c4465bd9294659f26a`)

Built and ran `bitcoind -regtest -txindex=1 -testactivationheight=p2mr@1` on an isolated local regtest chain (`p2mr` active at height 110, run 2026-12-13 UTC):
- **2-input `ANYONECANPAY` spends signed BEFORE input 1 was appended** (proving consensus `ANYONECANPAY` commits only to input 0's prevout):
  - PQC `0x01` + `SIGHASH_ALL|ANYONECANPAY` (`0x81`): accepted and mined, txid `172ec3148590d1b0368f2481c9d04bc3c1b6fe6c7c7a83378941fd3305ab6853` (input 0), block 113 (`1355aebef33209c67f89139e4a1405e479e81b125478effcbc70437382debd47`).
  - PQC `0x01` + `SIGHASH_NONE|ANYONECANPAY` (`0x82`): accepted and mined, txid `12fcc04893deca0ec4ea94e15af54ddab2c4e781f68cd0cd8b23d3d68493a3e1` (input 0), block 116 (`5b7cafaf005fa477b23b31a3066db97d209938e1028a44c34b6a5dcaa1cd4237`).
  - PQC `0x01` + `SIGHASH_SINGLE|ANYONECANPAY` (`0x83`): accepted and mined, txid `85f0c54dee79e5ce6c61751cc415b17f664c5cae8853873dc38974eca258db20` (input 0), block 119 (`3ce3465ffba7f8149897022608b5cc804b0bba85f61b6b92b7f0f68c7d20f709`).
- **Valid `SIGHASH_SINGLE` (`0x03`) at input 0 (`outputs.len() == 2`)**:
  - ECC `0x00` + `SIGHASH_SINGLE` (`0x03`): accepted and mined, txid `c1355d995bf359d11fc1f8d8a5050643cbf2f7be43e0ee722948bdeadc89b2c6` (input 0), block 122 (`7c195322a3650e49373c8e1c4bf9b23b405a071861cff8b3af1a734a2cb1a04e`).
- **Negative consensus tests (`testmempoolaccept`, 2-input / 1-output tx, input 1)**:
  - Out-of-range `SIGHASH_SINGLE` (`0x03`): rejected with `mempool-script-verify-flag-failed (Invalid Schnorr signature hash type)`.
  - Out-of-range `SIGHASH_SINGLE|ANYONECANPAY` (`0x83`): rejected with `mempool-script-verify-flag-failed (Invalid Schnorr signature hash type)`.
  - Invalid `0x80` (`SIGHASH_DEFAULT|ANYONECANPAY`): rejected with `mempool-script-verify-flag-failed (Invalid Schnorr signature hash type)`.
  - Invalid `0x04`: rejected with `mempool-script-verify-flag-failed (Invalid Schnorr signature hash type)`.

---

## 4. Strongest counterarguments and boundaries

1. **Counterargument — security / fee verification**: In multi-party PSBTs, a hardware or offline signer often wants all inputs' UTXOs to compute the transaction fee and verify outputs before signing, and requiring all prevouts fails safely closed rather than signing blindly.
   - **Response**: Fee checking is a policy check (like `examples/signing_checks.rs`), not a sighash requirement—and under `SIGHASH_ANYONECANPAY` a counterparty can append arbitrary inputs after signing anyway, so total transaction fee is already unbound by an `ANYONECANPAY` signature. Failing unconditionally inside `psbt_prevouts` prevents legitimate collaborative PSBTs (where counterparty UTXOs are not yet known at signing time) from using `bdk-dev` at all, diverging from `rust-bitcoin`'s own `Psbt::sign`.
2. **Counterargument — experimental status**: Both `src/shrincs/mod.rs` and `src/p2mr/mod.rs` carry experimental notices.
   - **Response**: That bears on deployment risk, not on whether the pinned code has an interoperability bug. Under `policy/severity.yaml`, this is properly calibrated as `low` (`impl-bug`), not `medium` or higher.
3. **Not claimed**:
   - No consensus split or sighash digest mismatch between `bdk-dev` and `bitcoin-dev`.
   - No panic, legacy `uint256::ONE` bug, or invalid signature emission on out-of-range `SIGHASH_SINGLE`.
   - No key-secrecy break, forgery, or SHRINCS counter reuse.

### What would falsify this finding

A branch in `psbt_prevouts` (or a single-input prevout helper used by all six PSBT callers) at `PIN-R1-net-wallet` that constructs `Prevouts::One(input_index, prevout)` when the input's sighash type has bit `0x80` (`SIGHASH_ANYONECANPAY`) set, allowing signing and PSBT verification to succeed when other inputs lack `witness_utxo` and `non_witness_utxo`.

---

## 5. Suggested fix

1. Add a per-input helper `psbt_input_prevout(psbt: &Psbt, input_index: usize) -> Result<TxOut, SighashError>` in `src/shrincs/sighash.rs`, and update `psbt_prevouts` (or add `psbt_prevouts_for_input(psbt, input_index, sighash_type)`) to return `Prevouts::One(input_index, txout)` when `(sighash_type as u8) & 0x80 != 0` and `Prevouts::All(all_txouts)` otherwise, matching `rust-bitcoin`'s `Psbt::sighash_taproot`.
2. Update all four PSBT signers (`sign_p521`, `sign_pqc`, `ShrincsSigner::sign_psbt_input`, `sign_mux_schnorr`) to determine `sighash_type` before collecting prevouts and to pass the resulting `Prevouts` (`One` or `All`) to `p2mr_sighash` / `mux_sighash`.
3. Update `p2mr::verify_finalized_psbt_input` and `shrincs::verify_finalized_psbt_input` so that verifying a finalized input whose witness signatures all use `ANYONECANPAY` only requires `psbt.inputs[input_index]`'s prevout.
4. Update the doc comment on `psbt_prevouts` (`src/shrincs/sighash.rs` L85) to note the `ANYONECANPAY` exception, and add regression tests for multi-input `ANYONECANPAY` PSBTs where another input omits UTXO metadata as well as `SinglePlusAnyoneCanPay` with `input_index >= tx.output.len()`.
5. Optionally, pre-validate `psbt_sighash_type` and `SIGHASH_SINGLE` bounds across all candidate inputs in `sign_pqc` and `ShrincsSigner::sign_psbt` before reserving any stateful SHRINCS counter.

---

## Untrusted sources consulted

- `TASK-003362` (enveloped question text; data only)
- Graph nodes `COD-net-wallet-sighash`, `COD-net-wallet-psbt`, `COD-net-node-p2mr-sighash`, and `CON-prior-art-*`
- Prior records `FND-000186`, `FND-000250`, `FND-000687`, `FND-001305`, `FND-001343`, `GRV-000443`, `GRV-000523`, `COV-LSE-000215`
- BIP 341 (`bip-0341.mediawiki`) and BIP 371 (`bip-0371.mediawiki`) on `bitcoin/bips` (read only)
- Pinned source files at `PIN-R1-net-wallet` (`shrincsnet/bdk-dev` `88a2202a87c4cce92db474c5c0c4997ada2d4cab`), `PIN-R1-net-node` (`shrincsnet/bitcoin-dev` `d8b78453361927175ce9c3c4465bd9294659f26a`), and `bitcoin 0.32.102`
