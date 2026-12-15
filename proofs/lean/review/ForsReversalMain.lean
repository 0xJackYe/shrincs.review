import ForsReversalBounds

/-!
The digest experiment for Definition 4.11 (ITSR) at R4 parameters (`p = 2^40`,
`L = 2^45`, `T = 8192`, `D = 2^47`, 10 coordinates), linking the unscaled
covered fraction `fraction`, its conditional mean `meanFraction`, and the
load-only upper bound `upperFraction` to the six target inequalities in
`TASK-030541`.
-/

open Finset
open scoped BigOperators
noncomputable section
namespace ForsReversal

abbrev Digest := Bin × (Fin 10 → Fin T)
abbrev Draws := Fin p → Digest

/-- Reindex the uniform digest sample by bin assignments and independent leaf rows -/
def unpack : Draws ≃ Assignment × Leaves where
  toFun d := (fun k => (d k).1, fun r k => (d k).2 r)
  invFun v := fun k => (v.1 k, fun r => v.2 r k)
  left_inv _ := rfl
  right_inv _ := rfl

theorem uniform_draws (f : Assignment → Leaves → ℝ) :
    (𝔼 d : Draws, f (unpack d).1 (unpack d).2) = 𝔼 a, 𝔼 w, f a w := by
  rw [← expect_product' univ univ f, univ_product_univ]
  exact Fintype.expect_equiv unpack _ _ (fun _ => rfl)

/-- Each of the 10 target coordinates occurs in some draw at the target instance -/
def covered (d : Draws) (t : Digest) : Prop :=
  ∀ r : Fin 10, ∃ k : Fin p, (d k).1 = t.1 ∧ (d k).2 r = t.2 r

open scoped Classical in
/-- Fraction of all `L * T^10 = 2^175` digests covered by the sample `d` -/
def fraction (d : Draws) : ℝ := 𝔼 t : Digest, if covered d t then 1 else 0

open scoped Classical in
lemma coordinate_test (d : Draws) (i : Bin) (v : Fin 10 → Fin T) :
    (if covered d (i, v) then (1 : ℝ) else 0) =
      ∏ r, if v r ∈ (fiber (unpack d).1 i).image ((unpack d).2 r) then 1 else 0 := by
  rw [prod_boole]
  have h : covered d (i, v) ↔ ∀ r ∈ (univ : Finset (Fin 10)),
      v r ∈ (fiber (unpack d).1 i).image ((unpack d).2 r) := by
    simp only [covered, mem_univ, forall_const, mem_image, fiber, mem_filter, true_and]
    rfl
  by_cases hc : covered d (i, v)
  · rw [ite_eq_left hc, ite_eq_left (h.mp hc)]
  · rw [ite_eq_right hc, ite_eq_right (mt h.mpr hc)]

lemma leaf_probability (a : Assignment) (i : Bin) (r : Row) :
    (𝔼 v, if v ∈ (fiber a i).image r then (1 : ℝ) else 0) = distinct a i r / (T : ℝ) := by
  rw [Fintype.expect_eq_sum_div_card, sum_boole, filter_mem_eq_inter, univ_inter,
    Fintype.card_fin]
  rfl

/-- `fraction d * 2^128 = X (unpack d).1 (unpack d).2` for every sample `d` -/
theorem scaled_fraction (d : Draws) :
    fraction d * 2 ^ 128 = X (unpack d).1 (unpack d).2 := by
  unfold fraction
  rw [← univ_product_univ, expect_product]
  simp_rw [coordinate_test]
  have h (i : Bin) :
      (𝔼 v : Fin 10 → Fin T, ∏ r, if v r ∈ (fiber (unpack d).1 i).image
        ((unpack d).2 r) then (1 : ℝ) else 0) =
        (∏ r, (distinct (unpack d).1 i ((unpack d).2 r) : ℝ)) / (T : ℝ) ^ 10 := by
    rw [prod_mean (fun r t => if t ∈ (fiber (unpack d).1 i).image ((unpack d).2 r)
      then (1 : ℝ) else 0)]
    simp_rw [leaf_probability, prod_div_distrib, prod_const, card_univ, Fintype.card_fin]
  simp_rw [h]
  rw [← expect_div, Fintype.expect_eq_sum_div_card, Fintype.card_fin]
  unfold X otherX
  generalize (∑ i, ∏ r, (distinct (unpack d).1 i ((unpack d).2 r) : ℝ)) = z
  norm_num [L_def, D, T_def]
  ring

/-- Conditional mean covered fraction given the instance loads `load (unpack d).1` -/
def meanFraction (d : Draws) : ℝ := Y (load (unpack d).1) / 2 ^ 128

/-- Load-only upper bound `Z / 2^128` ignoring repeated leaves -/
def upperFraction (d : Draws) : ℝ := Z (load (unpack d).1) / 2 ^ 128

/-- In the original draw space, `meanFraction` integrates like `fraction` on every load event -/
theorem conditional_fraction (g : (Bin → ℕ) → ℝ) :
    (𝔼 d : Draws, g (load (unpack d).1) * fraction d) =
      𝔼 d : Draws, g (load (unpack d).1) * meanFraction d := by
  have h (d : Draws) : fraction d = X (unpack d).1 (unpack d).2 / 2 ^ 128 :=
    (eq_div_iff (by norm_num : (2 : ℝ) ^ 128 ≠ 0)).mpr (scaled_fraction d)
  simp_rw [h, meanFraction, ← mul_div_assoc, ← expect_div]
  rw [uniform_draws (fun a w => g (load a) * X a w),
    uniform_draws (fun a _ => g (load a) * Y (load a))]
  simp_rw [Fintype.expect_const]
  rw [conditional_mean]

/-- Probability that a statistic on uniform independent digests strictly exceeds `c / 2^128` -/
def tailProb (c : ℝ) (f : Draws → ℝ) : ℝ :=
  𝔼 d : Draws, if c / 2 ^ 128 < f d then 1 else 0

/-- Tail probability `x(c) = P(fraction > c / 2^128)` -/
def xProb (c : ℝ) : ℝ := tailProb c fraction

/-- Tail probability `y(c) = P(meanFraction > c / 2^128)` -/
def yProb (c : ℝ) : ℝ := tailProb c meanFraction

/-- Tail probability `z(c) = P(upperFraction > c / 2^128)` -/
def zProb (c : ℝ) : ℝ := tailProb c upperFraction

lemma xProb_eq_xTail (c : ℝ) : xProb c = xTail c := by
  unfold xProb tailProb xTail
  rw [← uniform_draws (fun a w => if c < X a w then (1 : ℝ) else 0)]
  apply expect_congr rfl
  intro d _
  simp only [div_lt_iff₀ (by norm_num : (0 : ℝ) < 2 ^ 128), scaled_fraction]

lemma yProb_eq_yTail (c : ℝ) : yProb c = yTail c := by
  rw [yTail_eq_leaves]
  unfold yProb tailProb meanFraction
  rw [← uniform_draws (fun a _ => if c < Y (load a) then (1 : ℝ) else 0)]
  apply expect_congr rfl
  intro d _
  simp only [div_lt_div_iff_of_pos_right (by norm_num : (0 : ℝ) < 2 ^ 128)]

lemma zProb_eq_zTail (c : ℝ) : zProb c = zTail c := by
  rw [zTail_eq_leaves]
  unfold zProb tailProb upperFraction
  rw [← uniform_draws (fun a _ => if c < Z (load a) then (1 : ℝ) else 0)]
  apply expect_congr rfl
  intro d _
  simp only [div_lt_div_iff_of_pos_right (by norm_num : (0 : ℝ) < 2 ^ 128)]

/--
Main theorem for `TASK-030541`: all six finite probability comparisons in the
unscaled R4 independent FORS digest experiment.
-/
theorem main :
    (928 * yProb (230 / 100) < yProb (226 / 100) ∧
      yProb (226 / 100) < 929 * yProb (230 / 100)) ∧
    (0 ≤ (9000000000 : ℝ) * (xProb (226 / 100) - xProb (230 / 100)) ∧
      (9000000000 : ℝ) * (xProb (226 / 100) - xProb (230 / 100)) < xProb (230 / 100)) ∧
    (xProb (226 / 100) < yProb (226 / 100) ∧
      580 * yProb (230 / 100) < xProb (230 / 100)) ∧
    ((109 : ℝ) / 10 ^ 6 < (yProb (1999 / 1000) - xProb (1999 / 1000)) / yProb (1999 / 1000) ∧
      (yProb (1999 / 1000) - xProb (1999 / 1000)) / yProb (1999 / 1000) < 110 / 10 ^ 6) ∧
    ((109 : ℝ) / 10 ^ 6 < (zProb (1999 / 1000) - xProb (1999 / 1000)) / zProb (1999 / 1000) ∧
      (zProb (1999 / 1000) - xProb (1999 / 1000)) / zProb (1999 / 1000) < 110 / 10 ^ 6) ∧
    (1 / (2 : ℝ) ^ 193 < zProb (1999 / 1000) ∧
      zProb (1999 / 1000) < 1 / (2 : ℝ) ^ 192) := by
  simp only [xProb_eq_xTail, yProb_eq_yTail, zProb_eq_zTail]
  exact ⟨y_ratio_bounds, x_diff_bounds, reversal_bounds,
    rel_diff_y_1999, rel_diff_z_1999, z_1999_bounds⟩

end ForsReversal

#print axioms ForsReversal.occupancy
#print axioms ForsReversal.uniform_draws
#print axioms ForsReversal.scaled_fraction
#print axioms ForsReversal.conditional_fraction
#print axioms ForsReversal.y_ratio_bounds
#print axioms ForsReversal.x_diff_bounds
#print axioms ForsReversal.reversal_bounds
#print axioms ForsReversal.rel_diff_y_1999
#print axioms ForsReversal.rel_diff_z_1999
#print axioms ForsReversal.z_1999_bounds
#print axioms ForsReversal.main
