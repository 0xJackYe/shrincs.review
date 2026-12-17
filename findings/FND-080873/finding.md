---
id: "FND-080873"
type: "finding"
title: "AWS-LC i2d_ECPrivateKey dereferences a NULL key before its NULL guard"
summary: "i2d_ECPrivateKey (ec_asn1.c 441-449) passes EC_KEY_get_enc_flags(key) as an argument; that getter (ec_key.c 224) reads key->enc_flag unconditionally, so i2d_ECPrivateKey(NULL, &out) dereferences NULL before EC_KEY_marshal_private_key's key==NULL guard at ec_asn1.c 161 can return -1."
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
    symbol: "ec_GFp_nistp521_point_mul (ec_asn1.c cited by commit in claim)"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/p521.c#L340-L436"
links:
  - type: "about"
    target: "COD-ext-aws-lc-p521-group"
  - type: "cites"
    target: "FND-074298"
finding_type: "impl-bug"
claim: "At aws/aws-lc 3b08e1a9, i2d_ECPrivateKey (crypto/ec_extra/ec_asn1.c lines 441-449) evaluates EC_KEY_get_enc_flags(key) as an argument to EC_KEY_marshal_private_key. The getter (crypto/fipsmodule/ec/ec_key.c line 224) is a bare return key->enc_flag with no NULL check, and C argument evaluation happens before the call, so i2d_ECPrivateKey(NULL, &out) dereferences NULL immediately. The intended guard inside EC_KEY_marshal_private_key (ec_asn1.c lines 161-164, key == NULL returns 0 with ERR_R_PASSED_NULL_PARAMETER) is unreachable for a NULL key through this entry point, unlike sibling i2d_ECParameters (lines 496-503) which checks key == NULL first and returns -1."
targets: ["COD-ext-aws-lc-p521-group", "IMP-ext-aws-lc-p521"]
claimed_severity: "low"
severity_argument: "Low: a NULL key is a caller programming error, so there is no remote trigger; impact is process termination instead of the documented -1 error return. Above informational because the guard and error code exist and sibling i2d_ECParameters honours them, so generic OpenSSL-style i2d_* cleanup code that passes a possibly-NULL key crashes rather than failing cleanly."
assumptions:
  - "Pinned aws/aws-lc commit 3b08e1a903935429bbcaeb7d7f16f137b216406e."
  - "Caller passes NULL key, e.g. generic cleanup/serialisation code relying on i2d_* NULL-safety."
evidence: "Static reading of pinned blobs: ec_asn1.c (bd139d70) lines 441-449 i2d_ECPrivateKey argument evaluation, 159-164 marshal guard, 496-503 i2d_ECParameters NULL check returning -1; ec_key.c (d4c24a15) line 224 EC_KEY_get_enc_flags bare key->enc_flag dereference, line 226-228 EC_KEY_set_enc_flags same pattern."
finder_confidence: 0.97
prior_art: "Extends FND-074298 (the parent finding whose follow-up LEAD-auto-FND-074298-2 raised this question) from the marshal path to the i2d wrapper's argument evaluation order. Duplicate check returned only that lead."
task: "TASK-920240"
lease: "LSE-086449"
follow_ups:
  - title: "Do other AWS-LC i2d wrappers evaluate key getters before NULL guards?"
    question: "Audit i2d_ECPublicKey and other ec_asn1.c wrappers for argument-evaluation dereferences of possibly-NULL keys before callee guards."
    why: "Same wrapper pattern may repeat across the ASN.1 surface."
    targets: ["COD-ext-aws-lc-p521-group"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

AWS-LC's private-key marshaller checks for a NULL key and reports a passed-NULL-parameter error, and the sibling parameters encoder checks NULL first and returns -1. The private-key encoder wrapper passes the key's encoding flags, obtained through a getter, into that marshaller.

## The issue

This finding is about AWS-LC, not SHRINCS itself. The getter reads a field through the key pointer with no NULL check, and arguments are evaluated before the call, so a NULL key is dereferenced before the marshaller's guard can run.

## Does it matter

Passing NULL is a caller error, but the library's own guard shows -1 was the intended outcome. Generic cleanup code relying on that contract terminates instead.

## What would fix it

Check key for NULL at the top of the wrapper (returning -1), or make the getter NULL-safe, matching the sibling encoder.

## Words I introduce

- wrapper: the thin public encoder function around the internal marshaller.
- guard: an early NULL check that returns an error instead of dereferencing.
