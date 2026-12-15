import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Algebra.Order.BigOperators.Expect
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp

/-! Uniform occupancy and comparison with independent marginals -/
open Finset
open scoped BigOperators
noncomputable section
namespace Fors

variable {I : Type} [Fintype I] [LinearOrder I] [Nonempty I] {n : ℕ}

/-- Draw positions assigned to one instance -/
def fiber (a : Fin n → I) (i : I) := univ.filter fun k => a k = i

/-- Occupancy of an instance -/
def load (a : Fin n → I) (i : I) := (fiber a i).card

omit [Fintype I] [Nonempty I] in
lemma load_cons (x : I) (a : Fin n → I) (i : I) :
    load (Fin.cons x a : Fin (n+1) → I) i = load a i + if x = i then 1 else 0 := by
  simp only [load, fiber, card_filter, Fin.sum_univ_succ, Fin.cons_zero, Fin.cons_succ]
  rw [add_comm]

omit [LinearOrder I] [Nonempty I] in
lemma split_draw (g : (Fin (n+1) → I) → ℝ) :
    (𝔼 a, g a) = 𝔼 a : Fin n → I, 𝔼 x : I, g (Fin.cons x a) := by
  rw [expect_comm, ← expect_product' univ univ (fun x a => g (Fin.cons x a)),
    univ_product_univ]
  exact Fintype.expect_equiv (Fin.consEquiv (fun _ : Fin (n+1) => I)) _ _ (fun _ => rfl)
    |>.symm

/-- The marginal transition integrates one uniform new draw -/
def step (i : I) (f : ℕ → ℝ) (m : ℕ) :=
  𝔼 x : I, f (m + if x = i then 1 else 0)

omit [Nonempty I] in
lemma marginal (i : I) (f : ℕ → ℝ) :
    (𝔼 a : Fin (n+1) → I, f (load a i)) = 𝔼 a : Fin n → I, step i f (load a i) := by
  rw [split_draw]
  simp only [load_cons, step]

lemma step_eq (i : I) (f : ℕ → ℝ) (m : ℕ) :
    step i f m = f m + (f (m+1) - f m) / Fintype.card I := by
  have h (x : I) : f (m + if x = i then 1 else 0) =
      f m + if x = i then f (m+1) - f m else 0 := by split <;> simp
  simp only [step, h, expect_add_distrib, Fintype.expect_const]
  rw [Fintype.expect_eq_sum_div_card]
  simp

-- only one factor can increase in a single draw
lemma single_step (s : Finset I) (b d : I → ℝ)
    (hb : ∀ i, 0 ≤ b i) (hd : ∀ i, 0 ≤ d i) :
    (𝔼 x : I, ∏ i ∈ s, (b i + if x = i then d i else 0)) ≤
      ∏ i ∈ s, (b i + d i / Fintype.card I) := by
  have expand (x : I) : (∏ i ∈ s, (b i + if x = i then d i else 0)) =
      (∏ i ∈ s, b i) + ∑ i ∈ s, (if x = i then d i else 0) *
        (∏ j ∈ s with j < i, b j) * ∏ j ∈ s with i < j, b j := by
    rw [prod_add_ordered]
    congr 1
    apply sum_congr rfl
    intro i _
    by_cases h : x = i
    · subst x
      have he : (∏ j ∈ s with j < i, (b j + if i = j then d j else 0)) =
          ∏ j ∈ s with j < i, b j := by
        apply prod_congr rfl
        intro j hj
        simp [ne_of_gt (mem_filter.mp hj).2]
      rw [he]
    · simp [h]
  simp_rw [expand]
  rw [expect_add_distrib, Fintype.expect_const, expect_sum_comm, prod_add_ordered]
  apply add_le_add le_rfl
  apply sum_le_sum
  intro i _
  rw [← expect_mul, ← expect_mul, Fintype.expect_eq_sum_div_card]
  simp only [sum_ite_eq', mem_univ, if_true]
  exact mul_le_mul_of_nonneg_right
    (mul_le_mul_of_nonneg_left
      (prod_le_prod (fun j _ => hb j) (fun j _ =>
        le_add_of_nonneg_right (div_nonneg (hd j) (by positivity))))
      (div_nonneg (hd i) (by positivity))) (prod_nonneg fun j _ => hb j)

/-- Increasing nonnegative functions of separate loads have a product moment
bounded by the product of their individual moments -/
theorem comparison (n : ℕ) (s : Finset I) (f : I → ℕ → ℝ)
    (hp : ∀ i m, 0 ≤ f i m) (hm : ∀ i, Monotone (f i)) :
    (𝔼 a : Fin n → I, ∏ i ∈ s, f i (load a i)) ≤
      ∏ i ∈ s, 𝔼 a : Fin n → I, f i (load a i) := by
  induction n generalizing f with
  | zero => simp [load, fiber]
  | succ n ih =>
    simp_rw [marginal]
    rw [split_draw]
    refine le_trans ?_ (ih (fun i => step i (f i))
      (fun i m => expect_nonneg fun _ _ => hp _ _)
      (fun i _ _ h => expect_le_expect fun _ _ => hm i (Nat.add_le_add_right h _)))
    apply expect_le_expect
    intro a _
    simp only [load_cons, step_eq]
    have h (x i : I) : f i (load a i + if x = i then 1 else 0) =
        f i (load a i) + if x = i then f i (load a i + 1) - f i (load a i) else 0 := by
      split <;> simp
    simp_rw [h]
    exact single_step s _ _ (fun i => hp i _) (fun i => sub_nonneg.mpr (hm i (Nat.le_succ _)))

/-- Exact binomial moments of the occupancy law -/
theorem moment (i : I) (n j : ℕ) :
    (𝔼 a : Fin n → I, ((load a i).choose j : ℝ)) =
      (n.choose j : ℝ) / (Fintype.card I : ℝ)^j := by
  induction n generalizing j with
  | zero =>
    cases j <;> simp [load, fiber]
  | succ n ih =>
    cases j with
    | zero => simp
    | succ j =>
      rw [marginal i (fun t => (t.choose (j+1) : ℝ))]
      have h (m : ℕ) : step i (fun t => (t.choose (j+1) : ℝ)) m =
          m.choose (j+1) + (m.choose j : ℝ) / Fintype.card I := by
        rw [step_eq, Nat.choose_succ_succ]
        push_cast
        ring
      simp_rw [h]
      rw [expect_add_distrib, ← expect_div, ih, ih, Nat.choose_succ_succ, pow_succ]
      push_cast
      ring

/-- Uniform sampling parameters for the R1 experiment -/
def p : ℕ := 2^40
def L : ℕ := 2^45
def T : ℕ := 2^13
def D : ℝ := 2^47
def c : ℝ := 2499/1000
abbrev Bin := Fin L
abbrev Assignment := Fin p → Bin
abbrev Row := Fin p → Fin T
abbrev Leaves := Fin 10 → Row

instance : NeZero L := ⟨by norm_num [L]⟩
instance : NeZero T := ⟨by norm_num [T]⟩

/-- Upper bound for the marginal tail at a fixed threshold -/
def b (j : ℕ) : ℝ := 1 / (32^j * j.factorial)

lemma b_nonneg (j : ℕ) : 0 ≤ b j := by unfold b; positivity

lemma moment_upper (i : Bin) (j : ℕ) :
    (𝔼 a : Assignment, ((load a i).choose j : ℝ)) ≤ b j := by
  rw [moment, Fintype.card_fin]
  refine (div_le_div_of_nonneg_right (Nat.choose_le_pow_div j p) (by positivity)).trans ?_
  have h : (L : ℝ) = 32 * (p : ℝ) := by norm_num [L, p]
  have hp : (p : ℝ) ≠ 0 := by norm_num [p]
  rw [h, mul_pow]
  unfold b
  field_simp
  ring_nf
  exact le_rfl

/-- Indicator of at least j draws in one instance -/
def hit (j m : ℕ) : ℝ := if j ≤ m then 1 else 0

lemma hit_nn (j m : ℕ) : 0 ≤ hit j m := by unfold hit; split <;> norm_num

lemma hit_mono (j : ℕ) : Monotone (hit j) := by
  intro x y h
  unfold hit
  split_ifs <;> norm_num
  all_goals omega

lemma marginal_tail (i : Bin) (j : ℕ) :
    (𝔼 a : Assignment, hit j (load a i)) ≤ b j := by
  refine le_trans (expect_le_expect ?_) (moment_upper i j)
  intro a _
  unfold hit
  split
  · rename_i h
    exact_mod_cast Nat.choose_pos h
  · positivity

lemma pair_tail (i k : Bin) (hne : i ≠ k) (j : ℕ) :
    (𝔼 a : Assignment, hit j (load a i) * hit j (load a k)) ≤ (b j)^2 := by
  have h := comparison p {i,k} (fun _ => hit j) (fun _ => hit_nn j) (fun _ => hit_mono j)
  simp only [prod_insert (notMem_singleton.mpr hne), prod_singleton] at h
  rw [sq]
  exact h.trans (mul_le_mul (marginal_tail i j) (marginal_tail k j)
    (expect_nonneg fun _ _ => hit_nn _ _) (b_nonneg _))

end Fors
