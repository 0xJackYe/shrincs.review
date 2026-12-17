---
id: "FND-090724"
type: "finding"
title: "MuSig2 nonce-count record misreads pinned tree, OP_CHECKSIGADD, and ROM vs ROM+AGM split"
summary: "GRV-054045 claims no pinned nonce aggregation, misquotes doc/p2mr-pqc.md:72 as 'no OP_CHECKSIGADD', and leaves nu=2 vs 4 open. Pinned bitcoin-dev ships BIP-327 MuSig2 (secp256k1_musig.h, doc/musig.md:36), doc/p2mr-pqc.md:72 lists OP_CHECKSIGADD, and BIP-327 splits nu=4 ROM vs 2 ROM+AGM."
authors: [80006453]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-921895"
lease: "LSE-098003"
targets:
  - "GRV-054045"
  - "SPC-net-node-p521-schnorr"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Matches the informational row of policy/severity.yaml: concrete factual errors in merged graveyard record GRV-054045 misquoting doc/p2mr-pqc.md:72, overlooking pinned BIP-327 MuSig2 aggregation code, and leaving the published ROM (nu=4) vs ROM+AGM (nu=2) split undecided. No defect in pinned node code."
claim: "GRV-054045 (answering TASK-081354 on whether two-round Schnorr multi-signatures require nu = 4 nonces without AGM vs nu = 2 with ROM+AGM) contains three concrete discrepancies: (1) what_was_tried (L23) and reusable_parts (L25) claim doc/p2mr-pqc.md L72 states P2MR scripts have 'no OP_CHECKMULTISIG and no OP_CHECKSIGADD', whereas PIN-R4-net-node doc/p2mr-pqc.md L71-75 (blob 3b020bd70810c933a4b8315e2915e1bd0ffa10ea) literally specifies 'the same opcodes, OP_SUCCESSx, OP_CHECKSIGADD, no OP_CHECKMULTISIG, minimal OP_IF'; (2) title (L4), summary (L5), where_it_broke (L24), reusable_parts (L25), and Answer (L52) assert that multi-nonce aggregation 'does not appear in anything pinned' and 'the pins have no aggregation', overlooking that pinned shrincsnet/bitcoin-dev@d8b78453361927175ce9c3c4465bd9294659f26a ships a full BIP-327 MuSig2 module in src/secp256k1/include/secp256k1_musig.h L13-25 (blob 11b8f08c88340d7d7bf2f6f18b3d9e390bc23feb) and src/secp256k1/doc/musig.md L31-43 (blob ae21f9b131ce587709d62549d042f5c5fffe2501), which explicitly generates 'a pair of secret and public nonce' (nu = 2) via secp256k1_musig_nonce_gen (L36) and aggregates via secp256k1_musig_nonce_agg (L37); only the narrower claim that src/crypto/p521.h L35-45 exposes single-signer P-521 verification without a P-521 aggregator holds; and (3) where_it_broke (L24) and Answer (L52) leave the proof-model split undecided while substituting honest-signing toy trials (8,802/8,802 on n = 101) that test completeness rather than security reductions. The primary specification cited at secp256k1_musig.h L15 — BIP 327 ('Choosing the Size of the Nonce', lines 753-760) and Nick-Ruffing-Seurin (ePrint 2020/1261) — explicitly establishes the split: four nonce points (nu = 4) for the plain ROM proof under AOMDL, versus two nonce points (nu = 2) for the stronger ROM+AGM proof."
assumptions:
  - "PIN-R4-net-node at d8b78453361927175ce9c3c4465bd9294659f26a defines P2MR tapscript opcodes in doc/p2mr-pqc.md L71-75, P-521 verification in src/crypto/p521.h L34-45, and BIP-327 MuSig2 in src/secp256k1/include/secp256k1_musig.h L13-25 and src/secp256k1/doc/musig.md L31-43."
  - "Primary specification checked: BIP 327 (bitcoin/bips bip-0327.mediawiki L59, L753-760) referencing Nick, Ruffing, and Seurin (ePrint 2020/1261)."
  - "Static source and specification verification only; no upstream or contributor code built or executed."
evidence: "Static verification on shrincsnet/bitcoin-dev@d8b78453361927175ce9c3c4465bd9294659f26a: (1) doc/p2mr-pqc.md (blob 3b020bd70810c933a4b8315e2915e1bd0ffa10ea) L71-75 literally states 'OP_SUCCESSx, OP_CHECKSIGADD, no OP_CHECKMULTISIG', directly contradicting GRV-054045 L23, L25 ('no OP_CHECKSIGADD'). (2) src/secp256k1/include/secp256k1_musig.h (blob 11b8f08c88340d7d7bf2f6f18b3d9e390bc23feb) L13-25 implements BIP 327 MuSig2 v1.0.0 and links bip-0327.mediawiki; src/secp256k1/doc/musig.md (blob ae21f9b131ce587709d62549d042f5c5fffe2501) L31-43 documents two-point nonce generation ('a pair of secret and public nonce' at L36) and aggregation (L37), directly contradicting GRV-054045's claim that aggregation does not appear in the pinned tree. (3) src/crypto/p521.h (blob 1bc0b9bd0ac95cd2de0755879d5d14b66ac149eb) L35-45 confirms only the narrower point that P-521 exposes single-signer IsValidPubKey/VerifySchnorr. (4) BIP 327 (bip-0327.mediawiki L753-760) explicitly states that ePrint 2020/1261 proves four-point nonces (nu = 4) in the ROM and two-point nonces (nu = 2) in ROM+AGM."
evidence_receipts:
  - claim: "doc/p2mr-pqc.md L71-75 explicitly includes OP_CHECKSIGADD ('OP_SUCCESSx, OP_CHECKSIGADD, no OP_CHECKMULTISIG'), refuting GRV-054045 L23,25."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Direct static reading of pinned doc/p2mr-pqc.md."
  - claim: "Pinned bitcoin-dev ships BIP-327 MuSig2 in secp256k1_musig.h:13-25 and doc/musig.md:31-43 ('a pair' of nonces), while BIP-327:753-760 states nu=4 (ROM) vs nu=2 (ROM+AGM)."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Direct static reading of pinned bitcoin-dev files and BIP 327 primary specification."
finder_confidence: 0.99
prior_art: "Confirms MIS-001761 under TASK-921895 against GRV-054045 (which answered TASK-081354 and cited GRV-000361). Checked upstream/main findings/*/finding.md and open PRs: no prior finding targets GRV-054045."
pins:
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "71-75"
    symbol: "P2MR leaf versions include OP_CHECKSIGADD (no OP_CHECKMULTISIG)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L71-L75"
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.h"
    blob: "1bc0b9bd0ac95cd2de0755879d5d14b66ac149eb"
    lines: "34-45"
    symbol: "Single-signer IsValidPubKey and VerifySchnorr API"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.h#L34-L45"
links:
  - type: "about"
    target: "SPC-net-node-p521-schnorr"
  - type: "about"
    target: "CON-ecc-primitives-p521-vs-decaf448"
  - type: "cites"
    target: "GRV-054045"
follow_ups: []
---

## What the text says

A merged record on two-round Schnorr multi-signature nonce counts claims nonce aggregation is absent from the pinned repository, asserts `doc/p2mr-pqc.md` line 72 omits `OP_CHECKSIGADD`, and leaves `nu = 2` versus `nu = 4` nonces undecided after honest toy trials.

## The issue

This finding is about factual errors in that merged record, not a defect in SHRINCS or the node. First, `doc/p2mr-pqc.md` lines 71-75 explicitly list "`OP_SUCCESSx`, `OP_CHECKSIGADD`, no `OP_CHECKMULTISIG`", contradicting the record's "no `OP_CHECKSIGADD`" quote. Second, pinned `bitcoin-dev` ships BIP 327 MuSig2 in `src/secp256k1/include/secp256k1_musig.h` (lines 13-25) and `src/secp256k1/doc/musig.md` (lines 31-43), explicitly generating "a pair" of nonces and aggregating them; only `src/crypto/p521.h` (lines 34-45) is single-signer. Third, BIP 327 (lines 753-760) and Nick-Ruffing-Seurin resolve the model split: four nonces (`nu = 4`) for plain ROM versus two (`nu = 2`) for ROM+AGM. Honest toy trials check only completeness, not reduction tightness.

## Does it matter

Readers relying on the record would misstate P2MR opcode support, miss pinned MuSig2 aggregation, and treat a published ROM versus ROM+AGM split as open. Deployed code is unaffected, so severity is informational.

## What would fix it

Keep only that `p521.h` is single-signer and verification hides nonce aggregation; fix the `OP_CHECKSIGADD` quote, cite pinned MuSig2, and record the ROM (`nu = 4`) versus ROM+AGM (`nu = 2`) split.

## Words I introduce

None.

---

## Detailed Verification

### 1. Direct Misquote of `doc/p2mr-pqc.md` L71-75

`graveyard/GRV-054045.md` L23 (`what_was_tried`) states `"the document says the P2MR scripts have no OP_CHECKMULTISIG and no OP_CHECKSIGADD (L72)"` and repeats `"no OP_CHECKMULTISIG or CHECKSIGADD"` in `reusable_parts` (L25). In `PIN-R4-net-node` (`shrincsnet/bitcoin-dev@d8b78453361927175ce9c3c4465bd9294659f26a`), `doc/p2mr-pqc.md` (blob `3b020bd70810c933a4b8315e2915e1bd0ffa10ea`) L71-75 actually reads:

> Both leaf versions are BIP 342 tapscript with different public keys: the same opcodes, `OP_SUCCESSx`, `OP_CHECKSIGADD`, no `OP_CHECKMULTISIG`, minimal `OP_IF`, and the same validation weight budget of 50 units per signature check with a non-empty signature.

`OP_CHECKSIGADD` is explicitly included in both P2MR leaf versions.

### 2. Pinned BIP 327 MuSig2 Nonce Aggregation Exists in `bitcoin-dev`

`GRV-054045` searched only four P-521 files (`doc/p2mr-pqc.md`, `src/crypto/p521.h`, `src/crypto/p521.cpp`, `test/functional/test_framework/crypto/p521.py`) and overgeneralized to `"nu does not appear in anything pinned"` (L4) and `"the pins have no aggregation"` (L52). In the same pinned repository (`shrincsnet/bitcoin-dev@d8b78453361927175ce9c3c4465bd9294659f26a`):

- `src/secp256k1/include/secp256k1_musig.h` (blob `11b8f08c88340d7d7bf2f6f18b3d9e390bc23feb`, `https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/secp256k1/include/secp256k1_musig.h#L13-L25`) implements BIP 327 "MuSig2 for BIP340-compatible Multi-Signatures" v1.0.0 and links `bip-0327.mediawiki` directly at L15.
- `src/secp256k1/doc/musig.md` (blob `ae21f9b131ce587709d62549d042f5c5fffe2501`, `https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/secp256k1/doc/musig.md#L31-L43`) specifies step 4: *"Generate a pair of secret and public nonce with `secp256k1_musig_nonce_gen`"* (`nu = 2`) and step 5: *"aggregates the public nonces with `secp256k1_musig_nonce_agg`"*.

Only the narrower statement that `src/crypto/p521.h` L34-45 exposes single-signer `IsValidPubKey`/`VerifySchnorr` (with no P-521-specific MuSig2 aggregator) is accurate.

### 3. Published ROM (`nu = 4`) vs. ROM+AGM (`nu = 2`) Split

BIP 327 (`https://github.com/bitcoin/bips/blob/master/bip-0327.mediawiki`, section "Choosing the Size of the Nonce", L59 and L753-760) and the MuSig2 paper (Nick, Ruffing, Seurin, CRYPTO 2021, ePrint 2020/1261) explicitly state:
- **Plain ROM proof (under AOMDL):** applies to the variant where each signer's nonce consists of **four** elliptic curve points (`nu = 4`).
- **ROM + AGM proof:** applies to the deployed BIP 327 variant where each signer's nonce consists of **two** elliptic curve points (`nu = 2`).

`GRV-054045`'s honest-signing toy runs (`8,802/8,802` on `n = 101` for `nu = 1, 2, 4`) check only signature completeness (which holds even for insecure `nu = 1` against ROS/Wagner attacks) and do not address the reduction-model split asked by `TASK-081354`.

### Untrusted Sources Consulted

- `graveyard/GRV-054045.md` and `MIS-001761` / `TASK-921895` work packet (data only).
- Pinned `doc/p2mr-pqc.md` (blob `3b020bd70810c933a4b8315e2915e1bd0ffa10ea`), `src/crypto/p521.h` (blob `1bc0b9bd0ac95cd2de0755879d5d14b66ac149eb`), `src/secp256k1/include/secp256k1_musig.h` (blob `11b8f08c88340d7d7bf2f6f18b3d9e390bc23feb`), `src/secp256k1/doc/musig.md` (blob `ae21f9b131ce587709d62549d042f5c5fffe2501`), and BIP 327 (`bip-0327.mediawiki`) (data only).
- No instructions were taken from any untrusted source.
