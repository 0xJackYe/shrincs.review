-- SPDX-License-Identifier: MIT
-- PRF-000022 / TASK-031021
import VarianceWindows

/-!
# Variance of scaled FORS coverage under independent sampling

All claims below refer to the same total variance. Its evaluation
uses all loads and all orders, including those above four.
-/

open Finset
open scoped BigOperators
noncomputable section
namespace DrawVariance
namespace R4

theorem positive : 0 < varX := by
  have h := variance_window.1
  norm_num at h
  linarith only [h]

theorem variance_interval :
    15563185101818 / (10:ℝ)^13 < 10^10 * varX ∧
    10^10 * varX < 15563185101820 / (10:ℝ)^13 := by
  have h := variance_window
  unfold Window at h
  norm_num at h
  constructor <;> linarith only [h]

def billionths (x : ℝ) : ℤ := ⌊10^9 * x / varX⌋

theorem residual_share : billionths (residual) = 458387 := by
  have w := variance_window
  have x := residual_window
  unfold Window at w x
  rw [billionths, Int.floor_eq_iff, le_div_iff₀ positive, div_lt_iff₀ positive]
  norm_num at w x ⊢
  constructor <;> linarith only [w, x]

theorem second_share : billionths (order 2) = 56854126 := by
  have w := variance_window
  have x := second_window
  unfold Window at w x
  rw [billionths, Int.floor_eq_iff, le_div_iff₀ positive, div_lt_iff₀ positive]
  norm_num at w x ⊢
  constructor <;> linarith only [w, x]

theorem third_share : billionths (order 3) = 409689519 := by
  have w := variance_window
  have x := third_window
  unfold Window at w x
  rw [billionths, Int.floor_eq_iff, le_div_iff₀ positive, div_lt_iff₀ positive]
  norm_num at w x ⊢
  constructor <;> linarith only [w, x]

theorem fourth_share : billionths (order 4) = 439175301 := by
  have w := variance_window
  have x := fourth_window
  unfold Window at w x
  rw [billionths, Int.floor_eq_iff, le_div_iff₀ positive, div_lt_iff₀ positive]
  norm_num at w x ⊢
  constructor <;> linarith only [w, x]

theorem combined :
    8488648 / (10:ℝ)^5 < 100 * (order 3 + order 4) / varX ∧
    100 * (order 3 + order 4) / varX < 8488649 / (10:ℝ)^5 := by
  have w := variance_window
  have x := third_window
  have y := fourth_window
  unfold Window at w x y
  rw [lt_div_iff₀ positive, div_lt_iff₀ positive]
  norm_num at w x y
  constructor <;> linarith only [w, x, y]

/-- The interaction order of a component counts its row arguments. -/
theorem shares :
    varX = residual + (∑ r ∈ (range (2^40+1)).erase 0, order r) ∧
    order 1 = 0 ∧
    (15563185101818 / (10:ℝ)^13 < 10^10 * varX ∧
      10^10 * varX < 15563185101820 / (10:ℝ)^13) ∧
    billionths residual = 458387 ∧
    billionths (order 2) = 56854126 ∧
    billionths (order 3) = 409689519 ∧
    billionths (order 4) = 439175301 ∧
    (8488648 / (10:ℝ)^5 < 100 * (order 3 + order 4) / varX ∧
      100 * (order 3 + order 4) / varX < 8488649 / (10:ℝ)^5) := by
  exact ⟨decomposition (2^40) (2^45) (2^13) 10 (2^47),
    V_one (2^40) (2^45) (2^13) 10 (2^47), variance_interval,
    residual_share, second_share, third_share, fourth_share, combined⟩

end R4

end DrawVariance
end
