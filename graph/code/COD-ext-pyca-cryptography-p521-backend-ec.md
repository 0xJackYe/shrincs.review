---
id: "COD-ext-pyca-cryptography-p521-backend-ec"
type: "code-location"
title: "pyca/cryptography Rust backend EC/ECDSA and SEC1/SPKI key parsing for SECP521R1"
summary: "Python/Rust pyca/cryptography SECP521R1 key parsing, ASN.1/SEC1 serialization, ECDSA/ECDH backend bindings, and Wycheproof tests."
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
  - pin: "PIN-EXT-ext-pyca-cryptography-p521"
    path: "src/rust/src/backend/ec.rs"
    blob: "6002a3901454e8fb9b749d1f3d2034e626a0925b"
    lines: "1-400"
    symbol: "SECP521R1 Rust OpenSSL/AWS-LC backend & key parsing"
    permalink: "https://github.com/pyca/cryptography/blob/5d57b57252d6d6e49410b0b794c1b2cfa4565d53/src/rust/src/backend/ec.rs#L1-L400"
links:
  - type: "part-of"
    target: "IMP-ext-pyca-cryptography-p521"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# pyca/cryptography Rust backend EC/ECDSA and SEC1/SPKI key parsing for SECP521R1

Primary P-521 code location for `pyca/cryptography` (`src/rust/src/backend/ec.rs` plus 10 companion pinned files under `PIN-EXT-ext-pyca-cryptography-p521`).

Pinned read-only via `PIN-EXT-ext-pyca-cryptography-p521`. Structural summary in our own words; correctness is not judged here.
