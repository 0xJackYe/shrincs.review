---
id: "IMP-ext-ring-ecc"
type: "implementation"
title: "ECC Primitives (P-521 gap & Suite B): briansmith/ring NIST EC/ECDSA architecture"
summary: "briansmith/ring Rust+C Suite B EC/ECDSA core (P-256/P-384 only; P-521 absent at runtime with curve params in mk/generate_curves.py and digest_scalar.rs P-521 caveat)."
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
  - pin: "PIN-EXT-ext-ring-ecc"
    path: "src/ec/suite_b/ecdsa/digest_scalar.rs"
    blob: "5900fce3f882e2710dc72c3302d196ed5c827d07"
    lines: "1-107"
    symbol: "suite_b::ops, digest_scalar (P-521 caveat), mk/generate_curves.py"
    permalink: "https://github.com/briansmith/ring/blob/2fe4f13d6e5139b946982759e9fe29644f0b67ef/src/ec/suite_b/ecdsa/digest_scalar.rs#L1-L107"
links:
  - type: "cites"
    target: "PIN-EXT-ext-ring-ecc"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# ECC Primitives (P-521 gap & Suite B): briansmith/ring NIST EC/ECDSA architecture

briansmith/ring Rust+C Suite B EC/ECDSA core (P-256/P-384 only; P-521 absent at runtime with curve params in mk/generate_curves.py and digest_scalar.rs P-521 caveat).

Pinned read-only via `PIN-EXT-ext-ring-ecc` for campaign `ecc-primitives` (`constant_time_claim: true`, upstream license `ISC AND MIT AND OpenSSL`, 19 verified files). Nothing from this repository is copied into `shrincs.review` (link-and-pin, protocol F4).
