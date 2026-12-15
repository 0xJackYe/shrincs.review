-- SPDX-License-Identifier: MIT
-- PRF-000022 / TASK-031021
import VarianceInteractions

/-!
# Exact expansion in subsets of label arguments

The same coefficients also give a short evaluation of the finite
differences. No sum over an exponentially large table is evaluated.
-/

open Finset
open scoped BigOperators
noncomputable section
namespace DrawVariance

variable {l n t k : ℕ}

def coef (t k j : ℕ) : ℝ := (t:ℝ)^k * (-1:ℝ)^j * k.choose j
def base (t j : ℕ) : ℝ := a₁ t ^ j

lemma expand_f (t k m : ℕ) :
    f t k m = ∑ j ∈ range (k + 1), coef t k j * base t j ^ m := by
  unfold f u₁
  rw [mul_pow, show 1 - a₁ t ^ m = -(a₁ t ^ m) + 1 by ring, add_pow, mul_sum]
  apply sum_congr rfl
  intro j _
  unfold coef base
  rw [one_pow, neg_eq_neg_one_mul (a₁ t ^ m), mul_pow, pow_right_comm (a₁ t) m j]
  ring

def d (n l t k r : ℕ) : ℝ :=
  ∑ j ∈ range (k+1), coef t k j * (base t j - 1)^r * pg (n-r) l (base t j)

/-- Each binary row factor splits into a constant and a centered term. -/
theorem centered_power (a : Labels n l) (i : Fin l) (x : ℝ) :
    x ^ count a i = ∑ S ∈ (univ : Finset (Fin n)).powerset,
      ((x-1)^S.card * pg (n-S.card) l x) * basis S i a := by
  have e (r : Fin n) : 1 + (x - 1) * ind i (a r) =
      (x - 1) * center i (a r) + (1 + (x - 1) * h l) := by
    unfold center
    ring
  rw [by_row]
  simp only [e]
  rw [prod_add]
  apply sum_congr rfl
  intro S hS
  rw [prod_mul_distrib, prod_const, prod_const,
    card_sdiff_of_subset (mem_powerset.mp hS), card_univ, Fintype.card_fin]
  unfold basis pg h
  ring

lemma expand_label (t k : ℕ) (a : Labels n l) (i : Fin l) :
    f t k (count a i) = ∑ S ∈ (univ : Finset (Fin n)).powerset,
      d n l t k S.card * basis S i a := by
  rw [expand_f]
  simp only [centered_power, mul_sum]
  rw [sum_comm]
  apply sum_congr rfl
  intro S _
  rw [d, sum_mul]
  apply sum_congr rfl
  intro j _
  ring

def component (t k : ℕ) (D : ℝ) (S : Finset (Fin n)) (a : Labels n l) : ℝ :=
  d n l t k S.card / D * block S a

theorem expansion (t k : ℕ) (D : ℝ) (a : Labels n l) :
    Y t k D a = ∑ S ∈ (univ : Finset (Fin n)).powerset, component t k D S a := by
  unfold Y
  simp_rw [expand_label t k]
  rw [sum_comm, div_eq_mul_inv, sum_mul]
  apply sum_congr rfl
  intro S _
  rw [← mul_sum, component, block]
  ring

variable [NeZero l]

/-- The forward difference on integer loads. -/
def delta : ℕ → (ℕ → ℝ) → ℕ → ℝ
  | 0, F => F
  | r+1, F => fun m => delta r F (m+1) - delta r F m

lemma delta_expansion (t k r m : ℕ) :
    delta r (f t k) m =
      ∑ j ∈ range (k+1), coef t k j * (base t j - 1)^r * base t j ^ m := by
  induction r generalizing m with
  | zero => simp only [delta, expand_f, pow_zero, mul_one]
  | succ r ih =>
    simp only [delta, ih, ← sum_sub_distrib]
    apply sum_congr rfl
    intro j _
    rw [pow_succ, pow_succ]
    ring

theorem coefficient_mean (n t k r : ℕ) (i : Fin l) :
    d n l t k r =
      𝔼 a : Labels (n-r) l, delta r (f t k) (count a i) := by
  simp only [delta_expansion, expect_sum_comm, ← mul_expect, load_mean, d]

theorem centered (t k : ℕ) (D : ℝ) {S : Finset (Fin n)} {r : Fin n}
    (hr : r ∈ S) (a : Labels n l) :
    (𝔼 z, component t k D S (Function.update a r z)) = 0 := by
  simp only [component, ← mul_expect, block_centered hr, mul_zero]

theorem orthogonal (t k : ℕ) (D : ℝ) {S U : Finset (Fin n)} (hne : S ≠ U) :
    (𝔼 a : Labels n l, component t k D S a * component t k D U a) = 0 := by
  have e (a : Labels n l) : component t k D S a * component t k D U a =
      (d n l t k S.card / D * (d n l t k U.card / D)) * (block S a * block U a) := by
    unfold component
    ring
  simp only [e, ← mul_expect, block_orthogonal hne, mul_zero]

theorem singleton_vanishes (t k : ℕ) (D : ℝ) (r : Fin n) (a : Labels n l) :
    component t k D {r} a = 0 := by
  rw [component, first_zero, mul_zero]

end DrawVariance
end
