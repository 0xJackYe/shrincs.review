import CrowdedWitness
open Finset
noncomputable section
namespace Crowded
attribute [local irreducible] L p D
set_option maxRecDepth 8192
set_option maxHeartbeats 1000000

def bulk (a : Draws) (u : Finset Tree) :=
  ∑ i ∈ u, if count a i ≤ 7 then 0 else v (count a i)

lemma v_mono : Monotone v := by
  intro i j h
  exact div_le_div_of_nonneg_right (pow_le_pow_left₀ (by positivity) (Nat.cast_le.mpr h) _)
    (by unfold D; positivity)

lemma bulk_erase (a : Draws) (u : Finset Tree) (i : Tree) (hi : i ∈ u)
    (h : 8 ≤ count a i) :
    bulk a u = v (count a i) + bulk a (u.erase i) := by
  unfold bulk
  rw [← add_sum_erase _ _ hi, if_neg (by omega : ¬count a i ≤ 7)]

lemma bulk_zero (a : Draws) (u : Finset Tree) (h : ¬demand a u [8]) : bulk a u = 0 := by
  apply sum_eq_zero
  intro i hi
  have hn : ¬8 ≤ count a i := fun he => h ⟨i, hi, he, trivial⟩
  exact if_pos (by omega)

lemma noTail {a : Draws} {u : Finset Tree} {i : Tree} {k : ℕ} {js : List ℕ}
    (h : ¬demand a u (k::js)) (hi : i ∈ u) (hk : k ≤ count a i) :
    ¬demand a (u.erase i) js := fun hr => h ⟨i,hi,hk,hr⟩

lemma cap (a : Draws) (u : Finset Tree) (n j : ℕ)
    (h : ¬demand a u (List.replicate (n+1) 8)) (m : ∀ i ∈ u, count a i ≤ j) :
    bulk a u ≤ n * v j := by
  induction n generalizing u with
  | zero => rw [bulk_zero a u h]; simp
  | succ n ih =>
    by_cases he : demand a u [8]
    · obtain ⟨i,hi,h8,_⟩ := he
      rw [bulk_erase a u i hi h8, Nat.cast_succ, add_mul, one_mul, add_comm _ (v j)]
      rw [List.replicate_succ] at h
      exact add_le_add (v_mono (m i hi)) (ih _ (noTail h hi h8)
        fun k hk => m k (mem_erase.mp hk).2)
    · rw [bulk_zero a u he]
      unfold v D
      positivity

/-- Sum of the largest permitted ranks. If at most n trees can reach threshold
k, charge those at j and charge at most m-n more at k-1. -/
lemma twoCaps (a : Draws) (u : Finset Tree) (n r k j : ℕ) (hk : 8 ≤ k) (hs : k-1 ≤ j)
    (h : ¬demand a u (List.replicate (n+r+1) 8))
    (g : ¬demand a u (List.replicate (n+1) k)) (m : ∀ i ∈ u, count a i ≤ j) :
    bulk a u ≤ n * v j + r * v (k-1) := by
  induction n generalizing u with
  | zero =>
    rw [Nat.zero_add] at h
    simp only [Nat.cast_zero,zero_mul,zero_add]
    apply cap a u _ _ h
    intro i hi
    have hlt : ¬k ≤ count a i := fun e => g ⟨i,hi,e,trivial⟩
    omega
  | succ n ih =>
    by_cases he : demand a u [k]
    · obtain ⟨i,hi,hk',_⟩ := he
      rw [bulk_erase a u i hi (hk.trans hk')]
      rw [Nat.succ_add, List.replicate_succ] at h
      rw [List.replicate_succ] at g
      have b := ih (u.erase i) (noTail h hi (hk.trans hk')) (noTail g hi hk')
        (fun l hl => m l (mem_erase.mp hl).2)
      rw [Nat.cast_succ,add_mul,one_mul,add_comm _ (v j), add_assoc]
      exact add_le_add (v_mono (m i hi)) b
    · have low : ∀ i ∈ u, count a i ≤ k-1 := by
        intro i hi
        have hlt : ¬k ≤ count a i := fun e => he ⟨i,hi,e,trivial⟩
        omega
      refine (cap a u _ _ h low).trans ?_
      rw [Nat.cast_add,add_mul]
      exact add_le_add (mul_le_mul_of_nonneg_left (v_mono hs) (by positivity)) le_rfl

def anyList (a : Draws) : List (List ℕ) → Prop
  | [] => False
  | js :: xs => demand a univ js ∨ anyList a xs

def price : List (List ℕ) → ℝ
  | [] => 0
  | js :: xs => cost js + price xs

lemma anyBound (xs : List (List ℕ)) :
    pr (fun a _ => anyList a xs) ≤ price xs := by
  induction xs with
  | nil => simp only [anyList,pr,ind_no not_false,Fintype.expect_const,price,le_refl]
  | cons js xs ih =>
    refine (unionPr (Q := fun a _ => demand a univ js)
      (R := fun a _ => anyList a xs) (fun _ _ h => h)).trans ?_
    exact add_le_add (joint js) ih

lemma ceilLoad {a : Draws} {u : Finset Tree} {j : ℕ} (h : ¬demand a u [j]) :
    ∀ i ∈ u, count a i ≤ j-1 := by
  intro i hi
  have hn : ¬j ≤ count a i := fun e => h ⟨i,hi,e,trivial⟩
  omega

def lists12 := [[8,8,8,8,8],[11,8],[10,10]]
def lists13 := [[8,8,8,8,8,8,8],[12,10],[12,9,8],[12,8,8,8,8],[11,11,8],[10,10,10,10,10]]
def lists15 := [[8,8,8,8,8,8,8],[14,8],[11,11]]

lemma big12 : pr (large 12 0.0016 0.000144) ≤ 1 / 2^45 := by
  refine (monoPr (Q := fun a _ => anyList a lists12) ?_).trans
    ((anyBound lists12).trans (by norm_num [lists12,price,cost,mu,L,Nat.factorial]))
  rintro a w ⟨h,hb⟩
  by_contra he
  simp only [lists12,anyList,not_or,not_false_eq_true,and_true] at he
  apply hb.not_ge
  change bulk a univ ≤ _
  by_cases h11 : demand a univ [11]
  · obtain ⟨i,hi,hj,_⟩ := h11
    rw [bulk_erase a univ i hi (by omega),bulk_zero _ _ (noTail he.2.1 hi hj),add_zero]
    have hm : count a i ≤ 11 := Nat.le_of_lt_succ (lt_of_not_ge fun e => h ⟨i,e⟩)
    exact (v_mono hm).trans (by norm_num [v,D])
  · exact (twoCaps a univ 1 3 10 10 (by decide) (by decide) he.1 he.2.2
      (ceilLoad h11)).trans (by norm_num [v,D])

lemma big15 : pr (large 15 0.01065 0.000161) ≤ 1 / 2^66 := by
  refine (monoPr (Q := fun a _ => anyList a lists15) ?_).trans
    ((anyBound lists15).trans (by norm_num [lists15,price,cost,mu,L,Nat.factorial]))
  rintro a w ⟨h,hb⟩
  by_contra he
  simp only [lists15,anyList,not_or,not_false_eq_true,and_true] at he
  apply hb.not_ge
  change bulk a univ ≤ _
  by_cases h14 : demand a univ [14]
  · obtain ⟨i,hi,hj,_⟩ := h14
    rw [bulk_erase a univ i hi (by omega),bulk_zero _ _ (noTail he.2.1 hi hj),add_zero]
    have hm : count a i ≤ 14 := Nat.le_of_lt_succ (lt_of_not_ge fun e => h ⟨i,e⟩)
    exact (v_mono hm).trans (by norm_num [v,D])
  · exact (twoCaps a univ 1 5 11 13 (by decide) (by decide) he.1 he.2.2
      (ceilLoad h14)).trans (by norm_num [v,D])

lemma big13 : pr (large 13 0.0030 0.000164) ≤ 9 / 10^22 := by
  refine (monoPr (Q := fun a _ => anyList a lists13) ?_).trans
    ((anyBound lists13).trans (by norm_num [lists13,price,cost,mu,L,Nat.factorial]))
  rintro a w ⟨h,hb⟩
  by_contra he
  simp only [lists13,anyList,not_or,not_false_eq_true,and_true] at he
  obtain ⟨h7,h10,h98,h4,h118,h5⟩ := he
  apply hb.not_ge
  change bulk a univ ≤ _
  by_cases h12 : demand a univ [12]
  · obtain ⟨i,hi,hj,_⟩ := h12
    rw [bulk_erase a univ i hi (by omega)]
    have hm : count a i ≤ 12 := Nat.le_of_lt_succ (lt_of_not_ge fun e => h ⟨i,e⟩)
    refine le_trans (b := v 12 + v 9) (add_le_add (v_mono hm) ?_) (by norm_num [v,D])
    by_cases h9 : demand a (univ.erase i) [9]
    · obtain ⟨k,hk,hk9,_⟩ := h9
      rw [bulk_erase a _ k hk (by omega),bulk_zero _ _ (noTail (noTail h98 hi hj) hk hk9),add_zero]
      exact v_mono (ceilLoad (noTail h10 hi hj) k hk)
    · exact (cap a _ 3 8 (noTail h4 hi hj) (ceilLoad h9)).trans (by norm_num [v,D])
  by_cases h11 : demand a univ [11]
  · obtain ⟨i,hi,hj,_⟩ := h11
    rw [bulk_erase a univ i hi (by omega)]
    have hm : count a i ≤ 11 := ceilLoad h12 i hi
    by_cases h2 : demand a (univ.erase i) [11]
    · obtain ⟨k,hk,hk11,_⟩ := h2
      rw [bulk_erase a _ k hk (by omega),bulk_zero _ _ (noTail (noTail h118 hi hj) hk hk11),add_zero]
      exact (add_le_add (v_mono hm) (v_mono (ceilLoad h12 k (mem_univ k)))).trans (by norm_num [v,D])
    · have b := twoCaps a (univ.erase i) 3 2 10 10 (by decide) (by decide)
        (noTail h7 hi (by omega)) (noTail h5 hi (by omega)) (ceilLoad h2)
      exact (add_le_add (v_mono hm) b).trans (by norm_num [v,D])
  · exact (twoCaps a univ 4 2 10 10 (by decide) (by decide) h7 h5
      (ceilLoad h11)).trans (by norm_num [v,D])

end Crowded

#print axioms Crowded.big12
#print axioms Crowded.big13
#print axioms Crowded.big15
