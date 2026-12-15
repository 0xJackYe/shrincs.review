import CrowdedSigns
import CrowdedCosh
open Finset Real
open scoped BigOperators
noncomputable section
namespace Crowded
attribute [local irreducible] L p D
set_option maxRecDepth 10000
set_option maxHeartbeats 900000

abbrev Slots := Finset (Fin p)
def raw (u : Slots) (r : Fin 10) (s : Mask 13) (w : Leaves) :=
  ∑ k ∈ u, sign s (w k r)
def distinct (u : Slots) (r : Fin 10) (s : Mask 13) (w : Leaves) :=
  ∑ y ∈ u.image (fun k => w k r), sign s y

lemma maskMean (s : Mask 13) (hs : s ≠ ∅) : (𝔼 y, sign s y) = 0 := by
  obtain ⟨r,hr⟩ := active s hs
  have h := Fintype.expect_equiv (flipBit r) (fun y => -sign s y) (sign s)
    (fun y => (sign_flip hr y).symm)
  rw [expect_neg_distrib] at h
  linarith

lemma rawSq (u : Slots) (r : Fin 10) (s : Mask 13) (hs : s ≠ ∅) :
    (𝔼 w, (raw u r s w)^2) = u.card := by
  induction u using Finset.induction_on with
  | empty => simp [raw]
  | @insert i u hi ih =>
    have h (w : Leaves) (b : Leaf) :
        raw (insert i u) r s (put (i,r) w b) = sign s b + raw u r s w := by
      unfold raw
      rw [sum_insert hi]
      congr 1
      · simp [put]
      apply sum_congr rfl
      intro k hk
      have hn : k ≠ i := fun e => hi (e ▸ hk)
      simp [put,hn]
    have e (w : Leaves) :
        (𝔼 b : Leaf, (raw (insert i u) r s (put (i,r) w b))^2) = 1 + (raw u r s w)^2 := by
      simp_rw [h,add_sq,sign_sq]
      rw [expect_add_distrib,expect_add_distrib,Fintype.expect_const,Fintype.expect_const,
          ← expect_mul, ← mul_expect,maskMean s hs]
      ring
    rw [resample (i,r)]
    simp_rw [e]
    rw [expect_add_distrib,Fintype.expect_const,ih,card_insert_of_notMem hi]
    push_cast; ring

lemma absDistinct (u : Slots) (r : Fin 10) (s : Mask 13) (w : Leaves) :
    |distinct u r s w| ≤ u.card := by
  refine (abs_sum_le_sum_abs _ _).trans ?_
  simp only [sign_abs,sum_const,nsmul_eq_mul,mul_one]
  exact Nat.cast_le.mpr card_image_le

def positions (u : Slots) (r : Fin 10) : Finset Pos := u ×ˢ {r}

lemma posEq (u : Slots) (r t : Fin 10) :
    column (positions u r) t = if t = r then positions u r else ∅ := by
  ext ⟨k,b⟩
  by_cases h : t = r
  · subst t; rw [if_pos rfl]; simp only [column,positions,mem_filter,mem_product,mem_singleton,if_pos rfl]; tauto
  · rw [if_neg h]
    simp only [column,positions,mem_filter,mem_product,mem_singleton,notMem_empty,iff_false]
    exact fun e => h (e.2.symm.trans e.1.2)

lemma posTrials (u : Slots) (r : Fin 10) :
    trials (positions u r) = u.card.choose 2 := by
  unfold trials
  rw [sum_eq_single r]
  · rw [posEq,if_pos rfl,positions,card_product,card_singleton,mul_one]
  · intro t _ h
    rw [posEq,if_neg h]; simp
  · simp

lemma noLoss (u : Slots) (r : Fin 10) (w : Leaves) (h : ¬1 ≤ loss (positions u r) w) :
    Set.InjOn (fun k => w k r) (↑u) := by
  have eq : values (positions u r) w r = u.image (fun k => w k r) := by
    unfold values
    rw [posEq,if_pos rfl]
    ext y
    simp only [positions,mem_image,Prod.exists,mem_product,mem_singleton]
    constructor
    · rintro ⟨k,b,⟨hk,rfl⟩,hy⟩; exact ⟨k,hk,hy⟩
    · rintro ⟨k,hk,hy⟩; exact ⟨k,r,⟨hk,rfl⟩,hy⟩
  have bound : (column (positions u r) r).card - (values (positions u r) w r).card ≤
      loss (positions u r) w := single_le_sum (f := fun t => (column (positions u r) t).card -
      (values (positions u r) w t).card) (fun _ _ => Nat.zero_le _) (mem_univ r)
  rw [eq,posEq,if_pos rfl,positions,card_product,card_singleton,mul_one] at bound
  unfold positions at h
  apply card_image_iff.mp
  exact le_antisymm card_image_le (by omega)

lemma distinctSq (u : Slots) (r : Fin 10) (s : Mask 13) (hs : s ≠ ∅) :
    (𝔼 w, (distinct u r s w)^2) ≤
    (u.card : ℝ) + ((u.card.choose 2 : ℝ)/8192) * (u.card:ℝ)^2 := by
  have h (w : Leaves) : (distinct u r s w)^2 ≤
      (raw u r s w)^2 + ind (1 ≤ loss (positions u r) w) * (u.card:ℝ)^2 := by
    by_cases e : 1 ≤ loss (positions u r) w
    · rw [ind_yes e,one_mul]
      refine le_trans ?_ (le_add_of_nonneg_left (sq_nonneg _))
      rw [← sq_abs]
      exact pow_le_pow_left₀ (abs_nonneg _) (absDistinct _ _ _ _) _
    · rw [ind_no e,zero_mul,add_zero,distinct,sum_image (noLoss u r w e)]
      exact le_rfl
  refine (expect_le_expect fun w _ => h w).trans ?_
  rw [expect_add_distrib,← expect_mul,rawSq u r s hs]
  have b := (loss_tail (positions u r) 1).trans (moments (positions u r)).1
  rw [posTrials] at b
  exact add_le_add le_rfl (mul_le_mul_of_nonneg_right b (sq_nonneg _))

end Crowded
