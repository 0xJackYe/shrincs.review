---
id: "COD-libshrincs-rocq-sha256"
type: "code-location"
title: "Public FIPS 180-4 SHA-256 definition in Rocq (libshrincs)"
summary: "Standalone 533-line Rocq transcription of FIPS 180-4 SHA-256 word operations, round schedule, block padding and digest output in proof/sha256.v."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
baseline: "R4"
pins:
  - pin: "PIN-R4-libshrincs"
    path: "proof/sha256.v"
    blob: "654e128a215a208d4bc5fd3b50efd512f1f217ec"
    lines: "1-533"
    symbol: "sha256"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/sha256.v#L1-L533"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "implements"
    target: "SPC-why-sha256"
  - type: "cites"
    target: "CON-hash-function"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Public FIPS 180-4 SHA-256 definition in Rocq (libshrincs)

Defines FIPS 180-4 SHA-256 on arbitrary byte sequences in `proof/sha256.v` lines 1-533 on the public audit surface (zero internal proof imports). Both `proof/spec.v` and `proof/contracts.v` (`spec_sha256`) reference this definition directly, while `proof/internal/vst/sha256/sync.v` proves equivalence with VST's internal `clone.v` representation.

Location: `proof/sha256.v` lines 1-533 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
