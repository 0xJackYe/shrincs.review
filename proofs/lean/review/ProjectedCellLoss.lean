import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Analysis.InnerProductSpace.Adjoint
import Mathlib.Analysis.Normed.Group.Basic
import Mathlib.Data.ZMod.Basic
import Mathlib.Topology.Order.Compact
import Mathlib.Tactic

/-!
# Projected cell loss for a single XOR register

Formalizes the complete claims of `TASK-030528` (R4, `PIN-R4-sa`, Remark C.2):

Let `d ≥ 2`, `G d = Fin d → ZMod 2`, `N d = 2 ^ d ≥ 4`, and `Cell d = EuclideanSpace ℂ (G d)`.
For a unitary `V : Cell d ≃ₗᵢ[ℂ] Cell d` with `V e₀ = u` (the uniform unit vector) and a nonzero
character `a : G d`, set
- `Z a` : diagonal sign unitary `(-1)^(a · j)`
- `f = (e₀ - u / √N) / √(1 - 1/N)` and `P = I - f f*`
- `Q = V Z_a V*` and `T = (1 - 1/N) Z_a + (1/N) Q`
- `L V a = max_{c ⊥ f, ‖c‖ = 1} (1 - ‖P T c‖²)`.

Main results:
1. `xor_fourier`: Fourier conjugation `H (X a (H x)) = Z a x`, linking XOR oracle access
   (Remark C.2) to the diagonal character `Z a`.
2. `lower_bound`: For every admissible unitary `V` and every nonzero `a`,
   `N² L V a ≥ 4 N - 4`.
3. `lower_bound_eq_iff`: For a fixed nonzero `a`, equality `N² L V a = 4 N - 4` holds
   if and only if `Q V a (hLow a) = -hLow a`.
4. `walsh_upper_bound`: One explicit character-independent unitary `V_walsh d`
   (Walsh columns permuted by the highest-bit complement involution `π`) satisfies
   `N² L (V_walsh d) a ≤ 4 N - 2` simultaneously for all nonzero `a`.
5. `asymptotic_limit`: The minimax scaled loss `optLoss d = inf_V max_{a ≠ 0} (N d * L V a)`
   satisfies `4 - 4 / N d ≤ optLoss d ≤ 4 - 2 / N d` and tends to `4` as `d → ∞`.
6. `planar_lower_bound`: The real planar rotation `V_planar d` sending `e₀ ↦ u` and fixing
   `{e₀, u}⊥` satisfies `N² L (V_planar d) a ≥ 5 N - 7` for all `d ≥ 2` (in particular `N ≥ 16`).
7. `common_sign_obstruction`: Every admissible unitary `V` (including non-permutation complex
   unitaries) satisfying `Q V a (w a) = -w a` for all nonzero `a` has some nonzero `a` with
   `N² L V a ≥ 4 (N - 1) + 2 (N - 3) / (2 N - 3)`.
8. `main_theorem`: Bundled headline theorem combining parts 1–7.
-/

noncomputable section

open Finset WithLp
open scoped InnerProductSpace ComplexConjugate Topology

namespace ProjectedCellLoss

/-! ## 1. Binary index group, characters, and finite Hilbert space -/

abbrev G (d : ℕ) := Fin d → ZMod 2
abbrev Cell (d : ℕ) := EuclideanSpace ℂ (G d)
abbrev Unitary (d : ℕ) := Cell d ≃ₗᵢ[ℂ] Cell d

variable {d : ℕ}

/-- Register dimension `N = 2 ^ d` as a real number. -/
def N (d : ℕ) : ℝ := (Fintype.card (G d) : ℝ)

/-- Reduced dimension `t = N - 1`. -/
def t (d : ℕ) : ℝ := N d - 1

theorem N_eq (d : ℕ) : N d = (2 : ℝ) ^ d := by
  simp [N, G, ZMod.card]

theorem N_pos (d : ℕ) : 0 < N d := by
  rw [N_eq]; positivity

theorem N_ge_four (hd : 2 ≤ d) : 4 ≤ N d := by
  rw [N_eq]
  have h : (2 : ℝ) ^ (2 : ℕ) ≤ (2 : ℝ) ^ d :=
    pow_le_pow_right₀ (by norm_num) hd
  linarith [show (2 : ℝ) ^ (2 : ℕ) = 4 by norm_num]

theorem N_ge_two (hd : 1 ≤ d) : 2 ≤ N d := by
  rw [N_eq]
  have h : (2 : ℝ) ^ (1 : ℕ) ≤ (2 : ℝ) ^ d :=
    pow_le_pow_right₀ (by norm_num) hd
  linarith [show (2 : ℝ) ^ (1 : ℕ) = 2 by norm_num]

theorem t_ge_three (hd : 2 ≤ d) : 3 ≤ t d := by
  unfold t; linarith [N_ge_four hd]

theorem t_pos (hd : 1 ≤ d) : 0 < t d := by
  unfold t; linarith [N_ge_two hd]

theorem N_eq_t_add_one (d : ℕ) : N d = t d + 1 := by
  unfold t; ring

@[simp] theorem add_self_G (x : G d) : x + x = 0 := by
  funext i
  exact (show ∀ b : ZMod 2, b + b = 0 by decide) (x i)

@[simp] theorem add_cancel_G (x y : G d) : x + y + y = x := by
  rw [add_assoc, add_self_G, add_zero]

/-- Binary inner product on `G d = 𝔽₂^d`. -/
def dot (a j : G d) : ZMod 2 := ∑ k, a k * j k

/-- Walsh character sign `(-1)^(a · j)`. -/
def χ (a j : G d) : ℝ := if dot a j = 0 then 1 else -1

theorem χ_cases (a j : G d) : χ a j = 1 ∨ χ a j = -1 := by
  unfold χ; split <;> simp

@[simp] theorem χ_sq (a j : G d) : χ a j * χ a j = 1 := by
  rcases χ_cases a j with h | h <;> simp [h]

@[simp] theorem χ_abs (a j : G d) : |χ a j| = 1 := by
  rcases χ_cases a j with h | h <;> simp [h]

theorem χ_symm (a j : G d) : χ a j = χ j a := by
  unfold χ dot
  have : (∑ k : Fin d, a k * j k) = ∑ k : Fin d, j k * a k :=
    Finset.sum_congr rfl fun k _ => mul_comm (a k) (j k)
  rw [this]

@[simp] theorem χ_zero_right (a : G d) : χ a 0 = 1 := by
  simp [χ, dot]

@[simp] theorem χ_zero_left (j : G d) : χ 0 j = 1 := by
  rw [χ_symm, χ_zero_right]

private theorem sign_add_zmod2 (x y : ZMod 2) :
    (if x + y = 0 then (1 : ℝ) else -1) =
      (if x = 0 then (1 : ℝ) else -1) * (if y = 0 then (1 : ℝ) else -1) := by
  have hx : x = 0 ∨ x = 1 := (show ∀ b : ZMod 2, b = 0 ∨ b = 1 by decide) x
  have hy : y = 0 ∨ y = 1 := (show ∀ b : ZMod 2, b = 0 ∨ b = 1 by decide) y
  rcases hx with rfl | rfl <;> rcases hy with rfl | rfl <;> norm_num
  have h2 : (2 : ZMod 2) = 0 := by decide
  simp [h2]

theorem χ_add_right (a i j : G d) : χ a (i + j) = χ a i * χ a j := by
  have e : dot a (i + j) = dot a i + dot a j := by
    simp [dot, mul_add, Finset.sum_add_distrib]
  unfold χ
  rw [e]
  exact sign_add_zmod2 (dot a i) (dot a j)

theorem χ_add_left (a b j : G d) : χ (a + b) j = χ a j * χ b j := by
  rw [χ_symm, χ_add_right, χ_symm a, χ_symm b]

theorem sum_χ (i : G d) : ∑ a : G d, χ a i = if i = 0 then N d else 0 := by
  split
  · rename_i h
    simp [h, N]
  · rename_i h
    obtain ⟨k, hk⟩ := Function.ne_iff.mp h
    let b : G d := Pi.single k 1
    have hb : χ i b = -1 := by
      change i k ≠ 0 at hk
      simp [χ, dot, b, Pi.single_apply, hk]
    have eq := Equiv.sum_comp (Equiv.addRight b) (fun a => χ a i)
    simp only [Equiv.coe_addRight, χ_symm _ i, χ_add_right, hb, mul_neg_one,
      Finset.sum_neg_distrib] at eq
    simp_rw [χ_symm _ i]
    linarith

theorem sum_χ_right (a : G d) : ∑ j : G d, χ a j = if a = 0 then N d else 0 := by
  simp_rw [χ_symm a]
  exact sum_χ a

/-! ## 2. Inner-product helpers, basis vectors, uniform vector, `Z`, and `H` -/

theorem norm_sq_eq_inner_re (x : Cell d) : ‖x‖ ^ 2 = (⟪x, x⟫_ℂ).re := by
  rw [inner_self_eq_norm_sq_to_K (𝕜 := ℂ)]
  change ‖x‖ ^ 2 = ((‖x‖ : ℂ) ^ 2).re
  rw [← Complex.ofReal_pow, Complex.ofReal_re]

theorem norm_add_sq_C (x y : Cell d) :
    ‖x + y‖ ^ 2 = ‖x‖ ^ 2 + 2 * (⟪x, y⟫_ℂ).re + ‖y‖ ^ 2 := by
  simpa [RCLike.re_to_complex] using norm_add_sq (𝕜 := ℂ) x y

theorem norm_sub_sq_C (x y : Cell d) :
    ‖x - y‖ ^ 2 = ‖x‖ ^ 2 - 2 * (⟪x, y⟫_ℂ).re + ‖y‖ ^ 2 := by
  simpa [RCLike.re_to_complex] using norm_sub_sq (𝕜 := ℂ) x y

theorem norm_add_sq_orth {x y : Cell d} (h : ⟪x, y⟫_ℂ = 0) :
    ‖x + y‖ ^ 2 = ‖x‖ ^ 2 + ‖y‖ ^ 2 := by
  rw [norm_add_sq_C, h]; simp

/-- Standard basis vector `e_j`. -/
def e (j : G d) : Cell d := EuclideanSpace.single j 1

@[simp] theorem e_apply (i j : G d) : e i j = if j = i then 1 else 0 := by
  simp [e, EuclideanSpace.single]

@[simp] theorem norm_e (j : G d) : ‖e j‖ = 1 := by simp [e]

/-- Uniform unit vector `u`. -/
def u (d : ℕ) : Cell d := toLp 2 fun _ => ((Real.sqrt (N d) : ℂ))⁻¹

@[simp] theorem u_apply (j : G d) : u d j = ((Real.sqrt (N d) : ℂ))⁻¹ := rfl

theorem inner_eq_sum (x y : Cell d) : ⟪x, y⟫_ℂ = ∑ j : G d, conj (x j) * y j := by
  simp [PiLp.inner_apply, mul_comm]

theorem norm_sq_eq_sum (x : Cell d) : ‖x‖ ^ 2 = ∑ j : G d, ‖x j‖ ^ 2 := by
  rw [EuclideanSpace.norm_sq_eq]

theorem inner_e_left (j : G d) (x : Cell d) : ⟪e j, x⟫_ℂ = x j := by
  rw [inner_eq_sum]; simp

theorem inner_e_right (x : Cell d) (j : G d) : ⟪x, e j⟫_ℂ = conj (x j) := by
  rw [inner_eq_sum]; simp

theorem inner_u_u (d : ℕ) : ⟪u d, u d⟫_ℂ = 1 := by
  rw [inner_eq_sum]
  have hN : (N d : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (N_pos d).ne'
  have hsq : ((Real.sqrt (N d) : ℂ)) * ((Real.sqrt (N d) : ℂ)) = (N d : ℂ) := by
    exact_mod_cast Real.mul_self_sqrt (N_pos d).le
  simp only [u_apply, map_inv₀, Complex.conj_ofReal, Finset.sum_const, Finset.card_univ,
    nsmul_eq_mul]
  change (N d : ℂ) * (((Real.sqrt (N d) : ℂ))⁻¹ * ((Real.sqrt (N d) : ℂ))⁻¹) = 1
  rw [← mul_inv, hsq, mul_inv_cancel₀ hN]

@[simp] theorem norm_u (d : ℕ) : ‖u d‖ = 1 := by
  have h : ‖u d‖ ^ 2 = 1 := by rw [norm_sq_eq_inner_re, inner_u_u]; simp
  nlinarith [norm_nonneg (u d)]

theorem inner_e0_u (d : ℕ) : ⟪e (0 : G d), u d⟫_ℂ = ((Real.sqrt (N d) : ℂ))⁻¹ := by
  rw [inner_e_left, u_apply]

theorem inner_u_e0 (d : ℕ) : ⟪u d, e (0 : G d)⟫_ℂ = ((Real.sqrt (N d) : ℂ))⁻¹ := by
  rw [inner_e_right, u_apply, map_inv₀, Complex.conj_ofReal]

/-- Diagonal sign unitary `Z a` acting by `(-1)^(a · j)`. -/
def Z (a : G d) : Unitary d where
  toFun x := toLp 2 fun j => (χ a j : ℂ) * x j
  invFun x := toLp 2 fun j => (χ a j : ℂ) * x j
  left_inv x := by
    ext j
    change (χ a j : ℂ) * ((χ a j : ℂ) * x j) = x j
    rw [← mul_assoc]
    have h : (χ a j : ℂ) * (χ a j : ℂ) = 1 := by exact_mod_cast χ_sq a j
    rw [h, one_mul]
  right_inv x := by
    ext j
    change (χ a j : ℂ) * ((χ a j : ℂ) * x j) = x j
    rw [← mul_assoc]
    have h : (χ a j : ℂ) * (χ a j : ℂ) = 1 := by exact_mod_cast χ_sq a j
    rw [h, one_mul]
  map_add' x y := by
    ext j; change (χ a j : ℂ) * (x j + y j) = (χ a j : ℂ) * x j + (χ a j : ℂ) * y j; ring
  map_smul' c x := by
    ext j; change (χ a j : ℂ) * (c * x j) = c * ((χ a j : ℂ) * x j); ring
  norm_map' x := by
    change ‖toLp 2 (fun j => (χ a j : ℂ) * x j)‖ = ‖x‖
    have hsq : ‖toLp 2 (fun j => (χ a j : ℂ) * x j)‖ ^ 2 = ‖x‖ ^ 2 := by
      rw [norm_sq_eq_sum, norm_sq_eq_sum]
      refine Finset.sum_congr rfl fun j _ => ?_
      change ‖(χ a j : ℂ) * x j‖ ^ 2 = ‖x j‖ ^ 2
      rw [norm_mul, Complex.norm_real, Real.norm_eq_abs, χ_abs, one_mul]
    nlinarith [norm_nonneg (toLp 2 (fun j => (χ a j : ℂ) * x j)), norm_nonneg x]

@[simp] theorem Z_apply (a : G d) (x : Cell d) (j : G d) :
    Z a x j = (χ a j : ℂ) * x j := rfl

@[simp] theorem Z_symm_eq (a : G d) : (Z a).symm = Z a := rfl

@[simp] theorem Z_sq (a : G d) (x : Cell d) : Z a (Z a x) = x := (Z a).left_inv x

theorem Z_selfAdjoint (a : G d) (x y : Cell d) : ⟪Z a x, y⟫_ℂ = ⟪x, Z a y⟫_ℂ := by
  rw [inner_eq_sum, inner_eq_sum]
  refine Finset.sum_congr rfl fun j _ => ?_
  simp only [Z_apply, map_mul, Complex.conj_ofReal]
  ring

@[simp] theorem Z_e (a j : G d) : Z a (e j) = (χ a j : ℂ) • e j := by
  ext i
  simp only [Z_apply, PiLp.smul_apply, smul_eq_mul, e_apply]
  split
  · rename_i h; subst h; ring
  · ring

@[simp] theorem Z_e0 (a : G d) : Z a (e 0) = e 0 := by
  rw [Z_e, χ_zero_right]; simp

/-- Walsh character vector `w a = Z a u`. -/
def w (a : G d) : Cell d := Z a (u d)

@[simp] theorem w_apply (a j : G d) : w a j = (χ a j : ℂ) * ((Real.sqrt (N d) : ℂ))⁻¹ := rfl

@[simp] theorem w_zero (d : ℕ) : w (0 : G d) = u d := by
  ext j; simp [w]

@[simp] theorem Z_u (a : G d) : Z a (u d) = w a := rfl

@[simp] theorem Z_w (a : G d) : Z a (w a) = u d := by
  unfold w; exact Z_sq a (u d)

private theorem sum_χ_right_C (a : G d) :
    (∑ j : G d, (χ a j : ℂ)) = if a = 0 then (N d : ℂ) else 0 := by
  have h := congrArg (fun r : ℝ => (r : ℂ)) (sum_χ_right a)
  rw [Complex.ofReal_sum] at h
  rw [h]
  split <;> simp

private theorem sum_χ_C (i : G d) :
    (∑ a : G d, (χ a i : ℂ)) = if i = 0 then (N d : ℂ) else 0 := by
  have h := congrArg (fun r : ℝ => (r : ℂ)) (sum_χ i)
  rw [Complex.ofReal_sum] at h
  rw [h]
  split <;> simp

theorem inner_w (a b : G d) : ⟪w a, w b⟫_ℂ = if a = b then 1 else 0 := by
  rw [inner_eq_sum]
  have hN : (N d : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (N_pos d).ne'
  have hsq : ((Real.sqrt (N d) : ℂ)) * ((Real.sqrt (N d) : ℂ)) = (N d : ℂ) := by
    exact_mod_cast Real.mul_self_sqrt (N_pos d).le
  have hterm : ∀ j : G d, conj (w a j) * w b j =
      (χ (a + b) j : ℂ) * ((N d : ℂ))⁻¹ := by
    intro j
    simp only [w_apply, map_mul, map_inv₀, Complex.conj_ofReal]
    have hχ : (χ a j : ℂ) * (χ b j : ℂ) = (χ (a + b) j : ℂ) := by
      exact_mod_cast (χ_add_left a b j).symm
    calc (χ a j : ℂ) * ((Real.sqrt (N d) : ℂ))⁻¹ * ((χ b j : ℂ) * ((Real.sqrt (N d) : ℂ))⁻¹)
        = ((χ a j : ℂ) * (χ b j : ℂ)) * (((Real.sqrt (N d) : ℂ))⁻¹ * ((Real.sqrt (N d) : ℂ))⁻¹) := by ring
      _ = (χ (a + b) j : ℂ) * ((Real.sqrt (N d) : ℂ) * (Real.sqrt (N d) : ℂ))⁻¹ := by
          rw [hχ, mul_inv]
      _ = (χ (a + b) j : ℂ) * (N d : ℂ)⁻¹ := by rw [hsq]
  simp_rw [hterm, ← Finset.sum_mul, sum_χ_right_C]
  have hab : a + b = 0 ↔ a = b := by
    constructor
    · intro h; simpa [add_cancel_G] using congrArg (· + b) h
    · rintro rfl; exact add_self_G a
  by_cases h : a = b
  · simp [h, mul_inv_cancel₀ hN]
  · simp [h, mt hab.mp h]

@[simp] theorem inner_w_self (a : G d) : ⟪w a, w a⟫_ℂ = 1 := by
  rw [inner_w]; simp

@[simp] theorem norm_w (a : G d) : ‖w a‖ = 1 := by
  unfold w; rw [LinearIsometryEquiv.norm_map, norm_u]

theorem inner_u_w {a : G d} (ha : a ≠ 0) : ⟪u d, w a⟫_ℂ = 0 := by
  rw [← w_zero d, inner_w]; simp [ha.symm]

theorem inner_w_u {a : G d} (ha : a ≠ 0) : ⟪w a, u d⟫_ℂ = 0 := by
  rw [← w_zero d, inner_w]; simp [ha]

/-! ### Normalized Walsh-Hadamard unitary and Remark C.2 XOR oracle diagonalization -/

private def hadamardFun (d : ℕ) (x : Cell d) : Cell d :=
  toLp 2 fun i => ((Real.sqrt (N d) : ℂ))⁻¹ * ∑ j : G d, (χ i j : ℂ) * x j

private theorem hadamardFun_involutive (d : ℕ) (x : Cell d) :
    hadamardFun d (hadamardFun d x) = x := by
  ext k
  change ((Real.sqrt (N d) : ℂ))⁻¹ *
      ∑ i : G d, (χ k i : ℂ) * (((Real.sqrt (N d) : ℂ))⁻¹ * ∑ j : G d, (χ i j : ℂ) * x j) = x k
  have hN : (N d : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (N_pos d).ne'
  have hsq : ((Real.sqrt (N d) : ℂ)) * ((Real.sqrt (N d) : ℂ)) = (N d : ℂ) := by
    exact_mod_cast Real.mul_self_sqrt (N_pos d).le
  have h1 : ∀ i : G d, (χ k i : ℂ) * (((Real.sqrt (N d) : ℂ))⁻¹ * ∑ j : G d, (χ i j : ℂ) * x j) =
      ((Real.sqrt (N d) : ℂ))⁻¹ * ∑ j : G d, ((χ (k + j) i : ℂ) * x j) := by
    intro i
    rw [Finset.mul_sum, Finset.mul_sum]
    have : ∀ j : G d, (χ k i : ℂ) * (((Real.sqrt (N d) : ℂ))⁻¹ * ((χ i j : ℂ) * x j)) =
        ((Real.sqrt (N d) : ℂ))⁻¹ * ((χ (k + j) i : ℂ) * x j) := by
      intro j
      have hχ : (χ k i : ℂ) * (χ i j : ℂ) = (χ (k + j) i : ℂ) := by
        rw [χ_symm i j]; exact_mod_cast (χ_add_left k j i).symm
      calc (χ k i : ℂ) * (((Real.sqrt (N d) : ℂ))⁻¹ * ((χ i j : ℂ) * x j))
          = ((Real.sqrt (N d) : ℂ))⁻¹ * (((χ k i : ℂ) * (χ i j : ℂ)) * x j) := by ring
        _ = ((Real.sqrt (N d) : ℂ))⁻¹ * ((χ (k + j) i : ℂ) * x j) := by rw [hχ]
    simpa [Finset.mul_sum] using Finset.sum_congr rfl fun j _ => this j
  simp_rw [h1, ← Finset.mul_sum]
  rw [← mul_assoc, ← mul_inv, hsq, Finset.sum_comm]
  have hinner : ∀ j : G d, ∑ i : G d, (χ (k + j) i : ℂ) * x j =
      (if j = k then (N d : ℂ) else 0) * x j := by
    intro j
    rw [← Finset.sum_mul, sum_χ_right_C]
    have hkj : k + j = 0 ↔ j = k := by
      constructor
      · intro h
        have h' := congrArg (· + k) h
        rw [add_comm k j, add_cancel_G, zero_add] at h'
        exact h'
      · intro h; rw [h, add_self_G]
    by_cases h : j = k
    · simp [h]
    · simp [h, mt hkj.mp h]
  simp_rw [hinner]
  simp [inv_mul_cancel_left₀ hN]

private theorem hadamardFun_selfAdjoint (d : ℕ) (x y : Cell d) :
    ⟪hadamardFun d x, y⟫_ℂ = ⟪x, hadamardFun d y⟫_ℂ := by
  rw [inner_eq_sum, inner_eq_sum]
  simp only [hadamardFun, map_mul, map_inv₀, Complex.conj_ofReal, map_sum]
  simp_rw [Finset.mul_sum, Finset.sum_mul]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun i _ => ?_
  rw [χ_symm i j]
  ring

/-- Normalized Walsh-Hadamard unitary `H d`. -/
def H (d : ℕ) : Unitary d where
  toFun := hadamardFun d
  invFun := hadamardFun d
  left_inv := hadamardFun_involutive d
  right_inv := hadamardFun_involutive d
  map_add' x y := by
    ext i
    change ((Real.sqrt (N d) : ℂ))⁻¹ * ∑ j : G d, (χ i j : ℂ) * (x j + y j) =
      ((Real.sqrt (N d) : ℂ))⁻¹ * ∑ j : G d, (χ i j : ℂ) * x j +
      ((Real.sqrt (N d) : ℂ))⁻¹ * ∑ j : G d, (χ i j : ℂ) * y j
    simp [mul_add, Finset.sum_add_distrib]
  map_smul' c x := by
    ext i
    change ((Real.sqrt (N d) : ℂ))⁻¹ * ∑ j : G d, (χ i j : ℂ) * (c * x j) =
      c * (((Real.sqrt (N d) : ℂ))⁻¹ * ∑ j : G d, (χ i j : ℂ) * x j)
    have : ∀ j : G d, (χ i j : ℂ) * (c * x j) = c * ((χ i j : ℂ) * x j) := fun _ => by ring
    simp_rw [this, ← Finset.mul_sum]
    ring
  norm_map' x := by
    change ‖hadamardFun d x‖ = ‖x‖
    have hinner : ⟪hadamardFun d x, hadamardFun d x⟫_ℂ = ⟪x, x⟫_ℂ := by
      rw [hadamardFun_selfAdjoint, hadamardFun_involutive]
    have hsq : ‖hadamardFun d x‖ ^ 2 = ‖x‖ ^ 2 := by
      rw [norm_sq_eq_inner_re, norm_sq_eq_inner_re, hinner]
    nlinarith [norm_nonneg (hadamardFun d x), norm_nonneg x]

@[simp] theorem H_sq (d : ℕ) (x : Cell d) : H d (H d x) = x := (H d).left_inv x

@[simp] theorem H_e (a : G d) : H d (e a) = w a := by
  ext i
  change ((Real.sqrt (N d) : ℂ))⁻¹ * ∑ j : G d, (χ i j : ℂ) * e a j =
    (χ a i : ℂ) * ((Real.sqrt (N d) : ℂ))⁻¹
  simp only [e_apply, mul_ite, mul_one, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, ↓reduceIte]
  rw [χ_symm i a, mul_comm]

@[simp] theorem H_e0 (d : ℕ) : H d (e 0) = u d := by
  rw [H_e, w_zero]

/-- XOR translation unitary `X a : |y⟩ ↦ |y ⊕ a⟩` (Remark C.2). -/
def X (a : G d) : Unitary d where
  toFun x := toLp 2 fun j => x (j + a)
  invFun x := toLp 2 fun j => x (j + a)
  left_inv x := by ext j; change x (j + a + a) = x j; rw [add_cancel_G]
  right_inv x := by ext j; change x (j + a + a) = x j; rw [add_cancel_G]
  map_add' x y := by ext j; rfl
  map_smul' c x := by ext j; rfl
  norm_map' x := by
    change ‖toLp 2 (fun j => x (j + a))‖ = ‖x‖
    have hsq : ‖toLp 2 (fun j => x (j + a))‖ ^ 2 = ‖x‖ ^ 2 := by
      rw [norm_sq_eq_sum, norm_sq_eq_sum]
      exact Equiv.sum_comp (Equiv.addRight a) (fun j => ‖x j‖ ^ 2)
    nlinarith [norm_nonneg (toLp 2 (fun j => x (j + a))), norm_nonneg x]

@[simp] theorem X_apply (a : G d) (x : Cell d) (j : G d) : X a x j = x (j + a) := rfl

/-- Remark C.2 Fourier diagonalization: `H (X a (H x)) = Z a x`. -/
theorem xor_fourier (a : G d) (x : Cell d) : H d (X a (H d x)) = Z a x := by
  have h1 : X a (H d x) = H d (Z a x) := by
    ext i
    change ((Real.sqrt (N d) : ℂ))⁻¹ * ∑ j : G d, (χ (i + a) j : ℂ) * x j =
      ((Real.sqrt (N d) : ℂ))⁻¹ * ∑ j : G d, (χ i j : ℂ) * ((χ a j : ℂ) * x j)
    congr 1
    refine Finset.sum_congr rfl fun j _ => ?_
    have hχ : (χ (i + a) j : ℂ) = (χ i j : ℂ) * (χ a j : ℂ) := by
      exact_mod_cast χ_add_left i a j
    rw [hχ, mul_assoc]
  rw [h1, H_sq]

/-! ## 3. Distinguished vector `f`, projection `P`, operator `T`, and loss `L` -/

/-- The unit vector `f = (e₀ - u / √N) / √(1 - 1/N)`. -/
def f (d : ℕ) : Cell d :=
  ((Real.sqrt (1 - (N d)⁻¹) : ℂ))⁻¹ • (e 0 - ((Real.sqrt (N d) : ℂ))⁻¹ • u d)

/-- The scaled vector `g₀ = √(N - 1) f = √N e₀ - u`. -/
def g0 (d : ℕ) : Cell d := (Real.sqrt (N d) : ℂ) • e 0 - u d

theorem sqrt_one_sub_inv_N (hd : 1 ≤ d) :
    Real.sqrt (1 - (N d)⁻¹) = Real.sqrt (t d) / Real.sqrt (N d) := by
  have hN : 0 < N d := N_pos d
  have ht : 0 ≤ t d := (t_pos hd).le
  rw [← Real.sqrt_div ht]
  congr 1
  unfold t
  field_simp [hN.ne']

theorem g0_eq_sqrt_t_smul_f (hd : 1 ≤ d) : g0 d = (Real.sqrt (t d) : ℂ) • f d := by
  have hN : 0 < N d := N_pos d
  have ht : 0 < t d := t_pos hd
  have hsqN : (Real.sqrt (N d) : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (Real.sqrt_pos.mpr hN).ne'
  have hsqt : (Real.sqrt (t d) : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (Real.sqrt_pos.mpr ht).ne'
  have h1 : (Real.sqrt (1 - (N d)⁻¹) : ℂ) = (Real.sqrt (t d) : ℂ) / (Real.sqrt (N d) : ℂ) := by
    exact_mod_cast sqrt_one_sub_inv_N hd
  unfold f g0
  rw [h1, smul_smul, inv_div, mul_div_cancel₀ _ hsqt, smul_sub, smul_smul,
    mul_inv_cancel₀ hsqN, one_smul]

theorem f_eq_inv_sqrt_t_smul_g0 (hd : 1 ≤ d) :
    f d = ((Real.sqrt (t d) : ℂ))⁻¹ • g0 d := by
  have hsqt : (Real.sqrt (t d) : ℂ) ≠ 0 :=
    Complex.ofReal_ne_zero.mpr (Real.sqrt_pos.mpr (t_pos hd)).ne'
  rw [g0_eq_sqrt_t_smul_f hd, smul_smul, inv_mul_cancel₀ hsqt, one_smul]

theorem inner_u_g0 (d : ℕ) : ⟪u d, g0 d⟫_ℂ = 0 := by
  unfold g0
  rw [inner_sub_right, inner_smul_right, inner_u_e0, inner_u_u]
  have hsqN : (Real.sqrt (N d) : ℂ) ≠ 0 :=
    Complex.ofReal_ne_zero.mpr (Real.sqrt_pos.mpr (N_pos d)).ne'
  rw [mul_inv_cancel₀ hsqN, sub_self]

theorem inner_g0_u (d : ℕ) : ⟪g0 d, u d⟫_ℂ = 0 := by
  rw [← inner_conj_symm, inner_u_g0, map_zero]

theorem inner_u_f (hd : 1 ≤ d) : ⟪u d, f d⟫_ℂ = 0 := by
  rw [f_eq_inv_sqrt_t_smul_g0 hd, inner_smul_right, inner_u_g0, mul_zero]

theorem inner_f_u (hd : 1 ≤ d) : ⟪f d, u d⟫_ℂ = 0 := by
  rw [← inner_conj_symm, inner_u_f hd, map_zero]

theorem inner_g0_g0 (d : ℕ) : ⟪g0 d, g0 d⟫_ℂ = (t d : ℂ) := by
  unfold g0
  rw [inner_sub_left, inner_sub_right, inner_sub_right,
    inner_smul_left, inner_smul_right, inner_smul_left, inner_smul_right,
    inner_u_e0, inner_e0_u, inner_u_u]
  have hsqN : (Real.sqrt (N d) : ℂ) ≠ 0 :=
    Complex.ofReal_ne_zero.mpr (Real.sqrt_pos.mpr (N_pos d)).ne'
  have hsq : (Real.sqrt (N d) : ℂ) * (Real.sqrt (N d) : ℂ) = (N d : ℂ) := by
    exact_mod_cast Real.mul_self_sqrt (N_pos d).le
  have he0 : ⟪e (0 : G d), e (0 : G d)⟫_ℂ = 1 := by rw [inner_e_left, e_apply]; simp
  rw [he0]
  simp only [Complex.conj_ofReal, mul_one, mul_inv_cancel₀ hsqN]
  rw [hsq, N_eq_t_add_one]
  push_cast
  ring

theorem norm_g0_sq (d : ℕ) : ‖g0 d‖ ^ 2 = t d := by
  rw [norm_sq_eq_inner_re, inner_g0_g0]; simp

theorem inner_f_f (hd : 1 ≤ d) : ⟪f d, f d⟫_ℂ = 1 := by
  rw [f_eq_inv_sqrt_t_smul_g0 hd, inner_smul_left, inner_smul_right, inner_g0_g0]
  have ht : (t d : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (t_pos hd).ne'
  have hsqt : (Real.sqrt (t d) : ℂ) * (Real.sqrt (t d) : ℂ) = (t d : ℂ) := by
    exact_mod_cast Real.mul_self_sqrt (t_pos hd).le
  simp only [map_inv₀, Complex.conj_ofReal]
  calc ((Real.sqrt (t d) : ℂ))⁻¹ * (((Real.sqrt (t d) : ℂ))⁻¹ * (t d : ℂ))
      = (((Real.sqrt (t d) : ℂ)) * ((Real.sqrt (t d) : ℂ)))⁻¹ * (t d : ℂ) := by
          rw [mul_inv]; ring
    _ = (t d : ℂ)⁻¹ * (t d : ℂ) := by rw [hsqt]
    _ = 1 := inv_mul_cancel₀ ht

@[simp] theorem norm_f (hd : 1 ≤ d) : ‖f d‖ = 1 := by
  have h : ‖f d‖ ^ 2 = 1 := by rw [norm_sq_eq_inner_re, inner_f_f hd]; simp
  nlinarith [norm_nonneg (f d)]

theorem inner_g0_w {a : G d} (ha : a ≠ 0) : ⟪g0 d, w a⟫_ℂ = 1 := by
  unfold g0
  rw [inner_sub_left, inner_smul_left, inner_e_left, w_apply, χ_zero_right, inner_u_w ha]
  have hsqN : (Real.sqrt (N d) : ℂ) ≠ 0 :=
    Complex.ofReal_ne_zero.mpr (Real.sqrt_pos.mpr (N_pos d)).ne'
  simp [mul_inv_cancel₀ hsqN]

theorem inner_w_g0 {a : G d} (ha : a ≠ 0) : ⟪w a, g0 d⟫_ℂ = 1 := by
  rw [← inner_conj_symm, inner_g0_w ha, map_one]

theorem inner_f_w (hd : 1 ≤ d) {a : G d} (ha : a ≠ 0) :
    ⟪f d, w a⟫_ℂ = ((Real.sqrt (t d) : ℂ))⁻¹ := by
  rw [f_eq_inv_sqrt_t_smul_g0 hd, inner_smul_left, inner_g0_w ha]
  simp

theorem inner_w_f (hd : 1 ≤ d) {a : G d} (ha : a ≠ 0) :
    ⟪w a, f d⟫_ℂ = ((Real.sqrt (t d) : ℂ))⁻¹ := by
  rw [← inner_conj_symm, inner_f_w hd ha]
  simp

theorem Z_g0 (a : G d) : Z a (g0 d) = g0 d + u d - w a := by
  unfold g0
  rw [map_sub, map_smul, Z_e0, Z_u]
  abel

theorem Z_f (hd : 1 ≤ d) (a : G d) :
    Z a (f d) = f d + ((Real.sqrt (t d) : ℂ))⁻¹ • (u d - w a) := by
  rw [f_eq_inv_sqrt_t_smul_g0 hd, map_smul, Z_g0]
  have h : g0 d + u d - w a = g0 d + (u d - w a) := by abel
  rw [h, smul_add]

/-- Orthogonal projection `P = I - f f*` onto `f⊥`. -/
def P (d : ℕ) (x : Cell d) : Cell d := x - ⟪f d, x⟫_ℂ • f d

theorem P_add (x y : Cell d) : P d (x + y) = P d x + P d y := by
  unfold P; rw [inner_add_right, add_smul]; abel

theorem P_sub (x y : Cell d) : P d (x - y) = P d x - P d y := by
  unfold P; rw [inner_sub_right, sub_smul]; abel

theorem P_smul (c : ℂ) (x : Cell d) : P d (c • x) = c • P d x := by
  unfold P; rw [inner_smul_right, smul_sub, smul_smul]

theorem P_f (hd : 1 ≤ d) : P d (f d) = 0 := by
  unfold P; rw [inner_f_f hd, one_smul, sub_self]

theorem P_g0 (hd : 1 ≤ d) : P d (g0 d) = 0 := by
  rw [g0_eq_sqrt_t_smul_f hd, P_smul, P_f hd, smul_zero]

theorem P_of_perp {x : Cell d} (hx : ⟪f d, x⟫_ℂ = 0) : P d x = x := by
  unfold P; rw [hx, zero_smul, sub_zero]

theorem P_u (hd : 1 ≤ d) : P d (u d) = u d := P_of_perp (inner_f_u hd)

theorem inner_f_P (hd : 1 ≤ d) (x : Cell d) : ⟪f d, P d x⟫_ℂ = 0 := by
  unfold P; rw [inner_sub_right, inner_smul_right, inner_f_f hd, mul_one, sub_self]

theorem inner_P_f (hd : 1 ≤ d) (x : Cell d) : ⟪P d x, f d⟫_ℂ = 0 := by
  rw [← inner_conj_symm, inner_f_P hd, map_zero]

theorem inner_perp_P {x y : Cell d} (hx : ⟪f d, x⟫_ℂ = 0) : ⟪x, P d y⟫_ℂ = ⟪x, y⟫_ℂ := by
  unfold P
  have hxf : ⟪x, f d⟫_ℂ = 0 := by rw [← inner_conj_symm, hx, map_zero]
  rw [inner_sub_right, inner_smul_right, hxf, mul_zero, sub_zero]

theorem inner_P_perp {x y : Cell d} (hy : ⟪f d, y⟫_ℂ = 0) : ⟪P d x, y⟫_ℂ = ⟪x, y⟫_ℂ := by
  rw [← inner_conj_symm, inner_perp_P hy, inner_conj_symm]

theorem norm_P_sq (hd : 1 ≤ d) (x : Cell d) :
    ‖P d x‖ ^ 2 = ‖x‖ ^ 2 - ‖⟪f d, x⟫_ℂ‖ ^ 2 := by
  have hx : x = P d x + ⟪f d, x⟫_ℂ • f d := by unfold P; abel
  have horth : ⟪P d x, ⟪f d, x⟫_ℂ • f d⟫_ℂ = 0 := by
    rw [inner_smul_right, inner_P_f hd, mul_zero]
  have hpyth : ‖x‖ ^ 2 = ‖P d x‖ ^ 2 + ‖⟪f d, x⟫_ℂ • f d‖ ^ 2 := by
    conv_lhs => rw [hx]
    exact norm_add_sq_orth horth
  rw [norm_smul, norm_f hd, mul_one] at hpyth
  linarith

theorem norm_P_le (hd : 1 ≤ d) (x : Cell d) : ‖P d x‖ ≤ ‖x‖ := by
  have h := norm_P_sq hd x
  have h1 : 0 ≤ ‖⟪f d, x⟫_ℂ‖ ^ 2 := sq_nonneg _
  nlinarith [norm_nonneg (P d x), norm_nonneg x]

/-- Admissibility condition on a complex unitary `V`: `V e₀ = u`. -/
def Valid (V : Unitary d) : Prop := V (e 0) = u d

/-- Conjugated sign operator `Q = V Z_a V*`. -/
def Q (V : Unitary d) (a : G d) : Unitary d :=
  V.symm.trans ((Z a).trans V)

@[simp] theorem Q_apply (V : Unitary d) (a : G d) (x : Cell d) :
    Q V a x = V (Z a (V.symm x)) := rfl

@[simp] theorem Q_sq (V : Unitary d) (a : G d) (x : Cell d) :
    Q V a (Q V a x) = x := by
  simp [Q_apply]

theorem Q_selfAdjoint (V : Unitary d) (a : G d) (x y : Cell d) :
    ⟪Q V a x, y⟫_ℂ = ⟪x, Q V a y⟫_ℂ := by
  simp only [Q_apply]
  calc ⟪V (Z a (V.symm x)), y⟫_ℂ
      = ⟪V (Z a (V.symm x)), V (V.symm y)⟫_ℂ := by simp
    _ = ⟪Z a (V.symm x), V.symm y⟫_ℂ := V.inner_map_map _ _
    _ = ⟪V.symm x, Z a (V.symm y)⟫_ℂ := Z_selfAdjoint a _ _
    _ = ⟪V (V.symm x), V (Z a (V.symm y))⟫_ℂ := (V.inner_map_map _ _).symm
    _ = ⟪x, V (Z a (V.symm y))⟫_ℂ := by simp

theorem Valid.Q_u {V : Unitary d} (hV : Valid V) (a : G d) :
    Q V a (u d) = u d := by
  rw [Q_apply]
  have hsym : V.symm (u d) = e 0 := by rw [← hV]; simp
  rw [hsym, Z_e0, hV]

/-- Averaged operator `T = (1 - 1/N) Z_a + (1/N) Q`. -/
def T (V : Unitary d) (a : G d) (x : Cell d) : Cell d :=
  (((1 - (N d)⁻¹ : ℝ) : ℂ) • Z a x) + (((N d)⁻¹ : ℝ) : ℂ) • Q V a x

/-- Scaled operator `A = N T = (N - 1) Z_a + Q`. -/
def A (V : Unitary d) (a : G d) (x : Cell d) : Cell d :=
  (t d : ℂ) • Z a x + Q V a x

theorem N_smul_T (V : Unitary d) (a : G d) (x : Cell d) :
    (N d : ℂ) • T V a x = A V a x := by
  have hN : (N d : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (N_pos d).ne'
  unfold T A
  rw [smul_add, smul_smul, smul_smul]
  have h1 : (N d : ℂ) * ((1 - (N d)⁻¹ : ℝ) : ℂ) = (t d : ℂ) := by
    unfold t
    push_cast
    field_simp [hN]
  have h2 : (N d : ℂ) * (((N d)⁻¹ : ℝ) : ℂ) = 1 := by
    push_cast
    exact mul_inv_cancel₀ hN
  rw [h1, h2, one_smul]

theorem A_add (V : Unitary d) (a : G d) (x y : Cell d) :
    A V a (x + y) = A V a x + A V a y := by
  unfold A; rw [map_add, map_add, smul_add]; abel

theorem A_sub (V : Unitary d) (a : G d) (x y : Cell d) :
    A V a (x - y) = A V a x - A V a y := by
  unfold A; rw [map_sub, map_sub, smul_sub]; abel

theorem A_smul (V : Unitary d) (a : G d) (c : ℂ) (x : Cell d) :
    A V a (c • x) = c • A V a x := by
  unfold A; rw [map_smul, map_smul, smul_add, smul_comm]

theorem A_selfAdjoint (V : Unitary d) (a : G d) (x y : Cell d) :
    ⟪A V a x, y⟫_ℂ = ⟪x, A V a y⟫_ℂ := by
  unfold A
  rw [inner_add_left, inner_add_right, inner_smul_left, inner_smul_right,
    Complex.conj_ofReal, Z_selfAdjoint, Q_selfAdjoint]

/-- Unit sphere inside `f⊥`. -/
def unitPerp (d : ℕ) : Set (Cell d) := {c | ⟪f d, c⟫_ℂ = 0 ∧ ‖c‖ = 1}

/-- Pointwise projected squared loss `1 - ‖P T c‖²`. -/
def lossAt (V : Unitary d) (a : G d) (c : Cell d) : ℝ :=
  1 - ‖P d (T V a c)‖ ^ 2

theorem N_sq_mul_lossAt (V : Unitary d) (a : G d) (c : Cell d) :
    (N d) ^ 2 * lossAt V a c = (N d) ^ 2 - ‖P d (A V a c)‖ ^ 2 := by
  unfold lossAt
  have h : P d (A V a c) = (N d : ℂ) • P d (T V a c) := by
    rw [← N_smul_T, P_smul]
  rw [h, norm_smul, Complex.norm_real, Real.norm_of_nonneg (N_pos d).le, mul_pow]
  ring

/-- Projected loss `L_a(V) = max_{c ⊥ f, ‖c‖ = 1} (1 - ‖P T c‖²)`. -/
def L (V : Unitary d) (a : G d) : ℝ := sSup (lossAt V a '' unitPerp d)

theorem unitPerp_nonempty (hd : 1 ≤ d) : (unitPerp d).Nonempty :=
  ⟨u d, inner_f_u hd, norm_u d⟩

theorem unitPerp_compact (d : ℕ) : IsCompact (unitPerp d) := by
  have hclosed : IsClosed (unitPerp d) := by
    have h1 : IsClosed {c : Cell d | ⟪f d, c⟫_ℂ = 0} :=
      isClosed_eq (continuous_const.inner continuous_id) continuous_const
    have h2 : IsClosed {c : Cell d | ‖c‖ = 1} :=
      isClosed_eq continuous_norm continuous_const
    exact h1.inter h2
  have hsub : unitPerp d ⊆ Metric.closedBall (0 : Cell d) 1 := by
    intro c hc
    simp [Metric.mem_closedBall, dist_zero_right, hc.2]
  exact (isCompact_closedBall (0 : Cell d) 1).of_isClosed_subset hclosed hsub

theorem continuous_lossAt (V : Unitary d) (a : G d) : Continuous (lossAt V a) := by
  unfold lossAt P T
  have hZ : Continuous (fun c : Cell d => Z a c) := (Z a).continuous
  have hQ : Continuous (fun c : Cell d => Q V a c) := (Q V a).continuous
  have hT : Continuous (fun c : Cell d =>
      (((1 - (N d)⁻¹ : ℝ) : ℂ) • Z a c) + (((N d)⁻¹ : ℝ) : ℂ) • Q V a c) :=
    (Continuous.smul (continuous_const (y := ((1 - (N d)⁻¹ : ℝ) : ℂ))) hZ).add
      (Continuous.smul (continuous_const (y := (((N d)⁻¹ : ℝ) : ℂ))) hQ)
  have hP : Continuous (fun x : Cell d => x - ⟪f d, x⟫_ℂ • f d) :=
    continuous_id.sub
      (Continuous.smul (Continuous.inner (𝕜 := ℂ) (continuous_const (y := f d)) continuous_id)
        (continuous_const (y := f d)))
  exact continuous_const.sub (((hP.comp hT).norm).pow 2)

theorem L_attained (hd : 1 ≤ d) (V : Unitary d) (a : G d) :
    ∃ c ∈ unitPerp d, lossAt V a c = L V a := by
  obtain ⟨c, hc, hmax⟩ :=
    (unitPerp_compact d).exists_isMaxOn (unitPerp_nonempty hd) (continuous_lossAt V a).continuousOn
  refine ⟨c, hc, ?_⟩
  have hne : (lossAt V a '' unitPerp d).Nonempty := ⟨lossAt V a c, c, hc, rfl⟩
  have hbdd : BddAbove (lossAt V a '' unitPerp d) :=
    ⟨lossAt V a c, by rintro _ ⟨y, hy, rfl⟩; exact hmax hy⟩
  apply le_antisymm
  · exact le_csSup hbdd ⟨c, hc, rfl⟩
  · exact csSup_le hne (by rintro _ ⟨y, hy, rfl⟩; exact hmax hy)

theorem le_L (_hd : 1 ≤ d) (V : Unitary d) (a : G d) {c : Cell d} (hc : c ∈ unitPerp d) :
    lossAt V a c ≤ L V a := by
  have hbdd : BddAbove (lossAt V a '' unitPerp d) :=
    ((unitPerp_compact d).image (continuous_lossAt V a)).bddAbove
  exact le_csSup hbdd ⟨c, hc, rfl⟩

theorem L_le (hd : 1 ≤ d) (V : Unitary d) (a : G d) {M : ℝ}
    (hM : ∀ c ∈ unitPerp d, lossAt V a c ≤ M) : L V a ≤ M := by
  obtain ⟨c, hc, hEq⟩ := L_attained hd V a
  rw [← hEq]
  exact hM c hc

/-! ## 4. Universal lower bound and exact equality characterization -/

/-- Test vector component `h = g₀ - t w_a ∈ {u, f}⊥`. -/
def hLow (a : G d) : Cell d := g0 d - (t d : ℂ) • w a

/-- Lower-bound test vector `c = (t - 1) u + hLow a`. -/
def cLow (a : G d) : Cell d := ((t d - 1 : ℝ) : ℂ) • u d + hLow a

theorem inner_u_hLow {a : G d} (ha : a ≠ 0) : ⟪u d, hLow a⟫_ℂ = 0 := by
  unfold hLow
  rw [inner_sub_right, inner_smul_right, inner_u_g0, inner_u_w ha]
  ring

theorem inner_f_hLow (hd : 1 ≤ d) {a : G d} (ha : a ≠ 0) : ⟪f d, hLow a⟫_ℂ = 0 := by
  unfold hLow
  rw [inner_sub_right, inner_smul_right, inner_f_w hd ha, g0_eq_sqrt_t_smul_f hd,
    inner_smul_right, inner_f_f hd, mul_one]
  have hsqt : (Real.sqrt (t d) : ℂ) ≠ 0 :=
    Complex.ofReal_ne_zero.mpr (Real.sqrt_pos.mpr (t_pos hd)).ne'
  have hsq : (Real.sqrt (t d) : ℂ) * (Real.sqrt (t d) : ℂ) = (t d : ℂ) := by
    exact_mod_cast Real.mul_self_sqrt (t_pos hd).le
  rw [← hsq, mul_assoc, mul_inv_cancel₀ hsqt, mul_one, sub_self]

theorem inner_hLow_hLow {a : G d} (ha : a ≠ 0) :
    ⟪hLow a, hLow a⟫_ℂ = (t d * (t d - 1) : ℂ) := by
  unfold hLow
  rw [inner_sub_left, inner_sub_right, inner_sub_right,
    inner_smul_left, inner_smul_right, inner_smul_left, inner_smul_right,
    inner_g0_g0, inner_g0_w ha, inner_w_g0 ha, inner_w_self]
  simp only [Complex.conj_ofReal]
  ring

theorem norm_hLow_sq {a : G d} (ha : a ≠ 0) : ‖hLow a‖ ^ 2 = t d * (t d - 1) := by
  rw [norm_sq_eq_inner_re, inner_hLow_hLow ha]
  simp

theorem inner_f_cLow (hd : 1 ≤ d) {a : G d} (ha : a ≠ 0) : ⟪f d, cLow a⟫_ℂ = 0 := by
  unfold cLow
  rw [inner_add_right, inner_smul_right, inner_f_u hd, inner_f_hLow hd ha]
  ring

theorem norm_cLow_sq {a : G d} (ha : a ≠ 0) :
    ‖cLow a‖ ^ 2 = (t d - 1) * (2 * t d - 1) := by
  unfold cLow
  have horth : ⟪((t d - 1 : ℝ) : ℂ) • u d, hLow a⟫_ℂ = 0 := by
    rw [inner_smul_left, inner_u_hLow ha, mul_zero]
  rw [norm_add_sq_orth horth, norm_smul, norm_u, mul_one,
    Complex.norm_real, Real.norm_eq_abs, sq_abs, norm_hLow_sq ha]
  ring

theorem norm_cLow_pos (hd : 2 ≤ d) {a : G d} (ha : a ≠ 0) : 0 < ‖cLow a‖ := by
  have hsq : 0 < ‖cLow a‖ ^ 2 := by
    rw [norm_cLow_sq ha]
    have ht := t_ge_three hd
    nlinarith
  nlinarith [norm_nonneg (cLow a)]

theorem P_w_eq_hLow (hd : 1 ≤ d) {a : G d} (ha : a ≠ 0) :
    (t d : ℂ) • P d (w a) = -hLow a := by
  unfold P hLow
  rw [inner_f_w hd ha, smul_sub, smul_smul, g0_eq_sqrt_t_smul_f hd]
  have hsqt : (Real.sqrt (t d) : ℂ) ≠ 0 :=
    Complex.ofReal_ne_zero.mpr (Real.sqrt_pos.mpr (t_pos hd)).ne'
  have hsq : (Real.sqrt (t d) : ℂ) * (Real.sqrt (t d) : ℂ) = (t d : ℂ) := by
    exact_mod_cast Real.mul_self_sqrt (t_pos hd).le
  have hcoeff : (t d : ℂ) * ((Real.sqrt (t d) : ℂ))⁻¹ = (Real.sqrt (t d) : ℂ) := by
    rw [← hsq, mul_assoc, mul_inv_cancel₀ hsqt, mul_one]
  rw [hcoeff]
  abel

theorem P_A_cLow (hd : 1 ≤ d) {V : Unitary d} (hV : Valid V) {a : G d} (ha : a ≠ 0) :
    P d (A V a (cLow a)) =
      (-((t d - 1) ^ 2 : ℝ) : ℂ) • u d - ((t d - 2 : ℝ) : ℂ) • hLow a +
        P d (Q V a (hLow a)) := by
  have hZc : Z a (cLow a) = (-((t d - 1 : ℝ) : ℂ)) • u d + g0 d + ((t d - 2 : ℝ) : ℂ) • w a := by
    unfold cLow hLow
    rw [map_add, map_sub, map_smul, map_smul, Z_u, Z_g0, Z_w]
    push_cast
    module
  have hQc : Q V a (cLow a) = ((t d - 1 : ℝ) : ℂ) • u d + Q V a (hLow a) := by
    unfold cLow
    rw [map_add, map_smul, hV.Q_u]
  have hAc : A V a (cLow a) =
      (-((t d - 1) ^ 2 : ℝ) : ℂ) • u d + (t d : ℂ) • g0 d +
      (((t d - 2 : ℝ) : ℂ) * (t d : ℂ)) • w a + Q V a (hLow a) := by
    unfold A
    rw [hZc, hQc]
    push_cast
    module
  rw [hAc, P_add, P_add, P_add, P_smul, P_u hd, P_smul, P_g0 hd, smul_zero, add_zero,
    P_smul, mul_smul, P_w_eq_hLow hd ha]
  push_cast
  module

/-- Exact identity for the lower-bound defect on `cLow a`. -/
theorem lower_gap_identity (hd : 1 ≤ d) {V : Unitary d} (hV : Valid V) {a : G d} (ha : a ≠ 0) :
    (t d - 1) ^ 2 * ‖cLow a‖ ^ 2 - ‖P d (A V a (cLow a))‖ ^ 2 =
      (t d - 2) * ‖hLow a + Q V a (hLow a)‖ ^ 2 + ‖⟪f d, Q V a (hLow a)⟫_ℂ‖ ^ 2 := by
  set h := hLow a
  set q := Q V a h
  have hu_h : ⟪u d, h⟫_ℂ = 0 := inner_u_hLow ha
  have hu_q : ⟪u d, q⟫_ℂ = 0 := by
    change ⟪u d, Q V a h⟫_ℂ = 0
    rw [← Q_selfAdjoint, hV.Q_u, hu_h]
  have hu_Pq : ⟪u d, P d q⟫_ℂ = 0 := by
    rw [inner_perp_P (inner_f_u hd), hu_q]
  have hnorm_q : ‖q‖ = ‖h‖ := (Q V a).norm_map h
  have hnorm_Pq_sq : ‖P d q‖ ^ 2 = ‖h‖ ^ 2 - ‖⟪f d, q⟫_ℂ‖ ^ 2 := by
    rw [norm_P_sq hd q, hnorm_q]
  have hPA : P d (A V a (cLow a)) =
      (-((t d - 1) ^ 2 : ℝ) : ℂ) • u d + (P d q - ((t d - 2 : ℝ) : ℂ) • h) := by
    rw [P_A_cLow hd hV ha]; abel
  have horth1 : ⟪(-((t d - 1) ^ 2 : ℝ) : ℂ) • u d, P d q - ((t d - 2 : ℝ) : ℂ) • h⟫_ℂ = 0 := by
    rw [inner_smul_left, inner_sub_right, inner_smul_right, hu_Pq, hu_h]
    ring
  have hPA_sq : ‖P d (A V a (cLow a))‖ ^ 2 =
      (t d - 1) ^ 4 + ‖P d q - ((t d - 2 : ℝ) : ℂ) • h‖ ^ 2 := by
    rw [hPA, norm_add_sq_orth horth1, norm_smul, norm_u, mul_one,
      norm_neg, Complex.norm_real, Real.norm_eq_abs, sq_abs]
    ring
  have hinner_Pq_h : ⟪P d q, h⟫_ℂ = ⟪q, h⟫_ℂ := inner_P_perp (inner_f_hLow hd ha)
  have hdiff_sq : ‖P d q - ((t d - 2 : ℝ) : ℂ) • h‖ ^ 2 =
      ‖h‖ ^ 2 - ‖⟪f d, q⟫_ℂ‖ ^ 2 - 2 * (t d - 2) * (⟪q, h⟫_ℂ).re + (t d - 2) ^ 2 * ‖h‖ ^ 2 := by
    rw [norm_sub_sq_C, hnorm_Pq_sq, inner_smul_right, hinner_Pq_h,
      Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero,
      norm_smul, Complex.norm_real, Real.norm_eq_abs, mul_pow, sq_abs]
    ring
  have hsum_sq : ‖h + q‖ ^ 2 = 2 * ‖h‖ ^ 2 + 2 * (⟪q, h⟫_ℂ).re := by
    rw [norm_add_sq_C, hnorm_q]
    have hre : (⟪h, q⟫_ℂ).re = (⟪q, h⟫_ℂ).re := by
      rw [← inner_conj_symm, Complex.conj_re]
    rw [hre]
    ring
  have hc_sq : ‖cLow a‖ ^ 2 = (t d - 1) ^ 2 + ‖h‖ ^ 2 := by
    rw [norm_cLow_sq ha, norm_hLow_sq ha]; ring
  rw [hPA_sq, hdiff_sq, hsum_sq, hc_sq]
  ring

/-- Quantitative universal lower bound exposing the defect `(t-2)‖h + Qh‖² + |⟨f, Qh⟩|²`. -/
theorem lower_bound_quantitative (hd : 2 ≤ d) {V : Unitary d} (hV : Valid V)
    {a : G d} (ha : a ≠ 0) :
    (N d) ^ 2 * L V a - (4 * N d - 4) ≥
      ((t d - 2) * ‖hLow a + Q V a (hLow a)‖ ^ 2 + ‖⟪f d, Q V a (hLow a)⟫_ℂ‖ ^ 2) /
        ((t d - 1) * (2 * t d - 1)) := by
  have hd1 : 1 ≤ d := by omega
  have hpos : 0 < ‖cLow a‖ := norm_cLow_pos hd ha
  have hsq_pos : 0 < ‖cLow a‖ ^ 2 := sq_pos_of_pos hpos
  let c : Cell d := ((‖cLow a‖ : ℝ) : ℂ)⁻¹ • cLow a
  have hc : c ∈ unitPerp d := by
    refine ⟨?_, ?_⟩
    · simp only [c, inner_smul_right, inner_f_cLow hd1 ha, mul_zero]
    · simp only [c, norm_smul, norm_inv, Complex.norm_real, Real.norm_of_nonneg hpos.le,
        inv_mul_cancel₀ hpos.ne']
  have hL : lossAt V a c ≤ L V a := le_L hd1 V a hc
  have hN2 : (N d) ^ 2 * lossAt V a c ≤ (N d) ^ 2 * L V a :=
    mul_le_mul_of_nonneg_left hL (sq_nonneg _)
  rw [N_sq_mul_lossAt] at hN2
  have hPAc : ‖P d (A V a c)‖ ^ 2 = ‖P d (A V a (cLow a))‖ ^ 2 / ‖cLow a‖ ^ 2 := by
    simp only [c, A_smul, P_smul, norm_smul, norm_inv, Complex.norm_real,
      Real.norm_of_nonneg hpos.le, mul_pow, inv_pow, div_eq_inv_mul]
  have h4 : (N d) ^ 2 - (t d - 1) ^ 2 = 4 * N d - 4 := by
    rw [N_eq_t_add_one]; ring
  have hgap := lower_gap_identity hd1 hV ha
  have hden : ‖cLow a‖ ^ 2 = (t d - 1) * (2 * t d - 1) := norm_cLow_sq ha
  have hstep : (N d) ^ 2 - ‖P d (A V a c)‖ ^ 2 - (4 * N d - 4) =
      ((t d - 1) ^ 2 * ‖cLow a‖ ^ 2 - ‖P d (A V a (cLow a))‖ ^ 2) / ‖cLow a‖ ^ 2 := by
    rw [hPAc, ← h4]
    field_simp [hsq_pos.ne']
    ring
  rw [hgap, hden] at hstep
  linarith

/-- Part 1: For every admissible unitary `V` and every nonzero `a`, `N² L_a(V) ≥ 4 N - 4`. -/
theorem lower_bound (hd : 2 ≤ d) {V : Unitary d} (hV : Valid V) {a : G d} (ha : a ≠ 0) :
    4 * N d - 4 ≤ (N d) ^ 2 * L V a := by
  have hq := lower_bound_quantitative hd hV ha
  have ht : 3 ≤ t d := t_ge_three hd
  have hnum : 0 ≤ (t d - 2) * ‖hLow a + Q V a (hLow a)‖ ^ 2 + ‖⟪f d, Q V a (hLow a)⟫_ℂ‖ ^ 2 := by
    have : 0 ≤ t d - 2 := by linarith
    positivity
  have hden : 0 < (t d - 1) * (2 * t d - 1) := by nlinarith
  have hdiv : 0 ≤ ((t d - 2) * ‖hLow a + Q V a (hLow a)‖ ^ 2 + ‖⟪f d, Q V a (hLow a)⟫_ℂ‖ ^ 2) /
      ((t d - 1) * (2 * t d - 1)) := div_nonneg hnum hden.le
  linarith

/-- Exact equality characterization: `N² L_a(V) = 4 N - 4 ↔ Q_a h_a = -h_a`. -/
theorem lower_bound_eq_iff (hd : 2 ≤ d) {V : Unitary d} (hV : Valid V) {a : G d} (ha : a ≠ 0) :
    (N d) ^ 2 * L V a = 4 * N d - 4 ↔ Q V a (hLow a) = -hLow a := by
  have hd1 : 1 ≤ d := by omega
  have ht : 3 ≤ t d := t_ge_three hd
  constructor
  · intro heq
    have hq := lower_bound_quantitative hd hV ha
    rw [heq, sub_self] at hq
    have hden : 0 < (t d - 1) * (2 * t d - 1) := by nlinarith
    have hnum_le :
        (t d - 2) * ‖hLow a + Q V a (hLow a)‖ ^ 2 + ‖⟪f d, Q V a (hLow a)⟫_ℂ‖ ^ 2 ≤ 0 := by
      have := (div_le_iff₀ hden).mp hq
      linarith
    have hsq0 : ‖hLow a + Q V a (hLow a)‖ ^ 2 = 0 := by
      have ht2 : 0 < t d - 2 := by linarith
      nlinarith [sq_nonneg ‖hLow a + Q V a (hLow a)‖, sq_nonneg ‖⟪f d, Q V a (hLow a)⟫_ℂ‖]
    have h0 : hLow a + Q V a (hLow a) = 0 := norm_eq_zero.mp (sq_eq_zero_iff.mp hsq0)
    exact eq_neg_of_add_eq_zero_right h0
  · intro hQh
    apply le_antisymm _ (lower_bound hd hV ha)
    have hN2pos : 0 < (N d) ^ 2 := sq_pos_of_pos (N_pos d)
    have h4 : (N d) ^ 2 - (t d - 1) ^ 2 = 4 * N d - 4 := by rw [N_eq_t_add_one]; ring
    suffices hle : ∀ c ∈ unitPerp d, (t d - 1) ^ 2 ≤ ‖P d (A V a c)‖ ^ 2 by
      have hL : L V a ≤ (4 * N d - 4) / (N d) ^ 2 := by
        apply L_le hd1
        intro c hc
        rw [le_div_iff₀ hN2pos, mul_comm, N_sq_mul_lossAt]
        linarith [hle c hc]
      exact (le_div_iff₀ hN2pos).mp hL |> fun h => by linarith
    intro c hc
    -- Orthonormal basis e1 = u, e2 = -hLow / ‖hLow‖ of the invariant plane K ⊂ f⊥
    have hg_pos : 0 < Real.sqrt (t d * (t d - 1)) := Real.sqrt_pos.mpr (by nlinarith)
    have hnh : ‖hLow a‖ = Real.sqrt (t d * (t d - 1)) := by
      rw [← Real.sqrt_sq (norm_nonneg _), norm_hLow_sq ha]
    set g : ℝ := Real.sqrt (t d * (t d - 1))
    let e2 : Cell d := (-((g : ℂ)⁻¹)) • hLow a
    have hne2 : ‖e2‖ = 1 := by
      simp only [e2, norm_smul, norm_neg, norm_inv, Complex.norm_real,
        Real.norm_of_nonneg hg_pos.le, hnh]
      exact inv_mul_cancel₀ hg_pos.ne'
    have hu_e2 : ⟪u d, e2⟫_ℂ = 0 := by
      simp only [e2, inner_smul_right, inner_u_hLow ha, mul_zero]
    have hf_e2 : ⟪f d, e2⟫_ℂ = 0 := by
      simp only [e2, inner_smul_right, inner_f_hLow hd1 ha, mul_zero]
    have hgne : (g : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hg_pos.ne'
    -- Action of P ∘ A on u and e2
    have hPA_u : P d (A V a (u d)) = u d + (g : ℂ) • e2 := by
      unfold A
      rw [Z_u, hV.Q_u, P_add, P_smul, P_u hd1, P_w_eq_hLow hd1 ha]
      have hgC : (g : ℂ) * (-((g : ℂ)⁻¹)) = -1 := by rw [mul_neg, mul_inv_cancel₀ hgne]
      simp only [e2, smul_smul, hgC, neg_one_smul]
      abel
    have hPA_h : P d (A V a (hLow a)) = (-(t d * (t d - 1) : ℝ) : ℂ) • u d := by
      have hZh : Z a (hLow a) = (-(t d - 1 : ℝ) : ℂ) • u d + g0 d - w a := by
        unfold hLow
        rw [map_sub, map_smul, Z_g0, Z_w]
        push_cast
        module
      unfold A
      rw [hZh, hQh, P_add, P_smul, P_sub, P_add, P_smul, P_u hd1, P_g0 hd1, add_zero,
        smul_sub, smul_smul, P_w_eq_hLow hd1 ha, show P d (-hLow a) = -hLow a by
          rw [← neg_one_smul ℂ, P_smul, P_of_perp (inner_f_hLow hd1 ha), neg_one_smul]]
      push_cast
      module
    have hPA_e2 : P d (A V a e2) = (g : ℂ) • u d := by
      simp only [e2, A_smul, P_smul, hPA_h, smul_smul]
      congr 1
      have hgsq : (g : ℂ) * (g : ℂ) = (t d * (t d - 1) : ℂ) := by
        exact_mod_cast Real.mul_self_sqrt (show 0 ≤ t d * (t d - 1) by nlinarith)
      push_cast
      rw [← hgsq]
      field_simp [hgne]
    -- Orthogonal decomposition c = p + r with p = α u + β e2 and r ⊥ u, e2, f
    let α : ℂ := ⟪u d, c⟫_ℂ
    let β : ℂ := ⟪e2, c⟫_ℂ
    let p : Cell d := α • u d + β • e2
    let r : Cell d := c - p
    have hr_u : ⟪u d, r⟫_ℂ = 0 := by
      simp only [r, p, α, inner_sub_right, inner_add_right, inner_smul_right,
        inner_u_u, hu_e2, mul_one, mul_zero, add_zero, sub_self]
    have hr_e2 : ⟪e2, r⟫_ℂ = 0 := by
      have he2_u : ⟪e2, u d⟫_ℂ = 0 := by rw [← inner_conj_symm, hu_e2, map_zero]
      have he2_e2 : ⟪e2, e2⟫_ℂ = 1 := by
        rw [inner_self_eq_norm_sq_to_K, hne2]; simp
      simp only [r, p, β, inner_sub_right, inner_add_right, inner_smul_right,
        he2_u, he2_e2, mul_one, mul_zero, zero_add, sub_self]
    have hr_f : ⟪f d, r⟫_ℂ = 0 := by
      simp only [r, p, inner_sub_right, inner_add_right, inner_smul_right,
        hc.1, inner_f_u hd1, hf_e2, mul_zero, add_zero, sub_self]
    have hr_h : ⟪hLow a, r⟫_ℂ = 0 := by
      have h1 : hLow a = (-(g : ℂ)) • e2 := by
        simp only [e2, smul_smul, neg_mul, mul_neg, neg_neg, mul_inv_cancel₀ hgne, one_smul]
      rw [h1, inner_smul_left, hr_e2, mul_zero]
    have hr_g0 : ⟪g0 d, r⟫_ℂ = 0 := by
      rw [g0_eq_sqrt_t_smul_f hd1, inner_smul_left, hr_f, mul_zero]
    have hr_w : ⟪w a, r⟫_ℂ = 0 := by
      have htne : (t d : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr (t_pos hd1).ne'
      have hw : (t d : ℂ) • w a = g0 d - hLow a := by unfold hLow; abel
      have h0 : ⟪(t d : ℂ) • w a, r⟫_ℂ = 0 := by
        rw [hw, inner_sub_left, hr_g0, hr_h, sub_self]
      rw [inner_smul_left, Complex.conj_ofReal] at h0
      exact (mul_eq_zero.mp h0).resolve_left htne
    -- P(A p) ∈ K and P(A r) ⊥ K
    have hPA_p : P d (A V a p) = (α + (g : ℂ) * β) • u d + ((g : ℂ) * α) • e2 := by
      simp only [p, A_add, A_smul, P_add, P_smul, hPA_u, hPA_e2]
      module
    have hPAr_u : ⟪u d, P d (A V a r)⟫_ℂ = 0 := by
      rw [inner_perp_P (inner_f_u hd1), ← A_selfAdjoint, ← inner_P_perp hr_f, hPA_u,
        inner_add_left, inner_smul_left, hr_u, hr_e2]
      simp
    have hPAr_e2 : ⟪e2, P d (A V a r)⟫_ℂ = 0 := by
      rw [inner_perp_P hf_e2, ← A_selfAdjoint, ← inner_P_perp hr_f, hPA_e2,
        inner_smul_left, hr_u]
      simp
    have horth_PA : ⟪P d (A V a p), P d (A V a r)⟫_ℂ = 0 := by
      rw [hPA_p, inner_add_left, inner_smul_left, inner_smul_left, hPAr_u, hPAr_e2]
      simp
    -- Norm bound on K (exact sum-of-squares identity!)
    have hp_sq : ‖p‖ ^ 2 = ‖α‖ ^ 2 + ‖β‖ ^ 2 := by
      have h : ⟪α • u d, β • e2⟫_ℂ = 0 := by
        rw [inner_smul_left, inner_smul_right, hu_e2, mul_zero, mul_zero]
      rw [show p = α • u d + β • e2 from rfl, norm_add_sq_orth h]
      simp [norm_smul, hne2]
    have hPAp_sq : ‖P d (A V a p)‖ ^ 2 = ‖α + (g : ℂ) * β‖ ^ 2 + g ^ 2 * ‖α‖ ^ 2 := by
      have h : ⟪(α + (g : ℂ) * β) • u d, ((g : ℂ) * α) • e2⟫_ℂ = 0 := by
        rw [inner_smul_left, inner_smul_right, hu_e2, mul_zero, mul_zero]
      rw [hPA_p, norm_add_sq_orth h]
      simp [norm_smul, hne2, Complex.norm_real, Real.norm_of_nonneg hg_pos.le, mul_pow]
    have hK_bound : (t d - 1) ^ 2 * ‖p‖ ^ 2 ≤ ‖P d (A V a p)‖ ^ 2 := by
      rw [hPAp_sq, hp_sq]
      have hgsq : g ^ 2 = t d * (t d - 1) := Real.sq_sqrt (by nlinarith)
      have hsq_nonneg : 0 ≤ ‖(Real.sqrt (t d) : ℂ) * α + (Real.sqrt (t d - 1) : ℂ) * β‖ ^ 2 :=
        sq_nonneg _
      have hexp1 : ‖α + (g : ℂ) * β‖ ^ 2 =
          ‖α‖ ^ 2 + g ^ 2 * ‖β‖ ^ 2 + 2 * g * (α * conj β).re := by
        rw [Complex.sq_norm, Complex.sq_norm, Complex.sq_norm]
        simp only [Complex.normSq_add, Complex.normSq_ofReal, map_mul, Complex.conj_ofReal,
          Complex.mul_re, Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im]
        ring
      have hprod : Real.sqrt (t d) * Real.sqrt (t d - 1) = g := by
        rw [← Real.sqrt_mul (t_pos hd1).le]
      have hexp2 : ‖(Real.sqrt (t d) : ℂ) * α + (Real.sqrt (t d - 1) : ℂ) * β‖ ^ 2 =
          t d * ‖α‖ ^ 2 + (t d - 1) * ‖β‖ ^ 2 + 2 * g * (α * conj β).re := by
        rw [Complex.sq_norm, Complex.sq_norm, Complex.sq_norm]
        have hst : Real.sqrt (t d) * Real.sqrt (t d) = t d := Real.mul_self_sqrt (t_pos hd1).le
        have hst1 : Real.sqrt (t d - 1) * Real.sqrt (t d - 1) = t d - 1 :=
          Real.mul_self_sqrt (by linarith)
        simp only [Complex.normSq_add, Complex.normSq_ofReal, map_mul, Complex.conj_ofReal]
        have hre : ((Real.sqrt (t d) : ℂ) * α * ((Real.sqrt (t d - 1) : ℂ) * conj β)).re =
            g * (α * conj β).re := by
          have : (Real.sqrt (t d) : ℂ) * α * ((Real.sqrt (t d - 1) : ℂ) * conj β) =
              (g : ℂ) * (α * conj β) := by
            rw [← hprod]; push_cast; ring
          rw [this, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
        rw [hre, hst, hst1]
        ring
      rw [hexp1, hgsq]
      linarith
    -- Norm bound on K⊥ via reverse triangle inequality
    have hZr_f : ⟪f d, Z a r⟫_ℂ = 0 := by
      rw [← Z_selfAdjoint, Z_f hd1, inner_add_left, inner_smul_left,
        hr_f, inner_sub_left, hr_u, hr_w]
      simp
    have hPZr : P d (Z a r) = Z a r := P_of_perp hZr_f
    have hR_bound : (t d - 1) ^ 2 * ‖r‖ ^ 2 ≤ ‖P d (A V a r)‖ ^ 2 := by
      have hPAr : P d (A V a r) = (t d : ℂ) • Z a r + P d (Q V a r) := by
        unfold A; rw [P_add, P_smul, hPZr]
      have h1 : ‖(t d : ℂ) • Z a r‖ = t d * ‖r‖ := by
        rw [norm_smul, Complex.norm_real, Real.norm_of_nonneg (t_pos hd1).le, (Z a).norm_map]
      have h2 : ‖P d (Q V a r)‖ ≤ ‖r‖ := by
        calc ‖P d (Q V a r)‖ ≤ ‖Q V a r‖ := norm_P_le hd1 _
          _ = ‖r‖ := (Q V a).norm_map r
      have hrev : (t d - 1) * ‖r‖ ≤ ‖P d (A V a r)‖ := by
        have htri := norm_sub_norm_le ((t d : ℂ) • Z a r) (-P d (Q V a r))
        rw [sub_neg_eq_add, ← hPAr, norm_neg, h1] at htri
        linarith
      have hnonneg : 0 ≤ (t d - 1) * ‖r‖ := mul_nonneg (by linarith) (norm_nonneg r)
      nlinarith
    -- Combine K and K⊥
    have hc_eq : c = p + r := by simp [r]
    have horth_pr : ⟪p, r⟫_ℂ = 0 := by
      simp only [p, inner_add_left, inner_smul_left, hr_u, hr_e2, mul_zero, add_zero]
    have hc_sq : ‖p‖ ^ 2 + ‖r‖ ^ 2 = 1 := by
      have h := congrArg (fun x => ‖x‖ ^ 2) hc_eq
      rw [hc.2, one_pow, norm_add_sq_orth horth_pr] at h
      linarith
    have hPAc_sq : ‖P d (A V a c)‖ ^ 2 = ‖P d (A V a p)‖ ^ 2 + ‖P d (A V a r)‖ ^ 2 := by
      conv_lhs => rw [hc_eq, A_add, P_add]
      exact norm_add_sq_orth horth_PA
    rw [hPAc_sq]
    nlinarith

/-! ## 5. Candidate permutation, simultaneous upper bound, and asymptotic limit -/

/-- Highest-set-bit complement involution `π` on `G d`:
`π(0) = 0`; for `j ≠ 0` with highest set bit `k`, keep `k` and higher bits, complement bits `< k`. -/
def pi (j : G d) : G d :=
  if h : (Finset.univ.filter fun i : Fin d => j i ≠ 0).Nonempty then
    let k := (Finset.univ.filter fun i : Fin d => j i ≠ 0).max' h
    fun i => if i < k then j i + 1 else j i
  else
    0

@[simp] theorem pi_zero (d : ℕ) : pi (0 : G d) = 0 := by
  unfold pi
  simp

private theorem zmod2_add_one_add_one (b : ZMod 2) : b + 1 + 1 = b :=
  (show ∀ x : ZMod 2, x + 1 + 1 = x by decide) b

private theorem zmod2_mul_add_one (b : ZMod 2) : b * (b + 1) = 0 :=
  (show ∀ x : ZMod 2, x * (x + 1) = 0 by decide) b

private theorem zmod2_eq_one_of_ne_zero {b : ZMod 2} (hb : b ≠ 0) : b = 1 :=
  (show ∀ x : ZMod 2, x ≠ 0 → x = 1 by decide) b hb

private theorem pi_eq_of_max {j : G d} {k : Fin d}
    (h : (Finset.univ.filter fun i : Fin d => j i ≠ 0).Nonempty)
    (hk : (Finset.univ.filter fun i : Fin d => j i ≠ 0).max' h = k) :
    pi j = fun i => if i < k then j i + 1 else j i := by
  unfold pi
  simp only [h, ↓reduceDIte, hk]

theorem pi_involutive (j : G d) : pi (pi j) = j := by
  by_cases h : (Finset.univ.filter fun i : Fin d => j i ≠ 0).Nonempty
  · set S := Finset.univ.filter fun i : Fin d => j i ≠ 0
    set k := S.max' h
    have hk_mem : k ∈ S := Finset.max'_mem S h
    have hjk : j k ≠ 0 := (Finset.mem_filter.mp hk_mem).2
    have hpi_def : pi j = fun i => if i < k then j i + 1 else j i :=
      pi_eq_of_max h rfl
    set S' := Finset.univ.filter fun i : Fin d => pi j i ≠ 0
    have h' : S'.Nonempty := by
      refine ⟨k, Finset.mem_filter.mpr ⟨Finset.mem_univ k, ?_⟩⟩
      rw [hpi_def]; simp [hjk]
    have hmax' : S'.max' h' = k := by
      apply le_antisymm
      · apply Finset.max'_le
        intro i hi
        have hne : pi j i ≠ 0 := (Finset.mem_filter.mp hi).2
        by_contra hlt
        push Not at hlt
        have hnotlt : ¬ i < k := not_lt.mpr hlt.le
        rw [hpi_def] at hne
        simp only [hnotlt, ↓reduceIte] at hne
        have hi_mem : i ∈ S := Finset.mem_filter.mpr ⟨Finset.mem_univ i, hne⟩
        exact absurd (Finset.le_max' S i hi_mem) (not_le.mpr hlt)
      · exact Finset.le_max' S' k (Finset.mem_filter.mpr ⟨Finset.mem_univ k, by
          rw [hpi_def]; simp [hjk]⟩)
    have hpi2 : pi (pi j) = fun i => if i < k then pi j i + 1 else pi j i :=
      pi_eq_of_max h' hmax'
    funext i
    rw [hpi2, hpi_def]
    by_cases hik : i < k
    · simp [hik, zmod2_add_one_add_one]
    · simp [hik]
  · have hj0 : j = 0 := by
      funext i
      by_contra hne
      exact h ⟨i, Finset.mem_filter.mpr ⟨Finset.mem_univ i, hne⟩⟩
    rw [hj0, pi_zero, pi_zero]

/-- `π` packaged as a permutation of `G d`. -/
def piEquiv (d : ℕ) : Equiv.Perm (G d) :=
  Function.Involutive.toPerm pi pi_involutive

@[simp] theorem piEquiv_apply (j : G d) : piEquiv d j = pi j := rfl

@[simp] theorem piEquiv_symm_apply (j : G d) : (piEquiv d).symm j = pi j := rfl

theorem dot_pi {j : G d} (hj : j ≠ 0) : dot j (pi j) = 1 := by
  have h : (Finset.univ.filter fun i : Fin d => j i ≠ 0).Nonempty := by
    obtain ⟨i, hi⟩ := Function.ne_iff.mp hj
    exact ⟨i, Finset.mem_filter.mpr ⟨Finset.mem_univ i, hi⟩⟩
  set S := Finset.univ.filter fun i : Fin d => j i ≠ 0
  set k := S.max' h
  have hjk : j k ≠ 0 := (Finset.mem_filter.mp (Finset.max'_mem S h)).2
  have hjk1 : j k = 1 := zmod2_eq_one_of_ne_zero hjk
  have hpi_def : pi j = fun i => if i < k then j i + 1 else j i :=
    pi_eq_of_max h rfl
  unfold dot
  rw [hpi_def]
  have hterm : ∀ i : Fin d, j i * (if i < k then j i + 1 else j i) = if i = k then 1 else 0 := by
    intro i
    rcases lt_trichotomy i k with hlt | rfl | hgt
    · simp [hlt, hlt.ne, zmod2_mul_add_one]
    · simp [hjk1]
    · have hnotlt : ¬ i < k := not_lt.mpr hgt.le
      have hji0 : j i = 0 := by
        by_contra hne
        exact absurd (Finset.le_max' S i (Finset.mem_filter.mpr ⟨Finset.mem_univ i, hne⟩))
          (not_le.mpr hgt)
      simp [hnotlt, hgt.ne', hji0]
  simp_rw [hterm]
  simp

theorem χ_pi {j : G d} (hj : j ≠ 0) : χ j (pi j) = -1 := by
  simp [χ, dot_pi hj]

/-- Candidate common unitary `V_walsh d`: `V e_j = H e_{π(j)} = w_{π(j)}`. -/
def V_walsh (d : ℕ) : Unitary d :=
  (LinearIsometryEquiv.piLpCongrLeft 2 ℂ ℂ (piEquiv d)).trans (H d)

theorem V_walsh_e (j : G d) : V_walsh d (e j) = H d (e (pi j)) := by
  unfold V_walsh
  simp only [LinearIsometryEquiv.trans_apply, e]
  rw [EuclideanSpace.piLpCongrLeft_single]
  rfl

theorem V_walsh_valid (d : ℕ) : Valid (V_walsh d) := by
  unfold Valid
  rw [V_walsh_e, pi_zero, H_e0]

theorem Q_V_walsh_w {a : G d} (ha : a ≠ 0) : Q (V_walsh d) a (w a) = -w a := by
  have hVw : V_walsh d (e (pi a)) = w a := by
    rw [V_walsh_e, pi_involutive, H_e]
  have hsym : (V_walsh d).symm (w a) = e (pi a) := by
    rw [← hVw]; simp
  rw [Q_apply, hsym, Z_e, χ_pi ha, map_smul, hVw]
  simp

private theorem upper_bound_scalar {t x v : ℝ} (ht : 3 ≤ t) (hx : x ^ 2 ≤ 1) :
    t * (4 - 2 * x ^ 2 - v ^ 2) +
      (Real.sqrt (2 * t) * x + Real.sqrt ((t - 1) / t) * v) ^ 2 ≤ 4 * (t + 1) - 2 := by
  have ht_pos : 0 < t := by linarith
  have h2t_nn : 0 ≤ 2 * t := by linarith
  have hfrac_nn : 0 ≤ (t - 1) / t := div_nonneg (by linarith) ht_pos.le
  set A : ℝ := Real.sqrt (2 * t) * x
  set B : ℝ := Real.sqrt ((t - 1) / t) * v
  have hA2 : A ^ 2 = 2 * t * x ^ 2 := by
    simp only [A, mul_pow, Real.sq_sqrt h2t_nn]
  have hB2 : B ^ 2 = (t - 1) / t * v ^ 2 := by
    simp only [B, mul_pow, Real.sq_sqrt hfrac_nn]
  have htB2 : t * B ^ 2 = (t - 1) * v ^ 2 := by
    rw [hB2]; field_simp [ht_pos.ne']
  have hkey : t * (2 * x ^ 2 + t * v ^ 2 - 2 * A * B - B ^ 2) = (A - t * B) ^ 2 + v ^ 2 := by
    have h1 : t * (2 * x ^ 2 + t * v ^ 2 - 2 * A * B - B ^ 2) =
        2 * t * x ^ 2 + t ^ 2 * v ^ 2 - 2 * t * A * B - t * B ^ 2 := by ring
    have h2 : (A - t * B) ^ 2 + v ^ 2 =
        A ^ 2 - 2 * t * A * B + t * (t * B ^ 2) + v ^ 2 := by ring
    rw [h1, h2, hA2, htB2]
    ring
  have hdiff : 0 ≤ 2 * x ^ 2 + t * v ^ 2 - 2 * A * B - B ^ 2 := by
    have hnn : 0 ≤ (A - t * B) ^ 2 + v ^ 2 := by positivity
    nlinarith
  have hsq : (A + B) ^ 2 = 2 * t * x ^ 2 + 2 * A * B + B ^ 2 := by
    rw [add_sq, hA2]
  have hmul : t * (4 - 2 * x ^ 2 - v ^ 2) = 4 * t - 2 * t * x ^ 2 - t * v ^ 2 := by ring
  linarith

/-- General upper bound: any admissible unitary with `Q_a w_a = -w_a` satisfies
`N² L_a(V) ≤ 4 N - 2`. -/
theorem upper_bound_of_sign_flip (hd : 2 ≤ d) {V : Unitary d} (hV : Valid V)
    {a : G d} (ha : a ≠ 0) (hQw : Q V a (w a) = -w a) :
    (N d) ^ 2 * L V a ≤ 4 * N d - 2 := by
  have hd1 : 1 ≤ d := by omega
  have ht : 3 ≤ t d := t_ge_three hd
  have ht_pos : 0 < t d := t_pos hd1
  have hN2pos : 0 < (N d) ^ 2 := sq_pos_of_pos (N_pos d)
  suffices hpt : ∀ c ∈ unitPerp d, (N d) ^ 2 * lossAt V a c ≤ 4 * N d - 2 by
    have hL : L V a ≤ (4 * N d - 2) / (N d) ^ 2 := by
      apply L_le hd1
      intro c hc
      rw [le_div_iff₀ hN2pos, mul_comm]
      exact hpt c hc
    exact (le_div_iff₀ hN2pos).mp hL |> fun h => by linarith
  intro c hc
  -- Step 1: exact identity N² (1 - ‖PTc‖²) = t ‖(Z - Q)c‖² + |⟨f, (tZ + Q)c⟩|²
  have hexact : (N d) ^ 2 * lossAt V a c =
      t d * ‖Z a c - Q V a c‖ ^ 2 + ‖⟪f d, A V a c⟫_ℂ‖ ^ 2 := by
    rw [N_sq_mul_lossAt, norm_P_sq hd1 (A V a c)]
    have hZc : ‖Z a c‖ = 1 := by rw [(Z a).norm_map, hc.2]
    have hQc : ‖Q V a c‖ = 1 := by rw [(Q V a).norm_map, hc.2]
    have hA_sq : ‖A V a c‖ ^ 2 = (t d) ^ 2 + 1 + 2 * t d * (⟪Z a c, Q V a c⟫_ℂ).re := by
      unfold A
      rw [norm_add_sq_C, norm_smul, Complex.norm_real, Real.norm_of_nonneg ht_pos.le,
        hZc, mul_one, hQc, inner_smul_left, Complex.conj_ofReal,
        Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im]
      ring
    have hdiff_sq : ‖Z a c - Q V a c‖ ^ 2 = 2 - 2 * (⟪Z a c, Q V a c⟫_ℂ).re := by
      rw [norm_sub_sq_C, hZc, hQc]
      ring
    rw [hA_sq, hdiff_sq, N_eq_t_add_one]
    ring
  -- Step 2: h = f - w / √t satisfies h ⊥ u, w, ‖h‖² = (t - 1)/t, Z h = h
  let h : Cell d := f d - ((Real.sqrt (t d) : ℂ))⁻¹ • w a
  have hh_u : ⟪u d, h⟫_ℂ = 0 := by
    simp only [h, inner_sub_right, inner_smul_right, inner_u_f hd1, inner_u_w ha, mul_zero, sub_zero]
  have hh_w : ⟪w a, h⟫_ℂ = 0 := by
    simp only [h, inner_sub_right, inner_smul_right, inner_w_f hd1 ha, inner_w_self,
      mul_one, sub_self]
  have hh_sq : ‖h‖ ^ 2 = (t d - 1) / t d := by
    have hinv_sq : ‖((Real.sqrt (t d) : ℂ))⁻¹‖ ^ 2 = (t d)⁻¹ := by
      rw [norm_inv, Complex.norm_real, Real.norm_of_nonneg (Real.sqrt_nonneg _),
        inv_pow, Real.sq_sqrt ht_pos.le]
    have hf_sq : ‖f d‖ ^ 2 = ‖h‖ ^ 2 + (t d)⁻¹ := by
      have hf_eq : f d = h + ((Real.sqrt (t d) : ℂ))⁻¹ • w a := by simp [h]
      have horth : ⟪h, ((Real.sqrt (t d) : ℂ))⁻¹ • w a⟫_ℂ = 0 := by
        rw [inner_smul_right, ← inner_conj_symm, hh_w, map_zero, mul_zero]
      conv_lhs => rw [hf_eq]
      rw [norm_add_sq_orth horth, norm_smul, norm_w, mul_one, hinv_sq]
    rw [norm_f hd1, one_pow] at hf_sq
    have hmul := congrArg (· * t d) hf_sq
    rw [add_mul, inv_mul_cancel₀ ht_pos.ne'] at hmul
    rw [eq_div_iff ht_pos.ne']
    linarith
  have hZh : Z a h = h := by
    simp only [h, map_sub, map_smul, Z_f hd1, Z_w]
    module
  -- Step 3: decompose c = p + z with p ∈ span{u, w}, z ⊥ u, w
  let α : ℂ := ⟪u d, c⟫_ℂ
  let β : ℂ := ⟪w a, c⟫_ℂ
  let p : Cell d := α • u d + β • w a
  let z : Cell d := c - p
  have hz_u : ⟪u d, z⟫_ℂ = 0 := by
    simp only [z, p, α, inner_sub_right, inner_add_right, inner_smul_right,
      inner_u_u, inner_u_w ha, mul_one, mul_zero, add_zero, sub_self]
  have hz_w : ⟪w a, z⟫_ℂ = 0 := by
    simp only [z, p, β, inner_sub_right, inner_add_right, inner_smul_right,
      inner_w_u ha, inner_w_self, mul_one, mul_zero, zero_add, sub_self]
  have hZz_u : ⟪u d, Z a z⟫_ℂ = 0 := by rw [← Z_selfAdjoint, Z_u, hz_w]
  have hZz_w : ⟪w a, Z a z⟫_ℂ = 0 := by rw [← Z_selfAdjoint, Z_w, hz_u]
  have hQz_u : ⟪u d, Q V a z⟫_ℂ = 0 := by rw [← Q_selfAdjoint, hV.Q_u, hz_u]
  have hQz_w : ⟪w a, Q V a z⟫_ℂ = 0 := by
    rw [← Q_selfAdjoint, hQw, inner_neg_left, hz_w, neg_zero]
  have hQh_u : ⟪u d, Q V a h⟫_ℂ = 0 := by rw [← Q_selfAdjoint, hV.Q_u, hh_u]
  have hQh_w : ⟪w a, Q V a h⟫_ℂ = 0 := by
    rw [← Q_selfAdjoint, hQw, inner_neg_left, hh_w, neg_zero]
  let x : ℝ := ‖p‖
  let v : ℝ := ‖Z a z + Q V a z‖
  have hp_sq : x ^ 2 = ‖α‖ ^ 2 + ‖β‖ ^ 2 := by
    have h0 : ⟪α • u d, β • w a⟫_ℂ = 0 := by
      rw [inner_smul_left, inner_smul_right, inner_u_w ha, mul_zero, mul_zero]
    rw [show x = ‖α • u d + β • w a‖ from rfl, norm_add_sq_orth h0]
    simp [norm_smul]
  have hc_sq : x ^ 2 + ‖z‖ ^ 2 = 1 := by
    have horth : ⟪p, z⟫_ℂ = 0 := by
      simp only [p, inner_add_left, inner_smul_left, hz_u, hz_w, mul_zero, add_zero]
    have h2 : ‖p + z‖ ^ 2 = ‖c‖ ^ 2 := by
      rw [show p + z = c from add_sub_cancel p c]
    rw [hc.2, one_pow, norm_add_sq_orth horth] at h2
    linarith
  have hx_le_one : x ^ 2 ≤ 1 := by linarith [sq_nonneg ‖z‖]
  -- Step 4: ‖(Z - Q)c‖² = 4 - 2x² - v²
  have hZQ_p : Z a p - Q V a p = (β - α) • u d + (α + β) • w a := by
    simp only [p, map_add, map_smul, Z_u, Z_w, hV.Q_u, hQw]
    module
  have hZQ_p_sq : ‖Z a p - Q V a p‖ ^ 2 = 2 * x ^ 2 := by
    have h0 : ⟪(β - α) • u d, (α + β) • w a⟫_ℂ = 0 := by
      rw [inner_smul_left, inner_smul_right, inner_u_w ha, mul_zero, mul_zero]
    rw [hZQ_p, norm_add_sq_orth h0, norm_smul, norm_u, mul_one, norm_smul, norm_w, mul_one]
    have hpar : ‖β - α‖ ^ 2 + ‖α + β‖ ^ 2 = 2 * (‖α‖ ^ 2 + ‖β‖ ^ 2) := by
      rw [Complex.sq_norm, Complex.sq_norm, Complex.sq_norm, Complex.sq_norm]
      simp only [Complex.normSq_sub, Complex.normSq_add, Complex.mul_re,
        Complex.conj_re, Complex.conj_im]
      ring
    rw [hpar, hp_sq]
  have hZQ_z_sq : ‖Z a z - Q V a z‖ ^ 2 = 4 - 4 * x ^ 2 - v ^ 2 := by
    have hpar : ‖Z a z + Q V a z‖ ^ 2 + ‖Z a z - Q V a z‖ ^ 2 =
        2 * ‖Z a z‖ ^ 2 + 2 * ‖Q V a z‖ ^ 2 := by
      rw [norm_add_sq_C, norm_sub_sq_C]; ring
    rw [(Z a).norm_map, (Q V a).norm_map] at hpar
    change v ^ 2 + ‖Z a z - Q V a z‖ ^ 2 = 2 * ‖z‖ ^ 2 + 2 * ‖z‖ ^ 2 at hpar
    linarith
  have hZQ_c_sq : ‖Z a c - Q V a c‖ ^ 2 = 4 - 2 * x ^ 2 - v ^ 2 := by
    have hZz_eq : Z a z = Z a c - Z a p := map_sub (Z a) c p
    have hQz_eq : Q V a z = Q V a c - Q V a p := map_sub (Q V a) c p
    have h1 : Z a c - Q V a c = (Z a p - Q V a p) + (Z a z - Q V a z) := by
      rw [hZz_eq, hQz_eq]; abel
    have horth : ⟪Z a p - Q V a p, Z a z - Q V a z⟫_ℂ = 0 := by
      rw [hZQ_p, inner_add_left, inner_smul_left, inner_smul_left,
        inner_sub_right, inner_sub_right, hZz_u, hQz_u, hZz_w, hQz_w]
      simp
    rw [h1, norm_add_sq_orth horth, hZQ_p_sq, hZQ_z_sq]
    ring
  -- Step 5: bound |⟨f, (tZ + Q)c⟩| ≤ Aval + Bval
  have hrem : A V a (f d) - ((t d - 1 : ℝ) : ℂ) • f d =
      (Real.sqrt (t d) : ℂ) • (u d - w a) + (Z a h + Q V a h) := by
    have hsqt : (Real.sqrt (t d) : ℂ) ≠ 0 :=
      Complex.ofReal_ne_zero.mpr (Real.sqrt_pos.mpr ht_pos).ne'
    have hsq : (Real.sqrt (t d) : ℂ) * (Real.sqrt (t d) : ℂ) = (t d : ℂ) := by
      exact_mod_cast Real.mul_self_sqrt ht_pos.le
    have hcoeff : (t d : ℂ) * ((Real.sqrt (t d) : ℂ))⁻¹ = (Real.sqrt (t d) : ℂ) := by
      rw [← hsq, mul_assoc, mul_inv_cancel₀ hsqt, mul_one]
    have hf_eq : f d = ((Real.sqrt (t d) : ℂ))⁻¹ • w a + h := by simp [h]
    have hQf : Q V a (f d) + f d = h + Q V a h := by
      conv_lhs => rw [hf_eq]
      rw [map_add, map_smul, hQw]
      module
    have hZf : (t d : ℂ) • (Z a (f d) - f d) = (Real.sqrt (t d) : ℂ) • (u d - w a) := by
      rw [Z_f hd1, add_sub_cancel_left, smul_smul, hcoeff]
    unfold A
    calc (t d : ℂ) • Z a (f d) + Q V a (f d) - ((t d - 1 : ℝ) : ℂ) • f d
        = (t d : ℂ) • (Z a (f d) - f d) + (Q V a (f d) + f d) := by push_cast; module
      _ = (Real.sqrt (t d) : ℂ) • (u d - w a) + (h + Q V a h) := by rw [hZf, hQf]
      _ = (Real.sqrt (t d) : ℂ) • (u d - w a) + (Z a h + Q V a h) := by rw [hZh]
  have hinner_split : ⟪f d, A V a c⟫_ℂ =
      ⟪(Real.sqrt (t d) : ℂ) • (u d - w a), p⟫_ℂ + ⟪h, Z a z + Q V a z⟫_ℂ := by
    have h1 : ⟪f d, A V a c⟫_ℂ = ⟪A V a (f d) - ((t d - 1 : ℝ) : ℂ) • f d, c⟫_ℂ := by
      rw [← A_selfAdjoint, inner_sub_left, inner_smul_left, hc.1, mul_zero, sub_zero]
    rw [h1, hrem, inner_add_left]
    have hpart1 : ⟪(Real.sqrt (t d) : ℂ) • (u d - w a), c⟫_ℂ =
        ⟪(Real.sqrt (t d) : ℂ) • (u d - w a), p⟫_ℂ := by
      have hz0 : ⟪(Real.sqrt (t d) : ℂ) • (u d - w a), z⟫_ℂ = 0 := by
        rw [inner_smul_left, inner_sub_left, hz_u, hz_w]; simp
      have hzsub : ⟪(Real.sqrt (t d) : ℂ) • (u d - w a), c⟫_ℂ -
          ⟪(Real.sqrt (t d) : ℂ) • (u d - w a), p⟫_ℂ = 0 := by
        rw [← inner_sub_right]; exact hz0
      exact sub_eq_zero.mp hzsub
    have hpart2 : ⟪Z a h + Q V a h, c⟫_ℂ = ⟪h, Z a z + Q V a z⟫_ℂ := by
      have hp0 : ⟪Z a h + Q V a h, p⟫_ℂ = 0 := by
        rw [hZh]
        simp only [p, inner_add_left, inner_add_right, inner_smul_right]
        have h1' : ⟪h, u d⟫_ℂ = 0 := by rw [← inner_conj_symm, hh_u, map_zero]
        have h2' : ⟪h, w a⟫_ℂ = 0 := by rw [← inner_conj_symm, hh_w, map_zero]
        have h3' : ⟪Q V a h, u d⟫_ℂ = 0 := by rw [← inner_conj_symm, hQh_u, map_zero]
        have h4' : ⟪Q V a h, w a⟫_ℂ = 0 := by rw [← inner_conj_symm, hQh_w, map_zero]
        rw [h1', h2', h3', h4']; ring
      have hcz : ⟪Z a h + Q V a h, c⟫_ℂ = ⟪Z a h + Q V a h, z⟫_ℂ := by
        have hsub : ⟪Z a h + Q V a h, z⟫_ℂ =
            ⟪Z a h + Q V a h, c⟫_ℂ - ⟪Z a h + Q V a h, p⟫_ℂ := inner_sub_right _ _ _
        rw [hp0, sub_zero] at hsub
        exact hsub.symm
      rw [hcz, inner_add_left, inner_add_right, Z_selfAdjoint, Q_selfAdjoint]
    rw [hpart1, hpart2]
  let Aval : ℝ := Real.sqrt (2 * t d) * x
  let Bval : ℝ := Real.sqrt ((t d - 1) / t d) * v
  have hnorm_uw : ‖u d - w a‖ = Real.sqrt 2 := by
    have hsq : ‖u d - w a‖ ^ 2 = 2 := by
      rw [norm_sub_sq_C, norm_u, norm_w, inner_u_w ha]
      simp; norm_num
    rw [← Real.sqrt_sq (norm_nonneg _), hsq]
  have hbd1 : ‖⟪(Real.sqrt (t d) : ℂ) • (u d - w a), p⟫_ℂ‖ ≤ Aval := by
    calc ‖⟪(Real.sqrt (t d) : ℂ) • (u d - w a), p⟫_ℂ‖
        ≤ ‖(Real.sqrt (t d) : ℂ) • (u d - w a)‖ * ‖p‖ := norm_inner_le_norm _ _
      _ = Real.sqrt (t d) * Real.sqrt 2 * x := by
          rw [norm_smul, Complex.norm_real, Real.norm_of_nonneg (Real.sqrt_nonneg _), hnorm_uw]
      _ = Aval := by
          simp only [Aval]
          rw [← Real.sqrt_mul ht_pos.le, mul_comm (t d) 2]
  have hbd2 : ‖⟪h, Z a z + Q V a z⟫_ℂ‖ ≤ Bval := by
    have hnh : ‖h‖ = Real.sqrt ((t d - 1) / t d) := by
      rw [← Real.sqrt_sq (norm_nonneg _), hh_sq]
    calc ‖⟪h, Z a z + Q V a z⟫_ℂ‖
        ≤ ‖h‖ * ‖Z a z + Q V a z‖ := norm_inner_le_norm _ _
      _ = Bval := by rw [hnh]
  have hinner_bd : ‖⟪f d, A V a c⟫_ℂ‖ ≤ Aval + Bval := by
    rw [hinner_split]
    exact (norm_add_le _ _).trans (add_le_add hbd1 hbd2)
  have hinner_sq : ‖⟪f d, A V a c⟫_ℂ‖ ^ 2 ≤ (Aval + Bval) ^ 2 := by
    have h0 : 0 ≤ ‖⟪f d, A V a c⟫_ℂ‖ := norm_nonneg _
    nlinarith
  -- Step 6: scalar inequality
  have hsc := upper_bound_scalar ht hx_le_one (v := v)
  rw [hexact, hZQ_c_sq, N_eq_t_add_one]
  exact (add_le_add le_rfl hinner_sq).trans hsc

/-- Part 2: The single permuted Walsh unitary `V_walsh d` achieves
`N² L_a(V_walsh d) ≤ 4 N - 2` simultaneously for every nonzero character `a`. -/
theorem walsh_upper_bound (hd : 2 ≤ d) {a : G d} (ha : a ≠ 0) :
    (N d) ^ 2 * L (V_walsh d) a ≤ 4 * N d - 2 :=
  upper_bound_of_sign_flip hd (V_walsh_valid d) ha (Q_V_walsh_w ha)

/-- Worst-case scaled loss `max_{a ≠ 0} (N d * L V a)` for a given unitary `V`. -/
def maxScaledLoss (V : Unitary d) : ℝ :=
  sSup {r : ℝ | ∃ a : G d, a ≠ 0 ∧ r = N d * L V a}

/-- Optimal minimax scaled loss `inf_{V valid} max_{a ≠ 0} (N d * L V a)`. -/
def optLoss (d : ℕ) : ℝ :=
  sInf {m : ℝ | ∃ V : Unitary d, Valid V ∧ m = maxScaledLoss V}

theorem nonzero_exists (hd : 1 ≤ d) : ∃ a : G d, a ≠ 0 := by
  refine ⟨fun _ => 1, ?_⟩
  intro h
  have := congrFun h ⟨0, by omega⟩
  exact one_ne_zero this

theorem maxScaledLoss_bounds (hd : 2 ≤ d) {V : Unitary d} (hV : Valid V) :
    4 - 4 / N d ≤ maxScaledLoss V := by
  obtain ⟨a, ha⟩ := nonzero_exists (by omega : 1 ≤ d)
  have hN : 0 < N d := N_pos d
  have hS_fin : ({r : ℝ | ∃ a : G d, a ≠ 0 ∧ r = N d * L V a}).Finite :=
    (Set.finite_univ.image (fun a : G d => N d * L V a)).subset (by
      rintro _ ⟨b, _, rfl⟩; exact ⟨b, trivial, rfl⟩)
  have hle : N d * L V a ≤ maxScaledLoss V :=
    le_csSup hS_fin.bddAbove ⟨a, ha, rfl⟩
  have hlb := lower_bound hd hV ha
  have h1 : 4 - 4 / N d ≤ N d * L V a := by
    have : (4 * N d - 4) / N d ≤ N d * L V a := by
      rw [div_le_iff₀ hN]
      nlinarith
    have hEq : (4 * N d - 4) / N d = 4 - 4 / N d := by field_simp [hN.ne']
    linarith
  linarith

theorem maxScaledLoss_walsh_le (hd : 2 ≤ d) :
    maxScaledLoss (V_walsh d) ≤ 4 - 2 / N d := by
  obtain ⟨a₀, ha₀⟩ := nonzero_exists (by omega : 1 ≤ d)
  have hN : 0 < N d := N_pos d
  have hne : ({r : ℝ | ∃ a : G d, a ≠ 0 ∧ r = N d * L (V_walsh d) a}).Nonempty :=
    ⟨N d * L (V_walsh d) a₀, a₀, ha₀, rfl⟩
  apply csSup_le hne
  rintro _ ⟨a, ha, rfl⟩
  have hub := walsh_upper_bound hd ha
  have hEq : (4 * N d - 2) / N d = 4 - 2 / N d := by field_simp [hN.ne']
  rw [← hEq, le_div_iff₀ hN]
  nlinarith

/-- Sandwich bounds on `optLoss d = inf_V max_{a ≠ 0} (N d * L V a)`. -/
theorem optLoss_bounds (hd : 2 ≤ d) :
    4 - 4 / N d ≤ optLoss d ∧ optLoss d ≤ 4 - 2 / N d := by
  set S := {m : ℝ | ∃ V : Unitary d, Valid V ∧ m = maxScaledLoss V}
  have hne : S.Nonempty := ⟨maxScaledLoss (V_walsh d), V_walsh d, V_walsh_valid d, rfl⟩
  have hbdd : BddBelow S :=
    ⟨4 - 4 / N d, by rintro _ ⟨V, hV, rfl⟩; exact maxScaledLoss_bounds hd hV⟩
  constructor
  · exact le_csInf hne (by rintro _ ⟨V, hV, rfl⟩; exact maxScaledLoss_bounds hd hV)
  · exact (csInf_le hbdd ⟨V_walsh d, V_walsh_valid d, rfl⟩).trans (maxScaledLoss_walsh_le hd)

/-- Asymptotic limit: `inf_V max_{a ≠ 0} (N d * L V a) → 4` as `d → ∞`. -/
theorem asymptotic_limit : Filter.Tendsto optLoss Filter.atTop (𝓝 4) := by
  have hinv : Filter.Tendsto (fun d : ℕ => (N d)⁻¹) Filter.atTop (𝓝 0) := by
    have hpow : Filter.Tendsto (fun d : ℕ => ((2 : ℝ) ^ d)⁻¹) Filter.atTop (𝓝 0) := by
      simpa only [← inv_pow] using tendsto_pow_atTop_nhds_zero_of_lt_one (by norm_num) (by norm_num)
    simpa [N_eq] using hpow
  have hlo : Filter.Tendsto (fun d : ℕ => 4 - 4 / N d) Filter.atTop (𝓝 4) := by
    have := (tendsto_const_nhds (x := (4 : ℝ))).sub ((tendsto_const_nhds (x := (4 : ℝ))).mul hinv)
    simpa [div_eq_mul_inv] using this
  have hhi : Filter.Tendsto (fun d : ℕ => 4 - 2 / N d) Filter.atTop (𝓝 4) := by
    have := (tendsto_const_nhds (x := (4 : ℝ))).sub ((tendsto_const_nhds (x := (2 : ℝ))).mul hinv)
    simpa [div_eq_mul_inv] using this
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le' hlo hhi ?_ ?_
  · filter_upwards [Filter.eventually_ge_atTop 2] with d hd
    exact (optLoss_bounds hd).1
  · filter_upwards [Filter.eventually_ge_atTop 2] with d hd
    exact (optLoss_bounds hd).2

/-! ## 6. Planar rotation comparison (`5 N - 7`) -/

private def rotCos (d : ℕ) : ℝ := (Real.sqrt (N d))⁻¹
private def rotSin (d : ℕ) : ℝ := Real.sqrt (1 - (N d)⁻¹)

private theorem rot_sq_sum (hd : 1 ≤ d) : rotCos d ^ 2 + rotSin d ^ 2 = 1 := by
  have hN : 0 < N d := N_pos d
  have hle : (N d)⁻¹ ≤ 1 := inv_le_one_of_one_le₀ (by linarith [N_ge_two hd])
  unfold rotCos rotSin
  rw [inv_pow, Real.sq_sqrt hN.le, Real.sq_sqrt (by linarith)]
  ring

private def planarFun (d : ℕ) (s : ℝ) (x : Cell d) : Cell d :=
  x + (((rotCos d - 1 : ℝ) : ℂ) * ⟪u d, x⟫_ℂ + (s : ℂ) * ⟪f d, x⟫_ℂ) • u d
    + ((-(s : ℂ)) * ⟪u d, x⟫_ℂ + ((rotCos d - 1 : ℝ) : ℂ) * ⟪f d, x⟫_ℂ) • f d

private theorem planarFun_comp (hd : 1 ≤ d) (x : Cell d) :
    planarFun d (-rotSin d) (planarFun d (rotSin d) x) = x := by
  have hcs : (rotCos d : ℂ) ^ 2 + (rotSin d : ℂ) ^ 2 = 1 := by
    exact_mod_cast rot_sq_sum hd
  set α := ⟪u d, x⟫_ℂ
  set β := ⟪f d, x⟫_ℂ
  set y := planarFun d (rotSin d) x
  have hy_u : ⟪u d, y⟫_ℂ = (rotCos d : ℂ) * α + (rotSin d : ℂ) * β := by
    simp only [y, planarFun, inner_add_right, inner_smul_right, inner_u_u, inner_u_f hd]
    push_cast; ring
  have hy_f : ⟪f d, y⟫_ℂ = -(rotSin d : ℂ) * α + (rotCos d : ℂ) * β := by
    simp only [y, planarFun, inner_add_right, inner_smul_right, inner_f_u hd, inner_f_f hd]
    push_cast; ring
  have h1 : (((rotCos d - 1 : ℝ) : ℂ) * α + (rotSin d : ℂ) * β) +
      (((rotCos d - 1 : ℝ) : ℂ) * ((rotCos d : ℂ) * α + (rotSin d : ℂ) * β) +
        ((-rotSin d : ℝ) : ℂ) * (-(rotSin d : ℂ) * α + (rotCos d : ℂ) * β)) = 0 := by
    push_cast
    linear_combination α * hcs
  have h2 : ((-(rotSin d : ℂ)) * α + ((rotCos d - 1 : ℝ) : ℂ) * β) +
      ((-((-rotSin d : ℝ) : ℂ)) * ((rotCos d : ℂ) * α + (rotSin d : ℂ) * β) +
        ((rotCos d - 1 : ℝ) : ℂ) * (-(rotSin d : ℂ) * α + (rotCos d : ℂ) * β)) = 0 := by
    push_cast
    linear_combination β * hcs
  have hy_def : y = x + (((rotCos d - 1 : ℝ) : ℂ) * α + (rotSin d : ℂ) * β) • u d +
      ((-(rotSin d : ℂ)) * α + ((rotCos d - 1 : ℝ) : ℂ) * β) • f d := rfl
  change y + (((rotCos d - 1 : ℝ) : ℂ) * ⟪u d, y⟫_ℂ + ((-rotSin d : ℝ) : ℂ) * ⟪f d, y⟫_ℂ) • u d +
    ((-((-rotSin d : ℝ) : ℂ)) * ⟪u d, y⟫_ℂ + ((rotCos d - 1 : ℝ) : ℂ) * ⟪f d, y⟫_ℂ) • f d = x
  rw [hy_u, hy_f, hy_def]
  calc x + (((rotCos d - 1 : ℝ) : ℂ) * α + (rotSin d : ℂ) * β) • u d +
        ((-(rotSin d : ℂ)) * α + ((rotCos d - 1 : ℝ) : ℂ) * β) • f d +
        (((rotCos d - 1 : ℝ) : ℂ) * ((rotCos d : ℂ) * α + (rotSin d : ℂ) * β) +
          ((-rotSin d : ℝ) : ℂ) * (-(rotSin d : ℂ) * α + (rotCos d : ℂ) * β)) • u d +
        ((-((-rotSin d : ℝ) : ℂ)) * ((rotCos d : ℂ) * α + (rotSin d : ℂ) * β) +
          ((rotCos d - 1 : ℝ) : ℂ) * (-(rotSin d : ℂ) * α + (rotCos d : ℂ) * β)) • f d
      = x + ((((rotCos d - 1 : ℝ) : ℂ) * α + (rotSin d : ℂ) * β) +
            (((rotCos d - 1 : ℝ) : ℂ) * ((rotCos d : ℂ) * α + (rotSin d : ℂ) * β) +
              ((-rotSin d : ℝ) : ℂ) * (-(rotSin d : ℂ) * α + (rotCos d : ℂ) * β))) • u d +
          (((-(rotSin d : ℂ)) * α + ((rotCos d - 1 : ℝ) : ℂ) * β) +
            ((-((-rotSin d : ℝ) : ℂ)) * ((rotCos d : ℂ) * α + (rotSin d : ℂ) * β) +
              ((rotCos d - 1 : ℝ) : ℂ) * (-(rotSin d : ℂ) * α + (rotCos d : ℂ) * β))) • f d := by
          module
    _ = x := by rw [h1, h2, zero_smul, zero_smul, add_zero, add_zero]

private theorem planarFun_comp' (hd : 1 ≤ d) (x : Cell d) :
    planarFun d (rotSin d) (planarFun d (-rotSin d) x) = x := by
  have hcs : (rotCos d : ℂ) ^ 2 + (rotSin d : ℂ) ^ 2 = 1 := by
    exact_mod_cast rot_sq_sum hd
  set α := ⟪u d, x⟫_ℂ
  set β := ⟪f d, x⟫_ℂ
  set y := planarFun d (-rotSin d) x
  have hy_u : ⟪u d, y⟫_ℂ = (rotCos d : ℂ) * α - (rotSin d : ℂ) * β := by
    simp only [y, planarFun, inner_add_right, inner_smul_right, inner_u_u, inner_u_f hd]
    push_cast; ring
  have hy_f : ⟪f d, y⟫_ℂ = (rotSin d : ℂ) * α + (rotCos d : ℂ) * β := by
    simp only [y, planarFun, inner_add_right, inner_smul_right, inner_f_u hd, inner_f_f hd]
    push_cast; ring
  have h1 : (((rotCos d - 1 : ℝ) : ℂ) * α + ((-rotSin d : ℝ) : ℂ) * β) +
      (((rotCos d - 1 : ℝ) : ℂ) * ((rotCos d : ℂ) * α - (rotSin d : ℂ) * β) +
        (rotSin d : ℂ) * ((rotSin d : ℂ) * α + (rotCos d : ℂ) * β)) = 0 := by
    push_cast
    linear_combination α * hcs
  have h2 : ((-((-rotSin d : ℝ) : ℂ)) * α + ((rotCos d - 1 : ℝ) : ℂ) * β) +
      ((-(rotSin d : ℂ)) * ((rotCos d : ℂ) * α - (rotSin d : ℂ) * β) +
        ((rotCos d - 1 : ℝ) : ℂ) * ((rotSin d : ℂ) * α + (rotCos d : ℂ) * β)) = 0 := by
    push_cast
    linear_combination β * hcs
  have hy_def : y = x + (((rotCos d - 1 : ℝ) : ℂ) * α + ((-rotSin d : ℝ) : ℂ) * β) • u d +
      ((-((-rotSin d : ℝ) : ℂ)) * α + ((rotCos d - 1 : ℝ) : ℂ) * β) • f d := rfl
  change y + (((rotCos d - 1 : ℝ) : ℂ) * ⟪u d, y⟫_ℂ + (rotSin d : ℂ) * ⟪f d, y⟫_ℂ) • u d +
    ((-(rotSin d : ℂ)) * ⟪u d, y⟫_ℂ + ((rotCos d - 1 : ℝ) : ℂ) * ⟪f d, y⟫_ℂ) • f d = x
  rw [hy_u, hy_f, hy_def]
  calc x + (((rotCos d - 1 : ℝ) : ℂ) * α + ((-rotSin d : ℝ) : ℂ) * β) • u d +
        ((-((-rotSin d : ℝ) : ℂ)) * α + ((rotCos d - 1 : ℝ) : ℂ) * β) • f d +
        (((rotCos d - 1 : ℝ) : ℂ) * ((rotCos d : ℂ) * α - (rotSin d : ℂ) * β) +
          (rotSin d : ℂ) * ((rotSin d : ℂ) * α + (rotCos d : ℂ) * β)) • u d +
        ((-(rotSin d : ℂ)) * ((rotCos d : ℂ) * α - (rotSin d : ℂ) * β) +
          ((rotCos d - 1 : ℝ) : ℂ) * ((rotSin d : ℂ) * α + (rotCos d : ℂ) * β)) • f d
      = x + ((((rotCos d - 1 : ℝ) : ℂ) * α + ((-rotSin d : ℝ) : ℂ) * β) +
            (((rotCos d - 1 : ℝ) : ℂ) * ((rotCos d : ℂ) * α - (rotSin d : ℂ) * β) +
              (rotSin d : ℂ) * ((rotSin d : ℂ) * α + (rotCos d : ℂ) * β))) • u d +
          (((-((-rotSin d : ℝ) : ℂ)) * α + ((rotCos d - 1 : ℝ) : ℂ) * β) +
            ((-(rotSin d : ℂ)) * ((rotCos d : ℂ) * α - (rotSin d : ℂ) * β) +
              ((rotCos d - 1 : ℝ) : ℂ) * ((rotSin d : ℂ) * α + (rotCos d : ℂ) * β))) • f d := by
          module
    _ = x := by rw [h1, h2, zero_smul, zero_smul, add_zero, add_zero]

private theorem planarFun_norm (hd : 1 ≤ d) (x : Cell d) :
    ‖planarFun d (rotSin d) x‖ = ‖x‖ := by
  set α := ⟪u d, x⟫_ℂ
  set β := ⟪f d, x⟫_ℂ
  set r : Cell d := x - α • u d - β • f d
  have hr_u : ⟪u d, r⟫_ℂ = 0 := by
    simp only [r, α, inner_sub_right, inner_smul_right, inner_u_u, inner_u_f hd]
    ring
  have hr_f : ⟪f d, r⟫_ℂ = 0 := by
    simp only [r, β, inner_sub_right, inner_smul_right, inner_f_u hd, inner_f_f hd]
    ring
  have hx_eq : x = r + (α • u d + β • f d) := by simp [r]
  have hy_eq : planarFun d (rotSin d) x =
      r + (((rotCos d : ℂ) * α + (rotSin d : ℂ) * β) • u d +
        ((-(rotSin d : ℂ)) * α + (rotCos d : ℂ) * β) • f d) := by
    unfold planarFun
    change x + (((rotCos d - 1 : ℝ) : ℂ) * α + (rotSin d : ℂ) * β) • u d +
      ((-(rotSin d : ℂ)) * α + ((rotCos d - 1 : ℝ) : ℂ) * β) • f d = _
    simp only [r]
    push_cast
    module
  have horth_uf : ∀ a b : ℂ, ‖a • u d + b • f d‖ ^ 2 = ‖a‖ ^ 2 + ‖b‖ ^ 2 := by
    intro a b
    have h0 : ⟪a • u d, b • f d⟫_ℂ = 0 := by
      rw [inner_smul_left, inner_smul_right, inner_u_f hd, mul_zero, mul_zero]
    rw [norm_add_sq_orth h0, norm_smul, norm_u, mul_one, norm_smul, norm_f hd, mul_one]
  have horth_r : ∀ a b : ℂ, ⟪r, a • u d + b • f d⟫_ℂ = 0 := by
    intro a b
    rw [inner_add_right, inner_smul_right, inner_smul_right,
      ← inner_conj_symm, hr_u, ← inner_conj_symm, hr_f]
    simp
  have hx_sq : ‖x‖ ^ 2 = ‖r‖ ^ 2 + ‖α‖ ^ 2 + ‖β‖ ^ 2 := by
    conv_lhs => rw [hx_eq]
    rw [norm_add_sq_orth (horth_r α β), horth_uf]
    ring
  have hy_sq : ‖planarFun d (rotSin d) x‖ ^ 2 = ‖r‖ ^ 2 + ‖α‖ ^ 2 + ‖β‖ ^ 2 := by
    rw [hy_eq, norm_add_sq_orth (horth_r _ _), horth_uf]
    have hcs : rotCos d ^ 2 + rotSin d ^ 2 = 1 := rot_sq_sum hd
    have hrot : ‖(rotCos d : ℂ) * α + (rotSin d : ℂ) * β‖ ^ 2 +
        ‖(-(rotSin d : ℂ)) * α + (rotCos d : ℂ) * β‖ ^ 2 = ‖α‖ ^ 2 + ‖β‖ ^ 2 := by
      rw [Complex.sq_norm, Complex.sq_norm, Complex.sq_norm, Complex.sq_norm]
      simp only [Complex.normSq_add, Complex.normSq_ofReal, Complex.normSq_neg,
        map_mul, Complex.conj_ofReal, Complex.mul_re, Complex.mul_im,
        Complex.ofReal_re, Complex.ofReal_im, Complex.neg_re, Complex.neg_im,
        Complex.conj_re, Complex.conj_im]
      linear_combination (Complex.normSq α + Complex.normSq β) * hcs
    linarith
  nlinarith [norm_nonneg (planarFun d (rotSin d) x), norm_nonneg x]

/-- The real planar rotation `V_planar hd` sending `e₀ ↦ u` and fixing `{e₀, u}⊥`. -/
def V_planar (hd : 1 ≤ d) : Unitary d where
  toFun := planarFun d (rotSin d)
  invFun := planarFun d (-rotSin d)
  left_inv := planarFun_comp hd
  right_inv := planarFun_comp' hd
  map_add' x y := by
    unfold planarFun
    simp only [inner_add_right]
    module
  map_smul' c x := by
    unfold planarFun
    simp only [inner_smul_right, RingHom.id_apply]
    module
  norm_map' x := by
    change ‖planarFun d (rotSin d) x‖ = ‖x‖
    exact planarFun_norm hd x

theorem e0_eq_rot_u_f (hd : 1 ≤ d) :
    e (0 : G d) = (rotCos d : ℂ) • u d + (rotSin d : ℂ) • f d := by
  have hs : (rotSin d : ℂ) ≠ 0 := by
    unfold rotSin
    have hN : 2 ≤ N d := N_ge_two hd
    have h1 : 0 < 1 - (N d)⁻¹ := by
      have : (N d)⁻¹ ≤ 1 / 2 := by
        rw [inv_le_comm₀ (N_pos d) (by norm_num)]; linarith
      linarith
    exact Complex.ofReal_ne_zero.mpr (Real.sqrt_pos.mpr h1).ne'
  unfold f rotCos rotSin
  unfold rotSin at hs
  rw [smul_smul, mul_inv_cancel₀ hs, one_smul]
  push_cast
  abel

theorem V_planar_u (hd : 1 ≤ d) :
    V_planar hd (u d) = (rotCos d : ℂ) • u d - (rotSin d : ℂ) • f d := by
  change planarFun d (rotSin d) (u d) = _
  unfold planarFun
  rw [inner_u_u, inner_f_u hd]
  push_cast
  module

theorem V_planar_f (hd : 1 ≤ d) :
    V_planar hd (f d) = (rotSin d : ℂ) • u d + (rotCos d : ℂ) • f d := by
  change planarFun d (rotSin d) (f d) = _
  unfold planarFun
  rw [inner_u_f hd, inner_f_f hd]
  push_cast
  module

theorem V_planar_valid (hd : 1 ≤ d) : Valid (V_planar hd) := by
  unfold Valid
  rw [e0_eq_rot_u_f hd, map_add, map_smul, map_smul, V_planar_u hd, V_planar_f hd]
  have hcs : (rotCos d : ℂ) ^ 2 + (rotSin d : ℂ) ^ 2 = 1 := by exact_mod_cast rot_sq_sum hd
  have : (rotCos d : ℂ) • ((rotCos d : ℂ) • u d - (rotSin d : ℂ) • f d) +
      (rotSin d : ℂ) • ((rotSin d : ℂ) • u d + (rotCos d : ℂ) • f d) =
      ((rotCos d : ℂ) ^ 2 + (rotSin d : ℂ) ^ 2) • u d := by module
  rw [this, hcs, one_smul]

theorem V_planar_fixes_perp (hd : 1 ≤ d) {x : Cell d}
    (he0 : ⟪e 0, x⟫_ℂ = 0) (hu : ⟪u d, x⟫_ℂ = 0) : V_planar hd x = x := by
  have hf : ⟪f d, x⟫_ℂ = 0 := by
    unfold f
    rw [inner_smul_left, inner_sub_left, inner_smul_left, he0, hu]
    simp
  change planarFun d (rotSin d) x = x
  unfold planarFun
  rw [hu, hf]
  simp

theorem V_planar_real (hd : 1 ≤ d) {x : Cell d} (hx : ∀ j, (x j).im = 0) :
    ∀ j, (V_planar hd x j).im = 0 := by
  have hu_im : ∀ j, (u d j).im = 0 := fun j => by
    simp [u_apply]
  have hf_im : ∀ j, (f d j).im = 0 := fun j => by
    unfold f
    simp only [PiLp.smul_apply, PiLp.sub_apply, smul_eq_mul, e_apply, u_apply]
    split <;> simp
  have h_inner_im : ∀ y : Cell d, (∀ j, (y j).im = 0) → (⟪y, x⟫_ℂ).im = 0 := by
    intro y hy
    rw [inner_eq_sum, Complex.im_sum]
    refine Finset.sum_eq_zero fun j _ => ?_
    simp [Complex.mul_im, hy j, hx j]
  have hα : (⟪u d, x⟫_ℂ).im = 0 := h_inner_im (u d) hu_im
  have hβ : (⟪f d, x⟫_ℂ).im = 0 := h_inner_im (f d) hf_im
  intro j
  change (planarFun d (rotSin d) x j).im = 0
  unfold planarFun
  simp only [PiLp.add_apply, PiLp.smul_apply, smul_eq_mul, Complex.add_im, Complex.mul_im,
    Complex.ofReal_re, Complex.ofReal_im, Complex.neg_im, Complex.neg_re,
    hx j, hu_im j, hf_im j, hα, hβ]
  ring

theorem V_planar_symm_of_perp (hd : 1 ≤ d) {x : Cell d}
    (hu : ⟪u d, x⟫_ℂ = 0) (hf : ⟪f d, x⟫_ℂ = 0) : (V_planar hd).symm x = x := by
  change planarFun d (-rotSin d) x = x
  unfold planarFun
  rw [hu, hf]
  simp

private noncomputable def planarB (d : ℕ) : ℝ := Real.sqrt ((t d - 1) / t d)

private noncomputable def planarG (d : ℕ) : ℝ := Real.sqrt (t d * (t d - 1))

private noncomputable def planarV0 (a : G d) : Cell d :=
  ((planarB d : ℂ)⁻¹) • (w a - ((Real.sqrt (t d) : ℂ))⁻¹ • f d)

private theorem planar_Z_v0 (hd : 2 ≤ d) {a : G d} :
    Z a (planarV0 a) =
      (planarB d : ℂ) • u d - ((planarB d : ℂ) / (Real.sqrt (t d) : ℂ)) • f d +
        ((t d : ℂ)⁻¹) • planarV0 a := by
  have hd1 : 1 ≤ d := by omega
  have ht : 3 ≤ t d := t_ge_three hd
  have ht_pos : 0 < t d := t_pos hd1
  have hb_pos : 0 < planarB d := Real.sqrt_pos.mpr (div_pos (by linarith) ht_pos)
  have hb_sq : planarB d ^ 2 = (t d - 1) / t d :=
    Real.sq_sqrt (div_nonneg (by linarith) ht_pos.le)
  have hbne : (planarB d : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hb_pos.ne'
  have hsqt : (Real.sqrt (t d) : ℂ) ≠ 0 :=
    Complex.ofReal_ne_zero.mpr (Real.sqrt_pos.mpr ht_pos).ne'
  have hsq : (Real.sqrt (t d) : ℂ) * (Real.sqrt (t d) : ℂ) = (t d : ℂ) := by
    exact_mod_cast Real.mul_self_sqrt ht_pos.le
  have hbt : (planarB d : ℂ) ^ 2 = ((t d - 1 : ℝ) : ℂ) / (t d : ℂ) := by exact_mod_cast hb_sq
  have htne : (t d : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr ht_pos.ne'
  have hw_eq : w a = (planarB d : ℂ) • planarV0 a + ((Real.sqrt (t d) : ℂ))⁻¹ • f d := by
    simp only [planarV0, smul_smul, mul_inv_cancel₀ hbne, one_smul]; abel
  have hstep : Z a (w a - ((Real.sqrt (t d) : ℂ))⁻¹ • f d) =
      (((t d - 1 : ℝ) : ℂ) / (t d : ℂ)) • u d -
      (((t d - 1 : ℝ) : ℂ) / ((t d : ℂ) * (Real.sqrt (t d) : ℂ))) • f d +
      ((planarB d : ℂ) / (t d : ℂ)) • planarV0 a := by
    rw [map_sub, map_smul, Z_w, Z_f hd1, hw_eq]
    have hc1 : 1 - ((Real.sqrt (t d) : ℂ))⁻¹ * ((Real.sqrt (t d) : ℂ))⁻¹ =
        ((t d - 1 : ℝ) : ℂ) / (t d : ℂ) := by
      rw [← mul_inv, hsq]; push_cast; field_simp [htne]
    have hc2 : ((Real.sqrt (t d) : ℂ))⁻¹ -
        ((Real.sqrt (t d) : ℂ))⁻¹ * (((Real.sqrt (t d) : ℂ))⁻¹ * ((Real.sqrt (t d) : ℂ))⁻¹) =
        ((t d - 1 : ℝ) : ℂ) / ((t d : ℂ) * (Real.sqrt (t d) : ℂ)) := by
      have h1 : ((Real.sqrt (t d) : ℂ))⁻¹ * ((Real.sqrt (t d) : ℂ))⁻¹ = (t d : ℂ)⁻¹ := by
        rw [← mul_inv, hsq]
      rw [h1]; push_cast
      field_simp [htne, hsqt]
    have hc3 : ((Real.sqrt (t d) : ℂ))⁻¹ * ((Real.sqrt (t d) : ℂ))⁻¹ * (planarB d : ℂ) =
        (planarB d : ℂ) / (t d : ℂ) := by
      rw [← mul_inv, hsq]; ring
    calc u d - ((Real.sqrt (t d) : ℂ))⁻¹ •
          (f d + ((Real.sqrt (t d) : ℂ))⁻¹ •
            (u d - ((planarB d : ℂ) • planarV0 a + ((Real.sqrt (t d) : ℂ))⁻¹ • f d)))
        = (1 - ((Real.sqrt (t d) : ℂ))⁻¹ * ((Real.sqrt (t d) : ℂ))⁻¹) • u d -
          (((Real.sqrt (t d) : ℂ))⁻¹ - ((Real.sqrt (t d) : ℂ))⁻¹ *
            (((Real.sqrt (t d) : ℂ))⁻¹ * ((Real.sqrt (t d) : ℂ))⁻¹)) • f d +
          (((Real.sqrt (t d) : ℂ))⁻¹ * ((Real.sqrt (t d) : ℂ))⁻¹ * (planarB d : ℂ)) •
            planarV0 a := by module
      _ = _ := by rw [hc1, hc2, hc3]
  change Z a (((planarB d : ℂ)⁻¹) • (w a - ((Real.sqrt (t d) : ℂ))⁻¹ • f d)) = _
  rw [map_smul, hstep, smul_add, smul_sub, smul_smul, smul_smul, smul_smul]
  have k1 : (planarB d : ℂ)⁻¹ * (((t d - 1 : ℝ) : ℂ) / (t d : ℂ)) = (planarB d : ℂ) := by
    rw [← hbt]; field_simp [hbne]
  have k2 : (planarB d : ℂ)⁻¹ * (((t d - 1 : ℝ) : ℂ) / ((t d : ℂ) * (Real.sqrt (t d) : ℂ))) =
      (planarB d : ℂ) / (Real.sqrt (t d) : ℂ) := by
    have : ((t d - 1 : ℝ) : ℂ) / ((t d : ℂ) * (Real.sqrt (t d) : ℂ)) =
        (((t d - 1 : ℝ) : ℂ) / (t d : ℂ)) / (Real.sqrt (t d) : ℂ) := by ring
    rw [this, ← hbt]; field_simp [hbne, hsqt]
  have k3 : (planarB d : ℂ)⁻¹ * ((planarB d : ℂ) / (t d : ℂ)) = (t d : ℂ)⁻¹ := by
    field_simp [hbne, htne]
  rw [k1, k2, k3]

private theorem planar_PA_v0 (hd : 2 ≤ d) {a : G d} (ha : a ≠ 0) :
    P d (A (V_planar (by omega : 1 ≤ d)) a (planarV0 a)) =
      (planarG d : ℂ) • u d + ((N d / t d : ℝ) : ℂ) • planarV0 a := by
  have hd1 : 1 ≤ d := by omega
  have ht : 3 ≤ t d := t_ge_three hd
  have ht_pos : 0 < t d := t_pos hd1
  have hb_pos : 0 < planarB d := Real.sqrt_pos.mpr (div_pos (by linarith) ht_pos)
  have hb_sq : planarB d ^ 2 = (t d - 1) / t d :=
    Real.sq_sqrt (div_nonneg (by linarith) ht_pos.le)
  have hg_pos : 0 < planarG d := Real.sqrt_pos.mpr (by nlinarith)
  have htb : t d * planarB d = planarG d := by
    have h1 : (t d * planarB d) ^ 2 = planarG d ^ 2 := by
      rw [mul_pow, hb_sq, planarG, Real.sq_sqrt (by nlinarith)]
      field_simp [ht_pos.ne']
    nlinarith [mul_pos ht_pos hb_pos]
  have hv0_u : ⟪u d, planarV0 a⟫_ℂ = 0 := by
    simp only [planarV0, inner_smul_right, inner_sub_right, inner_smul_right,
      inner_u_w ha, inner_u_f hd1, mul_zero, sub_zero]
  have hv0_f : ⟪f d, planarV0 a⟫_ℂ = 0 := by
    simp only [planarV0, inner_smul_right, inner_sub_right, inner_smul_right,
      inner_f_w hd1 ha, inner_f_f hd1, mul_one, sub_self, mul_zero]
  have hZv0 := planar_Z_v0 hd (a := a)
  have hQv0_P : P d (Q (V_planar hd1) a (planarV0 a)) = ((t d : ℂ)⁻¹) • planarV0 a := by
    rw [Q_apply, V_planar_symm_of_perp hd1 hv0_u hv0_f, hZv0,
      map_add, map_sub, map_smul, map_smul, map_smul, V_planar_u hd1, V_planar_f hd1]
    have hVv0 : V_planar hd1 (planarV0 a) = planarV0 a := by
      change planarFun d (rotSin d) (planarV0 a) = planarV0 a
      unfold planarFun; rw [hv0_u, hv0_f]; simp
    rw [hVv0]
    have hcancel : (planarB d : ℂ) * (rotCos d : ℂ) -
        ((planarB d : ℂ) / (Real.sqrt (t d) : ℂ)) * (rotSin d : ℂ) = 0 := by
      have hsin : (rotSin d : ℂ) = (Real.sqrt (t d) : ℂ) / (Real.sqrt (N d) : ℂ) := by
        exact_mod_cast sqrt_one_sub_inv_N hd1
      have hsqt : (Real.sqrt (t d) : ℂ) ≠ 0 :=
        Complex.ofReal_ne_zero.mpr (Real.sqrt_pos.mpr ht_pos).ne'
      unfold rotCos
      rw [hsin]; push_cast; field_simp [hsqt]; ring
    have hvec : (planarB d : ℂ) • ((rotCos d : ℂ) • u d - (rotSin d : ℂ) • f d) -
        ((planarB d : ℂ) / (Real.sqrt (t d) : ℂ)) • ((rotSin d : ℂ) • u d + (rotCos d : ℂ) • f d) =
        ((planarB d : ℂ) * (rotCos d : ℂ) -
          ((planarB d : ℂ) / (Real.sqrt (t d) : ℂ)) * (rotSin d : ℂ)) • u d -
        ((planarB d : ℂ) * (rotSin d : ℂ) +
          ((planarB d : ℂ) / (Real.sqrt (t d) : ℂ)) * (rotCos d : ℂ)) • f d := by
      module
    rw [hvec, hcancel, zero_smul, zero_sub, P_add, P_smul, P_of_perp hv0_f,
      show P d (-(((planarB d : ℂ) * (rotSin d : ℂ) +
          ((planarB d : ℂ) / (Real.sqrt (t d) : ℂ)) * (rotCos d : ℂ)) • f d)) = 0 by
        rw [← neg_one_smul ℂ, P_smul, P_smul, P_f hd1, smul_zero, smul_zero],
      zero_add]
  unfold A
  rw [P_add, P_smul, hQv0_P, hZv0, P_add, P_sub, P_smul, P_u hd1,
    P_smul, P_f hd1, smul_zero, sub_zero, P_smul, P_of_perp hv0_f, smul_add, smul_smul, smul_smul]
  have htne : (t d : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr ht_pos.ne'
  have htbC : (t d : ℂ) * (planarB d : ℂ) = (planarG d : ℂ) := by exact_mod_cast htb
  have hcoeff : (t d : ℂ) * (t d : ℂ)⁻¹ + (t d : ℂ)⁻¹ = ((N d / t d : ℝ) : ℂ) := by
    rw [N_eq_t_add_one]; push_cast; field_simp [htne]
  rw [htbC]
  calc (planarG d : ℂ) • u d + ((t d : ℂ) * (t d : ℂ)⁻¹) • planarV0 a +
        (t d : ℂ)⁻¹ • planarV0 a
      = (planarG d : ℂ) • u d + ((t d : ℂ) * (t d : ℂ)⁻¹ + (t d : ℂ)⁻¹) • planarV0 a := by
          rw [add_assoc, ← add_smul]
    _ = (planarG d : ℂ) • u d + ((N d / t d : ℝ) : ℂ) • planarV0 a := by rw [hcoeff]

/-- Part 3: The real planar rotation `V_planar` satisfies `N² L_a(V_planar) ≥ 5 N - 7`
for every `d ≥ 2` (`N ≥ 4`), and in particular for every `N ≥ 16` (`d ≥ 4`). -/
theorem planar_lower_bound (hd : 2 ≤ d) {a : G d} (ha : a ≠ 0) :
    5 * N d - 7 ≤ (N d) ^ 2 * L (V_planar (by omega : 1 ≤ d)) a := by
  have hd1 : 1 ≤ d := by omega
  have ht : 3 ≤ t d := t_ge_three hd
  have ht_pos : 0 < t d := t_pos hd1
  have hN : 4 ≤ N d := N_ge_four hd
  have hb_pos : 0 < planarB d := Real.sqrt_pos.mpr (div_pos (by linarith) ht_pos)
  have hb_sq : planarB d ^ 2 = (t d - 1) / t d :=
    Real.sq_sqrt (div_nonneg (by linarith) ht_pos.le)
  have hbne : (planarB d : ℂ) ≠ 0 := Complex.ofReal_ne_zero.mpr hb_pos.ne'
  have hg_pos : 0 < planarG d := Real.sqrt_pos.mpr (by nlinarith)
  have htb : t d * planarB d = planarG d := by
    have h1 : (t d * planarB d) ^ 2 = planarG d ^ 2 := by
      rw [mul_pow, hb_sq, planarG, Real.sq_sqrt (by nlinarith)]
      field_simp [ht_pos.ne']
    nlinarith [mul_pos ht_pos hb_pos]
  have hv0_u : ⟪u d, planarV0 a⟫_ℂ = 0 := by
    simp only [planarV0, inner_smul_right, inner_sub_right, inner_smul_right,
      inner_u_w ha, inner_u_f hd1, mul_zero, sub_zero]
  have hv0_f : ⟪f d, planarV0 a⟫_ℂ = 0 := by
    simp only [planarV0, inner_smul_right, inner_sub_right, inner_smul_right,
      inner_f_w hd1 ha, inner_f_f hd1, mul_one, sub_self, mul_zero]
  have hv0_norm : ‖planarV0 a‖ = 1 := by
    have hdiff_sq : ‖w a - ((Real.sqrt (t d) : ℂ))⁻¹ • f d‖ ^ 2 = planarB d ^ 2 := by
      rw [norm_sub_sq_C, norm_w, inner_smul_right, inner_w_f hd1 ha,
        norm_smul, norm_f hd1, mul_one, norm_inv, Complex.norm_real,
        Real.norm_of_nonneg (Real.sqrt_nonneg _), inv_pow, Real.sq_sqrt ht_pos.le, hb_sq]
      have hre : (((Real.sqrt (t d) : ℂ))⁻¹ * ((Real.sqrt (t d) : ℂ))⁻¹).re = (t d)⁻¹ := by
        have : ((Real.sqrt (t d) : ℂ))⁻¹ * ((Real.sqrt (t d) : ℂ))⁻¹ = (((t d)⁻¹ : ℝ) : ℂ) := by
          rw [← mul_inv]
          have hsq : (Real.sqrt (t d) : ℂ) * (Real.sqrt (t d) : ℂ) = (t d : ℂ) := by
            exact_mod_cast Real.mul_self_sqrt ht_pos.le
          rw [hsq]; push_cast; rfl
        rw [this, Complex.ofReal_re]
      rw [hre]
      field_simp [ht_pos.ne']
      ring
    have hsq : ‖planarV0 a‖ ^ 2 = 1 := by
      simp only [planarV0, norm_smul, norm_inv, Complex.norm_real,
        Real.norm_of_nonneg hb_pos.le, mul_pow, inv_pow, hdiff_sq,
        inv_mul_cancel₀ (pow_ne_zero 2 hb_pos.ne')]
    nlinarith [norm_nonneg (planarV0 a)]
  have hPA_u : P d (A (V_planar hd1) a (u d)) = u d + (planarG d : ℂ) • planarV0 a := by
    unfold A
    rw [Z_u, (V_planar_valid hd1).Q_u, P_add, P_smul, P_u hd1]
    have hPw : P d (w a) = (planarB d : ℂ) • planarV0 a := by
      unfold P
      rw [inner_f_w hd1 ha]
      simp only [planarV0, smul_smul, mul_inv_cancel₀ hbne, one_smul]
    rw [hPw, smul_smul]
    have htbC : (t d : ℂ) * (planarB d : ℂ) = (planarG d : ℂ) := by exact_mod_cast htb
    rw [htbC, add_comm]
  have hPA_v0 := planar_PA_v0 hd ha
  -- Test vector c = (u - v0) / √2
  let c : Cell d := ((Real.sqrt 2 : ℂ))⁻¹ • (u d - planarV0 a)
  have hc : c ∈ unitPerp d := by
    refine ⟨?_, ?_⟩
    · simp only [c, inner_smul_right, inner_sub_right, inner_f_u hd1, hv0_f, sub_self, mul_zero]
    · have hsq : ‖u d - planarV0 a‖ ^ 2 = 2 := by
        rw [norm_sub_sq_C, norm_u, hv0_norm, hv0_u]; simp; norm_num
      have hnuv : ‖u d - planarV0 a‖ = Real.sqrt 2 := by rw [← Real.sqrt_sq (norm_nonneg _), hsq]
      simp only [c, norm_smul, norm_inv, Complex.norm_real,
        Real.norm_of_nonneg (Real.sqrt_nonneg _), hnuv]
      exact inv_mul_cancel₀ (Real.sqrt_pos.mpr (by norm_num)).ne'
  have hPAc : P d (A (V_planar hd1) a c) =
      ((Real.sqrt 2 : ℂ))⁻¹ •
        (((1 - planarG d : ℝ) : ℂ) • u d + ((planarG d - N d / t d : ℝ) : ℂ) • planarV0 a) := by
    simp only [c, A_smul, A_sub, P_smul, P_sub, hPA_u, hPA_v0]
    congr 1
    push_cast
    rw [sub_smul, sub_smul, one_smul]
    abel
  have hPAc_sq : ‖P d (A (V_planar hd1) a c)‖ ^ 2 =
      ((planarG d - 1) ^ 2 + (planarG d - N d / t d) ^ 2) / 2 := by
    have horth : ⟪((1 - planarG d : ℝ) : ℂ) • u d,
        ((planarG d - N d / t d : ℝ) : ℂ) • planarV0 a⟫_ℂ = 0 := by
      rw [inner_smul_left, inner_smul_right, hv0_u, mul_zero, mul_zero]
    rw [hPAc, norm_smul, norm_inv, Complex.norm_real, Real.norm_of_nonneg (Real.sqrt_nonneg _),
      mul_pow, inv_pow, Real.sq_sqrt (by norm_num), norm_add_sq_orth horth]
    simp only [norm_smul, norm_u, hv0_norm, mul_one,
      Complex.norm_real, Real.norm_eq_abs, sq_abs]
    ring
  have hN_div_t_ge : 1 ≤ N d / t d := by
    rw [one_le_div ht_pos, N_eq_t_add_one]; linarith
  have hN_div_t_le : N d / t d ≤ 2 := by
    rw [div_le_iff₀ ht_pos, N_eq_t_add_one]; linarith
  have hg_ge : N d - 2 ≤ planarG d := by
    have hsq : (N d - 2) ^ 2 ≤ t d * (t d - 1) := by
      rw [N_eq_t_add_one]; nlinarith
    calc N d - 2 = Real.sqrt ((N d - 2) ^ 2) := (Real.sqrt_sq (by linarith)).symm
      _ ≤ planarG d := Real.sqrt_le_sqrt hsq
  have hg_sq : planarG d ^ 2 = (N d - 1) * (N d - 2) := by
    rw [planarG, Real.sq_sqrt (by nlinarith)]; unfold t; ring
  have hPAc_le : ‖P d (A (V_planar hd1) a c)‖ ^ 2 ≤ (planarG d - 1) ^ 2 := by
    rw [hPAc_sq]
    have h1 : 0 ≤ planarG d - N d / t d := by linarith
    have h2 : planarG d - N d / t d ≤ planarG d - 1 := by linarith
    nlinarith
  have hL : lossAt (V_planar hd1) a c ≤ L (V_planar hd1) a := le_L hd1 _ a hc
  have hN2 : (N d) ^ 2 * lossAt (V_planar hd1) a c ≤ (N d) ^ 2 * L (V_planar hd1) a :=
    mul_le_mul_of_nonneg_left hL (sq_nonneg _)
  rw [N_sq_mul_lossAt] at hN2
  nlinarith

/-- Corollary at `N ≥ 16` (`d ≥ 4`) matching Item 3 of `TASK-030528`. -/
theorem planar_lower_bound_ge_16 (hd : 4 ≤ d) {a : G d} (ha : a ≠ 0) :
    5 * N d - 7 ≤ (N d) ^ 2 * L (V_planar (by omega : 1 ≤ d)) a :=
  planar_lower_bound (by omega) ha

/-! ## 7. Common-sign obstruction (optional refinement) -/

private theorem cell_sum_apply (s : Finset (G d)) (F : G d → Cell d) (j : G d) :
    (∑ a ∈ s, F a) j = ∑ a ∈ s, F a j := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | insert a s ha ih => simp [Finset.sum_insert ha, ih]

theorem sum_Z_apply (x : Cell d) (j : G d) :
    (∑ a : G d, Z a x) j = if j = 0 then (N d : ℂ) * x 0 else 0 := by
  rw [cell_sum_apply]
  simp only [Z_apply, ← Finset.sum_mul, sum_χ_C]
  split
  · rename_i h; subst h; rfl
  · simp

theorem sum_nonzero_Q_inner (_hd : 1 ≤ d) {V : Unitary d} (hV : Valid V) :
    ∑ a ∈ Finset.univ.erase (0 : G d), (⟪g0 d, Q V a (g0 d)⟫_ℂ).re = -t d := by
  set y : Cell d := V.symm (g0 d)
  have hy0 : y 0 = 0 := by
    have h1 : ⟪e 0, y⟫_ℂ = ⟪V (e 0), V y⟫_ℂ := (V.inner_map_map _ _).symm
    rw [hV, show V y = g0 d by simp [y], inner_u_g0, inner_e_left] at h1
    exact h1
  have hy_norm : ‖y‖ ^ 2 = t d := by
    rw [show ‖y‖ = ‖g0 d‖ from V.symm.norm_map (g0 d), norm_g0_sq]
  have hterm : ∀ a : G d, ⟪g0 d, Q V a (g0 d)⟫_ℂ = ⟪y, Z a y⟫_ℂ := by
    intro a
    calc ⟪g0 d, V (Z a y)⟫_ℂ
        = ⟪V y, V (Z a y)⟫_ℂ := by simp [y]
      _ = ⟪y, Z a y⟫_ℂ := V.inner_map_map _ _
  have hall : ∑ a : G d, ⟪g0 d, Q V a (g0 d)⟫_ℂ = 0 := by
    simp_rw [hterm]
    rw [← inner_sum]
    have hsumZ : ∑ a : G d, Z a y = 0 := by
      ext j
      rw [sum_Z_apply]
      split
      · simp [hy0]
      · rfl
    rw [hsumZ, inner_zero_right]
  have h0 : ⟪g0 d, Q V 0 (g0 d)⟫_ℂ = (t d : ℂ) := by
    rw [hterm]
    have hZ0 : Z (0 : G d) y = y := by ext j; simp
    rw [hZ0, inner_self_eq_norm_sq_to_K]
    change (‖y‖ : ℂ) ^ 2 = (t d : ℂ)
    rw [← Complex.ofReal_pow, hy_norm]
  have herase : ∑ a ∈ Finset.univ.erase (0 : G d), ⟪g0 d, Q V a (g0 d)⟫_ℂ = -(t d : ℂ) := by
    have hsplit := Finset.add_sum_erase Finset.univ (fun a => ⟪g0 d, Q V a (g0 d)⟫_ℂ)
      (Finset.mem_univ (0 : G d))
    rw [hall, h0] at hsplit
    exact eq_neg_of_add_eq_zero_right hsplit
  have := congrArg Complex.re herase
  simpa [Complex.re_sum] using this

/-- Common-sign obstruction: for every admissible unitary `V` (not necessarily a Walsh
permutation) satisfying `Q_a w_a = -w_a` for all nonzero `a`, some nonzero character `a`
satisfies `N² L_a(V) ≥ 4 t + 2 (t - 2) / (2 t - 1)`. -/
theorem common_sign_obstruction (hd : 2 ≤ d) {V : Unitary d} (hV : Valid V)
    (hsign : ∀ a : G d, a ≠ 0 → Q V a (w a) = -w a) :
    ∃ a : G d, a ≠ 0 ∧ (N d) ^ 2 * L V a ≥ 4 * t d + 2 * (t d - 2) / (2 * t d - 1) := by
  have hd1 : 1 ≤ d := by omega
  have ht : 3 ≤ t d := t_ge_three hd
  set S : Finset (G d) := Finset.univ.erase 0
  have hcard : (S.card : ℝ) = t d := by
    rw [Finset.card_erase_of_mem (Finset.mem_univ 0), Finset.card_univ]
    have h1 : 1 ≤ Fintype.card (G d) := by
      have : (2 : ℝ) ≤ (Fintype.card (G d) : ℝ) := N_ge_two hd1
      exact_mod_cast (show (1 : ℝ) ≤ (Fintype.card (G d) : ℝ) by linarith)
    rw [Nat.cast_sub h1, Nat.cast_one]
    rfl
  have hsum_norm : ∑ a ∈ S, ‖g0 d + Q V a (g0 d)‖ ^ 2 = 2 * t d * (t d - 1) := by
    have hterm : ∀ a ∈ S, ‖g0 d + Q V a (g0 d)‖ ^ 2 =
        2 * t d + 2 * (⟪g0 d, Q V a (g0 d)⟫_ℂ).re := by
      intro a _
      rw [norm_add_sq_C, (Q V a).norm_map, norm_g0_sq]
      ring
    rw [Finset.sum_congr rfl hterm, Finset.sum_add_distrib, Finset.sum_const, nsmul_eq_mul,
      hcard, ← Finset.mul_sum, sum_nonzero_Q_inner hd1 hV]
    ring
  have hS_ne : S.Nonempty := by
    obtain ⟨a, ha⟩ := nonzero_exists hd1
    exact ⟨a, Finset.mem_erase.mpr ⟨ha, Finset.mem_univ a⟩⟩
  have hex : ∃ a ∈ S, 2 * (t d - 1) ≤ ‖g0 d + Q V a (g0 d)‖ ^ 2 := by
    by_contra hlt
    push Not at hlt
    have hsum_lt : ∑ a ∈ S, ‖g0 d + Q V a (g0 d)‖ ^ 2 < ∑ _a ∈ S, (2 * (t d - 1)) :=
      Finset.sum_lt_sum_of_nonempty hS_ne hlt
    rw [Finset.sum_const, nsmul_eq_mul, hcard, hsum_norm] at hsum_lt
    linarith
  obtain ⟨a, haS, ha_ge⟩ := hex
  have ha : a ≠ 0 := (Finset.mem_erase.mp haS).1
  refine ⟨a, ha, ?_⟩
  have hhQ : hLow a + Q V a (hLow a) = g0 d + Q V a (g0 d) := by
    unfold hLow
    rw [map_sub, map_smul, hsign a ha]
    module
  have hq := lower_bound_quantitative hd hV ha
  rw [hhQ, show 4 * N d - 4 = 4 * t d by rw [N_eq_t_add_one]; ring] at hq
  have hden : 0 < (t d - 1) * (2 * t d - 1) := by nlinarith
  have hnum : 2 * (t d - 1) * (t d - 2) ≤
      (t d - 2) * ‖g0 d + Q V a (g0 d)‖ ^ 2 + ‖⟪f d, Q V a (hLow a)⟫_ℂ‖ ^ 2 := by
    nlinarith [sq_nonneg ‖⟪f d, Q V a (hLow a)⟫_ℂ‖]
  have hfrac : 2 * (t d - 2) / (2 * t d - 1) ≤
      ((t d - 2) * ‖g0 d + Q V a (g0 d)‖ ^ 2 + ‖⟪f d, Q V a (hLow a)⟫_ℂ‖ ^ 2) /
        ((t d - 1) * (2 * t d - 1)) := by
    have hEq : 2 * (t d - 2) / (2 * t d - 1) =
        (2 * (t d - 1) * (t d - 2)) / ((t d - 1) * (2 * t d - 1)) := by
      have ht1 : t d - 1 ≠ 0 := by linarith
      have ht2 : 2 * t d - 1 ≠ 0 := by linarith
      field_simp [ht1, ht2]
    rw [hEq]
    exact div_le_div_of_nonneg_right hnum hden.le
  linarith

/-! ## 8. Bundled main theorem -/

/-- Headline theorem bundling every required claim of `TASK-030528`. -/
theorem main_theorem :
    (∀ (d : ℕ) (a : G d) (x : Cell d), H d (X a (H d x)) = Z a x) ∧
    (∀ (d : ℕ), 2 ≤ d → ∀ (V : Unitary d), Valid V → ∀ (a : G d), a ≠ 0 →
      4 * N d - 4 ≤ (N d) ^ 2 * L V a ∧
      ((N d) ^ 2 * L V a = 4 * N d - 4 ↔ Q V a (hLow a) = -hLow a)) ∧
    (∀ (d : ℕ), 2 ≤ d → Valid (V_walsh d) ∧
      ∀ (a : G d), a ≠ 0 → (N d) ^ 2 * L (V_walsh d) a ≤ 4 * N d - 2) ∧
    Filter.Tendsto optLoss Filter.atTop (𝓝 4) ∧
    (∀ (d : ℕ) (hd : 4 ≤ d) (a : G d), a ≠ 0 →
      5 * N d - 7 ≤ (N d) ^ 2 * L (V_planar (by omega : 1 ≤ d)) a) ∧
    (∀ (d : ℕ), 2 ≤ d → ∀ (V : Unitary d), Valid V →
      (∀ a : G d, a ≠ 0 → Q V a (w a) = -w a) →
      ∃ a : G d, a ≠ 0 ∧ (N d) ^ 2 * L V a ≥ 4 * t d + 2 * (t d - 2) / (2 * t d - 1)) := by
  refine ⟨fun d a x => xor_fourier a x,
    fun d hd V hV a ha => ⟨lower_bound hd hV ha, lower_bound_eq_iff hd hV ha⟩,
    fun d hd => ⟨V_walsh_valid d, fun a ha => walsh_upper_bound hd ha⟩,
    asymptotic_limit,
    fun d hd a ha => planar_lower_bound_ge_16 hd ha,
    fun d hd V hV hsign => common_sign_obstruction hd hV hsign⟩

#print axioms xor_fourier
#print axioms lower_bound
#print axioms lower_bound_eq_iff
#print axioms walsh_upper_bound
#print axioms optLoss_bounds
#print axioms asymptotic_limit
#print axioms planar_lower_bound
#print axioms planar_lower_bound_ge_16
#print axioms common_sign_obstruction
#print axioms main_theorem

end ProjectedCellLoss
