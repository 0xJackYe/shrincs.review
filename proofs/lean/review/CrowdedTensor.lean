import CrowdedRepeats
import CrowdedWitness
open Finset Real
open scoped BigOperators
noncomputable section
namespace Crowded
attribute [local irreducible] L p D
set_option maxRecDepth 8192
set_option maxHeartbeats 900000

def mix (a : Draws) (i : Tree) (w b : Leaves) : Leaves :=
  fun k => if a k = i then w k else b k

def swapTree (a : Draws) (i : Tree) : Leaves × Leaves ≃ Leaves × Leaves :=
  let f : Leaves × Leaves → Leaves × Leaves := fun t =>
    (mix a i t.2 t.1,mix a i t.1 t.2)
  have inv : Function.Involutive f := by
    rintro ⟨w,b⟩
    apply Prod.ext <;> funext k <;> by_cases h : a k = i <;> simp [f,mix,h]
  ⟨f,f,inv,inv⟩

def LocalOn (a : Draws) (F : Tree → Leaves → ℝ) :=
  ∀ i w b, (∀ k, a k = i → w k = b k) → F i w = F i b

lemma agree (a : Draws) (i : Tree) (w b : Leaves)
    (h : ∀ k, a k = i → w k = b k) (r : Fin 10) : seen a w i r = seen a b i r := by
  apply image_congr
  intro k hk
  exact congrFun (h k (mem_filter.mp hk).2) r

theorem tensor (a : Draws) (F : Tree → Leaves → ℝ) (h : LocalOn a F) (u : Finset Tree) :
    (𝔼 w, ∏ i ∈ u, F i w) = ∏ i ∈ u, 𝔼 w, F i w := by
  induction u using Finset.induction_on with
  | empty => simp
  | @insert i u hi ih =>
    simp only [prod_insert hi]
    rw [← ih]
    have eq := Fintype.expect_equiv (swapTree a i)
      (fun t => F i t.2 * ∏ k ∈ u, F k t.1)
      (fun t => F i t.1 * ∏ k ∈ u, F k t.1) (by
        rintro ⟨w,b⟩
        change F i b * ∏ k ∈ u, F k w =
          F i (mix a i b w) * ∏ k ∈ u, F k (mix a i b w)
        congr 1
        · exact h i _ _ fun k hk => by simp [mix,hk]
        · apply prod_congr rfl
          intro k hk
          have hn : k ≠ i := fun e => hi (e ▸ hk)
          exact h k _ _ fun t ht => by simp [mix,ht,hn])
    have split (g : Leaves → Leaves → ℝ) :
        (𝔼 t : Leaves × Leaves, g t.1 t.2) = 𝔼 w, 𝔼 b, g w b := by
      rw [← expect_product' univ univ g, univ_product_univ]
    rw [split (fun w b => F i b * ∏ k ∈ u, F k w),
        split (fun w _ => F i w * ∏ k ∈ u, F k w)] at eq
    simpa only [Fintype.expect_const,← expect_mul,← mul_expect] using eq.symm

lemma downTensor (f : ℕ → ℝ) (hf : Antitone f) (hn : ∀ j, 0 ≤ f j) (u : Finset Tree) :
    (𝔼 a : Draws, ∏ i ∈ u, f (count a i)) ≤ ∏ i ∈ u, 𝔼 a : Draws, f (count a i) := by
  induction u using Finset.induction_on with
  | empty => simp
  | @insert i u hi ih =>
    have h : off i (fun l => -(∏ k ∈ u, f (l k))) := by
      intro l m hm
      exact neg_le_neg (product_le u (fun _ _ => hn _) (fun k hk =>
        hf (hm k (fun e => hi (e ▸ hk)))))
    have hc := correlation i p (fun j => - f j) _ (fun _ _ e => neg_le_neg (hf e)) h
    simp only [neg_mul_neg,expect_neg_distrib] at hc
    simp only [prod_insert hi]
    exact hc.trans (mul_le_mul_of_nonneg_left ih (expect_nonneg fun _ _ => hn _))
end Crowded
