import ForsLaw

/-! Counts of rare occupancies and a first-order lower sieve -/
open Finset
open scoped BigOperators
noncomputable section
namespace Fors

def singles (a : Assignment) := ∑ i, hit 29 (load a i)

def exactCount (a : Assignment) := ∑ i, if load a i = 29 then (1 : ℝ) else 0

def pairs (a : Assignment) :=
  ∑ i, ∑ k ∈ univ.erase i, hit 21 (load a i) * hit 21 (load a k)

lemma singles_nn (a : Assignment) : 0 ≤ singles a := sum_nonneg fun _ _ => hit_nn _ _

lemma pairs_nn (a : Assignment) : 0 ≤ pairs a :=
  sum_nonneg fun _ _ => sum_nonneg fun _ _ => mul_nonneg (hit_nn _ _) (hit_nn _ _)

lemma singles_bound : (𝔼 a, singles a) ≤ L * b 29 := by
  unfold singles
  rw [expect_sum_comm]
  simpa only [sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul] using
    sum_le_sum (s := univ) (fun i _ => marginal_tail i 29)

lemma pairs_bound : (𝔼 a, pairs a) ≤ (L : ℝ)^2 * (b 21)^2 := by
  unfold pairs
  rw [expect_sum_comm]
  calc
    _ ≤ ∑ _ : Bin, ∑ _ : Bin, (b 21)^2 := by
      apply sum_le_sum
      intro i _
      rw [expect_sum_comm]
      refine le_trans (sum_le_sum (fun k hk => pair_tail i k (Ne.symm (mem_erase.mp hk).1) 21)) ?_
      exact sum_le_sum_of_subset_of_nonneg (erase_subset _ _) (fun _ _ _ => sq_nonneg _)
    _ = _ := by simp only [sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul]; ring

lemma counts_cover (a : Assignment) (i : Bin) (hi : load a i = 29) :
    exactCount a ≤ 1 + pairs a := by
  unfold exactCount pairs
  rw [← add_sum_erase _ _ (mem_univ i), hi, if_pos rfl]
  apply add_le_add le_rfl
  refine le_trans ?_ (single_le_sum
    (fun _ _ => sum_nonneg fun _ _ => mul_nonneg (hit_nn _ _) (hit_nn _ _)) (mem_univ i))
  apply sum_le_sum
  intro k _
  split
  · rename_i hk
    norm_num [hi, hk, hit]
  · exact mul_nonneg (hit_nn _ _) (hit_nn _ _)

lemma sieve (m : ℕ) :
    (m.choose 29 : ℝ) - 30 * (m.choose 30 : ℝ) ≤ if m = 29 then 1 else 0 := by
  rcases lt_trichotomy m 29 with h | h | h
  · simp [Nat.choose_eq_zero_of_lt h, Nat.choose_eq_zero_of_lt (show m < 30 by omega), h.ne]
  · subst m
    rw [Nat.choose_self, Nat.choose_eq_zero_of_lt (by decide : 29 < 30)]
    norm_num
  · rw [if_neg h.ne', sub_nonpos]
    have hle : m.choose 29 ≤ 30 * m.choose 30 := calc
      _ ≤ m.choose 29 * (m - 29) := Nat.le_mul_of_pos_right _ (by omega)
      _ = _ := by rw [← Nat.choose_succ_right_eq, mul_comm]
    exact_mod_cast hle

/-- Lower bound for the marginal mass at exactly 29 -/
def mass : ℝ := ((p : ℝ) - 28)^29 / (Nat.factorial 29 * (L : ℝ)^29) - 30 * b 30

lemma first_moment_lower (i : Bin) :
    ((p : ℝ) - 28)^29 / (Nat.factorial 29 * (L : ℝ)^29) ≤
      𝔼 a : Assignment, ((load a i).choose 29 : ℝ) := by
  rw [moment, Fintype.card_fin, ← div_div]
  apply div_le_div_of_nonneg_right _ (by positivity)
  apply (div_le_iff₀ (by positivity : 0 < (Nat.factorial 29 : ℝ))).mpr
  have h := Nat.pow_sub_le_descFactorial p 29
  rw [Nat.descFactorial_eq_factorial_mul_choose, mul_comm, show p + 1 - 29 = p - 28 by omega] at h
  have hreal : (((p - 28 : ℕ) : ℝ))^29 ≤ (p.choose 29 : ℝ) * (Nat.factorial 29 : ℝ) := by exact_mod_cast h
  rw [Nat.cast_sub (show 28 ≤ p by norm_num [p])] at hreal
  exact_mod_cast hreal

lemma mass_lower (i : Bin) : mass ≤ 𝔼 a : Assignment, if load a i = 29 then (1 : ℝ) else 0 := by
  refine le_trans ?_ (expect_le_expect fun a _ => sieve (load a i))
  rw [expect_sub_distrib, ← mul_expect]
  exact sub_le_sub (first_moment_lower i)
    (mul_le_mul_of_nonneg_left (moment_upper i 30) (by norm_num))

lemma exact_lower : L * mass ≤ 𝔼 a, exactCount a := by
  unfold exactCount
  rw [expect_sum_comm]
  simpa only [sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul] using
    sum_le_sum (s := univ) (fun i _ => mass_lower i)

lemma lower_arithmetic :
    1 / (2:ℝ)^203 < (9008/10000) * (L * mass - (L : ℝ)^2 * (b 21)^2) := by
  norm_num [mass, p, L, b, Nat.factorial]

lemma upper_arithmetic :
    L * b 29 + (L : ℝ)^2 * (b 21)^2 + 1 / 2^210 < (1 : ℝ) / 2^202 := by
  norm_num [L, b, Nat.factorial]

end Fors
