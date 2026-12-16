-- SPDX-License-Identifier: MIT
-- PRF-000038 / TASK-030524
import HiddenIter
import HiddenModel

/-! Removing the common circuit, including the final measurement. -/

noncomputable section

open scoped ComplexConjugate
open Real
namespace HiddenCurve

variable {I W : Type} [Fintype I] [Fintype W]

variable {d : Law W} {r : ℝ}

def inChart (c : U I) (mask : W → I → Bool)
    (rate : ∀ i, avg d (fun w => flag (mask w i = true)) ≤ r) : Step I d r where
  chart := c
  action w := diag (mask w)
  block := Setoid.ker (id : I → I)
  localize w i x y h := by
    rw [diag_apply, diag_apply, h i rfl]
  marked w i := mask w i = true
  same w i j h := by
    change i = j at h
    rw [h]
  rare := rate
  fixed w i h x := by
    rw [diag_apply]
    simp [signAt, h]

/-- At zero-indexed slot j the reference chart is C^j. The extra axis
is affected by the common transformation C, never by the mask. -/
def inFrame (e : H I) (he : sq e = 1) (c : U I) (mask : W → I → Bool)
    (rate : ∀ i, avg d (fun w => flag (mask w i = true)) ≤ r) (q : ℕ) : Model I d r where
  v := e
  unit := he
  slots j := inChart (power c j) mask rate
  test := pull (power c q) (complement e he)

theorem frame_state (e : H I) (he : sq e = 1) (c : U I) (mask : W → I → Bool)
    (rate : ∀ i, avg d (fun w => flag (mask w i = true)) ≤ r) (q : ℕ)
    (w : W) (b : U I) (h : ∀ x, c (diag (mask w) x) = b x) (j : ℕ) :
    power c j ((inFrame e he c mask rate q).state w j) = power b j e := by
  induction j with
  | zero => rfl
  | succ j ih =>
    let m := inFrame e he c mask rate q
    have g : power c j ((m.slots j).gate w (m.state w j)) =
        diag (mask w) (power c j (m.state w j)) := (m.slots j).chart_gate _ _
    change power c (j+1) (m.state w (j+1)) = _
    rw [Model.state, power_step, g, h, power_step b]
    exact congrArg b.run ih

theorem realizes (e : H I) (he : sq e = 1) (c : U I) (mask : W → I → Bool)
    (rate : ∀ i, avg d (fun w => flag (mask w i = true)) ≤ r) (q : ℕ)
    (b : W → U I) (h : ∀ w x, c (diag (mask w) x) = b w x)
    (t u : ℝ) (ht : ip e (power c q e) = (cos t : ℂ))
    (hu : ∀ w, ip e (power (b w) q e) = (cos u : ℂ)) :
    sin u ^ 2 ∈ attainable (sin t ^ 2) r q := by
  let m := inFrame e he c mask rate q
  refine ⟨I, W, inferInstance, inferInstance, d, m, ?_, ?_⟩
  · change sq ((pull (power c q) (complement e he)).project e) = _
    rw [pull_sq, test_sq he ((power c q).sq_eq e |>.trans he) ht]
    linarith [Real.sin_sq_add_cos_sq t]
  · have point (w : W) : sq (m.test.project (m.state w q)) = sin u ^ 2 := by
      have hz : sq (power c q (m.state w q)) = 1 := by rw [U.sq_eq, m.norm]
      have hw : ip e (power c q (m.state w q)) = (cos u : ℂ) := by
        rw [show power c q (m.state w q) = power (b w) q e from
          frame_state e he c mask rate q w (b w) (h w) q]
        exact hu w
      change sq ((pull (power c q) (complement e he)).project (m.state w q)) = _
      rw [pull_sq, test_sq he hz hw]
      linarith [Real.sin_sq_add_cos_sq u]
    simp only [Model.score, point, avg_const]

end HiddenCurve
