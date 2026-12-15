import CrowdedPairs
import CrowdedParity
open Finset
open scoped BigOperators
noncomputable section
namespace Crowded
attribute [local irreducible] L p D
set_option maxRecDepth 12000
set_option maxHeartbeats 800000

abbrev Event := Draws → Leaves → Prop
def pr (P : Event) := 𝔼 a, 𝔼 w, ind (P a w)

def E (c : ℝ) : Event := fun a w => tail a w c
def missed (j : ℕ) (c : ℝ) : Event := fun a w => crowded j a ∧ ¬tail a w c
def extra (j : ℕ) (c : ℝ) : Event := fun a w => tail a w c ∧ ¬crowded j a
def diff (j : ℕ) (c : ℝ) : Event := fun a w => missed j c a w ∨ extra j c a w

lemma monoPr {P Q : Event} (h : ∀ a w, P a w → Q a w) : pr P ≤ pr Q := by
  refine expect_le_expect fun a _ => expect_le_expect fun w _ => ?_
  by_cases hp : P a w
  · rw [ind_yes hp, ind_yes (h a w hp)]
  · rw [ind_no hp]; exact ind_nn _

lemma unionPr {P Q R : Event} (h : ∀ a w, P a w → Q a w ∨ R a w) :
    pr P ≤ pr Q + pr R := by
  unfold pr
  rw [← expect_add_distrib]
  refine expect_le_expect fun a _ => ?_
  rw [← expect_add_distrib]
  refine expect_le_expect fun w _ => ?_
  by_cases hp : P a w
  · rcases h a w hp with hq|hr
    · rw [ind_yes hq]; exact (ind_le _).trans (le_add_of_nonneg_right (ind_nn _))
    · rw [ind_yes hr]; exact (ind_le _).trans (le_add_of_nonneg_left (ind_nn _))
  · rw [ind_no hp]; exact add_nonneg (ind_nn _) (ind_nn _)

lemma hprob (j : ℕ) : pr (fun a _ => crowded j a) = probH j := by
  simp only [pr, Fintype.expect_const, probH]

lemma splitPr (j : ℕ) (c : ℝ) :
    probH j ≤ pr (E c) + pr (missed j c) ∧
    pr (E c) ≤ probH j + pr (extra j c) ∧
    pr (diff j c) ≤ pr (missed j c) + pr (extra j c) := by
  rw [← hprob]
  refine ⟨unionPr ?_, unionPr ?_, unionPr fun _ _ h => h⟩
  · intro a w h
    exact or_iff_not_imp_left.mpr fun hn => ⟨h,hn⟩
  · intro a w h
    exact or_iff_not_imp_left.mpr fun hn => ⟨h,hn⟩

def light (a : Draws) (w : Leaves) (m : Test) :=
  ∑ i, if count a i ≤ 7 then coeff a w m i else 0

def heavy (a : Draws) :=
  ∑ i, if count a i ≤ 7 then 0 else v (count a i)

lemma separate (a : Draws) (w : Leaves) (m : Test) :
    |total a w m| ≤ |light a w m| + heavy a := by
  have h : |total a w m - light a w m| ≤ heavy a := by
    unfold total light heavy
    rw [← sum_sub_distrib]
    refine (abs_sum_le_sum_abs _ _).trans (sum_le_sum fun i _ => ?_)
    split
    · simp
    · rw [sub_zero]
      exact (abs_bound a w m i).trans (size_bound a w i)
  linarith only [h, abs_sub_abs_le_abs_sub (total a w m) (light a w m)]

def thin : Event := fun a w => W a w < 0.210
def fluct (z : ℝ) : Event :=
  fun a w => ∃ m, m ≠ trivialTest ∧ z < |light a w m|
def large (j : ℕ) (c z : ℝ) : Event :=
  fun a _ => ¬crowded j a ∧ 0.210 * c - z < heavy a

lemma residual {c z w t l b : ℝ} (hc : 0 ≤ c) (hw : 0.210 ≤ w) (ht : c*w < t)
    (hl : l ≤ z) (hs : t ≤ l+b) : 0.210*c-z < b := by
  linarith only [ht,hl,hs,mul_le_mul_of_nonneg_left hw hc]

set_option linter.constructorNameAsVariable false in
lemma extra_bound (j : ℕ) (c z : ℝ) (hc : 0 ≤ c) :
    pr (extra j c) ≤ pr thin + (pr (fluct z) + pr (large j c z)) := by
  refine le_trans (unionPr (Q := thin) (R := fun a w => fluct z a w ∨ large j c z a w) ?_)
    (add_le_add le_rfl (unionPr fun _ _ h => h))
  rintro a w ⟨⟨m,hm,ht⟩,hn⟩
  by_cases hw : W a w < 0.210
  · left; exact hw
  right
  rcases lt_or_ge z |light a w m| with hl|hl
  · left; exact ⟨m,hm,hl⟩
  right
  refine ⟨hn, ?_⟩
  exact residual hc (le_of_not_gt hw) ht hl (separate a w m)

def shortfall (j k : ℕ) (q : ℝ) : Event := fun a w =>
  ∃ i, j ≤ count a i ∧ count a i < k ∧ weight a w i < q

def overload (j k : ℕ) : Event := fun a w =>
  ∃ i, j ≤ count a i ∧ count a i < k ∧ 0.214 < W a w - weight a w i

lemma forceScalar {f l w u q : ℝ} (hp : 0 ≤ f) (hl : f ≤ l)
    (hf : f*(0.214+q) < l*q) (hw : q ≤ u) (h : w-u ≤ 0.214) : f*w < l*u := by
  linarith only [hf, mul_le_mul_of_nonneg_left h hp,
    mul_le_mul_of_nonneg_right hl (sub_nonneg.mpr hw)]

lemma missed_bound (j k : ℕ) (c q : ℝ) (hc : 0 ≤ c)
    (hl : 1 + L*c ≤ (L:ℝ)) (hf : (1+L*c)*(0.214+q) < L*q) :
    pr (missed j c) ≤ mu k + (pr (shortfall j k q) + pr (overload j k)) := by
  refine le_trans (unionPr (Q := fun a _ => crowded k a)
    (R := fun a w => shortfall j k q a w ∨ overload j k a w) ?_)
    (add_le_add ((hprob k).le.trans (H_limits k).2) (unionPr fun _ _ h => h))
  rintro a w ⟨⟨i,hi⟩,he⟩
  rcases le_or_gt k (count a i) with hk|hk
  · exact Or.inl ⟨i,hk⟩
  right
  rcases lt_or_ge (weight a w i) q with hw|hw
  · exact Or.inl ⟨i,hi,hk,hw⟩
  right
  refine ⟨i,hi,hk,?_⟩
  by_contra! h
  apply he
  apply forced a w i c hc
  have hp : 0 ≤ 1 + L*c := by positivity
  exact forceScalar hp hl hf hw h

end Crowded
