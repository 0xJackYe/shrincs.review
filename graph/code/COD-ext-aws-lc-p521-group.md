---
id: "COD-ext-aws-lc-p521-group"
type: "code-location"
title: "AWS-LC P-521 Jacobian curve arithmetic and Fiat-Crypto integration (p521.c, p521_64.h)"
summary: "Constant-time C/C++ NIST P-521 Jacobian point doubling, addition, precomputed base-point multiplication, and Fiat-Crypto field integration in aws/aws-lc."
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
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "crypto/fipsmodule/ec/p521.c"
    blob: "de08f4e0f93c86e37b804bd96749efac50917b8f"
    lines: "1-496"
    symbol: "ec_GFp_nistp521_point_double; ec_GFp_nistp521_point_add; ec_GFp_nistp521_mul"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/p521.c#L1-L496"
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "third_party/fiat/p521_64.h"
    blob: "914bee4c03e2f9b604a4a6d63cacaf7e5e4eab7a"
    lines: "1-1692"
    symbol: "fiat_p521_*"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/third_party/fiat/p521_64.h#L1-L1692"
links:
  - type: "part-of"
    target: "IMP-ext-aws-lc-p521"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# AWS-LC P-521 Jacobian curve arithmetic and Fiat-Crypto integration (p521.c, p521_64.h)

Production constant-time P-521 group layer (`crypto/fipsmodule/ec/p521.c`, lines 1–496) over vendored Fiat-Crypto (`third_party/fiat/p521_64.h`). Primary C/C++ differential benchmark against `shrincsnet/bitcoin-dev`'s `src/crypto/p521.cpp` (`COD-net-node-p521-group`).

Pinned read-only via `PIN-EXT-ext-aws-lc-p521`. Structural summary in our own words; correctness is not judged here.
