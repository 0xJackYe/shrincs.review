---
id: "FND-081530"
type: "finding"
title: "AWS-LC ec_point_mul leaves secret scalar and Jacobian tmp uncleansed"
summary: "ec_point_mul_no_self_test in aws-lc ec.c copies secret g_scalar/p_scalar into stack EC_SCALAR variables and the p_scalar product into a stack EC_JACOBIAN tmp, then returns on every path without OPENSSL_cleanse, leaving the scalar itself and secret-multiple coordinates in stale stack frames."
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
    symbol: "ec_GFp_nistp521_point_mul (ec.c cited by commit in claim)"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/p521.c#L340-L436"
links:
  - type: "about"
    target: "COD-ext-aws-lc-p521-group"
  - type: "cites"
    target: "GRV-047545"
finding_type: "impl-bug"
claim: "At aws/aws-lc 3b08e1a9, ec_point_mul_no_self_test (crypto/fipsmodule/ec/ec.c lines 800-866), the implementation behind EC_POINT_mul (lines 868-874), declares a stack EC_SCALAR scalar for g_scalar (line 840) and another EC_SCALAR scalar plus EC_JACOBIAN tmp for p_scalar (lines 848-849). arbitrary_bignum_to_scalar fills the scalar copies from the caller BIGNUMs, ec_point_mul_scalar writes the p_scalar product into tmp, and tmp is then memcpyed or added into r (lines 854-858). No OPENSSL_cleanse of scalar or tmp appears on the success path or on either goto err path; the err label (lines 863-865) only frees new_ctx. The file contains no cleanse call at all. Because EC_POINT_mul is the constant-time secret-scalar entry point (comment lines 833-838), the stack residue includes the secret scalar value itself, not only derived coordinates."
targets: ["COD-ext-aws-lc-p521-group", "IMP-ext-aws-lc-p521"]
claimed_severity: "low"
severity_argument: "Low: exploitation needs a separate stale-stack disclosure. Above informational because the residue is the secret scalar itself plus the secret multiple in Jacobian form, left by the main constant-time multiplication entry point on every path including errors."
assumptions:
  - "Pinned aws/aws-lc commit 3b08e1a903935429bbcaeb7d7f16f137b216406e."
  - "Caller passes a secret g_scalar or p_scalar, the documented constant-time use of EC_POINT_mul."
evidence: "Static reading of pinned ec.c lines 800-874: stack scalar/tmp declarations lines 840 and 848-849, fill and multiply lines 841-858, err label lines 863-865 freeing only new_ctx, and no cleanse anywhere in the file."
finder_confidence: 0.92
prior_art: "Extends prior P-521 group coverage in GRV-047545 to stack hygiene of the multiplication entry point, which that record did not cover. Duplicate check nearest was a done sibling task at 0.529 similarity, not a duplicate finding."
task: "TASK-058327"
lease: "LSE-087120"
follow_ups:
  - title: "Do other aws-lc EC entry points cleanse stack scalars?"
    question: "Audit ECDH and ECDSA signing entry points for uncleansed stack EC_SCALAR copies."
    why: "Decides whether the residue is local to EC_POINT_mul or systemic."
    targets: ["COD-ext-aws-lc-p521-group"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

The multiplication entry point converts caller scalars into fixed-size stack scalars, computes the product into a stack Jacobian point, and copies or adds it into the result.

## The issue

This finding is about AWS-LC, not SHRINCS itself. Neither stack scalar copy nor the intermediate Jacobian point is cleansed before return, on success or on error, so the secret scalar and its multiple remain in stale stack frames.

## Does it matter

A later stale-stack disclosure can recover the secret scalar directly, which is stronger than recovering derived coordinates, and the window extends past the operation.

## What would fix it

Cleanse both scalar copies and the Jacobian temporary on every exit path, including the error label, with the library secure-zero primitive.

## Words I introduce

- stale stack: stack memory left behind after a function returns, readable until overwritten.
- cleanse: overwriting secret material with zeros in a way the compiler cannot remove.
