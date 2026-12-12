---
id: "CON-pors-fp"
type: "concept"
title: "PORS+FP (few-time signature with forced pruning)"
summary: "A few-time signature over one Merkle tree of t leaves: the message picks k distinct leaves, the Octopus algorithm returns the smallest shared authentication set, and the signer grinds a counter until that set has at most m_max nodes, which fixes the signature size. Family B uses it in place of FORS."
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
  - url: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex"
    accessed: "2026-12-12"
links:
  - type: "explains"
    target: "SPC-famb-spec-params"
  - type: "cites"
    target: "CON-fors"
    note: "the few-time scheme it replaces"
license: "MIT"
---

# PORS+FP (few-time signature with forced pruning)

**PORS** (PRNG to Obtain a Random Subset) signs with one Merkle tree over `t` secret leaves, where FORS uses `k`
separate trees. The message and randomness `R` are hashed and expanded into `k` distinct leaf indices. The signature
reveals those `k` leaves.

**Octopus** computes the minimal set of authentication nodes that proves all `k` leaves together. Paths that share
upper nodes are sent once, so the proof is shorter than `k` separate paths. Its size still depends on where the leaves
fall.

**Forced pruning (FP).** The signer grinds a counter in the randomness until the Octopus set has at most `m_max` nodes.
That bounds the signature at a fixed maximum size, for extra signing work.

**In family B** (`CON-shrincs-family-b`, `SPC-famb-spec-params`) the parameters are:

| Set | t | k | m_max |
|:--|:--|:--|:--|
| SHRINCS-B and SHRINCS-L | 9,245,141 | 6 | 91 |
| SHRINCS-B32 | 109,571 | 11 | 111 |

The PORS public key is a tweakable hash of the tree root, which the hypertree then signs.
**Contrast:** the BIP family keeps FORS (`CON-fors`).
