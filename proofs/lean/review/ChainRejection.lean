import Mathlib

/-!
# Finite WOTS chain rejection bound (shrincs.review TASK-030543)

Register model: d tables T i : Fin N → Fin N, a finite spectator register S, and d
label registers k i : Fin N.  The chain is x 0 = x0, x (i+1) = T i (x i).
The input is ψ ⊗ (uniform labels): amplitude ψ T s * c on the basis state (T, s, k).
The terminal condition says that inside every group obtained by freeing the cell
T (d-1) (x (d-1)) the amplitude at y is the mean of the group.
A is any linear contraction (into any complex inner product space) that kills every basis
vector with x d ≠ y and k i ≠ x i for all i < d.  Nothing is assumed about A† A.

Main results:
* ChainRejection.chain_bound:
  ‖A v‖² ≤ (1 - (1 - 1/N)^(d+1)) ‖v‖² ≤ (d+1)/N ‖v‖².
* ChainRejection.chain_bound_sharp: constant amplitudes and the coordinate projection onto the
  non-rejecting states attain equality in the first inequality, with ‖v‖ ≠ 0.
* ChainRejection.coeff_optimal: no smaller coefficient works for the whole class.
-/

open Finset

namespace ChainRejection

noncomputable section

set_option linter.unusedSectionVars false

variable {N d : ℕ} {S : Type*} [Fintype S] [DecidableEq S]

/-- The d tables. -/
abbrev Tab (N d : ℕ) := Fin d → Fin N → Fin N
/-- The d hidden labels. -/
abbrev Lab (N d : ℕ) := Fin d → Fin N
/-- Computational basis index: tables, spectator, labels. -/
abbrev Idx (N d : ℕ) (S : Type*) := Tab N d × S × Lab N d

/-- Chain values: path x0 T i = x_i. -/
def path (x0 : Fin N) (T : Tab N d) : ℕ → Fin N
  | 0 => x0
  | i + 1 => if h : i < d then T ⟨i, h⟩ (path x0 T i) else path x0 T i

/-- Overwrite the cell T j a with t. -/
def setCell (T : Tab N d) (j : Fin d) (a t : Fin N) : Tab N d :=
  Function.update T j (Function.update (T j) a t)

/-- Index of the last table. -/
def last (hd : 0 < d) : Fin d := ⟨d - 1, by omega⟩

/-- Basis states that every admissible A must kill. -/
def Rej (x0 y : Fin N) (b : Idx N d S) : Prop :=
  path x0 b.1 d ≠ y ∧ ∀ i : Fin d, b.2.2 i ≠ path x0 b.1 i

instance (x0 y : Fin N) : DecidablePred (Rej (N := N) (d := d) (S := S) x0 y) := by
  intro b; unfold Rej; infer_instance

/-- The input ψ ⊗ uniform labels, with uniform label amplitude c
(c = N^(-d/2) for normalized label states). -/
def input (ψ : Tab N d → S → ℂ) (c : ℂ) : Idx N d S → ℂ := fun b => ψ b.1 b.2.1 * c

/-- Squared Euclidean (ℓ²) norm of a finite amplitude vector. -/
def nsq {ι : Type*} [Fintype ι] (w : ι → ℂ) : ℝ := ∑ i, ‖w i‖ ^ 2

/-- Terminal condition: in each group (spectator and all cells fixed except the terminal cell
T (d-1) (x (d-1)), whose address depends only on earlier tables) the amplitudes z_t
satisfy ∑ t, z t = N * z y. -/
def Terminal (x0 y : Fin N) (hd : 0 < d) (ψ : Tab N d → S → ℂ) : Prop :=
  ∀ (T : Tab N d) (s : S),
    ∑ t : Fin N, ψ (setCell T (last hd) (path x0 T (d - 1)) t) s
      = (N : ℂ) * ψ (setCell T (last hd) (path x0 T (d - 1)) y) s

/-- Admissible acceptance maps: linear contractions killing every rejecting basis vector. -/
structure Admissible {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    (x0 y : Fin N) (A : (Idx N d S → ℂ) →ₗ[ℂ] E) : Prop where
  contraction : ∀ w, ‖A w‖ ^ 2 ≤ nsq w
  kills : ∀ b, Rej x0 y b → A (Pi.single b 1) = 0

/-! ### The chain -/

lemma path_congr (x0 : Fin N) {T T' : Tab N d} (m : ℕ)
    (h : ∀ j : Fin d, j.val < m → T' j = T j) :
    ∀ i ≤ m, path x0 T' i = path x0 T i := by
  intro i
  induction i with
  | zero => intro _; rfl
  | succ i ih =>
    intro hi
    simp only [path]
    split_ifs with h'
    · rw [ih (by omega), h ⟨i, h'⟩ (by simp; omega)]
    · exact ih (by omega)

lemma setCell_ne (T : Tab N d) {j k : Fin d} (hk : k ≠ j) (a t : Fin N) :
    setCell T j a t k = T k := by
  simp [setCell, Function.update_of_ne hk]

lemma path_setCell_lt (hd : 0 < d) (x0 : Fin N) (T : Tab N d) (a t : Fin N) :
    ∀ i ≤ d - 1, path x0 (setCell T (last hd) a t) i = path x0 T i := by
  refine path_congr x0 (d - 1) (fun j hj => setCell_ne T ?_ a t)
  intro h; rw [h] at hj; simp [last] at hj

lemma path_top (hd : 0 < d) (x0 : Fin N) (T : Tab N d) :
    path x0 T d = T (last hd) (path x0 T (d - 1)) := by
  obtain ⟨m, rfl⟩ : ∃ m, d = m + 1 := ⟨d - 1, by omega⟩
  simp [path, last]

lemma path_setCell_top (hd : 0 < d) (x0 : Fin N) (T : Tab N d) (t : Fin N) :
    path x0 (setCell T (last hd) (path x0 T (d - 1)) t) d = t := by
  rw [path_top hd, path_setCell_lt hd x0 T _ t (d - 1) le_rfl]
  simp [setCell]

/-! ### Double counting over terminal groups -/

/-- (T, t) ↦ (T with terminal cell set to t, old terminal value); an involution. -/
def swapTop (hd : 0 < d) (x0 : Fin N) (p : Tab N d × Fin N) : Tab N d × Fin N :=
  (setCell p.1 (last hd) (path x0 p.1 (d - 1)) p.2, p.1 (last hd) (path x0 p.1 (d - 1)))

lemma swapTop_involutive (hd : 0 < d) (x0 : Fin N) : Function.Involutive (swapTop hd x0) := by
  rintro ⟨T, t⟩
  have ha : path x0 (setCell T (last hd) (path x0 T (d - 1)) t) (d - 1) = path x0 T (d - 1) :=
    path_setCell_lt hd x0 T _ t (d - 1) le_rfl
  simp only [swapTop, ha]
  refine Prod.ext ?_ ?_
  · simp [setCell]
  · simp [setCell]

lemma sum_setCell (hd : 0 < d) (x0 : Fin N) (f : Tab N d → ℝ) :
    ∑ T, ∑ t : Fin N, f (setCell T (last hd) (path x0 T (d - 1)) t) = N * ∑ T, f T := by
  calc ∑ T, ∑ t : Fin N, f (setCell T (last hd) (path x0 T (d - 1)) t)
        = ∑ p : Tab N d × Fin N, f (swapTop hd x0 p).1 := by
          rw [Fintype.sum_prod_type]; rfl
    _ = ∑ p : Tab N d × Fin N, f p.1 :=
          Equiv.sum_comp ((swapTop_involutive hd x0).toPerm _) (fun p => f p.1)
    _ = N * ∑ T, f T := by
          rw [Fintype.sum_prod_type]; simp [Finset.mul_sum]

/-- The terminal-group inequality, derived from the terminal condition by Cauchy–Schwarz:
the weight on x_d = y is at most a 1/N fraction. -/
lemma top_weight (hN : 0 < N) (hd : 0 < d) (x0 y : Fin N) (ψ : Tab N d → S → ℂ)
    (hψ : Terminal x0 y hd ψ) (s : S) :
    (N : ℝ) * ∑ T, (if path x0 T d = y then ‖ψ T s‖ ^ 2 else 0) ≤ ∑ T, ‖ψ T s‖ ^ 2 := by
  have hN' : (0 : ℝ) < N := by exact_mod_cast hN
  have hcs : ∀ T : Tab N d,
      (N : ℝ) * ‖ψ (setCell T (last hd) (path x0 T (d - 1)) y) s‖ ^ 2
        ≤ ∑ t, ‖ψ (setCell T (last hd) (path x0 T (d - 1)) t) s‖ ^ 2 := by
    intro T
    set a := ‖ψ (setCell T (last hd) (path x0 T (d - 1)) y) s‖ with ha
    set g : Fin N → ℝ := fun t => ‖ψ (setCell T (last hd) (path x0 T (d - 1)) t) s‖ with hg
    have h2 : (N : ℝ) * a ≤ ∑ t, g t := by
      have := norm_sum_le (univ : Finset (Fin N))
        (fun t => ψ (setCell T (last hd) (path x0 T (d - 1)) t) s)
      rw [hψ T s, norm_mul, Complex.norm_natCast] at this
      exact this
    have h3 : (∑ t, g t) ^ 2 ≤ (N : ℝ) * ∑ t, g t ^ 2 := by
      have := sq_sum_le_card_mul_sum_sq (s := (univ : Finset (Fin N))) (f := g)
      simpa using this
    have h4 : ((N : ℝ) * a) ^ 2 ≤ (∑ t, g t) ^ 2 :=
      pow_le_pow_left₀ (by positivity) h2 2
    have h5 : (N : ℝ) * ((N : ℝ) * a ^ 2) ≤ (N : ℝ) * ∑ t, g t ^ 2 := by
      nlinarith [h3, h4]
    exact le_of_mul_le_mul_left h5 hN'
  have hG : ∑ T, ‖ψ (setCell T (last hd) (path x0 T (d - 1)) y) s‖ ^ 2
      = (N : ℝ) * ∑ T, (if path x0 T d = y then ‖ψ T s‖ ^ 2 else 0) := by
    rw [← sum_setCell hd x0]
    refine Finset.sum_congr rfl (fun T _ => ?_)
    simp [path_setCell_top hd]
  have hsum := Finset.sum_le_sum (fun T (_ : T ∈ univ) => hcs T)
  rw [← Finset.mul_sum, hG, sum_setCell hd x0 (fun T => ‖ψ T s‖ ^ 2)] at hsum
  exact le_of_mul_le_mul_left hsum hN'

/-! ### Norm decomposition from the registers -/

lemma card_miss (p : Fin d → Fin N) :
    (univ.filter fun k : Lab N d => ∀ i, k i ≠ p i).card = (N - 1) ^ d := by
  have : (univ.filter fun k : Lab N d => ∀ i, k i ≠ p i)
      = Fintype.piFinset (fun i => univ.erase (p i)) := by
    ext k; simp [Fintype.mem_piFinset]
  rw [this, Fintype.card_piFinset]
  simp [Finset.card_erase_of_mem]

lemma nsq_input (ψ : Tab N d → S → ℂ) (c : ℂ) :
    nsq (input ψ c) = ‖c‖ ^ 2 * (N : ℝ) ^ d * ∑ T, ∑ s, ‖ψ T s‖ ^ 2 := by
  simp only [nsq, input, Fintype.sum_prod_type, norm_mul, mul_pow, Finset.sum_const,
    Finset.card_univ, Fintype.card_pi, Fintype.card_fin, Finset.prod_const, nsmul_eq_mul,
    Finset.mul_sum]
  refine Finset.sum_congr rfl (fun T _ => Finset.sum_congr rfl (fun s _ => ?_))
  push_cast; ring

lemma rej_input (x0 y : Fin N) (ψ : Tab N d → S → ℂ) (c : ℂ) :
    ∑ b, (if Rej x0 y b then ‖input ψ c b‖ ^ 2 else 0)
      = ‖c‖ ^ 2 * (((N - 1 : ℕ) : ℝ)) ^ d *
        (∑ T, ∑ s, ‖ψ T s‖ ^ 2 - ∑ T, ∑ s, (if path x0 T d = y then ‖ψ T s‖ ^ 2 else 0)) := by
  rw [← Finset.sum_sub_distrib, Finset.mul_sum, Fintype.sum_prod_type]
  refine Finset.sum_congr rfl (fun T _ => ?_)
  rw [← Finset.sum_sub_distrib, Finset.mul_sum, Fintype.sum_prod_type]
  refine Finset.sum_congr rfl (fun s _ => ?_)
  by_cases hT : path x0 T d = y
  · simp [Rej, hT]
  · simp only [Rej, hT, ne_eq, not_false_eq_true, true_and, if_false, sub_zero]
    rw [← Finset.sum_filter]
    have hc : ∀ k : Lab N d, ‖input ψ c (T, s, k)‖ ^ 2 = ‖ψ T s‖ ^ 2 * ‖c‖ ^ 2 := fun k => by
      simp [input, mul_pow]
    simp only [hc, Finset.sum_const, nsmul_eq_mul]
    rw [show (univ.filter fun k : Lab N d => ∀ i, ¬ k i = path x0 T i)
        = (univ.filter fun k : Lab N d => ∀ i, k i ≠ path x0 T i) from rfl, card_miss]
    push_cast; ring

lemma split_sum {ι : Type*} [Fintype ι] (p : ι → Prop) [DecidablePred p] (f : ι → ℝ) :
    ∑ b, f b = ∑ b, (if p b then 0 else f b) + ∑ b, (if p b then f b else 0) := by
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl (fun b _ => ?_)
  split_ifs <;> simp

/-- Linearity: deleting the rejecting coordinates does not change A w, so the accepted
energy is at most the retained squared norm. -/
theorem accepted_le_retained {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    (x0 y : Fin N) (A : (Idx N d S → ℂ) →ₗ[ℂ] E) (hA : Admissible x0 y A)
    (w : Idx N d S → ℂ) :
    ‖A w‖ ^ 2 ≤ ∑ b, (if Rej x0 y b then 0 else ‖w b‖ ^ 2) := by
  set r : Idx N d S → ℂ := fun b => if Rej x0 y b then 0 else w b with hr
  have hAw : A w = A r := by
    have hsplit : w - r = ∑ b, Pi.single b (if Rej x0 y b then w b else 0) := by
      conv_lhs => rw [← Finset.univ_sum_single (w - r)]
      refine Finset.sum_congr rfl (fun b _ => ?_)
      by_cases hb : Rej x0 y b <;> simp [r, hb]
    have h0 : A (w - r) = 0 := by
      rw [hsplit, map_sum]
      refine Finset.sum_eq_zero (fun b _ => ?_)
      by_cases hb : Rej x0 y b
      · have : Pi.single b (w b) = w b • (Pi.single b (1 : ℂ) : Idx N d S → ℂ) := by
          ext j; by_cases h : j = b
          · subst h; simp
          · simp [h]
        simp only [hb, if_true, this, map_smul, hA.kills b hb, smul_zero]
      · simp [hb]
    rw [map_sub] at h0; exact sub_eq_zero.mp h0
  rw [hAw]
  refine (hA.contraction r).trans (le_of_eq ?_)
  simp only [nsq, r]
  refine Finset.sum_congr rfl (fun b _ => ?_)
  split_ifs <;> simp

/-! ### Main bound -/

theorem chain_bound (hN : 0 < N) (hd : 0 < d) (x0 y : Fin N) (ψ : Tab N d → S → ℂ) (c : ℂ)
    (hψ : Terminal x0 y hd ψ) {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    (A : (Idx N d S → ℂ) →ₗ[ℂ] E) (hA : Admissible x0 y A) :
    ‖A (input ψ c)‖ ^ 2 ≤ (1 - (1 - 1 / (N : ℝ)) ^ (d + 1)) * nsq (input ψ c) ∧
    (1 - (1 - 1 / (N : ℝ)) ^ (d + 1)) * nsq (input ψ c)
      ≤ ((d + 1 : ℝ) / N) * nsq (input ψ c) := by
  have hN' : (0 : ℝ) < N := by exact_mod_cast hN
  have hnsq0 : 0 ≤ nsq (input ψ c) := Finset.sum_nonneg (fun _ _ => by positivity)
  refine ⟨?_, ?_⟩
  · have h1 := accepted_le_retained x0 y A hA (input ψ c)
    have h2 := split_sum (Rej x0 y) (fun b => ‖input ψ c b‖ ^ 2)
    rw [rej_input] at h2
    change nsq (input ψ c) = _ at h2
    have hkey : (N : ℝ) * ∑ T, ∑ s, (if path x0 T d = y then ‖ψ T s‖ ^ 2 else 0)
        ≤ ∑ T, ∑ s, ‖ψ T s‖ ^ 2 := by
      have := Finset.sum_le_sum
        (fun s (_ : s ∈ (univ : Finset S)) => top_weight hN hd x0 y ψ hψ s)
      rw [← Finset.mul_sum] at this
      rw [Finset.sum_comm, Finset.sum_comm (f := fun T s => ‖ψ T s‖ ^ 2)]
      exact this
    set P := ∑ T, ∑ s, ‖ψ T s‖ ^ 2 with hP
    set Q := ∑ T, ∑ s, (if path x0 T d = y then ‖ψ T s‖ ^ 2 else 0) with hQ
    have hM : (((N - 1 : ℕ) : ℝ)) = (N : ℝ) - 1 := by
      rw [Nat.cast_sub (by omega)]; simp
    have hn := nsq_input ψ c
    rw [hM] at h2
    have hq : (1 - 1 / (N : ℝ)) ^ (d + 1) * (N : ℝ) ^ d = ((N : ℝ) - 1) ^ d * (1 - 1 / N) := by
      rw [show (1 - 1 / (N : ℝ)) = ((N : ℝ) - 1) / N by field_simp, div_pow, pow_succ]
      field_simp
      ring
    have hc : 0 ≤ ‖c‖ ^ 2 * ((N : ℝ) - 1) ^ d := by
      have : (0 : ℝ) ≤ (N : ℝ) - 1 := by
        have : (1 : ℝ) ≤ N := by exact_mod_cast hN
        linarith
      positivity
    have hgap : 0 ≤ ‖c‖ ^ 2 * ((N : ℝ) - 1) ^ d * (P / N - Q) := by
      apply mul_nonneg hc
      rw [sub_nonneg, le_div_iff₀ hN']; linarith
    have e1 : (1 - 1 / (N : ℝ)) ^ (d + 1) * nsq (input ψ c)
        = ‖c‖ ^ 2 * ((N : ℝ) - 1) ^ d * (1 - 1 / N) * P := by
      rw [hn]; linear_combination (‖c‖ ^ 2 * P) * hq
    have e2 : ‖c‖ ^ 2 * ((N : ℝ) - 1) ^ d * (1 - 1 / N) * P
        = ‖c‖ ^ 2 * ((N : ℝ) - 1) ^ d * (P - P / N) := by ring
    have : ∑ b, (if Rej x0 y b then (0 : ℝ) else ‖input ψ c b‖ ^ 2)
        = (1 - (1 - 1 / (N : ℝ)) ^ (d + 1)) * nsq (input ψ c)
          - ‖c‖ ^ 2 * ((N : ℝ) - 1) ^ d * (P / N - Q) := by
      linear_combination -h2 + e1 + e2
    linarith
  · apply mul_le_mul_of_nonneg_right _ hnsq0
    have hle : 1 / (N : ℝ) ≤ 1 := by
      rw [div_le_one hN']; exact_mod_cast hN
    have hb := one_add_mul_le_pow (a := -(1 / (N : ℝ))) (by linarith) (d + 1)
    have : (1 : ℝ) + -(1 / (N : ℝ)) = 1 - 1 / N := by ring
    rw [this] at hb
    have e : ((d + 1 : ℕ) : ℝ) = (d : ℝ) + 1 := by push_cast; ring
    rw [e] at hb
    have : ((d : ℝ) + 1) / N = ((d : ℝ) + 1) * (1 / N) := by ring
    rw [this]; linarith

/-! ### Sharpness -/

/-- Coordinate projection onto the non-rejecting basis states, into ℓ². -/
def proj (x0 y : Fin N) : (Idx N d S → ℂ) →ₗ[ℂ] EuclideanSpace ℂ (Idx N d S) where
  toFun w := WithLp.toLp 2 (fun b => if Rej x0 y b then 0 else w b)
  map_add' u v := by
    ext b; simp only [PiLp.toLp_apply, PiLp.add_apply, Pi.add_apply]; split_ifs <;> simp
  map_smul' a u := by
    ext b; simp only [PiLp.toLp_apply, PiLp.smul_apply, Pi.smul_apply, RingHom.id_apply]
    split_ifs <;> simp

lemma norm_proj (x0 y : Fin N) (w : Idx N d S → ℂ) :
    ‖proj (S := S) x0 y w‖ ^ 2 = ∑ b, (if Rej x0 y b then 0 else ‖w b‖ ^ 2) := by
  rw [EuclideanSpace.norm_eq, Real.sq_sqrt (Finset.sum_nonneg (fun _ _ => by positivity))]
  refine Finset.sum_congr rfl (fun b _ => ?_)
  simp only [proj, LinearMap.coe_mk, AddHom.coe_mk, PiLp.toLp_apply]
  split_ifs <;> simp

lemma proj_admissible (x0 y : Fin N) : Admissible (S := S) x0 y (proj (S := S) (d := d) x0 y) where
  contraction w := by
    rw [norm_proj]
    refine Finset.sum_le_sum (fun b _ => ?_)
    split_ifs
    · positivity
    · exact le_rfl
  kills b hb := by
    ext j
    simp only [proj, LinearMap.coe_mk, AddHom.coe_mk, PiLp.toLp_apply, PiLp.zero_apply]
    by_cases h : j = b
    · subst h; simp [hb]
    · simp [h]

lemma count_top (hd : 0 < d) (x0 y : Fin N) :
    (N : ℝ) * ∑ T : Tab N d, (if path x0 T d = y then (1 : ℝ) else 0)
      = Fintype.card (Tab N d) := by
  rw [← sum_setCell hd x0]
  simp [path_setCell_top hd]

theorem chain_bound_sharp (hN : 0 < N) (hd : 0 < d) (x0 y : Fin N) [Nonempty S] :
    Terminal x0 y hd (fun (_ : Tab N d) (_ : S) => (1 : ℂ)) ∧
    Admissible (S := S) x0 y (proj (S := S) (d := d) x0 y) ∧
    nsq (input (fun (_ : Tab N d) (_ : S) => (1 : ℂ)) 1) ≠ 0 ∧
    ‖proj x0 y (input (fun (_ : Tab N d) (_ : S) => (1 : ℂ)) 1)‖ ^ 2
      = (1 - (1 - 1 / (N : ℝ)) ^ (d + 1)) *
          nsq (input (fun (_ : Tab N d) (_ : S) => (1 : ℂ)) 1) := by
  have hN' : (0 : ℝ) < N := by exact_mod_cast hN
  set ψ : Tab N d → S → ℂ := fun _ _ => 1 with hψdef
  have hcardT : (0 : ℝ) < Fintype.card (Tab N d) := by
    have : 0 < Fintype.card (Tab N d) := by
      haveI : Nonempty (Fin N) := ⟨⟨0, hN⟩⟩
      exact Fintype.card_pos
    exact_mod_cast this
  have hcardS : (0 : ℝ) < Fintype.card S := by exact_mod_cast Fintype.card_pos
  have hn := nsq_input ψ 1
  have hP : ∑ T : Tab N d, ∑ s : S, ‖ψ T s‖ ^ 2
      = (Fintype.card (Tab N d) : ℝ) * Fintype.card S := by
    simp [ψ, Finset.sum_const, Finset.card_univ]
  have hQ : (N : ℝ) * ∑ T : Tab N d, ∑ s : S, (if path x0 T d = y then ‖ψ T s‖ ^ 2 else 0)
      = (Fintype.card (Tab N d) : ℝ) * Fintype.card S := by
    have : ∀ T : Tab N d, ∑ s : S, (if path x0 T d = y then ‖ψ T s‖ ^ 2 else 0)
        = (Fintype.card S : ℝ) * (if path x0 T d = y then (1 : ℝ) else 0) := by
      intro T; split_ifs <;> simp [ψ, Finset.card_univ]
    simp only [this, ← Finset.mul_sum]
    rw [mul_left_comm, count_top hd x0 y, mul_comm]
  refine ⟨?_, proj_admissible x0 y, ?_, ?_⟩
  · intro T s; simp [ψ]
  · rw [hn, hP, norm_one, one_pow, one_mul]
    exact (mul_pos (pow_pos hN' d) (mul_pos hcardT hcardS)).ne'
  · have h2 := split_sum (Rej x0 y) (fun b => ‖input ψ 1 b‖ ^ 2)
    rw [rej_input] at h2
    change nsq (input ψ 1) = _ at h2
    rw [norm_proj]
    have hM : (((N - 1 : ℕ) : ℝ)) = (N : ℝ) - 1 := by
      rw [Nat.cast_sub (by omega)]; simp
    rw [hM] at h2
    set P := ∑ T : Tab N d, ∑ s : S, ‖ψ T s‖ ^ 2
    set Q := ∑ T : Tab N d, ∑ s : S, (if path x0 T d = y then ‖ψ T s‖ ^ 2 else 0)
    have hQ' : Q = P / N := by
      rw [eq_div_iff hN'.ne', mul_comm, hQ, hP]
    have hq : (1 - 1 / (N : ℝ)) ^ (d + 1) * (N : ℝ) ^ d = ((N : ℝ) - 1) ^ d * (1 - 1 / N) := by
      rw [show (1 - 1 / (N : ℝ)) = ((N : ℝ) - 1) / N by field_simp, div_pow, pow_succ]
      field_simp
      ring
    rw [hQ'] at h2
    have e1 : (1 - 1 / (N : ℝ)) ^ (d + 1) * nsq (input ψ 1)
        = ‖(1 : ℂ)‖ ^ 2 * ((N : ℝ) - 1) ^ d * (1 - 1 / N) * P := by
      rw [hn]; linear_combination (‖(1 : ℂ)‖ ^ 2 * P) * hq
    have e2 : ‖(1 : ℂ)‖ ^ 2 * ((N : ℝ) - 1) ^ d * (1 - 1 / N) * P
        = ‖(1 : ℂ)‖ ^ 2 * ((N : ℝ) - 1) ^ d * (P - P / N) := by ring
    linear_combination -h2 + e1 + e2

/-- The first coefficient is optimal over the class (with ℓ² acceptance spaces). -/
theorem coeff_optimal (hN : 0 < N) (hd : 0 < d) (x0 y : Fin N) [Nonempty S] (κ : ℝ)
    (h : ∀ (ψ : Tab N d → S → ℂ) (c : ℂ), Terminal x0 y hd ψ →
      ∀ A : (Idx N d S → ℂ) →ₗ[ℂ] EuclideanSpace ℂ (Idx N d S), Admissible x0 y A →
        ‖A (input ψ c)‖ ^ 2 ≤ κ * nsq (input ψ c)) :
    1 - (1 - 1 / (N : ℝ)) ^ (d + 1) ≤ κ := by
  obtain ⟨hT, hA, hne, heq⟩ := chain_bound_sharp (S := S) hN hd x0 y
  have h1 := h _ 1 hT _ hA
  rw [heq] at h1
  have hpos : 0 < nsq (input (fun (_ : Tab N d) (_ : S) => (1 : ℂ)) 1) :=
    lt_of_le_of_ne (Finset.sum_nonneg (fun _ _ => by positivity)) (Ne.symm hne)
  exact le_of_mul_le_mul_right h1 hpos

/-- The statement at the task's sizes N = 2^n, n ≥ 1. -/
theorem chain_bound_pow2 (n : ℕ) (hd : 0 < d) (x0 y : Fin (2 ^ n))
    (ψ : Tab (2 ^ n) d → S → ℂ) (c : ℂ) (hψ : Terminal x0 y hd ψ)
    {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℂ E]
    (A : (Idx (2 ^ n) d S → ℂ) →ₗ[ℂ] E) (hA : Admissible x0 y A) :
    ‖A (input ψ c)‖ ^ 2 ≤ (1 - (1 - 1 / ((2 ^ n : ℕ) : ℝ)) ^ (d + 1)) * nsq (input ψ c) ∧
    (1 - (1 - 1 / ((2 ^ n : ℕ) : ℝ)) ^ (d + 1)) * nsq (input ψ c)
      ≤ ((d + 1 : ℝ) / ((2 ^ n : ℕ) : ℝ)) * nsq (input ψ c) :=
  chain_bound (by positivity) hd x0 y ψ c hψ A hA

end

end ChainRejection

#print axioms ChainRejection.chain_bound
#print axioms ChainRejection.chain_bound_sharp
#print axioms ChainRejection.coeff_optimal
#print axioms ChainRejection.chain_bound_pow2
#print axioms ChainRejection.accepted_le_retained
#print axioms ChainRejection.top_weight
