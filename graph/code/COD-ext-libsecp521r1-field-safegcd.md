---
id: "COD-ext-libsecp521r1-field-safegcd"
type: "code-location"
title: "libsecp521r1 9x58 & 21x25 Mersenne field arithmetic, fe_sqrt, and b=521 SafeGCD"
summary: "Constant-time 9x58 (uint128) and 21x25 (uint64) F_(2^521-1) limb arithmetic, magnitude tracking, 519-squaring sqrt, and modinv64/modinv32 SafeGCD."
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
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "1-240"
    symbol: "p521_fe_impl_normalize, p521_fe_impl_set_bytes_limit & modinv64"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L1-L240"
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

# libsecp521r1 9x58 & 21x25 Mersenne field arithmetic, fe_sqrt, and b=521 SafeGCD

Constant-time 9x58 (uint128) and 21x25 (uint64) F_(2^521-1) limb arithmetic, magnitude tracking, 519-squaring sqrt, and modinv64/modinv32 SafeGCD.

Pinned read-only via `PIN-EXT-ext-libsecp521r1`. Structural summary in our own words; correctness is not judged here.
