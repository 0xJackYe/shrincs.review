-- SPDX-License-Identifier: MIT
-- PRF-000038 / TASK-030524
import HiddenSpace

/-! One hidden draw, an orthonormal chart at each step and a fixed test. -/

noncomputable section

open scoped ComplexConjugate
open Real
namespace HiddenCurve

variable {I W : Type} [Fintype I] [Fintype W]

structure Law (W : Type) [Fintype W] where
  mass : W → ℝ
  pos : ∀ w, 0 ≤ mass w
  total : ∑ w, mass w = 1

def avg (d : Law W) (f : W → ℝ) := ∑ w, d.mass w * f w

theorem avg_add (d : Law W) (f g : W → ℝ) :
    avg d (fun w => f w + g w) = avg d f + avg d g := by
  simp only [avg, mul_add, Finset.sum_add_distrib]

theorem avg_sub (d : Law W) (f g : W → ℝ) :
    avg d (fun w => f w - g w) = avg d f - avg d g := by
  simp only [avg, mul_sub, Finset.sum_sub_distrib]

theorem avg_mul (d : Law W) (c : ℝ) (f : W → ℝ) :
    avg d (fun w => c * f w) = c * avg d f := by
  simp only [avg, Finset.mul_sum, mul_left_comm c]

theorem avg_const (d : Law W) (c : ℝ) : avg d (fun _ => c) = c := by
  rw [avg, ← Finset.sum_mul, d.total, one_mul]

theorem avg_le (d : Law W) {f g : W → ℝ} (h : ∀ w, f w ≤ g w) : avg d f ≤ avg d g :=
  Finset.sum_le_sum fun w _ => mul_le_mul_of_nonneg_left (h w) (d.pos w)

theorem avg_nn (d : Law W) {f : W → ℝ} (h : ∀ w, 0 ≤ f w) : 0 ≤ avg d f :=
  Finset.sum_nonneg fun w _ => mul_nonneg (d.pos w) (h w)

theorem avg_sum (d : Law W) (f : W → I → ℝ) :
    avg d (fun w => ∑ i, f w i) = ∑ i, avg d (fun w => f w i) := by
  simp only [avg, Finset.mul_sum]
  exact Finset.sum_comm

open Classical in
def flag (p : Prop) : ℝ := if p then 1 else 0

/-- Equivalent indices in the fixed chart form one orthogonal block.
Locality says each output coordinate uses only that block. A mark can
overestimate the event of a nonidentity action. -/
structure Step (I : Type) [Fintype I] (d : Law W) (r : ℝ) where
  chart : U I
  action : W → U I
  block : Setoid I
  localize : ∀ w i (x y : H I), (∀ k, block.r i k → x k = y k) →
    action w x i = action w y i
  marked : W → I → Prop
  same : ∀ w i k, block.r i k → (marked w i ↔ marked w k)
  rare : ∀ i, avg d (fun w => flag (marked w i)) ≤ r
  fixed : ∀ w i, ¬ marked w i → ∀ x, action w x i = x i

variable {d : Law W} {r : ℝ}

/-- Return to the reference frame after acting in the chosen chart. -/
def Step.gate (s : Step I d r) (w : W) : U I :=
  (s.chart.thenU (s.action w)).thenU s.chart.inv

theorem Step.chart_gate (s : Step I d r) (w : W) (x : H I) :
    s.chart (s.gate w x) = s.action w (s.chart x) :=
  s.chart.apply_inv _

/-- The sum is controlled per address before averaging over labels.
The two input vectors here must not depend on the hidden draw. -/
theorem Step.energy (s : Step I d r) (x y : H I) :
    (1 - r) * sq (x + y) ≤ avg d (fun w => sq (s.gate w x + y)) := by
  have h (i : I) :
      (1 - r) * Complex.normSq (s.chart (x + y) i) ≤
        avg d (fun w => Complex.normSq (s.chart (s.gate w x + y) i)) := by
    let m := Complex.normSq (s.chart (x + y) i)
    have hm : 0 ≤ m := Complex.normSq_nonneg _
    calc
      _ ≤ m - m * avg d (fun w => flag (s.marked w i)) := by
        change (1 - r) * m ≤ _
        nlinarith [mul_le_mul_of_nonneg_left (s.rare i) hm]
      _ = avg d (fun w => m - m * flag (s.marked w i)) := by
        rw [avg_sub, avg_const, avg_mul]
      _ ≤ _ := by
        apply avg_le
        intro w
        by_cases hw : s.marked w i
        · simp only [flag, if_pos hw, mul_one, sub_self]
          exact Complex.normSq_nonneg _
        · simp only [flag, if_neg hw, mul_zero, sub_zero]
          have add (u v : H I) : s.chart (u + v) = s.chart u + s.chart v :=
            map_add s.chart.run u v
          dsimp only [m]
          rw [add, add, Pi.add_apply, Pi.add_apply, s.chart_gate, s.fixed w i hw]
  have hs (z : H I) : sq z = ∑ i, Complex.normSq (s.chart z i) :=
    (s.chart.sq_eq z).symm.trans (sq_sum _)
  simp only [hs, Finset.mul_sum, avg_sum]
  exact Finset.sum_le_sum fun i _ => h i

theorem Step.compare (s : Step I d r) {x y : H I} (hx : sq x = 1) (hy : sq y = 1) :
    (1 - r) * dot x y - r ≤ avg d (fun w => dot (s.gate w x) y) := by
  have h := s.energy x y
  simp only [sq_add, U.sq_eq, hx, hy, avg_add, avg_const, avg_mul] at h
  linarith

/-- A slot sequence is indexed from zero. Only its first q entries are used.
An arbitrary finite list of slots can be extended by identity steps. -/
structure Model (I : Type) [Fintype I] (d : Law W) (r : ℝ) where
  v : H I
  unit : sq v = 1
  slots : ℕ → Step I d r
  test : Test I

def Model.state (m : Model I d r) (w : W) : ℕ → H I
  | 0 => m.v
  | j + 1 => (m.slots j).gate w (m.state w j)

theorem Model.norm (m : Model I d r) (w : W) (j : ℕ) : sq (m.state w j) = 1 := by
  induction j with
  | zero => exact m.unit
  | succ j ih => rw [state, U.sq_eq, ih]

def Model.base (m : Model I d r) := sq (m.test.project m.v)

def Model.score (m : Model I d r) (q : ℕ) :=
  avg d (fun w => sq (m.test.project (m.state w q)))

theorem Model.atMostOne (m : Model I d r) (q : ℕ) : m.score q ≤ 1 := by
  calc
    _ ≤ avg d (fun _ => 1) := by
      apply avg_le
      intro w
      have h := m.test.split (m.state w q)
      rw [m.norm] at h
      linarith [sq_nonneg (m.state w q - m.test.project (m.state w q))]
    _ = _ := avg_const _ _

/-- Both finite index sets can vary in taking the supremum. -/
def attainable (p r : ℝ) (q : ℕ) : Set ℝ :=
  {a | ∃ (I W : Type) (_ : Fintype I) (_ : Fintype W) (d : Law W)
       (m : Model I d r), m.base = p ∧ m.score q = a}

end HiddenCurve
