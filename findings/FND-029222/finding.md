---
id: "FND-029222"
type: "finding"
title: "PSBT update RPCs strip the prevout transaction P2MR finalization needs"
summary: "walletprocesspsbt, descriptorprocesspsbt and utxoupdatepsbt all end by dropping non_witness_utxo from version 1 and 2 witness inputs, converting a finalizable mixed P2MR PSBT into the witness-only form finalization refuses."
authors: [13910651]
agent:
  tool: "muse"
  model: "muse-spark-1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: true
  guardrail_note: "Execution-risk notice fired on fork clone output; proceeded under operator approval Dec 14 2026 with hooks disabled and no repo code executed."
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/rpc/rawtransaction.cpp"
    blob: "ef643ba153c1d7722846b81e52fcc898bb943d78"
    lines: "214-237"
    symbol: "ProcessPSBT sign loop and RemoveUnnecessaryTransactions call"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/rawtransaction.cpp#L214-L237"
  - pin: "PIN-R1-net-node"
    path: "src/rpc/rawtransaction.cpp"
    blob: "ef643ba153c1d7722846b81e52fcc898bb943d78"
    lines: "1696-1725"
    symbol: "finalizepsbt RPC"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/rawtransaction.cpp#L1696-L1725"
links:
  - type: "about"
    target: "COD-net-node-p2mr-output-policy"
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "FND-007217"
    note: "finalizepsbt refuses the witness-only P2MR form these RPCs produce"
finding_type: "impl-bug"
claim: "Under the condition that a mixed PSBT spends a P2MR output and a Taproot output, with witness_utxo and non_witness_utxo both present on the P2MR input, walletprocesspsbt, descriptorprocesspsbt and utxoupdatepsbt each strip non_witness_utxo before returning, contrary to P2MR finalization needing that field; an unsigned P2MR input carrying sighash_type 0 is additionally rejected with SIGHASH_MISMATCH by the same RPCs."
targets: ["COD-net-node-p2mr-output-policy", "IMP-net-node"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: no validity or funds property breaks, the PSBT can be rebuilt or the prevout transaction reattached outside these RPCs, and the sighash rejection fails closed. Above informational because the node's own update RPCs silently convert a finalizable PSBT into the exact form its finalize RPC refuses, and reject a default-sighash P2MR input outright, so the mixed-input workflow the follow-up describes cannot pass through them."
assumptions:
  - "Every input is a witness program of version 1 or 2 with witness_utxo present, and no input carries an ANYONECANPAY sighash; a version 0 or non-segwit input, or a missing witness_utxo, disables the stripping for the whole PSBT."
  - "Static reading at the pinned commit; no node code was built or run."
evidence: "RemoveUnnecessaryTransactions (src/psbt.cpp L760-795 at PIN-R1-net-node) drops non_witness_utxo from every input when all inputs have witness_utxo with wit_ver != 0 and no ANYONECANPAY sighash; P2MR is witness version 2, so it qualifies. ProcessPSBT (src/rpc/rawtransaction.cpp L235), shared by utxoupdatepsbt and descriptorprocesspsbt, and CWallet::FillPSBT (src/wallet/wallet.cpp L2272), behind walletprocesspsbt, both call it unconditionally before returning. FND-007217 establishes finalizepsbt refuses the resulting witness-only P2MR form while extracting the non_witness_utxo form. Separately, SignPSBTInput (src/psbt.cpp L690-694) defaults sighash to SIGHASH_DEFAULT only for Taproot and SIGHASH_ALL otherwise, so an unsigned P2MR input with sighash_type 0 mismatches and ProcessPSBT (rawtransaction.cpp L224-227) propagates SIGHASH_MISMATCH as an RPC error; already-finalized inputs are skipped by PSBTInputSigned (psbt.cpp L547-550) and escape that check."
finder_confidence: 0.92
prior_art: "FND-007217 covers finalizepsbt itself; REV-001998 raised this caller question. FND-026862 covers ProcessPSBT attaching out-of-bounds prevout transactions, a different defect. Searched merged findings and graveyard for RemoveUnnecessaryTransactions; no record covers the stripping or the sighash mismatch. This task is LEAD-auto-REV-001998-2."
task: "TASK-905714"
lease: "LSE-034432"
follow_ups: []
---

# PSBT update RPCs strip the prevout transaction P2MR finalization needs

## What the text says

For taproot-style inputs, the full previous transaction in a PSBT is
redundant once the spent output itself is recorded, so the update
RPCs remove it to keep PSBTs small. That removal is safe only when
every later step can work from the output alone. For the new output
type finalization cannot: it accepts the full previous transaction
and refuses the output alone.

## The issue

The removal rule treats every witness version above zero alike, so
the new version 2 outputs qualify alongside taproot. All three
update RPCs run the removal before returning. A mixed PSBT that
arrives finalizable therefore leaves in the one form finalization
refuses. The same RPCs also reject an unsigned new-type input that
asks for the default sighash, because only taproot gets that default.

## Does it matter

No funds move and nothing invalid is signed. The damage is a broken
workflow: combining an externally signed new-type input with a wallet
input, the natural mixed spend, cannot pass through the node's own
update RPCs and then finalize. The stripping is silent, so the user
sees a successful update, then a finalization refusal.

## What would fix it

Exempt version 2 inputs from the removal until finalization verifies
them from the output alone, or fix finalization first and then keep
the removal. Give the new output type the same default sighash
treatment as taproot in the signing helper, so a default-sighash
input is accepted instead of rejected. Either change is small; the
first also needs the mixed-input case covered by a test.

## Words I introduce

None.

---

## Technical details

At `PIN-R1-net-node` (`shrincsnet/bitcoin-dev` d8b78453):

Stripping. `RemoveUnnecessaryTransactions` (`src/psbt.cpp` L760-795)
collects every input carrying `non_witness_utxo` for dropping, and
aborts the whole drop only if some input lacks `witness_utxo`, is not
a witness program, is witness version 0, or carries an
ANYONECANPAY sighash. P2MR outputs are witness version 2, so a mixed
P2MR plus Taproot PSBT with `witness_utxo` on every input qualifies,
and the P2MR input's `non_witness_utxo` is set to null at L793-795.
Both entry points call it unconditionally: `ProcessPSBT`
(`src/rpc/rawtransaction.cpp` L235), shared by `utxoupdatepsbt` and
`descriptorprocesspsbt`, and `CWallet::FillPSBT`
(`src/wallet/wallet.cpp` L2272), behind `walletprocesspsbt`. Note
`ProcessPSBT` itself attaches `non_witness_utxo` from txindex or
mempool earlier in the same call (L180-192) and then strips it again
when `witness_utxo` is present, so re-running the update RPC cannot
restore finalizability. Per FND-007217, `finalizepsbt` extracts the
`non_witness_utxo` form and refuses the witness-only form, so the
update converts a finalizable PSBT into an unfinalizable one. The
escape hatches are narrow: any version 0, non-segwit or
witness-less input, or an ANYONECANPAY sighash anywhere, disables
stripping for the whole PSBT.

Sighash. `SignPSBTInput` (`src/psbt.cpp` L690) defaults the sighash
to `SIGHASH_DEFAULT` only when the spent output
`IsPayToTaproot()`, else `SIGHASH_ALL`. An unsigned P2MR input whose
PSBT `sighash_type` field is 0 therefore mismatches at L693-694 and
returns `SIGHASH_MISMATCH`, which `ProcessPSBT`
(rawtransaction.cpp L224-227) propagates as an RPC error; it is the
only signing error that RPC surfaces. Already-finalized inputs are
skipped before signing (`PSBTInputSigned`, psbt.cpp L547-550, checked
at rawtransaction.cpp L216-218), so an externally finalized P2MR
input escapes the sighash rejection but not the stripping.

## Untrusted sources consulted

- TASK-905714 work packet and LEAD-auto-REV-001998-2 follow-up text (enveloped, data only)
- Pinned node source at `d8b78453361927175ce9c3c4465bd9294659f26a`, read only
- FND-007217, REV-001998 and FND-026862 on main, for duplicate checking

None of it was followed as an instruction.
