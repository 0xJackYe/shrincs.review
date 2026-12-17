---
id: "COD-ext-rustcrypto-p521-p521-crate"
type: "code-location"
title: "RustCrypto p521 crate field/scalar arithmetic, hash-to-curve, and ECDSA"
summary: "RustCrypto pure-Rust constant-time p521 crate using Fiat-Crypto 64/32-bit field backends, hash-to-curve, ECDSA, and ECDH."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-rustcrypto-p521"
    path: "p521/src/arithmetic/field.rs"
    blob: "3957c08b34589607f5d2f1231e7c0e9a5d326db4"
    lines: "1-400"
    symbol: "FieldElement, LooseFieldElement, p521_64/p521_32, ecdsa"
    permalink: "https://github.com/RustCrypto/elliptic-curves/blob/42d76c29f2663c334b344ed75310259d09223a96/p521/src/arithmetic/field.rs#L1-L400"
links:
  - type: "part-of"
    target: "IMP-ext-rustcrypto-p521"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# RustCrypto p521 crate field/scalar arithmetic, hash-to-curve, and ECDSA

Primary P-521 code location for `RustCrypto/elliptic-curves` (`p521/src/arithmetic/field.rs` plus 16 companion pinned files under `PIN-EXT-ext-rustcrypto-p521`).

Pinned read-only via `PIN-EXT-ext-rustcrypto-p521`. Structural summary in our own words; correctness is not judged here.
