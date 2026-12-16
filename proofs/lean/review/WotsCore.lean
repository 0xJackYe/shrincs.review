import Mathlib.LinearAlgebra.Dimension.Finrank
import Mathlib.LinearAlgebra.Dimension.Constructions
import Mathlib.LinearAlgebra.FiniteDimensional.Lemmas
import Mathlib.Data.ZMod.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.IntervalCases
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.LinearAlgebra.Dimension.DivisionRing
import Mathlib.Algebra.Field.ZMod
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.LinearAlgebra.StdBasis
open Finset Module
open scoped Classical
namespace Frontier
abbrev F := ZMod 2
abbrev V (k : ℕ) := Fin k → F
abbrev Pos := Fin 4 × Fin 32
abbrev Labels (k : ℕ) := Pos → V k
variable {k r : ℕ}
def sg (b : F) : ℤ := if b = 0 then 1 else -1
theorem sg_add : ∀ x y : F, sg (x+y) = sg x * sg y := by decide +kernel
theorem twice : ∀ x : F, x+x = 0 := by decide +kernel
theorem double (x : V k) : x+x = 0 := funext fun i => twice (x i)
theorem sg_sq (b : F) : sg b * sg b = 1 := by rw [← sg_add, twice]; rfl
theorem cardV (k : ℕ) : Fintype.card (V k) = 2^k := by simp [V,F,ZMod.card]
def dot (x : V k) : V k →ₗ[F] F where
  toFun y := ∑ i, x i * y i
  map_add' y z := by simp [mul_add, sum_add_distrib]
  map_smul' c y := by simp [Finset.mul_sum, mul_left_comm]
theorem dot_comm (x y : V k) : dot x y = dot y x := by
  change ∑ i, x i * y i = ∑ i, y i * x i
  simp [mul_comm]
def unitV (i : Fin k) : V k := fun j => if j = i then 1 else 0
@[simp] theorem dot_unit (x : V k) (i : Fin k) : dot x (unitV i) = x i := by
  simp [dot, unitV]
theorem ortho (l : V k →ₗ[F] F) :
    (∑ x, sg (l x)) = if l = 0 then (2:ℤ)^k else 0 := by
  split
  · subst l; simp [sg]
  · rename_i hn
    obtain ⟨u, hu⟩ : ∃ u, l u ≠ 0 := by
      by_contra! h; exact hn (LinearMap.ext h)
    have hh := Equiv.sum_comp (Equiv.addRight u) (fun x => sg (l x))
    simp only [Equiv.coe_addRight, map_add, sg_add, show sg (l u) = -1 by simp [sg,hu],
      mul_neg, mul_one, sum_neg_distrib] at hh
    omega
theorem delta (x y : V k) :
    (∑ u, sg (dot x u) * sg (dot y u)) = if x = y then (2:ℤ)^k else 0 := by
  have e : dot x + dot y = 0 ↔ x = y := by
    constructor
    · intro h
      funext i
      have a := DFunLike.congr_fun h (unitV i)
      simp only [LinearMap.add_apply, dot_unit, LinearMap.zero_apply] at a
      exact add_right_cancel (a.trans (twice _).symm)
    · rintro rfl; exact LinearMap.ext fun z => twice _
  simp only [← sg_add, ← LinearMap.add_apply, ortho, e]
def pull (L : V r →ₗ[F] V k) (y : V k) : V r := fun i => dot y (L (unitV i))
theorem pull_dot (L : V r →ₗ[F] V k) (y : V k) (x : V r) :
    dot (pull L y) x = dot y (L x) := by
  have e : (∑ i, x i • unitV i) = x := by
    ext j; simp [Finset.sum_apply, unitV]
  conv => rhs; rw [← e, map_sum, map_sum]
  simp [dot, pull, mul_comm]

theorem restrictKer {Y : Type} [AddCommGroup Y] [Module F Y] [Module.Finite F Y]
    (l : V k →ₗ[F] Y) (h : r + finrank F Y ≤ k) :
    ∃ L : V r →ₗ[F] V k, Function.Injective L ∧ ∀ x, l (L x) = 0 := by
  have hr := l.finrank_range_add_finrank_ker
  have hb := l.range.finrank_le
  simp only [V, finrank_pi, Fintype.card_fin] at hr
  let Z := V (finrank F l.ker - r)
  let e := LinearEquiv.ofFinrankEq (V r × Z) l.ker (R := F) (by
    rw [Module.finrank_prod]; simp only [Z, V, finrank_pi, Fintype.card_fin]; omega)
  refine ⟨l.ker.subtype.comp (e.toLinearMap.comp (LinearMap.inl _ _ _)), ?_, fun x =>
    (e (x,0)).property⟩
  intro x y he
  exact congrArg Prod.fst (e.injective (Subtype.ext he : e (x,0) = e (y,0)))

def wt (a : Fin 32 → F) := #{i | a i ≠ 0}
theorem wt_cast (a : Fin 32 → F) : (wt a : F) = ∑ i, a i := by
  rw [wt, ← sum_boole]
  exact sum_congr rfl fun i _ => (show ∀ b : F, (if b ≠ 0 then (1:F) else 0) = b by decide +kernel) _
theorem wt_int (a : Fin 32 → F) : (wt a : ℤ) = ∑ i, (if a i = 0 then 0 else (1:ℤ)) := by
  rw [wt, ← sum_boole]; simp only [ne_eq, ite_not]
theorem wt_le (a : Fin 32 → F) : wt a ≤ 32 := by
  simpa [wt] using card_filter_le univ (fun i => a i ≠ 0)
end Frontier
