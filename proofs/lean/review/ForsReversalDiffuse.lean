import ForsReversalLaw

/-! Diffuse excess bound (all loads ≤ 27) and Bonferroni pair counts -/
open Finset Real
open scoped BigOperators
noncomputable section
namespace ForsReversal

/-- Contribution of a load to the diffuse exponential argument -/
def xDiff (j : ℕ) : ℝ := 1000 * v j

lemma xDiff_mono : Monotone xDiff := fun _ _ h =>
  mul_le_mul_of_nonneg_left (v_mono h) (by norm_num)

lemma xDiff_nn (j : ℕ) : 0 ≤ xDiff j := mul_nonneg (by norm_num) (v_nonneg j)

def exponent (j : ℕ) : ℕ :=
  if j ≤ 16 then 8 else if j ≤ 18 then 26 else if j ≤ 19 then 44 else 73

def uDiff (j : ℕ) : ℝ :=
  if j ≤ 13 then xDiff j + (xDiff j) ^ 2 else 3 ^ exponent j

lemma uDiff_nn (j : ℕ) : 0 ≤ uDiff j := by
  unfold uDiff
  split
  · exact add_nonneg (xDiff_nn _) (sq_nonneg _)
  · positivity

lemma exp_small (y : ℝ) (h : 0 ≤ y) (hy : y ≤ 1) : exp y ≤ 1 + (y + y ^ 2) := by
  have t := (le_abs_self _).trans (abs_exp_sub_one_sub_id_le (by rwa [abs_of_nonneg h]))
  linarith

lemma exp_large (y : ℝ) (k : ℕ) (h : y ≤ k) : exp y ≤ 3 ^ k := by
  have ht : exp 1 ≤ 3 := by linarith [exp_small 1 (by norm_num) le_rfl]
  have ht' := exp_le_exp.mpr h
  rw [← mul_one (k : ℝ), exp_nat_mul] at ht'
  exact ht'.trans (pow_le_pow_left₀ (exp_pos _).le ht _)

lemma exp_term (j : ℕ) (hj : j ≤ 20) : exp (xDiff j) ≤ 1 + uDiff j := by
  unfold uDiff
  split
  · rename_i h
    exact exp_small _ (xDiff_nn j) ((xDiff_mono h).trans (by norm_num [xDiff, v, D]))
  · refine (exp_large _ _ ?_).trans (le_add_of_nonneg_left zero_le_one)
    unfold exponent
    split_ifs with h₁ h₂ h₃
    · exact (xDiff_mono h₁).trans (by norm_num [xDiff, v, D])
    · exact (xDiff_mono h₂).trans (by norm_num [xDiff, v, D])
    · exact (xDiff_mono h₃).trans (by norm_num [xDiff, v, D])
    · exact (xDiff_mono hj).trans (by norm_num [xDiff, v, D])

def cost : ℝ := ∑ j ∈ range 21, uDiff j * b j

set_option maxHeartbeats 2000000 in
lemma cost_bound : L * cost ≤ 220 := by
  norm_num [cost, sum_range_succ, uDiff, xDiff, v, D, b, L, exponent, Nat.factorial]

def clipped (m : ℕ) : ℝ := exp (xDiff (min m 20))

lemma clipped_majorant (m : ℕ) :
    clipped m ≤ 1 + ∑ j ∈ range 21, uDiff j * hit j m := by
  have h := min_le_right m 20
  refine (exp_term _ h).trans (add_le_add le_rfl ?_)
  have ht : hit (min m 20) m = 1 := by simp [hit]
  have hmem : min m 20 ∈ range 21 := mem_range.mpr (by omega)
  simpa only [ht, mul_one] using single_le_sum (f := fun j => uDiff j * hit j m)
    (fun j _ => mul_nonneg (uDiff_nn _) (hit_nn _ _)) hmem

lemma clipped_mean (i : Bin) : (𝔼 a : Assignment, clipped (load a i)) ≤ exp cost := by
  refine le_trans (expect_le_expect fun a _ => clipped_majorant (load a i)) ?_
  rw [expect_add_distrib, Fintype.expect_const, expect_sum_comm, add_comm]
  refine le_trans (add_le_add ?_ le_rfl) (add_one_le_exp cost)
  apply sum_le_sum
  intro j _
  rw [← mul_expect]
  exact mul_le_mul_of_nonneg_left (marginal_tail _ _) (uDiff_nn _)

/-- Sum of the clipped contributions in the exponent -/
def score (a : Assignment) : ℝ := ∑ i, xDiff (min (load a i) 20)

lemma exponential_mean : (𝔼 a, exp (score a)) ≤ exp 220 := by
  have hm : Monotone clipped := fun _ _ h => exp_le_exp.mpr (xDiff_mono (min_le_min_right 20 h))
  simp only [score, exp_sum]
  refine le_trans (comparison p univ (fun _ : Bin => clipped)
    (fun _ _ => (exp_pos _).le) (fun _ => hm)) ?_
  refine le_trans (prod_le_prod_nn (fun _ _ => expect_nonneg fun _ _ => (exp_pos _).le)
    (fun i _ => clipped_mean i)) ?_
  rw [prod_const, card_univ, Fintype.card_fin, ← exp_nat_mul]
  exact exp_le_exp.mpr cost_bound

lemma exponential_tail_536 : exp 220 / exp 536 ≤ 1 / (2 : ℝ) ^ 400 := by
  have h : (2 : ℝ) ≤ exp (79 / 100) := by
    have h₀ := add_one_le_exp (79 / 400 : ℝ)
    have h₁ := pow_le_pow_left₀ (by norm_num) h₀ 4
    rw [← exp_nat_mul] at h₁
    norm_num at h₁
    linarith
  rw [← exp_sub, show (220 : ℝ) - 536 = -(316 : ℝ) by norm_num, exp_neg, one_div]
  apply (inv_le_inv₀ (exp_pos _) (by positivity)).mpr
  have h₂ := pow_le_pow_left₀ (by norm_num) h 400
  rw [← exp_nat_mul] at h₂
  exact h₂.trans (exp_le_exp.mpr (by norm_num))

/-- Unordered pair count of instances both reaching load k -/
def pairs (k : ℕ) (a : Assignment) : ℝ :=
  (1 / 2 : ℝ) * ∑ i, ∑ j ∈ univ.erase i, hit k (load a i) * hit k (load a j)

lemma pairs_nn (k : ℕ) (a : Assignment) : 0 ≤ pairs k a := by
  unfold pairs
  exact mul_nonneg (by norm_num)
    (sum_nonneg fun _ _ => sum_nonneg fun _ _ => mul_nonneg (hit_nn _ _) (hit_nn _ _))

lemma sum_erase_const_gen (M : ℕ) (hM : 1 ≤ M) (c : ℝ) :
    (∑ i : Fin M, ∑ _j ∈ univ.erase i, c) = (M : ℝ) * ((M : ℝ) - 1) * c := by
  have h1 : ∀ i : Fin M, (∑ _j ∈ univ.erase i, c) = (((M - 1 : ℕ) : ℝ) * c) := by
    intro i
    rw [sum_const, card_erase_of_mem (mem_univ i), card_univ, Fintype.card_fin, nsmul_eq_mul]
  simp_rw [h1]
  rw [sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul, Nat.cast_sub hM]
  push_cast
  ring

lemma pairs_bound (k : ℕ) : (𝔼 a, pairs k a) ≤ (L : ℝ) * ((L : ℝ) - 1) / 2 * (b k) ^ 2 := by
  unfold pairs
  rw [← mul_expect, expect_sum_comm]
  have hsum : (∑ i : Bin, 𝔼 a : Assignment, ∑ j ∈ univ.erase i, hit k (load a i) * hit k (load a j)) ≤
      (L : ℝ) * ((L : ℝ) - 1) * (b k) ^ 2 := by
    calc _ ≤ ∑ i : Bin, ∑ _j ∈ univ.erase i, (b k) ^ 2 := by
          apply sum_le_sum
          intro i _
          rw [expect_sum_comm]
          exact sum_le_sum fun j hj => pair_tail i j (Ne.symm (mem_erase.mp hj).1) k
      _ = (L : ℝ) * ((L : ℝ) - 1) * (b k) ^ 2 :=
          sum_erase_const_gen L (by norm_num [L]) ((b k) ^ 2)
  linarith

lemma pairs_ge_one (k : ℕ) (a : Assignment) {i j : Bin} (hne : i ≠ j)
    (hi : k ≤ load a i) (hj : k ≤ load a j) : 1 ≤ pairs k a := by
  unfold pairs
  have h1 : (1 : ℝ) ≤ ∑ x ∈ univ.erase i, hit k (load a i) * hit k (load a x) := by
    refine le_trans ?_ (single_le_sum (fun _ _ => mul_nonneg (hit_nn _ _) (hit_nn _ _))
      (mem_erase.mpr ⟨hne.symm, mem_univ j⟩))
    simp [hit, hi, hj]
  have h2 : (1 : ℝ) ≤ ∑ x ∈ univ.erase j, hit k (load a j) * hit k (load a x) := by
    refine le_trans ?_ (single_le_sum (fun _ _ => mul_nonneg (hit_nn _ _) (hit_nn _ _))
      (mem_erase.mpr ⟨hne, mem_univ i⟩))
    simp [hit, hi, hj]
  have hpair : ({i, j} : Finset Bin) ⊆ univ := subset_univ _
  have hsum : (2 : ℝ) ≤ ∑ u : Bin, ∑ x ∈ univ.erase u, hit k (load a u) * hit k (load a x) := by
    calc (2 : ℝ) ≤ (∑ x ∈ univ.erase i, hit k (load a i) * hit k (load a x)) +
            (∑ x ∈ univ.erase j, hit k (load a j) * hit k (load a x)) := by linarith
      _ = ∑ u ∈ ({i, j} : Finset Bin), ∑ x ∈ univ.erase u, hit k (load a u) * hit k (load a x) := by
            rw [sum_pair hne]
      _ ≤ _ := sum_le_sum_of_subset_of_nonneg hpair
            (fun _ _ _ => sum_nonneg fun _ _ => mul_nonneg (hit_nn _ _) (hit_nn _ _))
  linarith

/-- Count of instances reaching load k -/
def highCount (k : ℕ) (a : Assignment) : ℝ := ∑ i : Bin, hit k (load a i)

lemma highCount_nn (k : ℕ) (a : Assignment) : 0 ≤ highCount k a :=
  sum_nonneg fun _ _ => hit_nn _ _

lemma highCount_bound (k : ℕ) : (𝔼 a, highCount k a) ≤ L * b k := by
  unfold highCount
  rw [expect_sum_comm]
  simpa only [sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul] using
    sum_le_sum (s := univ) (fun i _ => marginal_tail i k)

lemma pairs_eq_choose_highCount (k : ℕ) (a : Assignment) :
    pairs k a = highCount k a * (highCount k a - 1) / 2 := by
  unfold pairs highCount
  have hsq : ∀ i : Bin, hit k (load a i) * hit k (load a i) = hit k (load a i) := by
    intro i; unfold hit; split <;> norm_num
  have hsum : (∑ i : Bin, ∑ j ∈ univ.erase i, hit k (load a i) * hit k (load a j)) =
      (∑ i : Bin, hit k (load a i)) * (∑ j : Bin, hit k (load a j)) - ∑ i : Bin, hit k (load a i) := by
    rw [sum_mul]
    have h1 : ∀ i : Bin, (∑ j ∈ univ.erase i, hit k (load a i) * hit k (load a j)) =
        hit k (load a i) * (∑ j : Bin, hit k (load a j)) - hit k (load a i) := by
      intro i
      rw [← mul_sum, ← add_sum_erase _ _ (mem_univ i), mul_add, hsq i]
      ring
    simp_rw [h1, sum_sub_distrib]
  rw [hsum]
  ring

/-- Bonferroni lower-bound inequality: for any natural N ≤ K, N - K*(K-1)/2 ≤ 1 -/
lemma bonferroni_nat (N K : ℕ) (hNK : N ≤ K) :
    (N : ℝ) - (K : ℝ) * ((K : ℝ) - 1) / 2 ≤ 1 := by
  have h1 : (N : ℝ) ≤ (K : ℝ) := by exact_mod_cast hNK
  have h2 : (0 : ℝ) ≤ ((K : ℝ) - 1) * ((K : ℝ) - 2) := by
    rcases K with _ | _ | K
    · norm_num
    · norm_num
    · have : (0 : ℝ) ≤ (K : ℝ) := Nat.cast_nonneg K
      push_cast
      nlinarith
  nlinarith

lemma one_large_21 (a : Assignment)
    (hno2 : ∀ i j : Bin, i ≠ j → ¬ (21 ≤ load a i ∧ 21 ≤ load a j)) :
    ∃ i, ∀ k, k ≠ i → load a k ≤ 20 := by
  by_cases h : ∃ i, 21 ≤ load a i
  · obtain ⟨i, hi⟩ := h
    refine ⟨i, fun k hk => ?_⟩
    by_contra! he
    exact hno2 k i hk ⟨he, hi⟩
  · push Not at h
    exact ⟨⟨0, by norm_num [L]⟩, fun k _ => Nat.le_of_lt_succ (h k)⟩

lemma score_bound_27 (a : Assignment) (hall : ∀ i, load a i ≤ 27)
    (hno2 : ∀ i j : Bin, i ≠ j → ¬ (21 ≤ load a i ∧ 21 ≤ load a j)) :
    1000 * envelope a ≤ xDiff 27 + score a := by
  obtain ⟨i, hi⟩ := one_large_21 a hno2
  have eq : 1000 * envelope a = ∑ j, xDiff (load a j) := by
    simp only [envelope, xDiff, mul_sum]
  rw [eq, score, ← add_sum_erase _ _ (mem_univ i)]
  have hrest : ∑ k ∈ univ.erase i, xDiff (load a k) =
      ∑ k ∈ univ.erase i, xDiff (min (load a k) 20) := by
    apply sum_congr rfl
    intro k hk
    rw [min_eq_left (hi k (mem_erase.mp hk).1)]
  rw [hrest]
  exact add_le_add (xDiff_mono (hall i))
    (sum_le_sum_of_subset_of_nonneg (erase_subset _ _) (fun _ _ _ => xDiff_nn _))

lemma diffuse_arith (e s p21 : ℝ) (hp : 0 ≤ p21) (h1 : (1999 : ℝ) / 1000 < e)
    (h2 : 1000 * e ≤ xDiff 27 + s) :
    (1 : ℝ) ≤ p21 + exp s / exp 536 := by
  have hw : xDiff 27 + 536 < 1000 * ((1999 : ℝ) / 1000) := by norm_num [xDiff, v, D]
  have h3 : (536 : ℝ) ≤ s := by linarith
  exact le_trans ((one_le_div (exp_pos _)).mpr (exp_le_exp.mpr h3)) (le_add_of_nonneg_left hp)

lemma diffuse_majorant (a : Assignment) :
    (if (∀ i, load a i ≤ 27) ∧ (1999 : ℝ) / 1000 < envelope a then (1 : ℝ) else 0) ≤
      pairs 21 a + exp (score a) / exp 536 := by
  have hp := pairs_nn 21 a
  have he := div_nonneg (exp_pos (score a)).le (exp_pos 536).le
  split
  · rename_i h
    by_cases hno2 : ∀ i j : Bin, i ≠ j → ¬ (21 ≤ load a i ∧ 21 ≤ load a j)
    · exact diffuse_arith (envelope a) (score a) (pairs 21 a) hp h.2 (score_bound_27 a h.1 hno2)
    · push Not at hno2
      obtain ⟨i, j, hne, hi, hj⟩ := hno2
      exact le_trans (pairs_ge_one 21 a hne hi hj) (le_add_of_nonneg_right he)
  · exact add_nonneg hp he

/-- Total diffuse exception probability (all loads ≤ 27 yet envelope > 1.999) -/
theorem diffuse_bound :
    (𝔼 a : Assignment,
      if (∀ i, load a i ≤ 27) ∧ (1999 : ℝ) / 1000 < envelope a then (1 : ℝ) else 0) ≤
      1 / (2 : ℝ) ^ 400 + (L : ℝ) * ((L : ℝ) - 1) / 2 * (b 21) ^ 2 := by
  refine (expect_le_expect fun a _ => diffuse_majorant a).trans ?_
  rw [expect_add_distrib, ← expect_div, add_comm]
  have h2 := (div_le_div_of_nonneg_right exponential_mean (exp_pos _).le).trans exponential_tail_536
  exact add_le_add h2 (pairs_bound 21)

end ForsReversal
