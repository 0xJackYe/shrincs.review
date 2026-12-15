import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Analysis.InnerProductSpace.Projection.Reflection
import Mathlib.Analysis.InnerProductSpace.Adjoint
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

/-!
# Symmetric rotation for a single XOR phase

The operator norm is Mathlib's norm on continuous linear maps between complex Euclidean spaces.
We first derive the columns from the full stabilizer. The two parts of the commutator have
disjoint supports. Computing both parts gives the exact squared norm for every admissible
unitary. The cost splits into the value for a real rotation and a squared phase difference.

Main results are `minimum`, `rotation_norm`, `Admissible.attained`, `Admissible.classification`
and `Admissible.minimizer_iff`.
-/

noncomputable section
open Finset WithLp
open scoped InnerProductSpace ComplexConjugate

namespace XorRotation

/-- Value register for one cell -/
abbrev Cell (N : ℕ) := EuclideanSpace ℂ (Fin N)

/-- Complex unitary on one cell -/
abbrev Gate (N : ℕ) := Cell N ≃ₗᵢ[ℂ] Cell N

variable {N : ℕ}

/-- Coordinate unit vector -/
def e (i : Fin N) : Cell N := EuclideanSpace.single i 1

@[local simp] private lemma e_apply (i j : Fin N) : e i j = if j = i then 1 else 0 :=
  EuclideanSpace.single_apply ..

@[local simp] private lemma norm_e (i : Fin N) : ‖e i‖ = 1 := by simp [e]

/-- Square root of the alphabet size -/
def r (N : ℕ) : ℝ := Real.sqrt N

/-- Scale of the optimal off-diagonal entries -/
def K (N : ℕ) : ℝ := r N * (r N + 1)

private lemma r_sq (N : ℕ) : r N ^ 2 = N := Real.sq_sqrt (by positivity)

private lemma r_pos (h : 3 ≤ N) : 0 < r N := by
  have : 0 < N := by omega
  unfold r
  positivity

/-- Normalized uniform column -/
def uniform (N : ℕ) : Cell N := toLp 2 fun _ => (r N : ℂ)⁻¹

@[local simp] private lemma uniform_apply (i : Fin N) : uniform N i = (r N : ℂ)⁻¹ := rfl

/-- The permutation sends the column at i to the column at p i -/
def perm (p : Equiv.Perm (Fin N)) : Gate N :=
  LinearIsometryEquiv.piLpCongrLeft 2 ℂ ℂ p

@[local simp] private lemma perm_e (p : Equiv.Perm (Fin N)) (i : Fin N) :
    perm p (e i) = e (p i) := EuclideanSpace.piLpCongrLeft_single ..

@[local simp] private lemma perm_apply (p : Equiv.Perm (Fin N)) (x : Cell N) (j : Fin N) :
    perm p x (p j) = x j := by
  change x (p.symm (p j)) = _
  rw [p.symm_apply_apply]

/-- The full stabilizer acts on both the input and the output -/
structure Admissible (y : Fin N) (V : Gate N) : Prop where
  column : V (e y) = uniform N
  commutes : ∀ p : Equiv.Perm (Fin N), p y = y → ∀ x, V (perm p x) = perm p (V x)

/-- Common entries of all columns other than y, with the diagonal increment separated -/
structure Columns (y : Fin N) (V : Gate N) (τ β c : ℂ) : Prop where
  column : V (e y) = uniform N
  entry : ∀ i, i ≠ y → ∀ j,
    V (e i) j = if j = y then -c else (if j = i then τ else 0) + β

private lemma sum_apply (s : Finset (Fin N)) (f : Fin N → Cell N) (j : Fin N) :
    (∑ i ∈ s, f i) j = ∑ i ∈ s, f i j := by
  induction s using Finset.induction_on with
  | empty => simp
  | @insert i s hi ih => simp [hi, ih]

private lemma expand (x : Cell N) : x = ∑ i, x i • e i := by
  apply PiLp.ext
  intro j
  simp [sum_apply, PiLp.smul_apply, smul_eq_mul, mul_ite]

private lemma Columns.admissible {y : Fin N} {V : Gate N} {τ β c : ℂ}
    (H : Columns y V τ β c) : Admissible y V := by
  refine ⟨H.column, ?_⟩
  intro p hp x
  have hcol (i : Fin N) : V (perm p (e i)) = perm p (V (e i)) := by
    rw [perm_e]
    apply PiLp.ext
    intro k
    obtain ⟨j, rfl⟩ := p.surjective k
    rw [perm_apply]
    by_cases hi : i = y
    · simp [hi, hp, H.column]
    · have heq (t : Fin N) : p t = y ↔ t = y := by
        rw [← hp, p.injective.eq_iff, hp]
      rw [H.entry _ (mt (heq i).mp hi), H.entry _ hi]
      simp only [heq, p.injective.eq_iff]
  rw [expand x]
  simp only [map_sum, map_smul, hcol]

private lemma two_others (h : 3 ≤ N) (y : Fin N) :
    ∃ a b : Fin N, a ≠ y ∧ b ≠ y ∧ a ≠ b := by
  have hc : 1 < #(univ.erase y) := by simp; omega
  obtain ⟨a, ha, b, hb, hab⟩ := one_lt_card.mp hc
  exact ⟨a, b, (mem_erase.mp ha).1, (mem_erase.mp hb).1, hab⟩

/-- Simultaneous row and column permutations force one common off-diagonal entry -/
theorem Admissible.columns {y : Fin N} {V : Gate N} (H : Admissible y V) (h : 3 ≤ N) :
    ∃ τ β c, Columns y V τ β c := by
  obtain ⟨a, b, ha, hb, hab⟩ := two_others h y
  have inv (p : Equiv.Perm (Fin N)) (hp : p y = y) (i j : Fin N) :
      V (e (p i)) (p j) = V (e i) j := by
    rw [← perm_e, H.commutes p hp, perm_apply]
  refine ⟨V (e a) a - V (e a) b, V (e a) b, -V (e a) y, H.column, ?_⟩
  intro i hi j
  let p := Equiv.swap a i
  have py : p y = y := Equiv.swap_apply_of_ne_of_ne ha.symm hi.symm
  have pa : p a = i := Equiv.swap_apply_left ..
  obtain ⟨k, rfl⟩ := p.surjective j
  rw [← pa, inv p py]
  have ky : p k = y ↔ k = y := by rw [← py, p.injective.eq_iff, py]
  simp only [ky, p.injective.eq_iff]
  by_cases hky : k = y
  · subst k; simp
  by_cases hka : k = a
  · subst k; simp [ha]
  have eq := inv (Equiv.swap b k) (Equiv.swap_apply_of_ne_of_ne hb.symm (Ne.symm hky)) a b
  rw [Equiv.swap_apply_left, Equiv.swap_apply_of_ne_of_ne hab (Ne.symm hka)] at eq
  simp [hky, hka, eq]

variable {y : Fin N} {V : Gate N} {τ β c : ℂ}

private lemma Columns.tau_norm (H : Columns y V τ β c) (h : 3 ≤ N) : ‖τ‖ = 1 := by
  obtain ⟨a, b, ha, hb, hab⟩ := two_others h y
  have hd : V (e a - e b) = τ • (e a - e b) := by
    rw [map_sub]
    apply PiLp.ext
    intro j
    simp only [PiLp.sub_apply, PiLp.smul_apply, smul_eq_mul, H.entry a ha, H.entry b hb,
      e_apply]
    by_cases hj : j = y
    · subst j
      simp [ha.symm, hb.symm]
    · simp [hj, mul_sub, mul_ite]
  have hne : e a - e b ≠ 0 := by
    intro hz
    have he := congrArg (fun x : Cell N => x a) hz
    simp [hab] at he
  have he := V.norm_map (e a - e b)
  rw [hd, norm_smul] at he
  exact mul_right_cancel₀ (norm_ne_zero_iff.mpr hne) (he.trans (one_mul _).symm)

private lemma Columns.row_norm (H : Columns y V τ β c) (h : 3 ≤ N) : ‖c‖ = (r N)⁻¹ := by
  have hr := r_pos h
  have hi (i : Fin N) : ‖V.symm (e y) i‖ = ‖V (e i) y‖ := by
    have he := V.inner_map_eq_flip (e i) (e y)
    simp only [e, EuclideanSpace.inner_single_left, EuclideanSpace.inner_single_right,
      map_one, one_mul] at he
    unfold e
    rw [← he, Complex.norm_conj]
  have hn := EuclideanSpace.norm_sq_eq (V.symm (e y))
  rw [LinearIsometryEquiv.norm_map, norm_e, one_pow,
    ← sum_erase_add _ _ (mem_univ y), hi, H.column, uniform_apply, norm_inv,
    Complex.norm_real, Real.norm_of_nonneg hr.le] at hn
  have hs : (∑ i ∈ univ.erase y, ‖V.symm (e y) i‖ ^ 2) =
      ∑ _i ∈ univ.erase y, ‖c‖ ^ 2 := by
    refine sum_congr rfl fun i him => ?_
    rw [hi, H.entry i (mem_erase.mp him).1, if_pos rfl, norm_neg]
  have hn' : 1 ≤ N := by omega
  rw [hs, sum_const, nsmul_eq_mul, card_erase_of_mem (mem_univ _), card_univ,
    Fintype.card_fin, Nat.cast_sub hn', Nat.cast_one] at hn
  have hN : (1 : ℝ) < N := by exact_mod_cast (show 1 < N by omega)
  have he : (N : ℝ) * (r N)⁻¹ ^ 2 = 1 := by
    rw [← r_sq, inv_pow, mul_inv_cancel₀ (by positivity)]
  have hsq : ‖c‖ ^ 2 = (r N)⁻¹ ^ 2 := by
    apply mul_left_cancel₀ (sub_pos.mpr hN).ne'
    linarith
  exact (sq_eq_sq₀ (norm_nonneg _) (by positivity)).mp hsq

private lemma Columns.relation (H : Columns y V τ β c) (h : 3 ≤ N) :
    c = τ + ((N : ℂ) - 1) * β := by
  obtain ⟨a, _, ha, _, _⟩ := two_others h y
  have hr := r_pos h
  have ho := V.inner_map_map (e y) (e a)
  rw [H.column, show inner ℂ (e y) (e a) = 0 by
    simp [e, EuclideanSpace.inner_single_left, EuclideanSpace.single_apply, ha.symm], PiLp.inner_apply] at ho
  simp only [RCLike.inner_apply, uniform_apply, map_inv₀, Complex.conj_ofReal,
    ← sum_mul] at ho
  have he := (mul_eq_zero.mp ho).resolve_right (by exact_mod_cast inv_ne_zero hr.ne')
  rw [← sum_erase_add _ _ (mem_univ y), H.entry _ ha, if_pos rfl] at he
  have hs : (∑ j ∈ univ.erase y, V (e a) j) =
      ∑ j ∈ univ.erase y, ((if j = a then τ else 0) + β) := by
    exact sum_congr rfl fun j hj => by rw [H.entry _ ha, if_neg (mem_erase.mp hj).1]
  have hn : 1 ≤ N := by omega
  rw [hs, sum_add_distrib, sum_const, nsmul_eq_mul, card_erase_of_mem (mem_univ _),
    card_univ, Fintype.card_fin, Nat.cast_sub hn, Nat.cast_one] at he
  simp [ha] at he
  exact (eq_of_sub_eq_zero (by simpa [sub_eq_add_neg] using he)).symm

/-! ## The two parts of the commutator -/

/-- Sign at a Fourier basis label, encoded by its parity bit -/
def sign (b : Bool) : ℂ := if b then -1 else 1

/-- Arbitrary signs are allowed, including constant ones -/
def opposite (y : Fin N) (σ : Fin N → Bool) : Finset (Fin N) :=
  univ.filter fun i => σ i ≠ σ y

@[local simp] private lemma mem_opposite (σ : Fin N → Bool) (i : Fin N) :
    i ∈ opposite y σ ↔ σ i ≠ σ y := by simp [opposite]

@[local simp] private lemma self_not_mem (σ : Fin N → Bool) : y ∉ opposite y σ := by simp

/-- The diagonal sign operator Z -/
def diagonal (σ : Fin N → Bool) : Cell N →L[ℂ] Cell N :=
  LinearMap.toContinuousLinearMap {
    toFun := fun x => toLp 2 fun i => sign (σ i) * x i
    map_add' := by intros; apply PiLp.ext; intro; simp [mul_add]
    map_smul' := by intros; apply PiLp.ext; intro; simp [mul_left_comm]
  }

@[local simp] private lemma diagonal_apply (σ : Fin N → Bool) (x : Cell N) (i : Fin N) :
    diagonal σ x i = sign (σ i) * x i := rfl

/-- Conjugate difference V Z V* − Z, where the inverse is the unitary adjoint -/
def change (V : Gate N) (σ : Fin N → Bool) : Cell N →L[ℂ] Cell N :=
  V.toContinuousLinearEquiv.toContinuousLinearMap.comp
    ((diagonal σ).comp V.symm.toContinuousLinearEquiv.toContinuousLinearMap) - diagonal σ

private lemma change_apply (V : Gate N) (σ : Fin N → Bool) (x : Cell N) (j : Fin N) :
    change V σ (V x) j = ∑ i, (sign (σ i) - sign (σ j)) * x i * V (e i) j := by
  change (V (diagonal σ (V.symm (V x))) - diagonal σ (V x)) j = _
  rw [V.symm_apply_apply, PiLp.sub_apply, diagonal_apply, expand (diagonal σ x)]
  have hx : V x j = ∑ i, x i * V (e i) j := by
    conv_lhs => rw [expand x]
    simp [sum_apply]
  rw [hx]
  simp only [map_sum, map_smul, sum_apply, PiLp.smul_apply, smul_eq_mul, diagonal_apply,
    mul_sum, ← sum_sub_distrib, sub_mul, mul_assoc]

/-- Coefficients of one row indexed by the opposite set, restricted to its complement -/
def row (y : Fin N) (β : ℂ) (i : Fin N) : ℂ := if i = y then (r N : ℂ)⁻¹ else β

/-- Coefficients of one column on that complement -/
def col (y : Fin N) (β c : ℂ) (j : Fin N) : ℂ := if j = y then -c else β

variable {σ : Fin N → Bool}

private lemma opposite_sign {i : Fin N} (hi : i ∈ opposite y σ) : sign (σ i) = -sign (σ y) := by
  have hh := (mem_opposite _ _).mp hi
  revert hh
  cases σ i <;> cases σ y <;> simp [sign]

private lemma same_sign {i : Fin N} (hi : i ∈ (opposite y σ)ᶜ) : σ i = σ y := by
  simpa using hi

private lemma Columns.inside (H : Columns y V τ β c) (x : Cell N) {j : Fin N}
    (hj : j ∈ opposite y σ) :
    change V σ (V x) j = (2 * sign (σ y)) * ∑ i ∈ (opposite y σ)ᶜ, row y β i * x i := by
  rw [change_apply, ← sum_add_sum_compl (opposite y σ), mul_sum]
  have hs : (∑ i ∈ opposite y σ, (sign (σ i) - sign (σ j)) * x i * V (e i) j) = 0 := by
    exact sum_eq_zero fun i hi => by rw [opposite_sign hi, opposite_sign hj]; ring
  rw [hs, zero_add]
  refine sum_congr rfl fun i hi => ?_
  have hjy : j ≠ y := fun he => self_not_mem σ (he ▸ hj)
  have hji : j ≠ i := fun he => (mem_compl.mp hi) (he ▸ hj)
  have he : V (e i) j = row y β i := by
    by_cases hy : i = y
    · subst i
      simp [H.column, row]
    · simp [H.entry i hy, hjy, hji, row, hy]
  rw [he, same_sign hi, opposite_sign hj]
  ring

private lemma Columns.outside (H : Columns y V τ β c) (x : Cell N) {j : Fin N}
    (hj : j ∈ (opposite y σ)ᶜ) :
    change V σ (V x) j = (-2 * sign (σ y)) * col y β c j * ∑ i ∈ opposite y σ, x i := by
  rw [change_apply, ← sum_add_sum_compl (opposite y σ), mul_sum]
  have hs : (∑ i ∈ (opposite y σ)ᶜ, (sign (σ i) - sign (σ j)) * x i * V (e i) j) = 0 := by
    exact sum_eq_zero fun i hi => by rw [same_sign hi, same_sign hj]; ring
  rw [hs, add_zero]
  refine sum_congr rfl fun i hi => ?_
  have hiy : i ≠ y := fun he => self_not_mem σ (he ▸ hi)
  have hji : j ≠ i := fun he => (mem_compl.mp hj) (he.symm ▸ hi)
  have he : V (e i) j = col y β c j := by simp [H.entry i hiy, hji, col]
  rw [he, same_sign hj, opposite_sign hi]
  ring

/-- The inverse used in the norm calculation is the Hilbert space adjoint -/
theorem change_adjoint (V : Gate N) (σ : Fin N → Bool) :
    change V σ = V.toContinuousLinearEquiv.toContinuousLinearMap.comp
      ((diagonal σ).comp (ContinuousLinearMap.adjoint
        V.toContinuousLinearEquiv.toContinuousLinearMap)) - diagonal σ := by
  have he : V.symm.toContinuousLinearEquiv.toContinuousLinearMap =
      ContinuousLinearMap.adjoint V.toContinuousLinearEquiv.toContinuousLinearMap := by
    apply ContinuousLinearMap.ext
    intro x
    apply ext_inner_left ℂ
    intro z
    rw [ContinuousLinearMap.adjoint_inner_right]
    exact (V.inner_map_eq_flip z x).symm
  rw [change, he]

/-! ## Exact operator norm and equality input -/

/-- Squared length restricted to a set of coordinates -/
def energy (s : Finset (Fin N)) (f : Fin N → ℂ) : ℝ := ∑ i ∈ s, ‖f i‖ ^ 2

private lemma energy_nonneg (s : Finset (Fin N)) (f : Fin N → ℂ) : 0 ≤ energy s f :=
  sum_nonneg fun _ _ => sq_nonneg _

private lemma split_energy (s : Finset (Fin N)) (x : Cell N) :
    ‖x‖ ^ 2 = energy s x + energy sᶜ x := by
  rw [EuclideanSpace.norm_sq_eq]
  exact (sum_add_sum_compl _ _).symm

private lemma cauchy (s : Finset (Fin N)) (f g : Fin N → ℂ) :
    ‖∑ i ∈ s, f i * g i‖ ^ 2 ≤ energy s f * energy s g := by
  have he := norm_sum_le s (fun i => f i * g i)
  simp only [norm_mul] at he
  exact (pow_le_pow_left₀ (norm_nonneg _) he 2).trans
    (sum_mul_sq_le_sq_mul_sq s (fun i => ‖f i‖) (fun i => ‖g i‖))

private lemma cauchy_one (s : Finset (Fin N)) (x : Cell N) :
    ‖∑ i ∈ s, x i‖ ^ 2 ≤ (s.card : ℝ) * energy s x := by
  simpa [energy] using cauchy s (fun _ => 1) x

private lemma sign_norm (b : Bool) : ‖sign b‖ = 1 := by cases b <;> simp [sign]

private lemma Columns.col_energy (H : Columns y V τ β c) (h : 3 ≤ N) (s : Finset (Fin N)) :
    energy s (col y β c) = energy s (row y β) := by
  refine sum_congr rfl fun i _ => ?_
  by_cases hi : i = y
  · simp [row, col, hi, H.row_norm h, Real.norm_of_nonneg (r_pos h).le]
  · simp [row, col, hi]

private lemma Columns.exact_energy (H : Columns y V τ β c) (h : 3 ≤ N) (σ : Fin N → Bool)
    (x : Cell N) :
    ‖change V σ (V x)‖ ^ 2 =
      4 * ((opposite y σ).card : ℝ) * ‖∑ i ∈ (opposite y σ)ᶜ, row y β i * x i‖ ^ 2 +
      4 * energy (opposite y σ)ᶜ (row y β) * ‖∑ i ∈ opposite y σ, x i‖ ^ 2 := by
  let B := opposite y σ
  rw [split_energy B, ← H.col_energy h]
  congr 1
  · calc
      _ = ∑ _j ∈ B, 4 * ‖∑ i ∈ Bᶜ, row y β i * x i‖ ^ 2 := by
        refine sum_congr rfl fun j hj => ?_
        rw [H.inside x hj, norm_mul, norm_mul, sign_norm, Complex.norm_ofNat]
        ring
      _ = _ := by rw [sum_const, nsmul_eq_mul]; unfold B; ring
  · unfold energy
    rw [mul_sum, sum_mul]
    refine sum_congr rfl fun j hj => ?_
    rw [H.outside x hj, norm_mul, norm_mul, norm_mul, sign_norm, norm_neg,
      Complex.norm_ofNat]
    ring

/-- Squared norm before substituting the optimal entry -/
def cost (y : Fin N) (σ : Fin N → Bool) (β : ℂ) : ℝ :=
  4 * ((opposite y σ).card : ℝ) * energy (opposite y σ)ᶜ (row y β)

private lemma Columns.bound (H : Columns y V τ β c) (h : 3 ≤ N) (σ : Fin N → Bool) :
    ‖change V σ‖ ^ 2 ≤ cost y σ β := by
  let B := opposite y σ
  have hw := energy_nonneg Bᶜ (row y β)
  have hc : 0 ≤ cost y σ β := mul_nonneg (by positivity) hw
  suffices ‖change V σ‖ ≤ Real.sqrt (cost y σ β) by
    exact (pow_le_pow_left₀ (norm_nonneg _) this 2).trans_eq (Real.sq_sqrt hc)
  refine ContinuousLinearMap.opNorm_le_bound _ (Real.sqrt_nonneg _) fun z => ?_
  obtain ⟨x, rfl⟩ := V.surjective z
  rw [V.norm_map]
  apply (sq_le_sq₀ (norm_nonneg _) (by positivity)).mp
  rw [mul_pow, Real.sq_sqrt hc, H.exact_energy h, split_energy B]
  have h₁ := mul_le_mul_of_nonneg_left (cauchy Bᶜ (row y β) x)
    (show (0 : ℝ) ≤ 4 * B.card by positivity)
  have h₂ := mul_le_mul_of_nonneg_left (cauchy_one B x)
    (show 0 ≤ 4 * energy Bᶜ (row y β) by positivity)
  refine (add_le_add h₁ h₂).trans_eq ?_
  unfold cost B
  ring

/-- Unnormalized constant vector on the opposite signs -/
def indicator (s : Finset (Fin N)) : Cell N := toLp 2 fun i => if i ∈ s then 1 else 0

private lemma indicator_norm (s : Finset (Fin N)) : ‖indicator s‖ ^ 2 = (s.card : ℝ) := by
  rw [EuclideanSpace.norm_sq_eq]
  simp [indicator, apply_ite norm, ite_pow]

private lemma Columns.witness (H : Columns y V τ β c) (h : 3 ≤ N) (σ : Fin N → Bool) :
    ‖change V σ (V (indicator (opposite y σ)))‖ ^ 2 =
      cost y σ β * ‖V (indicator (opposite y σ))‖ ^ 2 := by
  let B := opposite y σ
  have hz : (∑ i ∈ Bᶜ, row y β i * indicator B i) = 0 := by
    exact sum_eq_zero fun i hi => by simp [indicator, mem_compl.mp hi]
  have he : (∑ i ∈ B, indicator B i) = (B.card : ℂ) := by
    calc
      _ = ∑ _i ∈ B, (1 : ℂ) := sum_congr rfl fun i hi => by simp [indicator, hi]
      _ = _ := by simp
  rw [H.exact_energy h, V.norm_map, indicator_norm, hz, he, norm_zero, Complex.norm_natCast]
  unfold cost B
  ring

/-- Exact operator norm for the whole symmetric family, including constant signs -/
theorem Columns.norm_formula (H : Columns y V τ β c) (h : 3 ≤ N) (σ : Fin N → Bool) :
    ‖change V σ‖ ^ 2 = cost y σ β := by
  refine le_antisymm (H.bound h σ) ?_
  by_cases hb : (opposite y σ).card = 0
  · simp [cost, hb]
  have hp : (0 : ℝ) < (opposite y σ).card := by exact_mod_cast Nat.pos_of_ne_zero hb
  have he := pow_le_pow_left₀ (norm_nonneg _)
    ((change V σ).le_opNorm (V (indicator (opposite y σ)))) 2
  rw [H.witness h, mul_pow, V.norm_map, indicator_norm] at he
  exact le_of_mul_le_mul_right he hp

/-! ## A real rotation independent of the signs -/

/-- Reflection in the bisector of the two real unit vectors -/
def bisector (y : Fin N) : Gate N :=
  (Submodule.span ℂ {e y + uniform N}).reflection

/-- Two line reflections give the real plane rotation -/
def rotation (y : Fin N) : Gate N :=
  (Submodule.span ℂ {e y}).reflection.trans (bisector y)

private lemma uniform_unit (h : 3 ≤ N) : ‖uniform N‖ ^ 2 = 1 := by
  have hr := r_pos h
  rw [EuclideanSpace.norm_sq_eq]
  simp only [uniform_apply, norm_inv, Complex.norm_of_nonneg hr.le, sum_const,
    card_univ, Fintype.card_fin, nsmul_eq_mul, ← r_sq, inv_pow]
  exact mul_inv_cancel₀ (by positivity)

private lemma bisector_apply (h : 3 ≤ N) (y : Fin N) (x : Cell N) :
    bisector y x =
      (inner ℂ (e y + uniform N) x / (1 + (r N : ℂ)⁻¹)) • (e y + uniform N) - x := by
  have hu : inner ℂ (uniform N) (uniform N) = 1 := by
    rw [inner_self_eq_norm_sq_to_K]
    change (‖uniform N‖ : ℂ) ^ 2 = 1
    rw [← Complex.ofReal_pow, uniform_unit h, Complex.ofReal_one]
  have hn : (RCLike.ofReal ‖e y + uniform N‖ : ℂ) ^ 2 = 2 * (1 + (r N : ℂ)⁻¹) := by
    rw [← inner_self_eq_norm_sq_to_K, inner_add_left, inner_add_right, inner_add_right, hu,
      inner_self_eq_norm_sq_to_K, norm_e]
    simp only [e, EuclideanSpace.inner_single_left, EuclideanSpace.inner_single_right,
      map_one, one_mul, uniform_apply, map_inv₀, Complex.conj_ofReal]
    ring
  rw [bisector, Submodule.reflection_singleton_apply, hn, two_smul, ← add_smul]
  congr 2
  rw [div_eq_mul_inv, mul_inv]
  ring

private lemma denom_ne (h : 3 ≤ N) : 1 + (r N : ℂ)⁻¹ ≠ 0 := by
  have := r_pos h
  exact_mod_cast (show 1 + (r N)⁻¹ ≠ 0 by positivity)

private lemma rotation_column (h : 3 ≤ N) (y : Fin N) : rotation y (e y) = uniform N := by
  rw [rotation, LinearIsometryEquiv.trans_apply,
    Submodule.reflection_mem_subspace_eq_self (Submodule.mem_span_singleton_self _),
    bisector_apply h, inner_add_left, inner_self_eq_norm_sq_to_K, norm_e]
  have he : inner ℂ (uniform N) (e y) = (r N : ℂ)⁻¹ := by
    simp [e, EuclideanSpace.inner_single_right]
  rw [he]
  push_cast
  rw [one_pow, div_self (denom_ne h), one_smul, add_sub_cancel_left]

private lemma rotation_other (h : 3 ≤ N) {i : Fin N} (hi : i ≠ y) :
    rotation y (e i) = e i - ((r N : ℂ) + 1)⁻¹ • (e y + uniform N) := by
  have hh : inner ℂ (e y) (e i) = 0 := by
    simp [e, EuclideanSpace.inner_single_left, EuclideanSpace.single_apply, hi.symm]
  have he : inner ℂ (uniform N) (e i) = (r N : ℂ)⁻¹ := by
    simp [e, EuclideanSpace.inner_single_right]
  have hr : (r N : ℂ) ≠ 0 := by exact_mod_cast (r_pos h).ne'
  have hp : (r N : ℂ) + 1 ≠ 0 := by
    have := r_pos h
    exact_mod_cast (show r N + 1 ≠ 0 by positivity)
  rw [rotation, LinearIsometryEquiv.trans_apply,
    Submodule.reflection_mem_subspace_orthogonalComplement_eq_neg
      (Submodule.mem_orthogonal_singleton_iff_inner_right.mpr hh), map_neg, bisector_apply h,
    inner_add_left, hh, zero_add, he, neg_sub]
  congr 2
  field_simp

/-- The real rotation has entries −1/K off the diagonal outside row and column y -/
theorem rotation_columns (h : 3 ≤ N) (y : Fin N) :
    Columns y (rotation y) 1 (-(K N : ℂ)⁻¹) (r N : ℂ)⁻¹ := by
  refine ⟨rotation_column h y, ?_⟩
  intro i hi j
  rw [rotation_other h hi, PiLp.sub_apply, PiLp.smul_apply, PiLp.add_apply, uniform_apply,
    smul_eq_mul, e_apply, e_apply, K]
  have hr : (r N : ℂ) ≠ 0 := by exact_mod_cast (r_pos h).ne'
  have hp : (r N : ℂ) + 1 ≠ 0 := by
    have := r_pos h
    exact_mod_cast (show r N + 1 ≠ 0 by positivity)
  push_cast
  by_cases hj : j = y
  · subst j
    rw [if_neg hi.symm, if_pos rfl, if_pos rfl]
    field_simp; ring
  · simp only [if_neg hj, zero_add, mul_inv, sub_eq_add_neg]
    ring

/-- The rotation fixes the perpendicular complement pointwise -/
theorem rotation_fixes (x : Cell N) (he : inner ℂ (e y) x = 0)
    (hu : inner ℂ (uniform N) x = 0) : rotation y x = x := by
  have hh : inner ℂ (e y + uniform N) x = 0 := by rw [inner_add_left, he, hu, add_zero]
  rw [rotation, LinearIsometryEquiv.trans_apply,
    Submodule.reflection_mem_subspace_orthogonalComplement_eq_neg
      (Submodule.mem_orthogonal_singleton_iff_inner_right.mpr he), map_neg, bisector,
    Submodule.reflection_mem_subspace_orthogonalComplement_eq_neg
      (Submodule.mem_orthogonal_singleton_iff_inner_right.mpr hh), neg_neg]

/-- Action away from the distinguished input, including the zero-sum subspace -/
lemma Columns.away (H : Columns y V τ β c) (x : Cell N) (hx : x y = 0) (j : Fin N) :
    V x j = τ * x j + col y β c j * ∑ i, x i := by
  have he (i : Fin N) : x i * V (e i) j =
      (if i = j then τ * x i else 0) + col y β c j * x i := by
    by_cases hi : i = y
    · subst i
      simp [hx]
    rw [H.entry i hi, col]
    by_cases hj : j = y
    · subst j
      simp [hi, mul_comm]
    by_cases hij : i = j
    · subst i
      simp [hj]
      ring
    · simp [hij, Ne.symm hij, hj, mul_comm]
  conv_lhs => rw [expand x]
  simp only [map_sum, map_smul, sum_apply, PiLp.smul_apply, smul_eq_mul, he,
    sum_add_distrib, ← mul_sum, sum_ite_eq', mem_univ, if_true]

/-- Unnormalized other axis, of length √(N−1) -/
def axis (y : Fin N) : Cell N := indicator (univ.erase y)

private lemma axis_apply (y j : Fin N) : axis y j = if j = y then 0 else 1 := by
  simp [axis, indicator]

private lemma Columns.on_axis (H : Columns y V τ β c) (h : 3 ≤ N) :
    V (axis y) = c • (axis y - ((N : ℂ) - 1) • e y) := by
  have hn : 1 ≤ N := by omega
  have hs : (∑ i, axis y i) = (N : ℂ) - 1 := by
    rw [← sum_erase_add _ _ (mem_univ y)]
    have he : (∑ i ∈ univ.erase y, axis y i) = ∑ _i ∈ univ.erase y, (1 : ℂ) :=
      sum_congr rfl fun i hi => by rw [axis_apply, if_neg (mem_erase.mp hi).1]
    rw [he, sum_const, nsmul_eq_mul, card_erase_of_mem (mem_univ _), card_univ,
      Fintype.card_fin, Nat.cast_sub hn, axis_apply, if_pos rfl]
    simp
  apply PiLp.ext
  intro j
  rw [H.away _ (by simp [axis_apply]), hs, PiLp.smul_apply, PiLp.sub_apply,
    PiLp.smul_apply, smul_eq_mul, smul_eq_mul, e_apply, axis_apply, col]
  by_cases hj : j = y
  · rw [if_pos hj, if_pos hj, if_pos hj]
    ring
  · simp [hj, H.relation h, mul_comm]

/-- Plane matrix on the basis e and the unnormalized constant vector on the other coordinates -/
theorem rotation_plane (h : 3 ≤ N) (y : Fin N) :
    ‖axis y‖ ^ 2 = (N : ℝ) - 1 ∧ inner ℂ (e y) (axis y) = 0 ∧
    rotation y (e y) = (r N : ℂ)⁻¹ • (e y + axis y) ∧
    rotation y (axis y) = (r N : ℂ)⁻¹ • (axis y - ((N : ℂ) - 1) • e y) := by
  refine ⟨?_, ?_, ?_, (rotation_columns h y).on_axis h⟩
  · have hn : 1 ≤ N := by omega
    rw [axis, indicator_norm, card_erase_of_mem (mem_univ _), card_univ,
      Fintype.card_fin, Nat.cast_sub hn, Nat.cast_one]
  · simp [e, EuclideanSpace.inner_single_left, axis_apply]
  · rw [rotation_column h]
    apply PiLp.ext
    intro j
    rw [PiLp.smul_apply, PiLp.add_apply, smul_eq_mul, e_apply, axis_apply, uniform_apply]
    split <;> simp

/-! ## Phase difference and minimization -/

private lemma complement_size (σ : Fin N → Bool) :
    (opposite y σ).card < N := by
  have hh : 0 < #(opposite y σ)ᶜ :=
    card_pos.mpr ⟨y, mem_compl.mpr (self_not_mem σ)⟩
  rw [card_compl, Fintype.card_fin] at hh
  omega

private lemma row_energy (y : Fin N) (σ : Fin N → Bool) (β : ℂ) :
    energy (opposite y σ)ᶜ (row y β) =
      (r N)⁻¹ ^ 2 + ((N : ℝ) - (opposite y σ).card - 1) * ‖β‖ ^ 2 := by
  let B := opposite y σ
  have hy : y ∈ Bᶜ := mem_compl.mpr (self_not_mem σ)
  have hc : 1 ≤ #Bᶜ := card_pos.mpr ⟨y, hy⟩
  have hB : B.card < N := complement_size σ
  have hs : (∑ i ∈ Bᶜ.erase y, ‖row y β i‖ ^ 2) =
      ∑ _i ∈ Bᶜ.erase y, ‖β‖ ^ 2 := by
    exact sum_congr rfl fun i hi => by rw [row, if_neg (mem_erase.mp hi).1]
  rw [energy, ← sum_erase_add _ _ hy, hs, sum_const, nsmul_eq_mul, card_erase_of_mem hy,
    Nat.cast_sub hc, card_compl, Fintype.card_fin, Nat.cast_sub hB.le, Nat.cast_one, add_comm]
  simp [row, B]

private lemma scaled_phase (a : ℝ) (c τ : ℂ) :
    ‖(a : ℂ) * c - τ‖ ^ 2 =
      a * ‖c - τ‖ ^ 2 + (a ^ 2 - a) * ‖c‖ ^ 2 + (1 - a) * ‖τ‖ ^ 2 := by
  simp only [Complex.sq_norm, Complex.normSq_apply, Complex.sub_re, Complex.sub_im,
    Complex.mul_re, Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im]
  ring

/-- Excess over the aligned phases, expressed as a nonnegative square -/
theorem Columns.phase_gap (H : Columns y V τ β c) (h : 3 ≤ N) :
    ‖β‖ ^ 2 = (K N)⁻¹ ^ 2 + ‖(r N : ℂ) * c - τ‖ ^ 2 / (r N * ((N : ℝ) - 1) ^ 2) := by
  have hr := r_pos h
  have hn : (1 : ℝ) < N := by exact_mod_cast (show 1 < N by omega)
  have hd : c - τ = ((N : ℂ) - 1) * β := by rw [H.relation h]; ring
  have hc : ‖(N : ℂ) - 1‖ = (N : ℝ) - 1 := by
    simpa using Complex.norm_of_nonneg (sub_nonneg.mpr hn.le)
  rw [scaled_phase, H.row_norm h, H.tau_norm h, hd, norm_mul, hc]
  have ht : r N * ((N : ℝ) - 1) ^ 2 * (K N)⁻¹ ^ 2 =
      -(r N ^ 2 - r N) * (r N)⁻¹ ^ 2 - (1 - r N) := by
    rw [← r_sq N, K]
    field_simp
    ring
  have hp : 0 < (N : ℝ) - 1 := sub_pos.mpr hn
  rw [← sub_eq_iff_eq_add', eq_div_iff (by positivity)]
  linear_combination -ht

/-- Requested minimum as a function of the size of the opposite set -/
def optimum (N m : ℕ) : ℝ :=
  4 * (m : ℝ) * (2 * K N - m) / K N ^ 2

private lemma aligned_cost (h : 3 ≤ N) (m : ℕ) :
    4 * (m : ℝ) * ((r N)⁻¹ ^ 2 + ((N : ℝ) - m - 1) * (K N)⁻¹ ^ 2) = optimum N m := by
  have := r_pos h
  rw [optimum, ← r_sq N, K]
  field_simp
  ring

/-- Squared norm penalty for phase mismatch -/
def penalty (N m : ℕ) (τ ζ : ℂ) : ℝ :=
  4 * (m : ℝ) * ((N : ℝ) - m - 1) * ‖ζ - τ‖ ^ 2 / (r N * ((N : ℝ) - 1) ^ 2)

/-- Exact cost in terms of the two phases for the full family -/
theorem Columns.exact (H : Columns y V τ β c) (h : 3 ≤ N) (σ : Fin N → Bool) :
    ‖change V σ‖ ^ 2 = optimum N (opposite y σ).card +
      penalty N (opposite y σ).card τ ((r N : ℂ) * c) := by
  rw [H.norm_formula h, cost, row_energy, H.phase_gap h, ← aligned_cost h, penalty]
  ring

private lemma penalty_nonneg (h : 3 ≤ N) {m : ℕ} (hm : m < N) (τ ζ : ℂ) :
    0 ≤ penalty N m τ ζ := by
  have := r_pos h
  have hm' : (m : ℝ) + 1 ≤ N := by exact_mod_cast hm
  have : 0 ≤ (N : ℝ) - m - 1 := by linarith
  unfold penalty
  positivity

private lemma penalty_zero (h : 3 ≤ N) {m : ℕ} (τ ζ : ℂ) :
    penalty N m τ ζ = 0 ↔ m = 0 ∨ m = N - 1 ∨ ζ = τ := by
  have hr := r_pos h
  have hN : 0 < (N : ℝ) - 1 := sub_pos.mpr (by exact_mod_cast (show 1 < N by omega))
  have hz : (N : ℝ) - m - 1 = 0 ↔ m = N - 1 := by
    rw [show m = N - 1 ↔ N = m + 1 by omega]
    rw [sub_eq_zero, sub_eq_iff_eq_add', ← Nat.cast_one (R := ℝ), ← Nat.cast_add,
      Nat.cast_inj]
  rw [penalty, div_eq_zero_iff, or_iff_left (by positivity)]
  simp [hz, sub_eq_zero, or_assoc]

private lemma Columns.equality (H : Columns y V τ β c) (h : 3 ≤ N) (σ : Fin N → Bool) :
    ‖change V σ‖ ^ 2 = optimum N (opposite y σ).card ↔
      (opposite y σ).card = 0 ∨ (opposite y σ).card = N - 1 ∨ (r N : ℂ) * c = τ := by
  rw [H.exact h, add_eq_left, penalty_zero h]

/-- The rotation commutes with every permutation fixing y and sends e to the uniform vector -/
theorem rotation_admissible (h : 3 ≤ N) (y : Fin N) : Admissible y (rotation y) :=
  (rotation_columns h y).admissible

/-- The same rotation works for all choices of signs -/
theorem rotation_norm (h : 3 ≤ N) (y : Fin N) (σ : Fin N → Bool) :
    ‖change (rotation y) σ‖ ^ 2 = optimum N (opposite y σ).card := by
  have hr : (r N : ℂ) ≠ 0 := by exact_mod_cast (r_pos h).ne'
  exact ((rotation_columns h y).equality h σ).mpr (.inr (.inr (mul_inv_cancel₀ hr)))

/-- The restricted minimum of the squared operator norm -/
theorem minimum (h : 3 ≤ N) (y : Fin N) (σ : Fin N → Bool) :
    IsLeast {a : ℝ | ∃ V : Gate N, Admissible y V ∧ ‖change V σ‖ ^ 2 = a}
      (optimum N (opposite y σ).card) := by
  refine ⟨⟨rotation y, rotation_admissible h y, rotation_norm h y σ⟩, ?_⟩
  rintro _ ⟨V, H, rfl⟩
  obtain ⟨τ, β, c, HC⟩ := H.columns h
  rw [HC.exact h]
  exact le_add_of_nonneg_right (penalty_nonneg h (complement_size σ) _ _)

/-- Normalized equality input, using the distinguished vector when the difference vanishes -/
def witness (V : Gate N) (y : Fin N) (s : Finset (Fin N)) : Cell N :=
  if s.card = 0 then e y else (Real.sqrt s.card : ℂ)⁻¹ • V (indicator s)

/-- For every sign pattern the normalized input attains the operator norm -/
theorem Admissible.attained (H : Admissible y V) (h : 3 ≤ N) (σ : Fin N → Bool) :
    ‖witness V y (opposite y σ)‖ = 1 ∧
    ‖change V σ (witness V y (opposite y σ))‖ ^ 2 = ‖change V σ‖ ^ 2 := by
  obtain ⟨τ, β, c, HC⟩ := H.columns h
  let B := opposite y σ
  by_cases hm : B.card = 0
  · have hz : ‖change V σ‖ ^ 2 = 0 := by rw [HC.norm_formula h, cost, hm]; simp
    rw [witness, if_pos hm, norm_e, hz]
    refine ⟨rfl, le_antisymm ?_ (sq_nonneg _)⟩
    have he := pow_le_pow_left₀ (norm_nonneg _) ((change V σ).le_opNorm (e y)) 2
    rwa [norm_e, mul_one, hz] at he
  have hb : 0 < (B.card : ℝ) := by exact_mod_cast Nat.pos_of_ne_zero hm
  have hn : ‖indicator B‖ = Real.sqrt B.card :=
    (Real.sqrt_sq (norm_nonneg _)).symm.trans (congrArg _ (indicator_norm B))
  have hu : ‖witness V y B‖ = 1 := by
    rw [witness, if_neg hm, norm_smul, V.norm_map, hn, norm_inv,
      Complex.norm_of_nonneg (Real.sqrt_nonneg _), inv_mul_cancel₀ (by positivity)]
  refine ⟨hu, ?_⟩
  calc
    _ = cost y σ β * ‖witness V y B‖ ^ 2 := by
      rw [witness, if_neg hm, map_smul, norm_smul, mul_pow, HC.witness h, norm_smul, mul_pow]
      ring
    _ = _ := by rw [hu, one_pow, mul_one, HC.norm_formula h]

/-- Evaluation at the balanced sign count -/
theorem balanced (h : 3 ≤ N) (y : Fin N) (σ : Fin N → Bool)
    (hm : 2 * (opposite y σ).card = N) :
    ‖change (rotation y) σ‖ ^ 2 = 3 - (2 * r N + 3) / (r N + 1) ^ 2 := by
  have hr := r_pos h
  have hm' : 2 * ((opposite y σ).card : ℝ) = N := by exact_mod_cast hm
  have he : ((opposite y σ).card : ℝ) = r N ^ 2 / 2 := by rw [r_sq]; linarith
  rw [rotation_norm h, optimum, he, K]
  field_simp
  ring

/-- No sign change gives zero cost for the entire family -/
theorem Admissible.constant_sign (H : Admissible y V) (h : 3 ≤ N) (σ : Fin N → Bool)
    (hm : (opposite y σ).card = 0) : ‖change V σ‖ ^ 2 = 0 := by
  obtain ⟨_, _, _, HC⟩ := H.columns h
  rw [(HC.equality h σ).mpr (.inl hm), optimum, hm]
  simp

/-- A singleton complement makes every admissible unitary optimal -/
theorem Admissible.all_others (H : Admissible y V) (h : 3 ≤ N) (σ : Fin N → Bool)
    (hm : (opposite y σ).card = N - 1) : ‖change V σ‖ ^ 2 = 4 * ((N : ℝ) - 1) / N := by
  obtain ⟨τ, β, c, HC⟩ := H.columns h
  have hn : 1 ≤ N := by omega
  rw [HC.norm_formula h, cost, row_energy, hm, Nat.cast_sub hn, Nat.cast_one,
    show (N : ℝ) - (N - 1) - 1 = 0 by ring, zero_mul, add_zero, inv_pow, r_sq]
  ring

/-- Both phase actions and the exact norm hold for the same phases for every sign pattern -/
theorem Admissible.classification (H : Admissible y V) (h : 3 ≤ N) :
    ∃ τ ζ : ℂ, ‖τ‖ = 1 ∧ ‖ζ‖ = 1 ∧
      (∀ x : Cell N, x y = 0 → (∑ i, x i) = 0 → V x = τ • x) ∧
      V (axis y) = ζ • rotation y (axis y) ∧
      ∀ σ : Fin N → Bool,
        ‖change V σ‖ ^ 2 = optimum N (opposite y σ).card +
          penalty N (opposite y σ).card τ ζ ∧
        (‖change V σ‖ ^ 2 = optimum N (opposite y σ).card ↔
         (opposite y σ).card = 0 ∨ (opposite y σ).card = N - 1 ∨ ζ = τ) := by
  obtain ⟨τ, β, c, HC⟩ := H.columns h
  refine ⟨τ, (r N : ℂ) * c, HC.tau_norm h, ?_, ?_, ?_, fun σ =>
    ⟨HC.exact h σ, HC.equality h σ⟩⟩
  · rw [norm_mul, HC.row_norm h, Complex.norm_of_nonneg (r_pos h).le,
      mul_inv_cancel₀ (r_pos h).ne']
  · intro x hx hs
    apply PiLp.ext
    intro j
    rw [HC.away x hx, hs, mul_zero, add_zero, PiLp.smul_apply, smul_eq_mul]
  · have hr : (r N : ℂ) ≠ 0 := by exact_mod_cast (r_pos h).ne'
    rw [HC.on_axis h, (rotation_columns h y).on_axis h, smul_smul,
      mul_comm (r N : ℂ), mul_assoc, mul_inv_cancel₀ hr, mul_one]

/-- Equality off the two endpoints means a single common phase on all other columns -/
theorem Admissible.minimizer_iff (H : Admissible y V) (h : 3 ≤ N) (σ : Fin N → Bool) :
    ‖change V σ‖ ^ 2 = optimum N (opposite y σ).card ↔
      (opposite y σ).card = 0 ∨ (opposite y σ).card = N - 1 ∨
      ∃ t : ℂ, ‖t‖ = 1 ∧ ∀ i, i ≠ y → V (e i) = t • rotation y (e i) := by
  have R := rotation_columns h y
  have hr : (r N : ℂ) ≠ 0 := by exact_mod_cast (r_pos h).ne'
  obtain ⟨τ, β, c, HC⟩ := H.columns h
  constructor
  · intro he
    rcases (HC.equality h σ).mp he with h0 | h1 | ha
    · exact .inl h0
    · exact .inr (.inl h1)
    refine .inr (.inr ⟨τ, HC.tau_norm h, ?_⟩)
    have hc : c = τ * (r N : ℂ)⁻¹ := by rw [← ha, mul_comm _ c, mul_assoc,
      mul_inv_cancel₀ hr, mul_one]
    have hn : (N : ℂ) - 1 ≠ 0 := sub_ne_zero.mpr (by
      exact_mod_cast (show N ≠ 1 by omega))
    have hb : β = τ * (-(K N : ℂ)⁻¹) := by
      apply mul_left_cancel₀ hn
      have hrel := hc
      rw [HC.relation h, R.relation h] at hrel
      linear_combination hrel
    intro i hi
    apply PiLp.ext
    intro j
    rw [PiLp.smul_apply, smul_eq_mul, HC.entry i hi, R.entry i hi, hb, hc]
    simp [mul_ite, mul_add]
  · rintro (h0 | h1 | ⟨t, _, ht⟩)
    · exact (HC.equality h σ).mpr (.inl h0)
    · exact (HC.equality h σ).mpr (.inr (.inl h1))
    have HT : Columns y V t (t * (-(K N : ℂ)⁻¹)) (t * (r N : ℂ)⁻¹) := by
      refine ⟨H.column, ?_⟩
      intro i hi j
      rw [ht i hi, PiLp.smul_apply, smul_eq_mul, R.entry i hi]
      simp [mul_ite, mul_add]
    exact (HT.equality h σ).mpr (.inr (.inr (by
      rw [mul_left_comm, mul_inv_cancel₀ hr, mul_one])))

end XorRotation
end

#print axioms XorRotation.minimum
#print axioms XorRotation.change_adjoint
#print axioms XorRotation.rotation_columns
#print axioms XorRotation.rotation_admissible
#print axioms XorRotation.rotation_plane
#print axioms XorRotation.rotation_fixes
#print axioms XorRotation.rotation_norm
#print axioms XorRotation.Admissible.attained
#print axioms XorRotation.Admissible.classification
#print axioms XorRotation.Admissible.minimizer_iff
#print axioms XorRotation.balanced
#print axioms XorRotation.Admissible.constant_sign
#print axioms XorRotation.Admissible.all_others
