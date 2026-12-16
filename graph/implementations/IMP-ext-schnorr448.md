---
id: "IMP-ext-schnorr448"
type: "implementation"
title: "BP-WG/schnorr448 constant-time Decaf448 Schnorr with freestanding C ABI"
summary: "Apache-2.0 constant-time RFC 9496 Decaf448 Schnorr, MuSig2, and BIP32 implementation exporting a freestanding C static library (include/schnorr448.h)."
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
    symbol: "Freestanding C ABI header for Decaf448 Schnorr/MuSig2/BIP32"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/include/schnorr448.h#L1-L663"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/schnorr.zig"
    blob: "23fa60ecdb375b0c8efcee25f505cf06657b0232"
    lines: "1-530"
    symbol: "Decaf448 Schnorr sign and verify"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/schnorr.zig#L1-L530"
links:
  - type: "cites"
    target: "PIN-EXT-ext-schnorr448"
  - type: "implements"
    target: "SPC-rfc9496-decaf448"
  - type: "implements"
    target: "SPC-golditree-schnorr448"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# BP-WG/schnorr448 constant-time Decaf448 Schnorr with freestanding C ABI

Exploratory Bitcoin-targeted RFC 9496 Decaf448 Schnorr/MuSig2/BIP32 implementation (`Apache-2.0`, `constant_time_claim: true`) exposing a C ABI (`include/schnorr448.h`) for C/C++ integration testing.

Pinned read-only via `PIN-EXT-ext-schnorr448` for campaign `ecc-primitives`. Nothing from this repository is copied into `shrincs.review` (link-and-pin, protocol F4).
