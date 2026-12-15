import ForsExponential
import ForsLower

/-! Both tails under the finite independent sampling law of TASK-030530 -/
open Finset Real
open scoped BigOperators
noncomputable section
namespace Fors

lemma one_large (a : Assignment) (hp : pairs a < 1) :
    ∃ i, ∀ k, k ≠ i → load a k ≤ 20 := by
  by_cases h : ∃ i, 21 ≤ load a i
  · obtain ⟨i,hi⟩ := h
    refine ⟨i, fun k hk => ?_⟩
    by_contra! he
    apply hp.not_ge
    unfold pairs
    refine le_trans ?_ (single_le_sum (fun _ _ => sum_nonneg fun _ _ =>
      mul_nonneg (hit_nn _ _) (hit_nn _ _)) (mem_univ i))
    refine le_trans ?_ (single_le_sum (fun _ _ => mul_nonneg (hit_nn _ _) (hit_nn _ _))
      (mem_erase.mpr ⟨hk,mem_univ k⟩))
    simp only [hit, if_pos hi, if_pos (show 21 ≤ load a k from he), one_mul, le_refl]
  · push_neg at h
    exact ⟨0, fun k _ => Nat.le_of_lt_succ (h k)⟩

lemma score_bound (a : Assignment) (hs : singles a < 1) (hp : pairs a < 1) :
    1000 * envelope a ≤ x 28 + score a := by
  obtain ⟨i,hi⟩ := one_large a hp
  have h : load a i ≤ 28 := by
    by_contra! hx
    apply hs.not_ge
    refine le_trans ?_ (single_le_sum (f := fun j => hit 29 (load a j))
      (fun _ _ => hit_nn _ _) (mem_univ i))
    exact le_of_eq (if_pos (show 29 ≤ load a i from hx)).symm
  have eq : 1000 * envelope a = ∑ j, x (load a j) := by
    simp only [envelope, x, div_eq_mul_inv, ← sum_mul, ← mul_sum, mul_assoc]
  rw [eq, score, ← add_sum_erase _ _ (mem_univ i)]
  have hrest : ∑ k ∈ univ.erase i, x (load a k) =
      ∑ k ∈ univ.erase i, x (min (load a k) 20) := by
    apply sum_congr rfl
    intro k hk
    rw [min_eq_left (hi k (mem_erase.mp hk).1)]
  rw [hrest]
  exact add_le_add (x_mono h)
    (sum_le_sum_of_subset_of_nonneg (erase_subset _ _) (fun _ _ _ => x_nn _))

lemma upper_majorant (a : Assignment) (z : ℝ) (hz : z ≤ envelope a) :
    above z ≤ singles a + pairs a + exp (score a) / exp 394 := by
  have hs := singles_nn a
  have hp := pairs_nn a
  have he := div_nonneg (exp_pos (score a)).le (exp_pos 394).le
  unfold above
  split
  · rename_i h
    rcases lt_or_ge (singles a) 1 with h₁ | h₁
    · rcases lt_or_ge (pairs a) 1 with h₂ | h₂
      · have h₃ : 394 ≤ score a := by
          have hw : x 28 + 394 < 1000 * c := by norm_num [x, D, c]
          linarith [score_bound a h₁ h₂]
        exact le_trans ((one_le_div (exp_pos _)).mpr (exp_le_exp.mpr h₃))
          (le_add_of_nonneg_left (add_nonneg hs hp))
      · linarith
    · linarith
  · exact add_nonneg (add_nonneg hs hp) he

lemma tail_upper (Z : Assignment → Leaves → ℝ) (h : ∀ a w, Z a w ≤ envelope a) :
    tail Z < 1 / (2:ℝ)^202 := by
  refine lt_of_le_of_lt ?_ upper_arithmetic
  unfold tail
  refine le_trans (expect_le_expect fun a _ =>
    expect_le univ_nonempty fun w _ => upper_majorant a (Z a w) (h a w)) ?_
  rw [expect_add_distrib, expect_add_distrib, ← expect_div]
  exact add_le_add (add_le_add singles_bound pairs_bound)
    ((div_le_div_of_nonneg_right exponential_mean (exp_pos _).le).trans exponential_tail)

/-- Realized and load-conditional coverage each have the specified strict tail interval -/
theorem coverage :
    (1 / (2:ℝ)^203 < tail X ∧ tail X < 1 / (2:ℝ)^202) ∧
    (1 / (2:ℝ)^203 < tail (fun a _ => Y (load a)) ∧
      tail (fun a _ => Y (load a)) < 1 / (2:ℝ)^202) := by
  refine ⟨⟨tail_lower X good_X, tail_upper X X_le⟩,
    ⟨tail_lower _ ?_, tail_upper _ (fun a _ => Y_le a)⟩⟩
  intro a i hi
  rw [Fintype.expect_const, above, if_pos (good_Y a i hi)]
  norm_num

end Fors

#print axioms Fors.marginal
#print axioms Fors.moment
#print axioms Fors.comparison
#print axioms Fors.pair_tail
#print axioms Fors.exact_lower
#print axioms Fors.cost_bound
#print axioms Fors.exponential_mean
#print axioms Fors.distinct_mean
#print axioms Fors.fixed_assignment
#print axioms Fors.conditional_mean
#print axioms Fors.good_X
#print axioms Fors.good_Y
#print axioms Fors.tail_lower
#print axioms Fors.tail_upper
#print axioms Fors.coverage
