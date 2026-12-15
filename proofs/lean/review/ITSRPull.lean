import Mathlib

/-!
# TASK-030533: first pull ratio is largest for binomial ITSR loads (Lemma 11(c), ITSR-Classical.pdf)

D k m = Δ^m (y ↦ y^k) with the unit forward difference. For a load law
w_g = C(r,g) θ^g (1-θ)^(r-g) and a profile f with f 0 = 0, f (g+1) = 1 + a f g, 0 ≤ a ≤ 1,
A_m = t^{-k} Σ_g w_g D_m(f g) and λ_m = A_{m+1} / ((m+1) A_m).
Exact form: f g = μ_g = t (1 - (1 - 1/t)^g) (a = 1 - 1/t); upper form: f g = g (a = 1).
-/

open Finset Set

noncomputable section

namespace ITSRPull

/-- Unit forward difference. -/
def fd (f : ℝ → ℝ) : ℝ → ℝ := fun y => f (y + 1) - f y

/-- D k m = Δ^m (y ↦ y^k). -/
def D (k m : ℕ) : ℝ → ℝ := fd^[m] (fun y => y ^ k)

lemma fd_eq_fwdDiff (f : ℝ → ℝ) : fd f = fwdDiff 1 f := rfl

lemma D_eq_fwdDiff (k m : ℕ) : D k m = (fwdDiff 1)^[m] (fun y : ℝ => y ^ k) := rfl

lemma D_zero (k : ℕ) : D k 0 = fun y => y ^ k := rfl

lemma D_succ (k m : ℕ) (y : ℝ) : D k (m + 1) y = D k m (y + 1) - D k m y := by
  simp only [D, Function.iterate_succ_apply', fd]

lemma D_succ_fun (k m : ℕ) : D k (m + 1) = fun y => D k m (y + 1) - D k m y := by
  funext y; exact D_succ k m y

lemma continuous_D (k m : ℕ) : Continuous (D k m) := by
  induction m with
  | zero => exact continuous_pow k
  | succ m ih =>
    rw [D_succ_fun]
    exact (ih.comp (continuous_add_right 1)).sub ih

lemma hasDerivAt_D (k m : ℕ) (y : ℝ) :
    HasDerivAt (D (k + 1) m) (((k : ℝ) + 1) * D k m y) y := by
  induction m generalizing y with
  | zero =>
    rw [D_zero, D_zero]
    convert hasDerivAt_pow (k + 1) y using 1
    simp
  | succ m ih =>
    rw [D_succ_fun, D_succ]
    have h1 : HasDerivAt (fun x => D (k + 1) m (x + 1)) (((k : ℝ) + 1) * D k m (y + 1)) y :=
      HasDerivAt.comp_add_const y 1 (ih (y + 1))
    convert h1.sub (ih y) using 1
    ring

/-! ## Ratio monotonicity of D (the "ratio before averaging" step) -/

/-- Invariant: nondecreasing on [0,∞), positive on (0,∞), and f(y+1)/f(y) nonincreasing
(in cross-multiplied form) on [0,∞). -/
structure Good (f : ℝ → ℝ) : Prop where
  mono : MonotoneOn f (Ici 0)
  pos : ∀ x, 0 < x → 0 < f x
  cross : ∀ y z, 0 ≤ y → y ≤ z → f (z + 1) * f y ≤ f (y + 1) * f z

lemma good_pow (k : ℕ) : Good (fun y : ℝ => y ^ k) where
  mono := fun x hx y _ hxy => pow_le_pow_left₀ hx hxy k
  pos := fun x hx => pow_pos hx k
  cross := by
    intro y z hy hyz
    rw [← mul_pow, ← mul_pow]
    apply pow_le_pow_left₀ (mul_nonneg (by linarith) hy)
    nlinarith

lemma good_smul {f : ℝ → ℝ} (hf : Good f) {c : ℝ} (hc : 0 < c) : Good (fun y => c * f y) where
  mono := fun x hx y hy hxy => mul_le_mul_of_nonneg_left (hf.mono hx hy hxy) hc.le
  pos := fun x hx => mul_pos hc (hf.pos x hx)
  cross := by
    intro y z hy hyz
    have := hf.cross y z hy hyz
    nlinarith [mul_pos hc hc]

/-- The averaging step q(y) = ∫_y^{y+1} p preserves the invariant and gives positivity on [0,∞). -/
lemma good_step {P p : ℝ → ℝ} (hP : ∀ y, HasDerivAt P (p y) y) (hp : Good p) :
    Good (fun y => P (y + 1) - P y) ∧ ∀ y, 0 ≤ y → 0 < P (y + 1) - P y := by
  set q : ℝ → ℝ := fun y => P (y + 1) - P y with hqdef
  have hq' : ∀ y, HasDerivAt q (p (y + 1) - p y) y := fun y =>
    (HasDerivAt.comp_add_const y 1 (hP (y + 1))).sub (hP y)
  have hPc : Continuous P := continuous_iff_continuousAt.2 fun y => (hP y).continuousAt
  have hqc : Continuous q := (hPc.comp (continuous_add_right 1)).sub hPc
  -- positivity via the mean value theorem
  have hqpos : ∀ y, 0 ≤ y → 0 < q y := by
    intro y hy
    obtain ⟨c, hc, hcq⟩ := exists_hasDerivAt_eq_slope P p (lt_add_one y) hPc.continuousOn
      (fun x _ => hP x)
    have : q y = p c := by
      simp only [hqdef]; rw [hcq]; field_simp; ring_nf
    rw [this]; exact hp.pos c (lt_of_le_of_lt hy hc.1)
  have hp1 : ∀ y, 0 ≤ y → p y ≤ p (y + 1) := fun y hy =>
    hp.mono (mem_Ici.2 hy) (mem_Ici.2 (by linarith)) (by linarith)
  -- monotonicity of q
  have hqmono : MonotoneOn q (Ici 0) := by
    apply monotoneOn_of_deriv_nonneg (convex_Ici 0) hqc.continuousOn
    · exact fun x _ => (hq' x).differentiableAt.differentiableWithinAt
    · intro x hx
      rw [interior_Ici] at hx
      rw [(hq' x).deriv]
      linarith [hp1 x (le_of_lt hx)]
  -- (d1): p(y+2) q(y) ≤ p(y+1) q(y+1)
  have hd1 : ∀ y, 0 ≤ y → p (y + 1 + 1) * q y ≤ p (y + 1) * q (y + 1) := by
    intro y hy
    set φ : ℝ → ℝ := fun s => p (y + 1) * P (s + 1) - p (y + 1 + 1) * P s with hφ
    have hφ' : ∀ s, HasDerivAt φ (p (y + 1) * p (s + 1) - p (y + 1 + 1) * p s) s := fun s =>
      ((HasDerivAt.comp_add_const s 1 (hP (s + 1))).const_mul (p (y + 1))).sub
        ((hP s).const_mul (p (y + 1 + 1)))
    have hmono : MonotoneOn φ (Icc y (y + 1)) := by
      apply monotoneOn_of_deriv_nonneg (convex_Icc _ _)
      · exact (continuous_iff_continuousAt.2 fun s => (hφ' s).continuousAt).continuousOn
      · exact fun x _ => (hφ' x).differentiableAt.differentiableWithinAt
      · intro s hs
        rw [interior_Icc] at hs
        rw [(hφ' s).deriv]
        have := hp.cross s (y + 1) (by linarith [hs.1]) (le_of_lt hs.2)
        linarith
    have := hmono (left_mem_Icc.2 (by linarith)) (right_mem_Icc.2 (by linarith)) (by linarith)
    simp only [hφ, hqdef] at this ⊢
    linarith
  -- (d2): the ratio q(y+1)/q(y) is antitone on [0,∞)
  have hratio : AntitoneOn (fun y => q (y + 1) / q y) (Ici 0) := by
    have hder : ∀ y, 0 ≤ y → HasDerivAt (fun y => q (y + 1) / q y)
        (((p (y + 1 + 1) - p (y + 1)) * q y - q (y + 1) * (p (y + 1) - p y)) / q y ^ 2) y := by
      intro y hy
      exact (HasDerivAt.comp_add_const y 1 (hq' (y + 1))).div (hq' y) (hqpos y hy).ne'
    apply antitoneOn_of_deriv_nonpos (convex_Ici 0)
    · intro y hy
      exact (hder y hy).continuousAt.continuousWithinAt
    · intro y hy
      rw [interior_Ici] at hy
      exact (hder y (le_of_lt hy)).differentiableAt.differentiableWithinAt
    · intro y hy
      rw [interior_Ici] at hy
      have hy0 : 0 ≤ y := le_of_lt hy
      rw [(hder y hy0).deriv]
      apply div_nonpos_of_nonpos_of_nonneg _ (sq_nonneg _)
      have hP1 : 0 < p (y + 1) := hp.pos _ (by linarith)
      have hQ0 := hqpos y hy0
      have hcr := hp.cross y (y + 1) hy0 (by linarith)
      have hd := hd1 y hy0
      have hm := hp1 y hy0
      have key : p (y + 1) * ((p (y + 1 + 1) - p (y + 1)) * q y - q (y + 1) * (p (y + 1) - p y)) ≤ 0 := by
        nlinarith [mul_nonneg (sub_nonneg.2 hm) (sub_nonneg.2 hd), mul_nonneg hQ0.le (sub_nonneg.2 hcr)]
      by_contra hcon
      push_neg at hcon
      linarith [mul_pos hP1 hcon]
  refine ⟨⟨hqmono, fun x hx => hqpos x hx.le, ?_⟩, hqpos⟩
  intro y z hy hyz
  have h := hratio (mem_Ici.2 hy) (mem_Ici.2 (le_trans hy hyz)) hyz
  simp only at h
  rw [div_le_div_iff₀ (hqpos z (le_trans hy hyz)) (hqpos y hy)] at h
  linarith

theorem good_D : ∀ m k : ℕ, m ≤ k → Good (D k m) ∧ (1 ≤ m → ∀ y, 0 ≤ y → 0 < D k m y)
  | 0, k, _ => ⟨good_pow k, by omega⟩
  | m + 1, k, h => by
    obtain ⟨k', rfl⟩ : ∃ k', k = k' + 1 := ⟨k - 1, by omega⟩
    have ih := (good_D m k' (by omega)).1
    have hp := good_smul ih (show (0 : ℝ) < (k' : ℝ) + 1 by positivity)
    have hst := good_step (P := D (k' + 1) m) (p := fun y => ((k' : ℝ) + 1) * D k' m y)
      (fun y => hasDerivAt_D k' m y) hp
    rw [D_succ_fun]
    exact ⟨hst.1, fun _ => hst.2⟩

/-! ## Nonnegative coefficients of z ↦ D k m (z + 1) -/

/-- F is a polynomial with nonnegative coefficients. -/
def NNPoly (F : ℝ → ℝ) : Prop :=
  ∃ Q : Polynomial ℝ, (∀ i, 0 ≤ Q.coeff i) ∧ ∀ z, F z = Q.eval z

lemma nnpoly_sum {ι : Type*} (s : Finset ι) (c : ι → ℝ) (hc : ∀ i, 0 ≤ c i) (F : ι → ℝ → ℝ)
    (hF : ∀ i, NNPoly (F i)) : NNPoly (fun z => ∑ i ∈ s, c i * F i z) := by
  classical
  induction s using Finset.induction_on with
  | empty => exact ⟨0, fun i => by simp, fun z => by simp⟩
  | insert a s ha ih =>
    obtain ⟨Q, hQ, hQe⟩ := ih
    obtain ⟨R, hR, hRe⟩ := hF a
    refine ⟨Polynomial.C (c a) * R + Q, fun i => ?_, fun z => ?_⟩
    · rw [Polynomial.coeff_add, Polynomial.coeff_C_mul]
      exact add_nonneg (mul_nonneg (hc a) (hR i)) (hQ i)
    · have h1 := hQe z
      simp only at h1
      show ∑ i ∈ insert a s, c i * F i z = _
      rw [Finset.sum_insert ha, h1, hRe z]
      simp

lemma fd_iter_sum (m : ℕ) (s : Finset ℕ) (c : ℕ → ℝ) (F : ℕ → ℝ → ℝ) :
    fd^[m] (fun y => ∑ j ∈ s, c j * F j y) = fun y => ∑ j ∈ s, c j * fd^[m] (F j) y := by
  induction m with
  | zero => rfl
  | succ m ih =>
    funext y
    rw [Function.iterate_succ_apply', ih]
    simp only [fd, Function.iterate_succ_apply']
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun j _ => ?_
    ring

lemma fd_pow (k : ℕ) : fd (fun y : ℝ => y ^ k) = fun y => ∑ j ∈ range k, (k.choose j : ℝ) * y ^ j := by
  funext y
  simp only [fd]
  rw [add_pow, Finset.sum_range_succ]
  simp only [one_pow, mul_one, Nat.choose_self, Nat.cast_one]
  rw [add_sub_cancel_right]
  exact Finset.sum_congr rfl fun j _ => by ring

lemma D_succ_sum (k m : ℕ) (y : ℝ) : D k (m + 1) y = ∑ j ∈ range k, (k.choose j : ℝ) * D j m y := by
  have : D k (m + 1) = fd^[m] (fd (fun y : ℝ => y ^ k)) := by
    simp only [D, Function.iterate_succ_apply]
  rw [this, fd_pow, fd_iter_sum]
  rfl

lemma nnpoly_D : ∀ m k : ℕ, NNPoly (fun z => D k m (z + 1))
  | 0, k => by
    refine ⟨(Polynomial.X + 1) ^ k, fun i => ?_, fun z => ?_⟩
    · rw [Polynomial.coeff_X_add_one_pow]; exact Nat.cast_nonneg _
    · simp [D_zero]
  | m + 1, k => by
    have := nnpoly_sum (range k) (fun j => (k.choose j : ℝ)) (fun j => Nat.cast_nonneg _)
      (fun j z => D j m (z + 1)) (fun j => nnpoly_D m j)
    simpa only [D_succ_sum] using this

/-- Paired-coefficient inequality: F(a y) F(x) ≤ F(a x) F(y) for 0 ≤ x ≤ y, 0 ≤ a ≤ 1. -/
lemma nnpoly_pair {F : ℝ → ℝ} (hF : NNPoly F) {x y a : ℝ} (hx : 0 ≤ x) (hxy : x ≤ y)
    (ha0 : 0 ≤ a) (ha1 : a ≤ 1) : F (a * y) * F x ≤ F (a * x) * F y := by
  obtain ⟨Q, hQ, hQe⟩ := hF
  simp only [hQe, Polynomial.eval_eq_sum_range]
  set N := Q.natDegree + 1
  set c := Q.coeff
  have hy : 0 ≤ y := le_trans hx hxy
  have term : ∀ i j : ℕ, 0 ≤ (a ^ i - a ^ j) * (x ^ i * y ^ j - y ^ i * x ^ j) := by
    have base : ∀ i j : ℕ, i ≤ j → 0 ≤ a ^ i - a ^ j ∧ 0 ≤ x ^ i * y ^ j - y ^ i * x ^ j := by
      intro i j hij
      obtain ⟨d, rfl⟩ := Nat.exists_eq_add_of_le hij
      refine ⟨sub_nonneg.2 (pow_le_pow_of_le_one ha0 ha1 hij), ?_⟩
      have : x ^ i * y ^ (i + d) - y ^ i * x ^ (i + d) = x ^ i * y ^ i * (y ^ d - x ^ d) := by ring
      rw [this]
      exact mul_nonneg (by positivity) (sub_nonneg.2 (pow_le_pow_left₀ hx hxy d))
    intro i j
    rcases le_total i j with hij | hji
    · exact mul_nonneg (base i j hij).1 (base i j hij).2
    · obtain ⟨h1, h2⟩ := base j i hji
      apply mul_nonneg_of_nonpos_of_nonpos <;> linarith
  set S := ∑ i ∈ range N, ∑ j ∈ range N, c i * c j * (a ^ i * (x ^ i * y ^ j - y ^ i * x ^ j)) with hS
  have hdiff : (∑ i ∈ range N, c i * (a * x) ^ i) * (∑ j ∈ range N, c j * y ^ j) -
      (∑ i ∈ range N, c i * (a * y) ^ i) * (∑ j ∈ range N, c j * x ^ j) = S := by
    rw [Finset.sum_mul_sum, Finset.sum_mul_sum, ← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun j _ => ?_
    ring
  have hswap : S = ∑ i ∈ range N, ∑ j ∈ range N, c j * c i * (a ^ j * (x ^ j * y ^ i - y ^ j * x ^ i)) := by
    rw [hS, Finset.sum_comm]
  have h2S : 2 * S = ∑ i ∈ range N, ∑ j ∈ range N, c i * c j * ((a ^ i - a ^ j) * (x ^ i * y ^ j - y ^ i * x ^ j)) := by
    rw [two_mul]
    nth_rewrite 2 [hswap]
    rw [hS, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun j _ => ?_
    ring
  have hS0 : 0 ≤ S := by
    have : 0 ≤ 2 * S := by
      rw [h2S]
      exact Finset.sum_nonneg fun i _ => Finset.sum_nonneg fun j _ =>
        mul_nonneg (mul_nonneg (hQ i) (hQ j)) (term i j)
    linarith
  linarith

/-! ## Binomial weights -/

/-- Binomial load weight w_g = C(r,g) θ^g (1-θ)^(r-g) (Lean's 0^0 = 1). -/
def w (r : ℕ) (θ : ℝ) (g : ℕ) : ℝ := (r.choose g : ℝ) * θ ^ g * (1 - θ) ^ (r - g)

lemma w_nonneg (r : ℕ) {θ : ℝ} (h0 : 0 ≤ θ) (h1 : θ ≤ 1) (g : ℕ) : 0 ≤ w r θ g := by
  unfold w
  have : 0 ≤ 1 - θ := by linarith
  positivity

lemma w_sum (r : ℕ) (θ : ℝ) : ∑ g ∈ range (r + 1), w r θ g = 1 := by
  have := add_pow θ (1 - θ) r
  rw [add_sub_cancel, one_pow] at this
  rw [this]
  exact Finset.sum_congr rfl fun g _ => by unfold w; ring

lemma w_succ_r (r : ℕ) (θ : ℝ) : w r θ (r + 1) = 0 := by
  simp [w, Nat.choose_succ_self]

lemma w_cross (r : ℕ) {θ : ℝ} (h0 : 0 ≤ θ) (h1 : θ ≤ 1) {g j : ℕ} (hgj : g ≤ j) :
    w r θ (j + 1) * w r θ g ≤ w r θ (g + 1) * w r θ j := by
  by_cases hr : r < j + 1
  · have : w r θ (j + 1) = 0 := by simp [w, Nat.choose_eq_zero_of_lt hr]
    rw [this, zero_mul]
    exact mul_nonneg (w_nonneg r h0 h1 _) (w_nonneg r h0 h1 _)
  push_neg at hr
  have hθ' : 0 ≤ 1 - θ := by linarith
  have e1 : r - (j + 1) + (r - g) = r - (g + 1) + (r - j) := by omega
  have hX : 0 ≤ θ ^ (g + j + 1) * (1 - θ) ^ (r - (j + 1) + (r - g)) := by positivity
  have hl : w r θ (j + 1) * w r θ g =
      ((r.choose (j + 1) : ℝ) * r.choose g) * (θ ^ (g + j + 1) * (1 - θ) ^ (r - (j + 1) + (r - g))) := by
    unfold w; rw [pow_add (1 - θ)]; ring
  have hr' : w r θ (g + 1) * w r θ j =
      ((r.choose (g + 1) : ℝ) * r.choose j) * (θ ^ (g + j + 1) * (1 - θ) ^ (r - (j + 1) + (r - g))) := by
    unfold w; rw [e1, pow_add (1 - θ)]; ring
  rw [hl, hr']
  apply mul_le_mul_of_nonneg_right _ hX
  have c1 : (r.choose (j + 1) : ℝ) * ((j : ℝ) + 1) = r.choose j * ((r : ℝ) - j) := by
    have := Nat.choose_succ_right_eq r j
    have hjr : j ≤ r := by omega
    have h' : ((r.choose (j + 1) * (j + 1) : ℕ) : ℝ) = ((r.choose j * (r - j) : ℕ) : ℝ) := by rw [this]
    push_cast [Nat.cast_sub hjr] at h'
    exact h'
  have c2 : (r.choose (g + 1) : ℝ) * ((g : ℝ) + 1) = r.choose g * ((r : ℝ) - g) := by
    have := Nat.choose_succ_right_eq r g
    have hgr : g ≤ r := by omega
    have h' : ((r.choose (g + 1) * (g + 1) : ℕ) : ℝ) = ((r.choose g * (r - g) : ℕ) : ℝ) := by rw [this]
    push_cast [Nat.cast_sub hgr] at h'
    exact h'
  have hpos : (0 : ℝ) < ((g : ℝ) + 1) * ((j : ℝ) + 1) := by positivity
  rw [← mul_le_mul_iff_of_pos_right hpos]
  have hCg : (0 : ℝ) ≤ r.choose g := Nat.cast_nonneg _
  have hCj : (0 : ℝ) ≤ r.choose j := Nat.cast_nonneg _
  have hgj' : (g : ℝ) ≤ j := by exact_mod_cast hgj
  calc (r.choose (j + 1) : ℝ) * r.choose g * (((g : ℝ) + 1) * ((j : ℝ) + 1))
      = ((r.choose (j + 1) : ℝ) * ((j : ℝ) + 1)) * (r.choose g * ((g : ℝ) + 1)) := by ring
    _ = (r.choose j * ((r : ℝ) - j)) * (r.choose g * ((g : ℝ) + 1)) := by rw [c1]
    _ ≤ (r.choose g * ((r : ℝ) - g)) * (r.choose j * ((j : ℝ) + 1)) := by
        have : (r.choose g * ((r : ℝ) - g)) * (r.choose j * ((j : ℝ) + 1)) -
            (r.choose j * ((r : ℝ) - j)) * (r.choose g * ((g : ℝ) + 1)) =
            (r.choose g : ℝ) * r.choose j * (((r : ℝ) + 1) * ((j : ℝ) - g)) := by ring
        have h2 : 0 ≤ (r.choose g : ℝ) * r.choose j * (((r : ℝ) + 1) * ((j : ℝ) - g)) :=
          mul_nonneg (mul_nonneg hCg hCj) (mul_nonneg (by positivity) (by linarith))
        linarith
    _ = ((r.choose (g + 1) : ℝ) * ((g : ℝ) + 1)) * (r.choose j * ((j : ℝ) + 1)) := by rw [c2]
    _ = (r.choose (g + 1) : ℝ) * r.choose j * (((g : ℝ) + 1) * ((j : ℝ) + 1)) := by ring

/-! ## Averaged log-concavity (the "shifted mass" step) -/

/-- Chebyshev-type pairing: if every symmetric pair term is nonnegative then
(Σ P)(Σ B h) ≤ (Σ B)(Σ P h). -/
lemma pair_sum_le (s : Finset ℕ) (P B h : ℕ → ℝ)
    (hpair : ∀ g ∈ s, ∀ j ∈ s, 0 ≤ (P g * B j - P j * B g) * (h g - h j)) :
    (∑ g ∈ s, P g) * (∑ j ∈ s, B j * h j) ≤ (∑ j ∈ s, B j) * (∑ g ∈ s, P g * h g) := by
  set S := ∑ g ∈ s, ∑ j ∈ s, P g * B j * (h g - h j) with hS
  have hdiff : (∑ j ∈ s, B j) * (∑ g ∈ s, P g * h g) - (∑ g ∈ s, P g) * (∑ j ∈ s, B j * h j) = S := by
    rw [Finset.sum_mul_sum, Finset.sum_mul_sum, Finset.sum_comm, ← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun g _ => ?_
    rw [← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun j _ => ?_
    ring
  have hswap : S = ∑ g ∈ s, ∑ j ∈ s, P j * B g * (h j - h g) := by rw [hS, Finset.sum_comm]
  have h2 : 2 * S = ∑ g ∈ s, ∑ j ∈ s, (P g * B j - P j * B g) * (h g - h j) := by
    rw [two_mul]
    nth_rewrite 2 [hswap]
    rw [hS, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun g _ => ?_
    rw [← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun j _ => ?_
    ring
  have : 0 ≤ 2 * S := by
    rw [h2]; exact Finset.sum_nonneg fun g hg => Finset.sum_nonneg fun j hj => hpair g hg j hj
  linarith

section Profile

variable {a : ℝ} {f : ℕ → ℝ}

lemma prof_nonneg (ha0 : 0 ≤ a) (hf0 : f 0 = 0) (hfs : ∀ g, f (g + 1) = 1 + a * f g) :
    ∀ g, 0 ≤ f g
  | 0 => by rw [hf0]
  | g + 1 => by rw [hfs]; have := prof_nonneg ha0 hf0 hfs g; positivity

lemma prof_mono (ha0 : 0 ≤ a) (hf0 : f 0 = 0) (hfs : ∀ g, f (g + 1) = 1 + a * f g) :
    Monotone f := by
  apply monotone_nat_of_le_succ
  intro g
  induction g with
  | zero => rw [hfs, hf0]; norm_num
  | succ g ih =>
    rw [hfs (g + 1)]
    nth_rewrite 1 [hfs g]
    have := mul_le_mul_of_nonneg_left ih ha0
    linarith

lemma prof_le (ha0 : 0 ≤ a) (ha1 : a ≤ 1) (hf0 : f 0 = 0) (hfs : ∀ g, f (g + 1) = 1 + a * f g)
    (g : ℕ) : f (g + 1) ≤ f g + 1 := by
  rw [hfs]
  have := prof_nonneg ha0 hf0 hfs g
  nlinarith

end Profile

/-- Core averaged inequality F(0) F(2) ≤ F(1)^2 for F(x) = Σ_g w_g D_m(f(g) + x). -/
theorem avg_logconcave (k m r : ℕ) (hm1 : 1 ≤ m) (hmk : m ≤ k) {θ a : ℝ} (hθ0 : 0 ≤ θ) (hθ1 : θ ≤ 1)
    (ha0 : 0 ≤ a) (ha1 : a ≤ 1) {f : ℕ → ℝ} (hf0 : f 0 = 0) (hfs : ∀ g, f (g + 1) = 1 + a * f g) :
    (∑ g ∈ range (r + 1), w r θ g * D k m (f g)) * (∑ g ∈ range (r + 1), w r θ g * D k m (f g + 2)) ≤
      (∑ g ∈ range (r + 1), w r θ g * D k m (f g + 1)) ^ 2 := by
  set E := D k m with hE
  obtain ⟨hG, hpos⟩ := good_D m k hmk
  have hEpos : ∀ y, 0 ≤ y → 0 < E y := hpos hm1
  have hfn := prof_nonneg ha0 hf0 hfs
  have hfm := prof_mono ha0 hf0 hfs
  have hwn := w_nonneg r hθ0 hθ1
  set P : ℕ → ℝ := fun g => w r θ g * E (f g) with hP
  set h : ℕ → ℝ := fun g => E (f g + 1) / E (f g) with hh
  set B : ℕ → ℝ := fun j => if j = 0 then 0 else w r θ (j - 1) * E (f (j - 1) + 1) with hB
  set s := range (r + 2)
  -- (1) F0
  have hF0 : ∑ g ∈ range (r + 1), w r θ g * E (f g) = ∑ g ∈ s, P g := by
    rw [Finset.sum_range_succ (fun g => P g) (r + 1)]
    simp [hP, w_succ_r]
  -- (2) F1 as Σ P h
  have hF1a : ∑ g ∈ range (r + 1), w r θ g * E (f g + 1) = ∑ g ∈ s, P g * h g := by
    rw [Finset.sum_range_succ (fun g => P g * h g) (r + 1)]
    simp only [hP, hh, w_succ_r, zero_mul, add_zero]
    refine Finset.sum_congr rfl fun g _ => ?_
    have := (hEpos (f g) (hfn g)).ne'
    field_simp
  -- (3) F1 as Σ B
  have hF1b : ∑ g ∈ range (r + 1), w r θ g * E (f g + 1) = ∑ j ∈ s, B j := by
    rw [Finset.sum_range_succ' (fun j => B j) (r + 1)]
    simp [hB]
  -- (4) F2 ≤ Σ B h
  have hF2 : ∑ g ∈ range (r + 1), w r θ g * E (f g + 2) ≤ ∑ j ∈ s, B j * h j := by
    rw [Finset.sum_range_succ' (fun j => B j * h j) (r + 1)]
    simp only [hB, hh, if_pos rfl, zero_mul, add_zero, Nat.add_sub_cancel, if_neg (Nat.succ_ne_zero _)]
    refine Finset.sum_le_sum fun j _ => ?_
    have hy : 0 ≤ f (j + 1) := hfn _
    have hyz : f (j + 1) ≤ f j + 1 := prof_le ha0 ha1 hf0 hfs j
    have hc := hG.cross (f (j + 1)) (f j + 1) hy hyz
    have hpos1 := hEpos (f (j + 1)) hy
    rw [mul_assoc]
    apply mul_le_mul_of_nonneg_left _ (hwn j)
    rw [mul_div_assoc', le_div_iff₀ hpos1]
    have e : f j + 1 + 1 = f j + 2 := by ring
    rw [e] at hc
    linarith
  -- (5) pair condition
  have hanti : ∀ g j, g ≤ j → h j ≤ h g := by
    intro g j hgj
    simp only [hh]
    rw [div_le_div_iff₀ (hEpos _ (hfn j)) (hEpos _ (hfn g))]
    exact hG.cross (f g) (f j) (hfn g) (hfm hgj)
  have hpoly := nnpoly_D m k
  have hmlr : ∀ g j, g ≤ j → P j * B g ≤ P g * B j := by
    intro g j hgj
    rcases g with _ | g'
    · have : 0 ≤ P 0 * B j := by
        simp only [hP, hB]
        split_ifs
        · simp
        · exact mul_nonneg (mul_nonneg (hwn 0) (hEpos _ (hfn 0)).le)
            (mul_nonneg (hwn _) (hEpos _ (by linarith [hfn (j - 1)])).le)
      simpa [hB] using this
    obtain ⟨j', rfl⟩ : ∃ j', j = j' + 1 := ⟨j - 1, by omega⟩
    have hg'j' : g' ≤ j' := by omega
    simp only [hP, hB, Nat.add_sub_cancel, if_neg (Nat.succ_ne_zero _)]
    set x := f g'
    set y := f j'
    have hx : 0 ≤ x := hfn g'
    have hxy : x ≤ y := hfm hg'j'
    have hpair := nnpoly_pair hpoly hx hxy ha0 ha1
    simp only at hpair
    rw [hfs g', hfs j']
    have e1 : 1 + a * y = a * y + 1 := by ring
    have e2 : 1 + a * x = a * x + 1 := by ring
    rw [e1, e2]
    have hwc := w_cross r hθ0 hθ1 hg'j'
    have n1 : 0 ≤ E (a * y + 1) := (hEpos _ (by nlinarith [mul_nonneg ha0 (le_trans hx hxy)])).le
    have n2 : 0 ≤ E (x + 1) := (hEpos _ (by linarith)).le
    have n3 : 0 ≤ w r θ (g' + 1) * w r θ j' := mul_nonneg (hwn _) (hwn _)
    calc w r θ (j' + 1) * E (a * y + 1) * (w r θ g' * E (x + 1))
        = (w r θ (j' + 1) * w r θ g') * (E (a * y + 1) * E (x + 1)) := by ring
      _ ≤ (w r θ (g' + 1) * w r θ j') * (E (a * y + 1) * E (x + 1)) :=
          mul_le_mul_of_nonneg_right hwc (mul_nonneg n1 n2)
      _ ≤ (w r θ (g' + 1) * w r θ j') * (E (a * x + 1) * E (y + 1)) :=
          mul_le_mul_of_nonneg_left hpair n3
      _ = w r θ (g' + 1) * E (a * x + 1) * (w r θ j' * E (y + 1)) := by ring
  have hpairs : ∀ g ∈ s, ∀ j ∈ s, 0 ≤ (P g * B j - P j * B g) * (h g - h j) := by
    intro g _ j _
    rcases le_total g j with hgj | hjg
    · exact mul_nonneg (sub_nonneg.2 (hmlr g j hgj)) (sub_nonneg.2 (hanti g j hgj))
    · exact mul_nonneg_of_nonpos_of_nonpos (sub_nonpos.2 (hmlr j g hjg)) (sub_nonpos.2 (hanti j g hjg))
  have hcheb := pair_sum_le s P B h hpairs
  have hF0n : 0 ≤ ∑ g ∈ s, P g := Finset.sum_nonneg fun g _ =>
    mul_nonneg (hwn g) (hEpos _ (hfn g)).le
  rw [hF0, sq]
  nth_rewrite 1 [hF1a]
  rw [hF1b]
  calc (∑ g ∈ s, P g) * ∑ g ∈ range (r + 1), w r θ g * E (f g + 2)
      ≤ (∑ g ∈ s, P g) * ∑ j ∈ s, B j * h j := mul_le_mul_of_nonneg_left hF2 hF0n
    _ ≤ (∑ j ∈ s, B j) * (∑ g ∈ s, P g * h g) := hcheb
    _ = (∑ g ∈ s, P g * h g) * ∑ j ∈ s, B j := mul_comm _ _

/-! ## Coefficients A_m and pull ratios λ_m -/

/-- A_m(f) = t^{-k} Σ_{g=0}^r w_g Δ^m(y^k)(f g). -/
def A (k t r : ℕ) (θ : ℝ) (f : ℕ → ℝ) (m : ℕ) : ℝ :=
  ((t : ℝ) ^ k)⁻¹ * ∑ g ∈ range (r + 1), w r θ g * D k m (f g)

/-- λ_m(f) = A_{m+1} / ((m+1) A_m). -/
def lam (k t r : ℕ) (θ : ℝ) (f : ℕ → ℝ) (m : ℕ) : ℝ :=
  A k t r θ f (m + 1) / (((m : ℝ) + 1) * A k t r θ f m)

/-- Exact form μ_g = t (1 - (1 - 1/t)^g). -/
def mu (t : ℕ) (g : ℕ) : ℝ := (t : ℝ) * (1 - (1 - 1 / (t : ℝ)) ^ g)

/-- Upper form f(g) = g. -/
def up (g : ℕ) : ℝ := g

section General

variable (k t r : ℕ) {θ a : ℝ} {f : ℕ → ℝ}

theorem A_pos (ht : 1 ≤ t) (hθ0 : 0 ≤ θ) (hθ1 : θ ≤ 1) (ha0 : 0 ≤ a) (hf0 : f 0 = 0)
    (hfs : ∀ g, f (g + 1) = 1 + a * f g) {m : ℕ} (hm1 : 1 ≤ m) (hmk : m ≤ k) :
    0 < A k t r θ f m := by
  unfold A
  have htk : (0 : ℝ) < ((t : ℝ) ^ k)⁻¹ := by
    have : (0 : ℝ) < t := by exact_mod_cast ht
    positivity
  apply mul_pos htk
  have hpos := (good_D m k hmk).2 hm1
  have hfn := prof_nonneg ha0 hf0 hfs
  have hsum : ∑ g ∈ range (r + 1), w r θ g * D k m (f g) ≥
      ∑ g ∈ range (r + 1), w r θ g * D k m 0 := by
    apply Finset.sum_le_sum
    intro g _
    apply mul_le_mul_of_nonneg_left _ (w_nonneg r hθ0 hθ1 g)
    exact (good_D m k hmk).1.mono (mem_Ici.2 le_rfl) (mem_Ici.2 (hfn g)) (hfn g)
  rw [← Finset.sum_mul, w_sum, one_mul] at hsum
  linarith [hpos 0 le_rfl]

theorem A_logconcave (_ht : 1 ≤ t) (hθ0 : 0 ≤ θ) (hθ1 : θ ≤ 1) (ha0 : 0 ≤ a) (ha1 : a ≤ 1)
    (hf0 : f 0 = 0) (hfs : ∀ g, f (g + 1) = 1 + a * f g) {m : ℕ} (hm1 : 1 ≤ m) (hmk : m + 2 ≤ k) :
    A k t r θ f m * A k t r θ f (m + 2) ≤ A k t r θ f (m + 1) ^ 2 := by
  have key := avg_logconcave k m r hm1 (by omega) hθ0 hθ1 ha0 ha1 hf0 hfs
  set c : ℝ := ((t : ℝ) ^ k)⁻¹
  set F0 := ∑ g ∈ range (r + 1), w r θ g * D k m (f g)
  set F1 := ∑ g ∈ range (r + 1), w r θ g * D k m (f g + 1)
  set F2 := ∑ g ∈ range (r + 1), w r θ g * D k m (f g + 2)
  have h1 : A k t r θ f (m + 1) = c * (F1 - F0) := by
    unfold A; rw [← Finset.sum_sub_distrib]
    congr 1; refine Finset.sum_congr rfl fun g _ => ?_
    rw [D_succ]; ring
  have h2 : A k t r θ f (m + 2) = c * (F2 - 2 * F1 + F0) := by
    unfold A
    have : F2 - 2 * F1 + F0 = ∑ g ∈ range (r + 1),
        w r θ g * (D k m (f g + 2) - 2 * D k m (f g + 1) + D k m (f g)) := by
      simp only [F2, F1, F0, Finset.mul_sum, ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun g _ => ?_
      ring
    rw [this]
    congr 1; refine Finset.sum_congr rfl fun g _ => ?_
    rw [D_succ, D_succ, D_succ]
    have e : f g + 1 + 1 = f g + 2 := by ring
    rw [e]; ring
  have h0 : A k t r θ f m = c * F0 := rfl
  rw [h0, h1, h2]
  have : c * F0 * (c * (F2 - 2 * F1 + F0)) - (c * (F1 - F0)) ^ 2 = c ^ 2 * (F0 * F2 - F1 ^ 2) := by ring
  have hc2 : 0 ≤ c ^ 2 := sq_nonneg c
  nlinarith [mul_nonneg hc2 (sub_nonneg.2 key)]

theorem lam_step (ht : 1 ≤ t) (hθ0 : 0 ≤ θ) (hθ1 : θ ≤ 1) (ha0 : 0 ≤ a) (ha1 : a ≤ 1)
    (hf0 : f 0 = 0) (hfs : ∀ g, f (g + 1) = 1 + a * f g) {m : ℕ} (hm1 : 1 ≤ m) (hmk : m + 2 ≤ k) :
    lam k t r θ f (m + 1) ≤ ((m : ℝ) + 1) / ((m : ℝ) + 2) * lam k t r θ f m ∧
      ((m : ℝ) + 1) / ((m : ℝ) + 2) * lam k t r θ f m < lam k t r θ f m := by
  have hA0 := A_pos k t r ht hθ0 hθ1 ha0 hf0 hfs hm1 (by omega)
  have hA1 := A_pos k t r ht hθ0 hθ1 ha0 hf0 hfs (m := m + 1) (by omega) (by omega)
  have hlc := A_logconcave k t r ht hθ0 hθ1 ha0 ha1 hf0 hfs hm1 hmk
  unfold lam
  set A0 := A k t r θ f m
  set A1 := A k t r θ f (m + 1)
  set A2 := A k t r θ f (m + 1 + 1)
  have hm0 : (0 : ℝ) ≤ m := Nat.cast_nonneg m
  constructor
  · have e : ((↑(m + 1) : ℝ) + 1) = (m : ℝ) + 2 := by push_cast; ring
    rw [e, div_le_iff₀ (by positivity)]
    have : (m : ℝ) + 1 ≠ 0 := by positivity
    field_simp
    nlinarith [hlc]
  · have hl : 0 < A1 / (((m : ℝ) + 1) * A0) := by positivity
    have : ((m : ℝ) + 1) / ((m : ℝ) + 2) < 1 := by rw [div_lt_one (by positivity)]; linarith
    nlinarith

/-- λ_1 is the strict (hence unique) maximum of λ_m over 1 ≤ m < k. -/
theorem lam_first_max (ht : 1 ≤ t) (hθ0 : 0 ≤ θ) (hθ1 : θ ≤ 1) (ha0 : 0 ≤ a) (ha1 : a ≤ 1)
    (hf0 : f 0 = 0) (hfs : ∀ g, f (g + 1) = 1 + a * f g) :
    ∀ m, 2 ≤ m → m < k → lam k t r θ f m < lam k t r θ f 1 := by
  intro m hm2 hmk
  induction m, hm2 using Nat.le_induction with
  | base =>
    have := lam_step k t r ht hθ0 hθ1 ha0 ha1 hf0 hfs (m := 1) le_rfl (by omega)
    exact lt_of_le_of_lt this.1 this.2
  | succ n hn ih =>
    have := lam_step k t r ht hθ0 hθ1 ha0 ha1 hf0 hfs (m := n) (by omega) (by omega)
    exact lt_trans (lt_of_le_of_lt this.1 this.2) (ih (by omega))

/-- Bundled statement for any profile f(0)=0, f(g+1)=1+a f(g), 0 ≤ a ≤ 1. -/
theorem pull_ratio_general (ht : 1 ≤ t) (hθ0 : 0 ≤ θ) (hθ1 : θ ≤ 1) (ha0 : 0 ≤ a) (ha1 : a ≤ 1)
    (hf0 : f 0 = 0) (hfs : ∀ g, f (g + 1) = 1 + a * f g) :
    (∀ m, 1 ≤ m → m ≤ k → 0 < A k t r θ f m) ∧
    (∀ m, 1 ≤ m → m + 2 ≤ k →
      A k t r θ f m * A k t r θ f (m + 2) ≤ A k t r θ f (m + 1) ^ 2 ∧
      lam k t r θ f (m + 1) ≤ ((m : ℝ) + 1) / ((m : ℝ) + 2) * lam k t r θ f m ∧
      ((m : ℝ) + 1) / ((m : ℝ) + 2) * lam k t r θ f m < lam k t r θ f m) ∧
    (∀ m, 2 ≤ m → m < k → lam k t r θ f m < lam k t r θ f 1) :=
  ⟨fun _ h1 h2 => A_pos k t r ht hθ0 hθ1 ha0 hf0 hfs h1 h2,
   fun _ h1 h2 => ⟨A_logconcave k t r ht hθ0 hθ1 ha0 ha1 hf0 hfs h1 h2,
     lam_step k t r ht hθ0 hθ1 ha0 ha1 hf0 hfs h1 h2⟩,
   lam_first_max k t r ht hθ0 hθ1 ha0 ha1 hf0 hfs⟩

end General

lemma mu_zero (t : ℕ) : mu t 0 = 0 := by simp [mu]

lemma mu_succ {t : ℕ} (ht : 1 ≤ t) (g : ℕ) : mu t (g + 1) = 1 + (1 - 1 / (t : ℝ)) * mu t g := by
  have h1 : (1 : ℝ) ≤ t := by exact_mod_cast ht
  have : (t : ℝ) ≠ 0 := by linarith
  unfold mu
  rw [pow_succ]
  field_simp
  ring

lemma a_exact_bounds {t : ℕ} (ht : 1 ≤ t) : 0 ≤ 1 - 1 / (t : ℝ) ∧ 1 - 1 / (t : ℝ) ≤ 1 := by
  have h1 : (1 : ℝ) ≤ t := by exact_mod_cast ht
  have h0 : (0 : ℝ) < t := by linarith
  refine ⟨?_, ?_⟩
  · rw [sub_nonneg, div_le_one h0]; exact h1
  · have : 0 ≤ 1 / (t : ℝ) := by positivity
    linarith

/-- Exact form (f = μ): positivity, log-concavity, ratio decay and first-index maximum. -/
theorem pull_ratio_exact (k t r : ℕ) (ht : 1 ≤ t) {θ : ℝ} (hθ0 : 0 ≤ θ) (hθ1 : θ ≤ 1) :
    (∀ m, 1 ≤ m → m ≤ k → 0 < A k t r θ (mu t) m) ∧
    (∀ m, 1 ≤ m → m + 2 ≤ k →
      A k t r θ (mu t) m * A k t r θ (mu t) (m + 2) ≤ A k t r θ (mu t) (m + 1) ^ 2 ∧
      lam k t r θ (mu t) (m + 1) ≤ ((m : ℝ) + 1) / ((m : ℝ) + 2) * lam k t r θ (mu t) m ∧
      ((m : ℝ) + 1) / ((m : ℝ) + 2) * lam k t r θ (mu t) m < lam k t r θ (mu t) m) ∧
    (∀ m, 2 ≤ m → m < k → lam k t r θ (mu t) m < lam k t r θ (mu t) 1) :=
  pull_ratio_general k t r ht hθ0 hθ1 (a_exact_bounds ht).1 (a_exact_bounds ht).2 (mu_zero t)
    (mu_succ ht)

/-- Upper form (f g = g): positivity, log-concavity, ratio decay and first-index maximum. -/
theorem pull_ratio_upper (k t r : ℕ) (ht : 1 ≤ t) {θ : ℝ} (hθ0 : 0 ≤ θ) (hθ1 : θ ≤ 1) :
    (∀ m, 1 ≤ m → m ≤ k → 0 < A k t r θ up m) ∧
    (∀ m, 1 ≤ m → m + 2 ≤ k →
      A k t r θ up m * A k t r θ up (m + 2) ≤ A k t r θ up (m + 1) ^ 2 ∧
      lam k t r θ up (m + 1) ≤ ((m : ℝ) + 1) / ((m : ℝ) + 2) * lam k t r θ up m ∧
      ((m : ℝ) + 1) / ((m : ℝ) + 2) * lam k t r θ up m < lam k t r θ up m) ∧
    (∀ m, 2 ≤ m → m < k → lam k t r θ up m < lam k t r θ up 1) :=
  pull_ratio_general k t r ht hθ0 hθ1 zero_le_one le_rfl (by simp [up])
    (fun g => by simp [up]; ring)

end ITSRPull

#print axioms ITSRPull.pull_ratio_exact
#print axioms ITSRPull.pull_ratio_upper
#print axioms ITSRPull.pull_ratio_general
#print axioms ITSRPull.avg_logconcave
#print axioms ITSRPull.good_D
