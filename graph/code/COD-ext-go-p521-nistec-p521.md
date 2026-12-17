---
id: "COD-ext-go-p521-nistec-p521"
type: "code-location"
title: "Go stdlib fips140/nistec P-521 Fiat-Crypto arithmetic and crypto/ecdsa"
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
  - type: "part-of"
    target: "IMP-ext-go-p521"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# Go stdlib fips140/nistec P-521 Fiat-Crypto arithmetic and crypto/ecdsa

Primary P-521 code location for `golang/go` (`src/crypto/internal/fips140/nistec/p521.go` plus 21 companion pinned files under `PIN-EXT-ext-go-p521`).

Pinned read-only via `PIN-EXT-ext-go-p521`. Structural summary in our own words; correctness is not judged here.
