---
id: "FND-090443"
type: "finding"
title: "Invalid 98-byte ECC secp256k1 tail does not trigger secp256k1 error for every non-empty signature"
summary: "GRV-059358 claims a 98-byte P2MR_ECC key with a non-liftable secp256k1 tail fails every non-empty signature with SCRIPT_ERR_P2MR_SECP256K1_SIG. In interpreter.cpp, weight (L427-430), size (L1908-1909), and hashtype/sighash checks (L1910-1913, L1948-1950) return other errors before L1965."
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
task: "TASK-921661"
lease: "LSE-097609"
targets:
  - "GRV-059358"
  - "COD-net-node-p521-schnorr"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Matches the informational row of policy/severity.yaml: concrete control-flow overstatement in merged graveyard record GRV-059358 regarding which ScriptError is set for non-empty signatures against a 98-byte P2MR_ECC key. Consensus behavior in src/script/interpreter.cpp itself is unaffected."
claim: "GRV-059358 (title, summary, where_it_broke, and body, answering TASK-921521) correctly establishes that on SigVersion::P2MR_ECC only 66- and 98-byte keys are P2MRKeyType::KNOWN (src/script/interpreter.cpp L395-401; src/script/interpreter.h L314-316), but wrongly claims as a universal that for a 98-byte key with an invalid trailing 32-byte secp256k1 key 'every non-empty signature' fails with SCRIPT_ERR_P2MR_SECP256K1_SIG. Direct inspection of pinned PIN-R4-net-node src/script/interpreter.cpp (blob 2f3989308d270872db9e1c869b9084d232eb8925) shows four earlier error gates precede VerifySchnorrSignature at L1962-1966: (1) EvalChecksigP2MR L423-431 returns SCRIPT_ERR_TAPSCRIPT_VALIDATION_WEIGHT if the validation-weight budget drops below zero; (2) CheckP2MRSignature L1908-1909 computes required hybrid size 64 + 132 = 196 and immediately returns SCRIPT_ERR_P2MR_SIG_SIZE for any non-empty signature whose length is neither 196 nor 197 (e.g. 1-byte sig 0x00); (3) L1910-1913 rejects a 197-byte signature with explicit trailing byte SIGHASH_DEFAULT (0x00) returning SCRIPT_ERR_SCHNORR_SIG_HASHTYPE; and (4) L1948-1950 rejects invalid hashtype bytes via SignatureHashSchnorr returning SCRIPT_ERR_SCHNORR_SIG_HASHTYPE. Only non-empty signatures that pass validation-weight, 196/197-byte size, and sighash checks reach L1965 and set SCRIPT_ERR_P2MR_SECP256K1_SIG."
assumptions:
  - "PIN-R4-net-node at d8b78453361927175ce9c3c4465bd9294659f26a defines P2MR ECC key sizes in src/script/interpreter.h L314-316 (blob edd2912195585fd0d795dcefb7c6104d75c8eff9) and EvalChecksigP2MR / CheckP2MRSignature in src/script/interpreter.cpp (blob 2f3989308d270872db9e1c869b9084d232eb8925)."
  - "Static source inspection only; no node binary was built or executed."
evidence: "Static inspection of pinned src/script/interpreter.cpp (blob 2f3989308d270872db9e1c869b9084d232eb8925) and src/script/interpreter.h (blob edd2912195585fd0d795dcefb7c6104d75c8eff9): take a 98-byte P2MR_ECC pubkey = 66-byte CURVE_GX || 0xff*32 (trailing 32 bytes >= secp256k1 p, non-liftable); GetP2MRKeyType (L395-401) returns P2MRKeyType::KNOWN. (1) With exhausted validation weight, EvalChecksigP2MR L427-430 returns SCRIPT_ERR_TAPSCRIPT_VALIDATION_WEIGHT before calling CheckP2MRSignature. (2) With sig = 0x00 (1 byte, non-empty), CheckP2MRSignature L1908-1909 checks sig.size() != 196 && sig.size() != 197 and returns SCRIPT_ERR_P2MR_SIG_SIZE. (3) With a 197-byte sig ending in 0x00 (SIGHASH_DEFAULT), L1910-1913 returns SCRIPT_ERR_SCHNORR_SIG_HASHTYPE. (4) With a 197-byte sig ending in invalid hashtype (e.g. 0x04), L1948-1950 SignatureHashSchnorr returns SCRIPT_ERR_SCHNORR_SIG_HASHTYPE. None of these reach VerifySchnorrSignature / SCRIPT_ERR_P2MR_SECP256K1_SIG at L1962-1966."
evidence_receipts:
  - claim: "In interpreter.cpp, weight (L427-430), 196/197-byte size (L1908-1909), explicit 0x00 hashtype (L1910-1913), and SignatureHashSchnorr (L1948-1950) all return other ScriptErrors before L1965 SCRIPT_ERR_P2MR_SECP256K1_SIG."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Direct static control-flow trace of pinned src/script/interpreter.cpp and src/script/interpreter.h."
finder_confidence: 0.99
prior_art: "Confirms MIS-001699 under TASK-921661 against GRV-059358 (which answered TASK-921521 and cited GRV-059133 and GRV-056565). Checked upstream/main findings/*/finding.md and open PRs: no prior finding corrects GRV-059358."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "1902-1966"
    symbol: "CheckP2MRSignature size, hashtype, sighash, and secp256k1 verification order"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1902-L1966"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "395-440"
    symbol: "GetP2MRKeyType and EvalChecksigP2MR validation-weight gate"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L395-L440"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.h"
    blob: "edd2912195585fd0d795dcefb7c6104d75c8eff9"
    lines: "314-316"
    symbol: "P2MR_LEAF_ECC, P2MR_ECC_KEY_SIZE, P2MR_ECC_KEY_HYBRID_SECP256K1_SIZE"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.h#L314-L316"
links:
  - type: "about"
    target: "COD-net-node-p521-schnorr"
  - type: "cites"
    target: "GRV-059358"
follow_ups: []
---

## What the text says

A merged null-result record on the P2MR ECC leaf states that a 98-byte public key is always classified as known (`66` and `98` being the only known ECC key sizes), and claims that when its trailing 32-byte secp256k1 key does not lift, every non-empty signature fails with the secp256k1 script error.

## The issue

This finding is about a merged script-interpreter error-code record for the SHRINCSNET node, not the SHRINCS signature scheme. While the classification of 66- and 98-byte ECC keys is accurate, the claim that every non-empty signature triggers `SCRIPT_ERR_P2MR_SECP256K1_SIG` is false because four earlier gates in `src/script/interpreter.cpp` run before `VerifySchnorrSignature` (line 1965): validation-weight exhaustion returns `SCRIPT_ERR_TAPSCRIPT_VALIDATION_WEIGHT` (lines 427–430); any non-empty signature whose length is not `196` or `197` returns `SCRIPT_ERR_P2MR_SIG_SIZE` (lines 1908–1909); a 197-byte signature ending in `0x00` returns `SCRIPT_ERR_SCHNORR_SIG_HASHTYPE` (lines 1910–1913); and any invalid hash type fails `SignatureHashSchnorr` with `SCRIPT_ERR_SCHNORR_SIG_HASHTYPE` (lines 1948–1950).

## Does it matter

Overstating the universal error code misdocuments script-error precedence for hybrid P2MR ECC signatures. Actual consensus verification in `src/script/interpreter.cpp` is unaffected, so severity is informational.

## What would fix it

Narrow the record's answer so `SCRIPT_ERR_P2MR_SECP256K1_SIG` applies only to non-empty signatures that first pass validation-weight, `196`/`197`-byte size, and sighash-type checks.

## Words I introduce

None.

---

## Exact Error-Gate Precedence (`src/script/interpreter.cpp`, blob `2f3989308d270872db9e1c869b9084d232eb8925`)

| Order | Location | Witness Input (with 98-byte key `CURVE_GX \|\| 0xff*32`) | Returned `ScriptError` |
|---:|---|---|---|
| 1 | `EvalChecksigP2MR` L427–430 | Non-empty `sig` with `m_validation_weight_left < 50` | `SCRIPT_ERR_TAPSCRIPT_VALIDATION_WEIGHT` |
| 2 | `CheckP2MRSignature` L1908–1909 | `sig = 0x00` (1 byte, neither 196 nor 197) | `SCRIPT_ERR_P2MR_SIG_SIZE` |
| 3 | `CheckP2MRSignature` L1910–1913 | 197-byte `sig` with trailing byte `0x00` (`SIGHASH_DEFAULT`) | `SCRIPT_ERR_SCHNORR_SIG_HASHTYPE` |
| 4 | `CheckP2MRSignature` L1948–1950 | 197-byte `sig` with invalid trailing hashtype (e.g. `0x04`) | `SCRIPT_ERR_SCHNORR_SIG_HASHTYPE` |
| 5 | `CheckP2MRSignature` L1962–1966 | 196-byte `sig` or 197-byte `sig` with valid hashtype (`0x01`–`0x03`, `0x81`–`0x83`) | `SCRIPT_ERR_P2MR_SECP256K1_SIG` |

### Untrusted Sources Consulted

- `graveyard/GRV-059358.md` and `MIS-001699` / `TASK-921661` work packet (data only).
- Pinned `src/script/interpreter.cpp` (blob `2f3989308d270872db9e1c869b9084d232eb8925`) and `src/script/interpreter.h` (blob `edd2912195585fd0d795dcefb7c6104d75c8eff9`) (data only).
- No instructions were taken from any untrusted source.
