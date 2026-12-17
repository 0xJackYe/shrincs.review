---
id: "FND-081566"
type: "finding"
title: "AWS-LC ec_get_x_coordinate_as_bytes leaves EC_FELEM x uncleansed"
summary: "ec_get_x_coordinate_as_bytes holds the affine x-coordinate in stack EC_FELEM x and returns without cleansing it on success or failure; its ECDH caller cleanses the shared point, but this copy of the shared-secret x-coordinate survives in the stack frame."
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
claim: "At aws/aws-lc 3b08e1a9, ec_get_x_coordinate_as_bytes (crypto/fipsmodule/ec/ec.c lines 1064-1081) declares EC_FELEM x at line 1074, fills it via group->meth->point_get_affine_coordinates(group, p, &x, NULL) at line 1075, returns 0 directly on failure at line 1076, and on success serializes it with ec_felem_to_bytes at line 1079 and returns 1 at line 1080. No OPENSSL_cleanse of x appears on either path, and ec.c contains no cleanse call at all. The in-tree secret-bearing caller is ECDH_compute_shared_secret (crypto/fipsmodule/ecdh/ecdh.c lines 63-69), which passes the shared point whose x-coordinate is the shared secret, and which does OPENSSL_cleanse(&shared_point, sizeof(EC_JACOBIAN)) at its end label (line 73). The helper therefore leaves a second, uncleansed copy of the ECDH shared secret in its stack frame after the caller has wiped its own."
targets: ["COD-ext-aws-lc-p521-group", "IMP-ext-aws-lc-p521"]
claimed_severity: "low"
severity_argument: "Low: exploiting stack residue needs a separate memory-disclosure or reuse primitive. Above informational because the residue is the ECDH shared secret itself, and the caller demonstrably intends it wiped, cleansing shared_point while the helper copy survives."
assumptions:
  - "Pinned aws/aws-lc commit 3b08e1a903935429bbcaeb7d7f16f137b216406e; ec.c, wnaf.c and ecdh.c cited by commit, pin path is the registered p521.c."
evidence: "Static reading of pinned ec.c lines 1064-1081 (x declared 1074, filled 1075, failure return 1076, serialize 1079, success return 1080, no cleanse) and ecdh.c lines 63-73 (shared point passed in, cleansed at end label)."
finder_confidence: 0.9
prior_art: "Extends GRV-047545 P-521 group coverage to x-coordinate extraction stack residue. Duplicate check nearest was TASK-058567 at 0.25, not a duplicate."
task: "TASK-058647"
lease: "LSE-087228"
follow_ups:
  - title: "Does OpenSSL ec_get_x_coordinate_as_bytes cleanse its felem copy?"
    question: "Compare the OpenSSL x-coordinate extraction helper stack hygiene with aws-lc."
    why: "Decides whether the uncleansed copy is an aws-lc divergence."
    targets: ["COD-ext-aws-lc-p521-group"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

See the claim field for the exact pinned-code behaviour.

## The issue

This finding is about AWS-LC, not SHRINCS itself. ec_get_x_coordinate_as_bytes holds the affine x-coordinate in stack EC_FELEM x and returns without cleansing it on success or failure; its ECDH caller cleanses the shared point, but this copy of the shared-secret x-coordinate survives in the stack frame.

## Does it matter

A caller that checks the return value and passes well-formed arguments is safe; the gap is that secret-derived or malformed-input state is handled less defensively here than in the sibling entry points in the same files, which cleanse stack copies or reject NULL arguments with a clean error.

## What would fix it

Cleanse the stack copies on every exit path, or validate the arguments up front, matching the sibling wrappers in ec.c and the ECDH caller in ecdh.c.

## Words I introduce

- stale: leftover state from an earlier step or call that survives a failure return.
