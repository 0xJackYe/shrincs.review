-- SPDX-License-Identifier: MIT
-- PRF-000032 / TASK-045367
import MeanSeries
import VarianceIntervals

/-!
# Kernel check of the two endpoint expectations

PRF-000022 supplies the enclosure operations at 640 fractional bits.
Evaluate the finite sum with signed coefficients and binary powers.
The integer checks enclose the endpoints separately before division.
-/

open Finset
noncomputable section
namespace FixedMean

open DrawVariance.Enclosure
open DrawVariance.Enclosure.Term

def expression (e : ℕ) : Term :=
  let p := inv2 (5+e)
  let q := 1 - inv2 13
  series (fun k => (-1 : Term)^k * choose 10 k *
    (1 - p + p * q^k)^(2^e:ℕ)) 11

theorem expr_correct (e : ℕ) : (expression e).value = G (2^e) := by
  rw [closed_form]
  unfold expression
  rw [value_series]
  have hw : weight (2^e) = 1/(2:ℝ)^(5+e) := by
    simp only [weight, Nat.cast_pow, Nat.cast_ofNat, pow_add]
    norm_num
  apply sum_congr rfl
  intro k _
  simp only [value_add, value_pow, value_mul, value_sub, value_neg, value_inv2, value_choose,
    value_one, binPG, coeff, hw, miss]
  norm_num

def Encloses (e c : ℕ) : Prop :=
  (c:ℤ) * Q < 10^70 * (expression e).bounds.lo ∧
  10^70 * (expression e).bounds.hi < ((c:ℤ)+1) * Q

theorem checked {e c : ℕ} (h : Encloses e c) :
    (c:ℝ) < 10^70 * G (2^e) ∧ 10^70 * G (2^e) < (c:ℝ)+1 := by
  have lo : (c:ℝ) * Q < 10^70 * ((expression e).bounds.lo:ℝ) := by exact_mod_cast h.1
  have hi : 10^70 * ((expression e).bounds.hi:ℝ) < ((c:ℝ)+1) * Q := by exact_mod_cast h.2
  have hs := (expression e).sound
  rw [expr_correct] at hs
  have hn : (0:ℝ) ≤ 10^70 := by positivity
  have l := lo.trans_le (mul_le_mul_of_nonneg_left hs.1 hn)
  have u := lt_of_le_of_lt (mul_le_mul_of_nonneg_left hs.2 hn) hi
  rw [show (10:ℝ)^70 * (Q * G (2^e)) = 10^70 * G (2^e) * Q by ring] at l u
  exact ⟨lt_of_mul_lt_mul_right l scale_pos.le, lt_of_mul_lt_mul_right u scale_pos.le⟩

set_option maxRecDepth 4096 in
set_option maxHeartbeats 1200000 in
theorem big : Encloses 40 6230748874885931218140530543083 := by
  unfold Encloses
  decide +kernel

set_option maxRecDepth 4096 in
set_option maxHeartbeats 1200000 in
theorem small : Encloses 31 6230748869560904484170130869482 := by
  unfold Encloses
  decide +kernel

def relative : ℝ := (G (2^40) - G (2^31)) / G (2^40)

theorem relative_check :
    854/10^12 < relative ∧ relative < 855/10^12 := by
  obtain ⟨h₁, h₂⟩ := checked big
  obtain ⟨l₁, l₂⟩ := checked small
  simp only [Nat.cast_ofNat] at h₁ h₂ l₁ l₂
  have hp : 0 < G (2^40) := by linarith only [h₁]
  rw [relative, lt_div_iff₀ hp, div_lt_iff₀ hp]
  constructor <;> field_simp <;> linarith only [h₁, h₂, l₁, l₂]

end FixedMean
