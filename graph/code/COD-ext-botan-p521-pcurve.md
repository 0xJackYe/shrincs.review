---
id: "COD-ext-botan-p521-pcurve"
type: "code-location"
title: "Botan C++20 constant-time secp521r1 prime-curve implementation (pcurves_secp521r1.cpp)"
summary: "Modern C++20 constant-time P-521 instantiation using Botan's pcurves_impl Solinas/Mersenne field templates and complete addition formulas."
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
    symbol: "secp521r1 PrimeOrderCurve C++20 implementation"
    permalink: "https://github.com/randombit/botan/blob/4d839c138e0b0c812c8c90e8ef194753be1f9d8b/src/lib/math/pcurves/pcurves_secp521r1/pcurves_secp521r1.cpp#L1-L308"
links:
  - type: "part-of"
    target: "IMP-ext-botan-p521"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# Botan C++20 constant-time secp521r1 prime-curve implementation (pcurves_secp521r1.cpp)

Pure C++20 constant-time P-521 (`pcurves_secp521r1.cpp`, lines 1–308, plus `pcurves_impl/*`). Key focus: modern C++20 constant-time barriers, complete addition formulas, and comparison with Bitcoin Core's C++ verifier.

Pinned read-only via `PIN-EXT-ext-botan-p521`. Structural summary in our own words; correctness is not judged here.
