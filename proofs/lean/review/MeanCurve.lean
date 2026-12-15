-- SPDX-License-Identifier: MIT
-- PRF-000032 / TASK-045367
import MeanUpper

/-!
# Coverage need not be convex everywhere

Scale a single-tree hit probability before taking the tenth power.
The tangent inequality bounds the loss caused by geometric saturation.
The extra contribution at zero will suffice for a strict lower bound.
-/

open Finset
noncomputable section
namespace FixedMean

def miss : ℝ := 1 - 1/8192
def f (j : ℕ) : ℝ := (1 - miss^j)^10
def hit (j : ℕ) : ℝ := 8192 * (1 - miss^j)
def cost (j : ℕ) : ℝ := hit j ^ 10

def second (F : ℕ → ℝ) (j : ℕ) : ℝ := F (j+2) - 2 * F (j+1) + F j

theorem cost_scale (j : ℕ) : cost j = 8192^10 * f j := by
  rw [cost, hit, mul_pow, f]

theorem hit_step (j : ℕ) : hit (j+1) = miss * hit j + 1 := by
  simp only [hit, pow_succ, miss]
  ring

theorem hit_range (j : ℕ) : 0 ≤ hit j ∧ hit j ≤ j := by
  induction j with
  | zero => simp [hit]
  | succ j ih =>
    rw [hit_step, Nat.cast_succ, miss]
    constructor <;> linarith [ih.1, ih.2]

theorem hit_bend (j : ℕ) :
    hit (j+2) - 2 * hit (j+1) + hit j ≥ -hit (j+1)/8192 := by
  have h := hit_step (j+1)
  have g := hit_step j
  unfold miss at h g
  linarith only [h, g, (hit_range j).1]

theorem tangent {a b : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) :
    b^10 + 10 * b^9 * (a-b) ≤ a^10 := by
  have h : 0 ≤ (a-b)^2 * (a^8 + 2*a^7*b + 3*a^6*b^2 + 4*a^5*b^3 +
      5*a^4*b^4 + 6*a^3*b^5 + 7*a^2*b^6 + 8*a*b^7 + 9*b^8) := by positivity
  linarith only [h]

theorem loss (j : ℕ) :
    -(10/8192) * cost (j+1) ≤ second cost j := by
  have z := (hit_range (j+1)).1
  have h₀ := tangent (hit_range j).1 z
  have h₂ := tangent (hit_range (j+2)).1 z
  have h := mul_le_mul_of_nonneg_left (hit_bend j)
    (show 0 ≤ 10 * hit (j+1)^9 by positivity)
  unfold second cost
  linarith only [h, h₀, h₂]

theorem cost_range (j : ℕ) : 0 ≤ cost j ∧ cost j ≤ (j:ℝ)^10 :=
  ⟨pow_nonneg (hit_range j).1 10, pow_le_pow_left₀ (hit_range j).1 (hit_range j).2 10⟩

theorem curve_upper (j : ℕ) : second cost j ≤ envelope j := by
  have h₂ := (cost_range (j+2)).2
  push_cast at h₂
  unfold second envelope
  linarith only [h₂, (cost_range j).2, (cost_range (j+1)).1]

theorem curve_lower (j : ℕ) :
    1020 * (1 - (j:ℝ)) - (10/8192) * envelope j ≤ second cost j := by
  by_cases hj : j = 0
  · subst j
    norm_num [envelope, second, cost, hit, miss]
  have hh : (1:ℝ) ≤ j := by exact_mod_cast Nat.one_le_iff_ne_zero.mpr hj
  have hup : cost (j+1) ≤ envelope j := by
    refine (cost_range (j+1)).2.trans ?_
    rw [Nat.cast_succ]
    unfold envelope
    exact le_add_of_le_of_nonneg (pow_le_pow_left₀ (by positivity) (by linarith) 10)
      (by positivity)
  linarith only [loss j, hh, hup]

theorem curvature {ps : List ℝ} (hp : Valid ps) (hs : ps.sum ≤ 1/32) :
    980 < av ps (second cost) ∧ av ps (second cost) < 3400 := by
  have he := envelope_bound hp hs
  have h := av_mono hp curve_lower
  rw [av_sub, av_mul, av_mul, av_sub, av_const, mean] at h
  exact ⟨by linarith only [hs, h, he], (av_mono hp curve_upper).trans_lt
    (he.trans (by norm_num))⟩

theorem scaled_curvature {ps : List ℝ} (hp : Valid ps) (hs : ps.sum ≤ 1/32) :
    980 < 8192^10 * av ps (second f) ∧ 8192^10 * av ps (second f) < 3400 := by
  have e : second cost = fun j => 8192^10 * second f j := by
    funext j
    simp only [second, cost_scale]
    ring
  have h := curvature hp hs
  rwa [e, av_mul] at h

end FixedMean
