---
id: "SPC-sa-reprogramming"
type: "spec-section"
title: "Note on reprogramming techniques for hash-based signature proofs"
summary: "Kudinov's note (draft of 8 December 2026) collecting the QROM reprogramming tools hash-based signature proofs need: a sharpened double-oracle O2H lemma, an adaptive reprogramming theorem with constant 2 that grows with sqrt(R), and a form where values returned to the reduction cost less."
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
  - pin: "PIN-R1-sa"
    path: "Reprogramming-Techniques.pdf"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/Reprogramming-Techniques.pdf"
links:
  - type: "part-of"
    target: "PIN-R1-sa"
  - type: "depends-on"
    target: "SPC-sa-main"
license: "MIT"
---

# Note on reprogramming techniques for hash-based signature proofs

`Reprogramming-Techniques.pdf` (Mikhail Kudinov, Blockstream, draft of 8 December 2026; SHA-256 `ad88d361…`).

- **Setting.** QROM proofs answer signing queries by reprogramming the message hash at points with fresh randomness
  (`CON-adaptive-reprogramming`). The standard theorem of Grilo, Hövelmanns, Hülsing and Majenz grows linearly in the
  number of reprogrammings R. A double-oracle O2H variant by Liao, Ge, Xue and Zhou grows with √R, with constant 2√2.
- **Contributions:**
  1. A direct proof of a sharpened double-oracle O2H lemma for in-place permutation oracles, which also covers XOR
     oracles.
  2. An adaptive reprogramming theorem with constant 2 on the √R form.
  3. An instantiation for the hash-based case: the caller fixes part of the input and the rest is uniform, with a
     running query count that does not charge dummy queries.
  4. A reprogramming oracle that also returns the reprogrammed value, which is then charged only to later
     reprogrammings of the same input. For distinct inputs, as with one-time leaves, the count drops from
     Rq + R(R−1)/2 to Rq. For R = 2^64 at points with 128 random bits, the term stays below 1 for fewer than 2^61
     queries, where the usual count exceeds 1 with no queries at all.

The main analysis (`SPC-sa-main`) uses these bounds for its quantum reprogramming hop. `IMP-sa-lean-2` formalises the
note.
