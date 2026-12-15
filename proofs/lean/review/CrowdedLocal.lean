import CrowdedEvents
open Finset
open scoped BigOperators
noncomputable section
namespace Crowded
attribute [local irreducible] L p D
set_option maxRecDepth 8192
set_option maxHeartbeats 800000

/-- Local exceptional events at eligible trees. The comparison is in joint
mass so it also applies when the conditioning event has probability zero. -/
def localCost (j k : ℕ) (bad : Tree → Event) (r : ℝ) : Prop :=
  ∀ i, pr (fun a w => j ≤ count a i ∧ count a i < k ∧ bad i a w) ≤
    r * (𝔼 a : Draws, hit j (count a i))

lemma unionTree (Q : Tree → Event) :
    pr (fun a w => ∃ i, Q i a w) ≤ ∑ i, pr (Q i) := by
  unfold pr
  rw [← expect_sum_comm]
  refine expect_le_expect fun a _ => ?_
  rw [← expect_sum_comm]
  refine expect_le_expect fun w _ => ?_
  by_cases h : ∃ i, Q i a w
  · rw [ind_yes h]
    obtain ⟨i,hi⟩ := h
    exact (ind_yes hi).ge.trans (single_le_sum (f := fun k => ind (Q k a w))
      (fun k _ => ind_nn _) (mem_univ i))
  · rw [ind_no h]
    exact sum_nonneg fun _ _ => ind_nn _

lemma localUnion {j k : ℕ} {bad : Tree → Event} {r : ℝ}
    (h : localCost j k bad r) :
    pr (fun a w => ∃ i, j ≤ count a i ∧ count a i < k ∧ bad i a w) ≤
    r * (𝔼 a, events j a) := by
  refine (unionTree (fun i a w => j ≤ count a i ∧ count a i < k ∧ bad i a w)).trans ?_
  unfold events
  rw [expect_sum_comm,mul_sum]
  exact sum_le_sum fun i _ => h i

lemma localSimple {j k : ℕ} {bad : Tree → Event} {r : ℝ} (hr : 0 ≤ r)
    (h : localCost j k bad r) :
    pr (fun a w => ∃ i, j ≤ count a i ∧ count a i < k ∧ bad i a w) ≤
    r * mu j := (localUnion h).trans (mul_le_mul_of_nonneg_left (events_upper j) hr)

lemma localSharp {j k : ℕ} {bad : Tree → Event} {r : ℝ} (hr : 0 ≤ r)
    (h : localCost j k bad r) :
    pr (fun a w => ∃ i, j ≤ count a i ∧ count a i < k ∧ bad i a w) ≤
    r * (probH j + (mu j)^2) := by
  have he := expect_le_expect (s := univ) (fun a _ => excess j a)
  rw [expect_add_distrib] at he
  exact (localUnion h).trans (mul_le_mul_of_nonneg_left
    (he.trans (add_le_add le_rfl (pairs_upper j))) hr)

lemma localFromDraws (j k : ℕ) (bad : Tree → Event) (r : ℝ) (hr : 0 ≤ r)
    (h : ∀ a i, j ≤ count a i → count a i < k → (𝔼 w, ind (bad i a w)) ≤ r) :
    localCost j k bad r := by
  intro i
  rw [pr,mul_expect]
  refine expect_le_expect fun a _ => ?_
  by_cases hj : j ≤ count a i
  · rw [hit, if_pos hj,mul_one]
    by_cases hk : count a i < k
    · simpa only [hj,hk,true_and] using h a i hj hk
    · simp only [hk,false_and,and_false,ind_no (not_false),Fintype.expect_const,hr]
  · simp only [hj,false_and,ind_no (not_false),Fintype.expect_const,hit,if_false,mul_zero,le_refl]

/-- Bounds on the individual trees suffice for the two global exceptions. -/
def smallAt (q : ℝ) (i : Tree) : Event := fun a w => weight a w i < q
def highRest (i : Tree) : Event := fun a w => 0.214 < W a w - weight a w i

lemma shortSimple {j k : ℕ} {q : ℝ} (h : localCost j k (smallAt q) (1/8)) :
    pr (shortfall j k q) ≤ mu j / 8 := by
  refine (localSimple (by norm_num : (0:ℝ) ≤ 1/8) h).trans ?_
  exact le_of_eq (by ring)

lemma restSimple {j k : ℕ} (h : localCost j k highRest (1/10^9)) :
    pr (overload j k) ≤ mu j / 10^9 := by
  refine (localSimple (by norm_num : (0:ℝ) ≤ 1/10^9) h).trans ?_
  exact le_of_eq (by ring)

end Crowded
