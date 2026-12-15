-- SPDX-License-Identifier: MIT
-- PRF-000022 / TASK-031021
import VarianceCertificate

/-!
# R4 intervals

The kernel checks both endpoints of each computed interval before
we use it in a ratio. Each enclosure below has width 10^(-30).
-/

open Finset
open scoped BigOperators
noncomputable section
namespace DrawVariance
namespace R4
open Enclosure Certificate

def Window (x : ℝ) (n : ℕ) : Prop :=
  (n:ℝ) < 10^30 * x ∧ 10^30 * x < (n:ℝ) + 1

def test (a : Term) (n : ℕ) : Prop :=
  (n:ℤ) * Q < 10^30 * a.bounds.lo ∧ 10^30 * a.bounds.hi < ((n:ℤ)+1) * Q

theorem lift_window (a : Term) (n : ℕ) (h : test a n) : Window a.value n := by
  have l : (n:ℝ) * Q < 10^30 * (a.bounds.lo : ℝ) := by exact_mod_cast h.1
  have u : 10^30 * (a.bounds.hi : ℝ) < ((n:ℝ)+1) * Q := by exact_mod_cast h.2
  have hp : (0:ℝ) ≤ 10^30 := by positivity
  have hl := l.trans_le (mul_le_mul_of_nonneg_left a.sound.1 hp)
  have hu := lt_of_le_of_lt (mul_le_mul_of_nonneg_left a.sound.2 hp) u
  rw [show (10:ℝ)^30 * (Q * a.value) = 10^30 * a.value * Q by ring] at hl hu
  exact ⟨lt_of_mul_lt_mul_right hl scale_pos.le, lt_of_mul_lt_mul_right hu scale_pos.le⟩

def varX : ℝ := total (2^40) (2^45) (2^13) 10 (2^47)
def residual : ℝ := B (2^40) (2^45) (2^13) 10 (2^47)
def order (r : ℕ) : ℝ := V (2^40) (2^45) (2^13) 10 (2^47) r

set_option maxHeartbeats 3000000 in
set_option maxRecDepth 4096 in
theorem variance_window : Window (varX) 155631851018187159191 := by
  unfold varX
  rw [← whole_eq (2^40) 45 13 10 47]
  apply lift_window
  unfold test
  decide +kernel


set_option maxHeartbeats 3000000 in
set_option maxRecDepth 4096 in
theorem residual_window : Window (residual) 71339750476521305 := by
  unfold residual
  rw [← repeat_eq (2^40) 45 13 10 47]
  apply lift_window
  unfold test
  decide +kernel


set_option maxHeartbeats 3000000 in
set_option maxRecDepth 4096 in
theorem second_window : Window (order 2) 8848312969019750632 := by
  unfold order
  rw [← part_eq (2^40) 45 13 10 47 2]
  apply lift_window
  unfold test
  decide +kernel


set_option maxHeartbeats 3000000 in
set_option maxRecDepth 4096 in
theorem third_window : Window (order 3) 63760738185249978183 := by
  unfold order
  rw [← part_eq (2^40) 45 13 10 47 3]
  apply lift_window
  unfold test
  decide +kernel


set_option maxHeartbeats 3000000 in
set_option maxRecDepth 4096 in
theorem fourth_window : Window (order 4) 68349665169306492107 := by
  unfold order
  rw [← part_eq (2^40) 45 13 10 47 4]
  apply lift_window
  unfold test
  decide +kernel

end R4

end DrawVariance
end
