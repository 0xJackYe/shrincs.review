---
id: "SPC-nist-sp800-186-p521"
type: "spec-section"
title: "NIST SP 800-186 & FIPS 186-5 formal specification for P-521 (secp521r1)"
summary: "Normative domain parameters, Mersenne field prime 2^521-1, group order n, cofactor 1, and point-validation requirements for NIST P-521 (secp521r1), paired with RFC 6979 nonce expansion."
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
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "crypto/fipsmodule/ec/p521.c"
    blob: "de08f4e0f93c86e37b804bd96749efac50917b8f"
    lines: "1-120"
    symbol: "P-521 domain parameters and Fiat-Crypto field interface"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/p521.c#L1-L120"
links:
  - type: "part-of"
    target: "PIN-EXT-ext-aws-lc-p521"
    note: "Anchors NIST SP 800-186 / FIPS 186-5 P-521 domain specification alongside the primary Fiat-backed C/C++ reference"
  - type: "cites"
    target: "SPC-net-node-p521-schnorr"
    note: "Bitcoin P2MR Schnorr-over-P-521 instantiation"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
sources:
  - url: "https://csrc.nist.gov/publications/detail/sp/800-186/final"
    accessed: "2026-12-16"
  - url: "https://doi.org/10.6028/NIST.SP.800-186"
    accessed: "2026-12-16"
  - url: "https://csrc.nist.gov/publications/detail/fips/186/5/final"
    accessed: "2026-12-16"
  - url: "https://doi.org/10.6028/NIST.FIPS.186-5"
    accessed: "2026-12-16"
---

# NIST SP 800-186 & FIPS 186-5 formal specification for P-521 (secp521r1)

Formal standards baseline for the NIST P-521 (`secp521r1`) prime-order short-Weierstrass curve under evaluation as a candidate classical curve for the Bitcoin/SHRINCS upgrade:

- **NIST SP 800-186** (*Recommendations for Discrete Logarithm-Based Cryptography: Elliptic Curve Domain Parameters*, Feb 2023; DOI `10.6028/NIST.SP.800-186`; PDF SHA-256 `53c7cf3340528aaa0a7bbeaef947f2099568192367d4341a7d4abceb55f78432`): defines prime field $p = 2^{521} - 1$, short-Weierstrass curve $y^2 = x^3 - 3x + b \pmod p$, SHA-1 seed provenance for $b$, base point $G$, prime group order $n$ (521 bits, cofactor $h = 1$), and public-key validation rules.
- **NIST FIPS 186-5** (*Digital Signature Standard*, Feb 2023; DOI `10.6028/NIST.FIPS.186-5`; PDF SHA-256 `fbb9c7c2ba442f03c57b63b43c888311903c9d0f29f89b06efdebd9b619140c5`): specifies approved signature validation and scalar-range invariants over P-521.
- **SEC 2 v2.0 §2.5.1 & RFC 6979 §3.2:** specifies canonical big-endian 66-byte field encoding (top 7 bits of byte 0 must be zero for canonical values `< 2^521 - 1`) and demonstrates why 512-bit SHA-512 outputs are 9 bits shorter than $n$, mandating multi-block ($\ge 1024$-bit) nonce expansion for any deterministic signing algorithm to avoid Hidden Number Problem (HNP) key-recovery bias.
- **Bitcoin Schnorr instantiation:** `SPC-net-node-p521-schnorr` (`PIN-R4-net-node` `doc/p2mr-pqc.md`) adapts BIP-340 x-only even-$y$ Schnorr verification over P-521.
