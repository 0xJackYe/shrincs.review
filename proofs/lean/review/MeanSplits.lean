-- SPDX-License-Identifier: MIT
-- PRF-000032 / TASK-045367
import MeanCurve

/-!
# Splitting independent trials

One split has an exact formula for every test function. Arbitrary
permutations let each step select any trial. A zero piece is allowed
and gives equality instead of strict inequalities.
-/

open Finset
noncomputable section
namespace FixedMean

theorem split_identity (ps : List ℝ) (a b : ℝ) (F : ℕ → ℝ) :
    av (a::b::ps) F - av ((a+b)::ps) F = a*b * av ps (second F) := by
  unfold second
  rw [av_add, av_sub, av_mul]
  simp only [av]
  ring

def squares (ps : List ℝ) : ℝ := (ps.map (fun p => p^2)).sum
def dropSq (u v : List ℝ) : ℝ := (squares u - squares v) / 2
def gain (u v : List ℝ) : ℝ := 8192^10 * (av v f - av u f)

theorem drop_one (a b : ℝ) (ps : List ℝ) :
    dropSq ((a+b)::ps) (a::b::ps) = a*b := by
  simp only [dropSq, squares, List.map_cons, List.sum_cons]
  ring

def Window (d x : ℝ) : Prop :=
  (d = 0 ∧ x = 0) ∨ (0 < d ∧ 980*d < x ∧ x < 3400*d)

theorem Window.add {d₁ d₂ x₁ x₂ : ℝ} (h : Window d₁ x₁) (g : Window d₂ x₂) :
    Window (d₁+d₂) (x₁+x₂) := by
  rcases h with ⟨rfl,rfl⟩ | ⟨hd,hl,hu⟩
  · simpa using g
  rcases g with ⟨rfl,rfl⟩ | ⟨he,hm,hv⟩
  · exact Or.inr (by simpa using And.intro hd (And.intro hl hu))
  right
  exact ⟨add_pos hd he, by linarith only [hl, hm], by linarith only [hu, hv]⟩

inductive Splits : List ℝ → List ℝ → Prop
  | reorder {u v} (h : List.Perm u v) : Splits u v
  | cut {a b : ℝ} {ps : List ℝ}
      (ha : 0 ≤ a) (hb : 0 ≤ b) (hp : Valid ps)
      (hs : a + b + ps.sum ≤ 1/32) : Splits ((a+b)::ps) (a::b::ps)
  | join {u v w} (hu : Splits u v) (hv : Splits v w) : Splits u w

theorem Splits.mass {u v : List ℝ} (h : Splits u v) : u.sum = v.sum := by
  induction h with
  | reorder e => exact e.sum_eq
  | cut => simp only [List.sum_cons, add_assoc]
  | join _ _ ih jh => exact ih.trans jh

theorem Splits.control {u v : List ℝ} (h : Splits u v) :
    Window (dropSq u v) (gain u v) := by
  induction h with
  | @reorder u v e =>
    have hs : squares u = squares v := (e.map (fun p => p^2)).sum_eq
    left
    simp [dropSq, gain, hs, av_perm e]
  | @cut a b ps ha hb hp hs =>
    rw [drop_one, gain, split_identity]
    rcases (mul_nonneg ha hb).eq_or_lt with hz | hz
    · left
      rw [← hz]
      simp
    obtain ⟨hl, hu⟩ := scaled_curvature hp (by linarith only [ha, hb, hs])
    right
    refine ⟨hz, ?_, ?_⟩
    · linarith only [mul_lt_mul_of_pos_right hl hz]
    · linarith only [mul_lt_mul_of_pos_right hu hz]
  | @join u v w _ _ ih jh =>
    have d : dropSq u w = dropSq u v + dropSq v w := by unfold dropSq; ring
    have g : gain u w = gain u v + gain v w := by unfold gain; ring
    rw [d, g]
    exact ih.add jh

theorem Splits.strict {u v : List ℝ} (h : Splits u v) (hp : 0 < dropSq u v) :
    980 * dropSq u v < gain u v ∧ gain u v < 3400 * dropSq u v := by
  rcases h.control with hz | ht
  · exact (hp.ne' hz.1).elim
  · exact ht.2

end FixedMean
