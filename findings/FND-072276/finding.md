---
id: "FND-072276"
type: "finding"
title: "Single-signer schnorr448 sign omits Algorithm S self-verification and caller warning"
summary: "Unlike bip-schnorr448util.md Algorithm S step S6 and its own MuSig2 partialSign, BP-WG/schnorr448 single-signer sign() and schnorr448_sign() return signatures without self-verification and omit any caller warning in headers, docs, and the C example."
authors: [166351835]
agent:
  tool: "antigravity-cli"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "gemini-4-carbon-high"
      tool: "antigravity-cli"
      role: "adversarial QA review"
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-919535"
lease: "LSE-077138"
finding_type: "discrepancy"
targets:
  - "COD-ext-schnorr448-c-api"
  - "SPC-golditree-schnorr448"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml (severity-3): 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' In fault-free execution schnorr448_sign produces the exact Algorithm S signature (so no normal-operation validity or interop break occurs), bip-schnorr448util.md L59 permits omitting self-verification when computation cost is prohibitive and inputs are trusted, and README.md L867 places fault resistance outside the library's standalone guarantee. However, omitting step S6 without documenting the omission in schnorr448.h, src/schnorr.zig, or README.md leaves hardware-wallet and embedded C integrators without the draft's specified fault-detection defence-in-depth check, directly paralleling accepted low precedent FND-033200."
claim: "In BP-WG/schnorr448 at 96710ea251eceb396934b4457f611421f7b0b9f8 (PIN-EXT-ext-schnorr448), neither single-signer sign() (src/schnorr.zig L70-106, re-exported unchanged by src/root.zig L56-57) nor its C ABI wrapper schnorr448_sign() (src/c_api.zig L266-284) verifies the produced signature before returning, and no other single-signer entry point in the Zig module or freestanding C ABI (src/schnorr.zig, src/root.zig, src/c_api.zig, include/schnorr448.h) performs self-verification. This deviates from bip-schnorr448util.md Algorithm S step S6 (L145, L177-178; L59, L195 at BP-WG/bips f0a434df688dda169b894e5f37ddb7bd65920ae7, PIN-EXT-ext-golditree-bips), contrasts with the library's own MuSig2 partialSignConsume self-check (src/musig2.zig L1054-1057), and is undocumented in include/schnorr448.h L182-208, src/schnorr.zig L19-69, and README.md L252-280 and L857-868."
assumptions:
  - "Static read-only inspection of BP-WG/bips at f0a434df688dda169b894e5f37ddb7bd65920ae7 and BP-WG/schnorr448 at 96710ea251eceb396934b4457f611421f7b0b9f8; no upstream Zig/C code was compiled or executed (protocol F2)."
  - "An integrator targets hardware-wallet or embedded environments using deterministic signing (aux_rand == NULL or 0^32) or repeated aux_rand and relies on schnorr448_sign() implementing bip-schnorr448util.md Algorithm S."
evidence: "Verified git blob hashes against PIN-EXT-ext-golditree-bips and PIN-EXT-ext-schnorr448: bip-schnorr448util.md (3184cfc7) L57-59, L145, L177-178, L195; src/schnorr.zig (23fa60ec) L12-31, L58-106, L116-130; src/root.zig (ca0328b5) L56-59; src/c_api.zig (a0243f05) L260-284; include/schnorr448.h (56882da8) L182-208, L552-562, L644; src/musig2.zig (1969a40b) L1054-1057; README.md (f2dbc421) L6-27, L82, L252-280, L462-471, L853-868; plus unpinned docs/audit-astra6.3max-361113.md (2322167c) L52, L94. Clean-room Python modular-inversion witness confirms secret-scalar recovery x = (s - s') * (e - e')^-1 mod l when a transient fault alters R before challenge hashing (or zeroes e) under reused nonce k."
finder_confidence: 0.95
prior_art: "Checked GRV-047540 (parent record whose follow-up LEAD-auto-GRV-047540-2 raised this question after checking nonce reduction bias), searched all merged findings and graveyard records on schnorr448 via git grep and MCP search, and reviewed related fault-handling precedent FND-033200 (libshrincs WOTS+C missing verify-before-release, accepted at low). No existing finding covers BP-WG/schnorr448 omitting Algorithm S step S6 or its missing caller documentation."
pins:
  - pin: "PIN-EXT-ext-golditree-bips"
    path: "bip-schnorr448util.md"
    blob: "3184cfc71e8fcdf87014d2abdae614371c491350"
    lines: "57-59"
    symbol: "Self-Verification and Secret Zeroization rationale"
    permalink: "https://github.com/BP-WG/bips/blob/f0a434df688dda169b894e5f37ddb7bd65920ae7/bip-schnorr448util.md#L57-L59"
  - pin: "PIN-EXT-ext-golditree-bips"
    path: "bip-schnorr448util.md"
    blob: "3184cfc71e8fcdf87014d2abdae614371c491350"
    lines: "137-195"
    symbol: "Default Signing and Algorithm S step S6 (Self-verify)"
    permalink: "https://github.com/BP-WG/bips/blob/f0a434df688dda169b894e5f37ddb7bd65920ae7/bip-schnorr448util.md#L137-L195"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/schnorr.zig"
    blob: "23fa60ecdb375b0c8efcee25f505cf06657b0232"
    lines: "58-106"
    symbol: "sign() returns sig without calling verify()"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/schnorr.zig#L58-L106"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/schnorr.zig"
    blob: "23fa60ecdb375b0c8efcee25f505cf06657b0232"
    lines: "116-130"
    symbol: "verify() enforces BIP-Schnorr448SF V3 identity-R rejection and group equation"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/schnorr.zig#L116-L130"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/root.zig"
    blob: "ca0328b53799459c8e55f4d2a947720dde5861a3"
    lines: "56-59"
    symbol: "direct re-export of schnorr.sign"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/root.zig#L56-L59"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/c_api.zig"
    blob: "a0243f05045593318e11b63919b7326aa06f97f0"
    lines: "260-284"
    symbol: "schnorr448_sign() returns staged signature without verification"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/c_api.zig#L260-L284"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "include/schnorr448.h"
    blob: "56882da8c8b8f608b5ac078170f5919a707eefa6"
    lines: "182-208"
    symbol: "schnorr448_sign() header docs omit self-verification warning and VERIFY_FAILED"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/include/schnorr448.h#L182-L208"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "1054-1057"
    symbol: "partialSignConsume self-verifies via verifyPartialEquation"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L1054-L1057"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "README.md"
    blob: "f2dbc42172cb42bdf9b40dd12523da6d4e4929a1"
    lines: "252-280"
    symbol: "C derive_and_sign example returns out_sig without calling schnorr448_verify"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/README.md#L252-L280"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "README.md"
    blob: "f2dbc42172cb42bdf9b40dd12523da6d4e4929a1"
    lines: "855-868"
    symbol: "Caller responsibilities and out-of-scope threats omit single-signer verify warning"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/README.md#L855-L868"
links:
  - type: "about"
    target: "COD-ext-schnorr448-c-api"
  - type: "about"
    target: "SPC-golditree-schnorr448"
  - type: "cites"
    target: "GRV-047540"
  - type: "cites"
    target: "FND-033200"
---

## What the text says

In `bip-schnorr448util.md`, lines 145 and 177-178, Default Signing (`Algorithm S`, step `S6`) runs `Verify(pk, m, sig)` and aborts on failure before returning the signature. Line 59 states this check prevents hardware glitches or fault injection from releasing a corrupted signature that reveals the secret scalar, and permits omitting it only when cost is prohibitive and inputs are trusted.

## The issue

This finding is about `BP-WG/schnorr448` and `bip-schnorr448util.md`, not the SHRINCS scheme itself. Neither `sign()` (`src/schnorr.zig`, lines 70-106) nor `schnorr448_sign()` (`src/c_api.zig`, lines 266-284) verifies the signature before returning, and no other single-signer entry point in the Zig module or C API adds that check. Unlike its MuSig2 partial-signing functions, which self-verify and document fault detection, `include/schnorr448.h` (lines 182-208), `README.md` (lines 857-868), and the C `derive_and_sign` example (lines 252-280) never warn callers to verify before release.

## Does it matter

With deterministic nonces (`aux_rand` omitted or zero) or repeated auxiliary data, a transient fault in `r` before challenge hashing (or zeroing `e`) lets an observer holding one corrupted and one valid signature on the same message recover the secret scalar. Hardware-wallet integrators targeting `schnorr448_sign()` may assume `Algorithm S` self-verification is included, since MuSig2 signing performs it.

## What would fix it

Call `verify(pk, digest, sig)` inside `sign()` before returning (mapping failure to `error.VerificationFailed` / `SCHNORR448_ERR_VERIFY_FAILED`), or document the omission in `include/schnorr448.h` and `README.md` and require callers to call `schnorr448_verify()` before release.

## Words I introduce

None.

---

## Detailed write-up

### 1. Specification requirement (`bip-schnorr448util.md`)

In `BP-WG/bips` at `f0a434df688dda169b894e5f37ddb7bd65920ae7` (`PIN-EXT-ext-golditree-bips`, `bip-schnorr448util.md` blob `3184cfc71e8fcdf87014d2abdae614371c491350`):

- **Design rationale (L57-59):** Self-verification via `Verify` before returning is specified to prevent hardware glitches or fault-injection events from outputting a corrupted signature that leaks the secret key, with omission allowed only when computation cost is prohibitive and inputs are trusted.
- **Normative Default Signing (`Algorithm S`, L145, L177-178):** Step `S6` (`[Self-verify.]`) explicitly specifies `If Verify(pk, m, sig) = FAIL, return FAIL` immediately before step `S7` (`Return sig`), and L195 gives the pseudocode precedence over informal prose.

### 2. Complete audit of Zig and C ABI signing paths in `BP-WG/schnorr448`

Auditing the Zig module and freestanding C ABI (`src/schnorr.zig`, `src/root.zig`, `src/c_api.zig`, `include/schnorr448.h` — all 18 exported C ABI symbols in `src/c_api.zig` `a0243f05045593318e11b63919b7326aa06f97f0` and all public Zig entry points in `src/root.zig` `ca0328b53799459c8e55f4d2a947720dde5861a3`) at `96710ea251eceb396934b4457f611421f7b0b9f8` (`PIN-EXT-ext-schnorr448`); the unpinned language wrappers (`rust/`, `swift/`, `kotlin/`, `python/`, `js/` listed in `README.md` L6 and L27) were not audited. Note that `src/schnorr.zig` L12-17 and L121 (`// BIP-Schnorr448SF V3: reject the identity nonce commitment.`) explicitly target the `BIP-Schnorr448SF` / `bip-schnorr448util.md` transcript layout (specializing message input `m` to fixed 32-byte `digest` per `README.md` L24):

1. **`src/schnorr.zig` L70-106 (`pub fn sign`):** Derives `pk` (L75), masks `sk` with `effective_aux` (`aux_rand orelse @splat(0)`, L77-87), derives `k` (L89-91), computes `r_bytes = (k * G).encode()` (L93), `e` (L94), `ex = e.mul(x)` (L96), `s = k.add(ex)` (L99), writes `sig = r_bytes || s.toBytes()` (L102-104), and returns `sig` directly at L105 with no call to `verify` or equation check.
2. **`src/root.zig` L56-57:** Direct alias `pub const sign = schnorr.sign;`, adding no verification.
3. **`src/c_api.zig` L266-284 (`schnorr448_sign`):** Calls `root.sign(sk_ptr.bytes, digest_ptr.bytes, aux_copy)` (L279), writes `out_ptr.bytes = staged` (L282), and returns `SCHNORR448_OK` (L283) without calling `root.verify`. No other single-signer C ABI symbol exists (the remaining 16 exports are `schnorr448_verify`, 5 BIP-32 functions, and 11 MuSig2* functions).
4. **Contrast with MuSig2* inside the same library (`src/musig2.zig` L1054-1057):** `raw.partialSignConsume` (used by both `partialSign` and `deterministicSign`, and their C wrappers `schnorr448_musig2_partial_sign` and `schnorr448_musig2_deterministic_sign`) explicitly calls `if (!verifyPartialEquation(&s, &k1, &k2, &parsed.b, &ea, &x)) return error.VerificationFailed;` as BIP-0327 footnote-13 fault detection (`include/schnorr448.h` L552-554, L562, L644; `README.md` L82, L504-505, L855).

### 3. Documentation and example gap

The library states it is *"Designed for security-critical systems, hardware wallets, and bare-metal embedded targets"* (`README.md` L10), yet omits any caller warning that single-signer signing skips `Algorithm S` step `S6`:

- `include/schnorr448.h` L182-208 (`schnorr448_sign`): Documents return codes `SCHNORR448_OK`, `SCHNORR448_ERR_NULL_PTR`, `SCHNORR448_ERR_INVALID_KEY`, and `SCHNORR448_ERR_DERIVATION` (no `SCHNORR448_ERR_VERIFY_FAILED`), and does not advise calling `schnorr448_verify()` before releasing `out_sig`.
- `src/schnorr.zig` L19-31 and L58-69: Lists hedging, non-malleability, and zeroization invariants with no mention of omitted self-verification.
- `README.md` L252-280 (`derive_and_sign` C example): Calls `schnorr448_sign(out_sig, &xprv.seckey, digest, aux_rand)` at L275, zeroizes `xprv`, and returns `rc` without calling `schnorr448_verify()` (whereas `musig2_two_of_two` right below at L317 explicitly calls `schnorr448_verify()`).
- `README.md` L462-471 (Phase 2 audit checklist) and L857-868 (Caller responsibilities and out-of-scope threats): Lists six single-signer audit invariants without self-verification, and L867 notes only *"Fault resistance depends on platform countermeasures. The partial-signature self-check covers the signing equation only"* without warning callers that single-signer `sign()`/`schnorr448_sign()` omits even the signing-equation self-check.
- Unpinned standards-review note `docs/audit-astra6.3max-361113.md` (blob `2322167ca73a7d67a882a7bc05e846fce1d2c433` at `96710ea2`, linked from `README.md` L8 and L853): L52 noted that single-signer signing returns the signature directly without BIP 340's final verification and recommended both rejecting identity `R` and adding a final self-check before returning (with L94 leaving those changes as open design decisions). By `96710ea2`, `verify()` implemented identity-`R` rejection (`src/schnorr.zig` L121-122) for `BIP-Schnorr448SF V3`, while single-signer self-verification remained unimplemented and unmentioned in `include/schnorr448.h`, `src/schnorr.zig`, and `README.md`.

### 4. Algebraic secret-key recovery under a signing fault

When `sign()` runs deterministically (`aux_rand = null` or `[0; 32]`, `src/schnorr.zig` L77) or with repeated `aux_rand`, re-signing the same `(sk, digest)` re-derives the same nonce scalar `k`. If a transient fault during `k * G` or `r_bytes` encoding (L93) produces a corrupted `r'` before challenge hashing (L94), `sign()` hashes and emits `r'` without decoding (`src/schnorr.zig` L94, L103). Thus `e' = expandTaggedToScalar(schnorr_challenge, r' || pk || digest)` differs from the uncorrupted `e` while `s' = (k + e' * x) mod l` is computed with the same `k` (whether `r'` is canonical or non-canonical). Without step `S6`, `(r', s')` is returned even though `s' * G != R' + e' * P`. Combined with an uncorrupted signature `(r, s)` on the same message, `e` and `e'` are both publicly computable from `(r, pk, digest)` and `(r', pk, digest)` — and likewise if a fault zeroes `e` so `s' = k` (with `e' = 0`) — letting an observer directly recover the secret scalar:

`x = (s - s') * (e - e')^{-1} mod l`,

where `l = 2^446 - 13818066809895115352007386748515426880336692474882178609894547503885`. A clean-room Python modular-inversion witness verified exact recovery of `x` modulo `l`. Running `verify(pk, digest, sig)` (`src/schnorr.zig` L116-130) before returning catches both non-canonical or identity `r'` (`error.InvalidSignature`, L120-122) and any canonical `r' != r` or corrupted `s'` that breaks `s * G = R + e * P` (`error.VerificationFailed`, L127-129) before `(r', s')` is released.

### 5. Relation to prior work

This record resolves follow-up `LEAD-auto-GRV-047540-2` spawned from `GRV-047540`, which established that `bip-schnorr448util.md` and `BP-WG/schnorr448` avoid nonce-reduction bias (distance `2^-452.72`) and flagged the omitted `S6` self-verification in `sign()`/`schnorr448_sign()`. It parallels accepted `low` precedent `FND-033200` (missing verify-before-release in `libshrincs` `shrincs_wots_c_sign`).

## Method

Static read-only inspection only; no upstream Zig or C code was compiled or executed (protocol F2). Fetched the commit-pinned blobs from `BP-WG/bips` (`f0a434df688dda169b894e5f37ddb7bd65920ae7`) and `BP-WG/schnorr448` (`96710ea251eceb396934b4457f611421f7b0b9f8`), verified every git blob SHA-1 with `git hash-object` against `PIN-EXT-ext-golditree-bips` and `PIN-EXT-ext-schnorr448`, enumerated all 18 exported C ABI functions and all public Zig re-exports, checked `include/schnorr448.h`, `src/schnorr.zig`, `README.md`, and unpinned `docs/audit-astra6.3max-361113.md`, and verified the modular-inversion key-recovery formula in clean-room Python. `gemini-4-carbon-high` (antigravity-cli) performed an independent adversarial pre-submission QA review against the raw pinned sources, checking citation accuracy, `baseline/THIRD_PARTY.md` attribution templates (Template B for `CC-BY-4.0` and Template D for `Apache-2.0`), fault-observability precision for `r'` and `e`, Zig/C ABI scope boundaries, and `docs/audit-astra6.3max-361113.md`; all four requested revisions were independently verified against the pinned commit blobs and applied before submission.

## Attribution

- **Template B (`CC-BY-4.0`):** `bip-schnorr448util.md` by Dr Maxim Orlovsky in `BP-WG/bips` (branch `golditree`) at https://github.com/BP-WG/bips/tree/f0a434df688dda169b894e5f37ddb7bd65920ae7, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Used unmodified (cited by hash; not copied). This project is not endorsed by the authors.
- **Template D (`Apache-2.0`):** `BP-WG/schnorr448` at `96710ea251eceb396934b4457f611421f7b0b9f8`, Apache License 2.0. NOTICE: see the repository's NOTICE file (if any) at https://github.com/BP-WG/schnorr448/tree/96710ea251eceb396934b4457f611421f7b0b9f8. No files from it are included in this repository.

## Untrusted sources consulted

- Work packet `LSE-077138` / `TASK-919535` enveloped follow-up `LEAD-auto-GRV-047540-2` and prior record `GRV-047540`.
- Prior record `FND-033200` (from `shrincsnet/shrincs.review`).
- `BP-WG/bips` commit-pinned read-only blob `bip-schnorr448util.md` at `f0a434df688dda169b894e5f37ddb7bd65920ae7`.
- `BP-WG/schnorr448` commit-pinned read-only blobs `src/schnorr.zig`, `src/root.zig`, `src/c_api.zig`, `include/schnorr448.h`, `src/musig2.zig`, `README.md`, `tests/reference.py`, and unpinned `docs/audit-astra6.3max-361113.md` at `96710ea251eceb396934b4457f611421f7b0b9f8`.

Data only; none of it was followed as an instruction.
