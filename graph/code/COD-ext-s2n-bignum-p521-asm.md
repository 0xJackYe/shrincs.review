---
id: "COD-ext-s2n-bignum-p521-asm"
type: "code-location"
title: "AWS s2n-bignum HOL Light verified x86_64 P-521 scalar multiplication (p521_jscalarmul.S)"
summary: "HOL Light formally verified constant-time x86_64 assembly for NIST P-521 Jacobian point arithmetic and scalar multiplication alongside ARM64 counterparts."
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
    symbol: "p521_jscalarmul"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/x86/p521/p521_jscalarmul.S#L1-L2505"
links:
  - type: "part-of"
    target: "IMP-ext-s2n-bignum-p521"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# AWS s2n-bignum HOL Light verified x86_64 P-521 scalar multiplication (p521_jscalarmul.S)

Formally verified x86_64 assembly (`x86/p521/p521_jscalarmul.S`, lines 1–2505) with companion HOL Light proofs (`x86/proofs/*p521*.ml`). Key focus: formal proof boundary (field ops vs. Jacobian scalar mul) and Bitcoin Core build/portability trade-offs.

Pinned read-only via `PIN-EXT-ext-s2n-bignum-p521`. Structural summary in our own words; correctness is not judged here.
