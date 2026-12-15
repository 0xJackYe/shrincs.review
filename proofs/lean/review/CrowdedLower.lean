import CrowdedTensor
import CrowdedChernoff
import Mathlib.Tactic.IntervalCases
open Finset Real
open scoped BigOperators
noncomputable section
namespace Crowded
attribute [local irreducible] L p D
set_option maxRecDepth 8192
set_option maxHeartbeats 1000000

def rebate (j : ℕ) : ℝ :=
  let n := min j 5
  let z := 100000 * v n
  (1 - (10 * n.choose 2 : ℝ)/8192) * (z / (1+z))

lemma rebate_mono : Monotone rebate := by
  apply monotone_nat_of_le_succ
  intro j
  by_cases h : 5 ≤ j
  · simp only [rebate,min_eq_right h,min_eq_right (show 5 ≤ j+1 by omega),le_refl]
  · have h' : j ≤ 4 := by omega
    interval_cases j <;> norm_num [rebate,v,D,Nat.choose]

lemma rebate_le (j : ℕ) : rebate j ≤ 1 := by
  have h : rebate j ≤ rebate 5 := by
    rcases le_total j 5 with h|h
    · exact rebate_mono h
    · simp only [rebate,min_eq_right h,min_self,le_refl]
  exact h.trans (by norm_num [rebate,v,D,Nat.choose])

lemma negExp (x : ℝ) (hx : 0 ≤ x) : exp (-x) ≤ 1 - x/(1+x) := by
  rw [exp_neg, ← one_div]
  have h := one_div_le_one_div_of_le (by positivity : 0 < 1+x)
    (show 1+x ≤ exp x by rw [add_comm]; exact add_one_le_exp x)
  exact h.trans (le_of_eq (by field_simp; ring))

def down (a : Draws) (i : Tree) (w : Leaves) := exp (-(100000 * weight a w i))

lemma weak (a : Draws) (i : Tree) :
    (𝔼 w, down a i w) ≤ 1 - rebate (count a i) := by
  let j := min (count a i) 5
  have hj : j ≤ count a i := min_le_left _ _
  have hn (w : Leaves) : down a i w ≤ 1 :=
    exp_le_one_iff.mpr (neg_nonpos.mpr (mul_nonneg (by norm_num) (weight_nn _ _ _)))
  by_cases hz : j = 0
  · refine (expect_le univ_nonempty (fun w _ => hn w)).trans ?_
    change 1 ≤ 1 - (1 - (10 * j.choose 2 : ℝ)/8192) * (100000*v j/(1+100000*v j))
    norm_num [hz,v,D]
  obtain ⟨s,hs,hv⟩ := selected a i j hj
  have htrial : trials s = 10 * j.choose 2 := by simp [trials,hs]
  let z := 100000 * v j
  have hp : 0 ≤ z := by unfold z v D; positivity
  have hr : 0 ≤ z / (1+z) := by positivity
  have bound (w : Leaves) :
      down a i w ≤ 1 - z/(1+z) + ind (1 ≤ loss s w) * (z/(1+z)) := by
    by_cases e : 1 ≤ loss s w
    · rw [ind_yes e,one_mul,sub_add_cancel]; exact hn w
    · rw [ind_no e,zero_mul,add_zero]
      have h := retained a w i j (Nat.pos_of_ne_zero hz) s hs (hv w)
      rw [show loss s w = 0 by omega,Nat.cast_zero,sub_zero,← pow_succ'] at h
      exact (exp_le_exp.mpr (neg_le_neg (mul_le_mul_of_nonneg_left h (by norm_num)))).trans (negExp z hp)
  refine (expect_le_expect (s := univ) fun w _ => bound w).trans ?_
  rw [expect_add_distrib,Fintype.expect_const,← expect_mul]
  have he := (loss_tail s 1).trans (moments s).1
  rw [htrial, Nat.cast_mul, Nat.cast_ofNat] at he
  refine (add_le_add le_rfl (mul_le_mul_of_nonneg_right he hr)).trans ?_
  change _ ≤ 1 - (1 - (10 * j.choose 2 : ℝ)/8192) * (z/(1+z))
  exact le_of_eq (by ring)

def credit : ℝ := 21100 / L

lemma creditBound (i : Tree) :
    credit ≤ 𝔼 a : Draws, rebate (count a i) := by
  have h (m : ℕ) : (∑ k ∈ range 6, rebate k * ind (m = k)) ≤ rebate m := by
    have hp : 0 ≤ rebate m := (show 0 ≤ rebate 0 by norm_num [rebate,v,D]).trans
      (rebate_mono (Nat.zero_le _))
    simp only [ind,mul_ite,mul_one,mul_zero,sum_ite_eq]
    split <;> first | assumption | exact le_rfl
  refine le_trans ?_ (expect_le_expect fun a _ => h (count a i))
  rw [expect_sum_comm]
  refine le_trans (b := ∑ k ∈ range 6, rebate k * lower k) ?_ ?_
  · norm_num [sum_range_succ,credit,rebate,v,D,Nat.choose,lower,upper,p,L,Nat.factorial]
  · apply sum_le_sum
    intro k _
    rw [← mul_expect]
    exact mul_le_mul_of_nonneg_left (at_least i k)
      ((show 0 ≤ rebate 0 by norm_num [rebate,v,D]).trans (rebate_mono (Nat.zero_le _)))


lemma downMean : mgf (fun a w => -W a w) 100000 ≤ exp (-21100) := by
  have h (a : Draws) : LocalOn a (down a) := by
    intro i w b e
    simp only [down,weight,agree a i w b e]
  have he (a : Draws) (w : Leaves) :
      exp (100000 * -W a w) = ∏ i, down a i w := by
    rw [W,mul_neg,mul_sum,← sum_neg_distrib,Real.exp_sum]
    rfl
  unfold mgf
  simp_rw [he,tensor _ _ (h _)]
  let f (j : ℕ) := 1 - rebate j
  have hf : Antitone f := fun _ _ h => sub_le_sub_left (rebate_mono h) _
  have hn (j : ℕ) : 0 ≤ f j := sub_nonneg.mpr (rebate_le j)
  refine le_trans (expect_le_expect fun a _ => product_le univ
    (fun _ _ => expect_nonneg fun _ _ => (exp_pos _).le)
    (fun i _ => weak a i)) ((downTensor f hf hn univ).trans ?_)
  have bound (i : Tree) : (𝔼 a : Draws, f (count a i)) ≤ exp (-credit) := by
    unfold f
    rw [expect_sub_distrib,Fintype.expect_const]
    have hi := add_one_le_exp (-credit)
    linarith only [creditBound i,hi]
  refine le_trans (b := ∏ _i : Tree, exp (-credit)) (product_le univ
    (fun _ _ => expect_nonneg fun _ _ => hn _) (fun i _ => bound i)) ?_
  rw [prod_const,card_univ,Fintype.card_fin,← exp_nat_mul,exp_le_exp]
  norm_num [credit,L]

theorem thinBound : pr thin ≤ 1 / 2^106 := by
  have h := chernoff (fun a w => -W a w) 100000 (-0.210) (-21100) (by norm_num) downMean
  exact (monoPr (P := thin) (Q := fun a w => -0.210 < -W a w)
    (fun a w e => neg_lt_neg e)).trans (h.trans (powCost 106 (by norm_num)))

end Crowded
#print axioms Crowded.thinBound
