---
id: "SPC-golditree-schnorr448"
type: "spec-section"
title: "Exploratory Golditree BIP drafts: Decaf448 Schnorr consensus and signing rules"
summary: "Non-normative community BIP drafts (BP-WG/bips golditree: bip-schnorr448sf.md, bip-schnorr448util.md) proposing 56-byte Decaf448 keys and 112-byte Schnorr signatures for Bitcoin."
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
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-golditree-bips"
    path: "bip-schnorr448sf.md"
    blob: "f0986d9d1f83e722cb301fcee5c70125d835bca6"
    lines: "1-258"
    symbol: "Consensus-layer Decaf448 Schnorr verification rules"
    permalink: "https://github.com/BP-WG/bips/blob/f0a434df688dda169b894e5f37ddb7bd65920ae7/bip-schnorr448sf.md#L1-L258"
  - pin: "PIN-EXT-ext-golditree-bips"
    path: "bip-schnorr448util.md"
    blob: "3184cfc71e8fcdf87014d2abdae614371c491350"
    lines: "1-258"
    symbol: "Application-layer Decaf448 key generation and signing rules"
    permalink: "https://github.com/BP-WG/bips/blob/f0a434df688dda169b894e5f37ddb7bd65920ae7/bip-schnorr448util.md#L1-L258"
links:
  - type: "part-of"
    target: "PIN-EXT-ext-golditree-bips"
  - type: "cites"
    target: "SPC-rfc9496-decaf448"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
---

# Exploratory Golditree BIP drafts: Decaf448 Schnorr consensus and signing rules

Exploratory (non-normative) community BIP drafts from `BP-WG/bips` branch `golditree` (`PIN-EXT-ext-golditree-bips`, CC-BY-4.0) proposing Bitcoin consensus and wallet rules for Schnorr signatures over the RFC 9496 `decaf448` group:

- **`bip-schnorr448sf.md` (lines 1–258):** Specifies consensus-layer encoding and verification for 56-byte Decaf448 public keys and 112-byte `(R, s)` Schnorr signatures, tagged challenge hashing, and strict canonical scalar/point checks.
- **`bip-schnorr448util.md` (lines 1–258):** Specifies non-consensus secret-key handling, deterministic nonce derivation, and wallet signing guidance.
- **Review status:** Explicitly **not** part of normative SHRINCS BIP PR 2407 (`PIN-R4-bip`); pinned so the swarm can compare Decaf448 Schnorr consensus design directly against P-521 Schnorr (`SPC-net-node-p521-schnorr`) and BIP-340.
