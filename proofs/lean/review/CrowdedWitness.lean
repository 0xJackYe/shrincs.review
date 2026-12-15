import CrowdedEvents
open Finset
open scoped BigOperators
noncomputable section
namespace Crowded
attribute [local irreducible] L p D
set_option maxRecDepth 8192
set_option maxHeartbeats 1000000

/-- Factorial moments for prescribed loads on distinct trees. -/
def witness (a : Draws) (u : Finset Tree) : List ℕ → ℝ
  | [] => 1
  | j :: js => ∑ i ∈ u, hit j (count a i) * witness a (u.erase i) js

def cost : List ℕ → ℝ
  | [] => 1
  | j :: js => mu j * cost js

lemma witness_nn (a : Draws) (u : Finset Tree) (js : List ℕ) :
    0 ≤ witness a u js := by
  induction js generalizing u with
  | nil => simp [witness]
  | cons j js ih => exact sum_nonneg fun _ _ => mul_nonneg (hit_nn _ _) (ih _)

def demand (a : Draws) (u : Finset Tree) : List ℕ → Prop
  | [] => True
  | j :: js => ∃ i ∈ u, j ≤ count a i ∧ demand a (u.erase i) js

lemma demand_le (a : Draws) (u : Finset Tree) (js : List ℕ) :
    ind (demand a u js) ≤ witness a u js := by
  by_cases h : demand a u js
  · rw [ind_yes h]
    induction js generalizing u with
    | nil => exact le_rfl
    | cons j js ih =>
      obtain ⟨i,hi,hj,hr⟩ := h
      rw [witness]
      refine le_trans ?_ (single_le_sum (fun k _ => mul_nonneg (hit_nn _ _) (witness_nn _ _ _)) hi)
      rw [show hit j (count a i) = 1 from if_pos hj, one_mul]
      exact ih _ hr
  · rw [ind_no h]; exact witness_nn _ _ _

/-- In one draw, the increment at i and the increments off i have disjoint support. -/
def liftAt (x : Tree) (l : Tree → ℕ) (i : Tree) :=
  (if x = i then 1 else 0) + l i

def off (i : Tree) (g : (Tree → ℕ) → ℝ) :=
  ∀ l m : Tree → ℕ, (∀ k, k ≠ i → l k ≤ m k) → g l ≤ g m

lemma splitOff (i : Tree) (f : ℕ → ℝ) (g : (Tree → ℕ) → ℝ)
    (hf : Monotone f) (hg : off i g) (l : Tree → ℕ) :
    (𝔼 x, f (liftAt x l i) * g (liftAt x l)) ≤
    (𝔼 x, f (liftAt x l i)) * (𝔼 x, g (liftAt x l)) := by
  have hf' (x : Tree) : f (l i) ≤ f (liftAt x l i) := hf (Nat.le_add_left _ _)
  have hg' (x : Tree) : g l ≤ g (liftAt x l) := hg _ _ fun _ _ => Nat.le_add_left _ _
  have h (x : Tree) :
      f (liftAt x l i) * g (liftAt x l) =
      f (liftAt x l i) * g l + f (l i) * g (liftAt x l) - f (l i) * g l := by
    by_cases he : x = i
    · subst x
      have e : g (liftAt i l) = g l := le_antisymm
        (hg _ _ fun k hk => by simp [liftAt,hk.symm]) (hg' _)
      rw [e]; ring
    · rw [show liftAt x l i = l i by simp [liftAt, he]]; ring
  simp_rw [h]
  rw [expect_sub_distrib, expect_add_distrib, ← expect_mul, ← mul_expect, Fintype.expect_const]
  have ha := le_expect (s := univ) univ_nonempty (fun x _ => hf' x)
  have hb := le_expect (s := univ) univ_nonempty (fun x _ => hg' x)
  linarith only [mul_nonneg (sub_nonneg.mpr ha) (sub_nonneg.mpr hb)]

lemma correlation (i : Tree) (n : ℕ) (f : ℕ → ℝ) (g : (Tree → ℕ) → ℝ)
    (hf : Monotone f) (hg : off i g) :
    (𝔼 a : Fin n → Tree, f (count a i) * g (count a)) ≤
    (𝔼 a : Fin n → Tree, f (count a i)) * (𝔼 a : Fin n → Tree, g (count a)) := by
  induction n generalizing f g with
  | zero => simp [count]
  | succ n ih =>
    have h (x : Tree) (a : Fin n → Tree) :
        count (Fin.cons x a : Fin (n+1) → Tree) = liftAt x (count a) :=
      funext fun k => advance x a k
    rw [peel, peel (fun a => f (count a i)), peel (fun a => g (count a))]
    simp only [h]
    refine le_trans (expect_le_expect fun a _ => splitOff i f g hf hg (count a)) ?_
    exact ih (fun m => 𝔼 x : Tree, f ((if x = i then 1 else 0) + m))
      (fun l => 𝔼 x, g (liftAt x l))
      (fun _ _ e => expect_le_expect fun _ _ => hf (Nat.add_le_add_left e _))
      (fun l m e => expect_le_expect fun x _ => hg _ _ fun k hk => Nat.add_le_add_left (e k hk) _)


def score (l : Tree → ℕ) (u : Finset Tree) : List ℕ → ℝ
  | [] => 1
  | j :: js => ∑ i ∈ u, hit j (l i) * score l (u.erase i) js

lemma hit_mono (j : ℕ) : Monotone (hit j) := by
  intro m n h
  unfold hit
  split_ifs <;> norm_num
  all_goals omega

lemma score_mono (l m : Tree → ℕ) (u : Finset Tree) (js : List ℕ)
    (h : ∀ i ∈ u, l i ≤ m i) : 0 ≤ score l u js ∧ score l u js ≤ score m u js := by
  induction js generalizing u with
  | nil => simp [score]
  | cons j js ih =>
    have sub (i : Tree) := ih (u.erase i) (fun k hk => h k (mem_erase.mp hk).2)
    rw [score,score]
    exact ⟨sum_nonneg fun i _ => mul_nonneg (hit_nn _ _) (sub i).1,
      sum_le_sum fun i hi => mul_le_mul (hit_mono j (h i hi))
        (sub i).2 (sub i).1 (hit_nn _ _)⟩

lemma score_eq (a : Draws) (u : Finset Tree) (js : List ℕ) :
    score (count a) u js = witness a u js := by
  induction js generalizing u with
  | nil => rfl
  | cons j js ih => simp only [score, witness, ih]

lemma cost_nn (js : List ℕ) : 0 ≤ cost js := by
  induction js with
  | nil => simp [cost]
  | cons j js ih => exact mul_nonneg (by unfold mu; positivity) ih

theorem witness_bound (js : List ℕ) (u : Finset Tree) :
    (𝔼 a, witness a u js) ≤ cost js := by
  induction js generalizing u with
  | nil => simp [witness,cost]
  | cons j js ih =>
    simp only [witness,cost,expect_sum_comm]
    have single (i : Tree) :
        (𝔼 a : Draws, hit j (count a i) * witness a (u.erase i) js) ≤ upper j * cost js := by
      have ho : off i (fun l => score l (u.erase i) js) :=
        fun l m h => (score_mono l m _ js fun k hk => h k (mem_erase.mp hk).1).2
      have h := correlation i p _ _ (hit_mono j) ho
      simp only [score_eq] at h
      exact h.trans (mul_le_mul (hit_bound i j) (ih (u.erase i))
        (expect_nonneg fun a _ => witness_nn _ _ _) (by unfold upper; positivity))
    refine le_trans (sum_le_sum fun i _ => single i) ?_
    refine le_trans (sum_le_sum_of_subset_of_nonneg (subset_univ u)
      (fun _ _ _ => mul_nonneg (by unfold upper; positivity) (cost_nn js))) ?_
    rw [sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul, mu, upper]
    exact le_of_eq (by ring)

theorem joint (js : List ℕ) :
    pr (fun a _ => demand a univ js) ≤ cost js := by
  simp only [pr,Fintype.expect_const]
  exact (expect_le_expect fun a _ => demand_le a univ js).trans (witness_bound js _)

end Crowded
#print axioms Crowded.joint
