---
id: "FND-082629"
type: "finding"
finding_type: "vector-gap"
title: "No test pins deterministicSign errdefer tweak_acc scrub or non-null error output staging"
summary: "Tests assert only error codes for deterministicSign tweak and pubkey failures; none directly inspects buildKeyAggContextInto's errdefer with a nonzero tweak_acc or sentinel C outputs on non-null errors. A two-tweak vector and C sentinel assertions would pin both."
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
task: "TASK-920504"
lease: "LSE-088356"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: test-coverage gap only, no known effect on any current property. The pinned implementation already scrubs tweak_acc on buildKeyAggContextInto errors and stages C outputs before success (GRV-052714); the missing regression vectors would detect a future edit that removes the errdefer or writes C outputs before/errantly on validation failure."
claim: "At BP-WG/schnorr448 commit 96710ea251eceb396934b4457f611421f7b0b9f8, src/musig2.zig buildKeyAggContextInto registers `errdefer std.crypto.secureZero(u8, &out.tweak_acc)` at L640 after keyAggInto and then applies tweaks L641-643. deterministicSignInto keeps keyagg_ctx local (L1111-1113), and the C export stages out_pubnonce/out_psig and writes them only after deterministicSignInto succeeds (src/c_api.zig L826-843). Existing deterministicSign rejection tests at musig2.zig L2062-2082 assert only returned errors: invalid tweak/cancel cases pass a single tweak when out.tweak_acc is still zero, so errdefer's scrub of a nonzero accumulated value is unobservable, and no test calls buildKeyAggContextInto directly. C API tests assert sentinel outputs untouched only on NULL-pointer errors (L1808-1825,L1936-1949); non-null invalid tweak/cancelling tweak/pubkey/nonce error tests (L2016-2136) use undefined output buffers and check only status codes. Neither the errdefer zeroization nor C error-output immutability on non-null validation failures is pinned by tests."
targets:
  - "COD-ext-schnorr448-c-api"
  - "IMP-ext-schnorr448"
  - "SPC-golditree-schnorr448"
assumptions:
  - "Tests in the pinned src/musig2.zig and src/c_api.zig are in scope; tests in the decaf448 submodule or other repositories are not required for this private helper."
  - "Current production code behavior is taken from pinned source and GRV-052714: errdefer zeroes tweak_acc and C outputs are written only after success. No Zig build or test was run; the proposed test uses existing helpers/constants and may need Zig 0.17 syntax adjustment."
  - "The future-secret-field risk is preventive regression coverage, not an allegation of a present secret leak in KeyAggContext."
evidence: "Scanned all src/musig2.zig occurrences of buildKeyAggContextInto: only definition L628 and production call L1112; none in unit tests starting L1143. All occurrences of tweak_acc in tests are success assertions or bad_ctx construction (L1246 offset check, L1339 zero tweak_acc, L1427/L1446 chaining, L1473 invalid context input); no test reads tweak_acc after an error. deterministicSign rejection test L2062-2082: invalid sk/nonmember/empty pubkeys/invalid pubkeys reject before or after context build but only expectError; invalid tweak L2069 uses single-element `&.{scalar_l}`; cancellation L2070-2076 uses single `&.{cancel_tweak}`; invalid aggothernonce L2077-2082 fails later; none reaches a nonzero tweak_acc failure or inspects KeyAggContext. src/c_api.zig sentinel suite L1808-1825 defines sent56/sent32/sent112 and pn_out/psig_out; deterministic_sign NULL-pointer calls L1936-1947 are followed by untouched assertions L1948-1949 only. Non-NULL-error tests at L2026-2028, L2037-2045, L2071-2078, L2108, L2133-2136 declare det_pn_tmp/det_psig_tmp/pn_tmp/psig_tmp/dummy_pn/dummy_psig as undefined and assert only return codes; no sentinel check follows. Header include/schnorr448.h L615-657 promises outputs remain untouched on error and staged secrets wiped. tests/conformance.zig only exercises deterministicSign success L255-256/L305. Existing accepted FND-077980 concerns a different unwiped local parsed tacc in validateKeyAggContext when second_key is invalid; it does not cover buildKeyAggContextInto's out.tweak_acc errdefer or error-output sentinel tests. Static reading only; no code compiled or executed, no authenticated API used."
finder_confidence: 0.96
prior_art: "MCP read of GRV-052714 (source of this follow-up) performed the error-path source trace and showed only tweak_acc is wiped, other fields public, C outputs untouched on error; it did not audit whether tests pin either property. GRV-049612 and GRV-053579 analyze other wiping/output-staging paths; FND-077980 is the accepted low finding for validateKeyAggContext's local parsed tacc not wiped when second_key is rejected. This vector-gap is distinct: current code is correct on these paths, but the regression tests do not exercise errdefer with a nonzero tweak_acc nor non-null-error sentinel C outputs. MCP duplicate_check returned duplicate=false (nearest GRV-033744 0.19; GRV-052714 0.161); validate_draft returned ok=true, errors=0, issues=[] (results recorded in notes)."
pins:
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "628-644"
    symbol: "buildKeyAggContextInto errdefer secureZero(out.tweak_acc) registered after keyAggInto and before tweak loop"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L628-L644"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "796-823"
    symbol: "applyTweakInto errors InvalidTweak/DerivationFailed before writing out fields; success writes tweak_acc at L820"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L796-L823"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "1101-1140"
    symbol: "deterministicSignInto local keyagg_ctx, buildKeyAggContextInto try at L1112, defer wipe registered only after success L1113"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L1101-L1140"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "2062-2082"
    symbol: "deterministicSign rejection tests: only expectError, single invalid/cancelling tweak, no errdefer state assertion"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L2062-L2082"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/c_api.zig"
    blob: "a0243f05045593318e11b63919b7326aa06f97f0"
    lines: "783-844"
    symbol: "schnorr448_musig2_deterministic_sign stages outputs and copies only after deterministicSignInto success"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/c_api.zig#L783-L844"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/c_api.zig"
    blob: "a0243f05045593318e11b63919b7326aa06f97f0"
    lines: "1808-1825"
    symbol: "sentinel-filled public C outputs setup"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/c_api.zig#L1808-L1825"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/c_api.zig"
    blob: "a0243f05045593318e11b63919b7326aa06f97f0"
    lines: "1932-1949"
    symbol: "deterministic_sign NULL-pointer errors only are followed by pn_out/psig_out untouched sentinel assertions"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/c_api.zig#L1932-L1949"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/c_api.zig"
    blob: "a0243f05045593318e11b63919b7326aa06f97f0"
    lines: "2016-2079"
    symbol: "non-null deterministic_sign error tests use undefined outputs and assert only status codes"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/c_api.zig#L2016-L2079"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "include/schnorr448.h"
    blob: "56882da8c8b8f608b5ac078170f5919a707eefa6"
    lines: "615-657"
    symbol: "deterministic_sign contract: wipes staged/internal secrets, outputs remain untouched on error, error codes"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/include/schnorr448.h#L615-L657"
links:
  - type: "about"
    target: "COD-ext-schnorr448-c-api"
  - type: "about"
    target: "IMP-ext-schnorr448"
  - type: "about"
    target: "SPC-golditree-schnorr448"
  - type: "cites"
    target: "GRV-052714"
    note: "Source trace of buildKeyAggContextInto errdefer and C output staging; did not inspect test coverage, which this vector-gap records."
  - type: "cites"
    target: "FND-077980"
    note: "Accepted low finding for a different unwiped local parsed tacc in validateKeyAggContext when second_key is invalid; distinct from buildKeyAggContextInto out.tweak_acc errdefer regression coverage."
  - type: "cites"
    target: "GRV-049612"
    note: "Wiping trace for deterministicSign secrets on all paths; no errdefer regression-test audit."
---

## What the text says

In `src/musig2.zig`, `buildKeyAggContextInto` calls `raw.keyAggInto(out, pubkeys)`, registers `errdefer std.crypto.secureZero(u8, &out.tweak_acc)`, then applies tweaks. `deterministicSignInto` keeps that context local. The C export stages public nonce and partial signature and copies them to caller outputs only after success; its header promises untouched outputs on error and wiped staged secrets.

## The issue

This is about BP-WG/schnorr448, not SHRINCS itself. No test calls `buildKeyAggContextInto` directly or reads `tweak_acc` after a failed build. Deterministic-sign rejection tests assert only error codes, and their single invalid or cancelling tweak starts from zero `tweak_acc`, so the errdefer scrub is unobservable. C sentinel checks cover only null-pointer errors; non-null failures use undefined outputs and check only status codes.

## Does it matter

Current code is correct: errdefer wipes accumulated `tweak_acc`, and C outputs are written only after success. The gap is regression protection: removing the errdefer, writing a C output before the fallible call, or adding a secret field without extending the scrub would pass current tests. This is coverage only, informational.

## What would fix it

Add a direct `src/musig2.zig` test calling `buildKeyAggContextInto` with two tweaks: a valid nonzero tweak that accumulates a value, then an invalid or cancelling tweak that fails; assert `tweak_acc` is zero afterward and assert any future secret field is scrubbed. In `src/c_api.zig`, sentinel-fill caller outputs, invoke deterministic signing with invalid or cancelling tweaks, and assert error status plus unchanged bytes.

## Words I introduce

- **two-tweak scrub vector**: a tweak list whose first valid nonzero entry writes an accumulated value and whose second failing entry triggers the error cleanup.
- **sentinel output check**: prefilling caller output bytes with a recognizable pattern and verifying they are unchanged after a rejected call.

---

## Detailed analysis

### Why current tests do not cover the errdefer branch

`buildKeyAggContextInto` (`src/musig2.zig` L628-644) behaves as follows:

1. L633-638 reject empty/oversized signers or oversized tweak counts before any write.
2. L639 `try raw.keyAggInto(out, pubkeys)`. If this fails (invalid or identity public key, aggregate identity), L640's errdefer has not yet been registered and `out` is not written.
3. On success, `keyAggInto` L790-793 initializes `agg_pubkey`, `tweak_acc = zero`, `keyagg_list_hash`, `second_key`.
4. L640 registers `errdefer secureZero(u8, &out.tweak_acc)`.
5. L641-643 loops `try raw.applyTweakInto(out, out, tw)`. A failing `applyTweakInto` returns `InvalidTweak` at L804 or `DerivationFailed` at L812 before writing any field; on error the errdefer zeros `out.tweak_acc`.

Two facts make existing tests blind to this branch:

- `buildKeyAggContextInto` is private `noinline` and appears only at its definition L628 and production call L1112. No unit test calls it, so no test can hold `keyagg_ctx` and read `tweak_acc` after the error. `deterministicSignInto`'s local `keyagg_ctx` is gone on return, and its later `defer secureZero(&keyagg_ctx.tweak_acc)` at L1113 is registered only after the `try` succeeds.
- All current deterministicSign error vectors either fail before tweak accumulation (invalid signer/pubkey/count), fail after context build (invalid secret key, invalid nonce), or use a single tweak (`&.{scalar_l}` at L2069 or `&.{cancel_tweak}` at L2075). With one tweak, `out.tweak_acc` is zero from `keyAggInto` before `applyTweakInto`; a no-op or missing errdefer at that point is statistically indistinguishable. None passes two tweaks where the first succeeds with a nonzero value and the second fails.

Search summary (`scan_tests_output.txt`): `buildKeyAggContextInto` occurrences = 2 (definition L628, production call L1112); test-region `tweak_acc` occurrences only at L1246 (offset assertion), L1339 (zero tweak success), L1427 and L1446 (success chains), L1473 (invalid context input). None asserts scrubbed state after an error.

### Minimal Zig vector that guards the errdefer

Add to the test block of `src/musig2.zig` (same file can call private helpers/constants `testSecretKey`, `testTweak`, `scalar_l`, `keyAggCoeff`):

```zig
test "buildKeyAggContextInto errdefer zeros accumulated tweak_acc" {
    const sk = testSecretKey(7);
    const pk = try decaf448.derivePublicKey(sk);
    const t_ok = testTweak(55); // canonical nonzero valid tweak

    // Positive control: one valid tweak really makes tweak_acc nonzero.
    var ctx_ok: KeyAggContext = undefined;
    try buildKeyAggContextInto(&ctx_ok, &.{pk}, &.{t_ok});
    try testing.expectEqual(t_ok, ctx_ok.tweak_acc);

    // Invalid second tweak: first succeeds (out.tweak_acc = t_ok), second fails,
    // then errdefer must scrub the accumulated tweak_acc.
    var ctx_bad: KeyAggContext = undefined;
    try testing.expectError(error.InvalidTweak,
        buildKeyAggContextInto(&ctx_bad, &.{pk}, &.{ t_ok, scalar_l }));
    try testing.expectEqual(@as([56]u8, @splat(0)), ctx_bad.tweak_acc);

    // Companion cancellation path: second tweak cancels Q0 + t_ok*G.
    const ctx0 = try keyAgg(&.{pk});
    const a1 = keyAggCoeff(&ctx0, &pk);
    const x = try decaf448.Scalar.fromBytesCanonical(sk);
    const t_ok_s = try decaf448.Scalar.fromBytesCanonical(t_ok);
    const cancel_after_first = a1.mul(x).add(t_ok_s).neg().toBytes();
    var ctx_cancel: KeyAggContext = undefined;
    try testing.expectError(error.DerivationFailed,
        buildKeyAggContextInto(&ctx_cancel, &.{pk}, &.{ t_ok, cancel_after_first }));
    try testing.expectEqual(@as([56]u8, @splat(0)), ctx_cancel.tweak_acc);
}
```

Why two tweaks are essential: with `{t_ok, scalar_l}`, the first iteration writes `ctx_bad.tweak_acc = t_ok` via `applyTweakInto` L820. The second returns `InvalidTweak` before writing. If line 640's errdefer is removed or changed to wipe the wrong field, `ctx_bad.tweak_acc` remains `t_ok` (nonzero) and the assertion fails. The cancellation companion gives the same observable property for the `DerivationFailed` exit L812. If a future edit adds a secret field to `KeyAggContext`, the same test location should initialize/accumulate that field on the first tweak and extend the post-error assertions (or generalize the cleanup to a whole-struct `zeroize` and assert every secret/accumulated field is zero); the two-tweak valid-then-failing shape is the minimal reproducible trigger for any such errdefer.

### Current C error-output tests and the missing sentinel assertions

`schnorr448_musig2_deterministic_sign` (`src/c_api.zig` L783-844) validates pointers/counts, stages outputs:

- `var staged_pn: root.PubNonce = undefined; var staged_psig: root.PartialSignature = undefined;` L826-827;
- calls `musig2.raw.deterministicSignInto(...)` L828-836;
- `catch |err| return statusFromError(err);` L837-839 returns before any caller-output write;
- copies `out_pn_ptr.bytes = staged_pn; out_psig_ptr.bytes = staged_psig;` at L841-842 only on success.

The header L615-657 explicitly promises outputs remain untouched on error. Existing tests verify that only for null-pointer errors: sentinel variables `sent112`/`sent56` and `pn_out`/`psig_out` are initialized at L1808-1825, deterministic_sign NULL-pointer cases run L1936-1947 with `null` for each required pointer, and L1948-1949 assert both sentinels unchanged. Later non-null error tests do not use sentinels:

- L2026-2028 uses `det_pn_tmp`/`det_psig_tmp = undefined`, only checks `SCHNORR448_ERR_INVALID_SIGNER_COUNT`.
- L2037-2045 uses `pn_tmp`/`psig_tmp = undefined` for over-u32 count/tweak, only checks status.
- L2071-2078 uses `dummy_pn`/`dummy_psig = undefined` for cancelling tweak (`ERR_DERIVATION`) and invalid tweak (`ERR_INVALID_TWEAK`), only checks status.
- L2108, L2133-2136 use the same undefined dummy outputs for invalid nonce/key cases, only checks status.

A regression that wrote a partial/staged value into `out_pn_ptr`/`out_psig_ptr` before `deterministicSignInto` succeeded (for example for invalid/cancelling tweaks) would not fail any of these tests because the destinations were undefined and never read.

### Minimal C sentinel vector

In the existing error-status test, replace one `dummy_pn`/`dummy_psig` call for the validation-error paths with sentinel-initialized outputs and assert unchanged bytes after each error:

```zig
const sent_pn: [112]u8 = @splat(0xA5);
const sent_psig: [56]u8 = @splat(0x5A);
var out_pn = c.schnorr448_musig2_pubnonce_t{ .bytes = sent_pn };
var out_psig = c.schnorr448_musig2_psig_t{ .bytes = sent_psig };
try testing.expectEqual(@as(c_int, c.SCHNORR448_ERR_INVALID_TWEAK),
    c.schnorr448_musig2_deterministic_sign(&out_pn, &out_psig, &sk1, &aggnonce, &pks, 2, @ptrCast(&bad_tweak_c), 1, &digest, null));
try testing.expectEqual(sent_pn, out_pn.bytes);
try testing.expectEqual(sent_psig, out_psig.bytes);
// Repeat after resetting outputs for ERR_DERIVATION (cancel_tweak) and one invalid-key/nonce case.
```

If possible, use a two-tweak C call `{valid_tweak, bad_tweak_c}` with `tweak_count = 2` so the same call exercises `buildKeyAggContextInto`'s errdefer and the C wrapper's no-write-on-error staging; with only one invalid tweak the errdefer branch is still trivial. The sentinel assertions are independent of internal Zig context and pin the public header promise.

### Relation to prior work and limits

- GRV-052714 proved by source trace that only `tweak_acc` is wiped and C outputs are untouched; it did not inspect test coverage. This informational finding records the missing regression vectors only; it does not claim current code fails.
- FND-077980 is an accepted low finding for `validateKeyAggContext` returning a parsed `tacc` scalar without wiping when `second_key` is invalid; that is a different function/path and actual implementation issue. This gap concerns testing the already-correct `buildKeyAggContextInto` errdefer and C output staging.
- GRV-049612 recorded wiping of deterministicSign secrets; GRV-048690/053579 record output staging on other C APIs; none audits direct errdefer or non-null sentinel error tests for deterministic_sign.
- Scope: static reading of `src/musig2.zig`, `src/c_api.zig`, `include/schnorr448.h`, and `tests/conformance.zig` at BP-WG/schnorr448 commit `96710ea251eceb396934b4457f611421f7b0b9f8`; no upstream Zig build or test execution. Proposed snippets use existing test helpers and may require minor Zig 0.17 syntax adjustments.
