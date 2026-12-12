---
id: "SPC-famb-spec-overview"
type: "spec-section"
title: "Family-B SHRINCS specification: overview, keys and signature sizes"
summary: "Overview of the Blockstream SHRINCS specification: a stateful UXMSS path with WOTS+C and a stateless SPHINCS+ path with PORS+FP; a 48-byte seed giving a 96-byte secret key and a 32-byte public key; and signature size and verification-cost formulas for SHRINCS-B, -L and -B32."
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
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/3-overview.tex"
    lines: "1-115"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/3-overview.tex#L1-L115"
links:
  - type: "part-of"
    target: "PIN-R1-famB-spec"
license: "MIT"
---

# Family-B SHRINCS specification: overview, keys and signature sizes

`shrincs_spec/content/3-overview.tex` (all 115 lines) describes the family-B scheme.

- **Two modes.** The stateful path is an unbalanced, right-skewed XMSS (UXMSS) whose leaves are WOTS+C keys. The
  stateless path is an optimised SPHINCS+ variant with WOTS+C in the XMSS layers and PORS+FP as the few-time scheme
  (`CON-pors-fp`). It is used when state is lost or the stateful budget runs out.
- **Keys.** A 3n-byte seed is split into `SK.seed`, `SK.prf` and `PK.seed`. `PK.sf` and `PK.sl` are the two roots,
  and `PK.root` is a hash of both. The secret key is 6n bytes. The public key is `PK.seed ‖ PK.root`, 2n = 32 bytes.
- **Stateful signatures** carry `PK.sl`, `R`, a 4-byte grinding counter, the WOTS+C chains and the UXMSS path, so the
  verifier can rebuild `PK.root`. Size: 308 + 16q bytes for SHRINCS-B, 1076 + 16q for SHRINCS-L.
- **Stateless signatures** carry `PK.sf`, a PORS+FP signature and `d` XMSS layers: 2,568, 4,104 and 3,680 bytes for
  B, L and B32.
- **Verification cost** is given as hash counts for each mode and set.
