import CrowdedHeavy
import CrowdedLocal
import Mathlib.Tactic.LinearCombination
import CrowdedChernoff
import Mathlib.Tactic.IntervalCases
import Mathlib.Analysis.Complex.ExponentialBounds
open Finset Real
open scoped BigOperators
noncomputable section
namespace Crowded
attribute [local irreducible] L p D
set_option maxRecDepth 8192
set_option maxHeartbeats 1000000

def equalLoad (j m : ℕ) : ℝ := ind (m = j)

lemma secondSieve (j m : ℕ) :
    equalLoad j m ≤ (m.choose j : ℝ) - (j+1 : ℝ) * m.choose (j+1) +
    ((j+1 : ℝ) * (j+2)/2) * m.choose (j+2) := by
  unfold equalLoad
  rcases lt_trichotomy m j with h|h|h
  · rw [ind_no h.ne,Nat.choose_eq_zero_of_lt h,Nat.choose_eq_zero_of_lt (by omega),
      Nat.choose_eq_zero_of_lt (by omega)]
    norm_num
  · subst m
    rw [ind_yes rfl,Nat.choose_self,Nat.choose_eq_zero_of_lt (by omega),
      Nat.choose_eq_zero_of_lt (by omega)]
    norm_num
  rw [ind_no h.ne']
  have e1 := congrArg (Nat.cast : ℕ → ℝ) (Nat.choose_succ_right_eq m j)
  have e2 := congrArg (Nat.cast : ℕ → ℝ) (Nat.choose_succ_right_eq m (j+1))
  rw [Nat.cast_mul,Nat.cast_mul,Nat.cast_sub h.le] at e1
  rw [Nat.cast_mul,Nat.cast_mul,Nat.cast_sub (by omega)] at e2
  push_cast at e1 e2
  have e : (j+1:ℝ) * (j+2) * m.choose (j+2) =
      (m.choose j : ℝ) * (m-j) * (m-j-1) := by
    linear_combination (j+1 : ℝ) * e2 + (m-j-1 : ℝ) * e1
  have hn : 0 ≤ ((m:ℝ)-j-1) * ((m:ℝ)-j-2) := by
    rcases eq_or_ne m (j+1) with he|he
    · subst m; push_cast; ring_nf; exact le_rfl
    · have h2 : (j:ℝ)+2 ≤ m := by exact_mod_cast (show j+2 ≤ m by omega)
      exact mul_nonneg (by linarith) (by linarith)
  linarith only [e1,e,mul_nonneg (Nat.cast_nonneg (α := ℝ) (m.choose j)) hn]

lemma sharpMass (i : Tree) (j : ℕ) (hj : j = 2 ∨ j = 3) :
    (𝔼 a : Draws, equalLoad j (count a i)) ≤ (97/100) * upper j := by
  have h := expect_le_expect (s := univ) (fun a : Draws => fun _ => secondSieve j (count a i))
  rw [expect_add_distrib,expect_sub_distrib,← mul_expect,← mul_expect] at h
  have low : ((((p+1-(j+1) : ℕ) : ℝ)^(j+1) / (j+1).factorial) / (L:ℝ)^(j+1)) ≤
      𝔼 a : Draws, ((count a i).choose (j+1) : ℝ) := by
    rw [moment]
    exact div_le_div_of_nonneg_right (Nat.pow_le_choose _ _) (by positivity)
  refine h.trans ((add_le_add (sub_le_sub (moment_bound i j)
    (mul_le_mul_of_nonneg_left low (by positivity))) (mul_le_mul_of_nonneg_left
      (moment_bound i (j+2)) (by positivity))).trans ?_)
  rcases hj with rfl|rfl <;> norm_num [p,L,upper,Nat.factorial]

def charge (j : ℕ) := 100000 * v (min j 10)
def factor (j : ℕ) := exp (charge j)
def incrementCost (j : ℕ) := if 9 ≤ j then (6561:ℝ) else 100000*v j/(1-100000*v j)

lemma factor_up : Monotone factor :=
  fun _ _ h => exp_le_exp.mpr (mul_le_mul_of_nonneg_left
    (v_mono (min_le_min_right _ h)) (by norm_num))

lemma geomExp (x : ℝ) (h : x < 1) : exp x ≤ 1 + x/(1-x) := by
  have hx := add_one_le_exp (-x)
  rw [exp_neg,← one_div] at hx
  have he := (le_div_iff₀ (exp_pos _)).mp hx
  rw [← sub_add_cancel (1+x/(1-x)) 0,sub_zero,add_zero]
  apply le_of_mul_le_mul_right _ (sub_pos.mpr h)
  rw [add_mul,div_mul_cancel₀ _ (sub_pos.mpr h).ne']
  linarith


def bucket (j m : ℕ) := if j = 10 then hit 10 m else equalLoad j m
def coeffU (j : ℕ) : ℝ := (if j = 2 ∨ j = 3 then 97/100 else 1) * upper j

lemma bucket_bound (i : Tree) (j : ℕ) :
    (𝔼 a : Draws, bucket j (count a i)) ≤ coeffU j := by
  by_cases h : j = 2 ∨ j = 3
  · have hn : j ≠ 10 := by omega
    simp only [bucket,if_neg hn,coeffU,if_pos h]
    exact sharpMass i j h
  rw [coeffU,if_neg h,one_mul]
  refine le_trans (expect_le_expect fun a _ => ?_) (hit_bound i j)
  unfold bucket
  split
  · rename_i e; subst j; exact le_rfl
  · unfold equalLoad
    by_cases e : count a i = j
    · rw [ind_yes e]; simp [hit,e]
    · rw [ind_no e]; exact hit_nn _ _

lemma smallCharge (j : ℕ) (hj : j < 9) : 100000 * v j < 1 :=
  lt_of_le_of_lt (mul_le_mul_of_nonneg_left (v_mono (show j ≤ 8 by omega))
    (by norm_num)) (by norm_num [v,D])

lemma cost_pos (j : ℕ) (hj : j < 11) : 0 ≤ incrementCost j := by
  unfold incrementCost
  split
  · norm_num
  · exact div_nonneg (by unfold v D; positivity) (sub_nonneg.mpr (smallCharge j (by omega)).le)

lemma factor_bound (m : ℕ) :
    factor m ≤ 1 + ∑ j ∈ range 11, bucket j m * incrementCost j := by
  have h (j : ℕ) (hj : j < 11) : 0 ≤ bucket j m * incrementCost j := by
    apply mul_nonneg _ (cost_pos j hj)
    unfold bucket equalLoad
    split
    · exact hit_nn _ _
    · exact ind_nn _
  have hs (j : ℕ) (hj : j < 11) : bucket j m * incrementCost j ≤
      ∑ k ∈ range 11, bucket k m * incrementCost k :=
    single_le_sum (fun k hk => h k (mem_range.mp hk)) (mem_range.mpr hj)
  rcases lt_or_ge m 10 with hm|hm
  · refine le_trans ?_ (add_le_add le_rfl (hs m (by omega)))
    rw [bucket,if_neg hm.ne,equalLoad,ind_yes rfl,one_mul,incrementCost]
    split
    · have he : exp 1 ≤ 3 := by linarith [Real.exp_one_lt_d9]
      refine (factor_up hm.le).trans ?_
      refine le_trans (b := (3:ℝ)^8) ?_ (by norm_num)
      refine le_trans ?_ (pow_le_pow_left₀ (exp_pos _).le he 8)
      rw [← exp_nat_mul,factor,exp_le_exp]
      norm_num [charge,v,D]
    · rw [factor,charge,min_eq_left hm.le]
      exact geomExp _ (smallCharge m (by omega))
  · refine le_trans ?_ (add_le_add le_rfl (hs 10 (by decide)))
    have he : exp 1 ≤ 3 := by linarith [Real.exp_one_lt_d9]
    have hb : exp (100000 * v 10) ≤ (3:ℝ)^8 := by
      refine le_trans ?_ (pow_le_pow_left₀ (exp_pos _).le he 8)
      rw [← exp_nat_mul,exp_le_exp]
      norm_num [v,D]
    simp only [factor,charge,min_eq_right hm,bucket,if_pos rfl,hit,if_pos hm,incrementCost,if_pos (by decide : 9 ≤ 10)]
    exact hb.trans (by norm_num)

def capMean : ℝ := 21350 / L

lemma unitMoment (i : Tree) :
    (𝔼 a : Draws, factor (count a i)) ≤ exp capMean := by
  refine le_trans (expect_le_expect fun a _ => factor_bound (count a i)) ?_
  rw [expect_add_distrib,Fintype.expect_const,expect_sum_comm]
  refine le_trans ?_ (add_one_le_exp capMean)
  rw [add_comm]
  refine add_le_add ?_ le_rfl
  refine le_trans (b := ∑ j ∈ range 11, coeffU j * incrementCost j) ?_ ?_
  · refine sum_le_sum fun j hj => ?_
    rw [← expect_mul]
    exact mul_le_mul_of_nonneg_right (bucket_bound i j) (cost_pos j (mem_range.mp hj))
  · norm_num [sum_range_succ,coeffU,upper,incrementCost,v,D,capMean,L,Nat.factorial]

lemma rising (u : Finset Tree) : Monotone (fun l : Tree → ℕ => ∏ i ∈ u, factor (l i)) := by
  intro l m h
  exact product_le u (fun _ _ => (exp_pos _).le) (fun i _ => factor_up (h i))

lemma upperTensor (u : Finset Tree) :
    (𝔼 a : Draws, ∏ i ∈ u, factor (count a i)) ≤ exp capMean ^ u.card := by
  induction u using Finset.induction_on with
  | empty => simp
  | @insert i u hi ih =>
    have h : off i (fun l => ∏ k ∈ u, factor (l k)) := by
      intro l m hm
      exact product_le u (fun _ _ => (exp_pos _).le) (fun k hk =>
        factor_up (hm k (fun e => hi (e ▸ hk))))
    simp only [prod_insert hi,card_insert_of_notMem hi,pow_succ']
    exact (correlation i p _ _ factor_up h).trans
      (mul_le_mul (unitMoment i) ih
        (expect_nonneg fun _ _ => prod_nonneg fun _ _ => (exp_pos _).le) (exp_pos _).le)


def restCharge (i : Tree) (l : Tree → ℕ) :=
  ∑ k ∈ univ.erase i, charge (l k)

def restLarge (i : Tree) (l : Tree → ℕ) :=
  ∑ k ∈ univ.erase i, hit 11 (l k)

lemma restLargeMean (i : Tree) :
    (𝔼 a : Draws, restLarge i (count a)) ≤ mu 11 :=
  (expect_le_expect fun a _ => sum_le_sum_of_subset_of_nonneg (erase_subset i univ)
    (fun _ _ _ => hit_nn 11 _)).trans (events_upper 11)

lemma restExpMean (i : Tree) :
    (𝔼 a : Draws, exp (restCharge i (count a))) ≤ exp 21350 := by
  simp only [restCharge,Real.exp_sum]
  refine (upperTensor (univ.erase i)).trans ?_
  rw [← exp_nat_mul,exp_le_exp,capMean]
  have h : ((univ.erase i).card : ℝ) ≤ L := by
    exact_mod_cast (card_le_univ _).trans_eq (Fintype.card_fin L)
  refine (mul_le_mul_of_nonneg_right h (by positivity : (0:ℝ) ≤ 21350 / L)).trans ?_
  norm_num [L]

def badRest (i : Tree) (l : Tree → ℕ) :=
  restLarge i l + exp (restCharge i l) / exp 21400

lemma badOff (i : Tree) : off i (badRest i) := by
  intro l m h
  unfold badRest restLarge restCharge
  have ht (k : Tree) (hk : k ∈ univ.erase i) := h k (mem_erase.mp hk).1
  refine add_le_add (sum_le_sum fun k hk => hit_mono 11 (ht k hk))
    (div_le_div_of_nonneg_right (exp_le_exp.mpr ?_) (exp_pos _).le)
  exact sum_le_sum fun k hk => exp_le_exp.mp (factor_up (ht k hk))

lemma badMean (i : Tree) : (𝔼 a : Draws, badRest i (count a)) ≤ 1/10^9 := by
  unfold badRest
  rw [expect_add_distrib,← expect_div]
  refine (add_le_add (restLargeMean i) (div_le_div_of_nonneg_right
    (restExpMean i) (exp_pos _).le)).trans ?_
  rw [← exp_sub]
  refine (add_le_add le_rfl (powCost 70 (by norm_num : (0.7:ℝ) * (70:ℕ) ≤ -(21350 - 21400)))).trans ?_
  norm_num [mu,L,Nat.factorial]

lemma badNonneg (i : Tree) (l : Tree → ℕ) : 0 ≤ badRest i l :=
  add_nonneg (sum_nonneg fun _ _ => hit_nn _ _)
    (div_nonneg (exp_pos _).le (exp_pos _).le)

lemma badCovers (a : Draws) (w : Leaves) (i : Tree) (h : highRest i a w) :
    1 ≤ badRest i (count a) := by
  by_cases he : ∃ k ∈ univ.erase i, 11 ≤ count a k
  · obtain ⟨k,hk,h11⟩ := he
    refine le_trans ?_ (le_add_of_nonneg_right
      (div_nonneg (exp_pos _).le (exp_pos _).le) : restLarge i (count a) ≤ badRest i (count a))
    refine le_trans ?_ (single_le_sum (f := fun t => hit 11 (count a t)) (fun _ _ => hit_nn _ _) hk)
    exact le_of_eq (if_pos h11).symm
  · have hw : 0.214 < ∑ k ∈ univ.erase i, weight a w k := by
      unfold highRest W at h
      rw [← add_sum_erase _ _ (mem_univ i),add_sub_cancel_left] at h
      exact h
    refine le_trans ?_ (le_add_of_nonneg_left
      (show 0 ≤ restLarge i (count a) from sum_nonneg fun _ _ => hit_nn _ _))
    apply (one_le_div (exp_pos _)).mpr
    apply exp_le_exp.mpr
    have hc := mul_le_mul_of_nonneg_left hw.le (by norm_num : (0:ℝ) ≤ 100000)
    rw [mul_sum,show (100000:ℝ)*0.214 = 21400 by norm_num] at hc
    refine hc.trans (sum_le_sum fun k hk => ?_)
    have hl : count a k ≤ 10 := Nat.le_of_lt_succ (lt_of_not_ge fun e => he ⟨k,hk,e⟩)
    rw [charge,min_eq_left hl]
    exact mul_le_mul_of_nonneg_left (size_bound a w k) (by norm_num)

theorem restEstimate (j k : ℕ) : localCost j k highRest (1/10^9) := by
  intro i
  rw [mul_comm]
  refine le_trans ?_ ((correlation i p _ _ (hit_mono j) (badOff i)).trans
    (mul_le_mul_of_nonneg_left (badMean i) (expect_nonneg fun _ _ => hit_nn _ _)))
  refine expect_le_expect fun a _ => expect_le univ_nonempty fun w _ => ?_
  by_cases h : j ≤ count a i ∧ count a i < k ∧ highRest i a w
  · rw [ind_yes h,show hit j (count a i) = 1 from if_pos h.1,one_mul]
    exact badCovers a w i h.2.2
  · rw [ind_no h]
    exact mul_nonneg (hit_nn _ _) (badNonneg _ _)

end Crowded
#print axioms Crowded.restEstimate
