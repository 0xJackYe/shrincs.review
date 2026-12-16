---
id: "COD-ext-openssl-ecc-curve448"
type: "code-location"
title: "OpenSSL Curve448/Goldilocks point and scalar C arithmetic (curve448.c, scalar.c)"
summary: "OpenSSL's actively maintained C port of Mike Hamburg's Curve448/Goldilocks Edwards point arithmetic and scalar reduction modulo L."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-16"
updated: "2026-12-16"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-openssl-ecc"
    path: "crypto/ec/curve448/curve448.c"
    blob: "e7255ef22bb483f253b97471fd0d2178be23fcf7"
    lines: "1-741"
    symbol: "ossl_curve448_point_add; ossl_curve448_point_double; ossl_curve448_point_scalarmul"
    permalink: "https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/curve448/curve448.c#L1-L741"
  - pin: "PIN-EXT-ext-openssl-ecc"
    path: "crypto/ec/curve448/scalar.c"
    blob: "cad2a4c465b1577908448f2b4f7888ea964f95e3"
    lines: "1-225"
    symbol: "ossl_curve448_scalar_decode; ossl_curve448_scalar_mul"
    permalink: "https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/curve448/scalar.c#L1-L225"
links:
  - type: "part-of"
    target: "IMP-ext-openssl-ecc"
  - type: "implements"
    target: "SPC-rfc9496-decaf448"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# OpenSSL Curve448/Goldilocks point and scalar C arithmetic (curve448.c, scalar.c)

Actively maintained Apache-2.0 C port of Goldilocks point and scalar arithmetic (`crypto/ec/curve448/curve448.c`, `scalar.c`). Serves as a low-level C arithmetic oracle for Decaf448/Curve448.

Pinned read-only via `PIN-EXT-ext-openssl-ecc`. Structural summary in our own words; correctness is not judged here.
