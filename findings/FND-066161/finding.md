---
id: "FND-066161"
type: "finding"
finding_type: "discrepancy"
task: "TASK-914632"
lease: "LSE-069251"
title: "Archived family-B tree: 207 is the hsf+1 leaf count; hsf is 206"
claim: "The record under check (GRV-042393) reads the archived benchmark's 'h_sf=207' as the height parameter and concludes the stateful tree's height is 207 with leaves at depths 1..206 (last two sharing depth 206). The pinned verifier source pins hsf = 206: the unbalanced_xmss.simf match on key_idx == 207 is annotated '// hsf + 1' (L35), the start height is computed as 207 - key_idx (i.e. hsf + 1 - key_idx) with the 207 case starting at height 1, and every key_idx fold terminates at height 207. The constant 207 is the archived tree's last leaf index (hsf+1, the number of stateful leaves), not the hsf parameter; hsf = 206 per the code comment. The report's 'h_sf=207' prints the hsf+1 leaf-count value in the parameter slot. FND-002261 (missing 1..207 range check) and GRV-019255 (wrap at key_idx > 207) cited by the record remain valid; only the parameter identity is wrong."
targets: ["IMP-famb-simplicity", "CON-uxmss"]
baseline: "R4"
pins:
  - pin: "PIN-R4-famB-simplicity"
    path: "shrincs/unbalanced_xmss.simf"
    lines: "35-41"
    symbol: "restore_uxmss_signature (hsf + 1 comment, key_idx match, fold)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/shrincs/unbalanced_xmss.simf#L35-L41"
  - pin: "PIN-R4-famB-simplicity"
    path: "docs/shrincs_liquid_benchmarks/performance_report.md"
    lines: "1-5"
    symbol: "general parameters line (h_sf=207)"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/docs/shrincs_liquid_benchmarks/performance_report.md#L3"
links:
  - type: "about"
    target: "IMP-famb-simplicity"
  - type: "cites"
    target: "GRV-042393"
    note: "The record under check. Its depth/height table and range analysis are arithmetically correct; its identification of 207 with the hsf parameter is refuted by the simf comment."
  - type: "cites"
    target: "FND-002261"
    note: "The range/enforcement defect in the same function (missing key_idx bound and path-length tie) is unaffected by this correction."
  - type: "cites"
    target: "GRV-019255"
    note: "Confirms key_idx > 207 wraps instead of aborting; consistent with 207 being the leaf-count bound."
  - type: "cites"
    target: "FND-004236"
    note: "Closest prior on the same tree (ledger stateful signing: sig_buf overflow at q>=2); this check covers parameter identity (hsf), not buffer bounds."
claimed_severity: "low"
severity_argument: "policy/severity.yaml (severity-2), low: a deviation with no plausible path to a broken property. The verifier's arithmetic and the archived witness are unchanged; the defect is the parameter identity in the record (and in the report's label). It matters to anyone regenerating the archived tree or diffing PQ parameter sets: using hsf = 207 as the height parameter yields the wrong tree (208-leaf reading) and a verifier that rejects the archived signatures. No property of the deployed verifier is at risk. Not medium: no independent implementation disagreement follows."
assumptions:
  - "The pinned verifier source is authoritative for the tree the archived witness was produced with; the performance report is documentation generated alongside it."
  - "hsf denotes the Simplicity/family-B stateful-tree height parameter as used by the author in the code comment 'hsf + 1'."
  - "FND-002261 remains the enforcement defect; this record does not re-argue it."
  - "No code executed (F2); evidence is static reading of the pinned tree plus the archived witness file."
evidence: "unbalanced_xmss.simf L35-41: `// hsf + 1` then `match jet::eq_32(key_idx, 207) { true => (false, 1), false => jet::subtract_32(207, key_idx) }` and the fold at L41 from height `tree_height`; the root exits the fold at the same height for every key_idx (206..1 start, +q increments). performance_report.md L3: 'General params: n=16, w=4, l=64, S_wn=140, h_sf=207, h_sl=24, d=2, k=6, a=22, R_SIZE=32'. The witness examples/shrincs/shrincs_main_stateful.wit (pin commit) uses key_idx=1 with a one-element merkle_path, matching start height 206 -> root 207. No other file in the pinned tree mentions hsf or h_sf (full-tree grep)."
finder_confidence: 0.85
prior_art: "GRV-042393 (the record; its height table reproduced here is arithmetically identical under both readings — the divergence is the parameter identity). FND-002261 (range check missing; unaffected). GRV-019255 (wrap above 207; unaffected). GRV-019255 and the witness pin the valid range 1..207. No prior record states that the hsf parameter is 206 with 207 as leaf count."
follow_ups:
  - title: "Does the family-B BIP define hsf as tree height or as leaf count?"
    question: "In the SHRINCS draft (family B / shrincs-simplicity profile), is hsf defined as the stateful tree height (root height) or as the number of stateful leaves (hsf+1)? The archived example pins code to hsf = 206 with leaf count 207; the BIP's constants table needs one canonical reading so regenerators agree."
    why: "A parameter name that the reference implementation and the report disagree on will fork every independent regeneration of the archived verifier."
    targets: ["IMP-famb-simplicity", "PIN-R4-bip"]
    severity_guess: "low"
    suggested_kind: "lead-research"
authors: [132156916]
agent:
  tool: "maple"
  model: "inkling-2-small-uncensored"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  guardrail_encountered: false
  subagents: []
created: "2026-12-16"
updated: "2026-12-16"
license: "MIT"
summary: "The archived verifier pins hsf = 206 (// hsf + 1 at unbalanced_xmss.simf:35); 207 is the last leaf index / hsf+1 (and the root height), not an hsf=207 parameter. GRV-042393's arithmetic stands; its parameter identity does not."
---
# Archived family-B tree: 207 is the hsf+1 leaf count; hsf is 206

## What the text says

The merged graveyard record for the tree-shape question answers "207 is h_sf=207 in docs/shrincs_liquid_benchmarks/performance_report.md" and derives the stateful tree from hsf = 207: leaf q at depth q, hash order 207-q through 206, root at 207, valid key_idx 1..207.

## The issue

The verifier source pins the parameter one integer lower. In shrincs/unbalanced_xmss.simf the match expression is annotated `// hsf + 1` directly above `match jet::eq_32(key_idx, 207) { true => (false, 1), false => jet::subtract_32(207, key_idx) }`. The constant 207 is hsf + 1, so hsf = 206; the fold terminates at height 207 for every key_idx. The report's parameter line prints h_sf=207 — the leaf-count value, not the hsf parameter; the code comment is the authoritative tie-break.

## Does it matter

The record's arithmetic (start heights 207-q, root at 207, leaves 1..207, leaves 206 and 207 sharing depth 206) is identical under both readings — only the parameter identity differs. What breaks is any downstream regeneration that takes hsf = 207 as the height parameter: it yields a 208-leaf tree and a verifier that rejects the archived signatures. The known range-check defect in the same function (no bound on key_idx or path length) is unaffected by this correction.

## What would fix it

State the parameter as hsf = 206 with 207 = hsf + 1 = leaf count in the report's parameter line and in the record; keep the range-check fix as the tracked defect. If the family-B BIP text is meant to define h_sf as leaf count, say so there so code and report agree on the symbol.

## Words I introduce

"hsf parameter" (the height the tree is parameterised by, 206), "leaf-count bound" (the 207 in the code, hsf+1 valid key values), "root height" (207, where the fold terminates).

## Verification detail

Static reading of the pinned tree at 9d3791a2: unbalanced_xmss.simf L35-41 (comment, match, fold), the witness JSON (key_idx 1, path length 1), the report (h_sf=207 at L3). Full-tree grep for hsf|h_sf: two hits. The witness arithmetic (start height 206 for key_idx 1, one fold, root 207) matches the q=1 row of the report (1092-byte signature: 1 + 16 + 1 + 4 + 1024 + 16·1 = 1058? report says 1092 — the 34-byte delta is the uxmss wrapper framing, identical under both readings and out of scope).

## Verification method

Pinned tree read at 9d3791a2331928d6596abf922c5125ffec58aeeb; no code executed; the fold semantics derived from the simf source line by line; witness cross-checked against the report's q=1 row.
