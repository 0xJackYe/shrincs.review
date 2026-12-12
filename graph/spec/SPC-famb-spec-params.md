---
id: "SPC-famb-spec-params"
type: "spec-section"
title: "Family-B SHRINCS parameter sets: B, L and B32"
summary: "The family-B specification defines three SHA-256 parameter sets with n = 16: SHRINCS-B (w = 256, for size), SHRINCS-L (w = 4, for verification cost) and SHRINCS-B32 (more stateless signatures). Each fixes WOTS+C, UXMSS, hypertree and PORS+FP sizes."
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
    path: "shrincs_spec/content/4-params.tex"
    lines: "1-33"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/4-params.tex#L1-L33"
links:
  - type: "part-of"
    target: "PIN-R1-famB-spec"
  - type: "depends-on"
    target: "SPC-famb-spec-overview"
license: "MIT"
---

# Family-B SHRINCS parameter sets: B, L and B32

`shrincs_spec/content/4-params.tex` (lines 1-33).

| | SHRINCS-B | SHRINCS-L | SHRINCS-B32 |
|:--|:--|:--|:--|
| Aim | small signatures (Bitcoin) | few verification hashes | size and signature count (Lightning) |
| w, l, target sum | 256, 16, 2040 | 4, 64, 140 | 256, 16, 2040 |
| Stateful tree height `hsf` | 141 | 189 | 210 |
| Hypertree `d` × `h'` | 2 × 12 | 2 × 12 | 4 × 8 |
| PORS+FP t, b, k, m_max | 9,245,141, 24, 6, 91 | same | 109,571, 17, 11, 111 |
| Counter, R | 4 bytes, 32 bytes | same | same |

All three sets use SHA-256 with n = 16 bytes, WOTS+C as the one-time scheme and PORS+FP as the few-time scheme
(`CON-pors-fp`). The text says B and L were chosen to support up to 2^20 signatures, citing Kudinov and
Nick.
