/-
SPDX-License-Identifier: MIT
Original work for shrincs.review, TASK-030546 (proof-new).
Uses the definitions of `CompressedQueryWeight.lean` (TASK-030523 / PRF-000005, vendored unchanged as a
verbatim prefix, see `VENDORED.md`). Depends on Mathlib (Apache-2.0) by imported identifier.
-/
import PhaseChoice.CompressedQueryWeight

/-!
# The optimal phase on `u` for a compressed oracle cell

`U(z)` is `L Z L` on the orthogonal complement of the uniform superposition `u` and multiplication by
a unit `z` on `u`. For a nonempty marked set `G` of letters with `t = |G|/m`, mean sign `μ` on `G`,
`b = |μ|` and `s = sign μ` (`+1` at zero), `transfer_eq` computes
`‖P U(z) (I - P)‖² = t · λ(t, b, Re(s z))`, where `λ` is the larger root of
`λ² - T λ + D` with

    T = 4 - 3t - 2t b² + 2b(2t-1) x,   D = (1-b²) ((1-t)(3-t) - t² b² + 2t b x).

`transfer_min` (the minimum over the unit circle is at `z = s`), `transfer_sign_le`
(the bound `t · max(1+b, 3(1-b))`), `transfer_sign_lt` (strict for every cell) and
`lam_one_tendsto` (the constant is the limit as `t → 0`) answer TASK-030546.
-/

noncomputable section
namespace ShrincsReview.PhaseChoice
open ComplexConjugate

/-- Larger root of `λ² - T λ + D`. -/
def top (T D : ℝ) : ℝ := (T + √(T ^ 2 - 4 * D)) / 2

def trT (t b x : ℝ) : ℝ := 4 - 3 * t - 2 * t * b ^ 2 + 2 * b * (2 * t - 1) * x
def detD (t b x : ℝ) : ℝ := (1 - b ^ 2) * ((1 - t) * (3 - t) - t ^ 2 * b ^ 2 + 2 * t * b * x)
def lam (t b x : ℝ) : ℝ := top (trT t b x) (detD t b x)

theorem le_top {T D y : ℝ} (h : y ^ 2 - T * y + D ≤ 0) : y ≤ top T D := by
  unfold top
  have h1 : (2 * y - T) ^ 2 ≤ T ^ 2 - 4 * D := by nlinarith
  have h2 : 2 * y - T ≤ √(T ^ 2 - 4 * D) :=
    le_trans (le_abs_self _) (by rw [← Real.sqrt_sq_eq_abs]; exact Real.sqrt_le_sqrt h1)
  linarith

theorem top_le {T D y : ℝ} (h : 0 ≤ y ^ 2 - T * y + D) (hy : T ≤ 2 * y) : top T D ≤ y := by
  unfold top
  have h1 : T ^ 2 - 4 * D ≤ (2 * y - T) ^ 2 := by nlinarith
  have h2 : √(T ^ 2 - 4 * D) ≤ 2 * y - T := by
    calc √(T ^ 2 - 4 * D) ≤ √((2 * y - T) ^ 2) := Real.sqrt_le_sqrt h1
      _ = 2 * y - T := Real.sqrt_sq (by linarith)
  linarith

theorem top_lt {T D y : ℝ} (h : 0 < y ^ 2 - T * y + D) (hy : T < 2 * y) : top T D < y := by
  unfold top
  have h1 : T ^ 2 - 4 * D < (2 * y - T) ^ 2 := by nlinarith
  have h2 : √(T ^ 2 - 4 * D) < 2 * y - T := by
    rcases lt_or_ge (T ^ 2 - 4 * D) 0 with hn | hn
    · rw [Real.sqrt_eq_zero'.2 hn.le]; linarith
    · calc √(T ^ 2 - 4 * D) < √((2 * y - T) ^ 2) := Real.sqrt_lt_sqrt hn h1
        _ = 2 * y - T := Real.sqrt_sq (by nlinarith)
  linarith

theorem half_le_top (T D : ℝ) : T / 2 ≤ top T D := by
  unfold top; have := Real.sqrt_nonneg (T ^ 2 - 4 * D); linarith

theorem top_root {T D : ℝ} (h : 0 ≤ T ^ 2 - 4 * D) : top T D ^ 2 - T * top T D + D = 0 := by
  unfold top; have := Real.sq_sqrt h; nlinarith

/-- The discriminant is a sum of squares (it is the discriminant of a Hermitian `2 × 2` matrix). -/
theorem disc_eq (t b x : ℝ) :
    trT t b x ^ 2 - 4 * detD t b x
      = ((1 + b) * (4 - 3 * t - 2 * x + 2 * t * x + 2 * t * b * x - 2 * t * b)
          - (1 - b) * (4 - 3 * t + 2 * x - 2 * t * x + 2 * t * b * x + 2 * t * b)) ^ 2 / 4
        + (1 - b ^ 2) * ((t - 2 * t * b * x) ^ 2 + 4 * (1 - t) ^ 2 * (1 - x ^ 2)) := by
  unfold trT detD; ring

theorem disc_nonneg {t b x : ℝ} (hb : 0 ≤ b) (hb1 : b ≤ 1) (hx : -1 ≤ x) (hx1 : x ≤ 1) :
    0 ≤ trT t b x ^ 2 - 4 * detD t b x := by
  rw [disc_eq]
  have : 0 ≤ 1 - b ^ 2 := by nlinarith
  have : 0 ≤ 1 - x ^ 2 := by nlinarith
  positivity

/-- Feasible parameters: `t = |G|/m ∈ (0,1]`, `b ∈ [0,1]` and `t b ≤ 1 - t` (forced by balance). -/
structure Feas (t b : ℝ) : Prop where
  t_pos : 0 < t
  b_nonneg : 0 ≤ b
  b_le : b ≤ 1
  bal : t * b ≤ 1 - t

theorem Feas.t_le {t b : ℝ} (h : Feas t b) : t ≤ 1 := by nlinarith [h.bal, h.b_nonneg, h.t_pos]

theorem trT_one_nonneg {t b : ℝ} (h : Feas t b) : 0 ≤ trT t b 1 := by
  have := h.t_le; have := h.b_le; have := h.b_nonneg; have := h.t_pos
  unfold trT; nlinarith [mul_nonneg (sub_nonneg.2 h.b_le) h.b_nonneg,
    mul_nonneg (mul_nonneg h.t_pos.le (sub_nonneg.2 h.b_le)) h.b_nonneg]

theorem lam_one_nonneg {t b : ℝ} (h : Feas t b) : 0 ≤ lam t b 1 :=
  le_trans (by linarith [trT_one_nonneg h]) (half_le_top _ _)

/-- `t · λ ≤ 1` at `x = 1` (the norm of a compression of a unitary is at most one). -/
theorem lam_one_le_inv {t b : ℝ} (h : Feas t b) : lam t b 1 ≤ 1 / t := by
  have ht := h.t_pos; have ht1 := h.t_le; have hb := h.b_nonneg
  apply top_le
  · have key : t ^ 2 * ((1 / t) ^ 2 - trT t b 1 * (1 / t) + detD t b 1)
        = ((1 - t) ^ 2 + t * b - (t * b) ^ 2) ^ 2 := by
      field_simp; unfold trT detD; ring
    have : 0 ≤ t ^ 2 * ((1 / t) ^ 2 - trT t b 1 * (1 / t) + detD t b 1) := by
      rw [key]; positivity
    by_contra hc; push_neg at hc
    have := mul_neg_of_pos_of_neg (by positivity : (0:ℝ) < t ^ 2) hc; linarith
  · rw [show 2 * (1 / t) = 2 / t by ring, le_div_iff₀ ht]; unfold trT
    nlinarith [sq_nonneg (2 * (t * b) - (2 * t - 1)), mul_nonneg ht.le hb]


/-- The characteristic polynomial at `x`, evaluated anywhere, differs from the one at `x = 1` by
`2 b (1 - x) [t (1 - b²) - (2t - 1) y]`. -/
theorem chi_shift (t b x y : ℝ) :
    y ^ 2 - trT t b x * y + detD t b x
      = (y ^ 2 - trT t b 1 * y + detD t b 1)
        - 2 * b * (1 - x) * (t * (1 - b ^ 2) - (2 * t - 1) * y) := by
  unfold trT detD; ring

/-- **Optimization over the phase.** For feasible `(t, b)` the larger root is smallest at
`x = Re(s z) = 1`. -/
theorem lam_one_le {t b x : ℝ} (h : Feas t b) (hx1 : x ≤ 1) :
    lam t b 1 ≤ lam t b x := by
  have ht := h.t_pos; have ht1 := h.t_le; have hb := h.b_nonneg; have hb1 := h.b_le
  set y := lam t b 1 with hy
  have hy0 : 0 ≤ y := lam_one_nonneg h
  have hyt : t * y ≤ 1 := by
    have := lam_one_le_inv h
    rw [le_div_iff₀ ht] at this; linarith
  have hroot : y ^ 2 - trT t b 1 * y + detD t b 1 = 0 :=
    top_root (disc_nonneg hb hb1 (by norm_num) le_rfl)
  have hbr : 0 ≤ t * (1 - b ^ 2) - (2 * t - 1) * y := by
    rcases le_or_gt (2 * t - 1) 0 with h2 | h2
    · nlinarith [mul_nonneg ht.le (sub_nonneg.2 (pow_le_one₀ (n := 2) hb hb1))]
    · have hbal := h.bal
      have : 0 ≤ t * (t * (1 - b ^ 2) - (2 * t - 1) * y) := by
        nlinarith [mul_le_mul_of_nonneg_left hyt h2.le, mul_nonneg (by linarith : 0 ≤ 1 - t - t * b)
          (by nlinarith : 0 ≤ 1 - t + t * b)]
      rcases le_or_gt 0 (t * (1 - b ^ 2) - (2 * t - 1) * y) with h' | h'
      · exact h'
      · nlinarith
  apply le_top
  rw [chi_shift, hroot]
  have : 0 ≤ 2 * b * (1 - x) * (t * (1 - b ^ 2) - (2 * t - 1) * y) := by
    have : 0 ≤ 1 - x := by linarith
    positivity
  linarith

theorem chi_one_at_one_add (t b : ℝ) :
    (1 + b) ^ 2 - trT t b 1 * (1 + b) + detD t b 1
      = t * ((2 * b - 1) * (b + 1) + t * (1 - b ^ 2) ^ 2) := by
  unfold trT detD; ring

theorem chi_one_at_three (t b : ℝ) :
    (3 * (1 - b)) ^ 2 - trT t b 1 * (3 * (1 - b)) + detD t b 1
      = t * ((1 - b) * (1 - 2 * b) * (5 - 4 * b) + t * (1 - b ^ 2) ^ 2) := by
  unfold trT detD; ring

/-- **The bias-dependent bound.** For every `t ≥ 0` and every real `b` (no range hypothesis is needed),
`λ(t, b, 1) ≤ max (1 + b) (3 (1 - b))`. -/
theorem lam_one_le_max {t b : ℝ} (ht : 0 ≤ t) :
    lam t b 1 ≤ max (1 + b) (3 * (1 - b)) := by
  rcases le_total (1 / 2) b with h2 | h2
  · refine le_trans (top_le ?_ ?_) (le_max_left _ _)
    · rw [chi_one_at_one_add]
      have : 0 ≤ (2 * b - 1) * (b + 1) := mul_nonneg (by linarith) (by linarith)
      positivity
    · unfold trT; nlinarith [mul_nonneg ht (sq_nonneg (b - 1))]
  · refine le_trans (top_le ?_ ?_) (le_max_right _ _)
    · rw [chi_one_at_three]
      have : 0 ≤ (1 - b) * (1 - 2 * b) * (5 - 4 * b) :=
        mul_nonneg (mul_nonneg (by linarith) (by linarith)) (by linarith)
      positivity
    · unfold trT; nlinarith [mul_nonneg ht (sq_nonneg (b - 1))]

/-- The bound is strict for `t > 0`: the constant is reached only in the limit. -/
theorem lam_one_lt_max {t b : ℝ} (ht : 0 < t) (hb : 0 ≤ b) (hb1 : b ≤ 1) :
    lam t b 1 < max (1 + b) (3 * (1 - b)) := by
  rcases le_total (1 / 2) b with h2 | h2
  · refine lt_of_lt_of_le (top_lt ?_ ?_) (le_max_left _ _)
    · rw [chi_one_at_one_add]
      apply mul_pos ht
      rcases eq_or_lt_of_le h2 with he | he
      · subst he; norm_num; positivity
      · have : 0 < (2 * b - 1) * (b + 1) := mul_pos (by linarith) (by linarith)
        have : 0 ≤ t * (1 - b ^ 2) ^ 2 := by positivity
        linarith
    · unfold trT; nlinarith [mul_pos ht (by nlinarith : (0:ℝ) < 3 - 4 * b + 2 * b ^ 2)]
  · refine lt_of_lt_of_le (top_lt ?_ ?_) (le_max_right _ _)
    · rw [chi_one_at_three]
      apply mul_pos ht
      have : 0 ≤ (1 - b) * (1 - 2 * b) * (5 - 4 * b) :=
        mul_nonneg (mul_nonneg (by linarith) (by linarith)) (by linarith)
      have : 0 < t * (1 - b ^ 2) ^ 2 := by
        have : 0 < 1 - b ^ 2 := by nlinarith
        positivity
      linarith
    · unfold trT; nlinarith [mul_pos ht (by nlinarith : (0:ℝ) < 3 - 4 * b + 2 * b ^ 2)]

theorem lam_zero (b : ℝ) : lam 0 b 1 = max (1 + b) (3 * (1 - b)) := by
  unfold lam top trT detD
  have e : (4 - 3 * 0 - 2 * 0 * b ^ 2 + 2 * b * (2 * 0 - 1) * 1) ^ 2
      - 4 * ((1 - b ^ 2) * ((1 - 0) * (3 - 0) - 0 ^ 2 * b ^ 2 + 2 * 0 * b * 1)) = (4 * b - 2) ^ 2 := by
    ring
  rw [e, Real.sqrt_sq_eq_abs]
  rcases le_total (1 / 2) b with h2 | h2
  · rw [abs_of_nonneg (by linarith), max_eq_left (by linarith)]; ring
  · rw [abs_of_nonpos (by linarith), max_eq_right (by linarith)]; ring

theorem continuous_lam_one (b : ℝ) : Continuous fun t => lam t b 1 := by
  unfold lam top trT detD; fun_prop

/-- **Sharpness.** As `t → 0⁺` with `b` fixed, `λ(t, b, 1) → max (1 + b) (3 (1 - b))`. -/
theorem lam_one_tendsto (b : ℝ) :
    Filter.Tendsto (fun t => lam t b 1) (nhdsWithin 0 (Set.Ioi 0))
      (nhds (max (1 + b) (3 * (1 - b)))) := by
  rw [← lam_zero]
  exact tendsto_nhdsWithin_of_tendsto_nhds ((continuous_lam_one b).tendsto 0)


/-! ## Two weighted linear functionals -/

theorem cast_sq_norm (z : ℂ) : (‖z‖ : ℂ) ^ 2 = z * conj z := by
  rw [← Complex.ofReal_pow, Complex.sq_norm, Complex.mul_conj]

/-- Spectral facts for the larger eigenvalue of `[[P, ·], [·, R]]` with off-diagonal mass `w₁w₂c²`. -/
theorem top_facts {w1 w2 G11 G22 c : ℝ} (hw1 : 0 ≤ w1) (hw2 : 0 ≤ w2) :
    let P := w1 * G11; let R := w2 * G22
    let Λ := top (P + R) (w1 * w2 * (G11 * G22 - c ^ 2))
    P ≤ Λ ∧ R ≤ Λ ∧ (Λ - P) * (Λ - R) = w1 * w2 * c ^ 2 := by
  intro P R Λ
  have hdisc : (P + R) ^ 2 - 4 * (w1 * w2 * (G11 * G22 - c ^ 2))
      = (P - R) ^ 2 + 4 * (w1 * w2) * c ^ 2 := by simp only [P, R]; ring
  have hd0 : 0 ≤ (P + R) ^ 2 - 4 * (w1 * w2 * (G11 * G22 - c ^ 2)) := by
    rw [hdisc]; positivity
  have hsq : |P - R| ≤ √((P + R) ^ 2 - 4 * (w1 * w2 * (G11 * G22 - c ^ 2))) := by
    rw [← Real.sqrt_sq_eq_abs]; apply Real.sqrt_le_sqrt; rw [hdisc]
    have : 0 ≤ 4 * (w1 * w2) * c ^ 2 := by positivity
    linarith
  have hroot := top_root hd0
  have e : Λ = ((P + R) + √((P + R) ^ 2 - 4 * (w1 * w2 * (G11 * G22 - c ^ 2)))) / 2 := rfl
  refine ⟨?_, ?_, ?_⟩
  · rw [e]; have := le_abs_self (P - R); linarith
  · rw [e]; have := neg_abs_le (P - R); linarith
  · have : Λ ^ 2 - (P + R) * Λ + w1 * w2 * (G11 * G22 - c ^ 2) = 0 := hroot
    simp only [P, R] at this ⊢; linear_combination this

theorem amgm_step {w1 w2 n1 n2 c P R Λ : ℝ} (hw1 : 0 ≤ w1) (hw2 : 0 ≤ w2) (hn1 : 0 ≤ n1)
    (hn2 : 0 ≤ n2) (hc : 0 ≤ c) (hP : P ≤ Λ) (hR : R ≤ Λ)
    (hprod : (Λ - P) * (Λ - R) = w1 * w2 * c ^ 2) :
    2 * (w1 * w2 * n1 * n2 * c) ≤ w1 * n1 ^ 2 * (Λ - P) + w2 * n2 ^ 2 * (Λ - R) := by
  set A := w1 * n1 ^ 2 * (Λ - P)
  set B := w2 * n2 ^ 2 * (Λ - R)
  set E := w1 * w2 * n1 * n2 * c
  have hA : 0 ≤ A := by have : 0 ≤ Λ - P := by linarith
                        positivity
  have hB : 0 ≤ B := by have : 0 ≤ Λ - R := by linarith
                        positivity
  have hE : 0 ≤ E := by positivity
  have hAB : A * B = E ^ 2 := by
    simp only [A, B, E]
    have : w1 * n1 ^ 2 * (Λ - P) * (w2 * n2 ^ 2 * (Λ - R))
        = w1 * w2 * n1 ^ 2 * n2 ^ 2 * ((Λ - P) * (Λ - R)) := by ring
    rw [this, hprod]; ring
  nlinarith [sq_nonneg (A - B)]

/-- **Exact maximum of two weighted functionals.** For vectors `p q` and weights `w₁ w₂ ≥ 0`,
the largest value of `w₁ |⟨p, ψ⟩|² + w₂ |⟨q, ψ⟩|²` over `‖ψ‖ ≤ 1` is the larger root of
`λ² - (w₁G₁₁ + w₂G₂₂) λ + w₁w₂ (G₁₁G₂₂ - |G₁₂|²)`, where `G` is the Gram matrix. -/
theorem two_functional {ι : Type*} [Fintype ι] (p q : ι → ℂ) {w1 w2 : ℝ} (hw1 : 0 ≤ w1)
    (hw2 : 0 ≤ w2) :
    IsGreatest {r | ∃ ψ : ι → ℂ, ∑ i, ‖ψ i‖ ^ 2 ≤ 1 ∧
        r = w1 * ‖∑ i, p i * ψ i‖ ^ 2 + w2 * ‖∑ i, q i * ψ i‖ ^ 2}
      (top (w1 * ∑ i, ‖p i‖ ^ 2 + w2 * ∑ i, ‖q i‖ ^ 2)
        (w1 * w2 * ((∑ i, ‖p i‖ ^ 2) * (∑ i, ‖q i‖ ^ 2) - ‖∑ i, p i * conj (q i)‖ ^ 2))) := by
  set G11 := ∑ i, ‖p i‖ ^ 2 with hG11d
  set G22 := ∑ i, ‖q i‖ ^ 2 with hG22d
  set G12 := ∑ i, p i * conj (q i) with hG12d
  have hG11 : 0 ≤ G11 := Finset.sum_nonneg fun i _ => by positivity
  have hG22 : 0 ≤ G22 := Finset.sum_nonneg fun i _ => by positivity
  obtain ⟨hP, hR, hprod⟩ := top_facts (G11 := G11) (G22 := G22) (c := ‖G12‖) hw1 hw2
  set Λ := top (w1 * G11 + w2 * G22) (w1 * w2 * (G11 * G22 - ‖G12‖ ^ 2)) with hΛ
  have hΛ0 : 0 ≤ Λ := le_trans (by positivity) hP
  have cG11 : ((G11 : ℝ) : ℂ) = ∑ i, p i * conj (p i) := by
    simp only [G11]; push_cast; exact Finset.sum_congr rfl fun i _ => cast_sq_norm _
  have cG22 : ((G22 : ℝ) : ℂ) = ∑ i, q i * conj (q i) := by
    simp only [G22]; push_cast; exact Finset.sum_congr rfl fun i _ => cast_sq_norm _
  constructor
  · -- attainment
    rcases eq_or_lt_of_le hΛ0 with h0 | hpos
    · refine ⟨0, by simp, ?_⟩
      simp [← h0]
    · -- an eigenvector `(c₁, c₂)` of `diag(w) · Gram`
      obtain ⟨c1, c2, hne, e1, e2⟩ : ∃ c1 c2 : ℂ, (c1 ≠ 0 ∨ c2 ≠ 0) ∧
          (w1 : ℂ) * (c1 * G11 + c2 * G12) = Λ * c1 ∧
          (w2 : ℂ) * (c1 * conj G12 + c2 * G22) = Λ * c2 := by
        have hprodC : ((Λ : ℂ) - w1 * G11) * (Λ - w2 * G22) = w1 * w2 * (G12 * conj G12) := by
          rw [← cast_sq_norm]; exact_mod_cast hprod
        by_cases hA : Λ - w1 * G11 = 0
        · by_cases hB : Λ - w2 * G22 = 0
          · refine ⟨1, 0, Or.inl one_ne_zero, ?_, ?_⟩
            · have : (Λ : ℂ) = w1 * G11 := by exact_mod_cast (sub_eq_zero.1 hA)
              rw [this]; ring
            · have hz : w1 * w2 * ‖G12‖ ^ 2 = 0 := by rw [← hprod, hA, zero_mul]
              have hw1p : 0 < w1 := by
                rcases eq_or_lt_of_le hw1 with h | h
                · rw [← h] at hA; simp at hA; linarith
                · exact h
              have h4 : w2 * ‖G12‖ ^ 2 = 0 := by
                have := hz; rw [mul_assoc] at this
                exact (mul_eq_zero.1 this).resolve_left hw1p.ne'
              have h3 : w2 = 0 ∨ G12 = 0 := by
                rcases mul_eq_zero.1 h4 with h | h
                · exact Or.inl h
                · exact Or.inr (norm_eq_zero.1 ((pow_eq_zero_iff two_ne_zero).1 h))
              have h2 : (w2 : ℂ) * conj G12 = 0 := by rcases h3 with h | h <;> simp [h]
              linear_combination h2
          · refine ⟨((Λ : ℂ) - w2 * G22), (w2 : ℂ) * conj G12, Or.inl ?_, ?_, ?_⟩
            · exact_mod_cast hB
            · linear_combination (-1 : ℂ) * hprodC
            · ring
        · refine ⟨(w1 : ℂ) * G12, (Λ : ℂ) - w1 * G11, Or.inr ?_, ?_, ?_⟩
          · exact_mod_cast hA
          · ring
          · linear_combination (-1 : ℂ) * hprodC
      set ψ : ι → ℂ := fun i => c1 * conj (p i) + c2 * conj (q i) with hψ
      have ha1 : ∑ i, p i * ψ i = c1 * G11 + c2 * G12 := by
        rw [cG11, hG12d, Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
        exact Finset.sum_congr rfl fun i _ => by simp only [ψ]; ring
      have ha2 : ∑ i, q i * ψ i = c1 * conj G12 + c2 * G22 := by
        rw [cG22, hG12d, map_sum, Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
        exact Finset.sum_congr rfl fun i _ => by simp only [ψ, map_mul, Complex.conj_conj]; ring
      set a1 := ∑ i, p i * ψ i
      set a2 := ∑ i, q i * ψ i
      set N := ∑ i, ‖ψ i‖ ^ 2 with hN
      set S := w1 * ‖a1‖ ^ 2 + w2 * ‖a2‖ ^ 2 with hS
      have cN : (N : ℂ) = conj c1 * a1 + conj c2 * a2 := by
        simp only [N]; push_cast
        rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [cast_sq_norm]; simp only [ψ, map_add, map_mul, Complex.conj_conj]; ring
      have hSN : S = Λ * N := by
        apply Complex.ofReal_injective
        rw [hS]; push_cast
        rw [cast_sq_norm, cast_sq_norm, cN]
        have e1' : (w1 : ℂ) * a1 = Λ * c1 := by rw [ha1]; exact e1
        have e2' : (w2 : ℂ) * a2 = Λ * c2 := by rw [ha2]; exact e2
        have hc : conj (Λ : ℂ) = Λ := Complex.conj_ofReal _
        have hN' : conj (N : ℂ) = N := Complex.conj_ofReal _
        rw [cN, map_add, map_mul, map_mul, Complex.conj_conj, Complex.conj_conj] at hN'
        calc (w1 : ℂ) * (a1 * conj a1) + w2 * (a2 * conj a2)
            = (w1 * a1) * conj a1 + (w2 * a2) * conj a2 := by ring
          _ = Λ * (c1 * conj a1 + c2 * conj a2) := by rw [e1', e2']; ring
          _ = Λ * (conj c1 * a1 + conj c2 * a2) := by rw [← hN']
      have hN0 : 0 < N := by
        rcases eq_or_lt_of_le (Finset.sum_nonneg fun i _ => by positivity : (0:ℝ) ≤ N) with h | h
        · exfalso
          have hS0 : S = 0 := by rw [hSN, show N = 0 from h.symm, mul_zero]
          have t1 : w1 * ‖a1‖ ^ 2 = 0 := by
            have : 0 ≤ w1 * ‖a1‖ ^ 2 := by positivity
            have : 0 ≤ w2 * ‖a2‖ ^ 2 := by positivity
            linarith
          have t2 : w2 * ‖a2‖ ^ 2 = 0 := by
            have : 0 ≤ w1 * ‖a1‖ ^ 2 := by positivity
            have : 0 ≤ w2 * ‖a2‖ ^ 2 := by positivity
            linarith
          have z1 : (w1 : ℂ) * a1 = 0 := by
            rcases mul_eq_zero.1 t1 with h | h
            · simp [h]
            · simp [norm_eq_zero.1 (pow_eq_zero_iff (n := 2) (by norm_num) |>.1 h)]
          have z2 : (w2 : ℂ) * a2 = 0 := by
            rcases mul_eq_zero.1 t2 with h | h
            · simp [h]
            · simp [norm_eq_zero.1 (pow_eq_zero_iff (n := 2) (by norm_num) |>.1 h)]
          have hl : (Λ : ℂ) ≠ 0 := by exact_mod_cast hpos.ne'
          rw [ha1] at z1; rw [ha2] at z2
          rw [e1] at z1; rw [e2] at z2
          rcases hne with h1 | h1
          · exact h1 ((mul_eq_zero.1 z1).resolve_left hl)
          · exact h1 ((mul_eq_zero.1 z2).resolve_left hl)
        · exact h
      -- normalize
      set k : ℝ := (√N)⁻¹ with hk
      have hk2 : k ^ 2 * N = 1 := by
        rw [hk, inv_pow, Real.sq_sqrt hN0.le, inv_mul_cancel₀ hN0.ne']
      refine ⟨fun i => (k : ℂ) * ψ i, ?_, ?_⟩
      · simp only [norm_mul, Complex.norm_real, Real.norm_eq_abs, mul_pow, sq_abs]
        rw [← Finset.mul_sum]; exact hk2.le
      · have r1 : ∑ i, p i * ((k : ℂ) * ψ i) = k * a1 := by
          rw [Finset.mul_sum]; exact Finset.sum_congr rfl fun i _ => by ring
        have r2 : ∑ i, q i * ((k : ℂ) * ψ i) = k * a2 := by
          rw [Finset.mul_sum]; exact Finset.sum_congr rfl fun i _ => by ring
        rw [r1, r2]
        simp only [norm_mul, Complex.norm_real, Real.norm_eq_abs, mul_pow, sq_abs]
        have : w1 * (k ^ 2 * ‖a1‖ ^ 2) + w2 * (k ^ 2 * ‖a2‖ ^ 2) = k ^ 2 * S := by rw [hS]; ring
        rw [this, hSN]; nlinarith [hk2]
  · -- upper bound
    rintro r ⟨ψ, hψ, rfl⟩
    set a1 := ∑ i, p i * ψ i
    set a2 := ∑ i, q i * ψ i
    set N := ∑ i, ‖ψ i‖ ^ 2
    set S := w1 * ‖a1‖ ^ 2 + w2 * ‖a2‖ ^ 2 with hS
    have hS0 : 0 ≤ S := by positivity
    have hN0 : 0 ≤ N := Finset.sum_nonneg fun i _ => by positivity
    set φ : ι → ℂ := fun i => (w1 : ℂ) * conj a1 * p i + (w2 : ℂ) * conj a2 * q i
    have hφψ : ∑ i, φ i * ψ i = (S : ℂ) := by
      simp only [φ, S]; push_cast; rw [cast_sq_norm, cast_sq_norm]
      have : ∑ i, ((w1 : ℂ) * conj a1 * p i + (w2 : ℂ) * conj a2 * q i) * ψ i
          = (w1 : ℂ) * conj a1 * a1 + (w2 : ℂ) * conj a2 * a2 := by
        simp only [a1, a2, Finset.mul_sum, ← Finset.sum_add_distrib]
        exact Finset.sum_congr rfl fun i _ => by ring
      rw [this]; ring
    have term : ∀ i, (‖φ i‖ : ℂ) ^ 2
        = ((w1 : ℂ) ^ 2 * (a1 * conj a1)) * (p i * conj (p i))
          + ((w2 : ℂ) ^ 2 * (a2 * conj a2)) * (q i * conj (q i))
          + ((w1 : ℂ) * w2 * (conj a1 * a2)) * (p i * conj (q i))
          + ((w1 : ℂ) * w2 * (a1 * conj a2)) * conj (p i * conj (q i)) := by
      intro i; rw [cast_sq_norm]
      simp only [φ, map_add, map_mul, Complex.conj_conj, Complex.conj_ofReal]; ring
    have hsum : ∑ i, (‖φ i‖ : ℂ) ^ 2
        = ((w1 : ℂ) ^ 2 * (a1 * conj a1)) * G11 + ((w2 : ℂ) ^ 2 * (a2 * conj a2)) * G22
          + ((w1 : ℂ) * w2 * (conj a1 * a2)) * G12 + ((w1 : ℂ) * w2 * (a1 * conj a2)) * conj G12 := by
      rw [Finset.sum_congr rfl (fun i _ => term i), Finset.sum_add_distrib, Finset.sum_add_distrib,
        Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.mul_sum, ← Finset.mul_sum,
        ← Finset.mul_sum, cG11, cG22, hG12d]
      simp only [map_sum]
    have hφ : ∑ i, ‖φ i‖ ^ 2
        = w1 ^ 2 * ‖a1‖ ^ 2 * G11 + w2 ^ 2 * ‖a2‖ ^ 2 * G22
          + 2 * (w1 * w2) * (conj a1 * a2 * G12).re := by
      apply Complex.ofReal_injective
      push_cast
      rw [Complex.re_eq_add_conj, hsum, cast_sq_norm, cast_sq_norm]
      simp only [map_mul, Complex.conj_conj]
      ring
    have hre : (conj a1 * a2 * G12).re ≤ ‖a1‖ * ‖a2‖ * ‖G12‖ := by
      refine le_trans (Complex.re_le_norm _) (le_of_eq ?_)
      simp
    have key : ∑ i, ‖φ i‖ ^ 2 ≤ Λ * S := by
      rw [hφ]
      have := amgm_step hw1 hw2 (norm_nonneg a1) (norm_nonneg a2) (norm_nonneg G12) hP hR hprod
      have hw : 0 ≤ 2 * (w1 * w2) := by positivity
      nlinarith [mul_le_mul_of_nonneg_left hre hw]
    have cs : S ^ 2 ≤ (∑ i, ‖φ i‖ ^ 2) * N := by
      have h1 : S = ‖∑ i, φ i * ψ i‖ := by rw [hφψ, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg hS0]
      have h2 : ‖∑ i, φ i * ψ i‖ ≤ ∑ i, ‖φ i‖ * ‖ψ i‖ :=
        le_trans (norm_sum_le _ _) (le_of_eq (Finset.sum_congr rfl fun i _ => norm_mul _ _))
      have h3 := Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (fun i => ‖φ i‖) (fun i => ‖ψ i‖)
      have h4 : 0 ≤ S := hS0
      calc S ^ 2 ≤ (∑ i, ‖φ i‖ * ‖ψ i‖) ^ 2 := by
            rw [h1]; exact pow_le_pow_left₀ (norm_nonneg _) h2 2
        _ ≤ _ := h3
    rcases eq_or_lt_of_le hS0 with h | h
    · show S ≤ Λ; linarith
    · show S ≤ Λ
      have h7 : (∑ i, ‖φ i‖ ^ 2) * N ≤ (Λ * S) * N := mul_le_mul_of_nonneg_right key hN0
      have h8 : S * S ≤ S * (Λ * N) := by nlinarith
      have h9 : S ≤ Λ * N := le_of_mul_le_mul_left h8 h
      calc S ≤ Λ * N := h9
        _ ≤ Λ * 1 := mul_le_mul_of_nonneg_left hψ hΛ0
        _ = Λ := mul_one _

/-! ## Endpoint cases -/

/-- Zero bias: the transfer does not depend on the phase. -/
theorem lam_bias_zero (t x : ℝ) : lam t 0 x = lam t 0 1 := by
  unfold lam trT detD; ring_nf

/-- The entire alphabet (`t = 1`, which forces `b = 0`): the value is `1`. -/
theorem lam_full (x : ℝ) : lam 1 0 x = 1 := by
  unfold lam top trT detD; norm_num

/-- A single sign on `G` (`b = 1`): the value at `x = 1` is `2 - t`, so the bound `2` is sharp. -/
theorem lam_single_sign {t : ℝ} (ht : t ≤ 2) : lam t 1 1 = 2 - t := by
  unfold lam top trT detD
  have e : (4 - 3 * t - 2 * t * 1 ^ 2 + 2 * 1 * (2 * t - 1) * 1) ^ 2
      - 4 * ((1 - 1 ^ 2) * ((1 - t) * (3 - t) - t ^ 2 * 1 ^ 2 + 2 * t * 1 * 1)) = (2 - t) ^ 2 := by ring
  rw [e, Real.sqrt_sq (by linarith)]; ring

/-! ## The compressed cell -/

section Cell

open ShrincsReview.CompressedQueryWeight

variable {α : Type*} [Fintype α] [DecidableEq α]

/-- `U(z)`: the query `L Z L` on the orthogonal complement of `u`, multiplication by `z` on `u`.
Here `W = ℂ` and `σ` is a real sign pattern. -/
def Uz (L : (Option α → ℂ) →ₗ[ℂ] (Option α → ℂ)) (σ : α → ℝ) (z : ℂ) (ψ : Option α → ℂ) :
    Option α → ℂ :=
  query L (fun y => (σ y : ℂ)) (ψ - unif (uAmp ψ)) + z • unif (uAmp ψ)

/-- `P`: projection onto the letters of `G`. -/
def projG (G : Finset α) (ψ : Option α → ℂ) : Option α → ℂ
  | none => 0
  | some y => if y ∈ G then ψ (some y) else 0

/-- `I - P`: the empty symbol and the letters outside `G`. -/
def projGc (G : Finset α) (ψ : Option α → ℂ) : Option α → ℂ
  | none => ψ none
  | some y => if y ∈ G then 0 else ψ (some y)

/-- Values `‖P U(z) (I - P) ψ‖²` over the unit ball. -/
def transferSet (L : (Option α → ℂ) →ₗ[ℂ] (Option α → ℂ)) (σ : α → ℝ) (z : ℂ) (G : Finset α) :
    Set ℝ :=
  {r | ∃ ψ : Option α → ℂ, nsq ψ ≤ 1 ∧ r = nsq (projG G (Uz L σ z (projGc G ψ)))}

/-- The squared operator norm `‖P U(z) (I - P)‖²` (the supremum of `transferSet`). -/
def transfer (L : (Option α → ℂ) →ₗ[ℂ] (Option α → ℂ)) (σ : α → ℝ) (z : ℂ) (G : Finset α) : ℝ :=
  sSup (transferSet L σ z G)

/-- `t = |G| / m`. -/
def tG (G : Finset α) : ℝ := (G.card : ℝ) / Fintype.card α

/-- The mean sign on `G`. -/
def bias (σ : α → ℝ) (G : Finset α) : ℝ := (∑ y ∈ G, σ y) / G.card

/-- The sign of the mean, `+1` at zero. -/
def sgn (r : ℝ) : ℝ := if 0 ≤ r then 1 else -1

theorem sgn_sq (r : ℝ) : sgn r ^ 2 = 1 := by unfold sgn; split_ifs <;> norm_num

theorem abs_mul_sgn (r : ℝ) : |r| * sgn r = r := by
  unfold sgn; split_ifs with h
  · rw [abs_of_nonneg h, mul_one]
  · rw [abs_of_neg (lt_of_not_ge h)]; ring

theorem sum_out {R : Type*} [AddCommGroup R] (G : Finset α) (F : α → R) :
    ∑ x, (if x ∈ G then 0 else F x) = ∑ x, F x - ∑ x ∈ G, F x := by
  have : ∑ x, F x = ∑ x, ((if x ∈ G then F x else 0) + (if x ∈ G then 0 else F x)) :=
    Finset.sum_congr rfl fun x _ => by split_ifs <;> simp
  rw [this, Finset.sum_add_distrib, Finset.sum_ite_mem, Finset.univ_inter]; abel

/-- `top (τ T) (τ² D) = τ · top T D` for `τ ≥ 0`. -/
theorem top_scale {τ : ℝ} (hτ : 0 ≤ τ) (T D : ℝ) : top (τ * T) (τ ^ 2 * D) = τ * top T D := by
  unfold top
  have : (τ * T) ^ 2 - 4 * (τ ^ 2 * D) = τ ^ 2 * (T ^ 2 - 4 * D) := by ring
  rw [this, Real.sqrt_mul (sq_nonneg τ), Real.sqrt_sq hτ]; ring

section Main

variable [Nonempty α] {L : (Option α → ℂ) →ₗ[ℂ] (Option α → ℂ)} {σ : α → ℝ} {G : Finset α}
  {z : ℂ}

/-- **Coefficients.** On a letter `y ∈ G`,
`U(z) (I-P) ψ` has coefficient `κ (σ_y A + C)` with `A = a - κ S`, `C = κ (z S - S_σ)`. -/
theorem Uz_some (hL : IsExchange L) (hbal : ∑ y, σ y = 0) (ψ : Option α → ℂ) {y : α}
    (hy : y ∈ G) :
    Uz L σ z (projGc G ψ) (some y)
      = (κ α : ℂ) * ((σ y : ℂ) * (ψ none - (κ α : ℂ) * ∑ x, projGc G ψ (some x))
          + (κ α : ℂ) * (z * ∑ x, projGc G ψ (some x)
              - ∑ x, (σ x : ℂ) * projGc G ψ (some x))) := by
  set φ := projGc G ψ with hφ
  set ψ' := φ - unif (uAmp φ) with hψ'
  have hbalC : ∑ y, (σ y : ℂ) = 0 := by exact_mod_cast hbal
  have hu : uAmp φ = (κ α : ℂ) * ∑ x, φ (some x) := by rw [uAmp_apply, smul_eq_mul]
  have hs : ∀ x, ψ' (some x) = φ (some x) - (κ α : ℂ) * ((κ α : ℂ) * ∑ x, φ (some x)) := by
    intro x; simp only [ψ', Pi.sub_apply, unif, smul_eq_mul, hu]
  have hsum : ∑ x, ψ' (some x) = 0 := by
    simp only [hs, Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
    have := card_mul_κ_mul_κ (α := α)
    linear_combination (-(∑ x, φ (some x))) * this
  have hq := query_some hL hbalC hsum y
  have hn : ψ' none = ψ none := by simp [ψ', φ, projGc, unif]
  have hσs : ∑ x, (σ x : ℂ) • ψ' (some x) = ∑ x, (σ x : ℂ) * φ (some x) := by
    simp only [hs, smul_eq_mul, mul_sub, Finset.sum_sub_distrib, ← Finset.sum_mul, hbalC,
      zero_mul, sub_zero]
  have hφy : φ (some y) = 0 := by simp [φ, projGc, hy]
  simp only [Uz, Pi.add_apply, Pi.smul_apply, smul_eq_mul]
  rw [hq, hσs, hn, hs, hφy]
  simp only [unif, smul_eq_mul, hu]
  ring


/-- The functional `A + C` as a vector. -/
def pvec (G : Finset α) (σ : α → ℝ) (z : ℂ) : Option α → ℂ
  | none => 1
  | some x => if x ∈ G then 0 else (κ α : ℂ) * (z - 1 - σ x)

/-- The functional `C - A` as a vector. -/
def qvec (G : Finset α) (σ : α → ℝ) (z : ℂ) : Option α → ℂ
  | none => -1
  | some x => if x ∈ G then 0 else (κ α : ℂ) * (z + 1 - σ x)

omit [Fintype α] [DecidableEq α] [Nonempty α] in
theorem sum_sigma_le (hσ : ∀ y, σ y = 1 ∨ σ y = -1) (s : Finset α) :
    |∑ y ∈ s, σ y| ≤ s.card := by
  calc |∑ y ∈ s, σ y| ≤ ∑ y ∈ s, |σ y| := Finset.abs_sum_le_sum_abs _ _
    _ = ∑ y ∈ s, (1 : ℝ) := Finset.sum_congr rfl fun y _ => by rcases hσ y with h | h <;> simp [h]
    _ = s.card := by simp

theorem norm_sign_add (A C : ℂ) {s : ℝ} (hs : s = 1 ∨ s = -1) :
    ‖(s : ℂ) * A + C‖ ^ 2 = (1 + s) / 2 * ‖A + C‖ ^ 2 + (1 - s) / 2 * ‖C - A‖ ^ 2 := by
  rcases hs with rfl | rfl
  · simp only [Complex.ofReal_one, one_mul]; ring
  · rw [show ((-1 : ℝ) : ℂ) * A + C = C - A by push_cast; ring]; ring

/-- The transfer value as two weighted functionals. -/
theorem nsq_transfer (hL : IsExchange L) (hσ : ∀ y, σ y = 1 ∨ σ y = -1) (hbal : ∑ y, σ y = 0)
    (ψ : Option α → ℂ) :
    nsq (projG G (Uz L σ z (projGc G ψ)))
      = κ α ^ 2 * ((G.card + ∑ y ∈ G, σ y) / 2) * ‖∑ o, pvec G σ z o * ψ o‖ ^ 2
        + κ α ^ 2 * ((G.card - ∑ y ∈ G, σ y) / 2) * ‖∑ o, qvec G σ z o * ψ o‖ ^ 2 := by
  set S := ∑ x, projGc G ψ (some x) with hS
  set Sσ := ∑ x, (σ x : ℂ) * projGc G ψ (some x) with hSσ
  set A := ψ none - (κ α : ℂ) * S
  set C := (κ α : ℂ) * (z * S - Sσ)
  have hp1 : ∀ x, pvec G σ z (some x) * ψ (some x)
      = (κ α : ℂ) * (z - 1) * projGc G ψ (some x) - (κ α : ℂ) * ((σ x : ℂ) * projGc G ψ (some x)) := by
    intro x; simp only [pvec, projGc]; split_ifs <;> ring
  have hq1 : ∀ x, qvec G σ z (some x) * ψ (some x)
      = (κ α : ℂ) * (z + 1) * projGc G ψ (some x) - (κ α : ℂ) * ((σ x : ℂ) * projGc G ψ (some x)) := by
    intro x; simp only [qvec, projGc]; split_ifs <;> ring
  have hAC : ∑ o, pvec G σ z o * ψ o = A + C := by
    rw [Fintype.sum_option]
    simp only [hp1, Finset.sum_sub_distrib, ← Finset.mul_sum, ← hS, ← hSσ]
    simp only [pvec, A, C]; ring
  have hCA : ∑ o, qvec G σ z o * ψ o = C - A := by
    rw [Fintype.sum_option]
    simp only [hq1, Finset.sum_sub_distrib, ← Finset.mul_sum, ← hS, ← hSσ]
    simp only [qvec, A, C]; ring
  rw [hAC, hCA, nsq_eq]
  have hnone : projG G (Uz L σ z (projGc G ψ)) none = 0 := rfl
  have hsome : ∀ y, ‖projG G (Uz L σ z (projGc G ψ)) (some y)‖ ^ 2
      = if y ∈ G then κ α ^ 2 * ((1 + σ y) / 2 * ‖A + C‖ ^ 2 + (1 - σ y) / 2 * ‖C - A‖ ^ 2)
        else 0 := by
    intro y
    simp only [projG]
    split_ifs with hy
    · rw [Uz_some hL hbal ψ hy]
      rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg κ_nonneg, mul_pow]
      congr 1
      exact norm_sign_add A C (hσ y)
    · simp
  rw [hnone, norm_zero, Finset.sum_congr rfl fun y _ => hsome y, Finset.sum_ite_mem,
    Finset.univ_inter]
  have e : ∀ y, κ α ^ 2 * ((1 + σ y) / 2 * ‖A + C‖ ^ 2 + (1 - σ y) / 2 * ‖C - A‖ ^ 2)
      = κ α ^ 2 / 2 * (‖A + C‖ ^ 2 + ‖C - A‖ ^ 2)
        + σ y * (κ α ^ 2 / 2 * (‖A + C‖ ^ 2 - ‖C - A‖ ^ 2)) := by intro y; ring
  simp only [e, Finset.sum_add_distrib, ← Finset.sum_mul, Finset.sum_const, nsmul_eq_mul]
  ring

theorem norm_sq_shift (X Y s : ℝ) (hXY : X ^ 2 + Y ^ 2 = 1) (hs : s ^ 2 = 1) (c : ℝ) :
    ‖(⟨X, Y⟩ : ℂ) + c - s‖ ^ 2 = 2 + c ^ 2 + 2 * c * X - 2 * s * (X + c) := by
  rw [Complex.sq_norm, Complex.normSq_apply]
  simp only [Complex.add_re, Complex.sub_re, Complex.ofReal_re, Complex.add_im, Complex.sub_im,
    Complex.ofReal_im]
  linear_combination hXY + hs

omit [Nonempty α] in
theorem gram11 (hσ : ∀ y, σ y = 1 ∨ σ y = -1) (hbal : ∑ y, σ y = 0) (hz : ‖z‖ = 1) :
    ∑ o, ‖pvec G σ z o‖ ^ 2
      = 1 + κ α ^ 2 * ((Fintype.card α - G.card) * (3 - 2 * z.re)
          + 2 * (z.re - 1) * ∑ y ∈ G, σ y) := by
  have hXY : z.re ^ 2 + z.im ^ 2 = 1 := by
    have := Complex.sq_norm z; rw [hz, Complex.normSq_apply] at this; nlinarith
  have hx : ∀ x, ‖pvec G σ z (some x)‖ ^ 2
      = if x ∈ G then 0 else κ α ^ 2 * (3 - 2 * z.re - 2 * σ x * (z.re - 1)) := by
    intro x; simp only [pvec]; split_ifs
    · simp
    · rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg κ_nonneg, mul_pow]
      have h2 : σ x ^ 2 = 1 := by rcases hσ x with h | h <;> simp [h]
      have := norm_sq_shift z.re z.im (σ x) hXY h2 (-1)
      simp only [Complex.eta] at this
      rw [show z - 1 - (σ x : ℂ) = z + ((-1 : ℝ) : ℂ) - σ x by push_cast; ring, this]; ring
  rw [Fintype.sum_option, Finset.sum_congr rfl fun x _ => hx x, sum_out]
  simp only [pvec, norm_one, one_pow]
  simp only [← Finset.mul_sum, Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ,
    nsmul_eq_mul, ← Finset.sum_mul, hbal]
  ring

omit [Nonempty α] in
theorem gram22 (hσ : ∀ y, σ y = 1 ∨ σ y = -1) (hbal : ∑ y, σ y = 0) (hz : ‖z‖ = 1) :
    ∑ o, ‖qvec G σ z o‖ ^ 2
      = 1 + κ α ^ 2 * ((Fintype.card α - G.card) * (3 + 2 * z.re)
          + 2 * (z.re + 1) * ∑ y ∈ G, σ y) := by
  have hXY : z.re ^ 2 + z.im ^ 2 = 1 := by
    have := Complex.sq_norm z; rw [hz, Complex.normSq_apply] at this; nlinarith
  have hx : ∀ x, ‖qvec G σ z (some x)‖ ^ 2
      = if x ∈ G then 0 else κ α ^ 2 * (3 + 2 * z.re - 2 * σ x * (z.re + 1)) := by
    intro x; simp only [qvec]; split_ifs
    · simp
    · rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, abs_of_nonneg κ_nonneg, mul_pow]
      have h2 : σ x ^ 2 = 1 := by rcases hσ x with h | h <;> simp [h]
      have := norm_sq_shift z.re z.im (σ x) hXY h2 1
      simp only [Complex.eta] at this
      rw [show z + 1 - (σ x : ℂ) = z + ((1 : ℝ) : ℂ) - σ x by push_cast; ring, this]; ring
  rw [Fintype.sum_option, Finset.sum_congr rfl fun x _ => hx x, sum_out]
  simp only [qvec, norm_neg, norm_one, one_pow]
  simp only [← Finset.mul_sum, Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ,
    nsmul_eq_mul, ← Finset.sum_mul, hbal]
  ring

omit [Nonempty α] in
theorem gram12 (hσ : ∀ y, σ y = 1 ∨ σ y = -1) (hbal : ∑ y, σ y = 0) (hz : ‖z‖ = 1) :
    ‖∑ o, pvec G σ z o * conj (qvec G σ z o)‖ ^ 2
      = (-1 + κ α ^ 2 * ((Fintype.card α - G.card) + 2 * z.re * ∑ y ∈ G, σ y)) ^ 2
        + (2 * κ α ^ 2 * (Fintype.card α - G.card) * z.im) ^ 2 := by
  have hXY : z.re ^ 2 + z.im ^ 2 = 1 := by
    have := Complex.sq_norm z; rw [hz, Complex.normSq_apply] at this; nlinarith
  have hre : ∀ x, (pvec G σ z (some x) * conj (qvec G σ z (some x))).re
      = if x ∈ G then 0 else κ α ^ 2 - (2 * κ α ^ 2 * z.re) * σ x := by
    intro x; simp only [pvec, qvec]; split_ifs
    · simp
    · have h2 : σ x ^ 2 = 1 := by rcases hσ x with h | h <;> simp [h]
      simp only [map_mul, Complex.conj_ofReal, Complex.mul_re, Complex.mul_im, Complex.ofReal_re,
        Complex.ofReal_im, Complex.sub_re, Complex.add_re, Complex.sub_im, Complex.add_im,
        Complex.conj_re, Complex.conj_im, Complex.one_re, Complex.one_im, map_sub, map_add,
        map_one]
      linear_combination κ α ^ 2 * (hXY + h2)
  have him : ∀ x, (pvec G σ z (some x) * conj (qvec G σ z (some x))).im
      = if x ∈ G then 0 else 2 * κ α ^ 2 * z.im := by
    intro x; simp only [pvec, qvec]; split_ifs
    · simp
    · simp only [map_mul, Complex.conj_ofReal, Complex.mul_re, Complex.mul_im, Complex.ofReal_re,
        Complex.ofReal_im, Complex.sub_re, Complex.add_re, Complex.sub_im, Complex.add_im,
        Complex.conj_re, Complex.conj_im, Complex.one_re, Complex.one_im, map_sub, map_add,
        map_one]
      ring
  rw [Complex.sq_norm, Complex.normSq_apply, Complex.re_sum, Complex.im_sum, Fintype.sum_option,
    Fintype.sum_option, Finset.sum_congr rfl fun x _ => hre x,
    Finset.sum_congr rfl fun x _ => him x, sum_out, sum_out]
  simp only [pvec, qvec, map_neg, map_one, mul_neg, mul_one, Complex.neg_re, Complex.one_re,
    Complex.neg_im, Complex.one_im, neg_zero]
  simp only [Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ, nsmul_eq_mul,
    ← Finset.mul_sum, hbal]
  ring

/-- The cell parameters are feasible: `t > 0`, `b ∈ [0,1]` and `t b ≤ 1 - t`. -/
theorem feas_cell (hσ : ∀ y, σ y = 1 ∨ σ y = -1) (hbal : ∑ y, σ y = 0) (hG : G.Nonempty) :
    Feas (tG G) |bias σ G| := by
  have hg : (0 : ℝ) < G.card := by exact_mod_cast hG.card_pos
  have hm : (0 : ℝ) < Fintype.card α := by exact_mod_cast Fintype.card_pos
  have h1 := sum_sigma_le hσ G
  have h2 : |∑ y ∈ G, σ y| ≤ (Fintype.card α : ℝ) - G.card := by
    have e : ∑ y ∈ G, σ y = -∑ y ∈ Gᶜ, σ y := by
      have := Finset.sum_compl_add_sum G σ; rw [hbal] at this; linarith
    rw [e, abs_neg]
    refine le_trans (sum_sigma_le hσ Gᶜ) (le_of_eq ?_)
    rw [Finset.card_compl, Nat.cast_sub (Finset.card_le_univ G)]
  have hb : |bias σ G| = |∑ y ∈ G, σ y| / G.card := by
    rw [bias, abs_div, abs_of_pos hg]
  refine ⟨by unfold tG; positivity, abs_nonneg _, ?_, ?_⟩
  · rw [hb, div_le_one hg]; exact h1
  · rw [hb]; unfold tG
    rw [show (G.card : ℝ) / Fintype.card α * (|∑ y ∈ G, σ y| / G.card)
        = |∑ y ∈ G, σ y| / Fintype.card α by field_simp]
    rw [div_le_iff₀ hm, sub_mul, div_mul_cancel₀ _ hm.ne', one_mul]; linarith

theorem trT_sgn (t μ X : ℝ) :
    trT t |μ| (sgn μ * X) = 4 - 3 * t - 2 * t * μ ^ 2 + 2 * μ * (2 * t - 1) * X := by
  have h1 := abs_mul_sgn μ; have h2 := sq_abs μ
  unfold trT; linear_combination (-2 * t) * h2 + (2 * (2 * t - 1) * X) * h1

theorem detD_sgn (t μ X : ℝ) :
    detD t |μ| (sgn μ * X)
      = (1 - μ ^ 2) * ((1 - t) * (3 - t) - t ^ 2 * μ ^ 2 + 2 * t * μ * X) := by
  have h1 := abs_mul_sgn μ; have h2 := sq_abs μ
  unfold detD
  linear_combination (-((1 - t) * (3 - t) - t ^ 2 * |μ| ^ 2 + 2 * t * |μ| * (sgn μ * X))
      - (1 - μ ^ 2) * t ^ 2) * h2 + ((1 - μ ^ 2) * 2 * t * X) * h1

/-- **The transfer for every unit phase.** `‖P U(z) (I - P)‖² = t · λ(t, b, Re(s z))`: the set of
values `‖P U(z) (I - P) ψ‖²` over `‖ψ‖ ≤ 1` has this greatest element. -/
theorem transfer_isGreatest (hL : IsExchange L) (hσ : ∀ y, σ y = 1 ∨ σ y = -1)
    (hbal : ∑ y, σ y = 0) (hG : G.Nonempty) (hz : ‖z‖ = 1) :
    IsGreatest (transferSet L σ z G)
      (tG G * lam (tG G) |bias σ G| ((sgn (bias σ G) : ℂ) * z).re) := by
  have hg : (0 : ℝ) < G.card := by exact_mod_cast hG.card_pos
  have hm : (0 : ℝ) < Fintype.card α := by exact_mod_cast Fintype.card_pos
  have hXY : z.re ^ 2 + z.im ^ 2 = 1 := by
    have := Complex.sq_norm z; rw [hz, Complex.normSq_apply] at this; nlinarith
  set τ := tG G with hτd
  set μ := bias σ G with hμd
  set Ssum := ∑ y ∈ G, σ y with hSs
  have hkm : (Fintype.card α : ℝ) * κ α ^ 2 = 1 := card_mul_κ_sq
  have hτ : κ α ^ 2 * G.card = τ := by
    rw [hτd, tG, κ_sq]; field_simp
  have hν : κ α ^ 2 * Ssum = τ * μ := by
    rw [hτd, hμd, hSs, tG, bias, κ_sq]; field_simp
  have h1 := sum_sigma_le hσ G
  have hw1 : 0 ≤ κ α ^ 2 * ((G.card + Ssum) / 2) := by
    have : -(G.card : ℝ) ≤ Ssum := (abs_le.1 h1).1
    have : 0 ≤ (G.card + Ssum) / 2 := by linarith
    positivity
  have hw2 : 0 ≤ κ α ^ 2 * ((G.card - Ssum) / 2) := by
    have : Ssum ≤ G.card := (abs_le.1 h1).2
    have : 0 ≤ (G.card - Ssum) / 2 := by linarith
    positivity
  have hset : transferSet L σ z G = {r | ∃ ψ : Option α → ℂ, ∑ o, ‖ψ o‖ ^ 2 ≤ 1 ∧
      r = κ α ^ 2 * ((G.card + Ssum) / 2) * ‖∑ o, pvec G σ z o * ψ o‖ ^ 2
        + κ α ^ 2 * ((G.card - Ssum) / 2) * ‖∑ o, qvec G σ z o * ψ o‖ ^ 2} := by
    ext r; simp only [transferSet, Set.mem_setOf_eq, nsq_transfer hL hσ hbal]; rfl
  have h2 := two_functional (pvec G σ z) (qvec G σ z) hw1 hw2
  rw [← hset, gram11 hσ hbal hz, gram22 hσ hbal hz, gram12 hσ hbal hz] at h2
  convert h2 using 1
  have e11 : 1 + κ α ^ 2 * ((Fintype.card α - G.card) * (3 - 2 * z.re) + 2 * (z.re - 1) * Ssum)
      = 1 + (1 - τ) * (3 - 2 * z.re) + 2 * (z.re - 1) * (τ * μ) := by
    rw [← hν, ← hτ]; linear_combination (3 - 2 * z.re) * hkm
  have e22 : 1 + κ α ^ 2 * ((Fintype.card α - G.card) * (3 + 2 * z.re) + 2 * (z.re + 1) * Ssum)
      = 1 + (1 - τ) * (3 + 2 * z.re) + 2 * (z.re + 1) * (τ * μ) := by
    rw [← hν, ← hτ]; linear_combination (3 + 2 * z.re) * hkm
  have e12 : (-1 + κ α ^ 2 * ((Fintype.card α - G.card) + 2 * z.re * Ssum)) ^ 2
        + (2 * κ α ^ 2 * (Fintype.card α - G.card) * z.im) ^ 2
      = (-τ + 2 * (τ * μ) * z.re) ^ 2 + (2 * (1 - τ) * z.im) ^ 2 := by
    have a : κ α ^ 2 * ((Fintype.card α - G.card) + 2 * z.re * Ssum) = (1 - τ) + 2 * z.re * (τ * μ) := by
      rw [← hν, ← hτ]; linear_combination hkm
    have b : 2 * κ α ^ 2 * (Fintype.card α - G.card) * z.im = 2 * (1 - τ) * z.im := by
      rw [← hτ]; linear_combination (2 * z.im) * hkm
    rw [a, b]; ring
  have ew1 : κ α ^ 2 * ((G.card + Ssum) / 2) = (τ + τ * μ) / 2 := by rw [← hν, ← hτ]; ring
  have ew2 : κ α ^ 2 * ((G.card - Ssum) / 2) = (τ - τ * μ) / 2 := by rw [← hν, ← hτ]; ring
  rw [e11, e22, e12, ew1, ew2]
  have hre : ((sgn μ : ℂ) * z).re = sgn μ * z.re := Complex.re_ofReal_mul _ _
  rw [hre, lam, ← top_scale (by rw [hτd]; unfold tG; positivity), trT_sgn, detD_sgn]
  congr 1
  · ring
  · linear_combination (τ ^ 2 * (1 - μ ^ 2) * (1 - τ) ^ 2) * hXY

/-- `‖P U(z) (I - P)‖² = t · λ(t, b, Re(s z))`. -/
theorem transfer_eq (hL : IsExchange L) (hσ : ∀ y, σ y = 1 ∨ σ y = -1) (hbal : ∑ y, σ y = 0)
    (hG : G.Nonempty) (hz : ‖z‖ = 1) :
    transfer L σ z G = tG G * lam (tG G) |bias σ G| ((sgn (bias σ G) : ℂ) * z).re :=
  (transfer_isGreatest hL hσ hbal hG hz).csSup_eq

theorem norm_sgn (r : ℝ) : ‖(sgn r : ℂ)‖ = 1 := by unfold sgn; split_ifs <;> simp

/-- At `z = s` the phase variable is `x = 1`. -/
theorem transfer_sign (hL : IsExchange L) (hσ : ∀ y, σ y = 1 ∨ σ y = -1) (hbal : ∑ y, σ y = 0)
    (hG : G.Nonempty) :
    transfer L σ (sgn (bias σ G)) G = tG G * lam (tG G) |bias σ G| 1 := by
  rw [transfer_eq hL hσ hbal hG (norm_sgn _)]
  congr 2
  rw [← Complex.ofReal_mul, Complex.ofReal_re, ← sq, sgn_sq]

/-- **Minimization.** `z = s` minimizes `‖P U(z) (I - P)‖²` over the unit circle. -/
theorem transfer_min (hL : IsExchange L) (hσ : ∀ y, σ y = 1 ∨ σ y = -1) (hbal : ∑ y, σ y = 0)
    (hG : G.Nonempty) (hz : ‖z‖ = 1) :
    transfer L σ (sgn (bias σ G)) G ≤ transfer L σ z G := by
  have hF := feas_cell hσ hbal hG
  rw [transfer_sign hL hσ hbal hG, transfer_eq hL hσ hbal hG hz]
  apply mul_le_mul_of_nonneg_left _ hF.t_pos.le
  apply lam_one_le hF
  · have := Complex.abs_re_le_norm ((sgn (bias σ G) : ℂ) * z)
    rw [norm_mul, norm_sgn, hz, one_mul] at this; linarith [le_abs_self ((sgn (bias σ G) : ℂ) * z).re]

/-- **The bound** `‖P U(s) (I - P)‖² ≤ t · max(1 + b, 3(1 - b))`. -/
theorem transfer_sign_le (hL : IsExchange L) (hσ : ∀ y, σ y = 1 ∨ σ y = -1)
    (hbal : ∑ y, σ y = 0) (hG : G.Nonempty) :
    transfer L σ (sgn (bias σ G)) G
      ≤ tG G * max (1 + |bias σ G|) (3 * (1 - |bias σ G|)) := by
  have hF := feas_cell hσ hbal hG
  rw [transfer_sign hL hσ hbal hG]
  exact mul_le_mul_of_nonneg_left (lam_one_le_max (b := |bias σ G|) hF.t_pos.le) hF.t_pos.le

/-- The bound is strict for every cell. -/
theorem transfer_sign_lt (hL : IsExchange L) (hσ : ∀ y, σ y = 1 ∨ σ y = -1)
    (hbal : ∑ y, σ y = 0) (hG : G.Nonempty) :
    transfer L σ (sgn (bias σ G)) G
      < tG G * max (1 + |bias σ G|) (3 * (1 - |bias σ G|)) := by
  have hF := feas_cell hσ hbal hG
  rw [transfer_sign hL hσ hbal hG]
  exact mul_lt_mul_of_pos_left (lam_one_lt_max hF.t_pos hF.b_nonneg hF.b_le) hF.t_pos

end Main

end Cell

end ShrincsReview.PhaseChoice

/-! ## Axiom report (printed by the build) -/

open ShrincsReview.PhaseChoice in
#print axioms transfer_isGreatest
open ShrincsReview.PhaseChoice in
#print axioms transfer_eq
open ShrincsReview.PhaseChoice in
#print axioms transfer_min
open ShrincsReview.PhaseChoice in
#print axioms transfer_sign_le
open ShrincsReview.PhaseChoice in
#print axioms transfer_sign_lt
open ShrincsReview.PhaseChoice in
#print axioms lam_one_le
open ShrincsReview.PhaseChoice in
#print axioms lam_one_le_max
open ShrincsReview.PhaseChoice in
#print axioms lam_one_lt_max
open ShrincsReview.PhaseChoice in
#print axioms lam_one_tendsto
open ShrincsReview.PhaseChoice in
#print axioms two_functional
open ShrincsReview.PhaseChoice in
#print axioms lam_bias_zero
open ShrincsReview.PhaseChoice in
#print axioms lam_full
open ShrincsReview.PhaseChoice in
#print axioms lam_single_sign
