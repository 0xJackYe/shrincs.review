---
id: "IMP-ext-botan-p521"
type: "implementation"
title: "Botan pure C++20 constant-time NIST P-521 (pcurves_secp521r1)"
summary: "Botan BSD-2-Clause modern C++20 constant-time prime-curve implementation of NIST P-521 (secp521r1) for Bitcoin Core C++20 review comparison."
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
  - pin: "PIN-EXT-ext-botan-p521"
    path: "src/lib/math/pcurves/pcurves_secp521r1/pcurves_secp521r1.cpp"
    blob: "efac21ee2f3bbb1cc956525064a21568ea452024"
    lines: "1-308"
    symbol: "secp521r1 pcurve C++20 instantiation"
    permalink: "https://github.com/randombit/botan/blob/4d839c138e0b0c812c8c90e8ef194753be1f9d8b/src/lib/math/pcurves/pcurves_secp521r1/pcurves_secp521r1.cpp#L1-L308"
links:
  - type: "cites"
    target: "PIN-EXT-ext-botan-p521"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# Botan pure C++20 constant-time NIST P-521 (pcurves_secp521r1)

Modern pure C++20 constant-time P-521 (`BSD-2-Clause`, `constant_time_claim: true`) directly comparable to Bitcoin Core's C++20 style and compiler portability constraints.

Pinned read-only via `PIN-EXT-ext-botan-p521` for campaign `ecc-primitives`. Nothing from this repository is copied into `shrincs.review` (link-and-pin, protocol F4).
