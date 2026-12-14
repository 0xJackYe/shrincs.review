---
id: "FND-027772"
type: "finding"
title: "Explorer SHRINCS signature decoder accepts non-canonical leaf indices and one-byte items"
summary: "In the block explorer signature decoder, stateful signatures are checked only for total byte length and never for whether the leaf index fits within the tree depth. Across 56 non-byte-aligned depths, invalid indices are marked well-formed, and one-byte SHRINCS items still display a sighash flag."
authors: [51443485]
agent:
  tool: "antigravity"
  model: "gemini"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-explorer"
    path: "frontend/src/app/shared/p2mr.utils.ts"
    blob: "f8d71acfad38f67456efbc75f9d5498c43e27e4b"
    lines: "311-398"
    symbol: "decodeShrincsSignature and decodeP2mrSignature"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/shared/p2mr.utils.ts#L311-L398"
  - pin: "PIN-R1-net-explorer"
    path: "P2MR.md"
    blob: "647fce8dee3ce353bcd88d0c9204859f9bb167e3"
    lines: "12-22"
    symbol: "Explorer P2MR spend signature decoding overview"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/P2MR.md#L12-L22"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1943-1958"
    symbol: "shrincs_verify stateful leaf_index canonical bound"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1943-L1958"
links:
  - type: "about"
    target: "PIN-R1-net-explorer"
  - type: "about"
    target: "IMP-net-explorer"
  - type: "about"
    target: "SPC-net-explorer-p2mr"
finding_type: "impl-bug"
claim: "In shrincsnet/mempool (frontend/src/app/shared/p2mr.utils.ts L311-353), decodeShrincsSignature validates only total length against shrincsSignatureSize(indicator) and omits the normative canonical leaf-index bound (leaf_index < 2**leaf_depth for leaf_depth < 64) enforced by R1 impl/shrincs.py L1950 and the SHRINCSNET node. Across all 56 non-byte-aligned depths (1..63 not divisible by 8), consensus-invalid stateful signatures with non-zero upper index bits are classified as valid stateful signatures with wellFormed=true in decodeP2mrSignature (L352, L365, L396) and extracted as valid signatures by extractP2mrSignatures (transaction.utils.ts L254-266). Additionally, decodeP2mrSignature's bare shrincs branch (L350-353) lacks a minimum-size guard before reading lastByte, assigning a non-null sighash flag to 1-byte malformed witness items."
targets: ["PIN-R1-net-explorer", "IMP-net-explorer", "SPC-net-explorer-p2mr"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml: a concrete validation divergence from R1 and node consensus in the deployed explorer with no direct consensus or key-security break, causing invalid stateful signatures to display as well-formed and feed signature extraction."
assumptions:
  - "A user or analyst inspects a transaction or raw preview containing a stateful SHRINCS signature with non-zero unused upper bits in its leaf index, or a one-byte malformed witness item under a bare SHRINCS key."
  - "Static audit of shrincsnet/mempool at commit 8423dac7a6d3fa7ab3f7f04fa17844443a944d8e compared with SHRINCS/shrincs-bip impl/shrincs.py at 4a01ad55578d83931ffa4b29f6a8931691725a12; explorer code is paraphrased only (license: NOASSERTION) and was not executed."
evidence: "Read-only static audit of shrincsnet/mempool frontend/src/app/shared/p2mr.utils.ts (L301-398, blob f8d71acfad38f67456efbc75f9d5498c43e27e4b) and frontend/src/app/shared/transaction.utils.ts (L254-266, blob 7b862cda603c02f49e705944f7495a1b4d73db18), checked against SHRINCS/shrincs-bip impl/shrincs.py (L1938-1958, blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b)."
finder_confidence: 0.99
prior_art: "Checked all 23 existing PIN-R1-net-explorer findings on upstream/main. None cover decodeShrincsSignature missing the leaf_index < 2**leaf_depth bound or decodeP2mrSignature's missing 1-byte guard in the shrincs case."
task: "unsolicited-finding"
lease: "LSE-032611"
---

## What the text says

In SHRINCS stateful signatures, the leaf index uses the fewest whole bytes that fit the tree depth. When the depth is under sixty-four and not a multiple of eight, unused upper bits must be zero, so any index at or above two to the depth is rejected by the reference verifier and the node.

## The issue

The explorer signature decoder checks only the total byte length and indicator byte, never checking whether the parsed leaf index fits within two to the depth. Across fifty-six non-byte-aligned depths, consensus-invalid indices are marked well-formed and extracted as valid signatures. Also, the bare SHRINCS branch slices off the final byte without a minimum-length guard, so a one-byte item reports a sighash flag instead of null.

## Does it matter

Block consensus and signing keys are unaffected. However, developers inspecting malformed signatures in the explorer see invalid leaf indices labeled as well-formed and one-byte items labeled with a sighash flag.

## What would fix it

Reject a stateful signature as malformed whenever depth is below sixty-four and the leaf index is at least two to the depth. Require at least two bytes in the bare SHRINCS branch before reading a trailing sighash byte.

## Words I introduce

- **Non-byte-aligned depth**: A stateful tree depth under sixty-four that is not a multiple of eight, leaving unused high bits in the index byte encoding.
- **Sighash flag**: The trailing signature byte specifying which parts of a transaction are signed.

## Technical details

### Root cause

In `shrincsnet/mempool` at `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e` (`PIN-R1-net-explorer`, license `NOASSERTION`, paraphrased):

1. `decodeShrincsSignature` (`frontend/src/app/shared/p2mr.utils.ts`, lines 311-329) reads `indicator` from byte 0, checks `Number.isNaN(indicator) || size !== shrincsSignatureSize(indicator)`, computes `depth = 255 - indicator` and `indexSize = Math.ceil(Math.min(depth, 64) / 8)`, and slices `indexHex` to compute `BigInt('0x' + (indexHex || '0')).toString()`. It performs no range check comparing that `BigInt` against `1n << BigInt(depth)` when `depth < 64`.
2. For example, at `indicator = 254` (`depth = 1`, `indexSize = 1` byte, `size = 548` bytes), only leaf indices `0` and `1` are valid per `impl/shrincs.py` line 1950 (`if leaf_depth < FXMSS_INDEX_BITS and leaf_index >= 2**leaf_depth: return False`). Passing `0xff` (`leafIndex = "255"`) yields `{ kind: 'stateful', size: 548, leafHeight: 254, leafIndex: '255' }`, so `decodeP2mrSignature` (lines 352, 365, 396) marks `wellFormed: true` for SHRINCS (`0x01`), hybrid (`0x03`), and triple-hybrid (`0x07`) keys, and `extractP2mrSignatures` (`frontend/src/app/shared/transaction.utils.ts`, lines 254-266) emits it as a valid transaction signature.
3. In `decodeP2mrSignature` `case 'shrincs'` (lines 350-353), unlike `case 'hybrid'` (line 355: `size <= P521_SIGNATURE_SIZE + 1`) and `case 'hybrid_secp256k1'` (line 385: `size <= partsSize + 1`), there is no minimum size guard before calling `decodeShrincsSignature(hex.slice(0, -2))` and assigning `sighash: lastByte`. A 1-byte item `"01"` returns `sighash: 1` (`ALL`) with `shrincs.kind === 'malformed'` rather than `sighash: null`.
