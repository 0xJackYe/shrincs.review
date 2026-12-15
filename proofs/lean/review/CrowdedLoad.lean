import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Algebra.Order.BigOperators.Expect
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Data.ZMod.Basic

open Finset Real
open scoped BigOperators
noncomputable section
namespace Crowded

def p : ℕ := 2^40
def L : ℕ := 2^45
def D : ℝ := 2^47
abbrev Tree := Fin L
instance : NeZero L := ⟨by norm_num [L]⟩
abbrev Draws := Fin p → Tree

def count {n : ℕ} (a : Fin n → Tree) (i : Tree) :=
  ∑ k, if a k = i then 1 else (0 : ℕ)

def mu (j : ℕ) : ℝ := L / (32^j * j.factorial)

theorem peel {n : ℕ} (f : (Fin (n+1) → Tree) → ℝ) :
    (𝔼 a, f a) = 𝔼 a : Fin n → Tree, 𝔼 x : Tree, f (Fin.cons x a) := by
  rw [expect_comm, ← expect_product' univ univ (fun x a => f (Fin.cons x a)), univ_product_univ]
  exact (Fintype.expect_equiv (Fin.consEquiv (fun _ : Fin (n+1) => Tree)) _ _ (fun _ => rfl)).symm

lemma advance {n : ℕ} (x : Tree) (a : Fin n → Tree) (i : Tree) :
    count (Fin.cons x a : Fin (n+1) → Tree) i =
    (if x = i then 1 else 0) + count a i := by
  simp only [count, Fin.sum_univ_succ, Fin.cons_zero, Fin.cons_succ]

/-- Occupancy probability generating function for arbitrary real arguments. -/
theorem occupancy (n : ℕ) (z : Tree → ℝ) :
    (𝔼 a : Fin n → Tree, ∏ i, z i ^ count a i) = (𝔼 i, z i)^n := by
  induction n with
  | zero => simp [count]
  | succ n ih =>
    rw [peel]
    have h (a : Fin n → Tree) (x : Tree) :
        (∏ i, z i ^ count (Fin.cons x a : Fin (n+1) → Tree) i) =
        z x * ∏ i, z i ^ count a i := by
      simp_rw [advance, pow_add, prod_mul_distrib]
      simp [ite_pow]
    simp_rw [h, ← expect_mul, ← mul_expect, ih, pow_succ']

/-- Binomial moments, by exposing just one additional draw. -/
theorem moment (i : Tree) (n j : ℕ) :
    (𝔼 a : Fin n → Tree, ((count a i).choose j : ℝ)) =
      (n.choose j : ℝ) / (L : ℝ)^j := by
  induction n generalizing j with
  | zero => cases j <;> simp [count]
  | succ n ih =>
    cases j with
    | zero => simp
    | succ j =>
      rw [peel]
      have aux (a : Fin n → Tree) :
          (𝔼 x : Tree, ((count (Fin.cons x a : Fin (n+1) → Tree) i).choose (j+1) : ℝ)) =
          ((count a i).choose (j+1) : ℝ) + ((count a i).choose j : ℝ) / L := by
        have h (x : Tree) :
            ((count (Fin.cons x a : Fin (n+1) → Tree) i).choose (j+1) : ℝ) =
            ((count a i).choose (j+1) : ℝ) +
            if x = i then ((count a i).choose j : ℝ) else 0 := by
          by_cases e : x = i <;> simp [advance, e, Nat.one_add, Nat.choose_succ_succ, add_comm]
        simp_rw [h]
        rw [expect_add_distrib, Fintype.expect_const, Fintype.expect_eq_sum_div_card]
        simp [Tree]
      simp_rw [aux]
      rw [expect_add_distrib, ← expect_div, ih, ih, Nat.choose_succ_succ, pow_succ]
      push_cast
      ring

def hit (j m : ℕ) : ℝ := if j ≤ m then 1 else 0

def events (j : ℕ) (a : Draws) : ℝ := ∑ i, hit j (count a i)
def crowded (j : ℕ) (a : Draws) := ∃ i, j ≤ count a i

open scoped Classical in
def ind (P : Prop) : ℝ := if P then 1 else 0

lemma ind_yes {P : Prop} (h : P) : ind P = 1 := if_pos h
lemma ind_no {P : Prop} (h : ¬P) : ind P = 0 := if_neg h
lemma ind_nn (P : Prop) : 0 ≤ ind P := by unfold ind; split <;> norm_num
lemma ind_le (P : Prop) : ind P ≤ 1 := by unfold ind; split <;> norm_num

def upper (j : ℕ) : ℝ := 1 / (32^j * j.factorial)
def lower (j : ℕ) : ℝ :=
  (((p+1-j : ℕ) : ℝ)^j / j.factorial) / (L:ℝ)^j - (j+1 : ℝ) * upper (j+1)

lemma moment_bound (i : Tree) (j : ℕ) :
    (𝔼 a : Draws, ((count a i).choose j : ℝ)) ≤ upper j := by
  rw [moment]
  refine (div_le_div_of_nonneg_right (Nat.choose_le_pow_div j p) (by positivity)).trans ?_
  have h : (L : ℝ) = 32 * (p : ℝ) := by norm_num [L,p]
  have hp : (p : ℝ) ≠ 0 := by norm_num [p]
  rw [h, mul_pow, upper]
  field_simp
  exact le_of_eq (by ring)

lemma hit_nn (j m : ℕ) : 0 ≤ hit j m := by unfold hit; split <;> norm_num

lemma hit_bound (i : Tree) (j : ℕ) :
    (𝔼 a : Draws, hit j (count a i)) ≤ upper j := by
  refine le_trans (expect_le_expect ?_) (moment_bound i j)
  intro a _
  unfold hit
  split
  · rename_i h
    exact_mod_cast Nat.choose_pos h
  · positivity

lemma at_least (i : Tree) (j : ℕ) :
    lower j ≤ 𝔼 a : Draws, ind (count a i = j) := by
  have sieve (m : ℕ) :
      (m.choose j : ℝ) - (j+1 : ℝ) * m.choose (j+1) ≤ ind (m = j) := by
    rcases lt_trichotomy m j with h|h|h
    · rw [Nat.choose_eq_zero_of_lt h, Nat.choose_eq_zero_of_lt (by omega)]
      simpa using ind_nn (m = j)
    · subst m
      simp [Nat.choose_eq_zero_of_lt (Nat.lt_succ_self j), ind_yes]
    · rw [ind_no h.ne', sub_nonpos]
      have hle : m.choose j ≤ (j+1) * m.choose (j+1) := calc
        _ ≤ m.choose j * (m-j) := Nat.le_mul_of_pos_right _ (by omega)
        _ = _ := by rw [← Nat.choose_succ_right_eq, mul_comm]
      exact_mod_cast hle
  refine le_trans ?_ (expect_le_expect fun a _ => sieve (count a i))
  rw [expect_sub_distrib, ← mul_expect, moment, lower]
  exact sub_le_sub (div_le_div_of_nonneg_right (Nat.pow_le_choose j p) (by positivity))
    (mul_le_mul_of_nonneg_left (moment_bound i (j+1)) (by positivity))

lemma events_upper (j : ℕ) : (𝔼 a, events j a) ≤ mu j := by
  unfold events
  rw [expect_sum_comm]
  refine (sum_le_sum fun i _ => hit_bound i j).trans ?_
  simp [Tree, upper, mu, div_eq_mul_inv]

lemma detects {a : Draws} {j : ℕ} (h : crowded j a) : 1 ≤ events j a := by
  obtain ⟨i, hi⟩ := h
  refine le_trans ?_ (single_le_sum (f := fun k => hit j (count a k))
    (fun _ _ => hit_nn _ _) (mem_univ i))
  simp [hit, hi]
end Crowded
