-- SPDX-License-Identifier: MIT
-- PRF-000038 / TASK-030524
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Inverse
import Mathlib.Analysis.Complex.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity

/-! The coordinates are complex. We keep both the Hermitian form and its real
part, so a zero weight or an empty block needs no normalization. -/

noncomputable section

open scoped ComplexConjugate
open Real
namespace HiddenCurve

variable {I W : Type} [Fintype I] [Fintype W]

abbrev H (I : Type) := I → ℂ

def ip (x y : H I) : ℂ := ∑ i, conj (x i) * y i

def dot (x y : H I) : ℝ := (ip x y).re

def sq (x : H I) := dot x x

theorem ip_symm (x y : H I) : ip y x = conj (ip x y) := by
  simp [ip, map_sum, mul_comm]

theorem ip_add (x y z : H I) : ip x (y + z) = ip x y + ip x z := by
  simp [ip, mul_add, Finset.sum_add_distrib]

theorem ip_sub (x y z : H I) : ip x (y - z) = ip x y - ip x z := by
  simp [ip, mul_sub, Finset.sum_sub_distrib]

theorem ip_mul (x y : H I) (a : ℂ) : ip x (a • y) = a * ip x y := by
  simp [ip, Finset.mul_sum, mul_left_comm]

theorem ip_sub_left (x y z : H I) : ip (x - y) z = ip x z - ip y z := by
  rw [ip_symm, ip_sub, map_sub, ← ip_symm, ← ip_symm]

theorem ip_mul_left (x y : H I) (a : ℂ) : ip (a • x) y = conj a * ip x y := by
  rw [ip_symm, ip_mul, map_mul, ← ip_symm]

theorem ip_self (x : H I) : ip x x = (sq x : ℂ) := by
  have h := ip_symm x x
  apply Complex.ext
  · rfl
  · have hi := congrArg Complex.im h
    rw [Complex.conj_im] at hi
    rw [Complex.ofReal_im]
    linarith

theorem dot_comm (x y : H I) : dot x y = dot y x := by
  unfold dot
  rw [ip_symm x y, Complex.conj_re]

theorem dot_add (x y z : H I) : dot x (y + z) = dot x y + dot x z := by
  simp only [dot, ip_add, Complex.add_re]

theorem dot_sub (x y z : H I) : dot x (y - z) = dot x y - dot x z := by
  simp only [dot, ip_sub, Complex.sub_re]

theorem dot_scale (x y : H I) (a : ℝ) : dot x ((a : ℂ) • y) = a * dot x y := by
  unfold dot
  rw [ip_mul]
  simp [Complex.mul_re]

theorem dot_add_left (x y z : H I) : dot (x + y) z = dot x z + dot y z := by
  rw [dot_comm, dot_add, dot_comm z x, dot_comm z y]

theorem dot_sub_left (x y z : H I) : dot (x - y) z = dot x z - dot y z := by
  rw [dot_comm, dot_sub, dot_comm z x, dot_comm z y]

theorem dot_scale_left (x y : H I) (a : ℝ) : dot ((a : ℂ) • x) y = a * dot x y := by
  rw [dot_comm, dot_scale, dot_comm y x]

theorem sq_sum (x : H I) : sq x = ∑ i, Complex.normSq (x i) := by
  simp [sq, dot, ip, Complex.re_sum, Complex.mul_re, Complex.normSq_apply]

theorem sq_nonneg (x : H I) : 0 ≤ sq x := by
  rw [sq_sum]
  exact Finset.sum_nonneg fun _ _ => Complex.normSq_nonneg _

theorem sq_zero (x : H I) (h : sq x = 0) : x = 0 := by
  rw [sq_sum, Finset.sum_eq_zero_iff_of_nonneg (fun _ _ => Complex.normSq_nonneg _)] at h
  funext i
  exact Complex.normSq_eq_zero.mp (h i (Finset.mem_univ i))

theorem sq_add (x y : H I) : sq (x + y) = sq x + sq y + 2 * dot x y := by
  simp only [sq, dot_add, dot_add_left, dot_comm y x]
  ring

theorem sq_sub (x y : H I) : sq (x - y) = sq x + sq y - 2 * dot x y := by
  simp only [sq, dot_sub, dot_sub_left, dot_comm y x]
  ring

theorem sq_scale (x : H I) (a : ℝ) : sq ((a : ℂ) • x) = a ^ 2 * sq x := by
  simp only [sq, dot_scale_left, dot_scale]
  ring

/-- A complex linear bijection preserving the Hermitian form. -/
structure U (I : Type) [Fintype I] where
  run : H I ≃ₗ[ℂ] H I
  keep : ∀ x y, ip (run x) (run y) = ip x y

instance : CoeFun (U I) (fun _ => H I → H I) := ⟨fun a => a.run⟩

theorem U.dot_eq (a : U I) (x y : H I) : dot (a x) (a y) = dot x y :=
  congrArg Complex.re (a.keep x y)

theorem U.sq_eq (a : U I) (x : H I) : sq (a x) = sq x := a.dot_eq x x

def U.one : U I := ⟨LinearEquiv.refl ℂ _, fun _ _ => rfl⟩

def U.thenU (a b : U I) : U I where
  run := a.run.trans b.run
  keep x y := (b.keep (a x) (a y)).trans (a.keep x y)

def U.inv (a : U I) : U I where
  run := a.run.symm
  keep x y := by
    have h := a.keep (a.run.symm x) (a.run.symm y)
    rw [LinearEquiv.apply_symm_apply, LinearEquiv.apply_symm_apply] at h
    exact h.symm

@[simp] theorem U.apply_inv (a : U I) (x : H I) : a (a.inv x) = x :=
  a.run.apply_symm_apply x

@[simp] theorem U.inv_apply (a : U I) (x : H I) : a.inv (a x) = x :=
  a.run.symm_apply_apply x

/-- Orthogonality to the full range determines the orthogonal projector. -/
structure Test (I : Type) [Fintype I] where
  project : H I →ₗ[ℂ] H I
  perp : ∀ x y, ip (x - project x) (project y) = 0

theorem Test.orth (P : Test I) (x y : H I) : dot (x - P.project x) (P.project y) = 0 := by
  rw [dot, P.perp]
  rfl

theorem Test.split (P : Test I) (x : H I) :
    sq (x - P.project x) + sq (P.project x) = sq x := by
  have h := sq_add (x - P.project x) (P.project x)
  rw [sub_add_cancel, P.orth] at h
  linarith

end HiddenCurve
