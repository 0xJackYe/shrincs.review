-- SPDX-License-Identifier: MIT
-- PRF-000038 / TASK-030524
import HiddenFrame
import HiddenUpper

/-! Cyclic translates give the same marked fraction on every address and on every draw. -/

noncomputable section

open scoped ComplexConjugate
open Real
namespace HiddenCurve

variable {I W : Type} [Fintype I] [Fintype W]

variable {n : ℕ} [NeZero n]

theorem n_pos (n : ℕ) [NeZero n] : (0 : ℝ) < n := by
  exact_mod_cast Nat.pos_of_ne_zero (NeZero.ne n)

def uniform (n : ℕ) [NeZero n] : Law (Fin n) where
  mass _ := (n : ℝ)⁻¹
  pos _ := inv_nonneg.mpr (n_pos n).le
  total := by
    rw [Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul,
      mul_inv_cancel₀ (n_pos n).ne']

def density (s : Finset (Fin n)) := (s.card : ℝ) / n

def tilted (n : ℕ) (a : ℝ) : H (Option (Fin n))
  | none => (sin (a / 2) : ℂ)
  | some _ => ((cos (a / 2) / √(n : ℝ) : ℝ) : ℂ)

/-- The only part that can depend on the label. -/
def marks (s : Finset (Fin n)) (w : Fin n) : Option (Fin n) → Bool
  | none => false
  | some i => decide (w + i ∈ s)

/-- The signs before normalization by the common reference circuit. -/
def full (s : Finset (Fin n)) (w : Fin n) : Option (Fin n) → Bool
  | none => true
  | some i => decide (w + i ∈ s)

def axis (n : ℕ) : Option (Fin n) → Bool
  | none => true
  | some _ => false

theorem mask_rate (s : Finset (Fin n)) (i : Option (Fin n)) :
    avg (uniform n) (fun w => flag (marks s w i = true)) ≤ density s := by
  cases i with
  | none =>
    simp only [marks, avg_const]
    have : flag (false = true) = 0 := by simp [flag]
    rw [this]
    exact div_nonneg (Nat.cast_nonneg _) (n_pos n).le
  | some i =>
    have h : (∑ w, flag (marks s w (some i) = true)) = (s.card : ℝ) := by
      calc
        _ = ∑ k : Fin n, if k ∈ s then (1 : ℝ) else 0 := by
          apply Fintype.sum_equiv (Equiv.addRight i)
          intro w
          by_cases h : w + i ∈ s <;> simp [flag, marks, h]
        _ = _ := by rw [Finset.sum_boole]; simp
    change (∑ w, (n : ℝ)⁻¹ * flag (marks s w (some i) = true)) ≤ _
    rw [← Finset.mul_sum, h, density, div_eq_inv_mul]

omit [NeZero n] in
theorem full_turn (s : Finset (Fin n)) (w : Fin n) (e : H (Option (Fin n)))
    (he : sq e = 1) (x : H (Option (Fin n))) :
    turn e he (axis n) (diag (marks s w) x) = turn e he (full s w) x := by
  apply congrArg (mirror e he).run
  funext i
  cases i <;> simp [diag_apply, marks, full, axis, signAt]

private theorem amp_sq (a : ℝ) (n : ℕ) [NeZero n] :
    (cos (a/2) / √(n : ℝ)) ^ 2 = cos (a/2) ^ 2 / n := by
  rw [div_pow, Real.sq_sqrt (Nat.cast_nonneg _)]

theorem tilted_unit (n : ℕ) [NeZero n] (a : ℝ) : sq (tilted n a) = 1 := by
  rw [sq_sum, Fintype.sum_option]
  simp only [tilted, Complex.normSq_ofReal, Finset.sum_const, Finset.card_univ,
    Fintype.card_fin, nsmul_eq_mul, ← pow_two, amp_sq, mul_div_cancel₀ _ (n_pos n).ne']
  exact Real.sin_sq_add_cos_sq _

private theorem shifted_sum (s : Finset (Fin n)) (w : Fin n) :
    (∑ i : Fin n, signAt (decide (w + i ∈ s))) = (n : ℂ) - 2 * s.card := by
  have h : (∑ i : Fin n, if i ∈ s then (1 : ℂ) else 0) = (s.card : ℂ) := by
    rw [Finset.sum_boole]
    simp
  calc
    _ = ∑ i : Fin n, ((1 : ℂ) - 2 * (if i ∈ s then 1 else 0)) := by
      apply Fintype.sum_equiv (Equiv.addLeft w)
      intro i
      by_cases hi : w + i ∈ s <;> norm_num [hi, signAt]
    _ = _ := by
      rw [Finset.sum_sub_distrib, ← Finset.mul_sum, h, Finset.sum_const]
      simp

private theorem scalar (a : ℝ) (s : Finset (Fin n)) :
    -(sin (a/2) ^ 2) + (cos (a/2) / √(n : ℝ)) ^ 2 * (n - 2 * (s.card : ℝ)) =
      kernel a (density s) := by
  have h : cos a = 2 * cos (a/2) ^ 2 - 1 := by
    simpa only [mul_div_cancel₀ _ (show (2 : ℝ) ≠ 0 by norm_num)] using cos_two_mul (a/2)
  have g : sin (a/2) ^ 2 = 1 - cos (a/2) ^ 2 := by
    linarith [Real.sin_sq_add_cos_sq (a/2)]
  rw [kernel, h, g, amp_sq, density]
  have hn := (n_pos n).ne'
  field_simp
  ring

theorem tilted_ip (a : ℝ) (s : Finset (Fin n)) (w : Fin n) :
    ip (tilted n a) (diag (full s w) (tilted n a)) = (kernel a (density s) : ℂ) := by
  rw [ip, Fintype.sum_option]
  simp only [diag_apply, tilted, full, Complex.conj_ofReal]
  let x : ℂ := ((cos (a/2) / √(n : ℝ) : ℝ) : ℂ)
  have summ : (∑ i : Fin n, x * (signAt (decide (w+i ∈ s)) * x)) =
      x ^ 2 * (n - 2 * (s.card : ℂ)) := by
    rw [← shifted_sum s w, Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro i _
    ring
  rw [summ, ← scalar a s]
  dsimp only [x]
  push_cast
  norm_num [signAt]
  ring

theorem axis_ip (n : ℕ) [NeZero n] (a : ℝ) :
    ip (tilted n a) (diag (axis n) (tilted n a)) = (cos a : ℂ) := by
  let w : Fin n := ⟨0, Nat.pos_of_ne_zero (NeZero.ne n)⟩
  have h : axis n = full ∅ w := by
    funext i
    cases i <;> simp [axis, full]
  rw [h, tilted_ip]
  simp [density, kernel]

end HiddenCurve
