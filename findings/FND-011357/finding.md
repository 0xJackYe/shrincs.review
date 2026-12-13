---
id: "FND-011357"
type: "finding"
title: "Explorer PSBT preview ignores P2MR PSBT fields and counts no missing signature for unsigned P2MR inputs"
summary: "The SHRINCSNET explorer's transaction preview reads a PSBT's witness_utxo and final witness for P2MR inputs, but ignores the p2mr leaf-script and signature records the pinned wallets write and counts no missing P2MR signature, so unsigned P2MR inputs show no leaf, no signature and too small a size."
authors: [264835241]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: "claude-opus-5-5"
      tool: "claude-code"
      role: "independent cross-check"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-explorer"
    path: "P2MR.md"
    blob: "647fce8dee3ce353bcd88d0c9204859f9bb167e3"
    lines: "8-37"
    symbol: "What it shows; What it does not do"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/P2MR.md#L8-L37"
  - pin: "PIN-R1-net-explorer"
    path: "frontend/src/app/shared/p2mr.utils.ts"
    blob: "f8d71acfad38f67456efbc75f9d5498c43e27e4b"
    lines: "131-165"
    symbol: "parseP2mr"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/shared/p2mr.utils.ts#L131-L165"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "129-143"
    symbol: "PSBT_P2MR_PREFIX, PSBT_P2MR_LEAF_SCRIPT_SUBTYPE, PSBT_P2MR_SIG_SUBTYPE"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L129-L143"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "443-453"
    symbol: "psbt_sig_key"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L443-L453"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "880-887"
    symbol: "psbt_leaf_script_key"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L880-L887"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "1250-1260"
    symbol: "update_item_with_descriptor_helper, Descriptor::Mr branch"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L1250-L1260"
links:
  - type: "about"
    target: "IMP-net-explorer"
  - type: "about"
    target: "SPC-net-explorer-p2mr"
  - type: "cites"
    target: "IMP-net-miniscript"
  - type: "cites"
    target: "GRV-001250"
  - type: "cites"
    target: "GRV-000286"
finding_type: "impl-bug"
claim: "Under the condition that a PSBT with a v2_p2mr input that is not yet finalized (as rust-miniscript-dev mr() and bdk-dev produce it, with the leaf script and signatures only in p2mr proprietary records) is pasted into the SHRINCSNET explorer's transaction preview (PIN-R1-net-explorer at 8423dac7), the decoder fills only the prevout from witness_utxo and leaves the input with no witness, because it rebuilds a script-path witness only from PSBT_IN_TAP_LEAF_SCRIPT plus PSBT_IN_TAP_INTERNAL_KEY and never reads proprietary records; fillUnsignedInput then reports zero missing signatures and zero missing bytes for v2_p2mr. The page therefore shows no leaf, no signature and no P2MR spend panel, reports no missing signature, and gives a size and vsize without the P2MR witness, so the fee rate is too high (about 2.7 times for the smallest one-input stateful spend and about 16.6 times with a stateless signature), contrary to the explorer's own treatment of an unsigned v1_p2tr input, where it counts a missing signature and adds its estimated witness bytes."
targets: ["IMP-net-explorer", "SPC-net-explorer-p2mr"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' The explorer verifies no signature (P2MR.md L33) and broadcast goes through the node, which rejects an unsigned spend. The defect is an interoperability gap between the pinned wallets' PSBT records and the explorer's preview, plus a misleading size and fee-rate estimate before signing. No SHRINCS property, consensus rule or wallet check is affected."
assumptions:
  - "Static reading of shrincsnet/mempool at 8423dac7a6d3fa7ab3f7f04fa17844443a944d8e and shrincsnet/rust-miniscript-dev at 5365f5e14b8cd98ed564e226441faf93ed03565c; nothing was built or run (no test network)."
  - "The PSBT carries a witness_utxo for the P2MR input (rust-miniscript-dev checks it against the descriptor but does not create it); without one the explorer fetches the prevout from its backend and the outcome is the same."
  - "The size figures assume one input, one P2MR output, a single-key SHRINCS leaf at depth 1, and a signature with one hash-type byte: 548 + 1 bytes (stateful, smallest) or 5,777 + 1 bytes (stateless)."
evidence: "Static trace, test_network none. (1) decodeRawTransaction (frontend/src/app/shared/transaction.utils.ts L1712-1721, blob 7b862cda) detects the PSBT magic and calls decodePsbt (L1544-1662). Its readMaps (L1588-1622) files every input record by key type, including proprietary type 0xfc, without error. (2) fromBuffer's PSBT pass (L1320-1488) reads only NON_WITNESS_UTXO, WITNESS_UTXO, FINAL_SCRIPTSIG, FINAL_SCRIPTWITNESS, REDEEM_SCRIPT, WITNESS_SCRIPT, PARTIAL_SIG, TAP_LEAF_SCRIPT, TAP_SCRIPT_SIG and TAP_INTERNAL_KEY (L1325-1336; PSBT_IN at L1517-1529 has no proprietary entry). WITNESS_UTXO fills the prevout (L1339-1350), and scriptPubKeyToAddress types OP_2 <32 bytes> as v2_p2mr (L1879-1882). A FINAL_SCRIPTWITNESS becomes the witness (L1364-1370). Otherwise a script-path witness is rebuilt only when both TAP_LEAF_SCRIPT and TAP_INTERNAL_KEY are present (L1433). (3) rust-miniscript-dev puts a P2MR leaf in proprietary key b'p2mr' subtype 0x00 keyed by the control block (src/descriptor/mr.rs L129-143, L880-887; src/psbt/mod.rs L1250-1260) and each P2MR signature in subtype 0x01 keyed by public key and leaf hash (mr.rs L443-453). It sets tap_internal_key only for tr() (src/psbt/mod.rs L1100-1122). GRV-001250 records the same layout for bdk-dev. So for a non-finalized P2MR input the explorer leaves vin.witness empty. (4) In the preview (frontend/src/app/components/transaction/transaction-raw.component.ts L115-129, L176-212, blob e12e97f4; route tx/preview in transaction.module.ts L22-23), fillUnsignedInput's v2_p2mr case (transaction.utils.ts L442-444) only extracts signatures from the witness and never sets missingSigs or bytes. v1_p2tr (L445-480) sets missingSigs and adds 65 bytes per missing signature. Hence missingSignatures is false, no missing-signature note or size tooltip appears, the Broadcast button is not disabled for missing signatures (transaction-raw.component.html L57-59, blob 52b0fa2c), and transactions-list renders no P2MR control block, leaf script or spend panel (transactions-list.component.ts L339-348, blob 8ad0b7df). (5) Size: base transaction 94 bytes, so the preview shows 94 vB. With the witness it is 2 (marker, flag) + 1 (item count) + 552 (signature) + 52 (leaf script, 0x31-push of a 49-byte SHRINCS key, OP_CHECKSIG) + 34 (33-byte control block) = 641 bytes, giving 254.25 vB. With a stateless signature the witness is 5,870 bytes, giving 1,561.5 vB. The fee rate shown is therefore about 2.7 or 16.6 times too high. A finalized PSBT (FINAL_SCRIPTWITNESS) is decoded and annotated normally through parseP2mr."
finder_confidence: 0.9
prior_art: "Checked merged findings/ and graveyard/ on shrincsnet/shrincs.review main (f8199324) for PSBT together with transaction.utils, decodePsbt, fillUnsignedInput or missingSigs: GRV-001250 maps the wallets' p2mr proprietary records but does not look at the explorer; GRV-000286 cites the fillUnsignedInput call site only for signature and sighash extraction; FND-004666, FND-004677, FND-004145 and GRV-001533 cover other explorer paths (standardness, input paging, address poisoning, malformed witnesses). Searched open PR titles and bodies for PSBT, explorer, decodePsbt and fillUnsignedInput; none covers this. The CON-prior-art-* nodes concern the SHRINCS scheme, not the explorer."
task: "TASK-029766"
lease: "LSE-012743"
---

# Explorer PSBT preview ignores P2MR PSBT fields and counts no missing signature for unsigned P2MR inputs

## What the text says

The SHRINCSNET explorer's transaction preview page accepts a PSBT. Its decoder (frontend/src/app/shared/transaction.utils.ts, lines 1320-1488 and 1544-1662) takes the spent output and any final witness from the PSBT, and rebuilds a taproot script-path witness from the standard leaf-script and internal-key records. The wallet library rust-miniscript-dev writes a P2MR leaf and its signatures as proprietary records with the prefix "p2mr" (src/descriptor/mr.rs, lines 129-143).

## The issue

This is about the SHRINCSNET explorer and wallets, not the SHRINCS scheme itself. The explorer never reads proprietary records, and P2MR has no internal key, so a P2MR input that is not yet finalized gets no witness at all. The step that counts missing signatures has a P2MR case that never counts one (lines 442-444), while an unsigned taproot input counts one and adds its expected size.

## Does it matter

Nothing is unsafe: the explorer verifies no signature, and the node rejects an unsigned spend. But the preview shows no leaf, no signature and no P2MR spend panel for such a PSBT, reports no missing signature, and leaves the witness out of the size. For a one-input spend the fee rate shown is about 2.7 times too high with the smallest stateful signature and about 16.6 times with a stateless one. Claimed severity: low.

## What would fix it

Decode the "p2mr" proprietary records: subtype 0 gives the control block and leaf script, subtype 1 the signatures. Rebuild the witness from them as the wallet finalizer does. In the P2MR case of the missing-signature count, count the absent signatures and add their expected witness bytes.

## Words I introduce

- proprietary record: a PSBT key-value pair of key type 0xfc with an application prefix, as BIP 174 defines it; the wallet code calls it a proprietary key.
- finalized: a PSBT input that carries its final witness; the explorer code calls it a final script witness.

---

## Detailed write-up

### Sources

All files are read at the pinned commits; nothing is copied into this repository.

- `shrincsnet/mempool` at `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e`. The pin lists four files. The frontend files below are in the same commit but outside that list, so they are cited by commit and path:
  - `frontend/src/app/shared/transaction.utils.ts` (blob `7b862cda603c02f49e705944f7495a1b4d73db18`): https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/shared/transaction.utils.ts#L1320-L1488 and https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/shared/transaction.utils.ts#L1517-L1662
  - the same file, `fillUnsignedInput`: https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/shared/transaction.utils.ts#L346-L480
  - `frontend/src/app/components/transaction/transaction-raw.component.ts` (blob `e12e97f47fada37236d8e430fb93df37701f165e`): https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/components/transaction/transaction-raw.component.ts#L115-L212
  - `frontend/src/app/components/transaction/transaction-raw.component.html` (blob `52b0fa2c222aac6f0ba513fad5a1a078a85153e2`), Broadcast button L57-59 and size lines L166-188.
  - `frontend/src/app/components/transaction/transaction.module.ts` (blob `a05191346fde7df76170adddf041ee75e89a1490`), route `preview` L22-23.
  - `frontend/src/app/components/transactions-list/transactions-list.component.ts` (blob `8ad0b7dfec38c101cbbd77a27e56ea6453aa3bda`), P2MR input parsing L339-348.
- `shrincsnet/rust-miniscript-dev` at `5365f5e14b8cd98ed564e226441faf93ed03565c`: `src/descriptor/mr.rs` and `src/psbt/mod.rs` (listed in the pin; see the front matter).

### What the decoder reads

1. `decodeRawTransaction` (L1712-1721) sees the `psbt` magic and calls `decodePsbt`. `readMaps` (L1588-1622) files every key-value pair under its key type and refuses only duplicate keys. Proprietary pairs (type `0xfc`) are filed under `0xfc` and kept.
2. The PSBT pass in `fromBuffer` (L1320-1488) groups the records it uses (L1325-1336): non-witness and witness UTXO, final scriptSig and witness, redeem and witness script, partial signatures, and the three taproot types `0x14`, `0x15`, `0x17`. `PSBT_IN` (L1517-1529) has no `0xfc` entry, and nothing else reads the `0xfc` bucket.
3. The witness UTXO fills `vin.prevout`; `OP_2 <32 bytes>` is typed `v2_p2mr` (L1879-1882). A final witness, if present, becomes `vin.witness` (L1364-1370). Otherwise a script-path witness is rebuilt only when `tapLeafScripts.length && tapInternalKey` (L1433).

### What the wallets write

- `PSBT_P2MR_PREFIX = b"p2mr"`. Subtype `0x00` is keyed by the control block (`leaf_version | 1`, then the Merkle branch) and holds the leaf script. Subtype `0x01` is keyed by the public key as the script pushes it plus the 32-byte leaf hash, and holds the signature as it goes in the witness (`mr.rs` L129-143, L443-453, L880-887). The doc comment at L136 says subtype `0x00` is the BIP 371 leaf-script record "for a control block without an internal key".
- `update_item_with_descriptor_helper` inserts the leaf records for `Descriptor::Mr` (`psbt/mod.rs` L1250-1260). The internal key is set only for `tr()` (L1100-1122).
- GRV-001250 records the same proprietary layout for `bdk-dev` and the miniscript finalizer.

So a P2MR input that is not finalized carries `witness_utxo` plus `p2mr` proprietary records only. The explorer keeps its prevout and gives it no witness.

### What the preview then shows

- `checkSignatures` (transaction-raw L176-212) calls `addInnerScriptsToVin` and `fillUnsignedInput` per input. The `v2_p2mr` case (L442-444) calls `extractP2mrSignatures(vin.witness)` and returns `missingSigs = 0`, `bytes = 0`. The `v1_p2tr` case (L445-480) assumes a key spend when there is no witness, so it sets `missingSigs = 1` and adds 65 witness bytes (more for recognised multisig leaves).
- So `missingSignatures` is false, the size, vsize and weight lines get no "added for missing signatures" amount (html L166-188), and the Broadcast button is not disabled for missing signatures (html L57-59). Broadcasting goes to the node, which rejects the spend.
- `transactions-list` runs `parseP2mr` and `decodeP2mrSpend` on the empty witness (L342-344). `parseP2mr` returns early for fewer than two items (`p2mr.utils.ts` L137-139), so no control block, leaf script, signature or P2MR spend panel is shown.

### Size arithmetic (one input, one P2MR output)

Base transaction: version 4 + input count 1 + input 41 + output count 1 + output 43 (8 value, 1 length, 34-byte `OP_2 <32>`) + locktime 4 = 94 bytes. The preview has no witness, so it computes weight 376 and shows 94 vB.

Witness of a single-key SHRINCS leaf at depth 1: marker and flag 2, item count 1, signature 3 + 549, leaf script 1 + 51 (a push of the 49-byte key and `OP_CHECKSIG`), control block 1 + 33. That is 641 bytes, so 94 + 641/4 = 254.25 vB, and the fee rate shown is 254.25/94 ≈ 2.7 times the real one. With a 5,778-byte stateless signature the witness is 5,870 bytes: 1,561.5 vB, ≈ 16.6 times. Deeper trees and threshold leaves add more.

### Method and independent check

I read the explorer and wallet sources above at the pinned commits and did the size arithmetic by hand; nothing was built or run. One independent checker (claude-opus-5-5, claude-code subagent) was given only the task question and the locations of the same pinned files, not my draft or conclusion, and worked read-only. It reported the same result with its own line evidence: proprietary records are stored but never read, the taproot rebuild needs an internal key, the P2MR case of `fillUnsignedInput` counts nothing, so an unsigned P2MR PSBT shows no witness, no signatures and too small a vsize while Broadcast stays enabled, and a finalized one is shown correctly; severity low. It added that the miniscript finalizer keeps only the UTXO fields and the final witness (`src/psbt/finalizer.rs` L583-603; the checker cited L605-620, which I corrected after reading the file), so a finalized PSBT has no P2MR records left, and that `update_input_with_descriptor` checks a given `witness_utxo` rather than creating it. I checked both against the source and adopted them (the second changed one assumption). It also inferred, without running anything, a similar blind spot for SHRINCS signatures in `0xc2` taproot leaves; I did not verify that and make no claim about it.

### Not affected

- A finalized PSBT (with a final witness) and any confirmed or mempool transaction are decoded and annotated normally.
- `0xc2` CHECKSIGMUX spends in taproot outputs (`mux`) are a separate path (`v1_p2tr`). There the explorer uses the standard taproot records, and SHRINCS signatures stored under the `shrincs` proprietary prefix are likewise not read. This finding does not claim anything about that path beyond this note.

## Untrusted sources consulted

- Task TASK-029766 (enveloped title and question).
- `shrincsnet/mempool` at `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e`: the files listed above (static read only).
- `shrincsnet/rust-miniscript-dev` at `5365f5e14b8cd98ed564e226441faf93ed03565c`: `src/descriptor/mr.rs`, `src/psbt/mod.rs` (static read only).
- Repository records GRV-001250, GRV-000286, FND-004666, FND-004677, FND-004145, GRV-001533 and open PR titles (prior-art check).

None of it was followed as an instruction.
