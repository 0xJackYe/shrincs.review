-- SPDX-License-Identifier: MIT
-- PRF-000022 / TASK-031021
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Algebra.Order.BigOperators.Expect
import Mathlib.Data.Nat.Choose.Sum
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp

/-!
# Finite uniform draws

The two independent parts of a row are its label and one leaf in each
coordinate. We store labels together and leaves by column. Expectations
below are uniform averages over finite function spaces.
-/

open Finset
open scoped BigOperators
noncomputable section
namespace DrawVariance

variable {I J : Type} [Fintype I] [Fintype J] [DecidableEq I]

/-- One factor for each independent coordinate. -/
theorem separated (g : I → J → ℝ) :
    (𝔼 d : I → J, ∏ r, g r (d r)) = ∏ r, 𝔼 z, g r z := by
  simp only [Fintype.expect_eq_sum_div_card, prod_div_distrib, Fintype.prod_sum,
    prod_const, card_univ, Fintype.card_fun, Nat.cast_pow]

/-- Repeated measurements on independent uniform inputs. -/
theorem iid (n : ℕ) (f : J → ℝ) :
    (𝔼 d : Fin n → J, ∏ r, f (d r)) = (𝔼 z, f z)^n := by
  rw [separated (fun _ : Fin n => f), prod_const, card_univ, Fintype.card_fin]

def ind (i x : I) : ℝ := if x = i then 1 else 0

lemma ind_avg (i : I) : (𝔼 x, ind i x) = 1 / (Fintype.card I : ℝ) := by
  simp [ind]

lemma ind_diag (i j : I) :
    (𝔼 x, ind i x * ind j x) =
      if i = j then 1 / (Fintype.card I : ℝ) else 0 := by
  have e (x : I) : ind i x * ind j x = if i = j then ind i x else 0 := by
    by_cases h : x = i
    · simp [ind, h]
    · simp [ind, h]
  simp_rw [e]
  split <;> simp [*, ind_avg]

lemma diagonal (I : Type) [Fintype I] [DecidableEq I] (x y : ℝ) :
    (∑ i : I, ∑ j : I, if i = j then x else y) =
      Fintype.card I * x + Fintype.card I * ((Fintype.card I : ℝ) - 1) * y := by
  have e (i j : I) : (if i = j then x else y) =
      y + if i = j then x - y else 0 := by split <;> ring
  simp only [e, sum_add_distrib, sum_const, sum_ite_eq, mem_univ, if_true, card_univ,
    nsmul_eq_mul]
  ring

omit [DecidableEq I] in
lemma mixed_sum (f g : I → ℝ) :
    (∑ i, f i) * (∑ j, g j) = ∑ i, ∑ j, f i * g j := by
  rw [sum_mul]
  simp only [mul_sum]

lemma diag_avg (I J : Type) [Fintype I] [Fintype J] [DecidableEq I]
    (f : I → J → ℝ) (x y : ℝ)
    (h : ∀ i j, (𝔼 t, f i t * f j t) = if i = j then x else y) :
    (𝔼 t, (∑ i, f i t)^2) =
      Fintype.card I * x + Fintype.card I * ((Fintype.card I : ℝ) - 1) * y := by
  simp only [sq, mixed_sum, expect_sum_comm, h]
  exact diagonal I x y

/-- A bucket retains the actual row positions, so two distinct labels
    index disjoint sets of row coordinates. -/
def bucket {n l : ℕ} (a : Fin n → Fin l) (i : Fin l) :=
  univ.filter fun r => a r = i

def count {n l : ℕ} (a : Fin n → Fin l) (i : Fin l) := (bucket a i).card

lemma by_row {n l : ℕ} (a : Fin n → Fin l) (i : Fin l) (x : ℝ) :
    x ^ count a i = ∏ r, (1 + (x - 1) * ind i (a r)) := by
  calc
    x ^ count a i = ∏ _r ∈ bucket a i, x := (prod_const x).symm
    _ = _ := by
      rw [bucket, prod_filter]
      apply prod_congr rfl
      intro r _
      simp only [ind]
      split <;> ring

def pg (n l : ℕ) (x : ℝ) := (1 + (x - 1) * (1 / l : ℝ)) ^ n
def pg₂ (n l : ℕ) (x y : ℝ) :=
  (1 + (x - 1) * (1 / l : ℝ) + (y - 1) * (1 / l : ℝ)) ^ n

lemma load_mean {l : ℕ} [NeZero l] (n : ℕ) (i : Fin l) (x : ℝ) :
    (𝔼 a : Fin n → Fin l, x ^ count a i) = pg n l x := by
  simp only [by_row]
  rw [iid n (fun z => 1 + (x - 1) * ind i z)]
  simp [expect_add_distrib, ← mul_expect, ind_avg, pg]

lemma load_pair {l : ℕ} [NeZero l] (n : ℕ) {i j : Fin l} (ne : i ≠ j) (x y : ℝ) :
    (𝔼 a : Fin n → Fin l, x ^ count a i * y ^ count a j) = pg₂ n l x y := by
  have e (z : Fin l) : (1 + (x - 1) * ind i z) * (1 + (y - 1) * ind j z) =
      1 + (x - 1) * ind i z + (y - 1) * ind j z := by
    by_cases h : z = i
    · simp [ind, h, ne]
    · simp [ind, h]
  simp only [by_row, ← prod_mul_distrib, e]
  rw [iid n (fun z => 1 + (x - 1) * ind i z + (y - 1) * ind j z)]
  simp [expect_add_distrib, ← mul_expect, ind_avg, pg₂]

end DrawVariance
end
