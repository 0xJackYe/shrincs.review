-- SPDX-License-Identifier: MIT
-- PRF-000038 / TASK-030524
import HiddenReflect

/-! The two-reflection overlap recurrence, including both degenerate axes. -/

noncomputable section

open scoped ComplexConjugate
open Real
namespace HiddenCurve

variable {I W : Type} [Fintype I] [Fintype W]

def power (b : U I) : ℕ → U I
  | 0 => U.one
  | n+1 => (power b n).thenU b

theorem power_zero (b : U I) (x : H I) : power b 0 x = x := rfl

theorem power_step (b : U I) (n : ℕ) (x : H I) :
    power b (n+1) x = b (power b n x) := rfl

theorem power_right (b : U I) (n : ℕ) (x : H I) :
    power b (n+1) x = power b n (b x) := by
  induction n with
  | zero => rfl
  | succ n ih => rw [power_step, ih, ← power_step]

/-- Reflect in the line through e after a sign change. -/
def turn (e : H I) (he : sq e = 1) (b : I → Bool) : U I :=
  (diag b).thenU (mirror e he)

theorem turn_one {e : H I} (he : sq e = 1) (b : I → Bool) :
    ip e (turn e he b e) = ip e (diag b e) :=
  mirror_ip he _

theorem turn_two {e : H I} (he : sq e = 1) (b : I → Bool) :
    turn e he b (turn e he b e) =
    (2 * ip e (diag b e)) • turn e he b e - e := by
  let B := turn e he b
  have one : B e = (2 * ip e (diag b e)) • e - diag b e := mirror_apply e (diag b e)
  have two : B (diag b e) = e := by
    change mirror e he (diag b (diag b e)) = e
    rw [diag_diag, mirror_fixed]
  calc
    _ = B ((2 * ip e (diag b e)) • e - diag b e) := congrArg B.run one
    _ = _ := by rw [map_sub, map_smul, two]

private theorem cos_rec (t : ℝ) (n : ℕ) :
    cos (((n+2 : ℕ) : ℝ) * t) =
      2 * cos t * cos (((n+1 : ℕ) : ℝ) * t) - cos ((n : ℝ) * t) := by
  push_cast
  have h := cos_add ((n+1) * t) t
  have g := cos_sub ((n+1) * t) t
  rw [show ((n : ℝ)+1)*t + t = (n+2)*t by ring] at h
  rw [show ((n : ℝ)+1)*t - t = n*t by ring] at g
  rw [h, g]
  ring

/-- Applying the n-th power to the two-step identity gives a recurrence
without dividing by a sine or choosing a basis for an invariant plane. -/
theorem turn_overlap {e : H I} (he : sq e = 1) (b : I → Bool)
    {t : ℝ} (h : ip e (diag b e) = (cos t : ℂ)) (n : ℕ) :
    ip e (power (turn e he b) n e) = (cos (n * t) : ℂ) := by
  let B := turn e he b
  have step (k : ℕ) : power B (k+2) e =
      (2 * ip e (diag b e)) • power B (k+1) e - power B k e := by
    rw [power_right B (k+1), power_right B k (B e), power_right B k e]
    change power B k (turn e he b (turn e he b e)) = _
    rw [turn_two, map_sub, map_smul]
  change ip e (power B n e) = _
  induction n using Nat.twoStepInduction with
  | zero => rw [power_zero, ip_unit he, Nat.cast_zero, zero_mul, cos_zero, Complex.ofReal_one]
  | one =>
    rw [power_step, power_zero, Nat.cast_one, one_mul]
    exact (turn_one he b).trans h
  | more k ih ih' =>
    rw [step, ip_sub, ip_mul, h, ih, ih', cos_rec]
    push_cast
    ring

end HiddenCurve
