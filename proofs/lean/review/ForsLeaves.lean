import ForsLaw

/-! Independent coordinates and the conditional coverage formula -/
open Finset
open scoped BigOperators
noncomputable section
namespace Fors

/-- Distinct leaf values in one coordinate of an instance -/
def distinct (a : Assignment) (i : Bin) (r : Row) := ((fiber a i).image r).card

/-- Mean number of occupied leaves in one coordinate after m draws -/
def mean (m : ℕ) : ℝ := T * (1 - (1 - 1 / (T : ℝ))^m)

/-- Coverage scaled by 2^128 for a uniform assignment and ten uniform rows -/
def X (a : Assignment) (w : Leaves) : ℝ :=
  (∑ i, ∏ r, (distinct a i (w r) : ℝ)) / D

/-- Scaled coverage averaged at fixed loads -/
def Y (m : Bin → ℕ) : ℝ := (∑ i, mean (m i)^10) / D

lemma prod_mean {A B : Type} [Fintype A] [Fintype B] [DecidableEq A] (f : A → B → ℝ) :
    (𝔼 w : A → B, ∏ i, f i (w i)) = ∏ i, 𝔼 b, f i b := by
  simp only [Fintype.expect_eq_sum_div_card, Fintype.card_fun, prod_div_distrib, prod_const,
    Fintype.prod_sum, card_univ, Nat.cast_pow]

lemma one_coordinate {A B : Type} [Fintype A] [Fintype B] [DecidableEq A] [Nonempty B]
    (i : A) (f : B → ℝ) : (𝔼 w : A → B, f (w i)) = 𝔼 b, f b := by
  have h := prod_mean (fun j : A => fun b : B => if i = j then f b else 1)
  have h₁ (w : A → B) : (∏ j, if i = j then f (w j) else 1) = f (w i) := by
    rw [prod_ite_eq, if_pos (mem_univ i)]
  have h₂ (j : A) : (𝔼 b : B, if i = j then f b else 1) =
      if i = j then 𝔼 b, f b else 1 := by
    by_cases e : i = j <;> simp only [e, if_true, if_false, Fintype.expect_const]
  simp_rw [h₁, h₂] at h
  simpa only [prod_ite_eq, mem_univ, if_true] using h

lemma avoidance (s : Finset (Fin p)) (t : Fin T) :
    (𝔼 w : Row, if t ∈ s.image w then (0:ℝ) else 1) =
      (1 - 1 / (T : ℝ))^s.card := by
  let avoid (k : Fin p) (v : Fin T) : ℝ :=
    if k ∈ s then (1 - if v = t then 1 else 0) else 1
  have h (w : Row) : (if t ∈ s.image w then (0:ℝ) else 1) = ∏ k, avoid k (w k) := by
    split
    · rename_i ht
      obtain ⟨k, hk, hkt⟩ := mem_image.mp ht
      exact (prod_eq_zero (mem_univ k) (by simp [avoid, hk, hkt])).symm
    · rename_i ht
      symm
      apply prod_eq_one
      intro k _
      by_cases hk : k ∈ s
      · have hn : w k ≠ t := fun e => ht (mem_image.mpr ⟨k,hk,e⟩)
        simp [avoid, hk, hn]
      · simp [avoid, hk]
  have e (k : Fin p) : (𝔼 v, avoid k v) = if k ∈ s then 1 - 1 / (T : ℝ) else 1 := by
    by_cases hk : k ∈ s
    · simp only [avoid, if_pos hk, expect_sub_distrib, Fintype.expect_const]
      rw [Fintype.expect_eq_sum_div_card]
      simp
    · simp only [avoid, if_neg hk, Fintype.expect_const]
  simp_rw [h, prod_mean, e]
  rw [← prod_filter, filter_mem_eq_inter, univ_inter, prod_const]

theorem distinct_mean (a : Assignment) (i : Bin) :
    (𝔼 w, (distinct a i w : ℝ)) = mean (load a i) := by
  have h (w : Row) : (distinct a i w : ℝ) =
      ∑ t, (1 - if t ∈ (fiber a i).image w then (0:ℝ) else 1) := by
    have eq (t : Fin T) : (1 - if t ∈ (fiber a i).image w then (0:ℝ) else 1) =
        if t ∈ (fiber a i).image w then 1 else 0 := by split <;> simp
    simp only [eq, sum_boole, filter_mem_eq_inter, univ_inter, distinct]
  simp_rw [h, expect_sum_comm, expect_sub_distrib, Fintype.expect_const, avoidance]
  rw [sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul]
  rfl

theorem fixed_assignment (a : Assignment) : (𝔼 w, X a w) = Y (load a) := by
  unfold X Y
  rw [← expect_div, expect_sum_comm]
  apply congrArg (fun z : ℝ => z / D)
  apply sum_congr rfl
  intro i _
  have hp := expect_pow univ (fun w => (distinct a i w : ℝ)) 10
  rw [Fintype.piFinset_univ, distinct_mean] at hp
  exact hp.symm

/-- Test against every function of the load vector, including each atom -/
theorem conditional_mean (g : (Bin → ℕ) → ℝ) :
    (𝔼 a : Assignment, 𝔼 w : Leaves, g (load a) * X a w) =
      𝔼 a : Assignment, g (load a) * Y (load a) := by
  simp_rw [← mul_expect, fixed_assignment]

/-- Upper envelope common to realized and mean coverage -/
def envelope (a : Assignment) : ℝ := (∑ i, (load a i : ℝ)^10) / D

lemma X_le (a : Assignment) (w : Leaves) : X a w ≤ envelope a := by
  apply div_le_div_of_nonneg_right _ (by norm_num [D])
  apply sum_le_sum
  intro i _
  have h (r : Fin 10) : (distinct a i (w r) : ℝ) ≤ load a i :=
    Nat.cast_le.mpr card_image_le
  simpa only [prod_const, card_univ, Fintype.card_fin] using
    prod_le_prod (s := univ) (fun r _ => Nat.cast_nonneg (α := ℝ) (distinct a i (w r)))
      (fun r _ => h r)

lemma Y_le (a : Assignment) : Y (load a) ≤ envelope a := by
  rw [← fixed_assignment]
  exact expect_le univ_nonempty fun w _ => X_le a w

end Fors
