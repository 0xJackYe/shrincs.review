---
id: "COD-ext-libdecaf-goldilocks"
type: "code-location"
title: "libdecaf / libgoldilocks C + inline C++ Decaf448 encode, decode, and group ops (goldilocks.c, goldilocks.hxx)"
summary: "Mike Hamburg's canonical C implementation and inline C++ wrapper headers for Decaf448 point encoding, decoding, equality, Elligator map, and Edwards448 group arithmetic."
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
    symbol: "goldilocks_448_point_encode; goldilocks_448_point_decode; goldilocks_448_point_eq"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/goldilocks.c#L1-L1342"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/public_include/goldilocks.hxx"
    blob: "b3b2d24665846351d22be58c7079c0d46df5b539"
    lines: "1-27"
    symbol: "Inline C++ wrapper header"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks.hxx#L1-L27"
links:
  - type: "part-of"
    target: "IMP-ext-libdecaf"
  - type: "implements"
    target: "SPC-rfc9496-decaf448"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# libdecaf / libgoldilocks C + inline C++ Decaf448 encode, decode, and group ops (goldilocks.c, goldilocks.hxx)

Canonical `libdecaf` C + C++ wrapper implementation (`src/goldilocks.c`, lines 1–1342; `src/public_include/goldilocks.hxx`, lines 1–27). Critical audit question: identify any specification drift between pre-2023 `libdecaf` encoding/decoding/sign-bit conventions and final RFC 9496 (`SPC-rfc9496-decaf448`).

Pinned read-only via `PIN-EXT-ext-libdecaf`. Structural summary in our own words; correctness is not judged here.
