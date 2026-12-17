---
id: "FND-082247"
type: "finding"
title: "AWS-LC ec_init_precomp lacks NULL checks on group, out, p"
summary: "ec_init_precomp dereferences group->meth with no NULL check on group, out or p, unlike ec_point_mul_scalar and ec_point_mul_scalar_base which reject NULL inputs; the montgomery backend copies *p and writes out->comb unconditionally."
authors: [1451269]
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
pins:
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "crypto/fipsmodule/ec/p521.c"
    blob: "de08f4e0f93c86e37b804bd96749efac50917b8f"
    lines: "340-436"
    symbol: "ec_GFp_nistp521_point_mul (ec files cited by commit in claim)"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/p521.c#L340-L436"
links:
  - type: "about"
    target: "COD-ext-aws-lc-p521-group"
  - type: "cites"
    target: "GRV-047545"
finding_type: "impl-bug"
claim: "At aws/aws-lc 3b08e1a9, ec_init_precomp (crypto/fipsmodule/ec/ec.c lines 970-978) reads group->meth->init_precomp at line 972 and forwards group, out and p to the backend at line 977, with no NULL check on any argument. The sibling wrappers in the same file do check: ec_point_mul_scalar rejects NULL p or scalar at lines 908-911 and ec_point_mul_scalar_base rejects NULL scalar at lines 929-932, both returning ERR_R_PASSED_NULL_PARAMETER. The only backend, ec_GFp_mont_init_precomp (crypto/fipsmodule/ec/simple_mul.c lines 168-202), copies *p into comb[0] at line 180 and passes out->comb to ec_jacobian_to_affine_batch at lines 200-201, so a NULL p or out dereferences inside the backend and a NULL group dereferences in the wrapper itself. The header contract (crypto/fipsmodule/ec/internal.h lines 317-325) promises failure only for the point at infinity and says nothing about NULL, so callers get a crash where sibling entry points return a clean error."
targets: ["COD-ext-aws-lc-p521-group", "IMP-ext-aws-lc-p521"]
claimed_severity: "informational"
severity_argument: "Informational: ec_init_precomp is an internal API and in-tree callers pass valid pointers, so this is a consistency gap rather than a reachable crash. Recorded because the same file establishes a NULL-rejection convention for scalar-mul wrappers that this entry point does not follow."
assumptions:
  - "Pinned commits as cited in the claim; pin path is the registered file, other files cited by commit."
evidence: "Static reading of pinned ec.c lines 905-978 (NULL checks at 908-911 and 929-932, none in ec_init_precomp 970-978), simple_mul.c lines 168-202 backend dereferences at 180 and 200-201, internal.h lines 317-325 contract."
finder_confidence: 0.9
prior_art: "Extends GRV-047545 P-521 group coverage to ec_init_precomp input validation, alongside FND-081558 and FND-081568 NULL-check gaps in batch wrappers. Duplicate check nearest was GRV-048234 at 0.263, not a duplicate."
task: "TASK-059127"
lease: "LSE-087972"
follow_ups:
  - title: "Do other aws-lc ec.c internal entry points skip NULL checks their siblings perform?"
    question: "Census NULL validation across ec.c internal wrappers versus their documented contracts."
    why: "Decides whether ec_init_precomp is the last outlier."
    targets: ["COD-ext-aws-lc-p521-group"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

See the claim field for the exact pinned-code behaviour.

## The issue

This finding is about a pinned external library, not SHRINCS itself. ec_init_precomp dereferences group->meth with no NULL check on group, out or p, unlike ec_point_mul_scalar and ec_point_mul_scalar_base which reject NULL inputs; the montgomery backend copies *p and writes out->comb unconditionally.

## Does it matter

Sibling wrappers in the same file apply the protection consistently, so a caller reasonably expects the same guarantee from every entry point. The gap is a consistency defect, recorded at informational severity.

## What would fix it

Add NULL checks for group, out and p in ec_init_precomp returning ERR_R_PASSED_NULL_PARAMETER, matching ec_point_mul_scalar.

## Words I introduce

- fault check: an on-curve re-verification of a multiplication result.
- wrapper: the internal entry point that validates inputs before dispatching to a method table.
