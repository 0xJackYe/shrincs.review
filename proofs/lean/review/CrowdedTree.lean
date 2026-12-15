import CrowdedCosh
import CrowdedSigns
open Finset Real
open scoped BigOperators
noncomputable section
namespace Crowded
attribute [local irreducible] L p D
set_option maxRecDepth 10000
set_option maxHeartbeats 1000000

def flipTree (r : Fin 45) (i : Tree) := label.symm (flipBit r (label i))
lemma treeInv (r : Fin 45) : Function.Involutive (flipTree r) := by
  intro i; simp [flipTree,flip_twice]

def ren (i k : Tree) : Equiv.Perm Draws :=
  Equiv.arrowCongr (Equiv.refl _) (Equiv.swap i k)

lemma renEq (i k : Tree) (a : Draws) (l : Tree) (d : Fin p) :
    ren i k a d = l ↔ a d = Equiv.swap i k l :=
  (Equiv.swap i k).apply_eq_iff_eq_symm_apply

lemma countRen (i k : Tree) (a : Draws) (l : Tree) :
    count (ren i k a) l = count a (Equiv.swap i k l) := by simp only [count,renEq]
lemma weightRen (i k : Tree) (a : Draws) (w : Leaves) (l : Tree) :
    weight (ren i k a) w l = weight a w (Equiv.swap i k l) := by
  simp only [weight,seen,renEq]

def smallWeight (a : Draws) (w : Leaves) (i : Tree) :=
  if count a i ≤ 7 then weight a w i else 0

lemma weightCosh (q : ℝ) (hq : |q| = 1000000) (a : Draws) (w : Leaves) (i : Tree) :
    cosh (q * smallWeight a w i) ≤ guard false (count a i) := by
  unfold smallWeight
  split
  · rename_i h
    have hx : (q * weight a w i)^2 ≤ radius false (count a i) := by
      rw [← sq_abs,abs_mul,hq,abs_of_nonneg (weight_nn _ _ _)]
      exact pow_le_pow_left₀ (by have := weight_nn a w i; positivity)
        (mul_le_mul_of_nonneg_left (size_bound a w i) (by norm_num)) 2
    have hu := radius_small false _ h
    refine (envelope _ _ hx hu).trans (le_trans ?_ (guard_at false _ h))
    unfold priceAt
    rw [show variance false (count a i) = 1 from rfl,mul_one]
    exact add_le_add le_rfl (mul_le_mul_of_nonneg_right hx
      (poly_nn _ ((sq_nonneg _).trans hx) hu 3))
  · rw [mul_zero,cosh_zero]; exact guard_ge _ _

lemma pairCosh (q : ℝ) (hq : |q| = 1000000) (a : Draws) (w : Leaves) (i k : Tree)
    (b : ℝ) (hb : |b| = 1) :
    cosh (q*(b*smallWeight a w i) + q*(-b*smallWeight a w k)) ≤
    guard false (count a i) * guard false (count a k) := by
  have hn (l : Tree) : 0 ≤ smallWeight a w l := by
    unfold smallWeight; split; exact weight_nn _ _ _; exact le_rfl
  have he : |q*(b*smallWeight a w i) + q*(-b*smallWeight a w k)| =
      |q| * |smallWeight a w i - smallWeight a w k| := by
    rw [show q*(b*smallWeight a w i) + q*(-b*smallWeight a w k) =
      q*b*(smallWeight a w i-smallWeight a w k) by ring,abs_mul,abs_mul,hb,mul_one]
  rcases le_total (smallWeight a w k) (smallWeight a w i) with h|h
  · refine le_trans ?_ (le_mul_of_one_le_right
      (zero_le_one.trans (guard_ge false (count a i))) (guard_ge false (count a k)))
    refine le_trans ?_ (weightCosh q hq a w i)
    rw [cosh_le_cosh,he,abs_mul,abs_of_nonneg (hn i),abs_of_nonneg (sub_nonneg.mpr h)]
    exact mul_le_mul_of_nonneg_left (sub_le_self _ (hn k)) (abs_nonneg _)
  · refine le_trans ?_ (le_mul_of_one_le_left
      (zero_le_one.trans (guard_ge false (count a k))) (guard_ge false (count a i)))
    refine le_trans ?_ (weightCosh q hq a w k)
    rw [cosh_le_cosh,he,abs_mul,abs_of_nonneg (hn k),abs_sub_comm,abs_of_nonneg (sub_nonneg.mpr h)]
    exact mul_le_mul_of_nonneg_left (sub_le_self _ (hn i)) (abs_nonneg _)

def mixed (s : Mask 45) (w : Leaves) (q : ℝ) (u : Finset Tree) (a : Draws) (i : Tree) :=
  if i ∈ u then exp (q * (sign s (label i) * smallWeight a w i))
  else guard false (count a i)

lemma mixed_nn (s : Mask 45) (w : Leaves) (q : ℝ) (u : Finset Tree) (a : Draws) (i : Tree) :
    0 ≤ mixed s w q u a i := by
  unfold mixed
  split
  · exact (exp_pos _).le
  · exact zero_le_one.trans (guard_ge _ _)

lemma removePair (s : Mask 45) (w : Leaves) (q : ℝ) (hq : |q| = 1000000)
    (u : Finset Tree) (i k : Tree) (hi : i ∈ u) (hk : k ∈ u) (hne : k ≠ i)
    (hsg : sign s (label k) = -sign s (label i)) :
    (𝔼 a, ∏ l, mixed s w q u a l) ≤
      𝔼 a, ∏ l, mixed s w q ((u.erase i).erase k) a l := by
  rw [symAvg (fun a => ∏ l, mixed s w q u a l) (ren i k)]
  apply expect_le_expect
  intro a _
  let r := (univ.erase i).erase k
  let t := (u.erase i).erase k
  have split (f : Tree → ℝ) : ∏ l, f l = f i * f k * ∏ l ∈ r, f l := by
    rw [← mul_prod_erase univ f (mem_univ i),
      ← mul_prod_erase (univ.erase i) f (mem_erase.mpr ⟨hne,mem_univ k⟩),← mul_assoc]
  have same : ∏ l ∈ r, mixed s w q u (ren i k a) l = ∏ l ∈ r, mixed s w q u a l := by
    apply prod_congr rfl
    intro l hl
    obtain ⟨hlk,hl'⟩ := mem_erase.mp hl
    have hli := (mem_erase.mp hl').1
    simp only [mixed,smallWeight,weightRen,countRen,Equiv.swap_apply_of_ne_of_ne hli hlk]
  have rest : ∏ l ∈ r, mixed s w q t a l = ∏ l ∈ r, mixed s w q u a l := by
    apply prod_congr rfl
    intro l hl
    obtain ⟨hlk,hl'⟩ := mem_erase.mp hl
    have hli := (mem_erase.mp hl').1
    have e : l ∈ t ↔ l ∈ u := ⟨fun h => (mem_erase.mp (mem_erase.mp h).2).2, fun h => mem_erase.mpr ⟨hlk,mem_erase.mpr ⟨hli,h⟩⟩⟩
    simp only [mixed,e]
  rw [split,split (mixed s w q u (ren i k a)),split (mixed s w q t a),same,rest,
    ← add_mul,mul_div_right_comm]
  refine mul_le_mul_of_nonneg_right ?_ (prod_nonneg fun _ _ => mixed_nn _ _ _ _ _ _)
  have hit : i ∉ t := by simp [t]
  have hkt : k ∉ t := by simp [t]
  have sw (l : Tree) : smallWeight (ren i k a) w l = smallWeight a w (Equiv.swap i k l) := by
    simp only [smallWeight,countRen,weightRen]
  simp only [mixed,if_pos hi,if_pos hk,if_neg hit,if_neg hkt,hsg,sw,
    Equiv.swap_apply_left,Equiv.swap_apply_right,← exp_add]
  have eq (x y b : ℝ) : q*(b*y)+q*(-b*x) = -(q*(b*x)+q*(-b*y)) := by ring
  rw [eq (smallWeight a w i) (smallWeight a w k)]
  rw [← Real.cosh_eq]
  exact pairCosh q hq a w i k _ (sign_abs s (label i))


lemma eliminate (s : Mask 45) (w : Leaves) (q : ℝ) (hq : |q| = 1000000)
    (r : Fin 45) (hr : r ∈ s) (u : Finset Tree)
    (hu : ∀ i ∈ u, flipTree r i ∈ u) :
    (𝔼 a, ∏ i, mixed s w q u a i) ≤ exp 81 := by
  induction u using Finset.strongInductionOn with
  | _ u ih =>
    rcases u.eq_empty_or_nonempty with he|⟨i,hi⟩
    · subst u
      simpa only [mixed,notMem_empty,if_false] using
        (show (𝔼 a : Draws, ∏ i, guard false (count a i)) ≤ exp 81 from allGuard false)
    let k := flipTree r i
    have hs : sign s (label k) = -sign s (label i) := by
      simpa only [k,flipTree,Equiv.apply_symm_apply] using sign_flip hr (label i)
    have hn : k ≠ i := by
      intro e
      rw [e] at hs
      have hz : sign s (label i) = 0 := by linarith
      have hc := sign_abs s (label i)
      rw [hz,abs_zero] at hc
      norm_num at hc
    refine (removePair s w q hq u i k hi (hu i hi) hn hs).trans ?_
    apply ih ((u.erase i).erase k) (Finset.ssubset_of_subset_of_ssubset (erase_subset _ _) (erase_ssubset hi))
    intro l hl
    obtain ⟨hlk,hl'⟩ := mem_erase.mp hl
    obtain ⟨hli,hlu⟩ := mem_erase.mp hl'
    apply mem_erase.mpr
    refine ⟨fun e => hli ((treeInv r).injective e),mem_erase.mpr ⟨?_,hu l hlu⟩⟩
    intro e
    apply hlk
    exact ((treeInv r) l).symm.trans (congrArg (flipTree r) e)

theorem treeMoment (s : Mask 45) (hs : s ≠ ∅) :
    MomentBound (s, fun _ => ∅) 1000000 81 := by
  refine makeMoment _ _ _ ?_ (by norm_num)
  intro q hq
  obtain ⟨r,hr⟩ := active s hs
  rw [expect_comm]
  refine expect_le univ_nonempty fun w _ => ?_
  have h (a : Draws) (i : Tree) :
      exp (q * partialCoeff a w (s, fun _ => ∅) i) = mixed s w q univ a i := by
    simp only [mixed,mem_univ,if_true,partialCoeff,coeff,emptySign,sum_const,nsmul_eq_mul,
      mul_one,smallWeight,weight,mul_div_assoc]
    split <;> simp
  simp_rw [h]
  exact eliminate s w q hq r hr univ (fun _ _ => mem_univ _)
end Crowded
#print axioms Crowded.treeMoment
