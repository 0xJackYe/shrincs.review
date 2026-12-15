-- SPDX-License-Identifier: MIT
-- PRF-000032 / TASK-045367
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Algebra.Order.BigOperators.Expect
import Mathlib.Data.Nat.Choose.Sum
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp

/-!
# The load of one instance

Condition on the first coin, then use the very same remaining coins
in either branch. This finite product law allows different parameters
and includes both deterministic coins. No choice of instance is sampled.
-/

open Finset
noncomputable section
namespace FixedMean

def Valid (ps : List ℝ) : Prop := ∀ p ∈ ps, 0 ≤ p ∧ p ≤ 1

theorem valid_cons {ps : List ℝ} {p : ℝ} :
    Valid (p :: ps) ↔ (0 ≤ p ∧ p ≤ 1) ∧ Valid ps :=
  List.forall_mem_cons

theorem mass_nonneg {ps : List ℝ} (h : Valid ps) : 0 ≤ ps.sum :=
  List.sum_nonneg (fun a ha => (h a ha).1)

def av : List ℝ → (ℕ → ℝ) → ℝ
  | [], f => f 0
  | p :: ps, f => (1 - p) * av ps f + p * av ps (fun j => f (j+1))

variable (ps : List ℝ)

theorem av_const (a : ℝ) : av ps (fun _ => a) = a := by
  induction ps with
  | nil => rfl
  | cons p ps ih => rw [av, ih]; ring

theorem av_add (f g : ℕ → ℝ) :
    av ps (fun j => f j + g j) = av ps f + av ps g := by
  induction ps generalizing f g with
  | nil => rfl
  | cons p ps ih =>
    rw [av, ih, ih (fun j => f (j+1)) (fun j => g (j+1)), av, av]
    ring

theorem av_sub (f g : ℕ → ℝ) :
    av ps (fun j => f j - g j) = av ps f - av ps g := by
  induction ps generalizing f g with
  | nil => rfl
  | cons p ps ih =>
    rw [av, ih, ih (fun j => f (j+1)) (fun j => g (j+1)), av, av]
    ring

theorem av_mul (a : ℝ) (f : ℕ → ℝ) :
    av ps (fun j => a * f j) = a * av ps f := by
  induction ps generalizing f with
  | nil => rfl
  | cons p ps ih =>
    rw [av, ih, ih (fun j => f (j+1)), av]
    ring

theorem av_sum (s : Finset ℕ) (f : ℕ → ℕ → ℝ) :
    av ps (fun j => ∑ k ∈ s, f k j) = ∑ k ∈ s, av ps (f k) := by
  induction s using Finset.induction_on with
  | empty => simp [av_const]
  | @insert a s ha ih =>
    simp only [sum_insert ha]
    rw [av_add, ih]

theorem mean : av ps (fun j => (j : ℝ)) = ps.sum := by
  induction ps with
  | nil => simp [av]
  | cons p ps ih =>
    rw [av, List.sum_cons]
    simp only [Nat.cast_add, Nat.cast_one]
    rw [av_add, av_const, ih]
    ring

theorem pgf (x : ℝ) :
    av ps (fun j => x^j) = (ps.map (fun a => 1-a + a*x)).prod := by
  induction ps with
  | nil => simp [av]
  | cons p ps ih =>
    rw [av, List.map_cons, List.prod_cons]
    simp only [pow_succ']
    rw [av_mul, ih]
    ring

theorem av_mono {l : List ℝ} (h : Valid l) {f g : ℕ → ℝ} (hfg : ∀ j, f j ≤ g j) :
    av l f ≤ av l g := by
  induction l generalizing f g with
  | nil => exact hfg 0
  | cons p ps ih =>
    obtain ⟨⟨hp, hp'⟩, hs⟩ := valid_cons.mp h
    rw [av, av]
    exact add_le_add (mul_le_mul_of_nonneg_left (ih hs hfg) (sub_nonneg.mpr hp'))
      (mul_le_mul_of_nonneg_left (ih hs (fun j => hfg (j+1))) hp)

theorem av_perm {u v : List ℝ} (h : u.Perm v) (f : ℕ → ℝ) : av u f = av v f := by
  induction h generalizing f with
  | nil => rfl
  | cons p _ ih => rw [av, av, ih, ih]
  | swap a b l =>
    simp only [av]
    ring
  | trans _ _ ih jh => exact (ih f).trans (jh f)

end FixedMean
