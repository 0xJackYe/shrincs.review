-- SPDX-License-Identifier: MIT
-- PRF-000038 / TASK-030524
import HiddenModel

/-! A fixed path to a unit vector perpendicular to the accepting subspace. -/

noncomputable section

open scoped ComplexConjugate
open Real
namespace HiddenCurve

variable {I W : Type} [Fintype I] [Fintype W]

variable {d : Law W} {r : ℝ}

structure Path (m : Model I d r) (a : ℝ) (q : ℕ) where
  y : ℕ → H I
  start : y 0 = m.v
  unit : ∀ j, sq (y j) = 1
  edge : ∀ j, dot (y j) (y (j + 1)) = cos a
  finish : ∀ u, dot (y q) (m.test.project u) = 0

private def arc (f u : H I) (t : ℝ) := (cos t : ℂ) • f + (sin t : ℂ) • u

private theorem arc_dot {f u : H I} (hf : sq f = 1) (hu : sq u = 1) (h : dot f u = 0)
    (t s : ℝ) : dot (arc f u t) (arc f u s) = cos (t - s) := by
  have h' : dot u f = 0 := (dot_comm u f).trans h
  change dot f f = 1 at hf
  change dot u u = 1 at hu
  simp only [arc, dot_add, dot_add_left, dot_scale_left, dot_scale, hf, hu, h, h', cos_sub]
  ring

omit [Fintype I] in
private theorem cancel (c : ℝ) (hc : c ≠ 0) (x : H I) :
    (c : ℂ) • ((c⁻¹ : ℝ) : ℂ) • x = x := by
  rw [smul_smul, ← Complex.ofReal_mul, mul_inv_cancel₀ hc, Complex.ofReal_one, one_smul]

private theorem normalize (c : ℝ) (hc : c ≠ 0) (x : H I) (h : sq x = c^2) :
    sq (((c⁻¹ : ℝ) : ℂ) • x) = 1 := by
  rw [sq_scale, h, ← mul_pow, inv_mul_cancel₀ hc, one_pow]

theorem pathExists (m : Model I d r) (q : ℕ) {a t : ℝ}
    (ht : 0 ≤ t) (hlt : t < π/2) (hat : q * a = t)
    (hp : m.base = sin t ^ 2) (hq : 1 ≤ q) :
    Nonempty (Path m a q) := by
  change sq (m.test.project m.v) = sin t ^ 2 at hp
  rcases ht.eq_or_lt with ht|ht
  · rw [← ht] at hp hat
    have hp0 : m.test.project m.v = 0 := sq_zero _ (by simpa using hp)
    have hq' : 0 < (q : ℝ) := by exact_mod_cast (show 0 < q from hq)
    have ha0 := (mul_eq_zero.mp hat).resolve_left hq'.ne'
    refine ⟨⟨fun _ => m.v, rfl, fun _ => m.unit, fun _ => ?_, fun u => ?_⟩⟩
    · rw [ha0, cos_zero]
      exact m.unit
    · simpa only [hp0, sub_zero] using m.test.orth m.v u
  have hc := (cos_pos_of_mem_Ioo (show t ∈ Set.Ioo (-(π/2)) (π/2) from
    ⟨by linarith [pi_pos], hlt⟩)).ne'
  have hs := (sin_pos_of_pos_of_lt_pi ht (by linarith [pi_pos])).ne'
  let f := (((cos t)⁻¹ : ℝ) : ℂ) • (m.v - m.test.project m.v)
  let u := (((sin t)⁻¹ : ℝ) : ℂ) • m.test.project m.v
  have hf : sq f = 1 := normalize _ hc _ (by
    linarith [m.test.split m.v, m.unit, Real.sin_sq_add_cos_sq t])
  have hu : sq u = 1 := normalize _ hs _ hp
  have hfu : dot f u = 0 := by
    dsimp only [f, u]
    rw [dot_scale_left, dot_scale, m.test.orth, mul_zero, mul_zero]
  refine ⟨⟨fun j => arc f u (t - j * a), ?_, ?_, ?_, ?_⟩⟩
  · simp only [Nat.cast_zero, zero_mul, sub_zero, arc, f, u]
    rw [cancel _ hc, cancel _ hs, sub_add_cancel]
  · intro j
    rw [sq, arc_dot hf hu hfu, sub_self, cos_zero]
  · intro j
    rw [arc_dot hf hu hfu, Nat.cast_add, Nat.cast_one]
    congr 1
    ring
  · intro x
    simp only [hat, sub_self, arc, cos_zero, sin_zero, Complex.ofReal_one, Complex.ofReal_zero,
      one_smul, zero_smul, add_zero, f]
    rw [dot_scale_left, m.test.orth, mul_zero]

/-- Projecting the failure component onto the last fixed direction and
completing a square gives a bound valid for every choice of c. -/
theorem finishBound (m : Model I d r) {f : H I} (hf : sq f = 1)
    (h : ∀ x, dot f (m.test.project x) = 0) (q : ℕ)
    {c : ℝ} (hc : 0 ≤ c) (he : c ≤ avg d (fun w => dot (m.state w q) f)) :
    m.score q ≤ 1 - c ^ 2 := by
  have le (w : W) :
      sq (m.test.project (m.state w q)) ≤
      (1 + c ^ 2) - (2*c) * dot (m.state w q) f := by
    let x := m.state w q
    have hz := sq_nonneg ((x - m.test.project x) - (c : ℂ) • f)
    rw [sq_sub, sq_scale, hf, dot_scale, dot_sub_left, dot_comm (m.test.project x) f, h] at hz
    have hx : sq x = 1 := m.norm _ _
    change sq (m.test.project x) ≤ (1 + c ^ 2) - (2*c) * dot x f
    linarith [m.test.split x]
  have hs := avg_le d le
  rw [avg_sub, avg_const, avg_mul] at hs
  unfold Model.score
  linarith only [hs, mul_le_mul_of_nonneg_left he (show 0 ≤ 2*c by positivity)]

end HiddenCurve
