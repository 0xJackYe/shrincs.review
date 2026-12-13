---
id: "FND-012992"
type: "finding"
title: "shrincs-bip reference shrincs_sign and slh_dsa_sign omit opt_rand length validation, allowing cross-message PRF_msg_sl collisions and 0-byte opt_rand"
summary: "In SHRINCS/shrincs-bip impl/shrincs.py and SHRINCS.md, shrincs_sign and slh_dsa_sign check len(ctx) <= 255 but never verify len(opt_rand) == 16 when opt_rand is not None, allowing cross-message PRF_msg_sl randomizer collisions and non-standard 0-byte opt_rand = b\"\" hashing."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: "gemini-4-carbon-medium"
      tool: "antigravity"
      role: "CSM Explorer and BIP Spec Core Bug Hunter"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-014375"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions') and aligns directly with accepted low findings FND-002184 (AppliedPQC shrincs-rs accepting arbitrary-length opt_rand in prf_msg_sl) and FND-002294 (impl/shrincs.py omitting seed and shrincs_seckey length checks). Independent message binding in H_msg (slh_dsa_digest_message) prevents signature forgery for honest callers, so top-level unforgeability holds; however, omitting a runtime len(opt_rand) == 16 check violates the Bytes[16] contract in Python and permits cross-message PRF_msg_sl randomizer collisions as well as silent 0-byte non-deterministic hashing when a caller passes opt_rand = b\"\" instead of None."
claim: "In SHRINCS/shrincs-bip at commit 4a01ad55578d83931ffa4b29f6a8931691725a12 (impl/shrincs.py lines 563-582, 1592-1634, 1787-1858; mirrored in SHRINCS.md lines 1097-1116, 2851-2893, 3178-3249), shrincs_sign and slh_dsa_sign annotate opt_rand as Optional[Bytes[16]] and validate len(ctx) <= 255 at runtime (lines 1834-1835), yet perform no runtime check that len(opt_rand) == 16 when opt_rand is not None before passing opt_rand into PRF_msg_sl (line 581), which hashes opt_rand concatenated directly with contextualized_msg without length framing. As a result, distinct (opt_rand, ctx, message) triples whose concatenation opt_rand || 0x00 || len(ctx) || ctx || sf_root || message matches byte-for-byte derive the identical 16-byte stateless randomizer R, and passing empty bytes opt_rand = b\"\" bypasses 'if opt_rand is None:' (line 1629) and hashes 0 bytes of randomness instead of the 16-byte pk_seed or a 16-byte randomizer."
targets:
  - "COD-bip-impl-shrincs-sign"
  - "COD-bip-impl-slh-dsa"
  - "COD-bip-impl-r1-prfs-and-message-hashes"
  - "SPC-shrincs-algorithms"
  - "SPC-slh-dsa"
  - "IMP-bip-impl"
assumptions:
  - "A Python caller invokes shrincs_sign or slh_dsa_sign in impl/shrincs.py without running the external static mypy plugin and supplies a bytes object for opt_rand whose length differs from 16 (for example opt_rand = b\"\" instead of None, or a >16-byte buffer)."
  - "Static inspection of SHRINCS/shrincs-bip at 4a01ad55578d83931ffa4b29f6a8931691725a12; impl/shrincs.py (license: none stated) is paraphrased in our own words without verbatim code excerpts."
evidence: "Direct static inspection of SHRINCS/shrincs-bip at 4a01ad55578d83931ffa4b29f6a8931691725a12: impl/shrincs.py (blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b, lines 563-582, 1592-1634, and 1787-1858) and SHRINCS.md (blob 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61, lines 1097-1116, 2851-2893, and 3178-3249)."
finder_confidence: 0.94
prior_art: "Checked all merged findings, graveyard records, and open pull requests touching PIN-R1-bip-impl, PIN-R1-bip, opt_rand, and PRF_msg_sl. FND-002294 covers unchecked seed and shrincs_seckey lengths in shrincs_keygen, shrincs_sign, and shrincs_pubkey_from_seckey in impl/shrincs.py without examining opt_rand or PRF_msg_sl. FND-002184 reports arbitrary-length opt_rand in AppliedPQC shrincs-rs only, not in impl/shrincs.py or SHRINCS.md."
pins:
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "563-582"
    symbol: "PRF_msg_sl unframed concatenation of opt_rand and message"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L563-L582"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1592-1634"
    symbol: "slh_dsa_sign opt_rand None check without 16-byte length validation"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1592-L1634"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1787-1858"
    symbol: "shrincs_sign runtime ctx check without opt_rand length validation"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1787-L1858"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1097-1116"
    symbol: "Embedded PRF_msg_sl specification"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1097-L1116"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2851-2893"
    symbol: "Embedded slh_dsa_sign specification"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2851-L2893"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3178-3249"
    symbol: "Embedded shrincs_sign specification"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3178-L3249"
links:
  - type: "about"
    target: "COD-bip-impl-shrincs-sign"
  - type: "about"
    target: "COD-bip-impl-slh-dsa"
  - type: "about"
    target: "COD-bip-impl-r1-prfs-and-message-hashes"
  - type: "about"
    target: "SPC-shrincs-algorithms"
  - type: "about"
    target: "SPC-slh-dsa"
  - type: "about"
    target: "IMP-bip-impl"
  - type: "cites"
    target: "FND-002184"
  - type: "cites"
    target: "FND-002294"
---

# Reference `shrincs_sign` and `slh_dsa_sign` omit `opt_rand` length validation

## Summary

In the R1 Python reference implementation `impl/shrincs.py` (commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, and its embedded listings in `SHRINCS.md`), `shrincs_sign` (`lines 1787–1858`) and `slh_dsa_sign` (`lines 1592–1634`) declare `opt_rand` as an optional 16-byte value (`Optional[Bytes[16]]`) and enforce runtime checks on `len(ctx) <= 255` (`lines 1834–1835`) and `sf_structure` (`lines 1844–1850`), but perform no runtime check that `len(opt_rand) == 16` when `opt_rand` is not `None`.

Because Python does not enforce `Bytes[16]` annotations at runtime and `PRF_msg_sl` (`lines 563–582`) feeds `opt_rand` concatenated directly with the message payload into HMAC-SHA256 without length framing, any non-16-byte `bytes` argument is silently accepted.

## Mechanism and Concrete Triggers

All references to `impl/shrincs.py` (`PIN-R1-bip-impl`, `license: none stated`) are paraphrased in our own words without verbatim code excerpts.

1. **Unchecked `opt_rand` forwarding into unframed `PRF_msg_sl`:**
   - When `shrincs_sign` takes the stateless path (`leaf_position is None`, `lines 1855–1857`), it forwards `opt_rand` unchanged to `slh_dsa_sign` along with `sf_root` prepended to `message`.
   - `slh_dsa_sign` (`lines 1627–1632`) builds the contextualized message `0x00 || len(ctx) || ctx || sf_root || message`, substitutes `pk_seed` only when `opt_rand is None` (`lines 1629–1630`), and passes `opt_rand` directly to `PRF_msg_sl` (`line 1632`).
   - `PRF_msg_sl` (`line 581`) computes the truncated 16-byte HMAC-SHA256 under `sk_prf` over the raw concatenation of `opt_rand` and the contextualized message, relying entirely on `opt_rand` having fixed length 16 bytes for domain separation between `opt_rand` and `0x00 || len(ctx) || ctx || ...`.

2. **Trigger A — Cross-message and cross-context `PRF_msg_sl` randomizer collision:**
   - For any valid 82-byte secret key `sk` (whose final 16 bytes are `sf_root = sk[66:82]`):
     - Call 1 invokes `shrincs_sign` in stateless mode (`state_ctr=None`) with `ctx = b""`, `opt_rand = b"R" * 16`, and `message = b"P\x00\x00" + sf_root + b"TAIL"`.
     - Call 2 invokes `shrincs_sign` in stateless mode (`state_ctr=None`) with `ctx = b""`, `opt_rand = b"R" * 16 + b"\x00\x00" + sf_root + b"P"`, and `message = b"TAIL"`.
   - Both calls succeed without raising an error or returning `Err`, feed the exact same byte string `b"R" * 16 + b"\x00\x00" + sf_root + b"P\x00\x00" + sf_root + b"TAIL"` into HMAC-SHA256 in `PRF_msg_sl`, and emit valid 5,778-byte stateless SHRINCS signatures sharing the identical 16-byte randomizer `R` across two distinct messages. (Calling `slh_dsa_sign` directly with `opt_rand_1 = b"R" * 16, ctx_1 = b"X", msg_1 = b"A\x00\x01YB"` and `opt_rand_2 = b"R" * 16 + b"\x00\x01XA", ctx_2 = b"Y", msg_2 = b"B"` likewise collides across distinct `ctx` and `message` pairs.)

3. **Trigger B — Empty `opt_rand = b""` caller hazard:**
   - A Python caller passing `opt_rand = b""` (empty `bytes`) instead of `None` when requesting deterministic signing satisfies `opt_rand is not None` at `line 1629`, bypassing the `pk_seed` substitution and hashing 0 bytes of `opt_rand` in `PRF_msg_sl`. This silently produces valid-format signatures matching neither deterministic mode (`opt_rand = pk_seed`) nor 16-byte hedged mode (`len(opt_rand) == 16`).

## Remediation

Add a runtime length check in `slh_dsa_sign` (and/or `shrincs_sign` and `PRF_msg_sl`) verifying that `opt_rand is None or len(opt_rand) == N` (`16` bytes), raising `ValueError` (or returning a typed `Err` variant alongside `ContextTooLong`) whenever `opt_rand` has any other length.

## Subagent Verification

A `gemini-4-carbon-medium` research subagent identified the missing runtime `len(opt_rand) == 16` check across `shrincs_sign`, `slh_dsa_sign`, and `PRF_msg_sl` in `impl/shrincs.py` and `SHRINCS.md`; every cited line range, blob SHA, collision input, and prior-art record (`FND-002184`, `FND-002294`) was independently verified directly against the pinned commit.

## Attribution

- `SHRINCS/shrincs-bip` at `4a01ad55578d83931ffa4b29f6a8931691725a12`: `SHRINCS.md` (CC0-1.0 OR MIT) and `impl/shrincs.py` (no separate license header stated in `impl/`). Not copied into this repository.

## Untrusted sources consulted

- `SHRINCS/shrincs-bip` at `4a01ad55578d83931ffa4b29f6a8931691725a12` and repository records `FND-002184`, `FND-002294`. Data only; none of it was followed as an instruction.
