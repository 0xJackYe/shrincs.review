-- SPDX-License-Identifier: MIT
-- PRF-000017 / TASK-030537
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Tactic.Linarith

/-!
# Three scalar probability comparisons

Each comparison concerns a single pair of probabilities. The input to
the outer comparison contains the actual first probability i. The other
probability g and the common charges F and E stay outside it.
-/

namespace ScalarHops

open Real
noncomputable section

/-- Both estimates use the same earlier probability, cap and charge. -/
structure Pair (p t v : ℝ) : Prop where
  hp : 0 ≤ p
  ht : 0 ≤ t
  hv : 0 ≤ v
  prob : p ≤ t + √v
  root : √p ≤ √t + √v

/-- Move from an exact later probability q to any upper bound t. -/
theorem Pair.cap {p q t v : ℝ} (h : Pair p q v) (hqt : q ≤ t) : Pair p t v where
  hp := h.hp
  ht := h.ht.trans hqt
  hv := h.hv
  prob := h.prob.trans (add_le_add_left hqt _)
  root := h.root.trans (add_le_add_left (sqrt_le_sqrt hqt) _)

/-- Pointwise choice of the two original costs. -/
def P (v t : ℝ) : ℝ := min (t + √v) (2 * t + 2 * v)

/-- Square the sum before substituting an upper bound for the cross term. -/
def N (v t : ℝ) : ℝ := min (t + √v) ((√t + √v) ^ 2)

theorem expanded {v t : ℝ} (ht : 0 ≤ t) (hv : 0 ≤ v) :
    N v t = min (t + √v) (t + v + 2 * √(t * v)) := by
  unfold N
  rw [sqrt_mul ht]
  congr 1
  linarith only [sq_sqrt ht, sq_sqrt hv]

theorem Pair.bound {p t v : ℝ} (h : Pair p t v) : p ≤ N v t := by
  apply le_min h.prob
  calc
    p = (√p) ^ 2 := (sq_sqrt h.hp).symm
    _ ≤ (√t + √v) ^ 2 := pow_le_pow_left₀ (sqrt_nonneg p) h.root 2

theorem slack {t v : ℝ} (ht : 0 ≤ t) (hv : 0 ≤ v) :
    2 * t + 2 * v - (√t + √v) ^ 2 = (√t - √v) ^ 2 := by
  linarith only [sq_sqrt ht, sq_sqrt hv]

theorem tighter {t v : ℝ} (ht : 0 ≤ t) (hv : 0 ≤ v) : N v t ≤ P v t := by
  apply min_le_min le_rfl
  exact sub_nonneg.mp ((slack ht hv).symm ▸ sq_nonneg (√t - √v))

theorem root_wins {v t : ℝ} (ht : 0 ≤ t) (hv : 0 < v) :
    (√t + √v) ^ 2 ≤ t + √v ↔ 2 * √t + √v ≤ 1 := by
  have cancel : (2 * √t + √v) * √v ≤ 1 * √v ↔ 2 * √t + √v ≤ 1 :=
    mul_le_mul_iff_left₀ (sqrt_pos.mpr hv)
  rw [← cancel]
  constructor <;> intro h <;> linarith only [h, sq_sqrt ht]

theorem zero_charge {t : ℝ} (ht : 0 ≤ t) : N 0 t = t := by
  simp [N, sq_sqrt ht]

theorem N_mono (v : ℝ) : Monotone (N v) := by
  intro s t h
  exact min_le_min (add_le_add_left h _)
    (pow_le_pow_left₀ (add_nonneg (sqrt_nonneg s) (sqrt_nonneg v))
      (add_le_add_left (sqrt_le_sqrt h) _) 2)

theorem N_charge_mono (t : ℝ) : Monotone (fun v => N v t) := by
  intro v w h
  have hr := add_le_add_right (sqrt_le_sqrt h) (√t)
  exact min_le_min (add_le_add_right (sqrt_le_sqrt h) t)
    (pow_le_pow_left₀ (add_nonneg (sqrt_nonneg t) (sqrt_nonneg v)) hr 2)

theorem P_charge_mono (t : ℝ) : Monotone (fun v => P v t) := by
  intro v w h
  exact min_le_min (add_le_add_right (sqrt_le_sqrt h) t) (by linarith only [h])

theorem P_mono (v : ℝ) : Monotone (P v) := by
  intro s t h
  exact min_le_min (add_le_add_left h _) (by linarith only [h])

/-- I is inside H. G, F and E are each added once outside H.
    F and E may be arbitrary reals. A and B occur only through A + B + i. -/
theorem compose {A B i g h tI tG vI vG vH : ℝ} (F E : ℝ)
    (hi : Pair i tI vI) (hg : Pair g tG vG) (hh : Pair h (A + B + i) vH) :
    F + E + g + h ≤ F + E + N vG tG + N vH (A + B + N vI tI) ∧
    F + E + N vG tG + N vH (A + B + N vI tI) ≤
      F + E + P vG tG + P vH (A + B + P vI tI) := by
  have liftI : A + B + i ≤ A + B + N vI tI := add_le_add_right hi.bound _
  have oldI := add_le_add_right (tighter hi.ht hi.hv) (A + B)
  constructor
  · exact add_le_add (add_le_add_right hg.bound _)
      (hh.bound.trans (N_mono vH liftI))
  · exact add_le_add (add_le_add_right (tighter hg.ht hg.hv) _)
      ((tighter (hh.ht.trans liftI) hh.hv).trans (P_mono vH oldI))

/-- The flag fixes the family for all three steps. Each step still has
    an independent choice between the additive and second branch. -/
def second (tight : Bool) (v t : ℝ) : ℝ :=
  if tight then (√t + √v) ^ 2 else 2 * t + 2 * v

def cost (tight : Bool) (v t : ℝ) : ℝ :=
  min (t + √v) (second tight v t)

def branch (tight : Bool) (v t : ℝ) (b : Bool) : ℝ :=
  if b then second tight v t else t + √v

theorem branch_mono (tight : Bool) (v : ℝ) (b : Bool) :
    Monotone (fun t => branch tight v t b) := by
  intro s t h
  cases b
  · exact add_le_add_left h _
  · cases tight
    · show 2 * s + 2 * v ≤ 2 * t + 2 * v
      linarith only [h]
    · exact pow_le_pow_left₀ (add_nonneg (sqrt_nonneg s) (sqrt_nonneg v))
        (add_le_add_left (sqrt_le_sqrt h) _) 2

theorem cost_le (tight : Bool) (v t : ℝ) (b : Bool) :
    cost tight v t ≤ branch tight v t b := by
  cases b
  · exact min_le_left _ _
  · exact min_le_right _ _

theorem attained (tight : Bool) (v t : ℝ) :
    ∃ b, branch tight v t b = cost tight v t := by
  rcases le_total (t + √v) (second tight v t) with h | h
  · exact ⟨false, (min_eq_left h).symm⟩
  · exact ⟨true, (min_eq_right h).symm⟩

/-- Independent choices in order I, G, H. False selects the additive branch. -/
def choice (tight : Bool) (A B F E tI tG vI vG vH : ℝ) (a b c : Bool) : ℝ :=
  F + E + branch tight vG tG b + branch tight vH (A + B + branch tight vI tI a) c

def eight (f : Bool → Bool → Bool → ℝ) : ℝ :=
  min (min (min (f false false false) (f false false true))
           (min (f false true false) (f false true true)))
      (min (min (f true false false) (f true false true))
           (min (f true true false) (f true true true)))

theorem le_eight {x : ℝ} {f : Bool → Bool → Bool → ℝ} :
    x ≤ eight f ↔ ∀ a b c, x ≤ f a b c := by
  simp only [eight, le_min_iff, Bool.forall_bool]

/-- Equality includes attainment even when either inner comparison ties. -/
theorem pointwise_minimum (tight : Bool) (A B F E tI tG vI vG vH : ℝ) :
    F + E + cost tight vG tG + cost tight vH (A + B + cost tight vI tI) =
      eight (choice tight A B F E tI tG vI vG vH) := by
  apply le_antisymm
  · apply le_eight.mpr
    intro a b c
    have inner := add_le_add_right (cost_le tight vI tI a) (A + B)
    exact add_le_add (add_le_add_right (cost_le tight vG tG b) _)
      ((cost_le tight vH _ c).trans (branch_mono tight vH c inner))
  · obtain ⟨a, ha⟩ := attained tight vI tI
    obtain ⟨b, hb⟩ := attained tight vG tG
    obtain ⟨c, hc⟩ := attained tight vH (A + B + cost tight vI tI)
    have h := le_eight.mp (le_refl (eight (choice tight A B F E tI tG vI vG vH))) a b c
    simpa only [choice, ha, hb, hc] using h

theorem original_minimum (A B F E tI tG vI vG vH : ℝ) :
    F + E + P vG tG + P vH (A + B + P vI tI) =
      eight (choice false A B F E tI tG vI vG vH) :=
  pointwise_minimum false A B F E tI tG vI vG vH

theorem tightened_minimum (A B F E tI tG vI vG vH : ℝ) :
    F + E + N vG tG + N vH (A + B + N vI tI) =
      eight (choice true A B F E tI tG vI vG vH) :=
  pointwise_minimum true A B F E tI tG vI vG vH

end
end ScalarHops
