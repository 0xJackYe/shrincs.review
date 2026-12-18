---
id: "COD-ext-libsecp521r1-scalar-group-ecmult"
type: "code-location"
title: "libsecp521r1 521-bit scalar mod n, a=-3 group law, 2D Antipa/Co-Z, comb, and Hamburg CT mul"
summary: "9x64 scalar arithmetic mod n, Brier-Joye unified a=-3 & madd-2007-bl group ops, 2D Antipa Half-GCD + Meloni Co-Z verify, 11x6x8 comb, and 5-bit Hamburg CT mul."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-18"
updated: "2026-12-18"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "176-260"
    symbol: "p521_scalar_set_b66_wide, p521_scalar_half_gcd & p521_ecmult_verify_antipa"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L176-L260"
links:
  - type: "part-of"
    target: "IMP-ext-libsecp521r1"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "SPC-net-node-p521-schnorr"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# libsecp521r1 521-bit scalar mod n, a=-3 group law, 2D Antipa/Co-Z, comb, and Hamburg CT mul

9x64 scalar arithmetic mod n, Brier-Joye unified a=-3 & madd-2007-bl group ops, 2D Antipa Half-GCD + Meloni Co-Z verify, 11x6x8 comb, and 5-bit Hamburg CT mul.

Pinned read-only via `PIN-EXT-ext-libsecp521r1`. Structural summary in our own words; correctness is not judged here.
