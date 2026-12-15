-- SPDX-License-Identifier: MIT
-- PRF-000032 / TASK-045367
import MeanCheck
import MeanSampling

/-!
# Fixed-mean coverage comparison, TASK-045367

The uniform estimate is for the remaining independent load. The
split law handles a single pair, and the window handles arbitrary
finite sequences, including splits with a zero piece.
-/

open Finset
noncomputable section
namespace FixedMean

theorem comparison :
    (∀ ps : List ℝ, Valid ps → ps.sum ≤ 1/32 →
      980 < 8192^10 * av ps (second f) ∧ 8192^10 * av ps (second f) < 3400) ∧
    (∀ (ps : List ℝ) (a b : ℝ),
      av (a::b::ps) f - av ((a+b)::ps) f = a*b * av ps (second f)) ∧
    (∀ u v, Splits u v → Window (dropSq u v) (gain u v)) ∧
    (∀ n : ℕ, 0 < n →
      980 < 4096*(n:ℝ)*8192^10*(G (2*n) - G n) ∧
      4096*(n:ℝ)*8192^10*(G (2*n) - G n) < 3400) ∧
    (∀ p : ℕ, p < 9 → G (budget (p+1)) < G (budget p)) ∧
    854/10^12 < relative ∧ relative < 855/10^12 :=
  ⟨fun _ hp hs => scaled_curvature hp hs, fun ps a b => split_identity ps a b f,
    fun _ _ h => h.control, doubling, decreases, relative_check⟩

end FixedMean
