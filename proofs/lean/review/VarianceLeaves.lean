-- SPDX-License-Identifier: MIT
-- PRF-000022 / TASK-031021
import VarianceUniform

/-!
# Distinct leaves conditional on all labels

Avoidance factors over rows. Two different requested leaves at the
same label must share the row draw. Two different labels draw on
disjoint rows even if the requested leaves agree.
-/

open Finset
open scoped BigOperators
noncomputable section
namespace DrawVariance

variable {n l t : ℕ}

abbrev Labels (n l : ℕ) := Fin n → Fin l
abbrev Column (n t : ℕ) := Fin n → Fin t
abbrev Table (k n t : ℕ) := Fin k → Column n t

def miss (a : Labels n l) (i : Fin l) (u : Fin t) (w : Column n t) : ℝ :=
  ∏ r, (1 - ind i (a r) * ind u (w r))

def leaves (a : Labels n l) (i : Fin l) (w : Column n t) : ℝ :=
  ((bucket a i).image w).card

lemma miss_image (a : Labels n l) (i : Fin l) (u : Fin t) (w : Column n t) :
    miss a i u w = if u ∈ (bucket a i).image w then 0 else 1 := by
  unfold miss
  split
  · rename_i h
    obtain ⟨r,hr,he⟩ := mem_image.mp h
    have hi := (mem_filter.mp hr).2
    exact prod_eq_zero (mem_univ r) (by simp [ind, hi, he])
  · rename_i h
    apply prod_eq_one
    intro r _
    by_cases hi : a r = i
    · have hn : w r ≠ u := fun e => h (mem_image.mpr ⟨r, by simp [bucket, hi], e⟩)
      simp [ind, hn]
    · simp [ind, hi]

lemma leaf_sum (a : Labels n l) (i : Fin l) (w : Column n t) :
    leaves a i w = ∑ u : Fin t, (1 - miss a i u w) := by
  have e (u : Fin t) : 1 - miss a i u w =
      if u ∈ (bucket a i).image w then (1:ℝ) else 0 := by
    rw [miss_image]
    split <;> norm_num
  simp only [e, ← sum_filter, leaves, sum_const, nsmul_eq_mul, mul_one]
  rw [filter_mem_eq_inter, univ_inter]

lemma avg_absent {J : Type} [Fintype J] [Nonempty J] (f g : J → ℝ) :
    (𝔼 x, (1 - f x) * (1 - g x)) =
      1 - (𝔼 x, f x) - (𝔼 x, g x) + 𝔼 x, f x * g x := by
  have h (x : J) : (1 - f x) * (1 - g x) = 1 - f x - g x + f x * g x := by ring
  simp [h, expect_add_distrib, expect_sub_distrib]

def a₁ (t : ℕ) : ℝ := 1 - 1 / t
def a₂ (t : ℕ) : ℝ := 1 - 2 / t
def u₁ (t m : ℕ) : ℝ := t * (1 - a₁ t ^ m)
def u₂ (t m : ℕ) : ℝ :=
  u₁ t m + t * ((t:ℝ) - 1) * (1 - 2 * a₁ t ^ m + a₂ t ^ m)

variable [NeZero t]

lemma avg_miss (a : Labels n l) (i : Fin l) (u : Fin t) :
    (𝔼 w, miss a i u w) = a₁ t ^ count a i := by
  unfold miss
  rw [separated (fun r z => 1 - ind i (a r) * ind u z), by_row]
  apply prod_congr rfl
  intro r _
  simp only [expect_sub_distrib, ← mul_expect, ind_avg, Fintype.card_fin,
    expect_const, univ_nonempty, a₁]
  ring

lemma pair_miss (a : Labels n l) (i : Fin l) {u v : Fin t} (h : u ≠ v) :
    (𝔼 w, miss a i u w * miss a i v w) = a₂ t ^ count a i := by
  simp only [miss, ← prod_mul_distrib]
  rw [separated (fun r z => (1 - ind i (a r) * ind u z) * (1 - ind i (a r) * ind v z)),
    by_row]
  apply prod_congr rfl
  intro r _
  rw [avg_absent (fun z => ind i (a r) * ind u z) (fun z => ind i (a r) * ind v z)]
  have aux (z : Fin t) : ind i (a r) * ind u z * (ind i (a r) * ind v z) =
      ind i (a r)^2 * (ind u z * ind v z) := by ring
  simp [aux, ← mul_expect, ind_diag, h, ind_avg, a₂]
  ring

lemma disjoint_miss (a : Labels n l) {i j : Fin l} (ne : i ≠ j) (u v : Fin t) :
    (𝔼 w, miss a i u w * miss a j v w) =
      (𝔼 w, miss a i u w) * (𝔼 w, miss a j v w) := by
  unfold miss
  rw [separated (fun r z => 1 - ind i (a r) * ind u z),
    separated (fun r z => 1 - ind j (a r) * ind v z)]
  simp only [← prod_mul_distrib]
  rw [separated (fun r z => (1 - ind i (a r) * ind u z) * (1 - ind j (a r) * ind v z))]
  apply prod_congr rfl
  intro r _
  by_cases h : a r = i
  · simp [ind, h, ne]
  · simp [ind, h]

theorem leaf_first (a : Labels n l) (i : Fin l) :
    (𝔼 w : Column n t, leaves a i w) = u₁ t (count a i) := by
  simp only [leaf_sum, expect_sum_comm, expect_sub_distrib, avg_miss, u₁]
  simp
  ring

theorem leaf_second (a : Labels n l) (i : Fin l) :
    (𝔼 w : Column n t, (leaves a i w)^2) = u₂ t (count a i) := by
  simp only [leaf_sum, u₂, u₁]
  convert diag_avg (Fin t) (Column n t) (fun u w => 1 - miss a i u w)
    (1 - a₁ t ^ count a i) (1 - 2 * a₁ t ^ count a i + a₂ t ^ count a i) ?_ using 1
  · rw [Fintype.card_fin]
  intro u v
  split
  · rename_i h
    subst v
    have e (w : Column n t) : (1 - miss a i u w) * (1 - miss a i u w) =
        1 - miss a i u w := by rw [miss_image]; split <;> norm_num
    simp [e, expect_sub_distrib, avg_miss]
  · rename_i h
    rw [avg_absent (miss a i u) (miss a i v), avg_miss, avg_miss, pair_miss a i h]
    ring

theorem leaf_cross (a : Labels n l) {i j : Fin l} (ne : i ≠ j) :
    (𝔼 w : Column n t, leaves a i w * leaves a j w) =
      u₁ t (count a i) * u₁ t (count a j) := by
  rw [← leaf_first, ← leaf_first]
  simp only [leaf_sum, mixed_sum, expect_sum_comm]
  apply sum_congr rfl
  intro u _
  apply sum_congr rfl
  intro v _
  rw [avg_absent (miss a i u) (miss a j v), disjoint_miss a ne]
  simp [expect_sub_distrib]
  ring

end DrawVariance
end
