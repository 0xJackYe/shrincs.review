---
id: "FND-023628"
type: "finding"
title: "Table 6 uses loose 2q SM-TCR and S-TCR(+C) bounds despite Theorem E.1, losing 0.34-0.59 classical bits"
summary: "In SHRINCS-Security-Analysis.pdf Table 6 (p. 77), SM-TCR and S-TCR(+C) (misnamed vs S-TCR(Prop)) use loose (2q+1)/|N|+2q/|P| and 32(q+1)^2/|N|+4q/sqrt(|P|) bounds even though SM-TCR is Theorem E.1's T_2=T_3=empty case ((q+1)/|N|+q/|P| and 8(q+1)^2/|N|+2q/sqrt(|P|))."
authors: [80006453]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - role: "Direct Mathematical Auditor SA-PDF"
      model: "gemini-4-neon-high"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-027568"
pins:
  - pin: "PIN-R1-sa"
    path: "SHRINCS-Security-Analysis.pdf"
    blob: "3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138"
    symbol: "Definitions 4.4, 4.7-4.8 (pp. 35-37), Table 5-6 (pp. 76-77), Claims 6.1-6.2 (pp. 81-83), Appendix E Theorem E.1 (pp. 115-116)"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/SHRINCS-Security-Analysis.pdf"
links:
  - type: "about"
    target: "PIN-R1-sa"
  - type: "about"
    target: "SPC-sa-main"
finding_type: "math"
claim: "In SHRINCS-Security-Analysis.pdf (PIN-R1-sa), Table 6 (p. 77) instantiates the SM-TCR and S-TCR(Prop) rows (also inconsistently labeled 'S-TCR(+C)' in Table 6 vs 'S-TCR(Prop)' in Definition 4.8 and Theorems 4.1-4.2) with the loose [HK22]/[HKRY23] bounds (2q + 1)/|N| + 2q/|P| classically and 32(q + 1)^2/|N| + 4q/sqrt(|P|) quantumly (attributed via footnote dagger to 2q-query ZeroDist adversaries). However, SM-TCR (Definition 4.4) is strictly the T_2 = T_3 = empty special case of SM-TCR-EXCL (Definition 4.7), and S-TCR(Prop) (Definition 4.8) admits the identical hidden-slice search reduction because every winning pair requires m* != m_j. Therefore the paper's own Theorem E.1 (Appendix E, pp. 115-116) directly supplies the strictly tighter bounds (q + 1)/|N| + q/|P| classically (2x tighter) and 8(q + 1)^2/|N| + 2q/sqrt(|P|) quantumly (4x tighter quadratic term, 2x tighter |P| term). Using Theorem E.1 reduces the classical slope from 38 to 30 on the stateful path (+0.34 bits, 122.75 -> 123.09), 54 to 38 on the stateless path (+0.51 bits), and 90 to 68 on the full scheme (+0.40 bits); combined with Claim 4.4's unrelaxed w - 2 = 14 SM-UD summands, classical security increases to 123.19 (+0.44 bits, (28*xi + 10445)/2^128), 122.82 (+0.59 bits, (36*xi + 71277)/2^128), and 121.99 (+0.52 bits, (64*xi + 81723)/2^128), and cuts the undoubled stateful quantum quadratic coefficient by 45.3% (212 -> 116) and linear |P| coefficient by 44.4% (18 -> 10)."
targets: ["PIN-R1-sa", "SPC-sa-main"]
claimed_severity: "low"
severity_argument: "Matches low severity in policy/severity.yaml: the printed Table 6 and Section 6 bounds remain sound upper bounds, so security is underestimated rather than overstated; however, the paper overlooks its own proved Theorem E.1 right below those rows in the same table, needlessly forfeiting 0.34-0.59 classical bits and 45% of stateful quantum quadratic slack, alongside the S-TCR(+C) vs S-TCR(Prop) label discrepancy."
assumptions:
  - "Evaluated statically against SHRINCS-Security-Analysis.pdf (SHA-256 3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138) at PIN-R1-sa (commit 1507370cb408d53e527c4411de88079adf7f2972)."
  - "No upstream code or Lean proofs were executed; all classical and quantum slope/constant calculations were independently verified in clean-room Python."
  - "PIN-R1-sa is licensed CC-BY-4.0, so all descriptions paraphrase the text without verbatim upstream quotations."
evidence: "Direct inspection of SHRINCS-Security-Analysis.pdf Table 5 (p. 76), Table 6 and footnote dagger (p. 77), Section 6.6 Claims 6.1-6.2 (pp. 81-83), and Appendix E Theorem E.1 (pp. 115-116), plus clean-room Python verification and independent corroboration in PIN-R1-sa-lean-1 DEVIATIONS.md \u00a74.7 and \u00a77.3 item 15."
finder_confidence: 0.99
prior_art: "Checked upstream/main findings/, graveyard/, and open PRs referencing Table 6, Theorem E.1, SM-TCR, and S-TCR(+C). FND-000422 tightens Convention M using separate FXMSS collection budgets; FND-001841 derives alternative quadratic collection bounds; FND-001426 and FND-005962 address SM-DSPR. None reports that Table 6's SM-TCR and S-TCR(+C) rows ignore the paper's own Theorem E.1 or the S-TCR(+C) naming inconsistency."
---

## What the text says

In Section 6.2 of the security analysis (Table 6, page 77), the `SM-TCR` and `S-TCR(+C)` rows instantiate generic bounds `(2q + 1) / |N| + 2q / |P|` classically and `32(q + 1)^2 / |N| + 4q / sqrt(|P|)` quantumly, citing footnote dagger's `2q`-query `ZeroDist` reductions from prior work. Four rows below in the same table, `SM-TCR-EXCL` uses the paper's own Theorem E.1 (pages 115–116): `(q + 1) / |N| + q / |P|` classically and `8(q + 1)^2 / |N| + 2q / sqrt(|P|)` quantumly.

## The issue

`SM-TCR` (Definition 4.4) is strictly the `T_2 = T_3 = empty` special case of `SM-TCR-EXCL` (Definition 4.7), and `S-TCR(Prop)` (Definition 4.8) admits the identical Theorem E.1 proof because winning requires `m* != m_j`. Table 6 nevertheless quotes looser bounds by factors of `2x` (classical) and `4x` quadratic / `2x` linear (quantum), and also labels `S-TCR(Prop)` inconsistently as `S-TCR(+C)`.

## Does it matter

For tightness and consistency, yes. Although the printed bounds remain sound upper bounds, applying the paper's own Theorem E.1 tightens classical security by `0.34–0.51` bits alone (`0.44–0.59` bits alongside Claim 4.4's unrelaxed `w - 2` terms) and reduces stateful undoubled quantum quadratic coefficients by `45.3%` (`212 -> 116`).

## What would fix it

Instantiate Table 6's `SM-TCR` and `S-TCR(Prop)` rows from Theorem E.1 (`(q + 1) / |N| + q / |P|` and `8(q + 1)^2 / |N| + 2q / sqrt(|P|)`) and align Table 6's `S-TCR(+C)` label with `S-TCR(Prop)`.

## Words I introduce

None. All symbols (`SM-TCR`, `SM-TCR-EXCL`, `S-TCR(Prop)`, `T_2`, `T_3`, `w`, `xi`) come directly from the paper.

## Technical details

### 1. Direct Subsumption by Theorem E.1 (`SHRINCS-Security-Analysis.pdf` pp. 35–37, 77, 115–116)

- In Definition 4.7 (p. 36, restated p. 115), `SM-TCR-EXCL` partitions tweak space `T = T_1 u T_2 u T_3` with bijection `omega : T_2 -> T_3`. Setting `T_2 = T_3 = empty` (`T_1 = T`) yields the exact `SM-TCR` experiment (Definition 4.4): each tweak may be queried at most once, and a valid win requires `T* = T_j`, `Th(P, T_j, m_j) = Th(P, T_j, m*)`, and `m* != m_j`.
- Theorem E.1 (p. 116) proves for `SM-TCR-EXCL` (and therefore identically for `SM-TCR`, and likewise for `S-TCR(Prop)` where each target carries a unique `m_j` and winning requires `m* != m_j`):
  - Classical ROM: `(q + 1) / |N| + q / |P|` (vs Table 6's `(2q + 1) / |N| + 2q / |P|`, `2x` tighter slope).
  - Quantum QROM: `8(q + 1)^2 / |N| + 2q / sqrt(|P|)` (vs Table 6's `32(q + 1)^2 / |N| + 4q / sqrt(|P|)`, `4x` tighter quadratic constant and `2x` tighter `|P|` constant).
- Table 6 (p. 77) also labels the grinding row `S-TCR(+C)`, inconsistent with `S-TCR(Prop)` used in Definition 4.8 and Theorems 4.1–4.2.

### 2. Verified Exact Security Improvements

| Path | Paper Classical (Table 5, p. 76) | Theorem E.1 Alone | Theorem E.1 + Claim 4.4 (`w - 2 = 14`) |
|---|---|---|---|
| Stateful (Thm. 4.2) | `38*xi + 13427` (`122.75` bits) | `30*xi` (`123.09`, `+0.34` bits) | `(28*xi + 10445) / 2^128` (`123.19`, `+0.44` bits) |
| Stateless (Thm. 4.3) | `54*xi + 98687` (`122.23` bits) | `38*xi` (`122.75`, `+0.51` bits) | `(36*xi + 71277) / 2^128` (`122.82`, `+0.59` bits) |
| Full scheme (Thm. 4.1) | `90*xi + 112114` (`121.47` bits) | `68*xi` (`121.91`, `+0.40` bits) | `(64*xi + 81723) / 2^128` (`121.99`, `+0.52` bits) |

- On the stateful quantum bound (Section 6.6, p. 82), replacing `S-TCR(Prop)` and the three `sm-tcr` rows with Theorem E.1 lowers their combined undoubled contribution from `(128 * (q+1)^2 / 2^128, 16 * q / 2^64)` to `(32 * (q+1)^2 / 2^128, 8 * q / 2^64)`, cutting the total undoubled quadratic coefficient from `212` to `116` (`-45.3%`, or `108` with `w - 2`) and the linear `|P|` coefficient from `18` to `10` (`-44.4%`).

### 3. Independent Corroboration & Clean-Room Verification Script

Independently confirmed in `PIN-R1-sa-lean-1` `lean/DEVIATIONS.md` (§4.7 and §7.3 item 15, `Rows.SmTcr.succ_le_viaE1`, `table5_sf_sharp`, `table5_sl_sharp`, `table5_full_sharp`).

```python
import math
sf_slope = 14 + 4 * 2 + 2 + 2 + 2
sf_const = 7 + (sf_slope - 5 - 2) * 497 + 1
sl_slope = 2 + 14 + 8 * 2 + 2 + 2
sl_const = 11 + (sl_slope - 8 - 2) * 2741
assert (sf_slope, sf_const) == (28, 10445)
assert (sl_slope, sl_const) == (36, 71277)
assert (sf_slope + sl_slope, sf_const + sl_const + 1) == (64, 81723)
print(f"sf={128-math.log2(sf_slope):.2f}, sl={128-math.log2(sl_slope):.2f}, full={128-math.log2(64):.2f}")
```

### 4. Provenance

Static inspection of `SHRINCS-Security-Analysis.pdf` (pp. 35–37, 76–77, 81–83, 115–116), clean-room Python verification, and deduplication against `upstream/main` (`findings/`, `graveyard/`, and open PRs) were performed with `antigravity` (`gemini-4-neon-high`).
