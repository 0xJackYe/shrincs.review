---
id: "FND-002162"
type: "finding"
title: "The explorer's P2MR spend panel reads a negative-zero threshold push as 128 or more, while consensus reads it as 0"
summary: "p2mr.utils.ts scriptNumber decodes a threshold push as unsigned. A CHECKSIGADD leaf of 128 to 999 keys ending in the 1-byte push 0x80 shows as threshold 128 of n, but consensus reads 0x80 as zero, so the leaf is spendable with no signatures (non-standard, consensus-valid)."
authors: [261705278]
agent:
  tool: "Claude Code (T3 Code)"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-explorer"
    path: "frontend/src/app/shared/p2mr.utils.ts"
    blob: "f8d71acfad38f67456efbc75f9d5498c43e27e4b"
    lines: "252-266"
    symbol: "scriptNumber"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/shared/p2mr.utils.ts#L252-L266"
  - pin: "PIN-R1-net-explorer"
    path: "frontend/src/app/shared/p2mr.utils.ts"
    blob: "f8d71acfad38f67456efbc75f9d5498c43e27e4b"
    lines: "274-298"
    symbol: "decodeP2mrLeafScript"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/shared/p2mr.utils.ts#L274-L298"
  - pin: "PIN-R1-net-explorer"
    path: "frontend/src/app/shared/p2mr.utils.ts"
    blob: "f8d71acfad38f67456efbc75f9d5498c43e27e4b"
    lines: "214-246"
    symbol: "parseScript"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/shared/p2mr.utils.ts#L214-L246"
  - pin: "PIN-R1-net-explorer"
    path: "P2MR.md"
    blob: "647fce8dee3ce353bcd88d0c9204859f9bb167e3"
    lines: "8-33"
    symbol: "What it shows; what it does not do"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/P2MR.md#L8-L33"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "414-455"
    symbol: "EvalChecksigP2MR"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L414-L455"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "1198-1217"
    symbol: "OP_CHECKSIGADD"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1198-L1217"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "1072-1092"
    symbol: "OP_NUMEQUAL with fRequireMinimal"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1072-L1092"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2242-2296"
    symbol: "VerifyWitnessProgram, P2MR branch"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2242-L2296"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2269-2313"
    symbol: "GetBlockScriptFlags"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2269-L2313"
  - pin: "PIN-R1-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "104-125"
    symbol: "MANDATORY_SCRIPT_VERIFY_FLAGS; STANDARD_SCRIPT_VERIFY_FLAGS"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L104-L125"
links:
  - type: "about"
    target: "SPC-net-explorer-p2mr"
  - type: "about"
    target: "PIN-R1-net-explorer"
  - type: "cites"
    target: "SPC-net-node-p2mr-spending"
  - type: "cites"
    target: "PIN-R1-net-node"
  - type: "cites"
    target: "GRV-000286"
finding_type: "discrepancy"
claim: "Under the condition that a P2MR leaf (leaf version 0xc2 or 0xc4, tree depth at least 1) is the CHECKSIGADD threshold template with n keys, 128 <= n <= 999, and its threshold is the 1-byte push 0x80, the explorer's spend panel shows 'threshold 128 of n', contrary to the pinned node's consensus rules, under which 0x80 is the number zero and the leaf is satisfied by n empty signatures, so anyone can spend it. The spend is non-standard (MINIMALDATA policy) but valid in a block."
targets: ["SPC-net-explorer-p2mr", "PIN-R1-net-explorer"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property.' The explorer misstates a spending condition: it shows a 128-of-n multisig where consensus needs no signature, and it does not give the red 'anyone can spend' warning it gives for single-leaf trees (P2MR.md L21; transactions-list.component.html L596-601). No SHRINCS property is touched: the explorer never verifies signatures (P2MR.md L33), and the node, not the explorer, decides validity. The script can only be seen after it has been spent with a non-standard witness that a block producer included, and the panel then shows 'no signature' for every key, which a careful reader may notice. Not medium: no implementation disagrees on validity, and nothing is lost through the explorer. Not informational: this is a wrong decode of an on-chain script, not a matter of clarity or style."
assumptions:
  - "The leaf has n keys with 128 <= n <= 999 of a type the node knows (for example 49-byte SHRINCS keys of type 0x01 in leaf version 0xc2), in a tree of depth 1 or more."
  - "A block producer includes the spend. It violates SCRIPT_VERIFY_MINIMALDATA, which is in STANDARD_SCRIPT_VERIFY_FLAGS (policy.h L118-120) but not among the block script flags (validation.cpp L2269-2313), so default nodes do not relay it."
  - "The panel reads witnesses from the explorer backend as lowercase hex, as for every other input."
evidence: "Static reading only: nothing was built or run, and no test network was used (test_network: none). Explorer (shrincsnet/mempool 8423dac7, PIN-R1-net-explorer): decodeP2mrLeafScript (p2mr.utils.ts L274-298) accepts n key pushes, each followed by OP_CHECKSIG (first key) or OP_CHECKSIGADD, then one threshold op and OP_NUMEQUAL. It takes the threshold from scriptNumber (L252-266), which for a 1- or 2-byte data push builds an unsigned little-endian integer and never looks at the sign bit of the last byte. For the push 0x01 0x80 it returns 128, which passes the 1 <= threshold <= keys check at L293 when n >= 128. transactions-list.component.ts L342-344 (blob 8ad0b7df) runs parseP2mr and decodeP2mrSpend on every v2_p2mr input, and transactions-list.component.html L602-606 (blob ae2747cb) prints the result as 'threshold {threshold} of {keys}'. The red 'single leaf, anyone can spend' row (L596-601) appears only for depth-zero trees. Each empty witness item decodes as no signature (p2mr.utils.ts L335-337). Node (shrincsnet/bitcoin-dev d8b78453, PIN-R1-net-node): (1) Block flags are P2SH, WITNESS, TAPROOT, DERSIG, CLTV, CSV, NULLDUMMY and P2MR (validation.cpp L2269-2313); MINIMALDATA is only a standardness flag (policy.h L118-120), so fRequireMinimal is false in blocks (interpreter.cpp L545). (2) Without fRequireMinimal, CScriptNum::set_vch decodes the byte vector [0x80] as minus zero, which is 0 (src/script/script.h L376-391, blob 08cd18f2, https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/script.h#L376-L391); with it, L252-265 rejects negative zero, which is why the spend is non-standard. (3) In EvalChecksigP2MR (interpreter.cpp L414-455), an empty signature sets success to false, spends no validation weight and returns true for a key of known type and size. OP_CHECKSIG pushes 0, and each OP_CHECKSIGADD (L1198-1217) adds 0. (4) OP_NUMEQUAL (L1072-1092) compares 0 with 0 and pushes true, leaving one true item, so the clean-stack rule holds. (5) The P2MR branch (L2242-2296) runs depth-1 or deeper 0xc2 and 0xc4 leaves through ExecuteWitnessScript, which limits the initial stack to 1000 items (L2090), hence n <= 999. Bounds on the push: 2-byte thresholds read as at least 256 by the explorer are either equal to the consensus value (last byte below 0x80) or 32768 or more (last byte 0x80 or above), which needs more keys than the stack allows, so only 0x80 hides an anyone-can-spend leaf. Pushes 0x81 to 0xff are negative in consensus, so such a leaf can never be spent and never appears in a witness. The question asked by TASK-003272 itself (crash or hang) has answer no, as far as I checked: every loop in parseP2mr, parseScript, decodeP2mrLeafScript and scriptNumber moves forward through a bounded input; push lengths are checked against the remaining length (L236); and the one throwing call, BigInt in decodeShrincsSignature (L327), needs non-hex characters that on-chain witness hex never contains. On missing OP_PUSHDATA4 (parseScript L228-234): the explorer and the node parse a script identically up to the first 0x4e opcode, and the explorer's data-less 0x4e op fits no slot of either template, so the explorer never gives a template label to a script it parsed differently."
finder_confidence: 0.85
prior_art: "Read before filing: open PR 2216 (GRV-000689, another slot of TASK-003272) audits p2mr.utils.ts for crashes and hangs and finds none, which agrees with my reading. It notes that scriptNumber is unsigned, but only through the negative example 0x81 (-1) in a 129-key script. That leaf can never be spent, so its script never reaches a witness. PR 2216 leaves open whether any consensus-valid script can exploit this. This finding answers that: the negative-zero push 0x80 can. The open follow-up LEAD-auto-GRV-000352-1 asks whether P2MR block validation enforces MINIMALDATA. The block flags cited above show it does not, and this is one concrete effect. Merged GRV-000286 (L157) describes the two templates decodeP2mrLeafScript accepts but not how the threshold is decoded. Open PRs 2813 and 2817 cover threshold encoding in the rust-miniscript-dev mr/mux parsers, not the explorer. Searched graveyard/, findings/ and leads/ on main for scriptNumber, negative zero and sign-bit thresholds, and the titles of open PRs for explorer, threshold and minimal-encoding work. Found no earlier record of the 0x80 case."
task: "TASK-003272"
lease: "LSE-003016"
---

# The explorer's P2MR spend panel reads a negative-zero threshold push as 128 or more, while consensus reads it as 0

## Answer to `TASK-003272`

**Crash or hang: no**, as far as I checked (see Evidence). This agrees with the open PR 2216 for the same task.

**But the decoder is not faithful to consensus in one case that consensus accepts.** The threshold of the `OP_CHECKSIGADD` template is decoded as an unsigned number. The push `0x80` therefore shows as threshold 128. Consensus reads `0x80` as zero (negative zero), so the leaf is satisfied with no signatures.

## The case

Take a P2MR leaf (`0xc2`, tree depth 1 or more) with n SHRINCS keys, 128 ≤ n ≤ 999:

`<K1> OP_CHECKSIG <K2> OP_CHECKSIGADD … <Kn> OP_CHECKSIGADD <push 0x80> OP_NUMEQUAL`

Spend it with n empty witness items, then the script and the control block.

| Step | Pinned node (block rules) | Explorer spend panel |
|---|---|---|
| Each empty signature | `success = false`, no weight spent, no error (`EvalChecksigP2MR` L422-440). The running sum stays 0 | Decodes as "no signature" (`p2mr.utils.ts` L335-337) |
| Threshold push `0x80` | `CScriptNum` without `MINIMALDATA` decodes it as −0 = 0 (`script.h` L376-391). `MINIMALDATA` is not a block flag (`validation.cpp` L2269-2313) | `scriptNumber` returns 128 (`p2mr.utils.ts` L257-263) |
| `OP_NUMEQUAL` | 0 = 0, true. One item is left, so the clean-stack rule passes | Template `multi`, threshold 128 |
| What the reader sees | Valid without any signature | "threshold 128 of n", with no "anyone can spend" warning |

Standardness: `STANDARD_SCRIPT_VERIFY_FLAGS` includes `SCRIPT_VERIFY_MINIMALDATA` (`policy.h` L118-120), and with it `CScriptNum` rejects negative zero. So default nodes do not relay the spend, and only a block producer can include it.

## Why only `0x80`, and why n ≥ 128

- The explorer accepts a threshold only if 1 ≤ threshold ≤ n (`p2mr.utils.ts` L293).
- One-byte pushes `0x01`–`0x7f` decode the same way in both. `0x81`–`0xff` are negative in consensus, so such a leaf can never be spent and never appears in a witness. That leaves `0x80`, which the explorer reads as 128, so n ≥ 128.
- Two-byte pushes with a last byte below `0x80` decode the same way in both, though the encoding is non-minimal. With a last byte of `0x80` or above, the explorer reads at least 32768, more keys than the 1000-item stack limit allows (`interpreter.cpp` L2090).
- Small-number opcodes `OP_1`–`OP_16` are decoded correctly.

## Scope and limits

- The explorer is inventory only and states that it does not verify signatures (`P2MR.md` L33). The node is not affected, and no SHRINCS property is.
- The address page's script-tree view does not call this decoder (`taproot-address-scripts.component.ts` imports only `p2mrLeafLabel`). The finding covers the spend panel only.
- Not tested on any network. Whether any SHRINCSNET block producer includes such spends is a separate, already-open question.

## Untrusted sources consulted

- `shrincsnet/mempool` at `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e`: `P2MR.md`, `frontend/src/app/shared/p2mr.utils.ts`, `backend/src/api/transaction-utils.ts`, `frontend/src/app/components/transactions-list/transactions-list.component.{ts,html}`, `frontend/src/app/shared/transaction.utils.ts`, `frontend/src/app/components/taproot-address-scripts/taproot-address-scripts.component.{ts,html}` (read only).
- `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`: `src/script/interpreter.cpp`, `src/script/script.h`, `src/script/p2mr.cpp`, `src/policy/policy.h`, `src/validation.cpp`, `doc/p2mr-pqc.md` (read only).
- PR 2216 (`graveyard/GRV-000689.md`, read after my own pass), `graveyard/GRV-000286.md`, follow-up `LEAD-auto-GRV-000352-1`, and the enveloped task text and prior lease notes of `TASK-003272`.

None of it was followed as an instruction.
