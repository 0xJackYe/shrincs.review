---
id: "IMP-famc-hashsig"
type: "implementation"
title: "hashsig (Go, family C, inventory only)"
summary: "An MIT Go library of the Kudinov-Nick primitives (WOTS+C, balanced and unbalanced XMSS, PORS+FP, Octopus, SPHINCS+ W+C P+FP) with two composites: SHRINCS (324-byte stateful, about 4 KB stateless) and SHRIMPS. Shared JSON KATs pin the wire formats."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
baseline: "R1"
pins:
  - pin: "PIN-R1-famC-hashsig"
    path: "."
    permalink: "https://github.com/andrepatta/hashsig/tree/da711b11f03c4af0d610996f89848e9e15770b73/"
links:
  - type: "cites"
    target: "PIN-R1-famC-hashsig"
    note: "the pin of this implementation"
  - type: "cites"
    target: "CON-wots-c"
  - type: "cites"
    target: "CON-uxmss"
  - type: "cites"
    target: "CON-shrimps"
license: "MIT"
---

# hashsig (Go, family C, inventory only)

- **Repository:** `andrepatta/hashsig` at `da711b11f03c4af0d610996f89848e9e15770b73` (MIT). The review lists it as
  inventory only, outside review and CI scope.
- **Basis:** Kudinov and Nick, *Hash-based Signature Schemes for Bitcoin* (ePrint 2025/2203, revision 2025-12-05),
  not the BIP. Keys and signatures do not interoperate with `SHRINCS.md`.
- **Layout:** a Go module with one package per primitive: tweakable hashes, WOTS+C, XMSS, UXMSS, PORS+FP, Octopus and
  SPHINCS+ W+C P+FP. There is a C++ scaffold with the hash layer, the paper and parameter notes, and cross-language
  JSON test vectors.
- **SHRINCS composite:** a stateful UXMSS path with 324-byte signatures at q = 0, and a stateless SPHINCS+ fallback
  of about 4 KB. Each signature carries the sibling root (16 bytes), so the 32-byte public key `PK.seed ‖ H(...)` can
  be rebuilt.
- **SHRIMPS composite** (`CON-shrimps`): two SPHINCS+ instances, for signers spread over several devices.
- **Status:** the README marks it unaudited and not for production. It warns that state reuse across devices is
  catastrophic and silent.
