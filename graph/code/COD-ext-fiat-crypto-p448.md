---
id: "COD-ext-fiat-crypto-p448"
type: "code-location"
title: "Fiat-Crypto 64-bit synthesized C field arithmetic for Curve448/Goldilocks (p448_solinas_64.c)"
summary: "Coq/Rocq-synthesized 64-bit constant-time C field arithmetic modulo Goldilocks Solinas prime p = 2^448 - 2^224 - 1 (8-limb representation, Solinas carry propagation, byte conversion)."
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
    path: "fiat-c/src/p448_solinas_64.c"
    blob: "2601f44bcf5ca2315a3bb26206c7471234eb2a41"
    lines: "1-1470"
    symbol: "fiat_p448_solinas_carry_mul; fiat_p448_solinas_carry_square; fiat_p448_solinas_to_bytes"
    permalink: "https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/fiat-c/src/p448_solinas_64.c#L1-L1470"
links:
  - type: "part-of"
    target: "IMP-ext-fiat-crypto"
  - type: "implements"
    target: "SPC-rfc9496-decaf448"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# Fiat-Crypto 64-bit synthesized C field arithmetic for Curve448/Goldilocks (p448_solinas_64.c)

Synthesized 64-bit C99 field arithmetic for $p = 2^{448} - 2^{224} - 1$ (`fiat-c/src/p448_solinas_64.c`, lines 1–1470). Benchmarks formally verified C arithmetic for Decaf448/Curve448 against `libdecaf` and OpenSSL.

Pinned read-only via `PIN-EXT-ext-fiat-crypto`. Structural summary in our own words; correctness is not judged here.
