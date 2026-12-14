---
id: "FND-025022"
type: "finding"
title: "SHRINCS.md custom-shape requirements are vacuously satisfied by the empty structure (L = {}, I = {})"
summary: "In SHRINCS/shrincs-bip SHRINCS.md (L2283-2317) and bip-XXXX.md, custom-shape requirements omit r in I and L != empty, so (L = empty, I = empty) with the empty bijection satisfies every rule while leaving sf_root undefined, unlike SA PDF p. 19."
authors: [80006453]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - role: "Wave 25B SA-Auxiliary-PDFs Lean-1 BIP-Spec Deep Auditor"
      model: "gemini-4-neon-high"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-029272"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2281-2318"
    symbol: "Custom Shapes and Caveats"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2281-L2318"
  - pin: "PIN-R1-bip-pr"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "2281-2318"
    symbol: "Custom Shapes and Caveats"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L2281-L2318"
  - pin: "PIN-R1-sa"
    path: "SHRINCS-Security-Analysis.pdf"
    blob: "3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138"
    symbol: "Section 2.5 Valid structures (p. 19, requiring root in I)"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/SHRINCS-Security-Analysis.pdf"
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/ShrincsSecurity/Scheme/Structure.lean"
    lines: "171-178"
    symbol: "Structure.TreeValid (root_mem : Node.root in S.internal)"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Scheme/Structure.lean#L171-L178"
links:
  - type: "about"
    target: "PIN-R1-bip"
  - type: "about"
    target: "SPC-fxmss-shapes"
  - type: "about"
    target: "SPC-fxmss"
finding_type: "ambiguity"
claim: "In SHRINCS/shrincs-bip SHRINCS.md (commit 4a01ad55, L2283-2318, and rendered bip-XXXX.md at PIN-R1-bip-pr), the Custom Shapes subsection specifies six formal requirements on the leaf set L and internal-node set I (L2293-2298) plus the leaf-selection bijection rule (L2300-2302): |L| <= 2^64, r not in L, (L, I) fixed by (shape, depth), L intersect I empty, every node in I has two children in L union I, every leaf in L has a path in L union I to r = (FXMSS_HEIGHT, 0), and leaf selection bijects [0..|L|-1] onto L while signaling failure outside that range. Every condition is vacuously satisfied by the empty structure (L = empty, I = empty) paired with the empty bijection returning failure on every state_ctr >= 0, because no requirement asserts r in I or L non-empty (and Caveats L2313-2317 explicitly permits depth == 0 for custom shapes). An empty structure has no root node in L union I, leaving sf_root undefined at key generation and contradicting SHRINCS-Security-Analysis.pdf Section 2.5 (p. 19) and sa-lean-1 Structure.TreeValid (Structure.lean L173), which explicitly require root in I (forcing |L| >= 2)."
targets:
  - "SPC-fxmss-shapes"
  - "SPC-fxmss"
  - "PIN-R1-bip"
claimed_severity: "low"
severity_argument: "Fits low severity in policy/severity.yaml: concrete normative omission in the custom-shape well-formedness specification allowing a degenerate empty tree with undefined sf_root without breaking prescribed BXMSS/UXMSS verifiers."
assumptions:
  - "Static inspection of SHRINCS.md (blob 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61) at commit 4a01ad55578d83931ffa4b29f6a8931691725a12, visual inspection of rendered SHRINCS-Security-Analysis.pdf page 19, and static inspection of sa-lean-1 Structure.lean lines 155-195."
evidence: "Line-by-line verification of SHRINCS.md L2281-2318 against all seven stated custom-shape conditions, compared with SHRINCS-Security-Analysis.pdf p. 19 (visually inspected PNG) and sa-lean-1 Structure.lean L171-178."
finder_confidence: 0.99
prior_art: "Checked upstream/main findings/, graveyard/, and open PRs on PIN-R1-bip and Custom Shapes. Distinct from FND-000256/FND-000561 (shrincs_keygen key-form conflict), FND-000443 (hypertree pruning), FND-000851 (2^32 vs 2^64 index cap), FND-003329 (per-keypair leaf selection vs pure (shape, depth)), and FND-022787 (SA PDF omitting |A| <= 2^64). Zero prior findings report that SHRINCS.md L2293-2302 omits r in I / L != empty and admits the empty structure (L = empty, I = empty)."
---

## What the text says

In `SHRINCS.md` lines 2283–2306 (and `bip-XXXX.md`), Custom Shapes defines a tree via leaf set `L`, internal nodes `I` connecting root `r = (FXMSS_HEIGHT, 0)` to `L`, six set rules (lines 2293–2298), and a bijection `[0 ... |L|-1] -> L` (lines 2300–2302). Lines 2313–2317 ban depth-zero BXMSS/UXMSS trees while allowing `depth == 0` for custom shapes.

## The issue

None of the seven normative conditions in lines 2293–2302 requires `r` to belong to `I` or requires `L` to be non-empty. Consequently, the empty structure `(L = empty, I = empty)` paired with the empty bijection (which returns failure for every `state_ctr >= 0`) satisfies every requirement vacuously: `|L| = 0 <= 2^64`, `r not in L`, `L` and `I` are disjoint and fixed by `(shape, depth)`, and the universal quantifiers over nodes in `I` and leaves in `L` hold trivially. Yet when `r` is in neither `L` nor `I`, the FXMSS root `sf_root` is undefined.

## Does it matter

Yes. Custom-shape designers and formal verifiers checking conformance strictly against lines 2293–2302 admit a degenerate empty structure with no root node and undefined `sf_root`, diverging from `SHRINCS-Security-Analysis.pdf` (page 19) and `Structure.TreeValid` (which require `r in I`, forcing `|L| >= 2`).

## What would fix it

Add an explicit bullet to lines 2293–2298 requiring `r in I` (which, together with `r not in L`, `L intersect I = empty`, and two-child closure on `I`, guarantees `|L| >= 2` and a well-defined `sf_root`).

## Words I introduce

None. All identifiers (`L`, `I`, `r`, `FXMSS_HEIGHT`, `shape`, `depth`, `state_ctr`, `sf_root`) come directly from `SHRINCS.md`.

## Technical details

*Attribution:* Paraphrases `SHRINCS/shrincs-bip` (`4a01ad55578d83931ffa4b29f6a8931691725a12`, `SHRINCS.md`, `CC0-1.0 OR MIT`), `SHRINCS/bips` (`7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`, `bip-XXXX.md`, `CC0-1.0 OR MIT`), `SHRINCS/Security-Analysis` (`1507370cb408d53e527c4411de88079adf7f2972`, `SHRINCS-Security-Analysis.pdf`, `CC-BY-4.0`), and `kevaundray/SHRINCS-Security-Analysis` (`70b8733c0252f4f1df34dd5baac0a09eeeb37034`, `Structure.lean`, `CC-BY-4.0`) with zero verbatim blockquotes and without implying author endorsement.

*Subagent verification note:* A research subagent (`gemini-4-neon-high`) flagged the empty-structure vacuity in `SHRINCS.md` lines 2283–2303. We independently read `SHRINCS.md` lines 2280–2325, visually inspected rendered page 19 of `SHRINCS-Security-Analysis.pdf`, read `Structure.lean` lines 155–195, and checked `upstream/main` and open PRs for strict non-overlap.

### Condition-by-condition check for `(L = empty, I = empty)`

| `SHRINCS.md` rule | Status on `L = empty, I = empty` | Reason |
| --- | --- | --- |
| `L2286`: `I` = internal nodes connecting `r` to leaves in `L` | Satisfied | No leaves exist in `L`, so `I = empty` |
| `L2293`: `|L| <= 2^64` | Satisfied | `0 <= 2^64` |
| `L2294`: `r not in L` | Satisfied | `r not in empty` |
| `L2295`: `(L, I)` fixed by `(shape, depth)` | Satisfied | Constant `(empty, empty)` is deterministic |
| `L2296`: `L` and `I` disjoint | Satisfied | `empty intersect empty = empty` |
| `L2297`: every node in `I` has two children in `L union I` | Vacuously satisfied | Universal quantification over `I = empty` |
| `L2298`: every leaf in `L` has a path in `L union I` to `r` | Vacuously satisfied | Universal quantification over `L = empty` |
| `L2300-2302`: bijection `[0..|L|-1] -> L`, failure outside | Vacuously satisfied | `[0..-1]` is empty; empty map returns failure for all `state_ctr >= 0` |
| `L2313-2317`: Caveats on depth 0 | Does not exclude it | Only BXMSS/UXMSS depth-0 trees are rejected; custom shapes allow `depth == 0` |

### Contrast with security analysis and Lean formalization

- Rendered page 19 of `SHRINCS-Security-Analysis.pdf` (Section 2.5, Valid structures) explicitly requires that the root `(0, 0)` lies in `I`, and defines `treeNode(z, i)` as returning bottom (`perp`) whenever `(h_sf - z, i)` is in neither `A` nor `I`—confirming that without `r in I`, key generation cannot define `sf_root`.
- `sa-lean-1` (`lean/ShrincsSecurity/Scheme/Structure.lean` L171–177) explicitly includes `root_mem : Node.root in S.internal` as a mandatory field of `Structure.TreeValid`. Adding `r in I` to `SHRINCS.md` L2293–2298 closes the vacuity cleanly and aligns all three documents.
