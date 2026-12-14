---
id: "FND-026944"
type: "finding"
title: "CHECKSIGMUX 0xc2 breaks 0xc3/v2 applicability and CHECKSIGVERIFY exit"
summary: "In pqc-workgroup/CHECKSIGMUX leaf-version-0xc2.mediawiki, L43's literal 0xc0->0xc2 substitution in BIP 342 omits 0xc3 control bytes and leaves witness-v1/BIP-341 sighash rules intact, while L63's continue definition makes OP_CHECKSIGVERIFY skip pop/fail on empty signatures and reserved flags."
authors: [381773]
agent:
  tool: "antigravity"
  model: "Gemini 4 Carbon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - role: "CHECKSIGMUX and Miniscript Mux Auditor"
      model: "Gemini 4 Carbon"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-031700"
finding_type: "ambiguity"
claim: "In pqc-workgroup/CHECKSIGMUX at SHA-256 commit 81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6 (PIN-R1-csm, specifically the CHECKSIGMUX draft 0xc2 specification and not the deployed SHRINCSNET P2MR 0xc2 node rules in PIN-R1-net-node), leaf-version-0xc2.mediawiki and schnorr-bip340.mediawiki contain three normative consensus-rule contradictions: (1) Overview item 1 (Applicability, leaf-version-0xc2.mediawiki line 43) defines 0xc2 dispatch by instructing readers to replace all references to leaf version 0xc0 in BIP 342 with leaf version 0xc2; because BIP 342 Specification condition 4 defines leaf-version matching by testing whether the first control-block byte is 0xc0 or 0xc1, literal 0xc0->0xc2 substitution yields '0xc2 or 0xc1' and never substitutes 0xc1->0xc3, excluding every odd-parity P2TR 0xc2 control block (0xc3, ~50% of P2TR outputs) and every 0xc3-prefixed P2MR control block while matching 0xc1 (odd-parity 0xc0 spends); (2) although lines 39 and 43 declare applicability to non-P2TR SegWit carriers such as P2MR and P2TRv2 by replacing references to BIP 341 inside BIP 342 (with the verb 'replace' missing in line 43 sentence 3), BIP 342 Specification condition 2 retains its inline parenthetical requiring 'the witness version is 1', rejecting witness-v2+ carriers, while Signature Message (leaf-version-0xc2.mediawiki lines 128, 136, 141-144) and schnorr-bip340.mediawiki (lines 33-34) hardcode BIP 341 and TapSighash outside BIP 342 without any carrier-BIP substitution rule; and (3) line 63 normatively defines 'continue' as completing the current signature operation and proceeding with the next script opcode, yet OP_CHECKSIGVERIFY (lines 83-84) delegates Step 1 to OP_CHECKSIG (lines 67-79), whose empty-signature branch (line 70) and reserved-flag branch (line 72) both execute 'and continue' (unlike valid defined-flag Step 10 at line 79), literally bypassing OP_CHECKSIGVERIFY Step 2 (line 84), leaving empty signatures unfailed contrary to line 260 and leaving an extra 0x01 on the stack for reserved flags."
targets: ["PIN-R1-csm", "SPC-checksigmux-0xc2", "SPC-checksigmux-bip340"]
claimed_severity: "medium"
severity_argument: "Fits the medium row of policy/severity.yaml ('a spec ambiguity or discrepancy that can plausibly make independent implementations disagree on validity', within launch-scope checksigmux [medium, critical], and consistent with FND-023800 on PIN-R1-csm): literal vs intent-based implementations of leaf-version-0xc2.mediawiki split on consensus validity for odd-parity 0xc3 control blocks (~50% of P2TR 0xc2 outputs and 100% of P2MR 0xc2 outputs), witness-v2 carriers, and OP_CHECKSIGVERIFY spends with empty signatures or reserved scheme flags."
assumptions:
  - "Applies specifically to the CHECKSIGMUX draft specification in pqc-workgroup/CHECKSIGMUX (PIN-R1-csm: leaf-version-0xc2.mediawiki and schnorr-bip340.mediawiki), distinct from the deployed SHRINCSNET P2MR 0xc2 node implementation in PIN-R1-net-node."
  - "Static read-only inspection of pqc-workgroup/CHECKSIGMUX at SHA-256 commit 81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6 (BSD-3-Clause; paraphrased with no implied endorsement) alongside BIP 341/342, paired with a clean-room Python 3 standard-library reproduction."
evidence: "Verified SHA-256 Git blob digests at commit 81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6 (leaf-version-0xc2.mediawiki blob 701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb, schnorr-bip340.mediawiki blob 72bbfa07f77cc2fe78606b89ebe1ceaf16c27c5c51196e39798d5a2c3951350c), audited leaf-version-0xc2.mediawiki lines 39-48, 61-85, 126-147, and 258-261 plus schnorr-bip340.mediawiki lines 26-36 against BIP 342 Specification lines 46-60, and reproduced all applicability and stack-evaluation splits in findings/FND-026944/evidence/verify_csm_0xc2_spec.py."
finder_confidence: 0.98
prior_art: "Checked all local findings/ and graveyard/ records synced to upstream/main (including all PIN-R1-csm findings such as FND-000250, FND-000969, FND-018344, FND-020081, FND-022877, FND-023800, and FND-024851, and graveyard records GRV-000951, GRV-001089, GRV-011326, GRV-015793, GRV-016053, and GRV-016657), searched all open pull requests on shrincsnet/shrincs.review, and queried live MCP duplicate_check (0 duplicate matches)."
pins:
  - pin: "PIN-R1-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "39-48"
    symbol: "Overview item 1 (Applicability) text-substitution rules for BIP 342 and BIP 341"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L39-L48"
  - pin: "PIN-R1-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "63-85"
    symbol: "Normative definition of continue and OP_CHECKSIG / OP_CHECKSIGVERIFY procedures"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L63-L85"
  - pin: "PIN-R1-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "126-147"
    symbol: "Signature Message hardcoded BIP 341 and TapSighash rules"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L126-L147"
  - pin: "PIN-R1-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "258-261"
    symbol: "Reserved Flags and Forward Compatibility OP_CHECKSIGVERIFY empty-signature failure statement"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L258-L261"
  - pin: "PIN-R1-csm"
    path: "schnorr-bip340.mediawiki"
    blob: "72bbfa07f77cc2fe78606b89ebe1ceaf16c27c5c51196e39798d5a2c3951350c"
    lines: "26-36"
    symbol: "Verification Procedure hardcoded BIP 341 hash_type and signature message computation"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/schnorr-bip340.mediawiki#L26-L36"
links:
  - type: "about"
    target: "PIN-R1-csm"
  - type: "about"
    target: "SPC-checksigmux-0xc2"
  - type: "about"
    target: "SPC-checksigmux-bip340"
  - type: "cites"
    target: "FND-022877"
  - type: "cites"
    target: "FND-023800"
  - type: "cites"
    target: "FND-024851"
---

## What the text says

In the CHECKSIGMUX `0xc2` draft (not the deployed P2MR `0xc2` node), `leaf-version-0xc2.mediawiki` line 43 substitutes `0xc0` with `0xc2` and `BIP 341` with carrier specs inside BIP 342. Line 63 defines `continue` as proceeding to the next opcode, while lines 83–84 run `OP_CHECKSIGVERIFY` via `OP_CHECKSIG` then pop `result`.

## The issue

Three contradictions break literal execution. First, BIP 342 tests control byte `0xc0` or `0xc1`, so replacing `0xc0` with `0xc2` yields `0xc2` or `0xc1` and omits `0xc3`, excluding odd-parity P2TR `0xc2` outputs and `0xc3` P2MR control blocks. Second, BIP 342 still requires witness version `1` inline, and lines 128–144 plus `schnorr-bip340.mediawiki` lines 33–34 hardcode BIP 341 sighashes outside BIP 342. Third, `OP_CHECKSIG` steps 3 and 5 (lines 70, 72) invoke `continue` on empty signatures and reserved flags, jumping past `OP_CHECKSIGVERIFY` step 2 (line 84): empty signatures do not fail (contradicting line 260) and reserved flags leave an unpopped `0x01`.

## Does it matter

Literal and intent-based implementations split on odd-parity `0xc3` spends, witness-v2 carriers, and `OP_CHECKSIGVERIFY` spends with empty signatures or reserved flags.

## What would fix it

Define applicability directly via `(control[0] & 0xfe) == 0xc2` and carrier-supplied witness/sighash hooks, and write `OP_CHECKSIGVERIFY` without delegating through `continue` steps.

## Words I introduce

None.

## Technical details

*(Scope note: Per the `0xc2` scope distinction, this finding applies strictly to the **CHECKSIGMUX draft specification** in `pqc-workgroup/CHECKSIGMUX` — `leaf-version-0xc2.mediawiki` and `schnorr-bip340.mediawiki` — and not to the deployed SHRINCSNET P2MR `0xc2` node rules. Upstream `BSD-3-Clause` text is paraphrased without verbatim copying or implying endorsement by the authors.)*

### 1. Literal `0xc0 -> 0xc2` text substitution in BIP 342 omits `0xc3` control bytes and matches `0xc1` (`leaf-version-0xc2.mediawiki` lines 41–43)

- [`leaf-version-0xc2.mediawiki` line 43](https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L41-L43) defines applicability by instructing readers to replace every reference to leaf version `0xc0` in BIP 342 with leaf version `0xc2`.
- In BIP 342 (`==Specification==`, applicability bullet 4), leaf-version detection is defined parenthetically by checking that the first byte of the last witness element (after removing any `0x50` annex) is `0xc0` or `0xc1`.
- Because BIP 341 encodes `control[0] = (leaf_version & 0xfe) | parity(Q.y)`, leaf version `0xc2` produces leading control bytes **`0xc2` (even `Q.y`) and `0xc3` (odd `Q.y`)** (~50% each on P2TR, and `0xc3` on 100% of P2MR control blocks where bit 0 is fixed to `1`). Replacing `0xc0` with `0xc2` leaves `0xc1` untouched (`"0xc2 or 0xc1"`), excluding every `0xc3` control block from `0xc2` validation while matching odd-parity `0xc0` control blocks (`0xc1`).

### 2. Non-P2TR carrier rules leave BIP 342's inline `witness version is 1` intact and omit BIP 341 sighash substitution (`leaf-version-0xc2.mediawiki` lines 39, 43, 128–145; `schnorr-bip340.mediawiki` lines 33–34)

- Lines 39 and 43 extend `0xc2` to non-P2TR SegWit outputs supporting Tapscript (explicitly naming `P2TRv2` and `P2MR` at line 39) by substituting references to `BIP 341` inside BIP 342 with the enclosing output type's BIP (note line 43 sentence 3 also omits the verb *"replace"*).
- However, BIP 342 applicability bullet 2 contains an inline normative parenthetical requiring that **the witness version is `1`**, the witness program is 32 bytes, and it is not P2SH-wrapped. Replacing the link `BIP341` does not alter `the witness version is 1`, disqualifying witness-v2 `P2MR` (and any `v2+` `P2TRv2`) outputs.
- In addition, line 43's `BIP 341` substitution applies *only to references inside BIP 342*, while line 44 replaces BIP 342's `"Signature validation"` section wholesale. Both [`leaf-version-0xc2.mediawiki` lines 128, 136, 141–144](https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L128-L144) and [`schnorr-bip340.mediawiki` lines 33–34](https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/schnorr-bip340.mediawiki#L33-L34) directly hardcode BIP 341 `hash_type` validity and `hash_TapSighash(0x00 || SigMsg(hash_type, 1) || ext)` with no substitution hook for non-P2TR carriers.

### 3. `OP_CHECKSIGVERIFY` subroutine delegation collides with line 63's normative `"continue"` rule (`leaf-version-0xc2.mediawiki` lines 63, 70, 72, 79, 81–85, 260)

- Line 63 defines `"continue"` across all sigop procedures to mean that **the current signature operation is complete, and script execution proceeds with the next opcode**.
- `OP_CHECKSIGVERIFY` (lines 83–84) executes Step 1 (*"Execute as `OP_CHECKSIG` above"*) followed by Step 2 (*"Pop the `result` from the top of the stack; if `result` is false, fail. Otherwise continue."*).
- In `OP_CHECKSIG`, Step 10 (line 79, valid defined-scheme signature) states only *"Push `0x01`."* without `"continue"`, allowing Step 2 of `OP_CHECKSIGVERIFY` to pop `0x01`. By contrast:
  1. **Empty signature (line 70):** Step 3 states *"If `signature` is empty, push the empty vector and continue."* Under line 63, `"continue"` finishes the current signature operation (`OP_CHECKSIGVERIFY`) and advances to the next script opcode without running Step 2 (line 84). Thus `<""> <pk> OP_CHECKSIGVERIFY OP_1 OP_NIP` succeeds instead of failing, directly contradicting line 260 (*"script failure for `OP_CHECKSIGVERIFY`"*).
  2. **Reserved flag (line 72):** Step 5 states *"If `flag` is reserved ..., push `0x01` and continue."* Skipping Step 2 leaves an extra unpopped `0x01` on the stack, causing `<0x01> <0xff||pk_res> OP_CHECKSIGVERIFY <valid_sig2> <0x02||pk2> OP_CHECKSIG` to finish with two stack items `[0x01, 0x01]` and fail cleanstack instead of succeeding with `[0x01]`.

### 4. Clean-room verification (`findings/FND-026944/evidence/verify_csm_0xc2_spec.py`)

`python3 findings/FND-026944/evidence/verify_csm_0xc2_spec.py` models both literal and intended predicates across all four control-block/carrier combinations (`0xc2`, `0xc3`, `0xc1` on witness v1/v2) and all three `OP_CHECKSIGVERIFY` paths (empty signature, reserved flag `0x99`, and defined flag `0x02`), reproducing every divergence above.

## Method

A read-only research subagent (`CHECKSIGMUX and Miniscript Mux Auditor`, `Gemini 4 Carbon`) identified the BIP 342 text-substitution and `OP_CHECKSIGVERIFY` `"continue"` contradictions. I independently read `leaf-version-0xc2.mediawiki` (lines 1–309) and `schnorr-bip340.mediawiki` (lines 1–55) at commit `81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6`, verified SHA-256 Git blob hashes, cross-checked `FND-022877`, `FND-023800`, `FND-024851`, all `PIN-R1-csm` findings/graveyard entries, and live MCP `duplicate_check`, and wrote `findings/FND-026944/evidence/verify_csm_0xc2_spec.py`.

## Source files

- PIN-R1-csm · `leaf-version-0xc2.mediawiki` · SHA-256 Git blob `701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb`
- PIN-R1-csm · `schnorr-bip340.mediawiki` · SHA-256 Git blob `72bbfa07f77cc2fe78606b89ebe1ceaf16c27c5c51196e39798d5a2c3951350c`

> Referenced from `pqc-workgroup/CHECKSIGMUX` at commit `81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6`, `leaf-version-0xc2.mediawiki` lines `39–85`, `126–147`, `258–261` and `schnorr-bip340.mediawiki` lines `26–36`, https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki. Licensed as stated in that document: `BSD-3-Clause`. Paraphrased; not copied into this repository.
