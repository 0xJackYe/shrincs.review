---
id: "IMP-ext-aws-lc-p521"
type: "implementation"
title: "AWS-LC Fiat-Crypto-backed constant-time C/C++ P-521 implementation"
summary: "Production constant-time C/C++ NIST P-521 implementation in aws/aws-lc wiring Fiat-Crypto p521_64.h/p521_32.h into Jacobian curve arithmetic and EC verification."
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
    symbol: "ec_GFp_nistp521_* group operations"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/p521.c#L1-L496"
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "third_party/fiat/p521_64.h"
    blob: "914bee4c03e2f9b604a4a6d63cacaf7e5e4eab7a"
    lines: "1-1692"
    symbol: "fiat_p521_* vendored field arithmetic"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/third_party/fiat/p521_64.h#L1-L1692"
links:
  - type: "cites"
    target: "PIN-EXT-ext-aws-lc-p521"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# AWS-LC Fiat-Crypto-backed constant-time C/C++ P-521 implementation

Primary production C/C++ NIST P-521 reference (`Apache-2.0 OR ISC`, `constant_time_claim: true`) backed directly by formally verified Fiat-Crypto field headers. Serves as the primary differential oracle against `shrincsnet/bitcoin-dev`'s `src/crypto/p521.cpp`.

Pinned read-only via `PIN-EXT-ext-aws-lc-p521` for campaign `ecc-primitives`. Nothing from this repository is copied into `shrincs.review` (link-and-pin, protocol F4).
