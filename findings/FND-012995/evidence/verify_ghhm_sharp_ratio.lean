import ShrincsSecurity.ReproNote.Ghhm

/-!
Clean-room MIT verification for PIN-R1-sa-lean-2:
`DEVIATIONS.md` §8.3 (lines 184-186) states that `thm_ghhm_sharp`'s bound
`√(2 √Σ₀ √Σ₁)` is "smaller by up to √2" than `thm_ghhm`'s bound `√Σ₀ + √Σ₁`.
In fact, by AM-GM, `√2` is the exact global MINIMUM reduction factor on `Σ₀ > 0, Σ₁ > 0`
(attained iff `Σ₀ = Σ₁`); for `Σ₀ ≠ Σ₁` the ratio is strictly greater than `√2`, grows
unboundedly as `Σ₀ / Σ₁ → ∞`, and collapses `thm_ghhm_sharp` to `0` whenever one side vanishes.

References upstream `ShrincsSecurity` solely by Lake import and imported identifiers.
-/

namespace CleanRoomVerifyGhhmSharp

open ShrincsSecurity.ReproNote.Ghhm

/-- For all nonnegative `Σ₀, Σ₁`, `√2 · √(2 √Σ₀ √Σ₁) ≤ √Σ₀ + √Σ₁`:
so on `Σ₀ > 0, Σ₁ > 0`, `√2` is a LOWER bound on the improvement ratio
`(√Σ₀ + √Σ₁) / √(2 √Σ₀ √Σ₁)`, not an upper bound ("up to √2"). -/
theorem ghhm_sharp_min_factor (s0 s1 : ℝ) :
    Real.sqrt 2 * Real.sqrt (2 * (Real.sqrt s0 * Real.sqrt s1)) ≤
      Real.sqrt s0 + Real.sqrt s1 := by
  have ha : 0 ≤ Real.sqrt s0 := Real.sqrt_nonneg s0
  have hb : 0 ≤ Real.sqrt s1 := Real.sqrt_nonneg s1
  have hab : 0 ≤ Real.sqrt s0 * Real.sqrt s1 := mul_nonneg ha hb
  have hlhs : Real.sqrt 2 * Real.sqrt (2 * (Real.sqrt s0 * Real.sqrt s1)) =
      2 * Real.sqrt (Real.sqrt s0 * Real.sqrt s1) := by
    rw [← Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 2),
        show 2 * (2 * (Real.sqrt s0 * Real.sqrt s1)) = 2 ^ 2 * (Real.sqrt s0 * Real.sqrt s1) by ring,
        Real.sqrt_mul (by positivity), Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ 2)]
  rw [hlhs]
  have hsq : 0 ≤ (Real.sqrt (Real.sqrt s0) - Real.sqrt (Real.sqrt s1)) ^ 2 := sq_nonneg _
  have hr : (Real.sqrt (Real.sqrt s0) - Real.sqrt (Real.sqrt s1)) ^ 2 =
      Real.sqrt s0 + Real.sqrt s1 - 2 * Real.sqrt (Real.sqrt s0 * Real.sqrt s1) := by
    rw [sub_sq, Real.sq_sqrt ha, Real.sq_sqrt hb, Real.sqrt_mul ha]
    ring
  linarith

/-- Whenever `0 < Σ₀`, `0 < Σ₁`, and `Σ₀ ≠ Σ₁`, the improvement factor is STRICTLY greater than `√2`. -/
theorem ghhm_sharp_strict_of_ne (s0 s1 : ℝ) (h0 : 0 < s0) (h1 : 0 < s1) (hne : s0 ≠ s1) :
    Real.sqrt 2 * Real.sqrt (2 * (Real.sqrt s0 * Real.sqrt s1)) <
      Real.sqrt s0 + Real.sqrt s1 := by
  have ha : 0 ≤ Real.sqrt s0 := Real.sqrt_nonneg s0
  have hb : 0 ≤ Real.sqrt s1 := Real.sqrt_nonneg s1
  have hlhs : Real.sqrt 2 * Real.sqrt (2 * (Real.sqrt s0 * Real.sqrt s1)) =
      2 * Real.sqrt (Real.sqrt s0 * Real.sqrt s1) := by
    rw [← Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 2),
        show 2 * (2 * (Real.sqrt s0 * Real.sqrt s1)) = 2 ^ 2 * (Real.sqrt s0 * Real.sqrt s1) by ring,
        Real.sqrt_mul (by positivity), Real.sqrt_sq (by norm_num : (0 : ℝ) ≤ 2)]
  rw [hlhs]
  have hdiff : Real.sqrt (Real.sqrt s0) ≠ Real.sqrt (Real.sqrt s1) := by
    intro heq
    have hsq1 : Real.sqrt s0 = Real.sqrt s1 := by
      have := congrArg (fun x => x ^ 2) heq
      simpa [Real.sq_sqrt ha, Real.sq_sqrt hb] using this
    have hsq2 : s0 = s1 := by
      have := congrArg (fun x => x ^ 2) hsq1
      simpa [Real.sq_sqrt h0.le, Real.sq_sqrt h1.le] using this
    exact hne hsq2
  have hpos : 0 < (Real.sqrt (Real.sqrt s0) - Real.sqrt (Real.sqrt s1)) ^ 2 :=
    sq_pos_of_ne_zero (sub_ne_zero.mpr hdiff)
  have hr : (Real.sqrt (Real.sqrt s0) - Real.sqrt (Real.sqrt s1)) ^ 2 =
      Real.sqrt s0 + Real.sqrt s1 - 2 * Real.sqrt (Real.sqrt s0 * Real.sqrt s1) := by
    rw [sub_sq, Real.sq_sqrt ha, Real.sq_sqrt hb, Real.sqrt_mul ha]
    ring
  linarith

/-- On `Σ₀ > 0, Σ₁ > 0`, the ratio equals `√2` if and only if `Σ₀ = Σ₁`. -/
theorem ghhm_sharp_eq_iff (s0 s1 : ℝ) (h0 : 0 < s0) (h1 : 0 < s1) :
    Real.sqrt 2 * Real.sqrt (2 * (Real.sqrt s0 * Real.sqrt s1)) = Real.sqrt s0 + Real.sqrt s1 ↔
      s0 = s1 := by
  constructor
  · intro heq
    by_contra hne
    exact (ghhm_sharp_strict_of_ne s0 s1 h0 h1 hne).ne heq
  · rintro rfl
    have ha : 0 ≤ Real.sqrt s0 := Real.sqrt_nonneg s0
    rw [← Real.sqrt_mul (by norm_num : (0 : ℝ) ≤ 2),
        show 2 * (2 * (Real.sqrt s0 * Real.sqrt s0)) = (2 * Real.sqrt s0) ^ 2 by ring,
        Real.sqrt_sq (by positivity)]
    ring

/-- Concrete counterexample to "up to √2": at `Σ₀ = 16, Σ₁ = 1`, `√Σ₀ + √Σ₁ = 5` while
`√(2 √Σ₀ √Σ₁) = 2√2`, giving ratio `5 / (2√2) = 5√2 / 4 > √2` (exceeding `1.76`). -/
theorem ghhm_sharp_concrete_16_1 :
    Real.sqrt 2 * Real.sqrt (2 * (Real.sqrt 16 * Real.sqrt 1)) <
      Real.sqrt 16 + Real.sqrt 1 :=
  ghhm_sharp_strict_of_ne 16 1 (by norm_num) (by norm_num) (by norm_num)

/-- The improvement ratio `(√Σ₀ + √Σ₁) / √(2 √Σ₀ √Σ₁)` is UNBOUNDED above on `Σ₀ > 0, Σ₁ > 0`. -/
theorem ghhm_sharp_ratio_unbounded (K : ℝ) :
    ∃ s0 s1 : ℝ, 0 < s0 ∧ 0 < s1 ∧
      K * Real.sqrt (2 * (Real.sqrt s0 * Real.sqrt s1)) < Real.sqrt s0 + Real.sqrt s1 := by
  let m : ℝ := max K 1
  have hm : 1 ≤ m := le_max_right K 1
  have hKm : K ≤ m := le_max_left K 1
  let s0 : ℝ := 4 * m ^ 4
  refine ⟨s0, 1, by positivity, by norm_num, ?_⟩
  have hs0 : Real.sqrt s0 = 2 * m ^ 2 := by
    have : s0 = (2 * m ^ 2) ^ 2 := by dsimp [s0]; ring
    rw [this, Real.sqrt_sq (by positivity)]
  have hsharp : Real.sqrt (2 * (Real.sqrt s0 * Real.sqrt 1)) = 2 * m := by
    rw [hs0, Real.sqrt_one, mul_one,
        show 2 * (2 * m ^ 2) = (2 * m) ^ 2 by ring,
        Real.sqrt_sq (by positivity)]
  rw [hsharp, hs0, Real.sqrt_one]
  have hKm2 : K * (2 * m) ≤ m * (2 * m) := mul_le_mul_of_nonneg_right hKm (by positivity)
  linarith

/-- One-sided vanishing (`Σ₀ > 0, Σ₁ = 0`): `thm_ghhm_sharp` gives `0` while `thm_ghhm` gives `√Σ₀ > 0`. -/
theorem ghhm_sharp_zero_when_one_side_zero (s0 : ℝ) (h0 : 0 < s0) :
    Real.sqrt (2 * (Real.sqrt s0 * Real.sqrt 0)) = 0 ∧ 0 < Real.sqrt s0 + Real.sqrt 0 := by
  refine ⟨by simp, ?_⟩
  simp [Real.sqrt_pos.mpr h0]

-- Verify upstream theorem signatures and standard axioms only (zero sorryAx)
#check @thm_ghhm
#check @thm_ghhm_sharp

#print axioms ghhm_sharp_min_factor
#print axioms ghhm_sharp_strict_of_ne
#print axioms ghhm_sharp_eq_iff
#print axioms ghhm_sharp_concrete_16_1
#print axioms ghhm_sharp_ratio_unbounded
#print axioms ghhm_sharp_zero_when_one_side_zero

end CleanRoomVerifyGhhmSharp
