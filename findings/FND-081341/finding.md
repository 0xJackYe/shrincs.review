---
id: "FND-081341"
type: "finding"
finding_type: "vector-gap"
title: "No direct test pins elemDecodeInto leaving a sentinel Element unchanged on false"
summary: "Tests in src/musig2.zig and src/c_api.zig reach elemDecodeInto false paths only through higher-level errors. None initialises a sentinel Element, calls elemDecodeInto with invalid or identity encoding, and checks false plus unchanged bytes; a unit test would pin the no-write-on-false invariant."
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
task: "TASK-920512"
lease: "LSE-086933"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: test coverage only, no known effect on any property. The pinned code already returns before writing out on both false paths (GRV-052864); the gap is the absence of a direct regression test for that output-buffer postcondition."
claim: "At BP-WG/schnorr448 commit 96710ea251eceb396934b4457f611421f7b0b9f8, private noinline elemDecodeInto (src/musig2.zig L215-220) decodes into a local pt and assigns out.* = pt only after decode success and the allow_identity/identity check. The unit tests in musig2.zig (starting L1143) never call elemDecodeInto (all 11 occurrences are in production code at L215-220, L519, L521, L525, L606, L776, L809, L954, L962, L982-983), and c_api.zig tests cannot call the private helper: they assert public error codes, secnonce zeroization, and public output buffers untouched on null-pointer errors, but never observe an Element output buffer after elemDecodeInto returns false. Therefore no test directly exercises an invalid encoding or identity with allow_identity=false and asserts false plus unchanged sentinel bytes, and a refactor that moved out.* = pt before the identity check or wrote through a temporary would not fail the current error-return tests. A minimal unit test with sentinel-filled Element values is specified in the detailed section."
targets:
  - "COD-ext-schnorr448-c-api"
  - "IMP-ext-schnorr448"
  - "SPC-golditree-schnorr448"
assumptions:
  - "The question asks specifically for a direct unit test of elemDecodeInto in src/musig2.zig tests or the C API tests; tests in the decaf448 submodule or in other repositories are out of scope."
  - "A test in src/musig2.zig can call the private helper because the test block is in the same file; the C ABI does not expose Element or elemDecodeInto."
evidence: "Searched all of src/musig2.zig for elemDecodeInto: occurrences at L215 (definition), L519, L521, L525, L606, L776, L809, L954, L962, L982, L983; none at or after the test block starts at L1143. Searched sentinel/0xA5/0x5A/poison/canary/unchanged patterns in src/musig2.zig and src/c_api.zig. The musig2 tests exercise invalid encodings and identity only through keyAgg (L1381-1393: scalar_zero, field_p, all_ff, invalid_elem_non_canonical, invalid_elem_negative_lsb, invalid_elem_non_square -> InvalidPublicKey), nonceAgg (L1757-1775: identity R1/R2 and invalid_elem_non_canonical/invalid_elem_negative_lsb -> InvalidNonce), partialVerify (L1903-1911: identity pubnonce and scalar_zero/invalid_elem_non_square public key -> InvalidNonce/InvalidPublicKey), and deterministicSign (L2062-2082: scalar_zero/invalid_elem_non_square pubkeys, invalid_elem_non_canonical/negative_lsb aggothernonce). These only assert returned errors. c_api.zig has no elemDecodeInto reference; its sentinel checks at L1808-1825 cover public output structs on null-pointer errors and L2012-2014 cover psig untouched when secnonce reuse is rejected, plus L1966-2140 error status mappings/secnonce zeroization; none inspects a local Element or the postcondition of elemDecodeInto on false. Static reading only; no code compiled or executed, no authenticated API used."
finder_confidence: 0.98
prior_art: "MCP read of GRV-052864 (source of this follow-up) shows it answered TASK-047452 by static source tracing: elemDecodeInto returns false before the only write to out on both decode failure and identity rejection, and callers either exit on false or are guarded. It did not search the test blocks for a direct sentinel assertion. MCP duplicate_check on the final title returned duplicate=false (nearest LEAD-auto-GRV-052864-1 0.385, then GRV-042104 0.176); no existing vector-gap record was found for this helper. Related records GRV-048133 (public-key canonicality/identity checks at the C API), GRV-048342 (second_key sentinel validation), and GRV-047886 (identity nonce encoding) concern different checks."
pins:
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "215-220"
    symbol: "elemDecodeInto: local decode, decode-error return false, identity return false, out.* assignment only on success"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L215-L220"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "1143-1146"
    symbol: "start of the musig2.zig unit test block; no elemDecodeInto calls in tests"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L1143-L1146"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "1204-1229"
    symbol: "existing test constants scalar_zero, all_ff, invalid_elem_non_canonical, invalid_elem_negative_lsb and invalid_elem_non_square reusable in the minimal test"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L1204-L1229"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "1381-1393"
    symbol: "keyAgg invalid/identity public-key tests assert only error.InvalidPublicKey"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L1381-L1393"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "1757-1775"
    symbol: "nonceAgg identity/non-canonical PubNonce rejection tests assert only error.InvalidNonce"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L1757-L1775"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "1903-1911"
    symbol: "partialVerify identity/non-canonical nonce and public-key rejection tests assert only error codes"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L1903-L1911"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "2062-2082"
    symbol: "deterministicSign invalid pubkey and aggothernonce rejection tests assert only error codes"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L2062-L2082"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/c_api.zig"
    blob: "a0243f05045593318e11b63919b7326aa06f97f0"
    lines: "1808-1825"
    symbol: "C API sentinel-filled public output structs for null-pointer error checks"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/c_api.zig#L1808-L1825"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/c_api.zig"
    blob: "a0243f05045593318e11b63919b7326aa06f97f0"
    lines: "2012-2014"
    symbol: "C API sentinel psig untouched when secnonce reuse is rejected; public struct only, no internal Element"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/c_api.zig#L2012-L2014"
links:
  - type: "about"
    target: "COD-ext-schnorr448-c-api"
  - type: "about"
    target: "IMP-ext-schnorr448"
  - type: "about"
    target: "SPC-golditree-schnorr448"
  - type: "cites"
    target: "GRV-052864"
    note: "Established by source trace that elemDecodeInto writes out.* only after decode and identity checks pass, and audited its callers. It did not check whether unit or C API tests directly assert the unchanged-sentinel postcondition on false; this vector-gap records that no such test exists and supplies the minimal test."
---

## What the text says

`src/musig2.zig` L215-220 defines `elemDecodeInto(out, bytes, allow_identity)`: it decodes into a local `pt`, returns `false` on a decode error at L216, returns `false` at L217 when `allow_identity` is false and `pt` is the identity, and only then assigns `out.* = pt` at L218 before returning `true`.

## The issue

This is about BP-WG/schnorr448, not SHRINCS itself. No test directly checks that `out` is untouched when `elemDecodeInto` returns `false`. The helper's 11 occurrences in `src/musig2.zig` are all production code; none is in the test block starting at L1143, and `src/c_api.zig` cannot call the private helper. Existing invalid-encoding and identity tests call higher-level functions and assert only their error codes, so a regression that wrote `out` before the identity check would pass them.

## Does it matter

The current code already returns before writing on both false paths, so there is no runtime defect today. The risk is future regression: without a sentinel assertion, an output-buffer postcondition that callers rely on could silently change. This is a test-coverage gap with no known effect on any property, hence informational.

## What would fix it

Add one unit test in the `src/musig2.zig` test block that fills an `Element` with a non-zero byte pattern, calls `elemDecodeInto` with an invalid encoding and with the identity encoding under `allow_identity = false`, and asserts both calls return false with every sentinel byte unchanged; optionally assert `allow_identity = true` accepts identity.

## Words I introduce

- **sentinel Element**: an `Element` variable pre-filled with a recognisable byte pattern so any write on a false return is observable.
- **no-write-on-false**: the postcondition that a failed decode leaves the caller's output buffer byte-for-byte unchanged.

---

## Detailed analysis

### Search results

All references to `elemDecodeInto` in `src/musig2.zig` are production code: definition at L215-220 and call sites at L519, L521, L525 (`verifyPubNonceEquation`), L606 (`detNonceHalf`), L776 (`raw.keyAggInto`), L809 (`applyTweakInto`), L954 and L962 (`nonceAggInto`), L982 and L983 (`sessionInitInto`). The file's unit tests begin at L1143; a search for `elemDecodeInto`, `sentinel`, `0xA5`, `0x5A`, `poison`, `canary` or `unchanged` in the test region finds none of the helper. `src/c_api.zig` contains no `elemDecodeInto` reference because the helper is file-private.

Existing tests do reach both false paths indirectly, but assert only returned errors:

- `keyAgg transcript cross-check...` (`src/musig2.zig` L1381-1393): loops `bad_pks` = `scalar_zero` (identity encoding), `field_p`, `all_ff`, `invalid_elem_non_canonical`, `invalid_elem_negative_lsb`, `invalid_elem_non_square`, expecting `error.InvalidPublicKey` from `keyAgg` at three positions.
- `infinity nonce handling...` (L1757-1775): `nonceAgg` rejects identity R1/R2 (`scalar_zero`) and `invalid_elem_non_canonical` / `invalid_elem_negative_lsb` components with `error.InvalidNonce`.
- `partialVerify identifiable aborts...` (L1903-1911): identity pubnonce components and `scalar_zero` / `invalid_elem_non_square` public keys give `error.InvalidNonce` / `error.InvalidPublicKey`.
- `deterministicSign transcript...` (L2062-2082): invalid pubkeys (`scalar_zero`, `invalid_elem_non_square`) and invalid aggothernonce encodings (`invalid_elem_non_canonical`, `invalid_elem_negative_lsb`) return errors.
- C API tests check sentinel-filled public output structs remain untouched on null-pointer errors (`src/c_api.zig` L1808-1825) and that a sentinel `psig` stays untouched when a reused secnonce is rejected (L2012-2014), plus error-status mappings and secnonce zeroization around L1966-2140. They observe public C structs, not the internal `decaf448.Element` parameter of `elemDecodeInto`.

None of these tests would fail if `elemDecodeInto` wrote `out.* = pt` before the `allow_identity` check or wrote a zeroed/partial value on the decode-error path, because fail-fast callers return immediately on false and never read `out`. Only a direct sentinel assertion on the helper pins the output-buffer behavior independently of those error-return tests.

### Minimal test that pins the behavior

Add this test to the test block of `src/musig2.zig` (after the existing constants at L1204-1229 and before or after any existing test). It reuses `invalid_elem_non_canonical` (a non-canonical 56-byte encoding rejected by `Element.decode`) and `scalar_zero` (the all-zero identity encoding). `decaf448.Element` is 224 bytes (four 56-byte field coordinates); filling raw bytes with a non-zero pattern guarantees the sentinel is not a valid encoded group element or zero state, so any write is detectable.

```zig
test "elemDecodeInto leaves a sentinel Element unchanged on false" {
    const sentinel = [_]u8{0xA5} ** @sizeOf(decaf448.Element);

    // 1. Invalid encoding: decode fails before the identity check.
    var out_bad: decaf448.Element = undefined;
    @memcpy(std.mem.asBytes(&out_bad), &sentinel);
    try testing.expect(!elemDecodeInto(&out_bad, &invalid_elem_non_canonical, false));
    try testing.expectEqualSlices(u8, &sentinel, std.mem.asBytes(&out_bad));

    // 2. Identity encoding with allow_identity = false: rejected before out.* = pt.
    var out_id: decaf448.Element = undefined;
    @memcpy(std.mem.asBytes(&out_id), &sentinel);
    try testing.expect(!elemDecodeInto(&out_id, &scalar_zero, false));
    try testing.expectEqualSlices(u8, &sentinel, std.mem.asBytes(&out_id));

    // 3. Sanity: the same encoding is accepted when identity is allowed and writes out.
    var out_ok: decaf448.Element = undefined;
    @memcpy(std.mem.asBytes(&out_ok), &sentinel);
    try testing.expect(elemDecodeInto(&out_ok, &scalar_zero, true));
    try testing.expect(out_ok.eql(decaf448.Element.identity));

    // 4. Sanity: a valid non-identity encoding overwrites the sentinel on success.
    const pk = try decaf448.derivePublicKey(testSecretKey(7));
    var out_pk: decaf448.Element = undefined;
    @memcpy(std.mem.asBytes(&out_pk), &sentinel);
    try testing.expect(elemDecodeInto(&out_pk, &pk, false));
    try testing.expect(!std.mem.eql(u8, &sentinel, std.mem.asBytes(&out_pk)));
}
```

Cases 1 and 2 are the essential regression assertions (both false returns with unchanged bytes). Case 3 confirms that the identity rejection in case 2 is caused by `allow_identity`, not decode failure, and case 4 confirms that success still writes the decoded element. If maintainers prefer a smaller test, cases 1 and 2 alone pin the no-write-on-false invariant; the optional cases add positive controls. The test belongs in `src/musig2.zig` rather than `src/c_api.zig` because `elemDecodeInto` and `decaf448.Element` are internal Zig APIs not exposed by the C ABI.

### Limits and prior work

- Static reading of the pinned `src/musig2.zig` and `src/c_api.zig` at `96710ea251eceb396934b4457f611421f7b0b9f8`; no Zig build or test was run for this record. The proposed test uses existing constants and `@sizeOf`/`@memcpy` only; its exact syntax may need adjustment for the project's Zig 0.17.1 style, but the assertions are the required ones.
- GRV-052864 proved the current code behavior and caller safety by source trace. This record does not allege a code defect; it records the distinct missing direct regression test and the minimal test to add.
- The C API test suite was searched for all sentinel/untouched patterns; its sentinel coverage concerns public C structs on null-pointer errors and secnonce reuse, not `elemDecodeInto`'s internal `Element` output buffer.
