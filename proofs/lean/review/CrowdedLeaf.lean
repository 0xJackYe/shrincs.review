import CrowdedColumn
open Finset Real
open scoped BigOperators
noncomputable section
namespace Crowded
attribute [local irreducible] L p D
set_option maxRecDepth 10000
set_option maxHeartbeats 1200000

def reverseColumn (r : Fin 10) (j : Fin 13) : Equiv.Perm Leaves :=
  let f : Leaves → Leaves := fun w k t => if t = r then flipBit j (w k t) else w k t
  have inv : Function.Involutive f := by
    intro w
    funext k t
    by_cases h : t = r <;> simp [f,h,flip_twice]
  ⟨f,f,inv,inv⟩

def strand (a : Draws) (w : Leaves) (m : Test) (i : Tree) (r : Fin 10) :=
  ∑ x ∈ seen a w i r, sign (m.2 r) x

lemma reverseSign (a : Draws) (w : Leaves) (m : Test) (i : Tree) (r : Fin 10) (j : Fin 13)
    (hj : j ∈ m.2 r) :
    partialCoeff a (reverseColumn r j w) m i = -partialCoeff a w m i := by
  have changeAt : strand a (reverseColumn r j w) m i r = -strand a w m i r := by
    have e : seen a (reverseColumn r j w) i r = (seen a w i r).image (flipBit j) := by
      unfold seen
      rw [image_image]
      apply image_congr
      intro k _
      exact if_pos rfl
    unfold strand
    rw [e,sum_image (flipBit j).injective.injOn]
    simp only [sign_flip hj,sum_neg_distrib]
  have same : (∏ t ∈ univ.erase r, strand a (reverseColumn r j w) m i t) =
      ∏ t ∈ univ.erase r, strand a w m i t := by
    apply prod_congr rfl
    intro t ht
    have e : seen a (reverseColumn r j w) i t = seen a w i t :=
      image_congr fun _ _ => if_neg (mem_erase.mp ht).1
    rw [strand,e]; rfl
  unfold partialCoeff
  split
  · change sign m.1 (label i) * (∏ t, strand a (reverseColumn r j w) m i t) / D =
      -(sign m.1 (label i) * (∏ t, strand a w m i t) / D)
    rw [← mul_prod_erase univ (strand a (reverseColumn r j w) m i) (mem_univ r),
      ← mul_prod_erase univ (strand a w m i) (mem_univ r),same,changeAt]
    ring
  · simp

lemma strandBound (a : Draws) (w : Leaves) (m : Test) (i : Tree) (r : Fin 10) :
    |strand a w m i r| ≤ count a i := by
  unfold count
  rw [← card_filter]
  exact absDistinct _ _ _ _

lemma strandMoment (a : Draws) (m : Test) (i : Tree) (r : Fin 10) (hr : m.2 r ≠ ∅) :
    (𝔼 w, (strand a w m i r)^2) ≤
      (count a i : ℝ) + (((count a i).choose 2 : ℝ)/8192) * (count a i:ℝ)^2 := by
  unfold count
  rw [← card_filter]
  exact distinctSq _ _ _ hr

lemma activeBound (a : Draws) (w : Leaves) (m : Test) (i : Tree) (r : Fin 10) (q : ℝ) :
    (q * partialCoeff a w m i)^2 ≤
    (|q| * (count a i : ℝ)^9 / D)^2 * (strand a w m i r)^2 := by
  rw [← mul_pow,← sq_abs,← sq_abs (|q| * _ / D * _)]
  apply pow_le_pow_left₀ (abs_nonneg _)
  have hp : 0 < D := by norm_num [D]
  rw [abs_mul,abs_mul,abs_of_nonneg (by positivity : 0 ≤ |q| * (count a i : ℝ)^9 / D)]
  unfold partialCoeff
  split
  · change |q| * |sign m.1 (label i) * (∏ t, strand a w m i t) / D| ≤ _
    rw [abs_div,abs_mul,sign_abs,one_mul,abs_of_pos hp,← mul_prod_erase univ _ (mem_univ r),
      abs_mul,abs_prod]
    have h : (∏ t ∈ univ.erase r, |strand a w m i t|) ≤ (count a i : ℝ)^9 := by
      have k := product_le (univ.erase r) (fun t _ => abs_nonneg _) (fun t _ => strandBound a w m i t)
      simpa only [prod_const,card_erase_of_mem (mem_univ r),card_univ,Fintype.card_fin] using k
    refine le_trans (mul_le_mul_of_nonneg_left
      (div_le_div_of_nonneg_right (mul_le_mul_of_nonneg_left h (abs_nonneg _)) hp.le)
      (abs_nonneg _)) ?_
    exact le_of_eq (by ring)
  · rw [abs_zero,mul_zero]; positivity

lemma scaleSecond (j : ℕ) :
    ((2000000:ℝ) * (j:ℝ)^9 / D)^2 * (j + ((j.choose 2 : ℝ)/8192) * (j:ℝ)^2)
      ≤ radius true j * variance true j := by
  by_cases hj : j = 0
  · norm_num [hj,radius,rate,variance,v,D]
  have h : (j:ℝ) ≠ 0 := by exact_mod_cast hj
  unfold radius v variance rate
  simp only [if_true]
  exact le_of_eq (by field_simp <;> ring)

lemma activeMoment (a : Draws) (m : Test) (i : Tree) (r : Fin 10) (hr : m.2 r ≠ ∅)
    (q : ℝ) (hq : |q| = 2000000) :
    (𝔼 w, (q * partialCoeff a w m i)^2) ≤ radius true (count a i) * variance true (count a i) := by
  refine le_trans (expect_le_expect fun w _ => activeBound a w m i r q) ?_
  rw [← mul_expect,hq]
  exact (mul_le_mul_of_nonneg_left (strandMoment a m i r hr) (sq_nonneg _)).trans (scaleSecond _)

lemma leafUnit (a : Draws) (m : Test) (i : Tree) (r : Fin 10) (hr : m.2 r ≠ ∅)
    (q : ℝ) (hq : |q| = 2000000) :
    (𝔼 w, exp (q * partialCoeff a w m i)) ≤ guard true (count a i) := by
  by_cases hm : count a i ≤ 7
  · obtain ⟨j,hj⟩ := active _ hr
    rw [symAvg _ (reverseColumn r j)]
    simp only [reverseSign a _ m i r j hj,mul_neg,← Real.cosh_eq]
    have hu := radius_small true _ hm
    have b (w : Leaves) : (q * partialCoeff a w m i)^2 ≤ radius true (count a i) := by
      rw [← sq_abs,abs_mul,hq]
      exact pow_le_pow_left₀ (by positivity)
        (mul_le_mul_of_nonneg_left (partial_bound a w m i) (by norm_num)) 2
    refine le_trans (expect_le_expect fun w _ => envelope _ _ (b w) hu) ?_
    rw [expect_add_distrib,Fintype.expect_const,← expect_mul]
    exact (add_le_add le_rfl (mul_le_mul_of_nonneg_right (activeMoment a m i r hr q hq)
      (poly_nn _ (sq_nonneg _) hu 3))).trans (guard_at true _ hm)
  · simp only [partialCoeff,if_neg hm,mul_zero,exp_zero,Fintype.expect_const]
    exact guard_ge _ _

theorem leafMoment (m : Test) (h : m.2 ≠ (fun _ => ∅)) :
    MomentBound m 2000000 82 := by
  obtain ⟨r,hr⟩ := Function.ne_iff.mp h
  refine makeMoment _ _ _ ?_ (by norm_num)
  intro q hq
  refine le_trans (expect_le_expect fun a _ => ?_) (allGuard true)
  rw [tensor a _ (partial_local a m q)]
  exact product_le univ (fun _ _ => expect_nonneg fun _ _ => (exp_pos _).le)
    (fun i _ => leafUnit a m i r hr q hq)

end Crowded
#print axioms Crowded.leafMoment
