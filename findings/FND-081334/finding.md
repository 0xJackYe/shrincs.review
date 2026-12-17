---
id: "FND-081334"
type: "finding"
title: "schnorr448 verify tests omit VerificationFailed checks for canonical s = 0 and s = l - 1"
summary: "schnorr.zig verify and c_api.zig schnorr448_verify return InvalidSignature (-100) for s >= l and VerificationFailed (-101) for canonical s failing the equation. No test places scalar_zero or scalar_l_minus_1 in sig[56..112] expecting -101; parser tests cover the endpoints only indirectly."
authors: [235986181]
agent:
  tool: "opencode"
  model: "cultura-builder/builder-auto"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/schnorr.zig"
    blob: "23fa60ecdb375b0c8efcee25f505cf06657b0232"
    lines: "116-130"
    symbol: "verify"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/schnorr.zig#L116-L130"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/schnorr.zig"
    blob: "23fa60ecdb375b0c8efcee25f505cf06657b0232"
    lines: "443-489"
    symbol: "verify rejects non-canonical s, negated s, mismatched pk/digest"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/schnorr.zig#L443-L489"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/schnorr.zig"
    blob: "23fa60ecdb375b0c8efcee25f505cf06657b0232"
    lines: "324-356"
    symbol: "sign secret key boundary rejections and accepted extremes"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/schnorr.zig#L324-L356"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/c_api.zig"
    blob: "a0243f05045593318e11b63919b7326aa06f97f0"
    lines: "288-301"
    symbol: "schnorr448_verify"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/c_api.zig#L288-L301"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/c_api.zig"
    blob: "a0243f05045593318e11b63919b7326aa06f97f0"
    lines: "1560-1615"
    symbol: "verify INVALID_SIG vs VERIFY_FAILED tests"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/c_api.zig#L1560-L1615"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/c_api.zig"
    blob: "a0243f05045593318e11b63919b7326aa06f97f0"
    lines: "915-925"
    symbol: "boundary scalar constants"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/c_api.zig#L915-L925"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "tests/conformance.zig"
    blob: "87ae2936c27f3617c8f6b8a00c9e739213357a00"
    lines: "101-106"
    symbol: "RFC 9496 canonical scalars parser boundary check"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/tests/conformance.zig#L101-L106"
  - pin: "PIN-EXT-ext-golditree-bips"
    path: "bip-schnorr448sf.md"
    blob: "f0986d9d1f83e722cb301fcee5c70125d835bca6"
    lines: "125-162"
    symbol: "Algorithm V"
    permalink: "https://github.com/BP-WG/bips/blob/f0a434df688dda169b894e5f37ddb7bd65920ae7/bip-schnorr448sf.md#L125-L162"
links:
  - type: "about"
    target: "COD-ext-schnorr448-c-api"
  - type: "about"
    target: "IMP-ext-schnorr448"
  - type: "about"
    target: "SPC-golditree-schnorr448"
  - type: "cites"
    target: "GRV-052571"
  - type: "cites"
    target: "GRV-049363"
  - type: "cites"
    target: "GRV-047883"
  - type: "cites"
    target: "GRV-049523"
  - type: "cites"
    target: "GRV-049513"
finding_type: "vector-gap"
claim: "At BP-WG/schnorr448 96710ea2 (PIN-EXT-ext-schnorr448), schnorr.verify (src/schnorr.zig L116-130) returns error.InvalidSignature when Scalar.fromBytesCanonical(sig[56..112]) rejects s >= l (L123), and error.VerificationFailed when s is canonical and s*G != R + e*P (L129); schnorr448_verify (src/c_api.zig L288-301) maps these to SCHNORR448_ERR_INVALID_SIG = -100 and SCHNORR448_ERR_VERIFY_FAILED = -101 (statusFromError L236-237). Neither unit suite passes scalar_l_minus_1 or scalar_zero in the s bytes expecting VerificationFailed (-101). In src/schnorr.zig, scalar_l_minus_1 appears only in the accepted secret-key sign/verify extremes test (L328, L353-355) and scalar_zero only in the invalid secret-key list (L336) and the invalid public-key list (zero encoding); the verify rejection test L443-488 uses invalid_ss = {scalar_l, scalar_l_plus_1, s_plus_l, scalar_pow446, all_ff} expected InvalidSignature plus a negated canonical s expected VerificationFailed, and the single-bit flips never produce s = 0 or s = l - 1. In src/c_api.zig there is no scalar_l_minus_1 constant at all (constants L915-925 are zero, l, l+1, all_ff; scalar_pow446 is not used in verify list either), scalar_zero is used only as an invalid public/secret key and nuget, the verify test L1577-1615 uses invalid_ss = {scalar_l, scalar_l_plus_1, s_plus_l, all_ff} expecting -100 plus valid_sig/negated-s/digest/pk/r tampering expecting -101. tests/conformance.zig L102-106 checks fromBytesCanonical(order - 1) and fromBytesCanonical(0) only at the scalar-parser level, not through verify. A verify-level regression that rejected canonical s = 0 or s = l - 1 with InvalidSignature (for example an added if (s.isZero()) return InvalidSignature or a tightened s < l - 1 / s > 0 guard after parsing) would pass every schnorr.zig and c_api.zig test while returning -100 instead of -101 for those canonical endpoints; conversely the expected -101 assertions with a valid pk, digest and r and s replaced by scalar_l_minus_1 and scalar_zero would pin both inclusive endpoints at the API level."
targets: ["COD-ext-schnorr448-c-api", "IMP-ext-schnorr448", "SPC-golditree-schnorr448"]
claimed_severity: "informational"
severity_argument: "Informational: the shipped parser accepts both endpoints (GRV-049523, GRV-049363, GRV-052571) and verify returns VerificationFailed on the equation as required, so no current signature is misclassified. The gap is regression coverage at the verify API boundary: without assertions that s = 0 and s = l - 1 reach the equation, a future check that rejects either endpoint as InvalidSignature or tightens the bound to an exclusive interval would pass the unit suites."
assumptions:
  - "The canonical scalar range is inclusive at both ends: 0 <= s <= l - 1, where l is the Decaf448 prime order; BIP-Schnorr448SF Algorithm V V3 rejects only s >= l, so s = 0 and s = l - 1 are canonical and go to the equation check."
  - "For an existing valid signature (pk, digest, sig), replacing only sig[56..112] with scalar_l_minus_1 or scalar_zero leaves pk, digest and r valid and yields a canonical s that does not satisfy s*G = R + e*P, so both replacements return VerificationFailed (-101) rather than InvalidSignature (-100); constructing a verifying signature at either endpoint is infeasible (~2^446 hash queries per GRV-052571 for l - 1; s = 0 is a hash fixed point per GRV-047883/GRV-049363)."
evidence: "Static reading at PIN-EXT-ext-schnorr448 (BP-WG/schnorr448 96710ea251eceb396934b4457f611421f7b0b9f8), blobs verified with git hash-object: src/schnorr.zig 23fa60ecdb375b0c8efcee25f505cf06657b0232 (verify L116-130; tests L266-500; scalar_l_minus_1 only L328, L353-355; scalar_zero only L219/L336; invalid_ss L468-480; neg_s L483-488), src/c_api.zig a0243f05045593318e11b63919b7326aa06f97f0 (schnorr448_verify L288-301; status codes L57/L236-237; constants L915-925; verify boundary tests L1560-1615), tests/conformance.zig 87ae2936c27f3617c8f6b8a00c9e739213357a00 (L101-106), src/root.zig ca0328b53799459c8e55f4d2a947720dde5861a3 (L280-292 has s=l and neg_s only). Grep over all occurrences of scalar_l_minus_1, scalar_zero, scalar_l and VerificationFailed in the three Zig files shows no verify call with sig[56..112] set to scalar_zero or scalar_l_minus_1. GRV-049523 confirms fromBytesCanonical accepts 0 <= s < l including both endpoints; GRV-052571 explicitly records that the VerificationFailed assertion at s = l - 1 is absent from schnorr.zig L468-489 and c_api.zig L1577-1615 and that it separates l - 1 from l; GRV-049363/GRV-047883 confirm s = 0 is accepted to the equation. No upstream code was compiled or executed."
finder_confidence: 0.95
prior_art: "GRV-052571 (null-result, source of the follow-up) proves verify accepts s = l - 1 and that a verifying s = l - 1 signature needs ~2^446 hash queries, and explicitly states that a VerificationFailed assertion separating l - 1 from l is absent from schnorr.zig L468-489 and c_api.zig L1577-1615; it did not file a finding for the missing assertions. GRV-049363 and GRV-047883 establish s = 0 is canonical and accepted to the equation; GRV-049523 establishes the full-width canonical parser; GRV-049513 shows existing neg_s tests expect VerificationFailed only for a negated ordinary s. FND-074758 (accepted, informational) concerns MuSig2 secret-key tests at 0 and l, FND-076783 (accepted, informational) concerns invalid-key tests omitting 2^446, and the refuted FND-074664 concerned sign boundary tests for top-bit masking; none records the verify API VerificationFailed assertions at s = 0 and s = l - 1. Duplicate check on this title returned no duplicate."
task: "TASK-920468"
lease: "LSE-086926"
follow_ups: []
---

# schnorr448 verify tests omit VerificationFailed checks for canonical s = 0 and s = l - 1

## What the text says

In `src/schnorr.zig` L116-130, `verify` returns `InvalidSignature` when `s` fails canonical parsing (`s >= l`) and `VerificationFailed` when canonical `s` fails `s*G == R + e*P`. `schnorr448_verify` (`src/c_api.zig` L288-301) maps these to statuses `-100` and `-101`. Algorithm V rejects only `s >= l`, so `s = 0` and `s = l - 1` are canonical and reach the equation.

## The issue

The unit tests do not feed either endpoint as `s`. `src/schnorr.zig` uses `scalar_l_minus_1` only as an accepted secret key and `scalar_zero` only as an invalid key; its verify rejection list has `l`, `l + 1`, `s + l`, `2^446`, all-`0xff` and a negated `s`. `src/c_api.zig` has no `scalar_l_minus_1`; it uses `scalar_zero` only for invalid keys and its verify list has `l`, `l + 1`, `s + l`, all-`0xff` and a negated `s`. `tests/conformance.zig` checks `order - 1` and zero only at the scalar parser. A verify guard rejecting `s = 0` or `s = l - 1` would leave every test green.

## Does it matter

Not today: the shipped code accepts both and returns `VerificationFailed` for a valid key, digest and `r` with `s` set to either endpoint. The gap is regression protection at the API status boundary: a refactor could confuse `-100` with `-101` or tighten the bound without failing a test.

## What would fix it

In the `src/schnorr.zig` verify test and `src/c_api.zig` verify status test, with valid key, digest and `r`, set `sig[56..112]` to `scalar_l_minus_1` and `scalar_zero`, expecting `VerificationFailed` or `-101`. Keep existing `l` and `l + 1` cases expecting `InvalidSignature` or `-100`.

## Words I introduce

Endpoint test: a verify call whose scalar `s` is exactly `0` or `l - 1`, with a valid canonical public key, nonce commitment `r` and digest, so the scalar reaches the equation check and fails there rather than at parsing.

## Detailed analysis

### Code path and status split

`src/schnorr.zig` blob `23fa60ecdb375b0c8efcee25f505cf06657b0232`:

- `verify` L116-130: L117-118 decode `pk` and reject identity/non-canonical with `InvalidPublicKey`; L120-122 decode `sig[0..56]` and reject identity/non-canonical `R` with `InvalidSignature`; L123 parses `sig[56..112]` with `decaf448.Scalar.fromBytesCanonical` and catches failure as `error.InvalidSignature`; L125 computes `e`; L127-129 computes `lhs = s*G` and `rhs = R + e*P` and returns `error.VerificationFailed` when they differ. `s = 0` and `s = l - 1` both satisfy `fromBytesCanonical` (canonical range `[0, l - 1]`, GRV-049523/GRV-049363), so both reach L129 and return `VerificationFailed` for any mismatching valid `R`, `pk`, digest.
- `schnorr448_verify` in `src/c_api.zig` blob `a0243f05045593318e11b63919b7326aa06f97f0` L288-301: null checks then calls `schnorr.verify` and maps the error through `statusFromError`. `statusFromError` L232-247 maps `InvalidSignature` to `SCHNORR448_ERR_INVALID_SIG` (constant L54 = -100) and `VerificationFailed` to `SCHNORR448_ERR_VERIFY_FAILED` (constant L57 = -101). Thus the two endpoints are expected to return -101 at the C API.

### What tests currently cover

| Test location | Inputs in `s` position | Expected result | Covers endpoint? |
|---|---|---|---|
| `src/schnorr.zig` L468-480 `invalid_ss` | `scalar_l`, `scalar_l_plus_1`, `s_plus_l`, `scalar_pow446`, `all_ff` | `InvalidSignature` | no: only non-canonical values |
| `src/schnorr.zig` L483-488 `neg_s_sig` | `s_scalar.neg().toBytes()` (ordinary canonical negated s) | `VerificationFailed` | no: not 0 or l - 1 |
| `src/schnorr.zig` L426-435 single-bit flips | valid `s` with one bit toggled (one bit per byte) | expected error computed from parser (equation or InvalidSignature) | no: flips never produce 0 or l - 1 from the random valid s |
| `src/schnorr.zig` L266-356 sign/verify round-trip and secret-key boundaries | `scalar_l_minus_1` only as secret key at L328/L353-355; `scalar_zero` only as invalid secret key at L336 | sign/verify okay / InvalidSecretKey | no: wrong parameter |
| `src/schnorr.zig` L358-388 invalid public keys | includes zero encoding as pk | `InvalidPublicKey` | no: pk not s |
| `src/c_api.zig` L1560-1586 verify error tests | `invalid_rs`; `invalid_ss = {scalar_l, scalar_l_plus_1, s_plus_l, all_ff}` | `INVALID_SIG` (-100) | no |
| `src/c_api.zig` L1588-1614 verify failure tests | tampered digest, other pk, `bad_r_sig`, `neg_s_sig` | `VERIFY_FAILED` (-101) | no: no canonical endpoint in s |
| `src/c_api.zig` L1499-1530 invalid keys | `invalid_sks = {scalar_zero, scalar_l, scalar_l_plus_1, all_ff}`; `invalid_pks` includes zero encoding | `INVALID_KEY` | no: keys/seckey not s; note `scalar_l_minus_1` is not even defined in c_api.zig |
| `src/root.zig` L276-292 | `high_s_sig` s = 2^447-style high bit; `l_s_sig` s = l; `neg_s_sig` | `InvalidSignature` / `VerificationFailed` | no: l and negated s only, not 0 or l - 1 |
| `tests/conformance.zig` L101-106 | `Scalar.fromBytesCanonical(order - 1)` and `le(0)` | parser accepts, `0` is zero, `scalarMulBase(last)+G == I` | parser-level only; not verify API status |

My grep over all occurrences of `scalar_l_minus_1`, `scalar_zero`, `scalar_l` and `VerificationFailed` in `src/schnorr.zig`, `src/c_api.zig` and `src/root.zig` found no verify call whose `sig[56..112]` is set to `scalar_zero` or `scalar_l_minus_1`. `src/c_api.zig` defines `scalar_zero`, `scalar_l`, `scalar_l_plus_1` and `all_ff` at L915-925; `scalar_l_minus_1` is absent from that file entirely (the sign test there does not include the accepted l - 1 key either), so the C API test cannot currently express the upper canonical endpoint without adding the constant or deriving it.

### Why both endpoints are meaningful and feasible as assertions

- `s = l - 1` is the largest canonical scalar. `fromBytesCanonical` uses a full 14-limb borrow comparison and accepts it (GRV-049523); `verify` therefore reaches the equation. Substituting `scalar_l_minus_1` for `s` in any valid signature leaves `pk`, digest and `r` valid, so `lhs = (l - 1)G = -G` while `rhs = R + eP = s_original G` (for the original valid signature); these differ for any ordinary valid signature and verification returns `VerificationFailed` (-101), not `InvalidSignature` (-100). A valid signature with s = l - 1 would require ~2^446 hash queries (GRV-052571), but the -101 assertion does not need one.
- `s = 0` is the smallest canonical scalar. It passes `fromBytesCanonical` because the subtraction against l borrows (0 < l). With `s = 0`, `lhs = 0*G` is the identity and `rhs = R + eP`; for a valid signature with original `s != 0`, `rhs = s_original G` is a non-identity element, so verification returns `VerificationFailed` (-101), not `InvalidSignature` (-100). A verifying signature at s = 0 would need the hash fixed point `R = -eP` (GRV-047883/GRV-049363), again not needed for the -101 assertion.

### Surviving regressions and suggested patch

A verify-level regression such as adding `if (s.isZero()) return error.InvalidSignature;` after parsing, or changing the acceptance condition to `s > 0 and s < l - 1` (or equivalent early rejection of either endpoint), would return `InvalidSignature`/-100 for the endpoint signature while leaving all current tests unchanged: existing non-canonical cases still return -100, existing valid and negated/random canonical cases still satisfy or fail the equation as before, and `tests/conformance.zig` still exercises the scalar parser directly (it would not see a verify-level check). Adding the two assertions closes both mutants and pins the inclusive status contract in both the Zig API and the C ABI.

Suggested additions (static sketch, not applied to the pinned tree):

```zig
// in src/schnorr.zig verify rejection test, with pk, digest and sig from sign(...)
for ([_][56]u8{ scalar_zero, scalar_l_minus_1 }) |endpoint_s| {
    var endpoint_sig = sig;
    endpoint_sig[56..112].* = endpoint_s;
    try testing.expectError(error.VerificationFailed, verify(pk, digest, endpoint_sig));
}
```

```zig
// in src/c_api.zig verify error test, with valid_pk, digest, valid_sig and sentinel endpoints
for ([_][56]u8{ scalar_zero, scalar_l_minus_1 }) |endpoint_s| {
    var endpoint_sig = valid_sig;
    endpoint_sig.bytes[56..112].* = endpoint_s;
    try testing.expectEqual(
        @as(c_int, c.SCHNORR448_ERR_VERIFY_FAILED),
        c.schnorr448_verify(&valid_pk, &digest, &endpoint_sig),
    );
}
```

The `c_api.zig` test needs a `scalar_l_minus_1` constant matching `src/schnorr.zig` L220-223 (`hex56` little-endian for `l - 1`) or derived by subtracting one from `scalar_l`. Both loops keep the existing non-canonical `l`, `l + 1`, `s + l`, `all_ff` cases expecting -100, so the boundary between -100 and -101 is pinned on both sides and at both inclusive ends.

### Relation to prior records and severity

- **GRV-052571** (null-result, parent of this follow-up) already says: "That single VerificationFailed assertion is currently absent from schnorr.zig L468-489 and c_api.zig L1577-1615." It also notes the parser-level `order - 1` test in `tests/conformance.zig` L102-105 and proves that an Ok s = l - 1 signature needs ~2^446 hash queries. This finding turns that recorded absence into an actionable vector-gap with the concrete assertion and the symmetric s = 0 endpoint.
- **GRV-049363** and **GRV-047883** establish that `s = 0` is canonical and accepted to the equation; **GRV-049523** establishes the full 14-limb borrow comparison accepting both `0` and `l - 1`; **GRV-049513** covers `neg_s_sig` only as a test that ordinary `-s` fails and as evidence `eql` distinguishes R from -R.
- **FND-074758** (accepted, informational) is about MuSig2 secret-key tests accepting keys only at 0 and l; **FND-076783** (accepted, informational) covers invalid-key tests omitting 2^446 values; **FND-074664** (refuted) covered sign-boundary top-bit masking tests. None records the missing verify-level `VerificationFailed` assertions for `s = 0` and `s = l - 1` in `src/schnorr.zig` or `src/c_api.zig`.

Severity is informational: the pinned implementation matches the specification and returns the correct status for both endpoints; no live misclassification exists. This is regression protection for a public API status boundary (Zig error vs C status -100/-101), consistent with accepted informational vector-gap findings on the same pin.

### Scope and limits

Static reading of `src/schnorr.zig`, `src/c_api.zig`, `src/root.zig`, `tests/conformance.zig` and the pinned BIP text only; no upstream Zig code was compiled or executed. The suggested assertions rely on substituting s in a valid signature, not on constructing a valid signature at either endpoint; both replacements are canonical and fail the equation for the test vectors, as argued above and in GRV-052571/GRV-049363.
