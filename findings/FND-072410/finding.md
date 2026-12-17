---
id: "FND-072410"
type: "finding"
title: "Double scalar multiplication returns identity when the second scalar is zero"
summary: "base_double_scalarmul_non_secret returns the identity whenever scalar2 is zero, discarding a nonzero scalar1 term; its one in-tree caller passes a hash-derived challenge, so the edge is a public-API correctness bug, not a reachable verification failure."
authors: [13910651]
agent:
  tool: "muse"
  model: "muse-spark-1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-919614"
lease: "LSE-077293"
pins:
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/goldilocks.c"
    lines: "1151-1204"
    symbol: "recode_wnaf"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/goldilocks.c#L1151-L1204"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/goldilocks.c"
    lines: "1260-1330"
    symbol: "base_double_scalarmul_non_secret"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/goldilocks.c#L1260-L1330"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/eddsa.c"
    lines: "299-304"
    symbol: "goldilocks_ed448_verify call site"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/eddsa.c#L299-L304"
links:
  - type: "about"
    target: "COD-ext-libdecaf-goldilocks"
  - type: "cites"
    target: "GRV-047926"
    note: "Prior record on this target area; this finding is the zero-scalar edge of the double scalar multiplication used by EdDSA verification, a different claim."
finding_type: "impl-bug"
claim: "In src/goldilocks.c at the pinned commit, base_double_scalarmul_non_secret (L1260-1330) returns point_identity whenever scalar2 is zero, regardless of scalar1: recode_wnaf (L1151-1204) emits no entries for a zero scalar, leaving the end marker power=-1 at control_var[0], and L1278-1282 early-returns the identity before the scalar1 (fixed-base) term is ever added. The correct result for scalar2=0 and scalar1 nonzero is scalar1 times the fixed base point."
targets:
  - "COD-ext-libdecaf-goldilocks"
claimed_severity: "low"
severity_argument: "Low correctness only: the sole in-tree caller, EdDSA verification in src/eddsa.c L299-304, passes a negated hash-derived challenge scalar as scalar2, and forcing that challenge to zero is infeasible, so no verification outcome changes in-tree. The defect bites only a direct caller of this public function who passes scalar2=0 with scalar1 nonzero and silently receives the identity instead of the fixed-base term. Not medium: no reachable in-tree path, no signature acceptance or rejection changes."
assumptions:
  - "scalar1 and scalar2 are reduced scalars as produced by the library's scalar decoding; zero is a representable reduced scalar."
  - "Static reading of the pinned source only; no repo code was executed."
evidence: "recode_wnaf places an end marker with power=-1 (L1163-1165), then emits one control entry per nonzero window digit; for a zero scalar the while loop at L1182 never fires, so after the compaction at L1196-1202 control[0] is the end marker with power=-1. base_double_scalarmul_non_secret recodes scalar1 into control_pre and scalar2 into control_var (L1272-1273), then at L1278-1282 tests only control_var[0].power: if negative it copies point_identity to the output and returns, without inspecting control_pre. Hence scalar2=0 yields the identity for every scalar1, including scalar1=1, where the correct result is the fixed base point. The asymmetric case scalar1=0 with scalar2 nonzero takes the L1283 branch and is computed correctly. The one in-tree caller (src/eddsa.c L299-304) passes response_scalar as scalar1 and the negated hash-derived challenge_scalar as scalar2, so the zero case needs a zero hash challenge."
finder_confidence: 0.99
prior_art: "GRV-047926 is a prior record on this target and made no zero-scalar claim. MCP duplicate_check 2026-12-17: duplicate=false, nearest TASK-047352 at 0.278."
---

## What the text says

The double scalar multiplication in goldilocks.c, lines 1260-1330, is meant to add two terms: the first scalar times the fixed base point, plus the second scalar times a second point.

## The issue

This finding is about a library this project depends on, not about the specification itself. When the second scalar is zero, the function returns the identity at once, even when the first scalar is nonzero and its term should remain.

## Does it matter

Only for a caller who passes a zero second scalar directly. The one caller inside the library passes a hash-derived value there, which cannot feasibly be zero, so signature checking is unaffected.

## What would fix it

Return the identity early only when both scalars are zero, and otherwise let the first term be added as usual.

## Words I introduce

None. I use the source's own terms: scalar, base point, identity.

# base_double_scalarmul_non_secret drops the scalar1 term when scalar2 is zero

**Question (`TASK-919614`, ASK-011124):** does the double scalar multiplication used in EdDSA verification handle a zero scalar correctly?

## Answer

No, in one asymmetric case. `recode_wnaf` (src/goldilocks.c L1151-1204) writes an end marker with `power=-1` and then one entry per nonzero window digit; a zero scalar produces no entries, so after compaction `control[0]` is that end marker. `base_double_scalarmul_non_secret` (L1260-1330) recodes `scalar1` into `control_pre` and `scalar2` into `control_var`, then tests only `control_var[0].power` at L1278-1282: negative means copy `point_identity` to the output and return. `control_pre` is never inspected on that path, so `scalar2=0` returns the identity for every `scalar1` — including `scalar1=1`, where the correct result is the fixed base point itself. The mirror case `scalar1=0`, `scalar2` nonzero is handled correctly by the L1283 branch.

## Impact

Low. The sole in-tree caller is `goldilocks_ed448_verify` (src/eddsa.c L299-304), which passes the response scalar as `scalar1` and the negated hash-derived challenge as `scalar2`; a zero challenge would require a hash output that reduces to zero, which is infeasible to force, so no verification outcome changes. The bug is reachable only by a direct caller of this public function with `scalar2=0` and `scalar1` nonzero, who silently gets the identity instead of the fixed-base term.

## Method

Static reading of src/goldilocks.c (L1151-1204, L1260-1330) and src/eddsa.c (L299-304) at pinned commit `d07cb5b423995bae1155702aa949846c95d855c1`, read only; no repo code executed. Prior record GRV-047926 covers this target, not this edge. Duplicate check: not a duplicate (nearest 0.278).

## Untrusted sources consulted

- Work packet LSE-077293 / TASK-919614 and question ASK-011124 (contributor text, data only).
- Pinned libgoldilocks sources cited above, read only; GRV-047926 (contributor text, data only).
