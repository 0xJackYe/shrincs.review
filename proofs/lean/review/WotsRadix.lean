import WotsCore
open Finset
namespace Frontier
/-- Extract a coefficient despite signed contributions. The entire lower tail
is strictly smaller than half a unit at the middle place. -/
theorem radix {ι : Type} (s : Finset ι) (w : ι → ℕ) (f : ι → ℤ)
    (hf : ∀ i, |f i| ≤ 1) (R : ℤ) (hr : 2 * (s.card : ℤ) + 2 ≤ R) :
    ((∑ i ∈ s, R ^ w i * f i) + R^240 / 2) / R^240 % R =
    (∑ i ∈ s with w i = 240, f i) % R := by
  have hp : 0 < R := by omega
  let lo := s.filter fun i => w i < 240
  let mid := s.filter fun i => w i = 240
  let hi := s.filter fun i => 240 < w i
  let a := ∑ i ∈ lo, R ^ w i * f i
  let b := ∑ i ∈ mid, f i
  let c := ∑ i ∈ hi, R ^ (w i - 241) * f i
  have split : (∑ i ∈ s, R ^ w i * f i) = a + R^240 * (b + R*c) := by
    simp only [a,b,c,lo,mid,hi, mul_add, mul_sum, sum_filter, ← sum_add_distrib]
    refine sum_congr rfl fun i _ => ?_
    rcases lt_trichotomy (w i) 240 with h|h|h
    · simp [h, h.ne, not_lt.mpr h.le]
    · simp [h]
    · simp only [ite_eq_right h.not_gt, ite_eq_right h.ne', ite_eq_left h, mul_zero, zero_add, ← mul_assoc,
        ← pow_succ, ← pow_add, show 240+1+(w i-241) = w i by omega]
  have low : 2 * |a| < R^240 := by
    have h1 : |a| ≤ (s.card : ℤ) * R^239 := calc
      _ ≤ ∑ i ∈ lo, |R ^ w i * f i| := abs_sum_le_sum_abs _ _
      _ ≤ ∑ _i ∈ lo, R^239 := by
        refine sum_le_sum fun i hi' => ?_
        rw [abs_mul, abs_of_pos (pow_pos hp _)]
        exact mul_le_of_le_one_right (pow_pos hp _).le (hf i) |>.trans
          (pow_le_pow_right₀ (by omega) (Nat.le_of_lt_succ (mem_filter.mp hi').2))
      _ ≤ _ := by
        rw [sum_const, nsmul_eq_mul]
        exact mul_le_mul_of_nonneg_right (Int.ofNat_le.mpr (card_filter_le _ _)) (pow_pos hp _).le
    have h2 := mul_lt_mul_of_pos_right (show 2*(s.card:ℤ) < R by omega) (pow_pos hp 239)
    rw [← pow_succ', mul_assoc] at h2
    exact lt_of_le_of_lt (by exact mul_le_mul_of_nonneg_left h1 (by decide)) h2
  have hneg := neg_le_abs a
  have hpos := le_abs_self a
  have hz : (a + R^240/2) / R^240 = 0 :=
    Int.ediv_eq_zero_of_lt (by omega) (by omega)
  rw [split, add_right_comm, Int.add_mul_ediv_left _ _ (pow_pos hp _).ne', hz, zero_add,
    Int.add_mul_emod_self_left]
end Frontier
