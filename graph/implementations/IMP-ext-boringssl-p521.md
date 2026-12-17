---
id: "IMP-ext-boringssl-p521"
type: "implementation"
title: "ECC Primitives (P-521): google/boringssl C++ P-521 & Lean 4 spec"
summary: "BoringSSL C++ Montgomery NIST P-521 implementation, ECDSA/scalar/point ops, and Lean 4 formal spec (verify/specs/ec/P521.lean)."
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
  - pin: "PIN-EXT-ext-boringssl-p521"
    path: "verify/specs/ec/P521.lean"
    blob: "ef6e44910b465c94378cfee8b89f3c293b247975"
    lines: "1-310"
    symbol: "P521 Lean 4 formal spec & ec_montgomery/ecdsa C++ core"
    permalink: "https://github.com/google/boringssl/blob/7ed38a89a1a489d77f5d1de84c68b0e14d427f4b/verify/specs/ec/P521.lean#L1-L310"
links:
  - type: "cites"
    target: "PIN-EXT-ext-boringssl-p521"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# ECC Primitives (P-521): google/boringssl C++ P-521 & Lean 4 spec

BoringSSL C++ Montgomery NIST P-521 implementation, ECDSA/scalar/point ops, and Lean 4 formal spec (verify/specs/ec/P521.lean).

Pinned read-only via `PIN-EXT-ext-boringssl-p521` for campaign `ecc-primitives` (`constant_time_claim: true`, upstream license `Apache-2.0`, 20 verified files). Nothing from this repository is copied into `shrincs.review` (link-and-pin, protocol F4).
