---
id: "FND-080942"
type: "finding"
title: "AWS-LC EC_GROUP_set_generator accepts composite or wrong order unchecked"
summary: "EC_GROUP_set_generator requires cofactor 1 and p < 2*order, commenting that cofactor one implies prime order, but never checks order primality, [order]generator, or curve match; order = p or any even number above p/2 is accepted."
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
    target: "FND-074922"
  - type: "cites"
    target: "FND-074174"
finding_type: "impl-bug"
claim: "At aws/aws-lc 3b08e1a9, EC_GROUP_set_generator (crypto/fipsmodule/ec/ec.c lines 274-335) validates only: custom group not previously given an order, generator in the same group, order byte length at most EC_MAX_BYTES, cofactor exactly one (lines 291-294, comment: Require a cofactor of one for custom curves, which implies prime order), and p < 2*order (lines 296-312). It never checks that order is prime, that [order]generator equals infinity, or that order is the curve's actual group order; it then stores the generator affine coordinates, sets has_order=1 and returns success (lines 314-326). The cofactor-one implication only holds if order is the true group order, which is exactly what is not verified: on a custom group over the P-521 field, order = p itself, or any even composite above p/2 within the byte cap, is accepted with cofactor 1. Downstream ECDSA/ECDH scalar handling that trusts group order primality (scalar reduction, private-key range checks against order) then operates modulo a wrong or composite order with no error."
targets: ["COD-ext-aws-lc-p521-group", "IMP-ext-aws-lc-p521"]
claimed_severity: "low"
severity_argument: "Low: installing a custom group with a bogus order is a caller-side configuration error, and built-in named curves are unaffected (set_generator refuses them). Above informational because the function's own comment asserts a prime-order guarantee it does not establish, so callers relying on cofactor-one enforcement for custom curves get silent acceptance of composite orders."
assumptions:
  - "Pinned aws/aws-lc commit 3b08e1a903935429bbcaeb7d7f16f137b216406e."
  - "Caller builds a custom curve with EC_GROUP_new_curve_GFp and installs generator/order/cofactor via EC_GROUP_set_generator."
evidence: "Static reading of pinned blob ec.c (48aa4c00) lines 274-335: complete validation list is curve_name/has_order/group match (278-286), EC_MAX_BYTES cap (288-291), BN_is_one(cofactor) (292-295), p < 2*order via BN_lshift1 compare (296-312), then affine conversion, BN_MONT_CTX_set(order) and has_order=1 (314-326); no BN_is_prime, no EC_POINT_mul order check anywhere in the function."
finder_confidence: 0.93
prior_art: "Extends FND-074922 (parent finding whose follow-up LEAD-auto-FND-074922-2 raised order/cofactor validation) by enumerating the full validation list against the cofactor-one comment. Duplicate check nearest was that lead, not a prior finding."
task: "TASK-920244"
lease: "LSE-086524"
follow_ups:
  - title: "Does OpenSSL EC_GROUP_set_generator verify order primality or [order]G?"
    question: "Compare openssl ec_lib.c EC_GROUP_set_generator validation against AWS-LC for prime-order and generator-order checks on custom curves."
    why: "Decides whether this is an AWS-LC gap or shared OpenSSL-family behaviour."
    targets: ["COD-ext-aws-lc-p521-group"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

For custom curves the setter demands a cofactor of one, noting this implies prime order, and demands the field prime be less than twice the order so ECDSA scalar handling stays simple.

## The issue

This finding is about AWS-LC, not SHRINCS itself. Cofactor one only implies prime order when the supplied order is the curve's real group order. The setter never verifies that: no primality test, no check that the generator multiplied by the order gives infinity.

## Does it matter

A custom group can carry a composite or simply wrong order while every downstream consumer trusts it as the prime group order for scalar reduction and key range checks.

## What would fix it

Verify [order]generator is infinity and order is prime before setting has_order, or drop the prime-order implication from the contract and document order as caller-asserted.

## Words I introduce

- cofactor: group order divided by the prime subgroup order.
- custom curve: a caller-defined field and coefficients, not a named built-in.
