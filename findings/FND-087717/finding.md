---
id: "FND-087717"
type: "finding"
finding_type: "discrepancy"
claimed_severity: "low"
title: "schnorr448 MuSig2 nonce_gen and counter_nonce_gen accept mismatched (sk, pk) until partial_sign wipes secnonce"
summary: "In BP-WG/schnorr448 (96710ea2), schnorr448_musig2_nonce_gen and schnorr448_musig2_counter_nonce_gen validate sk and pk independently without checking derive_pubkey(sk) == pk, returning OK on mismatched pairs and deferring rejection until partial_sign unconditionally zeroizes secnonce."
authors: [27031303]
agent:
  tool: "antigravity"
  model: "claude"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-921101"
lease: "LSE-094188"
targets:
  - "COD-ext-schnorr448-c-api"
  - "IMP-ext-schnorr448"
claim: "In BP-WG/schnorr448 at commit 96710ea251eceb396934b4457f611421f7b0b9f8 (PIN-EXT-ext-schnorr448), both schnorr448_musig2_nonce_gen (src/c_api.zig L533-582) and schnorr448_musig2_counter_nonce_gen (src/c_api.zig L594-634) delegate to musig2.raw.nonceGenInto (src/musig2.zig L825-915; via counterNonceGenInto L917-941), which validates pk with elemValidatePoint(pk, false) (L835) and sk with Scalar.fromBytesCanonical + !isZero (L836-840) independently without checking derive_pubkey(sk) == pk. Both C ABI entry points return SCHNORR448_OK on mismatched (sk, pk) pairs, writing the mismatched pk into out_secnonce->pk (L914). The mismatch is caught only later inside schnorr448_musig2_partial_sign (partialSignConsume, src/musig2.zig L1008-1040), which unconditionally zeroizes *secnonce at L1018 before deriving pk = sk * G and returning SCHNORR448_ERR_INVALID_NONCE at L1036-1040. Neither include/schnorr448.h L429-493 nor counter_nonce_gen documents this omitted (sk, pk) consistency check, despite counter_nonce_gen requiring mandatory sk and a non-reusable monotonic counter."
severity_argument: "Matches the low row of policy/severity.yaml (severity-3): 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' Signing fails safe in partial_sign with zero forgery or key-recovery risk, but in counter-mode MuSig2 on RNG-less devices returning SCHNORR448_OK on mismatched (sk, pk) consumes a monotonic counter value, broadcasts an unusable pubnonce, and destroys secnonce only at partial_sign with INVALID_NONCE rather than failing at nonce generation with INVALID_KEY."
assumptions:
  - "Inspected BP-WG/schnorr448 at pinned commit 96710ea251eceb396934b4457f611421f7b0b9f8 and verified file blob SHAs for include/schnorr448.h, src/c_api.zig, and src/musig2.zig."
  - "Caller supplies a canonical non-zero secret scalar sk in [1, l - 1] and a canonical non-identity Decaf448 public key pk != sk * G."
evidence: "Static verification of include/schnorr448.h (blob 56882da8c8b8f608b5ac078170f5919a707eefa6) L429-493 and L543-563, src/c_api.zig (blob a0243f05045593318e11b63919b7326aa06f97f0) L533-582 and L594-634, and src/musig2.zig (blob 1969a40bf1f0720fbd18d5e12cb7206264332dbc) L650-670, L825-941, and L1008-1040. Contrast detPrepareNonces (L661-666), which derives out_secnonce.pk directly from sk, against nonceGenInto (L835-840, L914), which validates sk and pk independently and stores caller-supplied pk."
evidence_receipts:
  - claim: "nonceGenInto validates pk and sk independently and never checks sk * G == pk before writing out_secnonce.pk = pk.*"
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static source verification at pinned commit 96710ea251ec; no binary execution."
  - claim: "counterNonceGenInto and both C ABI wrappers forward directly to nonceGenInto without adding a keypair consistency check."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Static source verification of src/c_api.zig L533-634 and src/musig2.zig L917-941."
  - claim: "partialSignConsume unconditionally wipes secnonce at L1018 before rejecting derive_pubkey(sk) != sn.pk with InvalidNonce at L1036-1040."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static source verification of src/musig2.zig L1008-1040."
  - claim: "include/schnorr448.h L429-493 does not state that (sk, pk) keypair consistency is unchecked by nonce_gen and counter_nonce_gen."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static source verification of include/schnorr448.h L429-493 and L543-563."
finder_confidence: 0.98
prior_art: "Checked existing findings on COD-ext-schnorr448-c-api including FND-073399 (collapsed C key-error status in wrappers) and FND-074758 (MuSig2* secret-key boundary tests), plus TASK-046604 (partial_sign unconditional secnonce zeroization) and MCP duplicate_check (duplicate: false). None address mismatched (sk, pk) acceptance in schnorr448_musig2_nonce_gen and schnorr448_musig2_counter_nonce_gen."
pins:
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "825-941"
    symbol: "raw.nonceGenInto and raw.counterNonceGenInto"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L825-L941"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/c_api.zig"
    blob: "a0243f05045593318e11b63919b7326aa06f97f0"
    lines: "533-634"
    symbol: "schnorr448_musig2_nonce_gen and schnorr448_musig2_counter_nonce_gen"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/c_api.zig#L533-L634"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "include/schnorr448.h"
    blob: "56882da8c8b8f608b5ac078170f5919a707eefa6"
    lines: "429-565"
    symbol: "schnorr448_musig2_nonce_gen, schnorr448_musig2_counter_nonce_gen, schnorr448_musig2_partial_sign"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/include/schnorr448.h#L429-L565"
links:
  - type: "about"
    target: "COD-ext-schnorr448-c-api"
  - type: "about"
    target: "IMP-ext-schnorr448"
  - type: "cites"
    target: "FND-073399"
    note: "Prior C API key-error reporting finding on BP-WG/schnorr448; does not cover mismatched (sk, pk) acceptance in nonce generation."
  - type: "cites"
    target: "FND-074758"
    note: "Prior MuSig2* secret-key validation test gap; does not cover (sk, pk) correspondence in nonce_gen or counter_nonce_gen."
---

## What the text says

In `include/schnorr448.h` (lines 429-493), `schnorr448_musig2_nonce_gen` and `schnorr448_musig2_counter_nonce_gen` return `SCHNORR448_ERR_INVALID_KEY` when `sk`, `pk`, or `aggpk` is invalid, and `schnorr448_musig2_partial_sign` (lines 543-563) unconditionally zeroizes `secnonce` and checks `derive_pubkey(sk) == secnonce->pk`.

## The issue

This finding is about the `BP-WG/schnorr448` Decaf448 MuSig2* C ABI and Zig implementation, not the SHRINCS scheme itself. In `src/musig2.zig`, `nonceGenInto` (lines 825-915) and `counterNonceGenInto` (lines 917-941) validate `pk` and `sk` separately and never check that `sk` derives `pk`. Both C entry points return `SCHNORR448_OK` for a mismatched `(sk, pk)` pair and store the mismatched `pk` in `out_secnonce->pk`.

## Does it matter

Signing still fails safe, because `partialSignConsume` checks `derive_pubkey(sk) == secnonce->pk` and refuses to sign. However, in counter mode on RNG-less devices where `sk` is mandatory and counter reuse is forbidden, returning `SCHNORR448_OK` consumes a monotonic counter value, outputs an unusable `pubnonce`, and delays detection until `partial_sign` destroys `secnonce` and returns `SCHNORR448_ERR_INVALID_NONCE`.

## What would fix it

In `counterNonceGenInto`, derive `pk` from `sk` (or verify `derive_pubkey(sk) == pk` in constant time and return `InvalidSecretKey` / `SCHNORR448_ERR_INVALID_KEY` on mismatch). In `nonceGenInto`, either verify `derive_pubkey(sk) == pk` when `sk` is non-null or explicitly document in `include/schnorr448.h` that keypair consistency is deferred to `partial_sign`.

## Words I introduce

None.

---

## Detailed write-up

### 1. Independent validation in `nonceGenInto` and `counterNonceGenInto`

In `src/musig2.zig` (blob `1969a40bf1f0720fbd18d5e12cb7206264332dbc`, lines 825-843 and 912-941):
- `nonceGenInto` checks `elemValidatePoint(pk, false)` (line 835), parses `sk` via `Scalar.fromBytesCanonical` and checks `!x.isZero()` (lines 836-840), and checks `aggpk` if non-null (lines 841-843).
- No scalar-base multiplication compares `sk * G` against `pk`.
- Lines 853-915 mix `sk` into `rand_buf`, derive `(k1, k2)` over the transcript including `pk`, compute `out_pubnonce = (k1 * G, k2 * G)`, store `out_secnonce.pk = pk.*` (line 914), and return success.
- `counterNonceGenInto` (lines 917-941) takes a mandatory non-null `sk: *const decaf448.SecretKey`, encodes `counter` as `[0; 24] || be64(counter)`, and forwards directly to `nonceGenInto` with no keypair consistency check.
- Both C ABI exports `schnorr448_musig2_nonce_gen` (`src/c_api.zig:533-582`) and `schnorr448_musig2_counter_nonce_gen` (`src/c_api.zig:594-634`) forward directly to `musig2.raw.nonceGenInto` and `musig2.raw.counterNonceGenInto`, returning `SCHNORR448_OK` on any valid canonical `sk` paired with any distinct valid canonical `pk`.

### 2. Late failure and unconditional `secnonce` zeroization in `partialSignConsume`

In `src/musig2.zig` (lines 1008-1040):
- `partialSignConsume` immediately copies `*secnonce` and calls `secnonce.zeroize()` at line 1018 before running any key checks.
- At lines 1036-1040, it computes `elemScalarMulBaseEncode(&pk, &x)` and tests `!std.crypto.timing_safe.eql([56]u8, pk, sn.pk)`, returning `error.InvalidNonce` (`SCHNORR448_ERR_INVALID_NONCE`).
- Consequently, a caller who mistakenly pairs `(sk, pk_other)` receives `SCHNORR448_OK` from `schnorr448_musig2_nonce_gen` or `schnorr448_musig2_counter_nonce_gen`, advances its monotonic counter and transmits `out_pubnonce`, and only hits `SCHNORR448_ERR_INVALID_NONCE` (with `secnonce` already zeroed) inside `schnorr448_musig2_partial_sign`.

### 3. Contrast with `detPrepareNonces` and header contract

By contrast, `detPrepareNonces` (`src/musig2.zig:650-666`) derives `out_secnonce.pk` directly from `sk` via `elemScalarMulBaseEncode(&out_secnonce.pk, &x)` and verifies membership in `pubkeys`, preventing mismatched `(sk, pk)` state by construction. In `include/schnorr448.h` (lines 429-493), neither `schnorr448_musig2_nonce_gen` nor `schnorr448_musig2_counter_nonce_gen` documents that keypair consistency between `sk` and `pk` is unchecked during nonce generation.
