---
id: "COD-ext-fiat-crypto-p521"
type: "code-location"
title: "Fiat-Crypto 64-bit synthesized C field arithmetic for NIST P-521 (p521_64.c)"
summary: "Coq/Rocq-synthesized 64-bit constant-time C field arithmetic modulo Mersenne prime p = 2^521 - 1 (9-limb unsaturated representation, carry reduction, mul/square/to_bytes/from_bytes)."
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
  - pin: "PIN-EXT-ext-fiat-crypto"
    path: "fiat-c/src/p521_64.c"
    blob: "43b049c20a78211563048490dcdfa0a04bd7a333"
    lines: "1-1629"
    symbol: "fiat_p521_carry_mul; fiat_p521_carry_square; fiat_p521_to_bytes; fiat_p521_from_bytes"
    permalink: "https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/fiat-c/src/p521_64.c#L1-L1629"
links:
  - type: "part-of"
    target: "IMP-ext-fiat-crypto"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# Fiat-Crypto 64-bit synthesized C field arithmetic for NIST P-521 (p521_64.c)

Synthesized 64-bit C99 field arithmetic for $p = 2^{521} - 1$ (`fiat-c/src/p521_64.c`, lines 1–1629). Key audit focus: limb bounds, canonical reduction of $2^{521}-1 \equiv 0$ on serialization, and 32-bit vs. 64-bit parity (`p521_32.c`).

Pinned read-only via `PIN-EXT-ext-fiat-crypto`. Structural summary in our own words; correctness is not judged here.
