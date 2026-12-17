---
id: "COD-ext-ring-ecc-suite-b"
type: "code-location"
title: "briansmith/ring Suite B EC/ECDSA core and P-521 omission/porting boundaries"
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
  - type: "part-of"
    target: "IMP-ext-ring-ecc"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# briansmith/ring Suite B EC/ECDSA core and P-521 omission/porting boundaries

Primary P-521 code location for `briansmith/ring` (`src/ec/suite_b/ecdsa/digest_scalar.rs` plus 18 companion pinned files under `PIN-EXT-ext-ring-ecc`).

Pinned read-only via `PIN-EXT-ext-ring-ecc`. Structural summary in our own words; correctness is not judged here.
