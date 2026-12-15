import CrowdedTensor
import CrowdedChernoff
open Finset Real
open scoped BigOperators
noncomputable section
namespace Crowded
attribute [local irreducible] L p D
set_option maxRecDepth 8192
set_option maxHeartbeats 800000

def flipBit {n : ℕ} (r : Fin n) : Equiv.Perm (Bits n) :=
  let f : Bits n → Bits n := fun x k => if k = r then !(x k) else x k
  have inv : Function.Involutive f := by
    intro x; funext k; by_cases h : k = r <;> simp [f,h]
  ⟨f,f,inv,inv⟩

lemma flip_twice {n : ℕ} (r : Fin n) (x : Bits n) :
    flipBit r (flipBit r x) = x := (flipBit r).left_inv x

lemma sign_flip {n : ℕ} {s : Mask n} {r : Fin n} (hr : r ∈ s) (x : Bits n) :
    sign s (flipBit r x) = -sign s x := by
  unfold sign
  rw [← mul_prod_erase s _ hr, ← mul_prod_erase s (fun i => bit (x i)) hr]
  have h : bit (flipBit r x r) = - bit (x r) := by
    change bit (if r = r then !(x r) else x r) = - bit (x r)
    cases hx : x r <;> norm_num [bit]
  rw [h,neg_mul]
  congr 2
  apply prod_congr rfl
  intro k hk
  exact congrArg bit (show flipBit r x k = x k from if_neg (mem_erase.mp hk).1)

lemma sign_sq {n : ℕ} (s : Mask n) (x : Bits n) : (sign s x)^2 = 1 := by
  rw [← sq_abs,sign_abs,one_pow]

lemma active {n : ℕ} (s : Mask n) (h : s ≠ ∅) :
    ∃ r : Fin n, r ∈ s := nonempty_iff_ne_empty.mpr h

def partialCoeff (a : Draws) (w : Leaves) (m : Test) (i : Tree) :=
  if count a i ≤ 7 then coeff a w m i else 0

lemma partial_bound (a : Draws) (w : Leaves) (m : Test) (i : Tree) :
    |partialCoeff a w m i| ≤ v (count a i) := by
  unfold partialCoeff
  split
  · exact (abs_bound a w m i).trans (size_bound a w i)
  · rw [abs_zero]; unfold v D; positivity

lemma partial_local (a : Draws) (m : Test) (t : ℝ) :
    LocalOn a (fun i w => exp (t * partialCoeff a w m i)) := by
  intro i w b h
  simp only [partialCoeff,coeff,agree a i w b h]

lemma symAvg {Ω : Type} [Fintype Ω] (f : Ω → ℝ) (e : Equiv.Perm Ω) :
    (𝔼 x, f x) = 𝔼 x, (f x + f (e x))/2 := by
  have h := Fintype.expect_equiv e (fun x => f (e x)) f (fun _ => rfl)
  rw [← expect_div,expect_add_distrib,h]
  ring

lemma makeMoment (m : Test) (t A : ℝ)
    (h : ∀ q : ℝ, |q| = t →
      (𝔼 a : Draws, 𝔼 w : Leaves, ∏ i, exp (q * partialCoeff a w m i)) ≤ exp A)
    (ht : 0 ≤ t) : MomentBound m t A := by
  unfold MomentBound mgf lightX light
  constructor
  · simp_rw [mul_sum,exp_sum]
    exact h t (abs_of_nonneg ht)
  · have eq (x : ℝ) : t * (-x) = (-t)*x := by ring
    simp only [eq,mul_sum,Real.exp_sum]
    exact h (-t) (by rw [abs_neg,abs_of_nonneg ht])

end Crowded
