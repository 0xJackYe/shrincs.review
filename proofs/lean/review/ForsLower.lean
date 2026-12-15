import ForsLeaves
import ForsCounts

/-! A single load of 29 and a bound on the mean number of repeats -/
open Finset
open scoped BigOperators
noncomputable section
namespace Fors

/-- Indicator of strict exceedance -/
def above (z : ℝ) : ℝ := if c < z then 1 else 0

lemma above_nn (z : ℝ) : 0 ≤ above z := by unfold above; split <;> norm_num

/-- Probability on the product of the two uniform function spaces -/
def tail (Z : Assignment → Leaves → ℝ) : ℝ := 𝔼 a, 𝔼 w, above (Z a w)

lemma product_defect {A : Type} (f : A → ℝ) (s : Finset A)
    (hf : ∀ i, 0 ≤ f i) (hu : ∀ i, f i ≤ 1) :
    1 - ∏ i ∈ s, f i ≤ ∑ i ∈ s, (1 - f i) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | @insert i s hi ih =>
    rw [prod_insert hi, sum_insert hi]
    have hp := prod_le_one (s := s) (fun i _ => hf i) (fun i _ => hu i)
    nlinarith [mul_nonneg (sub_nonneg.mpr (hu i)) (sub_nonneg.mpr hp)]

/-- Number of repetitions across ten coordinates when the load is 29 -/
def repeats (a : Assignment) (i : Bin) (w : Leaves) : ℕ :=
  ∑ r, (29 - distinct a i (w r))

lemma repeats_cast (a : Assignment) (i : Bin) (hi : load a i = 29) (w : Leaves) :
    (repeats a i w : ℝ) = ∑ r, (29 - (distinct a i (w r) : ℝ)) := by
  unfold repeats
  rw [Nat.cast_sum]
  apply sum_congr rfl
  intro r _
  have hd : distinct a i (w r) ≤ 29 := le_trans card_image_le hi.le
  rw [Nat.cast_sub hd]
  rw [show ((29 : ℕ) : ℝ) = 29 by norm_num]

lemma repeats_mean (a : Assignment) (i : Bin) (hi : load a i = 29) :
    (𝔼 w, (repeats a i w : ℝ)) ≤ 496/1000 := by
  simp_rw [repeats_cast a i hi, expect_sum_comm, expect_sub_distrib, Fintype.expect_const]
  have h (r : Fin 10) : (𝔼 w : Leaves, (distinct a i (w r) : ℝ)) = mean 29 := by
    rw [one_coordinate r (fun w => (distinct a i w : ℝ)), distinct_mean, hi]
  simp_rw [h, sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul]
  norm_num [mean, T]

lemma good_leaves (a : Assignment) (i : Bin) (hi : load a i = 29) (w : Leaves)
    (h : repeats a i w ≤ 4) : c < X a w := by
  have ht (r : Fin 10) : (distinct a i (w r) : ℝ) ≤ 29 := by
    have hu : distinct a i (w r) ≤ 29 := le_trans card_image_le hi.le
    exact_mod_cast hu
  have hd := product_defect (fun r => (distinct a i (w r) : ℝ) / 29) univ
    (fun _ => div_nonneg (Nat.cast_nonneg _) (by norm_num)) (fun r => (div_le_one (by norm_num)).mpr (ht r))
  rw [prod_div_distrib, prod_const, card_univ, Fintype.card_fin, sum_sub_distrib,
    sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul] at hd
  simp only [div_eq_mul_inv, ← sum_mul] at hd
  have h' : (repeats a i w : ℝ) ≤ 4 := by exact_mod_cast h
  rw [repeats_cast a i hi, sum_sub_distrib, sum_const, card_univ, Fintype.card_fin,
    nsmul_eq_mul] at h'
  apply (lt_div_iff₀ (by norm_num [D] : 0 < D)).mpr
  refine lt_of_lt_of_le ?_ (single_le_sum (f := fun j => ∏ r, (distinct a j (w r) : ℝ))
    (fun _ _ => prod_nonneg fun _ _ => Nat.cast_nonneg _) (mem_univ i))
  change c * D < ∏ r, (distinct a i (w r) : ℝ)
  generalize (∏ r, (distinct a i (w r) : ℝ)) = z at *
  generalize (∑ r, (distinct a i (w r) : ℝ)) = y at *
  norm_num [D, c] at hd h' ⊢
  linarith

lemma good_X (a : Assignment) (i : Bin) (hi : load a i = 29) :
    9008/10000 ≤ 𝔼 w, above (X a w) := by
  have h (w : Leaves) : 1 - (repeats a i w : ℝ) / 5 ≤ above (X a w) := by
    by_cases hg : repeats a i w ≤ 4
    · rw [above, if_pos (good_leaves a i hi w hg)]
      exact sub_le_self _ (div_nonneg (Nat.cast_nonneg _) (by norm_num))
    · have h₅ : (5:ℝ) ≤ repeats a i w := by exact_mod_cast Nat.lt_of_not_ge hg
      exact le_trans (by linarith) (above_nn _)
  refine le_trans ?_ (expect_le_expect fun w _ => h w)
  rw [expect_sub_distrib, Fintype.expect_const, ← expect_div]
  linarith [repeats_mean a i hi]

lemma good_Y (a : Assignment) (i : Bin) (hi : load a i = 29) : c < Y (load a) := by
  apply (lt_div_iff₀ (by norm_num [D] : 0 < D)).mpr
  refine lt_of_lt_of_le ?_ (single_le_sum (f := fun j => mean (load a j)^10)
    (fun _ _ => Even.pow_nonneg (by decide : Even 10) _) (mem_univ i))
  change c * D < mean (load a i)^10
  rw [hi]
  norm_num [D, c, mean, T]

lemma tail_lower (Z : Assignment → Leaves → ℝ)
    (h : ∀ a i, load a i = 29 → 9008/10000 ≤ 𝔼 w, above (Z a w)) :
    1 / (2:ℝ)^203 < tail Z := by
  refine lt_of_lt_of_le lower_arithmetic ?_
  refine le_trans (mul_le_mul_of_nonneg_left (sub_le_sub exact_lower pairs_bound)
    (by norm_num : (0:ℝ) ≤ 9008/10000)) ?_
  rw [← expect_sub_distrib, mul_expect]
  apply expect_le_expect
  intro a _
  by_cases hx : ∃ i, load a i = 29
  · obtain ⟨i,hi⟩ := hx
    exact le_trans (by linarith [counts_cover a i hi]) (h a i hi)
  · push_neg at hx
    have he : exactCount a = 0 := by simp [exactCount, hx]
    exact le_trans (by rw [he]; linarith [pairs_nn a]) (expect_nonneg fun _ _ => above_nn _)

end Fors
