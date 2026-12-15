import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Analysis.InnerProductSpace.Projection.Reflection
import Mathlib.Analysis.SpecialFunctions.Trigonometric.InverseDeriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds
import Mathlib.Analysis.Convex.Deriv
import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Tactic.Module
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FunProp

/-!
# Unequal address probabilities with one hidden label

The comparison is for a fixed projector in the identity reference frame.
See `comparison` for the two extrema, `permutation` and `equalMaximizes` for
allocation, and `rationalMaximum`, `strictSaturation` and `oneAttainedIff` for
the distinction between a maximum and a supremum.
-/

noncomputable section
open Real Finset
open scoped InnerProductSpace

namespace Unequal

/-! ## Compact minimization over half-angles -/

section Base

/-- Cost of one slot at half the reference rotation -/
def cost (r t : ℝ) := 2 * arccos (√(1 - r) * cos t)

variable {q : ℕ}

/-- Nonnegative splits of the half-angle -/
def splits (θ : ℝ) (q : ℕ) : Set (Fin q → ℝ) :=
  {t | (∀ i, 0 ≤ t i) ∧ ∑ i, t i = θ / 2}

/-- Unclipped length -/
def total (r t : Fin q → ℝ) := ∑ i, cost (r i) (t i)

/-- The infimum is attained by a split when the number of steps is positive -/
def length (θ : ℝ) (r : Fin q → ℝ) := sInf (total r '' splits θ q)

/-- Clipping is performed before taking the squared sine -/
def value (θ : ℝ) (r : Fin q → ℝ) := sin (min (length θ r) (π / 2)) ^ 2

abbrev Range (x : ℝ) := x ∈ Set.Icc (0 : ℝ) 1
abbrev Arc (x : ℝ) := x ∈ Set.Icc (0 : ℝ) (π / 2)

variable {θ r t : ℝ}

lemma arcSin (ht : Arc t) : 0 ≤ sin t :=
  sin_nonneg_of_nonneg_of_le_pi ht.1 (by linarith [ht.2, pi_pos])

lemma arcCos (ht : Arc t) : 0 ≤ cos t :=
  cos_nonneg_of_mem_Icc ⟨by linarith [ht.1, pi_pos], ht.2⟩

lemma sinMono {a b : ℝ} (ha : 0 ≤ a) (hb : b ≤ π / 2) (hab : a ≤ b) :
    sin a ≤ sin b :=
  strictMonoOn_sin.monotoneOn ⟨by linarith [pi_pos], by linarith⟩
    ⟨by linarith [pi_pos], hb⟩ hab

lemma splitBound {x : Fin q → ℝ} (hθ : Arc θ) (hx : x ∈ splits θ q) (i : Fin q) :
    Arc (x i) := by
  have h := single_le_sum (s := univ) (f := x) (fun j _ => hx.1 j) (mem_univ i)
  exact ⟨hx.1 i, by linarith [hx.2, hθ.2, pi_pos]⟩

lemma equalSplit (hq : 0 < q) (hθ : Arc θ) :
    (fun _ : Fin q => θ / 2 / q) ∈ splits θ q := by
  have h := hθ.1
  refine ⟨fun _ => by positivity, ?_⟩
  simp [nsmul_eq_mul, mul_div_cancel₀ _ (by positivity : (q : ℝ) ≠ 0)]

lemma compactSplits (θ : ℝ) (q : ℕ) : IsCompact (splits θ q) := by
  have eq : splits θ q = Set.Icc (0 : Fin q → ℝ) (fun _ => θ / 2) ∩
      {x | ∑ i, x i = θ / 2} := by
    ext x
    refine ⟨fun hx => ⟨⟨hx.1, fun i => ?_⟩, hx.2⟩, fun hx => ⟨hx.1.1, hx.2⟩⟩
    exact le_trans (single_le_sum (s := univ) (f := x)
      (fun j _ => hx.1 j) (mem_univ i)) hx.2.le
  rw [eq]
  exact isCompact_Icc.inter_right (isClosed_eq (by fun_prop) continuous_const)

lemma continuousTotal : Continuous (fun p : (Fin q → ℝ) × (Fin q → ℝ) =>
    total p.1 p.2) := by unfold total cost; fun_prop

lemma continuousLength (θ : ℝ) : Continuous (length (q := q) θ) :=
  (compactSplits θ q).continuous_sInf (f := total) continuousTotal

lemma leastLength (hq : 0 < q) (hθ : Arc θ) (r : Fin q → ℝ) :
    ∃ x ∈ splits θ q, length θ r = total r x ∧
      ∀ y ∈ splits θ q, total r x ≤ total r y := by
  obtain ⟨x, hx, hm⟩ := (compactSplits θ q).exists_isMinOn
    ⟨_, equalSplit hq hθ⟩ ((show Continuous (total r) by unfold total cost; fun_prop).continuousOn)
  have h : IsLeast (total r '' splits θ q) (total r x) := by
    refine ⟨⟨x, hx, rfl⟩, ?_⟩
    rintro _ ⟨y, hy, rfl⟩
    exact hm hy
  exact ⟨x, hx, h.csInf_eq, fun _ hy => hm hy⟩

lemma costNonneg (r t : ℝ) : 0 ≤ cost r t :=
  mul_nonneg (by norm_num) (arccos_nonneg _)

lemma totalNonneg (r t : Fin q → ℝ) : 0 ≤ total r t :=
  sum_nonneg fun _ _ => costNonneg _ _

lemma costArg (hr : Range r) (ht : Arc t) : Range (√(1-r) * cos t) := by
  have h : √(1-r) ≤ 1 := by simpa using sqrt_le_sqrt (show 1-r ≤ 1 by linarith [hr.1])
  exact ⟨mul_nonneg (sqrt_nonneg _) (arcCos ht),
    mul_le_one₀ h (arcCos ht) (cos_le_one _)⟩

lemma costCos (hr : Range r) (ht : Arc t) :
    cos (cost r t) = (1-r)*cos (2*t) - r := by
  have h := costArg hr ht
  unfold cost
  rw [cos_two_mul, cos_arccos (by linarith [h.1]) h.2, mul_pow,
    sq_sqrt (by linarith [hr.2] : 0 ≤ 1-r), cos_two_mul]
  ring

lemma costLePi (hr : Range r) (ht : Arc t) : cost r t ≤ π := by
  unfold cost
  linarith [arccos_le_pi_div_two.mpr (costArg hr ht).1]

lemma costZero (ht : Arc t) : cost 0 t = 2*t := by
  simp [cost, arccos_cos ht.1 (by linarith [ht.2, pi_pos])]

lemma costLower (hr : Range r) (ht : Arc t) : 2*t ≤ cost r t := by
  have h : √(1-r) ≤ 1 := by simpa using sqrt_le_sqrt (show 1-r ≤ 1 by linarith [hr.1])
  have a := arccos_le_arccos (mul_le_of_le_one_left (arcCos ht) h)
  rw [arccos_cos ht.1 (by linarith [ht.2, pi_pos])] at a
  exact mul_le_mul_of_nonneg_left a (by norm_num)

lemma lengthLower (hq : 0 < q) (hθ : Arc θ) {u : Fin q → ℝ} (hu : ∀ i, Range (u i)) :
    θ ≤ length θ u := by
  obtain ⟨x, hx, he, _⟩ := leastLength hq hθ u
  rw [he]
  have h := sum_le_sum (s := univ) fun i _ => costLower (hu i) (splitBound hθ hx i)
  rw [← mul_sum, hx.2] at h
  unfold total
  linarith

lemma lengthZero (hq : 0 < q) (hθ : Arc θ) : length θ (0 : Fin q → ℝ) = θ := by
  obtain ⟨x, hx, he, _⟩ := leastLength hq hθ (0 : Fin q → ℝ)
  rw [he, total, Pi.zero_def, sum_congr rfl (fun i _ => costZero (splitBound hθ hx i)), ← mul_sum, hx.2]
  ring

end Base

/-! ## The common multiplier and its supporting lines -/

section Balance

variable {a b r L θ : ℝ} {q : ℕ}

lemma tangent {f g : ℝ → ℝ} (hf : Continuous f)
    (hd : ∀ x, Arc x → HasDerivAt f (g x) x)
    (hg : MonotoneOn g (Set.Icc 0 (π/2))) (ha : Arc a) (hb : Arc b) :
    g a * (b-a) ≤ f b - f a := by
  have inc : ∀ x y : ℝ, Arc x → Arc y → x < y →
      g x * (y-x) ≤ f y - f x ∧ f y - f x ≤ g y * (y-x) := by
    intro x y hx hy h
    have sub : ∀ z ∈ Set.Ioo x y, Arc z :=
      fun z hz => ⟨hx.1.trans hz.1.le, hz.2.le.trans hy.2⟩
    obtain ⟨z, hz, he⟩ := exists_hasDerivAt_eq_slope f g h hf.continuousOn
      (fun z hz => hd z (sub z hz))
    rw [← le_div_iff₀ (sub_pos.mpr h), ← div_le_iff₀ (sub_pos.mpr h), ← he]
    exact ⟨hg hx (sub z hz) hz.1.le, hg (sub z hz) hy hz.2.le⟩
  rcases lt_trichotomy a b with h | h | h
  · exact (inc a b ha hb h).1
  · simp [h]
  · linarith [(inc b a hb ha h).2]

def ratio (r x : ℝ) := x / √(r + x^2)

lemma ratioMono (hr : 0 < r) (ha : 0 ≤ a) (hab : a ≤ b) : ratio r a ≤ ratio r b := by
  have hb := ha.trans hab
  unfold ratio
  rw [div_le_div_iff₀ (by positivity) (by positivity),
      ← sq_le_sq₀ (by positivity) (by positivity), mul_pow, mul_pow,
      sq_sqrt (by positivity), sq_sqrt (by positivity)]
  nlinarith [mul_le_mul_of_nonneg_right ((sq_le_sq₀ ha hb).mpr hab) hr.le]

lemma costDeriv (hr : 0 < r) (hr' : r ≤ 1) (ha : Arc a) :
    HasDerivAt (cost r) (2 * ratio r (√(1-r) * sin a)) a := by
  have h := costArg ⟨hr.le, hr'⟩ ha
  have lt : √(1-r) * cos a < 1 := by
    apply lt_of_le_of_lt (mul_le_of_le_one_right (sqrt_nonneg _) (cos_le_one a))
    simpa using sqrt_lt_sqrt (by linarith : 0 ≤ 1-r) (by linarith : 1-r < 1)
  have e : 1 - (√(1-r)*cos a)^2 = r + (√(1-r)*sin a)^2 := by
    rw [mul_pow, mul_pow, sq_sqrt (by linarith : 0 ≤ 1-r)]
    nlinarith [congrArg (fun x => (1-r)*x) (sin_sq_add_cos_sq a)]
  have d := ((hasDerivAt_arccos (x := √(1-r)*cos a) (by linarith [h.1]) lt.ne).comp a
    ((hasDerivAt_cos a).const_mul (√(1-r)))).const_mul 2
  unfold cost ratio
  convert d using 1
  rw [e]
  ring

/-- Common multiplier condition, including zero limits -/
def Balanced (L r a : ℝ) := √(1-r) * sin a = L * √r

lemma balancedTangent (hr : Range r) (ha : Arc a) (hb : Arc b)
    (he : Balanced L r a) : 2 * ratio 1 L * (b-a) ≤ cost r b - cost r a := by
  rcases hr.1.eq_or_lt with h | h
  · subst r
    unfold Balanced at he
    simp at he
    have hz : a = 0 := by
      rw [← arcsin_sin (by linarith [ha.1, pi_pos] : -(π/2) ≤ a) ha.2, he, arcsin_zero]
    rw [costZero ha, costZero hb, hz]
    have hl : ratio 1 L ≤ 1 := by
      unfold ratio
      rw [div_le_iff₀ (by positivity), one_mul]
      exact le_trans (le_abs_self _) (by
        rw [← sqrt_sq_eq_abs]
        exact sqrt_le_sqrt (by linarith))
    nlinarith [hb.1]
  · have m : MonotoneOn (fun x => 2 * ratio r (√(1-r)*sin x)) (Set.Icc 0 (π/2)) := by
      intro x hx y hy hxy
      exact mul_le_mul_of_nonneg_left (ratioMono h (mul_nonneg (sqrt_nonneg _) (arcSin hx))
        (mul_le_mul_of_nonneg_left (sinMono hx.1 hy.2 hxy) (sqrt_nonneg _))) (by norm_num)
    have v := tangent (f := cost r) (by unfold cost; fun_prop)
      (fun _ hx => costDeriv h hr.2 hx) m ha hb
    unfold Balanced at he
    have eq : ratio r (L * √r) = ratio 1 L := by
      unfold ratio
      rw [mul_pow, sq_sqrt h.le, show r + L^2*r = (1+L^2)*r by ring,
        sqrt_mul (by positivity), mul_div_mul_right _ _ (by positivity : √r ≠ 0)]
    rwa [he, eq] at v

lemma optimal (hq : 0 < q) (hθ : Arc θ) {u x : Fin q → ℝ}
    (hu : ∀ i, Range (u i)) (hx : x ∈ splits θ q) (he : ∀ i, Balanced L (u i) (x i)) :
    length θ u = total u x := by
  obtain ⟨y, hy, hy', hm⟩ := leastLength hq hθ u
  have h := sum_le_sum (s := univ) fun i _ =>
    balancedTangent (hu i) (splitBound hθ hx i) (splitBound hθ hy i) (he i)
  rw [← mul_sum, sum_sub_distrib, sum_sub_distrib, hx.2, hy.2, sub_self, mul_zero] at h
  exact hy'.trans (le_antisymm (hm x hx) (sub_nonneg.mp h))

lemma existsBalanced (hθ : Arc θ) {u : Fin q → ℝ}
    (hu : ∀ i, 0 ≤ u i ∧ u i < 1) (hp : ∃ i, 0 < u i) :
    ∃ L : ℝ, 0 ≤ L ∧ ∃ x ∈ splits θ q, ∀ i, Balanced L (u i) (x i) := by
  obtain ⟨j, hj⟩ := hp
  let b i := √(u i) / √(1-u i)
  have hb : ∀ i, 0 ≤ b i := fun i => by unfold b; positivity
  have hbj : 0 < b j := by
    have e := sub_pos.mpr (hu j).2
    unfold b
    positivity
  let F (l : ℝ) := ∑ i, arcsin (l * b i)
  have hf : Continuous F := by unfold F; fun_prop
  have high : θ / 2 ≤ F (b j)⁻¹ := by
    have h := single_le_sum (f := fun i => arcsin ((b j)⁻¹ * b i)) (s := univ)
      (fun i _ => arcsin_nonneg.mpr (mul_nonneg (by positivity) (hb i))) (mem_univ j)
    dsimp only at h
    rw [inv_mul_cancel₀ hbj.ne', arcsin_one] at h
    unfold F
    linarith [hθ.2, pi_pos]
  obtain ⟨l, hl, hl'⟩ := intermediate_value_Icc (by positivity : 0 ≤ (b j)⁻¹)
    hf.continuousOn (show θ / 2 ∈ Set.Icc _ _ from
      ⟨by simp [F]; linarith [hθ.1], high⟩)
  have hn (i) := mul_nonneg hl.1 (hb i)
  have hs : (fun i => arcsin (l * b i)) ∈ splits θ q :=
    ⟨fun i => arcsin_nonneg.mpr (hn i), hl'⟩
  refine ⟨l, hl.1, _, hs, fun i => ?_⟩
  have h := single_le_sum (s := univ) (f := fun k => arcsin (l * b k))
    (fun k _ => hs.1 k) (mem_univ i)
  have hlt : l * b i < 1 := arcsin_lt_pi_div_two.mp (by linarith [hs.2, hθ.2, pi_pos])
  unfold Balanced
  rw [sin_arcsin (by linarith [hn i]) hlt.le]
  have hi := sub_pos.mpr (hu i).2
  unfold b
  field_simp

end Balance

/-! ## Finite experiments and the bound for a single slot -/

section Model

/-- One fixed law for the whole run -/
structure Law (W : Type) [Fintype W] where
  mass : W → ℝ
  nonneg : ∀ w, 0 ≤ mass w
  normalized : ∑ w, mass w = 1

variable {W E : Type} [Fintype W] [NormedAddCommGroup E] [InnerProductSpace ℂ E]

def avg (μ : Law W) (f : W → ℝ) := ∑ w, μ.mass w * f w

/-- Linear components in pairwise orthogonal spaces that sum to the input.
The change event can include labels that leave the component unchanged -/
structure Slot (μ : Law W) (r : ℝ) (E : Type) [NormedAddCommGroup E]
    [InnerProductSpace ℂ E] where
  act : W → E ≃ₗᵢ[ℂ] E
  K : Type
  [finite : Fintype K]
  piece : K → E →ₗ[ℂ] E
  decompose : ∀ x, ∑ k, piece k x = x
  orth : ∀ i j, i ≠ j → ∀ x y, ⟪piece i x, piece j y⟫_ℂ = 0
  preserves : ∀ w k x, piece k (act w x) = act w (piece k x)
  change : K → W → Bool
  fixes : ∀ k w, change k w = false → ∀ x, act w (piece k x) = piece k x
  budget : ∀ k, (∑ w, if change k w then μ.mass w else 0) ≤ r

attribute [instance] Slot.finite

/-- Head executes first. Both ends of each slot use the very same label -/
def Steps (μ : Law W) : {q : ℕ} → (Fin q → ℝ) → (W → E) → (W → E) → Prop
  | 0, _, x, z => z = x
  | _+1, r, x, z => ∃ s : Slot μ (r 0) E,
      Steps μ (fun i => r i.succ) (fun w => s.act w (x w)) z

/-- The projector is the orthogonal projection onto the fixed subspace M -/
def outcomes {q : ℕ} (p : ℝ) (r : Fin q → ℝ) : Set ℝ :=
  {a | ∃ (W : Type) (_ : Fintype W) (μ : Law W)
         (E : Type) (_ : NormedAddCommGroup E) (_ : InnerProductSpace ℂ E)
         (_ : FiniteDimensional ℂ E) (v : E) (M : Submodule ℂ E) (z : W → E),
    ‖v‖ = 1 ∧ ‖M.starProjection v‖ ^ 2 = p ∧ Steps μ r (fun _ => v) z ∧
    avg μ (fun w => ‖M.starProjection (z w)‖ ^ 2) = a}

variable {μ : Law W} {q : ℕ} {r : ℝ}

lemma stepsNorm {u : Fin q → ℝ} {x z : W → E}
    (h : Steps μ u x z) (hx : ∀ w, ‖x w‖ = 1) : ∀ w, ‖z w‖ = 1 := by
  induction q generalizing x with
  | zero => rw [Steps] at h; exact h.symm ▸ hx
  | succ n ih =>
    rw [Steps] at h
    obtain ⟨s, hs⟩ := h
    exact ih hs (fun w => by rw [LinearIsometryEquiv.norm_map, hx])

lemma avgConst (μ : Law W) (c : ℝ) : avg μ (fun _ => c) = c := by
  rw [avg, ← sum_mul, μ.normalized, one_mul]

lemma avgMono {f g : W → ℝ} (μ : Law W) (h : ∀ w, f w ≤ g w) :
    avg μ f ≤ avg μ g :=
  sum_le_sum (fun w _ => mul_le_mul_of_nonneg_left (h w) (μ.nonneg w))

section
local instance realSpace : InnerProductSpace ℝ E := InnerProductSpace.rclikeToReal ℂ E

lemma realMap (A : E ≃ₗᵢ[ℂ] E) (x y : E) : ⟪A x, A y⟫_ℝ = ⟪x, y⟫_ℝ := by
  rw [real_inner_eq_re_inner ℂ, A.inner_map_map, real_inner_eq_re_inner ℂ]

lemma piecesNorm (s : Slot μ r E) (x : E) :
    ∑ k, ‖s.piece k x‖ ^ 2 = ‖x‖ ^ 2 := by
  rw [← real_inner_self_eq_norm_sq]
  conv_rhs => rw [← s.decompose x, sum_inner]
  refine sum_congr rfl fun k _ => ?_
  rw [inner_sum, sum_eq_single k]
  · exact (real_inner_self_eq_norm_sq _).symm
  · intro j _ h
    rw [real_inner_eq_re_inner ℂ, s.orth k j h.symm, map_zero]
  · simp

lemma pieceBound (s : Slot μ r E) (x y : E) (k : s.K) :
    (1-r) * ‖s.piece k (x+y)‖^2 ≤
      avg μ (fun w => ‖s.piece k (s.act w x+y)‖^2) := by
  let a := ‖s.piece k (x+y)‖^2
  calc
    _ ≤ (∑ w, (μ.mass w - if s.change k w then μ.mass w else 0)) * a := by
      rw [sum_sub_distrib, μ.normalized]
      exact mul_le_mul_of_nonneg_right (sub_le_sub_left (s.budget k) _) (sq_nonneg _)
    _ ≤ _ := by
      rw [sum_mul]
      apply sum_le_sum
      intro w _
      cases h : s.change k w with
      | false => simp [a, map_add, s.preserves, s.fixes k w h]
      | true => simpa using mul_nonneg (μ.nonneg w) (sq_nonneg ‖s.piece k (s.act w x+y)‖)

lemma slotBound (s : Slot μ r E) (x y : E) (hx : ‖x‖ = 1) (hy : ‖y‖ = 1) :
    (1-r)*⟪x,y⟫_ℝ - r ≤ avg μ (fun w => ⟪s.act w x,y⟫_ℝ) := by
  have h := sum_le_sum (s := univ) fun k _ => pieceBound s x y k
  rw [← mul_sum, piecesNorm] at h
  unfold avg at h ⊢
  rw [sum_comm] at h
  simp_rw [← mul_sum, piecesNorm, norm_add_sq_real, LinearIsometryEquiv.norm_map, hx, hy] at h
  simp only [mul_add, sum_add_distrib, mul_one, one_pow, μ.normalized,
    show ∀ a b : ℝ, a * (2*b) = 2*(a*b) by intros; ring, ← mul_sum] at h
  linarith
end

end Model

/-! ## The lifted comparison path and the fixed terminal test -/

section Upper

section Geometry
variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

lemma residual {x y : V} {a : ℝ} (hx : ‖x‖ = 1) (hy : ‖y‖ = 1)
    (ha : Arc a) (h : cos a ≤ ⟪x,y⟫_ℝ) : ‖x - cos a • y‖ ≤ sin a := by
  rw [← sq_le_sq₀ (norm_nonneg _) (arcSin ha), norm_sub_sq_real, norm_smul,
      real_inner_smul_right, hx, hy, Real.norm_eq_abs, abs_of_nonneg (arcCos ha)]
  nlinarith [sin_sq_add_cos_sq a, mul_le_mul_of_nonneg_left h (arcCos ha)]

lemma triangle {x y z : V} {a b : ℝ} (hx : ‖x‖ = 1) (hy : ‖y‖ = 1) (hz : ‖z‖ = 1)
    (ha : Arc a) (hb : Arc b) (h : cos a ≤ ⟪x,y⟫_ℝ) (k : cos b ≤ ⟪z,y⟫_ℝ) :
    cos (a+b) ≤ ⟪x,z⟫_ℝ := by
  have h' := (abs_real_inner_le_norm (x-cos a • y) (z-cos b • y)).trans
    (mul_le_mul (residual hx hy ha h) (residual hz hy hb k) (norm_nonneg _) (arcSin ha))
  rw [inner_sub_left, inner_sub_right, inner_sub_right, real_inner_smul_left,
    real_inner_smul_right, real_inner_smul_left, real_inner_smul_right,
    real_inner_self_eq_norm_sq, hy, real_inner_comm z y] at h'
  rw [cos_add]
  nlinarith [(abs_le.mp h').1, mul_le_mul_of_nonneg_left h (arcCos hb),
    mul_le_mul_of_nonneg_left k (arcCos ha)]

lemma circle {e f : V} (he : ‖e‖ = 1) (hf : ‖f‖ = 1) (ho : ⟪e,f⟫_ℝ = 0) (a b : ℝ) :
    ⟪cos a • e + sin a • f, cos b • e + sin b • f⟫_ℝ = cos (a-b) := by
  simp only [inner_add_left, inner_add_right, real_inner_smul_left, real_inner_smul_right,
    real_inner_self_eq_norm_sq, he, hf, ho, real_inner_comm e f, cos_sub]
  ring
end Geometry

section Upper
variable {W E : Type} [Fintype W] [NormedAddCommGroup E] [InnerProductSpace ℂ E]
local instance (priority := low) upperReal : InnerProductSpace ℝ E := InnerProductSpace.rclikeToReal ℂ E

def lifted (μ : Law W) (x : W → E) : PiLp 2 (fun _ : W => E) :=
  WithLp.toLp 2 (fun w => √(μ.mass w) • x w)

lemma liftInner (μ : Law W) (x y : W → E) :
    ⟪lifted μ x, lifted μ y⟫_ℝ = avg μ (fun w => ⟪x w, y w⟫_ℝ) := by
  rw [PiLp.inner_apply]
  apply sum_congr rfl
  intro w _
  simp only [lifted, PiLp.toLp_apply, real_inner_smul_left, real_inner_smul_right,
    ← mul_assoc, ← sq, sq_sqrt (μ.nonneg w)]

lemma liftNorm (μ : Law W) (x : W → E) (hx : ∀ w, ‖x w‖ = 1) : ‖lifted μ x‖ = 1 := by
  apply (sq_eq_sq₀ (norm_nonneg _) (by norm_num : (0:ℝ) ≤ 1)).mp
  rw [← real_inner_self_eq_norm_sq, liftInner]
  simp_rw [real_inner_self_eq_norm_sq, hx, avgConst]

variable {q : ℕ} {μ : Law W} {θ : ℝ}

lemma accumulate {r t : Fin q → ℝ} {x z : W → E} (hs : Steps μ r x z)
    (hr : ∀ i, Range (r i)) (ht : ∀ i, Arc (t i)) (hx : ∀ w, ‖x w‖ = 1)
    (g : ℝ → E) (hg : ∀ a ∈ Set.Icc 0 θ, ∀ b ∈ Set.Icc 0 θ, ⟪g a,g b⟫_ℝ = cos (a-b))
    {a d : ℝ} (ha : a = 2 * ∑ i, t i) (ha' : a ≤ θ) (hd : 0 ≤ d)
    (hlim : d + total r t ≤ π / 2) (h : cos d ≤ avg μ (fun w => ⟪x w,g a⟫_ℝ)) :
    cos (d + total r t) ≤ avg μ (fun w => ⟪z w,g 0⟫_ℝ) := by
  induction q generalizing a d x with
  | zero =>
    simp only [Steps] at hs
    simp only [Finset.univ_eq_empty, sum_empty, mul_zero] at ha
    simpa [hs, total, ha] using h
  | succ n ih =>
    rw [Steps] at hs
    obtain ⟨s, hs⟩ := hs
    rw [Fin.sum_univ_succ] at ha
    let b := 2 * ∑ i : Fin n, t i.succ
    have hab : a = 2*t 0 + b := by unfold b; linarith
    have hb : 0 ≤ b := mul_nonneg (by norm_num) (sum_nonneg fun i _ => (ht i.succ).1)
    have ab : b ≤ a := by linarith [(ht 0).1]
    have ia : a ∈ Set.Icc 0 θ := ⟨hb.trans ab, ha'⟩
    have ib : b ∈ Set.Icc 0 θ := ⟨hb, ab.trans ha'⟩
    have unit (c) (hc : c ∈ Set.Icc 0 θ) : ‖g c‖ = 1 := by
      have eq := hg c hc c hc
      rw [sub_self, cos_zero, real_inner_self_eq_norm_sq] at eq
      nlinarith [norm_nonneg (g c)]
    have ua := unit a ia
    have ub := unit b ib
    have hc := slotBound s (g a) (g b) ua ub
    rw [hg a ia b ib, show a-b=2*t 0 by linarith, ← costCos (hr 0) (ht 0)] at hc
    have eq : total r t = cost (r 0) (t 0) + total (fun i : Fin n => r i.succ)
        (fun i => t i.succ) := Fin.sum_univ_succ _
    rw [eq, ← add_assoc] at hlim ⊢
    have hc0 := costNonneg (r 0) (t 0)
    have hn := totalNonneg (fun i : Fin n => r i.succ) (fun i => t i.succ)
    refine ih hs (fun i => hr i.succ) (fun i => ht i.succ)
      (fun w => by rw [LinearIsometryEquiv.norm_map, hx]) (a := b) rfl ib.2
      (add_nonneg hd hc0) hlim ?_
    rw [← liftInner]
    apply triangle (y := lifted μ (fun w => s.act w (g a)))
      (liftNorm _ _ (fun w => by rw [LinearIsometryEquiv.norm_map, hx]))
      (liftNorm _ _ (fun w => by rw [LinearIsometryEquiv.norm_map, ua]))
      (liftNorm _ _ (fun _ => ub)) ⟨hd, by linarith⟩ ⟨hc0, by linarith⟩
    · simpa only [liftInner, realMap] using h
    · rw [real_inner_comm, liftInner]
      exact hc

variable [FiniteDimensional ℂ E]

lemma projOrth (M : Submodule ℂ E) (x y : E) :
    ⟪M.starProjection x, y - M.starProjection y⟫_ℝ = 0 := by
  rw [real_inner_eq_re_inner ℂ, M.starProjection_apply x, (M.mem_orthogonal _).mp
    (Submodule.sub_starProjection_mem_orthogonal y) _ (M.orthogonalProjection x).property, map_zero]

lemma normSplit (M : Submodule ℂ E) (x : E) :
    ‖M.starProjection x‖^2 + ‖x-M.starProjection x‖^2 = ‖x‖^2 := by
  have h := norm_add_sq_real (M.starProjection x) (x-M.starProjection x)
  rw [add_sub_cancel, projOrth] at h
  linarith

lemma guide (M : Submodule ℂ E) (v : E) (hv : ‖v‖ = 1) (hθ : Arc θ)
    (hlt : θ < π/2) (hp : ‖M.starProjection v‖^2 = sin θ ^ 2) :
    ∃ g : ℝ → E, g θ = v ∧ (∀ x, ⟪M.starProjection x,g 0⟫_ℝ = 0) ∧
      ∀ a ∈ Set.Icc 0 θ, ∀ b ∈ Set.Icc 0 θ, ⟪g a,g b⟫_ℝ = cos (a-b) := by
  have hc : 0 < cos θ := cos_pos_of_mem_Ioo ⟨by linarith [hθ.1, pi_pos], hlt⟩
  have hs := (sq_eq_sq₀ (norm_nonneg _) (arcSin hθ)).mp hp
  have hv' : ‖v-M.starProjection v‖ = cos θ := by
    apply (sq_eq_sq₀ (norm_nonneg _) hc.le).mp
    nlinarith [normSplit M v, sin_sq_add_cos_sq θ]
  let e := (cos θ)⁻¹ • (v-M.starProjection v)
  let f := (sin θ)⁻¹ • M.starProjection v
  have he : ‖e‖ = 1 := by
    simp [e, norm_smul, hv', Real.norm_eq_abs, abs_of_pos hc, hc.ne']
  have hz : ∀ x, ⟪M.starProjection x,e⟫_ℝ = 0 := by
    intro x
    unfold e
    rw [real_inner_smul_right, projOrth, mul_zero]
  rcases hθ.1.eq_or_lt with h | h
  · subst θ
    simp only [sin_zero] at hs
    have hM := norm_eq_zero.mp hs
    refine ⟨fun _ => e, by simp [e, hM], hz, fun a ha b hb => ?_⟩
    rw [le_antisymm ha.2 ha.1, le_antisymm hb.2 hb.1, real_inner_self_eq_norm_sq, he]
    simp
  have hs' := sin_pos_of_pos_of_lt_pi h (by linarith [pi_pos])
  have hf : ‖f‖ = 1 := by
    simp [f, norm_smul, hs, Real.norm_eq_abs, abs_of_pos hs', hs'.ne']
  have ho : ⟪e,f⟫_ℝ = 0 := by
    unfold f
    rw [real_inner_comm, real_inner_smul_left, hz, mul_zero]
  refine ⟨fun a => cos a • e + sin a • f, ?_, ?_, fun a _ b _ => circle he hf ho a b⟩
  · simp [e, f, smul_inv_smul₀ hc.ne', smul_inv_smul₀ hs'.ne']
  · simpa using hz

lemma finishBound (M : Submodule ℂ E) {e : E} (he : ‖e‖ = 1)
    (ho : ∀ x, ⟪M.starProjection x,e⟫_ℝ = 0)
    {z : W → E} (hz : ∀ w, ‖z w‖ = 1) {d : ℝ} (hd : Arc d)
    (h : cos d ≤ avg μ (fun w => ⟪z w,e⟫_ℝ)) :
    avg μ (fun w => ‖M.starProjection (z w)‖^2) ≤ sin d ^ 2 := by
  have b (w) : ‖M.starProjection (z w)‖^2 ≤
      (1+cos d^2) - (2*cos d)*⟪z w,e⟫_ℝ := by
    have k := sq_nonneg ‖(z w-M.starProjection (z w)) - cos d • e‖
    rw [norm_sub_sq_real, norm_smul, real_inner_smul_right, inner_sub_left,
      ho, Real.norm_eq_abs, abs_of_nonneg (arcCos hd), he] at k
    have eq := normSplit M (z w)
    rw [hz] at eq
    nlinarith
  refine (avgMono μ b).trans ?_
  unfold avg
  simp only [mul_sub, sum_sub_distrib, ← sum_mul, μ.normalized,
    show ∀ a b : ℝ, a * (2*cos d*b) = 2*cos d*(a*b) by intros; ring, ← mul_sum]
  unfold avg at h
  nlinarith [mul_le_mul_of_nonneg_left h (arcCos hd), sin_sq_add_cos_sq d]

theorem upper (hq : 0 < q) (hθ : Arc θ) {r : Fin q → ℝ}
    (hr : ∀ i, Range (r i)) {a : ℝ} (ha : a ∈ outcomes (sin θ ^ 2) r) :
    a ≤ value θ r := by
  obtain ⟨W, fw, μ, E, ng, ip, fd, v, M, z, hv, hp, hs, rfl⟩ := ha
  have hz := stepsNorm hs (fun _ => hv)
  unfold value
  rcases le_or_gt (π/2) (length θ r) with h | h
  · rw [min_eq_right h, sin_pi_div_two, one_pow]
    refine (avgMono μ (g := fun _ => 1) fun w => ?_).trans (avgConst μ 1).le
    have b := M.norm_starProjection_apply_le (z w)
    rw [hz] at b
    nlinarith [norm_nonneg (M.starProjection (z w))]
  rw [min_eq_left h.le]
  have low := lengthLower hq hθ hr
  obtain ⟨g, gv, go, gg⟩ := guide M v hv hθ (low.trans_lt h) hp
  have u : ‖g 0‖ = 1 := by
    have eq := gg 0 ⟨le_rfl, hθ.1⟩ 0 ⟨le_rfl, hθ.1⟩
    rw [sub_self, cos_zero, real_inner_self_eq_norm_sq] at eq
    nlinarith [norm_nonneg (g 0)]
  refine finishBound M u go hz ⟨hθ.1.trans low, h.le⟩ ?_
  obtain ⟨t, ht, he, _⟩ := leastLength hq hθ r
  rw [he, ← zero_add (total r t)]
  apply accumulate hs hr (splitBound hθ ht) (fun _ => hv) g gg (a := θ)
    (by rw [ht.2]; ring) le_rfl le_rfl (by linarith)
  rw [avgConst, gv, real_inner_self_eq_norm_sq, hv, cos_zero, one_pow]
end Upper

end Upper

/-! ## A regular simplex from each centered profile -/

section Orbit

open Equiv
variable {W : Type} [Fintype W] [DecidableEq W]

/-- One extra axis and one coordinate per permutation -/
abbrev H (W : Type) [Fintype W] [DecidableEq W] :=
  EuclideanSpace ℂ (Option (Perm W))

def amp (W : Type) [Fintype W] [DecidableEq W] :=
  (√(Fintype.card (Perm W) : ℝ))⁻¹

def vector (x : Perm W → ℝ) : H W := WithLp.toLp 2
  (fun k => match k with | none => 0 | some σ => ↑(amp W * x σ))

def axis (W : Type) [Fintype W] [DecidableEq W] : H W :=
  vector (fun _ => 1)

def extra (W : Type) [Fintype W] [DecidableEq W] : H W :=
  WithLp.toLp 2 (fun k => match k with | none => 1 | some _ => 0)

def orbit (f : W → ℝ) (w : W) : H W := vector (fun σ => f (σ w))

lemma vectorInner (x y : Perm W → ℝ) :
    ⟪vector x, vector y⟫_ℂ = ↑((∑ σ, x σ * y σ) / (Fintype.card (Perm W) : ℝ)) := by
  rw [PiLp.inner_apply, Fintype.sum_option, sum_div, Complex.ofReal_sum]
  simp only [vector, PiLp.toLp_apply, zero_mul, zero_add, RCLike.inner_apply,
    Complex.conj_ofReal]
  apply sum_congr rfl
  intro σ _
  rw [← Complex.ofReal_mul]
  congr 1
  unfold amp
  rw [show ∀ a b c : ℝ, a*b*(a*c) = c*b*a^2 by intros; ring, inv_pow,
    sq_sqrt (by positivity), div_eq_mul_inv]

lemma extraOrth (x : Perm W → ℝ) : ⟪extra W, vector x⟫_ℂ = 0 := by
  simp [PiLp.inner_apply, Fintype.sum_option, extra, vector]

lemma extraUnit : ⟪extra W, extra W⟫_ℂ = 1 := by
  simp [PiLp.inner_apply, Fintype.sum_option, extra, RCLike.inner_apply]

lemma axisUnit : ⟪axis W, axis W⟫_ℂ = 1 := by
  have h : (Fintype.card (Perm W) : ℝ) ≠ 0 := by positivity
  simp [axis, vectorInner, h]

lemma orbitSum (x : W → ℝ) (i : W) :
    (∑ σ : Perm W, x (σ i)) / (Fintype.card (Perm W) : ℝ) =
      (∑ j, x j) / (Fintype.card W : ℝ) := by
  haveI : Nonempty W := ⟨i⟩
  have h (j : W) : ∑ σ : Perm W, x (σ j) = ∑ σ : Perm W, x (σ i) := by
    simpa [Perm.mul_apply] using Equiv.sum_comp (Equiv.mulRight (swap j i))
      (fun σ : Perm W => x (σ j)) |>.symm
  have eq := sum_congr (s₁ := univ) rfl (fun j _ => h j)
  rw [sum_comm] at eq
  simp only [Equiv.sum_comp, sum_const, card_univ, nsmul_eq_mul] at eq
  rw [div_eq_div_iff (by positivity) (by positivity)]
  linarith

structure Profile (W : Type) [Fintype W] where
  x : W → ℝ
  centered : ∑ i, x i = 0
  normalized : ∑ i, x i * x i = (Fintype.card W : ℝ)

lemma axisOrbit (x : Profile W) (i : W) : ⟪axis W, orbit x.x i⟫_ℂ = 0 := by
  simp only [axis, orbit, vectorInner, one_mul, orbitSum, x.centered, zero_div, Complex.ofReal_zero]

lemma orbitUnit (x : Profile W) (i : W) : ⟪orbit x.x i, orbit x.x i⟫_ℂ = 1 := by
  haveI : Nonempty W := ⟨i⟩
  unfold orbit
  rw [vectorInner, orbitSum (fun j => x.x j * x.x j) i, x.normalized, div_self (by positivity)]
  exact Complex.ofReal_one

lemma orbitPerm (x y : W → ℝ) (i j : W) (τ : Perm W) :
    ⟪orbit x (τ i), orbit y (τ j)⟫_ℂ = ⟪orbit x i, orbit y j⟫_ℂ := by
  unfold orbit
  rw [vectorInner, vectorInner]
  exact congrArg (fun a : ℝ => (↑(a / (Fintype.card (Perm W) : ℝ)) : ℂ))
    (Equiv.sum_comp (Equiv.mulRight τ) (fun σ : Perm W => x (σ i)*y (σ j)))

lemma orbitCross (x y : W → ℝ) (i j : W) :
    ⟪orbit x i, orbit y j⟫_ℂ = ⟪orbit y i, orbit x j⟫_ℂ := by
  have eq := orbitPerm x y i j (swap i j)
  rw [swap_apply_left, swap_apply_right] at eq
  rw [← eq]
  unfold orbit
  rw [vectorInner, vectorInner]
  simp_rw [mul_comm]

lemma orbitRow (x : Profile W) (i : W) :
    ∑ j, ⟪orbit x.x i, orbit x.x j⟫_ℂ = 0 := by
  simp only [orbit, vectorInner, ← Complex.ofReal_sum, ← sum_div]
  rw [sum_comm]
  simp [← mul_sum, Equiv.sum_comp, x.centered]

lemma orbitGram (x y : Profile W) (i j : W) :
    ⟪orbit x.x i, orbit x.x j⟫_ℂ = ⟪orbit y.x i, orbit y.x j⟫_ℂ := by
  by_cases h : i = j
  · rw [h, orbitUnit, orbitUnit]
  let s := (univ : Finset W).erase i
  have row (z : Profile W) : (s.card : ℂ) * ⟪orbit z.x i, orbit z.x j⟫_ℂ + 1 = 0 := by
    have e (k) (hk : k ∈ s) :
        ⟪orbit z.x i, orbit z.x k⟫_ℂ = ⟪orbit z.x i, orbit z.x j⟫_ℂ := by
      have hki := (mem_erase.mp hk).1
      simpa [swap_apply_of_ne_of_ne h hki.symm] using orbitPerm z.x z.x i j (swap j k)
    have v := sum_erase_add univ (fun k => ⟪orbit z.x i, orbit z.x k⟫_ℂ) (mem_univ i)
    dsimp only at v
    rw [sum_eq_card_nsmul e, nsmul_eq_mul, orbitUnit, orbitRow] at v
    exact v
  have hj : j ∈ s := mem_erase.mpr ⟨Ne.symm h, mem_univ j⟩
  have hn := card_pos.mpr (show s.Nonempty from ⟨j,hj⟩)
  exact mul_left_cancel₀ (by exact_mod_cast hn.ne' : (s.card : ℂ) ≠ 0)
    (add_right_cancel ((row x).trans (row y).symm))

end Orbit

/-! ## Simultaneous changes of frame by reflection -/

section Align

section
variable {E : Type} [NormedAddCommGroup E] [InnerProductSpace ℂ E]

lemma ipL (a : ℝ) (x y : E) : ⟪a • x,y⟫_ℂ = (a : ℂ) * ⟪x,y⟫_ℂ := by
  rw [RCLike.real_smul_eq_coe_smul (K := ℂ), inner_smul_left]
  exact congrArg (· * ⟪x,y⟫_ℂ) (Complex.conj_ofReal a)

lemma ipR (a : ℝ) (x y : E) : ⟪x,a • y⟫_ℂ = (a : ℂ) * ⟪x,y⟫_ℂ := by
  rw [RCLike.real_smul_eq_coe_smul (K := ℂ), inner_smul_right]
  rfl

lemma mapR (A : E ≃ₗᵢ[ℂ] E) (a : ℝ) (x : E) : A (a • x) = a • A x := by
  rw [RCLike.real_smul_eq_coe_smul (K := ℂ), map_smul,
    RCLike.real_smul_eq_coe_smul (K := ℂ) a (A x)]

/-- A single reflection interchanges the two entire indexed families -/
lemma align [FiniteDimensional ℂ E] {I : Type} (x y : I → E)
    (h : ∀ i j, ⟪x i + y i, x j - y j⟫_ℂ = 0) :
    ∃ U : E ≃ₗᵢ[ℂ] E, ∀ i, U (x i) = y i := by
  let K := Submodule.span ℂ (Set.range fun i => x i + y i)
  refine ⟨K.reflection, fun i => ?_⟩
  have a := K.reflection_mem_subspace_eq_self (x := x i + y i)
    (Submodule.subset_span (Set.mem_range_self i))
  have m : K ≤ (Submodule.span ℂ {x i - y i})ᗮ := by
    apply Submodule.span_le.mpr
    rintro _ ⟨j, rfl⟩
    exact Submodule.mem_orthogonal_singleton_iff_inner_left.mpr (h j i)
  have b := Submodule.reflection_mem_subspace_orthogonalComplement_eq_neg
    (K := K) (v := x i - y i) ((K.mem_orthogonal _).mpr fun z hz =>
      Submodule.mem_orthogonal_singleton_iff_inner_left.mp (m hz))
  rw [map_add] at a
  rw [map_sub] at b
  apply smul_right_injective E (by norm_num : (2:ℝ) ≠ 0)
  change (2:ℝ) • K.reflection (x i) = (2:ℝ) • y i
  rw [two_smul, two_smul]
  calc
    _ = (K.reflection (x i) + K.reflection (y i)) +
      (K.reflection (x i) - K.reflection (y i)) := by abel
    _ = _ := by rw [a,b]; abel

def ray (e f : E) (a : ℝ) := cos a • e + sin a • f
def normal (e f : E) (a : ℝ) := sin a • e - cos a • f
end

variable {W : Type} [Fintype W] [DecidableEq W]

lemma extraAxis : ⟪extra W, axis W⟫_ℂ = 0 := extraOrth _
lemma axisExtra : ⟪axis W, extra W⟫_ℂ = 0 := inner_eq_zero_symm.mp extraAxis
lemma extraOrbit (x : W → ℝ) (i : W) : ⟪extra W, orbit x i⟫_ℂ = 0 := extraOrth _
lemma orbitExtra (x : W → ℝ) (i : W) : ⟪orbit x i, extra W⟫_ℂ = 0 :=
  inner_eq_zero_symm.mp (extraOrbit x i)
lemma orbitAxis (x : Profile W) (i : W) : ⟪orbit x.x i, axis W⟫_ℂ = 0 :=
  inner_eq_zero_symm.mp (axisOrbit x i)

lemma frame (x y : Profile W) (a ε : ℝ) (hε : ε^2 = 1) :
    ∃ U : H W ≃ₗᵢ[ℂ] H W, U (axis W) = ray (axis W) (extra W) a ∧
      U (extra W) = normal (axis W) (extra W) a ∧
      ∀ i, U (orbit x.x i) = ε • orbit y.x i := by
  let X : Option (Option W) → H W
    | none => axis W
    | some none => extra W
    | some (some i) => orbit x.x i
  let Y : Option (Option W) → H W
    | none => ray (axis W) (extra W) a
    | some none => normal (axis W) (extra W) a
    | some (some i) => ε • orbit y.x i
  have hc : (sin a : ℂ)^2 + (cos a : ℂ)^2 = 1 := by exact_mod_cast sin_sq_add_cos_sq a
  have he : (ε : ℂ)^2 = 1 := by exact_mod_cast hε
  have h : ∀ i j, ⟪X i + Y i, X j - Y j⟫_ℂ = 0 := by
    rintro (_|_|i) (_|_|j) <;>
      simp only [X,Y,ray,normal,inner_add_left, inner_add_right, inner_sub_left, inner_sub_right,
        ipL, ipR, axisUnit, extraUnit, axisExtra, extraAxis, axisOrbit, orbitAxis, extraOrbit,
        orbitExtra, mul_zero, mul_one, add_zero, zero_add, sub_zero] <;> try ring1
    · linear_combination -hc
    · linear_combination -hc
    · rw [orbitCross x.x y.x, orbitGram x y]
      linear_combination -⟪orbit y.x i,orbit y.x j⟫_ℂ * he
  obtain ⟨U, hu⟩ := align X Y h
  exact ⟨U, hu none, hu (some none), fun i => hu (some (some i))⟩

end Align

/-! ## Admissible sign changes in any fixed frame -/

section Diagonal

section
variable {I : Type} [Fintype I]

def mask (b : I → Bool) : EuclideanSpace ℂ I →ₗ[ℂ] EuclideanSpace ℂ I where
  toFun x := WithLp.toLp 2 (fun i => if b i then -x i else x i)
  map_add' x y := by ext i; cases h : b i <;> simp [h, add_comm]
  map_smul' a x := by ext i; cases h : b i <;> simp [h]

lemma maskAt (b : I → Bool) (x : EuclideanSpace ℂ I) (i : I) :
    mask b x i = if b i then -x i else x i := rfl

lemma maskTwice (b : I → Bool) : Function.Involutive (mask b) := by
  intro x
  apply PiLp.ext
  intro i
  simp only [maskAt]
  split <;> simp

def diagonal (b : I → Bool) : EuclideanSpace ℂ I ≃ₗᵢ[ℂ] EuclideanSpace ℂ I :=
  (LinearEquiv.ofInvolutive (mask b) (maskTwice b)).isometryOfInner (by
    intro x y
    change ⟪mask b x, mask b y⟫_ℂ = _
    rw [PiLp.inner_apply, PiLp.inner_apply]
    apply sum_congr rfl
    intro i _
    rw [maskAt, maskAt]
    split <;> simp)

lemma diagAt (b : I → Bool) (x : EuclideanSpace ℂ I) (i : I) :
    diagonal b x i = if b i then -x i else x i := rfl

variable [DecidableEq I]

def coord (i : I) : EuclideanSpace ℂ I →ₗ[ℂ] EuclideanSpace ℂ I where
  toFun x := EuclideanSpace.single i (x i)
  map_add' x y := by
    apply PiLp.ext
    intro j
    by_cases h : j = i <;> simp [EuclideanSpace.single_apply, h]
  map_smul' a x := by
    apply PiLp.ext
    intro j
    by_cases h : j = i <;> simp [EuclideanSpace.single_apply, h]

lemma coordAt (i : I) (x : EuclideanSpace ℂ I) (j : I) :
    coord i x j = if j = i then x i else 0 := EuclideanSpace.single_apply _ _ _

lemma coordSum (x : EuclideanSpace ℂ I) : ∑ i, coord i x = x := by
  apply PiLp.ext
  intro j
  change (PiLp.proj 2 (𝕜 := ℂ) (fun _ : I => ℂ) j) (∑ i, coord i x) = _
  rw [map_sum]
  simp [PiLp.proj_apply, coordAt]

lemma coordOrth (i j : I) (h : i ≠ j) (x y : EuclideanSpace ℂ I) :
    ⟪coord i x, coord j y⟫_ℂ = 0 := by
  rw [PiLp.inner_apply]
  apply sum_eq_zero
  intro k _
  by_cases e : k = i
  · simp [coordAt, e, h]
  · simp [coordAt, e]

lemma coordDiag (b : I → Bool) (i : I) (x : EuclideanSpace ℂ I) :
    coord i (diagonal b x) = diagonal b (coord i x) := by
  apply PiLp.ext
  intro j
  by_cases e : j = i <;> simp [coordAt, diagAt, e]

def conjugate {E : Type} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    (U : E ≃ₗᵢ[ℂ] E) (A : E ≃ₗᵢ[ℂ] E) := (U.symm.trans A).trans U

def rotatedSlot {W : Type} [Fintype W] (μ : Law W) (r : ℝ)
    (b : W → I → Bool) (hb : ∀ i, (∑ w, if b w i then μ.mass w else 0) ≤ r)
    (U : EuclideanSpace ℂ I ≃ₗᵢ[ℂ] EuclideanSpace ℂ I) :
    Slot μ r (EuclideanSpace ℂ I) where
  act w := conjugate U (diagonal (b w))
  K := I
  piece i := U.toLinearEquiv.toLinearMap.comp
    ((coord i).comp U.symm.toLinearEquiv.toLinearMap)
  decompose x := by
    change (∑ i, U (coord i (U.symm x))) = x
    rw [← map_sum, coordSum, U.apply_symm_apply]
  orth i j h x y := by
    change ⟪U (coord i (U.symm x)), U (coord j (U.symm y))⟫_ℂ = 0
    rw [U.inner_map_map, coordOrth i j h]
  preserves w i x := by
    change U (coord i (U.symm (U (diagonal (b w) (U.symm x))))) =
      U (diagonal (b w) (U.symm (U (coord i (U.symm x)))))
    rw [U.symm_apply_apply, U.symm_apply_apply, coordDiag]
  change i w := b w i
  fixes i w h x := by
    change U (diagonal (b w) (U.symm (U (coord i (U.symm x))))) = U (coord i (U.symm x))
    rw [U.symm_apply_apply, ← coordDiag]
    congr 1
    apply PiLp.ext
    intro j
    simp [coordAt, diagAt, h]
  budget := hb
end

end Diagonal

/-! ## Exact marginals on permutation coordinates -/

section Profiles

open Equiv
variable {W : Type} [Fintype W] [DecidableEq W] {r : ℝ}

def c (r : ℝ) := 1-2*r
def s (r : ℝ) := 2*√r*√(1-r)

lemma sPos (hr : 0 < r) (hr' : r < 1) : 0 < s r := by
  have h := sub_pos.mpr hr'
  unfold s
  positivity

lemma cs (hr : Range r) : c r ^ 2 + s r ^ 2 = 1 := by
  unfold c s
  rw [mul_pow, mul_pow, sq_sqrt hr.1, sq_sqrt (by linarith [hr.2] : 0 ≤ 1-r)]
  ring

def uniform (W : Type) [Fintype W] [Nonempty W] : Law W where
  mass _ := (Fintype.card W : ℝ)⁻¹
  nonneg _ := by positivity
  normalized := by simp [nsmul_eq_mul, Fintype.card_ne_zero]

def signAt (A : Finset W) (i : W) : ℝ := if i ∈ A then -1 else 1

def hits (A : Finset W) (w : W) : Option (Perm W) → Bool
  | none => false
  | some σ => decide (σ w ∈ A)

variable [Nonempty W]

lemma hitBound (A : Finset W) (ha : (A.card : ℝ) / Fintype.card W ≤ r)
    (i : Option (Perm W)) :
    (∑ w, if hits A w i then (uniform W).mass w else 0) ≤ r := by
  cases i with
  | none =>
    simp only [hits, Bool.false_eq_true, ↓reduceIte, sum_const_zero]
    exact le_trans (by positivity) ha
  | some σ =>
    simp only [hits, uniform, decide_eq_true_eq]
    rw [Equiv.sum_comp σ (fun w => if w ∈ A then (Fintype.card W : ℝ)⁻¹ else 0),
      ← sum_filter]
    simpa [nsmul_eq_mul, div_eq_mul_inv] using ha

lemma profileExists (A : Finset W) (hr : 0 < r) (hr' : r < 1)
    (ha : (A.card : ℝ) / Fintype.card W = r) :
    ∃ x : Profile W, ∀ i, signAt A i = c r + s r * x.x i := by
  have hn : (Fintype.card W : ℝ) ≠ 0 := by positivity
  have hs := (sPos hr hr').ne'
  have hcard := (div_eq_iff hn).mp ha
  have hsum : ∑ i, signAt A i = (Fintype.card W : ℝ) * c r := by
    have h (i) : signAt A i = 1 - 2*(if i ∈ A then (1:ℝ) else 0) := by
      unfold signAt
      split <;> norm_num
    simp_rw [h, sum_sub_distrib, ← mul_sum, sum_boole]
    simp [c, hcard]
    ring
  let x i := (signAt A i - c r) / s r
  have hz : ∑ i, x i = 0 := by
    unfold x
    rw [← sum_div, sum_sub_distrib, hsum]
    simp [nsmul_eq_mul]
  have eq (i) : signAt A i = c r + s r * x i := by
    unfold x
    rw [mul_div_cancel₀ _ hs]
    ring
  have hsq (i) : x i * x i = 1 - (2*c r/s r) * x i := by
    have h : signAt A i ^ 2 = 1 := by unfold signAt; split <;> norm_num
    rw [eq] at h
    field_simp
    apply mul_left_cancel₀ hs
    nlinarith [cs ⟨hr.le,hr'.le⟩]
  refine ⟨⟨x,hz,?_⟩, eq⟩
  simp_rw [hsq, sum_sub_distrib, ← mul_sum, hz]
  simp

omit [Nonempty W] in
lemma diagAxis (A : Finset W) (x : Profile W)
    (he : ∀ i, signAt A i = c r + s r * x.x i) (w : W) :
    diagonal (hits A w) (axis W) = c r • axis W + s r • orbit x.x w := by
  apply PiLp.ext
  intro i
  cases i with
  | none => simp [diagAt, hits, axis, vector, orbit]
  | some σ =>
    have e := he (σ w)
    have h : (if σ w ∈ A then -((amp W : ℝ) : ℂ) else (amp W : ℂ)) =
        (signAt A (σ w) : ℂ) * (amp W : ℂ) := by
      unfold signAt
      split <;> simp
    simp only [diagAt, hits, axis, vector, orbit, PiLp.toLp_apply, PiLp.smul_apply,
      PiLp.add_apply, mul_one, decide_eq_true_eq, Complex.real_smul, h, e]
    push_cast
    ring

omit [Nonempty W] in
lemma diagExtra (A : Finset W) (w : W) : diagonal (hits A w) (extra W) = extra W := by
  apply PiLp.ext
  intro i
  cases i <;> simp [diagAt, hits, extra]

lemma reflectSlot (A : Finset W) (hr : 0 < r) (hr' : r < 1)
    (ha : (A.card : ℝ) / Fintype.card W = r)
    (y : Profile W) (a ε : ℝ) (hε : ε^2 = 1) :
    ∃ B : Slot (uniform W) r (H W), ∀ w, Function.Involutive (B.act w) ∧
      B.act w (ray (axis W) (extra W) a) =
        c r • ray (axis W) (extra W) a + s r • (ε • orbit y.x w) ∧
      B.act w (normal (axis W) (extra W) a) = normal (axis W) (extra W) a := by
  obtain ⟨x, hx⟩ := profileExists A hr hr' ha
  obtain ⟨U, hu, hv, hw⟩ := frame x y a ε hε
  refine ⟨rotatedSlot _ _ (hits A) (hitBound A ha.le) U, fun w => ?_⟩
  let B := diagonal (hits A w)
  change Function.Involutive (fun z => U (B (U.symm z))) ∧
    U (B (U.symm _)) = _ ∧ U (B (U.symm _)) = _
  refine ⟨fun z => ?_, ?_, ?_⟩
  · dsimp only
    rw [U.symm_apply_apply, show B (B (U.symm z)) = U.symm z from maskTwice _ _, U.apply_symm_apply]
  · unfold B
    rw [← hu, U.symm_apply_apply, diagAxis A x hx, map_add, mapR, mapR, hw]
  · unfold B
    rw [← hv, U.symm_apply_apply, diagExtra]

end Profiles

/-! ## Rotation in the same moving plane for each label -/

section Motion

variable {r t L : ℝ}

lemma costSin (hr : Range r) (ht : Arc t) (hb : Balanced L r t) :
    sin (cost r t) = s r * cos t * √(1 + L^2) := by
  have e : 1-(√(1-r)*cos t)^2 = r * (1+L^2) := by
    have k := congrArg (fun a : ℝ => a^2) hb
    dsimp only at k
    rw [mul_pow, mul_pow, sq_sqrt hr.1, sq_sqrt (by linarith [hr.2] : 0 ≤ 1-r)] at k
    rw [mul_pow, sq_sqrt (by linarith [hr.2] : 0 ≤ 1-r)]
    nlinarith [congrArg (fun a => (1-r)*a) (sin_sq_add_cos_sq t)]
  have h := costArg hr ht
  unfold cost s
  rw [sin_two_mul, sin_arccos, e, sqrt_mul hr.1, cos_arccos (by linarith [h.1]) h.2]
  ring

lemma transverse (hr : Range r) (hb : Balanced L r t) :
    s r * L = (1+c r)*sin t := by
  unfold s c
  unfold Balanced at hb
  linear_combination -2 * √(1-r) * hb + 2 * sin t * sq_sqrt (by linarith [hr.2] : 0 ≤ 1-r)

lemma parallelCoeff (hr : Range r) (ht : Arc t) :
    cos (cost r t) = c r * cos t ^ 2 - sin t ^ 2 := by
  rw [costCos hr ht, cos_two_mul]
  unfold c
  nlinarith [sin_sq_add_cos_sq t]

section
variable {E : Type} [NormedAddCommGroup E] [InnerProductSpace ℂ E]

def side (e f g : E) (L a ε : ℝ) :=
  -(√(1+L^2))⁻¹ • (L • normal e f a + ε • g)

def track (e f g : E) (L a ε d : ℝ) :=
  cos d • ray e f a + sin d • side e f g L a ε

lemma rayPlus (e f : E) (a t : ℝ) :
    ray e f (a+t) = cos t • ray e f a - sin t • normal e f a := by
  unfold ray normal
  rw [cos_add, sin_add]
  module

lemma rayMinus (e f : E) (a t : ℝ) :
    ray e f (a-t) = cos t • ray e f a + sin t • normal e f a := by
  unfold ray normal
  rw [cos_sub, sin_sub]
  module

lemma normalPlus (e f : E) (a t : ℝ) :
    normal e f (a+t) = sin t • ray e f a + cos t • normal e f a := by
  unfold ray normal
  rw [cos_add, sin_add]
  module

lemma normalMinus (e f : E) (a t : ℝ) :
    normal e f (a-t) = -(sin t) • ray e f a + cos t • normal e f a := by
  unfold ray normal
  rw [cos_sub, sin_sub]
  module

lemma sideScale (e f g : E) (a ε : ℝ) (hr : Range r) (ht : Arc t) (hb : Balanced L r t) :
    sin (cost r t) • side e f g L a ε =
      -((1+c r)*cos t*sin t) • normal e f a - (s r*cos t) • (ε • g) := by
  unfold side
  rw [costSin hr ht hb, ← mul_smul, mul_neg, mul_inv_cancel_right₀ (by positivity),
    show (1+c r)*cos t*sin t = s r * L * cos t by rw [transverse hr hb]; ring]
  module

lemma rotatePair (B : E ≃ₗᵢ[ℂ] E) (x y u v : E) (d : ℝ) (hi : Function.Involutive B)
    (hp : 0 < sin d)
    (hx : B x = cos d • y + sin d • v)
    (hy : B y = cos d • x - sin d • u) :
    B u = -(sin d) • y + cos d • v := by
  have h := congrArg B hy
  rw [hi, map_sub, mapR, mapR, hx] at h
  apply smul_right_injective E hp.ne'
  change sin d • B u = sin d • (-(sin d) • y + cos d • v)
  rw [eq_sub_iff_add_eq.mpr ((add_comm _ _).trans (eq_sub_iff_add_eq.mp h))]
  match_scalars <;> nlinarith [sin_sq_add_cos_sq d]

lemma advance (B : E ≃ₗᵢ[ℂ] E) (e f g : E) (a ε d : ℝ)
    (hr : Range r) (ht : Arc t) (hb : Balanced L r t) (hp : 0 < sin (cost r t))
    (hi : Function.Involutive B)
    (hm : B (ray e f a) = c r • ray e f a + s r • (ε • g))
    (hn : B (normal e f a) = normal e f a) :
    B (track e f g L (a+t) ε d) = track e f g L (a-t) (-ε) (d+cost r t) := by
  have hx : B (ray e f (a+t)) =
      cos (cost r t) • ray e f (a-t) + sin (cost r t) • side e f g L (a-t) (-ε) := by
    rw [rayPlus, map_sub, mapR, mapR, hm, hn, sideScale _ _ _ _ _ hr ht hb,
      rayMinus, normalMinus, parallelCoeff hr ht]
    match_scalars <;> first | ring1 | linear_combination -c r * cos t * sin_sq_add_cos_sq t |
      linear_combination sin t * sin_sq_add_cos_sq t
  have hy : B (ray e f (a-t)) =
      cos (cost r t) • ray e f (a+t) - sin (cost r t) • side e f g L (a+t) ε := by
    rw [rayMinus, map_add, mapR, mapR, hm, hn, sideScale _ _ _ _ _ hr ht hb,
      rayPlus, normalPlus, parallelCoeff hr ht]
    match_scalars <;> first | ring1 | linear_combination -c r * cos t * sin_sq_add_cos_sq t |
      linear_combination -sin t * sin_sq_add_cos_sq t
  unfold track
  rw [map_add, mapR, mapR, hx, rotatePair B _ _ _ _ _ hi hp hx hy, cos_add, sin_add]
  module
end

end Motion

/-! ## A finite experiment for all slots together -/

section Construct

section
variable {W E : Type} [Fintype W] [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    {q : ℕ} {μ : Law W}

def idle (μ : Law W) (E : Type) [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    {r : ℝ} (hr : 0 ≤ r) : Slot μ r E where
  act _ := LinearIsometryEquiv.refl ℂ E
  K := Unit
  piece _ := LinearMap.id
  decompose x := by simp
  orth i j h := (h (Subsingleton.elim i j)).elim
  preserves _ _ _ := rfl
  change _ _ := false
  fixes _ _ _ _ := rfl
  budget _ := by simpa

lemma idleSteps {r : Fin q → ℝ} (hr : ∀ i, 0 ≤ r i) (x : W → E) : Steps μ r x x := by
  induction q with
  | zero => exact rfl
  | succ n ih =>
    rw [Steps]
    exact ⟨idle μ E (hr 0), ih (r := fun i => r i.succ) (fun i => hr i.succ)⟩

lemma enlarge {r u : Fin q → ℝ} (h : r ≤ u) {x z : W → E} (hs : Steps μ r x z) :
    Steps μ u x z := by
  induction q generalizing x with
  | zero => exact hs
  | succ n ih =>
    rw [Steps] at hs ⊢
    obtain ⟨B, hb⟩ := hs
    exact ⟨{ B with budget := fun i => (B.budget i).trans (h 0) },
      ih (fun i => h i.succ) hb⟩

lemma outcomesMono {r u : Fin q → ℝ} (h : r ≤ u) (p : ℝ) : outcomes p r ⊆ outcomes p u := by
  rintro a ⟨W,fw,μ,E,ng,ip,fd,v,M,z,hv,hp,hs,ha⟩
  exact ⟨W,fw,μ,E,ng,ip,fd,v,M,z,hv,hp,enlarge h hs,ha⟩
end

variable {W : Type} [Fintype W] [DecidableEq W] {q : ℕ} {θ : ℝ}

def test (W : Type) [Fintype W] [DecidableEq W] :=
  (Submodule.span ℂ {axis W})ᗮ

lemma axisNorm : ‖axis W‖ = 1 := by
  rw [norm_eq_sqrt_re_inner (𝕜 := ℂ), axisUnit]
  simp

lemma initialNorm (a : ℝ) : ‖ray (axis W) (extra W) a‖ = 1 := by
  have h : (cos a : ℂ)^2 + (sin a : ℂ)^2 = 1 := by exact_mod_cast cos_sq_add_sin_sq a
  rw [norm_eq_sqrt_re_inner (𝕜 := ℂ)]
  simp only [ray, inner_add_left, inner_add_right, ipL, ipR, axisUnit, extraUnit,
    axisExtra, extraAxis, mul_zero, add_zero, zero_add, mul_one, ← sq, h]
  simp

lemma score {E : Type} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    [FiniteDimensional ℂ E] {e x : E} (hu : ‖e‖ = 1) (hx : ‖x‖ = 1)
    {a : ℝ} (he : ⟪e,x⟫_ℂ = ↑(cos a)) :
    ‖(Submodule.span ℂ {e})ᗮ.starProjection x‖^2 = sin a ^ 2 := by
  have h := normSplit (Submodule.span ℂ {e}) x
  rw [Submodule.starProjection_orthogonal_val, sin_sq]
  have k : ‖(Submodule.span ℂ {e}).starProjection x‖^2 = cos a ^ 2 := by
    rw [Submodule.starProjection_singleton, he, hu, one_pow, RCLike.ofReal_one,
      div_one, norm_smul, hu, mul_one, Complex.norm_real, Real.norm_eq_abs, sq_abs]
  rw [hx, k] at h
  linarith

lemma initialScore (a : ℝ) :
    ‖(test W).starProjection (ray (axis W) (extra W) a)‖^2 = sin a ^ 2 := by
  apply score axisNorm (initialNorm a)
  simp [ray, inner_add_right, ipR, axisUnit, axisExtra]

lemma baseline (θ : ℝ) {r : Fin q → ℝ} (hr : ∀ i, Range (r i)) :
    sin θ ^ 2 ∈ outcomes (sin θ ^ 2) r := by
  let v := ray (axis Unit) (extra Unit) θ
  refine ⟨Unit, inferInstance, uniform Unit, H Unit, inferInstance, inferInstance, inferInstance,
    v, test Unit, fun _ => v, initialNorm θ, initialScore θ,
    idleSteps (fun i => (hr i).1) _, ?_⟩
  rw [avgConst]
  exact initialScore θ

variable [Nonempty W]

lemma follow (y : Profile W) (L : ℝ) {r t : Fin q → ℝ}
    (hr : ∀ i, 0 ≤ r i ∧ r i < 1)
    (hA : ∀ i, ∃ A : Finset W, (A.card : ℝ) / Fintype.card W = r i)
    (ht : ∀ i, 0 ≤ t i ∧ t i < π/2) (hb : ∀ i, Balanced L (r i) (t i))
    (a d ε : ℝ) (hε : ε^2 = 1) :
    ∃ δ : ℝ, Steps (uniform W) r
      (fun w => track (axis W) (extra W) (orbit y.x w) L a ε d)
      (fun w => track (axis W) (extra W) (orbit y.x w) L (a-2*∑ i, t i) δ (d+total r t)) := by
  induction q generalizing a d ε with
  | zero =>
    refine ⟨ε, ?_⟩
    simp [Steps, total]
  | succ n ih =>
    let u : Fin n → ℝ := fun i => r i.succ
    let v : Fin n → ℝ := fun i => t i.succ
    have recStep := ih (r := u) (t := v) (fun i => hr i.succ) (fun i => hA i.succ)
      (fun i => ht i.succ) (fun i => hb i.succ)
    rw [Fin.sum_univ_succ, show total r t = cost (r 0) (t 0) + total u v from
        Fin.sum_univ_succ _, ← add_assoc,
        show a - 2 * (t 0 + ∑ i : Fin n, t i.succ) = a-2*t 0 - 2*∑ i, v i by unfold v; ring]
    rcases (hr 0).1.eq_or_lt with h | h
    · have h0 := hb 0
      unfold Balanced at h0
      rw [← h] at h0
      simp at h0
      have ht0 := (sin_eq_zero_iff_of_lt_of_lt (by linarith [(ht 0).1, pi_pos] : -π < t 0)
        (by linarith [(ht 0).2, pi_pos])).mp h0
      rw [ht0, mul_zero, sub_zero, ← h, costZero ⟨le_rfl, by linarith [pi_pos]⟩,
        mul_zero, add_zero]
      obtain ⟨δ, hs⟩ := recStep a d ε hε
      refine ⟨δ, ?_⟩
      rw [Steps]
      exact ⟨idle _ _ (hr 0).1, hs⟩
    · obtain ⟨A, ha⟩ := hA 0
      obtain ⟨B, hB⟩ := reflectSlot A h (hr 0).2 ha y (a-t 0) ε hε
      have hr0 : Range (r 0) := ⟨h.le, (hr 0).2.le⟩
      have ht0 : Arc (t 0) := ⟨(ht 0).1, (ht 0).2.le⟩
      have hp : 0 < sin (cost (r 0) (t 0)) := by
        rw [costSin hr0 ht0 (hb 0)]
        have hc := cos_pos_of_mem_Ioo (x := t 0) ⟨by linarith [ht0.1, pi_pos], (ht 0).2⟩
        have hp' := sPos h (hr 0).2
        positivity
      have e (w : W) := advance (B.act w) (axis W) (extra W) (orbit y.x w)
        (a-t 0) ε d hr0 ht0 (hb 0) hp (hB w).1 (hB w).2.1 (hB w).2.2
      simp only [sub_add_cancel, show a-t 0-t 0=a-2*t 0 by ring] at e
      obtain ⟨δ, hs⟩ := recStep (a-2*t 0) (d+cost (r 0) (t 0)) (-ε) (by simpa using hε)
      refine ⟨δ, ?_⟩
      rw [Steps]
      exact ⟨B, by simp only [e]; exact hs⟩

/-- A common real failure amplitude on every branch -/
def Overlap (θ d : ℝ) (r : Fin q → ℝ) : Prop :=
  ∃ (W : Type) (_ : Fintype W) (μ : Law W)
    (E : Type) (_ : NormedAddCommGroup E) (_ : InnerProductSpace ℂ E)
    (_ : FiniteDimensional ℂ E) (e v : E) (z : W → E),
    ‖e‖ = 1 ∧ ‖v‖ = 1 ∧ ⟪e,v⟫_ℂ = ↑(cos θ) ∧ Steps μ r (fun _ => v) z ∧
      ∀ w, ⟪e,z w⟫_ℂ = ↑(cos d)

lemma fromOverlap {r : Fin q → ℝ} {d : ℝ} (h : Overlap θ d r) :
    sin d ^ 2 ∈ outcomes (sin θ ^ 2) r := by
  obtain ⟨W,fw,μ,E,ng,ip,fd,e,v,z,hu,hv,hi,hs,hf⟩ := h
  refine ⟨W,fw,μ,E,ng,ip,fd,v,(Submodule.span ℂ {e})ᗮ,z,hv,score hu hv hi,hs,?_⟩
  have hz := stepsNorm hs (fun _ => hv)
  simp_rw [fun w => score hu (hz w) (hf w), avgConst]

lemma realized (hq : 0 < q) (hθ : Arc θ) {r : Fin q → ℝ}
    (hr : ∀ i, 0 ≤ r i ∧ r i < 1)
    (hA : ∀ i, ∃ A : Finset W, (A.card : ℝ) / Fintype.card W = r i) :
    Overlap θ (length θ r) r := by
  by_cases h : ∃ j, 0 < r j
  · obtain ⟨L, _, t, ht, hb⟩ := existsBalanced hθ hr h
    obtain ⟨j, hj⟩ := h
    obtain ⟨A, hA'⟩ := hA j
    obtain ⟨y, _⟩ := profileExists A hj (hr j).2 hA'
    have ht' (i) : 0 ≤ t i ∧ t i < π/2 := by
      have e := single_le_sum (s := univ) (f := t) (fun k _ => ht.1 k) (mem_univ i)
      exact ⟨ht.1 i, by linarith [ht.2,hθ.2,pi_pos]⟩
    obtain ⟨δ, hs⟩ := follow y L hr hA ht' hb θ 0 1 (by norm_num)
    have he := optimal hq hθ (fun i => ⟨(hr i).1,(hr i).2.le⟩) ht hb
    simp only [show θ-2*∑ i, t i = 0 by rw [ht.2]; ring, zero_add, ← he,
      show ∀ g : H W, track (axis W) (extra W) g L θ 1 0 = ray (axis W) (extra W) θ by
        intro g; simp [track]] at hs
    refine ⟨W, inferInstance, uniform W, H W, inferInstance, inferInstance, inferInstance,
      axis W, ray (axis W) (extra W) θ, _, axisNorm, initialNorm θ, ?_, hs, fun w => ?_⟩
    · simp [ray, inner_add_right, ipR, axisUnit, axisExtra]
    simp [track, ray, side, normal, inner_add_right, ipR,
      axisUnit, axisExtra, axisOrbit]
  · have he : r = 0 := by
      funext i
      exact le_antisymm (le_of_not_gt fun hi => h ⟨i,hi⟩) (hr i).1
    subst r
    rw [lengthZero hq hθ]
    refine ⟨W, inferInstance, uniform W, H W, inferInstance, inferInstance, inferInstance,
      axis W, ray (axis W) (extra W) θ, fun _ => ray (axis W) (extra W) θ,
      axisNorm, initialNorm θ, ?_, idleSteps (fun _ => le_rfl) _, fun _ => ?_⟩ <;>
      simp [ray, inner_add_right, ipR, axisUnit, axisExtra]

/-- Common denominator certificate for finite lists of rational limits -/
def Grid (r : Fin q → ℝ) := ∃ n : ℕ, 0 < n ∧ ∀ i, ∃ m : ℕ, (m : ℝ)/n = r i

theorem gridOverlap (hq : 0 < q) (hθ : Arc θ) {r : Fin q → ℝ}
    (hr : ∀ i, 0 ≤ r i ∧ r i < 1) (hg : Grid r) :
    Overlap θ (length θ r) r := by
  obtain ⟨n,hn,hg⟩ := hg
  haveI : NeZero n := ⟨hn.ne'⟩
  apply realized (W := Fin n) hq hθ hr
  intro i
  obtain ⟨m, hm⟩ := hg i
  have le : m ≤ (univ : Finset (Fin n)).card := by
    rw [card_univ, Fintype.card_fin]
    have h := (div_lt_iff₀ (by positivity : (0:ℝ) < n)).mp (hm.trans_lt (hr i).2)
    rw [one_mul] at h
    exact_mod_cast h.le
  obtain ⟨A, _, ha⟩ := exists_subset_card_eq le
  exact ⟨A, by rw [ha, Fintype.card_fin, hm]⟩

theorem gridRealized (hq : 0 < q) (hθ : Arc θ) {r : Fin q → ℝ}
    (hr : ∀ i, 0 ≤ r i ∧ r i < 1) (hg : Grid r) :
    sin (length θ r) ^ 2 ∈ outcomes (sin θ ^ 2) r := by
  exact fromOverlap (gridOverlap hq hθ hr hg)

end Construct

/-! ## Limits from below and clipping at a right angle -/

section Sharp

open Filter Topology
variable {q : ℕ} {θ p : ℝ} {r : Fin q → ℝ}

/-- All slots use the same denominator and stay strictly below one -/
def approx (r : Fin q → ℝ) (n : ℕ) (i : Fin q) : ℝ :=
  (⌊(n:ℝ)*r i⌋₊ : ℝ) / (n+1 : ℝ)

lemma approxRange (hr : ∀ i, Range (r i)) (n : ℕ) (i : Fin q) :
    0 ≤ approx r n i ∧ approx r n i < 1 ∧ approx r n i ≤ r i := by
  unfold approx
  have h := Nat.floor_le (mul_nonneg (Nat.cast_nonneg n) (hr i).1)
  have hn : (0:ℝ) < n + 1 := by positivity
  rw [div_lt_iff₀ hn, div_le_iff₀ hn]
  exact ⟨by positivity, by nlinarith [(hr i).2, Nat.cast_nonneg (α := ℝ) n],
    by linarith [(hr i).1]⟩

lemma approxLimit (hr : ∀ i, Range (r i)) : Tendsto (approx r) atTop (𝓝 r) := by
  apply tendsto_pi_nhds.mpr
  intro i
  have h : Tendsto (fun n : ℕ => r i - 2 * (1 / ((n : ℝ)+1))) atTop (𝓝 (r i)) := by
    simpa using (tendsto_const_nhds (x := r i)).sub
      (tendsto_const_nhds.mul tendsto_one_div_add_atTop_nhds_zero_nat (a := (2:ℝ)))
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le h tendsto_const_nhds ?_
    (fun n => (approxRange hr n i).2.2)
  intro n
  change r i - 2 * (1 / ((n : ℝ)+1)) ≤ (⌊(n:ℝ)*r i⌋₊ : ℝ) / (n+1 : ℝ)
  field_simp
  linarith [Nat.lt_floor_add_one (r i*(n:ℝ)), (hr i).2]

lemma approxGrid (r : Fin q → ℝ) (n : ℕ) : Grid (approx r n) :=
  ⟨n+1, Nat.succ_pos _, fun i => ⟨⌊(n:ℝ)*r i⌋₊, by simp [approx]⟩⟩

lemma cutoff (hq : 0 < q) (hθ : Arc θ) (hr : ∀ i, Range (r i)) :
    ∃ u ≤ r, (∀ i, Range (u i)) ∧ length θ u = min (length θ r) (π/2) := by
  rcases le_total (length θ r) (π/2) with h | h
  · exact ⟨r, le_rfl, hr, (min_eq_left h).symm⟩
  let f (x : ℝ) := length θ (fun i => x*r i)
  have hf : Continuous f := (continuousLength θ).comp
    (show Continuous (fun x : ℝ => fun i => x*r i) by fun_prop)
  have h0 : f 0 = θ := by simpa [f, Pi.zero_def] using lengthZero hq hθ
  have h1 : f 1 = length θ r := by simp [f]
  obtain ⟨x, hx, he⟩ := intermediate_value_Icc zero_le_one hf.continuousOn
    (show π/2 ∈ Set.Icc _ _ from ⟨h0.trans_le hθ.2, h.trans_eq h1.symm⟩)
  have hu (i) := mul_le_of_le_one_left (hr i).1 hx.2
  exact ⟨_, hu, fun i => ⟨mul_nonneg hx.1 (hr i).1, (hu i).trans (hr i).2⟩,
    he.trans (min_eq_right h).symm⟩

theorem sharpAngle (hq : 0 < q) (hθ : Arc θ) (hr : ∀ i, Range (r i)) :
    IsLUB (outcomes (sin θ ^ 2) r) (value θ r) := by
  refine ⟨fun _ ha => upper hq hθ hr ha, ?_⟩
  intro b hb
  obtain ⟨u, hu, hU, he⟩ := cutoff hq hθ hr
  unfold value
  rw [← he]
  have h : Continuous (fun z : Fin q → ℝ => sin (length θ z) ^ 2) :=
    (continuous_sin.comp (continuousLength θ)).pow 2
  apply le_of_tendsto' ((h.tendsto u).comp (approxLimit hU))
  intro n
  have hn := approxRange hU n
  exact hb (outcomesMono (r := approx u n) (fun i => (hn i).2.2.trans (hu i)) _
    (gridRealized hq hθ (fun i => ⟨(hn i).1,(hn i).2.1⟩) (approxGrid u n)))

lemma angleArc (p : ℝ) : Arc (arcsin √p) :=
  ⟨arcsin_nonneg.mpr (sqrt_nonneg _), arcsin_le_pi_div_two _⟩

lemma recover (hp : Range p) : sin (arcsin √p)^2 = p := by
  have h : √p ≤ 1 := by simpa using sqrt_le_sqrt hp.2
  rw [sin_arcsin (by linarith [sqrt_nonneg p]) h, sq_sqrt hp.1]

/-- Sharp finite comparison, including the existence of a minimizing split -/
theorem sharp (hq : 0 < q) (hp : Range p) (hr : ∀ i, Range (r i)) :
    IsLUB (outcomes p r) (value (arcsin √p) r) ∧
    ∃ t ∈ splits (arcsin √p) q, length (arcsin √p) r = total r t ∧
      ∀ u ∈ splits (arcsin √p) q, total r t ≤ total r u := by
  have h := sharpAngle hq (angleArc p) hr
  rw [recover hp] at h
  exact ⟨h, leastLength hq (angleArc p) r⟩

lemma oneLimit (hq : 0 < q) (hθ : Arc θ) (i : Fin q) (hi : r i = 1) :
    π ≤ length θ r := by
  obtain ⟨t,_,he,_⟩ := leastLength hq hθ r
  rw [he]
  have h := single_le_sum (s := univ) (f := fun j => cost (r j) (t j))
    (fun _ _ => costNonneg _ _) (mem_univ i)
  change cost (r i) (t i) ≤ total r t at h
  simp [hi, cost] at h
  linarith

theorem attainedGrid (hq : 0 < q) (hp : Range p) (hr : ∀ i, Range (r i))
    (hg : Grid r) (h : length (arcsin √p) r ≤ π/2) :
    value (arcsin √p) r ∈ outcomes p r := by
  have hi (i) : 0 ≤ r i ∧ r i < 1 := by
    refine ⟨(hr i).1, lt_of_le_of_ne (hr i).2 (fun he => ?_)⟩
    linarith [oneLimit hq (angleArc p) i he, pi_pos]
  have e := gridRealized hq (angleArc p) hi hg
  rwa [recover hp, ← min_eq_left h] at e

theorem zeroLimits (hq : 0 < q) (hp : Range p) :
    IsGreatest (outcomes p (0 : Fin q → ℝ)) p := by
  have e := (sharp hq hp (r := (0 : Fin q → ℝ)) (fun _ => ⟨le_rfl,zero_le_one⟩)).1
  unfold value at e
  rw [lengthZero hq (angleArc p), min_eq_left (angleArc p).2, recover hp] at e
  have h := baseline (arcsin √p) (r := (0 : Fin q → ℝ)) (fun _ => ⟨le_rfl,zero_le_one⟩)
  rw [recover hp] at h
  exact ⟨h, e.1⟩

theorem perfect (hq : 0 < q) (hr : ∀ i, Range (r i)) :
    IsGreatest (outcomes 1 r) 1 := by
  have ha : Arc (π/2) := ⟨by linarith [pi_pos],le_rfl⟩
  have e := sharpAngle hq ha hr
  have h := baseline (π/2) hr
  simp only [value, min_eq_right (lengthLower hq ha hr), sin_pi_div_two, one_pow] at h e
  exact ⟨h,e.1⟩

theorem zeroReference (hq : 0 < q) (hr : ∀ i, Range (r i)) :
    IsLUB (outcomes 0 r) (sin (min (∑ i, 2*arccos (√(1-r i))) (π/2)) ^ 2) := by
  have hθ : Arc 0 := ⟨le_rfl, by linarith [pi_pos]⟩
  have h := sharpAngle hq hθ hr
  obtain ⟨t,ht,he,_⟩ := leastLength hq hθ r
  have hz (i) : t i = 0 := by
    have h' := single_le_sum (s := univ) (f := t) (fun j _ => ht.1 j) (mem_univ i)
    linarith [ht.1 i, ht.2]
  simpa [value, he, total, cost, hz] using h

end Sharp

/-! ## Permutation invariance and the extremum at fixed sum -/

section Fixed

variable {q : ℕ} {θ p m t : ℝ} {r : Fin q → ℝ}

theorem supremum (hq : 0 < q) (hp : Range p) (hr : ∀ i, Range (r i)) :
    sSup (outcomes p r) = value (arcsin √p) r := by
  have h := baseline (arcsin √p) hr
  rw [recover hp] at h
  exact (sharp hq hp hr).1.csSup_eq ⟨_, h⟩

lemma permLength (hq : 0 < q) (hθ : Arc θ) (r : Fin q → ℝ) (σ : Equiv.Perm (Fin q)) :
    length θ (r ∘ σ) = length θ r := by
  have h (u : Fin q → ℝ) (τ : Equiv.Perm (Fin q)) : length θ (u ∘ τ) ≤ length θ u := by
    obtain ⟨x,hx,he,_⟩ := leastLength hq hθ u
    obtain ⟨y,_,he',hm⟩ := leastLength hq hθ (u ∘ τ)
    rw [he,he']
    have ht : x ∘ τ ∈ splits θ q := ⟨fun i => hx.1 _, (Equiv.sum_comp τ x).trans hx.2⟩
    exact (hm _ ht).trans_eq (Equiv.sum_comp τ (fun i => cost (u i) (x i)))
  exact le_antisymm (h r σ) (by simpa [Function.comp_def] using h (r ∘ σ) σ.symm)

theorem permutation (hq : 0 < q) (hp : Range p) (hr : ∀ i, Range (r i))
    (σ : Equiv.Perm (Fin q)) : sSup (outcomes p (r ∘ σ)) = sSup (outcomes p r) := by
  rw [supremum hq hp (r := r ∘ σ) (fun i => hr _), supremum hq hp hr, value, value,
    permLength hq (angleArc p)]

lemma uniformLength (hq : 0 < q) (hθ : Arc θ) (hm : Range m) :
    length θ (fun _ : Fin q => m) = q * cost m (θ/2/q) := by
  rcases hm.1.eq_or_lt with h | h
  · subst m
    change length θ (0 : Fin q → ℝ) = _
    haveI : NeZero q := ⟨hq.ne'⟩
    have hb : Arc (θ/2/q) := splitBound hθ (equalSplit hq hθ) 0
    rw [lengthZero hq hθ, costZero hb]
    field_simp
  · have hb (i : Fin q) : Balanced (√(1-m)*sin (θ/2/q)/√m) m (θ/2/q) :=
      (div_mul_cancel₀ _ (by positivity : √m ≠ 0)).symm
    rw [optimal hq hθ (u := fun _ => m) (fun _ => hm) (equalSplit hq hθ) hb]
    simp [total,nsmul_eq_mul]

theorem uniformFormula (hq : 0 < q) (hp : Range p) (hm : Range m) :
    sSup (outcomes p (fun _ : Fin q => m)) =
    sin (min (q * arccos ((1-m)*cos (arcsin √p / q)-m)) (π/2)) ^ 2 := by
  haveI : NeZero q := ⟨hq.ne'⟩
  have ht : Arc (arcsin √p/2/q) := splitBound (angleArc p) (equalSplit hq (angleArc p)) 0
  have eq := arccos_cos (costNonneg _ _) (costLePi hm ht)
  rw [costCos hm ht, show 2*(arcsin √p/2/q) = arcsin √p/q by ring] at eq
  rw [supremum hq hp (r := fun _ : Fin q => m) (fun _ => hm), value,
    uniformLength hq (angleArc p) hm, eq]

lemma costArcOfSmall (hq : (2:ℝ) ≤ q) (ht : Arc t) (hm : Range m)
    (h : q * cost m t < π/2) {u : ℝ} (hu : Range u) (hle : u ≤ q*m) :
    Arc (cost u t) := by
  let δ := cost m t
  have hd : 0 ≤ δ := costNonneg _ _
  have he : (q:ℝ)*δ < 2 := by unfold δ; linarith [pi_lt_four]
  have hd1 : δ ≤ 1 := by nlinarith
  have hsq : (q:ℝ)*δ^2 ≤ 2 := by nlinarith [mul_le_mul_of_nonneg_left hd1 (show 0 ≤ (q:ℝ)*δ by positivity)]
  have hc : (q:ℝ)*(1-cos δ) ≤ 1 := by
    nlinarith [mul_le_mul_of_nonneg_left (one_sub_sq_div_two_le_cos (x := δ))
      (Nat.cast_nonneg (α := ℝ) q)]
  have k : 0 ≤ cos (cost u t) := by
    unfold δ at hc
    rw [costCos hm ht] at hc
    rw [costCos hu ht]
    nlinarith [mul_nonneg (sub_nonneg.mpr hle) (show 0 ≤ 1+cos (2*t) by
      linarith [neg_one_le_cos (2*t)]), mul_nonneg (by linarith : (0:ℝ) ≤ q-1)
        (sub_nonneg.mpr (cos_le_one (2*t)))]
  have hz := costNonneg u t
  exact ⟨hz, by simpa [arccos_cos hz (costLePi hu ht)] using arccos_le_pi_div_two.mpr k⟩

lemma cosSupport {a b : ℝ} (ha : Arc a) (hb : Arc b) :
    sin a * (b-a) ≤ cos a - cos b := by
  have h := tangent (f := -cos) (g := sin) continuous_cos.neg
    (fun x _ => by simpa using (hasDerivAt_cos x).neg)
    (fun x hx y hy h => sinMono hx.1 hy.2 h) ha hb
  simpa [sub_eq_add_neg, add_comm] using h

lemma splitSum (hq : (2:ℝ) ≤ q) (ht : Arc t) (hm : Range m)
    (hr : ∀ i, Range (r i)) (hs : ∑ i, r i = q*m) (h : q * cost m t < π/2) :
    (∑ i, cost (r i) t) ≤ q * cost m t := by
  have ha : Arc (cost m t) := ⟨costNonneg _ _, by
    nlinarith [costNonneg m t, pi_pos]⟩
  have hb i : Arc (cost (r i) t) :=
    costArcOfSmall hq ht hm h (hr i)
      ((single_le_sum (s := univ) (f := r) (fun j _ => (hr j).1) (mem_univ i)).trans_eq hs)
  by_cases hz : cost m t = 0
  · have hm0 : m = 0 := by
      have e := costCos hm ht
      rw [hz,cos_zero] at e
      nlinarith [hm.1, mul_le_of_le_one_right (sub_nonneg.mpr hm.2) (cos_le_one (2*t))]
    have eq (i) : r i = m := by
      have h' := single_le_sum (s := univ) (f := r) (fun j _ => (hr j).1) (mem_univ i)
      rw [hs, hm0, mul_zero] at h'
      exact (le_antisymm h' (hr i).1).trans hm0.symm
    simp [eq, nsmul_eq_mul]
  have hp := sin_pos_of_pos_of_lt_pi (lt_of_le_of_ne ha.1 (Ne.symm hz))
    (by linarith [ha.2, pi_pos])
  have e (i) : sin (cost m t) * (cost (r i) t - cost m t) ≤
      (r i - m) * (1+cos (2*t)) := by
    apply (cosSupport ha (hb i)).trans_eq
    rw [costCos hm ht,costCos (hr i) ht]
    ring
  have v := sum_le_sum (s := univ) fun i _ => e i
  rw [← mul_sum, ← sum_mul, sum_sub_distrib, sum_sub_distrib, hs] at v
  simp only [sum_const,card_univ,Fintype.card_fin,nsmul_eq_mul,sub_self,zero_mul] at v
  exact sub_nonpos.mp (nonpos_of_mul_nonpos_right v hp)

/-- Equal limits maximize the supremum for a prescribed total -/
theorem fixedSum (hq : 0 < q) (hp : Range p) (hr : ∀ i, Range (r i))
    (hm : Range m) (hs : ∑ i, r i = q*m) :
    sSup (outcomes p r) ≤ sSup (outcomes p (fun _ : Fin q => m)) := by
  by_cases h1 : q = 1
  · subst q
    simp only [Fin.sum_univ_one, Nat.cast_one, one_mul] at hs
    have h : r = fun _ => m := funext fun i => (congrArg r (Subsingleton.elim i 0)).trans hs
    rw [h]
  have h2 : 2 ≤ q := by omega
  haveI : NeZero q := ⟨hq.ne'⟩
  have ht := angleArc p
  rw [supremum hq hp hr, supremum hq hp (r := fun _ : Fin q => m) (fun _ => hm),
    value, value, uniformLength hq ht hm]
  have hn := ht.1.trans (lengthLower hq ht hr)
  have hn' := min_le_right (length (arcsin √p) r) (π/2)
  have ha : Arc (min (length (arcsin √p) r) (π/2)) :=
    ⟨le_min hn (by linarith [pi_pos]), hn'⟩
  have hb : Arc (min (q * cost m (arcsin √p/2/q)) (π/2)) :=
    ⟨le_min (mul_nonneg (by positivity) (costNonneg _ _)) (by linarith [pi_pos]), min_le_right _ _⟩
  apply (sq_le_sq₀ (arcSin ha) (arcSin hb)).mpr
  apply sinMono ha.1 hb.2
  rcases le_or_gt (π/2) (q * cost m (arcsin √p/2/q)) with h | h
  · exact le_min (hn'.trans h) hn'
  obtain ⟨x, _, he, hmin⟩ := leastLength hq ht r
  have hy := equalSplit hq ht
  have hy' : Arc (arcsin √p/2/q) := splitBound ht hy 0
  exact min_le_min ((he.trans_le (hmin _ hy)).trans
    (splitSum (by exact_mod_cast h2) hy' hm hr hs h)) le_rfl

end Fixed

/-! ## Exact cancellation beyond the cutoff -/

section Saturate

open Filter Topology
variable {W E : Type} [Fintype W] [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    {μ : Law W} {q : ℕ} {r : Fin q → ℝ} {p θ d : ℝ}

abbrev DoubleSpace (E : Type) [NormedAddCommGroup E] := PiLp 2 (fun _ : Bool => E)

/-- Pair each block with an idle copy of itself -/
def padSlot {u : ℝ} (B : Slot μ u E) : Slot μ u (DoubleSpace E) where
  act w := LinearIsometryEquiv.piLpCongrRight 2
    (fun i : Bool => if i then B.act w else LinearIsometryEquiv.refl ℂ E)
  K := B.K
  piece k :=
    { toFun x := WithLp.toLp 2 (fun i => B.piece k (x i))
      map_add' x y := by apply PiLp.ext; intro i; simp
      map_smul' a x := by apply PiLp.ext; intro i; simp }
  decompose x := by
    apply PiLp.ext
    intro j
    change (PiLp.proj 2 (𝕜 := ℂ) (fun _ : Bool => E) j) (∑ k, WithLp.toLp 2 (fun i : Bool => B.piece k (x i))) = x j
    rw [map_sum]
    exact B.decompose (x j)
  orth k l h x y := by
    rw [PiLp.inner_apply]
    exact sum_eq_zero fun i _ => B.orth k l h (x i) (y i)
  preserves w k x := by
    apply PiLp.ext
    intro i
    cases i
    · rfl
    · exact B.preserves w k (x true)
  change := B.change
  fixes k w h x := by
    apply PiLp.ext
    intro i
    cases i
    · rfl
    · exact B.fixes k w h (x true)
  budget := B.budget

def blend (a : ℝ) (v w : E) : DoubleSpace E :=
  WithLp.toLp 2 (fun i : Bool => if i then √a • v else √(1-a) • w)

lemma padSteps {x z : W → E} (h : Steps μ r x z) (a : ℝ) (v : E) :
    Steps μ r (fun w => blend a (x w) v) (fun w => blend a (z w) v) := by
  induction q generalizing x with
  | zero => rw [Steps] at h ⊢; rw [h]
  | succ n ih =>
    rw [Steps] at h ⊢
    obtain ⟨B,hB⟩ := h
    refine ⟨padSlot B, ?_⟩
    have he (w) : (padSlot B).act w (blend a (x w) v) =
        blend a (B.act w (x w)) v := by
      apply PiLp.ext
      intro i
      cases i
      · rfl
      · exact mapR (B.act w) _ _
    simp_rw [he]
    exact ih hB

lemma blendInner {a : ℝ} (ha : Range a) (e x y : E) :
    ⟪blend a e e, blend a x y⟫_ℂ = (a : ℂ)*⟪e,x⟫_ℂ + (1-(a:ℂ))*⟪e,y⟫_ℂ := by
  rw [PiLp.inner_apply, Fintype.sum_bool]
  simp only [blend, PiLp.toLp_apply, ↓reduceIte, Bool.false_eq_true, ipL, ipR,
    ← mul_assoc, ← Complex.ofReal_pow, ← sq, sq_sqrt ha.1, sq_sqrt (sub_nonneg.mpr ha.2),
    Complex.ofReal_sub, Complex.ofReal_one]

lemma blendNorm {a : ℝ} (ha : Range a) {x : E} (hx : ‖x‖ = 1) :
    ‖blend a x x‖ = 1 := by
  rw [norm_eq_sqrt_re_inner (𝕜 := ℂ), blendInner ha, inner_self_eq_norm_sq_to_K, hx,
    RCLike.ofReal_one, one_pow, mul_one, mul_one, add_sub_cancel]
  simp

/-- Opposite signs of the failure amplitudes permit exact cancellation -/
lemma cancelAmplitude (hθ : Arc θ) (hd : cos d < 0) (ho : Overlap θ d r) :
    1 ∈ outcomes (sin θ ^ 2) r := by
  obtain ⟨W,fw,μ,E,ng,ip,fd,e,v,z,hu,hv,hi,hs,hf⟩ := ho
  let a := cos θ / (cos θ - cos d)
  have h := arcCos hθ
  have hp : 0 < cos θ - cos d := by linarith
  have ha : Range a := ⟨div_nonneg h hp.le, (div_le_iff₀ hp).mpr (by linarith)⟩
  have he : a * cos d + (1-a) * cos θ = 0 := by
    have eq : a * (cos θ - cos d) = cos θ := div_mul_cancel₀ _ hp.ne'
    linarith
  have ho' : Overlap θ (π/2) r := by
    refine ⟨W,fw,μ,DoubleSpace E,inferInstance,inferInstance,inferInstance,
      blend a e e,blend a v v,_,blendNorm ha hu,blendNorm ha hv,?_,padSteps hs a v,fun w => ?_⟩
    · rw [blendInner ha,hi]
      ring
    · rw [blendInner ha,hi,hf,cos_pi_div_two]
      exact_mod_cast he
  simpa using fromOverlap ho'

theorem strictSaturation (hq : 0 < q) (hp : Range p) (hr : ∀ i, Range (r i))
    (h : π/2 < length (arcsin √p) r) : IsGreatest (outcomes p r) 1 := by
  have he := (sharp hq hp hr).1
  rw [value, min_eq_right h.le, sin_pi_div_two, one_pow] at he
  refine ⟨?_, he.1⟩
  let θ := arcsin √p
  have hθ := angleArc p
  let f (x : ℝ) := length θ (fun i => x*r i)
  have hf : Continuous f := (continuousLength θ).comp
    (show Continuous (fun x : ℝ => fun i => x*r i) by fun_prop)
  have h0 : f 0 = θ := by simpa [f, Pi.zero_def] using lengthZero hq hθ
  have h1 : f 1 = length (arcsin √p) r := by simp [f,θ]
  obtain ⟨d, hd, hd'⟩ := exists_between (lt_min (h.trans_eq h1.symm)
    (by linarith [pi_pos] : π/2 < π))
  obtain ⟨x,hx,hxd⟩ := intermediate_value_Icc zero_le_one hf.continuousOn
    (show d ∈ Set.Icc _ _ from ⟨(h0.trans_le hθ.2).trans hd.le, (lt_min_iff.mp hd').1.le⟩)
  let u i := x*r i
  have hu : u ≤ r := fun i => mul_le_of_le_one_left (hr i).1 hx.2
  have hU (i) : Range (u i) := ⟨mul_nonneg hx.1 (hr i).1, (hu i).trans (hr i).2⟩
  have ht := ((continuousLength θ).tendsto u).comp (approxLimit hU)
  change length θ u = d at hxd
  rw [hxd] at ht
  obtain ⟨n,hn⟩ := (ht.eventually (Ioo_mem_nhds hd (lt_min_iff.mp hd').2)).exists
  have hN := approxRange hU n
  have hz : cos (length θ (approx u n)) < 0 :=
    cos_neg_of_pi_div_two_lt_of_lt hn.1 (hn.2.trans (by linarith [pi_pos]))
  have hv := cancelAmplitude hθ hz (gridOverlap hq hθ
    (fun i => ⟨(hN i).1, (hN i).2.1⟩) (approxGrid u n))
  rw [recover hp] at hv
  exact outcomesMono (r := approx u n) (fun i => (hN i).2.2.trans (hu i)) p hv

theorem fullLimit (hq : 0 < q) (hp : Range p) (hr : ∀ i, Range (r i))
    (i : Fin q) (hi : r i = 1) : IsGreatest (outcomes p r) 1 :=
  strictSaturation hq hp hr (by linarith [oneLimit hq (angleArc p) i hi, pi_pos])

end Saturate

/-! ## Rational attainment and the two-slot formula -/

section Special

open Filter Topology
variable {q : ℕ} {θ p : ℝ} {r : Fin q → ℝ}

lemma rationalGrid (hr : ∀ i, Range (r i)) (h : ∀ i, ∃ x : ℚ, (x : ℝ) = r i) :
    Grid r := by
  choose x hx using h
  let n := ∏ i, (x i).den
  have hn : 0 < n := prod_pos fun i _ => (x i).den_pos
  refine ⟨n, hn, fun i => ?_⟩
  obtain ⟨k,hk⟩ := dvd_prod_of_mem (fun j => (x j).den) (mem_univ i)
  change n = (x i).den * k at hk
  have hk' : k ≠ 0 := by intro h; simp [hk,h] at hn
  have hp : 0 ≤ (x i).num := Rat.num_nonneg.mpr
    (Rat.cast_nonneg (K := ℝ) |>.mp (by rw [hx]; exact (hr i).1))
  refine ⟨(x i).num.toNat*k, ?_⟩
  rw [hk, Nat.cast_mul, Nat.cast_mul, mul_div_mul_right _ _ (by exact_mod_cast hk' : (k:ℝ) ≠ 0),
    ← hx, Rat.cast_def, ← Int.cast_natCast, Int.toNat_of_nonneg hp]

theorem rationalMaximum (hq : 0 < q) (hp : Range p) (hr : ∀ i, Range (r i))
    (h : ∀ i, ∃ x : ℚ, (x : ℝ) = r i) :
    IsGreatest (outcomes p r) (value (arcsin √p) r) := by
  rcases le_or_gt (length (arcsin √p) r) (π/2) with h' | h'
  · exact ⟨attainedGrid hq hp hr (rationalGrid hr h) h', (sharp hq hp hr).1.1⟩
  rw [value, min_eq_right h'.le, sin_pi_div_two, one_pow]
  exact strictSaturation hq hp hr h'

def pairLength (θ : ℝ) (u : Fin 2 → ℝ) :=
  2*arccos (√((1-u 0)*(1-u 1))*cos (θ/2) - √(u 0*u 1))

lemma pairInterior (hθ : Arc θ) {u : Fin 2 → ℝ} (hu : ∀ i, 0 ≤ u i ∧ u i < 1) :
    length θ u = pairLength θ u := by
  by_cases h : ∃ i, 0 < u i
  · obtain ⟨L, _, x, hx, hb⟩ := existsBalanced hθ hu h
    have hr (i) : Range (u i) := ⟨(hu i).1,(hu i).2.le⟩
    let a i := √(1-u i) * cos (x i)
    have ha (i) : Range (a i) := costArg (hr i) (splitBound hθ hx i)
    have e (i) : sin (arccos (a i)) = √(u i) * √(1+L^2) := by
      rw [sin_arccos, ← sqrt_mul (hu i).1]
      congr 1
      have v := congrArg (fun z : ℝ => z^2) (hb i)
      dsimp only at v
      have k := sub_nonneg.mpr (hr i).2
      rw [mul_pow, mul_pow, sq_sqrt k, sq_sqrt (hu i).1] at v
      unfold a
      rw [mul_pow, sq_sqrt k]
      nlinarith [congrArg (fun b => (1-u i)*b) (sin_sq_add_cos_sq (x i))]
    have hsum := hx.2
    rw [Fin.sum_univ_two] at hsum
    have eq : cos (arccos (a 0) + arccos (a 1)) =
        √((1-u 0)*(1-u 1))*cos (θ/2) - √(u 0*u 1) := by
      rw [cos_add, e, e, cos_arccos (by linarith [(ha 0).1]) (ha 0).2,
        cos_arccos (by linarith [(ha 1).1]) (ha 1).2,
        sqrt_mul (sub_nonneg.mpr (hr 0).2), sqrt_mul (hr 0).1, ← hsum, cos_add]
      have b := hb 0
      have c' := hb 1
      unfold Balanced at b c'
      unfold a
      linear_combination -√(u 0) * √(u 1) * sq_sqrt (by positivity : 0 ≤ 1+L^2)
        + √(1-u 1)*sin (x 1)*b + L*√(u 0)*c'
    rw [optimal (by decide) hθ hr hx hb, total, Fin.sum_univ_two, pairLength, ← eq,
      arccos_cos (add_nonneg (arccos_nonneg _) (arccos_nonneg _))
        (by linarith [arccos_le_pi_div_two.mpr (ha 0).1, arccos_le_pi_div_two.mpr (ha 1).1])]
    unfold a cost
    ring
  · have e : u = 0 := by
      funext i
      exact le_antisymm (le_of_not_gt fun hi => h ⟨i,hi⟩) (hu i).1
    rw [e, lengthZero (by decide) hθ]
    simp [pairLength, arccos_cos (by linarith [hθ.1] : 0 ≤ θ/2)
      (by linarith [hθ.2,pi_pos])]
    ring

theorem twoSlots (hθ : Arc θ) {u : Fin 2 → ℝ} (hu : ∀ i, Range (u i)) :
    length θ u = pairLength θ u := by
  have hc : Continuous (pairLength θ) := by unfold pairLength; fun_prop
  have h := approxLimit hu
  apply tendsto_nhds_unique (((continuousLength θ).tendsto u).comp h)
  refine ((hc.tendsto u).comp h).congr' (Eventually.of_forall fun n => ?_)
  exact (pairInterior hθ (u := approx u n)
    (fun i => ⟨(approxRange hu n i).1,(approxRange hu n i).2.1⟩)).symm

end Special

/-! ## An obstruction to finite attainment -/

section Tight

variable {W K : Type} [Fintype W] [Fintype K] {μ : Law W} {r : ℝ}

def loadAt (b : K → W → Bool) (a : K → ℝ) (w : W) :=
  ∑ k, if b k w then a k else 0

def freq (b : K → W → Bool) (m : W → ℝ) (k : K) :=
  ∑ w, if b k w then m w else 0

lemma interchange (b : K → W → Bool) (a : K → ℝ) (m : W → ℝ) :
    ∑ w, m w * loadAt b a w = ∑ k, a k * freq b m k := by
  simp only [loadAt, freq, mul_sum, mul_ite, mul_zero]
  rw [sum_comm]
  simp_rw [mul_comm]

/-- Both sides of a finite zero-one game equalize on their positive support.
A rational coordinate of the label weights then recovers the common value -/
lemma finitePrice (b : K → W → Bool) (a : K → ℝ) (ha : ∑ k, a k = 1)
    (hw : ∀ w, μ.mass w ≠ 0 → loadAt b a w = r)
    (hk : ∀ k, a k ≠ 0 → freq b μ.mass k = r) : ∃ x : ℚ, (x : ℝ) = r := by
  let B := Module.Basis.ofVectorSpace ℚ ℝ
  have h : ∃ f : ℝ →ₗ[ℚ] ℚ, f 1 ≠ 0 := by
    by_contra! h'
    exact one_ne_zero (B.repr.injective (show B.repr (1:ℝ) = B.repr 0 from
      Finsupp.ext fun i => by rw [map_zero]; exact h' (B.coord i)))
  obtain ⟨f, hf⟩ := h
  let m (w : W) := (f (μ.mass w) : ℝ)
  have hm : ∑ w, m w = (f 1 : ℝ) := by
    unfold m
    rw [← Rat.cast_sum, ← map_sum, μ.normalized]
  have hf' (k) : freq b m k = (f (freq b μ.mass k) : ℝ) := by
    unfold freq
    rw [map_sum, Rat.cast_sum]
    apply sum_congr rfl
    intro w _
    split <;> simp [m]
  have left (w : W) : m w * loadAt b a w = m w * r := by
    by_cases h' : μ.mass w = 0
    · simp [m,h']
    rw [hw w h']
  have right (k : K) : a k * freq b m k = a k * (f r : ℝ) := by
    by_cases h' : a k = 0
    · simp [h']
    rw [hf',hk k h']
  have e := interchange b a m
  simp_rw [left, right, ← sum_mul, hm, ha, one_mul] at e
  refine ⟨f r / f 1, ?_⟩
  rw [Rat.cast_div, ← e, mul_div_cancel_left₀ _ (Rat.cast_ne_zero.mpr hf)]

lemma tightGame (b : K → W → Bool) (a : K → ℝ) (hn : ∀ k, 0 ≤ a k)
    (ha : ∑ k, a k = 1) (hb : ∀ k, freq b μ.mass k ≤ r)
    (hc : 0 < c r) (z : W → ℝ)
    (hz : avg μ z = 1-c r ^ 2)
    (h : ∀ w, z w ≤ 1-c r ^ 2 + 4*c r*(loadAt b a w-r))
    (he : ∀ w, z w = 1-c r ^ 2 + 4*c r*(loadAt b a w-r) → loadAt b a w = r) :
    ∃ x : ℚ, (x : ℝ) = r := by
  let f w := 1-c r ^ 2 + 4*c r*(loadAt b a w-r)
  have h1 (k) : a k * freq b μ.mass k ≤ a k * r :=
    mul_le_mul_of_nonneg_left (hb k) (hn k)
  have h2 : avg μ (loadAt b a) ≤ r := by
    unfold avg
    rw [interchange]
    exact (sum_le_sum (s := univ) (fun k _ => h1 k)).trans_eq
      (by rw [← sum_mul, ha, one_mul])
  have h3 : avg μ f = 1-c r ^ 2 + 4*c r*(avg μ (loadAt b a)-r) := by
    have eq (w) : μ.mass w * f w =
        μ.mass w * (1-c r ^ 2) + 4*c r*(μ.mass w*loadAt b a w - μ.mass w*r) := by
      unfold f
      ring
    simp only [avg, eq, sum_add_distrib, ← mul_sum, sum_sub_distrib, ← sum_mul,
      μ.normalized, one_mul]
  have h4 : avg μ z ≤ avg μ f := avgMono μ h
  have h5 : avg μ (loadAt b a) = r := by nlinarith
  rw [h5, sub_self, mul_zero, add_zero] at h3
  apply finitePrice (μ := μ) b a ha
  · intro w hw
    apply he
    apply mul_left_cancel₀ hw
    exact (sum_eq_sum_iff_of_le (s := univ) (fun w _ =>
      mul_le_mul_of_nonneg_left (h w) (μ.nonneg w))).mp (hz.trans h3.symm) w (mem_univ w)
  · intro k hk
    apply mul_left_cancel₀ hk
    unfold avg at h5
    rw [interchange] at h5
    exact (sum_eq_sum_iff_of_le (s := univ) (fun k _ => h1 k)).mp
      (h5.trans (by rw [← sum_mul, ha, one_mul])) k (mem_univ k)

section
variable {E : Type} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
attribute [local instance] realSpace

lemma slotHit (B : Slot μ r E) (v : E) (hv : ‖v‖ = 1) (w : W) :
    1 - 2 * loadAt B.change (fun k => ‖B.piece k v‖^2) w ≤ ⟪B.act w v,v⟫_ℝ := by
  have h (k) : 4 * (‖B.piece k v‖^2 - (if B.change k w then ‖B.piece k v‖^2 else 0)) ≤
      ‖B.piece k (B.act w v + v)‖^2 := by
    cases e : B.change k w with
    | true => simp
    | false =>
      rw [map_add,B.preserves,B.fixes k w e,norm_add_sq_real,real_inner_self_eq_norm_sq]
      simp only [Bool.false_eq_true, ↓reduceIte]
      linarith
  have e := sum_le_sum (s := univ) fun k _ => h k
  rw [← mul_sum, sum_sub_distrib, piecesNorm, piecesNorm, norm_add_sq_real,
    LinearIsometryEquiv.norm_map, hv] at e
  unfold loadAt
  linarith

variable [FiniteDimensional ℂ E]

lemma oneBound (M : Submodule ℂ E) {x v : E} (hx : ‖x‖ = 1) (hv : ‖v‖ = 1)
    (hp : M.starProjection v = 0) {a : ℝ} (h : 1-2*a ≤ ⟪x,v⟫_ℝ) (hc : 0 < c r) :
    ‖M.starProjection x‖^2 ≤ 1-c r^2 + 4*c r*(a-r) ∧
    (‖M.starProjection x‖^2 = 1-c r^2 + 4*c r*(a-r) → a = r) := by
  have ho := projOrth M x v
  rw [hp,sub_zero] at ho
  have e := normSplit M x
  rw [hx] at e
  have eq : ‖x-M.starProjection x-c r • v‖^2 =
      1-‖M.starProjection x‖^2 - 2*c r*⟪x,v⟫_ℝ + c r^2 := by
    rw [norm_sub_sq_real,norm_smul,real_inner_smul_right,inner_sub_left,ho,hv,
      Real.norm_eq_abs,abs_of_pos hc]
    linarith
  have b := mul_le_mul_of_nonneg_left h hc.le
  have k := sq_nonneg ‖x-M.starProjection x-c r • v‖
  have id : 1-c r^2 + 4*c r*(a-r) = 1+c r^2 - 2*c r*(1-2*a) := by unfold c; ring
  rw [id]
  refine ⟨by linarith, fun he => ?_⟩
  have hz : x-M.starProjection x-c r • v = 0 := by
    exact norm_eq_zero.mp (by nlinarith)
  have hz' := congrArg (fun y => ⟪y,v⟫_ℝ) (sub_eq_zero.mp hz)
  dsimp only at hz'
  rw [inner_sub_left,ho,real_inner_smul_left,real_inner_self_eq_norm_sq,hv] at hz'
  have hh : c r * (1-2*a) = c r * ⟪x,v⟫_ℝ := by linarith
  have hl := mul_left_cancel₀ hc.ne' hh
  unfold c at hz'
  linarith

theorem oneNecessary (hc : 0 < c r)
    (ha : 1-c r^2 ∈ outcomes 0 (fun _ : Fin 1 => r)) :
    ∃ x : ℚ, (x : ℝ) = r := by
  obtain ⟨W,fw,μ,E,ng,ip,fd,v,M,z,hv,hp,hs,hz⟩ := ha
  rw [Steps] at hs
  obtain ⟨B,hB⟩ := hs
  rw [Steps] at hB
  subst z
  have hp' : M.starProjection v = 0 := norm_eq_zero.mp (by nlinarith)
  have h (w : W) := oneBound M (x := B.act w v) (by rw [LinearIsometryEquiv.norm_map,hv])
    hv hp' (slotHit B v hv w) hc
  exact tightGame (μ := μ) B.change (fun k => ‖B.piece k v‖^2) (fun _ => sq_nonneg _)
    (by rw [piecesNorm,hv,one_pow]) B.budget hc _ hz (fun w => (h w).1) (fun w => (h w).2)
end

/-- Even arbitrary real label probabilities cannot always attain the supremum -/
theorem oneAttainedIff (hr : Range r) (hlt : r < 1/2) :
    sSup (outcomes 0 (fun _ : Fin 1 => r)) ∈ outcomes 0 (fun _ : Fin 1 => r) ↔
      ∃ x : ℚ, (x : ℝ) = r := by
  have hp : Range 0 := ⟨le_rfl,zero_le_one⟩
  have hc : 0 < c r := by unfold c; linarith
  have hq : 0 < (1:ℕ) := by decide
  constructor
  · intro h
    apply oneNecessary hc
    have h' : (1-r)*1-r = c r := by unfold c; ring
    have h1 : c r ≤ 1 := by unfold c; linarith [hr.1]
    rw [uniformFormula hq hp hr, sqrt_zero, arcsin_zero, Nat.cast_one, zero_div, cos_zero,
      h', one_mul, min_eq_left (arccos_le_pi_div_two.mpr hc.le), sin_sq,
      cos_arccos (by linarith) h1] at h
    exact h
  · intro h
    have h' := rationalMaximum hq hp (r := fun _ : Fin 1 => r) (fun _ => hr) (fun _ => h)
    rw [supremum hq hp (r := fun _ : Fin 1 => r) (fun _ => hr)]
    exact h'.1

end Tight

/-! ## Zero slots and main statements -/

section Summary

variable {q : ℕ} {p : ℝ} {r : Fin q → ℝ}

/-- A zero allowance forces the operator to be identity on every positive-mass label -/
theorem zeroSlot {W E : Type} [Fintype W] [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    {μ : Law W} (B : Slot μ 0 E) (w : W) (hw : 0 < μ.mass w) (x : E) : B.act w x = x := by
  have h (k : B.K) : B.change k w = false := by
    by_contra! he
    have e := single_le_sum (s := univ) (f := fun u => if B.change k u then μ.mass u else 0)
      (fun u _ => by dsimp only; split <;> first | exact μ.nonneg _ | exact le_rfl) (mem_univ w)
    have eq : B.change k w = true := by simpa using he
    have t := e.trans (B.budget k)
    simp [eq] at t
    exact hw.not_ge t
  rw [← B.decompose x, map_sum]
  exact sum_congr rfl fun k _ => B.fixes k w (h k) x

/-- The arithmetic mean is an admissible maximizer for the given sum -/
theorem equalMaximizes (hq : 0 < q) (hp : Range p) (hr : ∀ i, Range (r i)) :
    let m := (∑ i, r i) / q
    Range m ∧ (∑ _ : Fin q, m) = ∑ i, r i ∧
      sSup (outcomes p r) ≤ sSup (outcomes p (fun _ : Fin q => m)) := by
  have h : (0:ℝ) < q := by positivity
  let m := (∑ i, r i) / q
  have hm : Range m := by
    refine ⟨div_nonneg (sum_nonneg fun i _ => (hr i).1) h.le, (div_le_iff₀ h).mpr ?_⟩
    simpa using sum_le_sum (s := univ) (fun i _ => (hr i).2)
  have he : ∑ i, r i = q*m := (mul_div_cancel₀ _ h.ne').symm
  exact ⟨hm, by simpa only [sum_const,card_univ,Fintype.card_fin,nsmul_eq_mul] using he.symm,
    fixedSum hq hp hr hm he⟩

/-- The minimum and the least upper bound with the complete cost formula -/
theorem comparison (hq : 0 < q) (hp : p ∈ Set.Icc (0 : ℝ) 1)
    (hr : ∀ i, r i ∈ Set.Icc (0 : ℝ) 1) :
    ∃ D : ℝ,
      IsLeast {d : ℝ | ∃ t : Fin q → ℝ, (∀ i, 0 ≤ t i) ∧
        ∑ i, t i = arcsin (√p) / 2 ∧
        d = ∑ i, 2 * arccos (√(1-r i) * cos (t i))} D ∧
      IsLUB (outcomes p r) (sin (min D (π/2)) ^ 2) := by
  obtain ⟨h, x, hx, he, hm⟩ := sharp hq hp hr
  refine ⟨length (arcsin √p) r, ⟨⟨x,hx.1,hx.2,he⟩,?_⟩, h⟩
  rintro _ ⟨y,hn,hs,rfl⟩
  exact he.trans_le (hm y ⟨hn,hs⟩)

end Summary

end Unequal

#print axioms Unequal.comparison
#print axioms Unequal.sharp
#print axioms Unequal.supremum
#print axioms Unequal.upper
#print axioms Unequal.optimal
#print axioms Unequal.existsBalanced
#print axioms Unequal.orbitGram
#print axioms Unequal.frame
#print axioms Unequal.reflectSlot
#print axioms Unequal.follow
#print axioms Unequal.gridOverlap
#print axioms Unequal.gridRealized
#print axioms Unequal.rationalMaximum
#print axioms Unequal.strictSaturation
#print axioms Unequal.oneAttainedIff
#print axioms Unequal.permutation
#print axioms Unequal.fixedSum
#print axioms Unequal.equalMaximizes
#print axioms Unequal.uniformFormula
#print axioms Unequal.zeroSlot
#print axioms Unequal.zeroLimits
#print axioms Unequal.zeroReference
#print axioms Unequal.perfect
#print axioms Unequal.fullLimit
#print axioms Unequal.twoSlots
