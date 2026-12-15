import CrowdedLocal
open Finset
open scoped BigOperators
noncomputable section
namespace Crowded
attribute [local irreducible] L p D
set_option maxRecDepth 8192
set_option maxHeartbeats 900000

abbrev Pos := Fin p × Fin 10
def column (s : Finset Pos) (r : Fin 10) := s.filter fun x => x.2 = r
def values (s : Finset Pos) (w : Leaves) (r : Fin 10) :=
  (column s r).image fun x => w x.1 x.2
def loss (s : Finset Pos) (w : Leaves) :=
  ∑ r, ((column s r).card - (values s w r).card)
def trials (s : Finset Pos) := ∑ r, (column s r).card.choose 2

def put (x : Pos) (w : Leaves) (b : Leaf) : Leaves :=
  fun k r => if (k,r) = x then b else w k r

def redraw (x : Pos) : Leaves × Leaf ≃ Leaves × Leaf :=
  let f : Leaves × Leaf → Leaves × Leaf := fun t => (put x t.1 t.2, t.1 x.1 x.2)
  have inv : Function.Involutive f := by
    rintro ⟨w,b⟩
    apply Prod.ext
    · funext k r
      by_cases h : (k,r) = x
      · subst x; simp [f,put]
      · simp [f,put,h]
    · simp [f,put]
  ⟨f,f,inv,inv⟩

lemma resample (x : Pos) (g : Leaves → ℝ) :
    (𝔼 w, g w) = 𝔼 w, 𝔼 b, g (put x w b) := by
  have e := Fintype.expect_equiv (redraw x) (fun t => g (put x t.1 t.2))
    (fun t => g t.1) (fun _ => rfl)
  rw [← expect_product' univ univ (fun w b => g (put x w b)),univ_product_univ,e]
  have h := expect_product' (univ : Finset Leaves) (univ : Finset Leaf) (fun w _ => g w)
  rw [univ_product_univ] at h
  simpa only [Fintype.expect_const] using h.symm

lemma column_insert (s : Finset Pos) (x : Pos) (r : Fin 10) :
    column (insert x s) r = if x.2 = r then insert x (column s r) else column s r := by
  simp [column,filter_insert]

lemma unchanged (s : Finset Pos) (x : Pos) (hx : x ∉ s) (w : Leaves) (b : Leaf) (r : Fin 10) :
    values s (put x w b) r = values s w r := by
  apply image_congr
  intro y hy
  have hn : y ≠ x := fun e => hx (e ▸ (mem_filter.mp hy).1)
  simp only [put,Prod.mk.eta,if_neg hn]

lemma increment (s : Finset Pos) (x : Pos) (hx : x ∉ s) (w : Leaves) (b : Leaf) :
    loss (insert x s) (put x w b) =
    loss s w + if b ∈ values s w x.2 then 1 else 0 := by
  have eq (r : Fin 10) :
      (column (insert x s) r).card - (values (insert x s) (put x w b) r).card =
      ((column s r).card - (values s w r).card) +
      if x.2 = r then (if b ∈ values s w x.2 then 1 else 0) else 0 := by
    have hn : x ∉ column s r := fun h => hx (mem_filter.mp h).1
    by_cases he : x.2 = r
    · subst r
      have hv : values (insert x s) (put x w b) x.2 = insert b (values s w x.2) := by
        rw [← unchanged s x hx w b]
        unfold values
        rw [column_insert, if_pos rfl,image_insert]
        simp [put]
      rw [hv,column_insert,if_pos rfl,card_insert_of_notMem hn,if_pos rfl]
      have hm : (values s w x.2).card ≤ (column s x.2).card := card_image_le
      by_cases h : b ∈ values s w x.2
      · rw [insert_eq_of_mem h,if_pos h]; omega
      · rw [card_insert_of_notMem h,if_neg h]; omega
    · have hv : values (insert x s) (put x w b) r = values s w r := by
        rw [← unchanged s x hx w b]
        unfold values
        rw [column_insert,if_neg he]
      rw [hv,column_insert,if_neg he,if_neg he,add_zero]
  simp only [loss,eq,sum_add_distrib,sum_ite_eq,mem_univ,if_true]

lemma trials_insert (s : Finset Pos) (x : Pos) (hx : x ∉ s) :
    trials (insert x s) = trials s + (column s x.2).card := by
  have h (r : Fin 10) :
      (column (insert x s) r).card.choose 2 =
        (column s r).card.choose 2 + if x.2 = r then (column s x.2).card else 0 := by
    have hn : x ∉ column s r := fun h => hx (mem_filter.mp h).1
    by_cases e : x.2 = r
    · subst r
      rw [column_insert,if_pos rfl,card_insert_of_notMem hn,if_pos rfl,Nat.choose_succ_succ]
      simp [add_comm]
    · rw [column_insert,if_neg e,if_neg e,add_zero]
  simp only [trials,h,sum_add_distrib,sum_ite_eq,mem_univ,if_true]


def binom (k : ℕ) (s : Finset Pos) := 𝔼 w : Leaves, ((loss s w).choose k : ℝ)

lemma stepLoss (s : Finset Pos) (x : Pos) (hx : x ∉ s) (k : ℕ) :
    binom (k+1) (insert x s) ≤
      binom (k+1) s + binom k s * ((column s x.2).card / (8192:ℝ)) := by
  unfold binom
  rw [resample x, expect_mul, ← expect_add_distrib]
  apply expect_le_expect
  intro w _
  have h (b : Leaf) :
      ((loss (insert x s) (put x w b)).choose (k+1) : ℝ) =
      ((loss s w).choose (k+1) : ℝ) +
        if b ∈ values s w x.2 then ((loss s w).choose k : ℝ) else 0 := by
    rw [increment s x hx]
    split <;> simp [Nat.choose_succ_succ, add_comm]
  simp_rw [h]
  rw [expect_add_distrib,Fintype.expect_const,Fintype.expect_eq_sum_div_card,← sum_filter]
  have ht : Fintype.card Leaf = 8192 := by norm_num [Leaf,Bits,Fintype.card_fun]
  rw [ht,filter_mem_eq_inter,univ_inter,sum_const,nsmul_eq_mul]
  have hm : (values s w x.2).card ≤ (column s x.2).card := card_image_le
  push_cast
  rw [← mul_div_assoc,mul_comm ((values s w x.2).card : ℝ)]
  exact add_le_add le_rfl (div_le_div_of_nonneg_right (mul_le_mul_of_nonneg_left
    (Nat.cast_le.mpr hm) (by positivity)) (by norm_num))

lemma trials_nonneg (s : Finset Pos) : 0 ≤ (trials s : ℝ) / 8192 := by positivity

theorem moments (s : Finset Pos) :
    binom 1 s ≤ (trials s : ℝ)/8192 ∧
    binom 2 s ≤ ((trials s : ℝ)/8192)^2/2 ∧
    binom 3 s ≤ ((trials s : ℝ)/8192)^3/6 := by
  induction s using Finset.induction_on with
  | empty => norm_num [binom,loss,column,values,trials]
  | @insert x s hx ih =>
    rw [trials_insert s x hx,Nat.cast_add,add_div]
    have z : binom 0 s = 1 := by simp [binom]
    have a := stepLoss s x hx 0
    rw [z,one_mul] at a
    have d : 0 ≤ ((column s x.2).card : ℝ) / 8192 := by positivity
    have b := (stepLoss s x hx 1).trans (add_le_add ih.2.1 (mul_le_mul_of_nonneg_right ih.1 d))
    have c := (stepLoss s x hx 2).trans (add_le_add ih.2.2 (mul_le_mul_of_nonneg_right ih.2.1 d))
    refine ⟨a.trans (add_le_add ih.1 le_rfl), b.trans ?_, c.trans ?_⟩
    · linarith only [sq_nonneg (((column s x.2).card : ℝ) / 8192)]
    · have e := sq_nonneg (((column s x.2).card : ℝ) / 8192)
      linarith only [mul_nonneg (trials_nonneg s) e, mul_nonneg d e]

lemma loss_tail (s : Finset Pos) (k : ℕ) :
    (𝔼 w : Leaves, ind (k ≤ loss s w)) ≤ binom k s := by
  apply expect_le_expect
  intro w _
  by_cases h : k ≤ loss s w
  · rw [ind_yes h]; exact_mod_cast Nat.choose_pos h
  · rw [ind_no h]; positivity


lemma product_loss (f : Fin 10 → ℝ) (j : ℝ) (hj : 0 ≤ j)
    (hf : ∀ i, 0 ≤ f i) (hu : ∀ i, f i ≤ j) (s : Finset (Fin 10)) :
    (j - ∑ i ∈ s, (j - f i)) * j^s.card ≤ j * ∏ i ∈ s, f i := by
  induction s using Finset.induction_on with
  | empty => simp
  | @insert i s hi ih =>
    rw [sum_insert hi,prod_insert hi,card_insert_of_notMem hi,pow_succ]
    have e := mul_le_mul_of_nonneg_right ih (hf i)
    have h := mul_nonneg (mul_nonneg (sub_nonneg.mpr (hu i))
      (sum_nonneg (s := s) fun k _ => sub_nonneg.mpr (hu k))) (pow_nonneg hj s.card)
    linarith only [e,h]

lemma selected (a : Draws) (i : Tree) (j : ℕ) (h : j ≤ count a i) :
    ∃ s : Finset Pos, (∀ r, (column s r).card = j) ∧
      ∀ w r, values s w r ⊆ seen a w i r := by
  let u := univ.filter fun k => a k = i
  have hc : j ≤ u.card := by simpa only [u,card_filter,count] using h
  obtain ⟨b,hb,hj⟩ := exists_subset_card_eq hc
  refine ⟨b ×ˢ univ, fun r => ?_, ?_⟩
  · have e : column (b ×ˢ univ) r = b ×ˢ {r} := by
      ext ⟨k,t⟩
      simp only [column, mem_filter, mem_product, mem_univ, and_true, mem_singleton]
    rw [e,card_product,card_singleton,mul_one,hj]
  · intro w r y hy
    obtain ⟨⟨k,t⟩,hk,rfl⟩ := mem_image.mp hy
    obtain ⟨hkt,ht⟩ := mem_filter.mp hk
    change t = r at ht
    subst t
    exact mem_image.mpr ⟨k,hb (mem_product.mp hkt).1,rfl⟩

lemma retained (a : Draws) (w : Leaves) (i : Tree) (j : ℕ) (hj : 0 < j)
    (s : Finset Pos) (hc : ∀ r, (column s r).card = j)
    (hv : ∀ r, values s w r ⊆ seen a w i r) :
    ((j:ℝ) - loss s w) * j^9 / D ≤ weight a w i := by
  have hp : (0:ℝ) < j := by positivity
  have hle (r : Fin 10) : (values s w r).card ≤ j :=
    card_image_le.trans_eq (hc r)
  have he : (loss s w : ℝ) = ∑ r, ((j:ℝ) - (values s w r).card) := by
    unfold loss
    rw [Nat.cast_sum]
    exact sum_congr rfl fun r _ => by rw [hc,Nat.cast_sub (hle r)]
  rw [he]
  refine div_le_div_of_nonneg_right ?_ (by unfold D; positivity)
  refine le_trans ?_ (product_le univ (fun r _ => Nat.cast_nonneg ((values s w r).card))
    (fun r _ => Nat.cast_le.mpr (card_le_card (hv r))))
  apply le_of_mul_le_mul_left _ hp
  have h := product_loss (fun r => (values s w r).card) j hp.le
    (fun _ => Nat.cast_nonneg _) (fun r => Nat.cast_le.mpr (hle r)) univ
  rw [card_univ,Fintype.card_fin] at h
  exact le_trans (le_of_eq (by ring)) h

lemma repeatEstimate (j k t : ℕ) (hj : 0 < j) (q r : ℝ) (hr : 0 ≤ r)
    (hq : q ≤ ((j:ℝ) - (t:ℝ)) * j^9 / D)
    (hc : ∀ s, trials s = 10 * j.choose 2 → binom (t+1) s ≤ r) :
    localCost j k (smallAt q) r := by
  apply localFromDraws _ _ _ _ hr
  intro a i hi _
  obtain ⟨s,hs,hv⟩ := selected a i j hi
  have ht : trials s = 10 * j.choose 2 := by simp [trials,hs]
  refine le_trans (expect_le_expect fun w _ => ?_) ((loss_tail s (t+1)).trans (hc s ht))
  by_cases h : t+1 ≤ loss s w
  · rw [ind_yes h]; exact ind_le _
  have hle : (loss s w : ℝ) ≤ t := Nat.cast_le.mpr (by omega)
  have low : q ≤ weight a w i :=
    hq.trans ((div_le_div_of_nonneg_right
      (mul_le_mul_of_nonneg_right (sub_le_sub_left hle _) (by positivity))
      (by unfold D; positivity)).trans (retained a w i j hj s hs (hv w)))
  rw [ind_no (show ¬smallAt q i a w from low.not_gt)]
  exact ind_nn _

theorem repeat11 : localCost 11 12 (smallAt (v 11)) (1/8) := by
  apply repeatEstimate 11 12 0 (by decide) _ _ (by norm_num) (by norm_num [v,D])
  intro s h
  exact (moments s).1.trans (by rw [h]; norm_num [Nat.choose])

theorem repeat14 : localCost 14 15 (smallAt (v 14)) (1/8) := by
  apply repeatEstimate 14 15 0 (by decide) _ _ (by norm_num) (by norm_num [v,D])
  intro s h
  exact (moments s).1.trans (by rw [h]; norm_num [Nat.choose])

theorem repeat13 : localCost 13 17 (smallAt (11 * 13^9 / D)) ((780/8192)^3/6) := by
  apply repeatEstimate 13 17 2 (by decide) _ _ (by norm_num) (by norm_num [D])
  intro s h
  exact (moments s).2.2.trans (by rw [h]; norm_num [Nat.choose])

end Crowded
#print axioms Crowded.repeat13
