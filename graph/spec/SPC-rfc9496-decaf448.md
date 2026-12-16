---
id: "SPC-rfc9496-decaf448"
type: "spec-section"
title: "IRTF CFRG RFC 9496 formal specification for the decaf448 prime-order group"
summary: "Normative RFC 9496 specification of the decaf448 prime-order group over Edwards448-Goldilocks: 56-byte canonical encoding/decoding, equality, map-to-group (Elligator 2), and official test vectors."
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
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-rfc9496-decaf448"
    path: "draft-irtf-cfrg-ristretto255-decaf448.md"
    blob: "b6bd92317c1cf0ea57bb8a1b57c010084ba70dbb"
    lines: "1-1205"
    symbol: "RFC 9496 Section 5 decaf448 encoding, decoding, equality, map-to-group, and test vectors"
    permalink: "https://github.com/cfrg/draft-irtf-cfrg-ristretto255/blob/fa5a0f4d4233a0135ba8b4cdd54b27d43905a008/draft-irtf-cfrg-ristretto255-decaf448.md#L1-L1205"
links:
  - type: "part-of"
    target: "PIN-EXT-ext-rfc9496-decaf448"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
sources:
  - url: "https://www.rfc-editor.org/rfc/rfc9496.txt"
    accessed: "2026-12-16"
  - url: "https://www.rfc-editor.org/info/rfc9496"
    accessed: "2026-12-16"
  - url: "https://eprint.iacr.org/2015/673"
    accessed: "2026-12-16"
---

# IRTF CFRG RFC 9496 formal specification for the decaf448 prime-order group

Normative specification for **decaf448** (IRTF CFRG **RFC 9496**, Dec 2023; published text `https://www.rfc-editor.org/rfc/rfc9496.txt`, SHA-256 `d875c6e703827da487eae8f0656fd25e4a278f1dcb0f06041669adad27c03ff3`; CFRG markdown source pinned in `PIN-EXT-ext-rfc9496-decaf448` at `fa5a0f4d4233`):

- **Underlying curve:** Edwards448 / Goldilocks over Solinas prime $p = 2^{448} - 2^{224} - 1$ ($x^2 + y^2 = 1 + d x^2 y^2$, $d = -39081$, cofactor $h = 4$).
- **Prime-order quotient group:** Constructs an exact prime-order group of order $L = 2^{446} - 13818066809895115352007386748515426880336692474882178609894547503885$ by quotienting out the 4-torsion subgroup, guaranteeing that every valid 56-byte decoded element represents a unique prime-order group element with no small-order points or cofactor ambiguity.
- **Normative operations (Section 5):** Canonical 56-byte `ENCODE`, strict canonical `DECODE` (rejecting non-canonical field integers $\ge p$, negative values per `IS_NEGATIVE`, and failed square roots), internal representative `EQUALS` without affine inversion, 112-byte uniform `FROM_UNIFORM_BYTES` (`MAP` via Elligator 2 + point addition), and official positive/negative test vectors (Appendix A.2).
