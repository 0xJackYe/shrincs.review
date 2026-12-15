-- SPDX-License-Identifier: MIT
-- PRF-000022 / TASK-031021
import VarianceMoments

/-!
# Orthogonal subspaces indexed by sets of row positions

A centered factor has mean zero in its own argument. Products for
different subsets have inner product zero because some row occurs
in exactly one subset.
-/

open Finset
open scoped BigOperators
noncomputable section
namespace DrawVariance

variable {l n : ℕ}

def h (l : ℕ) : ℝ := 1 / l

def center (i z : Fin l) : ℝ := ind i z - h l

def basis (S : Finset (Fin n)) (i : Fin l) (a : Labels n l) : ℝ :=
  ∏ r ∈ S, center i (a r)

def block (S : Finset (Fin n)) (a : Labels n l) : ℝ := ∑ i, basis S i a

def gram (l r : ℕ) : ℝ :=
  l * (h l * (1 - h l))^r + l * ((l:ℝ) - 1) * (-(h l)^2)^r

variable [NeZero l]

lemma center_avg (i : Fin l) : (𝔼 z, center i z) = 0 := by
  simp [center, expect_sub_distrib, ind_avg, h]

lemma center_cov (i j : Fin l) :
    (𝔼 z, center i z * center j z) =
      if i = j then h l * (1 - h l) else -(h l)^2 := by
  have e (z : Fin l) : center i z * center j z =
      ind i z * ind j z - h l * ind i z - h l * ind j z + h l ^ 2 := by
    unfold center
    ring
  simp only [e, expect_sub_distrib, expect_add_distrib, ← mul_expect, ind_avg,
    ind_diag, expect_const, univ_nonempty, Fintype.card_fin, h]
  split <;> ring

lemma center_sum (z : Fin l) : ∑ i, center i z = 0 := by
  have hl : (l:ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (NeZero.ne l)
  simp [center, sum_sub_distrib, ind, h, hl]

lemma first_zero (r : Fin n) (a : Labels n l) : block {r} a = 0 := by
  simpa only [block, basis, prod_singleton] using center_sum (a r)

lemma block_centered {S : Finset (Fin n)} {r : Fin n} (hr : r ∈ S)
    (a : Labels n l) : (𝔼 z, block S (Function.update a r z)) = 0 := by
  unfold block
  rw [expect_sum_comm]
  apply sum_eq_zero
  intro i _
  have e (z : Fin l) : basis S i (Function.update a r z) =
      center i z * basis (S.erase r) i a := by
    unfold basis
    rw [← mul_prod_erase _ _ hr, Function.update_self]
    congr 1
    apply prod_congr rfl
    intro b hb
    rw [Function.update_of_ne (mem_erase.mp hb).1]
  simp only [e, ← expect_mul, center_avg, zero_mul]

def factor (S : Finset (Fin n)) (i : Fin l) (r : Fin n) (z : Fin l) :=
  if r ∈ S then center i z else 1

omit [NeZero l] in
lemma basis_all (S : Finset (Fin n)) (i : Fin l) (a : Labels n l) :
    basis S i a = ∏ r, factor S i r (a r) := by
  unfold basis factor
  rw [← prod_filter, filter_mem_eq_inter, univ_inter]

lemma block_avg {S : Finset (Fin n)} (hs : S.Nonempty) :
    (𝔼 a : Labels n l, block S a) = 0 := by
  obtain ⟨r,hr⟩ := hs
  unfold block
  rw [expect_sum_comm]
  apply sum_eq_zero
  intro i _
  simp only [basis_all]
  rw [separated (factor S i)]
  apply prod_eq_zero (mem_univ r)
  simp only [factor, if_pos hr, center_avg]

lemma basis_orthogonal {S U : Finset (Fin n)} (hne : S ≠ U) (i j : Fin l) :
    (𝔼 a : Labels n l, basis S i a * basis U j a) = 0 := by
  simp only [basis_all, ← prod_mul_distrib]
  rw [separated (fun r z => factor S i r z * factor U j r z)]
  have : ∃ r, ¬ (r ∈ S ↔ r ∈ U) := by
    by_contra! hn
    exact hne (Finset.ext hn)
  obtain ⟨r,hr⟩ := this
  apply prod_eq_zero (mem_univ r)
  by_cases e : r ∈ S <;> by_cases d : r ∈ U <;>
    simp_all only [factor, if_pos, if_neg, mul_one, one_mul, center_avg, not_true_eq_false,
      iff_self, not_false_eq_true]

theorem block_orthogonal {S U : Finset (Fin n)} (hne : S ≠ U) :
    (𝔼 a : Labels n l, block S a * block U a) = 0 := by
  simp [block, mixed_sum, expect_sum_comm, basis_orthogonal hne]

lemma basis_pair (S : Finset (Fin n)) (i j : Fin l) :
    (𝔼 a : Labels n l, basis S i a * basis S j a) =
      if i = j then (h l * (1 - h l))^S.card else (-(h l)^2)^S.card := by
  simp only [basis_all, ← prod_mul_distrib]
  rw [separated (fun r z => factor S i r z * factor S j r z)]
  have e (r : Fin n) : (𝔼 z, factor S i r z * factor S j r z) =
      if r ∈ S then (𝔼 z, center i z * center j z) else 1 := by
    by_cases hr : r ∈ S <;> simp [factor, hr]
  simp only [e, ← prod_filter, filter_mem_eq_inter, univ_inter, prod_const, center_cov]
  split <;> rfl

theorem block_sq (S : Finset (Fin n)) :
    (𝔼 a : Labels n l, (block S a)^2) = gram l S.card := by
  unfold block gram
  simpa only [Fintype.card_fin] using
    diag_avg (Fin l) (Labels n l) (basis S)
      ((h l * (1 - h l))^S.card) ((-(h l)^2)^S.card) (basis_pair S)

end DrawVariance
end
