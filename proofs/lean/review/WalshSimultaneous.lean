import Mathlib.Analysis.CStarAlgebra.Matrix
import Mathlib.Tactic

/-!
# Simultaneous Walsh characters on one XOR value register

The main theorem is `Walsh.simultaneous`. The matrix norm throughout comes from
the Euclidean norm. `valid_iff` identifies the domain and `xor_basis` identifies
the oracle action. The gap argument sums local phase errors over all starting
points, so no submatrix of the original unitary needs to be unitary.
-/

open Finset Matrix ComplexConjugate
open scoped Matrix.Norms.L2Operator
noncomputable section
namespace Walsh

abbrev G (d : ℕ) := Fin d → ZMod 2
abbrev Mat (d : ℕ) := Matrix (G d) (G d) ℂ
variable {d : ℕ}

def N (d : ℕ) : ℝ := Fintype.card (G d)

theorem size (d : ℕ) : N d = 2 ^ d := by
  simp [N, G, ZMod.card]

theorem pos (d : ℕ) : 0 < N d := by rw [size]; positivity

@[simp] theorem twice (x : G d) : x + x = 0 := by
  funext i
  exact (show ∀ t : ZMod 2, t + t = 0 by decide) (x i)

@[simp] theorem cancel (x y : G d) : x + y + y = x := by
  rw [add_assoc, twice, add_zero]

@[simp] theorem zero_iff (x y : G d) : x + y = 0 ↔ x = y := by
  constructor
  · intro h
    simpa using congrArg (· + y) h
  · rintro rfl
    exact twice _

def dot (a i : G d) : ZMod 2 := ∑ k, a k * i k

def χ (a i : G d) : ℝ := if dot a i = 0 then 1 else -1

theorem sign_cases (a i : G d) : χ a i = 1 ∨ χ a i = -1 := by
  unfold χ
  split <;> simp

@[simp] theorem abs_sign (a i : G d) : |χ a i| = 1 := by
  rcases sign_cases a i with h | h <;> simp [h]

theorem symm (a i : G d) : χ a i = χ i a := by simp [χ, dot, mul_comm]

@[simp] theorem sign_zero (a : G d) : χ a 0 = 1 := by simp [χ, dot]
@[simp] theorem zero_sign (i : G d) : χ 0 i = 1 := by rw [symm, sign_zero]

theorem sign_add (a i j : G d) : χ a (i + j) = χ a i * χ a j := by
  have e : dot a (i+j) = dot a i + dot a j := by simp [dot, mul_add, sum_add_distrib]
  unfold χ
  rw [e]
  generalize dot a i = x
  generalize dot a j = y
  fin_cases x <;> fin_cases y <;> norm_num
  decide

theorem sum_sign (i : G d) : ∑ a, χ a i = if i = 0 then N d else 0 := by
  split
  · rename_i h
    simp [h, N]
  · rename_i h
    obtain ⟨k,hk⟩ := Function.ne_iff.mp h
    let b : G d := Pi.single k 1
    have hb : χ i b = -1 := by
      change i k ≠ 0 at hk
      simp [χ, dot, b, Pi.single_apply, hk]
    have eq := Equiv.sum_comp (Equiv.addRight b) (fun a => χ a i)
    simp only [Equiv.coe_addRight, symm _ i, sign_add, hb, mul_neg_one, sum_neg_distrib] at eq
    simp_rw [symm _ i]
    linarith

def Z (a : G d) : Mat d := diagonal (fun i => (χ a i : ℂ))

def comm (V : Mat d) (a : G d) : Mat d := Z a * V - V * Z a

theorem comm_entry (V : Mat d) (a i j : G d) :
    comm V a i j = ((χ a i - χ a j : ℝ) : ℂ) * V i j := by
  simp [comm, Z, diagonal_mul, mul_diagonal]
  ring

def Valid (V : Mat d) : Prop :=
  Vᴴ * V = 1 ∧ ∀ i, V i 0 = ((Real.sqrt (N d) : ℂ))⁻¹

theorem valid_iff (V : Mat d) :
    Valid V ↔ V ∈ Matrix.unitaryGroup (G d) ℂ ∧
      V *ᵥ Pi.single 0 1 = fun _ => ((Real.sqrt (N d) : ℂ))⁻¹ := by
  rw [Valid, Matrix.mem_unitaryGroup_iff', Matrix.star_eq_conjTranspose,
    Matrix.mulVec_single_one]
  exact and_congr Iff.rfl funext_iff.symm

theorem scale (d : ℕ) : N d * ‖((Real.sqrt (N d) : ℂ))⁻¹‖ ^ 2 = 1 := by
  rw [norm_inv, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg (Real.sqrt_nonneg _),
    inv_pow, Real.sq_sqrt (pos d).le, mul_inv_cancel₀ (pos d).ne']

theorem Valid.flat {V : Mat d} (h : Valid V) (i : G d) :
    N d * ‖V i 0‖ ^ 2 = 1 := by rw [h.2, scale]

theorem gram {V : Mat d} (h : Vᴴ * V = 1) (j k : G d) :
    ∑ i, conj (V i j) * V i k = if j = k then 1 else 0 := by
  simpa [mul_apply, one_apply] using congrArg (fun M : Mat d => M j k) h

theorem cols {V : Mat d} (h : Vᴴ * V = 1) (j : G d) : ∑ i, ‖V i j‖ ^ 2 = 1 := by
  have e := congrArg Complex.re (gram h j j)
  simpa [Complex.re_sum, mul_comm (conj _), Complex.mul_conj, Complex.sq_norm] using e

theorem Valid.rows {V : Mat d} (h : Valid V) (i : G d) : ∑ j, ‖V i j‖ ^ 2 = 1 := by
  have e : Vᴴᴴ * Vᴴ = 1 := by rw [conjTranspose_conjTranspose, Matrix.mul_eq_one_comm]; exact h.1
  simpa using cols e i

theorem test (A : Mat d) (x : G d → ℂ) :
    ∑ i, ‖(A *ᵥ x) i‖ ^ 2 ≤ ‖A‖ ^ 2 * ∑ i, ‖x i‖ ^ 2 := by
  have h := A.l2_opNorm_mulVec ((EuclideanSpace.equiv _ ℂ).symm x)
  have e := pow_le_pow_left₀ (norm_nonneg _) h 2
  rw [mul_pow, EuclideanSpace.norm_sq_eq, EuclideanSpace.norm_sq_eq] at e
  exact e

theorem individual {V : Mat d} (hv : Valid V) {a : G d} (ha : a ≠ 0) :
    2 ≤ ‖comm V a‖ ^ 2 := by
  have h := test (comm V a) (Pi.single 0 1)
  have hs : (∑ i, χ a i) = 0 := by simp_rw [symm a]; rw [sum_sign, if_neg ha]
  have e (i : G d) : N d * ‖comm V a i 0‖ ^ 2 = 2 - 2 * χ a i := by
    rw [comm_entry, norm_mul, mul_pow, mul_left_comm, hv.flat, mul_one,
      Complex.norm_real, Real.norm_eq_abs, sq_abs, sign_zero]
    rcases sign_cases a i with hi | hi <;> norm_num [hi]
  have h' := mul_le_mul_of_nonneg_left h (pos d).le
  simp only [mulVec_single_one, col_apply] at h'
  rw [mul_sum] at h'
  simp_rw [e] at h'
  simp [sum_sub_distrib, ← mul_sum, hs, Pi.single_apply, apply_ite, N] at h'
  exact h'

/-! Bounds on two columns from tests supported on those columns. -/

variable {V : Mat d}

def δ (d : ℕ) := 1 / (2048 * N d)

theorem budget (d : ℕ) : N d * δ d = 1/2048 := by
  unfold δ
  have hn := pos d
  field_simp

def Tight (V : Mat d) := ∀ a : G d, a ≠ 0 → ‖comm V a‖ ^ 2 ≤ 2 + 2 * δ d

/-- Shifted diagonal with the trivial character contribution removed -/
def D (V : Mat d) (a j : G d) : ℝ :=
  (∑ i, χ a (i+j) * ‖V i j‖ ^ 2) + δ d - if a = 0 then 1 else 0

/-- Total diagonal slack for a column, in units of the uniform entry probability -/
def X (V : Mat d) (j : G d) := ∑ a, D V a j

theorem D_zero (hv : Valid V) (j : G d) : D V 0 j = δ d := by
  simp [D, cols hv.1]

theorem sign_sq (a i j : G d) : (χ a i - χ a j) ^ 2 = 2 - 2 * χ a (i+j) := by
  rw [sign_add]
  rcases sign_cases a i with h|h <;> rcases sign_cases a j with k|k <;> norm_num [h,k]

theorem energy (ht : Tight V) {a : G d} (ha : a ≠ 0) (j : G d)
    (x : G d → ℂ) (f : G d → ℂ)
    (he : ∀ i, (comm V a *ᵥ x) i = ((χ a i - χ a j : ℝ) : ℂ) * f i)
    (hn : ∑ i, ‖f i‖ ^ 2 = ∑ i, ‖x i‖ ^ 2) :
    0 ≤ (∑ i, χ a (i+j) * ‖f i‖ ^ 2) + δ d * ∑ i, ‖x i‖ ^ 2 := by
  have h := (test (comm V a) x).trans (mul_le_mul_of_nonneg_right (ht _ ha)
    (sum_nonneg (fun _ _ => sq_nonneg _)))
  simp_rw [he, norm_mul, mul_pow, Complex.norm_real, Real.norm_eq_abs, sq_abs, sign_sq,
    sub_mul, mul_assoc, sum_sub_distrib, ← mul_sum] at h
  rw [hn] at h
  linarith

theorem D_nn (hv : Valid V) (ht : Tight V) (a j : G d) : 0 ≤ D V a j := by
  by_cases ha : a = 0
  · rw [ha, D_zero hv]
    have := pos d
    unfold δ
    positivity
  have h := energy ht ha j (Pi.single j 1) (fun i => V i j)
    (by simp [comm_entry]) (by simp [cols hv.1, Pi.single_apply, apply_ite])
  simpa [D, ha, Pi.single_apply, apply_ite] using h

theorem X_nn (hv : Valid V) (ht : Tight V) (j : G d) : 0 ≤ X V j :=
  sum_nonneg fun _ _ => D_nn hv ht _ _

theorem shifted (f : G d → ℝ) (i j : G d) :
    ∑ a, χ a (i+j) * (∑ r, χ a (r+j) * f r) = N d * f i := by
  have e (r : G d) : i+j+(r+j) = i+r := by
    rw [add_add_add_comm, twice, add_zero]
  simp_rw [mul_sum, ← mul_assoc, ← sign_add, e]
  rw [sum_comm]
  simp_rw [← sum_mul, sum_sign]
  simp [ite_mul]

theorem recover (V : Mat d) (i j : G d) :
    ∑ a, χ a (i+j) * D V a j =
      N d * ‖V i j‖ ^ 2 + (if i = j then 1/2048 else 0) - 1 := by
  simp only [D, mul_sub, mul_add, sum_sub_distrib, sum_add_distrib]
  rw [shifted (fun r => ‖V r j‖ ^ 2), ← sum_mul, sum_sign]
  simp [ite_mul, mul_ite, budget]

theorem X_eq (V : Mat d) (j : G d) :
    X V j = N d * ‖V j j‖ ^ 2 + 1/2048 - 1 := by
  simpa [X] using recover V j j

theorem flat_error (hv : Valid V) (ht : Tight V) (i j : G d) :
    |N d * ‖V i j‖ ^ 2 - 1| ≤ X V j + 1/2048 := by
  have h : |∑ a, χ a (i+j) * D V a j| ≤ X V j := by
    refine (abs_sum_le_sum_abs _ _).trans ?_
    apply sum_le_sum
    intro a _
    rw [abs_mul, abs_sign, one_mul, abs_of_nonneg (D_nn hv ht a j)]
  rw [recover] at h
  split at h <;> rw [abs_le] at h ⊢ <;> constructor <;> linarith

def cross (V : Mat d) (j k i : G d) := V i j * conj (V i k)

def T (V : Mat d) (a j k : G d) (z : ℂ) :=
  ∑ i, χ a (i+j) * (z * cross V j k i).re

theorem expand (V : Mat d) (j k i : G d) (z : ℂ) :
    ‖V i j * z + V i k‖ ^ 2 =
    ‖V i j‖ ^ 2 * ‖z‖ ^ 2 + ‖V i k‖ ^ 2 + 2 * (z * cross V j k i).re := by
  rw [Complex.sq_norm, Complex.normSq_add, ← Complex.sq_norm, norm_mul, mul_pow,
    ← Complex.sq_norm, mul_comm (V i j), mul_assoc]
  rfl

theorem orthogonal (hv : Valid V) {j k : G d} (hjk : j ≠ k) (z : ℂ) :
    ∑ i, (z * cross V j k i).re = 0 := by
  rw [← Complex.re_sum, ← mul_sum]
  simp_rw [cross, mul_comm (V _ j)]
  rw [gram hv.1, if_neg hjk.symm, mul_zero, Complex.zero_re]

theorem pair_norm (hv : Valid V) {j k : G d} (hjk : j ≠ k) (z : ℂ) :
    ∑ i, ‖V i j * z + V i k‖ ^ 2 = ‖z‖ ^ 2 + 1 := by
  have h := orthogonal hv hjk z
  simp_rw [expand, sum_add_distrib, ← sum_mul, ← mul_sum, cols hv.1, h]
  ring

theorem pair_energy (hv : Valid V) (ht : Tight V) {j k : G d} (hjk : j ≠ k)
    (a : G d) (he : χ a j = χ a k) (z : ℂ) :
    0 ≤ D V a j * ‖z‖ ^ 2 + D V a k + 2 * T V a j k z := by
  by_cases ha : a = 0
  · have h : T V 0 j k z = 0 := by
      simpa only [T, zero_sign, one_mul] using orthogonal hv hjk z
    rw [ha, h, D_zero hv, D_zero hv]
    have := pos d
    unfold δ
    positivity
  let x : G d → ℂ := Pi.single j z + Pi.single k 1
  have hx : ∑ i, ‖x i‖ ^ 2 = ‖z‖ ^ 2 + 1 := by
    have e (i : G d) : ‖x i‖ ^ 2 =
        (if i = j then ‖z‖ ^ 2 else 0) + (if i = k then 1 else 0) := by
      by_cases h : i = j
      · simp [x, h, hjk]
      · simp [x, h, Pi.single_apply, apply_ite]
    simp [e, sum_add_distrib]
  have h := energy ht ha j x (fun i => V i j * z + V i k)
    (by
      intro i
      simp [x, mulVec_add, mulVec_single, comm_entry, he]
      ring) (by rw [pair_norm hv hjk, hx])
  rw [hx] at h
  have e (i : G d) : χ a (i+k) = χ a (i+j) := by rw [sign_add, sign_add, he]
  simp only [D, if_neg ha, sub_zero, T, e]
  simp_rw [expand, mul_add, ← mul_assoc (χ a _) (‖_‖ ^ 2), mul_left_comm (χ a _) 2,
    sum_add_distrib, ← sum_mul, ← mul_sum] at h
  linarith

/-- The sum of two signs removes precisely the frequencies where the pair test is invalid -/
theorem weighted (hv : Valid V) (ht : Tight V) {j k : G d} (hjk : j ≠ k)
    (a i : G d) (z : ℂ) :
    (χ a (i+j) + χ a (i+k)) * T V a j k z ≤ D V a j * ‖z‖ ^ 2 + D V a k := by
  by_cases he : χ a j = χ a k
  · have hp := pair_energy hv ht hjk a he z
    have hm := pair_energy hv ht hjk a he (-z)
    have hneg : T V a j k (-z) = - T V a j k z := by
      simp only [T, neg_mul, Complex.neg_re, mul_neg, sum_neg_distrib]
    rw [norm_neg, hneg] at hm
    have e : χ a (i+k) = χ a (i+j) := by rw [sign_add, sign_add, he]
    rw [e]
    rcases sign_cases a (i+j) with h|h <;> rw [h] <;> linarith
  · have e : χ a (i+j) + χ a (i+k) = 0 := by
      rw [sign_add, sign_add, ← mul_add]
      rcases sign_cases a j with h|h <;> rcases sign_cases a k with h'|h' <;>
        simp_all only [mul_zero, add_neg_cancel, neg_add_cancel, not_true_eq_false]
    rw [e, zero_mul]
    exact add_nonneg (mul_nonneg (D_nn hv ht _ _) (sq_nonneg _)) (D_nn hv ht _ _)

def B (V : Mat d) (j k i : G d) :=
  (N d : ℂ) * (cross V j k i + cross V j k (i+k+j))

theorem averaged (hv : Valid V) (ht : Tight V) {j k : G d} (hjk : j ≠ k)
    (i : G d) (z : ℂ) :
    (z * B V j k i).re ≤ X V j * ‖z‖ ^ 2 + X V k := by
  have h := sum_le_sum (s := univ) (fun a _ => weighted hv ht hjk a i z)
  simp only [add_mul, sum_add_distrib, ← sum_mul, T] at h
  have e := shifted (fun r => (z * cross V j k r).re) (i+k+j) j
  rw [cancel] at e
  rw [shifted (fun r => (z * cross V j k r).re), e] at h
  rw [B, mul_left_comm, mul_add z, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero, Complex.add_re, mul_add]
  exact h

theorem B_bound (hv : Valid V) (ht : Tight V) {j k : G d} (hjk : j ≠ k)
    (i : G d) : ‖B V j k i‖ ≤ X V j + X V k := by
  let b := B V j k i
  by_cases e : b = 0
  · change ‖b‖ ≤ _
    rw [e, norm_zero]
    exact add_nonneg (X_nn hv ht _) (X_nn hv ht _)
  have h := averaged hv ht hjk i (conj b / (‖b‖ : ℂ))
  change (conj b / (‖b‖ : ℂ) * b).re ≤ _ at h
  rw [div_mul_eq_mul_div, mul_comm (conj _), Complex.mul_conj, Complex.normSq_eq_norm_sq,
    ← Complex.ofReal_div, Complex.ofReal_re, sq, mul_div_cancel_right₀ _ (norm_ne_zero_iff.mpr e),
    norm_div, Complex.norm_conj, Complex.norm_real, Real.norm_eq_abs, abs_norm,
    div_self (norm_ne_zero_iff.mpr e), one_pow, mul_one] at h
  exact h

/-- Amplify the first column by a fixed factor to exploit its smaller slack -/
theorem first_pair (hv : Valid V) (ht : Tight V) {k : G d} (hk : k ≠ 0) :
    N d * ‖V 0 k + V k k‖ ^ 2 ≤ X V k / 512 := by
  let b := B V 0 k 0
  have h := averaged hv ht hk.symm 0 (1024 * conj b)
  have e : X V 0 = 1/2048 := by rw [X_eq, hv.flat]; ring
  change (1024 * conj b * b).re ≤ _ at h
  rw [mul_assoc, mul_comm (conj _), Complex.mul_conj, Complex.normSq_eq_norm_sq,
    Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, norm_mul, Complex.norm_conj, e] at h
  norm_num at h
  have hb : ‖b‖ ^ 2 = N d * ‖V 0 k + V k k‖ ^ 2 := by
    unfold b B cross
    rw [zero_add, add_zero, show V k 0 = V 0 0 by rw [hv.2, hv.2],
      ← mul_add, ← map_add, norm_mul, norm_mul, Complex.norm_conj,
      Complex.norm_real, Real.norm_eq_abs, abs_of_pos (pos d), mul_pow, mul_pow]
    linear_combination N d * ‖V 0 k + V k k‖ ^ 2 * hv.flat 0
  rw [← hb]
  linarith

theorem total (hv : Valid V) (ht : Tight V) :
    ∑ k, X V k ≤ 20 * N d / 2048 := by
  have point (k : G d) : X V k ≤
      (1 + 1/256) * (N d * ‖V 0 k‖ ^ 2) + (257/512) * X V k + 1/2048 - 1 := by
    by_cases hk : k = 0
    · subst k
      rw [X_eq, hv.flat]
      norm_num
    have h := first_pair hv ht hk
    have t := norm_sub_le (V 0 k + V k k) (V 0 k)
    rw [add_sub_cancel_left] at t
    have a : ‖V k k‖ ^ 2 ≤ 257 * ‖V 0 k + V k k‖ ^ 2 + (1+1/256) * ‖V 0 k‖ ^ 2 := by
      nlinarith [sq_nonneg (16 * ‖V 0 k + V k k‖ - ‖V 0 k‖ / 16),
        pow_le_pow_left₀ (norm_nonneg _) t 2]
    have b := mul_le_mul_of_nonneg_left a (pos d).le
    linarith [X_eq V k]
  have h := sum_le_sum (s := univ) (fun k _ => point k)
  simp only [sum_sub_distrib, sum_add_distrib, ← mul_sum, hv.rows, sum_const, card_univ,
    nsmul_eq_mul, ← show N d = (Fintype.card (G d) : ℝ) from rfl] at h
  linarith [pos d]

/-! Replace entries by unit phases and sum the errors over all columns.
This also handles entries equal to zero. -/

def phase (z : ℂ) := if z = 0 then 1 else z / (‖z‖ : ℂ)

@[simp] theorem norm_phase (z : ℂ) : ‖phase z‖ = 1 := by
  unfold phase
  split
  · exact norm_one
  · rename_i h
    rw [norm_div, Complex.norm_real, Real.norm_eq_abs, abs_norm,
      div_self (norm_ne_zero_iff.mpr h)]

theorem phase_mul (z : ℂ) : (‖z‖ : ℂ) * phase z = z := by
  by_cases h : z = 0
  · simp [h]
  · rw [phase, if_neg h, mul_div_cancel₀]
    exact_mod_cast norm_ne_zero_iff.mpr h

def P (V : Mat d) (j k i : G d) := phase (V i j) * conj (phase (V i k))

theorem approx (hv : Valid V) (ht : Tight V) (j k i : G d) :
    ‖P V j k i - (N d : ℂ) * cross V j k i‖ ≤ X V j + X V k + 2/2048 := by
  let r := ‖V i j‖
  let s := ‖V i k‖
  have he : (N d : ℂ) * cross V j k i = ((N d * r * s : ℝ) : ℂ) * P V j k i := by
    unfold P cross r s
    push_cast
    calc
      _ = (N d : ℂ) * (((‖V i j‖ : ℂ) * phase (V i j)) *
          conj ((‖V i k‖ : ℂ) * phase (V i k))) := by rw [phase_mul, phase_mul]
      _ = _ := by rw [map_mul, Complex.conj_ofReal]; ring
  rw [he, ← one_sub_mul, norm_mul, show ‖P V j k i‖ = 1 by simp [P], mul_one,
    ← Complex.ofReal_one, ← Complex.ofReal_sub, Complex.norm_real, Real.norm_eq_abs]
  have hr : |N d * r ^ 2 - 1| ≤ X V j + 1/2048 := flat_error hv ht i j
  have hs : |N d * s ^ 2 - 1| ≤ X V k + 1/2048 := flat_error hv ht i k
  rw [abs_le] at hr hs ⊢
  have hj := X_nn hv ht j
  have hk := X_nn hv ht k
  have nr : 0 ≤ N d * r := mul_nonneg (pos d).le (norm_nonneg _)
  have ns : 0 ≤ N d * s := mul_nonneg (pos d).le (norm_nonneg _)
  rcases le_total r s with h|h
  · constructor <;> nlinarith [mul_le_mul_of_nonneg_left h nr, mul_le_mul_of_nonneg_left h ns]
  · constructor <;> nlinarith [mul_le_mul_of_nonneg_left h nr, mul_le_mul_of_nonneg_left h ns]

theorem three (x y z : ℂ) : ‖x + y + z‖ ≤ ‖x‖ + ‖y‖ + ‖z‖ :=
  (norm_add_le _ _).trans (add_le_add_right (norm_add_le _ _) _)

theorem rectangle (hv : Valid V) (ht : Tight V) {j k : G d} (hjk : j ≠ k) (i : G d) :
    ‖P V j k i + P V j k (i+k+j)‖ ≤ 3 * X V j + 3 * X V k + 4/2048 := by
  have e := three (P V j k i - (N d : ℂ) * cross V j k i)
    (P V j k (i+k+j) - (N d : ℂ) * cross V j k (i+k+j)) (B V j k i)
  rw [show P V j k i - (N d : ℂ) * cross V j k i +
      (P V j k (i+k+j) - (N d : ℂ) * cross V j k (i+k+j)) + B V j k i =
        P V j k i + P V j k (i+k+j) by unfold B; ring] at e
  linarith [approx hv ht j k i, approx hv ht j k (i+k+j), B_bound hv ht hjk i]

/-- Phase of a shift relative to the diagonal phase at its destination -/
def A (V : Mat d) (s x : G d) := P V x (x+s) (x+s)

@[simp] theorem norm_A (V : Mat d) (s x : G d) : ‖A V s x‖ = 1 := by simp [A, P]

theorem unit_cancel (z : ℂ) (hz : ‖z‖ = 1) : z * conj z = 1 := by
  rw [Complex.mul_conj, Complex.normSq_eq_norm_sq, hz]
  norm_num

@[simp] theorem A_zero (V : Mat d) (x : G d) : A V 0 x = 1 := by
  simp only [A, P, add_zero]
  exact unit_cancel _ (norm_phase _)

theorem align (V : Mat d) (s t x : G d) :
    A V s x * conj (A V t (x+s+t)) = P V x (x+s+t) (x+s) := by
  simp only [A, P, cancel, map_mul, starRingEnd_self_apply]
  have e := unit_cancel _ (norm_phase (V (x+s) (x+s)))
  linear_combination phase (V (x+s) x) * conj (phase (V (x+s) (x+s+t))) * e

def E (V : Mat d) (u x : G d) := 3 * X V x + 3 * X V (x+u) + 4/2048

theorem rect_A (hv : Valid V) (ht : Tight V) {s t : G d} (hst : s ≠ t) (x : G d) :
    ‖A V s x * conj (A V t (x+s+t)) + A V t x * conj (A V s (x+s+t))‖ ≤
      E V (s+t) x := by
  have ne : x ≠ x+s+t := by
    rw [add_assoc, ne_eq, eq_comm, add_eq_left, zero_iff]
    exact hst
  have eq : x+s+t = x+t+s := by ac_rfl
  have h := rectangle hv ht ne (x+s)
  rw [show x+s+(x+s+t)+x = x+t by rw [← add_assoc, twice, zero_add, add_comm]] at h
  rw [align, eq, align, ← eq]
  simpa only [E, add_assoc] using h

theorem skew (hv : Valid V) (ht : Tight V) {s : G d} (hs : s ≠ 0) (x : G d) :
    ‖A V s x + conj (A V s (x+s))‖ ≤ E V s x := by
  simpa using rect_A hv ht hs x

def cost (V : Mat d) (s t x : G d) :=
  E V t (x+s) + E V s (x+t) + E V (s+t) x

theorem swap (hv : Valid V) (ht : Tight V) {s t : G d} (hs : s ≠ 0) (ht' : t ≠ 0)
    (hst : s ≠ t) (x : G d) :
    ‖A V s x * A V t (x+s) + A V t x * A V s (x+t)‖ ≤ cost V s t x := by
  let a := A V s x
  let b := A V t x
  let c := conj (A V t (x+s+t))
  let e := conj (A V s (x+s+t))
  have u : ‖a * (A V t (x+s) + c)‖ ≤ E V t (x+s) := by
    rw [norm_mul, show ‖a‖ = 1 from norm_A _ _ _, one_mul]
    exact skew hv ht ht' _
  have v : ‖b * (A V s (x+t) + e)‖ ≤ E V s (x+t) := by
    rw [norm_mul, show ‖b‖ = 1 from norm_A _ _ _, one_mul]
    unfold e
    rw [show x+s+t = x+t+s by ac_rfl]
    exact skew hv ht hs _
  have w : ‖-(a*c+b*e)‖ ≤ E V (s+t) x := by rw [norm_neg]; exact rect_A hv ht hst x
  change ‖a * _ + b * _‖ ≤ _
  rw [show a * A V t (x+s) + b * A V s (x+t) =
    a * (A V t (x+s) + c) + b * (A V s (x+t) + e) + -(a*c+b*e) by ring]
  exact (three _ _ _).trans (add_le_add (add_le_add u v) w)

theorem translate (f : G d → ℝ) (s : G d) : ∑ x, f (x+s) = ∑ x, f x :=
  Equiv.sum_comp (Equiv.addRight s) f

theorem E_sum (hv : Valid V) (ht : Tight V) (s : G d) :
    ∑ x, E V s x ≤ 124 * N d / 2048 := by
  unfold E
  rw [sum_add_distrib, sum_add_distrib, ← mul_sum, ← mul_sum, translate, sum_const,
    card_univ, nsmul_eq_mul]
  change 3 * _ + 3 * _ + N d * _ ≤ _
  linarith [total hv ht]

theorem cost_sum (hv : Valid V) (ht : Tight V) (s t : G d) :
    ∑ x, cost V s t x ≤ 372 * N d / 2048 := by
  unfold cost
  rw [sum_add_distrib, sum_add_distrib, translate, translate]
  linarith [E_sum hv ht s, E_sum hv ht t, E_sum hv ht (s+t)]

/-! A closed path of three shifts has unit phase. Each independent
translation must almost negate it, which fails around a second triangle. -/

def loopPhase (V : Mat d) (s t x : G d) :=
  A V s x * A V t (x+s) * A V (s+t) (x+s+t)

@[simp] theorem norm_loop (V : Mat d) (s t x : G d) : ‖loopPhase V s t x‖ = 1 := by
  simp [loopPhase]

/-- Move one edge across three with three sign changes and additive errors -/
theorem move_three (a b c e f g p q r : ℂ)
    (ha : ‖a‖ = 1) (hb : ‖b‖ = 1) (hf : ‖f‖ = 1) (hg : ‖g‖ = 1) (hp : ‖p‖ = 1) :
    ‖a*b*c + e*f*g‖ ≤ ‖a*q+p*e‖ + ‖b*r+q*f‖ + ‖c*p+r*g‖ := by
  have h := three ((a*q+p*e)*f*g) (-(a*(b*r+q*f)*g)) (a*b*(c*p+r*g))
  rw [show (a*q+p*e)*f*g + -(a*(b*r+q*f)*g) + a*b*(c*p+r*g) =
    p*(a*b*c+e*f*g) by ring] at h
  rw [norm_mul, hp, one_mul, norm_mul, norm_mul _ f, hf, hg, mul_one, mul_one,
    norm_neg, norm_mul, norm_mul a, ha, one_mul, hg, mul_one, norm_mul, norm_mul a,
    ha, hb, one_mul, one_mul] at h
  exact h

def Outside (s t v : G d) := v ≠ 0 ∧ v ≠ s ∧ v ≠ t ∧ v ≠ s+t

theorem loop_shift (hv : Valid V) (ht : Tight V) {s t v : G d}
    (hs : s ≠ 0) (ht' : t ≠ 0) (hst : s ≠ t) (h : Outside s t v) :
    ∑ x, ‖loopPhase V s t x + loopPhase V s t (x+v)‖ ≤ 1116 * N d / 2048 := by
  rcases h with ⟨h0,h1,h2,h3⟩
  have per (x : G d) :
      ‖loopPhase V s t x + loopPhase V s t (x+v)‖ ≤
      cost V s v x + cost V t v (x+s) + cost V (s+t) v (x+s+t) := by
    have e := move_three (A V s x) (A V t (x+s)) (A V (s+t) (x+s+t))
      (A V s (x+v)) (A V t (x+v+s)) (A V (s+t) (x+v+s+t))
      (A V v x) (A V v (x+s)) (A V v (x+s+t))
      (norm_A _ _ _) (norm_A _ _ _) (norm_A _ _ _) (norm_A _ _ _) (norm_A _ _ _)
    refine e.trans (add_le_add (add_le_add (swap hv ht hs h0 h1.symm x) ?_) ?_)
    · rw [show x+v+s = x+s+v by ac_rfl]
      exact swap hv ht ht' h0 h2.symm (x+s)
    · have hlast := swap hv ht (show s+t ≠ 0 by simpa) h0 h3.symm (x+s+t)
      rw [show x+s+t+(s+t) = x by rw [← add_assoc, add_right_comm _ t s,
        cancel, cancel], show x+s+t+v = x+v+s+t by ac_rfl] at hlast
      exact hlast
  have hh := sum_le_sum (s := univ) (fun x _ => per x)
  simp only [sum_add_distrib, translate, add_assoc _ s t] at hh
  linarith [cost_sum hv ht s v, cost_sum hv ht t v, cost_sum hv ht (s+t) v]

theorem triangle (a b c : ℂ) (ha : ‖a‖ = 1) :
    2 ≤ ‖a+b‖ + ‖b+c‖ + ‖c+a‖ := by
  have h := three (a+b) (-(b+c)) (c+a)
  rw [show a+b + -(b+c) + (c+a) = 2*a by ring, norm_neg, norm_mul, ha,
    mul_one, Complex.norm_ofNat] at h
  exact h

theorem choose_shifts (hd : 16 ≤ N d) :
    ∃ s t v w : G d, s ≠ 0 ∧ t ≠ 0 ∧ s ≠ t ∧ Outside s t v ∧ Outside s t w ∧
      Outside s t (v+w) := by
  have pick (l : List (G d)) (hl : l.length ≤ 8) : ∃ x, x ∉ l := by
    have h : 16 ≤ Fintype.card (G d) := by unfold N at hd; exact_mod_cast hd
    have hh : l.toFinset.card < (univ : Finset (G d)).card := by
      rw [card_univ]
      exact lt_of_le_of_lt ((List.toFinset_card_le l).trans hl) (by omega)
    obtain ⟨x, _, hx⟩ := exists_mem_notMem_of_card_lt_card hh
    exact ⟨x, by simpa using hx⟩
  obtain ⟨s,hs⟩ := pick [0] (by simp)
  obtain ⟨t,ht⟩ := pick [0,s] (by simp)
  obtain ⟨v,hv⟩ := pick [0,s,t,s+t] (by simp)
  obtain ⟨w,hw⟩ := pick [0,s,t,s+t,v,s+v,t+v,s+t+v] (by simp)
  simp only [List.mem_cons, List.not_mem_nil, or_false, not_or] at hs ht hv hw
  have e (a : G d) (h : w ≠ a+v) : v+w ≠ a := by
    rintro rfl
    apply h
    rw [add_comm v, cancel]
  obtain ⟨w0, ws, wt, wst, wv, wsv, wtv, wstv⟩ := hw
  exact ⟨s, t, v, w, hs, ht.1, Ne.symm ht.2, hv, ⟨w0, ws, wt, wst⟩,
    by simpa using Ne.symm wv, e s wsv, e t wtv, e _ wstv⟩

theorem impossible (hd : 16 ≤ N d) (hv : Valid V) (ht : Tight V) : False := by
  obtain ⟨s,t,v,w,hs,ht',hst,hv',hw,hvw⟩ := choose_shifts hd
  let f := loopPhase V s t
  have edge (u : G d) (h : Outside s t u) :
      ∑ x, ‖f x + f (x+u)‖ ≤ 1116 * N d / 2048 := loop_shift hv ht hs ht' hst h
  have h := sum_le_sum (s := univ) (fun x _ =>
    triangle (f x) (f (x+v)) (f (x+v+w)) (norm_loop _ _ _ _))
  have e := translate (fun x => ‖f x + f (x+w)‖) v
  have last (x : G d) : ‖f (x+v+w) + f x‖ = ‖f x + f (x+(v+w))‖ := by
    rw [add_assoc x, add_comm]
  simp only [sum_add_distrib, last, sum_const, card_univ, nsmul_eq_mul,
    ← show N d = (Fintype.card (G d) : ℝ) from rfl] at h
  rw [e] at h
  linarith [edge v hv', edge w hw, edge (v+w) hvw]

theorem gap (hd : 16 ≤ N d) (hv : Valid V) :
    ∃ a : G d, a ≠ 0 ∧ 2 + 1/(1024 * N d) < ‖comm V a‖ ^ 2 := by
  by_contra! h
  apply impossible hd hv
  intro a ha
  have he : 1/(1024 * N d) = 2 * δ d := by
    have := pos d
    unfold δ
    field_simp
    ring
  rw [← he]
  exact h a ha

/-! Signed shift witnesses. A binary identity on pairs of labels
makes opposite rows cancel in every off-diagonal Gram entry. -/

def Good (b : G d → G d) :=
  ∀ x y, x ≠ y → dot (b x + b y) (x + y) = 1

-- the least significant bit has coordinate zero
def b₁ (x : G 1) : G 1 := x
def b₂ (x : G 2) : G 2 := ![x 0 + x 1, x 1]
def b₃ (x : G 3) : G 3 :=
  ![x 0 + x 1 + x 2 + x 1 * x 2, x 1 + x 2 + x 0 * x 2, x 2 + x 0 * x 1]

theorem good₁ : Good b₁ := by
  intro x y h
  have hh : x 0 ≠ y 0 := fun e => h (funext fun i => by fin_cases i; exact e)
  simp only [dot, b₁, Pi.add_apply, Fin.sum_univ_one]
  exact (show ∀ a b : ZMod 2, a ≠ b → (a+b)*(a+b) = 1 by decide) _ _ hh

theorem good₂ : Good b₂ := by
  intro x y h
  have hh : ¬(x 0 = y 0 ∧ x 1 = y 1) :=
    fun e => h (funext fun i => by fin_cases i; exact e.1; exact e.2)
  simp [dot, b₂, Fin.sum_univ_two]
  generalize x 0 = a, x 1 = b, y 0 = c, y 1 = e at *
  revert a b c e
  decide

theorem good₃ : Good b₃ := by
  intro x y h
  have hh : ¬(x 0 = y 0 ∧ x 1 = y 1 ∧ x 2 = y 2) :=
    fun e => h (funext fun i => by fin_cases i; exact e.1; exact e.2.1; exact e.2.2)
  simp [dot, b₃, Fin.sum_univ_three]
  generalize x 0 = a, x 1 = b, x 2 = c, y 0 = u, y 1 = v, y 2 = w at *
  revert a b c u v w
  decide

def W (b : G d → G d) : Mat d :=
  of fun i j => (χ (b (i+j)) j : ℂ) * ((Real.sqrt (N d) : ℂ))⁻¹

theorem Good.sign {b : G d → G d} (hb : Good b) {x y : G d} (h : x ≠ y) :
    χ (b x) (x+y) * χ (b y) (x+y) = -1 := by
  rw [symm (b x), symm (b y), ← sign_add, symm, χ, hb _ _ h, if_neg one_ne_zero]

theorem flip {b : G d → G d} (hb : Good b) {j k : G d} (h : j ≠ k) (i : G d) :
    conj (W b (i+(j+k)) j) * W b (i+(j+k)) k = -(conj (W b i j) * W b i k) := by
  have e := hb.sign (show i+j ≠ i+k by simpa)
  rw [add_add_add_comm, twice, zero_add, sign_add, sign_add] at e
  have id : χ (b (i+k)) j * χ (b (i+j)) k = -(χ (b (i+j)) j * χ (b (i+k)) k) := by
    rcases sign_cases (b (i+j)) j with p|p <;> rcases sign_cases (b (i+k)) k with q|q <;>
      rw [p,q] at e ⊢ <;> linarith
  have id' := congrArg Complex.ofReal id
  push_cast at id'
  simp only [W, of_apply, show i+(j+k)+j = i+k by rw [add_comm j k, ← add_assoc, cancel],
    show i+(j+k)+k = i+j by rw [← add_assoc, cancel], map_mul, Complex.conj_ofReal]
  linear_combination conj ((Real.sqrt (N d) : ℂ)⁻¹) * ((Real.sqrt (N d) : ℂ)⁻¹) * id'

theorem zero_sum (f : G d → ℂ) (u : G d) (h : ∀ i, f (i+u) = -f i) :
    ∑ i, f i = 0 := by
  have e := Equiv.sum_comp (Equiv.addRight u) f
  simp only [Equiv.coe_addRight, h, sum_neg_distrib] at e
  linear_combination -e / 2

theorem Wnorm (b : G d → G d) (i j : G d) :
    N d * ‖W b i j‖ ^ 2 = 1 := by
  simp only [W, of_apply, norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_sign, one_mul]
  exact scale _

theorem gram_diag (M : Mat d) (j : G d) :
    (Mᴴ * M) j j = ((∑ i, ‖M i j‖ ^ 2 : ℝ) : ℂ) := by
  simp only [mul_apply, conjTranspose_apply, ← starRingEnd_apply, mul_comm (conj _),
    Complex.mul_conj, Complex.sq_norm, Complex.ofReal_sum]

theorem valid_W {b : G d → G d} (hb : Good b) : Valid (W b) := by
  refine ⟨?_, by simp [W]⟩
  ext j k
  rw [one_apply]
  split
  · subst k
    rw [gram_diag]
    have e : ∑ i, ‖W b i j‖ ^ 2 = 1 := by
      apply mul_left_cancel₀ (pos d).ne'
      rw [mul_sum]
      simp only [Wnorm, sum_const, card_univ, nsmul_eq_mul, mul_one]
      rfl
    rw [e, Complex.ofReal_one]
  · rename_i h
    simp only [mul_apply, conjTranspose_apply, ← starRingEnd_apply]
    exact zero_sum _ (j+k) (flip hb h)

theorem weight (a i j k : G d) :
    (χ a (i+(j+k)) - χ a j) * (χ a (i+(j+k)) - χ a k) =
    (χ a i - χ a j) * (χ a i - χ a k) := by
  rw [sign_add, sign_add]
  rcases sign_cases a i with p|p <;> rcases sign_cases a j with q|q <;>
    rcases sign_cases a k with r|r <;> norm_num [p,q,r]

theorem comm_pair (V : Mat d) (a i j k : G d) :
    conj (comm V a i j) * comm V a i k =
    (((χ a i - χ a j) * (χ a i - χ a k) : ℝ) : ℂ) * (conj (V i j) * V i k) := by
  rw [comm_entry, comm_entry, map_mul, Complex.conj_ofReal, Complex.ofReal_mul]
  ring

theorem gram_comm {b : G d → G d} (hb : Good b) {a : G d} (ha : a ≠ 0) :
    (comm (W b) a)ᴴ * comm (W b) a = (2 : ℂ) • (1 : Mat d) := by
  ext j k
  rw [smul_apply, one_apply, smul_eq_mul]
  split
  · subst k
    rw [gram_diag, mul_one]
    have h (i : G d) : N d * ‖comm (W b) a i j‖ ^ 2 = 2 - 2 * χ a (i+j) := by
      rw [comm_entry, norm_mul, mul_pow, mul_left_comm, Wnorm, mul_one, Complex.norm_real,
        Real.norm_eq_abs, sq_abs, sign_sq]
    have hs : (∑ i, χ a (i+j)) = 0 := by
      have eq := Equiv.sum_comp (Equiv.addRight j) (χ a)
      simp only [Equiv.coe_addRight] at eq
      rw [eq]
      simp_rw [symm a]
      rw [sum_sign, if_neg ha]
    have e : ∑ i, ‖comm (W b) a i j‖ ^ 2 = 2 := by
      apply mul_left_cancel₀ (pos d).ne'
      rw [mul_sum]
      simp_rw [h, sum_sub_distrib, ← mul_sum, hs]
      simp [N]
    rw [e, Complex.ofReal_ofNat]
  · rename_i h
    simp only [mul_zero, mul_apply, conjTranspose_apply, ← starRingEnd_apply]
    apply zero_sum _ (j+k)
    intro i
    rw [comm_pair, comm_pair, weight, flip hb h, mul_neg]

theorem witness {b : G d → G d} (hb : Good b) :
    Valid (W b) ∧ ∀ a : G d, a ≠ 0 → ‖comm (W b) a‖ ^ 2 = 2 := by
  refine ⟨valid_W hb, fun a ha => ?_⟩
  rw [sq, ← Matrix.l2_opNorm_conjTranspose_mul_self, gram_comm hb ha, norm_smul,
    norm_one, mul_one, Complex.norm_ofNat]

/-! XOR becomes diagonal in the Walsh basis. If a single nontrivial
character is fixed first, a column permutation attains two in every dimension. -/

def shift (u : G d) : Mat d := of fun i j => if i = j+u then 1 else 0

theorem shift_col (M : Mat d) (u i j : G d) : (M * shift u) i j = M i (j+u) := by
  simp [mul_apply, shift, mul_ite]

theorem shift_row (M : Mat d) (u i j : G d) : (shift u * M) i j = M (i+u) j := by
  have e (k : G d) : i = k+u ↔ k = i+u := by
    constructor <;> intro h <;> rw [h, cancel]
  simp [mul_apply, shift, ite_mul, e]

theorem shift_star (u : G d) : (shift u)ᴴ = shift u := by
  ext i j
  have e : j = i+u ↔ i = j+u := by constructor <;> intro h <;> rw [h, cancel]
  simp [shift, e, apply_ite]

theorem shift_sq (u : G d) : shift u * shift u = 1 := by
  ext i j
  rw [shift_col]
  simp [shift, one_apply]

theorem Z_star (a : G d) : (Z a)ᴴ = Z a := by
  ext i j
  by_cases h : i = j
  · simp [Z,h]
  · simp [Z, h, Ne.symm h]

theorem Z_sq (a : G d) : Z a * Z a = 1 := by
  ext i j
  rw [Z, diagonal_mul, diagonal_apply, one_apply]
  split
  · rcases sign_cases a i with h|h <;> simp [h]
  · simp

def basis (π : G d → G d) : Mat d :=
  of fun i j => (χ i (π j) : ℂ) * ((Real.sqrt (N d) : ℂ))⁻¹

theorem basis_valid (π : G d → G d) (hp : Function.Injective π) (hz : π 0 = 0) :
    Valid (basis π) := by
  refine ⟨?_, by simp [basis, hz]⟩
  ext j k
  let c := ((Real.sqrt (N d) : ℂ))⁻¹
  have e (i : G d) : conj (basis π i j) * basis π i k =
      (χ i (π j + π k) : ℂ) * (c * conj c) := by
    simp only [basis, of_apply, map_mul, Complex.conj_ofReal, sign_add, Complex.ofReal_mul]
    unfold c
    ring
  simp only [mul_apply, conjTranspose_apply, ← starRingEnd_apply, e, ← sum_mul,
    ← Complex.ofReal_sum, sum_sign, one_apply]
  by_cases h : j = k
  · subst k
    simp only [twice, if_true, Complex.mul_conj, Complex.normSq_eq_norm_sq,
      ← Complex.ofReal_mul]
    rw [show N d * ‖c‖ ^ 2 = 1 from scale d, Complex.ofReal_one]
  · simp [hp.eq_iff, h]

theorem intertwine (π : G d → G d) (a u : G d) (h : ∀ j, π (j+u) = π j + a) :
    Z a * basis π = basis π * shift u := by
  ext i j
  rw [shift_col, Z, diagonal_mul]
  simp only [basis, of_apply, h, sign_add, Complex.ofReal_mul, symm a i]
  ring

theorem xor_basis (a : G d) :
    Valid (basis (id : G d → G d)) ∧ shift a * basis id = basis id * Z a := by
  refine ⟨basis_valid id Function.injective_id rfl, ?_⟩
  ext i j
  rw [shift_row, Z, mul_diagonal]
  simp only [basis, of_apply, id_eq, symm (i+a), sign_add, symm j i, symm j a,
    Complex.ofReal_mul]
  ring

theorem anti (a u : G d) (h : χ a u = -1) :
    Z a * shift u = -(shift u * Z a) := by
  ext i j
  rw [Z, diagonal_mul, neg_apply, mul_diagonal]
  by_cases e : i = j+u
  · simp [shift, e, sign_add, h]
  · simp [shift, e]

theorem exact_one {V : Mat d} (hv : Valid V) (a u : G d) (h : χ a u = -1)
    (he : Z a * V = V * shift u) : ‖comm V a‖ ^ 2 = 2 := by
  have e : (comm V a)ᴴ * comm V a = (2 : ℂ) • (1 : Mat d) := by
    rw [comm, he, ← Matrix.mul_sub, conjTranspose_mul, Matrix.mul_assoc,
      ← Matrix.mul_assoc Vᴴ, hv.1, one_mul, conjTranspose_sub, shift_star, Z_star,
      Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, shift_sq, Z_sq, anti a u h]
    rw [show (2 : ℂ) • (1 : Mat d) = 1+1 by rw [two_smul]]
    abel
  rw [sq, ← Matrix.l2_opNorm_conjTranspose_mul_self, e, norm_smul, norm_one, mul_one,
    Complex.norm_ofNat]

/-- The selected bit determines a permutation of columns that depends on the character -/
theorem separate (a : G d) (ha : a ≠ 0) :
    ∃ V : Mat d, Valid V ∧ ‖comm V a‖ ^ 2 = 2 := by
  obtain ⟨k,hk⟩ := Function.ne_iff.mp ha
  change a k ≠ 0 at hk
  let u : G d := Pi.single k 1
  have hu : u k = 1 := by simp [u]
  have h : χ a u = -1 := by simp [χ, dot, u, Pi.single_apply, hk]
  have bit : a k = 1 := (show ∀ b : ZMod 2, b ≠ 0 → b = 1 by decide) _ hk
  let π := fun x : G d => if x k = 0 then x else x+(u+a)
  have inv : Function.Involutive π := by
    intro x
    have hbit : (x+(u+a)) k = x k := by
      rw [Pi.add_apply, Pi.add_apply, hu, bit, show (1:ZMod 2)+1 = 0 by decide, add_zero]
    by_cases h' : x k = 0 <;> simp [π, h', hbit]
  have he (x : G d) : π (x+u) = π x + a := by
    have hbit : (x+u) k = 0 ↔ x k ≠ 0 := by
      rw [Pi.add_apply, hu]
      exact (show ∀ b : ZMod 2, b+1 = 0 ↔ b ≠ 0 by decide) _
    simp only [π, hbit]
    by_cases h' : x k = 0 <;> simp [h', ← add_assoc]
  have hv := basis_valid π inv.injective (by simp [π])
  exact ⟨_, hv, exact_one hv a u h (intertwine π a u he)⟩

/-! Simultaneous optimization on one complex value register. -/

theorem nonzero_set (hd : 1 ≤ d) : ((univ : Finset (G d)).erase 0).Nonempty := by
  let k : Fin d := ⟨0,hd⟩
  refine ⟨Pi.single k 1, mem_erase.mpr ⟨?_, mem_univ _⟩⟩
  exact Function.ne_iff.mpr ⟨k, by simp⟩

/-- Maximum squared Euclidean operator norm over nonzero characters -/
def L (hd : 1 ≤ d) (V : Mat d) :=
  (univ.erase (0 : G d)).sup' (nonzero_set hd) (fun a => ‖comm V a‖ ^ 2)

theorem small (hd : 1 ≤ d) (hn : N d = 2 ∨ N d = 4 ∨ N d = 8) :
    ∃ V : Mat d, Valid V ∧ (∀ a : G d, a ≠ 0 → ‖comm V a‖ ^ 2 = 2) ∧ L hd V = 2 := by
  have lt : d < 4 := by
    by_contra! h
    have e : 16 ≤ N d := by
      rw [size]
      exact (show (16 : ℝ) = 2^4 by norm_num).le.trans (pow_le_pow_right₀ (by norm_num) h)
    rcases hn with h|h|h <;> linarith
  have good : ∃ b : G d → G d, Good b := by
    interval_cases d
    · exact ⟨_, good₁⟩
    · exact ⟨_, good₂⟩
    · exact ⟨_, good₃⟩
  obtain ⟨b,hb⟩ := good
  obtain ⟨hv,h⟩ := witness hb
  exact ⟨W b,hv,h,sup'_eq_of_forall _ _ (fun a ha => h a (mem_erase.mp ha).1)⟩

theorem large (hd : 1 ≤ d) (hn : 16 ≤ N d) (V : Mat d) (hv : Valid V) :
    2 + 1/(1024 * N d) < L hd V := by
  obtain ⟨a,ha,h⟩ := gap hn hv
  exact h.trans_le (le_sup' (fun b => ‖comm V b‖ ^ 2) (mem_erase.mpr ⟨ha, mem_univ _⟩))

/-- A different choice for each frequency always attains two.
One common choice attains two at sizes two, four and eight.
Every common choice incurs a strict gap from size sixteen on -/
theorem simultaneous (d : ℕ) (hd : 1 ≤ d) :
    N d = 2^d ∧
    (∀ V : Mat d, Valid V → ∀ a : G d, a ≠ 0 → 2 ≤ ‖comm V a‖ ^ 2) ∧
    (∀ a : G d, a ≠ 0 → ∃ V : Mat d, Valid V ∧ ‖comm V a‖ ^ 2 = 2) ∧
    ((N d = 2 ∨ N d = 4 ∨ N d = 8) →
      ∃ V : Mat d, Valid V ∧ (∀ a : G d, a ≠ 0 → ‖comm V a‖ ^ 2 = 2) ∧ L hd V = 2) ∧
    (16 ≤ N d → ∀ V : Mat d, Valid V → 2 + 1/(1024 * N d) < L hd V) :=
  ⟨size d, fun _ hv _ ha => individual hv ha, separate, small hd, large hd⟩

#print axioms Walsh.valid_iff
#print axioms Walsh.xor_basis
#print axioms Walsh.individual
#print axioms Walsh.separate
#print axioms Walsh.small
#print axioms Walsh.gap
#print axioms Walsh.simultaneous

end Walsh
