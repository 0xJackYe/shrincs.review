---
id: "FND-025024"
type: "finding"
title: "SHRINCS-Security-Analysis.pdf Table 4 prints worst-case 2^11.42 stateless verify and omits UXMSS q=256"
summary: "In SHRINCS-Security-Analysis.pdf Table 4 (p. 71), stateless verify prints worst-case 2741 (~2^11.42) unqualified despite p. 27 citing Table 4 for expected cost (~1526.6, ~2^10.58), and UXMSS verify prints 242+q for 1<=q<=255, omitting q=256 (vs 242+min(q,255) on p. 27)."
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
lease: "LSE-029274"
pins:
  - pin: "PIN-R1-sa"
    path: "SHRINCS-Security-Analysis.pdf"
    blob: "3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138"
    symbol: "Section 3 Verification cost (p. 27) and Section 5.2 Table 4 + Lemma 5.1 (p. 71)"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/SHRINCS-Security-Analysis.pdf"
links:
  - type: "about"
    target: "PIN-R1-sa"
  - type: "about"
    target: "SPC-sa-main"
finding_type: "discrepancy"
claim: "In SHRINCS-Security-Analysis.pdf (SHRINCS/Security-Analysis commit 1507370cb408d53e527c4411de88079adf7f2972, SHA-256 3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138, PIN-R1-sa, CC-BY-4.0, visually verified on rendered pages 27 and 71), Table 4 (p. 71) contains two quantitative discrepancies against Section 3 (p. 27) and Lemma 5.1 (p. 71): (1) the stateless verification row prints approx 2^11.42 hash calls with no worst-case qualifier, which equals log2(2741) = 11.4205 — the Lemma 5.1 worst-case upper bound V_sl = k(a+1) + 1 + d(s_max + h' + 1) = 141 + 5*520 = 2741 — even though all other input-dependent rows in Table 4 report expected costs and Section 3 (p. 27) cites Table 4 immediately after stating average stateless verification is roughly half of worst case (exact uniform-digest expected value is 1526.61 tweakable-hash calls, log2 = 10.5761 approx 2^10.58, or 1527.61 approx 2^10.58 including H_msg^sl, a 1.7955x / 0.844-bit overstatement); and (2) the stateful verification row prints 242 + q (UXMSS) with caption 1 <= q <= 255 despite the keygen row on the same table listing L = 256 anchors for UXMSS depth 255, omitting the 256th anchor q = 256 (whose cost is 242 + min(q, 255) = 497 per p. 27 and Lemma 5.1 V_sf = 497, whereas 242 + q gives an impossible 498)."
targets:
  - "PIN-R1-sa"
  - "SPC-sa-main"
claimed_severity: "low"
severity_argument: "Fits low severity in policy/severity.yaml: concrete quantitative discrepancies in a summary performance table contradicting Section 3 (p. 27) and Lemma 5.1 (p. 71) on the same page without invalidating any security proof."
assumptions:
  - "Visually verified on rendered PNGs of SHRINCS-Security-Analysis.pdf pages 27 and 71 (SHA-256 3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138, CC-BY-4.0, paraphrased only with zero verbatim quotes) plus clean-room Python 3 stdlib exact DP arithmetic."
evidence: "Visual inspection of rendered pages 27 and 71 of SHRINCS-Security-Analysis.pdf plus exact clean-room Python 3 stdlib DP over 16^32 uniform digests verifying E[WOTS-TW verify steps] = 267.122905, expected stateless calls = 1526.6145 (log2 = 10.5761) vs worst-case 2741 (log2 = 11.4205), and UXMSS q = 256 cost 497 vs 242 + 256 = 498."
finder_confidence: 0.99
prior_art: "Checked upstream/main findings/, graveyard/, and open PRs on PIN-R1-sa. Distinct from GRV-000040 (which compared tweakable-hash count 242 + d against SHA-256 compressions 254 + d without noting Table 4's missing min(q, 255) / q = 256 omission or worst-case 2^11.42 vs expected 2^10.58 stateless verify). Zero prior findings report either Table 4 discrepancy."
---

## What the text says

In `SHRINCS-Security-Analysis.pdf`, Table 4 (page 71) lists honest hash-call counts for Table 1 parameters, noting `L = 256` anchors for UXMSS depth 255 and expected costs for input-dependent rows. Its stateful verify row prints `242 + q (UXMSS)` with caption `1 <= q <= 255`, while stateless verify prints `~2^{11.42}` without a worst-case label. Section 3 (page 27) gives `242 + min(q, 255)`, computes mean WOTS-TW work (`~267.1`), notes average stateless verify is roughly half the worst case, and cites Table 4.

## The issue

Two Table 4 entries contradict Section 3 (page 27) and Lemma 5.1 (page 71). First, `2^{11.42}` is `log2(2741)`—the worst-case bound `V_sl = 2741`, not the expected `1526.61` tweakable-hash calls (`~2^{10.58}`), overstating expected cost by `1.80x` with no worst-case qualifier. Second, `242 + q` with `1 <= q <= 255` omits the 256th UXMSS anchor (`q = 256`), which costs `497`, whereas `242 + 256 = 498` exceeds `V_sf = 497`.

## Does it matter

Yes. Readers following page 27's citation get an unlabeled worst-case cost `1.80x` above expected stateless verification, plus a UXMSS formula and range omitting the 256th signature and contradicting `V_sf = 497`.

## What would fix it

Change Table 4's UXMSS verify entry to `242 + min(q, 255)` with `1 <= q <= 256`, and replace `2^{11.42}` with expected `2^{10.58}` (or label `2^{11.42}` as worst-case and update page 27).

## Words I introduce

None. All parameter symbols (`V_sf`, `V_sl`, `L`, `q`, `k`, `a`, `d`, `h'`, `s_max`) come directly from `SHRINCS-Security-Analysis.pdf`.

## Technical details

*Attribution (CC BY 4.0):* SHRINCS security-analysis research drafts (`SHRINCS/Security-Analysis` at commit `1507370cb408d53e527c4411de88079adf7f2972`, `SHRINCS-Security-Analysis.pdf`, SHA-256 `3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138`), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Referenced by hash and paraphrased only with zero verbatim quotes and without implying author endorsement.

*Subagent & visual verification note:* A research subagent (`gemini-4-neon-high`) flagged both Table 4 discrepancies. We independently rendered pages 27 and 71 of `SHRINCS-Security-Analysis.pdf` to PNG via `pdftoppm` and visually inspected both pages, confirming the exact printed cells (`242 + q (UXMSS)`, caption `1 <= q <= 255`, `L = 256 WOTS+C instances`, `≈ 2^{11.42}`, Lemma 5.1 `V_sf = 497` and `V_sl`, and page 27's `242 + min(q, 255)` and average-cost cross-reference to Table 4), and verified all arithmetic in clean-room Python 3 stdlib.

### Clean-room arithmetic at Table 1 parameters (`w = 16`, `l_1 = 32`, `l_2 = 3`, `d = 5`, `h' = 9`, `k = 10`, `a = 13`)

1. **Stateless verification expected vs. worst-case cost:**
   - Exact dynamic programming over all `16^{32}` uniform 128-bit digests gives `E[WOTS-TW verify steps] = 32 * 7.5 + 3 * (15 - 5.9590317730986015) = 240 + 27.122904680704195 = 267.1229046807042` (matching page 27's `267.1`).
   - Expected tweakable-hash calls: `k(a + 1) + 1 + d(E[steps] + h' + 1) = 10 * 14 + 1 + 5 * (267.1229046807042 + 10) = 141 + 1385.614523403521 = 1526.614523403521` (`log2 = 10.5761 ≈ 2^{10.58}`). Including `1` `H_msg^sl` call gives `1527.6145` (`log2 = 10.5771 ≈ 2^{10.58}`).
   - Worst-case Lemma 5.1 bound (`s_max = 510`, attained only for all-zero digest at all 5 layers): `V_sl = 141 + 5 * (510 + 10) = 2741` (`log2 = 11.4205 ≈ 2^{11.42}`), which is `1.7955x` (`0.844` bits) larger than expected cost.
2. **UXMSS depth-255 256th anchor (`q = 256`):**
   - Table 4's own keygen row states `L = 256` WOTS+C instances for UXMSS depth 255 (`1 <= q <= 256`), with anchors `q = 255` and `q = 256` both at depth `delta* = 255`.
   - Page 27 and Lemma 5.1 give `242 + delta* = 242 + min(q, 255) <= V_sf = 497`, whereas Table 4 prints `242 + q` and `1 <= q <= 255`, excluding `q = 256` and giving `242 + 256 = 498 > V_sf` if evaluated at the final anchor.
