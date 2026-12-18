---
id: "COD-ext-libsecp521r1-shake256-hash-sizing"
type: "code-location"
title: "libsecp521r1 SHAKE256 libp521/v4 length-framed hashing and 521-bit/66-byte input-output sizing"
summary: "FIPS 202 SHAKE256 64-bit length-framed domain separation and input/output byte sizing across 528-bit wide scalar/field reduction, masked rejection, HD, and SWU."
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
    path: "p521/src/shake256_impl.h"
    blob: "c83552060c21676b6322ce9bc6d93e13d68b273c"
    lines: "76-148"
    symbol: "p521_shake256_v4_init, p521_shake256_v4_write_frame & hash-to-scalar/field sizing"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/shake256_impl.h#L76-L148"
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

# libsecp521r1 SHAKE256 libp521/v4 length-framed hashing and 521-bit/66-byte input-output sizing

FIPS 202 SHAKE256 64-bit length-framed domain separation and input/output byte sizing across 528-bit wide scalar/field reduction, masked rejection, HD, and SWU.

Pinned read-only via `PIN-EXT-ext-libsecp521r1`. Structural summary in our own words; correctness is not judged here.
