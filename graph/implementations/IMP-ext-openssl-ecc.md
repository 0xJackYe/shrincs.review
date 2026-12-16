---
id: "IMP-ext-openssl-ecc"
type: "implementation"
title: "OpenSSL constant-time C P-521 and Curve448/Goldilocks implementations"
summary: "OpenSSL Apache-2.0 C implementations of NIST P-521 (ecp_nistp521.c) and Mike Hamburg's Curve448/Goldilocks arithmetic (crypto/ec/curve448/*)."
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
    path: "crypto/ec/ecp_nistp521.c"
    blob: "c624295e90aa303dab9383daba0934a2cff0c019"
    lines: "1-2132"
    symbol: "ec_GFp_nistp521_* 64-bit Mersenne C implementation"
    permalink: "https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/ecp_nistp521.c#L1-L2132"
  - pin: "PIN-EXT-ext-openssl-ecc"
    path: "crypto/ec/curve448/curve448.c"
    blob: "e7255ef22bb483f253b97471fd0d2178be23fcf7"
    lines: "1-741"
    symbol: "ossl_curve448_point_* Goldilocks arithmetic"
    permalink: "https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/curve448/curve448.c#L1-L741"
links:
  - type: "cites"
    target: "PIN-EXT-ext-openssl-ecc"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "implements"
    target: "SPC-rfc9496-decaf448"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# OpenSSL constant-time C P-521 and Curve448/Goldilocks implementations

Battle-tested Apache-2.0 C reference (`constant_time_claim: true`) spanning both Käsper/Langley P-521 (`ecp_nistp521.c`) and Hamburg's Goldilocks/Curve448 arithmetic (`crypto/ec/curve448/`).

Pinned read-only via `PIN-EXT-ext-openssl-ecc` for campaign `ecc-primitives`. Nothing from this repository is copied into `shrincs.review` (link-and-pin, protocol F4).
