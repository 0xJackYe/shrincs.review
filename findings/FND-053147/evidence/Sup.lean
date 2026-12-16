import Mathlib

/-!
# Extremal lists at fixed sum and sum of squares (Claude, 2026-12-15)

Machine-checked core of the classification step for the FORS two-moment question.

* `vieta3`: three distinct roots of a monic cubic determine its coefficients.
* `perturb_down`, `perturb_up`: a nonnegative triple that is not at an end of its feasible
  range of products can be moved, keeping its sum and pairwise sum, to a strictly smaller
  (respectively larger) product. Proof by the intermediate value theorem, no root calculus.
* `move_mem`: such a move keeps a list inside the feasible set.
* `minimizer_triples`, `maximizer_triples`: at a minimizer (maximizer) of any objective that
  strictly increases with the product of every moved triple, no triple can be moved down (up).
* `min_shape`, `max_shape`: those triple conditions force the extremal shapes: among positive
  entries at most one is below the maximum; all entries but the maximum are equal.
* `max_values_unique`: the maximizing shape's values are fixed by (n, m, s).
* `exists_minimizer`, `exists_maximizer`: the feasible set is compact.
* `cubes_tripleMono`: the cube sum satisfies the hypothesis exactly (change = 3 times the
  product change). The coverage objective needs the expansion in README.md (not formal here).
-/

set_option linter.unusedSimpArgs false

namespace Shape

open Finset

/-- Three distinct roots of `t^3 - e1 t^2 + e2 t - e3`. -/
theorem vieta3 (e1 e2 e3 a b c : ℝ) (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c)
    (ha : a ^ 3 - e1 * a ^ 2 + e2 * a - e3 = 0) (hb : b ^ 3 - e1 * b ^ 2 + e2 * b - e3 = 0)
    (hc : c ^ 3 - e1 * c ^ 2 + e2 * c - e3 = 0) :
    a + b + c = e1 ∧ a * b + b * c + c * a = e2 ∧ a * b * c = e3 := by
  have h1 : a ^ 2 + a * b + b ^ 2 - e1 * (a + b) + e2 = 0 := by
    have : (a - b) * (a ^ 2 + a * b + b ^ 2 - e1 * (a + b) + e2) = 0 := by
      linear_combination ha - hb
    rcases mul_eq_zero.mp this with h | h
    · exact absurd (sub_eq_zero.mp h) hab
    · exact h
  have h2 : a ^ 2 + a * c + c ^ 2 - e1 * (a + c) + e2 = 0 := by
    have : (a - c) * (a ^ 2 + a * c + c ^ 2 - e1 * (a + c) + e2) = 0 := by
      linear_combination ha - hc
    rcases mul_eq_zero.mp this with h | h
    · exact absurd (sub_eq_zero.mp h) hac
    · exact h
  have hs : a + b + c = e1 := by
    have : (b - c) * (a + b + c - e1) = 0 := by linear_combination h1 - h2
    rcases mul_eq_zero.mp this with h | h
    · exact absurd (sub_eq_zero.mp h) hbc
    · linarith
  have he2 : a * b + b * c + c * a = e2 := by linear_combination -h1 + (a + b) * hs
  refine ⟨hs, he2, ?_⟩
  subst hs; subst he2
  linear_combination ha

/-- Shifted cubic through the triple. -/
private lemma cubic_expand (x y z t : ℝ) :
    (t - x) * (t - y) * (t - z) =
      t ^ 3 - (x + y + z) * t ^ 2 + (x * y + y * z + z * x) * t - x * y * z := by ring

private lemma cont (x y z ε : ℝ) : Continuous fun t : ℝ => (t - x) * (t - y) * (t - z) + ε := by
  fun_prop

/-- Moving down: if the smallest value is positive and the two largest differ. -/
theorem perturb_down (x y z : ℝ) (hx : 0 < x) (hxy : x ≤ y) (hyz : y < z) :
    ∃ x' y' z' : ℝ, 0 < x' ∧ 0 < y' ∧ 0 < z' ∧ x' + y' + z' = x + y + z ∧
      x' * y' + y' * z' + z' * x' = x * y + y * z + z * x ∧ x' * y' * z' < x * y * z := by
  set g : ℝ → ℝ := fun t => (t - x) * (t - y) * (t - z)
  set ts := (y + z) / 2
  have hy : 0 < y := lt_of_lt_of_le hx hxy
  have hgts : g ts < 0 := by
    have h1 : 0 < ts - x := by simp only [ts]; linarith
    have h2 : 0 < ts - y := by simp only [ts]; linarith
    have h3 : ts - z < 0 := by simp only [ts]; linarith
    have : 0 < (ts - x) * (ts - y) := mul_pos h1 h2
    exact mul_neg_of_pos_of_neg this h3
  have hz : 0 < z := by linarith
  have hxyz : 0 < x * y * z := mul_pos (mul_pos hx hy) hz
  set ε := min (x * y * z) (-g ts) / 2
  have hε : 0 < ε := by simp only [ε]; exact half_pos (lt_min hxyz (by linarith))
  have hε1 : ε < x * y * z := by
    have := min_le_left (x * y * z) (-g ts); simp only [ε]; linarith
  have hε2 : ε < -g ts := by
    have := min_le_right (x * y * z) (-g ts); simp only [ε]; linarith
  set h : ℝ → ℝ := fun t => g t + ε
  have hc : Continuous h := cont x y z ε
  have h0 : h 0 < 0 := by simp only [h, g]; nlinarith
  have hyv : h y = ε := by simp [h, g]
  have htsv : h ts < 0 := by simp only [h]; linarith
  have hzv : h z = ε := by simp [h, g]
  -- root in (0, y)
  obtain ⟨t1, ⟨ht1a, ht1b⟩, ht1⟩ :=
    intermediate_value_Ioo (le_of_lt hy) hc.continuousOn ⟨h0, by rw [hyv]; exact hε⟩
  -- root in (y, ts)
  have hyts : y ≤ ts := by simp only [ts]; linarith
  obtain ⟨t2, ⟨ht2a, ht2b⟩, ht2⟩ :=
    intermediate_value_Ioo' hyts hc.continuousOn ⟨htsv, by rw [hyv]; exact hε⟩
  -- root in (ts, z)
  have htsz : ts ≤ z := by simp only [ts]; linarith
  obtain ⟨t3, ⟨ht3a, ht3b⟩, ht3⟩ :=
    intermediate_value_Ioo htsz hc.continuousOn ⟨htsv, by rw [hzv]; exact hε⟩
  have r : ∀ t, h t = 0 →
      t ^ 3 - (x + y + z) * t ^ 2 + (x * y + y * z + z * x) * t - (x * y * z - ε) = 0 := by
    intro t ht; simp only [h, g] at ht; rw [cubic_expand] at ht; linarith
  obtain ⟨s1, s2, s3⟩ := vieta3 _ _ _ t1 t2 t3 (by linarith) (by linarith) (by linarith)
    (r t1 ht1) (r t2 ht2) (r t3 ht3)
  exact ⟨t1, t2, t3, ht1a, by linarith, by linarith, s1, s2, by linarith⟩

/-- Moving up: if the two smallest values differ. -/
theorem perturb_up (x y z : ℝ) (hx : 0 ≤ x) (hxy : x < y) (hyz : y ≤ z) :
    ∃ x' y' z' : ℝ, 0 < x' ∧ 0 < y' ∧ 0 < z' ∧ x' + y' + z' = x + y + z ∧
      x' * y' + y' * z' + z' * x' = x * y + y * z + z * x ∧ x * y * z < x' * y' * z' := by
  set g : ℝ → ℝ := fun t => (t - x) * (t - y) * (t - z)
  set ts := (x + y) / 2
  have hgts : 0 < g ts := by
    have h1 : 0 < ts - x := by simp only [ts]; linarith
    have h2 : ts - y < 0 := by simp only [ts]; linarith
    have h3 : ts - z < 0 := by simp only [ts]; linarith
    have : (ts - x) * (ts - y) < 0 := mul_neg_of_pos_of_neg h1 h2
    exact mul_pos_of_neg_of_neg this h3
  set ε := g ts / 2
  have hε : 0 < ε := half_pos hgts
  set h : ℝ → ℝ := fun t => g t + -ε
  have hc : Continuous h := cont x y z (-ε)
  have hxv : h x = -ε := by simp [h, g]
  have hyv : h y = -ε := by simp [h, g]
  have hzv : h z = -ε := by simp [h, g]
  have htsv : 0 < h ts := by simp only [h, ε]; linarith
  set R := ε + 1
  have hR : 0 < h (z + R) := by
    have a1 : R ≤ z + R - x := by linarith
    have a2 : R ≤ z + R - y := by linarith
    have hR1 : 1 ≤ R := by simp only [R]; linarith
    have : R * R * R ≤ (z + R - x) * (z + R - y) * (z + R - z) := by
      have hR0 : 0 ≤ R := by linarith
      have := mul_le_mul a1 a2 hR0 (by linarith)
      have h' : z + R - z = R := by ring
      rw [h']
      exact mul_le_mul_of_nonneg_right this hR0
    have : R ≤ R * R * R := by nlinarith
    simp only [h, g]; simp only [R] at *; nlinarith
  have hxts : x ≤ ts := by simp only [ts]; linarith
  obtain ⟨t1, ⟨ht1a, ht1b⟩, ht1⟩ :=
    intermediate_value_Ioo hxts hc.continuousOn ⟨by rw [hxv]; linarith, htsv⟩
  have htsy : ts ≤ y := by simp only [ts]; linarith
  obtain ⟨t2, ⟨ht2a, ht2b⟩, ht2⟩ :=
    intermediate_value_Ioo' htsy hc.continuousOn ⟨by rw [hyv]; linarith, htsv⟩
  have hzR : z ≤ z + R := by simp only [R]; linarith
  obtain ⟨t3, ⟨ht3a, ht3b⟩, ht3⟩ :=
    intermediate_value_Ioo hzR hc.continuousOn ⟨by rw [hzv]; linarith, hR⟩
  have r : ∀ t, h t = 0 →
      t ^ 3 - (x + y + z) * t ^ 2 + (x * y + y * z + z * x) * t - (x * y * z + ε) = 0 := by
    intro t ht; simp only [h, g] at ht; rw [cubic_expand] at ht; linarith
  obtain ⟨s1, s2, s3⟩ := vieta3 _ _ _ t1 t2 t3 (by linarith) (by linarith) (by linarith)
    (r t1 ht1) (r t2 ht2) (r t3 ht3)
  exact ⟨t1, t2, t3, by linarith, by linarith, by linarith, s1, s2, by linarith⟩

/-! ### Lists -/

variable {n : ℕ}

/-- Nonnegative lists with sum `m` and sum of squares `s`. -/
def Feas (m s : ℝ) : Set (Fin n → ℝ) :=
  {p | (∀ i, 0 ≤ p i) ∧ ∑ i, p i = m ∧ ∑ i, p i ^ 2 = s}

/-- Replace the values at three positions. -/
def move (p : Fin n → ℝ) (i j k : Fin n) (x y z : ℝ) : Fin n → ℝ :=
  fun l => if l = i then x else if l = j then y else if l = k then z else p l

private lemma move_eq (p : Fin n → ℝ) (i j k : Fin n) (hij : i ≠ j) (hik : i ≠ k) (hjk : j ≠ k)
    (x y z : ℝ) (f : ℝ → ℝ) :
    (fun l => f (move p i j k x y z l) - f (p l)) =
      Pi.single i (f x - f (p i)) + Pi.single j (f y - f (p j)) + Pi.single k (f z - f (p k)) := by
  funext l
  by_cases hi : l = i
  · subst hi; simp [move, Pi.single_apply, hij, hik]
  by_cases hj : l = j
  · subst hj; simp [move, Pi.single_apply, hi, hjk, Ne.symm hij]
  by_cases hk : l = k
  · subst hk; simp [move, Pi.single_apply, hi, hj, Ne.symm hik, Ne.symm hjk]
  simp [move, Pi.single_apply, hi, hj, hk]

private lemma sum_move (p : Fin n → ℝ) (i j k : Fin n) (hij : i ≠ j) (hik : i ≠ k) (hjk : j ≠ k)
    (x y z : ℝ) (f : ℝ → ℝ) :
    ∑ l, f (move p i j k x y z l) =
      ∑ l, f (p l) + (f x - f (p i)) + (f y - f (p j)) + (f z - f (p k)) := by
  have h := congrArg (fun g : Fin n → ℝ => ∑ l, g l) (move_eq p i j k hij hik hjk x y z f)
  simp only [Pi.add_apply, Finset.sum_sub_distrib, Finset.sum_add_distrib, Finset.sum_pi_single',
    Finset.mem_univ, if_true] at h
  linarith

theorem move_mem {m s : ℝ} {p : Fin n → ℝ} (hp : p ∈ Feas m s) {i j k : Fin n}
    (hij : i ≠ j) (hik : i ≠ k) (hjk : j ≠ k) {x y z : ℝ} (hx : 0 ≤ x) (hy : 0 ≤ y) (hz : 0 ≤ z)
    (h1 : x + y + z = p i + p j + p k)
    (h2 : x * y + y * z + z * x = p i * p j + p j * p k + p k * p i) :
    move p i j k x y z ∈ Feas m s := by
  obtain ⟨hnn, hs1, hs2⟩ := hp
  refine ⟨?_, ?_, ?_⟩
  · intro l; simp only [move]; split_ifs <;> first | assumption | exact hnn l
  · have := sum_move p i j k hij hik hjk x y z id
    simp only [id] at this; rw [this, hs1]; linarith
  · have := sum_move p i j k hij hik hjk x y z (fun t => t ^ 2)
    rw [this, hs2]
    have : x ^ 2 + y ^ 2 + z ^ 2 = (p i) ^ 2 + (p j) ^ 2 + (p k) ^ 2 := by
      have e1 : x ^ 2 + y ^ 2 + z ^ 2 = (x + y + z) ^ 2 - 2 * (x * y + y * z + z * x) := by ring
      have e2 : (p i) ^ 2 + (p j) ^ 2 + (p k) ^ 2 =
          (p i + p j + p k) ^ 2 - 2 * (p i * p j + p j * p k + p k * p i) := by ring
      rw [e1, e2, h1, h2]
    linarith

/-- The objective strictly increases with the product of any moved triple. -/
def TripleMono (Φ : (Fin n → ℝ) → ℝ) (m s : ℝ) : Prop :=
  ∀ p ∈ Feas m s, ∀ i j k : Fin n, i ≠ j → i ≠ k → j ≠ k → ∀ x y z : ℝ,
    0 ≤ x → 0 ≤ y → 0 ≤ z → x + y + z = p i + p j + p k →
    x * y + y * z + z * x = p i * p j + p j * p k + p k * p i →
    (x * y * z < p i * p j * p k → Φ (move p i j k x y z) < Φ p) ∧
    (p i * p j * p k < x * y * z → Φ p < Φ (move p i j k x y z))

theorem minimizer_triples {Φ : (Fin n → ℝ) → ℝ} {m s : ℝ} (hT : TripleMono Φ m s)
    {p : Fin n → ℝ} (hp : p ∈ Feas m s) (hmin : ∀ q ∈ Feas m s, Φ p ≤ Φ q)
    (i j k : Fin n) (hij : i ≠ j) (hik : i ≠ k) (hjk : j ≠ k) :
    ¬ (0 < p i ∧ p i ≤ p j ∧ p j < p k) := by
  rintro ⟨h0, h1, h2⟩
  obtain ⟨x, y, z, hx, hy, hz, e1, e2, e3⟩ := perturb_down _ _ _ h0 h1 h2
  have hq := move_mem hp hij hik hjk hx.le hy.le hz.le e1 e2
  have := (hT p hp i j k hij hik hjk x y z hx.le hy.le hz.le e1 e2).1 e3
  exact absurd (hmin _ hq) (not_le.mpr this)

theorem maximizer_triples {Φ : (Fin n → ℝ) → ℝ} {m s : ℝ} (hT : TripleMono Φ m s)
    {p : Fin n → ℝ} (hp : p ∈ Feas m s) (hmax : ∀ q ∈ Feas m s, Φ q ≤ Φ p)
    (i j k : Fin n) (hij : i ≠ j) (hik : i ≠ k) (hjk : j ≠ k) :
    ¬ (p i < p j ∧ p j ≤ p k) := by
  rintro ⟨h1, h2⟩
  obtain ⟨x, y, z, hx, hy, hz, e1, e2, e3⟩ := perturb_up _ _ _ (hp.1 i) h1 h2
  have hq := move_mem hp hij hik hjk hx.le hy.le hz.le e1 e2
  have := (hT p hp i j k hij hik hjk x y z hx.le hy.le hz.le e1 e2).2 e3
  exact absurd (hmax _ hq) (not_le.mpr this)

/-- Minimizing shape: below a maximal entry there is at most one positive entry. -/
theorem min_shape (p : Fin n → ℝ) (k : Fin n) (hk : ∀ l, p l ≤ p k)
    (htr : ∀ i j l : Fin n, i ≠ j → i ≠ l → j ≠ l → ¬ (0 < p i ∧ p i ≤ p j ∧ p j < p l)) :
    ∀ i j : Fin n, i ≠ j → 0 < p i → 0 < p j → p i < p k → p j < p k → False := by
  intro i j hij hi hj hik hjk
  have hik' : i ≠ k := fun h => by rw [h] at hik; exact lt_irrefl _ hik
  have hjk' : j ≠ k := fun h => by rw [h] at hjk; exact lt_irrefl _ hjk
  rcases le_total (p i) (p j) with h | h
  · exact htr i j k hij hik' hjk' ⟨hi, h, hjk⟩
  · exact htr j i k (Ne.symm hij) hjk' hik' ⟨hj, h, hik⟩

/-- Maximizing shape: every entry other than a maximal one has the same value. -/
theorem max_shape (p : Fin n → ℝ) (k : Fin n) (hk : ∀ l, p l ≤ p k)
    (htr : ∀ i j l : Fin n, i ≠ j → i ≠ l → j ≠ l → ¬ (p i < p j ∧ p j ≤ p l)) :
    ∀ i j : Fin n, i ≠ k → j ≠ k → p i = p j := by
  intro i j hik hjk
  by_cases hij : i = j
  · rw [hij]
  rcases lt_trichotomy (p i) (p j) with h | h | h
  · exact absurd ⟨h, hk j⟩ (htr i j k hij hik hjk)
  · exact h
  · exact absurd ⟨h, hk i⟩ (htr j i k (Ne.symm hij) hjk hik)

/-- The maximizing shape's values are fixed by `n`, `m` and `s`. -/
theorem max_values_unique {m s : ℝ} (hn : 2 ≤ n) {p q : Fin n → ℝ} (hp : p ∈ Feas m s)
    (hq : q ∈ Feas m s) (k k' : Fin n) (hk : ∀ l, p l ≤ p k) (hk' : ∀ l, q l ≤ q k')
    {a a' : ℝ} (ha : ∀ i, i ≠ k → p i = a) (ha' : ∀ i, i ≠ k' → q i = a')
    (hka : a ≤ p k) (hka' : a' ≤ q k') :
    p k = q k' ∧ a = a' := by
  have sum_split : ∀ (r : Fin n → ℝ) (k : Fin n) (c : ℝ), (∀ i, i ≠ k → r i = c) →
      ∀ f : ℝ → ℝ, ∑ i, f (r i) = f (r k) + (n - 1) * f c := by
    intro r k c hc f
    rw [← Finset.add_sum_erase _ _ (Finset.mem_univ k)]
    have : ∑ i ∈ Finset.univ.erase k, f (r i) = ∑ i ∈ Finset.univ.erase k, f c := by
      apply Finset.sum_congr rfl; intro i hi; rw [hc i (Finset.ne_of_mem_erase hi)]
    rw [this, Finset.sum_const, Finset.card_erase_of_mem (Finset.mem_univ k), Finset.card_univ,
      Fintype.card_fin, nsmul_eq_mul]
    have : (1 : ℕ) ≤ n := by omega
    push_cast [this]; ring
  have hn' : (1 : ℝ) < n := by exact_mod_cast hn
  have p1 := sum_split p k a ha id; have p2 := sum_split p k a ha (fun t => t ^ 2)
  have q1 := sum_split q k' a' ha' id; have q2 := sum_split q k' a' ha' (fun t => t ^ 2)
  simp only [id] at p1 q1
  rw [hp.2.1] at p1; rw [hq.2.1] at q1; rw [hp.2.2] at p2; rw [hq.2.2] at q2
  -- with b = top value: m = b + (n-1) a, s = b^2 + (n-1) a^2, b >= a
  set b := p k; set b' := q k'
  have hb : (m - b) ^ 2 + (n - 1) * b ^ 2 = (n - 1) * s := by rw [p1, p2]; ring
  have hb' : (m - b') ^ 2 + (n - 1) * b' ^ 2 = (n - 1) * s := by rw [q1, q2]; ring
  have lb : m ≤ n * b := by
    have : (n - 1 : ℝ) * a ≤ (n - 1) * b := mul_le_mul_of_nonneg_left hka (by linarith)
    linarith
  have lb' : m ≤ n * b' := by
    have : (n - 1 : ℝ) * a' ≤ (n - 1) * b' := mul_le_mul_of_nonneg_left hka' (by linarith)
    linarith
  have key : ∀ u v : ℝ, m ≤ n * u → u < v →
      (m - u) ^ 2 + (n - 1) * u ^ 2 < (m - v) ^ 2 + (n - 1) * v ^ 2 := by
    intro u v hu huv
    have e : (m - v) ^ 2 + (n - 1) * v ^ 2 - ((m - u) ^ 2 + (n - 1) * u ^ 2)
        = (v - u) * (n * (u + v) - 2 * m) := by ring
    nlinarith [mul_pos (show 0 < v - u by linarith) (show 0 < n * (u + v) - 2 * m by nlinarith)]
  have hbb : b = b' := by
    rcases lt_trichotomy b b' with h | h | h
    · have := key b b' lb h; linarith
    · exact h
    · have := key b' b lb' h; linarith
  refine ⟨hbb, ?_⟩
  have : (n - 1 : ℝ) * a = (n - 1) * a' := by linarith
  exact mul_left_cancel₀ (by linarith) this

/-- The feasible set is compact, so every continuous objective has extremal lists. -/
theorem feas_compact (m s : ℝ) : IsCompact (Feas (n := n) m s) := by
  have hsub : Feas (n := n) m s ⊆ Set.Icc (fun _ => (0 : ℝ)) (fun _ => max m 0) := by
    intro p hp
    refine ⟨fun i => hp.1 i, fun i => ?_⟩
    have : p i ≤ ∑ l, p l :=
      Finset.single_le_sum (fun l _ => hp.1 l) (Finset.mem_univ i)
    rw [hp.2.1] at this; exact le_trans this (le_max_left _ _)
  refine isCompact_Icc.of_isClosed_subset ?_ hsub
  have c1 : IsClosed {p : Fin n → ℝ | ∀ i, 0 ≤ p i} := by
    simp only [Set.ofPred_forall]; exact isClosed_iInter fun i => isClosed_le continuous_const (continuous_apply i)
  have c2 : IsClosed {p : Fin n → ℝ | ∑ i, p i = m} :=
    isClosed_eq (continuous_finsetSum _ fun i _ => continuous_apply i) continuous_const
  have c3 : IsClosed {p : Fin n → ℝ | ∑ i, p i ^ 2 = s} :=
    isClosed_eq (continuous_finsetSum _ fun i _ => (continuous_apply i).pow 2) continuous_const
  exact (c1.inter (c2.inter c3))

theorem exists_minimizer {Φ : (Fin n → ℝ) → ℝ} (hΦ : Continuous Φ) {m s : ℝ}
    {p : Fin n → ℝ} (hp : p ∈ Feas m s) :
    ∃ p₀ ∈ Feas m s, ∀ q ∈ Feas m s, Φ p₀ ≤ Φ q :=
  (feas_compact m s).exists_isMinOn ⟨p, hp⟩ hΦ.continuousOn

theorem exists_maximizer {Φ : (Fin n → ℝ) → ℝ} (hΦ : Continuous Φ) {m s : ℝ}
    {p : Fin n → ℝ} (hp : p ∈ Feas m s) :
    ∃ p₀ ∈ Feas m s, ∀ q ∈ Feas m s, Φ q ≤ Φ p₀ :=
  (feas_compact m s).exists_isMaxOn ⟨p, hp⟩ hΦ.continuousOn

/-- The cube sum changes by exactly three times the change in the moved triple's product. -/
theorem cubes_tripleMono (m s : ℝ) : TripleMono (n := n) (fun p => ∑ i, p i ^ 3) m s := by
  intro p _ i j k hij hik hjk x y z _ _ _ h1 h2
  have hc := sum_move p i j k hij hik hjk x y z (fun t => t ^ 3)
  have id3 : ∀ a b c : ℝ, a ^ 3 + b ^ 3 + c ^ 3 =
      (a + b + c) ^ 3 - 3 * (a + b + c) * (a * b + b * c + c * a) + 3 * (a * b * c) := by
    intro a b c; ring
  have ex := id3 x y z
  rw [h1, h2] at ex
  have ep := id3 (p i) (p j) (p k)
  constructor <;> intro h <;> dsimp only <;> rw [hc] <;> linarith

end Shape



/-!
# The coverage objective under a triple move (Claude, 2026-12-15)

`H p = Lin g (∏ i, ((1 - p i) + p i X))`, where `Lin g` sends `X^j` to `g j`. This is the
expectation of `g` at a sum of independent Bernoulli trials with probabilities `p`. The probability
generating polynomial is the product.

`H_move`: replacing three distinct entries by a triple with the same sum and pairwise sum changes
`H` by exactly (change in product) × `Lin g ((X-1)^3 * rest)`, where `rest` is the product over
the other entries. `Lin_cube` identifies that factor with `∑ j, P(rest = j) Δ³g(j)`, the
expected third difference.

`coverage_tripleMono`: if that factor exceeds `c` for every triple of every feasible list, then
`3H − c·(cube sum)` satisfies `TripleMono`, so `Shape.minimizer_triples` and `Shape.min_shape` apply.
Bounds on the factor (54000 by the question's route, `δ³g(0)` sharply) are proved numerically in
`TwoMoments.lean`. The probabilistic step that turns them into the factor bound for every rest
law (`P(Y=0) ≥ 1 - E Y`, `P(Y ≥ 24) ≤ e_24 ≤ m^24/24!`) is not formal here.
-/

open Polynomial Finset

namespace Coverage3

noncomputable section

/-- The linear functional `X^j ↦ g j`. -/
def Lin (g : ℕ → ℝ) : ℝ[X] →ₗ[ℝ] ℝ := Polynomial.lsum fun j => g j • LinearMap.id

lemma Lin_monomial (g : ℕ → ℝ) (j : ℕ) (a : ℝ) : Lin g (monomial j a) = a * g j := by
  simp [Lin, Polynomial.lsum_apply, Polynomial.sum_monomial_index, mul_comm]

lemma Lin_X_pow (g : ℕ → ℝ) (j : ℕ) : Lin g (X ^ j) = g j := by
  rw [← monomial_one_right_eq_X_pow, Lin_monomial, one_mul]

lemma Lin_C_mul (g : ℕ → ℝ) (a : ℝ) (Q : ℝ[X]) : Lin g (C a * Q) = a * Lin g Q := by
  rw [C_mul', map_smul, smul_eq_mul]

/-- Bernoulli factor. -/
def fac (a : ℝ) : ℝ[X] := C (1 - a) + C a * X

def gen {n : ℕ} (p : Fin n → ℝ) : ℝ[X] := ∏ i, fac (p i)

def H {n : ℕ} (g : ℕ → ℝ) (p : Fin n → ℝ) : ℝ := Lin g (gen p)

abbrev move {n : ℕ} := @Shape.move n

def others {n : ℕ} (i j k : Fin n) : Finset (Fin n) := ((univ.erase i).erase j).erase k

def rest {n : ℕ} (p : Fin n → ℝ) (i j k : Fin n) : ℝ[X] := ∏ l ∈ others i j k, fac (p l)

lemma split {n : ℕ} (F : Fin n → ℝ[X]) (i j k : Fin n) (hij : i ≠ j) (hik : i ≠ k)
    (hjk : j ≠ k) : ∏ l, F l = F i * F j * F k * ∏ l ∈ others i j k, F l := by
  have hi : i ∈ (univ : Finset (Fin n)) := mem_univ i
  have hj : j ∈ (univ : Finset (Fin n)).erase i := mem_erase.mpr ⟨Ne.symm hij, mem_univ j⟩
  have hk : k ∈ ((univ : Finset (Fin n)).erase i).erase j :=
    mem_erase.mpr ⟨Ne.symm hjk, mem_erase.mpr ⟨Ne.symm hik, mem_univ k⟩⟩
  rw [← mul_prod_erase _ _ hi, ← mul_prod_erase _ _ hj, ← mul_prod_erase _ _ hk, others]
  ring

lemma triple (x y z : ℝ) :
    fac x * fac y * fac z =
      1 + C (x + y + z) * (X - 1) + C (x * y + y * z + z * x) * (X - 1) ^ 2
        + C (x * y * z) * (X - 1) ^ 3 := by
  simp only [fac, map_add, map_mul, map_sub, map_one]
  ring

theorem H_move {n : ℕ} (g : ℕ → ℝ) (p : Fin n → ℝ) (i j k : Fin n) (hij : i ≠ j)
    (hik : i ≠ k) (hjk : j ≠ k) (x y z : ℝ) (h1 : x + y + z = p i + p j + p k)
    (h2 : x * y + y * z + z * x = p i * p j + p j * p k + p k * p i) :
    H g (move p i j k x y z) - H g p =
      (x * y * z - p i * p j * p k) * Lin g ((X - 1) ^ 3 * rest p i j k) := by
  have hrest : ∏ l ∈ others i j k, fac (move p i j k x y z l) = rest p i j k := by
    apply prod_congr rfl
    intro l hl
    simp only [others, mem_erase] at hl
    obtain ⟨hlk, hlj, hli, _⟩ := hl
    simp [move, Shape.move, hli, hlj, hlk]
  have mi : move p i j k x y z i = x := by simp [move, Shape.move]
  have mj : move p i j k x y z j = y := by simp [move, Shape.move, Ne.symm hij]
  have mk : move p i j k x y z k = z := by simp [move, Shape.move, Ne.symm hik, Ne.symm hjk]
  unfold H gen
  rw [split (fun l => fac (move p i j k x y z l)) i j k hij hik hjk,
    split (fun l => fac (p l)) i j k hij hik hjk]
  simp only [mi, mj, mk, hrest]
  rw [triple, triple, h1, h2, ← map_sub, ← Lin_C_mul]
  unfold rest
  congr 1
  rw [map_sub]
  ring

/-- `Lin g (X^j (X-1)^3)` is the third forward difference of `g` at `j`. -/
lemma Lin_diff3 (g : ℕ → ℝ) (j : ℕ) :
    Lin g (X ^ j * (X - 1) ^ 3) = g (j + 3) - 3 * g (j + 2) + 3 * g (j + 1) - g j := by
  have e : (X ^ j * (X - 1) ^ 3 : ℝ[X]) =
      X ^ (j + 3) - C 3 * X ^ (j + 2) + C 3 * X ^ (j + 1) - X ^ j := by
    simp only [map_ofNat]; ring
  rw [e, map_sub, map_add, map_sub, Lin_C_mul, Lin_C_mul, Lin_X_pow, Lin_X_pow, Lin_X_pow,
    Lin_X_pow]

/-- The factor is the expected third difference under the rest's law. -/
theorem Lin_cube (g : ℕ → ℝ) (R : ℝ[X]) :
    Lin g ((X - 1) ^ 3 * R) =
      ∑ j ∈ range (R.natDegree + 1),
        R.coeff j * (g (j + 3) - 3 * g (j + 2) + 3 * g (j + 1) - g j) := by
  conv_lhs => rw [R.as_sum_range_C_mul_X_pow, Finset.mul_sum, map_sum]
  apply sum_congr rfl
  intro j _
  rw [show (X - 1) ^ 3 * (C (R.coeff j) * X ^ j) = C (R.coeff j) * (X ^ j * (X - 1) ^ 3) by ring,
    Lin_C_mul, Lin_diff3]

/-- The cube sum's change under the same move. -/
theorem cubes_move {n : ℕ} (p : Fin n → ℝ) (i j k : Fin n) (hij : i ≠ j) (hik : i ≠ k)
    (hjk : j ≠ k) (x y z : ℝ) (h1 : x + y + z = p i + p j + p k)
    (h2 : x * y + y * z + z * x = p i * p j + p j * p k + p k * p i) :
    ∑ l, move p i j k x y z l ^ 3 - ∑ l, p l ^ 3 = 3 * (x * y * z - p i * p j * p k) := by
  have sp : ∀ F : Fin n → ℝ, ∑ l, F l = F i + F j + F k + ∑ l ∈ others i j k, F l := by
    intro F
    have hj : j ∈ (univ : Finset (Fin n)).erase i := mem_erase.mpr ⟨Ne.symm hij, mem_univ j⟩
    have hk : k ∈ ((univ : Finset (Fin n)).erase i).erase j :=
      mem_erase.mpr ⟨Ne.symm hjk, mem_erase.mpr ⟨Ne.symm hik, mem_univ k⟩⟩
    rw [← add_sum_erase _ _ (mem_univ i), ← add_sum_erase _ _ hj, ← add_sum_erase _ _ hk, others]
    ring
  have hrest : ∑ l ∈ others i j k, move p i j k x y z l ^ 3 = ∑ l ∈ others i j k, p l ^ 3 := by
    apply sum_congr rfl
    intro l hl
    simp only [others, mem_erase] at hl
    obtain ⟨hlk, hlj, hli, _⟩ := hl
    simp [move, Shape.move, hli, hlj, hlk]
  rw [sp (fun l => move p i j k x y z l ^ 3), sp (fun l => p l ^ 3), hrest]
  simp only [move, Shape.move, if_pos rfl, if_neg (Ne.symm hij), if_neg (Ne.symm hik), if_neg (Ne.symm hjk),
    if_true]
  have id3 : ∀ a b c : ℝ, a ^ 3 + b ^ 3 + c ^ 3 =
      (a + b + c) ^ 3 - 3 * (a + b + c) * (a * b + b * c + c * a) + 3 * (a * b * c) := by
    intro a b c; ring
  have ex := id3 x y z
  rw [h1, h2] at ex
  have ep := id3 (p i) (p j) (p k)
  linarith

/-- If the expected third difference of every rest exceeds `c`, then `3H - c C` increases
strictly with the product of every moved triple. -/
theorem coverage_tripleMono {n : ℕ} (g : ℕ → ℝ) (c : ℝ) (p : Fin n → ℝ) (i j k : Fin n)
    (hij : i ≠ j) (hik : i ≠ k) (hjk : j ≠ k) (x y z : ℝ) (h1 : x + y + z = p i + p j + p k)
    (h2 : x * y + y * z + z * x = p i * p j + p j * p k + p k * p i)
    (hK : c < Lin g ((X - 1) ^ 3 * rest p i j k)) :
    let Φ := fun q : Fin n → ℝ => 3 * H g q - c * ∑ l, q l ^ 3
    (x * y * z < p i * p j * p k → Φ (move p i j k x y z) < Φ p) ∧
    (p i * p j * p k < x * y * z → Φ p < Φ (move p i j k x y z)) := by
  intro Φ
  have hH := H_move g p i j k hij hik hjk x y z h1 h2
  have hC := cubes_move p i j k hij hik hjk x y z h1 h2
  have key : Φ (move p i j k x y z) - Φ p =
      3 * (x * y * z - p i * p j * p k) * (Lin g ((X - 1) ^ 3 * rest p i j k) - c) := by
    simp only [Φ]; linear_combination 3 * hH - c * hC
  constructor
  · intro h
    have : 3 * (x * y * z - p i * p j * p k) * (Lin g ((X - 1) ^ 3 * rest p i j k) - c) < 0 :=
      mul_neg_of_neg_of_pos (by linarith) (by linarith)
    linarith
  · intro h
    have : 0 < 3 * (x * y * z - p i * p j * p k) * (Lin g ((X - 1) ^ 3 * rest p i j k) - c) :=
      mul_pos (by linarith) (by linarith)
    linarith

end

end Coverage3


/-! # Tail bounds for sums of independent Bernoulli trials, and the end-to-end lower comparison -/

namespace Tail

open Polynomial Finset Coverage3

lemma coeff_mul_fac (R : ℝ[X]) (a : ℝ) (j : ℕ) :
    (R * fac a).coeff j = R.coeff j * (1 - a) + (if j = 0 then 0 else R.coeff (j - 1) * a) := by
  have : R * fac a = R * C (1 - a) + (R * X) * C a := by simp only [fac]; ring
  rw [this, coeff_add, coeff_mul_C, coeff_mul_C]
  cases j with
  | zero => simp
  | succ j => simp [coeff_mul_X]

/-- Products of Bernoulli factors with probabilities in [0,1] have nonnegative coefficients. -/
lemma coeff_nonneg {ι : Type*} (S : Finset ι) (p : ι → ℝ) (h0 : ∀ l ∈ S, 0 ≤ p l)
    (h1 : ∀ l ∈ S, p l ≤ 1) : ∀ j, 0 ≤ (∏ l ∈ S, fac (p l)).coeff j := by
  classical
  induction S using Finset.induction_on with
  | empty => intro j; simp [coeff_one]; split_ifs <;> norm_num
  | insert a S ha ih =>
    intro j
    rw [prod_insert ha, mul_comm, coeff_mul_fac]
    have hp0 := h0 a (mem_insert_self a S); have hp1 := h1 a (mem_insert_self a S)
    have ih' := ih (fun l hl => h0 l (mem_insert_of_mem hl)) (fun l hl => h1 l (mem_insert_of_mem hl))
    have t1 : 0 ≤ (∏ l ∈ S, fac (p l)).coeff j * (1 - p a) := mul_nonneg (ih' j) (by linarith)
    split_ifs
    · linarith
    · nlinarith [ih' (j - 1)]

/-- `P(Y = 0) ≥ 1 - E[Y]`. -/
lemma coeff_zero_ge {ι : Type*} (S : Finset ι) (p : ι → ℝ) (h0 : ∀ l ∈ S, 0 ≤ p l)
    (h1 : ∀ l ∈ S, p l ≤ 1) : 1 - ∑ l ∈ S, p l ≤ (∏ l ∈ S, fac (p l)).coeff 0 := by
  classical
  induction S using Finset.induction_on with
  | empty => simp
  | insert a S ha ih =>
    rw [prod_insert ha, mul_comm, coeff_mul_fac, sum_insert ha]
    simp only [if_true, add_zero]
    have hp0 := h0 a (mem_insert_self a S); have hp1 := h1 a (mem_insert_self a S)
    have ih' := ih (fun l hl => h0 l (mem_insert_of_mem hl)) (fun l hl => h1 l (mem_insert_of_mem hl))
    have hs : 0 ≤ ∑ l ∈ S, p l := sum_nonneg fun l hl => h0 l (mem_insert_of_mem hl)
    nlinarith [mul_le_mul_of_nonneg_right ih' (show 0 ≤ 1 - p a by linarith)]

lemma bernoulli_pow (s q : ℝ) (hs : 0 ≤ s) (hq : 0 ≤ q) (r : ℕ) :
    s ^ (r + 1) + (r + 1) * s ^ r * q ≤ (s + q) ^ (r + 1) := by
  induction r with
  | zero => simp
  | succ r ih =>
    have e : (s + q) ^ (r + 1 + 1) = (s + q) * (s + q) ^ (r + 1) := by ring
    rw [e]
    have hsr : 0 ≤ s ^ r := pow_nonneg hs r
    have h2 : 0 ≤ s + q := by linarith
    have hm := mul_le_mul_of_nonneg_left ih h2
    have key : s ^ (r + 1 + 1) + ((r : ℝ) + 1 + 1) * s ^ (r + 1) * q + ((r : ℝ) + 1) * s ^ r * q ^ 2
        = (s + q) * (s ^ (r + 1) + ((r : ℝ) + 1) * s ^ r * q) := by ring
    have hnn : 0 ≤ ((r : ℝ) + 1) * s ^ r * q ^ 2 := by positivity
    push_cast
    linarith

/-- Tail bound: for every cutoff `B` and order `r`, `∑_{j<B, r ≤ j} P(Y = j) ≤ E[Y]^r / r!`. -/
lemma tail_le {ι : Type*} (S : Finset ι) (p : ι → ℝ) (h0 : ∀ l ∈ S, 0 ≤ p l)
    (h1 : ∀ l ∈ S, p l ≤ 1) : ∀ r B : ℕ,
    ∑ j ∈ range B, (if r ≤ j then (∏ l ∈ S, fac (p l)).coeff j else 0)
      ≤ (∑ l ∈ S, p l) ^ r / (r.factorial : ℝ) := by
  classical
  induction S using Finset.induction_on with
  | empty =>
    intro r B
    cases r with
    | zero =>
      simp only [prod_empty, sum_empty, pow_zero, Nat.factorial_zero, Nat.cast_one, div_one,
        zero_le, if_true]
      cases B with
      | zero => simp
      | succ B =>
        rw [sum_range_succ']
        simp [coeff_one]
    | succ r =>
      simp only [prod_empty, sum_empty]
      rw [zero_pow (Nat.succ_ne_zero r), zero_div]
      apply le_of_eq
      apply sum_eq_zero
      intro j _
      split_ifs with h
      · rw [coeff_one]; split_ifs <;> first | rfl | omega
      · rfl
  | insert a S ha ih =>
    have hp0 := h0 a (mem_insert_self a S); have hp1 := h1 a (mem_insert_self a S)
    have ih' := ih (fun l hl => h0 l (mem_insert_of_mem hl)) (fun l hl => h1 l (mem_insert_of_mem hl))
    have hnn := coeff_nonneg S p (fun l hl => h0 l (mem_insert_of_mem hl))
      (fun l hl => h1 l (mem_insert_of_mem hl))
    have hs : 0 ≤ ∑ l ∈ S, p l := sum_nonneg fun l hl => h0 l (mem_insert_of_mem hl)
    set R := ∏ l ∈ S, fac (p l)
    intro r B
    rw [prod_insert ha, mul_comm, sum_insert ha]
    -- termwise: new coefficient = R_j (1-p) + [j ≥ 1] R_{j-1} p
    have split_sum : ∑ j ∈ range B, (if r ≤ j then (R * fac (p a)).coeff j else 0) =
        (1 - p a) * ∑ j ∈ range B, (if r ≤ j then R.coeff j else 0) +
        p a * ∑ j ∈ range B, (if r ≤ j ∧ 1 ≤ j then R.coeff (j - 1) else 0) := by
      rw [mul_sum, mul_sum, ← sum_add_distrib]
      apply sum_congr rfl; intro j _
      rw [coeff_mul_fac]
      by_cases hr : r ≤ j
      · by_cases hj : j = 0
        · subst hj; simp [hr]; ring
        · have : 1 ≤ j := Nat.one_le_iff_ne_zero.mpr hj
          simp [hr, hj, this]; ring
      · simp [hr]
    rw [split_sum]
    -- shifted sum is a tail of order r-1 (or of order 0 when r = 0)
    have shift : ∑ j ∈ range B, (if r ≤ j ∧ 1 ≤ j then R.coeff (j - 1) else 0) ≤
        (∑ l ∈ S, p l) ^ (r - 1) / ((r - 1).factorial : ℝ) := by
      cases B with
      | zero => simp; positivity
      | succ B =>
        rw [sum_range_succ']
        simp only [Nat.le_zero, Nat.not_succ_le_zero, and_false, if_false, add_zero,
          Nat.succ_sub_one, Nat.one_le_iff_ne_zero, ne_eq, Nat.succ_ne_zero, not_false_eq_true,
          and_true]
        calc ∑ i ∈ range B, (if r ≤ i + 1 then R.coeff i else 0)
            = ∑ i ∈ range B, (if r - 1 ≤ i then R.coeff i else 0) := by
              apply sum_congr rfl; intro i _
              have : (r ≤ i + 1) ↔ (r - 1 ≤ i) := by omega
              simp only [this]
          _ ≤ _ := ih' (r - 1) B
    have main := ih' r B
    have hpos : 0 ≤ ∑ j ∈ range B, (if r ≤ j then R.coeff j else 0) :=
      sum_nonneg fun j _ => by split_ifs <;> first | exact hnn j | exact le_refl 0
    cases r with
    | zero =>
      simp only [pow_zero, Nat.factorial_zero, Nat.cast_one, div_one, zero_tsub] at main shift ⊢
      nlinarith
    | succ r =>
      simp only [Nat.succ_sub_one] at shift
      have hf : ((r + 1).factorial : ℝ) = (r + 1) * (r.factorial : ℝ) := by
        push_cast [Nat.factorial_succ]; ring
      have hfp : (0 : ℝ) < r.factorial := by exact_mod_cast Nat.factorial_pos r
      have b := bernoulli_pow (∑ l ∈ S, p l) (p a) hs hp0 r
      have hden : (0 : ℝ) < ((r : ℝ) + 1) * (r.factorial : ℝ) := by positivity
      rw [hf, le_div_iff₀ hden] at main ⊢
      rw [le_div_iff₀ hfp] at shift
      set A := ∑ j ∈ range B, if r + 1 ≤ j then R.coeff j else 0
      set Sh := ∑ j ∈ range B, if r + 1 ≤ j ∧ 1 ≤ j then R.coeff (j - 1) else 0
      set t := ∑ l ∈ S, p l
      have e1 : (1 - p a) * A * (((r : ℝ) + 1) * (r.factorial : ℝ)) ≤ t ^ (r + 1) := by
        have : (1 - p a) * A ≤ A := by nlinarith
        nlinarith [mul_le_mul_of_nonneg_right this hden.le]
      have e2 : p a * Sh * (((r : ℝ) + 1) * (r.factorial : ℝ)) ≤ p a * ((r : ℝ) + 1) * t ^ r := by
        have := mul_le_mul_of_nonneg_left shift (show (0:ℝ) ≤ p a * ((r : ℝ) + 1) by positivity)
        nlinarith [this]
      have e3 : (p a + t) ^ (r + 1) = (t + p a) ^ (r + 1) := by ring
      rw [e3]
      nlinarith [e1, e2, b]

end Tail

namespace Final

open Polynomial Finset Coverage3 Shape

/-- The coverage weights of the question: `g j = (d (1 - (1 - 1/d)^j))^10`, `d = 8192`. -/
def gq (j : ℕ) : ℚ := ((8192 : ℚ) * (1 - (8191 / 8192) ^ j)) ^ 10
noncomputable def g (j : ℕ) : ℝ := (gq j : ℝ)
def D3q (j : ℕ) : ℚ := gq (j + 3) - 3 * gq (j + 2) + 3 * gq (j + 1) - gq j

lemma D3q_pos41 : (List.range 41).all (fun j => decide (0 < D3q j)) = true := by decide +kernel

lemma D3q_pos : (List.range 24).all (fun j => decide (0 < D3q j)) = true := by decide +kernel

lemma D3_pos (j : ℕ) (hj : j < 24) : 0 < g (j + 3) - 3 * g (j + 2) + 3 * g (j + 1) - g j := by
  have h := List.all_eq_true.mp D3q_pos j (List.mem_range.mpr hj)
  have : (0 : ℚ) < D3q j := of_decide_eq_true h
  have e : g (j + 3) - 3 * g (j + 2) + 3 * g (j + 1) - g j = ((D3q j : ℚ) : ℝ) := by
    simp only [g, D3q]; push_cast; ring
  rw [e]; exact_mod_cast this

lemma g_bounds (j : ℕ) : 0 ≤ g j ∧ g j ≤ 8192 ^ 10 := by
  have hq0 : (0 : ℝ) ≤ (8191 / 8192) ^ j := by positivity
  have hq1 : ((8191 : ℝ) / 8192) ^ j ≤ 1 := pow_le_one₀ (by norm_num) (by norm_num)
  have e : g j = ((8192 : ℝ) * (1 - (8191 / 8192) ^ j)) ^ 10 := by simp [g, gq]
  rw [e]
  constructor
  · apply pow_nonneg; nlinarith
  · apply pow_le_pow_left₀ (by nlinarith); nlinarith

lemma D3_ge (j : ℕ) : -(4 * 8192 ^ 10) ≤ g (j + 3) - 3 * g (j + 2) + 3 * g (j + 1) - g j := by
  have a := g_bounds (j + 3); have b := g_bounds (j + 2); have c := g_bounds (j + 1)
  have e := g_bounds j
  nlinarith

/-- The constant step, exact rational arithmetic. -/
lemma numeric : (54000 : ℚ) < 31 / 32 * D3q 0 - 4 * 8192 ^ 10 * ((1 / 32) ^ 24 / 620448401733239439360000) := by
  decide +kernel

lemma fact24 : ((Nat.factorial 24 : ℕ) : ℝ) = 620448401733239439360000 := by
  norm_num [Nat.factorial]

/-- Every law of the remaining trials with mean at most 1/32 gives a factor above 54000. -/
theorem factor_gt {ι : Type*} (S : Finset ι) (p : ι → ℝ) (h0 : ∀ l ∈ S, 0 ≤ p l)
    (hm : ∑ l ∈ S, p l ≤ 1 / 32) :
    (54000 : ℝ) < Lin g ((X - 1) ^ 3 * ∏ l ∈ S, fac (p l)) := by
  have h1 : ∀ l ∈ S, p l ≤ 1 := fun l hl =>
    le_trans (single_le_sum (fun i hi => h0 i hi) hl) (by linarith)
  set R := ∏ l ∈ S, fac (p l)
  set s := ∑ l ∈ S, p l
  have hs : 0 ≤ s := sum_nonneg h0
  have hnn : ∀ j, 0 ≤ R.coeff j := Tail.coeff_nonneg S p h0 h1
  have hz : 1 - s ≤ R.coeff 0 := Tail.coeff_zero_ge S p h0 h1
  rw [Lin_cube]
  set N := R.natDegree + 1
  set D : ℕ → ℝ := fun j => g (j + 3) - 3 * g (j + 2) + 3 * g (j + 1) - g j
  have term : ∀ j ∈ range N, (if j = 0 then R.coeff 0 * D 0 else 0)
      - (if 24 ≤ j then 4 * 8192 ^ 10 * R.coeff j else 0) ≤ R.coeff j * D j := by
    intro j _
    by_cases hj0 : j = 0
    · subst hj0; simp
    · by_cases h24 : 24 ≤ j
      · simp only [hj0, h24, if_false, if_true, zero_sub]
        have := D3_ge j
        nlinarith [hnn j]
      · simp only [hj0, h24, if_false, sub_zero]
        exact mul_nonneg (hnn j) (le_of_lt (D3_pos j (by omega)))
  have hsum := sum_le_sum term
  rw [sum_sub_distrib] at hsum
  have h0mem : 0 ∈ range N := mem_range.mpr (Nat.succ_pos _)
  simp only [sum_ite_eq', h0mem, if_true] at hsum
  have tail := Tail.tail_le S p h0 h1 24 N
  have tail' : ∑ j ∈ range N, (if 24 ≤ j then 4 * 8192 ^ 10 * R.coeff j else 0)
      ≤ 4 * 8192 ^ 10 * (s ^ 24 / (Nat.factorial 24 : ℝ)) := by
    have e : ∑ j ∈ range N, (if 24 ≤ j then 4 * 8192 ^ 10 * R.coeff j else 0)
        = 4 * 8192 ^ 10 * ∑ j ∈ range N, (if 24 ≤ j then R.coeff j else 0) := by
      rw [mul_sum]; apply sum_congr rfl; intro j _; split_ifs <;> simp
    rw [e]
    exact mul_le_mul_of_nonneg_left tail (by positivity)
  have D0 : 0 < D 0 := D3_pos 0 (by norm_num)
  have hs24 : s ^ 24 ≤ (1 / 32) ^ 24 := pow_le_pow_left₀ hs hm 24
  have num := numeric
  have numR : (54000 : ℝ) < 31 / 32 * D 0 - 4 * 8192 ^ 10 * ((1 / 32) ^ 24 / 620448401733239439360000) := by
    have e : D 0 = ((D3q 0 : ℚ) : ℝ) := by simp only [D, g, D3q]; push_cast; ring
    have hc : ((54000 : ℚ) : ℝ) < (((31 / 32 * D3q 0 - 4 * 8192 ^ 10 *
        ((1 / 32) ^ 24 / 620448401733239439360000)) : ℚ) : ℝ) := Rat.cast_lt.mpr num
    push_cast at hc
    rw [e]; linarith
  rw [fact24] at tail'
  have hA : (31 / 32) * D 0 ≤ R.coeff 0 * D 0 := by
    apply mul_le_mul_of_nonneg_right _ D0.le; linarith
  have hB : 4 * 8192 ^ 10 * (s ^ 24 / 620448401733239439360000)
      ≤ 4 * 8192 ^ 10 * ((1 / 32) ^ 24 / 620448401733239439360000) := by
    gcongr
  show (54000 : ℝ) < ∑ j ∈ range N, R.coeff j * D j
  set T := ∑ x ∈ range N, (if 24 ≤ x then 4 * 8192 ^ 10 * R.coeff x else 0)
  set c0 : ℝ := 4 * 8192 ^ 10 * ((1 / 32) ^ 24 / 620448401733239439360000)
  have hS : R.coeff 0 * D 0 - T ≤ ∑ i ∈ range N, R.coeff i * D i := hsum
  have hT : T ≤ c0 := le_trans tail' hB
  have A1 : R.coeff 0 * D 0 - c0 ≤ ∑ i ∈ range N, R.coeff i * D i := by
    have := sub_le_sub_left hT (R.coeff 0 * D 0)
    exact le_trans this hS
  have A2 : 31 / 32 * D 0 - c0 ≤ R.coeff 0 * D 0 - c0 := sub_le_sub_right hA c0
  exact lt_of_lt_of_le numR (le_trans A2 A1)

/-- **End to end (lower comparison).** For lists of length `n` with sum `m ≤ 1/32` and sum of
squares `s`, the coverage objective satisfies `3 H − 54000 C` strictly increasing in the product
of every moved triple. Hence it has a minimizer, and every minimizer has the minimizing shape:
below a largest entry there is at most one positive entry. -/
theorem lower_comparison {n : ℕ} {m s : ℝ} (hm : m ≤ 1 / 32) :
    TripleMono (n := n) (fun q => 3 * H g q - 54000 * ∑ l, q l ^ 3) m s := by
  intro p hp i j k hij hik hjk x y z _ _ _ h1 h2
  have hK : (54000 : ℝ) < Lin g ((X - 1) ^ 3 * rest p i j k) := by
    apply factor_gt
    · intro l _; exact hp.1 l
    · calc ∑ l ∈ others i j k, p l ≤ ∑ l, p l :=
            sum_le_sum_of_subset_of_nonneg (subset_univ _) (fun l _ _ => hp.1 l)
        _ = m := hp.2.1
        _ ≤ 1 / 32 := hm
  exact coverage_tripleMono g 54000 p i j k hij hik hjk x y z h1 h2 hK

theorem minimizers_have_shape {n : ℕ} {m s : ℝ} (hm : m ≤ 1 / 32) {p : Fin n → ℝ}
    (hp : p ∈ Feas m s)
    (hmin : ∀ q ∈ Feas (n := n) m s, 3 * H g p - 54000 * ∑ l, p l ^ 3 ≤ 3 * H g q - 54000 * ∑ l, q l ^ 3)
    (k : Fin n) (hk : ∀ l, p l ≤ p k) :
    ∀ i j : Fin n, i ≠ j → 0 < p i → 0 < p j → p i < p k → p j < p k → False :=
  min_shape p k hk (fun i j l hij hil hjl =>
    minimizer_triples (lower_comparison hm) hp hmin i j l hij hil hjl)


/-! ### Continuity of the coverage objective, and the end-to-end inequality -/

lemma coeff_cont {n : ℕ} (S : Finset (Fin n)) (j : ℕ) :
    Continuous fun p : Fin n → ℝ => (∏ l ∈ S, fac (p l)).coeff j := by
  classical
  induction S using Finset.induction_on generalizing j with
  | empty => simp only [prod_empty]; exact continuous_const
  | insert a S ha ih =>
    simp only [prod_insert ha]
    have : (fun p : Fin n → ℝ => (fac (p a) * ∏ l ∈ S, fac (p l)).coeff j) =
        fun p => (∏ l ∈ S, fac (p l)).coeff j * (1 - p a) +
          (if j = 0 then 0 else (∏ l ∈ S, fac (p l)).coeff (j - 1) * p a) := by
      funext p; rw [mul_comm, Tail.coeff_mul_fac]
    rw [this]
    refine ((ih j).mul (continuous_const.sub (continuous_apply a))).add ?_
    split_ifs
    · exact continuous_const
    · exact (ih (j - 1)).mul (continuous_apply a)

lemma natDegree_gen {n : ℕ} (p : Fin n → ℝ) : (gen p).natDegree ≤ n := by
  unfold gen
  calc (∏ i, fac (p i)).natDegree ≤ ∑ i, (fac (p i)).natDegree := natDegree_prod_le _ _
    _ ≤ ∑ _i : Fin n, 1 := by
        apply sum_le_sum; intro i _
        have : fac (p i) = C (p i) * X + C (1 - p i) := by simp only [fac]; ring
        rw [this]; exact natDegree_linear_le
    _ = n := by simp

lemma H_eq_sum {n : ℕ} (p : Fin n → ℝ) :
    H g p = ∑ j ∈ range (n + 1), (gen p).coeff j * g j := by
  unfold H
  conv_lhs => rw [(gen p).as_sum_range' (n + 1) (Nat.lt_succ_of_le (natDegree_gen p))]
  rw [map_sum]
  apply sum_congr rfl; intro j _
  rw [Lin_monomial]

lemma H_cont {n : ℕ} : Continuous fun p : Fin n → ℝ => H g p := by
  have : (fun p : Fin n → ℝ => H g p) = fun p => ∑ j ∈ range (n + 1), (gen p).coeff j * g j := by
    funext p; exact H_eq_sum p
  rw [this]
  exact continuous_finsetSum _ fun j _ => (coeff_cont univ j).mul continuous_const

/-- **End to end.** For every feasible list there is a feasible list `p₀` of the minimizing shape
(below a largest entry at most one positive entry) with
`54000 (C q − C p₀) ≤ 3 (H q − H p₀)` for every feasible `q`. -/
theorem lower_end_to_end {n : ℕ} (hn : 0 < n) {m s : ℝ} (hm : m ≤ 1 / 32) {p : Fin n → ℝ}
    (hp : p ∈ Feas m s) :
    ∃ p₀ ∈ Feas (n := n) m s, (∃ k : Fin n, (∀ l, p₀ l ≤ p₀ k) ∧
        ∀ i j : Fin n, i ≠ j → 0 < p₀ i → 0 < p₀ j → p₀ i < p₀ k → p₀ j < p₀ k → False) ∧
      ∀ q ∈ Feas (n := n) m s,
        54000 * (∑ l, q l ^ 3 - ∑ l, p₀ l ^ 3) ≤ 3 * (H g q - H g p₀) := by
  have hc : Continuous fun q : Fin n → ℝ => 3 * H g q - 54000 * ∑ l, q l ^ 3 :=
    (continuous_const.mul H_cont).sub (continuous_const.mul
      (continuous_finsetSum _ fun l _ => (continuous_apply l).pow 3))
  obtain ⟨p₀, hp₀, hmin⟩ := exists_minimizer hc hp
  have : Nonempty (Fin n) := ⟨⟨0, hn⟩⟩
  obtain ⟨k, hk⟩ := Finite.exists_max p₀
  refine ⟨p₀, hp₀, ⟨k, hk, minimizers_have_shape hm hp₀ hmin k hk⟩, ?_⟩
  intro q hq
  have := hmin q hq
  linarith


/-! ### Upper side: the factor is below 95000 -/

lemma D3_pos41 (j : ℕ) (hj : j < 41) : 0 < g (j + 3) - 3 * g (j + 2) + 3 * g (j + 1) - g j := by
  have h := List.all_eq_true.mp D3q_pos41 j (List.mem_range.mpr hj)
  have : (0 : ℚ) < D3q j := of_decide_eq_true h
  have e : g (j + 3) - 3 * g (j + 2) + 3 * g (j + 1) - g j = ((D3q j : ℚ) : ℝ) := by
    simp only [g, D3q]; push_cast; ring
  rw [e]; exact_mod_cast this

lemma D3_le (j : ℕ) : g (j + 3) - 3 * g (j + 2) + 3 * g (j + 1) - g j ≤ 4 * 8192 ^ 10 := by
  have a := g_bounds (j + 3); have b := g_bounds (j + 2); have c := g_bounds (j + 1)
  have e := g_bounds j
  nlinarith

def ubq : ℚ := ∑ j ∈ range 41, (1 / 32 : ℚ) ^ j / (Nat.factorial j : ℚ) * D3q j
lemma numeric_up : ubq + 4 * 8192 ^ 10 * ((1 / 32 : ℚ) ^ 41 / (Nat.factorial 41 : ℚ)) < 95000 := by
  decide +kernel

theorem factor_lt {ι : Type*} (S : Finset ι) (p : ι → ℝ) (h0 : ∀ l ∈ S, 0 ≤ p l)
    (hm : ∑ l ∈ S, p l ≤ 1 / 32) :
    Lin g ((X - 1) ^ 3 * ∏ l ∈ S, fac (p l)) < 95000 := by
  have h1 : ∀ l ∈ S, p l ≤ 1 := fun l hl =>
    le_trans (single_le_sum (fun i hi => h0 i hi) hl) (by linarith)
  set R := ∏ l ∈ S, fac (p l)
  set s := ∑ l ∈ S, p l
  have hs : 0 ≤ s := sum_nonneg h0
  have hnn : ∀ j, 0 ≤ R.coeff j := Tail.coeff_nonneg S p h0 h1
  -- single coefficients: R_j ≤ s^j / j!
  have hRj : ∀ j, R.coeff j ≤ s ^ j / (Nat.factorial j : ℝ) := by
    intro j
    have t : ∑ i ∈ range (j + 1), (if j ≤ i then R.coeff i else 0) ≤ s ^ j / (Nat.factorial j : ℝ) :=
      Tail.tail_le S p h0 h1 j (j + 1)
    have z : ∑ i ∈ range j, (if j ≤ i then R.coeff i else 0) = 0 := by
      apply sum_eq_zero; intro i hi; rw [mem_range] at hi; simp [show ¬ j ≤ i by omega]
    rw [sum_range_succ, z, zero_add, if_pos le_rfl] at t
    exact t
  rw [Lin_cube]
  set N := R.natDegree + 1
  set D : ℕ → ℝ := fun j => g (j + 3) - 3 * g (j + 2) + 3 * g (j + 1) - g j
  set c : ℕ → ℝ := fun j => (1 / 32 : ℝ) ^ j / (Nat.factorial j : ℝ) * D j
  have term : ∀ j ∈ range N, R.coeff j * D j ≤
      (if j ≤ 40 then c j else 0) + (if 41 ≤ j then 4 * 8192 ^ 10 * R.coeff j else 0) := by
    intro j _
    by_cases hj : j ≤ 40
    · have hD := D3_pos41 j (by omega)
      have hsj : s ^ j / (Nat.factorial j : ℝ) ≤ (1 / 32) ^ j / (Nat.factorial j : ℝ) := by
        gcongr
      simp only [hj, if_true, show ¬ 41 ≤ j by omega, if_false, add_zero, c]
      calc R.coeff j * D j ≤ s ^ j / (Nat.factorial j : ℝ) * D j :=
            mul_le_mul_of_nonneg_right (hRj j) hD.le
        _ ≤ _ := mul_le_mul_of_nonneg_right hsj hD.le
    · simp only [hj, if_false, show 41 ≤ j by omega, if_true, zero_add]
      have := D3_le j
      nlinarith [hnn j]
  have hsum := sum_le_sum term
  rw [sum_add_distrib] at hsum
  have cnn : ∀ j, j ≤ 40 → 0 ≤ c j := fun j hj =>
    mul_nonneg (by positivity) (D3_pos41 j (by omega)).le
  have part1 : ∑ j ∈ range N, (if j ≤ 40 then c j else 0) ≤ ∑ j ∈ range 41, c j := by
    rw [← sum_filter]
    apply sum_le_sum_of_subset_of_nonneg
    · intro j hj; simp only [mem_filter, mem_range] at hj ⊢; omega
    · intro j hj _; simp only [mem_range] at hj; exact cnn j (by omega)
  have part2 : ∑ j ∈ range N, (if 41 ≤ j then 4 * 8192 ^ 10 * R.coeff j else 0)
      ≤ 4 * 8192 ^ 10 * ((1 / 32) ^ 41 / (Nat.factorial 41 : ℝ)) := by
    have e : ∑ j ∈ range N, (if 41 ≤ j then 4 * 8192 ^ 10 * R.coeff j else 0)
        = 4 * 8192 ^ 10 * ∑ j ∈ range N, (if 41 ≤ j then R.coeff j else 0) := by
      rw [mul_sum]; apply sum_congr rfl; intro j _; split_ifs <;> simp
    rw [e]
    apply mul_le_mul_of_nonneg_left _ (by positivity)
    calc _ ≤ s ^ 41 / (Nat.factorial 41 : ℝ) := Tail.tail_le S p h0 h1 41 N
      _ ≤ _ := by gcongr
  have hub : ∑ j ∈ range 41, c j = ((ubq : ℚ) : ℝ) := by
    simp only [ubq, c, D, g, D3q]; push_cast; rfl
  have hnum : ((ubq : ℚ) : ℝ) + 4 * 8192 ^ 10 * ((1 / 32 : ℝ) ^ 41 / (Nat.factorial 41 : ℝ)) < 95000 := by
    have := (Rat.cast_lt (K := ℝ)).mpr numeric_up
    push_cast at this; exact this
  show ∑ j ∈ range N, R.coeff j * D j < 95000
  have hS : ∑ j ∈ range N, R.coeff j * D j ≤
      ∑ j ∈ range 41, c j + 4 * 8192 ^ 10 * ((1 / 32) ^ 41 / (Nat.factorial 41 : ℝ)) :=
    le_trans hsum (add_le_add part1 part2)
  rw [hub] at hS
  exact lt_of_le_of_lt hS hnum

theorem upper_comparison {n : ℕ} {m s : ℝ} (hm : m ≤ 1 / 32) :
    TripleMono (n := n) (fun q => 95000 * ∑ l, q l ^ 3 - 3 * H g q) m s := by
  intro p hp i j k hij hik hjk x y z _ _ _ h1 h2
  have hK : Lin g ((X - 1) ^ 3 * rest p i j k) < 95000 := by
    apply factor_lt
    · intro l _; exact hp.1 l
    · calc ∑ l ∈ others i j k, p l ≤ ∑ l, p l :=
            sum_le_sum_of_subset_of_nonneg (subset_univ _) (fun l _ _ => hp.1 l)
        _ = m := hp.2.1
        _ ≤ 1 / 32 := hm
  have hH : H g (Shape.move p i j k x y z) - H g p =
      (x * y * z - p i * p j * p k) * Lin g ((X - 1) ^ 3 * rest p i j k) :=
    H_move g p i j k hij hik hjk x y z h1 h2
  have hC : ∑ l, Shape.move p i j k x y z l ^ 3 - ∑ l, p l ^ 3 = 3 * (x * y * z - p i * p j * p k) :=
    cubes_move p i j k hij hik hjk x y z h1 h2
  have key : (95000 * ∑ l, Shape.move p i j k x y z l ^ 3 - 3 * H g (Shape.move p i j k x y z))
      - (95000 * ∑ l, p l ^ 3 - 3 * H g p) =
      3 * (x * y * z - p i * p j * p k) * (95000 - Lin g ((X - 1) ^ 3 * rest p i j k)) := by
    linear_combination 95000 * hC - 3 * hH
  constructor
  · intro h
    have : 3 * (x * y * z - p i * p j * p k) * (95000 - Lin g ((X - 1) ^ 3 * rest p i j k)) < 0 :=
      mul_neg_of_neg_of_pos (by linarith) (by linarith)
    show 95000 * ∑ l, Shape.move p i j k x y z l ^ 3 - 3 * H g (Shape.move p i j k x y z) <
      95000 * ∑ l, p l ^ 3 - 3 * H g p
    linarith
  · intro h
    have : 0 < 3 * (x * y * z - p i * p j * p k) * (95000 - Lin g ((X - 1) ^ 3 * rest p i j k)) :=
      mul_pos (by linarith) (by linarith)
    show 95000 * ∑ l, p l ^ 3 - 3 * H g p <
      95000 * ∑ l, Shape.move p i j k x y z l ^ 3 - 3 * H g (Shape.move p i j k x y z)
    linarith

/-- `H` and the cube sum are invariant under permuting the list. -/
lemma H_perm {n : ℕ} (p : Fin n → ℝ) (σ : Equiv.Perm (Fin n)) : H g (p ∘ σ) = H g p := by
  unfold H gen; congr 1; exact Equiv.prod_comp σ (fun i => fac (p i))

lemma cubes_perm {n : ℕ} (p : Fin n → ℝ) (σ : Equiv.Perm (Fin n)) :
    ∑ l, (p ∘ σ) l ^ 3 = ∑ l, p l ^ 3 := Equiv.sum_comp σ (fun i => p i ^ 3)

/-- **Maximizing side, one list.** There is a feasible list `U` with all entries but a largest one
equal, such that for every feasible `q`:
`54000 (C U − C q) ≤ 3 (H U − H q) ≤ 95000 (C U − C q)`. -/
theorem upper_end_to_end {n : ℕ} (hn : 2 ≤ n) {m s : ℝ} (hm : m ≤ 1 / 32) {p : Fin n → ℝ}
    (hp : p ∈ Feas m s) :
    ∃ U ∈ Feas (n := n) m s, (∃ k : Fin n, (∀ l, U l ≤ U k) ∧ ∀ i j, i ≠ k → j ≠ k → U i = U j) ∧
      ∀ q ∈ Feas (n := n) m s,
        54000 * (∑ l, U l ^ 3 - ∑ l, q l ^ 3) ≤ 3 * (H g U - H g q) ∧
        3 * (H g U - H g q) ≤ 95000 * (∑ l, U l ^ 3 - ∑ l, q l ^ 3) := by
  have cC : Continuous fun q : Fin n → ℝ => ∑ l, q l ^ 3 :=
    continuous_finsetSum _ fun l _ => (continuous_apply l).pow 3
  have c1 : Continuous fun q : Fin n → ℝ => 3 * H g q - 54000 * ∑ l, q l ^ 3 :=
    (continuous_const.mul H_cont).sub (continuous_const.mul cC)
  have c2 : Continuous fun q : Fin n → ℝ => 95000 * ∑ l, q l ^ 3 - 3 * H g q :=
    (continuous_const.mul cC).sub (continuous_const.mul H_cont)
  obtain ⟨U, hU, hmax1⟩ := exists_maximizer c1 hp
  obtain ⟨V, hV, hmax2⟩ := exists_maximizer c2 hp
  have : Nonempty (Fin n) := ⟨⟨0, by omega⟩⟩
  obtain ⟨k, hk⟩ := Finite.exists_max U
  obtain ⟨k', hk'⟩ := Finite.exists_max V
  have shU := max_shape U k hk (fun i j l hij hil hjl =>
    maximizer_triples (lower_comparison hm) hU hmax1 i j l hij hil hjl)
  have shV := max_shape V k' hk' (fun i j l hij hil hjl =>
    maximizer_triples (upper_comparison hm) hV hmax2 i j l hij hil hjl)
  -- pick the common value of the non-top entries
  have two : ∀ k : Fin n, ∃ i : Fin n, i ≠ k := by
    intro k
    by_cases h0 : (⟨0, by omega⟩ : Fin n) = k
    · refine ⟨⟨1, by omega⟩, fun h1 => ?_⟩
      have := h1.trans h0.symm
      simp [Fin.ext_iff] at this
    · exact ⟨⟨0, by omega⟩, h0⟩
  have hne := two k
  have hne' := two k'
  obtain ⟨i0, hi0⟩ := hne; obtain ⟨i1, hi1⟩ := hne'
  obtain ⟨htop, hval⟩ := max_values_unique hn hU hV k k' hk hk' (a := U i0) (a' := V i1)
    (fun i hi => shU i i0 hi hi0) (fun i hi => shV i i1 hi hi1) (hk i0) (hk' i1)
  -- V is U with the top moved: V = U ∘ swap k k'
  have hVU : V = U ∘ Equiv.swap k k' := by
    funext l
    simp only [Function.comp_apply, Equiv.swap_apply_def]
    split_ifs with h1 h2
    · rw [h1]; by_cases hkk : k = k'
      · subst hkk; exact htop.symm
      · rw [shV k i1 hkk hi1, ← hval, shU k' i0 (Ne.symm hkk) hi0]
    · rw [h2]; exact htop.symm
    · rw [shV l i1 h2 hi1, ← hval, shU l i0 h1 hi0]
  refine ⟨U, hU, ⟨k, hk, shU⟩, fun q hq => ⟨?_, ?_⟩⟩
  · have := hmax1 q hq; linarith
  · have := hmax2 q hq
    rw [hVU, H_perm, cubes_perm] at this
    linarith

/-- **Minimizing side.** Minimizers of both objectives exist and have the minimizing shape. -/
theorem lower_both {n : ℕ} (hn : 0 < n) {m s : ℝ} (hm : m ≤ 1 / 32) {p : Fin n → ℝ}
    (hp : p ∈ Feas m s) :
    ∃ L ∈ Feas (n := n) m s, (∃ k : Fin n, (∀ l, L l ≤ L k) ∧
        ∀ i j : Fin n, i ≠ j → 0 < L i → 0 < L j → L i < L k → L j < L k → False) ∧
      ∀ q ∈ Feas (n := n) m s, 3 * (H g q - H g L) ≤ 95000 * (∑ l, q l ^ 3 - ∑ l, L l ^ 3) := by
  have cC : Continuous fun q : Fin n → ℝ => ∑ l, q l ^ 3 :=
    continuous_finsetSum _ fun l _ => (continuous_apply l).pow 3
  have c2 : Continuous fun q : Fin n → ℝ => 95000 * ∑ l, q l ^ 3 - 3 * H g q :=
    (continuous_const.mul cC).sub (continuous_const.mul H_cont)
  obtain ⟨L, hL, hmin⟩ := exists_minimizer c2 hp
  have : Nonempty (Fin n) := ⟨⟨0, hn⟩⟩
  obtain ⟨k, hk⟩ := Finite.exists_max L
  refine ⟨L, hL, ⟨k, hk, min_shape L k hk (fun i j l hij hil hjl =>
    minimizer_triples (upper_comparison hm) hL hmin i j l hij hil hjl)⟩, fun q hq => ?_⟩
  have := hmin q hq; linarith


/-! ### Uniqueness of the minimizing list (up to permutation) -/

lemma shape_alg {t t' : ℕ} {a b a' b' : ℝ} (ht : 1 ≤ t) (ht' : 1 ≤ t')
    (hb : 0 ≤ b) (hab : b < a) (hb' : 0 ≤ b') (hab' : b' < a')
    (h1 : (t : ℝ) * a + b = t' * a' + b') (h2 : (t : ℝ) * a ^ 2 + b ^ 2 = t' * a' ^ 2 + b' ^ 2) :
    t = t' ∧ a = a' ∧ b = b' := by
  have tR : (1 : ℝ) ≤ t := by exact_mod_cast ht
  have tR' : (1 : ℝ) ≤ t' := by exact_mod_cast ht'
  have ha : 0 < a := by linarith
  have ha' : 0 < a' := by linarith
  -- t S ≤ M² < (t+1) S for each representation
  have lo : ∀ (t : ℕ) (a b : ℝ), (1 : ℝ) ≤ t → 0 ≤ b → b < a →
      (t : ℝ) * (t * a ^ 2 + b ^ 2) ≤ (t * a + b) ^ 2 ∧
      (t * a + b) ^ 2 < ((t : ℝ) + 1) * (t * a ^ 2 + b ^ 2) := by
    intro t a b tR hb hab
    constructor
    · nlinarith [mul_nonneg hb (show (0:ℝ) ≤ 2 * t * a + b - t * b by nlinarith)]
    · have : 0 < (t : ℝ) * (a - b) ^ 2 := by
        have : 0 < (a - b) ^ 2 := by have := sub_pos.mpr hab; positivity
        positivity
      nlinarith
  obtain ⟨l1, u1⟩ := lo t a b tR hb hab
  obtain ⟨l2, u2⟩ := lo t' a' b' tR' hb' hab'
  rw [← h1, ← h2] at l2 u2
  have hS : 0 < (t : ℝ) * a ^ 2 + b ^ 2 := by positivity
  have c1 : (t : ℝ) < t' + 1 := lt_of_mul_lt_mul_right (lt_of_le_of_lt l1 u2) hS.le
  have c2 : (t' : ℝ) < t + 1 := lt_of_mul_lt_mul_right (lt_of_le_of_lt l2 u1) hS.le
  have c1' : t < t' + 1 := by exact_mod_cast c1
  have c2' : t' < t + 1 := by exact_mod_cast c2
  have htt : t = t' := by omega
  subst htt
  have key : (t : ℝ) * (a - a') * (a + a' - b - b') = 0 := by linear_combination h2 - (b + b') * h1
  have hpos : 0 < a + a' - b - b' := by linarith
  have haa : a = a' := by
    rcases mul_eq_zero.mp key with h | h
    · rcases mul_eq_zero.mp h with h | h
      · linarith
      · linarith
    · linarith
  subst haa
  exact ⟨rfl, rfl, by linarith⟩

/-- Number of entries equal to `v` in the list with `t` entries `a`, one entry `b` if `0 < b`, zeros. -/
noncomputable def prof (n t : ℕ) (a b v : ℝ) : ℕ :=
  if v = a then t else if v = 0 then n - t - (if 0 < b then 1 else 0) else if v = b then 1 else 0

lemma split_sum {n : ℕ} (p : Fin n → ℝ) (a : ℝ) (h0 : ∀ i, 0 ≤ p i) (hk : ∀ i, p i ≤ a)
    (f : ℝ → ℝ) (hf : f 0 = 0) :
    ∑ i, f (p i) = (univ.filter (fun i => p i = a)).card * f a +
      ∑ i ∈ univ.filter (fun i => 0 < p i ∧ p i < a), f (p i) := by
  have pt : ∀ i, f (p i) = (if p i = a then f a else 0) +
      (if 0 < p i ∧ p i < a then f (p i) else 0) := by
    intro i
    by_cases h : p i = a
    · rw [if_pos h, if_neg (by intro c; rw [h] at c; exact lt_irrefl _ c.2), h]; ring
    · have hl : p i < a := lt_of_le_of_ne (hk i) h
      rw [if_neg h, zero_add]
      by_cases h' : 0 < p i
      · rw [if_pos ⟨h', hl⟩]
      · have : p i = 0 := le_antisymm (not_lt.mp h') (h0 i)
        rw [if_neg (fun c => h' c.1), this, hf]
  rw [sum_congr rfl (fun i _ => pt i), sum_add_distrib, ← sum_filter, ← sum_filter, sum_const,
    nsmul_eq_mul]

lemma shape_extract {n : ℕ} {m s : ℝ} {p : Fin n → ℝ} (hp : p ∈ Feas m s) (hs : 0 < s) (k : Fin n)
    (hk : ∀ l, p l ≤ p k)
    (hsh : ∀ i j : Fin n, i ≠ j → 0 < p i → 0 < p j → p i < p k → p j < p k → False) :
    ∃ b : ℝ, 0 ≤ b ∧ b < p k ∧ 1 ≤ (univ.filter (fun i => p i = p k)).card ∧
      ((univ.filter (fun i => p i = p k)).card : ℝ) * p k + b = m ∧
      ((univ.filter (fun i => p i = p k)).card : ℝ) * p k ^ 2 + b ^ 2 = s ∧
      ∀ v, (univ.filter (fun i => p i = v)).card =
        prof n (univ.filter (fun i => p i = p k)).card (p k) b v := by
  obtain ⟨h0, hm, hs2⟩ := hp
  set a := p k with ha_def
  set T := univ.filter (fun i => p i = a)
  set P := univ.filter (fun i => 0 < p i ∧ p i < a)
  have ha : 0 < a := by
    by_contra hc
    have hz : ∀ i, p i = 0 := fun i => le_antisymm (le_trans (hk i) (not_lt.mp hc)) (h0 i)
    simp [hz] at hs2; linarith
  have hT : 1 ≤ T.card := Finset.card_pos.mpr ⟨k, by simp [T, a]⟩
  have hP : ∀ i ∈ P, ∀ j ∈ P, i = j := by
    intro i hi j hj
    simp only [P, mem_filter, mem_univ, true_and] at hi hj
    by_contra hij
    exact hsh i j hij hi.1 hj.1 hi.2 hj.2
  set b := ∑ i ∈ P, p i
  have hsplit := split_sum p a h0 hk
  have e1 : ∑ i, p i = (T.card : ℝ) * a + ∑ i ∈ P, p i := hsplit id rfl
  have e2 : ∑ i, p i ^ 2 = (T.card : ℝ) * a ^ 2 + ∑ i ∈ P, p i ^ 2 :=
    hsplit (fun x => x ^ 2) (by norm_num)
  -- P is empty or a singleton
  rcases P.eq_empty_or_nonempty with hPe | ⟨i0, hi0⟩
  · have hb : b = 0 := by simp [b, hPe]
    refine ⟨0, le_rfl, ha, hT, ?_, ?_, ?_⟩
    · rw [← hm, e1, hPe]; simp
    · rw [← hs2, e2, hPe]; simp
    · intro v
      unfold prof
      by_cases hva : v = a
      · subst hva; simp [T]
      · rw [if_neg hva]
        by_cases hv0 : v = 0
        · subst hv0
          simp only [lt_irrefl, if_false, Nat.sub_zero, if_true]
          have hc : T.card + (univ.filter (fun i => ¬ p i = a)).card = n := by
            have := card_filter_add_card_filter_not (s := (univ : Finset (Fin n))) (p := fun i => p i = a)
            rw [card_univ, Fintype.card_fin] at this; exact this
          have hZ : univ.filter (fun i => p i = 0) = univ.filter (fun i => ¬ p i = a) := by
            ext i; simp only [mem_filter, mem_univ, true_and]
            constructor
            · intro h; rw [h]; exact ne_of_lt ha
            · intro h
              by_contra h'
              have : i ∈ P := by
                simp only [P, mem_filter, mem_univ, true_and]
                exact ⟨lt_of_le_of_ne (h0 i) (Ne.symm h'), lt_of_le_of_ne (hk i) h⟩
              rw [hPe] at this; simp at this
          rw [hZ]; omega
        · rw [if_neg hv0, if_neg hv0]
          rw [card_eq_zero, filter_eq_empty_iff]
          intro i _ hiv
          have : i ∈ P := by
            simp only [P, mem_filter, mem_univ, true_and]
            refine ⟨lt_of_le_of_ne (h0 i) (fun c => hv0 (hiv ▸ c.symm)), ?_⟩
            exact lt_of_le_of_ne (hk i) (fun c => hva (hiv ▸ c))
          rw [hPe] at this; simp at this
  · have hPs : P = {i0} := eq_singleton_iff_unique_mem.mpr ⟨hi0, fun j hj => hP j hj i0 hi0⟩
    have hi0' := hi0
    simp only [P, mem_filter, mem_univ, true_and] at hi0'
    have hb : b = p i0 := by simp [b, hPs]
    refine ⟨p i0, (h0 i0), hi0'.2, hT, ?_, ?_, ?_⟩
    · rw [← hm, e1, hPs]; simp
    · rw [← hs2, e2, hPs]; simp
    · intro v
      unfold prof
      by_cases hva : v = a
      · subst hva; simp [T]
      · rw [if_neg hva]
        by_cases hv0 : v = 0
        · subst hv0
          rw [if_pos rfl, if_pos hi0'.1]
          have hc : T.card + (univ.filter (fun i => ¬ p i = a)).card = n := by
            have := card_filter_add_card_filter_not (s := (univ : Finset (Fin n))) (p := fun i => p i = a)
            rw [card_univ, Fintype.card_fin] at this; exact this
          have hc2 := card_filter_add_card_filter_not
            (s := univ.filter (fun i => ¬ p i = a)) (p := fun i => 0 < p i)
          have hA : (univ.filter (fun i => ¬ p i = a)).filter (fun i => 0 < p i) = P := by
            ext i; simp only [P, mem_filter, mem_univ, true_and]
            constructor
            · rintro ⟨h1, h2⟩; exact ⟨h2, lt_of_le_of_ne (hk i) h1⟩
            · rintro ⟨h1, h2⟩; exact ⟨ne_of_lt h2, h1⟩
          have hB : (univ.filter (fun i => ¬ p i = a)).filter (fun i => ¬ 0 < p i) =
              univ.filter (fun i => p i = 0) := by
            ext i; simp only [mem_filter, mem_univ, true_and]
            constructor
            · rintro ⟨_, h2⟩; exact le_antisymm (not_lt.mp h2) (h0 i)
            · intro h; rw [h]; exact ⟨ne_of_lt ha, lt_irrefl 0⟩
          rw [hA, hB, hPs, card_singleton] at hc2
          omega
        · rw [if_neg hv0]
          by_cases hvb : v = p i0
          · rw [if_pos hvb, card_eq_one]
            refine ⟨i0, ?_⟩
            ext i; simp only [mem_filter, mem_univ, true_and, mem_singleton]
            constructor
            · intro hiv
              have : i ∈ P := by
                simp only [P, mem_filter, mem_univ, true_and]
                refine ⟨lt_of_le_of_ne (h0 i) (fun c => hv0 (hiv ▸ c.symm)), ?_⟩
                exact lt_of_le_of_ne (hk i) (fun c => hva (hiv ▸ c))
              rw [hPs] at this; simpa using this
            · intro h; rw [h, hvb]
          · rw [if_neg hvb, card_eq_zero, filter_eq_empty_iff]
            intro i _ hiv
            have : i ∈ P := by
              simp only [P, mem_filter, mem_univ, true_and]
              refine ⟨lt_of_le_of_ne (h0 i) (fun c => hv0 (hiv ▸ c.symm)), ?_⟩
              exact lt_of_le_of_ne (hk i) (fun c => hva (hiv ▸ c))
            rw [hPs, mem_singleton] at this
            exact hvb (by rw [← hiv, this])

/-- Two feasible lists of the minimizing shape have the same values with the same multiplicities. -/
theorem min_shape_unique {n : ℕ} {m s : ℝ} {p q : Fin n → ℝ} (hp : p ∈ Feas m s) (hq : q ∈ Feas m s)
    (k k' : Fin n) (hk : ∀ l, p l ≤ p k) (hk' : ∀ l, q l ≤ q k')
    (hsh : ∀ i j : Fin n, i ≠ j → 0 < p i → 0 < p j → p i < p k → p j < p k → False)
    (hsh' : ∀ i j : Fin n, i ≠ j → 0 < q i → 0 < q j → q i < q k' → q j < q k' → False) :
    ∀ v, (univ.filter (fun i => p i = v)).card = (univ.filter (fun i => q i = v)).card := by
  have s0 : 0 ≤ s := by rw [← hp.2.2]; exact sum_nonneg fun i _ => sq_nonneg _
  rcases s0.lt_or_eq with hs | hs
  · obtain ⟨b, hb0, hba, ht, h1, h2, hf⟩ := shape_extract hp hs k hk hsh
    obtain ⟨b', hb0', hba', ht', h1', h2', hf'⟩ := shape_extract hq hs k' hk' hsh'
    obtain ⟨et, ea, eb⟩ := shape_alg ht ht' hb0 hba hb0' hba' (h1.trans h1'.symm) (h2.trans h2'.symm)
    intro v; rw [hf, hf', et, ea, eb]
  · have zero : ∀ r : Fin n → ℝ, r ∈ Feas m s → ∀ i, r i = 0 := by
      intro r hr i
      have hsum : ∑ j, r j ^ 2 = 0 := by rw [hr.2.2, ← hs]
      have := (sum_eq_zero_iff_of_nonneg (fun j _ => sq_nonneg (r j))).mp hsum i (mem_univ _)
      exact pow_eq_zero_iff (two_ne_zero) |>.mp this
    have : p = q := funext fun i => by rw [zero p hp i, zero q hq i]
    subst this; intro v; rfl

lemma map_eq_of_fibers {n : ℕ} {p q : Fin n → ℝ}
    (h : ∀ v, (univ.filter (fun i => p i = v)).card = (univ.filter (fun i => q i = v)).card) :
    Multiset.map p univ.val = Multiset.map q univ.val := by
  ext v
  rw [Multiset.count_map, Multiset.count_map]
  have hp := h v
  simp only [card_def, filter_val] at hp
  simpa only [eq_comm] using hp

lemma H_cubes_of_fibers {n : ℕ} (G : ℕ → ℝ) {p q : Fin n → ℝ}
    (h : ∀ v, (univ.filter (fun i => p i = v)).card = (univ.filter (fun i => q i = v)).card) :
    H G p = H G q ∧ ∑ l, p l ^ 3 = ∑ l, q l ^ 3 := by
  have hm := map_eq_of_fibers h
  constructor
  · unfold H gen
    congr 1
    rw [prod_eq_multiset_prod, prod_eq_multiset_prod]
    have := congrArg (fun M => (M.map fac).prod) hm
    simp only [Multiset.map_map] at this
    exact this
  · rw [sum_eq_multiset_sum, sum_eq_multiset_sum]
    have := congrArg (fun M => (M.map (fun x : ℝ => x ^ 3)).sum) hm
    simp only [Multiset.map_map] at this
    exact this

/-- **The full sandwich, minimizing side.** One feasible list `L` of the minimizing shape with
`54000 (C q − C L) ≤ 3 (H q − H L) ≤ 95000 (C q − C L)` for every feasible `q`. -/
theorem lower_sandwich {n : ℕ} (hn : 0 < n) {m s : ℝ} (hm : m ≤ 1 / 32) {p : Fin n → ℝ}
    (hp : p ∈ Feas m s) :
    ∃ L ∈ Feas (n := n) m s, (∃ k : Fin n, (∀ l, L l ≤ L k) ∧
        ∀ i j : Fin n, i ≠ j → 0 < L i → 0 < L j → L i < L k → L j < L k → False) ∧
      ∀ q ∈ Feas (n := n) m s,
        54000 * (∑ l, q l ^ 3 - ∑ l, L l ^ 3) ≤ 3 * (H g q - H g L) ∧
        3 * (H g q - H g L) ≤ 95000 * (∑ l, q l ^ 3 - ∑ l, L l ^ 3) := by
  obtain ⟨L, hL, ⟨k, hk, hsh⟩, hlow⟩ := lower_end_to_end hn hm hp
  obtain ⟨L', hL', ⟨k', hk', hsh'⟩, hup⟩ := lower_both hn hm hp
  obtain ⟨eH, eC⟩ := H_cubes_of_fibers g (min_shape_unique hL hL' k k' hk hk' hsh hsh')
  refine ⟨L, hL, ⟨k, hk, hsh⟩, fun q hq => ⟨hlow q hq, ?_⟩⟩
  rw [eH, eC]; exact hup q hq

end Final

#print axioms Shape.perturb_down
#print axioms Shape.perturb_up
#print axioms Shape.feas_compact
#print axioms Coverage3.H_move
#print axioms Tail.tail_le
#print axioms Final.factor_gt
#print axioms Final.lower_comparison
#print axioms Final.minimizers_have_shape
#print axioms Final.H_cont
#print axioms Final.lower_end_to_end
#print axioms Final.factor_lt
#print axioms Final.upper_comparison
#print axioms Final.upper_end_to_end
#print axioms Final.lower_both
#print axioms Final.min_shape_unique
#print axioms Final.lower_sandwich

/-! # Part 1. Elementary symmetric expansion of the coverage functional -/

namespace Esym

open Polynomial Finset Coverage3
open Shape (Feas TripleMono)

/-- `Q p = ∏ (1 + p_i X)`; its coefficients are the elementary symmetric functions. -/
noncomputable def Q {ι : Type*} (S : Finset ι) (p : ι → ℝ) : ℝ[X] := ∏ i ∈ S, (1 + C (p i) * X)

noncomputable def e {n : ℕ} (p : Fin n → ℝ) (j : ℕ) : ℝ := (Q univ p).coeff j

/-- `A g j = Lin g ((X-1)^j)` is the `j`-th forward difference of `g` at `0`. -/
noncomputable def A (g : ℕ → ℝ) (j : ℕ) : ℝ := Lin g ((X - 1) ^ j)

lemma fac_comp (a : ℝ) : fac a = (1 + C a * X).comp (X - 1) := by
  simp only [fac, add_comp, one_comp, mul_comp, C_comp, X_comp, map_sub, map_one]; ring

lemma gen_comp {n : ℕ} (p : Fin n → ℝ) : gen p = (Q univ p).comp (X - 1) := by
  unfold gen Q; rw [Polynomial.prod_comp]; exact prod_congr rfl fun i _ => fac_comp (p i)

lemma natDegree_Q {ι : Type*} (S : Finset ι) (p : ι → ℝ) : (Q S p).natDegree ≤ S.card := by
  unfold Q
  calc (∏ i ∈ S, (1 + C (p i) * X)).natDegree ≤ ∑ i ∈ S, (1 + C (p i) * X).natDegree :=
        natDegree_prod_le _ _
    _ ≤ ∑ _i ∈ S, 1 := by
        apply sum_le_sum; intro i _
        rw [show (1 + C (p i) * X : ℝ[X]) = C (p i) * X + C 1 by simp; ring]
        exact natDegree_linear_le
    _ = S.card := by simp

/-- **Expansion.** `H g p = ∑_j A_j e_j(p)`. -/
theorem H_eq {n : ℕ} (g : ℕ → ℝ) (p : Fin n → ℝ) :
    H g p = ∑ j ∈ range (n + 1), e p j * A g j := by
  have hd : (Q univ p).natDegree < n + 1 := by
    have := natDegree_Q (univ : Finset (Fin n)) p; simp at this; omega
  unfold H; rw [gen_comp]
  conv_lhs => rw [(Q univ p).as_sum_range' (n + 1) hd]
  rw [Polynomial.sum_comp, map_sum]
  apply sum_congr rfl; intro j _
  rw [← C_mul_X_pow_eq_monomial, mul_comp, C_comp, X_pow_comp, Lin_C_mul]; rfl

lemma coeff_mul_lin (R : ℝ[X]) (a : ℝ) (j : ℕ) :
    ((1 + C a * X) * R).coeff j = R.coeff j + (if j = 0 then 0 else a * R.coeff (j - 1)) := by
  rw [add_mul, one_mul, coeff_add, mul_assoc, coeff_C_mul]
  cases j with
  | zero => simp
  | succ j => simp [coeff_X_mul]

lemma Q_insert {ι : Type*} [DecidableEq ι] {S : Finset ι} {a : ι} (ha : a ∉ S) (p : ι → ℝ) :
    Q (insert a S) p = (1 + C (p a) * X) * Q S p := by unfold Q; rw [prod_insert ha]

lemma coeff_nonneg {ι : Type*} (S : Finset ι) (p : ι → ℝ) (h0 : ∀ l ∈ S, 0 ≤ p l) :
    ∀ j, 0 ≤ (Q S p).coeff j := by
  classical
  induction S using Finset.induction_on with
  | empty => intro j; simp [Q, coeff_one]; split_ifs <;> norm_num
  | insert a S ha ih =>
    intro j
    rw [Q_insert ha, coeff_mul_lin]
    have ih' := ih (fun l hl => h0 l (mem_insert_of_mem hl))
    have hp := h0 a (mem_insert_self a S)
    split_ifs
    · linarith [ih' j]
    · nlinarith [ih' j, ih' (j - 1)]

/-- Newton identities for the first three coefficients. -/
lemma newton {ι : Type*} (S : Finset ι) (p : ι → ℝ) :
    (Q S p).coeff 0 = 1 ∧ (Q S p).coeff 1 = ∑ i ∈ S, p i ∧
    2 * (Q S p).coeff 2 = (∑ i ∈ S, p i) ^ 2 - ∑ i ∈ S, p i ^ 2 ∧
    6 * (Q S p).coeff 3 = (∑ i ∈ S, p i) ^ 3 - 3 * (∑ i ∈ S, p i) * (∑ i ∈ S, p i ^ 2)
      + 2 * ∑ i ∈ S, p i ^ 3 := by
  classical
  induction S using Finset.induction_on with
  | empty => simp [Q, coeff_one]
  | insert a S ha ih =>
    obtain ⟨h0, h1, h2, h3⟩ := ih
    simp only [Q_insert ha, coeff_mul_lin, sum_insert ha, h0, h1]
    simp only [one_ne_zero, if_false, OfNat.ofNat_ne_zero, Nat.add_one_sub_one, if_true, add_zero,
      show (2:ℕ) - 1 = 1 from rfl, show (3:ℕ) - 1 = 2 from rfl]
    refine ⟨trivial, by ring, ?_, ?_⟩
    · rw [h1] at *; linear_combination h2
    · linear_combination h3 + 3 * p a * h2

/-- Maclaurin-type bound `e_j ≤ (∑ p)^j / j!` for nonnegative entries. -/
lemma coeff_le {ι : Type*} (S : Finset ι) (p : ι → ℝ) (h0 : ∀ l ∈ S, 0 ≤ p l) :
    ∀ j, (Q S p).coeff j ≤ (∑ i ∈ S, p i) ^ j / (Nat.factorial j : ℝ) := by
  classical
  induction S using Finset.induction_on with
  | empty =>
    intro j; simp only [Q, prod_empty, coeff_one, sum_empty]
    cases j with
    | zero => simp
    | succ j => simp
  | insert a S ha ih =>
    intro j
    have ih' := ih (fun l hl => h0 l (mem_insert_of_mem hl))
    have hp := h0 a (mem_insert_self a S)
    have hs : 0 ≤ ∑ i ∈ S, p i := sum_nonneg fun l hl => h0 l (mem_insert_of_mem hl)
    rw [Q_insert ha, coeff_mul_lin, sum_insert ha]
    cases j with
    | zero => simp only [if_true, add_zero, pow_zero, Nat.factorial_zero, Nat.cast_one, div_one]
              have := ih' 0; simpa using this
    | succ r =>
      simp only [Nat.succ_ne_zero, if_false, Nat.add_one_sub_one]
      have b := Tail.bernoulli_pow (∑ i ∈ S, p i) (p a) hs hp r
      have f1 : (Nat.factorial (r + 1) : ℝ) = (r + 1) * (Nat.factorial r : ℝ) := by
        push_cast [Nat.factorial_succ]; ring
      have fp : (0 : ℝ) < Nat.factorial r := by exact_mod_cast Nat.factorial_pos r
      have i1 := ih' (r + 1); have i2 := ih' r
      rw [f1] at i1 ⊢
      rw [le_div_iff₀ (by positivity)] at i1 ⊢
      rw [le_div_iff₀ fp] at i2
      have i3 := mul_le_mul_of_nonneg_left i2 (show (0:ℝ) ≤ p a * (r + 1) by positivity)
      have e3 : (p a + ∑ i ∈ S, p i) ^ (r + 1) = (∑ i ∈ S, p i + p a) ^ (r + 1) := by ring
      rw [e3]
      nlinarith [i1, i3, b]

/-- A triple move changes `Q` by `(xyz - p_i p_j p_k) X^3` times the rest. -/
theorem Q_move {n : ℕ} (p : Fin n → ℝ) (i j k : Fin n) (hij : i ≠ j) (hik : i ≠ k) (hjk : j ≠ k)
    (x y z : ℝ) (h1 : x + y + z = p i + p j + p k)
    (h2 : x * y + y * z + z * x = p i * p j + p j * p k + p k * p i) :
    Q univ (move p i j k x y z) - Q univ p =
      C (x * y * z - p i * p j * p k) * X ^ 3 * Q (others i j k) p := by
  have hrest : Q (others i j k) (move p i j k x y z) = Q (others i j k) p := by
    unfold Q; apply prod_congr rfl
    intro l hl
    simp only [others, mem_erase] at hl
    obtain ⟨hlk, hlj, hli, _⟩ := hl
    simp [move, Shape.move, hli, hlj, hlk]
  have mi : move p i j k x y z i = x := by simp [move, Shape.move]
  have mj : move p i j k x y z j = y := by simp [move, Shape.move, Ne.symm hij]
  have mk : move p i j k x y z k = z := by simp [move, Shape.move, Ne.symm hik, Ne.symm hjk]
  have sp := fun (q : Fin n → ℝ) => split (fun l => (1 + C (q l) * X : ℝ[X])) i j k hij hik hjk
  unfold Q at hrest ⊢
  rw [sp, sp]
  simp only [mi, mj, mk, hrest]
  have t3 : ∀ a b c : ℝ, ((1 + C a * X) * (1 + C b * X) * (1 + C c * X) : ℝ[X]) =
      1 + C (a + b + c) * X + C (a * b + b * c + c * a) * X ^ 2 + C (a * b * c) * X ^ 3 := by
    intro a b c; simp only [map_add, map_mul]; ring
  rw [t3, t3, h1, h2, map_sub]; ring

theorem e_move {n : ℕ} (p : Fin n → ℝ) (i j k : Fin n) (hij : i ≠ j) (hik : i ≠ k) (hjk : j ≠ k)
    (x y z : ℝ) (h1 : x + y + z = p i + p j + p k)
    (h2 : x * y + y * z + z * x = p i * p j + p j * p k + p k * p i) (r : ℕ) :
    e (move p i j k x y z) (r + 3) - e p (r + 3) =
      (x * y * z - p i * p j * p k) * (Q (others i j k) p).coeff r := by
  unfold e
  rw [← coeff_sub, Q_move p i j k hij hik hjk x y z h1 h2, mul_assoc, coeff_C_mul,
    show r + 3 = 3 + r by ring, coeff_X_pow_mul']
  simp

theorem e_move_low {n : ℕ} (p : Fin n → ℝ) (i j k : Fin n) (hij : i ≠ j) (hik : i ≠ k)
    (hjk : j ≠ k) (x y z : ℝ) (h1 : x + y + z = p i + p j + p k)
    (h2 : x * y + y * z + z * x = p i * p j + p j * p k + p k * p i) (r : ℕ) (hr : r < 3) :
    e (move p i j k x y z) r = e p r := by
  have := congrArg (fun P => P.coeff r) (Q_move p i j k hij hik hjk x y z h1 h2)
  simp only [coeff_sub, mul_assoc, coeff_C_mul, coeff_X_pow_mul'] at this
  unfold e; rw [if_neg (by omega), mul_zero, sub_eq_zero] at this; exact this

end Esym

#print axioms Esym.H_eq
#print axioms Esym.newton
#print axioms Esym.coeff_le
#print axioms Esym.e_move

/-! # Part 2. Each `e_j` (`j ≥ 3`) is bounded by its Poisson-limit value -/

namespace Esym

open Polynomial Finset Coverage3
open Shape (Feas TripleMono exists_maximizer maximizer_triples max_shape max_values_unique)

lemma Q_cont {n : ℕ} (S : Finset (Fin n)) (j : ℕ) :
    Continuous fun p : Fin n → ℝ => (Q S p).coeff j := by
  classical
  induction S using Finset.induction_on generalizing j with
  | empty => simp only [Q, prod_empty]; exact continuous_const
  | insert a S ha ih =>
    have : (fun p : Fin n → ℝ => (Q (insert a S) p).coeff j) =
        fun p => (Q S p).coeff j + (if j = 0 then 0 else p a * (Q S p).coeff (j - 1)) := by
      funext p; rw [Q_insert ha, coeff_mul_lin]
    rw [this]
    refine (ih j).add ?_
    split_ifs
    · exact continuous_const
    · exact (continuous_apply a).mul (ih (j - 1))

lemma e_perm {n : ℕ} (p : Fin n → ℝ) (σ : Equiv.Perm (Fin n)) (j : ℕ) : e (p ∘ σ) j = e p j := by
  unfold e Q; congr 1; exact Equiv.prod_comp σ (fun i => (1 + C (p i) * X))

lemma e_tripleMono {n : ℕ} (m s ε : ℝ) (hε : 0 < ε) (r : ℕ) :
    TripleMono (n := n) (fun q => e q (r + 3) + ε * ∑ i, q i ^ 3) m s := by
  intro p hp i j k hij hik hjk x y z _ _ _ h1 h2
  have he := e_move p i j k hij hik hjk x y z h1 h2 r
  have hc := cubes_move p i j k hij hik hjk x y z h1 h2
  have hr : 0 ≤ (Q (others i j k) p).coeff r := coeff_nonneg _ p (fun l _ => hp.1 l) r
  have key : (e (move p i j k x y z) (r + 3) + ε * ∑ l, move p i j k x y z l ^ 3) -
      (e p (r + 3) + ε * ∑ l, p l ^ 3) =
      (x * y * z - p i * p j * p k) * ((Q (others i j k) p).coeff r + 3 * ε) := by
    linear_combination he + ε * hc
  constructor
  · intro h
    have : (x * y * z - p i * p j * p k) * ((Q (others i j k) p).coeff r + 3 * ε) < 0 :=
      mul_neg_of_neg_of_pos (by linarith) (by linarith)
    show e (move p i j k x y z) (r + 3) + ε * ∑ l, move p i j k x y z l ^ 3 <
      e p (r + 3) + ε * ∑ l, p l ^ 3
    linarith
  · intro h
    have : 0 < (x * y * z - p i * p j * p k) * ((Q (others i j k) p).coeff r + 3 * ε) :=
      mul_pos (by linarith) (by linarith)
    show e p (r + 3) + ε * ∑ l, p l ^ 3 <
      e (move p i j k x y z) (r + 3) + ε * ∑ l, move p i j k x y z l ^ 3
    linarith

/-- Two feasible lists of the maximizing shape are permutations of each other. -/
lemma max_shape_perm {n : ℕ} (hn : 2 ≤ n) {m s : ℝ} {U V : Fin n → ℝ} (hU : U ∈ Feas m s)
    (hV : V ∈ Feas m s) (k k' : Fin n) (hk : ∀ l, U l ≤ U k) (hk' : ∀ l, V l ≤ V k')
    (shU : ∀ i j, i ≠ k → j ≠ k → U i = U j) (shV : ∀ i j, i ≠ k' → j ≠ k' → V i = V j) :
    V = U ∘ Equiv.swap k k' := by
  have two : ∀ k : Fin n, ∃ i : Fin n, i ≠ k := by
    intro k
    by_cases h0 : (⟨0, by omega⟩ : Fin n) = k
    · refine ⟨⟨1, by omega⟩, fun h1 => ?_⟩
      have := h1.trans h0.symm
      simp [Fin.ext_iff] at this
    · exact ⟨⟨0, by omega⟩, h0⟩
  obtain ⟨i0, hi0⟩ := two k; obtain ⟨i1, hi1⟩ := two k'
  obtain ⟨htop, hval⟩ := max_values_unique hn hU hV k k' hk hk' (a := U i0) (a' := V i1)
    (fun i hi => shU i i0 hi hi0) (fun i hi => shV i i1 hi hi1) (hk i0) (hk' i1)
  funext l
  simp only [Function.comp_apply, Equiv.swap_apply_def]
  split_ifs with h1 h2
  · rw [h1]; by_cases hkk : k = k'
    · subst hkk; exact htop.symm
    · rw [shV k i1 hkk hi1, ← hval, shU k' i0 (Ne.symm hkk) hi0]
  · rw [h2]; exact htop.symm
  · rw [shV l i1 h2 hi1, ← hval, shU l i0 h1 hi0]

/-- **Each `e_j`, `j ≥ 3`, is maximized at the maximizing shape.** -/
theorem e_le_max {n : ℕ} (hn : 2 ≤ n) {m s : ℝ} {U : Fin n → ℝ} (hU : U ∈ Feas m s) (k : Fin n)
    (hk : ∀ l, U l ≤ U k) (hsh : ∀ i j, i ≠ k → j ≠ k → U i = U j) (r : ℕ) :
    ∀ q ∈ Feas (n := n) m s, e q (r + 3) ≤ e U (r + 3) := by
  intro q hq
  have key : ∀ ε > 0, e q (r + 3) + ε * ∑ i, q i ^ 3 ≤ e U (r + 3) + ε * ∑ i, U i ^ 3 := by
    intro ε hε
    have hc : Continuous fun q : Fin n → ℝ => e q (r + 3) + ε * ∑ i, q i ^ 3 :=
      (Q_cont univ (r + 3)).add (continuous_const.mul
        (continuous_finsetSum _ fun l _ => (continuous_apply l).pow 3))
    obtain ⟨V, hV, hmax⟩ := exists_maximizer hc hq
    have : Nonempty (Fin n) := ⟨⟨0, by omega⟩⟩
    obtain ⟨k', hk'⟩ := Finite.exists_max V
    have shV := max_shape V k' hk' (fun i j l hij hil hjl =>
      maximizer_triples (e_tripleMono m s ε hε r) hV hmax i j l hij hil hjl)
    have hVU := max_shape_perm hn hU hV k k' hk hk' hsh shV
    have := hmax q hq
    rw [hVU, e_perm, Final.cubes_perm] at this
    exact this
  by_contra hlt
  push_neg at hlt
  set δ := e q (r + 3) - e U (r + 3) with hδ
  have hδp : 0 < δ := by linarith
  set c := |∑ i, U i ^ 3 - ∑ i, q i ^ 3| + 1
  have hc : 0 < c := by positivity
  have h := key (δ / (2 * c)) (by positivity)
  have hab : (δ / (2 * c)) * (∑ i, U i ^ 3 - ∑ i, q i ^ 3) ≤ (δ / (2 * c)) * c := by
    apply mul_le_mul_of_nonneg_left _ (by positivity)
    have := le_abs_self (∑ i, U i ^ 3 - ∑ i, q i ^ 3); linarith
  have e2 : (δ / (2 * c)) * c = δ / 2 := by field_simp
  nlinarith

/-! ## Padding with zeros -/

noncomputable def pad {n : ℕ} (n' : ℕ) (p : Fin n → ℝ) : Fin n' → ℝ :=
  fun i => if h : (i : ℕ) < n then p ⟨i, h⟩ else 0

lemma prod_pad {M : Type*} [CommMonoid M] {n n' : ℕ} (hnn : n ≤ n') (p : Fin n → ℝ)
    (f : ℝ → M) (hf : f 0 = 1) : ∏ i, f (pad n' p i) = ∏ i, f (p i) := by
  set F : ℕ → M := fun i => f (if h : i < n then p ⟨i, h⟩ else 0)
  have h1 : ∏ i : Fin n', f (pad n' p i) = ∏ i ∈ range n', F i :=
    Fin.prod_univ_eq_prod_range F n'
  have h2 : ∏ i : Fin n, f (p i) = ∏ i ∈ range n, F i := by
    rw [← Fin.prod_univ_eq_prod_range F n]
    apply prod_congr rfl; intro i _; simp [F, i.isLt]
  rw [h1, h2, ← prod_range_mul_prod_Ico F hnn]
  have : ∏ i ∈ Ico n n', F i = 1 := by
    apply prod_eq_one; intro i hi
    simp only [mem_Ico] at hi
    simp [F, show ¬ i < n by omega, hf]
  rw [this, mul_one]

lemma sum_pad {n n' : ℕ} (hnn : n ≤ n') (p : Fin n → ℝ) (f : ℝ → ℝ) (hf : f 0 = 0) :
    ∑ i, f (pad n' p i) = ∑ i, f (p i) :=
  prod_pad (M := Multiplicative ℝ) hnn p (fun x => Multiplicative.ofAdd (f x)) (by simp [hf])

lemma pad_feas {n n' : ℕ} (hnn : n ≤ n') {m s : ℝ} {p : Fin n → ℝ} (hp : p ∈ Feas m s) :
    pad n' p ∈ Feas m s := by
  refine ⟨fun i => ?_, ?_, ?_⟩
  · unfold pad; split_ifs
    · exact hp.1 _
    · exact le_rfl
  · have := sum_pad hnn p id rfl; simp only [id] at this; rw [this]; exact hp.2.1
  · rw [sum_pad hnn p (fun x => x ^ 2) (by norm_num)]; exact hp.2.2

lemma e_pad {n n' : ℕ} (hnn : n ≤ n') (p : Fin n → ℝ) (j : ℕ) : e (pad n' p) j = e p j := by
  unfold e Q
  rw [prod_pad hnn p (fun x => (1 + C x * X : ℝ[X])) (by simp)]

/-! ## The explicit maximizing list of length `N + 1` -/

noncomputable def aN (m s : ℝ) (N : ℕ) : ℝ :=
  m / (N + 1) + Real.sqrt ((N / (N + 1)) * (s - m ^ 2 / (N + 1)))

noncomputable def UN (m s : ℝ) (N : ℕ) : Fin (N + 1) → ℝ :=
  fun i => if (i : ℕ) = 0 then aN m s N else (m - aN m s N) / N

lemma UN_facts {m s : ℝ} {N : ℕ} (hN : 1 ≤ N) (hm : 0 ≤ m) (hlo : m ^ 2 / (N + 1) ≤ s)
    (hhi : s ≤ m ^ 2) :
    UN m s N ∈ Feas m s ∧ (∀ l, UN m s N l ≤ UN m s N 0) ∧
      (∀ i j, i ≠ 0 → j ≠ 0 → UN m s N i = UN m s N j) := by
  have hN' : (1 : ℝ) ≤ N := by exact_mod_cast hN
  set w := Real.sqrt ((N / (N + 1)) * (s - m ^ 2 / (N + 1))) with hw
  have hw0 : 0 ≤ w := Real.sqrt_nonneg _
  have harg : 0 ≤ (N / (N + 1) : ℝ) * (s - m ^ 2 / (N + 1)) := by
    apply mul_nonneg (by positivity); linarith
  have hw2 : w ^ 2 = (N / (N + 1) : ℝ) * (s - m ^ 2 / (N + 1)) := Real.sq_sqrt harg
  have ha : aN m s N = m / (N + 1) + w := rfl
  -- a ≤ m
  have hwle : w ≤ N * m / (N + 1) := by
    apply abs_le_of_sq_le_sq' _ (by positivity) |>.2
    rw [hw2]
    have hN1 : (0 : ℝ) < N + 1 := by positivity
    rw [show (N * m / (N + 1)) ^ 2 = (N / (N + 1)) * (N * m ^ 2 / (N + 1)) by field_simp]
    apply mul_le_mul_of_nonneg_left _ (by positivity)
    have e : (N : ℝ) * m ^ 2 / (N + 1) = m ^ 2 - m ^ 2 / (N + 1) := by field_simp; ring
    rw [e]; linarith
  have hNpos : (0 : ℝ) < N := by linarith
  have hb0 : 0 ≤ (m - aN m s N) / N := by
    apply div_nonneg _ hNpos.le
    rw [ha]
    have : m / (N + 1) + N * m / (N + 1) = m := by field_simp; ring
    linarith
  have hba : (m - aN m s N) / N ≤ aN m s N := by
    rw [div_le_iff₀ hNpos, ha]
    have : m = m / (N + 1) * (N + 1) := by field_simp
    nlinarith
  have val0 : UN m s N 0 = aN m s N := by simp [UN]
  have vals : ∀ i : Fin N, UN m s N i.succ = (m - aN m s N) / N := by
    intro i; simp [UN, Fin.succ_ne_zero]
  refine ⟨⟨fun i => ?_, ?_, ?_⟩, fun l => ?_, fun i j hi hj => ?_⟩
  · unfold UN; split_ifs
    · rw [ha]; positivity
    · exact hb0
  · rw [Fin.sum_univ_succ, val0]; simp only [vals, sum_const, card_univ, Fintype.card_fin,
      nsmul_eq_mul]; field_simp; ring
  · rw [Fin.sum_univ_succ, val0]; simp only [vals, sum_const, card_univ, Fintype.card_fin,
      nsmul_eq_mul]
    rw [ha]
    have hN1 : (N : ℝ) + 1 ≠ 0 := by positivity
    have hw2' : ((N : ℝ) + 1) ^ 2 * w ^ 2 = N * ((N + 1) * s - m ^ 2) := by
      rw [hw2]; field_simp
    field_simp
    linear_combination ((N : ℝ) + 1) * hw2'
  · rw [val0]; unfold UN; split_ifs
    · exact le_rfl
    · exact hba
  · have hi' : (i : ℕ) ≠ 0 := fun h => hi (Fin.ext h)
    have hj' : (j : ℕ) ≠ 0 := fun h => hj (Fin.ext h)
    simp [UN, hi', hj']

noncomputable def Fj (m a : ℝ) (r : ℕ) : ℝ :=
  (m - a) ^ (r + 1) / (Nat.factorial (r + 1) : ℝ) + a * (m - a) ^ r / (Nat.factorial r : ℝ)

lemma e_UN_le {m s : ℝ} {N : ℕ} (hN : 1 ≤ N) (hm : 0 ≤ m) (hlo : m ^ 2 / (N + 1) ≤ s)
    (hhi : s ≤ m ^ 2) (r : ℕ) : e (UN m s N) (r + 1) ≤ Fj m (aN m s N) r := by
  obtain ⟨hF, -, -⟩ := UN_facts hN hm hlo hhi
  have ha0 : 0 ≤ aN m s N := by simpa [UN] using hF.1 0
  have hb0 : 0 ≤ (m - aN m s N) / N := by simpa [UN] using hF.1 ⟨1, by omega⟩
  set b := (m - aN m s N) / N
  have hNpos : (0 : ℝ) < N := by exact_mod_cast hN
  have hQ : Q univ (UN m s N) = (1 + C (aN m s N) * X) * Q univ (fun _ : Fin N => b) := by
    unfold Q; rw [Fin.prod_univ_succ]; simp [UN, Fin.succ_ne_zero, b]
  have hsum : ∑ _i : Fin N, b = m - aN m s N := by
    simp only [sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul, b]; field_simp
  unfold e; rw [hQ, coeff_mul_lin]
  simp only [Nat.succ_ne_zero, if_false, Nat.add_one_sub_one]
  have c1 := coeff_le univ (fun _ : Fin N => b) (fun _ _ => hb0) (r + 1)
  have c2 := coeff_le univ (fun _ : Fin N => b) (fun _ _ => hb0) r
  rw [hsum] at c1 c2
  unfold Fj
  have := mul_le_mul_of_nonneg_left c2 ha0
  rw [mul_div_assoc]
  linarith

lemma aN_tendsto {m s : ℝ} (hs : 0 ≤ s) :
    Filter.Tendsto (fun N : ℕ => aN m s N) Filter.atTop (nhds (Real.sqrt s)) := by
  have h1 : Filter.Tendsto (fun N : ℕ => m / ((N : ℝ) + 1)) Filter.atTop (nhds 0) := by
    have := (tendsto_one_div_add_atTop_nhds_zero_nat (𝕜 := ℝ)).const_mul m
    simpa only [mul_zero, mul_one_div] using this
  have h2 : Filter.Tendsto (fun N : ℕ => ((N : ℝ) / (N + 1))) Filter.atTop (nhds 1) :=
    tendsto_natCast_div_add_atTop (1 : ℝ)
  have h3 : Filter.Tendsto (fun N : ℕ => m ^ 2 / ((N : ℝ) + 1)) Filter.atTop (nhds 0) := by
    have := (tendsto_one_div_add_atTop_nhds_zero_nat (𝕜 := ℝ)).const_mul (m ^ 2)
    simpa only [mul_zero, mul_one_div] using this
  have h4 := (h2.mul ((tendsto_const_nhds (x := s)).sub h3)).sqrt
  have h5 := h1.add h4
  simp only [zero_add, sub_zero, one_mul] at h5
  exact h5

lemma feas_bounds {n : ℕ} {m s : ℝ} {p : Fin n → ℝ} (hp : p ∈ Feas m s) :
    0 ≤ m ∧ 0 ≤ s ∧ s ≤ m ^ 2 ∧ m ^ 2 ≤ n * s := by
  obtain ⟨h0, hm, hs⟩ := hp
  have hm0 : 0 ≤ m := by rw [← hm]; exact sum_nonneg fun i _ => h0 i
  refine ⟨hm0, by rw [← hs]; exact sum_nonneg fun i _ => sq_nonneg _, ?_, ?_⟩
  · rw [← hs, ← hm, sq, sum_mul]
    apply sum_le_sum; intro i _
    rw [sq]; apply mul_le_mul_of_nonneg_left _ (h0 i)
    exact single_le_sum (fun j _ => h0 j) (mem_univ i)
  · rw [← hs, ← hm]
    have := sq_sum_le_card_mul_sum_sq (s := (univ : Finset (Fin n))) (f := p)
    simpa using this

/-- **Upper bound for every `e_j`, `j ≥ 3`, of every feasible list:**
`e_j(p) ≤ (m - √s)^j / j! + √s (m - √s)^(j-1) / (j-1)!`. -/
theorem e_le_limit {n : ℕ} {m s : ℝ} {p : Fin n → ℝ} (hp : p ∈ Feas m s) (r : ℕ) :
    e p (r + 3) ≤ Fj m (Real.sqrt s) (r + 2) := by
  obtain ⟨hm, hs, hhi, hcs⟩ := feas_bounds hp
  have hc : Continuous fun a : ℝ => Fj m a (r + 2) := by unfold Fj; fun_prop
  have ht := (hc.tendsto _).comp (aN_tendsto (m := m) hs)
  refine ge_of_tendsto ht (Filter.eventually_atTop.mpr ⟨max n 1, fun N hN => ?_⟩)
  have hN1 : 1 ≤ N := le_trans (le_max_right _ _) hN
  have hnN : n ≤ N + 1 := by have := le_trans (le_max_left _ _) hN; omega
  have hlo : m ^ 2 / (N + 1) ≤ s := by
    rw [div_le_iff₀ (by positivity)]
    have : (n : ℝ) ≤ N + 1 := by exact_mod_cast hnN
    nlinarith
  obtain ⟨hF, hk, hsh⟩ := UN_facts hN1 hm hlo hhi
  have step1 := e_le_max (by omega) hF 0 hk hsh r (pad (N + 1) p) (pad_feas hnN hp)
  rw [e_pad hnN] at step1
  have step2 := e_UN_le hN1 hm hlo hhi (r + 2)
  exact le_trans step1 step2

end Esym

#print axioms Esym.e_le_max
#print axioms Esym.e_le_limit

/-! # Part 3. The coefficients `A_j`, the tail, and two envelopes for `H` -/

namespace Bounds

open Polynomial Finset Coverage3 Esym
open Shape (Feas)

lemma Lin_eq (g : ℕ → ℝ) (P : ℝ[X]) (N : ℕ) (hN : P.natDegree < N) :
    Lin g P = ∑ i ∈ range N, P.coeff i * g i := by
  conv_lhs => rw [P.as_sum_range' N hN]
  rw [map_sum]; apply sum_congr rfl; intro i _
  rw [← C_mul_X_pow_eq_monomial, Lin_C_mul, Lin_X_pow]

lemma g_exp (i : ℕ) : Final.g i = 8192 ^ 10 *
    ∑ k ∈ range 11, ((Nat.choose 10 k : ℝ) * (-1) ^ k) * ((8191 / 8192 : ℝ) ^ k) ^ i := by
  unfold Final.g Final.gq; push_cast
  rw [mul_pow, show (1 - (8191 / 8192 : ℝ) ^ i) = -(8191 / 8192 : ℝ) ^ i + 1 by ring, add_pow]
  congr 1; apply sum_congr rfl; intro k _
  rw [one_pow, mul_one, neg_pow, ← pow_mul, ← pow_mul, mul_comm i k]; ring

lemma Lin_g_eval (P : ℝ[X]) : Lin Final.g P = 8192 ^ 10 *
    ∑ k ∈ range 11, ((Nat.choose 10 k : ℝ) * (-1) ^ k) * P.eval ((8191 / 8192 : ℝ) ^ k) := by
  rw [Lin_eq Final.g P (P.natDegree + 1) (Nat.lt_succ_self _)]
  simp only [g_exp, mul_sum, eval_eq_sum_range]
  rw [sum_comm]; apply sum_congr rfl; intro k _; apply sum_congr rfl; intro i _; ring

lemma A_eval (j : ℕ) : A Final.g j = 8192 ^ 10 *
    ∑ k ∈ range 11, ((Nat.choose 10 k : ℝ) * (-1) ^ k) * ((8191 / 8192 : ℝ) ^ k - 1) ^ j := by
  unfold A; rw [Lin_g_eval]; simp [eval_pow]

/-- Cancellation-aware bound `|A_j| ≤ 1024 · 8192^10 · (10/8192)^j`. -/
lemma A_abs (j : ℕ) : |A Final.g j| ≤ 1024 * 8192 ^ 10 * (10 / 8192 : ℝ) ^ j := by
  rw [A_eval, abs_mul, abs_of_pos (by norm_num : (0:ℝ) < 8192 ^ 10)]
  have hk : ∀ k ∈ range 11, |((Nat.choose 10 k : ℝ) * (-1) ^ k) * ((8191 / 8192 : ℝ) ^ k - 1) ^ j|
      ≤ (Nat.choose 10 k : ℝ) * (10 / 8192 : ℝ) ^ j := by
    intro k hk
    rw [mem_range] at hk
    rw [abs_mul, abs_mul, abs_pow, abs_neg, abs_one, one_pow, mul_one, abs_pow,
      abs_of_nonneg (by positivity : (0:ℝ) ≤ Nat.choose 10 k)]
    apply mul_le_mul_of_nonneg_left _ (by positivity)
    apply pow_le_pow_left₀ (abs_nonneg _)
    have b := one_add_mul_le_pow (show (-2 : ℝ) ≤ -(1 / 8192) by norm_num) k
    have q1 : (8191 / 8192 : ℝ) ^ k ≤ 1 := pow_le_one₀ (by norm_num) (by norm_num)
    have hk' : (k : ℝ) ≤ 10 := by exact_mod_cast (by omega : k ≤ 10)
    rw [abs_le]; constructor
    · norm_num at b ⊢; nlinarith
    · linarith
  calc 8192 ^ 10 * |∑ k ∈ range 11, ((Nat.choose 10 k : ℝ) * (-1) ^ k) *
          ((8191 / 8192 : ℝ) ^ k - 1) ^ j|
      ≤ 8192 ^ 10 * ∑ k ∈ range 11, (Nat.choose 10 k : ℝ) * (10 / 8192 : ℝ) ^ j := by
        apply mul_le_mul_of_nonneg_left _ (by norm_num)
        exact le_trans (abs_sum_le_sum_abs _ _) (sum_le_sum hk)
    _ = 1024 * 8192 ^ 10 * (10 / 8192 : ℝ) ^ j := by
        rw [← sum_mul]
        have : ∑ k ∈ range 11, (Nat.choose 10 k : ℝ) = 1024 := by
          have := Nat.sum_range_choose 10; exact_mod_cast this
        rw [this]; ring

/-- Exact rational values. -/
def Aq (j : ℕ) : ℚ := ∑ i ∈ range (j + 1), (-1) ^ (j - i) * (Nat.choose j i : ℚ) * Final.gq i

lemma natDeg_pow (j : ℕ) : ((X - 1 : ℝ[X]) ^ j).natDegree < j + 1 := by
  have h1 : (X - 1 : ℝ[X]).natDegree ≤ 1 := by
    compute_degree
  have := natDegree_pow_le_of_le j h1
  omega

lemma A_eq (j : ℕ) : A Final.g j = (Aq j : ℝ) := by
  unfold A Aq
  rw [Lin_eq Final.g _ (j + 1) (natDeg_pow j)]
  push_cast
  apply sum_congr rfl; intro i hi
  rw [show (X - 1 : ℝ[X]) = X + C (-1) by simp; ring, coeff_X_add_C_pow]
  unfold Final.g; ring

lemma Aq_pos : (List.range 8).all (fun r => decide (0 < Aq (r + 3))) = true := by decide +kernel
lemma Aq0 : Aq 0 = 0 := by decide +kernel
lemma Aq1 : Aq 1 = 1 := by decide +kernel

lemma A_pos (r : ℕ) (hr : r < 8) : 0 < A Final.g (r + 3) := by
  rw [A_eq]
  have h := List.all_eq_true.mp Aq_pos r (List.mem_range.mpr hr)
  exact_mod_cast of_decide_eq_true h

/-! ## The tail beyond `j = 10` -/

noncomputable def τ (m : ℝ) : ℝ :=
  2 * 1024 * 8192 ^ 10 * (10 * m / 8192) ^ 11 / (Nat.factorial 11 : ℝ)

lemma e_zero_high {n : ℕ} (p : Fin n → ℝ) (j : ℕ) (hj : n < j) : e p j = 0 := by
  unfold e
  apply coeff_eq_zero_of_natDegree_lt
  have := natDegree_Q (univ : Finset (Fin n)) p
  simp at this; omega

lemma e_le_pow {n : ℕ} {m s : ℝ} {p : Fin n → ℝ} (hp : p ∈ Feas m s) (j : ℕ) :
    e p j ≤ m ^ j / (Nat.factorial j : ℝ) := by
  have := coeff_le univ p (fun l _ => hp.1 l) j
  rw [hp.2.1] at this; exact this

lemma tail_abs {n : ℕ} {m s : ℝ} {p : Fin n → ℝ} (hp : p ∈ Feas m s) (hm : m ≤ 1 / 32) (N : ℕ) :
    |∑ j ∈ Ico 11 N, e p j * A Final.g j| ≤ τ m := by
  have hm0 : 0 ≤ m := (Esym.feas_bounds hp).1
  set x := 10 * m / 8192 with hx
  have hx0 : 0 ≤ x := by positivity
  have hx1 : x ≤ 1 / 2 := by rw [hx]; linarith
  have f11 : (0 : ℝ) < Nat.factorial 11 := by exact_mod_cast Nat.factorial_pos 11
  have term : ∀ j ∈ Ico 11 N, |e p j * A Final.g j| ≤
      1024 * 8192 ^ 10 / (Nat.factorial 11 : ℝ) * x ^ j := by
    intro j hj
    rw [mem_Ico] at hj
    have he0 : 0 ≤ e p j := coeff_nonneg univ p (fun l _ => hp.1 l) j
    rw [abs_mul, abs_of_nonneg he0]
    have h1 := e_le_pow hp j
    have h2 := A_abs j
    have fj : (Nat.factorial 11 : ℝ) ≤ Nat.factorial j := by
      exact_mod_cast Nat.factorial_le hj.1
    calc e p j * |A Final.g j| ≤ m ^ j / (Nat.factorial j : ℝ) *
          (1024 * 8192 ^ 10 * (10 / 8192 : ℝ) ^ j) :=
          mul_le_mul h1 h2 (abs_nonneg _) (by positivity)
      _ ≤ m ^ j / (Nat.factorial 11 : ℝ) * (1024 * 8192 ^ 10 * (10 / 8192 : ℝ) ^ j) := by
          apply mul_le_mul_of_nonneg_right _ (by positivity)
          exact div_le_div_of_nonneg_left (by positivity) f11 fj
      _ = 1024 * 8192 ^ 10 / (Nat.factorial 11 : ℝ) * x ^ j := by
          rw [hx, div_pow, div_pow, mul_pow]; field_simp
  calc |∑ j ∈ Ico 11 N, e p j * A Final.g j|
      ≤ ∑ j ∈ Ico 11 N, 1024 * 8192 ^ 10 / (Nat.factorial 11 : ℝ) * x ^ j :=
        le_trans (abs_sum_le_sum_abs _ _) (sum_le_sum term)
    _ = 1024 * 8192 ^ 10 / (Nat.factorial 11 : ℝ) * ∑ j ∈ Ico 11 N, x ^ j := by rw [mul_sum]
    _ ≤ 1024 * 8192 ^ 10 / (Nat.factorial 11 : ℝ) * (2 * x ^ 11) := by
        apply mul_le_mul_of_nonneg_left _ (by positivity)
        have := geom_sum_Ico_le_of_lt_one (m := 11) (n := N) hx0 (by linarith)
        have h2 : x ^ 11 / (1 - x) ≤ 2 * x ^ 11 := by
          rw [div_le_iff₀ (by linarith)]; nlinarith [pow_nonneg hx0 11]
        linarith
    _ = τ m := by unfold τ; rw [hx]; ring

/-! ## The two envelopes -/

lemma H_split {n : ℕ} {m s : ℝ} {p : Fin n → ℝ} (hp : p ∈ Feas m s) :
    H Final.g p = m + A Final.g 2 * e p 2 +
      ∑ r ∈ range 8, e p (r + 3) * A Final.g (r + 3) +
      ∑ j ∈ Ico 11 (n + 12), e p j * A Final.g j := by
  rw [Esym.H_eq]
  have ext : ∑ j ∈ range (n + 1), e p j * A Final.g j = ∑ j ∈ range (n + 12), e p j * A Final.g j := by
    rw [← sum_range_add_sum_Ico _ (show n + 1 ≤ n + 12 by omega)]
    have : ∑ j ∈ Ico (n + 1) (n + 12), e p j * A Final.g j = 0 := by
      apply sum_eq_zero; intro j hj; rw [mem_Ico] at hj
      rw [e_zero_high p j (by omega), zero_mul]
    rw [this, add_zero]
  rw [ext, ← sum_range_add_sum_Ico _ (show 11 ≤ n + 12 by omega),
    ← sum_range_add_sum_Ico _ (show 3 ≤ 11 by omega), sum_Ico_eq_sum_range]
  have h0 : A Final.g 0 = 0 := by rw [A_eq, Aq0]; simp
  have h1 : A Final.g 1 = 1 := by rw [A_eq, Aq1]; simp
  have e1 : e p 1 = m := by unfold e; rw [(newton univ p).2.1]; exact hp.2.1
  simp only [sum_range_succ, sum_range_zero, h0, h1, e1, zero_add, mul_zero, mul_one,
    show (11 : ℕ) - 3 = 8 from rfl]
  have : ∀ r, 3 + r = r + 3 := fun r => by ring
  simp only [this]; ring

noncomputable def Up (m σ : ℝ) : ℝ :=
  m + A Final.g 2 * ((m ^ 2 - σ ^ 2) / 2) +
    ∑ r ∈ range 8, Fj m σ (r + 2) * A Final.g (r + 3) + τ m

noncomputable def Lo (m σ : ℝ) : ℝ :=
  m + A Final.g 2 * ((m ^ 2 - σ ^ 2) / 2) +
    A Final.g 3 * max 0 ((m ^ 3 - 3 * m * σ ^ 2 + 2 * σ ^ 4 / m) / 6) - τ m

lemma e2_eq {n : ℕ} {m s : ℝ} {p : Fin n → ℝ} (hp : p ∈ Feas m s) : e p 2 = (m ^ 2 - s) / 2 := by
  have := (newton univ p).2.2.1
  unfold e; rw [hp.2.1, hp.2.2] at this; linarith

theorem H_upper {n : ℕ} {m s : ℝ} {p : Fin n → ℝ} (hp : p ∈ Feas m s) (hm : m ≤ 1 / 32) :
    H Final.g p ≤ Up m (Real.sqrt s) := by
  have hs := (Esym.feas_bounds hp).2.1
  rw [H_split hp, e2_eq hp]
  unfold Up
  rw [Real.sq_sqrt hs]
  have t := tail_abs hp hm (n + 12)
  have mid : ∑ r ∈ range 8, e p (r + 3) * A Final.g (r + 3) ≤
      ∑ r ∈ range 8, Fj m (Real.sqrt s) (r + 2) * A Final.g (r + 3) := by
    apply sum_le_sum; intro r hr; rw [mem_range] at hr
    exact mul_le_mul_of_nonneg_right (e_le_limit hp r) (A_pos r hr).le
  have := le_abs_self (∑ j ∈ Ico 11 (n + 12), e p j * A Final.g j)
  linarith

lemma p3_ge {n : ℕ} {m s : ℝ} {p : Fin n → ℝ} (hp : p ∈ Feas m s) : s ^ 2 ≤ m * ∑ i, p i ^ 3 := by
  obtain ⟨h0, hm, hs⟩ := hp
  have cs := sum_mul_sq_le_sq_mul_sq univ (fun i => Real.sqrt (p i)) (fun i => p i * Real.sqrt (p i))
  have e1 : ∀ i, Real.sqrt (p i) * (p i * Real.sqrt (p i)) = p i ^ 2 := by
    intro i; rw [show Real.sqrt (p i) * (p i * Real.sqrt (p i)) = p i * (Real.sqrt (p i)) ^ 2 by ring,
      Real.sq_sqrt (h0 i)]; ring
  have e2 : ∀ i, Real.sqrt (p i) ^ 2 = p i := fun i => Real.sq_sqrt (h0 i)
  have e3 : ∀ i, (p i * Real.sqrt (p i)) ^ 2 = p i ^ 3 := by
    intro i; rw [mul_pow, Real.sq_sqrt (h0 i)]; ring
  simp only [e1, e2, e3] at cs
  rw [hs, hm] at cs; exact cs

theorem H_lower {n : ℕ} {m s : ℝ} {p : Fin n → ℝ} (hp : p ∈ Feas m s) (hm0 : 0 < m)
    (hm : m ≤ 1 / 32) : Lo m (Real.sqrt s) ≤ H Final.g p := by
  have hs := (Esym.feas_bounds hp).2.1
  rw [H_split hp, e2_eq hp]
  unfold Lo
  rw [Real.sq_sqrt hs, show Real.sqrt s ^ 4 = s ^ 2 by
    rw [show (4 : ℕ) = 2 * 2 from rfl, pow_mul, Real.sq_sqrt hs]]
  have t := tail_abs hp hm (n + 12)
  have e3 : max 0 ((m ^ 3 - 3 * m * s + 2 * s ^ 2 / m) / 6) ≤ e p 3 := by
    apply max_le (coeff_nonneg univ p (fun l _ => hp.1 l) 3)
    have nw := (newton univ p).2.2.2
    rw [hp.2.1, hp.2.2] at nw
    have := p3_ge hp
    have : 2 * s ^ 2 / m ≤ 2 * ∑ i, p i ^ 3 := by
      rw [div_le_iff₀ hm0]; nlinarith
    linarith
  have mid : A Final.g 3 * max 0 ((m ^ 3 - 3 * m * s + 2 * s ^ 2 / m) / 6) ≤
      ∑ r ∈ range 8, e p (r + 3) * A Final.g (r + 3) := by
    rw [Finset.sum_range_succ']
    have rest : 0 ≤ ∑ r ∈ range 7, e p (r + 1 + 3) * A Final.g (r + 1 + 3) := by
      apply sum_nonneg; intro r hr; rw [mem_range] at hr
      exact mul_nonneg (coeff_nonneg univ p (fun l _ => hp.1 l) _) (A_pos (r + 1) (by omega)).le
    have := mul_le_mul_of_nonneg_left e3 (A_pos 0 (by norm_num)).le
    simp only [zero_add] at this ⊢
    linarith
  have := neg_abs_le (∑ j ∈ Ico 11 (n + 12), e p j * A Final.g j)
  linarith

end Bounds

#print axioms Bounds.H_upper
#print axioms Bounds.H_lower


/-! # Part 4. The two-variable inequality `Up ≤ (1 + ρ) Lo` and the supremum theorem -/

namespace Supremum

open Polynomial Finset Coverage3 Esym Bounds
open Shape (Feas)

def ρq : ℚ := 219083936 / 1000000000
def Mq : ℚ := 1 / 32
def Kq : ℚ := 2048 * 10 ^ 11 / (8192 * 39916800)
def chi : List ℚ := [(13977458924650027/250000000000), (408443071711383297/500000000000), (5088064396492894987/1000000000000), (4091682289150997933/250000000000), (14728467490155630181/500000000000), (14983569857583176687/500000000000), (16085135578162492959/1000000000000), (3510303199510014363/1000000000000)]
def c2lo : ℚ := (6383594822709/6250000000)
def c3lo : ℚ := (55909835698600107/1000000000000)
def cuts : List ℚ := [(1/8), (3/16), (1/4), (5/16), (3/8), (7/16), (1/2), (9/16), (19/32), (5/8), (41/64), (21/32), (43/64), (87/128), (11/16), (177/256), (89/128), (179/256), (359/512), (45/64), (721/1024), (361/512), (1445/2048), (723/1024), (2893/4096), (1447/2048), (5789/8192), (2895/4096), (11581/16384), (5791/8192), (11583/16384), (23167/32768), (181/256), (46337/65536), (23169/32768), (46339/65536), (92679/131072), (11585/16384), (185361/262144), (92681/131072), (370725/524288), (741451/1048576), (185363/262144), (741453/1048576), (1482907/2097152), (370727/524288), (2965817/4194304), (1482909/2097152), (2965819/4194304), (5931639/8388608), (11863279/16777216), (741455/1048576), (11863281/16777216), (23726563/33554432), (5931641/8388608), (47453129/67108864), (23726565/33554432), (47453131/67108864), (94906263/134217728), (11863283/16777216), (189812529/268435456), (379625059/536870912), (94906265/134217728), (379625061/536870912), (759250123/1073741824), (189812531/268435456), (1518500249/2147483648), (759250125/1073741824), (379625063/536870912), (47453133/67108864), (189812533/268435456), (94906267/134217728), (23726567/33554432), (47453135/67108864), (2965821/4194304), (23726569/33554432), (11863285/16777216), (5931643/8388608), (1482911/2097152), (2965823/4194304), (46341/65536), (1482913/2097152), (741457/1048576), (370729/524288), (185365/262144), (92683/131072), (23171/32768), (46343/65536), (5793/8192), (23173/32768), (11587/16384), (2897/4096), (5795/8192), (1449/2048), (2899/4096), (725/1024), (1451/2048), (363/512), (727/1024), (91/128), (365/512), (183/256), (23/32), (93/128), (47/64), (3/4), (25/32), (13/16), (7/8), (15/16), 1]

def psiq (k : ℕ) (a b : ℚ) : ℚ :=
  (1 - a) ^ (k + 1) / (Nat.factorial (k + 1) : ℚ) + b * (1 - a) ^ k / (Nat.factorial k : ℚ)

def BVq (a b : ℚ) : ℚ :=
  (∑ i ∈ range 8, chi.getD i 0 * Mq ^ i * psiq (i + 2) a b) + (2 + ρq) * Kq * Mq ^ 8 - ρq / Mq ^ 2
    - ρq * c2lo * (1 - b ^ 2) / (2 * Mq) - (1 + ρq) * c3lo * max 0 ((1 - 3 * b ^ 2 + 2 * b ^ 4) / 6)

def boxes : List (ℚ × ℚ) := (0 :: cuts).zip cuts

lemma boxes_ok : boxes.all (fun ab => decide (BVq ab.1 ab.2 ≤ 0)) = true := by decide +kernel
lemma cuts_last : cuts.getLastD 0 = 1 := by decide +kernel
lemma chi_ok : (List.range 8).all (fun i => decide (Aq (i + 3) ≤ chi.getD i 0)) = true := by
  decide +kernel
lemma c2_ok : c2lo ≤ Aq 2 := by decide +kernel
lemma c3_ok : c3lo ≤ Aq 3 := by decide +kernel
lemma c2lo_pos : 0 ≤ c2lo := by decide +kernel
lemma c3lo_pos : 0 ≤ c3lo := by decide +kernel
lemma boxes_range : boxes.all (fun ab => decide (0 ≤ ab.1 ∧ ab.1 ≤ ab.2 ∧ ab.2 ≤ 1)) = true := by
  decide +kernel

lemma cover : ∀ (l : List ℚ) (x0 : ℚ) (r : ℝ), (x0 : ℝ) ≤ r → r ≤ ((l.getLastD x0 : ℚ) : ℝ) →
    l ≠ [] → ∃ ab ∈ (x0 :: l).zip l, ((ab.1 : ℚ) : ℝ) ≤ r ∧ r ≤ ((ab.2 : ℚ) : ℝ)
  | [], _, _, _, _, h => absurd rfl h
  | c :: l', x0, r, h0, h1, _ => by
    by_cases hc : r ≤ (c : ℝ)
    · exact ⟨(x0, c), by simp, h0, hc⟩
    · push_neg at hc
      cases l' with
      | nil => simp at h1; linarith
      | cons c' l'' =>
        have h1' : r ≤ (((c' :: l'').getLastD c : ℚ) : ℝ) := by rw [List.getLastD_cons] at h1; exact h1
        obtain ⟨ab, hab, h⟩ := cover (c' :: l'') c r hc.le h1' (by simp)
        exact ⟨ab, by simp only [List.zip_cons_cons, List.mem_cons] at hab ⊢; right; exact hab, h⟩

noncomputable def ψ (k : ℕ) (r : ℝ) : ℝ :=
  (1 - r) ^ (k + 1) / (Nat.factorial (k + 1) : ℝ) + r * (1 - r) ^ k / (Nat.factorial k : ℝ)

noncomputable def G (m r : ℝ) : ℝ :=
  (∑ i ∈ range 8, A Final.g (i + 3) * m ^ i * ψ (i + 2) r) + (2 + (ρq : ℝ)) * Kq * m ^ 8
    - ρq / m ^ 2 - ρq * A Final.g 2 * (1 - r ^ 2) / (2 * m)
    - (1 + (ρq : ℝ)) * A Final.g 3 * max 0 ((1 - 3 * r ^ 2 + 2 * r ^ 4) / 6)

lemma τ_eq (m : ℝ) : τ m = (Kq : ℝ) * m ^ 11 := by
  unfold τ Kq; push_cast [Nat.factorial]; ring

lemma ψ_nonneg (k : ℕ) {r : ℝ} (h0 : 0 ≤ r) (h1 : r ≤ 1) : 0 ≤ ψ k r := by
  unfold ψ; have : 0 ≤ 1 - r := by linarith
  positivity

lemma identity {m r : ℝ} (hm : 0 < m) :
    Up m (r * m) - (1 + (ρq : ℝ)) * Lo m (r * m) = m ^ 3 * G m r := by
  unfold Up Lo G
  rw [τ_eq]
  have hF : ∀ i : ℕ, Fj m (r * m) (i + 2) = m ^ (i + 3) * ψ (i + 2) r := by
    intro i; unfold Fj ψ
    rw [show m - r * m = m * (1 - r) by ring, mul_pow, mul_pow]
    rw [show i + 2 + 1 = i + 3 by ring]
    field_simp
    try ring
  simp only [hF]
  have hmax : max 0 ((m ^ 3 - 3 * m * (r * m) ^ 2 + 2 * (r * m) ^ 4 / m) / 6) =
      m ^ 3 * max 0 ((1 - 3 * r ^ 2 + 2 * r ^ 4) / 6) := by
    rw [show (m ^ 3 - 3 * m * (r * m) ^ 2 + 2 * (r * m) ^ 4 / m) / 6 =
        m ^ 3 * ((1 - 3 * r ^ 2 + 2 * r ^ 4) / 6) by field_simp]
    rw [mul_max_of_nonneg _ _ (by positivity), mul_zero]
  rw [hmax]
  have hs : ∑ i ∈ range 8, m ^ (i + 3) * ψ (i + 2) r * A Final.g (i + 3) =
      m ^ 3 * ∑ i ∈ range 8, A Final.g (i + 3) * m ^ i * ψ (i + 2) r := by
    rw [mul_sum]; apply sum_congr rfl; intro i _; ring
  rw [hs]
  field_simp; ring

lemma G_mono {m r : ℝ} (hm : 0 < m) (hmM : m ≤ 1 / 32) (h0 : 0 ≤ r) (h1 : r ≤ 1) :
    G m r ≤ G (1 / 32) r := by
  unfold G
  have hA2 : 0 ≤ A Final.g 2 := by rw [A_eq]; exact_mod_cast le_trans c2lo_pos c2_ok
  have hρ : (0 : ℝ) ≤ ρq := by unfold ρq; norm_num
  have hK : (0 : ℝ) ≤ Kq := by unfold Kq; norm_num
  have s1 : ∑ i ∈ range 8, A Final.g (i + 3) * m ^ i * ψ (i + 2) r ≤
      ∑ i ∈ range 8, A Final.g (i + 3) * (1 / 32) ^ i * ψ (i + 2) r := by
    apply sum_le_sum; intro i hi; rw [mem_range] at hi
    apply mul_le_mul_of_nonneg_right _ (ψ_nonneg _ h0 h1)
    exact mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hm.le hmM i) (A_pos i hi).le
  have s2 : (2 + (ρq : ℝ)) * Kq * m ^ 8 ≤ (2 + (ρq : ℝ)) * Kq * (1 / 32) ^ 8 :=
    mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hm.le hmM 8) (by positivity)
  have s3 : (ρq : ℝ) / (1 / 32) ^ 2 ≤ ρq / m ^ 2 :=
    div_le_div_of_nonneg_left hρ (by positivity) (pow_le_pow_left₀ hm.le hmM 2)
  have hr2 : 0 ≤ 1 - r ^ 2 := by nlinarith
  have s4 : (ρq : ℝ) * A Final.g 2 * (1 - r ^ 2) / (2 * (1 / 32)) ≤
      ρq * A Final.g 2 * (1 - r ^ 2) / (2 * m) :=
    div_le_div_of_nonneg_left (by positivity) (by positivity) (by linarith)
  linarith

lemma ψ_box (k : ℕ) {a b r : ℝ} (ha : 0 ≤ a) (har : a ≤ r) (hrb : r ≤ b) (hb : b ≤ 1) :
    ψ k r ≤ (1 - a) ^ (k + 1) / (Nat.factorial (k + 1) : ℝ) + b * (1 - a) ^ k / (Nat.factorial k : ℝ) := by
  unfold ψ
  have h1 : 0 ≤ 1 - r := by linarith
  have h2 : 1 - r ≤ 1 - a := by linarith
  apply add_le_add
  · exact div_le_div_of_nonneg_right (pow_le_pow_left₀ h1 h2 _) (by positivity)
  · apply div_le_div_of_nonneg_right _ (by positivity)
    exact mul_le_mul hrb (pow_le_pow_left₀ h1 h2 _) (by positivity) (by linarith)

lemma ell_box {r b : ℝ} (h0 : 0 ≤ r) (hrb : r ≤ b) (hb : b ≤ 1) :
    max 0 ((1 - 3 * b ^ 2 + 2 * b ^ 4) / 6) ≤ max 0 ((1 - 3 * r ^ 2 + 2 * r ^ 4) / 6) := by
  apply max_le (le_max_left _ _)
  by_cases hf : (1 - 3 * b ^ 2 + 2 * b ^ 4) / 6 ≤ 0
  · exact le_trans hf (le_max_left _ _)
  push_neg at hf
  have hb0 : 0 ≤ b := le_trans h0 hrb
  have hbb : b ^ 2 ≤ 1 := by nlinarith
  have hb2 : b ^ 2 < 1 / 2 := by
    by_contra hc
    have hc' := not_lt.mp hc
    have : 0 ≤ (1 - b ^ 2) * (2 * b ^ 2 - 1) := mul_nonneg (by linarith) (by linarith)
    nlinarith
  have hr2 : r ^ 2 ≤ b ^ 2 := by nlinarith
  apply le_trans _ (le_max_right _ _)
  have : (1 - 3 * r ^ 2 + 2 * r ^ 4) - (1 - 3 * b ^ 2 + 2 * b ^ 4) =
      (b ^ 2 - r ^ 2) * (3 - 2 * (b ^ 2 + r ^ 2)) := by ring
  have h3 : 0 ≤ (b ^ 2 - r ^ 2) * (3 - 2 * (b ^ 2 + r ^ 2)) :=
    mul_nonneg (by linarith) (by nlinarith [sq_nonneg r])
  linarith

lemma G_box {a b : ℚ} (ha : 0 ≤ a) (hb : b ≤ 1) {r : ℝ} (har : (a : ℝ) ≤ r) (hrb : r ≤ (b : ℝ)) :
    G (1 / 32) r ≤ (BVq a b : ℝ) := by
  have ha' : (0 : ℝ) ≤ a := by exact_mod_cast ha
  have hb' : (b : ℝ) ≤ 1 := by exact_mod_cast hb
  have h0 : 0 ≤ r := le_trans ha' har
  have h1 : r ≤ 1 := le_trans hrb hb'
  unfold G BVq
  have hρ : (0 : ℝ) ≤ ρq := by unfold ρq; norm_num
  push_cast
  have hM : ((Mq : ℚ) : ℝ) = 1 / 32 := by unfold Mq; norm_num
  rw [hM]
  -- sum term
  have s1 : ∑ i ∈ range 8, A Final.g (i + 3) * (1 / 32 : ℝ) ^ i * ψ (i + 2) r ≤
      ∑ i ∈ range 8, ((chi.getD i 0 : ℚ) : ℝ) * (1 / 32) ^ i * ((psiq (i + 2) a b : ℚ) : ℝ) := by
    apply sum_le_sum; intro i hi; rw [mem_range] at hi
    have hps : ((psiq (i + 2) a b : ℚ) : ℝ) =
        (1 - (a : ℝ)) ^ (i + 2 + 1) / (Nat.factorial (i + 2 + 1) : ℝ) +
          (b : ℝ) * (1 - (a : ℝ)) ^ (i + 2) / (Nat.factorial (i + 2) : ℝ) := by
      unfold psiq; push_cast; ring
    rw [hps]
    have hc : A Final.g (i + 3) ≤ ((chi.getD i 0 : ℚ) : ℝ) := by
      rw [A_eq]; exact_mod_cast of_decide_eq_true (List.all_eq_true.mp chi_ok i (List.mem_range.mpr hi))
    apply mul_le_mul _ (ψ_box (i + 2) ha' har hrb hb') (ψ_nonneg _ h0 h1)
    · exact mul_nonneg (le_trans (A_pos i hi).le hc) (by positivity)
    · exact mul_le_mul_of_nonneg_right hc (by positivity)
  have hA2 : ((c2lo : ℚ) : ℝ) ≤ A Final.g 2 := by rw [A_eq]; exact_mod_cast c2_ok
  have hA3 : ((c3lo : ℚ) : ℝ) ≤ A Final.g 3 := by rw [A_eq]; exact_mod_cast c3_ok
  have hc2 : (0 : ℝ) ≤ c2lo := by exact_mod_cast c2lo_pos
  have hc3 : (0 : ℝ) ≤ c3lo := by exact_mod_cast c3lo_pos
  have hA2p : 0 ≤ A Final.g 2 := le_trans hc2 hA2
  have hA3p : 0 ≤ A Final.g 3 := le_trans hc3 hA3
  have s4 : (ρq : ℝ) * c2lo * (1 - (b : ℝ) ^ 2) / (2 * (1 / 32)) ≤
      ρq * A Final.g 2 * (1 - r ^ 2) / (2 * (1 / 32)) := by
    apply div_le_div_of_nonneg_right _ (by norm_num)
    apply mul_le_mul (mul_le_mul_of_nonneg_left hA2 hρ) (by nlinarith) (by nlinarith)
      (mul_nonneg hρ hA2p)
  have s5 : (1 + (ρq : ℝ)) * c3lo * max 0 ((1 - 3 * (b : ℝ) ^ 2 + 2 * (b : ℝ) ^ 4) / 6) ≤
      (1 + (ρq : ℝ)) * A Final.g 3 * max 0 ((1 - 3 * r ^ 2 + 2 * r ^ 4) / 6) := by
    apply mul_le_mul (mul_le_mul_of_nonneg_left hA3 (by positivity)) (ell_box h0 hrb hb')
      (le_max_left _ _) (mul_nonneg (by linarith) hA3p)
  linarith

theorem G_nonpos {r : ℝ} (h0 : 0 ≤ r) (h1 : r ≤ 1) : G (1 / 32) r ≤ 0 := by
  have hl : r ≤ ((cuts.getLastD 0 : ℚ) : ℝ) := by rw [cuts_last]; simpa using h1
  obtain ⟨ab, hab, hlo, hhi⟩ := cover cuts 0 r (by simpa using h0) hl (by decide)
  have hr := of_decide_eq_true (List.all_eq_true.mp boxes_range ab hab)
  have hv := of_decide_eq_true (List.all_eq_true.mp boxes_ok ab hab)
  have := G_box hr.1 hr.2.2 hlo hhi
  have hv' : ((BVq ab.1 ab.2 : ℚ) : ℝ) ≤ 0 := by exact_mod_cast hv
  linarith

theorem Up_le_Lo {m σ : ℝ} (hm : 0 < m) (hmM : m ≤ 1 / 32) (h0 : 0 ≤ σ) (h1 : σ ≤ m) :
    Up m σ ≤ (1 + (ρq : ℝ)) * Lo m σ := by
  set r := σ / m
  have hσ : σ = r * m := (div_mul_cancel₀ σ hm.ne').symm
  have hr0 : 0 ≤ r := div_nonneg h0 hm.le
  have hr1 : r ≤ 1 := by rw [div_le_one hm]; exact h1
  rw [hσ]
  have := identity (r := r) hm
  have hG := le_trans (G_mono hm hmM hr0 hr1) (G_nonpos hr0 hr1)
  have : m ^ 3 * G m r ≤ 0 := mul_nonpos_of_nonneg_of_nonpos (by positivity) hG
  linarith

/-- **Supremum theorem (upper bound).** For every `0 < m ≤ 1/32` and every `s`, any two lists of
independent trial probabilities with mean `m` and sum of squares `s` (of any lengths) have
`H(p) ≤ 1.219083936 · H(q)`: equal first two moments fix expected ten-tree coverage within 21.9083936%. -/
theorem sup_bound {n n' : ℕ} {m s : ℝ} (hm0 : 0 < m) (hm : m ≤ 1 / 32) {p : Fin n → ℝ}
    {q : Fin n' → ℝ} (hp : p ∈ Feas m s) (hq : q ∈ Feas m s) :
    H Final.g p ≤ (1 + 219083936 / 1000000000) * H Final.g q := by
  obtain ⟨-, hs, hsm, -⟩ := Esym.feas_bounds hp
  have h0 : 0 ≤ Real.sqrt s := Real.sqrt_nonneg s
  have h1 : Real.sqrt s ≤ m := by
    rw [show m = Real.sqrt (m ^ 2) by rw [Real.sqrt_sq hm0.le]]
    exact Real.sqrt_le_sqrt hsm
  have key := Up_le_Lo hm0 hm h0 h1
  have hρ : ((ρq : ℚ) : ℝ) = 219083936 / 1000000000 := by unfold ρq; norm_num
  rw [hρ] at key
  calc H Final.g p ≤ Up m (Real.sqrt s) := H_upper hp hm
    _ ≤ (1 + 219083936 / 1000000000) * Lo m (Real.sqrt s) := key
    _ ≤ (1 + 219083936 / 1000000000) * H Final.g q :=
        mul_le_mul_of_nonneg_left (H_lower hq hm0 hm) (by norm_num)

end Supremum

#print axioms Supremum.sup_bound

/-! # Part 5. Sharpness: an explicit pair reaching ratio `1.219083934` -/

namespace Sharp

open Polynomial Finset Coverage3 Esym Bounds Supremum
open Shape (Feas)

def Nn : ℕ := 1000000000
def aq : ℚ := 1707106780236181961 / 77254833959557822752
def bq : ℚ := 707106781 / 77254833959557822752
def xq : ℚ := 37722086890625000 / 2414213561236181961
def yq : ℚ := 1207106780736181961 / 77254833959557822752
def sq : ℚ := xq ^ 2 + yq ^ 2
def ρlo : ℚ := 219083934 / 1000000000

lemma moments_ok : aq + Nn * bq = 1 / 32 ∧ xq + yq = 1 / 32 ∧ aq ^ 2 + Nn * bq ^ 2 = sq ∧
    0 ≤ aq ∧ 0 ≤ bq ∧ 0 ≤ xq ∧ 0 ≤ yq := by decide +kernel

lemma coeff_pow_lin (b : ℝ) (N : ℕ) : ∀ j, ((1 + C b * X) ^ N).coeff j = (N.choose j : ℝ) * b ^ j := by
  induction N with
  | zero => intro j; cases j <;> simp [coeff_one]
  | succ N ih =>
    intro j
    rw [pow_succ', coeff_mul_lin]
    cases j with
    | zero => simp [ih]
    | succ j => simp [ih, Nat.choose_succ_succ', pow_succ]; ring

section generic
variable (N : ℕ) (a b x y m s : ℝ)

noncomputable def U : Fin (N + 1) → ℝ := fun i => if (i : ℕ) = 0 then a else b
noncomputable def L : Fin 2 → ℝ := ![x, y]

variable {N a b x y m s}

lemma U_feas (h1 : a + N * b = m) (h3 : a ^ 2 + N * b ^ 2 = s) (h4 : 0 ≤ a) (h5 : 0 ≤ b) :
    U N a b ∈ Feas m s := by
  have v0 : U N a b 0 = a := by simp [U]
  have vs : ∀ i : Fin N, U N a b i.succ = b := fun i => by simp [U, Fin.succ_ne_zero]
  refine ⟨fun i => ?_, ?_, ?_⟩
  · unfold U; split_ifs
    · exact h4
    · exact h5
  · rw [Fin.sum_univ_succ, v0]; simp only [vs, sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul]
    exact h1
  · rw [Fin.sum_univ_succ, v0]; simp only [vs, sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul]
    exact h3

lemma L_feas (h2 : x + y = m) (h3 : x ^ 2 + y ^ 2 = s) (h6 : 0 ≤ x) (h7 : 0 ≤ y) :
    L x y ∈ Feas m s := by
  refine ⟨fun i => ?_, ?_, ?_⟩
  · fin_cases i
    · simpa [L] using h6
    · simpa [L] using h7
  · simpa [L, Fin.sum_univ_two] using h2
  · simpa [L, Fin.sum_univ_two] using h3

lemma choose_cast (N j : ℕ) : (N.choose j : ℝ) = (N.descFactorial j : ℝ) / (Nat.factorial j : ℝ) := by
  rw [Nat.descFactorial_eq_factorial_mul_choose]; push_cast
  field_simp

lemma e_U (j : ℕ) : e (U N a b) (j + 1) =
    (N.descFactorial (j + 1) : ℝ) / (Nat.factorial (j + 1) : ℝ) * b ^ (j + 1) +
      a * ((N.descFactorial j : ℝ) / (Nat.factorial j : ℝ) * b ^ j) := by
  have hQ : Q univ (U N a b) = (1 + C a * X) * (1 + C b * X) ^ N := by
    unfold Q; rw [Fin.prod_univ_succ]; simp [U, Fin.succ_ne_zero]
  unfold e; rw [hQ, coeff_mul_lin]
  simp only [Nat.succ_ne_zero, if_false, Nat.add_one_sub_one, coeff_pow_lin, choose_cast]

lemma H_L (hm : m ≤ 1 / 32) (hL : L x y ∈ Feas m s) :
    H Final.g (L x y) = m + A Final.g 2 * ((m ^ 2 - s) / 2) := by
  rw [H_split hL, e2_eq hL]
  have z : ∀ j, 2 < j → e (L x y) j = 0 := fun j hj => e_zero_high (L x y) j hj
  rw [sum_eq_zero (fun r _ => by rw [z (r + 3) (by omega), zero_mul]),
    sum_eq_zero (fun j hj => by rw [mem_Ico] at hj; rw [z j (by omega), zero_mul])]
  ring

lemma H_U_ge (hm : m ≤ 1 / 32) (hU : U N a b ∈ Feas m s) :
    m + A Final.g 2 * ((m ^ 2 - s) / 2) +
      ∑ r ∈ range 8, ((N.descFactorial (r + 3) : ℝ) / (Nat.factorial (r + 3) : ℝ) * b ^ (r + 3) +
        a * ((N.descFactorial (r + 2) : ℝ) / (Nat.factorial (r + 2) : ℝ) * b ^ (r + 2))) *
          A Final.g (r + 3) - (Kq : ℝ) * m ^ 11 ≤ H Final.g (U N a b) := by
  rw [H_split hU, e2_eq hU]
  have t := tail_abs hU hm (N + 1 + 12)
  rw [τ_eq] at t
  have hs : ∑ r ∈ range 8, e (U N a b) (r + 3) * A Final.g (r + 3) =
      ∑ r ∈ range 8, ((N.descFactorial (r + 3) : ℝ) / (Nat.factorial (r + 3) : ℝ) * b ^ (r + 3) +
        a * ((N.descFactorial (r + 2) : ℝ) / (Nat.factorial (r + 2) : ℝ) * b ^ (r + 2))) *
          A Final.g (r + 3) := by
    apply sum_congr rfl; intro r _; rw [show r + 3 = (r + 2) + 1 by ring, e_U]
  rw [hs]
  have := neg_abs_le (∑ j ∈ Ico 11 (N + 1 + 12), e (U N a b) j * A Final.g j)
  linarith

end generic

def eUq (j : ℕ) : ℚ :=
  (Nn.descFactorial (j + 1) : ℚ) / (Nat.factorial (j + 1) : ℚ) * bq ^ (j + 1) +
    aq * ((Nn.descFactorial j : ℚ) / (Nat.factorial j : ℚ) * bq ^ j)

lemma final_q : (1 + ρlo) * (1 / 32 + Aq 2 * ((1 / 32) ^ 2 - sq) / 2) ≤
    1 / 32 + Aq 2 * ((1 / 32) ^ 2 - sq) / 2 +
      ∑ r ∈ range 8, eUq (r + 2) * Aq (r + 3) - Kq * (1 / 32) ^ 11 := by decide +kernel

/-- **Sharpness.** An explicit list of one billion and one trial probabilities and a list of two,
with the same mean `1/32` and the same sum of squares, whose expected coverages differ by more
than 21.9083934%. Together with `Supremum.sup_bound` this brackets the best constant in
`[0.219083934, 0.219083936]`. -/
theorem sharp : U Nn aq bq ∈ Feas (1 / 32) (sq : ℝ) ∧ L xq yq ∈ Feas (1 / 32) (sq : ℝ) ∧
    (1 + 219083934 / 1000000000 : ℝ) * H Final.g (L xq yq) ≤ H Final.g (U Nn aq bq) := by
  obtain ⟨h1, h2, h3, h4, h5, h6, h7⟩ := moments_ok
  have r1 : (aq : ℝ) + (Nn : ℝ) * bq = 1 / 32 := by
    have := congrArg (fun q : ℚ => (q : ℝ)) h1; push_cast at this; linarith
  have r2 : (xq : ℝ) + yq = 1 / 32 := by
    have := congrArg (fun q : ℚ => (q : ℝ)) h2; push_cast at this; linarith
  have r3 : (aq : ℝ) ^ 2 + (Nn : ℝ) * bq ^ 2 = sq := by
    have := congrArg (fun q : ℚ => (q : ℝ)) h3; push_cast at this; linarith
  have r3' : (xq : ℝ) ^ 2 + yq ^ 2 = sq := by unfold sq; push_cast; ring
  have hU := U_feas r1 r3 (by exact_mod_cast h4) (by exact_mod_cast h5)
  have hL := L_feas r2 r3' (by exact_mod_cast h6) (by exact_mod_cast h7)
  refine ⟨hU, hL, ?_⟩
  have hq := final_q
  have hr := (Rat.cast_le (K := ℝ)).mpr hq
  have hs : ∀ r ∈ range 8, ((eUq (r + 2) * Aq (r + 3) : ℚ) : ℝ) =
      ((Nn.descFactorial (r + 3) : ℝ) / (Nat.factorial (r + 3) : ℝ) * (bq : ℝ) ^ (r + 3) +
        (aq : ℝ) * ((Nn.descFactorial (r + 2) : ℝ) / (Nat.factorial (r + 2) : ℝ) * (bq : ℝ) ^ (r + 2))) *
          A Final.g (r + 3) := by
    intro r _; rw [A_eq]; unfold eUq; push_cast; ring
  rw [Rat.cast_sub, Rat.cast_add, Rat.cast_sum, sum_congr rfl hs] at hr
  have hρ : ((ρlo : ℚ) : ℝ) = 219083934 / 1000000000 := by unfold ρlo; norm_num
  have hA2 : ((Aq 2 : ℚ) : ℝ) = A Final.g 2 := (A_eq 2).symm
  push_cast [hρ, hA2] at hr
  rw [H_L (le_refl _) hL]
  have := H_U_ge (le_refl _) hU
  linarith

end Sharp

#print axioms Sharp.sharp

/-- **The best constant, to nine digits.** Every pair of lists with equal mean `m ≤ 1/32` and equal
sum of squares has coverage ratio at most `1.219083936`, and some pair at `m = 1/32` reaches
`1.219083934`. -/
theorem FORS.bracket :
    (∀ (n n' : ℕ) (m s : ℝ) (p : Fin n → ℝ) (q : Fin n' → ℝ), 0 < m → m ≤ 1 / 32 →
        p ∈ Shape.Feas m s → q ∈ Shape.Feas m s → Coverage3.H Final.g p ≤ (1 + 219083936 / 1000000000) * Coverage3.H Final.g q) ∧
    (∃ (n n' : ℕ) (s : ℝ) (p : Fin n → ℝ) (q : Fin n' → ℝ), p ∈ Shape.Feas (1 / 32) s ∧
        q ∈ Shape.Feas (1 / 32) s ∧ (1 + 219083934 / 1000000000) * Coverage3.H Final.g q ≤ Coverage3.H Final.g p) :=
  ⟨fun _ _ _ _ _ _ hm0 hm hp hq => Supremum.sup_bound hm0 hm hp hq,
    ⟨_, _, _, _, _, Sharp.sharp⟩⟩

#print axioms FORS.bracket
