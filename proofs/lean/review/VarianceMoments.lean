-- SPDX-License-Identifier: MIT
-- PRF-000022 / TASK-031021
import VarianceLeaves

/-!
# Conditional second moments and total variance

Every average is over a finite uniform space. The outer average samples
the labels, the inner one samples the independent leaf columns. Scaling
by D stays explicit throughout.
-/

open Finset
open scoped BigOperators
noncomputable section
namespace DrawVariance

variable {n l k t : ℕ}

def f (t k m : ℕ) : ℝ := u₁ t m ^ k
def g (t k m : ℕ) : ℝ := u₂ t m ^ k

def size (a : Labels n l) (i : Fin l) (w : Table k n t) : ℝ :=
  ∏ c, leaves a i (w c)

def X (D : ℝ) (a : Labels n l) (w : Table k n t) : ℝ :=
  (∑ i, size a i w) / D

def Y (t k : ℕ) (D : ℝ) (a : Labels n l) : ℝ :=
  (∑ i, f t k (count a i)) / D

def noise (t k : ℕ) (D : ℝ) (a : Labels n l) : ℝ :=
  𝔼 w : Table k n t, (X D a w - Y t k D a)^2

def B (n l t k : ℕ) (D : ℝ) : ℝ := 𝔼 a : Labels n l, noise t k D a

def variance {J : Type} [Fintype J] (F : J → ℝ) : ℝ :=
  (𝔼 z, (F z)^2) - (𝔼 z, F z)^2

def total (n l t k : ℕ) (D : ℝ) : ℝ :=
  (𝔼 a : Labels n l, 𝔼 w : Table k n t, (X D a w)^2) -
  (𝔼 a : Labels n l, 𝔼 w : Table k n t, X D a w)^2

variable [NeZero t]

theorem given_labels (k : ℕ) (D : ℝ) (a : Labels n l) :
    (𝔼 w : Table k n t, X D a w) = Y t k D a := by
  unfold X Y size
  rw [← expect_div, expect_sum_comm]
  apply congrArg (fun z : ℝ => z / D)
  apply sum_congr rfl
  intro i _
  rw [iid k (fun z : Column n t => leaves a i z), leaf_first]
  rfl

lemma size_sq (k : ℕ) (a : Labels n l) (i : Fin l) :
    (𝔼 w : Table k n t, size a i w * size a i w) = g t k (count a i) := by
  simp only [size, ← sq, ← prod_pow]
  rw [iid k (fun z : Column n t => leaves a i z ^ 2), leaf_second]
  rfl

lemma size_pair (k : ℕ) (a : Labels n l) {i j : Fin l} (ne : i ≠ j) :
    (𝔼 w : Table k n t, size a i w * size a j w) =
      f t k (count a i) * f t k (count a j) := by
  simp only [size, ← prod_mul_distrib]
  rw [iid k (fun z : Column n t => leaves a i z * leaves a j z), leaf_cross a ne, mul_pow]
  rfl

lemma conditional_difference (k : ℕ) (D : ℝ) (a : Labels n l) :
    noise t k D a = (𝔼 w : Table k n t, (X D a w)^2) - Y t k D a ^ 2 := by
  have h (w : Table k n t) : (X D a w - Y t k D a)^2 =
      X D a w ^ 2 - (2 * Y t k D a) * X D a w + Y t k D a ^ 2 := by ring
  simp only [noise, h, expect_add_distrib, expect_sub_distrib, ← mul_expect,
    given_labels, expect_const, univ_nonempty]
  ring

/-- Only the diagonal survives the conditional covariance subtraction. -/
theorem noise_formula (k : ℕ) (D : ℝ) (a : Labels n l) :
    noise t k D a = (∑ i, (g t k (count a i) - f t k (count a i)^2)) / D^2 := by
  rw [conditional_difference]
  unfold X Y
  simp only [div_pow, ← expect_div, ← sub_div]
  apply congrArg (fun z : ℝ => z / D^2)
  simp only [sq, mixed_sum, expect_sum_comm, ← sum_sub_distrib]
  apply sum_congr rfl
  intro i _
  rw [sum_eq_single i]
  · rw [size_sq]
  · intro j _ h
    rw [size_pair k a (Ne.symm h), sub_self]
  · simp

theorem total_variance (n l k : ℕ) (D : ℝ) :
    total n l t k D = B n l t k D + variance (Y (n := n) (l := l) t k D) := by
  simp only [total, B, conditional_difference, variance, given_labels, expect_sub_distrib]
  ring

/-- Recover the usual centered definition. -/
lemma variance_eq {J : Type} [Fintype J] [Nonempty J] (F : J → ℝ) :
    variance F = 𝔼 z, (F z - 𝔼 y, F y)^2 := by
  let m := 𝔼 y, F y
  have h (z : J) : (F z - m)^2 = F z ^ 2 - (2*m) * F z + m^2 := by ring
  change _ = 𝔼 z, (F z - m)^2
  simp only [h, expect_add_distrib, expect_sub_distrib, ← mul_expect, expect_const,
    univ_nonempty, variance]
  unfold m
  ring

end DrawVariance
end
