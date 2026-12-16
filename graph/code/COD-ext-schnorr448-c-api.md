---
id: "COD-ext-schnorr448-c-api"
type: "code-location"
title: "BP-WG/schnorr448 Decaf448 Schnorr verification and freestanding C ABI (schnorr448.h, schnorr.zig, c_api.zig)"
summary: "Constant-time RFC 9496 Decaf448 Schnorr signing/verification, MuSig2, BIP32, and freestanding C ABI boundary exported for C/C++ consumers."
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
  - pin: "PIN-EXT-ext-schnorr448"
    path: "include/schnorr448.h"
    blob: "56882da8c8b8f608b5ac078170f5919a707eefa6"
    lines: "1-663"
    symbol: "schnorr448_* C ABI declarations"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/include/schnorr448.h#L1-L663"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/schnorr.zig"
    blob: "23fa60ecdb375b0c8efcee25f505cf06657b0232"
    lines: "1-530"
    symbol: "Decaf448 Schnorr sign and verify"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/schnorr.zig#L1-L530"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/c_api.zig"
    blob: "a0243f05045593318e11b63919b7326aa06f97f0"
    lines: "1-2560"
    symbol: "C ABI FFI export boundary"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/c_api.zig#L1-L2560"
links:
  - type: "part-of"
    target: "IMP-ext-schnorr448"
  - type: "implements"
    target: "SPC-golditree-schnorr448"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# BP-WG/schnorr448 Decaf448 Schnorr verification and freestanding C ABI (schnorr448.h, schnorr.zig, c_api.zig)

Exploratory Bitcoin-oriented Decaf448 Schnorr implementation and C ABI (`include/schnorr448.h`, `src/schnorr.zig`, `src/c_api.zig`). Key focus: strict canonical decoding/scalar checks, C ABI null/buffer/aliasing safety, MuSig2 nonce-reuse hazards, and RFC 9496 conformance.

Pinned read-only via `PIN-EXT-ext-schnorr448`. Structural summary in our own words; correctness is not judged here.
