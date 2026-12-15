import ForsCoverage

/-! The digest experiment, indexed by draws, and the coverage predicate of Definition 4.11 -/
open Finset
open scoped BigOperators
noncomputable section
namespace Fors

/-- Joint probability generating function of all loads, including their dependence -/
theorem occupancy (n : ℕ) (z : Bin → ℝ) :
    (𝔼 a : Fin n → Bin, ∏ i, z i ^ load a i) = ((∑ i, z i) / L)^n := by
  have h (a : Fin n → Bin) : (∏ i, z i ^ load a i) = ∏ k, z (a k) := by
    rw [← prod_fiberwise univ a (fun k => z (a k))]
    apply prod_congr rfl
    intro i _
    unfold load fiber
    rw [← prod_const]
    apply prod_congr rfl
    intro k hk
    rw [(mem_filter.mp hk).2]
  simp_rw [h]
  have e := expect_pow univ z n
  rw [Fintype.piFinset_univ, Fintype.expect_eq_sum_div_card, Fintype.card_fin] at e
  exact e.symm

abbrev Digest := Bin × (Fin 10 → Fin T)
abbrev Draws := Fin p → Digest

/-- Reindex the same uniform sample by assignment and independent coordinate rows -/
def unpack : Draws ≃ Assignment × Leaves where
  toFun d := (fun k => (d k).1, fun r k => (d k).2 r)
  invFun v := fun k => (v.1 k, fun r => v.2 r k)
  left_inv _ := rfl
  right_inv _ := rfl

lemma uniform_draws (f : Assignment → Leaves → ℝ) :
    (𝔼 d : Draws, f (unpack d).1 (unpack d).2) = 𝔼 a, 𝔼 w, f a w := by
  rw [← expect_product' univ univ f, univ_product_univ]
  exact Fintype.expect_equiv unpack _ _ (fun _ => rfl)

/-- Each target coordinate occurs in some draw at the target instance -/
def covered (d : Draws) (t : Digest) : Prop :=
  ∀ r : Fin 10, ∃ k : Fin p, (d k).1 = t.1 ∧ (d k).2 r = t.2 r

open scoped Classical in
def fraction (d : Draws) : ℝ := 𝔼 t : Digest, if covered d t then 1 else 0

open scoped Classical in
lemma coordinate_test (d : Draws) (i : Bin) (v : Fin 10 → Fin T) :
    (if covered d (i,v) then (1 : ℝ) else 0) =
      ∏ r, if v r ∈ (fiber (unpack d).1 i).image ((unpack d).2 r) then 1 else 0 := by
  rw [prod_boole]
  have h : covered d (i,v) ↔ ∀ r ∈ (univ : Finset (Fin 10)),
      v r ∈ (fiber (unpack d).1 i).image ((unpack d).2 r) := by
    simp only [covered, mem_univ, forall_const, mem_image, fiber, mem_filter, true_and]
    rfl
  by_cases hc : covered d (i,v)
  · rw [if_pos hc, if_pos (h.mp hc)]
  · rw [if_neg hc, if_neg (mt h.mpr hc)]

lemma leaf_probability (a : Assignment) (i : Bin) (r : Row) :
    (𝔼 v, if v ∈ (fiber a i).image r then (1:ℝ) else 0) = distinct a i r / (T : ℝ) := by
  rw [Fintype.expect_eq_sum_div_card, sum_boole, filter_mem_eq_inter, univ_inter,
    Fintype.card_fin]
  rfl

theorem scaled_fraction (d : Draws) :
    fraction d * 2^128 = X (unpack d).1 (unpack d).2 := by
  unfold fraction
  rw [← univ_product_univ, expect_product]
  simp_rw [coordinate_test]
  have h (i : Bin) :
      (𝔼 v : Fin 10 → Fin T, ∏ r, if v r ∈ (fiber (unpack d).1 i).image
        ((unpack d).2 r) then (1:ℝ) else 0) =
        (∏ r, (distinct (unpack d).1 i ((unpack d).2 r) : ℝ)) / (T : ℝ)^10 := by
    rw [prod_mean (fun r t => if t ∈ (fiber (unpack d).1 i).image ((unpack d).2 r)
      then (1 : ℝ) else 0)]
    simp_rw [leaf_probability, prod_div_distrib, prod_const, card_univ, Fintype.card_fin]
  simp_rw [h]
  rw [← expect_div, Fintype.expect_eq_sum_div_card, Fintype.card_fin, X]
  generalize (∑ i, ∏ r, (distinct (unpack d).1 i ((unpack d).2 r) : ℝ)) = z
  norm_num [L, D, T]
  ring

/-- Probability that a statistic on uniform independent digests exceeds the unscaled cutoff -/
def probability (f : Draws → ℝ) : ℝ :=
  𝔼 d : Draws, if c / 2^128 < f d then 1 else 0

def meanFraction (d : Draws) : ℝ := Y (load (unpack d).1) / 2^128

/-- In the original draw space the mean fraction integrates like the realized
fraction on every load event -/
theorem conditional_fraction (g : (Bin → ℕ) → ℝ) :
    (𝔼 d : Draws, g (load (unpack d).1) * fraction d) =
      𝔼 d : Draws, g (load (unpack d).1) * meanFraction d := by
  have h (d : Draws) : fraction d = X (unpack d).1 (unpack d).2 / 2^128 :=
    (eq_div_iff (by norm_num : (2 : ℝ)^128 ≠ 0)).mpr (scaled_fraction d)
  simp_rw [h, meanFraction, ← mul_div_assoc, ← expect_div]
  rw [uniform_draws (fun a w => g (load a) * X a w),
    uniform_draws (fun a _ => g (load a) * Y (load a))]
  simp_rw [Fintype.expect_const]
  rw [conditional_mean]


lemma realized_probability : probability fraction = tail X := by
  unfold probability tail
  rw [← uniform_draws (fun a w => above (X a w))]
  apply expect_congr rfl
  intro d _
  simp only [div_lt_iff₀ (by norm_num : (0:ℝ) < 2^128), scaled_fraction, above]

lemma mean_probability : probability meanFraction = tail (fun a _ => Y (load a)) := by
  unfold probability meanFraction tail
  rw [← uniform_draws (fun a _ => above (Y (load a)))]
  apply expect_congr rfl
  intro d _
  simp only [div_lt_div_iff_of_pos_right (by norm_num : (0:ℝ) < 2^128), above]

/-- The two strict bounds for uniform independent draws, in unscaled units -/
theorem intervals :
    (1 / (2:ℝ)^203 < probability fraction ∧ probability fraction < 1 / (2:ℝ)^202) ∧
    (1 / (2:ℝ)^203 < probability meanFraction ∧ probability meanFraction < 1 / (2:ℝ)^202) := by
  rw [realized_probability, mean_probability]
  exact coverage

end Fors

#print axioms Fors.occupancy
#print axioms Fors.uniform_draws
#print axioms Fors.scaled_fraction
#print axioms Fors.conditional_fraction
#print axioms Fors.intervals
