import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Inverse
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum

/-!
# Angles in a finite query comparison

The real inner product retains relative phases. The two runs may change
spaces at each step. The query cost uses the reference input to that step.
-/

noncomputable section
open Real
open scoped InnerProductSpace

namespace QueryAngle

section Sphere

variable {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]

private lemma residual {x y : E} (hx : ‖x‖ = 1) (hy : ‖y‖ = 1) :
    ‖x - ⟪x, y⟫_ℝ • y‖ = sin (arccos ⟪x, y⟫_ℝ) := by
  rw [sin_arccos, ← Real.sqrt_sq (norm_nonneg (x - _)), norm_sub_sq_real,
    real_inner_smul_right, norm_smul, Real.norm_eq_abs, hx, hy, mul_one, sq_abs]
  congr 1
  ring

private lemma sphere {x y z : E} (hx : ‖x‖ = 1) (hy : ‖y‖ = 1) (hz : ‖z‖ = 1) :
    arccos ⟪x, z⟫_ℝ ≤ arccos ⟪x, y⟫_ℝ + arccos ⟪z, y⟫_ℝ := by
  by_cases h : arccos ⟪x, y⟫_ℝ + arccos ⟪z, y⟫_ℝ ≤ π
  · have hx' := abs_real_inner_le_norm x y
    have hz' := abs_real_inner_le_norm z y
    rw [hx, hy, one_mul, abs_le] at hx'
    rw [hz, hy, one_mul, abs_le] at hz'
    have lower := (abs_le.mp (abs_real_inner_le_norm
      (x - ⟪x, y⟫_ℝ • y) (z - ⟪z, y⟫_ℝ • y))).1
    rw [residual hx hy, residual hz hy, inner_sub_left, inner_sub_right,
      real_inner_smul_right, real_inner_smul_left, inner_sub_right,
      real_inner_smul_right, real_inner_self_eq_norm_sq, hy, real_inner_comm z y] at lower
    refine (arccos_le_arccos ?_).trans (arccos_cos
      (add_nonneg (arccos_nonneg _) (arccos_nonneg _)) h).le
    rw [cos_add, cos_arccos hx'.1 hx'.2, cos_arccos hz'.1 hz'.2]
    linarith
  · exact (arccos_le_pi _).trans (le_of_not_ge h)

end Sphere

variable {E F : Type*} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
  [NormedAddCommGroup F] [InnerProductSpace ℂ F]

/-- Spherical angle for unit vectors, with the phase of each vector fixed -/
def theta (x y : E) := arccos (⟪x, y⟫_ℂ).re

/-- The triangle inequality on the underlying real unit sphere -/
theorem triangle {x y z : E} (hx : ‖x‖ = 1) (hy : ‖y‖ = 1) (hz : ‖z‖ = 1) :
    theta x z ≤ theta x y + theta y z := by
  letI := InnerProductSpace.rclikeToReal ℂ E
  have h := sphere hx hy hz
  rw [real_inner_comm y z] at h
  exact h

/-- An orthogonal projector, specified by its range and residual being orthogonal -/
structure Projector (H : Type*) [NormedAddCommGroup H] [InnerProductSpace ℂ H] where
  proj : H →ₗ[ℂ] H
  idem : ∀ x, proj (proj x) = proj x
  orth : ∀ x y, ⟪proj x, y - proj y⟫_ℂ = 0

/-- Squared norm of the selected component -/
def weight (P : Projector E) (x : E) := ‖P.proj x‖ ^ 2

/-- Angle made with the failure subspace, expressed by the success weight -/
def alpha (P : Projector E) (x : E) := arcsin (√(weight P x))

private lemma split_norm (P : Projector E) {x : E} (hx : ‖x‖ = 1) :
    ‖P.proj x‖ ^ 2 + ‖x - P.proj x‖ ^ 2 = 1 := by
  have h := norm_add_sq_eq_norm_sq_add_norm_sq_of_inner_eq_zero _ _ (P.orth x x)
  rw [add_sub_cancel, hx, one_mul] at h
  simpa only [sq] using h.symm

private lemma proj_le (P : Projector E) {x : E} (hx : ‖x‖ = 1) : ‖P.proj x‖ ≤ 1 := by
  nlinarith [split_norm P hx, sq_nonneg ‖x - P.proj x‖]

private lemma sin_alpha (P : Projector E) {x : E} (hx : ‖x‖ = 1) :
    sin (alpha P x) = ‖P.proj x‖ := by
  rw [alpha, weight, sqrt_sq (norm_nonneg _), sin_arcsin _ (proj_le P hx)]
  exact le_trans (by norm_num) (norm_nonneg _)

private lemma cos_alpha (P : Projector E) {x : E} (hx : ‖x‖ = 1) :
    cos (alpha P x) = ‖x - P.proj x‖ := by
  rw [alpha, weight, sqrt_sq (norm_nonneg _), cos_arcsin,
    ← eq_sub_of_add_eq' (split_norm P hx), sqrt_sq (norm_nonneg _)]

/-- One query pair with common input and output spaces -/
structure Query (H K : Type*) [NormedAddCommGroup H] [InnerProductSpace ℂ H]
    [NormedAddCommGroup K] [InnerProductSpace ℂ K] where
  U : H →ₗᵢ[ℂ] K
  V : H →ₗᵢ[ℂ] K
  D : Projector H
  agree : ∀ x, U (x - D.proj x) = V (x - D.proj x)

private lemma chord (q : Query E F) (v : E) :
    ‖q.U v - q.V v‖ ≤ 2 * ‖q.D.proj v‖ := by
  have h := q.agree v
  rw [map_sub, map_sub] at h
  rw [sub_eq_sub_iff_sub_eq_sub.mp h]
  simpa only [LinearIsometry.norm_map, two_mul] using
    norm_sub_le (q.U (q.D.proj v)) (q.V (q.D.proj v))

private lemma cost (q : Query E F) {v : E} (hv : ‖v‖ = 1) :
    theta (q.U v) (q.V v) ≤ 2 * alpha q.D v := by
  have c := (sq_le_sq₀ (norm_nonneg _) (by positivity)).mpr (chord q v)
  rw [norm_sub_sq (𝕜 := ℂ), q.U.norm_map, q.V.norm_map, hv] at c
  change (1 : ℝ) ^ 2 - 2 * (⟪q.U v, q.V v⟫_ℂ).re + 1 ^ 2 ≤ _ at c
  have lo : 0 ≤ alpha q.D v := arcsin_nonneg.mpr (sqrt_nonneg _)
  have hi : alpha q.D v ≤ π / 2 := arcsin_le_pi_div_two _
  refine (arccos_le_arccos ?_).trans (arccos_cos (by linarith : 0 ≤ 2 * alpha q.D v)
    (by linarith)).le
  rw [cos_two_mul', cos_alpha q.D hv, sin_alpha q.D hv]
  linarith [split_norm q.D hv]

/-- Only the reference state enters the cost of replacing the query -/
theorem oneQuery (q : Query E F) {x v : E} (hx : ‖x‖ = 1) (hv : ‖v‖ = 1) :
    theta (q.U x) (q.V v) ≤ theta x v + 2 * alpha q.D v := by
  have h := triangle ((q.U.norm_map x).trans hx) ((q.U.norm_map v).trans hv)
    ((q.V.norm_map v).trans hv)
  have he : theta (q.U x) (q.U v) = theta x v := by
    rw [theta, q.U.inner_map_map, theta]
  rw [he] at h
  exact h.trans (add_le_add_left (cost q hv) _)

private lemma testAngle (P : Projector E) {x v : E} (hx : ‖x‖ = 1) (hv : ‖v‖ = 1) :
    alpha P x ≤ alpha P v + theta x v := by
  have hsplit : ⟪x, v⟫_ℂ =
      ⟪P.proj x, P.proj v⟫_ℂ + ⟪x - P.proj x, v - P.proj v⟫_ℂ := by
    have h : ⟪x - P.proj x, P.proj v⟫_ℂ = 0 := by
      rw [← inner_conj_symm, P.orth, map_zero]
    have k := P.orth x v
    rw [inner_sub_right] at k
    rw [inner_sub_right, h, sub_zero, inner_sub_left, sub_eq_zero.mp k]
    ring
  have hc : (⟪x, v⟫_ℂ).re ≤ cos (alpha P x - alpha P v) := by
    rw [hsplit, Complex.add_re, cos_sub, cos_alpha P hx, cos_alpha P hv,
      sin_alpha P hx, sin_alpha P hv, add_comm]
    exact add_le_add (re_inner_le_norm (𝕜 := ℂ) _ _) (re_inner_le_norm (𝕜 := ℂ) _ _)
  by_cases h : alpha P v ≤ alpha P x
  · have hu : alpha P x ≤ π / 2 := arcsin_le_pi_div_two _
    have hl : 0 ≤ alpha P v := arcsin_nonneg.mpr (sqrt_nonneg _)
    have hd := arccos_le_arccos hc
    rw [arccos_cos (sub_nonneg.mpr h) (by linarith [pi_pos])] at hd
    unfold theta
    linarith
  · exact (le_of_not_ge h).trans (le_add_of_nonneg_right (arccos_nonneg _))

/-- A common test turns an angle budget into a one-sided probability bound -/
theorem test (P : Projector E) {x v : E} (hx : ‖x‖ = 1) (hv : ‖v‖ = 1)
    {b : ℝ} (hb : theta x v ≤ b) :
    weight P x ≤ sin (min (π / 2) (alpha P v + b)) ^ 2 := by
  have h := (testAngle P hx hv).trans (add_le_add_left hb _)
  have hs := sin_le_sin_of_le_of_le_pi_div_two (neg_pi_div_two_le_arcsin _)
    (min_le_left _ _) (le_min (arcsin_le_pi_div_two _) h)
  change sin (alpha P x) ≤ _ at hs
  rw [sin_alpha P hx] at hs
  exact (sq_le_sq₀ (norm_nonneg _) ((norm_nonneg _).trans hs)).mpr hs

private lemma accumulate {n : ℕ} (d : Fin (n + 1) → ℝ) (c : Fin n → ℝ)
    {a : ℝ} (h₀ : d 0 ≤ a) (step : ∀ j, d j.succ ≤ d j.castSucc + 2 * c j) :
    d (Fin.last n) ≤ a + 2 * ∑ j, c j := by
  have h := Finset.sum_le_sum (s := Finset.univ) (fun j _ => step j)
  rw [Finset.sum_add_distrib, ← Finset.mul_sum] at h
  have e := (Fin.sum_univ_succ d).symm.trans (Fin.sum_univ_castSucc d)
  linarith

section Runs

variable {n : ℕ} {H : Fin (n + 1) → Type*}
  [∀ i, NormedAddCommGroup (H i)] [∀ i, InnerProductSpace ℂ (H i)]

private lemma unitRun (x : ∀ i, H i)
    (U : ∀ j : Fin n, H j.castSucc →ₗᵢ[ℂ] H j.succ)
    (hx : ‖x 0‖ = 1) (step : ∀ j, x j.succ = U j (x j.castSucc)) :
    ∀ i, ‖x i‖ = 1 := by
  intro i
  induction i using Fin.induction with
  | zero => exact hx
  | succ j ih => rw [step, LinearIsometry.norm_map, ih]

/-- Both bounds for a finite sequence of paired queries, including the empty sequence

The states at time j have a common space H j. The angle bound needs no
upper restriction on a, so it applies in particular throughout [0, π]
-/
theorem comparison (x v : ∀ i, H i)
    (q : ∀ j : Fin n, Query (H j.castSucc) (H j.succ))
    (hx : ‖x 0‖ = 1) (hv : ‖v 0‖ = 1)
    (hu : ∀ j, x j.succ = (q j).U (x j.castSucc))
    (hw : ∀ j, v j.succ = (q j).V (v j.castSucc))
    (a : ℝ) (ha : theta (x 0) (v 0) ≤ a) (P : Projector (H (Fin.last n))) :
    let w := fun j : Fin n => weight (q j).D (v j.castSucc)
    let p := weight P (v (Fin.last n))
    theta (x (Fin.last n)) (v (Fin.last n)) ≤ min π (a + 2 * ∑ j, arcsin (√(w j))) ∧
    weight P (x (Fin.last n)) ≤
      sin (min (π / 2) (arcsin (√p) + a + 2 * ∑ j, arcsin (√(w j)))) ^ 2 := by
  have ux := unitRun x (fun j => (q j).U) hx hu
  have uv := unitRun v (fun j => (q j).V) hv hw
  have h := accumulate (fun i => theta (x i) (v i))
    (fun j => alpha (q j).D (v j.castSucc)) ha (by
      intro j
      dsimp only
      rw [hu j, hw j]
      exact oneQuery (q j) (ux _) (uv _))
  refine ⟨le_min (arccos_le_pi _) h, ?_⟩
  dsimp only
  rw [add_assoc]
  exact test P (ux _) (uv _) h

end Runs

/-- A zero reference weight makes the two maps identical on this input -/
theorem zeroWeight (q : Query E F) (v : E) (h : weight q.D v = 0) : q.U v = q.V v := by
  have hd := norm_eq_zero.mp (sq_eq_zero_iff.mp h)
  simpa only [hd, sub_zero] using q.agree v

/-- At weight one the cost reaches the whole angular range -/
theorem fullWeight (P : Projector E) (v : E) (h : weight P v = 1) :
    2 * alpha P v = π := by
  rw [alpha, h, sqrt_one, arcsin_one]
  ring

/-- The upper bound stays at one throughout the saturated regime -/
theorem saturated {s : ℝ} (h : π / 2 ≤ s) : sin (min (π / 2) s) ^ 2 = 1 := by
  rw [min_eq_left h, sin_pi_div_two, one_pow]

/-- With no queries only the initial comparison remains -/
theorem emptyRun {x v : E} (hx : ‖x‖ = 1) (hv : ‖v‖ = 1)
    (a : ℝ) (ha : theta x v ≤ a) (P : Projector E) :
    theta x v ≤ min π a ∧ weight P x ≤ sin (min (π / 2) (alpha P v + a)) ^ 2 := by
  simpa [alpha] using comparison (n := 0) (H := fun _ => E) (fun _ => x) (fun _ => v)
    (fun j => Fin.elim0 j) hx hv (fun j => Fin.elim0 j) (fun j => Fin.elim0 j) a ha P

namespace Plane

/-- A two-dimensional complex register -/
abbrev Space := EuclideanSpace ℂ (Fin 2)

/-- Real coordinates embedded in the complex register -/
def vec (r s : ℝ) : Space := WithLp.toLp 2 ![(r : ℂ), (s : ℂ)]

private lemma dot (a b c d : ℝ) : ⟪vec a b, vec c d⟫_ℂ = ↑(a * c + b * d) := by
  simp [vec, PiLp.inner_apply, Fin.sum_univ_two, RCLike.inner_apply, mul_comm]

private lemma vec_unit {a b : ℝ} (h : a ^ 2 + b ^ 2 = 1) : ‖vec a b‖ = 1 := by
  have e : ‖vec a b‖ ^ 2 = 1 := by
    rw [EuclideanSpace.norm_sq_eq, Fin.sum_univ_two]
    simpa [vec, Complex.norm_real, Real.norm_eq_abs, sq_abs] using h
  nlinarith [norm_nonneg (vec a b)]

private def line (u : Space) (hu : ‖u‖ = 1) : Projector Space where
  proj := {
    toFun := fun x => ⟪u, x⟫_ℂ • u
    map_add' := by intro x y; rw [inner_add_right, add_smul]
    map_smul' := by intro c x; simp [inner_smul_right, mul_smul] }
  idem := by
    intro x
    change ⟪u, ⟪u, x⟫_ℂ • u⟫_ℂ • u = _
    simp [inner_smul_right, inner_self_eq_norm_sq_to_K, hu]
  orth := by
    intro x y
    change ⟪⟪u, x⟫_ℂ • u, y - ⟪u, y⟫_ℂ • u⟫_ℂ = 0
    simp [inner_smul_left, inner_sub_right, inner_smul_right,
      inner_self_eq_norm_sq_to_K, hu, mul_comm]

private lemma line_weight (a b c d : ℝ) (h : ‖vec a b‖ = 1) :
    weight (line (vec a b) h) (vec c d) = (a * c + b * d) ^ 2 := by
  change ‖⟪vec a b, vec c d⟫_ℂ • vec a b‖ ^ 2 = _
  rw [norm_smul, h, mul_one, dot, Complex.norm_real, Real.norm_eq_abs, sq_abs]

private def flip : Space →ₗᵢ[ℂ] Space where
  toFun := fun x => WithLp.toLp 2 ![x 0, -x 1]
  map_add' := by
    intro x y
    apply PiLp.ext
    intro i
    fin_cases i <;> simp [add_comm]
  map_smul' := by
    intro c x
    apply PiLp.ext
    intro i
    fin_cases i <;> simp
  norm_map' := by
    intro x
    rw [EuclideanSpace.norm_eq, EuclideanSpace.norm_eq]
    simp [Fin.sum_univ_two]

/-- Flip the second coordinate in one run and leave both fixed in the other -/
def reflection : Query Space Space where
  U := flip
  V := LinearIsometry.id
  D := line (vec 0 1) (vec_unit (by norm_num))
  agree := by
    intro x
    have h : (line (vec 0 1) (vec_unit (by norm_num))).proj x = WithLp.toLp 2 ![0, x 1] := by
      change ⟪vec 0 1, x⟫_ℂ • vec 0 1 = _
      apply PiLp.ext
      intro i
      fin_cases i <;> simp [vec, PiLp.inner_apply, Fin.sum_univ_two, RCLike.inner_apply]
    rw [h]
    apply PiLp.ext
    intro i
    fin_cases i <;> simp [flip]

/-- Input at angle t from the fixed axis -/
def input (t : ℝ) := vec (cos t) (sin t)

/-- Test orthogonal to the reference output -/
def success (t : ℝ) := line (vec (sin t) (-cos t)) (vec_unit (by
  rw [neg_sq, sin_sq_add_cos_sq]))

/-- Exact data for the reflection, from zero weight to antipodal outputs -/
theorem reflectionData (t : ℝ) (lo : 0 ≤ t) (hi : t ≤ π / 2) :
    let v := input t
    ‖v‖ = 1 ∧ theta v v = 0 ∧ weight reflection.D v = sin t ^ 2 ∧
    alpha reflection.D v = t ∧ theta (reflection.U v) (reflection.V v) = 2 * t ∧
    weight (success t) (reflection.V v) = 0 ∧
    weight (success t) (reflection.U v) = sin (2 * t) ^ 2 := by
  dsimp only
  have u : reflection.U (input t) = vec (cos t) (-sin t) := by
    apply PiLp.ext
    intro i
    fin_cases i <;> simp [reflection, input, flip, vec]
  have v : reflection.V (input t) = vec (cos t) (sin t) := rfl
  have w : weight reflection.D (input t) = sin t ^ 2 := by
    unfold reflection input
    dsimp only
    rw [line_weight, zero_mul, one_mul, zero_add]
  rw [u, v]
  refine ⟨vec_unit (cos_sq_add_sin_sq t), ?_, w, ?_, ?_, ?_, ?_⟩
  · rw [theta, input, dot, Complex.ofReal_re, ← sq, ← sq, cos_sq_add_sin_sq, arccos_one]
  · rw [alpha, w, sqrt_sq (sin_nonneg_of_nonneg_of_le_pi lo (by linarith [pi_pos])),
      arcsin_sin (by linarith [pi_pos]) hi]
  · rw [theta, dot, Complex.ofReal_re, neg_mul, ← sq, ← sq, ← sub_eq_add_neg,
      ← cos_two_mul', arccos_cos (by linarith) (by linarith)]
  · rw [success, line_weight]
    ring
  · rw [success, line_weight, sin_two_mul]
    ring

/-- Both inequalities are equalities for identical inputs up to the probability cutoff -/
theorem sharp (t : ℝ) (lo : 0 ≤ t) (hi : t ≤ π / 4) :
    let v := input t
    let x' := reflection.U v
    let v' := reflection.V v
    let a := theta v v
    let c := 2 * alpha reflection.D v
    ‖v‖ = 1 ∧ theta x' v' = min π (a + c) ∧
    weight (success t) x' = sin (min (π / 2) (alpha (success t) v' + a + c)) ^ 2 := by
  obtain ⟨hn, ha, _, hc, hd, hp, hx⟩ := reflectionData t lo (by linarith [pi_pos])
  dsimp only
  rw [ha, hc, hd, hx, alpha, hp, sqrt_zero, arcsin_zero, zero_add, zero_add, zero_add,
    min_eq_right (by linarith [pi_pos] : 2 * t ≤ π),
    min_eq_right (by linarith : 2 * t ≤ π / 2)]
  exact ⟨hn, rfl, rfl⟩

/-- The end of the arc realizes weight one and separation π -/
theorem antipodal :
    let v := input (π / 2)
    weight reflection.D v = 1 ∧ theta (reflection.U v) (reflection.V v) = π := by
  obtain ⟨_, _, hw, _, hd, _, _⟩ := reflectionData (π / 2) (by positivity) le_rfl
  dsimp only
  rw [hw, hd, sin_pi_div_two, one_pow, mul_div_cancel₀ _ (by norm_num)]
  exact ⟨rfl, rfl⟩

end Plane

namespace Hidden

variable {ι : Type*} [Fintype ι]

/-- Orthogonal sum indexed by a finite classical label -/
abbrev Register (ι E : Type*) [Fintype ι] [NormedAddCommGroup E] := PiLp 2 (fun _ : ι => E)

/-- Apply the projector for each label within its own block -/
def blocks (P : ι → Projector E) : Projector (Register ι E) where
  proj := {
    toFun := fun x => WithLp.toLp 2 (fun i => (P i).proj (x i))
    map_add' := by intro x y; apply PiLp.ext; intro i; simp
    map_smul' := by intro c x; apply PiLp.ext; intro i; simp }
  idem := by
    intro x
    apply PiLp.ext
    intro i
    exact (P i).idem (x i)
  orth := by
    intro x y
    rw [PiLp.inner_apply]
    exact Finset.sum_eq_zero (fun i _ => (P i).orth (x i) (y i))

/-- Keep the label and act isometrically on each block -/
def controlled (U : ι → E →ₗᵢ[ℂ] F) : Register ι E →ₗᵢ[ℂ] Register ι F where
  toFun := fun x => WithLp.toLp 2 (fun i => U i (x i))
  map_add' := by intro x y; apply PiLp.ext; intro i; simp
  map_smul' := by intro c x; apply PiLp.ext; intro i; simp
  norm_map' := by
    intro x
    have e : ‖(WithLp.toLp 2 (fun i => U i (x i)) : Register ι F)‖ ^ 2 = ‖x‖ ^ 2 := by
      rw [PiLp.norm_sq_eq_of_L2, PiLp.norm_sq_eq_of_L2]
      exact Finset.sum_congr rfl (fun i _ => congrArg (· ^ 2) ((U i).norm_map (x i)))
    exact (sq_eq_sq₀ (norm_nonneg _) (norm_nonneg _)).mp e

/-- Agreement off the disagreement space lifts through the label register -/
def query (q : ι → Query E F) : Query (Register ι E) (Register ι F) where
  U := controlled (fun i => (q i).U)
  V := controlled (fun i => (q i).V)
  D := blocks (fun i => (q i).D)
  agree := by
    intro x
    apply PiLp.ext
    intro i
    exact (q i).agree (x i)

/-- Scale each block by the square root of its probability -/
def encode (m : ι → ℝ) (v : ι → E) : Register ι E :=
  WithLp.toLp 2 (fun i => (↑(√(m i)) : ℂ) • v i)

private lemma scale (x : E) {m : ℝ} (hm : 0 ≤ m) :
    ‖(↑(√m) : ℂ) • x‖ ^ 2 = m * ‖x‖ ^ 2 := by
  rw [norm_smul, mul_pow, Complex.norm_real, Real.norm_eq_abs, sq_abs, sq_sqrt hm]

/-- A probability distribution over unit states gives one unit vector -/
theorem normalized (m : ι → ℝ) (hm : ∀ i, 0 ≤ m i) (hs : ∑ i, m i = 1)
    (v : ι → E) (hv : ∀ i, ‖v i‖ = 1) : ‖encode m v‖ = 1 := by
  have e : ‖encode m v‖ ^ 2 = 1 := by
    rw [PiLp.norm_sq_eq_of_L2, ← hs]
    refine Finset.sum_congr rfl (fun i _ => ?_)
    change ‖(↑(√(m i)) : ℂ) • v i‖ ^ 2 = _
    rw [scale _ (hm i), hv i, one_pow, mul_one]
  nlinarith [norm_nonneg (encode m v)]

/-- The reference weight in a label-controlled computation is a weighted sum -/
theorem average (m : ι → ℝ) (hm : ∀ i, 0 ≤ m i) (v : ι → E) (P : ι → Projector E) :
    weight (blocks P) (encode m v) = ∑ i, m i * weight (P i) (v i) := by
  rw [weight, PiLp.norm_sq_eq_of_L2]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  change ‖(P i).proj ((↑(√(m i)) : ℂ) • v i)‖ ^ 2 = _
  rw [map_smul, scale _ (hm i), weight]

variable [DecidableEq ι]

/-- Select exactly the address i, retaining all other registers in E -/
def address (i : ι) : Projector (Register ι E) where
  proj := {
    toFun := fun x => WithLp.toLp 2 (fun j => if i = j then x j else 0)
    map_add' := by
      intro x y
      apply PiLp.ext
      intro j
      by_cases h : i = j <;> simp [h]
    map_smul' := by
      intro c x
      apply PiLp.ext
      intro j
      by_cases h : i = j <;> simp [h] }
  idem := by
    intro x
    apply PiLp.ext
    intro j
    by_cases h : i = j <;> simp [h]
  orth := by
    intro x y
    rw [PiLp.inner_apply]
    refine Finset.sum_eq_zero (fun j _ => ?_)
    by_cases h : i = j <;> simp [h]

private lemma addressWeight (i : ι) (v : Register ι E) : weight (address i) v = ‖v i‖ ^ 2 := by
  rw [weight, PiLp.norm_sq_eq_of_L2]
  rw [Finset.sum_eq_single i]
  · simp [address]
  · intro j _ h
    simp [address, Ne.symm h]
  · simp

/-- Before disclosure the same unit query vector occurs in every uniform label block -/
theorem uniformHit [Nonempty ι] (v : Register ι E) (hv : ‖v‖ = 1) :
    let m := fun _ : ι => 1 / (Fintype.card ι : ℝ)
    let z := encode m (fun _ => v)
    ‖z‖ = 1 ∧ weight (blocks address) z = 1 / (Fintype.card ι : ℝ) := by
  have hc : (Fintype.card ι : ℝ) ≠ 0 := by positivity
  dsimp only
  refine ⟨normalized _ (fun _ => by positivity) ?_ _ (fun _ => hv), ?_⟩
  · simp [hc]
  · rw [average _ (fun _ => by positivity)]
    simp_rw [addressWeight]
    rw [← Finset.mul_sum, ← PiLp.norm_sq_eq_of_L2, hv, one_pow, mul_one]

end Hidden

end QueryAngle

#print axioms QueryAngle.triangle
#print axioms QueryAngle.oneQuery
#print axioms QueryAngle.test
#print axioms QueryAngle.comparison
#print axioms QueryAngle.zeroWeight
#print axioms QueryAngle.fullWeight
#print axioms QueryAngle.saturated
#print axioms QueryAngle.emptyRun
#print axioms QueryAngle.Plane.reflectionData
#print axioms QueryAngle.Plane.sharp
#print axioms QueryAngle.Plane.antipodal
#print axioms QueryAngle.Hidden.query
#print axioms QueryAngle.Hidden.normalized
#print axioms QueryAngle.Hidden.average
#print axioms QueryAngle.Hidden.uniformHit
