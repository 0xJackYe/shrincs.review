-- SPDX-License-Identifier: MIT
-- PRF-000038 / TASK-030524
import HiddenSpace

/-! Reflections and a rank-one failure test in finite complex coordinates. -/

noncomputable section

open scoped ComplexConjugate
open Real
namespace HiddenCurve

variable {I W : Type} [Fintype I] [Fintype W]

def bra (u : H I) : H I →ₗ[ℂ] ℂ where
  toFun := ip u
  map_add' := ip_add u
  map_smul' a x := ip_mul u x a

def ray (u : H I) : H I →ₗ[ℂ] H I := (bra u).smulRight u

theorem ray_apply (u x : H I) : ray u x = ip u x • u := rfl

theorem ip_unit {u : H I} (hu : sq u = 1) : ip u u = 1 := by
  rw [ip_self, hu, Complex.ofReal_one]

def mirrorMap (u : H I) : H I →ₗ[ℂ] H I :=
  (2 : ℂ) • ray u - LinearMap.id

theorem mirror_apply (u x : H I) : mirrorMap u x = (2 * ip u x) • u - x := by
  rw [mirrorMap, LinearMap.sub_apply, LinearMap.smul_apply, LinearMap.id_apply,
    ray_apply, smul_smul]

theorem mirror_ip {u : H I} (hu : sq u = 1) (x : H I) :
    ip u (mirrorMap u x) = ip u x := by
  rw [mirror_apply, ip_sub, ip_mul, ip_unit hu]
  ring

theorem mirror_twice {u : H I} (hu : sq u = 1) : Function.Involutive (mirrorMap u) := by
  intro x
  rw [mirror_apply, mirror_ip hu, mirror_apply, sub_sub_cancel]

def mirror (u : H I) (hu : sq u = 1) : U I where
  run := LinearEquiv.ofInvolutive (mirrorMap u) (mirror_twice hu)
  keep x y := by
    change ip (mirrorMap u x) (mirrorMap u y) = _
    rw [mirror_apply, ip_sub_left, ip_mul_left, mirror_ip hu, mirror_apply, ip_sub, ip_mul,
      ip_symm u x, map_mul, map_ofNat]
    ring

theorem mirror_fixed {u : H I} (hu : sq u = 1) : mirror u hu u = u := by
  change mirrorMap u u = u
  rw [mirror_apply, ip_unit hu, mul_one, two_smul, add_sub_cancel_right]

def complement (u : H I) (hu : sq u = 1) : Test I where
  project := LinearMap.id - ray u
  perp x y := by
    change ip (x - (x - ray u x)) (y - ray u y) = 0
    rw [sub_sub_cancel, ray_apply, ip_mul_left, ip_sub, ray_apply, ip_mul, ip_unit hu,
      mul_one, sub_self, mul_zero]

theorem test_sq {u x : H I} (hu : sq u = 1) (hx : sq x = 1)
    {a : ℝ} (h : ip u x = (a : ℂ)) :
    sq ((complement u hu).project x) = 1 - a^2 := by
  have hs := (complement u hu).split x
  change sq (x - (x - ray u x)) + sq ((complement u hu).project x) = _ at hs
  rw [sub_sub_cancel, ray_apply, h, sq_scale, hu, hx] at hs
  linarith

/-- Pull an orthogonal projector back through a fixed final unitary. -/
def pull (c : U I) (P : Test I) : Test I where
  project := c.inv.run.toLinearMap.comp (P.project.comp c.run.toLinearMap)
  perp x y := by
    change ip (x - c.inv (P.project (c x))) (c.inv (P.project (c y))) = 0
    rw [← c.keep, map_sub, c.apply_inv, c.apply_inv, P.perp]

theorem pull_sq (c : U I) (P : Test I) (x : H I) :
    sq ((pull c P).project x) = sq (P.project (c x)) :=
  c.inv.sq_eq _

def signAt (b : Bool) : ℂ := if b then -1 else 1

def diagMap (b : I → Bool) : H I →ₗ[ℂ] H I where
  toFun x i := signAt (b i) * x i
  map_add' x y := by funext i; simp only [Pi.add_apply, mul_add]
  map_smul' a x := by funext i; simp [mul_left_comm]

omit [Fintype I] in
theorem diag_twice (b : I → Bool) : Function.Involutive (diagMap b) := by
  intro x
  funext i
  change signAt (b i) * (signAt (b i) * x i) = x i
  cases b i <;> simp [signAt]

def diag (b : I → Bool) : U I where
  run := LinearEquiv.ofInvolutive (diagMap b) (diag_twice b)
  keep x y := by
    apply Finset.sum_congr rfl
    intro i _
    change conj (signAt (b i) * x i) * (signAt (b i) * y i) = _
    cases b i <;> simp [signAt]

theorem diag_apply (b : I → Bool) (x : H I) (i : I) :
    diag b x i = signAt (b i) * x i := rfl

theorem diag_diag (b : I → Bool) (x : H I) : diag b (diag b x) = x := diag_twice b x

end HiddenCurve
