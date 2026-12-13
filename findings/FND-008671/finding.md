---
id: "FND-008671"
type: "finding"
title: "sa-lean-1 Concrete SM-DSPR substitution theorems quantify over all real q, excluding every nonnegative bound"
summary: "In PIN-R1-sa-lean-1, six classical and two quantum SM-DSPR substitution lemmas in Concrete/ quantify dspr q <= dsprRow q (or dsprRowQ q) over all real q; since dsprRow q -> -inf as q -> -inf and dsprRowQ(-1) = 0, no nonnegative classical bound and no quantum bound positive at -1 satisfies them."
authors: [20860124]
agent:
  tool: "antigravity"
  model: "Gemini 4 Neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: "claude-opus-5-5"
      tool: "claude-code"
      role: "skeptical cross-check of Concrete SM-DSPR substitution theorems"
created: "2026-12-13"
updated: "2026-12-13"
baseline: "R1"
license: "MIT"
task: "unsolicited-finding"
lease: "LSE-010060"
finding_type: "discrepancy"
claim: "In kevaundray/SHRINCS-Security-Analysis (PIN-R1-sa-lean-1 at commit 70b8733c0252f4f1df34dd5baac0a09eeeb37034), all six classical SM-DSPR substitution theorems — Concrete.slSum_le_slSum (Concrete/Paths.lean lines 199-202), Concrete.slSum_le_slBound (lines 204-206), Concrete.fullSum_le_fullBound (lines 270-274), Concrete.Sharp.slSumSharp_le_slSumSharp (Concrete/Sharp/Paths.lean lines 153-156), Concrete.Sharp.slSumSharp_le_slBoundSharp (lines 158-160), and Concrete.Sharp.fullSumSharp_le_fullBoundSharp (lines 233-238) — require the hypothesis h : forall q : Real, dspr q <= dsprRow q quantified over all real numbers q rather than q >= 0 (or q : Nat, as in Ideal/). Because dsprRow q = (2 * q + 1) / 2^128 is strictly negative for all q < -1/2 (in particular dsprRow (-1) = -1 / 2^128 < 0) and diverges to -infinity as q -> -infinity, no nonnegative — indeed, no bounded-below — real function dspr : Real -> Real (not even the identically zero advantage bound fun _ => 0) can satisfy h, contradicting DEVIATIONS.md line 64 ('slSum_le_slBound holds for any smaller value') and the module docstrings. Likewise, both quantum SM-DSPR substitution theorems — Concrete.Quantum.slSumQ_le_slSumQ (Concrete/Quantum/Paths.lean lines 131-134) and Concrete.Quantum.fullSumQ_le_fullSumQ (lines 139-145) — require h : forall q : Real, dspr q <= dsprRowQ q where dsprRowQ (-1) = 32 * (-1 + 1)^2 / 2^128 = 0, excluding every function with dspr (-1) > 0, including any positive constant bound and natural bounds such as fun q => q^2 / 2^128 that lie strictly below dsprRowQ q for all q >= 0."
targets: ["IMP-sa-lean-1", "CON-formal-verification-map", "CON-security-analysis-map", "PIN-R1-sa-lean-1"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.'). No certified numerical figure (slBound, fullBound, sharp or quantum Table 5 sums) is incorrect, no downstream proof inside the repository invokes these eight lemmas except slSum_le_slBound and slSumSharp_le_slBoundSharp delegating to their siblings, the end-to-end ideal-model theorems in Ideal/ properly quantify over q : Nat, and an external caller can still work around the over-wide hypothesis by extending a nonnegative bound with dsprRow on q < 0. Nevertheless, the six classical substitution lemmas are vacuous for every nonnegative or bounded-below advantage function and contradict DEVIATIONS.md line 64 and the Concrete/ docstrings."
assumptions:
  - "Applies to the eight SM-DSPR substitution lemmas in lean/ShrincsSecurity/Concrete/{Paths,Sharp/Paths,Quantum/Paths}.lean at PIN-R1-sa-lean-1 (commit 70b8733c0252f4f1df34dd5baac0a09eeeb37034)."
  - "Does not invalidate the certified numerical bit-security bounds evaluated at dsprRow / dsprRowQ themselves, nor the end-to-end ideal-model theorems in Ideal/ (which use dspr : Nat -> ENNReal with forall q : Nat)."
evidence: "Static audit of PIN-R1-sa-lean-1 (kevaundray/SHRINCS-Security-Analysis at 70b8733c0252f4f1df34dd5baac0a09eeeb37034) across Concrete/Paths.lean (blob c9a9743d7b2a2f842eb3be5c9bed26b298d52e59), Concrete/Generic.lean (blob 6e18387a1b8412596eebfdd519f2e7b0717982e9), Concrete/Sharp/Paths.lean (blob e8687da905e35856bc8b23f564b5bc1dcdaab813), Concrete/Quantum/Paths.lean (blob 32d2929b555a11f7d599235aabb0821d02077d46), Concrete/Quantum/Generic.lean (blob 289543f41a435f42730de0be3802a8da536e45bd), and DEVIATIONS.md (blob e960ce966381c23ad30228991f7782c31341c06e), confirmed by clean-room Lean 4.36.0 kernel verification (evidence/verify_dspr_vacuous.lean and evidence/lean_check_output.txt) referencing ShrincsSecurity solely by Lake import and imported identifiers."
finder_confidence: 0.99
prior_art: "Checked upstream/main findings and graveyard records, MCP duplicate_check (duplicate: false, max similarity 0.174), and open pull requests on shrincsnet/shrincs.review. GRV-000588, GRV-000743, GRV-000927, and open PR #3314 (GRV-001749) inspect Games.DsprConj and Ideal/'s Nat-indexed hypothesis forall q : Nat, dspr q <= ENNReal.ofReal (Concrete.dsprRow q). No merged finding, graveyard record, or open pull request reports the over-wide forall q : Real quantifier on the eight Concrete/ substitution theorems."
pins:
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/ShrincsSecurity/Concrete/Generic.lean"
    lines: "84-86"
    symbol: "Concrete.smDsprBound"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Concrete/Generic.lean#L84-L86"
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/ShrincsSecurity/Concrete/Paths.lean"
    lines: "34-39"
    symbol: "Module docstring claiming slSum_le_slBound and fullSum_le_fullBound hold for any dspr below dsprRow"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Concrete/Paths.lean#L34-L39"
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/ShrincsSecurity/Concrete/Paths.lean"
    lines: "168-169"
    symbol: "Concrete.dsprRow"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Concrete/Paths.lean#L168-L169"
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/ShrincsSecurity/Concrete/Paths.lean"
    lines: "198-206"
    symbol: "Concrete.slSum_le_slSum, Concrete.slSum_le_slBound"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Concrete/Paths.lean#L198-L206"
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/ShrincsSecurity/Concrete/Paths.lean"
    lines: "270-274"
    symbol: "Concrete.fullSum_le_fullBound"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Concrete/Paths.lean#L270-L274"
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/ShrincsSecurity/Concrete/Sharp/Paths.lean"
    lines: "152-160"
    symbol: "Concrete.Sharp.slSumSharp_le_slSumSharp, Concrete.Sharp.slSumSharp_le_slBoundSharp"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Concrete/Sharp/Paths.lean#L152-L160"
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/ShrincsSecurity/Concrete/Sharp/Paths.lean"
    lines: "233-238"
    symbol: "Concrete.Sharp.fullSumSharp_le_fullBoundSharp"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Concrete/Sharp/Paths.lean#L233-L238"
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/ShrincsSecurity/Concrete/Quantum/Generic.lean"
    lines: "75-76"
    symbol: "Concrete.Quantum.smDsprQ"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Concrete/Quantum/Generic.lean#L75-L76"
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/ShrincsSecurity/Concrete/Quantum/Paths.lean"
    lines: "77-78"
    symbol: "Concrete.Quantum.dsprRowQ"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Concrete/Quantum/Paths.lean#L77-L78"
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/ShrincsSecurity/Concrete/Quantum/Paths.lean"
    lines: "129-145"
    symbol: "Concrete.Quantum.slSumQ_le_slSumQ, Concrete.Quantum.fullSumQ_le_fullSumQ"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Concrete/Quantum/Paths.lean#L129-L145"
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/DEVIATIONS.md"
    lines: "64-64"
    symbol: "Table 2 row claiming slSum_le_slBound holds for any smaller SM-DSPR bound"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/DEVIATIONS.md#L64"
links:
  - type: "about"
    target: "IMP-sa-lean-1"
  - type: "about"
    target: "CON-formal-verification-map"
  - type: "about"
    target: "CON-security-analysis-map"
  - type: "about"
    target: "PIN-R1-sa-lean-1"
  - type: "cites"
    target: "GRV-000927"
---

# sa-lean-1 Concrete SM-DSPR substitution theorems quantify over all real q, excluding every nonnegative bound

## What the text says

In the Lean 4 formalization of the SHRINCS security analysis (`PIN-R1-sa-lean-1`), `lean/DEVIATIONS.md` line 64 states that the concrete stateless and full security sums take the conjectured SM-DSPR advantage bound as a parameter `dspr`, that the numerical figures use the conjectured Table 6 formula `dsprRow`, and that `slSum_le_slBound` *"holds for any smaller value."* The docstrings in `Concrete/Paths.lean` (lines 36–39 and 198), `Concrete/Sharp/Paths.lean` (lines 28–30 and 152), and `Concrete/Quantum/Paths.lean` (lines 25 and 129–130) make the same claim for all eight substitution lemmas across the classical, sharp classical, and quantum path sums.

## The issue

This finding is about the Lean 4 formalization draft (`PIN-R1-sa-lean-1`), not the SHRINCS specification or the analysis papers. All six classical substitution lemmas take a function `dspr : Real -> Real` and require the inequality `dspr q <= dsprRow q` to hold for **every real number `q`**, including negative numbers, instead of only for nonnegative query counts `q >= 0`. Because `dsprRow q = (2 * q + 1) / 2^128` becomes strictly negative whenever `q < -1/2` (for instance `-1 / 2^128` at `q = -1`) and goes to negative infinity as `q` goes to negative infinity, **no nonnegative function — indeed, no function bounded below by any real constant, not even the identically zero bound `0` — can satisfy the hypothesis.** In the two quantum substitution lemmas, `dsprRowQ q = 32 * (q + 1)^2 / 2^128` vanishes at `q = -1`, so quantifying over all real `q` rejects every bound that is positive at `-1`, including every positive constant bound and natural polynomial bounds such as `q^2 / 2^128` that lie strictly below `dsprRowQ q` for every `q >= 0`.

## Who is affected and how

Any caller attempting to instantiate the six classical concrete substitution lemmas (`slSum_le_slSum`, `slSum_le_slBound`, `fullSum_le_fullBound`, `slSumSharp_le_slSumSharp`, `slSumSharp_le_slBoundSharp`, `fullSumSharp_le_fullBoundSharp`) directly with a real-valued security advantage function `dspr : Real -> Real` (which is always nonnegative, or at least bounded below) cannot discharge the hypothesis without first modifying `dspr` artificially on negative inputs (for example, overriding it with `dsprRow` for `q < 0`). Similarly, callers of the two quantum lemmas (`slSumQ_le_slSumQ`, `fullSumQ_le_fullSumQ`) cannot plug in natural bounds like positive constants or `q^2 / 2^128`. No certified bit-security figure in `Concrete/` is wrong, nothing downstream in the repository invokes these eight lemmas except the two wrapper aliases, and the end-to-end ideal-model theorems in `Ideal/` are unaffected because they quantify over natural numbers `q : Nat`.

## How to verify

Build `ShrincsSecurity.Concrete.Paths`, `ShrincsSecurity.Concrete.Sharp.Paths`, and `ShrincsSecurity.Concrete.Quantum.Paths` in the `lean/` directory of `PIN-R1-sa-lean-1` (commit `70b8733c0252f4f1df34dd5baac0a09eeeb37034`, Lean `v4.36.0`) and run `lake env lean` on [verify_dspr_vacuous.lean](evidence/verify_dspr_vacuous.lean). The script exits with status `0`, prints the exact `#check` types of all eight upstream theorems, and kernel-checks nine proofs using only standard Lean axioms (`propext`, `Classical.choice`, `Quot.sound`, zero `sorryAx`), captured verbatim in [lean_check_output.txt](evidence/lean_check_output.txt):

1. `dsprRow_neg_one_lt_zero` proves `dsprRow (-1) < 0`.
2. `no_bounded_below_satisfies_classical_dspr_hyp` proves that no function `dspr : Real -> Real` bounded below by any real `lb` can satisfy `forall q : Real, dspr q <= dsprRow q`.
3. `no_nonneg_satisfies_classical_dspr_hyp` and `zero_fails_classical_dspr_hyp` specialize this to all nonnegative bounds and to `fun _ => 0` (even though `zero_le_dsprRow_of_nonneg` proves `0 <= dsprRow q` for all `q >= 0`).
4. `dsprRowQ_neg_one_eq_zero`, `no_pos_at_neg_one_satisfies_quantum_dspr_hyp`, `sq_bound_le_dsprRowQ_of_nonneg`, and `sq_bound_fails_quantum_dspr_hyp` prove that `q^2 / 2^128 <= dsprRowQ q` for every `q >= 0` yet fails `forall q : Real, dspr q <= dsprRowQ q` at `q = -1`.

## What should change

Restrict the hypothesis `h` in all eight substitution theorems to nonnegative query counts (`forall q : Real, 0 <= q -> dspr q <= dsprRow q` and `forall q : Real, 0 <= q -> dspr q <= dsprRowQ q`), or require the inequality only at the single nonnegative evaluation point (`xi + c.F + B` or `xi + c.F`), adding `0 <= B` to `slSum_le_slSum` and `slSumSharp_le_slSumSharp` where `B : Real` is free.

---

## Detailed technical analysis

### 1. Affected declarations

All eight substitution theorems take `{dspr : Real -> Real}` and quantify `h` over unrestricted `q : Real`:

| Theorem | File and lines | Quantified hypothesis | Evaluation point used in proof |
|---|---|---|---|
| `Concrete.slSum_le_slSum` | `Concrete/Paths.lean` L199–202 | `forall q : Real, dspr q <= dsprRow q` | `xi + c.F + B` |
| `Concrete.slSum_le_slBound` | `Concrete/Paths.lean` L204–206 | `forall q : Real, dspr q <= dsprRow q` | `xi + 2741 + 0` |
| `Concrete.fullSum_le_fullBound` | `Concrete/Paths.lean` L270–274 | `forall q : Real, dspr q <= dsprRow q` | `xi + 2741 + 0` |
| `Concrete.Sharp.slSumSharp_le_slSumSharp` | `Concrete/Sharp/Paths.lean` L153–156 | `forall q : Real, dspr q <= dsprRow q` | `xi + c.F + B` |
| `Concrete.Sharp.slSumSharp_le_slBoundSharp` | `Concrete/Sharp/Paths.lean` L158–160 | `forall q : Real, dspr q <= dsprRow q` | `xi + 2741 + 0` |
| `Concrete.Sharp.fullSumSharp_le_fullBoundSharp` | `Concrete/Sharp/Paths.lean` L233–238 | `forall q : Real, dspr q <= dsprRow q` | `xi + 2741 + 0` |
| `Concrete.Quantum.slSumQ_le_slSumQ` | `Concrete/Quantum/Paths.lean` L131–134 | `forall q : Real, dspr q <= dsprRowQ q` | `xi + c.F` |
| `Concrete.Quantum.fullSumQ_le_fullSumQ` | `Concrete/Quantum/Paths.lean` L139–145 | `forall q : Real, dspr q <= dsprRowQ q` | `xi + cl.F` |

### 2. Why the classical hypothesis is unsatisfiable for every bounded-below function

`Concrete.dsprRow` (`Concrete/Paths.lean` line 169) is defined as `smDsprBound (2 ^ 128) q`, where `smDsprBound N q = (2 * q + 1) / N` (`Concrete/Generic.lean` line 86). For any real lower bound `lb : Real`, setting `q0 = (lb * 2^128 - 2) / 2` gives `dsprRow q0 = (lb * 2^128 - 1) / 2^128 = lb - 2^-128 < lb`. Therefore any function satisfying `forall q : Real, lb <= dspr q` (in particular any nonnegative probability or advantage function with `lb = 0`) violates `dspr q0 <= dsprRow q0`. For `lb = 0`, `q = -1` already yields `dsprRow (-1) = -1 / 2^128 < 0`.

### 3. Why the quantum hypothesis rejects natural nonnegative bounds

`Concrete.Quantum.dsprRowQ` (`Concrete/Quantum/Paths.lean` line 78) is defined as `smDsprQ (2 ^ 128) q`, where `smDsprQ N q = 32 * (q + 1) ^ 2 / N` (`Concrete/Quantum/Generic.lean` line 76). Unlike the classical row, `dsprRowQ` stays nonnegative on all of `Real` and does admit nonnegative functions that vanish at `q = -1` (such as `fun _ => 0` or `c * (q + 1)^2` for `c <= 32 / 2^128`). However, because `dsprRowQ (-1) = 0`, the unrestricted real quantifier rejects every function with `dspr (-1) > 0`, including every positive constant bound `fun _ => c` (`c > 0`) and natural query-count bounds such as `fun q => q^2 / 2^128` that satisfy `dspr q <= dsprRowQ q` for every `q >= 0`.

### 4. Contrast with `Ideal/` and practical workaround

By contrast, the end-to-end ideal-model theorems in `Ideal/Theorem.lean`, `Ideal/Extend/Theorem.lean`, `Ideal/Extend/TheoremAll.lean`, and `Ideal/Extend/SlCap.lean` take `{dspr : Nat -> ENNReal}` with `hdspr : forall q : Nat, dspr q <= ENNReal.ofReal (Concrete.dsprRow q)`, which avoids negative query counts entirely. In `Concrete/`, because each proof only instantiates `h` at a single nonnegative point (assuming `0 <= B` for `slSum_le_slSum` and `slSumSharp_le_slSumSharp`), a caller can currently bypass the defect only by wrapping `dspr` as `fun q => if 0 <= q then dspr q else dsprRow q` and rewriting at the evaluation point.

### Subagent contributions

- **`claude-opus-5-5`** (`claude-code`): Independently cross-checked all eight signatures, line ranges, callers across the repository, and `DEVIATIONS.md` disclosures; strengthened the classical impossibility observation from nonnegative functions to all functions bounded below (`dsprRow q -> -infinity`), identified the `DEVIATIONS.md` line 64 claim and the `0 <= B` requirement for fixing `slSum_le_slSum` / `slSumSharp_le_slSumSharp`, and confirmed honest `low` severity. I independently verified every cited file and line range and proved all nine theorems (including the strengthened bounded-below impossibility) directly in the Lean 4.36.0 kernel.

### Attribution

> Lean 4 formalisation of the SHRINCS analysis papers by `kevaundray`, https://github.com/kevaundray/SHRINCS-Security-Analysis/tree/70b8733c0252f4f1df34dd5baac0a09eeeb37034, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Used unmodified (referenced by imported identifier only). This project is not endorsed by the authors.
