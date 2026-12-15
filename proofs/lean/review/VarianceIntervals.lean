-- SPDX-License-Identifier: MIT
-- PRF-000022 / TASK-031021
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Algebra.Order.BigOperators.Expect
import Mathlib.Data.Nat.Choose.Sum
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp

/-!
# Certified outward rounding for finite real expressions

An endpoint is an integer in units of 2^(-640). Multiplication takes
the extrema of the four corners and rounds outwards, including for
negative inputs. The power operation needs only one step per bit.
-/

open Finset
open scoped BigOperators
noncomputable section
namespace DrawVariance
namespace Enclosure

def Q : ℤ := 2^640

lemma Q_pos : (0 : ℤ) < Q := by unfold Q; positivity
lemma scale_pos : (0 : ℝ) < Q := by exact_mod_cast Q_pos

structure Box where
  lo : ℤ
  hi : ℤ

def Covers (b : Box) (x : ℝ) : Prop := b.lo ≤ (Q : ℝ) * x ∧ (Q : ℝ) * x ≤ b.hi

namespace Box

def num (n : ℕ) : Box := ⟨Q * n, Q * n⟩

def inv2 (e : ℕ) : Box :=
  let d : ℤ := 2^e
  ⟨Q / d, Q / d + 1⟩

def add (a b : Box) : Box := ⟨a.lo + b.lo, a.hi + b.hi⟩

def neg (a : Box) : Box := ⟨-a.hi, -a.lo⟩

def mul (a b : Box) : Box :=
  let w := a.lo * b.lo
  let x := a.lo * b.hi
  let y := a.hi * b.lo
  let z := a.hi * b.hi
  ⟨min (min w x) (min y z) / Q, max (max w x) (max y z) / Q + 1⟩

def ladder (a : Box) : ℕ → ℕ → Box
  | 0, _ => num 1
  | m+1, n =>
    let b := ladder a m (n/2)
    let c := mul b b
    if n % 2 = 0 then c else mul a c

def power (a : Box) (n : ℕ) := ladder a (n.log2+1) n

end Box

namespace Covers

theorem num (n : ℕ) : Covers (Box.num n) n := by
  simp [Covers, Box.num]

theorem inv2 (e : ℕ) : Covers (Box.inv2 e) (1 / (2:ℝ)^e) := by
  have hp : (0 : ℤ) < 2^e := by positivity
  have hl := Int.ediv_mul_le Q hp.ne'
  have hu := Int.lt_ediv_add_one_mul_self Q hp
  have hd : (0:ℝ) < 2^e := by positivity
  unfold Covers Box.inv2
  dsimp only
  rw [← mul_div_assoc, mul_one, le_div_iff₀ hd, div_le_iff₀ hd]
  exact ⟨by exact_mod_cast hl, by exact_mod_cast hu.le⟩

variable {a b : Box} {x y : ℝ}

theorem add (ax : Covers a x) (by' : Covers b y) : Covers (a.add b) (x + y) := by
  simp only [Covers, Box.add, Int.cast_add, mul_add]
  exact ⟨add_le_add ax.1 by'.1, add_le_add ax.2 by'.2⟩

theorem neg (ax : Covers a x) : Covers a.neg (-x) := by
  simp only [Covers, Box.neg, Int.cast_neg, mul_neg]
  exact ⟨neg_le_neg ax.2, neg_le_neg ax.1⟩

private lemma segment {p q r s t u : ℝ} (hr : p ≤ r) (hs : r ≤ q)
    (hp : s ≤ p * u ∧ p * u ≤ t) (hq : s ≤ q * u ∧ q * u ≤ t) :
    s ≤ r * u ∧ r * u ≤ t := by
  rcases le_total 0 u with hu | hu
  · exact ⟨hp.1.trans (mul_le_mul_of_nonneg_right hr hu),
      (mul_le_mul_of_nonneg_right hs hu).trans hq.2⟩
  · exact ⟨hq.1.trans (mul_le_mul_of_nonpos_right hs hu),
      (mul_le_mul_of_nonpos_right hr hu).trans hp.2⟩

private lemma corners {p q r s t u : ℝ} (hp : p ≤ r) (hq : r ≤ q)
    (hs : s ≤ u) (ht : u ≤ t) :
    min (min (p*s) (p*t)) (min (q*s) (q*t)) ≤ r*u ∧
    r*u ≤ max (max (p*s) (p*t)) (max (q*s) (q*t)) := by
  apply segment hp hq
  · rw [mul_comm p u]
    apply segment hs ht
    · rw [mul_comm s p]
      exact ⟨(min_le_left _ _).trans (min_le_left _ _),
        (le_max_left _ _).trans (le_max_left _ _)⟩
    · rw [mul_comm t p]
      exact ⟨(min_le_left _ _).trans (min_le_right _ _),
        (le_max_right _ _).trans (le_max_left _ _)⟩
  · rw [mul_comm q u]
    apply segment hs ht
    · rw [mul_comm s q]
      exact ⟨(min_le_right _ _).trans (min_le_left _ _),
        (le_max_left _ _).trans (le_max_right _ _)⟩
    · rw [mul_comm t q]
      exact ⟨(min_le_right _ _).trans (min_le_right _ _),
        (le_max_right _ _).trans (le_max_right _ _)⟩

private lemma rounded {s t : ℤ} {z : ℝ}
    (hl : (s : ℝ) ≤ (Q:ℝ) * z) (hu : (Q:ℝ) * z ≤ (t : ℝ)) :
    ((s / Q : ℤ) : ℝ) ≤ z ∧ z ≤ ((t / Q + 1 : ℤ) : ℝ) := by
  have hs : ((s / Q : ℤ) : ℝ) * Q ≤ (s : ℝ) := by
    exact_mod_cast Int.ediv_mul_le s Q_pos.ne'
  have ht : (t : ℝ) ≤ ((t / Q + 1 : ℤ) : ℝ) * Q := by
    exact_mod_cast (Int.lt_ediv_add_one_mul_self t Q_pos).le
  rw [mul_comm (Q:ℝ)] at hl hu
  exact ⟨le_of_mul_le_mul_right (hs.trans hl) scale_pos,
    le_of_mul_le_mul_right (hu.trans ht) scale_pos⟩

theorem mul (ax : Covers a x) (by' : Covers b y) : Covers (a.mul b) (x*y) := by
  have h := corners ax.1 ax.2 by'.1 by'.2
  rw [show (Q:ℝ)*x*((Q:ℝ)*y) = (Q:ℝ)*((Q:ℝ)*(x*y)) by ring] at h
  simp only [Covers, Box.mul]
  apply rounded <;> simp only [Int.cast_min, Int.cast_max, Int.cast_mul]
  · exact h.1
  · exact h.2

theorem ladder (ax : Covers a x) (m n : ℕ) (hn : n < 2^m) :
    Covers (a.ladder m n) (x^n) := by
  induction m generalizing n with
  | zero =>
    have h : n = 0 := by simp at hn; exact hn
    simpa only [h, pow_zero, Box.ladder, Nat.cast_one] using num 1
  | succ m ih =>
    have hq : n/2 < 2^m := (Nat.div_lt_iff_lt_mul (by decide : 0 < 2)).mpr
      (by simpa only [pow_succ] using hn)
    have h := ih _ hq
    simp only [Box.ladder]
    split
    · rename_i he
      rw [show x^n = x^(n/2) * x^(n/2) by rw [← pow_add]; congr 1; omega]
      exact h.mul h
    · rename_i he
      rw [show x^n = x * (x^(n/2) * x^(n/2)) by
        rw [← pow_add, ← pow_succ']; congr 1; omega]
      exact ax.mul (h.mul h)

theorem power (ax : Covers a x) (n : ℕ) : Covers (a.power n) (x^n) :=
  ax.ladder _ n Nat.lt_log2_self

end Covers

/-- A finite expression with a real interpretation and an interval
    evaluation. Only one operation constructs a rational literal. -/
inductive Term where
  | num (n : ℕ)
  | inv2 (e : ℕ)
  | add (a b : Term)
  | neg (a : Term)
  | mul (a b : Term)
  | power (a : Term) (n : ℕ)

namespace Term

instance : Add Term := ⟨add⟩
instance : Mul Term := ⟨mul⟩
instance : Neg Term := ⟨neg⟩
instance : Sub Term := ⟨fun a b => add a (neg b)⟩
instance : Pow Term ℕ := ⟨power⟩
instance (n : ℕ) : OfNat Term n := ⟨num n⟩

def value : Term → ℝ
  | .num n => n
  | .inv2 e => 1 / (2:ℝ)^e
  | .add a b => value a + value b
  | .neg a => -value a
  | .mul a b => value a * value b
  | .power a n => value a ^ n

def bounds : Term → Box
  | .num n => Box.num n
  | .inv2 e => Box.inv2 e
  | .add a b => Box.add (bounds a) (bounds b)
  | .neg a => Box.neg (bounds a)
  | .mul a b => Box.mul (bounds a) (bounds b)
  | .power a n => Box.power (bounds a) n

theorem sound (a : Term) : Covers a.bounds a.value := by
  induction a with
  | num n => exact Covers.num n
  | inv2 e => exact Covers.inv2 e
  | add _ _ x y => exact x.add y
  | neg _ x => exact x.neg
  | mul _ _ x y => exact x.mul y
  | power _ n x => exact x.power n

def series (f : ℕ → Term) : ℕ → Term
  | 0 => num 0
  | n+1 => series f n + f n

theorem value_num (n : ℕ) : (num n).value = n := rfl
theorem value_inv2 (e : ℕ) : (inv2 e).value = 1 / (2:ℝ)^e := rfl
theorem value_one : value 1 = 1 := by show ((1:ℕ):ℝ) = 1; exact Nat.cast_one
theorem value_two : value 2 = 2 := by show ((2:ℕ):ℝ) = 2; norm_num
theorem value_add (a b : Term) : value (a+b) = a.value + b.value := rfl
theorem value_neg (a : Term) : value (-a) = -a.value := rfl
theorem value_sub (a b : Term) : value (a-b) = a.value - b.value := (sub_eq_add_neg _ _).symm
theorem value_mul (a b : Term) : value (a*b) = a.value * b.value := rfl
theorem value_pow (a : Term) (n : ℕ) : value (a^n) = a.value ^ n := rfl
theorem value_series (f : ℕ → Term) (n : ℕ) :
    value (series f n) = ∑ j ∈ range n, (f j).value := by
  induction n with
  | zero => simp only [series, value_num, Nat.cast_zero, range_zero, sum_empty]
  | succ n ih => rw [series, value_add, ih, sum_range_succ]

def choose (n r : ℕ) := num (n.descFactorial r / r.factorial)

theorem value_choose (n r : ℕ) : value (choose n r) = (n.choose r : ℝ) := by
  rw [choose, value_num, Nat.choose_eq_descFactorial_div_factorial]

end Term

end Enclosure

end DrawVariance
end
