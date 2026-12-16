-- SPDX-License-Identifier: MIT
-- PRF-000038 / TASK-030524
import HiddenPath
import HiddenAngles

/-! The sharp upper estimate with a single shared label. -/

noncomputable section

open scoped ComplexConjugate
open Real
namespace HiddenCurve

variable {I W : Type} [Fintype I] [Fintype W]

def theta (p : ℝ) := arcsin (√p)

def angle (p : ℝ) (q : ℕ) := theta p / q

def kernel (a r : ℝ) := (1 - r) * cos a - r

def delta (a r : ℝ) := arccos (kernel a r)

def curve (p r : ℝ) (q : ℕ) :=
  sin (min (π / 2) (q * delta (angle p q) r)) ^ 2

theorem theta_nn (p : ℝ) : 0 ≤ theta p := arcsin_nonneg.mpr (sqrt_nonneg _)

theorem theta_le (p : ℝ) : theta p ≤ π / 2 := arcsin_le_pi_div_two _

theorem sin_theta {p : ℝ} (hp : p ∈ Set.Icc (0 : ℝ) 1) :
    sin (theta p) ^ 2 = p := by
  rw [theta, sin_arcsin (by linarith [sqrt_nonneg p]) (sqrt_le_one.mpr hp.2), sq_sqrt hp.1]

theorem angle_range (p : ℝ) {q : ℕ} (hq : 1 ≤ q) : angle p q ∈ Set.Icc (0 : ℝ) (π / 2) :=
  ⟨div_nonneg (theta_nn p) (Nat.cast_nonneg q),
    (div_le_self (theta_nn p) (by exact_mod_cast hq : 1 ≤ (q : ℝ))).trans (theta_le p)⟩

theorem angle_mul (p : ℝ) {q : ℕ} (hq : 1 ≤ q) : q * angle p q = theta p := by
  have h : (0 : ℝ) < q := by exact_mod_cast (show 0 < q from hq)
  rw [angle, mul_div_cancel₀ _ h.ne']

theorem cos_nn {a : ℝ} (ha : a ∈ Set.Icc (0 : ℝ) (π/2)) : 0 ≤ cos a :=
  cos_nonneg_of_mem_Icc ⟨by linarith [ha.1, pi_pos], ha.2⟩

theorem kernel_range {a r : ℝ} (ha : a ∈ Set.Icc (0 : ℝ) (π/2))
    (hr : r ∈ Set.Icc (0 : ℝ) 1) : kernel a r ∈ Set.Icc (-1 : ℝ) 1 := by
  unfold kernel
  constructor
  · linarith [mul_nonneg (sub_nonneg.mpr hr.2) (cos_nn ha), hr.2]
  · linarith [mul_le_mul_of_nonneg_left (cos_le_one a) (sub_nonneg.mpr hr.2), hr.1]

theorem cos_delta {a r : ℝ} (ha : a ∈ Set.Icc (0 : ℝ) (π/2))
    (hr : r ∈ Set.Icc (0 : ℝ) 1) : cos (delta a r) = kernel a r :=
  cos_arccos (kernel_range ha hr).1 (kernel_range ha hr).2

theorem le_delta {a r : ℝ} (ha : a ∈ Set.Icc (0 : ℝ) (π/2)) (hr : 0 ≤ r) :
    a ≤ delta a r := by
  have h : kernel a r ≤ cos a := by
    unfold kernel
    linarith [mul_nonneg hr (cos_nn ha)]
  exact (arccos_cos ha.1 (by linarith [ha.2, pi_pos])).symm.le.trans
    (arccos_le_arccos h)

variable {d : Law W} {r : ℝ}

theorem accumulate (m : Model I d r) {a : ℝ} {q : ℕ} (path : Path m a q)
    (ha : a ∈ Set.Icc (0 : ℝ) (π/2)) (hr : r ∈ Set.Icc (0 : ℝ) 1)
    (lim : q * delta a r ≤ π / 2) (j : ℕ) (hj : j ≤ q) :
    cos (j * delta a r) ≤ avg d (fun w => dot (m.state w j) (path.y j)) := by
  induction j with
  | zero =>
    simp only [Nat.cast_zero, zero_mul, cos_zero, Model.state, path.start, avg_const]
    exact m.unit.symm.le
  | succ j ih =>
    let s := m.slots j
    have hd : 0 ≤ delta a r := arccos_nonneg _
    have cap : j * delta a r + delta a r ≤ π / 2 := by
      have u := (mul_le_mul_of_nonneg_right (Nat.cast_le.mpr hj : (↑(j+1) : ℝ) ≤ q) hd).trans lim
      rwa [Nat.cast_add, Nat.cast_one, add_mul, one_mul] at u
    have u : cos (j * delta a r) ≤
        overlap d (fun w => s.gate w (m.state w j)) (fun w => s.gate w (path.y j)) := by
      simp only [overlap, U.dot_eq]
      exact ih (by omega)
    have v : cos (delta a r) ≤
        overlap d (fun w => s.gate w (path.y j)) (fun _ => path.y (j+1)) := by
      have e := s.compare (path.unit j) (path.unit (j+1))
      rw [path.edge] at e
      rw [cos_delta ha hr]
      exact e
    rw [Nat.cast_add, Nat.cast_one, add_mul, one_mul]
    exact triangle d
      (fun w => (s.gate w).sq_eq (m.state w j) |>.trans (m.norm w j))
      (fun w => (s.gate w).sq_eq (path.y j) |>.trans (path.unit j))
      (fun _ => path.unit (j+1)) (by positivity) hd cap u v

theorem upper {p : ℝ} {q : ℕ} (hq : 1 ≤ q) (hp : p ∈ Set.Icc (0 : ℝ) 1)
    (hr : r ∈ Set.Icc (0 : ℝ) 1) (m : Model I d r) (hb : m.base = p) :
    m.score q ≤ curve p r q := by
  have ha := angle_range p hq
  have hd : 0 ≤ delta (angle p q) r := arccos_nonneg _
  unfold curve
  rcases le_or_gt (π / 2) (q * delta (angle p q) r) with h|h
  · rw [min_eq_left h, sin_pi_div_two, one_pow]
    exact m.atMostOne q
  have ht : theta p < π/2 := by
    have ht := mul_le_mul_of_nonneg_left (le_delta ha hr.1) (Nat.cast_nonneg (α := ℝ) q)
    rw [angle_mul p hq] at ht
    exact ht.trans_lt h
  obtain ⟨path⟩ := pathExists m q (theta_nn p) ht (angle_mul p hq)
    (hb.trans (sin_theta hp).symm) hq
  have h1 := accumulate m path ha hr h.le q le_rfl
  have h2 := finishBound m (path.unit q) path.finish q
    (cos_nn ⟨mul_nonneg (Nat.cast_nonneg _) hd, h.le⟩) h1
  rw [min_eq_right h.le]
  linarith only [h2, Real.sin_sq_add_cos_sq (q * delta (angle p q) r)]

end HiddenCurve
