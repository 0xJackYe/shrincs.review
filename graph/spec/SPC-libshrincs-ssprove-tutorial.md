---
id: "SPC-libshrincs-ssprove-tutorial"
type: "spec-section"
title: "Reviewing the Machine-Checked Security Proof of WOTS+C (libshrincs tutorial)"
summary: "The 1,102-line SSProve security-proof review tutorial (docs/SSPROVE_SECURITY_REVIEW.tex and .pdf on branch tutorial) teaching reviewers how to audit KOTS_vc_game, the reduction theorem and the six hash games."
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
  - pin: "PIN-R4-libshrincs-tutorial"
    path: "docs/SSPROVE_SECURITY_REVIEW.tex"
    blob: "e376b52e7f95da4ca0ece51b1f9a1734f76f6dad"
    lines: "107-1102"
    symbol: "Reviewing the Machine-Checked Security Proof of WOTS+C"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/0c572e747430af5a4fa7ddd7d3089fdffeb59d7d/docs/SSPROVE_SECURITY_REVIEW.tex#L107-L1102"
  - pin: "PIN-R4-libshrincs-tutorial"
    path: "docs/SSPROVE_SECURITY_REVIEW.pdf"
    blob: "487e5e3cb6c4854c3631df1136c457d728975fa3"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/0c572e747430af5a4fa7ddd7d3089fdffeb59d7d/docs/SSPROVE_SECURITY_REVIEW.pdf"
links:
  - type: "part-of"
    target: "PIN-R4-libshrincs-tutorial"
  - type: "cites"
    target: "IMP-libshrincs"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
  - type: "cites"
    target: "SPC-wots-c"
sources:
  - url: "https://blog.blockstream.com/libshrincs-a-c-implementation-with-a-machine-checked-security-proof"
    accessed: "2026-12-14"
license: "MIT"
---

# Reviewing the Machine-Checked Security Proof of WOTS+C (libshrincs tutorial)

Published on branch `tutorial` of `SHRINCS/libshrincs` at `0c572e747430af5a4fa7ddd7d3089fdffeb59d7d` (`PIN-R4-libshrincs-tutorial`, linked directly by the 2026-12-14 Blockstream Research post). Written with LLMs and edited end-to-end by Jonas Nick, the tutorial walks through:

- **Sections 1–3 (`L129–239`):** What the theorem proves (WOTS+C scheme, `KOTS_vc_game` attack experiment, proved reduction), scope and limitations (no QROM, no numerical hash bounds on `main`, pre-`pk` message commitment), and trusted computing base / review obligations.
- **Sections 4–5 (`L240–445`):** Running Rocq and reading SSProve probabilistic packages, state locations, `ValidPackage` and real-vs-ideal game distinguishing advantage.
- **Sections 6–7 (`L446–623`):** Reviewing the exact `COMMIT` and `KFORGE` oracles and the eight-term abstract reduction inequality.
- **Section 8 (`L624–1089`):** Reviewing the concrete hash instances (`Th`, `shrincs_prf`, grinding tweak/message split), the shared tweakable-hash oracle protocol, each of the five game families (`PRF`, `SM-UD`, `SM-TCR`, `S-TCR-P`, `SM-PRE`), and how published generic bounds relate to those formal games.

Because commit `0c572e74` sits 44 commits behind `PIN-R4-libshrincs` (`e33b4a62`, which refactored `proof/games.v`, `proof/schemes.v` and `include/shrincs.h` in November–December 2026), cross-review checks whether every reproduced Rocq snippet and review claim in the tutorial still matches `main`.
