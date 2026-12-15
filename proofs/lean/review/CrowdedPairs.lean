import CrowdedLoad
open Finset
open scoped BigOperators
noncomputable section
namespace Crowded

def nextMean (i : Tree) (f : ℕ → ℝ) (m : ℕ) :=
  𝔼 x : Tree, f ((if x = i then 1 else 0) + m)

lemma nextMean_eq (i : Tree) (f : ℕ → ℝ) (m : ℕ) :
    nextMean i f m = f m + (f (1+m) - f m) / L := by
  have h (x : Tree) : f ((if x = i then 1 else 0) + m) =
      f m + if x = i then f (1+m) - f m else 0 := by split <;> simp
  simp only [nextMean, h, expect_add_distrib, Fintype.expect_const]
  rw [Fintype.expect_eq_sum_div_card]
  simp [Tree]

lemma negCorr (i k : Tree) (hne : i ≠ k) (n : ℕ) (f g : ℕ → ℝ)
    (hf : Monotone f) (hg : Monotone g) :
    (𝔼 a : Fin n → Tree, f (count a i) * g (count a k)) ≤
      (𝔼 a : Fin n → Tree, f (count a i)) * (𝔼 a : Fin n → Tree, g (count a k)) := by
  induction n generalizing f g with
  | zero => simp [count]
  | succ n ih =>
    rw [peel, peel (fun a => f (count a i)), peel (fun a => g (count a k))]
    simp only [advance]
    refine le_trans ?_ (ih (nextMean i f) (nextMean k g)
      (fun _ _ h => expect_le_expect fun _ _ => hf (Nat.add_le_add_left h _))
      (fun _ _ h => expect_le_expect fun _ _ => hg (Nat.add_le_add_left h _)))
    apply expect_le_expect
    intro a _
    generalize count a i = m
    generalize count a k = r
    have h (x : Tree) :
        f ((if x = i then 1 else 0) + m) * g ((if x = k then 1 else 0) + r) =
        f m * g r + (if x = i then (f (1+m)-f m)*g r else 0) +
        (if x = k then f m*(g (1+r)-g r) else 0) := by
      by_cases hi : x = i
      · subst x; simp [hne]; ring
      by_cases hk : x = k <;> simp [hi,hk,hne.symm] <;> ring
    simp only [h, expect_add_distrib, Fintype.expect_const, nextMean_eq]
    rw [Fintype.expect_eq_sum_div_card, Fintype.expect_eq_sum_div_card]
    simp only [sum_ite_eq', mem_univ, if_true, Fintype.card_fin]
    have hx := mul_nonneg
      (div_nonneg (sub_nonneg.mpr (hf (show m ≤ 1+m by omega))) (Nat.cast_nonneg (α := ℝ) L))
      (div_nonneg (sub_nonneg.mpr (hg (show r ≤ 1+r by omega))) (Nat.cast_nonneg (α := ℝ) L))
    simp only [div_eq_mul_inv] at hx ⊢
    linarith only [hx]

def pairs (j : ℕ) (a : Draws) :=
  ∑ i, ∑ k ∈ univ.erase i, hit j (count a i) * hit j (count a k)

lemma pairs_nn (j : ℕ) (a : Draws) : 0 ≤ pairs j a :=
  sum_nonneg fun _ _ => sum_nonneg fun _ _ => mul_nonneg (hit_nn _ _) (hit_nn _ _)

lemma pairs_upper (j : ℕ) : (𝔼 a, pairs j a) ≤ (mu j)^2 := by
  have hm : Monotone (hit j) := by
    intro x y h
    unfold hit
    split_ifs <;> norm_num
    all_goals omega
  unfold pairs
  rw [expect_sum_comm]
  calc
    _ ≤ ∑ _i : Tree, ∑ _k : Tree, (upper j)^2 := by
      apply sum_le_sum
      intro i _
      rw [expect_sum_comm]
      refine le_trans ?_ (sum_le_sum_of_subset_of_nonneg (erase_subset i univ) fun _ _ _ => sq_nonneg _)
      apply sum_le_sum
      intro k hk
      rw [sq]
      exact (negCorr i k (mem_erase.mp hk).1.symm p _ _ hm hm).trans
        (mul_le_mul (hit_bound i j) (hit_bound k j)
          (expect_nonneg fun _ _ => hit_nn _ _) (by unfold upper; positivity))
    _ = _ := by simp only [sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul, upper, mu]; ring

lemma excess (j : ℕ) (a : Draws) :
    events j a ≤ ind (crowded j a) + pairs j a := by
  by_cases h : crowded j a
  · rw [ind_yes h]
    obtain ⟨i,hi⟩ := h
    unfold events pairs
    rw [← add_sum_erase _ _ (mem_univ i), show hit j (count a i) = 1 by simp [hit,hi]]
    refine add_le_add le_rfl ?_
    refine le_trans ?_ (single_le_sum (fun _ _ => sum_nonneg fun _ _ =>
      mul_nonneg (hit_nn _ _) (hit_nn _ _)) (mem_univ i))
    simp only [show hit j (count a i) = 1 by simp [hit,hi], one_mul, le_refl]
  · have he : events j a = 0 := sum_eq_zero fun i _ => if_neg (fun hi => h ⟨i,hi⟩)
    rw [he]
    exact add_nonneg (ind_nn _) (pairs_nn _ _)

def probH (j : ℕ) := 𝔼 a : Draws, ind (crowded j a)

lemma H_limits (j : ℕ) :
    L * lower j - (mu j)^2 ≤ probH j ∧ probH j ≤ mu j := by
  have ha : L * lower j ≤ 𝔼 a, events j a := by
    unfold events
    rw [expect_sum_comm]
    have h (i : Tree) : lower j ≤ 𝔼 a : Draws, hit j (count a i) := by
      refine (at_least i j).trans (expect_le_expect fun a _ => ?_)
      by_cases he : count a i = j
      · rw [ind_yes he]; simp [hit, he]
      · rw [ind_no he]; exact hit_nn _ _
    simpa only [sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul] using
      sum_le_sum (s := univ) (fun i _ => h i)
  have he := expect_le_expect (s := univ) (fun a _ => excess j a)
  rw [expect_add_distrib] at he
  constructor
  · unfold probH
    linarith only [ha, he, pairs_upper j]
  · refine le_trans (expect_le_expect fun a _ => ?_) (events_upper j)
    by_cases h : crowded j a
    · exact (ind_le _).trans (detects h)
    · rw [ind_no h]; exact sum_nonneg fun _ _ => hit_nn _ _

end Crowded
