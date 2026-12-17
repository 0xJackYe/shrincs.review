---
id: "FND-081008"
type: "finding"
title: "AWS-LC Montgomery comb stride drops top scalar bit when order wider than field"
summary: "ec_GFp_mont_comb_stride derives stride from field degree, covering 5*ceil(degree/5) scalar bits; when degree is a multiple of 5 and the custom-curve order has degree+1 bits, bit degree of the scalar is in no comb window and is silently dropped."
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
    target: "GRV-049650"
finding_type: "impl-bug"
claim: "At aws/aws-lc 3b08e1a9, ec_GFp_mont_comb_stride (crypto/fipsmodule/ec/simple_mul.c lines 163-166) returns ceil(EC_GROUP_get_degree(group)/5), keyed to the field prime bit length (ec.c lines 499-501), not the group order. ec_GFp_mont_get_comb_window (simple_mul.c lines 205-214) reads scalar bits j*stride+i for j in 0..4 and i in 0..stride-1, so covered bits are exactly 0..5*stride-1. When degree mod 5 == 0, coverage equals degree; a custom curve whose order has degree+1 bits (order just above p, allowed by EC_GROUP_set_generator which only requires p < 2*order, ec.c lines 296-312, and reachable for honest curves with p close to 2^degree by the Hasse bound) then has scalars with bit degree set, and that bit falls in no window. ec_GFp_mont_mul_precomp (simple_mul.c lines 237-262) therefore computes [scalar mod 2^degree]P instead of [scalar]P with no error. For degree 520: stride 104, coverage 520 bits, bit 520 dropped. Built-in curves are unaffected (P-521 degree 521, coverage 525)."
targets: ["COD-ext-aws-lc-p521-group", "IMP-ext-aws-lc-p521"]
claimed_severity: "low"
severity_argument: "Low: requires a custom curve with degree a multiple of 5 and order wider than the field, a narrow parameter corner, and built-in curves are safe. Above informational because the failure is silent wrong-result scalar multiplication (ECDH/ECDSA inputs) rather than an error, and the stride derivation never consults order_bits."
assumptions:
  - "Pinned aws/aws-lc commit 3b08e1a903935429bbcaeb7d7f16f137b216406e."
  - "Custom curve installed via EC_GROUP_new_curve_GFp plus EC_GROUP_set_generator with degree mod 5 == 0 and order_bits == degree+1."
evidence: "Static reading of pinned blobs: simple_mul.c lines 163-166 stride from degree, 205-214 window bit indices j*stride+i, 237-262 mul_precomp loop over stride positions; ec.c lines 499-501 degree is field bit length, 296-312 set_generator only bounds p < 2*order. Arithmetic: degree 520 gives stride 104 and 520 covered bits against 521-bit scalars."
finder_confidence: 0.92
prior_art: "Extends GRV-049650 (parent record whose follow-up LEAD-auto-GRV-049650-1 asked whether 5*ceil(degree/5) always covers order_bits) with the degree mod 5 == 0 counterexample. Duplicate check non-duplicate."
task: "TASK-920255"
lease: "LSE-086596"
follow_ups:
  - title: "Does the non-precomp Montgomery mul path cover order_bits correctly?"
    question: "Audit ec_GFp_mont_mul and wNAF paths for the same degree-vs-order width assumption on custom curves."
    why: "Bounds whether the dropped-bit corner is precomp-only."
    targets: ["COD-ext-aws-lc-p521-group"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

The fixed-base comb precomputation splits the scalar into 5 interleaved strands; the stride is computed from the curve degree.

## The issue

This finding is about AWS-LC, not SHRINCS itself. Degree is the field size, but scalars run up to the group order, which can be one bit wider than the field. When the degree is a multiple of 5 there is no rounding slack, and the top scalar bit is never read.

## Does it matter

Precomputed scalar multiplication silently returns the wrong point for scalars with that bit set, with no error for the caller to catch.

## What would fix it

Derive stride from max(degree, EC_GROUP_order_bits(group)) in ec_GFp_mont_comb_stride.

## Words I introduce

- stride: spacing between the 5 comb strands in bits.
- degree: bit length of the field prime.
