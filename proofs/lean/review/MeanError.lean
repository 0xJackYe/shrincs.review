-- SPDX-License-Identifier: MIT
-- PRF-000001, TASK-030521. An original finite ensemble argument.
import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

open scoped BigOperators ComplexConjugate InnerProductSpace
/-!
For a fixed final test, a bound on the displacement of the mean vector
lower-bounds the length of its failure component. Weighted variance
converts this to a lower bound on the average failure probability.
All phases refer to vectors in the same space.
-/

namespace MeanError

noncomputable section

/-- Averages of vectors with nonnegative weights of total mass one. -/
private theorem norm_mean_sq_le {ι E : Type*} [Fintype ι]
    [NormedAddCommGroup E] [NormedSpace ℝ E] (a : ι → ℝ) (x : ι → E)
    (ha : ∀ i, 0 ≤ a i) (ht : ∑ i, a i = 1) :
    ‖∑ i, a i • x i‖ ^ 2 ≤ ∑ i, a i * ‖x i‖ ^ 2 := by
  let m := ∑ i, a i * ‖x i‖
  have hb : ‖∑ i, a i • x i‖ ≤ m := by
    refine (norm_sum_le _ _).trans (le_of_eq ?_)
    exact Finset.sum_congr rfl fun i _ => by rw [norm_smul, Real.norm_eq_abs, abs_of_nonneg (ha i)]
  refine ((sq_le_sq₀ (norm_nonneg _) ((norm_nonneg _).trans hb)).2 hb).trans ?_
  have h : 0 ≤ ∑ i, a i * ‖x i‖ ^ 2 - 2 * m * m + m ^ 2 := by
    calc
      0 ≤ ∑ i, a i * (‖x i‖ - m) ^ 2 :=
        Finset.sum_nonneg (fun i _ => mul_nonneg (ha i) (sq_nonneg _))
      _ = ∑ i, (a i * ‖x i‖ ^ 2 - 2 * m * (a i * ‖x i‖) + a i * m ^ 2) :=
        Finset.sum_congr rfl fun i _ => by ring
      _ = _ := by
        rw [Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum,
          ← Finset.sum_mul, ht, one_mul]
  linarith

variable {ι E : Type*} [Fintype ι] [NormedAddCommGroup E] [InnerProductSpace ℂ E]

/-- The complementary component is orthogonal to the range. -/
def IsTest (P : E →ₗ[ℂ] E) : Prop := ∀ x y, ⟪x - P x, P y⟫_ℂ = 0

private theorem split (P : E →ₗ[ℂ] E) (hP : IsTest P) (x : E) :
    ‖P x‖ ^ 2 + ‖x - P x‖ ^ 2 = ‖x‖ ^ 2 := by
  have e := norm_add_sq_eq_norm_sq_add_norm_sq_of_inner_eq_zero _ _ (hP x x)
  rw [sub_add_cancel] at e
  simpa only [sq, add_comm] using e.symm

/-- One-sided success bound with arbitrary real probability weights. -/
theorem weighted (P : E →ₗ[ℂ] E) (hP : IsTest P)
    (v : E) (u : ι → E) (a : ι → ℝ) {M : ℝ}
    (hv : ‖v‖ = 1) (hu : ∀ i, ‖u i‖ = 1)
    (ha : ∀ i, 0 ≤ a i) (ht : ∑ i, a i = 1)
    (he : ‖∑ i, a i • (u i - v)‖ ≤ M) :
    ∑ i, a i * ‖P (u i)‖ ^ 2 ≤ 1 - (max 0 (√(1 - ‖P v‖ ^ 2) - M)) ^ 2 := by
  let Q : E →ₗ[ℂ] E := LinearMap.id - P
  have part (x : E) : ‖P x‖ ^ 2 + ‖Q x‖ ^ 2 = ‖x‖ ^ 2 := split P hP x
  have contract (x : E) : ‖Q x‖ ≤ ‖x‖ :=
    (sq_le_sq₀ (norm_nonneg _) (norm_nonneg _)).1 (by linarith [part x, sq_nonneg ‖P x‖])
  have hQ : √(1 - ‖P v‖ ^ 2) = ‖Q v‖ := by
    have t := part v
    rw [hv] at t
    rw [show 1 - ‖P v‖ ^ 2 = ‖Q v‖ ^ 2 by linarith, Real.sqrt_sq (norm_nonneg _)]
  have hc := (contract _).trans he
  rw [map_sum] at hc
  simp_rw [LinearMap.map_smul_of_tower, map_sub, smul_sub] at hc
  rw [Finset.sum_sub_distrib, ← Finset.sum_smul, ht, one_smul] at hc
  let b := ∑ i, a i • Q (u i)
  have hlow : max 0 (√(1 - ‖P v‖ ^ 2) - M) ≤ ‖b‖ := by
    rw [hQ]
    apply max_le (norm_nonneg _)
    have htri := norm_sub_le b (b - Q v)
    rw [sub_sub_cancel] at htri
    exact sub_le_iff_le_add.mpr (htri.trans (add_le_add_right hc _))
  have hj := ((sq_le_sq₀ (le_max_left 0 _) (norm_nonneg b)).2 hlow).trans
    (norm_mean_sq_le a (fun i => Q (u i)) ha ht)
  have mass : ∑ i, a i * ‖P (u i)‖ ^ 2 + ∑ i, a i * ‖Q (u i)‖ ^ 2 = 1 := by
    rw [← Finset.sum_add_distrib]
    exact (Finset.sum_congr rfl fun i _ => by
      rw [← mul_add, part, hu i, one_pow, mul_one]).trans ht
  linarith


/-- In particular, the standard orthogonal projection meets our hypothesis. -/
theorem star_isTest (U : Submodule ℂ E) [U.HasOrthogonalProjection] :
    IsTest U.starProjection.toLinearMap := by
  intro x y
  exact Submodule.starProjection_inner_eq_zero x (U.starProjection y)
    (Submodule.starProjection_apply_mem _ _)

/-- A strict upper bound for the success of a fixed binary test. -/
theorem strict (P : E →ₗ[ℂ] E) (hP : IsTest P)
    (v : E) (u : ι → E) (a : ι → ℝ) {M pMax : ℝ}
    (hv : ‖v‖ = 1) (hu : ∀ i, ‖u i‖ = 1)
    (ha : ∀ i, 0 ≤ a i) (ht : ∑ i, a i = 1)
    (he : ‖∑ i, a i • (u i - v)‖ ≤ M)
    (hp : ‖P v‖ ^ 2 ≤ pMax) (hs : pMax + M ^ 2 < 1) :
    ∑ i, a i * ‖P (u i)‖ ^ 2 < 1 := by
  have gap : 0 < √(1 - ‖P v‖ ^ 2) - M := by
    have h : 0 ≤ 1 - ‖P v‖ ^ 2 := by linarith [sq_nonneg M]
    have hM : 0 ≤ M := (norm_nonneg _).trans he
    apply sub_pos.mpr
    by_contra! hle
    have hsq := (sq_le_sq₀ (Real.sqrt_nonneg _) hM).2 hle
    rw [Real.sq_sqrt h] at hsq
    linarith
  have pos : 0 < (max 0 (√(1 - ‖P v‖ ^ 2) - M)) ^ 2 := pow_pos (lt_max_of_lt_right gap) 2
  exact lt_of_le_of_lt (weighted P hP v u a hv hu ha ht he) (sub_lt_self _ pos)

/-- A concrete two-dimensional complex space with its Euclidean norm. -/
abbrev Plane := EuclideanSpace ℂ (Fin 2)

/-- Projection onto the first coordinate. -/
def accept : Plane →ₗ[ℂ] Plane where
  toFun x := !₂[x 0, 0]
  map_add' x y := by ext i; fin_cases i <;> simp
  map_smul' c x := by ext i; fin_cases i <;> simp

/-- The two coordinates are orthogonal. -/
theorem accept_isTest : IsTest accept := by
  intro x y
  simp [PiLp.inner_apply, Fin.sum_univ_two, accept]

private def point (x y z : ℝ) : Plane :=
  !₂[⟨x, y⟩, (z : ℂ)]

private theorem point_sq (x y z : ℝ) :
    ‖point x y z‖ ^ 2 = x ^ 2 + y ^ 2 + z ^ 2 := by
  simp [point, EuclideanSpace.norm_sq_eq, Fin.sum_univ_two, Complex.sq_norm,
    Complex.normSq_apply]
  ring

private theorem accept_sq (x y z : ℝ) :
    ‖accept (point x y z)‖ ^ 2 = x ^ 2 + y ^ 2 := by
  simp [point, accept, EuclideanSpace.norm_sq_eq, Fin.sum_univ_two, Complex.sq_norm,
    Complex.normSq_apply]
  ring

private theorem mean_shift (x y z t : ℝ) :
    (1/2 : ℝ) • (point x y z - point x 0 t) +
    (1/2 : ℝ) • (point x (-y) z - point x 0 t) = point 0 0 (z-t) := by
  ext i
  fin_cases i <;> apply Complex.ext <;> simp [point, Complex.real_smul]
  ring


/-- Two points, each of weight one half, attain the bound for every permitted pair.
The opposite imaginary parts let us keep the acceptance coordinate of the mean. -/
theorem sharp {p M : ℝ} (hp : 0 ≤ p) (hp' : p ≤ 1) (hM : 0 ≤ M) :
    ∃ (v : Plane) (u : Bool → Plane) (a : Bool → ℝ),
        ‖v‖ = 1 ∧ (∀ i, ‖u i‖ = 1) ∧ (∀ i, 0 ≤ a i) ∧ (∑ i, a i = 1) ∧
        ‖accept v‖ ^ 2 = p ∧ ‖∑ i, a i • (u i - v)‖ ≤ M ∧
        ∑ i, a i * ‖accept (u i)‖ ^ 2 = 1 - (max 0 (√(1-p) - M)) ^ 2 := by
  let x := √p
  let t := √(1-p)
  let z := max 0 (t - M)
  let y := √(1-p - z ^ 2)
  have hx : x ^ 2 = p := Real.sq_sqrt hp
  have ht : t ^ 2 = 1 - p := Real.sq_sqrt (sub_nonneg.mpr hp')
  have t0 : 0 ≤ t := Real.sqrt_nonneg _
  have z0 : 0 ≤ z := le_max_left _ _
  have zt : z ≤ t := max_le t0 (sub_le_self _ hM)
  have rem : 1-p - z ^ 2 ≥ 0 :=
    sub_nonneg.mpr (((sq_le_sq₀ z0 t0).2 zt).trans_eq ht)
  have hy : y ^ 2 = 1-p - z ^ 2 := Real.sq_sqrt rem
  have unit (w : Plane) (hw : ‖w‖ ^ 2 = 1) : ‖w‖ = 1 := by
    rw [← Real.sqrt_sq (norm_nonneg w), hw, Real.sqrt_one]
  refine ⟨point x 0 t, (fun i => if i then point x y z else point x (-y) z),
          (fun _ => 1 / 2), unit _ ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · rw [point_sq, hx, ht]
    ring
  · intro i
    apply unit
    cases i <;> simp [point_sq, hx, hy] <;> ring
  · exact fun _ => by norm_num
  · rw [Fintype.sum_bool]
    norm_num
  · rw [accept_sq, hx]
    ring
  · rw [Fintype.sum_bool]
    change ‖(1/2 : ℝ) • (point x y z - point x 0 t) +
      (1/2 : ℝ) • (point x (-y) z - point x 0 t)‖ ≤ M
    rw [mean_shift, ← sq_le_sq₀ (norm_nonneg _) hM, point_sq]
    have lo : t - M ≤ z := le_max_right _ _
    have bd := (sq_le_sq₀ (sub_nonneg.mpr zt) hM).2 (show t - z ≤ M by linarith)
    linarith
  · rw [Fintype.sum_bool]
    change 1/2 * ‖accept (point x y z)‖ ^ 2 + 1/2 * ‖accept (point x (-y) z)‖ ^ 2 =
      1 - z ^ 2
    rw [accept_sq, accept_sq, neg_sq, hx, hy]
    ring


/-- For the two scalar inputs, strictness has an exact threshold.
Together with sharp this also deals with equality in the threshold. -/
theorem threshold {p M : ℝ} (hp : p ≤ 1) (hM : 0 ≤ M) :
    1 - (max 0 (√(1-p) - M)) ^ 2 < 1 ↔ p + M ^ 2 < 1 := by
  have h := Real.sq_sqrt (sub_nonneg.mpr hp)
  have hs : 0 ≤ √(1-p) := Real.sqrt_nonneg _
  constructor
  · intro hlt
    have lt : M < √(1-p) := by
      by_contra! hle
      rw [max_eq_left (sub_nonpos.mpr hle)] at hlt
      linarith
    have lt2 := (sq_lt_sq₀ hM hs).2 lt
    linarith
  · intro hlt
    have lt : M < √(1-p) := (sq_lt_sq₀ hM hs).1 (by linarith)
    rw [max_eq_right (sub_nonneg.mpr lt.le)]
    exact sub_lt_self _ (pow_pos (sub_pos.mpr lt) 2)

/-- The specialization assumes the mean vector estimate. It does not derive it. -/
theorem after_queries (P : E →ₗ[ℂ] E) (hP : IsTest P)
    (v : E) (u : ι → E) (a : ι → ℝ) {q N pMax : ℝ}
    (_hq : 0 ≤ q) (_hN : 0 < N)
    (hv : ‖v‖ = 1) (hu : ∀ i, ‖u i‖ = 1)
    (ha : ∀ i, 0 ≤ a i) (ht : ∑ i, a i = 1)
    (he : ‖∑ i, a i • (u i - v)‖ ≤ 2 * q ^ 2 / N)
    (hp : ‖P v‖ ^ 2 ≤ pMax) (hs : pMax + 4 * q ^ 4 / N ^ 2 < 1) :
    ∑ i, a i * ‖P (u i)‖ ^ 2 < 1 := by
  apply strict P hP v u a hv hu ha ht he hp
  rw [div_pow, show (2 * q ^ 2) ^ 2 = 4 * q ^ 4 by ring]
  exact hs

end
end MeanError
