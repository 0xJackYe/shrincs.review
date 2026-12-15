import ForsCounts

/-! Exponential bound for loads capped at twenty -/
open Finset Real
open scoped BigOperators
noncomputable section
namespace Fors

/-- Contribution of a load to the exponential argument before clipping -/
def x (j : ℕ) : ℝ := 1000 * (j : ℝ)^10 / D

lemma Dpos : 0 < D := by norm_num [D]

lemma x_mono : Monotone x := by
  intro i j h
  unfold x
  exact div_le_div_of_nonneg_right
    (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (by positivity) (by exact_mod_cast h) _)
    (by norm_num)) Dpos.le

lemma x_nn (j : ℕ) : 0 ≤ x j := div_nonneg (by positivity) Dpos.le

def exponent (j : ℕ) := if j ≤ 16 then 8 else if j ≤ 18 then 26 else if j ≤ 19 then 44 else 73

def u (j : ℕ) : ℝ := if j ≤ 13 then x j + (x j)^2 else 3 ^ exponent j

lemma u_nn (j : ℕ) : 0 ≤ u j := by
  unfold u
  split
  · exact add_nonneg (x_nn _) (sq_nonneg _)
  · positivity

lemma exp_small (y : ℝ) (h : 0 ≤ y) (hy : y ≤ 1) : exp y ≤ 1 + (y + y^2) := by
  have t := (le_abs_self _).trans (abs_exp_sub_one_sub_id_le (by rwa [abs_of_nonneg h]))
  linarith

lemma exp_large (y : ℝ) (k : ℕ) (h : y ≤ k) : exp y ≤ 3^k := by
  have ht : exp 1 ≤ 3 := by linarith [exp_small 1 (by norm_num) le_rfl]
  have ht' := exp_le_exp.mpr h
  rw [← mul_one (k : ℝ), exp_nat_mul] at ht'
  exact ht'.trans (pow_le_pow_left₀ (exp_pos _).le ht _)

lemma exp_term (j : ℕ) (hj : j ≤ 20) : exp (x j) ≤ 1 + u j := by
  unfold u
  split
  · rename_i h
    exact exp_small _ (x_nn j) ((x_mono h).trans (by norm_num [x, D]))
  · refine (exp_large _ _ ?_).trans (le_add_of_nonneg_left zero_le_one)
    unfold exponent
    split_ifs with h₁ h₂ h₃
    · exact (x_mono h₁).trans (by norm_num [x, D])
    · exact (x_mono h₂).trans (by norm_num [x, D])
    · exact (x_mono h₃).trans (by norm_num [x, D])
    · exact (x_mono hj).trans (by norm_num [x, D])

def cost : ℝ := ∑ j ∈ range 21, u j * b j

set_option maxHeartbeats 2000000 in
lemma cost_bound : L * cost ≤ 220 := by
  norm_num [cost, sum_range_succ, u, x, D, b, L, exponent, Nat.factorial]

def clipped (m : ℕ) : ℝ := exp (x (min m 20))

lemma clipped_majorant (m : ℕ) :
    clipped m ≤ 1 + ∑ j ∈ range 21, u j * hit j m := by
  have h := min_le_right m 20
  refine (exp_term _ h).trans (add_le_add le_rfl ?_)
  have ht : hit (min m 20) m = 1 := if_pos (min_le_left _ _)
  have hmem : min m 20 ∈ range 21 := mem_range.mpr (by omega)
  simpa only [ht, mul_one] using single_le_sum (f := fun j => u j * hit j m)
    (fun j _ => mul_nonneg (u_nn _) (hit_nn _ _)) hmem

lemma clipped_mean (i : Bin) : (𝔼 a : Assignment, clipped (load a i)) ≤ exp cost := by
  refine le_trans (expect_le_expect fun a _ => clipped_majorant (load a i)) ?_
  rw [expect_add_distrib, Fintype.expect_const, expect_sum_comm, add_comm]
  refine le_trans (add_le_add ?_ le_rfl) (add_one_le_exp cost)
  apply sum_le_sum
  intro j _
  rw [← mul_expect]
  exact mul_le_mul_of_nonneg_left (marginal_tail _ _) (u_nn _)

/-- Sum of the clipped contributions in the exponent -/
def score (a : Assignment) := ∑ i, x (min (load a i) 20)

lemma exponential_mean : (𝔼 a, exp (score a)) ≤ exp 220 := by
  have hm : Monotone clipped := fun _ _ h => exp_le_exp.mpr (x_mono (min_le_min_right 20 h))
  simp only [score, exp_sum]
  refine le_trans (comparison p univ (fun _ : Bin => clipped)
    (fun _ _ => (exp_pos _).le) (fun _ => hm)) ?_
  refine le_trans (prod_le_prod (fun _ _ => expect_nonneg fun _ _ => (exp_pos _).le)
    (fun i _ => clipped_mean i)) ?_
  rw [prod_const, card_univ, Fintype.card_fin, ← exp_nat_mul]
  exact exp_le_exp.mpr cost_bound

lemma exponential_tail : exp 220 / exp 394 ≤ 1 / (2:ℝ)^210 := by
  have h : 2 ≤ exp (4/5) := by
    have h₀ := add_one_le_exp (1/5)
    have h₁ := pow_le_pow_left₀ (by norm_num) h₀ 4
    rw [← exp_nat_mul] at h₁
    norm_num at h₁
    linarith
  rw [← exp_sub, show (220:ℝ) - 394 = -(174:ℝ) by norm_num, exp_neg, one_div]
  apply (inv_le_inv₀ (exp_pos _) (by positivity)).mpr
  have h₂ := pow_le_pow_left₀ (by norm_num) h 210
  rw [← exp_nat_mul] at h₂
  exact h₂.trans (exp_le_exp.mpr (by norm_num))

end Fors
