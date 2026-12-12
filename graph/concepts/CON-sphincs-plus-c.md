---
id: "CON-sphincs-plus-c"
type: "concept"
title: "SPHINCS+C (SPHINCS+ with WOTS+C and FORS+C)"
summary: "A compressed SPHINCS+ variant (Hülsing, Kudinov, Ronen, Yogev; ePrint 2022/778): the signer grinds a counter so that the WOTS digest has a fixed digit sum (WOTS+C, no checksum chains) and the FORS indices leave one tree unused (FORS+C), giving smaller signatures for extra signing work."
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
  - url: "https://eprint.iacr.org/2022/778"
    accessed: "2026-12-12"
links:
  - type: "cites"
    target: "CON-wots-c"
  - type: "cites"
    target: "CON-fors"
  - type: "cites"
    target: "CON-slh-dsa"
    note: "the uncompressed scheme it modifies"
license: "MIT"
---

# SPHINCS+C (SPHINCS+ with WOTS+C and FORS+C)

**Idea.** SPHINCS+ (standardised as SLH-DSA, `CON-slh-dsa`) spends bytes on parts that grinding at signing time can
remove.

- **WOTS+C** (`CON-wots-c`). Instead of checksum chains, the signer grinds a counter until the message digits have a
  fixed sum. A forger cannot advance chains without lowering another digit, so the checksum chains can go.
- **FORS+C** (`CON-fors`). The signer grinds until the last FORS index is zero, so that tree's opening is implied and
  dropped.

**Cost.** Signatures get shorter, and verification is about the same or cheaper. Signing pays the expected grinding
work.

**Where it appears.** The SHRINCS BIP's stateful path uses WOTS+C, while its stateless path keeps WOTS-TW and FORS
(`CON-slh-dsa`). The family-B design and `IMP-famc-quip` use WOTS+C in the stateless hypertree, and family B replaces
FORS with PORS+FP.
