-- SPDX-License-Identifier: MIT
-- PRF-000032 / TASK-045367
import MeanHalves

/-!
# An eleven-term evaluation of G

Take the binomial expansion before the expectation. Hence the number
of summands does not grow with the number of trials.
-/

open Finset
noncomputable section
namespace FixedMean

def coeff (k : ℕ) : ℝ := (-1:ℝ)^k * (Nat.choose 10 k : ℝ)
def binPG (n : ℕ) (x : ℝ) := (1 - weight n + weight n * x)^n

theorem alternate (j : ℕ) :
    f j = ∑ k ∈ range 11, coeff k * (miss^k)^j := by
  rw [f, show 1 - miss^j = (-1:ℝ) * miss^j + 1 by ring, add_pow]
  apply sum_congr rfl
  intro k _
  rw [mul_pow, one_pow, ← pow_mul, ← pow_mul, Nat.mul_comm j k, coeff]
  ring

theorem closed_form (n : ℕ) :
    G n = ∑ k ∈ range 11, coeff k * binPG n (miss^k) := by
  rw [G, funext alternate, av_sum (trials n) (range 11)
    (fun k j => coeff k * (miss^k)^j)]
  apply sum_congr rfl
  intro k _
  rw [av_mul, pgf, trials, List.map_replicate, List.prod_replicate, binPG]

end FixedMean
