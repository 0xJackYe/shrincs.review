-- SPDX-License-Identifier: MIT
-- PRF-000022 / TASK-031021
import VarianceOrders

/-!
# Finite formulas covering every load and every interaction order

Single and two-label probability generating functions let us compute
the denominator without dropping any summands. The second moment of
one column is a linear combination of three exponentials in the load.
-/

open Finset
open scoped BigOperators
noncomputable section
namespace DrawVariance

def weight (t k i j : ℕ) : ℝ :=
  ((t:ℝ) - 2 * (t:ℝ)^2)^j * ((t:ℝ) * ((t:ℝ)-1))^(i-j) *
    i.choose j * ((t:ℝ)^2)^(k-i) * k.choose i

def atom (t i j : ℕ) := base t j * a₂ t ^ (i-j)

def E₂ (n l t k : ℕ) : ℝ :=
  ∑ i ∈ range (k+1), ∑ j ∈ range (i+1), weight t k i j * pg n l (atom t i j)

def Epair (n l t k : ℕ) : ℝ :=
  ∑ i ∈ range (k+1), ∑ j ∈ range (k+1),
    coef t k i * coef t k j * pg₂ n l (base t i) (base t j)

lemma expand_g (t k m : ℕ) :
    g t k m =
    ∑ i ∈ range (k+1), ∑ j ∈ range (i+1), weight t k i j * atom t i j ^ m := by
  have e : u₂ t m = (((t:ℝ) - 2 * (t:ℝ)^2) * a₁ t ^ m +
      ((t:ℝ)*((t:ℝ)-1)) * a₂ t ^ m) + (t:ℝ)^2 := by
    unfold u₂ u₁
    ring
  rw [g, e, add_pow]
  apply sum_congr rfl
  intro i _
  rw [add_pow, sum_mul, sum_mul]
  apply sum_congr rfl
  intro j _
  unfold weight atom base
  rw [mul_pow, mul_pow, mul_pow, pow_right_comm (a₁ t) m j, pow_right_comm (a₂ t) m (i-j)]
  ring

variable {l : ℕ} [NeZero l]

lemma avg_g (n t k : ℕ) (i : Fin l) :
    (𝔼 a : Labels n l, g t k (count a i)) = E₂ n l t k := by
  simp only [expand_g, expect_sum_comm, ← mul_expect, load_mean, E₂]

lemma avg_f2 (n t k : ℕ) (i : Fin l) :
    (𝔼 a : Labels n l, f t k (count a i)^2) = d n l t (2*k) 0 := by
  have e (m : ℕ) : f t k m ^ 2 = f t (2*k) m := by
    unfold f
    rw [Nat.mul_comm, pow_mul]
  simp only [e]
  exact (coefficient_mean n t (2*k) 0 i).symm

lemma avg_f_pair (n t k : ℕ) {i j : Fin l} (ne : i ≠ j) :
    (𝔼 a : Labels n l, f t k (count a i) * f t k (count a j)) = Epair n l t k := by
  have e (a : Labels n l) :
      f t k (count a i) * f t k (count a j) =
      ∑ r ∈ range (k+1), ∑ s ∈ range (k+1),
        coef t k r * coef t k s * (base t r ^ count a i * base t s ^ count a j) := by
    rw [expand_f, expand_f, sum_mul]
    apply sum_congr rfl
    intro r _
    rw [mul_sum]
    apply sum_congr rfl
    intro s _
    ring
  simp only [e, expect_sum_comm, ← mul_expect, load_pair n ne, Epair]

/-- All loads are included in each expectation. -/
def bClosed (n l t k : ℕ) (D : ℝ) : ℝ :=
  (l:ℝ) * (E₂ n l t k - d n l t (2*k) 0) / D^2

def totalClosed (n l t k : ℕ) (D : ℝ) : ℝ :=
  ((l:ℝ) * E₂ n l t k + l * ((l:ℝ) - 1) * Epair n l t k) / D^2 -
    ((l:ℝ) * d n l t k 0 / D)^2

theorem noise_closed (n l t k : ℕ) [NeZero l] [NeZero t] (D : ℝ) :
    B n l t k D = bClosed n l t k D := by
  simp only [B, noise_formula, ← expect_div, expect_sum_comm, expect_sub_distrib,
    avg_g, avg_f2, sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul, bClosed]

lemma averaged_square (n l t k : ℕ) [NeZero l] (D : ℝ) :
    (𝔼 a : Labels n l, (Y t k D a)^2) =
    ((l:ℝ) * d n l t (2*k) 0 + l * ((l:ℝ)-1) * Epair n l t k) / D^2 := by
  have e (i j : Fin l) :
      (𝔼 a : Labels n l, f t k (count a i) * f t k (count a j)) =
      if i = j then d n l t (2*k) 0 else Epair n l t k := by
    split
    · rename_i he
      subst j
      simp only [← sq, avg_f2]
    · rename_i ne
      exact avg_f_pair n t k ne
  unfold Y
  simp only [div_pow, ← expect_div]
  apply congrArg (fun z : ℝ => z / D^2)
  simpa only [Fintype.card_fin] using
    diag_avg (Fin l) (Labels n l) (fun i a => f t k (count a i))
      (d n l t (2*k) 0) (Epair n l t k) e

theorem total_closed (n l t k : ℕ) [NeZero l] [NeZero t] (D : ℝ) :
    total n l t k D = totalClosed n l t k D := by
  rw [total_variance, noise_closed, variance, Y_mean, averaged_square]
  unfold totalClosed bClosed
  ring

end DrawVariance
end
