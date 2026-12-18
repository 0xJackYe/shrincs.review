---
id: "COD-ext-libsecp521r1-packed66-encodings"
type: "code-location"
title: "libsecp521r1 Roasbeef libp521/v4 packed66, SEC1, and internal point/key encodings"
summary: "66-byte packed66 (0x80 y-parity, 0x7e 6 reserved zero bits, valid x=0 curve points), SEC1 67B/133B codecs, and 132B internal pubkey y!=0 invariants."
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
    path: "p521/src/eckey_impl.h"
    blob: "ffa2d7c46d333bc5c2ac4d9864092369fae28f3c"
    lines: "19-105"
    symbol: "p521_eckey_pubkey_parse_packed & p521_eckey_pubkey_serialize_packed"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/eckey_impl.h#L19-L105"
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

# libsecp521r1 Roasbeef libp521/v4 packed66, SEC1, and internal point/key encodings

66-byte packed66 (0x80 y-parity, 0x7e 6 reserved zero bits, valid x=0 curve points), SEC1 67B/133B codecs, and 132B internal pubkey y!=0 invariants.

Pinned read-only via `PIN-EXT-ext-libsecp521r1`. Structural summary in our own words; correctness is not judged here.
