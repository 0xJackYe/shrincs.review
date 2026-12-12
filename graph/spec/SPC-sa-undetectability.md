---
id: "SPC-sa-undetectability"
type: "spec-section"
title: "A quadratic quantum bound for multi-target undetectability"
summary: "Kudinov's draft (18 November 2026) bounding single-function multi-target undetectability of tweakable hashes against quantum adversaries by 4q^2/|M|, independent of the number of targets, replacing the linear 12q/sqrt(|M|) bound. For |M| = 2^128 the bound reaches 1 only at q = 2^63, not 2^60.4."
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
    path: "Undetectability.pdf"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/Undetectability.pdf"
links:
  - type: "part-of"
    target: "PIN-R1-sa"
  - type: "depends-on"
    target: "SPC-sa-main"
license: "MIT"
---

# A quadratic quantum bound for multi-target undetectability

`Undetectability.pdf` (Mikhail Kudinov, Blockstream, draft of 18 November 2026; SHA-256 `ef86e199…`).

- **The property.** sm-ud (`CON-sm-ud`): hashes of secret uniform inputs look uniform. SPHINCS+ and SLH-DSA proofs
  use it to replace unrevealed WOTS chain values one position at a time, so its bound is multiplied by the
  Winternitz parameter.
- **Result.** A quantum bound of 4q²/|M|, quadratic in the queries like a Grover-type attack and independent of the
  number of targets. The known bound in the QROM was 12q/√|M|. For |M| = 2^128, the old term reaches 1 at about
  q = 2^60.4 and the new one only at q = 2^63.
- **Method.** Embed both worlds in a family of oracles where each input is planted independently with probability λ.
  Bound the derivative at λ = 0 of the acceptance probability with Zhandry's polynomial method and Markov's
  inequality. A second proof, planting in the adversary's oracle directly, works for any group law on the outputs.
- **Side results.** A reduction choosing between two computable values with one bit of a Boolean function needs one
  query, not two, under XOR, which halves a reduction's query count. Multi-target preimage resistance gets a
  quantum bound of 8(q+1)²/|N| + 4(q+1)²/|M|.
