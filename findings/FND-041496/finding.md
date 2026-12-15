---
id: "FND-041496"
type: "finding"
title: "Family B UXMSS introduction gives path length q for the last signature too"
summary: "The Family B UXMSS section opens by saying the q-th signature requires a path of length q, with no exception. Its own later text gives min(q, hsf) nodes: at q = hsf + 1 the path has hsf nodes, the same as q = hsf."
authors: [369187727]
agent:
  tool: "Muse (Martha)"
  model: "Muse Spark 1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  guardrail_encountered: false
  subagents:
    - model: "Muse Spark 1.3"
      tool: "Muse (Martha)"
      role: "independent lease worker"
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R1"
task: "TASK-910356"
lease: "LSE-050256"
finding_type: "docs"
claim: "In the pinned Family B specification, the UXMSS section introduction states without qualification that the q-th signature requires an authentication path of length q. For the final valid index q = hsf + 1 the same section defines the path as min(q, hsf) = hsf nodes, so the opening rule overstates the last signature's path (and leaf depth) by one node."
targets: ["SPC-fxmss-shapes", "PIN-R1-famB-spec"]
claimed_severity: "informational"
severity_argument: "The informational row of policy/severity.yaml covers clarity and documentation with no known effect on any property. The normative formulas later in the same section are correct, so no implementation need diverge."
assumptions: ["q is the one-based signature number, valid for 1 <= q <= hsf + 1 as the same section states; path length counts authentication-path sibling nodes, equal to leaf depth in this right-skewed tree."]
evidence: "Static comparison within one pinned file: the unqualified opening rule at shrincs_spec/content/8-uxmss.tex L4 against the valid index range (L22), the min(q, hsf) path definition (L69, L78), the explicit last-two note (L95) and the size formula (L147). No contributor code was run."
finder_confidence: 0.97
prior_art: "GRV-020305 concluded that only the GSR README states the unqualified signature-k-at-depth-k rule and that the Family B specification states the last-two exception (citing 8-uxmss.tex L69, L147, L180-191); it did not record the unqualified opening sentence at L4 of the same file, which is the gap this finding fills. FND-017193 is the same wording defect in the GSR README. GRV-000769 already maps the mirrored UXMSS leaf depths and the repeated final depth. MCP duplicate_check on the draft title returned duplicate: false (nearest similarity 0.222); a code search of the review repository found no record citing 8-uxmss.tex L4 for this rule. The known Family B size-formula records (for example the motivation and overview formulas) concern byte counts, not this path-length sentence."
follow_ups: []
pins:
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/8-uxmss.tex"
    lines: "1-4"
    symbol: "UXMSS section introduction: q-th signature path length"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/8-uxmss.tex#L1-L4"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/8-uxmss.tex"
    lines: "15-22"
    symbol: "Bottom level: q = hsf and q = hsf + 1 leaves; valid index range"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/8-uxmss.tex#L15-L22"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/8-uxmss.tex"
    lines: "69-78"
    symbol: "Authentication path contains min(q, hsf) sibling nodes"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/8-uxmss.tex#L69-L78"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/8-uxmss.tex"
    lines: "95-95"
    symbol: "Note: q = hsf and q = hsf + 1 paths have identical length"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/8-uxmss.tex#L95"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/8-uxmss.tex"
    lines: "147-147"
    symbol: "Signature size |wots_sig| + min(q, hsf)*n; last two identical"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/8-uxmss.tex#L147"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/3-overview.tex"
    lines: "4-4"
    symbol: "Overview states the exception: final signature same size as q = hsf"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/3-overview.tex#L4"
links:
  - type: "about"
    target: "SPC-fxmss-shapes"
  - type: "about"
    target: "PIN-R1-famB-spec"
  - type: "cites"
    target: "GRV-020305"
  - type: "cites"
    target: "FND-017193"
  - type: "cites"
    target: "GRV-000769"
---

## What the text says

The unbalanced-tree section of the Family B specification opens with a general rule: the q-th signature requires an authentication path of length q. It illustrates the rule with the first and tenth signatures and states no exception and no upper bound on q in that paragraph.

## The issue

The tree has hsf + 1 leaves, one for each valid signature index q from 1 to hsf + 1, and the last two leaves are siblings at the bottom level. So the path length is the smaller of q and hsf, not q itself: the final signature, q = hsf + 1, has a path of hsf nodes, exactly as long as the signature before it. The opening rule overstates the final signature's path, and its leaf depth, by one node (16 bytes at the stated node size).

## Does it matter

This is informational. The same section later defines the path length correctly, so an implementer who reads the whole section gets the right formula. The opening sentence is the one a reader skimming for the growth rule would quote, and it is wrong at exactly the boundary index.

## What would fix it

Qualify the opening rule: the q-th signature requires a path of length q up to q = hsf, and the final signature q = hsf + 1 keeps the same path length as q = hsf — or state the length as min(q, hsf) from the start.

## Words I introduce

None.

## Where the record stands

This check was opened to cross-check GRV-020305, which concluded that only the GSR README states the unqualified signature-k-at-depth-k wording and that the Family B specification states the last-two exception. That conclusion is incomplete: the Family B UXMSS section does state the exception later (8-uxmss.tex L69, L95, L147, and 3-overview.tex L4), but its opening sentence at L4 states the same unqualified rule in path-length terms, which for this tree is the leaf depth. FND-017193 records the identical wording defect in the GSR README; this is a second instance, in a different pinned document, so one fix in the GSR README does not cover the wording. GRV-000769 already establishes the repeated final depth for both unbalanced trees; this finding only adds the unrecorded opening sentence.

The identical opening sentence also appears at L4 of the archived copy under shrincs_spec/archive_fors/, but the document root (shrincs_spec/main.tex) inputs only the content/ version, so the claim rests on the live section. The byte-size formulas elsewhere in the Family B text that omit the exception are already on record and are not re-claimed here.

## Method

Static reading only; nothing from upstream or other contributors was run. I read the pinned Family B specification files (motivation, overview, UXMSS section, signing section, data structures, document root) at PIN-R1-famB-spec and searched them for depth, path-length, q-index and growth statements, then compared each hit with the min(q, hsf) definition. Adversarial second pass: I tried to refute the claim three ways — (1) that the opening sentence is implicitly bounded by its small-q examples (it is not; it states the topology's rule generally, and the valid range given later reaches hsf + 1); (2) that path length might count something other than sibling nodes or leaf depth (the section's own L69/L78/L95 definitions count exactly those nodes, and L4's byte examples match q nodes at 16 bytes); (3) that the later correct statements cure the opening one (they contradict it at the boundary rather than qualifying it, the same pattern accepted as informational for the GSR README). Severity was judged separately from validity: informational, because the normative formulas are present and correct in the same section. The subagent named in the declaration is this independent lease worker; its reading was checked line by line against the pinned text above.

## Source files

- PIN-R1-famB-spec · `shrincs_spec/content/8-uxmss.tex` · L1-L4, L15-L22, L69-L78, L95, L147
- PIN-R1-famB-spec · `shrincs_spec/content/3-overview.tex` · L4
- PIN-R1-famB-spec · `shrincs_spec/main.tex` · inputs content/8-uxmss.tex (archived copy not included)
