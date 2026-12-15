/-
SPDX-License-Identifier: MIT
Original work for shrincs.review, TASK-030523 (proof-new), record PRF-000005.
Depends only on Mathlib (Apache-2.0), referenced by imported identifier.
-/
import Mathlib

/-!
# The weighted cost of one compressed oracle query

One cell of a compressed oracle has an empty symbol and `m` letters. A state of the cell together
with an arbitrary workspace `W` is a function `ψ : Option α → W`: `ψ none` is the coefficient `a` of
the empty symbol and `ψ (some y)` is the coefficient `b_y` of the letter `y`.

* `IsExchange L` is the specification of the exchange operator: `L` sends `|⊥⟩ ⊗ x` to `|u⟩ ⊗ x`,
  sends `|u⟩ ⊗ x` to `|⊥⟩ ⊗ x`, and fixes every state orthogonal to both families, where `u` is the
  normalized uniform superposition of the letters.
* `exchange_isExchange` and `IsExchange.eq_exchange` show that exactly one linear map meets the
  specification. Every later statement is proved for an arbitrary `L` with `IsExchange L`, so the
  coefficient update is derived from the specification and never assumed.
* `phase σ` fixes the empty symbol and multiplies the letter `y` by `σ y`. `query L σ` is `L Z L`.
* `query_none` and `query_some` are the coefficient update for a balanced pattern.
* `sum_query_eq_zero` and `nsq_query` are the two conservation laws.
* `weighted_bound` is the single-cell inequality, `query_one` is the identity phase, and
  `controlled_bound`, `controlled_bound_sharp` are the block (controlled) versions.
* `chi_identity_or_balanced` shows that the sign patterns `(-1)^(η · y)` on `n`-bit digests are
  exactly of the two kinds treated here, and `controlled_bound_bits` is the resulting statement
  with `m = 2 ^ n` and no condition on the phase labels.

Build: `lake env lean proofs/lean/review/CompressedQueryWeight.lean` in a Lake project that
requires Mathlib `v4.36.0` with toolchain `leanprover/lean4:v4.36.0`. The file ends with
`#print axioms` commands, so the build output carries the axiom report.
-/

noncomputable section

namespace ShrincsReview.CompressedQueryWeight

open Finset

/-! ## Two elementary inequalities for square roots -/

/-- Minkowski's inequality in the form used below: a termwise bound on square roots sums up. -/
theorem sqrt_sum_le {ι : Type*} (s : Finset ι) (A B E : ι → ℝ)
    (hA : ∀ i, 0 ≤ A i) (hB : ∀ i, 0 ≤ B i) (hE : ∀ i, 0 ≤ E i)
    (h : ∀ i ∈ s, √(B i) ≤ √(A i) + √(E i)) :
    √(∑ i ∈ s, B i) ≤ √(∑ i ∈ s, A i) + √(∑ i ∈ s, E i) := by
  have h1 : ∀ i ∈ s, B i ≤ A i + 2 * (√(A i) * √(E i)) + E i := by
    intro i hi
    have hb := Real.sq_sqrt (hB i)
    have ha := Real.sq_sqrt (hA i)
    have he := Real.sq_sqrt (hE i)
    nlinarith [h i hi, Real.sqrt_nonneg (B i), Real.sqrt_nonneg (A i), Real.sqrt_nonneg (E i)]
  have h2 : ∑ i ∈ s, √(A i) * √(E i) ≤ √(∑ i ∈ s, A i) * √(∑ i ∈ s, E i) :=
    Real.sum_sqrt_mul_sqrt_le s hA hE
  have hAs : 0 ≤ ∑ i ∈ s, A i := Finset.sum_nonneg fun i _ => hA i
  have hEs : 0 ≤ ∑ i ∈ s, E i := Finset.sum_nonneg fun i _ => hE i
  rw [Real.sqrt_le_iff]
  refine ⟨by positivity, ?_⟩
  calc ∑ i ∈ s, B i ≤ ∑ i ∈ s, (A i + 2 * (√(A i) * √(E i)) + E i) := Finset.sum_le_sum h1
    _ = ∑ i ∈ s, A i + 2 * ∑ i ∈ s, √(A i) * √(E i) + ∑ i ∈ s, E i := by
        rw [Finset.sum_add_distrib, Finset.sum_add_distrib, Finset.mul_sum]
    _ ≤ ∑ i ∈ s, A i + 2 * (√(∑ i ∈ s, A i) * √(∑ i ∈ s, E i)) + ∑ i ∈ s, E i := by gcongr
    _ = (√(∑ i ∈ s, A i) + √(∑ i ∈ s, E i)) ^ 2 := by
        rw [add_sq, Real.sq_sqrt hAs, Real.sq_sqrt hEs]; ring

/-- Adding a common nonnegative term `P` under both square roots keeps the bound. -/
theorem sqrt_add_le_of_sqrt_le {P S S' E : ℝ} (hP : 0 ≤ P) (hS : 0 ≤ S) (hS' : 0 ≤ S')
    (hE : 0 ≤ E) (h : √S' ≤ √S + √E) : √(P + S') ≤ √(P + S) + √E := by
  have hmono : √S ≤ √(P + S) := Real.sqrt_le_sqrt (by linarith)
  rw [Real.sqrt_le_iff]
  refine ⟨by positivity, ?_⟩
  have h3 := Real.sq_sqrt hS'
  have h4 := Real.sq_sqrt hS
  have h5 := Real.sq_sqrt hE
  have h6 := Real.sq_sqrt (add_nonneg hP hS)
  nlinarith [Real.sqrt_nonneg S', Real.sqrt_nonneg S, Real.sqrt_nonneg E, Real.sqrt_nonneg (P + S),
    mul_le_mul_of_nonneg_right hmono (Real.sqrt_nonneg E)]

/-! ## The cell: basis vectors, inner product and norm -/

variable {α : Type*} [Fintype α]
variable {W : Type*} [NormedAddCommGroup W] [InnerProductSpace ℂ W]

/-- The normalization `1 / √m`, where `m` is the number of letters. -/
def κ (α : Type*) [Fintype α] : ℝ := (√(Fintype.card α : ℝ))⁻¹

theorem κ_nonneg : 0 ≤ κ α := by unfold κ; positivity

theorem card_mul_κ_sq [Nonempty α] : (Fintype.card α : ℝ) * κ α ^ 2 = 1 := by
  have h : (0 : ℝ) < Fintype.card α := by exact_mod_cast Fintype.card_pos
  unfold κ
  rw [inv_pow, Real.sq_sqrt h.le]
  exact mul_inv_cancel₀ h.ne'

theorem κ_sq [Nonempty α] : κ α ^ 2 = 1 / (Fintype.card α : ℝ) := by
  have h : (0 : ℝ) < Fintype.card α := by exact_mod_cast Fintype.card_pos
  rw [eq_div_iff h.ne', mul_comm]
  exact card_mul_κ_sq

theorem card_mul_κ_mul_κ [Nonempty α] :
    (Fintype.card α : ℂ) * ((κ α : ℂ) * (κ α : ℂ)) = 1 := by
  have h := card_mul_κ_sq (α := α)
  have h' : (Fintype.card α : ℝ) * (κ α * κ α) = 1 := by rw [← h]; ring
  exact_mod_cast h'

theorem κ_ne_zero [Nonempty α] : (κ α : ℂ) ≠ 0 := by
  intro h
  have := card_mul_κ_mul_κ (α := α)
  rw [h] at this
  simp at this

/-- `|⊥⟩ ⊗ x`: the empty symbol with workspace vector `x`. -/
def emp (x : W) : Option α → W
  | none => x
  | some _ => 0

/-- `|u⟩ ⊗ x`: the normalized uniform superposition of the letters with workspace vector `x`. -/
def unif (x : W) : Option α → W
  | none => 0
  | some _ => (κ α : ℂ) • x

/-- The inner product of the direct sum of `m + 1` copies of the workspace. -/
def ip (φ ψ : Option α → W) : ℂ := ∑ o, inner ℂ (φ o) (ψ o)

/-- The squared norm `R = ‖a‖² + ∑_y ‖b_y‖²` of a cell state. -/
def nsq (ψ : Option α → W) : ℝ := ∑ o, ‖ψ o‖ ^ 2

omit [InnerProductSpace ℂ W] in
theorem nsq_eq (ψ : Option α → W) : nsq ψ = ‖ψ none‖ ^ 2 + ∑ y, ‖ψ (some y)‖ ^ 2 :=
  Fintype.sum_option _

omit [InnerProductSpace ℂ W] in
theorem nsq_nonneg (ψ : Option α → W) : 0 ≤ nsq ψ :=
  Finset.sum_nonneg fun _ _ => sq_nonneg _

theorem ip_self (ψ : Option α → W) : ip ψ ψ = (nsq ψ : ℂ) := by
  simp [ip, nsq, inner_self_eq_norm_sq_to_K]

theorem ip_emp (x : W) (ψ : Option α → W) : ip (emp x) ψ = inner ℂ x (ψ none) := by
  simp [ip, Fintype.sum_option, emp]

theorem ip_unif (x : W) (ψ : Option α → W) :
    ip (unif x) ψ = (κ α : ℂ) * inner ℂ x (∑ y, ψ (some y)) := by
  simp [ip, Fintype.sum_option, unif, Finset.mul_sum]

/-- Orthogonality to every `|⊥⟩ ⊗ x` means that the empty coefficient vanishes. -/
theorem orth_emp_iff (ψ : Option α → W) : (∀ x : W, ip (emp x) ψ = 0) ↔ ψ none = 0 := by
  constructor
  · intro h
    have := h (ψ none)
    rw [ip_emp] at this
    exact inner_self_eq_zero.mp this
  · intro h x
    rw [ip_emp, h, inner_zero_right]

/-- Orthogonality to every `|u⟩ ⊗ x` means that the letter coefficients sum to zero. -/
theorem orth_unif_iff [Nonempty α] (ψ : Option α → W) :
    (∀ x : W, ip (unif x) ψ = 0) ↔ ∑ y, ψ (some y) = 0 := by
  constructor
  · intro h
    have := h (∑ y, ψ (some y))
    rw [ip_unif] at this
    rcases mul_eq_zero.mp this with h1 | h1
    · exact absurd h1 κ_ne_zero
    · exact inner_self_eq_zero.mp h1
  · intro h x
    rw [ip_unif, h, inner_zero_right, mul_zero]

/-! ## The exchange operator: specification, existence, uniqueness -/

/-- The specification of the exchange operator `L`: it swaps `|⊥⟩ ⊗ x` with `|u⟩ ⊗ x` and is the
identity on the orthogonal complement of these two families. -/
structure IsExchange (L : (Option α → W) →ₗ[ℂ] (Option α → W)) : Prop where
  emp_unif : ∀ x : W, L (emp x) = unif x
  unif_emp : ∀ x : W, L (unif x) = emp x
  fix : ∀ ψ : Option α → W,
    (∀ x : W, ip (emp x) ψ = 0) → (∀ x : W, ip (unif x) ψ = 0) → L ψ = ψ

/-- The workspace-valued amplitude of a state along the uniform superposition. -/
def uAmp : (Option α → W) →ₗ[ℂ] W := (κ α : ℂ) • ∑ y, LinearMap.proj (some y)

theorem uAmp_apply (ψ : Option α → W) : uAmp ψ = (κ α : ℂ) • ∑ y, ψ (some y) := by
  simp [uAmp, LinearMap.sum_apply]

/-- The part of a state orthogonal to the empty symbol and to the uniform superposition. -/
def rest (ψ : Option α → W) : Option α → W
  | none => 0
  | some y => ψ (some y) - (κ α : ℂ) • uAmp ψ

theorem decomp (ψ : Option α → W) : ψ = emp (ψ none) + unif (uAmp ψ) + rest ψ := by
  funext o
  cases o <;> simp [emp, unif, rest]

theorem card_κ_κ_smul [Nonempty α] (v : W) :
    Fintype.card α • ((κ α : ℂ) • ((κ α : ℂ) • v)) = v := by
  rw [← Nat.cast_smul_eq_nsmul ℂ, smul_smul, smul_smul, mul_assoc, card_mul_κ_mul_κ, one_smul]

theorem sum_rest [Nonempty α] (ψ : Option α → W) : ∑ y, rest ψ (some y) = 0 := by
  simp only [rest, Finset.sum_sub_distrib, Finset.sum_const, Finset.card_univ]
  rw [uAmp_apply, card_κ_κ_smul, sub_self]

/-- Pythagoras for the decomposition into empty part, uniform part and remainder. -/
theorem nsq_decomp [Nonempty α] (a c : W) (r : Option α → W) (hr0 : r none = 0)
    (hr : ∑ y, r (some y) = 0) : nsq (emp a + unif c + r) = ‖a‖ ^ 2 + ‖c‖ ^ 2 + nsq r := by
  have h : ∀ y : α, ‖(κ α : ℂ) • c + r (some y)‖ ^ 2
      = ‖(κ α : ℂ) • c‖ ^ 2 + 2 * (inner ℂ ((κ α : ℂ) • c) (r (some y))).re + ‖r (some y)‖ ^ 2 :=
    fun y => @norm_add_sq ℂ W _ _ _ ((κ α : ℂ) • c) (r (some y))
  have hκc : ‖(κ α : ℂ) • c‖ ^ 2 = κ α ^ 2 * ‖c‖ ^ 2 := by
    rw [norm_smul, Complex.norm_real, Real.norm_of_nonneg κ_nonneg, mul_pow]
  have hcross : ∑ y, (inner ℂ ((κ α : ℂ) • c) (r (some y))).re = 0 := by
    rw [← Complex.re_sum, ← inner_sum, hr, inner_zero_right, Complex.zero_re]
  rw [nsq_eq, nsq_eq]
  simp only [Pi.add_apply, emp, unif, add_zero, zero_add, hr0, norm_zero]
  simp_rw [h]
  rw [Finset.sum_add_distrib, Finset.sum_add_distrib, ← Finset.mul_sum, hcross, Finset.sum_const,
    Finset.card_univ, hκc, nsmul_eq_mul, ← mul_assoc, card_mul_κ_sq]
  ring

section Exchange

variable [Nonempty α] {L : (Option α → W) →ₗ[ℂ] (Option α → W)}

theorem IsExchange.apply_rest (hL : IsExchange L) (ψ : Option α → W) : L (rest ψ) = rest ψ :=
  hL.fix _ ((orth_emp_iff _).2 rfl) ((orth_unif_iff _).2 (sum_rest ψ))

/-- The action of `L` in terms of the decomposition: the two amplitudes change places. -/
theorem IsExchange.apply_eq (hL : IsExchange L) (ψ : Option α → W) :
    L ψ = emp (uAmp ψ) + unif (ψ none) + rest ψ := by
  conv_lhs => rw [decomp ψ]
  rw [map_add, map_add, hL.emp_unif, hL.unif_emp, hL.apply_rest]
  abel

/-- Coefficient form of `L`, empty symbol. -/
theorem IsExchange.apply_none (hL : IsExchange L) (ψ : Option α → W) : L ψ none = uAmp ψ := by
  rw [hL.apply_eq]
  simp [emp, unif, rest]

/-- Coefficient form of `L`, letter `y`. -/
theorem IsExchange.apply_some (hL : IsExchange L) (ψ : Option α → W) (y : α) :
    L ψ (some y) = ψ (some y) + (κ α : ℂ) • (ψ none - uAmp ψ) := by
  rw [hL.apply_eq]
  simp only [Pi.add_apply, emp, unif, rest, zero_add, smul_sub]
  abel

/-- `L` moves the empty amplitude to the uniform amplitude. -/
theorem IsExchange.uAmp_apply (hL : IsExchange L) (ψ : Option α → W) : uAmp (L ψ) = ψ none := by
  rw [ShrincsReview.CompressedQueryWeight.uAmp_apply]
  simp only [hL.apply_some, Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ]
  rw [smul_add, ← ShrincsReview.CompressedQueryWeight.uAmp_apply, smul_comm, card_κ_κ_smul]
  abel

/-- `L` preserves the norm. -/
theorem IsExchange.nsq_apply (hL : IsExchange L) (ψ : Option α → W) : nsq (L ψ) = nsq ψ := by
  have h1 : nsq (L ψ) = ‖uAmp ψ‖ ^ 2 + ‖ψ none‖ ^ 2 + nsq (rest ψ) := by
    rw [hL.apply_eq]
    exact nsq_decomp _ _ _ rfl (sum_rest ψ)
  have h2 : nsq ψ = ‖ψ none‖ ^ 2 + ‖uAmp ψ‖ ^ 2 + nsq (rest ψ) := by
    conv_lhs => rw [decomp ψ]
    exact nsq_decomp _ _ _ rfl (sum_rest ψ)
  rw [h1, h2]
  ring

/-- `L` is an involution. -/
theorem IsExchange.apply_apply (hL : IsExchange L) (ψ : Option α → W) : L (L ψ) = ψ := by
  funext o
  cases o with
  | none => rw [hL.apply_none, hL.uAmp_apply]
  | some y =>
    rw [hL.apply_some, hL.apply_none, hL.uAmp_apply, hL.apply_some, smul_sub, smul_sub]
    abel

/-- The uniform amplitude is bounded by the letter part of the norm. -/
theorem norm_uAmp_sq_le (ψ : Option α → W) : ‖uAmp ψ‖ ^ 2 ≤ ∑ y, ‖ψ (some y)‖ ^ 2 := by
  have h2 : nsq ψ = ‖ψ none‖ ^ 2 + ‖uAmp ψ‖ ^ 2 + nsq (rest ψ) := by
    conv_lhs => rw [decomp ψ]
    exact nsq_decomp _ _ _ rfl (sum_rest ψ)
  have h3 := nsq_nonneg (rest ψ)
  rw [nsq_eq] at h2
  linarith

end Exchange

/-- The concrete exchange operator, written with coefficients. -/
def exchange : (Option α → W) →ₗ[ℂ] (Option α → W) :=
  LinearMap.pi fun o =>
    match o with
    | none => uAmp
    | some y => LinearMap.proj (some y) + (κ α : ℂ) • (LinearMap.proj none - uAmp)

theorem exchange_none (ψ : Option α → W) : exchange ψ none = uAmp ψ := rfl

theorem exchange_some (ψ : Option α → W) (y : α) :
    exchange ψ (some y) = ψ (some y) + (κ α : ℂ) • (ψ none - uAmp ψ) := rfl

/-- Existence: the concrete operator meets the specification. -/
theorem exchange_isExchange [Nonempty α] :
    IsExchange (exchange : (Option α → W) →ₗ[ℂ] (Option α → W)) where
  emp_unif x := by
    funext o
    cases o with
    | none => simp [exchange_none, uAmp_apply, emp, unif]
    | some y => simp [exchange_some, uAmp_apply, emp, unif]
  unif_emp x := by
    have hu : uAmp (unif x : Option α → W) = x := by
      rw [uAmp_apply]
      simp only [unif, Finset.sum_const, Finset.card_univ]
      rw [smul_comm, card_κ_κ_smul]
    funext o
    cases o with
    | none => simp [exchange_none, hu, emp]
    | some y => simp [exchange_some, hu, emp, unif]
  fix ψ h0 h1 := by
    have e0 : ψ none = 0 := (orth_emp_iff ψ).1 h0
    have e1 : ∑ y, ψ (some y) = 0 := (orth_unif_iff ψ).1 h1
    have hu : uAmp ψ = 0 := by rw [uAmp_apply, e1, smul_zero]
    funext o
    cases o with
    | none => rw [exchange_none, hu, e0]
    | some y => rw [exchange_some, hu, e0, sub_zero, smul_zero, add_zero]

/-- Uniqueness: the specification determines the operator. -/
theorem IsExchange.eq_exchange [Nonempty α] {L : (Option α → W) →ₗ[ℂ] (Option α → W)}
    (hL : IsExchange L) : L = exchange := by
  refine LinearMap.ext fun ψ => ?_
  funext o
  cases o with
  | none => rw [hL.apply_none, exchange_none]
  | some y => rw [hL.apply_some, exchange_some]

/-- The specification is satisfiable. -/
theorem exists_isExchange [Nonempty α] :
    ∃ L : (Option α → W) →ₗ[ℂ] (Option α → W), IsExchange L :=
  ⟨exchange, exchange_isExchange⟩

/-! ## The phase operator and the query -/

/-- The phase operator `Z`: it fixes the empty symbol and multiplies the letter `y` by `σ y`. -/
def phase (σ : α → ℂ) : (Option α → W) →ₗ[ℂ] (Option α → W) :=
  LinearMap.pi fun o =>
    match o with
    | none => LinearMap.proj none
    | some y => σ y • LinearMap.proj (some y)

omit [Fintype α] in
theorem phase_none (σ : α → ℂ) (ψ : Option α → W) : phase σ ψ none = ψ none := rfl

omit [Fintype α] in
theorem phase_some (σ : α → ℂ) (ψ : Option α → W) (y : α) :
    phase σ ψ (some y) = σ y • ψ (some y) := rfl

omit [Fintype α] in
theorem phase_one : phase (fun _ : α => (1 : ℂ)) = (LinearMap.id : (Option α → W) →ₗ[ℂ] _) := by
  refine LinearMap.ext fun ψ => ?_
  funext o
  cases o with
  | none => rfl
  | some y => rw [phase_some, one_smul]; rfl

/-- A phase pattern of unit modulus preserves the norm. -/
theorem nsq_phase {σ : α → ℂ} (hσ : ∀ y, ‖σ y‖ = 1) (ψ : Option α → W) :
    nsq (phase σ ψ) = nsq ψ := by
  rw [nsq_eq, nsq_eq, phase_none]
  simp only [phase_some, norm_smul, hσ, one_mul]

omit [Fintype α] in
/-- A sign pattern has unit modulus. -/
theorem norm_eq_one_of_sign {σ : α → ℂ} (hσ : ∀ y, σ y = 1 ∨ σ y = -1) (y : α) : ‖σ y‖ = 1 := by
  rcases hσ y with h | h <;> simp [h]

/-- The query `L Z L`. -/
def query (L : (Option α → W) →ₗ[ℂ] (Option α → W)) (σ : α → ℂ) :
    (Option α → W) →ₗ[ℂ] (Option α → W) :=
  L ∘ₗ phase σ ∘ₗ L

omit [Fintype α] in
theorem query_apply (L : (Option α → W) →ₗ[ℂ] (Option α → W)) (σ : α → ℂ) (ψ : Option α → W) :
    query L σ ψ = L (phase σ (L ψ)) := rfl

section Query

variable [Nonempty α] {L : (Option α → W) →ₗ[ℂ] (Option α → W)}

/-- The query preserves the uniform amplitude, for every phase pattern. -/
theorem uAmp_query (hL : IsExchange L) (σ : α → ℂ) (ψ : Option α → W) :
    uAmp (query L σ ψ) = uAmp ψ := by
  rw [query_apply, hL.uAmp_apply, phase_none, hL.apply_none]

theorem uAmp_eq_zero_iff (ψ : Option α → W) : uAmp ψ = 0 ↔ ∑ y, ψ (some y) = 0 := by
  rw [uAmp_apply, smul_eq_zero]
  constructor
  · rintro (h | h)
    · exact absurd h κ_ne_zero
    · exact h
  · exact Or.inr

/-- **Conservation of the zero-sum condition.** If the letter coefficients sum to zero before the
query, they sum to zero after it. No condition on the phase pattern is needed. -/
theorem sum_query_eq_zero (hL : IsExchange L) (σ : α → ℂ) {ψ : Option α → W}
    (hψ : ∑ y, ψ (some y) = 0) : ∑ y, query L σ ψ (some y) = 0 := by
  rw [← uAmp_eq_zero_iff, uAmp_query hL, uAmp_eq_zero_iff]
  exact hψ

/-- **Conservation of the norm.** -/
theorem nsq_query (hL : IsExchange L) {σ : α → ℂ} (hσ : ∀ y, ‖σ y‖ = 1) (ψ : Option α → W) :
    nsq (query L σ ψ) = nsq ψ := by
  rw [query_apply, hL.nsq_apply, nsq_phase hσ, hL.nsq_apply]

/-- **Coefficient update, empty symbol.** For a balanced pattern and a zero-sum state the new
empty coefficient is `a' = m^(-1/2) ∑_y σ_y b_y`. -/
theorem query_none (hL : IsExchange L) {σ : α → ℂ} (hbal : ∑ y, σ y = 0) {ψ : Option α → W}
    (hψ : ∑ y, ψ (some y) = 0) :
    query L σ ψ none = (κ α : ℂ) • ∑ y, σ y • ψ (some y) := by
  have hu : uAmp ψ = 0 := (uAmp_eq_zero_iff ψ).2 hψ
  rw [query_apply, hL.apply_none, uAmp_apply]
  simp only [phase_some, hL.apply_some, hu, sub_zero, smul_add, Finset.sum_add_distrib]
  rw [← Finset.sum_smul, hbal, zero_smul, smul_zero, add_zero]

/-- **Coefficient update, letter `y`.** For a balanced pattern and a zero-sum state the new
letter coefficient is `b'_y = σ_y b_y + m^(-1/2) (σ_y a - a')`. -/
theorem query_some (hL : IsExchange L) {σ : α → ℂ} (hbal : ∑ y, σ y = 0) {ψ : Option α → W}
    (hψ : ∑ y, ψ (some y) = 0) (y : α) :
    query L σ ψ (some y)
      = σ y • ψ (some y)
        + (κ α : ℂ) • (σ y • ψ none - (κ α : ℂ) • ∑ z, σ z • ψ (some z)) := by
  have hu : uAmp ψ = 0 := (uAmp_eq_zero_iff ψ).2 hψ
  have h0 := query_none hL hbal hψ
  rw [query_apply] at h0 ⊢
  rw [hL.apply_some, ← hL.apply_none (phase σ (L ψ)), h0, phase_none, hL.apply_none, hu,
    phase_some, hL.apply_some, hu, sub_zero, zero_sub, smul_add, smul_sub, smul_neg,
    smul_comm (σ y) (κ α : ℂ)]
  abel

/-- The new empty coefficient is bounded by the old letter part. -/
theorem norm_query_none_sq_le (hL : IsExchange L) {σ : α → ℂ} (hσ : ∀ y, ‖σ y‖ = 1)
    (hbal : ∑ y, σ y = 0) {ψ : Option α → W} (hψ : ∑ y, ψ (some y) = 0) :
    ‖query L σ ψ none‖ ^ 2 ≤ ∑ y, ‖ψ (some y)‖ ^ 2 := by
  rw [query_none hL hbal hψ]
  calc ‖(κ α : ℂ) • ∑ y, σ y • ψ (some y)‖ ^ 2 = ‖uAmp (phase σ ψ)‖ ^ 2 := by
        simp only [uAmp_apply, phase_some]
    _ ≤ ∑ y, ‖phase σ ψ (some y)‖ ^ 2 := norm_uAmp_sq_le _
    _ = ∑ y, ‖ψ (some y)‖ ^ 2 := by simp only [phase_some, norm_smul, hσ, one_mul]

/-- The identity phase: the query is the identity map. -/
theorem query_one (hL : IsExchange L) : query L (fun _ : α => (1 : ℂ)) = LinearMap.id := by
  refine LinearMap.ext fun ψ => ?_
  rw [query_apply, phase_one, LinearMap.id_apply, hL.apply_apply, LinearMap.id_apply]

end Query

/-! ## The weighted quantity and the single-cell bound -/

/-- The weighted quantity `T = w R + ∑_y f_y ‖b_y‖²`. -/
def T (w : ℝ) (f : α → ℝ) (ψ : Option α → W) : ℝ :=
  w * nsq ψ + ∑ y, f y * ‖ψ (some y)‖ ^ 2

omit [InnerProductSpace ℂ W] in
theorem T_nonneg {w : ℝ} {f : α → ℝ} (hw : 0 ≤ w) (hf : ∀ y, 0 ≤ f y) (ψ : Option α → W) :
    0 ≤ T w f ψ :=
  add_nonneg (mul_nonneg hw (nsq_nonneg ψ))
    (Finset.sum_nonneg fun y _ => mul_nonneg (hf y) (sq_nonneg _))

section Bound

variable [Nonempty α] {L : (Option α → W) →ₗ[ℂ] (Option α → W)}

/-- **The single-cell inequality** for a balanced pattern of unit-modulus phases:
`√T' ≤ √T + √((2R/m) ∑_y f_y)`. -/
theorem weighted_bound_of_norm (hL : IsExchange L) {σ : α → ℂ} (hσ : ∀ y, ‖σ y‖ = 1)
    (hbal : ∑ y, σ y = 0) {ψ : Option α → W} (hψ : ∑ y, ψ (some y) = 0) {w : ℝ} (hw : 0 ≤ w)
    {f : α → ℝ} (hf : ∀ y, 0 ≤ f y) :
    √(T w f (query L σ ψ))
      ≤ √(T w f ψ) + √(2 * nsq ψ / (Fintype.card α : ℝ) * ∑ y, f y) := by
  have hm : (0 : ℝ) < Fintype.card α := by exact_mod_cast Fintype.card_pos
  have hR := nsq_nonneg ψ
  -- the shift `δ y = m^(-1/2) (σ_y a - a')` of the letter coefficient
  set c : W := (κ α : ℂ) • ∑ z, σ z • ψ (some z) with hc
  set δ : α → W := fun y => (κ α : ℂ) • (σ y • ψ none - c) with hδ
  have hupd : ∀ y, query L σ ψ (some y) = σ y • ψ (some y) + δ y := fun y =>
    query_some hL hbal hψ y
  have hcle : ‖c‖ ^ 2 ≤ ∑ y, ‖ψ (some y)‖ ^ 2 := by
    have := norm_query_none_sq_le hL hσ hbal hψ
    rwa [query_none hL hbal hψ] at this
  have hδle : ∀ y, ‖δ y‖ ^ 2 ≤ 2 * nsq ψ / (Fintype.card α : ℝ) := by
    intro y
    have h1 : ‖σ y • ψ none - c‖ ≤ ‖ψ none‖ + ‖c‖ := by
      calc ‖σ y • ψ none - c‖ ≤ ‖σ y • ψ none‖ + ‖c‖ := norm_sub_le _ _
        _ = ‖ψ none‖ + ‖c‖ := by rw [norm_smul, hσ, one_mul]
    have h2 : ‖σ y • ψ none - c‖ ^ 2 ≤ 2 * nsq ψ := by
      have h3 : ‖σ y • ψ none - c‖ ^ 2 ≤ (‖ψ none‖ + ‖c‖) ^ 2 :=
        pow_le_pow_left₀ (norm_nonneg _) h1 2
      have h4 := nsq_eq ψ
      nlinarith [sq_nonneg (‖ψ none‖ - ‖c‖)]
    calc ‖δ y‖ ^ 2 = κ α ^ 2 * ‖σ y • ψ none - c‖ ^ 2 := by
          rw [hδ, norm_smul, Complex.norm_real, Real.norm_of_nonneg κ_nonneg, mul_pow]
      _ = ‖σ y • ψ none - c‖ ^ 2 / (Fintype.card α : ℝ) := by rw [κ_sq]; ring
      _ ≤ 2 * nsq ψ / (Fintype.card α : ℝ) := by gcongr
  -- weighted Minkowski over the letters
  have hmink : √(∑ y, f y * ‖query L σ ψ (some y)‖ ^ 2)
      ≤ √(∑ y, f y * ‖ψ (some y)‖ ^ 2) + √(∑ y, f y * ‖δ y‖ ^ 2) := by
    refine sqrt_sum_le _ _ _ _ (fun y => mul_nonneg (hf y) (sq_nonneg _))
      (fun y => mul_nonneg (hf y) (sq_nonneg _)) (fun y => mul_nonneg (hf y) (sq_nonneg _)) ?_
    intro y _
    rw [Real.sqrt_mul (hf y), Real.sqrt_mul (hf y), Real.sqrt_mul (hf y),
      Real.sqrt_sq (norm_nonneg _), Real.sqrt_sq (norm_nonneg _), Real.sqrt_sq (norm_nonneg _),
      ← mul_add]
    refine mul_le_mul_of_nonneg_left ?_ (Real.sqrt_nonneg _)
    calc ‖query L σ ψ (some y)‖ = ‖σ y • ψ (some y) + δ y‖ := by rw [hupd]
      _ ≤ ‖σ y • ψ (some y)‖ + ‖δ y‖ := norm_add_le _ _
      _ = ‖ψ (some y)‖ + ‖δ y‖ := by rw [norm_smul, hσ, one_mul]
  have hinc : ∑ y, f y * ‖δ y‖ ^ 2 ≤ 2 * nsq ψ / (Fintype.card α : ℝ) * ∑ y, f y := by
    rw [Finset.mul_sum]
    refine Finset.sum_le_sum fun y _ => ?_
    rw [mul_comm]
    exact mul_le_mul_of_nonneg_right (hδle y) (hf y)
  have hE : 0 ≤ 2 * nsq ψ / (Fintype.card α : ℝ) * ∑ y, f y :=
    mul_nonneg (div_nonneg (by positivity) hm.le) (Finset.sum_nonneg fun y _ => hf y)
  have hstep : √(∑ y, f y * ‖query L σ ψ (some y)‖ ^ 2)
      ≤ √(∑ y, f y * ‖ψ (some y)‖ ^ 2)
        + √(2 * nsq ψ / (Fintype.card α : ℝ) * ∑ y, f y) :=
    hmink.trans (add_le_add le_rfl (Real.sqrt_le_sqrt hinc))
  unfold T
  rw [nsq_query hL hσ]
  exact sqrt_add_le_of_sqrt_le (mul_nonneg hw hR)
    (Finset.sum_nonneg fun y _ => mul_nonneg (hf y) (sq_nonneg _))
    (Finset.sum_nonneg fun y _ => mul_nonneg (hf y) (sq_nonneg _)) hE hstep

/-- **The single-cell inequality** for a balanced sign pattern, as stated in the task. -/
theorem weighted_bound (hL : IsExchange L) {σ : α → ℂ} (hσ : ∀ y, σ y = 1 ∨ σ y = -1)
    (hbal : ∑ y, σ y = 0) {ψ : Option α → W} (hψ : ∑ y, ψ (some y) = 0) {w : ℝ} (hw : 0 ≤ w)
    {f : α → ℝ} (hf : ∀ y, 0 ≤ f y) :
    √(T w f (query L σ ψ))
      ≤ √(T w f ψ) + √(2 * nsq ψ / (Fintype.card α : ℝ) * ∑ y, f y) :=
  weighted_bound_of_norm hL (norm_eq_one_of_sign hσ) hbal hψ hw hf

/-- **The identity phase.** The weighted quantity does not change at all, for every state and
for weights of any sign. -/
theorem T_query_one (hL : IsExchange L) (w : ℝ) (f : α → ℝ) (ψ : Option α → W) :
    T w f (query L (fun _ : α => (1 : ℂ)) ψ) = T w f ψ := by
  rw [query_one hL, LinearMap.id_apply]

omit [Nonempty α] in
/-- Zero vector: both sides vanish. -/
theorem T_query_zero (σ : α → ℂ) (w : ℝ) (f : α → ℝ) :
    T w f (query L σ (0 : Option α → W)) = 0 := by
  rw [map_zero]
  simp [T, nsq]

/-- Zero letter weights: the weighted quantity is `w R` and is conserved exactly. -/
theorem T_query_zero_weights (hL : IsExchange L) {σ : α → ℂ} (hσ : ∀ y, ‖σ y‖ = 1) (w : ℝ)
    (ψ : Option α → W) : T w (fun _ => 0) (query L σ ψ) = T w (fun _ => 0) ψ := by
  simp [T, nsq_query hL hσ]

omit [InnerProductSpace ℂ W] [Nonempty α] in
/-- Empty workspace: with a zero-dimensional workspace every quantity vanishes. -/
theorem T_eq_zero_of_subsingleton [Subsingleton W] (w : ℝ) (f : α → ℝ) (ψ : Option α → W) :
    T w f ψ = 0 := by
  have h : ∀ o, ψ o = 0 := fun o => Subsingleton.elim _ _
  simp [T, nsq, h]

end Bound

/-! ## Controlled queries: an orthogonal sum of blocks

A block `j` stands for a fixed address, a fixed phase label and fixed contents of all other
cells. Each block has its own workspace `V j`, its own phase pattern `σ j` and its own weights
`w j`, `f j`. The controlled query acts on block `j` as `query (L j) (σ j)` and never moves
amplitude between blocks (`cquery_apply`, `cquery_single`). A weight that is a function of the
block label is therefore the same number before and after the query. -/

section Controlled

variable {J : Type*} [Fintype J]
variable {V : J → Type*} [∀ j, NormedAddCommGroup (V j)] [∀ j, InnerProductSpace ℂ (V j)]

/-- The controlled query on the direct sum of the blocks. -/
def cquery (L : ∀ j, (Option α → V j) →ₗ[ℂ] (Option α → V j)) (σ : J → α → ℂ) :
    (∀ j, Option α → V j) →ₗ[ℂ] (∀ j, Option α → V j) :=
  LinearMap.pi fun j => query (L j) (σ j) ∘ₗ LinearMap.proj j

omit [Fintype α] [Fintype J] in
/-- The controlled query is block diagonal: block `j` of the output depends only on block `j`
of the input. -/
theorem cquery_apply (L : ∀ j, (Option α → V j) →ₗ[ℂ] (Option α → V j)) (σ : J → α → ℂ)
    (Ψ : ∀ j, Option α → V j) (j : J) : cquery L σ Ψ j = query (L j) (σ j) (Ψ j) := rfl

omit [Fintype α] [Fintype J] in
/-- A state supported on one block stays supported on that block. -/
theorem cquery_single [DecidableEq J] (L : ∀ j, (Option α → V j) →ₗ[ℂ] (Option α → V j))
    (σ : J → α → ℂ) (j : J) (ψ : Option α → V j) :
    cquery L σ (Pi.single j ψ) = Pi.single j (query (L j) (σ j) ψ) := by
  funext k
  rw [cquery_apply]
  by_cases h : k = j
  · subst h
    rw [Pi.single_eq_same, Pi.single_eq_same]
  · rw [Pi.single_eq_of_ne h, Pi.single_eq_of_ne h, map_zero]

variable [Nonempty α] {L : ∀ j, (Option α → V j) →ₗ[ℂ] (Option α → V j)}

omit [Fintype J] in
/-- The zero-sum condition is preserved in every block. -/
theorem sum_cquery_eq_zero (hL : ∀ j, IsExchange (L j)) (σ : J → α → ℂ)
    {Ψ : ∀ j, Option α → V j} (hΨ : ∀ j, ∑ y, Ψ j (some y) = 0) (j : J) :
    ∑ y, cquery L σ Ψ j (some y) = 0 :=
  sum_query_eq_zero (hL j) (σ j) (hΨ j)

omit [Fintype J] in
/-- The norm is preserved in every block. -/
theorem nsq_cquery (hL : ∀ j, IsExchange (L j)) {σ : J → α → ℂ} (hσ : ∀ j y, ‖σ j y‖ = 1)
    (Ψ : ∀ j, Option α → V j) (j : J) : nsq (cquery L σ Ψ j) = nsq (Ψ j) :=
  nsq_query (hL j) (hσ j) (Ψ j)

/-- **The controlled inequality, sharp form.** Blocks in `S` carry a balanced sign pattern,
all other blocks carry the identity pattern. Only the blocks in `S` enter the increment. -/
theorem controlled_bound_sharp (hL : ∀ j, IsExchange (L j)) {σ : J → α → ℂ} (S : Finset J)
    (hS : ∀ j ∈ S, (∀ y, σ j y = 1 ∨ σ j y = -1) ∧ ∑ y, σ j y = 0)
    (hid : ∀ j ∉ S, σ j = fun _ => 1)
    {Ψ : ∀ j, Option α → V j} (hΨ : ∀ j ∈ S, ∑ y, Ψ j (some y) = 0)
    {w : J → ℝ} (hw : ∀ j, 0 ≤ w j) {f : J → α → ℝ} (hf : ∀ j y, 0 ≤ f j y) :
    √(∑ j, T (w j) (f j) (cquery L σ Ψ j))
      ≤ √(∑ j, T (w j) (f j) (Ψ j))
        + √(∑ j ∈ S, 2 * nsq (Ψ j) / (Fintype.card α : ℝ) * ∑ y, f j y) := by
  classical
  have hm : (0 : ℝ) < Fintype.card α := by exact_mod_cast Fintype.card_pos
  have hEnn : ∀ j, 0 ≤ 2 * nsq (Ψ j) / (Fintype.card α : ℝ) * ∑ y, f j y := fun j =>
    mul_nonneg (div_nonneg (mul_nonneg zero_le_two (nsq_nonneg _)) hm.le)
      (Finset.sum_nonneg fun y _ => hf j y)
  have key := sqrt_sum_le Finset.univ (fun j => T (w j) (f j) (Ψ j))
    (fun j => T (w j) (f j) (cquery L σ Ψ j))
    (fun j => if j ∈ S then 2 * nsq (Ψ j) / (Fintype.card α : ℝ) * ∑ y, f j y else 0)
    (fun j => T_nonneg (hw j) (hf j) _) (fun j => T_nonneg (hw j) (hf j) _)
    (fun j => by split_ifs; exacts [hEnn j, le_rfl]) ?_
  · rwa [Finset.sum_ite_mem, Finset.univ_inter] at key
  · intro j _
    rw [cquery_apply]
    by_cases hj : j ∈ S
    · simp only [hj, ite_true]
      exact weighted_bound (hL j) (hS j hj).1 (hS j hj).2 (hΨ j hj) (hw j) (hf j)
    · simp only [hj, ite_false]
      rw [Real.sqrt_zero, add_zero, hid j hj, T_query_one (hL j)]

/-- **The controlled inequality** as stated in the task: every block carries a balanced sign
pattern or the identity pattern, and the increment is summed over all blocks. -/
theorem controlled_bound (hL : ∀ j, IsExchange (L j)) {σ : J → α → ℂ}
    (hσ : ∀ j, (σ j = fun _ => 1) ∨ ((∀ y, σ j y = 1 ∨ σ j y = -1) ∧ ∑ y, σ j y = 0))
    {Ψ : ∀ j, Option α → V j} (hΨ : ∀ j, ∑ y, Ψ j (some y) = 0)
    {w : J → ℝ} (hw : ∀ j, 0 ≤ w j) {f : J → α → ℝ} (hf : ∀ j y, 0 ≤ f j y) :
    √(∑ j, T (w j) (f j) (cquery L σ Ψ j))
      ≤ √(∑ j, T (w j) (f j) (Ψ j))
        + √(∑ j, 2 * nsq (Ψ j) / (Fintype.card α : ℝ) * ∑ y, f j y) := by
  classical
  have hm : (0 : ℝ) < Fintype.card α := by exact_mod_cast Fintype.card_pos
  have hEnn : ∀ j, 0 ≤ 2 * nsq (Ψ j) / (Fintype.card α : ℝ) * ∑ y, f j y := fun j =>
    mul_nonneg (div_nonneg (mul_nonneg zero_le_two (nsq_nonneg _)) hm.le)
      (Finset.sum_nonneg fun y _ => hf j y)
  set S : Finset J := Finset.univ.filter fun j => σ j ≠ fun _ => 1 with hSdef
  have h := controlled_bound_sharp hL S
    (fun j hj => (hσ j).resolve_left (Finset.mem_filter.mp hj).2)
    (fun j hj => by
      by_contra hne
      exact hj (Finset.mem_filter.mpr ⟨Finset.mem_univ j, hne⟩))
    (fun j _ => hΨ j) hw hf
  refine h.trans (add_le_add le_rfl (Real.sqrt_le_sqrt ?_))
  exact Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ S) fun j _ _ => hEnn j

omit [Nonempty α] in
/-- No blocks: the controlled statement reads `0 ≤ 0 + 0`. -/
theorem controlled_sums_of_isEmpty [IsEmpty J] (σ : J → α → ℂ) (Ψ : ∀ j, Option α → V j)
    (w : J → ℝ) (f : J → α → ℝ) :
    ∑ j, T (w j) (f j) (cquery L σ Ψ j) = 0 ∧ ∑ j, T (w j) (f j) (Ψ j) = 0
      ∧ ∑ j, 2 * nsq (Ψ j) / (Fintype.card α : ℝ) * ∑ y, f j y = 0 := by
  simp

/-- Zero letter weights in every block: the summed quantity is conserved exactly. -/
theorem controlled_sum_eq_of_zero_weights (hL : ∀ j, IsExchange (L j)) {σ : J → α → ℂ}
    (hσ : ∀ j y, ‖σ j y‖ = 1) (Ψ : ∀ j, Option α → V j) (w : J → ℝ) :
    ∑ j, T (w j) (fun _ => 0) (cquery L σ Ψ j) = ∑ j, T (w j) (fun _ => 0) (Ψ j) :=
  Finset.sum_congr rfl fun j _ => by
    rw [cquery_apply, T_query_zero_weights (hL j) (hσ j)]

omit [Fintype J] [Nonempty α] in
/-- A block with a zero-dimensional workspace contributes nothing to any of the three sums. -/
theorem block_eq_zero_of_subsingleton (σ : J → α → ℂ) (Ψ : ∀ j, Option α → V j) (w : J → ℝ)
    (f : J → α → ℝ) (j : J) [Subsingleton (V j)] :
    T (w j) (f j) (cquery L σ Ψ j) = 0 ∧ T (w j) (f j) (Ψ j) = 0 ∧ nsq (Ψ j) = 0 := by
  refine ⟨T_eq_zero_of_subsingleton _ _ _, T_eq_zero_of_subsingleton _ _ _, ?_⟩
  have h : ∀ o, Ψ j o = 0 := fun o => Subsingleton.elim _ _
  simp [nsq, h]

end Controlled

/-! ## The statements with the concrete operator, and non-vacuity -/

/-- The single-cell inequality for the concrete exchange operator. -/
theorem weighted_bound_exchange [Nonempty α] {σ : α → ℂ} (hσ : ∀ y, σ y = 1 ∨ σ y = -1)
    (hbal : ∑ y, σ y = 0) {ψ : Option α → W} (hψ : ∑ y, ψ (some y) = 0) {w : ℝ} (hw : 0 ≤ w)
    {f : α → ℝ} (hf : ∀ y, 0 ≤ f y) :
    √(T w f (query exchange σ ψ))
      ≤ √(T w f ψ) + √(2 * nsq ψ / (Fintype.card α : ℝ) * ∑ y, f y) :=
  weighted_bound exchange_isExchange hσ hbal hψ hw hf

/-- The controlled inequality for the concrete exchange operator in every block. -/
theorem controlled_bound_exchange [Nonempty α] {J : Type*} [Fintype J] {V : J → Type*}
    [∀ j, NormedAddCommGroup (V j)] [∀ j, InnerProductSpace ℂ (V j)] {σ : J → α → ℂ}
    (hσ : ∀ j, (σ j = fun _ => 1) ∨ ((∀ y, σ j y = 1 ∨ σ j y = -1) ∧ ∑ y, σ j y = 0))
    {Ψ : ∀ j, Option α → V j} (hΨ : ∀ j, ∑ y, Ψ j (some y) = 0)
    {w : J → ℝ} (hw : ∀ j, 0 ≤ w j) {f : J → α → ℝ} (hf : ∀ j y, 0 ≤ f j y) :
    √(∑ j, T (w j) (f j) (cquery (fun _ => exchange) σ Ψ j))
      ≤ √(∑ j, T (w j) (f j) (Ψ j))
        + √(∑ j, 2 * nsq (Ψ j) / (Fintype.card α : ℝ) * ∑ y, f j y) :=
  controlled_bound (fun _ => exchange_isExchange) hσ hΨ hw hf

/-- Non-vacuity: on two letters the pattern `(-1, 1)` is a balanced sign pattern. -/
theorem exists_balanced_sign :
    ∃ σ : Bool → ℂ, (∀ y, σ y = 1 ∨ σ y = -1) ∧ ∑ y, σ y = 0 :=
  ⟨fun b => if b then 1 else -1, fun y => by cases y <;> simp, by simp⟩

/-- Non-vacuity: a zero-sum state on two letters with a nonzero empty coefficient. -/
theorem exists_zero_sum_state :
    ∃ ψ : Option Bool → ℂ, ∑ y, ψ (some y) = 0 ∧ ψ none ≠ 0 ∧ ψ (some true) ≠ 0 :=
  ⟨fun o => match o with
    | none => 1
    | some true => 1
    | some false => -1, by simp, by simp, by simp⟩

/-! ## Workspace operations and bit-string digests -/

/-- A linear map applied to the workspace alone keeps the zero-sum condition, so operations of
the querying algorithm between two queries do not disturb it. -/
theorem sum_map_eq_zero {X Y : Type*} [AddCommGroup X] [Module ℂ X] [AddCommGroup Y]
    [Module ℂ Y] (A : X →ₗ[ℂ] Y) {ψ : Option α → X} (hψ : ∑ y, ψ (some y) = 0) :
    ∑ y, A (ψ (some y)) = 0 := by
  rw [← map_sum, hψ, map_zero]

/-- A pattern that changes sign under a bijection of the letters has zero sum. -/
theorem sum_eq_zero_of_neg_equiv (σ : α → ℂ) (τ : α ≃ α) (h : ∀ y, σ (τ y) = -σ y) :
    ∑ y, σ y = 0 := by
  have h1 : ∑ y, σ (τ y) = ∑ y, σ y := Equiv.sum_comp τ σ
  simp only [h, Finset.sum_neg_distrib] at h1
  linear_combination (-1 / 2 : ℂ) * h1

section Bits

variable {n : ℕ}

/-- The sign pattern `(-1)^(η · y)` of the phase label `η` on `n`-bit digests `y`. -/
def chi (η y : Fin n → Bool) : ℂ := ∏ i, if η i && y i then -1 else 1

theorem chi_sign (η y : Fin n → Bool) : chi η y = 1 ∨ chi η y = -1 := by
  unfold chi
  refine Finset.prod_induction _ (fun x : ℂ => x = 1 ∨ x = -1) ?_ (Or.inl rfl) ?_
  · rintro a b (rfl | rfl) (rfl | rfl) <;> simp
  · intro i _
    split_ifs
    · exact Or.inr rfl
    · exact Or.inl rfl

/-- The zero label gives the identity pattern. -/
theorem chi_zero : chi (fun _ : Fin n => false) = fun _ => 1 := by
  funext y
  simp [chi]

/-- Flipping a bit of the digest at a position where the label is set changes the sign. -/
theorem chi_flip (η y : Fin n → Bool) (i₀ : Fin n) (h : η i₀ = true) :
    chi η (Function.update y i₀ (!y i₀)) = -chi η y := by
  unfold chi
  rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ i₀),
    ← Finset.mul_prod_erase Finset.univ (fun i => if η i && y i then (-1 : ℂ) else 1)
      (Finset.mem_univ i₀)]
  have hrest : ∏ i ∈ Finset.univ.erase i₀,
        (if η i && Function.update y i₀ (!y i₀) i then (-1 : ℂ) else 1)
      = ∏ i ∈ Finset.univ.erase i₀, (if η i && y i then (-1 : ℂ) else 1) :=
    Finset.prod_congr rfl fun i hi => by
      rw [Function.update_of_ne (Finset.ne_of_mem_erase hi)]
  rw [hrest, Function.update_self, h]
  cases y i₀ <;> simp

/-- A nonzero label gives a balanced pattern. -/
theorem sum_chi_eq_zero (η : Fin n → Bool) (hη : η ≠ fun _ => false) : ∑ y, chi η y = 0 := by
  obtain ⟨i₀, h⟩ : ∃ i, η i = true := by
    by_contra hne
    refine hη (funext fun i => ?_)
    cases hb : η i with
    | false => rfl
    | true => exact absurd ⟨i, hb⟩ hne
  let τ : (Fin n → Bool) ≃ (Fin n → Bool) :=
    Function.Involutive.toPerm (fun y => Function.update y i₀ (!y i₀)) (by
      intro y
      funext i
      by_cases hi : i = i₀
      · subst hi; simp
      · simp [Function.update_of_ne hi])
  exact sum_eq_zero_of_neg_equiv _ τ fun y => chi_flip η y i₀ h

/-- Every phase label on `n`-bit digests gives the identity pattern or a balanced sign
pattern. These are the two cases treated above. -/
theorem chi_identity_or_balanced (η : Fin n → Bool) :
    (chi η = fun _ => 1) ∨ ((∀ y, chi η y = 1 ∨ chi η y = -1) ∧ ∑ y, chi η y = 0) := by
  by_cases hη : η = fun _ => false
  · left
    rw [hη, chi_zero]
  · exact Or.inr ⟨chi_sign η, sum_chi_eq_zero η hη⟩

/-- **The controlled inequality on `n`-bit digests**, with `m = 2 ^ n` letters. Block `j` carries
the phase label `η j`; no condition on the labels is needed. -/
theorem controlled_bound_bits {J : Type*} [Fintype J] {V : J → Type*}
    [∀ j, NormedAddCommGroup (V j)] [∀ j, InnerProductSpace ℂ (V j)] (η : J → Fin n → Bool)
    {Ψ : ∀ j, Option (Fin n → Bool) → V j} (hΨ : ∀ j, ∑ y, Ψ j (some y) = 0)
    {w : J → ℝ} (hw : ∀ j, 0 ≤ w j) {f : J → (Fin n → Bool) → ℝ} (hf : ∀ j y, 0 ≤ f j y) :
    √(∑ j, T (w j) (f j) (cquery (fun _ => exchange) (fun j => chi (η j)) Ψ j))
      ≤ √(∑ j, T (w j) (f j) (Ψ j))
        + √(∑ j, 2 * nsq (Ψ j) / (2 : ℝ) ^ n * ∑ y, f j y) := by
  have h := controlled_bound_exchange (σ := fun j => chi (η j))
    (fun j => chi_identity_or_balanced (η j)) hΨ hw hf
  simpa only [Fintype.card_fun, Fintype.card_bool, Fintype.card_fin, Nat.cast_pow,
    Nat.cast_ofNat] using h

end Bits

end ShrincsReview.CompressedQueryWeight

/-! ## Axiom report (printed by the build) -/

open ShrincsReview.CompressedQueryWeight in
#print axioms exchange_isExchange
open ShrincsReview.CompressedQueryWeight in
#print axioms IsExchange.eq_exchange
open ShrincsReview.CompressedQueryWeight in
#print axioms query_none
open ShrincsReview.CompressedQueryWeight in
#print axioms query_some
open ShrincsReview.CompressedQueryWeight in
#print axioms sum_query_eq_zero
open ShrincsReview.CompressedQueryWeight in
#print axioms nsq_query
open ShrincsReview.CompressedQueryWeight in
#print axioms weighted_bound
open ShrincsReview.CompressedQueryWeight in
#print axioms T_query_one
open ShrincsReview.CompressedQueryWeight in
#print axioms controlled_bound_sharp
open ShrincsReview.CompressedQueryWeight in
#print axioms controlled_bound
open ShrincsReview.CompressedQueryWeight in
#print axioms controlled_bound_exchange

open ShrincsReview.CompressedQueryWeight in
#print axioms chi_identity_or_balanced
open ShrincsReview.CompressedQueryWeight in
#print axioms controlled_bound_bits
