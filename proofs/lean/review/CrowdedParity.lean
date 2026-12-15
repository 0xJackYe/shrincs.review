import CrowdedLoad
import Mathlib.Data.Fintype.Card
import Mathlib.Data.Fintype.Powerset
open Finset
open scoped BigOperators
noncomputable section
namespace Crowded
set_option maxRecDepth 8192
set_option maxHeartbeats 800000

abbrev Bits (n : ℕ) := Fin n → Bool
abbrev Mask (n : ℕ) := Finset (Fin n)
abbrev Leaf := Bits 13
abbrev Leaves := Fin p → Fin 10 → Leaf
abbrev Test := Mask 45 × (Fin 10 → Mask 13)
def label : Tree ≃ Bits 45 :=
  Fintype.equivOfCardEq (by rw [Fintype.card_fin]; simp [L, Bits])

def bit (b : Bool) : ℝ := if b then -1 else 1
def sign {n : ℕ} (s : Mask n) (b : Bits n) := ∏ r ∈ s, bit (b r)

lemma sign_abs {n : ℕ} (s : Mask n) (b : Bits n) : |sign s b| = 1 := by
  have h (x : Bool) : |bit x| = 1 := by cases x <;> norm_num [bit]
  simp [sign, abs_prod, h]

lemma orthogonal (i k : Tree) :
    (∑ s : Mask 45, sign s (label i) * sign s (label k)) =
    if k = i then (L : ℝ) else 0 := by
  have aux := Fintype.prod_add (fun r => bit (label i r) * bit (label k r))
    (fun _ => (1 : ℝ))
  simp only [prod_const_one, mul_one, prod_mul_distrib] at aux
  unfold sign
  rw [← aux]
  by_cases h : k = i
  · subst k
    have sqb (x : Bool) : bit x * bit x + 1 = 2 := by cases x <;> norm_num [bit]
    norm_num [sqb, L]
  · rw [if_neg h]
    obtain ⟨r,hr⟩ := Function.ne_iff.mp (show label k ≠ label i from fun e => h (label.injective e))
    refine prod_eq_zero (mem_univ r) ?_
    cases hi : label i r <;> cases hk : label k r <;> simp_all [bit]

/-- The ten factors describe the Cartesian product of observed sets. -/
def seen (a : Draws) (w : Leaves) (i : Tree) (r : Fin 10) :=
  (univ.filter fun k => a k = i).image (fun k => w k r)

def weight (a : Draws) (w : Leaves) (i : Tree) : ℝ :=
  (∏ r, ((seen a w i r).card : ℝ)) / D

def W (a : Draws) (w : Leaves) := ∑ i, weight a w i

def coeff (a : Draws) (w : Leaves) (m : Test) (i : Tree) :=
  sign m.1 (label i) * (∏ r, ∑ x ∈ seen a w i r, sign (m.2 r) x) / D

def total (a : Draws) (w : Leaves) (m : Test) := ∑ i, coeff a w m i

def trivialTest : Test := (∅, fun _ => ∅)

/-- Strict maximum event in cross-multiplied form. -/
def tail (a : Draws) (w : Leaves) (c : ℝ) :=
  ∃ m, m ≠ trivialTest ∧ c * W a w < |total a w m|

lemma weight_nn (a : Draws) (w : Leaves) (i : Tree) : 0 ≤ weight a w i := by
  unfold weight D; positivity

lemma W_nn (a : Draws) (w : Leaves) : 0 ≤ W a w :=
  sum_nonneg fun _ _ => weight_nn _ _ _

def v (j : ℕ) : ℝ := (j : ℝ)^10 / D

lemma product_le {ι : Type} (s : Finset ι) {f g : ι → ℝ}
    (hf : ∀ i ∈ s, 0 ≤ f i) (h : ∀ i ∈ s, f i ≤ g i) :
    ∏ i ∈ s, f i ≤ ∏ i ∈ s, g i := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | @insert i s hi ih =>
    rw [prod_insert hi, prod_insert hi]
    simp only [forall_mem_insert] at hf h
    exact mul_le_mul h.1 (ih hf.2 h.2) (prod_nonneg hf.2) (hf.1.trans h.1)

lemma size_bound (a : Draws) (w : Leaves) (i : Tree) :
    weight a w i ≤ v (count a i) := by
  apply div_le_div_of_nonneg_right _ (by unfold D; positivity)
  have h (r : Fin 10) : ((seen a w i r).card : ℝ) ≤ count a i := by
    apply Nat.cast_le.mpr
    unfold seen count
    rw [← card_filter]
    exact card_image_le
  simpa only [prod_const,card_univ,Fintype.card_fin] using product_le univ (fun r _ => Nat.cast_nonneg _) (fun r _ => h r)

lemma abs_bound (a : Draws) (w : Leaves) (m : Test) (i : Tree) :
    |coeff a w m i| ≤ weight a w i := by
  have hd : 0 < D := by unfold D; positivity
  rw [coeff, abs_div, abs_mul, sign_abs, one_mul, abs_of_pos hd, abs_prod]
  apply div_le_div_of_nonneg_right _ hd.le
  refine product_le univ (fun _ _ => abs_nonneg _) ?_
  intro r _
  refine (abs_sum_le_sum_abs _ _).trans ?_
  simp only [sign_abs, sum_const, nsmul_eq_mul, mul_one, le_refl]

def treeSum (a : Draws) (w : Leaves) (s : Mask 45) :=
  ∑ k, sign s (label k) * weight a w k

lemma inversion (a : Draws) (w : Leaves) (i : Tree) :
    (∑ s : Mask 45, sign s (label i) * treeSum a w s) = L * weight a w i := by
  simp only [treeSum, mul_sum, ← mul_assoc]
  rw [sum_comm]
  simp_rw [← sum_mul, orthogonal]
  simp

lemma emptySign {n : ℕ} (x : Bits n) : sign ∅ x = 1 := prod_empty

lemma atZero (a : Draws) (w : Leaves) : treeSum a w ∅ = W a w := by
  simp only [treeSum, emptySign, one_mul, W]

lemma onlyTree (a : Draws) (w : Leaves) (s : Mask 45) :
    total a w (s, fun _ => ∅) = treeSum a w s := by
  simp only [treeSum, total, coeff, emptySign, sum_const, nsmul_eq_mul, mul_one,
    weight, mul_div_assoc]

-- The binder-name linter unfolds the large finite index types beyond its recursion limit.
set_option linter.constructorNameAsVariable false in
lemma forced (a : Draws) (w : Leaves) (i : Tree) (c : ℝ) (hc : 0 ≤ c)
    (h : (1 + L * c) * W a w < L * weight a w i) : tail a w c := by
  by_contra he
  unfold tail at he
  push Not at he
  have bound (s : Mask 45) : sign s (label i) * treeSum a w s ≤
      (if s = ∅ then W a w else 0) + c * W a w := by
    by_cases hs : s = ∅
    · rw [hs]
      rw [emptySign, one_mul, atZero, if_pos rfl]
      exact le_add_of_nonneg_right (mul_nonneg hc (W_nn a w))
    rw [if_neg hs, zero_add]
    refine (le_abs_self _).trans ?_
    rw [abs_mul, sign_abs, one_mul]
    have ht := he (s, fun _ => ∅) (fun e => hs (congrArg Prod.fst e))
    rw [onlyTree] at ht
    exact ht
  have ht := sum_le_sum (s := univ) (fun s _ => bound s)
  rw [inversion, sum_add_distrib] at ht
  have card : Fintype.card (Mask 45) = L := by simp [Mask, L]
  simp only [sum_ite_eq', mem_univ, if_true, sum_const, card_univ, card, nsmul_eq_mul] at ht
  apply h.not_ge
  rw [add_mul, one_mul, mul_assoc]
  exact ht

end Crowded
