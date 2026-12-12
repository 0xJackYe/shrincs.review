---
id: "CON-shrincs-family-b"
type: "concept"
title: "SHRINCS family B (Blockstream specification)"
summary: "A scheme also named SHRINCS, specified by Blockstream Research after Kudinov and Nick, and incompatible with the BIP: a 32-byte key hashing both roots together, UXMSS with WOTS+C on the stateful path, and a SPHINCS+ variant with WOTS+C layers and PORS+FP on the stateless path."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
sources:
  - url: "https://github.com/BlockstreamResearch/shrincs-specification/tree/85e77944bed51e1f6d1e029827932acda3ab4f83"
    accessed: "2026-12-12"
  - url: "https://eprint.iacr.org/2025/2203"
    accessed: "2026-12-12"
links:
  - type: "explains"
    target: "SPC-famb-spec-overview"
  - type: "explains"
    target: "SPC-famb-spec-params"
  - type: "explains"
    target: "CON-pors-fp"
  - type: "cites"
    target: "CON-shrincs"
    note: "the BIP family it differs from"
license: "MIT"
---

# SHRINCS family B (Blockstream specification)

Two incompatible schemes share the name SHRINCS. This review calls the BIP (`SHRINCS.md`, `CON-shrincs`) family A, and
the Blockstream Research LaTeX specification (`PIN-R1-famB-spec`) family B. Both follow the composite idea of Kudinov
and Nick: a cheap stateful path, with a stateless path as backup.

| | Family A (BIP) | Family B (Blockstream spec) |
|:--|:--|:--|
| Public key | 48 bytes: `pk_seed ‖ sl_root ‖ sf_root` | 32 bytes: `PK.seed ‖ PK.root`, where `PK.root` hashes `PK.sf` and `PK.sl` |
| Stateful path | FXMSS (UXMSS or BXMSS) with WOTS+C | UXMSS (right-skewed) with WOTS+C; the signature carries `PK.sl` |
| Stateless path | SLH-DSA with WOTS-TW and FORS (d = 5, h' = 9) | SPHINCS+ with WOTS+C layers and PORS+FP; the signature carries `PK.sf` |
| Parameters | one set | SHRINCS-B (w = 256), SHRINCS-L (w = 4), SHRINCS-B32 |
| Smallest stateful signature | 548 bytes | 324 bytes (SHRINCS-B, q = 1) |

**Consequences.**

- **No shared vectors.** Keys, signatures and vectors do not interoperate, so the review treats family B as a
  separate lane.
- **Different key handling.** Because the 32-byte key hashes both roots together, each family-B signature carries
  the other path's root, so the verifier can rebuild `PK.root`.

**Implementations at R1:** `IMP-famb-c`, `IMP-famb-cpp`, `IMP-famb-rs`, and on top of them `IMP-famb-ledger`,
`IMP-famb-lock` and `IMP-famb-simplicity`.
