import CrowdedChernoff
import CrowdedUpper
import CrowdedLower
import CrowdedHeavy
import CrowdedLeaf
import CrowdedTree
open Finset
open scoped BigOperators
noncomputable section
namespace Crowded
attribute [local irreducible] L p D
set_option maxRecDepth 8192
set_option maxHeartbeats 600000
set_option exponentiation.threshold 512

def q13 : ℝ := 11 * 13^9 / D
def eps : ℝ := (780 / 8192)^3 / 6
def missCost := mu 17 + (eps * (probH 13 + (mu 13)^2) + mu 13 / 10^9)
def extraCost : ℝ := 1 / 2^106 + ((1 / 2^72 + 1 / 2^175) + 9 / 10^22)

lemma LightMoments.light12 (s : LightMoments) :
    pr (fluct 0.000144) ≤ 1 / 2^44 + 1 / 2^118 := by
  refine (simultaneous s 0.000144 90 294 (by norm_num) (by norm_num)).trans ?_
  norm_num

lemma LightMoments.light13 (s : LightMoments) :
    pr (fluct 0.000164) ≤ 1 / 2^72 + 1 / 2^175 := by
  refine (simultaneous s 0.000164 118 351 (by norm_num) (by norm_num)).trans ?_
  norm_num

lemma LightMoments.light15 (s : LightMoments) :
    pr (fluct 0.000161) ≤ 1 / 2^68 + 1 / 2^166 := by
  refine (simultaneous s 0.000161 114 342 (by norm_num) (by norm_num)).trans ?_
  norm_num

lemma thresholds {a : Draws} {w : Leaves} {c d : ℝ} (h : c ≤ d) :
    tail a w d → tail a w c := by
  rintro ⟨m,hm,ht⟩
  exact ⟨m,hm,lt_of_le_of_lt (mul_le_mul_of_nonneg_right h (W_nn a w)) ht⟩

def Band (c : ℝ) := 0.0030 ≤ c ∧ c ≤ 0.0038

theorem lightMoments : LightMoments := ⟨treeMoment, leafMoment⟩

theorem directions {c : ℝ} (hc : Band c) :
    pr (missed 13 c) ≤ missCost ∧ pr (extra 13 c) ≤ extraCost := by
  constructor
  · refine (monoPr (P := missed 13 c) (Q := missed 13 0.0038) (fun a w h =>
      ⟨h.1, fun ht => h.2 (thresholds hc.2 ht)⟩)).trans ?_
    exact (missed_bound 13 17 0.0038 q13 (by norm_num) (by norm_num [L])
      (by norm_num [L,q13,D])).trans (add_le_add le_rfl (add_le_add (localSharp (by norm_num [eps] : 0 ≤ eps) repeat13) (restSimple (restEstimate 13 17))))
  · refine (monoPr (P := extra 13 c) (Q := extra 13 0.0030) (fun a w h =>
      ⟨thresholds hc.1 h.1,h.2⟩)).trans ?_
    exact (extra_bound 13 0.0030 0.000164 (by norm_num)).trans
      (add_le_add thinBound (add_le_add lightMoments.light13 big13))

theorem numeric :
    missCost + extraCost < probH 13 / 6500 ∧
    1 / 2^53 < probH 13 - missCost ∧ probH 13 + extraCost < 1 / 2^52 ∧
    probH 13 + extraCost < 6501 / 6500 * (probH 13 - missCost) := by
  obtain ⟨h,k⟩ := H_limits 13
  have l : 148 / 10^18 ≤ probH 13 := by
    refine le_trans ?_ h
    norm_num [mu, lower, upper, p, L, Nat.factorial]
  have u : probH 13 ≤ 154 / 10^18 := by
    refine k.trans ?_
    norm_num [mu,L,Nat.factorial]
  have b : missCost ≤ 144 / 10^6 * probH 13 + 1 / 10^26 := by
    unfold missCost eps
    norm_num [mu,L,Nat.factorial]
    linarith only [l]
  have r : extraCost ≤ 112 / 10^23 := by norm_num [extraCost]
  refine ⟨?_,?_,?_,?_⟩ <;> linarith only [l,u,b,r]


lemma interval {c : ℝ} (hc : Band c) :
    probH 13 - missCost ≤ pr (E c) ∧ pr (E c) ≤ probH 13 + extraCost := by
  obtain ⟨hm,he⟩ := directions hc
  obtain ⟨h,k,_⟩ := splitPr 13 c
  exact ⟨sub_le_iff_le_add.mpr (h.trans (add_le_add le_rfl hm)),k.trans (add_le_add le_rfl he)⟩

theorem comparison {c d : ℝ} (hc : Band c) (hd : Band d) :
    pr (diff 13 c) < probH 13 / 6500 ∧
    1 / 2^53 < pr (E c) ∧ pr (E c) < 1 / 2^52 ∧
    pr (E c) < 6501 / 6500 * pr (E d) := by
  obtain ⟨hm,he⟩ := directions hc
  obtain ⟨hn,hl,hu,hr⟩ := numeric
  obtain ⟨ha,hb⟩ := interval hc
  exact ⟨lt_of_le_of_lt ((splitPr 13 c).2.2.trans (add_le_add hm he)) hn,
    hl.trans_le ha, hb.trans_lt hu,
    hb.trans_lt (hr.trans_le (mul_le_mul_of_nonneg_left (interval hd).1 (by norm_num)))⟩

theorem outside :
    1 / 2^40 < pr (E 0.00080) ∧ pr (E 0.0016) < 1 / 2^40 ∧
    1 / 2^64 < pr (E 0.00930) ∧ pr (E 0.01065) < 1 / 2^64 := by
  refine ⟨?_,?_,?_,?_⟩
  · have h := (missed_bound 11 12 0.00080 (v 11) (by norm_num) (by norm_num [L])
      (by norm_num [L,v,D])).trans (add_le_add le_rfl (add_le_add (shortSimple repeat11) (restSimple (restEstimate 11 12))))
    refine lt_of_lt_of_le ?_ (sub_le_iff_le_add.mpr
      ((H_limits 11).1.trans ((splitPr 11 0.00080).1.trans (add_le_add le_rfl h))))
    norm_num [mu, lower, upper, L, p, Nat.factorial]
  · have h := (extra_bound 12 0.0016 0.000144 (by norm_num)).trans
      (add_le_add thinBound (add_le_add lightMoments.light12 big12))
    refine lt_of_le_of_lt ((splitPr 12 0.0016).2.1.trans (add_le_add (H_limits 12).2 h)) ?_
    norm_num [mu,L,Nat.factorial]
  · have h := (missed_bound 14 15 0.00930 (v 14) (by norm_num) (by norm_num [L])
      (by norm_num [L,v,D])).trans (add_le_add le_rfl (add_le_add (shortSimple repeat14) (restSimple (restEstimate 14 15))))
    refine lt_of_lt_of_le ?_ (sub_le_iff_le_add.mpr
      ((H_limits 14).1.trans ((splitPr 14 0.00930).1.trans (add_le_add le_rfl h))))
    norm_num [mu, lower, upper, L, p, Nat.factorial]
  · have h := (extra_bound 15 0.01065 0.000161 (by norm_num)).trans
      (add_le_add thinBound (add_le_add lightMoments.light15 big15))
    refine lt_of_le_of_lt ((splitPr 15 0.01065).2.1.trans (add_le_add (H_limits 15).2 h)) ?_
    norm_num [mu,L,Nat.factorial]

end Crowded
#print axioms Crowded.repeat11
#print axioms Crowded.repeat14
#print axioms Crowded.localSharp
#print axioms Crowded.occupancy
#print axioms Crowded.H_limits
#print axioms Crowded.inversion
#print axioms Crowded.forced
#print axioms Crowded.missed_bound
#print axioms Crowded.extra_bound
#print axioms Crowded.simultaneous
#print axioms Crowded.lightMoments
#print axioms Crowded.numeric
#print axioms Crowded.directions
#print axioms Crowded.comparison
#print axioms Crowded.outside
