-- SPDX-License-Identifier: MIT
-- PRF-000032 / TASK-045367
import MeanSeries
import VarianceLeaves

/-!
# The experiment counts a fixed tuple at a fixed instance

Use the uniform label and column spaces of PRF-000022. Each coordinate
has its own column. The distinguished label and target tuple are fixed,
so the calculation includes no factor for choosing a label.
-/

open Finset
open scoped BigOperators
noncomputable section
namespace FixedMean

abbrev Targets := Fin 10 → Fin 8192

def covered {n l : ℕ} (a : DrawVariance.Labels n l) (i : Fin l)
    (u : Targets) (w : DrawVariance.Table 10 n 8192) : ℝ :=
  ∏ r, if u r ∈ (DrawVariance.bucket a i).image (w r) then (1:ℝ) else 0

theorem tuple_law {n l : ℕ} (a : DrawVariance.Labels n l) (i : Fin l) (u : Targets) :
    (𝔼 w, covered a i u w) = f (DrawVariance.count a i) := by
  have eq (r : Fin 10) (v : DrawVariance.Column n 8192) :
      (if u r ∈ (DrawVariance.bucket a i).image v then (1:ℝ) else 0) =
      1 - DrawVariance.miss a i (u r) v := by
    rw [DrawVariance.miss_image]
    split <;> norm_num
  simp only [covered, eq]
  rw [DrawVariance.separated (fun r v => 1 - DrawVariance.miss a i (u r) v)]
  simp only [expect_sub_distrib, DrawVariance.avg_miss, prod_const,
    card_univ, Fintype.card_fin, DrawVariance.a₁, f, miss, Nat.cast_ofNat]
  simp

theorem uniform_law {n : ℕ} [NeZero n] (i : Fin (32*n)) (u : Targets) :
    (𝔼 a : DrawVariance.Labels n (32*n), 𝔼 w, covered a i u w) = G n := by
  simp only [tuple_law, alternate, expect_sum_comm, ← mul_expect,
    DrawVariance.load_mean, closed_form]
  apply sum_congr rfl
  intro k _
  simp only [DrawVariance.pg, binPG, weight, Nat.cast_mul, Nat.cast_ofNat]
  congr 2
  ring

end FixedMean
