import CrowdedEvents
open Finset Real
open scoped BigOperators
noncomputable section
namespace Crowded
attribute [local irreducible] L p D
set_option maxRecDepth 12000
set_option maxHeartbeats 1000000

abbrev Statistic := Draws → Leaves → ℝ

def mgf (X : Statistic) (t : ℝ) :=
  𝔼 a, 𝔼 w, exp (t * X a w)

lemma chernoff (X : Statistic) (t z A : ℝ) (ht : 0 ≤ t)
    (h : mgf X t ≤ exp A) :
    pr (fun a w => z < X a w) ≤ exp (A - t*z) := by
  rw [exp_sub, le_div_iff₀ (exp_pos _), pr, expect_mul]
  refine le_trans (expect_le_expect fun a _ => ?_) h
  rw [expect_mul]
  refine expect_le_expect fun w _ => ?_
  by_cases hx : z < X a w
  · rw [ind_yes hx, one_mul]
    exact exp_le_exp.mpr (mul_le_mul_of_nonneg_left hx.le ht)
  · rw [ind_no hx, zero_mul]
    exact (exp_pos _).le

lemma exp_two : (2 : ℝ) ≤ exp 0.7 := by
  have h := Real.sum_le_exp_of_nonneg (show (0:ℝ) ≤ 0.7 by norm_num) 4
  norm_num [sum_range_succ, Nat.factorial] at h
  linarith

lemma powCost {x : ℝ} (n : ℕ) (h : 0.7 * n ≤ -x) : exp x ≤ 1 / (2:ℝ)^n := by
  rw [le_div_iff₀ (by positivity), mul_comm, ← le_div_iff₀ (exp_pos _), one_div, ← exp_neg]
  refine (pow_le_pow_left₀ (by norm_num) exp_two n).trans ?_
  rw [← exp_nat_mul, mul_comm]
  exact exp_le_exp.mpr h

lemma twoSided (X : Statistic) (t z A : ℝ) (n : ℕ) (ht : 0 ≤ t)
    (h : mgf X t ≤ exp A) (k : mgf (fun a w => -X a w) t ≤ exp A)
    (hn : 0.7 * n ≤ -(A-t*z)) :
    pr (fun a w => z < |X a w|) ≤ 2 / (2:ℝ)^n := by
  have b := (chernoff X t z A ht h).trans (powCost n hn)
  have c := (chernoff (fun a w => -X a w) t z A ht k).trans (powCost n hn)
  refine le_trans (unionPr (Q := fun a w => z < X a w)
    (R := fun a w => z < -X a w) ?_) ((add_le_add b c).trans (by ring_nf; exact le_rfl))
  intro a w hw
  rcases le_total 0 (X a w) with hx|hx
  · rw [abs_of_nonneg hx] at hw; exact Or.inl hw
  · rw [abs_of_nonpos hx] at hw; exact Or.inr hw

lemma maskUnion {ι : Type} [Fintype ι] (Q : ι → Event) (r : ℝ) (h : ∀ i, pr (Q i) ≤ r) :
    pr (fun a w => ∃ i, Q i a w) ≤ Fintype.card ι * r := by
  have hs : ∑ i : ι, pr (Q i) ≤ Fintype.card ι * r := by
    simpa only [sum_const,card_univ,nsmul_eq_mul] using sum_le_sum (s := univ) fun i _ => h i
  refine le_trans ?_ hs
  unfold pr
  rw [← expect_sum_comm]
  refine expect_le_expect fun a _ => ?_
  rw [← expect_sum_comm]
  refine expect_le_expect fun w _ => ?_
  by_cases hx : ∃ i, Q i a w
  · rw [ind_yes hx]
    obtain ⟨i,hi⟩ := hx
    exact (ind_yes hi).ge.trans (single_le_sum (f := fun k => ind (Q k a w))
      (fun k _ => ind_nn _) (mem_univ i))
  · rw [ind_no hx]
    exact sum_nonneg fun _ _ => ind_nn _


def lightX (m : Test) : Statistic := fun a w => light a w m

def MomentBound (m : Test) (t A : ℝ) :=
  mgf (lightX m) t ≤ exp A ∧ mgf (fun a w => -lightX m a w) t ≤ exp A

structure LightMoments : Prop where
  tree : ∀ s : Mask 45, s ≠ ∅ → MomentBound (s, fun _ => ∅) 1000000 81
  leaf : ∀ m : Test, m.2 ≠ (fun _ => ∅) → MomentBound m 2000000 82

lemma masked (m : Test) (P : Prop) (t z A : ℝ) (n : ℕ) (ht : 0 ≤ t)
    (h : P → MomentBound m t A) (hn : 0.7 * n ≤ -(A-t*z)) :
    pr (fun a w => P ∧ z < |light a w m|) ≤ 2 / (2:ℝ)^n := by
  by_cases hp : P
  · refine (monoPr (Q := fun a w => z < |lightX m a w|) fun _ _ hx => hx.2).trans ?_
    exact twoSided _ _ _ _ _ ht (h hp).1 (h hp).2 hn
  · have eq : pr (fun a w => P ∧ z < |light a w m|) = 0 := by
      simp only [pr, hp, false_and, ind_no not_false, Fintype.expect_const]
    rw [eq]
    positivity

theorem simultaneous (s : LightMoments) (z : ℝ) (n k : ℕ)
    (hn : 0.7 * n ≤ -(81-1000000*z)) (hk : 0.7 * k ≤ -(82-2000000*z)) :
    pr (fluct z) ≤ 2^45 * (2 / (2:ℝ)^n) + 2^175 * (2 / (2:ℝ)^k) := by
  let Q : Mask 45 → Event := fun b a w => b ≠ ∅ ∧ z < |light a w (b, fun _ => ∅)|
  let R : Test → Event := fun m a w => m.2 ≠ (fun _ => ∅) ∧ z < |light a w m|
  have hq := maskUnion Q (2 / (2:ℝ)^n) (fun b =>
    masked (b, fun _ => ∅) (b ≠ ∅) 1000000 z 81 n (by norm_num) (s.tree b) hn)
  have hr := maskUnion R (2 / (2:ℝ)^k) (fun m =>
    masked m (m.2 ≠ (fun _ => ∅)) 2000000 z 82 k (by norm_num) (s.leaf m) hk)
  have ct : Fintype.card (Mask 45) = 2^45 := by simp [Mask]
  have ca : Fintype.card Test = 2^175 := by norm_num [Test, Mask, Fintype.card_fun]
  rw [ct, Nat.cast_pow, Nat.cast_ofNat] at hq
  rw [ca, Nat.cast_pow, Nat.cast_ofNat] at hr
  refine le_trans (unionPr (Q := fun a w => ∃ b, Q b a w)
    (R := fun a w => ∃ m, R m a w) ?_) (add_le_add hq hr)
  rintro a w ⟨⟨b,u⟩,hm,hx⟩
  by_cases hu : u = (fun _ => ∅)
  · subst u
    exact Or.inl ⟨b,fun hb => hm (Prod.ext hb rfl),hx⟩
  · exact Or.inr ⟨(b,u),hu,hx⟩
end Crowded
