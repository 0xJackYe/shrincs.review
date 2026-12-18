---
id: "COD-ext-libsecp521r1-schnorr-nonces-protections"
type: "code-location"
title: "libsecp521r1 packed66 Schnorr/Adaptor nonces, generator blinding, and input/output protections"
summary: "SHAKE256 schnorr/aux secret masking, schnorr/nonce derivation, fault-attack self-verify, generator blinding, ARG_CHECK zeroing, aliasing, and memory scrubbing."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-18"
updated: "2026-12-18"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/modules/schnorrsig/main_impl.h"
    blob: "1388b9f9aba2f0ae14d5b561a090cee6b1fba50e"
    lines: "12-125"
    symbol: "p521_schnorr_mask_secret, secp521r1_schnorrsig_sign & secp521r1_schnorrsig_verify"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/modules/schnorrsig/main_impl.h#L12-L125"
links:
  - type: "part-of"
    target: "IMP-ext-libsecp521r1"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "SPC-net-node-p521-schnorr"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# libsecp521r1 packed66 Schnorr/Adaptor nonces, generator blinding, and input/output protections

SHAKE256 schnorr/aux secret masking, schnorr/nonce derivation, fault-attack self-verify, generator blinding, ARG_CHECK zeroing, aliasing, and memory scrubbing.

Pinned read-only via `PIN-EXT-ext-libsecp521r1`. Structural summary in our own words; correctness is not judged here.
