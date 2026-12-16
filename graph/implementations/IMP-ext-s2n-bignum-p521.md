---
id: "IMP-ext-s2n-bignum-p521"
type: "implementation"
title: "AWS s2n-bignum HOL Light formally verified P-521 assembly"
summary: "HOL Light formally verified x86_64 and ARM64 assembly implementations for NIST P-521 field, modular reduction, and Jacobian scalar multiplication."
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
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "x86/p521/p521_jscalarmul.S"
    blob: "350b4f6248d125561d28d2e472884608e13ed73f"
    lines: "1-2505"
    symbol: "p521_jscalarmul x86_64 verified assembly"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/x86/p521/p521_jscalarmul.S#L1-L2505"
links:
  - type: "cites"
    target: "PIN-EXT-ext-s2n-bignum-p521"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# AWS s2n-bignum HOL Light formally verified P-521 assembly

Machine-checked HOL Light verified x86_64 and ARM64 assembly for P-521 (`Apache-2.0 OR ISC OR MIT-0`, `constant_time_claim: true`), benchmarking formal assurance and verification speed ceilings.

Pinned read-only via `PIN-EXT-ext-s2n-bignum-p521` for campaign `ecc-primitives`. Nothing from this repository is copied into `shrincs.review` (link-and-pin, protocol F4).
