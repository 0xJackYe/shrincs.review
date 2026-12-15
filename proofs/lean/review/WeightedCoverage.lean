import Mathlib

/-!
# A weighted coverage bound for ordered target lists

Review proof for TASK-030519 (registry entry PRF-000007). Original work, MIT licence.

## Setting

An ordered list of `p` independent uniform draws with replacement from `N` trees is a function
`ω : Fin p → Fin N`. The uniform law on these functions is the law of `p` independent uniform
draws, and `E f = (∑ ω, f ω) / N ^ p` is its expectation. `load ω i` is the number of positions
of `ω` that hit tree `i`.

For counts `d ω i j ≤ load ω i` (ten per tree, arbitrary functions of the whole ordered list)
the coverage product bound in units of `2^(-128)` is

  `coverage d ω = (∑ i, ∏ j, d ω i j) / 2 ^ 47`.

## Main statement (`weighted_coverage_bound`)

For `N = 2^45`, every `p ≤ 2^40`, every such `d` and every weight `r` on lists with
`0 ≤ r ω ≤ 2^25` and `E r = 1`:

  `E (fun ω => r ω * max 2 (coverage d ω)) ≤ 8003 / 4000`.

The weight is an arbitrary function of the ordered list. It need not be symmetric in the
positions and need not factor over trees.

## Further statements

* `weighted_charge_bound`: the same bound for any charge `Y ω ≤ max 2 (coverage d ω)`.
* `two_le_weighted_coverage`: the weighted mean is at least `2`.
* `conditional_coverage_bound`: for a randomized event that occurs with probability
  `a ω ∈ [0, 1]` given the list and has total probability `E a ≥ 2^(-25)`, the conditional
  mean `E (a * max 2 C) / E a` is at most `8003 / 4000`.
* `conditional_coverage_bound_event`: the same for a set `A` of lists with
  `|A| / N ^ p ≥ 2^(-25)`.
* `weighted_coverage_bound_aux`: the same bound on any finite probability space whose
  tree-list marginal is uniform, so counts and weights may also depend on leaf indices or
  other side information.

## Proof route

1. `E_succ_load`, `E_succ_load₂`: the effect of one more uniform draw on a function of one
   load, or of two distinct loads.
2. `E_ff_load`, `E_ff_load_mul`: exact falling-factorial moments, by induction on `p`:
   `E[G_i^(a)] = p^(a) / N^a` and, for `i ≠ j`, `E[G_i^(a) G_j^(b)] = p^(a+b) / N^(a+b)`.
   Different loads share the fixed total `p`; they are not treated as independent.
3. `ff_add_le_mul`: `p^(a+b) ≤ p^(a) p^(b)`, which gives the sign of the covariance
   (`E_ffPoly_mul_le`, `E_pow_ten_mul_le`).
4. `pow_ten_eq`, `pow_twenty_eq`: tenth and twentieth powers in the falling-factorial basis,
   with Stirling numbers as coefficients, checked by `ring`.
5. `variance_sum_pow_ten_le`: `Var(∑ i, G_i^10) ≤ N * E[G^20]`.
6. `max_two_le`: `max 2 c ≤ 2 + (S/s - μ)^2 / (4 (2 - μ))` for `c ≤ S/s`, `μ = E[S/s] < 2`.
7. `weighted_coverage_general`: the weight cap `R` enters in one step only,
   `r ω * Q ω ≤ R * Q ω` for the nonnegative excess `Q`.
8. `m10_le`, `m20_le`, `pinned_ratio_le`: at `p / N ≤ 1/32` the moments are at most
   `8489/10000` and `88045`, and `2^25 * Var / (4 (2 - μ)) ≤ 3/4000`.

## Checking

With Lean `leanprover/lean4:v4.36.0` and Mathlib `v4.36.0`, in any Lake project that requires
that Mathlib tag: `lake env lean proofs/lean/review/WeightedCoverage.lean`. The file has no
`sorry`, no added axiom and no `native_decide`; the `#print axioms` commands at the end list
`propext`, `Classical.choice` and `Quot.sound` only.
-/

namespace ShrincsReview.WeightedCoverage

open Finset

/-! ## Falling factorials as real functions -/

/-- `ff j x = x (x - 1) ⋯ (x - j + 1)`. -/
def ff : ℕ → ℝ → ℝ
  | 0, _ => 1
  | j + 1, x => ff j x * (x - j)

@[simp] lemma ff_zero (x : ℝ) : ff 0 x = 1 := rfl

lemma ff_succ (j : ℕ) (x : ℝ) : ff (j + 1) x = ff j x * (x - j) := rfl

/-- The forward difference of a falling factorial. -/
lemma ff_succ_shift (j : ℕ) (x : ℝ) :
    ff (j + 1) (x + 1) = ff (j + 1) x + (j + 1) * ff j x := by
  induction j with
  | zero => simp [ff_succ]
  | succ j ih =>
    rw [ff_succ (j + 1) (x + 1), ih, ff_succ (j + 1) x, ff_succ j x]
    push_cast
    ring

lemma ff_eq_zero_of_lt {j p : ℕ} (h : p < j) : ff j (p : ℝ) = 0 := by
  induction j with
  | zero => omega
  | succ j ih =>
    rw [ff_succ]
    rcases Nat.lt_succ_iff_lt_or_eq.mp h with h' | h'
    · rw [ih h', zero_mul]
    · subst h'; simp

lemma ff_succ_zero (j : ℕ) : ff (j + 1) (0 : ℝ) = 0 := by
  simpa using ff_eq_zero_of_lt (Nat.succ_pos j)

lemma ff_nonneg (j p : ℕ) : 0 ≤ ff j (p : ℝ) := by
  induction j with
  | zero => simp
  | succ j ih =>
    rw [ff_succ]
    rcases le_or_gt j p with h | h
    · exact mul_nonneg ih (sub_nonneg.mpr (by exact_mod_cast h))
    · rw [ff_eq_zero_of_lt h, zero_mul]

lemma ff_le_pow (j p : ℕ) : ff j (p : ℝ) ≤ (p : ℝ) ^ j := by
  induction j with
  | zero => simp
  | succ j ih =>
    rw [ff_succ, pow_succ]
    rcases le_or_gt j p with h | h
    · have h1 : (0 : ℝ) ≤ (p : ℝ) - j := sub_nonneg.mpr (by exact_mod_cast h)
      have h2 : (p : ℝ) - j ≤ p := by linarith [(Nat.cast_nonneg j : (0 : ℝ) ≤ j)]
      exact mul_le_mul ih h2 h1 (pow_nonneg (Nat.cast_nonneg p) j)
    · rw [ff_eq_zero_of_lt h, zero_mul]; positivity

/-- `p (p-1) ⋯ (p-a-b+1) ≤ (p ⋯ (p-a+1)) (p ⋯ (p-b+1))` at natural arguments. -/
lemma ff_add_le_mul (a b p : ℕ) : ff (a + b) (p : ℝ) ≤ ff a p * ff b p := by
  induction b with
  | zero => simp
  | succ b ih =>
    rcases le_or_gt (a + b) p with h | h
    · have h1 : (0 : ℝ) ≤ (p : ℝ) - ((a + b : ℕ) : ℝ) := sub_nonneg.mpr (by exact_mod_cast h)
      have h2 : (p : ℝ) - ((a + b : ℕ) : ℝ) ≤ (p : ℝ) - (b : ℝ) := by
        push_cast; linarith [(Nat.cast_nonneg a : (0 : ℝ) ≤ a)]
      calc ff (a + (b + 1)) (p : ℝ) = ff (a + b) p * ((p : ℝ) - ((a + b : ℕ) : ℝ)) := by
            rw [← add_assoc, ff_succ]
        _ ≤ (ff a p * ff b p) * ((p : ℝ) - b) :=
            mul_le_mul ih h2 h1 (mul_nonneg (ff_nonneg a p) (ff_nonneg b p))
        _ = ff a p * ff (b + 1) p := by rw [ff_succ]; ring
    · calc ff (a + (b + 1)) (p : ℝ) = 0 := ff_eq_zero_of_lt (by omega)
        _ ≤ ff a p * ff (b + 1) p := mul_nonneg (ff_nonneg a p) (ff_nonneg (b + 1) p)

/-! ## Ordered lists, loads and the uniform expectation -/

/-- Number of positions of the ordered list `ω` that hit tree `i`. -/
def load {N p : ℕ} (ω : Fin p → Fin N) (i : Fin N) : ℕ :=
  (univ.filter fun t => ω t = i).card

/-- Prepending a draw `v` raises the load of tree `v` by one and leaves the others. -/
lemma load_cons {N p : ℕ} (v : Fin N) (ω : Fin p → Fin N) (i : Fin N) :
    load (Fin.cons v ω : Fin (p + 1) → Fin N) i = load ω i + if v = i then 1 else 0 := by
  unfold load
  rw [Finset.card_filter, Finset.card_filter, Fin.sum_univ_succ]
  simp only [Fin.cons_zero, Fin.cons_succ]
  ring

/-- Expectation under the uniform law on ordered lists of `p` draws from `N` trees. -/
noncomputable def E {N p : ℕ} (f : (Fin p → Fin N) → ℝ) : ℝ :=
  (∑ ω, f ω) / (N : ℝ) ^ p

section Elemmas

variable {N p : ℕ}

lemma E_add (f g : (Fin p → Fin N) → ℝ) : E (fun ω => f ω + g ω) = E f + E g := by
  simp only [E, Finset.sum_add_distrib, add_div]

lemma E_sub (f g : (Fin p → Fin N) → ℝ) : E (fun ω => f ω - g ω) = E f - E g := by
  simp only [E, Finset.sum_sub_distrib, sub_div]

lemma E_const_mul (c : ℝ) (f : (Fin p → Fin N) → ℝ) : E (fun ω => c * f ω) = c * E f := by
  simp only [E, ← Finset.mul_sum, mul_div_assoc]

lemma E_mul_const (f : (Fin p → Fin N) → ℝ) (c : ℝ) : E (fun ω => f ω * c) = E f * c := by
  simp only [E, ← Finset.sum_mul, div_mul_eq_mul_div]

lemma E_div_const (f : (Fin p → Fin N) → ℝ) (c : ℝ) : E (fun ω => f ω / c) = E f / c := by
  simp only [div_eq_mul_inv, E_mul_const]

lemma E_sum {ι : Type*} (s : Finset ι) (f : ι → (Fin p → Fin N) → ℝ) :
    E (fun ω => ∑ a ∈ s, f a ω) = ∑ a ∈ s, E (f a) := by
  unfold E
  rw [Finset.sum_comm, Finset.sum_div]

lemma E_mono {f g : (Fin p → Fin N) → ℝ} (h : ∀ ω, f ω ≤ g ω) : E f ≤ E g := by
  unfold E
  exact div_le_div_of_nonneg_right (Finset.sum_le_sum fun ω _ => h ω) (by positivity)

lemma E_nonneg {f : (Fin p → Fin N) → ℝ} (h : ∀ ω, 0 ≤ f ω) : 0 ≤ E f := by
  unfold E
  exact div_nonneg (Finset.sum_nonneg fun ω _ => h ω) (by positivity)

/-- Mean of a function against the indicator of a set of lists. -/
lemma E_indicator_mul (A : Finset (Fin p → Fin N))
    (f : (Fin p → Fin N) → ℝ) :
    E (fun ω => (if ω ∈ A then (1 : ℝ) else 0) * f ω) = (∑ ω ∈ A, f ω) / (N : ℝ) ^ p := by
  unfold E
  simp only [ite_mul, one_mul, zero_mul]
  rw [Finset.sum_ite_mem, Finset.univ_inter]

/-- Probability of a set of lists. -/
lemma E_indicator (A : Finset (Fin p → Fin N)) :
    E (fun ω => if ω ∈ A then (1 : ℝ) else 0) = A.card / (N : ℝ) ^ p := by
  unfold E
  rw [Finset.sum_ite_mem, Finset.univ_inter, Finset.sum_const, nsmul_eq_mul, mul_one]

lemma E_const (hN : 0 < N) (c : ℝ) : E (fun _ : Fin p → Fin N => c) = c := by
  have hN' : (N : ℝ) ^ p ≠ 0 := pow_ne_zero _ (Nat.cast_ne_zero.mpr hN.ne')
  simp only [E, Finset.sum_const, Finset.card_univ, Fintype.card_pi_const, Fintype.card_fin,
    nsmul_eq_mul, Nat.cast_pow]
  field_simp

end Elemmas

/-! ## One more draw -/

/-- Splitting off the first draw of a list of `p + 1` draws. -/
lemma sum_cons {N p : ℕ} (Ψ : (Fin (p + 1) → Fin N) → ℝ) :
    ∑ ω', Ψ ω' = ∑ v : Fin N, ∑ ω : Fin p → Fin N, Ψ (Fin.cons v ω) := by
  rw [← (Fin.consEquiv (fun _ : Fin (p + 1) => Fin N)).sum_comp Ψ, Fintype.sum_prod_type]
  rfl

/-- Effect of one more uniform draw on a function of one load. -/
lemma E_succ_load {N p : ℕ} (hN : 0 < N) (Φ : ℕ → ℝ) (i : Fin N) :
    E (fun ω : Fin (p + 1) → Fin N => Φ (load ω i)) =
      E (fun ω : Fin p → Fin N => Φ (load ω i)) +
        (E (fun ω : Fin p → Fin N => Φ (load ω i + 1)) -
          E (fun ω : Fin p → Fin N => Φ (load ω i))) / N := by
  have hN' : (N : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr hN.ne'
  have key : ∀ v : Fin N, (∑ ω : Fin p → Fin N, Φ (load (Fin.cons v ω : Fin (p + 1) → Fin N) i)) =
      (∑ ω : Fin p → Fin N, Φ (load ω i)) +
        if v = i then ((∑ ω : Fin p → Fin N, Φ (load ω i + 1)) -
          ∑ ω : Fin p → Fin N, Φ (load ω i)) else 0 := by
    intro v
    by_cases h : v = i <;> simp [load_cons, h]
  unfold E
  rw [sum_cons, Finset.sum_congr rfl (fun v _ => key v), Finset.sum_add_distrib,
    Finset.sum_const, Finset.sum_ite_eq', Finset.card_univ, Fintype.card_fin]
  simp only [Finset.mem_univ, ite_true, nsmul_eq_mul, pow_succ]
  field_simp

/-- Effect of one more uniform draw on a function of two distinct loads. -/
lemma E_succ_load₂ {N p : ℕ} (hN : 0 < N) (Φ : ℕ → ℕ → ℝ) {i j : Fin N} (hij : i ≠ j) :
    E (fun ω : Fin (p + 1) → Fin N => Φ (load ω i) (load ω j)) =
      E (fun ω : Fin p → Fin N => Φ (load ω i) (load ω j)) +
        (E (fun ω : Fin p → Fin N => Φ (load ω i + 1) (load ω j)) -
          E (fun ω : Fin p → Fin N => Φ (load ω i) (load ω j))) / N +
        (E (fun ω : Fin p → Fin N => Φ (load ω i) (load ω j + 1)) -
          E (fun ω : Fin p → Fin N => Φ (load ω i) (load ω j))) / N := by
  have hN' : (N : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr hN.ne'
  have key : ∀ v : Fin N,
      (∑ ω : Fin p → Fin N, Φ (load (Fin.cons v ω : Fin (p + 1) → Fin N) i)
        (load (Fin.cons v ω : Fin (p + 1) → Fin N) j)) =
      (∑ ω : Fin p → Fin N, Φ (load ω i) (load ω j)) +
        (if v = i then ((∑ ω : Fin p → Fin N, Φ (load ω i + 1) (load ω j)) -
          ∑ ω : Fin p → Fin N, Φ (load ω i) (load ω j)) else 0) +
        (if v = j then ((∑ ω : Fin p → Fin N, Φ (load ω i) (load ω j + 1)) -
          ∑ ω : Fin p → Fin N, Φ (load ω i) (load ω j)) else 0) := by
    intro v
    by_cases h : v = i
    · simp [load_cons, h, hij]
    · by_cases h' : v = j
      · have hji : j ≠ i := fun e => hij e.symm
        simp [load_cons, h', hji]
      · simp [load_cons, h, h']
  unfold E
  rw [sum_cons, Finset.sum_congr rfl (fun v _ => key v), Finset.sum_add_distrib,
    Finset.sum_add_distrib, Finset.sum_const, Finset.sum_ite_eq', Finset.sum_ite_eq',
    Finset.card_univ, Fintype.card_fin]
  simp only [Finset.mem_univ, ite_true, nsmul_eq_mul, pow_succ]
  field_simp

/-! ## Factorial moments of the loads -/

lemma load_nil {N : ℕ} (ω : Fin 0 → Fin N) (i : Fin N) : load ω i = 0 := by
  simp [load]

/-- Forward difference with a truncated index, valid for every `a`. -/
lemma ff_shift (a : ℕ) (x : ℝ) : ff a (x + 1) = ff a x + a * ff (a - 1) x := by
  cases a with
  | zero => simp
  | succ a => rw [ff_succ_shift]; simp

/-- Exact falling-factorial moments of one load: `E[G_i^(j)] = p^(j) / N^j`. -/
theorem E_ff_load {N : ℕ} (hN : 0 < N) (p j : ℕ) (i : Fin N) :
    E (fun ω : Fin p → Fin N => ff j (load ω i)) = ff j p / (N : ℝ) ^ j := by
  have hN' : (N : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr hN.ne'
  induction p generalizing j with
  | zero =>
    cases j with
    | zero => simp [E]
    | succ j => simp [E, load_nil, ff_succ_zero]
  | succ p ih =>
    have step := E_succ_load (p := p) hN (fun g : ℕ => ff j (g : ℝ)) i
    rw [step]
    have hshift : (fun ω : Fin p → Fin N => ff j ((load ω i + 1 : ℕ) : ℝ)) =
        fun ω => ff j (load ω i) + (j : ℝ) * ff (j - 1) (load ω i) := by
      funext ω
      push_cast
      exact ff_shift j _
    rw [hshift, E_add, E_const_mul, ih, ih]
    cases j with
    | zero => simp
    | succ j =>
      simp only [Nat.add_sub_cancel]
      push_cast
      rw [ff_succ_shift, pow_succ]
      field_simp
      ring

/-- Exact joint falling-factorial moments of two distinct loads:
`E[G_i^(a) G_j^(b)] = p^(a+b) / N^(a+b)`. -/
theorem E_ff_load_mul {N : ℕ} (hN : 0 < N) (p a b : ℕ) {i j : Fin N} (hij : i ≠ j) :
    E (fun ω : Fin p → Fin N => ff a (load ω i) * ff b (load ω j)) =
      ff (a + b) p / (N : ℝ) ^ (a + b) := by
  have hN' : (N : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr hN.ne'
  induction p generalizing a b with
  | zero =>
    rcases a with _ | a <;> rcases b with _ | b
    · simp [E]
    · simp [E, load_nil, ff_succ_zero]
    · simp [E, load_nil, ff_succ_zero]
    · rw [show a + 1 + (b + 1) = (a + b + 1) + 1 by ring]
      simp [E, load_nil, ff_succ_zero]
  | succ p ih =>
    have step := E_succ_load₂ (p := p) hN (fun g h : ℕ => ff a (g : ℝ) * ff b (h : ℝ)) hij
    rw [step]
    have hshift₁ : (fun ω : Fin p → Fin N => ff a ((load ω i + 1 : ℕ) : ℝ) * ff b (load ω j)) =
        fun ω => ff a (load ω i) * ff b (load ω j) +
          (a : ℝ) * (ff (a - 1) (load ω i) * ff b (load ω j)) := by
      funext ω
      push_cast
      rw [ff_shift a]
      ring
    have hshift₂ : (fun ω : Fin p → Fin N => ff a (load ω i) * ff b ((load ω j + 1 : ℕ) : ℝ)) =
        fun ω => ff a (load ω i) * ff b (load ω j) +
          (b : ℝ) * (ff a (load ω i) * ff (b - 1) (load ω j)) := by
      funext ω
      push_cast
      rw [ff_shift b]
      ring
    rw [hshift₁, hshift₂, E_add, E_add, E_const_mul, E_const_mul, ih a b, ih (a - 1) b,
      ih a (b - 1)]
    rcases a with _ | a <;> rcases b with _ | b
    · simp
    · simp only [Nat.add_sub_cancel, Nat.zero_add, Nat.cast_zero, zero_mul]
      push_cast
      rw [ff_succ_shift, pow_succ]
      field_simp
      ring
    · simp only [Nat.add_sub_cancel, Nat.add_zero, Nat.cast_zero, zero_mul]
      push_cast
      rw [ff_succ_shift, pow_succ]
      field_simp
      ring
    · simp only [Nat.add_sub_cancel]
      rw [show a + 1 + (b + 1) = (a + b + 1) + 1 by ring, show a + (b + 1) = a + b + 1 by ring,
        show a + 1 + b = a + b + 1 by ring]
      push_cast
      rw [ff_succ_shift, pow_succ]
      field_simp
      push_cast
      ring

/-! ## Nonnegative combinations of falling factorials -/

/-- `∑_{a < n} c a * x^(a)`: a polynomial written in the falling-factorial basis. -/
def ffPoly (c : ℕ → ℝ) (n : ℕ) (x : ℝ) : ℝ := ∑ a ∈ range n, c a * ff a x

/-- The moment `E[ffPoly c n G_i]` of a load; it is the same for every tree. -/
noncomputable def ffMoment (N p : ℕ) (c : ℕ → ℝ) (n : ℕ) : ℝ :=
  ∑ a ∈ range n, c a * (ff a p / (N : ℝ) ^ a)

theorem E_ffPoly {N : ℕ} (hN : 0 < N) (p : ℕ) (c : ℕ → ℝ) (n : ℕ) (i : Fin N) :
    E (fun ω : Fin p → Fin N => ffPoly c n (load ω i)) = ffMoment N p c n := by
  unfold ffPoly ffMoment
  rw [E_sum]
  refine Finset.sum_congr rfl fun a _ => ?_
  rw [E_const_mul, E_ff_load hN]

/-- Distinct loads are negatively correlated on nonnegative falling-factorial combinations. -/
theorem E_ffPoly_mul_le {N : ℕ} (hN : 0 < N) (p : ℕ) (c : ℕ → ℝ) (hc : ∀ a, 0 ≤ c a) (n : ℕ)
    {i j : Fin N} (hij : i ≠ j) :
    E (fun ω : Fin p → Fin N => ffPoly c n (load ω i) * ffPoly c n (load ω j)) ≤
      ffMoment N p c n * ffMoment N p c n := by
  have hN0 : (0 : ℝ) < N := Nat.cast_pos.mpr hN
  have h1 : (fun ω : Fin p → Fin N => ffPoly c n (load ω i) * ffPoly c n (load ω j)) =
      fun ω => ∑ a ∈ range n, ∑ b ∈ range n,
        (c a * c b) * (ff a (load ω i) * ff b (load ω j)) := by
    funext ω
    unfold ffPoly
    rw [Finset.sum_mul_sum]
    refine Finset.sum_congr rfl fun a _ => Finset.sum_congr rfl fun b _ => ?_
    ring
  rw [h1, E_sum]
  unfold ffMoment
  rw [Finset.sum_mul_sum]
  refine Finset.sum_le_sum fun a _ => ?_
  rw [E_sum]
  refine Finset.sum_le_sum fun b _ => ?_
  rw [E_const_mul, E_ff_load_mul hN p a b hij]
  have hab : ff (a + b) (p : ℝ) / (N : ℝ) ^ (a + b) ≤
      (ff a p / (N : ℝ) ^ a) * (ff b p / (N : ℝ) ^ b) := by
    rw [div_mul_div_comm, ← pow_add]
    exact div_le_div_of_nonneg_right (ff_add_le_mul a b p) (by positivity)
  calc c a * c b * (ff (a + b) p / (N : ℝ) ^ (a + b))
      ≤ c a * c b * ((ff a p / (N : ℝ) ^ a) * (ff b p / (N : ℝ) ^ b)) :=
        mul_le_mul_of_nonneg_left hab (mul_nonneg (hc a) (hc b))
    _ = c a * (ff a p / (N : ℝ) ^ a) * (c b * (ff b p / (N : ℝ) ^ b)) := by ring

lemma ffMoment_nonneg (N p : ℕ) (c : ℕ → ℝ) (hc : ∀ a, 0 ≤ c a) (n : ℕ) :
    0 ≤ ffMoment N p c n := by
  unfold ffMoment
  exact Finset.sum_nonneg fun a _ => mul_nonneg (hc a) (div_nonneg (ff_nonneg a p) (by positivity))

/-- Comparison with the Poisson-type polynomial `∑ c a * lam^a` when `p / N ≤ lam`. -/
lemma ffMoment_le (N p : ℕ) (c : ℕ → ℝ) (hc : ∀ a, 0 ≤ c a) (n : ℕ) (lam : ℝ)
    (hlam : (p : ℝ) / N ≤ lam) : ffMoment N p c n ≤ ∑ a ∈ range n, c a * lam ^ a := by
  unfold ffMoment
  refine Finset.sum_le_sum fun a _ => mul_le_mul_of_nonneg_left ?_ (hc a)
  calc ff a p / (N : ℝ) ^ a ≤ (p : ℝ) ^ a / (N : ℝ) ^ a :=
        div_le_div_of_nonneg_right (ff_le_pow a p) (by positivity)
    _ = ((p : ℝ) / N) ^ a := (div_pow _ _ _).symm
    _ ≤ lam ^ a := pow_le_pow_left₀ (by positivity) hlam a

/-! ## Tenth and twentieth powers in the falling-factorial basis -/

/-- Stirling numbers of the second kind `S(10, a)`. -/
def s10 : ℕ → ℝ
  | 1 => 1 | 2 => 511 | 3 => 9330 | 4 => 34105 | 5 => 42525 | 6 => 22827 | 7 => 5880
  | 8 => 750 | 9 => 45 | 10 => 1
  | _ => 0

/-- Stirling numbers of the second kind `S(20, a)`. -/
def s20 : ℕ → ℝ
  | 1 => 1 | 2 => 524287 | 3 => 580606446 | 4 => 45232115901 | 5 => 749206090500
  | 6 => 4306078895384 | 7 => 11143554045652 | 8 => 15170932662679 | 9 => 12011282644725
  | 10 => 5917584964655 | 11 => 1900842429486 | 12 => 411016633391 | 13 => 61068660380
  | 14 => 6302524580 | 15 => 452329200 | 16 => 22350954 | 17 => 741285 | 18 => 15675
  | 19 => 190 | 20 => 1
  | _ => 0

lemma s10_nonneg (a : ℕ) : 0 ≤ s10 a := by
  unfold s10
  split <;> norm_num

lemma s20_nonneg (a : ℕ) : 0 ≤ s20 a := by
  unfold s20
  split <;> norm_num

/-- `x^10 = ∑ S(10, a) x^(a)`, checked as a polynomial identity. -/
theorem pow_ten_eq (x : ℝ) : x ^ 10 = ffPoly s10 11 x := by
  simp only [ffPoly, Finset.sum_range_succ, Finset.sum_range_zero, s10, ff]
  push_cast
  ring

/-- `x^20 = ∑ S(20, a) x^(a)`, checked as a polynomial identity. -/
theorem pow_twenty_eq (x : ℝ) : x ^ 20 = ffPoly s20 21 x := by
  simp only [ffPoly, Finset.sum_range_succ, Finset.sum_range_zero, s20, ff]
  push_cast
  ring

/-- The tenth moment of a load. -/
noncomputable def m10 (N p : ℕ) : ℝ := ffMoment N p s10 11

/-- The twentieth moment of a load. -/
noncomputable def m20 (N p : ℕ) : ℝ := ffMoment N p s20 21

theorem E_pow_ten {N : ℕ} (hN : 0 < N) (p : ℕ) (i : Fin N) :
    E (fun ω : Fin p → Fin N => (load ω i : ℝ) ^ 10) = m10 N p := by
  simp only [pow_ten_eq]
  exact E_ffPoly hN p s10 11 i

theorem E_pow_twenty {N : ℕ} (hN : 0 < N) (p : ℕ) (i : Fin N) :
    E (fun ω : Fin p → Fin N => (load ω i : ℝ) ^ 20) = m20 N p := by
  simp only [pow_twenty_eq]
  exact E_ffPoly hN p s20 21 i

/-- Tenth powers of two distinct loads are negatively correlated. -/
theorem E_pow_ten_mul_le {N : ℕ} (hN : 0 < N) (p : ℕ) {i j : Fin N} (hij : i ≠ j) :
    E (fun ω : Fin p → Fin N => (load ω i : ℝ) ^ 10 * (load ω j : ℝ) ^ 10) ≤
      m10 N p * m10 N p := by
  simp only [pow_ten_eq]
  exact E_ffPoly_mul_le hN p s10 s10_nonneg 11 hij

lemma m10_nonneg (N p : ℕ) : 0 ≤ m10 N p := ffMoment_nonneg N p s10 s10_nonneg 11

lemma m20_nonneg (N p : ℕ) : 0 ≤ m20 N p := ffMoment_nonneg N p s20 s20_nonneg 21

/-! ## The sum of tenth powers of all loads -/

/-- `S ω = ∑ i, (load ω i)^10`. -/
noncomputable def sumPowTen {N p : ℕ} (ω : Fin p → Fin N) : ℝ := ∑ i, (load ω i : ℝ) ^ 10

theorem E_sumPowTen {N : ℕ} (hN : 0 < N) (p : ℕ) :
    E (sumPowTen : (Fin p → Fin N) → ℝ) = N * m10 N p := by
  unfold sumPowTen
  rw [E_sum]
  simp only [E_pow_ten hN, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]

/-- Second moment of the sum: the diagonal gives `N` twentieth moments and each
off-diagonal pair is bounded by the product of the means (negative correlation). -/
theorem E_sumPowTen_sq_le {N : ℕ} (hN : 0 < N) (p : ℕ) :
    E (fun ω : Fin p → Fin N => sumPowTen ω ^ 2) ≤ N * m20 N p + (N * m10 N p) ^ 2 := by
  have h1 : (fun ω : Fin p → Fin N => sumPowTen ω ^ 2) =
      fun ω => ∑ i : Fin N, ∑ j : Fin N, (load ω i : ℝ) ^ 10 * (load ω j : ℝ) ^ 10 := by
    funext ω
    unfold sumPowTen
    rw [sq, Finset.sum_mul_sum]
  rw [h1, E_sum]
  calc ∑ i : Fin N, E (fun ω : Fin p → Fin N => ∑ j : Fin N, (load ω i : ℝ) ^ 10 * (load ω j : ℝ) ^ 10)
      = ∑ i : Fin N, ∑ j : Fin N,
          E (fun ω : Fin p → Fin N => (load ω i : ℝ) ^ 10 * (load ω j : ℝ) ^ 10) :=
        Finset.sum_congr rfl fun i _ => E_sum _ _
    _ ≤ ∑ i : Fin N, ∑ j : Fin N, ((if i = j then m20 N p else 0) + m10 N p * m10 N p) := by
        refine Finset.sum_le_sum fun i _ => Finset.sum_le_sum fun j _ => ?_
        by_cases h : i = j
        · subst h
          have hsq : (fun ω : Fin p → Fin N => (load ω i : ℝ) ^ 10 * (load ω i : ℝ) ^ 10) =
              fun ω => (load ω i : ℝ) ^ 20 := by
            funext ω
            ring
          rw [hsq, E_pow_twenty hN]
          simp only [↓reduceIte]
          nlinarith [mul_self_nonneg (m10 N p)]
        · simp only [h, ↓reduceIte, zero_add]
          exact E_pow_ten_mul_le hN p h
    _ = N * m20 N p + (N * m10 N p) ^ 2 := by
        simp only [Finset.sum_add_distrib, Finset.sum_ite_eq, Finset.mem_univ, ite_true,
          Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
        ring

/-- Variance of the sum of tenth powers: at most `N` twentieth moments. -/
theorem variance_sum_pow_ten_le {N : ℕ} (hN : 0 < N) (p : ℕ) :
    E (fun ω : Fin p → Fin N => (sumPowTen ω - N * m10 N p) ^ 2) ≤ N * m20 N p := by
  have h2 : (fun ω : Fin p → Fin N => (sumPowTen ω - N * m10 N p) ^ 2) =
      fun ω => sumPowTen ω ^ 2 - (2 * (N * m10 N p)) * sumPowTen ω + (N * m10 N p) ^ 2 := by
    funext ω
    ring
  rw [h2, E_add, E_sub, E_const_mul, E_const hN, E_sumPowTen hN]
  have h3 := E_sumPowTen_sq_le hN p
  nlinarith [h3]

/-! ## The excess allowance -/

/-- `Q ω = (S ω / s - μ)^2 / (4 (2 - μ))`, where `μ = N * m10 / s` is the mean of `S / s`. -/
noncomputable def excess (N p : ℕ) (s : ℝ) (ω : Fin p → Fin N) : ℝ :=
  (sumPowTen ω / s - N * m10 N p / s) ^ 2 / (4 * (2 - N * m10 N p / s))

lemma excess_nonneg {N p : ℕ} {s : ℝ} (hμ : N * m10 N p / s < 2) (ω : Fin p → Fin N) :
    0 ≤ excess N p s ω :=
  div_nonneg (sq_nonneg _) (by linarith)

/-- Truncation step: a charge below `S / s` exceeds the floor `2` by at most `Q`.
For `x ≥ 2 > μ`, `4 (x - 2) (2 - μ) ≤ (x - μ)^2`. -/
lemma max_two_le {N p : ℕ} {s : ℝ} (hμ : N * m10 N p / s < 2) (ω : Fin p → Fin N) {c : ℝ}
    (hc : c ≤ sumPowTen ω / s) : max 2 c ≤ 2 + excess N p s ω := by
  unfold excess
  have h4 : (0 : ℝ) < 4 * (2 - N * m10 N p / s) := by linarith
  have hQ : 0 ≤ (sumPowTen ω / s - N * m10 N p / s) ^ 2 / (4 * (2 - N * m10 N p / s)) :=
    div_nonneg (sq_nonneg _) h4.le
  have hxle : sumPowTen ω / s ≤
      2 + (sumPowTen ω / s - N * m10 N p / s) ^ 2 / (4 * (2 - N * m10 N p / s)) := by
    rw [← sub_le_iff_le_add', le_div_iff₀ h4]
    nlinarith [sq_nonneg (sumPowTen ω / s - 2 - (2 - N * m10 N p / s))]
  exact max_le (by linarith) (hc.trans hxle)

/-- Mean excess: the variance of `S / s` divided by `4 (2 - μ)`. -/
theorem E_excess_le {N : ℕ} (hN : 0 < N) (p : ℕ) {s : ℝ} (hs : 0 < s)
    (hμ : N * m10 N p / s < 2) :
    E (excess N p s) ≤ (N * m20 N p / s ^ 2) / (4 * (2 - N * m10 N p / s)) := by
  have h4 : (0 : ℝ) < 4 * (2 - N * m10 N p / s) := by linarith
  have h5 : excess N p s =
      fun ω => (sumPowTen ω - N * m10 N p) ^ 2 / s ^ 2 / (4 * (2 - N * m10 N p / s)) := by
    funext ω
    unfold excess
    rw [← sub_div, div_pow]
  rw [h5, E_div_const, E_div_const]
  exact div_le_div_of_nonneg_right
    (div_le_div_of_nonneg_right (variance_sum_pow_ten_le hN p) (by positivity)) h4.le

/-! ## The weighted comparison -/

/-- A weight that is nonnegative, capped by `R` and not identically zero forces `0 ≤ R`. -/
lemma cap_nonneg {ι : Type*} [Fintype ι] {w r : ι → ℝ} {R : ℝ} (hr0 : ∀ x, 0 ≤ r x)
    (hrR : ∀ x, r x ≤ R) (hE : ∑ x, w x * r x = 1) : 0 ≤ R := by
  by_contra hneg
  by_cases hne : Nonempty ι
  · obtain ⟨x⟩ := hne
    exact hneg ((hr0 x).trans (hrR x))
  · rw [Finset.univ_eq_empty_iff.mpr (not_nonempty_iff.mp hne), Finset.sum_empty] at hE
    exact absurd hE (by norm_num)

/-- **General form on lists.** `C` is any charge below the scaled sum of tenth powers and `r`
any weight with `0 ≤ r ≤ R` and mean one. The cap `R` is used in exactly one step:
`r ω * Q ω ≤ R * Q ω` for the nonnegative excess `Q`. -/
theorem weighted_coverage_general {N : ℕ} (hN : 0 < N) (p : ℕ) {s R : ℝ} (hs : 0 < s)
    (hμ : N * m10 N p / s < 2)
    (C : (Fin p → Fin N) → ℝ) (hC : ∀ ω, C ω ≤ sumPowTen ω / s)
    (r : (Fin p → Fin N) → ℝ) (hr0 : ∀ ω, 0 ≤ r ω) (hrR : ∀ ω, r ω ≤ R) (hE : E r = 1) :
    E (fun ω => r ω * max 2 (C ω)) ≤
      2 + R * ((N * m20 N p / s ^ 2) / (4 * (2 - N * m10 N p / s))) := by
  have hpt : ∀ ω, r ω * max 2 (C ω) ≤ 2 * r ω + R * excess N p s ω := by
    intro ω
    have hQ := excess_nonneg hμ ω
    calc r ω * max 2 (C ω) ≤ r ω * (2 + excess N p s ω) :=
          mul_le_mul_of_nonneg_left (max_two_le hμ ω (hC ω)) (hr0 ω)
      _ = 2 * r ω + r ω * excess N p s ω := by ring
      _ ≤ 2 * r ω + R * excess N p s ω := by
          -- the only use of the weight cap
          have := mul_le_mul_of_nonneg_right (hrR ω) hQ
          linarith
  have hR : 0 ≤ R := by
    by_contra hneg
    have hlt : ∀ ω, r ω < 0 := fun ω => lt_of_le_of_lt (hrR ω) (not_le.mp hneg)
    by_cases hne : Nonempty (Fin p → Fin N)
    · obtain ⟨ω⟩ := hne
      exact absurd (hr0 ω) (not_le.mpr (hlt ω))
    · have h0 : E r = 0 := by
        unfold E
        rw [Finset.univ_eq_empty_iff.mpr (not_nonempty_iff.mp hne)]
        simp
      rw [h0] at hE
      exact absurd hE (by norm_num)
  calc E (fun ω => r ω * max 2 (C ω))
      ≤ E (fun ω => 2 * r ω + R * excess N p s ω) := E_mono hpt
    _ = 2 + R * E (excess N p s) := by
        rw [E_add, E_const_mul, E_const_mul, hE]
        ring
    _ ≤ 2 + R * ((N * m20 N p / s ^ 2) / (4 * (2 - N * m10 N p / s))) := by
        have := mul_le_mul_of_nonneg_left (E_excess_le hN p hs hμ) hR
        linarith

/-- Averaging a function of the tree list over a finite probability space `(Ξ, π)` whose
tree-list marginal `T` is uniform. -/
lemma sum_weight_comp {N p : ℕ} {Ξ : Type*} [Fintype Ξ] (π : Ξ → ℝ) (T : Ξ → Fin p → Fin N)
    (hT : ∀ ω, ∑ ξ with T ξ = ω, π ξ = 1 / (N : ℝ) ^ p) (f : (Fin p → Fin N) → ℝ) :
    ∑ ξ, π ξ * f (T ξ) = E f := by
  rw [← Finset.sum_fiberwise (univ : Finset Ξ) T (fun ξ => π ξ * f (T ξ))]
  unfold E
  rw [Finset.sum_div]
  refine Finset.sum_congr rfl fun ω _ => ?_
  have hfib : ∀ ξ ∈ univ.filter (fun ξ => T ξ = ω), π ξ * f (T ξ) = π ξ * f ω := by
    intro ξ hξ
    rw [(Finset.mem_filter.mp hξ).2]
  rw [Finset.sum_congr rfl hfib, ← Finset.sum_mul, hT]
  ring

/-- **General form with side information.** `(Ξ, π)` is any finite probability space with a
map `T` to ordered tree lists whose law is uniform. The charge and the weight may depend on
all of `ξ` (leaf indices, the order of the draws, an event's private coins). -/
theorem weighted_coverage_general_aux {N : ℕ} (hN : 0 < N) (p : ℕ) {s R : ℝ} (hs : 0 < s)
    (hμ : N * m10 N p / s < 2)
    {Ξ : Type*} [Fintype Ξ] (π : Ξ → ℝ) (hπ : ∀ ξ, 0 ≤ π ξ) (T : Ξ → Fin p → Fin N)
    (hT : ∀ ω, ∑ ξ with T ξ = ω, π ξ = 1 / (N : ℝ) ^ p)
    (C : Ξ → ℝ) (hC : ∀ ξ, C ξ ≤ sumPowTen (T ξ) / s)
    (r : Ξ → ℝ) (hr0 : ∀ ξ, 0 ≤ r ξ) (hrR : ∀ ξ, r ξ ≤ R) (hE : ∑ ξ, π ξ * r ξ = 1) :
    ∑ ξ, π ξ * (r ξ * max 2 (C ξ)) ≤
      2 + R * ((N * m20 N p / s ^ 2) / (4 * (2 - N * m10 N p / s))) := by
  have hR : 0 ≤ R := cap_nonneg hr0 hrR hE
  have hpt : ∀ ξ, π ξ * (r ξ * max 2 (C ξ)) ≤
      2 * (π ξ * r ξ) + R * (π ξ * excess N p s (T ξ)) := by
    intro ξ
    have hQ := excess_nonneg hμ (T ξ)
    have h1 : r ξ * max 2 (C ξ) ≤ 2 * r ξ + R * excess N p s (T ξ) := by
      calc r ξ * max 2 (C ξ) ≤ r ξ * (2 + excess N p s (T ξ)) :=
            mul_le_mul_of_nonneg_left (max_two_le hμ (T ξ) (hC ξ)) (hr0 ξ)
        _ = 2 * r ξ + r ξ * excess N p s (T ξ) := by ring
        _ ≤ 2 * r ξ + R * excess N p s (T ξ) := by
            have := mul_le_mul_of_nonneg_right (hrR ξ) hQ
            linarith
    calc π ξ * (r ξ * max 2 (C ξ)) ≤ π ξ * (2 * r ξ + R * excess N p s (T ξ)) :=
          mul_le_mul_of_nonneg_left h1 (hπ ξ)
      _ = 2 * (π ξ * r ξ) + R * (π ξ * excess N p s (T ξ)) := by ring
  calc ∑ ξ, π ξ * (r ξ * max 2 (C ξ))
      ≤ ∑ ξ, (2 * (π ξ * r ξ) + R * (π ξ * excess N p s (T ξ))) :=
        Finset.sum_le_sum fun ξ _ => hpt ξ
    _ = 2 + R * E (excess N p s) := by
        rw [Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.mul_sum, hE,
          sum_weight_comp π T hT]
        ring
    _ ≤ 2 + R * ((N * m20 N p / s ^ 2) / (4 * (2 - N * m10 N p / s))) := by
        have := mul_le_mul_of_nonneg_left (E_excess_le hN p hs hμ) hR
        linarith

/-! ## The statement at the pinned parameters -/

/-- The coverage product bound of one list, in units of `2^(-128)`:
`2^(-47) ∑_i ∏_{j<10} c i j`. -/
noncomputable def coverageOf {N : ℕ} (c : Fin N → Fin 10 → ℕ) : ℝ :=
  (∑ i, ∏ j, (c i j : ℝ)) / 2 ^ 47

/-- The coverage as a function of the list, for counts `d` chosen as functions of the list. -/
noncomputable def coverage {N p : ℕ} (d : (Fin p → Fin N) → Fin N → Fin 10 → ℕ)
    (ω : Fin p → Fin N) : ℝ :=
  coverageOf (d ω)

/-- Counts bounded by the loads give a coverage below the scaled sum of tenth powers. -/
lemma coverageOf_le {N p : ℕ} (c : Fin N → Fin 10 → ℕ) (ω : Fin p → Fin N)
    (hc : ∀ i j, c i j ≤ load ω i) : coverageOf c ≤ sumPowTen ω / 2 ^ 47 := by
  unfold coverageOf sumPowTen
  refine div_le_div_of_nonneg_right (Finset.sum_le_sum fun i _ => ?_) (by positivity)
  have h : ∏ j, c i j ≤ load ω i ^ 10 := by
    have := Finset.prod_le_pow_card (univ : Finset (Fin 10)) (fun j => c i j) (load ω i)
      (fun j _ => hc i j)
    simpa using this
  exact_mod_cast h

/-- `∑ S(10, a) / 32^a ≤ 0.8489`. -/
lemma touchard_ten_le : ∑ a ∈ range 11, s10 a * ((1 : ℝ) / 32) ^ a ≤ 8489 / 10000 := by
  simp only [Finset.sum_range_succ, Finset.sum_range_zero, s10]
  norm_num

/-- `∑ S(20, a) / 32^a ≤ 88045`. -/
lemma touchard_twenty_le : ∑ a ∈ range 21, s20 a * ((1 : ℝ) / 32) ^ a ≤ 88045 := by
  simp only [Finset.sum_range_succ, Finset.sum_range_zero, s20]
  norm_num

/-- At most `2^40` draws from `2^45` trees: the mean load is at most `1/32`. -/
lemma rate_le {p : ℕ} (hp : p ≤ 2 ^ 40) : (p : ℝ) / ((2 ^ 45 : ℕ) : ℝ) ≤ 1 / 32 := by
  have h : (p : ℝ) ≤ 2 ^ 40 := by exact_mod_cast hp
  rw [div_le_iff₀ (by positivity)]
  push_cast
  linarith

/-- Tenth moment of a load at the pinned parameters. -/
lemma m10_le {p : ℕ} (hp : p ≤ 2 ^ 40) : m10 (2 ^ 45) p ≤ 8489 / 10000 :=
  (ffMoment_le _ p s10 s10_nonneg 11 _ (rate_le hp)).trans touchard_ten_le

/-- Twentieth moment of a load at the pinned parameters. -/
lemma m20_le {p : ℕ} (hp : p ≤ 2 ^ 40) : m20 (2 ^ 45) p ≤ 88045 :=
  (ffMoment_le _ p s20 s20_nonneg 21 _ (rate_le hp)).trans touchard_twenty_le

lemma pinned_mean_eq (p : ℕ) :
    ((2 ^ 45 : ℕ) : ℝ) * m10 (2 ^ 45) p / 2 ^ 47 = m10 (2 ^ 45) p / 4 := by
  push_cast
  ring

/-- The mean of `S / 2^47` is below `0.2123`, far from the floor `2`. -/
lemma pinned_mean_lt {p : ℕ} (hp : p ≤ 2 ^ 40) :
    ((2 ^ 45 : ℕ) : ℝ) * m10 (2 ^ 45) p / 2 ^ 47 < 2 := by
  rw [pinned_mean_eq]
  linarith [m10_le hp]

/-- The variance term at the pinned parameters is at most `(3/4000) / 2^25`. -/
lemma pinned_ratio_le {p : ℕ} (hp : p ≤ 2 ^ 40) :
    (((2 ^ 45 : ℕ) : ℝ) * m20 (2 ^ 45) p / (2 ^ 47) ^ 2) /
      (4 * (2 - ((2 ^ 45 : ℕ) : ℝ) * m10 (2 ^ 45) p / 2 ^ 47)) ≤ 3 / 4000 / 2 ^ 25 := by
  have h10 := m10_le hp
  have h20 := m20_le hp
  have hVeq : ((2 ^ 45 : ℕ) : ℝ) * m20 (2 ^ 45) p / (2 ^ 47) ^ 2 = m20 (2 ^ 45) p / 2 ^ 49 := by
    push_cast
    ring
  rw [pinned_mean_eq, hVeq]
  have hden : (0 : ℝ) < 4 * (2 - m10 (2 ^ 45) p / 4) := by linarith
  rw [div_le_iff₀ hden]
  have e1 : m20 (2 ^ 45) p / 2 ^ 49 ≤ 88045 / 2 ^ 49 :=
    div_le_div_of_nonneg_right h20 (by positivity)
  have e2 : (88045 : ℝ) / 2 ^ 49 ≤ 3 / 4000 / 2 ^ 25 * (4 * (2 - 8489 / 10000 / 4)) := by
    norm_num
  have e3 : (3 : ℝ) / 4000 / 2 ^ 25 * (4 * (2 - 8489 / 10000 / 4)) ≤
      3 / 4000 / 2 ^ 25 * (4 * (2 - m10 (2 ^ 45) p / 4)) := by
    apply mul_le_mul_of_nonneg_left _ (by positivity)
    linarith
  linarith

/-- `2 + 2^25 * ((3/4000) / 2^25) = 8003/4000`. -/
lemma pinned_total {x : ℝ} (hx : x ≤ 3 / 4000 / 2 ^ 25) : 2 + 2 ^ 25 * x ≤ 8003 / 4000 := by
  have hmul := mul_le_mul_of_nonneg_left hx (by positivity : (0 : ℝ) ≤ 2 ^ 25)
  have hcancel : (2 : ℝ) ^ 25 * (3 / 4000 / 2 ^ 25) = 3 / 4000 := by
    field_simp
  linarith

/-- **Weighted coverage bound.** For `0 ≤ p ≤ 2^40` independent uniform draws from `2^45`
trees, counts `d ω i j ≤ load ω i` that may depend on the whole ordered list, and every
weight `0 ≤ r ≤ 2^25` with `E[r] = 1`:  `E[r * max 2 C] ≤ 8003/4000`. -/
theorem weighted_coverage_bound (p : ℕ) (hp : p ≤ 2 ^ 40)
    (d : (Fin p → Fin (2 ^ 45)) → Fin (2 ^ 45) → Fin 10 → ℕ)
    (hd : ∀ ω i j, d ω i j ≤ load ω i)
    (r : (Fin p → Fin (2 ^ 45)) → ℝ)
    (hr0 : ∀ ω, 0 ≤ r ω) (hr : ∀ ω, r ω ≤ 2 ^ 25) (hE : E r = 1) :
    E (fun ω => r ω * max 2 (coverage d ω)) ≤ 8003 / 4000 :=
  (weighted_coverage_general (by positivity) p (by positivity) (pinned_mean_lt hp) (coverage d)
    (fun ω => coverageOf_le (d ω) ω (hd ω)) r hr0 hr hE).trans (pinned_total (pinned_ratio_le hp))

/-- **Weighted coverage bound with side information.** The same bound on any finite
probability space `(Ξ, π)` whose tree-list marginal `T` is uniform, for example lists of full
targets (tree index and ten leaf indices). Counts and weights may depend on all of `ξ`. -/
theorem weighted_coverage_bound_aux {Ξ : Type*} [Fintype Ξ] (p : ℕ) (hp : p ≤ 2 ^ 40)
    (π : Ξ → ℝ) (hπ : ∀ ξ, 0 ≤ π ξ) (T : Ξ → Fin p → Fin (2 ^ 45))
    (hT : ∀ ω, ∑ ξ with T ξ = ω, π ξ = 1 / ((2 ^ 45 : ℕ) : ℝ) ^ p)
    (d : Ξ → Fin (2 ^ 45) → Fin 10 → ℕ) (hd : ∀ ξ i j, d ξ i j ≤ load (T ξ) i)
    (r : Ξ → ℝ) (hr0 : ∀ ξ, 0 ≤ r ξ) (hr : ∀ ξ, r ξ ≤ 2 ^ 25) (hE : ∑ ξ, π ξ * r ξ = 1) :
    ∑ ξ, π ξ * (r ξ * max 2 (coverageOf (d ξ))) ≤ 8003 / 4000 :=
  (weighted_coverage_general_aux (by positivity) p (by positivity) (pinned_mean_lt hp) π hπ T hT
    (fun ξ => coverageOf (d ξ)) (fun ξ => coverageOf_le (d ξ) (T ξ) (hd ξ)) r hr0 hr hE).trans
    (pinned_total (pinned_ratio_le hp))

/-- The same bound for any charge below `max 2 C`, for example one with the floor
`2 - 2^(-128)`. -/
theorem weighted_charge_bound (p : ℕ) (hp : p ≤ 2 ^ 40)
    (d : (Fin p → Fin (2 ^ 45)) → Fin (2 ^ 45) → Fin 10 → ℕ)
    (hd : ∀ ω i j, d ω i j ≤ load ω i)
    (Y : (Fin p → Fin (2 ^ 45)) → ℝ) (hY : ∀ ω, Y ω ≤ max 2 (coverage d ω))
    (r : (Fin p → Fin (2 ^ 45)) → ℝ)
    (hr0 : ∀ ω, 0 ≤ r ω) (hr : ∀ ω, r ω ≤ 2 ^ 25) (hE : E r = 1) :
    E (fun ω => r ω * Y ω) ≤ 8003 / 4000 :=
  (E_mono fun ω => mul_le_mul_of_nonneg_left (hY ω) (hr0 ω)).trans
    (weighted_coverage_bound p hp d hd r hr0 hr hE)

/-- The weighted mean is never below the floor `2`, so the bound is within `3/4000` of
the truth. -/
theorem two_le_weighted_coverage (p : ℕ)
    (d : (Fin p → Fin (2 ^ 45)) → Fin (2 ^ 45) → Fin 10 → ℕ)
    (r : (Fin p → Fin (2 ^ 45)) → ℝ) (hr0 : ∀ ω, 0 ≤ r ω) (hE : E r = 1) :
    2 ≤ E (fun ω => r ω * max 2 (coverage d ω)) := by
  have h : E (fun ω => r ω * 2) ≤ E (fun ω => r ω * max 2 (coverage d ω)) :=
    E_mono fun ω => mul_le_mul_of_nonneg_left (le_max_left _ _) (hr0 ω)
  rw [E_mul_const, hE] at h
  linarith

/-- The unweighted case `r = 1`. -/
theorem coverage_mean_bound (p : ℕ) (hp : p ≤ 2 ^ 40)
    (d : (Fin p → Fin (2 ^ 45)) → Fin (2 ^ 45) → Fin 10 → ℕ)
    (hd : ∀ ω i j, d ω i j ≤ load ω i) :
    E (fun ω => max 2 (coverage d ω)) ≤ 8003 / 4000 := by
  have h := weighted_coverage_bound p hp d hd (fun _ => 1) (fun _ => by norm_num)
    (fun _ => by norm_num) (E_const (by positivity) 1)
  simpa using h

/-- **Conditional form for randomized events.** `a ω ∈ [0, 1]` is the probability that the
event occurs given the list `ω`. If the event has probability at least `2^(-25)`, the
conditional mean of `max 2 C` given the event is at most `8003/4000`. -/
theorem conditional_coverage_bound (p : ℕ) (hp : p ≤ 2 ^ 40)
    (d : (Fin p → Fin (2 ^ 45)) → Fin (2 ^ 45) → Fin 10 → ℕ)
    (hd : ∀ ω i j, d ω i j ≤ load ω i)
    (a : (Fin p → Fin (2 ^ 45)) → ℝ) (ha0 : ∀ ω, 0 ≤ a ω) (ha1 : ∀ ω, a ω ≤ 1)
    (hPa : (1 : ℝ) / 2 ^ 25 ≤ E a) :
    E (fun ω => a ω * max 2 (coverage d ω)) / E a ≤ 8003 / 4000 := by
  have hpos : 0 < E a := lt_of_lt_of_le (by positivity) hPa
  have hr0 : ∀ ω, 0 ≤ a ω / E a := fun ω => div_nonneg (ha0 ω) hpos.le
  have hr : ∀ ω, a ω / E a ≤ 2 ^ 25 := by
    intro ω
    rw [div_le_iff₀ hpos]
    have h1 : (1 : ℝ) ≤ 2 ^ 25 * E a := by
      have := mul_le_mul_of_nonneg_left hPa (by positivity : (0 : ℝ) ≤ 2 ^ 25)
      have e : (2 : ℝ) ^ 25 * (1 / 2 ^ 25) = 1 := by field_simp
      linarith
    exact (ha1 ω).trans h1
  have hE : E (fun ω => a ω / E a) = 1 := by
    rw [E_div_const, div_self hpos.ne']
  have h := weighted_coverage_bound p hp d hd (fun ω => a ω / E a) hr0 hr hE
  have e : (fun ω => a ω / E a * max 2 (coverage d ω)) =
      fun ω => a ω * max 2 (coverage d ω) / E a := by
    funext ω
    ring
  rw [e, E_div_const] at h
  exact h

/-- **Conditional form for an event** given as a set `A` of ordered lists with
`|A| / N^p ≥ 2^(-25)`: the average of `max 2 C` over `A` is at most `8003/4000`. -/
theorem conditional_coverage_bound_event (p : ℕ) (hp : p ≤ 2 ^ 40)
    (d : (Fin p → Fin (2 ^ 45)) → Fin (2 ^ 45) → Fin 10 → ℕ)
    (hd : ∀ ω i j, d ω i j ≤ load ω i)
    (A : Finset (Fin p → Fin (2 ^ 45)))
    (hA : (((2 ^ 45 : ℕ) : ℝ) ^ p) / 2 ^ 25 ≤ A.card) :
    (∑ ω ∈ A, max 2 (coverage d ω)) / A.card ≤ 8003 / 4000 := by
  have hNp : (0 : ℝ) < ((2 ^ 45 : ℕ) : ℝ) ^ p := by positivity
  have hEa := E_indicator A
  have hEaY := E_indicator_mul A (fun ω => max 2 (coverage d ω))
  have h := conditional_coverage_bound p hp d hd (fun ω => if ω ∈ A then 1 else 0)
    (fun ω => by split_ifs <;> norm_num) (fun ω => by split_ifs <;> norm_num)
    (by rw [hEa, le_div_iff₀ hNp]; linarith [hA])
  rw [hEa, hEaY] at h
  rw [div_div_div_cancel_right₀ hNp.ne'] at h
  exact h

end ShrincsReview.WeightedCoverage

/-! ## Axiom report -/

#print axioms ShrincsReview.WeightedCoverage.E_ff_load
#print axioms ShrincsReview.WeightedCoverage.E_ff_load_mul
#print axioms ShrincsReview.WeightedCoverage.E_pow_ten_mul_le
#print axioms ShrincsReview.WeightedCoverage.variance_sum_pow_ten_le
#print axioms ShrincsReview.WeightedCoverage.weighted_coverage_bound
#print axioms ShrincsReview.WeightedCoverage.weighted_coverage_bound_aux
#print axioms ShrincsReview.WeightedCoverage.weighted_charge_bound
#print axioms ShrincsReview.WeightedCoverage.conditional_coverage_bound
#print axioms ShrincsReview.WeightedCoverage.conditional_coverage_bound_event
