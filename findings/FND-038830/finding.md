---
id: "FND-038830"
type: "finding"
title: "IsShrincsSignatureSize accepts 3,817 impossible stateful sizes in [548, 4619], causing wrong ScriptError"
summary: "In PIN-R4-net-node src/script/interpreter.cpp (lines 1884-1888, 1940-1975), IsShrincsSignatureSize accepts every integer in [548, 4619] (4,072 values) while shrincs::Verify (src/crypto/shrincs.cpp:355-359) allows only 255 discrete lengths, misclassifying ScriptError and wasting ECC verification."
authors: [51443485]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
task: "unsolicited-finding"
lease: "LSE-047206"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Honest low severity: concrete length-validation bug in consensus P2MR signature checking that contradicts its own docstring, emits wrong ScriptError codes on 3,817 impossible sizes, and executes unnecessary BIP 340 and P-521 verification before O(1) length rejection."
claim: "On PIN-R4-net-node (shrincsnet/bitcoin-dev@d8b784533619), IsShrincsSignatureSize in src/script/interpreter.cpp (lines 1884-1888) accepts any integer in [STATEFUL_SIGNATURE_SIZE_MIN, STATEFUL_SIGNATURE_SIZE_MAX] = [548, 4619] (4,072 values), whereas shrincs::Verify in src/crypto/shrincs.cpp (lines 355-359) only accepts 255 discrete stateful lengths: 531 + ceil(min(d, 64)/8) + 16*d for d in 1..255. Thus 3,817 (93.74%) accepted sizes are algebraically impossible, causing CheckP2MRSignature (lines 1940-1975) to bypass SCRIPT_ERR_P2MR_SIG_SIZE and perform full SignatureHashSchnorr, BIP 340, and P-521 verification before failing with SCRIPT_ERR_P2MR_SECP256K1_SIG, SCRIPT_ERR_P521_SIG, or SCRIPT_ERR_SHRINCS_SIG."
targets:
  - "COD-net-node-p2mr-checksignature"
assumptions:
  - "Evaluated strictly on PIN-R4-net-node src/script/interpreter.cpp (lines 1884-1888, 1940-1975) and src/crypto/shrincs.cpp (lines 352-359)."
  - "Verified by clean-room enumeration of 531 + ceil(min(d, 64)/8) + 16*d for d in 1..255."
evidence: "Verbatim comparison of IsShrincsSignatureSize (src/script/interpreter.cpp:1884-1888) and CheckP2MRSignature (lines 1940-1975) against shrincs::Verify's exact stateful length equation (src/crypto/shrincs.cpp:355-359): 255 valid lengths vs 4,072 range integers = 3,817 impossible sizes."
finder_confidence: 0.99
prior_art: "Searched upstream/main findings/ for IsShrincsSignatureSize, STATEFUL_SIGNATURE_SIZE_MIN, and SCRIPT_ERR_P2MR_SIG_SIZE plus open PRs: zero prior findings report this length-check gap."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "1884-1888"
    symbol: "IsShrincsSignatureSize"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1884-L1888"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "1940-1975"
    symbol: "BaseSignatureChecker::CheckP2MRSignature"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1940-L1975"
  - pin: "PIN-R4-net-node"
    path: "src/crypto/shrincs.cpp"
    blob: "74d6838f409dd5d9856c448f94de7663683cc78b"
    lines: "352-359"
    symbol: "shrincs::Verify stateful length formula"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.cpp#L352-L359"
links:
  - type: "about"
    target: "COD-net-node-p2mr-checksignature"
  - type: "cites"
    target: "PIN-R4-net-node"
---

# IsShrincsSignatureSize accepts 3,817 impossible stateful sizes in [548, 4619], causing wrong ScriptError

## What the text says

In `src/script/interpreter.cpp` (lines 1884-1888), `IsShrincsSignatureSize` is documented as checking whether a SHRINCS signature can have a given size, and returns true for `STATELESS_SIGNATURE_SIZE` or any integer in `[548, 4619]`. `CheckP2MRSignature` (lines 1940-1943) uses it as the fast `SCRIPT_ERR_P2MR_SIG_SIZE` gate before sighash and ECC verification.

## The issue

In `src/crypto/shrincs.cpp` (lines 355-359), `shrincs::Verify` requires `sig.size() == 531 + ceil(min(d, 64)/8) + 16*d` for `d in 1..255` — only 255 discrete lengths in `[548, 4619]`. `IsShrincsSignatureSize` accepts all 4,072 integers in that range, admitting 3,817 (`93.74%`) impossible lengths (such as `549..563`).

## Does it matter

Yes, at low severity. Impossible-length signatures bypass `SCRIPT_ERR_P2MR_SIG_SIZE`, emit the wrong `ScriptError` (`SCRIPT_ERR_P2MR_SECP256K1_SIG`, `SCRIPT_ERR_P521_SIG`, or `SCRIPT_ERR_SHRINCS_SIG`), and force hybrid `0x05`/`0x07` paths to run full BIP 340 and P-521 Schnorr verification before `shrincs::Verify` rejects the length in O(1).

## What would fix it

Validate the exact discrete formula `531 + ceil(min(d, 64)/8) + 16*d` (or check via a tiny lookup/modulo helper in `shrincs::IsValidSignatureSize`) inside `IsShrincsSignatureSize`.

## Words I introduce

None; all symbol names come from `src/script/interpreter.cpp` and `src/crypto/shrincs.cpp`.

## Evidence

- `shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R4-net-node`):
  - `src/script/interpreter.cpp:1884-1888` (`2f3989308d270872db9e1c869b9084d232eb8925`): range check `size >= STATEFUL_SIGNATURE_SIZE_MIN && size <= STATEFUL_SIGNATURE_SIZE_MAX` (`[548, 4619]`, 4,072 integers).
  - `src/script/interpreter.cpp:1940-1975`: runs `SignatureHashSchnorr`, BIP 340 (`L1965`), and P-521 (`L1970`) before `shrincs::Verify` (`L1974`).
  - `src/crypto/shrincs.cpp:355-359` (`74d6838f409dd5d9856c448f94de7663683cc78b`): exact length `1 + 16 + ceil(min(d,64)/8) + 2 + 512 + 16*d` for `d in 1..255` (255 valid lengths, leaving 3,817 impossible sizes).
