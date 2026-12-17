---
id: "IMP-ext-bc-java-p521"
type: "implementation"
title: "ECC Primitives (P-521): bcgit/bc-java Bouncy Castle Java SecP521R1"
summary: "Bouncy Castle Java custom SecP521R1 field/curve/point arithmetic, Nat512/Nat576 raw limbs, comb/wNAF multipliers, and RFC 6979 ECDSA."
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
  - pin: "PIN-EXT-ext-bc-java-p521"
    path: "core/src/main/java/org/bouncycastle/math/ec/custom/sec/SecP521R1Field.java"
    blob: "45cc5cc39b06691330a0df403f64252767c9a3b9"
    lines: "1-216"
    symbol: "SecP521R1Field, SecP521R1Point, SecP521R1Curve, ECDSASigner"
    permalink: "https://github.com/bcgit/bc-java/blob/bf18de6ecbe984779609e940abcda8617a58854f/core/src/main/java/org/bouncycastle/math/ec/custom/sec/SecP521R1Field.java#L1-L216"
links:
  - type: "cites"
    target: "PIN-EXT-ext-bc-java-p521"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# ECC Primitives (P-521): bcgit/bc-java Bouncy Castle Java SecP521R1

Bouncy Castle Java custom SecP521R1 field/curve/point arithmetic, Nat512/Nat576 raw limbs, comb/wNAF multipliers, and RFC 6979 ECDSA.

Pinned read-only via `PIN-EXT-ext-bc-java-p521` for campaign `ecc-primitives` (`constant_time_claim: false`, upstream license `MIT`, 20 verified files). Nothing from this repository is copied into `shrincs.review` (link-and-pin, protocol F4).
