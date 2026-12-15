-- SPDX-License-Identifier: MIT
-- PRF-000032 / TASK-045367
import MeanLoad

/-!
# Falling factorial moments

Adding a coin changes a factorial moment by a multiple of the previous
one. The omitted terms in the corresponding power of the mean have
nonnegative coefficients.
-/

open Finset
noncomputable section
namespace FixedMean

def fall : ℕ → ℝ → ℝ
  | 0, _ => 1
  | k+1, x => (x - k) * fall k x

theorem step_fall (k : ℕ) (x : ℝ) :
    fall (k+1) (x+1) = fall (k+1) x + ((k:ℝ)+1) * fall k x := by
  induction k with
  | zero => norm_num [fall]
  | succ k ih =>
    rw [fall, ih]
    simp only [fall, Nat.cast_add, Nat.cast_one]
    ring

def moment (ps : List ℝ) (k : ℕ) := av ps (fun j => fall k j)

theorem add_coin (p : ℝ) (ps : List ℝ) (k : ℕ) :
    moment (p::ps) (k+1) =
      moment ps (k+1) + p * (((k:ℝ)+1) * moment ps k) := by
  unfold moment
  rw [av]
  simp only [Nat.cast_succ, step_fall]
  rw [av_add, av_mul]
  ring

theorem linear_part {a b : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) (k : ℕ) :
    b^(k+1) + a * (((k:ℝ)+1) * b^k) ≤ (a+b)^(k+1) := by
  induction k with
  | zero => simp [add_comm]
  | succ k ih =>
    rw [pow_succ (a+b) (k+1), Nat.cast_succ]
    refine le_trans ?_ (mul_le_mul_of_nonneg_right ih (add_nonneg ha hb))
    have h : 0 ≤ a^2 * ((k:ℝ)+1) * b^k := by positivity
    rw [pow_succ b (k+1), pow_succ b k]
    linarith only [h]

theorem moment_le {ps : List ℝ} (hp : Valid ps) (k : ℕ) :
    moment ps k ≤ ps.sum ^ k := by
  induction ps generalizing k with
  | nil =>
    cases k with
    | zero => simp [moment, av, fall]
    | succ k =>
      have hz : ∀ m : ℕ, fall (m+1) 0 = 0 := by
        intro m
        induction m with
        | zero => norm_num [fall]
        | succ m ih => rw [fall, ih, mul_zero]
      simp [moment, av, hz]
  | cons p ps ih =>
    obtain ⟨⟨hp0, _⟩, hs⟩ := valid_cons.mp hp
    cases k with
    | zero => simp [moment, fall, av_const]
    | succ k =>
      rw [add_coin, List.sum_cons]
      exact le_trans (add_le_add (ih hs (k+1))
        (mul_le_mul_of_nonneg_left
          (mul_le_mul_of_nonneg_left (ih hs k) (by positivity)) hp0))
        (linear_part hp0 (mass_nonneg hs) k)

theorem small_moment {ps : List ℝ} (hp : Valid ps) (hs : ps.sum ≤ 1/32) (k : ℕ) :
    moment ps k ≤ (1/32:ℝ)^k :=
  (moment_le hp k).trans (pow_le_pow_left₀ (mass_nonneg hp) hs k)

end FixedMean
