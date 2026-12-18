---
id: "IMP-ext-libsecp521r1"
type: "implementation"
title: "ECC Primitives (P-521): rbitcoin-org/libsecp521r1 C89 packed66 & SHAKE256 reference"
summary: "Port of libsecp256k1 to NIST P-521 (secp521r1) with Roasbeef libp521/v4 packed66 full (x,y) encodings, 9x58/21x25 Mersenne fields, b=521 SafeGCD, 2D Antipa/Co-Z/comb/Hamburg ecmult, and SHAKE256 framed domain separation."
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
    path: "p521/include/secp521r1.h"
    blob: "af846ba67a23e32a20e0dd7029c91af005a806dd"
    lines: "1-196"
    symbol: "secp521r1 C89 packed66 API, context & pubkey invariants"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/include/secp521r1.h#L1-L196"
links:
  - type: "cites"
    target: "PIN-EXT-ext-libsecp521r1"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "SPC-net-node-p521-schnorr"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# ECC Primitives (P-521): rbitcoin-org/libsecp521r1 C89 packed66 & SHAKE256 reference

Port of libsecp256k1 to NIST P-521 (secp521r1) with Roasbeef libp521/v4 packed66 full (x,y) encodings, 9x58/21x25 Mersenne fields, b=521 SafeGCD, 2D Antipa/Co-Z/comb/Hamburg ecmult, and SHAKE256 framed domain separation.

Pinned read-only via `PIN-EXT-ext-libsecp521r1` for campaign `ecc-primitives` (`constant_time_claim: true`, upstream license `MIT`, 84 verified files). Review scope focuses on consensus-critical `packed66`/SEC1 encodings, field/SafeGCD/scalar/group/`ecmult` curve operations, input/output protections, `SHAKE256` hash-to-scalar and hash-to-curve sizing on a 521-bit / 66-byte curve, and nonces; ECDSA, MuSig2, Elligator, and ECDH are excluded. Nothing from this repository is copied into `shrincs.review` (link-and-pin, protocol F4).
