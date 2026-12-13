/-
Clean-room verification script (MIT) for PIN-R1-sa-lean-1.
References ShrincsSecurity solely by Lake import and imported identifiers.

Demonstrates in the Lean 4.36.0 kernel that:
1. `Concrete.dsprRow (-1) = -1 / 2^128 < 0` and `dsprRow q → -∞` as `q → -∞`, so NO
   nonnegative (in fact, NO bounded-below) function `dspr : ℝ → ℝ` — not even `fun _ => 0` —
   can satisfy `∀ q : ℝ, dspr q ≤ dsprRow q` required by all six classical SM-DSPR
   substitution theorems:
     - `Concrete.slSum_le_slSum`
     - `Concrete.slSum_le_slBound`
     - `Concrete.fullSum_le_fullBound`
     - `Concrete.Sharp.slSumSharp_le_slSumSharp`
     - `Concrete.Sharp.slSumSharp_le_slBoundSharp`
     - `Concrete.Sharp.fullSumSharp_le_fullBoundSharp`
2. `Concrete.Quantum.dsprRowQ (-1) = 0`, so NO function `dspr : ℝ → ℝ` with `dspr (-1) > 0`
   (including every positive constant bound and `fun q => q^2 / 2^128`, which is
   `≤ dsprRowQ q` for every `q ≥ 0`) can satisfy `∀ q : ℝ, dspr q ≤ dsprRowQ q`
   required by both quantum SM-DSPR substitution theorems:
     - `Concrete.Quantum.slSumQ_le_slSumQ`
     - `Concrete.Quantum.fullSumQ_le_fullSumQ`
-/
import ShrincsSecurity.Concrete.Paths
import ShrincsSecurity.Concrete.Sharp.Paths
import ShrincsSecurity.Concrete.Quantum.Paths

open ShrincsSecurity.Concrete ShrincsSecurity.Concrete.Sharp ShrincsSecurity.Concrete.Quantum

namespace VerifyDsprVacuous

/-- `dsprRow (-1) = -1 / 2^128 < 0`. -/
theorem dsprRow_neg_one_lt_zero : dsprRow (-1) < 0 := by
  unfold dsprRow smDsprBound
  norm_num

private theorem linear_div_lt (lb d : ℝ) (hd : 0 < d) :
    (2 * ((lb * d - 2) / 2) + 1) / d < lb := by
  have hnum : 2 * ((lb * d - 2) / 2) + 1 = lb * d - 1 := by ring
  rw [hnum, div_lt_iff₀ hd]
  linarith

private theorem no_lb_aux (dspr : ℝ → ℝ) (lb d : ℝ) (hd : 0 < d)
    (hlb : ∀ q : ℝ, lb ≤ dspr q) (h : ∀ q : ℝ, dspr q ≤ (2 * q + 1) / d) : False := by
  have h1 := hlb ((lb * d - 2) / 2)
  have h2 := h ((lb * d - 2) / 2)
  have h3 := linear_div_lt lb d hd
  linarith

/-- No bounded-below `dspr : ℝ → ℝ` satisfies `∀ q : ℝ, dspr q ≤ dsprRow q`. -/
theorem no_bounded_below_satisfies_classical_dspr_hyp (dspr : ℝ → ℝ) (lb : ℝ)
    (hlb : ∀ q : ℝ, lb ≤ dspr q) : ¬ (∀ q : ℝ, dspr q ≤ dsprRow q) := by
  intro h
  exact no_lb_aux dspr lb ((2 : ℝ) ^ 128) (by positivity) hlb (fun q => by
    have hq := h q
    unfold dsprRow smDsprBound at hq
    exact hq)

/-- In particular, no nonnegative `dspr : ℝ → ℝ` satisfies `∀ q : ℝ, dspr q ≤ dsprRow q`. -/
theorem no_nonneg_satisfies_classical_dspr_hyp (dspr : ℝ → ℝ) (hnn : ∀ q : ℝ, 0 ≤ dspr q) :
    ¬ (∀ q : ℝ, dspr q ≤ dsprRow q) :=
  no_bounded_below_satisfies_classical_dspr_hyp dspr 0 hnn

/-- Even the identically zero advantage bound `fun _ => 0` fails the hypothesis. -/
theorem zero_fails_classical_dspr_hyp : ¬ (∀ q : ℝ, (0 : ℝ) ≤ dsprRow q) :=
  no_nonneg_satisfies_classical_dspr_hyp (fun _ => 0) (fun _ => le_refl 0)

/-- The zero bound is `≤ dsprRow q` for every nonnegative `q ≥ 0`, yet fails `∀ q : ℝ`. -/
theorem zero_le_dsprRow_of_nonneg {q : ℝ} (hq : 0 ≤ q) : (0 : ℝ) ≤ dsprRow q := by
  unfold dsprRow smDsprBound
  positivity

-- Exact types of all six classical substitution theorems:
#check @slSum_le_slSum
#check @slSum_le_slBound
#check @fullSum_le_fullBound
#check @slSumSharp_le_slSumSharp
#check @slSumSharp_le_slBoundSharp
#check @fullSumSharp_le_fullBoundSharp

/-- `dsprRowQ (-1) = 0`. -/
theorem dsprRowQ_neg_one_eq_zero : dsprRowQ (-1) = 0 := by
  unfold dsprRowQ smDsprQ
  norm_num

/-- No `dspr : ℝ → ℝ` with `dspr (-1) > 0` satisfies `∀ q : ℝ, dspr q ≤ dsprRowQ q`. -/
theorem no_pos_at_neg_one_satisfies_quantum_dspr_hyp (dspr : ℝ → ℝ) (hpos : 0 < dspr (-1)) :
    ¬ (∀ q : ℝ, dspr q ≤ dsprRowQ q) := by
  intro h
  have hle : dspr (-1) ≤ 0 := dsprRowQ_neg_one_eq_zero ▸ h (-1)
  exact lt_irrefl (0 : ℝ) (lt_of_lt_of_le hpos hle)

/-- Concrete natural bound `q^2 / 2^128` is strictly below `dsprRowQ q` for all `q ≥ 0`,
yet fails `∀ q : ℝ, dspr q ≤ dsprRowQ q` at `q = -1`. -/
theorem sq_bound_le_dsprRowQ_of_nonneg {q : ℝ} (hq : 0 ≤ q) :
    q ^ 2 / (2 : ℝ) ^ 128 ≤ dsprRowQ q := by
  unfold dsprRowQ smDsprQ
  apply div_le_div_of_nonneg_right _ (by positivity)
  nlinarith

theorem sq_bound_fails_quantum_dspr_hyp :
    ¬ (∀ q : ℝ, q ^ 2 / (2 : ℝ) ^ 128 ≤ dsprRowQ q) :=
  no_pos_at_neg_one_satisfies_quantum_dspr_hyp (fun q => q ^ 2 / (2 : ℝ) ^ 128) (by norm_num)

-- Exact types of both quantum substitution theorems:
#check @slSumQ_le_slSumQ
#check @fullSumQ_le_fullSumQ

#print axioms dsprRow_neg_one_lt_zero
#print axioms no_bounded_below_satisfies_classical_dspr_hyp
#print axioms no_nonneg_satisfies_classical_dspr_hyp
#print axioms zero_fails_classical_dspr_hyp
#print axioms zero_le_dsprRow_of_nonneg
#print axioms dsprRowQ_neg_one_eq_zero
#print axioms no_pos_at_neg_one_satisfies_quantum_dspr_hyp
#print axioms sq_bound_le_dsprRowQ_of_nonneg
#print axioms sq_bound_fails_quantum_dspr_hyp

end VerifyDsprVacuous
