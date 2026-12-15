-- SPDX-License-Identifier: MIT
-- PRF-000032 / TASK-045367
import MeanMoments

/-!
# A polynomial majorant

The coefficients are exact, checked by expanding both sides. Its
expectation at mean at most 1/32 is below 3330.
-/

open Finset
noncomputable section
namespace FixedMean

def envelope (j : ℕ) : ℝ := ((j:ℝ)+2)^10 + (j:ℝ)^10

theorem expand (j : ℕ) :
    envelope j =
      1024 * fall 0 j + 58026 * fall 1 j + 466262 * fall 2 j +
      1142000 * fall 3 j + 1178270 * fall 4 j + 605934 * fall 5 j +
      169974 * fall 6 j + 27000 * fall 7 j + 2400 * fall 8 j +
      110 * fall 9 j + 2 * fall 10 j := by
  simp only [envelope, fall, Nat.cast_ofNat, Nat.cast_zero, Nat.cast_one]
  ring

theorem envelope_bound {ps : List ℝ} (hp : Valid ps) (hs : ps.sum ≤ 1/32) :
    av ps envelope < 3330 := by
  have h : av ps envelope =
      1024 * moment ps 0 + 58026 * moment ps 1 + 466262 * moment ps 2 +
      1142000 * moment ps 3 + 1178270 * moment ps 4 + 605934 * moment ps 5 +
      169974 * moment ps 6 + 27000 * moment ps 7 + 2400 * moment ps 8 +
      110 * moment ps 9 + 2 * moment ps 10 := by
    rw [funext expand]
    simp only [av_add, av_mul, moment]
  rw [h]
  have m := small_moment hp hs
  linarith only [m 0, m 1, m 2, m 3, m 4, m 5, m 6, m 7, m 8, m 9, m 10]

end FixedMean
