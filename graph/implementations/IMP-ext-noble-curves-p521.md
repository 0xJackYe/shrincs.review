---
id: "IMP-ext-noble-curves-p521"
type: "implementation"
title: "ECC Primitives (P-521): paulmillr/noble-curves TypeScript NIST P-521"
summary: "Audited zero-dependency TypeScript/BigInt NIST P-521 implementation (src/nist.ts + abstract weierstrass/modular/DER/hash-to-curve)."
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
  - pin: "PIN-EXT-ext-noble-curves-p521"
    path: "src/nist.ts"
    blob: "158c353b65c49c7f383b9c34be713116aa63cb57"
    lines: "1-330"
    symbol: "p521 curve definition & abstract/weierstrass.ts"
    permalink: "https://github.com/paulmillr/noble-curves/blob/17d2df98518594c9c88ebe018f6da8f936d03ec8/src/nist.ts#L1-L330"
links:
  - type: "cites"
    target: "PIN-EXT-ext-noble-curves-p521"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# ECC Primitives (P-521): paulmillr/noble-curves TypeScript NIST P-521

Audited zero-dependency TypeScript/BigInt NIST P-521 implementation (src/nist.ts + abstract weierstrass/modular/DER/hash-to-curve).

Pinned read-only via `PIN-EXT-ext-noble-curves-p521` for campaign `ecc-primitives` (`constant_time_claim: false`, upstream license `MIT`, 9 verified files). Nothing from this repository is copied into `shrincs.review` (link-and-pin, protocol F4).
