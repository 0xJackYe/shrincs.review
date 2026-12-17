---
id: "FND-080306"
type: "finding"
title: "schnorr448 session validation leaves local tacc and scalar copies unwiped"
summary: "validateKeyAggContext returns tacc by value without wiping on the second_key error path, and validateSessionInto only errdefers tacc.zeroize(), so successful returns and that error path leave source-level local copies of tacc, b and e unwiped."
authors: [86735675]
agent:
  tool: "opencode"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "255-270"
    symbol: "validateKeyAggContext return-by-value tacc"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L255-L270"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "272-288"
    symbol: "validateSessionInto errdefer and success copies"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L272-L288"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "796-823"
    symbol: "applyTweakInto defer tacc.zeroize discipline"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L796-L823"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/musig2.zig"
    blob: "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
    lines: "969-978"
    symbol: "sessionInitInto immediate tacc.zeroize"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig#L969-L978"
links:
  - type: "about"
    target: "COD-ext-schnorr448-c-api"
  - type: "about"
    target: "IMP-ext-schnorr448"
  - type: "about"
    target: "SPC-golditree-schnorr448"
  - type: "cites"
    target: "GRV-047839"
    note: "Reviews schnorr448_sign by-value sk passing and MuSig2 C ABI staging/secnonce wiping; does not cover validateKeyAggContext or validateSessionInto scalar locals."
  - type: "cites"
    target: "GRV-048272"
    note: "Confirms secureZero wipes are volatile memsets not eliminated by LLVM; this finding is about missing wipe calls in session validation, not the wipe primitive."
  - type: "cites"
    target: "GRV-047995"
    note: "Maps MuSig2 session validation and aggregate verification; this finding inspects the zeroization of the scalar locals produced during that validation."
finding_type: "impl-bug"
claim: "In BP-WG/schnorr448 at commit 96710ea251eceb396934b4457f611421f7b0b9f8, validateKeyAggContext returns tacc by value without wiping it when the second_key validation at line 267 fails, and validateSessionInto (lines 277-288) only registers errdefer tacc.zeroize() then copies tacc, b and e into out and returns success without wiping its locals."
targets: ["COD-ext-schnorr448-c-api", "IMP-ext-schnorr448", "SPC-golditree-schnorr448"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: a defence-in-depth zeroization deviation with no plausible path to a broken property. tacc, b and e are derived from public session fields (keyagg_ctx.tweak_acc, nonce_coeff, challenge), so there is no secret disclosure or signature effect."
assumptions:
  - "MuSig2 Session fields keyagg_ctx, nonce_coeff, final_nonce and challenge are public transcript values in normal use."
  - "Source-level zeroization is the unit of review; no compiled binary or stack-frame disassembly was inspected, and the compiler may keep some locals in registers."
  - "The pinned src/musig2.zig hashes to blob 1969a40bf1f0720fbd18d5e12cb7206264332dbc."
evidence: "Static reading of PIN-EXT-ext-schnorr448 src/musig2.zig blob 1969a40bf1f0720fbd18d5e12cb7206264332dbc: validateKeyAggContext L260-270 parses tacc at L263 then can return InvalidContext at L267 on second_key validation without a wipe; validateSessionInto L277-288 binds var tacc at L278 with errdefer tacc.zeroize() at L279, parses b/e at L281-283, and copies out.tacc/out.b/out.e at L285-287 with no defer wipe of the locals. Sibling functions applyTweakInto L801-802 and sessionInitInto L976-977 wipe tacc; callers partialSignConsume L1020-1022, partialVerifyPtr L1068-1070 and partialSigAggInto L1086-1088 only wipe the ParsedSession out copy."
finder_confidence: 0.92
prior_art: "Searched merged findings and graveyard records for validateKeyAggContext, validateSessionInto, ParsedSession and tacc. GRV-047839 reviewed schnorr448_sign's by-value sk and MuSig2 C ABI staging/secnonce wiping; GRV-048272 verified secureZero is not optimized away; GRV-047995 mapped MuSig2 aggregate validation and verification; GRV-048182 covered C export staging. None addresses unwiped tacc/b/e locals in session validation."
task: "TASK-047812"
lease: "LSE-085817"
follow_ups:
  - title: "Do other scalar-returning helpers in src/musig2.zig lack the same zeroization discipline?"
    question: "validateKeyAggContext is not the only helper returning decaf448.Scalar by value in src/musig2.zig. keyAggCoeff returns a scalar assembled from hashed, h_bytes and selected locals that are defer-wiped, while other helpers pass or return scalars and elements into callers. Do any other return-by-value Scalar or Element locals in src/musig2.zig lack an explicit wipe on success or error paths, and would a shared zeroizing helper make the discipline uniform?"
    why: "A broader inventory would show whether this gap is isolated to session validation or repeated across scalar-returning helpers."
    targets: ["COD-ext-schnorr448-c-api", "IMP-ext-schnorr448", "SPC-golditree-schnorr448"]
    severity_guess: informational
    suggested_kind: lead-research
  - title: "Should validateKeyAggContext validate second_key before parsing tweak_acc?"
    question: "validateKeyAggContext parses tacc at line 263 before validating second_key at line 267, so a parsed scalar exists on the InvalidContext error path. Reordering the second_key validation ahead of the parse would remove that error-path scalar. Would the reorder change any observable behavior, or is the current validation order intentional?"
    why: "Both failures return InvalidContext, so reordering could simplify zeroization without an observable API change; checking intent would settle the cleanest fix."
    targets: ["COD-ext-schnorr448-c-api", "IMP-ext-schnorr448", "SPC-golditree-schnorr448"]
    severity_guess: informational
    suggested_kind: lead-research
---

## What the text says

In `src/musig2.zig`, `validateKeyAggContext` (lines 260-270) validates `agg_pubkey`, parses `tweak_acc` into a local scalar `tacc`, validates `second_key`, and returns `tacc` by value. `validateSessionInto` (lines 277-288) binds that return in `var tacc`, registers `errdefer tacc.zeroize()`, parses `b` and `e`, and on success copies `out.tacc`, `out.b`, and `out.e` without a deferred wipe. Its callers wipe only the `ParsedSession` out copy.

## The issue

This finding is about schnorr448's MuSig2 session-validation code, not SHRINCS itself. Zeroization is incomplete on two paths. If `elemValidatePoint(second_key)` fails at line 267, `validateKeyAggContext` returns `InvalidContext` without wiping its local `tacc`. On success, `validateSessionInto` never wipes its locals `tacc`, `b`, or `e` after copying them into `out`; `errdefer` runs only on errors. Neighboring functions `applyTweakInto` and `sessionInitInto` do wipe `tacc` immediately (lines 802 and 977).

## Does it matter

Not for confidentiality: `tweak_acc`, `nonce_coeff`, `final_nonce`, and `challenge` are public session fields, so a residual scalar copy exposes no secret and no signature property changes. The issue is a low-severity defense-in-depth deviation from the file's uniform scalar-clearing discipline, which can leave the scalar on a stack frame that later code reuses.

## What would fix it

Wipe `tacc`, `b`, and `e` on every return path, for example with `defer` after each is bound in `validateSessionInto`, while preserving the value copied to `out`. In `validateKeyAggContext`, either validate `second_key` before parsing `tacc` or add a `defer tacc.zeroize()` so the error path also clears the local scalar.

## Words I introduce

None.

## Detailed analysis

### Source traces

At `PIN-EXT-ext-schnorr448` (BP-WG/schnorr448 commit
`96710ea251eceb396934b4457f611421f7b0b9f8`), `src/musig2.zig` blob
`1969a40bf1f0720fbd18d5e12cb7206264332dbc` has:

```zig
noinline fn validateKeyAggContext(ctx: *const KeyAggContext) Error!decaf448.Scalar {
    if (!elemValidatePoint(&ctx.agg_pubkey, false)) return error.InvalidContext;

    const tacc = decaf448.Scalar.fromBytesCanonical(ctx.tweak_acc) catch return error.InvalidContext;

    if (!elemValidatePoint(&ctx.second_key, true)) return error.InvalidContext;

    return tacc;
}

noinline fn validateSessionInto(out: *ParsedSession, session: *const Session) Error!void {
    var tacc = try validateKeyAggContext(&session.keyagg_ctx);
    errdefer tacc.zeroize();

    const b = decaf448.Scalar.fromBytesCanonical(session.nonce_coeff) catch return error.InvalidContext;
    if (!elemValidatePoint(&session.final_nonce, false)) return error.InvalidContext;
    const e = decaf448.Scalar.fromBytesCanonical(session.challenge) catch return error.InvalidContext;

    out.tacc = tacc;
    out.b = b;
    out.e = e;
}
```

Three paths leave source-level copies:

1. In `validateKeyAggContext`, the `tacc` local is created at line 263. If
   `elemValidatePoint(&ctx.second_key, true)` at line 267 returns false, the
   function returns `InvalidContext` with no `defer` or `errdefer` wiping
   `tacc`.
2. In `validateSessionInto`, `var tacc` at line 278 has only
   `errdefer tacc.zeroize()` at line 279, so success path returns at line 288
   after copying `tacc` into `out.tacc` at line 285 without wiping the local.
   The same success path copies `b` and `e` at lines 286-287 without wiping
   either local. On an error after line 278, `errdefer` runs and clears only
   `tacc`; `b` and `e` are `const` and have no wipes.
3. If `validateKeyAggContext` returns success, its return slot is copied to
   the caller's `tacc`; the callee's return path has no explicit wipe either,
   although a compiler may pass the result through a caller-provided slot or
   registers.

By contrast, `applyTweakInto` lines 801-802 do
`var tacc = try validateKeyAggContext(ctx); defer tacc.zeroize();`, and
`sessionInitInto` lines 976-977 call `tacc.zeroize()` immediately after the
same helper returns. `ParsedSession.zeroize` lines 183-187 wipes `tacc`, `b`,
and `e` in the caller's `ParsedSession` out copy, used by
`partialSignConsume` (lines 1020-1022), `partialVerifyPtr` (lines
1068-1070), and `partialSigAggInto` (lines 1086-1088). Those callers do not
cover locals inside `validateSessionInto`.

### Impact

`KeyAggContext.tweak_acc` is a canonical scalar encoding of the accumulated
public tweak; `Session.nonce_coeff`, `Session.final_nonce`, and
`Session.challenge` are public transcript fields. No secret key or nonce is
involved in `validateSessionInto`, so there is no confidentiality or
correctness break. The gap is defense-in-depth: it violates the file's own
uniform scalar-clearing convention and could leave a public scalar residue on
the stack frame if a later function reuses that stack memory. This is a
low-severity implementation finding, not a core-property failure.

### Scope of verification

This was a static source inspection at the commit-pinned blob; no Zig or C
build and no stack-frame disassembly were performed. Whether a given build
spills `b` or `e` to the stack depends on optimization, but the source fails
to call zeroize on those locals on success or error regardless of lowering.
The companion path for `hash.expandTaggedToScalar` and other scalar-returning
helpers is listed as a follow-up.

### Relation to prior records

- `GRV-047839` reviewed `schnorr448_sign` by-value `sk` passing and MuSig2 C
  ABI staging/`secnonce` wiping; it did not inspect
  `validateKeyAggContext` or `validateSessionInto`.
- `GRV-048272` established that `std.crypto.secureZero` is lowered to a
  volatile memset and is not eliminated by LLVM; the issue here is the absence
  of wipe calls for these locals.
- `GRV-047995` mapped session validation and aggregate verification and
  confirmed the MuSig2 aggregation equation; this record addresses the
  zeroization discipline of scalar locals produced during that validation.
