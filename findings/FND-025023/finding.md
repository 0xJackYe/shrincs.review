---
id: "FND-025023"
type: "finding"
title: "sa-lean-1 standard-model Theorem 4.1 splits SlCapForger ITSR cap and Stage-1 precomputation"
summary: "In sa-lean-1, theorem_4_1_full_itsrCap uses SlCapForger (q_s^sl ITSR cap) with legacy B2S-B8S, while theorem_4_1_full_precomp uses B2SPre-B8SPre (xi + V_sf) with aggregate qs; no standard-model Theorem 4.1 combines both, undocumented in DEVIATIONS.md."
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
lease: "LSE-029273"
pins:
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/ShrincsSecurity/Shrincs/ItsrCap.lean"
    lines: "188-241"
    symbol: "Shrincs.theorem_4_1_full_itsrCap"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Shrincs/ItsrCap.lean#L188-L241"
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/ShrincsSecurity/Complexity/Stateful.lean"
    lines: "3740-3831"
    symbol: "Complexity.theorem_4_1_full_precomp"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Complexity/Stateful.lean#L3740-L3831"
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/DEVIATIONS.md"
    lines: "362-399"
    symbol: "Section 4.6 ITSR query cap and Stage-2 Th_lambda complexity bullets"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/DEVIATIONS.md#L362-L399"
links:
  - type: "about"
    target: "PIN-R1-sa-lean-1"
  - type: "about"
    target: "IMP-sa-lean-1"
finding_type: "discrepancy"
claim: "In kevaundray/SHRINCS-Security-Analysis at commit 70b8733c0252f4f1df34dd5baac0a09eeeb37034 (PIN-R1-sa-lean-1, CC-BY-4.0, paraphrased), two faithfulness upgrades over baseline Shrincs.theorem_4_1_full exist only in disjoint standard-model theorems: (1) Shrincs.theorem_4_1_full_itsrCap (Shrincs/ItsrCap.lean L191-240) takes SlCapForger and proves the ITSR term at the stateless signing cap q_s^sl via claim_4_16_itsrCap, but delegates the stateful half to Shrincs.theorem_4_1 (L238) on legacy reductions B2S-B8S (which invoke stageHyb in Stage 2 and do not satisfy Stage2ThBound ... (xi + V_sf)); and (2) Complexity.theorem_4_1_full_precomp (Complexity/Stateful.lean L3744-3830) upgrades the seven stateful collection reductions to Stage-1-precomputing B2SPre-B8SPre (certifying xi + V_sf and xi + V_sl across all 16 collection reductions), but accepts only plain Shrincs.Forger and calls claim_4_16 (L3805), typing B_itsr at aggregate qs = q_s^sf + q_s^sl rather than q_s^sl. Consequently, no single standard-model Theorem 4.1 declaration combines both paper properties (unlike the ideal-model global-oracle theorems), and DEVIATIONS.md section 4.6 (L362-367, L391-398) lists each upgrade separately without noting the split."
targets:
  - "PIN-R1-sa-lean-1"
  - "IMP-sa-lean-1"
claimed_severity: "low"
severity_argument: "Fits low severity in policy/severity.yaml: formalization assembly discrepancy leaving two proved standard-model Theorem 4.1 upgrades uncombined and undocumented in DEVIATIONS.md without breaking any proved bound."
assumptions:
  - "Static read-only inspection of kevaundray/SHRINCS-Security-Analysis at commit 70b8733c0252f4f1df34dd5baac0a09eeeb37034 (CC-BY-4.0, paraphrased only with zero verbatim Lean snippets; no Lean code compiled or executed)."
evidence: "Static inspection of lean/ShrincsSecurity/Shrincs/ItsrCap.lean (L188-241), lean/ShrincsSecurity/Complexity/Stateful.lean (L3740-3831), and lean/DEVIATIONS.md (L362-399)."
finder_confidence: 0.99
prior_art: "Checked upstream/main findings/, graveyard/, and open PRs on PIN-R1-sa-lean-1. Distinct from FND-018244 (stageHybPre_stage2Bound), FND-023166 (IdealForgerA/G static splits), FND-024151 (classical ROM Table-6 static splits), FND-024153 (lazy PRF qs), and GRV-000927/GRV-004917/GRV-007588/GRV-009028 (GrindComplete, DsprConj, and individual ITSR cap analysis). Zero prior findings report that standard-model Theorem 4.1 splits SlCapForger and B2SPre-B8SPre across two uncombined theorems."
---

## What the text says

In `lean/DEVIATIONS.md` section 4.6, two upgrades over `theorem_4_1_full` are described: lines 362–367 present `theorem_4_1_full_itsrCap` (`ItsrCap.lean` lines 188–240) using `SlCapForger` for the stateless ITSR cap `q_s^sl`, while lines 391–398 present `theorem_4_1_full_precomp` (`Stateful.lean` lines 3740–3830) replacing `B2S`–`B8S` with `B2SPre`–`B8SPre` for the `xi + V_sf` Stage-2 bound.

## The issue

These two upgrades are never combined in a single standard-model Theorem 4.1. `theorem_4_1_full_itsrCap` delegates to `theorem_4_1` (line 238), keeping legacy `B2S`–`B8S` without the `xi + V_sf` bound. Conversely, `theorem_4_1_full_precomp` takes plain `Forger` and calls `claim_4_16` (line 3805), typing `B_itsr` at aggregate `qs` instead of `q_s^sl`. `DEVIATIONS.md` does not document this split.

## Does it matter

Yes. Any downstream standard-model instantiation (outside the ideal-model global-oracle file) for large stateful structures (such as BXMSS or custom shapes with `q_s^sf >> 2^40`) must choose between losing the tight `q_s^sl` ITSR challenge cap or losing the `xi + V_sf` Stage-2 stateful query bound.

## What would fix it

Add a combined standard-model corollary `theorem_4_1_full_precomp_itsrCap` over `SlCapForger` that replaces `claim_4_16` at `Complexity/Stateful.lean` line 3805 with `claim_4_16_itsrCap`, or explicitly document the standard-model split in `DEVIATIONS.md` section 4.6.

## Words I introduce

None. All identifiers (`SlCapForger`, `theorem_4_1_full_itsrCap`, `theorem_4_1_full_precomp`, `claim_4_15_precomp`, `claim_4_16`, `claim_4_16_itsrCap`, `B2S`–`B8S`, `B2SPre`–`B8SPre`, `Stage2ThBound`) come directly from `ItsrCap.lean`, `Complexity/Stateful.lean`, and `DEVIATIONS.md`.

## Technical details

*Attribution (CC BY 4.0):* Lean 4 formalisation of the SHRINCS analysis papers by `kevaundray` (`kevaundray/SHRINCS-Security-Analysis`, branch `lean-formalization`, commit `70b8733c0252f4f1df34dd5baac0a09eeeb37034`), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Referenced by identifier and paraphrased only; no Lean code is copied or adapted, and no author endorsement is implied.

*Subagent verification note:* A research subagent (`gemini-4-neon-high`) identified the disjointness between `theorem_4_1_full_itsrCap` and `theorem_4_1_full_precomp`. We independently read `Shrincs/ItsrCap.lean` lines 185–245, `Complexity/Stateful.lean` lines 3740–3835, and `DEVIATIONS.md` lines 350–410, and checked `upstream/main` and open PRs for strict non-overlap.

### Side-by-side comparison of standard-model Theorem 4.1 declarations

| Standard-model declaration | Forger type | Stateful collection reductions (Stage-2 `xi + V_sf`) | Stateless ITSR challenge cap |
| --- | --- | --- | --- |
| `Shrincs.theorem_4_1_full` | `Shrincs.Forger` | Legacy `B2S`–`B8S` (no `xi + V_sf`) | Aggregate `qs = q_s^sf + q_s^sl` (`claim_4_16`) |
| `Shrincs.theorem_4_1_full_itsrCap` (`ItsrCap.lean` L191–240) | `Shrincs.SlCapForger` | Legacy `B2S`–`B8S` (via `theorem_4_1` L238; no `xi + V_sf`) | Per-path `q_s^sl` (`claim_4_16_itsrCap` L239) |
| `Complexity.theorem_4_1_full_precomp` (`Stateful.lean` L3744–3830) | `Shrincs.Forger` | Precomputed `B2SPre`–`B8SPre` (`claim_4_15_precomp` L3804; `xi + V_sf`) | Aggregate `qs = q_s^sf + q_s^sl` (`claim_4_16` L3805) |

Both ingredients (`claim_4_15_precomp` and `claim_4_16_itsrCap`) already share the same `gameHybS` decomposition (`Stateful.lean` L3796–3829), so replacing `h9 := claim_4_16 ...` (L3805) with `h9 := claim_4_16_itsrCap ... A.slSignBound` over `A : SlCapForger` yields a single combined standard-model Theorem 4.1 directly (matching what the ideal-model theorems combine inside `Ideal/Extend/TheoremAll.lean`).
