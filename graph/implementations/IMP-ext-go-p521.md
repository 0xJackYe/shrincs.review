---
id: "IMP-ext-go-p521"
type: "implementation"
title: "ECC Primitives (P-521): golang/go stdlib crypto/ecdsa & fips140/nistec P-521"
summary: "Go standard library FIPS 140-3 constant-time Fiat-Crypto P-521 field/curve implementation, ECDSA/HMAC-DRBG, and ECDH."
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
  - pin: "PIN-EXT-ext-go-p521"
    path: "src/crypto/internal/fips140/nistec/p521.go"
    blob: "429f6379934904eb9b2572c8ba6cb849e3da4e60"
    lines: "1-400"
    symbol: "P521Point & fiat.P521Element / fips140 ecdsa"
    permalink: "https://github.com/golang/go/blob/197c608183d28429934f096f378eb53239472ce7/src/crypto/internal/fips140/nistec/p521.go#L1-L400"
links:
  - type: "cites"
    target: "PIN-EXT-ext-go-p521"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# ECC Primitives (P-521): golang/go stdlib crypto/ecdsa & fips140/nistec P-521

Go standard library FIPS 140-3 constant-time Fiat-Crypto P-521 field/curve implementation, ECDSA/HMAC-DRBG, and ECDH.

Pinned read-only via `PIN-EXT-ext-go-p521` for campaign `ecc-primitives` (`constant_time_claim: true`, upstream license `BSD-3-Clause`, 22 verified files). Nothing from this repository is copied into `shrincs.review` (link-and-pin, protocol F4).
