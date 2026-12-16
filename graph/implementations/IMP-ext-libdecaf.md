---
id: "IMP-ext-libdecaf"
type: "implementation"
title: "otrv4/libgoldilocks (Mike Hamburg libdecaf C + inline C++ headers)"
summary: "MIT-licensed C implementation with inline C++ wrapper headers (goldilocks.h/goldilocks.hxx) derived from Mike Hamburg's canonical libdecaf / Ed448-Goldilocks."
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
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/goldilocks.c"
    blob: "0fb8205beadaa5ce65e237f6bc6362c3153a5ab2"
    lines: "1-1342"
    symbol: "decaf_448_point_* and Ed448-Goldilocks group ops"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/goldilocks.c#L1-L1342"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/public_include/goldilocks.hxx"
    blob: "b3b2d24665846351d22be58c7079c0d46df5b539"
    lines: "1-27"
    symbol: "Inline C++ wrapper header"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks.hxx#L1-L27"
links:
  - type: "cites"
    target: "PIN-EXT-ext-libdecaf"
  - type: "implements"
    target: "SPC-rfc9496-decaf448"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# otrv4/libgoldilocks (Mike Hamburg libdecaf C + inline C++ headers)

Canonical C + inline C++ `libdecaf` lineage (`MIT`, `constant_time_claim: true`). Predates final RFC 9496 (2023), making differential verification of encoding/sign-bit/constant parity against `SPC-rfc9496-decaf448` a primary audit focus.

Pinned read-only via `PIN-EXT-ext-libdecaf` for campaign `ecc-primitives`. Nothing from this repository is copied into `shrincs.review` (link-and-pin, protocol F4).
