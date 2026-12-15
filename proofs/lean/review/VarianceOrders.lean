-- SPDX-License-Identifier: MIT
-- PRF-000022 / TASK-031021
import VarianceExpansion

/-!
# Sum of the variances at each order

Order counts participating rows. A row subset of size r has the
same second moment as every other subset of size r. The empty
subset supplies the mean and drops out of the variance.
-/

open Finset
open scoped BigOperators
noncomputable section
namespace DrawVariance

variable {l n : ℕ} [NeZero l]

def V (n l t k : ℕ) (D : ℝ) (r : ℕ) : ℝ :=
  (n.choose r : ℝ) * ((d n l t k r / D)^2 * gram l r)

theorem Y_mean (n l t k : ℕ) [NeZero l] (D : ℝ) :
    (𝔼 a : Labels n l, Y t k D a) = l * d n l t k 0 / D := by
  unfold Y
  rw [← expect_div, expect_sum_comm]
  have e (i : Fin l) : (𝔼 a : Labels n l, f t k (count a i)) = d n l t k 0 :=
    (coefficient_mean n t k 0 i).symm
  simp only [e, sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul]

lemma component_sq (t k : ℕ) (D : ℝ) (S : Finset (Fin n)) :
    (𝔼 a : Labels n l, component t k D S a ^ 2) =
      (d n l t k S.card / D)^2 * gram l S.card := by
  simp only [component, mul_pow, ← mul_expect, block_sq]

theorem order_sum (n l t k : ℕ) [NeZero l] (D : ℝ) (r : ℕ) :
    (∑ S ∈ powersetCard r (univ : Finset (Fin n)),
      𝔼 a : Labels n l, (component t k D S a)^2) = V n l t k D r := by
  let c := (d n l t k r / D)^2 * gram l r
  have e : ∀ S ∈ powersetCard r (univ : Finset (Fin n)),
      (𝔼 a : Labels n l, component t k D S a ^ 2) = c := by
    intro S hs
    rw [component_sq, (mem_powersetCard.mp hs).2]
  rw [sum_eq_card_nsmul e, card_powersetCard, card_univ, Fintype.card_fin,
    nsmul_eq_mul]
  rfl

theorem Y_square (n l t k : ℕ) [NeZero l] (D : ℝ) :
    (𝔼 a : Labels n l, Y t k D a ^ 2) = ∑ r ∈ range (n+1), V n l t k D r := by
  have e (S : Finset (Fin n)) :
      (∑ U ∈ (univ : Finset (Fin n)).powerset,
        𝔼 a : Labels n l, component t k D S a * component t k D U a) =
      (d n l t k S.card / D)^2 * gram l S.card := by
    rw [sum_eq_single S]
    · simp_rw [← sq, component_sq]
    · intro U _ hu
      exact orthogonal t k D hu.symm
    · simp
  have expand_sq (s : Finset (Finset (Fin n))) (F : Finset (Fin n) → ℝ) :
      (∑ S ∈ s, F S)^2 = ∑ S ∈ s, ∑ U ∈ s, F S * F U := by
    rw [sq, sum_mul]
    simp only [mul_sum]
  simp only [expansion, expand_sq, expect_sum_comm, e]
  simpa only [card_univ, Fintype.card_fin, nsmul_eq_mul, V] using
    sum_powerset_apply_card (x := (univ : Finset (Fin n)))
      (fun r => (d n l t k r / D)^2 * gram l r)

lemma V_const (n l t k : ℕ) (D : ℝ) :
    V n l t k D 0 = ((l:ℝ) * d n l t k 0 / D)^2 := by
  simp only [V, gram, pow_zero, Nat.choose_zero_right, Nat.cast_one]
  ring

theorem V_one (n l t k : ℕ) [NeZero l] (D : ℝ) : V n l t k D 1 = 0 := by
  have hl : (l:ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (NeZero.ne l)
  have h1 : gram l 1 = 0 := by
    unfold gram h
    rw [pow_one, pow_one]
    field_simp
    ring
  simp only [V, h1, mul_zero]

theorem decomposition (n l t k : ℕ) [NeZero l] [NeZero t] (D : ℝ) :
    total n l t k D =
      B n l t k D + ∑ r ∈ (range (n+1)).erase 0, V n l t k D r := by
  rw [total_variance, variance, Y_square, Y_mean,
    ← add_sum_erase _ _ (show 0 ∈ range (n+1) by simp), V_const]
  ring

end DrawVariance
end
