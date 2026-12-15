---
id: "COD-rue-puzzle-trees"
type: "code-location"
title: "Rue verifier: Merkle, FORS and hypertree (rue-shrincs)"
summary: "Authentication-path walking, FORS root recovery collected into a list and hashed with one spread sha256, and the hypertree walk over layers."
authors: [3104223, 66475772]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.7"
  guardrail_encountered: false
created: "2026-12-10"
updated: "2026-12-15"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-rue"
    path: "puzzles/shrincs.rue"
    lines: "86-114"
    symbol: "merkle"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/puzzles/shrincs.rue#L86-L114"
  - pin: "PIN-R1-impl-rue"
    path: "puzzles/shrincs.rue"
    lines: "149-179"
    symbol: "fors; hypertree"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/puzzles/shrincs.rue#L149-L179"
  - pin: "PIN-R1-impl-rue"
    path: "puzzles/shrincs.rue"
    lines: "194-197"
    symbol: "stateless: FORS roots, their hash and the hypertree call"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/puzzles/shrincs.rue#L194-L197"
links:
  - type: "part-of"
    target: "IMP-impl-rue"
  - type: "implements"
    target: "SPC-xmss"
  - type: "implements"
    target: "SPC-fors"
  - type: "implements"
    target: "SPC-hypertree"
license: "MIT"
---

# Rue verifier: Merkle, FORS and hypertree (rue-shrincs)

Authentication-path walking, FORS root recovery collected into a list and hashed with one spread sha256, and the hypertree walk over layers.

Location: `puzzles/shrincs.rue` lines 86-114 (`merkle`), 149-179 (`fors`, `hypertree`) and 194-197 (in `stateless`) of `Rigidity/rue-shrincs` at `fd732341` (PIN-R1-impl-rue, the same commit as PIN-R0-impl-rue; BIP window `a5891ec5`; upstream Apache-2.0). `fors` returns the list of tree roots; the caller in `stateless` obtains that list at line 194 and hashes it with one spread `sha256` at line 195, and line 197 starts the hypertree walk. Structural description in our own words from module comments and declarations; correctness is not reviewed and no code is copied. Git blob recomputed from the file at the commit: `puzzles/shrincs.rue` `0127dee53142006fd99ee09e1eae7ad8b3170125`. The pin record lists no paths, so the blobs are not in the pins.
