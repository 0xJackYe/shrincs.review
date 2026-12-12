---
id: "SPC-footnotes"
type: "spec-section"
title: "SHRINCS.md: Footnotes and external references"
summary: "The 36 footnotes: standards (FIPS 205, FIPS 180-4, RFCs for XMSS, MGF1 and HMAC), the SPHINCS, SPHINCS+, SPHINCS+C and PORS+FP papers, grinding and parameter-search notes, benchmarks, explanatory notes, and two new at R1 on fault attacks against SPHINCS."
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
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3407-3447"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3407-L3447"
links:
  - type: "part-of"
    target: "SPC-shrincs-md"
  - type: "cites"
    target: "SPC-computation-faults"
    note: "the two footnotes new at R1 support it"
license: "MIT"
---

# SHRINCS.md: Footnotes and external references

The 36 footnotes: standards (FIPS 205, FIPS 180-4, RFCs for XMSS, MGF1 and HMAC), the SPHINCS, SPHINCS+, SPHINCS+C and PORS+FP papers, grinding and parameter-search notes, benchmarks, explanatory notes, and two new at R1 on fault attacks against SPHINCS.

- Location: `SHRINCS.md` lines 3407-3447 at R1 (`PIN-R1-bip`, commit `4a01ad55578d`), checked against blob `1fb1f2a88ff66f0932928de3b6bf37f8b3409f61` on 2026-12-12.
- Changed since R0: two footnotes added (see below); the section moved by 135 lines (R0 starts at 3272).

- **Counts.** 36 footnote definitions at R1, 34 at R0. Every definition is referenced in the text, and every
  reference has a definition (checked on 2026-12-12).
- **New at R1.** `grafting` (Grafting Trees fault attack on SPHINCS) and `sphincs-faults` (practical fault injection
  on SPHINCS), both cited from the computation-faults text (`SPC-computation-faults`).
- **Kinds.**
  - Normative standards: FIPS 205, FIPS 180-4, RFC 8391 (XMSS), RFC 8017 (MGF1), RFC 2104 (HMAC).
  - Design sources: Merkle 1979, SPHINCS, SPHINCS+, SPHINCS+C, PORS+FP, a WOTS+C grinding note and the Bird of Prey
    paper with its forum thread.
  - Performance sources: SHA-NI and SIMD benchmarks, a Vulkan SLH-DSA figure, Ledger and Trezor hardware-wallet
    timings, and a BIP-340-versus-SHA-256 benchmark.
  - Explanatory notes: why 128-bit outputs suffice, the address format, and FXMSS node indexing.
- **Reliance.** The speed comparisons in Performance (lines 106-170) and the hardware-wallet timing in Rationale
  (line 380) cite blog posts, gists, GitHub repositories and a video timestamp, not archival publications.

This description is our own summary and makes no judgement about correctness. Read the pinned text before relying on it.
