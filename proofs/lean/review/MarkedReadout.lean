/-
SPDX-License-Identifier: MIT
Original work for shrincs.review, TASK-031022, PRF-000023.
-/
import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Module
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FunProp
import Mathlib.Tactic.LinearCombination

/-!
# Sharp marked readout for an exchanged oracle cell

Use scaled letter coordinates in a complex reference space. The two groups
are arbitrary nonempty finite sets enumerated independently. The coordinate
of the uniform unit vector is the weighted mean. A valid compressed state
has zero such coordinate. See `single`, `zero_cap`, `larger_root` and `weighted`.
-/
noncomputable section
namespace MarkedReadout
open Finset Real

/-- Relabel the marked and unmarked letters separately. -/
structure Split where
  n : ℕ
  k : ℕ
  hn : 0 < n
  hk : 0 < k

def Split.p (c : Split) : ℝ := c.n / ((c.n : ℝ) + c.k)

theorem Split.pos (c : Split) : 0 < c.p := by
  have := c.hn
  unfold Split.p
  positivity

theorem Split.lt (c : Split) : c.p < 1 := by
  have := c.hk
  unfold Split.p
  rw [div_lt_one (by positivity)]
  simp [this]

attribute [local instance] InnerProductSpace.complexToReal
variable {E : Type} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
variable {n : ℕ} {c : Split}

def avg (f : Fin n → E) := (n : ℝ)⁻¹ • ∑ i, f i
def power (f : Fin n → E) := (n : ℝ)⁻¹ * ∑ i, ‖f i‖ ^ 2

lemma avg_const (hn : 0 < n) (v : E) : avg (fun _ : Fin n => v) = v := by
  simp [avg, ← Nat.cast_smul_eq_nsmul ℝ, smul_smul, hn.ne']

omit [InnerProductSpace ℂ E] in
lemma power_const (hn : 0 < n) (v : E) : power (fun _ : Fin n => v) = ‖v‖ ^ 2 := by
  simp [power, nsmul_eq_mul, hn.ne']

lemma avg_shift (hn : 0 < n) (f : Fin n → E) (v : E) :
    avg (fun i => f i - v) = avg f - v := by
  unfold avg
  rw [sum_sub_distrib, smul_sub]
  simp [← Nat.cast_smul_eq_nsmul ℝ, smul_smul, hn.ne']

/-- Letter coefficients are in units of 1/√(n+k). The empty coefficient is unscaled. -/
structure Cell (c : Split) (E : Type) where
  empty : E
  yes : Fin c.n → E
  no : Fin c.k → E

namespace Cell
variable (v : Cell c E)

def mean := c.p • avg v.yes + (1-c.p) • avg v.no
def marked := c.p * power v.yes
def mass := ‖v.empty‖^2 + v.marked + (1-c.p) * power v.no
def Valid := v.mean = 0 ∧ v.mass = 1

/-- Exchange the uniform coefficient with the empty one, preserving each residual. -/
def swap : Cell c E :=
  ⟨v.mean, fun i => v.yes i - (v.mean - v.empty), fun i => v.no i - (v.mean - v.empty)⟩

lemma mean_swap : v.swap.mean = v.empty := by
  simp only [mean, swap, avg_shift c.hn, avg_shift c.hk]
  module

lemma swap_swap : v.swap.swap = v := by
  rw [swap, mean_swap]
  simp only [swap]
  congr 1 <;> funext i <;> abel

lemma shift_power (hn : 0 < n) (f : Fin n → E) (z : E) :
    power (fun i => f i - z) = power f - 2 * inner ℝ (avg f) z + ‖z‖^2 := by
  simp only [power, avg, norm_sub_sq_real, sum_add_distrib, sum_sub_distrib,
    ← mul_sum, ← sum_inner, real_inner_smul_left, sum_const, card_univ,
    Fintype.card_fin, nsmul_eq_mul]
  field_simp

lemma mass_swap : v.swap.mass = v.mass := by
  simp only [mass, marked, swap, shift_power c.hn, shift_power c.hk]
  generalize hz : v.mean - v.empty = z
  have h : inner ℝ v.mean z = c.p * inner ℝ (avg v.yes) z +
      (1-c.p) * inner ℝ (avg v.no) z := by
    rw [mean, inner_add_left, real_inner_smul_left, real_inner_smul_left]
  have he : v.empty = v.mean - z := by rw [← hz]; abel
  conv_rhs => rw [he, norm_sub_sq_real, h]
  ring

end Cell

lemma norm_scale (r : ℝ) (x : E) : ‖r • x‖^2 = r^2 * ‖x‖^2 := by
  rw [norm_smul, mul_pow, Real.norm_eq_abs, sq_abs]

lemma variance (hn : 0 < n) (f : Fin n → E) :
    0 ≤ power f - ‖avg f‖^2 := by
  have h : 0 ≤ power (fun i => f i - avg f) := by unfold power; positivity
  rw [Cell.shift_power hn, real_inner_self_eq_norm_sq] at h
  linarith

/-- The statistics are computed after exchange. The recorded mass is recovered
by subtracting the overall mean, including the within-group residual. -/
theorem statistics (v : Cell c E) (hv : v.Valid) :
    ∃ (x y : E) (d e : ℝ), 0 ≤ d ∧ 0 ≤ e ∧
      c.p * ‖x‖^2 + (1-c.p) * ‖y‖^2 + d + e = 1 ∧
      v.swap.marked = c.p * ‖x‖^2 + d ∧
      v.marked = c.p * (1-c.p)^2 * ‖x-y‖^2 + d := by
  let w := v.swap
  have hw : w.empty = 0 := hv.1
  have hm : w.mass = 1 := v.mass_swap.trans hv.2
  simp only [Cell.mass, hw, norm_zero, ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true,
    zero_pow, zero_add, Cell.marked] at hm
  refine ⟨avg w.yes, avg w.no, c.p * (power w.yes - ‖avg w.yes‖^2),
    (1-c.p) * (power w.no - ‖avg w.no‖^2), mul_nonneg c.pos.le (variance c.hn _),
    mul_nonneg (sub_nonneg.mpr c.lt.le) (variance c.hk _), ?_, ?_, ?_⟩
  · linarith
  · change c.p * power w.yes = _
    ring
  · have h : w.swap = v := v.swap_swap
    have hz : avg w.yes - w.mean = (1-c.p) • (avg w.yes - avg w.no) := by
      unfold Cell.mean
      module
    have he := congrArg (fun z : E => ‖z‖^2) hz
    simp only [norm_scale, norm_sub_sq_real] at he
    rw [← h, Cell.marked, Cell.swap, hw, sub_zero, Cell.shift_power c.hn]
    rw [norm_sub_sq_real]
    linear_combination c.p * he

end MarkedReadout
end

noncomputable section
namespace MarkedReadout
open Real Set

/-- Compact multiplier coordinate u = λ/(1+λ). -/
def price (u : ℝ) := u / (1-u)
def coord (l : ℝ) := l / (1+l)

def disc (p u : ℝ) := (1-u-u*(1-p))^2 + 4*(1-u)*u*p*(1-p)
def root (p u : ℝ) := (1-u-u*(1-p) + √(disc p u))/2
def tilt (p u : ℝ) := u*p*(1-p) / (root p u + u*p*(1-p))
def intercept (p t : ℝ) := p/(p+(1-p)*t)
def mu (p l : ℝ) := intercept p (tilt p (coord l))
def success (p t : ℝ) := p/(p+(1-p)*t^2)
def cost (p t : ℝ) := (1-p)^2*(1-t)^2*success p t

variable {p u l t : ℝ}

lemma coord_mem (hl : 0 ≤ l) : coord l ∈ Ico (0:ℝ) 1 := by
  unfold coord
  exact ⟨by positivity, (div_lt_one (by positivity)).mpr (by linarith)⟩

lemma price_coord (hl : 0 ≤ l) : price (coord l) = l := by
  unfold price coord
  have h := (coord_mem hl).2
  unfold coord at h
  rw [div_eq_iff (by linarith : 1-l/(1+l) ≠ 0)]
  field_simp
  ring

lemma coord_price (hu : u ∈ Ico (0:ℝ) 1) : coord (price u) = u := by
  have h := sub_pos.mpr hu.2
  have h' := hu.1
  unfold coord price
  rw [div_eq_iff (by positivity)]
  field_simp
  ring

lemma price_nonneg (hu : u ∈ Ico (0:ℝ) 1) : 0 ≤ price u :=
  div_nonneg hu.1 (sub_nonneg.mpr hu.2.le)

lemma root_spec (hp : 0 < p) (ha : p < 1) (hu : u ∈ Icc (0:ℝ) 1) :
    0 ≤ root p u ∧ root p u ^ 2 - (1-u-u*(1-p))*root p u = (1-u)*u*p*(1-p) := by
  have h := mul_nonneg (mul_nonneg (mul_nonneg (sub_nonneg.mpr hu.2) hu.1)
    hp.le) (sub_nonneg.mpr ha.le)
  have hd : (1-u-u*(1-p))^2 ≤ disc p u := by unfold disc; linarith
  have hs := Real.sqrt_le_sqrt hd
  rw [Real.sqrt_sq_eq_abs] at hs
  unfold root
  constructor
  · linarith [neg_le_abs (1-u-u*(1-p))]
  · have he := Real.sq_sqrt ((sq_nonneg _).trans hd)
    unfold disc at *
    linear_combination he / 4

@[simp] lemma tilt_zero (p : ℝ) : tilt p 0 = 0 := by simp [tilt]

lemma root_zero (p : ℝ) : root p 0 = 1 := by norm_num [root, disc]

lemma denom_pos (hp : 0 < p) (ha : p < 1) (hu : u ∈ Icc (0:ℝ) 1) :
    0 < root p u + u*p*(1-p) := by
  rcases hu.1.eq_or_lt with h|h
  · rw [← h, root_zero]; simp
  exact add_pos_of_nonneg_of_pos (root_spec hp ha hu).1
    (mul_pos (mul_pos h hp) (sub_pos.mpr ha))

lemma tilt_mem (hp : 0 < p) (ha : p < 1) (hu : u ∈ Icc (0:ℝ) 1) :
    tilt p u ∈ Icc (0:ℝ) 1 := by
  have hd := denom_pos hp ha hu
  exact ⟨div_nonneg (mul_nonneg (mul_nonneg hu.1 hp.le) (sub_nonneg.mpr ha.le)) hd.le,
    (div_le_one hd).mpr (le_add_of_nonneg_left (root_spec hp ha hu).1)⟩

lemma tilt_one (hp : 0 < p) (ha : p < 1) : tilt p 1 = 1 := by
  have h : root p 1 = 0 := by
    simp [root, disc, Real.sqrt_sq_eq_abs, abs_of_neg (sub_neg.mpr ha)]
  unfold tilt
  rw [h, zero_add, div_self (by have := sub_pos.mpr ha; positivity)]

lemma tilt_cont (hp : 0 < p) (ha : p < 1) :
    ContinuousOn (tilt p) (Icc 0 1) := by
  unfold tilt root disc
  refine ContinuousOn.div (f := fun u => u*p*(1-p)) (g := fun u => root p u + u*p*(1-p)) ?_ ?_ ?_
  · fun_prop
  · unfold root disc; fun_prop
  · exact fun _ hu => (denom_pos hp ha hu).ne'

lemma balance (hp : 0 < p) (ha : p < 1) (hu : u ∈ Ico (0:ℝ) 1) :
    price u * (1-p) * (1-tilt p u) * (p+(1-p)*tilt p u) = tilt p u := by
  have hu' : u ∈ Icc (0:ℝ) 1 := ⟨hu.1, hu.2.le⟩
  have hd := denom_pos hp ha hu'
  have h := sub_pos.mpr hu.2
  unfold tilt price
  field_simp
  linear_combination u * (root_spec hp ha hu').2

end MarkedReadout
end

noncomputable section
namespace MarkedReadout
open Real Set
attribute [local instance] InnerProductSpace.complexToReal

variable {p l t u : ℝ}

lemma tangent (hp : 0 < p) (ha : p < 1) (ht : 0 ≤ t)
    (hb : l * (1-p) * (1-t) * (p+(1-p)*t) = t) :
    0 < intercept p t ∧
    intercept p t * (p+(1-p)*t) = p ∧
    intercept p t + l*(1-p)^2*(1-t) = 1 ∧
    (intercept p t*(1-p) + l*p*(1-p)^2)*t = l*p*(1-p)^2 := by
  have hd := add_pos_of_pos_of_nonneg hp (mul_nonneg (sub_nonneg.mpr ha.le) ht)
  have hi : intercept p t * (p+(1-p)*t) = p := div_mul_cancel₀ _ hd.ne'
  have he : intercept p t + l*(1-p)^2*(1-t) = 1 := by
    apply mul_right_cancel₀ hd.ne'
    linear_combination hi + (1-p) * hb
  refine ⟨div_pos hp hd, hi, he, ?_⟩
  linear_combination hi - p * he

/-- The positive root dominates every other real root, also at zero price. -/
theorem larger_root (hp : 0 < p) (ha : p < 1) (hl : 0 ≤ l) :
    IsGreatest {z : ℝ | z^2 - (1-l*(1-p))*z - l*p*(1-p) = 0} (mu p l) := by
  let t := tilt p (coord l)
  have h := balance hp ha (coord_mem hl)
  rw [price_coord hl] at h
  obtain ⟨hm,hi,he,_⟩ := tangent hp ha
    (tilt_mem hp ha (Ico_subset_Icc_self (coord_mem hl))).1 h
  change 0 < mu p l at hm
  change mu p l * (p+(1-p)*t) = p at hi
  change mu p l + l*(1-p)^2*(1-t) = 1 at he
  have eq : mu p l ^ 2 - (1-l*(1-p))*mu p l - l*p*(1-p) = 0 := by
    linear_combination mu p l * he + l*(1-p)*hi
  refine ⟨eq, fun z hz => ?_⟩
  change z^2 - (1-l*(1-p))*z - l*p*(1-p) = 0 at hz
  by_contra! hg
  have hz' : 0 < z := hm.trans hg
  have hpos := mul_pos (sub_pos.mpr hg) (add_pos_of_pos_of_nonneg (mul_pos hm hz')
    (mul_nonneg (mul_nonneg hl hp.le) (sub_nonneg.mpr ha.le)))
  apply hpos.ne'
  linear_combination mu p l * hz - z * eq

variable {E : Type} [NormedAddCommGroup E] [InnerProductSpace ℂ E] {c : Split}

/-- Supporting line, with the residual in the marked group charged at unit price. -/
theorem support (v : Cell c E) (hv : v.Valid) (hl : 0 ≤ l) :
    v.swap.marked ≤ mu c.p l + l*v.marked := by
  obtain ⟨x,y,d,e,hd,he,hn,hs,hr⟩ := statistics v hv
  rw [hs, hr]
  generalize hp' : c.p = p at *
  have hp := hp' ▸ c.pos
  have ha := hp' ▸ c.lt
  have ha0 := sub_pos.mpr ha
  let t := tilt p (coord l)
  have ht : 0 ≤ t := (tilt_mem hp ha (Ico_subset_Icc_self (coord_mem hl))).1
  have h := balance hp ha (coord_mem hl)
  rw [price_coord hl] at h
  obtain ⟨hm,_,h₁,h₂⟩ := tangent hp ha ht h
  let m := mu p l
  let K := m*(1-p) + l*p*(1-p)^2
  change 0 < m at hm
  change m + l*(1-p)^2*(1-t) = 1 at h₁
  change K*t = l*p*(1-p)^2 at h₂
  have hk : 0 ≤ K := by unfold K; positivity
  have hd' : 0 ≤ m+l-1 := by
    have ha2 : (1-p)^2 ≤ 1 := by nlinarith
    nlinarith [mul_le_mul_of_nonneg_left ha2 hl, mul_nonneg (mul_nonneg hl
      (sq_nonneg (1-p))) ht]
  have hsq := mul_nonneg hk (sq_nonneg ‖y-t • x‖)
  rw [norm_sub_sq_real, real_inner_smul_right, real_inner_comm x y, norm_scale] at hsq
  rw [norm_sub_sq_real]
  change _ ≤ m + _
  have hk' : K = m*(1-p) + l*p*(1-p)^2 := rfl
  linear_combination hsq + mul_nonneg hd' hd + mul_nonneg hm.le he +
    m * hn - p * ‖x‖^2 * h₁ - (2 * inner ℝ x y - t * ‖x‖^2) * h₂ + ‖y‖^2 * hk'

end MarkedReadout
end

noncomputable section
namespace MarkedReadout
open Real Set
attribute [local instance] InnerProductSpace.complexToReal

variable {E : Type} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
variable {p t l u : ℝ}

lemma positive_den (hp : 0 < p) (ha : p < 1) (t : ℝ) : 0 < p+(1-p)*t^2 :=
  add_pos_of_pos_of_nonneg hp (mul_nonneg (sub_nonneg.mpr ha.le) (sq_nonneg _))

/-- Take a product state, constant on each group, then compress it. -/
theorem attain (c : Split) (q : E) (hq : ‖q‖ = 1) (t : ℝ) :
    ∃ v : Cell c E, v.Valid ∧ v.marked = cost c.p t ∧ v.swap.marked = success c.p t := by
  let D := c.p+(1-c.p)*t^2
  have hd : 0 < D := positive_den c.pos c.lt t
  let x := (√D)⁻¹ • q
  have hx : ‖x‖^2 = D⁻¹ := by
    unfold x
    rw [norm_scale, inv_pow, Real.sq_sqrt hd.le, hq, one_pow, mul_one]
  let w : Cell c E := ⟨0, fun _ => x, fun _ => t • x⟩
  have hw : w.mass = 1 := by
    simp only [Cell.mass, Cell.marked, w, power_const c.hn, power_const c.hk,
      norm_scale, hx, norm_zero, zero_pow (by decide : 2 ≠ 0), zero_add]
    calc
      _ = D * D⁻¹ := by unfold D; ring
      _ = 1 := mul_inv_cancel₀ hd.ne'
  refine ⟨w.swap, ⟨w.mean_swap, w.mass_swap.trans hw⟩, ?_, ?_⟩
  · have h : x - (w.mean - w.empty) = ((1-c.p)*(1-t)) • x := by
      simp only [Cell.mean, w, avg_const c.hn, avg_const c.hk]
      module
    change c.p * power (fun _ : Fin c.n => x - (w.mean - w.empty)) = _
    rw [power_const c.hn, h, norm_scale, hx]
    unfold cost success D
    ring
  · rw [w.swap_swap]
    change c.p * power (fun _ : Fin c.n => x) = _
    rw [power_const c.hn, hx, success, div_eq_mul_inv]

lemma contact (hp : 0 < p) (ha : p < 1) (hu : u ∈ Ico (0:ℝ) 1) :
    success p (tilt p u) = intercept p (tilt p u) + price u * cost p (tilt p u) := by
  let t := tilt p u
  obtain ⟨_,hi,he,_⟩ := tangent hp ha
    (tilt_mem hp ha (Ico_subset_Icc_self hu)).1 (balance hp ha hu)
  change intercept p t * (p+(1-p)*t) = p at hi
  change intercept p t + price u*(1-p)^2*(1-t) = 1 at he
  change success p t = intercept p t + price u * cost p t
  have hd := positive_den hp ha t
  unfold cost success
  field_simp
  linear_combination -t * hi - p * (1-t) * he

lemma cost_cont (hp : 0 < p) (ha : p < 1) :
    ContinuousOn (fun u => cost p (tilt p u)) (Icc 0 1) := by
  have ht := tilt_cont hp ha
  have hs : ContinuousOn (fun u => success p (tilt p u)) (Icc 0 1) :=
    continuousOn_const.div (continuousOn_const.add (continuousOn_const.mul (ht.pow 2)))
      (fun _ _ => (positive_den hp ha _).ne')
  exact (continuousOn_const.mul ((continuousOn_const.sub ht).pow 2)).mul hs

lemma intercept_cont (hp : 0 < p) (ha : p < 1) :
    ContinuousOn (fun u => intercept p (tilt p u)) (Icc 0 1) := by
  exact continuousOn_const.div (continuousOn_const.add (continuousOn_const.mul (tilt_cont hp ha)))
    (fun _ hu => (add_pos_of_pos_of_nonneg hp
      (mul_nonneg (sub_nonneg.mpr ha.le) (tilt_mem hp ha hu).1)).ne')

lemma at_zero (hp : 0 < p) :
    cost p (tilt p 0) = (1-p)^2 ∧ success p (tilt p 0) = 1 := by
  simp [cost, success, hp.ne']

lemma at_one (hp : 0 < p) (ha : p < 1) :
    cost p (tilt p 1) = 0 ∧ success p (tilt p 1) = p ∧ intercept p (tilt p 1) = p := by
  simp [cost, success, intercept, tilt_one hp ha]

end MarkedReadout
end

noncomputable section
namespace MarkedReadout
open Real Set

def boundary (p b : ℝ) :=
  if b ≤ (1-p)^2 then (√b + √(p*(1-b/(1-p))))^2 else 1

variable {p b t : ℝ}

lemma curve_formula (hp : 0 < p) (ha : p < 1) (ht : t ∈ Icc (0:ℝ) 1) :
    (√(cost p t) + √(p*(1-cost p t/(1-p))))^2 = success p t := by
  have ha' := sub_pos.mpr ha
  have ht' := sub_nonneg.mpr ht.2
  have ht0 := ht.1
  have hs : 0 ≤ success p t := by unfold success; positivity
  have h : success p t * (p+(1-p)*t^2) = p :=
    div_mul_cancel₀ _ (by positivity)
  have he : p*(1-cost p t/(1-p)) = (p+(1-p)*t)^2*success p t := by
    unfold cost
    rw [show (1-p)^2*(1-t)^2*success p t/(1-p) = (1-p)*(1-t)^2*success p t by
      field_simp]
    linear_combination -h
  rw [he, Real.sqrt_mul (sq_nonneg _), Real.sqrt_sq (by positivity)]
  unfold cost
  rw [Real.sqrt_mul (mul_nonneg (sq_nonneg _) (sq_nonneg _)), Real.sqrt_mul (sq_nonneg _),
    Real.sqrt_sq ha'.le, Real.sqrt_sq ht']
  convert Real.sq_sqrt hs using 2
  ring

lemma boundary_zero (hp : 0 < p) : boundary p 0 = p := by
  simp [boundary, sq_nonneg, Real.sq_sqrt hp.le]

lemma success_perfect (hp : 0 < p) (ha : p < 1) :
    success p t = 1 ↔ t = 0 := by
  have h := sub_pos.mpr ha
  unfold success
  rw [div_eq_iff (by positivity), one_mul]
  constructor
  · intro he
    have hz : (1-p)*t^2 = 0 := by linarith
    exact sq_eq_zero_iff.mp ((mul_eq_zero.mp hz).resolve_left h.ne')
  · simp +contextual

end MarkedReadout
end

noncomputable section
namespace MarkedReadout
open Real Set Filter Topology

/-- A common certificate for a single cell and a weighted orthogonal sum.
At u = 1 use the left limit of the intercept, without evaluating an infinite price. -/
lemma certify {A : Set ℝ} {J : ℝ → ℝ} {b u s : ℝ}
    (weak : ∀ x ∈ A, ∀ l : ℝ, 0 ≤ l → x ≤ l*b + J (coord l))
    (cont : ContinuousOn J (Icc 0 1))
    (mem : s ∈ A) (hu : u ∈ Icc (0:ℝ) 1)
    (tight : u < 1 → s = price u*b + J u)
    (lim : u = 1 → b = 0 ∧ s = J 1) :
    IsGreatest A s ∧ s = sInf {z | ∃ l : ℝ, 0 ≤ l ∧ z = l*b + J (coord l)} := by
  let B := {z | ∃ l : ℝ, 0 ≤ l ∧ z = l*b + J (coord l)}
  have low : ∀ x ∈ A, x ∈ lowerBounds B := by
    rintro x hx _ ⟨l,hl,rfl⟩
    exact weak x hx l hl
  have glb : IsGLB B s := by
    refine ⟨low s mem, ?_⟩
    intro y hy
    rcases hu.2.eq_or_lt with h|h
    · obtain ⟨hb,hs⟩ := lim h
      rw [hs]
      have ht : Tendsto J (𝓝[<] 1) (𝓝 (J 1)) := by
        have hc := cont 1 (right_mem_Icc.mpr (by norm_num : (0:ℝ) ≤ 1))
        rw [← nhdsWithin_Ico_eq_nhdsLT (by norm_num : (0:ℝ) < 1)]
        exact hc.mono_left (nhdsWithin_mono _ Ico_subset_Icc_self)
      apply ge_of_tendsto ht
      filter_upwards [Ico_mem_nhdsLT (by norm_num : (0:ℝ) < 1)] with v hv
      exact hy (show J v ∈ B from ⟨price v, price_nonneg hv, by rw [hb, mul_zero, zero_add,
        coord_price hv]⟩)
    · have hv : u ∈ Ico (0:ℝ) 1 := ⟨hu.1,h⟩
      exact hy (show s ∈ B from ⟨price u, price_nonneg hv, by rw [coord_price hv]; exact tight h⟩)
  exact ⟨⟨mem, fun _ hx => glb.2 (low _ hx)⟩,
    (glb.csInf_eq ⟨_, 0, le_rfl, rfl⟩).symm⟩

lemma select_budget {C : ℝ → ℝ} (hc : ContinuousOn C (Icc 0 1)) (h1 : C 1 = 0)
    {b : ℝ} (hb : 0 ≤ b) :
    ∃ u ∈ Icc (0:ℝ) 1, C u ≤ b ∧ (u = 0 ∨ C u = b) := by
  by_cases h : C 0 ≤ b
  · exact ⟨0, ⟨le_rfl, zero_le_one⟩, h, Or.inl rfl⟩
  obtain ⟨u,hu,he⟩ := intermediate_value_Icc' zero_le_one hc
    (show b ∈ Icc (C 1) (C 0) from ⟨h1 ▸ hb, le_of_not_ge h⟩)
  exact ⟨u, hu, he.le, Or.inr he⟩

end MarkedReadout
end

noncomputable section
namespace MarkedReadout
open Set

lemma solve {A : Set ℝ} {J C S : ℝ → ℝ} {b : ℝ} (hb : 0 ≤ b)
    (weak : ∀ x ∈ A, ∀ l : ℝ, 0 ≤ l → x ≤ l*b + J (coord l))
    (cont : ContinuousOn J (Icc 0 1))
    (cc : ContinuousOn C (Icc 0 1)) (h1 : C 1 = 0) (hs : S 1 = J 1)
    (realize : ∀ u, C u ≤ b → S u ∈ A)
    (line : ∀ u ∈ Ico (0:ℝ) 1, S u = J u + price u * C u) :
    ∃ u ∈ Icc (0:ℝ) 1, C u ≤ b ∧ (u = 0 ∨ C u = b) ∧
      IsGreatest A (S u) ∧ S u = sInf {z | ∃ l : ℝ, 0 ≤ l ∧ z = l*b + J (coord l)} := by
  obtain ⟨u,hu,hc,h⟩ := select_budget cc h1 hb
  refine ⟨u, hu, hc, h, certify weak cont (realize u hc) hu ?_ ?_⟩
  · intro hlt
    rw [line u ⟨hu.1,hlt⟩, add_comm]
    rcases h with rfl|he
    · simp [price]
    · rw [he]
  · rintro rfl
    exact ⟨(h.resolve_left one_ne_zero).symm.trans h1, hs⟩

end MarkedReadout
end

noncomputable section
namespace MarkedReadout
open Set

variable {E : Type} [NormedAddCommGroup E] [InnerProductSpace ℂ E]

def outcomes (c : Split) (E : Type) [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    (b : ℝ) : Set ℝ :=
  {s | ∃ v : Cell c E, v.Valid ∧ v.marked ≤ b ∧ v.swap.marked = s}

/-- Exact optimal value for every nonnegative cap, including the first perfect cap. -/
theorem single (c : Split) (q : E) (hq : ‖q‖ = 1) {b : ℝ} (hb : 0 ≤ b) :
    IsGreatest (outcomes c E b) (boundary c.p b) ∧
    (boundary c.p b = 1 ↔ (1-c.p)^2 ≤ b) := by
  let C := fun u => cost c.p (tilt c.p u)
  let S := fun u => success c.p (tilt c.p u)
  let J := fun u => intercept c.p (tilt c.p u)
  have h1 := at_one c.pos c.lt
  have h0 := at_zero c.pos
  have weak : ∀ x ∈ outcomes c E b, ∀ l : ℝ, 0 ≤ l → x ≤ l*b + J (coord l) := by
    rintro _ ⟨v,hv,hc,rfl⟩ l hl
    rw [add_comm]
    exact (support v hv hl).trans (add_le_add_right (mul_le_mul_of_nonneg_left hc hl) _)
  have realize : ∀ u, C u ≤ b → S u ∈ outcomes c E b := by
    intro u hu
    obtain ⟨v,hv,hr,hs⟩ := attain c q hq (tilt c.p u)
    exact ⟨v,hv,hr.le.trans hu,hs⟩
  obtain ⟨u,hu,hc,hb',hg,_⟩ := solve (S := S) hb weak (intercept_cont c.pos c.lt)
    (cost_cont c.pos c.lt) h1.1 (h1.2.1.trans h1.2.2.symm) realize
    (fun _ hu => contact c.pos c.lt hu)
  have perf : S u = 1 ↔ (1-c.p)^2 ≤ b := by
    constructor
    · intro he
      have ht := (success_perfect c.pos c.lt).mp he
      simpa [cost, ht, success, c.pos.ne'] using hc
    · intro h
      have hle := hg.2 (realize 0 (h0.1.le.trans h))
      have hge : S u ≤ 1 := by
        apply (div_le_one (positive_den c.pos c.lt _)).mpr
        exact le_add_of_nonneg_right (mul_nonneg (sub_nonneg.mpr c.lt.le) (sq_nonneg _))
      exact le_antisymm hge (h0.2.ge.trans hle)
  have heq : boundary c.p b = S u := by
    unfold boundary
    split
    next h =>
      have hcost : cost c.p (tilt c.p u) = b := by
        rcases hb' with rfl|h'
        · exact le_antisymm hc (h.trans h0.1.ge)
        · exact h'
      rw [← hcost, curve_formula c.pos c.lt (tilt_mem c.pos c.lt hu)]
    next h => exact (perf.mpr (le_of_not_ge h)).symm
  rw [heq]
  exact ⟨hg,perf⟩

theorem zero_cap (c : Split) (q : E) (hq : ‖q‖ = 1) :
    IsGreatest (outcomes c E 0) c.p := by
  simpa only [boundary_zero c.pos] using (single c q hq le_rfl).1

end MarkedReadout
end

noncomputable section
namespace MarkedReadout
open Finset Set

variable {ι : Type} [Fintype ι] {E : Type} [NormedAddCommGroup E] [InnerProductSpace ℂ E]

/-- Normalized conditional vectors for orthogonal labels. The physical amplitude
in branch i is scaled by √(w i). At weight zero the choice is immaterial. -/
def totals (c : ι → Split) (w : ι → ℝ) (E : Type) [NormedAddCommGroup E]
    [InnerProductSpace ℂ E] (b : ℝ) : Set ℝ :=
  {s | ∃ v : (i : ι) → Cell (c i) E, (∀ i, (v i).Valid) ∧
    (∑ i, w i * (v i).marked) ≤ b ∧ (∑ i, w i * (v i).swap.marked) = s}

/-- A common multiplier, even for heterogeneous splits. The infimum is a
primal maximum. At zero budget use the limit and at saturation use price zero. -/
theorem weighted (c : ι → Split) (w : ι → ℝ) (hw : ∀ i, 0 ≤ w i)
    (hw1 : ∑ i, w i = 1) (q : E) (hq : ‖q‖ = 1) {b : ℝ} (hb : 0 ≤ b) :
    IsGreatest (totals c w E b)
      (sInf {z | ∃ l : ℝ, 0 ≤ l ∧ z = l*b + ∑ i, w i * mu (c i).p l}) ∧
    (b = 0 → IsGreatest (totals c w E b) (∑ i, w i * (c i).p)) ∧
    ((∑ i, w i * (1-(c i).p)^2) ≤ b → IsGreatest (totals c w E b) 1) := by
  let C := fun u => ∑ i, w i * cost (c i).p (tilt (c i).p u)
  let S := fun u => ∑ i, w i * success (c i).p (tilt (c i).p u)
  let J := fun u => ∑ i, w i * intercept (c i).p (tilt (c i).p u)
  have weak : ∀ x ∈ totals c w E b, ∀ l : ℝ, 0 ≤ l → x ≤ l*b + J (coord l) := by
    rintro _ ⟨v,hv,hc,rfl⟩ l hl
    apply le_trans _ (add_le_add_left (mul_le_mul_of_nonneg_left hc hl) _)
    unfold J
    rw [mul_sum, ← sum_add_distrib]
    apply sum_le_sum
    intro i _
    apply (mul_le_mul_of_nonneg_left (support (v i) (hv i) hl) (hw i)).trans
    unfold mu
    exact le_of_eq (by ring)
  have realize : ∀ u, C u ≤ b → S u ∈ totals c w E b := by
    intro u hu
    choose v hv hr hs using fun i => attain (c i) q hq (tilt (c i).p u)
    refine ⟨v,hv,?_,?_⟩
    · simp only [hr]
      exact hu
    · simp only [hs, S]
  have cc : ContinuousOn C (Icc 0 1) :=
    continuousOn_finsetSum _ fun i _ =>
      continuousOn_const.mul (cost_cont (c i).pos (c i).lt)
  have cj : ContinuousOn J (Icc 0 1) :=
    continuousOn_finsetSum _ fun i _ =>
      continuousOn_const.mul (intercept_cont (c i).pos (c i).lt)
  have c1 : C 1 = 0 := by
    apply sum_eq_zero
    intro i _
    rw [(at_one (c i).pos (c i).lt).1, mul_zero]
  have s1 : S 1 = ∑ i, w i * (c i).p :=
    sum_congr rfl fun i _ => congrArg (w i * ·) (at_one (c i).pos (c i).lt).2.1
  have j1 : S 1 = J 1 := by
    rw [s1]
    exact sum_congr rfl fun i _ => congrArg (w i * ·) (at_one (c i).pos (c i).lt).2.2.symm
  have line : ∀ u ∈ Ico (0:ℝ) 1, S u = J u + price u * C u := by
    intro u hu
    unfold S J C
    rw [mul_sum, ← sum_add_distrib]
    apply sum_congr rfl
    intro i _
    rw [contact (c i).pos (c i).lt hu]
    ring
  obtain ⟨u,_,_,_,hg,he⟩ := solve hb weak cj cc c1 j1 realize line
  refine ⟨?_,?_,?_⟩
  · rw [he] at hg
    exact hg
  · intro hz
    rw [← s1]
    exact (certify (u := 1) weak cj (realize 1 (c1.trans hz.symm).le)
      ⟨zero_le_one,le_rfl⟩ (fun h => (lt_irrefl _ h).elim) (fun _ => ⟨hz,j1⟩)).1
  · intro hb'
    have hc0 : C 0 ≤ b := by
      apply le_trans _ hb'
      exact le_of_eq (sum_congr rfl fun i _ => congrArg (w i * ·) (at_zero (c i).pos).1)
    have hs0 : S 0 = 1 := by
      refine Eq.trans ?_ hw1
      apply sum_congr rfl
      intro i _
      rw [(at_zero (c i).pos).2, mul_one]
    rw [← hs0]
    exact (certify (u := 0) weak cj (realize 0 hc0) ⟨le_rfl,zero_le_one⟩
      (fun h => by rw [line 0 ⟨le_rfl,h⟩]; simp [price])
      (fun h => (zero_ne_one h).elim)).1

end MarkedReadout
end

#print axioms MarkedReadout.Cell.mass_swap
#print axioms MarkedReadout.Cell.swap_swap
#print axioms MarkedReadout.statistics
#print axioms MarkedReadout.support
#print axioms MarkedReadout.attain
#print axioms MarkedReadout.larger_root
#print axioms MarkedReadout.single
#print axioms MarkedReadout.zero_cap
#print axioms MarkedReadout.weighted
