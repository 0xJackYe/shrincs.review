-- SPDX-License-Identifier: MIT
-- PRF-000033 / TASK-045368
import BatchTrees

/-!
# Kraft sums and a strict prefix inequality

Measure mass in units of one leaf at depth a. Every proper prefix
leaves a positive unused mass. Integrality then saves one full unit
in the lower bound on its depth sum.
-/

noncomputable section
namespace RoundedTree

def wt (a d : ℕ) : ℚ := 2^a / 2^d
def mass (a : ℕ) (l : List ℕ) : ℚ := (l.map (wt a)).sum

theorem mass_cat (a : ℕ) (l r : List ℕ) : mass a (l ++ r) = mass a l + mass a r := by
  simp [mass]

theorem tree_sum (a d : ℕ) (t : Tree) : mass a (levels d t) = wt a d := by
  induction t generalizing d with
  | tip => simp [levels, mass]
  | fork l r ih jh =>
    rw [levels, mass_cat, ih, jh]
    simp only [wt, pow_succ]
    ring

theorem Shape.kraft {L : List ℕ} (h : Shape L) (a : ℕ) :
    mass a L = 2^a := by
  obtain ⟨t, ht⟩ := h.2
  calc
    mass a L = mass a (levels 0 t) := (ht.map (wt a)).sum_eq
    _ = 2^a := by simp [tree_sum, wt]

theorem mass_nonneg (a : ℕ) (l : List ℕ) : 0 ≤ mass a l := by
  apply List.sum_nonneg
  intro w hw
  obtain ⟨d, _, rfl⟩ := List.mem_map.mp hw
  unfold wt
  positivity

theorem one_leaf (a d : ℕ) : ((a:ℚ)+1) ≤ d + wt a d := by
  by_cases h : d ≤ a
  · have h₀ : a-d+1 ≤ 2^(a-d) := Nat.lt_two_pow_self
    have h₁ : ((a-d:ℕ):ℚ) + 1 ≤ (2:ℚ)^(a-d) := by exact_mod_cast h₀
    have h₂ : wt a d = (2:ℚ)^(a-d) := by
      rw [wt, div_eq_iff (by positivity), ← pow_add, Nat.sub_add_cancel h]
    rw [Nat.cast_sub h] at h₁
    linarith only [h₁, h₂]
  · have hj : (a:ℚ)+1 ≤ d := by exact_mod_cast Nat.lt_of_not_ge h
    exact le_add_of_le_of_nonneg hj (by unfold wt; positivity)

theorem many_leaves (a : ℕ) (l : List ℕ) :
    (((a+1)*l.length:ℕ):ℚ) ≤ l.sum + mass a l := by
  induction l with
  | nil => simp [mass]
  | cons d l ih =>
    rw [List.length_cons, List.sum_cons, show mass a (d::l) = wt a d + mass a l by
      simp [mass]]
    push_cast at ih ⊢
    linarith only [ih, one_leaf a d]

theorem strict_prefix {x xs : List ℕ} (h : Shape (x ++ xs))
    (hn : x.length < 256) (a : ℕ) :
    (a+1)*x.length + 1 ≤ x.sum + 2^a := by
  have hl := h.1
  rw [List.length_append] at hl
  have hm : 0 < mass a xs := by
    cases xs with
    | nil => simp at hl; omega
    | cons d ds =>
      have hp : 0 < wt a d := by unfold wt; positivity
      rw [show mass a (d::ds) = wt a d + mass a ds by simp [mass]]
      exact add_pos_of_pos_of_nonneg hp (mass_nonneg _ _)
  have hk := h.kraft a
  rw [mass_cat] at hk
  have hlt : (((a+1)*x.length:ℕ):ℚ) < x.sum + (2:ℚ)^a :=
    (many_leaves a x).trans_lt (by linarith only [hm, hk])
  have hh : (a+1)*x.length < x.sum + 2^a := by exact_mod_cast hlt
  exact hh

theorem full_depth {L : List ℕ} (h : Shape L) : 2048 ≤ L.sum := by
  have e := many_leaves 8 L
  rw [h.kraft, h.1] at e
  have a : (8+1)*256 ≤ L.sum + 2^8 := by exact_mod_cast e
  omega

end RoundedTree
