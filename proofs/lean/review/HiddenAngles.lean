-- SPDX-License-Identifier: MIT
-- PRF-000038 / TASK-030524
import HiddenModel

/-! Spherical comparison in the weighted real inner product, allowing zero weights. -/

noncomputable section

open scoped ComplexConjugate
open Real
namespace HiddenCurve

variable {I W : Type} [Fintype I] [Fintype W]

def overlap (d : Law W) (x y : W → H I) := avg d (fun w => dot (x w) (y w))

theorem overlap_comm (d : Law W) (x y : W → H I) :
    overlap d x y = overlap d y x := by
  simp only [overlap, dot_comm (x _) (y _)]

private theorem triple (x y z : H I) (a b c : ℝ) :
    sq ((a : ℂ) • x + (b : ℂ) • z - (c : ℂ) • y) =
      a^2 * sq x + b^2 * sq z + c^2 * sq y +
      (2*a*b) * dot x z - (2*a*c) * dot x y - (2*b*c) * dot y z := by
  simp only [sq_sub, sq_add, sq_scale, dot_add_left, dot_scale_left, dot_scale, dot_comm z y]
  ring

theorem gram (d : Law W) {x y z : W → H I}
    (hx : ∀ w, sq (x w) = 1) (hy : ∀ w, sq (y w) = 1) (hz : ∀ w, sq (z w) = 1)
    (a b c : ℝ) :
    0 ≤ a^2 + b^2 + c^2 + (2*a*b) * overlap d x z -
      (2*a*c) * overlap d x y - (2*b*c) * overlap d y z := by
  have h := avg_nn d fun w =>
    sq_nonneg ((a : ℂ) • x w + (b : ℂ) • z w - (c : ℂ) • y w)
  simp only [triple, hx, hy, hz, mul_one, avg_sub, avg_add, avg_mul, avg_const] at h
  exact h

/-- The endpoint case cannot cancel a vanishing sine. Use a quadratic
with the difference of the two overlaps as its free coefficient. -/
theorem touching (d : Law W) {x y z : W → H I}
    (hx : ∀ w, sq (x w) = 1) (hy : ∀ w, sq (y w) = 1) (hz : ∀ w, sq (z w) = 1)
    (h : 1 ≤ overlap d x y) : overlap d x z = overlap d y z := by
  have s := gram d hx hy hz 1 (overlap d y z - overlap d x z) 1
  have t : (overlap d x z - overlap d y z) ^ 2 ≤ 0 := by
    linarith
  exact sub_eq_zero.mp (sq_eq_zero_iff.mp (le_antisymm t (_root_.sq_nonneg _)))

private theorem trig (a b : ℝ) :
    sin b ^ 2 + sin a ^ 2 + sin (a + b) ^ 2 +
      (2 * sin b * sin a) * cos (a + b) -
      (2 * sin b * sin (a + b)) * cos a -
      (2 * sin a * sin (a + b)) * cos b = 0 := by
  rw [sin_add, cos_add]
  linear_combination
    -(sin a ^ 2) * Real.sin_sq_add_cos_sq b -
    (sin b ^ 2) * Real.sin_sq_add_cos_sq a

theorem triangle (d : Law W) {x y z : W → H I}
    (hx : ∀ w, sq (x w) = 1) (hy : ∀ w, sq (y w) = 1) (hz : ∀ w, sq (z w) = 1)
    {a b : ℝ} (ha : 0 ≤ a) (hb : 0 ≤ b) (hab : a + b ≤ π / 2)
    (hu : cos a ≤ overlap d x y) (hv : cos b ≤ overlap d y z) :
    cos (a + b) ≤ overlap d x z := by
  rcases ha.eq_or_lt with ha|ha
  · subst a
    rw [cos_zero] at hu
    rw [zero_add, touching d hx hy hz hu]
    exact hv
  rcases hb.eq_or_lt with hb|hb
  · subst b
    rw [cos_zero, overlap_comm d y z] at hv
    rw [add_zero, overlap_comm d x z, touching d hz hy hx hv, overlap_comm d y x]
    exact hu
  have sa := sin_pos_of_pos_of_lt_pi ha (by linarith [pi_pos])
  have sb := sin_pos_of_pos_of_lt_pi hb (by linarith [pi_pos])
  have sc := sin_pos_of_pos_of_lt_pi (add_pos ha hb) (by linarith [pi_pos])
  apply le_of_mul_le_mul_left _ (show 0 < 2 * sin b * sin a by positivity)
  linarith only [gram d hx hy hz (sin b) (sin a) (sin (a+b)), trig a b,
    mul_le_mul_of_nonneg_left hu (show 0 ≤ 2 * sin b * sin (a+b) by positivity),
    mul_le_mul_of_nonneg_left hv (show 0 ≤ 2 * sin a * sin (a+b) by positivity)]

end HiddenCurve
