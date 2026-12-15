import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Algebra.Order.BigOperators.Expect
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp

/-! Uniform occupancy, conditional single-bin splitting, and basic coverage variables -/
open Finset
open scoped BigOperators
noncomputable section
namespace ForsReversal

lemma prod_le_prod_nn {ι : Type*} {s : Finset ι} {f g : ι → ℝ}
    (hf : ∀ i ∈ s, 0 ≤ f i) (hfg : ∀ i ∈ s, f i ≤ g i) :
    ∏ i ∈ s, f i ≤ ∏ i ∈ s, g i := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | @insert a s ha ih =>
    rw [prod_insert ha, prod_insert ha]
    have hfa : 0 ≤ f a := hf a (mem_insert_self a s)
    have hga : f a ≤ g a := hfg a (mem_insert_self a s)
    have hfs : ∀ i ∈ s, 0 ≤ f i := fun i hi => hf i (mem_insert_of_mem hi)
    have hfgs : ∀ i ∈ s, f i ≤ g i := fun i hi => hfg i (mem_insert_of_mem hi)
    exact mul_le_mul hga (ih hfs hfgs) (prod_nonneg hfs) (hfa.trans hga)

variable {I : Type} [Fintype I] [LinearOrder I] [Nonempty I] {n : ℕ}

/-- Draw positions assigned to one instance -/
def fiber {I : Type} [DecidableEq I] {n : ℕ} (a : Fin n → I) (i : I) : Finset (Fin n) :=
  univ.filter fun k => a k = i

/-- Occupancy of an instance -/
def load {I : Type} [DecidableEq I] {n : ℕ} (a : Fin n → I) (i : I) : ℕ :=
  (fiber a i).card

omit [Fintype I] [Nonempty I] in
lemma load_cons (x : I) (a : Fin n → I) (i : I) :
    load (Fin.cons x a : Fin (n + 1) → I) i = load a i + if x = i then 1 else 0 := by
  simp only [load, fiber, card_filter, Fin.sum_univ_succ, Fin.cons_zero, Fin.cons_succ]
  rw [add_comm]

omit [LinearOrder I] [Nonempty I] in
lemma split_draw (g : (Fin (n + 1) → I) → ℝ) :
    (𝔼 a, g a) = 𝔼 a : Fin n → I, 𝔼 x : I, g (Fin.cons x a) := by
  rw [expect_comm, ← expect_product' univ univ (fun x a => g (Fin.cons x a)),
    univ_product_univ]
  exact Fintype.expect_equiv (Fin.consEquiv (fun _ : Fin (n + 1) => I)) _ _ (fun _ => rfl)
    |>.symm

/-- The marginal transition integrates one uniform new draw -/
def step (i : I) (f : ℕ → ℝ) (m : ℕ) : ℝ :=
  𝔼 x : I, f (m + if x = i then 1 else 0)

omit [Nonempty I] in
lemma marginal (i : I) (f : ℕ → ℝ) :
    (𝔼 a : Fin (n + 1) → I, f (load a i)) = 𝔼 a : Fin n → I, step i f (load a i) := by
  rw [split_draw]
  simp only [load_cons, step]

lemma step_eq (i : I) (f : ℕ → ℝ) (m : ℕ) :
    step i f m = f m + (f (m + 1) - f m) / Fintype.card I := by
  have h (x : I) : f (m + if x = i then 1 else 0) =
      f m + if x = i then f (m + 1) - f m else 0 := by split <;> simp
  simp only [step, h, expect_add_distrib, Fintype.expect_const]
  rw [Fintype.expect_eq_sum_div_card]
  simp

lemma single_step (s : Finset I) (b d : I → ℝ)
    (hb : ∀ i, 0 ≤ b i) (hd : ∀ i, 0 ≤ d i) :
    (𝔼 x : I, ∏ i ∈ s, (b i + if x = i then d i else 0)) ≤
      ∏ i ∈ s, (b i + d i / Fintype.card I) := by
  have expand (x : I) : (∏ i ∈ s, (b i + if x = i then d i else 0)) =
      (∏ i ∈ s, b i) + ∑ i ∈ s, (if x = i then d i else 0) *
        (∏ j ∈ s with j < i, b j) * ∏ j ∈ s with i < j, b j := by
    rw [prod_add_ordered]
    congr 1
    apply sum_congr rfl
    intro i _
    by_cases h : x = i
    · subst x
      have he : (∏ j ∈ s with j < i, (b j + if i = j then d j else 0)) =
          ∏ j ∈ s with j < i, b j := by
        apply prod_congr rfl
        intro j hj
        simp [ne_of_gt (mem_filter.mp hj).2]
      rw [he]
    · simp [h]
  simp_rw [expand]
  rw [expect_add_distrib, Fintype.expect_const, expect_sum_comm, prod_add_ordered]
  apply add_le_add le_rfl
  apply sum_le_sum
  intro i _
  rw [← expect_mul, ← expect_mul, Fintype.expect_eq_sum_div_card]
  simp only [sum_ite_eq', mem_univ, ite_true]
  exact mul_le_mul_of_nonneg_right
    (mul_le_mul_of_nonneg_left
      (prod_le_prod_nn (fun j _ => hb j) (fun j _ =>
        le_add_of_nonneg_right (div_nonneg (hd j) (by positivity))))
      (div_nonneg (hd i) (by positivity))) (prod_nonneg fun j _ => hb j)

/-- Increasing nonnegative functions of separate loads have a product moment
bounded by the product of their individual moments -/
theorem comparison (n : ℕ) (s : Finset I) (f : I → ℕ → ℝ)
    (hp : ∀ i m, 0 ≤ f i m) (hm : ∀ i, Monotone (f i)) :
    (𝔼 a : Fin n → I, ∏ i ∈ s, f i (load a i)) ≤
      ∏ i ∈ s, 𝔼 a : Fin n → I, f i (load a i) := by
  induction n generalizing f with
  | zero => simp [load, fiber]
  | succ n ih =>
    simp_rw [marginal]
    rw [split_draw]
    refine le_trans ?_ (ih (fun i => step i (f i))
      (fun i m => expect_nonneg fun _ _ => hp _ _)
      (fun i _ _ h => expect_le_expect fun _ _ => hm i (Nat.add_le_add_right h _)))
    apply expect_le_expect
    intro a _
    simp only [load_cons, step_eq]
    have h (x i : I) : f i (load a i + if x = i then 1 else 0) =
        f i (load a i) + if x = i then f i (load a i + 1) - f i (load a i) else 0 := by
      split <;> simp
    simp_rw [h]
    exact single_step s _ _ (fun i => hp i _) (fun i => sub_nonneg.mpr (hm i (Nat.le_succ _)))

/-- Exact binomial moments of the occupancy law -/
theorem moment (i : I) (n j : ℕ) :
    (𝔼 a : Fin n → I, ((load a i).choose j : ℝ)) =
      (n.choose j : ℝ) / (Fintype.card I : ℝ) ^ j := by
  induction n generalizing j with
  | zero =>
    cases j <;> simp [load, fiber]
  | succ n ih =>
    cases j with
    | zero => simp
    | succ j =>
      rw [marginal i (fun t => (t.choose (j + 1) : ℝ))]
      have h (m : ℕ) : step i (fun t => (t.choose (j + 1) : ℝ)) m =
          m.choose (j + 1) + (m.choose j : ℝ) / Fintype.card I := by
        rw [step_eq, Nat.choose_succ_succ]
        push_cast
        ring
      simp_rw [h]
      rw [expect_add_distrib, ← expect_div, ih, ih, Nat.choose_succ_succ, pow_succ]
      push_cast
      ring

omit [Nonempty I] in
/-- Joint probability generating function of all loads -/
theorem occupancy_gen (n : ℕ) (z : I → ℝ) :
    (𝔼 a : Fin n → I, ∏ i, z i ^ load a i) = ((∑ i, z i) / Fintype.card I) ^ n := by
  have h (a : Fin n → I) : (∏ i, z i ^ load a i) = ∏ k, z (a k) := by
    rw [← prod_fiberwise univ a (fun k => z (a k))]
    apply prod_congr rfl
    intro i _
    unfold load fiber
    rw [← prod_const]
    apply prod_congr rfl
    intro k hk
    rw [(mem_filter.mp hk).2]
  simp_rw [h]
  have e := expect_pow univ z n
  rw [Fintype.piFinset_univ, Fintype.expect_eq_sum_div_card] at e
  exact e.symm

/-- Parameters for the R4 independent FORS model -/
irreducible_def p : ℕ := 2 ^ 40
irreducible_def L : ℕ := 2 ^ 45
irreducible_def T : ℕ := 8192
def D : ℝ := 2 ^ 47
abbrev Bin := Fin L
abbrev Assignment := Fin p → Bin
abbrev Row := Fin p → Fin T
abbrev Leaves := Fin 10 → Row

instance : NeZero L := ⟨by norm_num [L_def]⟩
instance : NeZero T := ⟨by norm_num [T_def]⟩

lemma D_pos : 0 < D := by norm_num [D]
lemma T_pos : (0 : ℝ) < T := by norm_num [T_def]
lemma L_pos : (0 : ℝ) < L := by norm_num [L_def]

/-- Joint occupancy law for the R4 parameters -/
theorem occupancy (n : ℕ) (z : Bin → ℝ) :
    (𝔼 a : Fin n → Bin, ∏ i, z i ^ load a i) = ((∑ i, z i) / L) ^ n := by
  simpa [Fintype.card_fin] using occupancy_gen (I := Bin) n z

/-- Upper bound for the marginal tail at a fixed threshold -/
def b (j : ℕ) : ℝ := 1 / (32 ^ j * j.factorial)

lemma b_nonneg (j : ℕ) : 0 ≤ b j := by unfold b; positivity

/-- Indicator of at least j draws in one instance -/
def hit (j m : ℕ) : ℝ := if j ≤ m then 1 else 0

lemma hit_nn (j m : ℕ) : 0 ≤ hit j m := by unfold hit; split <;> norm_num

lemma hit_mono (j : ℕ) : Monotone (hit j) := by
  intro x y h
  unfold hit
  split_ifs <;> norm_num
  omega

lemma moment_upper_gen {M : ℕ} [NeZero M] (n j : ℕ) (hM : 32 * n ≤ M) (i : Fin M) :
    (𝔼 a : Fin n → Fin M, ((load a i).choose j : ℝ)) ≤ b j := by
  rw [moment, Fintype.card_fin]
  refine (div_le_div_of_nonneg_right (Nat.choose_le_pow_div j n) (by positivity)).trans ?_
  have hM' : (32 : ℝ) * n ≤ M := by exact_mod_cast hM
  have hMp : (0 : ℝ) < M := Nat.cast_pos.mpr (NeZero.pos M)
  have hpow : (32 : ℝ) ^ j * (n : ℝ) ^ j ≤ (M : ℝ) ^ j := by
    rw [← mul_pow]
    exact pow_le_pow_left₀ (by positivity) hM' j
  unfold b
  rw [div_div, div_le_div_iff₀ (by positivity) (by positivity)]
  nlinarith [show (0 : ℝ) ≤ (j.factorial : ℝ) by positivity]

lemma marginal_tail_gen {M : ℕ} [NeZero M] (n j : ℕ) (hM : 32 * n ≤ M) (i : Fin M) :
    (𝔼 a : Fin n → Fin M, hit j (load a i)) ≤ b j := by
  refine le_trans (expect_le_expect ?_) (moment_upper_gen n j hM i)
  intro a _
  unfold hit
  split
  · rename_i h
    exact_mod_cast Nat.choose_pos h
  · positivity

lemma moment_upper (i : Bin) (j : ℕ) :
    (𝔼 a : Assignment, ((load a i).choose j : ℝ)) ≤ b j :=
  moment_upper_gen p j (by norm_num [p_def, L_def]) i

lemma marginal_tail (i : Bin) (j : ℕ) :
    (𝔼 a : Assignment, hit j (load a i)) ≤ b j :=
  marginal_tail_gen p j (by norm_num [p_def, L_def]) i

lemma pair_tail (i k : Bin) (hne : i ≠ k) (j : ℕ) :
    (𝔼 a : Assignment, hit j (load a i) * hit j (load a k)) ≤ (b j) ^ 2 := by
  have h := comparison p {i, k} (fun _ => hit j) (fun _ => hit_nn j) (fun _ => hit_mono j)
  simp only [prod_insert (notMem_singleton.mpr hne), prod_singleton] at h
  rw [sq]
  exact h.trans (mul_le_mul (marginal_tail i j) (marginal_tail k j)
    (expect_nonneg fun _ _ => hit_nn _ _) (b_nonneg _))

/-- Weight v(j) = j^10 / D -/
def v (j : ℕ) : ℝ := (j : ℝ) ^ 10 / D

lemma v_nonneg (j : ℕ) : 0 ≤ v j := div_nonneg (by positivity) D_pos.le

lemma v_mono : Monotone v := by
  intro i j h
  unfold v
  exact div_le_div_of_nonneg_right
    (pow_le_pow_left₀ (by positivity) (by exact_mod_cast h) _) D_pos.le

/-- Distinct leaf values in one coordinate of an instance -/
def distinct {I : Type} [DecidableEq I] {n : ℕ} (a : Fin n → I) (i : I) (r : Fin n → Fin T) : ℕ :=
  ((fiber a i).image r).card

/-- Mean number of occupied leaves in one coordinate after m draws -/
def mean (m : ℕ) : ℝ := T * (1 - (1 - 1 / (T : ℝ)) ^ m)

lemma mean_nonneg (m : ℕ) : 0 ≤ mean m := by
  unfold mean
  have h1 : (1 - 1 / (T : ℝ)) ^ m ≤ 1 :=
    pow_le_one₀ (by norm_num [T_def]) (by norm_num [T_def])
  have hT : (0 : ℝ) ≤ T := T_pos.le
  nlinarith

lemma mean_mono : Monotone mean := by
  intro m₁ m₂ h
  unfold mean
  have h1 : (1 - 1 / (T : ℝ)) ^ m₂ ≤ (1 - 1 / (T : ℝ)) ^ m₁ :=
    pow_le_pow_of_le_one (by norm_num [T_def]) (by norm_num [T_def]) h
  nlinarith [T_pos]

/-- Scaled coverage statistics for arbitrary (m, M) -/
def otherX {m M : ℕ} (b : Fin m → Fin M) (w : Fin 10 → Fin m → Fin T) : ℝ :=
  (∑ k : Fin M, ∏ r : Fin 10, (distinct b k (w r) : ℝ)) / D

def otherY {m M : ℕ} (b : Fin m → Fin M) : ℝ :=
  (∑ k : Fin M, mean (load b k) ^ 10) / D

def otherZ {m M : ℕ} (b : Fin m → Fin M) : ℝ :=
  (∑ k : Fin M, (min (load b k) T : ℝ) ^ 10) / D

/-- Scaled realized coverage X = sum_i prod_r D_ir / D -/
def X (a : Assignment) (w : Leaves) : ℝ := otherX a w

/-- Scaled conditional mean coverage Y = sum_i [T(1-(1-1/T)^M_i)]^10 / D -/
def Y (m : Bin → ℕ) : ℝ := (∑ i, mean (m i) ^ 10) / D

/-- Pointwise upper bound Z = sum_i min(M_i, T)^10 / D -/
def Z (m : Bin → ℕ) : ℝ := (∑ i, (min (m i) T : ℝ) ^ 10) / D

/-- Expectation of a product over a dependent Pi type -/
lemma prod_mean_dep {A : Type} [Fintype A] [DecidableEq A] {B : A → Type}
    [∀ i, Fintype (B i)] (f : (i : A) → B i → ℝ) :
    (𝔼 w : (i : A) → B i, ∏ i, f i (w i)) = ∏ i, 𝔼 b : B i, f i b := by
  simp only [Fintype.expect_eq_sum_div_card, Fintype.card_pi, prod_div_distrib,
    Fintype.prod_sum, Nat.cast_prod]

lemma prod_mean {A B : Type} [Fintype A] [Fintype B] [DecidableEq A] (f : A → B → ℝ) :
    (𝔼 w : A → B, ∏ i, f i (w i)) = ∏ i, 𝔼 b, f i b :=
  prod_mean_dep f

lemma one_coordinate {A B : Type} [Fintype A] [Fintype B] [DecidableEq A] [Nonempty B]
    (i : A) (f : B → ℝ) : (𝔼 w : A → B, f (w i)) = 𝔼 b, f b := by
  have h := prod_mean (fun j : A => fun b : B => if i = j then f b else 1)
  have h₁ (w : A → B) : (∏ j, if i = j then f (w j) else 1) = f (w i) := by
    rw [prod_ite_eq]; simp
  have h₂ (j : A) : (𝔼 b : B, if i = j then f b else 1) =
      if i = j then 𝔼 b, f b else 1 := by
    by_cases e : i = j <;> simp [e]
  simp_rw [h₁, h₂] at h
  simpa only [prod_ite_eq, mem_univ, ite_true] using h

lemma avoidance {n : ℕ} (s : Finset (Fin n)) (t : Fin T) :
    (𝔼 w : Fin n → Fin T, if t ∈ s.image w then (0 : ℝ) else 1) =
      (1 - 1 / (T : ℝ)) ^ s.card := by
  let avoid (k : Fin n) (val : Fin T) : ℝ :=
    if k ∈ s then (1 - if val = t then 1 else 0) else 1
  have h (w : Fin n → Fin T) : (if t ∈ s.image w then (0 : ℝ) else 1) = ∏ k, avoid k (w k) := by
    split
    · rename_i ht
      obtain ⟨k, hk, hkt⟩ := mem_image.mp ht
      exact (prod_eq_zero (mem_univ k) (by simp [avoid, hk, hkt])).symm
    · rename_i ht
      symm
      apply prod_eq_one
      intro k _
      by_cases hk : k ∈ s
      · have hn : w k ≠ t := fun e => ht (mem_image.mpr ⟨k, hk, e⟩)
        simp [avoid, hk, hn]
      · simp [avoid, hk]
  have e (k : Fin n) : (𝔼 val, avoid k val) = if k ∈ s then 1 - 1 / (T : ℝ) else 1 := by
    by_cases hk : k ∈ s
    · simp only [avoid, hk, ite_true, expect_sub_distrib, Fintype.expect_const]
      rw [Fintype.expect_eq_sum_div_card]
      simp
    · simp [avoid, hk]
  simp_rw [h, prod_mean, e]
  rw [← prod_filter, filter_mem_eq_inter, univ_inter, prod_const]

theorem distinct_mean_gen {I : Type} [DecidableEq I] {n : ℕ} (a : Fin n → I) (i : I) :
    (𝔼 w : Fin n → Fin T, (distinct a i w : ℝ)) = mean (load a i) := by
  have h (w : Fin n → Fin T) : (distinct a i w : ℝ) =
      ∑ t, (1 - if t ∈ (fiber a i).image w then (0 : ℝ) else 1) := by
    have eq (t : Fin T) : (1 - if t ∈ (fiber a i).image w then (0 : ℝ) else 1) =
        if t ∈ (fiber a i).image w then 1 else 0 := by split <;> simp
    simp only [eq, sum_boole, filter_mem_eq_inter, univ_inter, distinct]
  simp_rw [h, expect_sum_comm, expect_sub_distrib, Fintype.expect_const, avoidance]
  rw [sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul]
  rfl

theorem distinct_mean_fin (m : ℕ) :
    (𝔼 w : Fin m → Fin T, ((univ.image w).card : ℝ)) = mean m := by
  have h := distinct_mean_gen (I := Unit) (n := m) (fun _ => ()) ()
  have hf : fiber (fun _ : Fin m => ()) () = univ := by ext k; simp [fiber]
  simp only [distinct, load, hf, card_univ, Fintype.card_fin] at h
  exact h

theorem fixed_assignment (a : Assignment) : (𝔼 w, X a w) = Y (load a) := by
  unfold X otherX Y
  rw [← expect_div, expect_sum_comm]
  apply congrArg (fun z : ℝ => z / D)
  apply sum_congr rfl
  intro i _
  have hp := expect_pow univ (fun w : Row => (distinct a i w : ℝ)) 10
  rw [Fintype.piFinset_univ, distinct_mean_gen] at hp
  exact hp.symm

theorem conditional_mean (g : (Bin → ℕ) → ℝ) :
    (𝔼 a : Assignment, 𝔼 w : Leaves, g (load a) * X a w) =
      𝔼 a : Assignment, g (load a) * Y (load a) := by
  simp_rw [← mul_expect, fixed_assignment]

lemma distinct_le_min {I : Type} [DecidableEq I] {n : ℕ}
    (a : Fin n → I) (i : I) (r : Fin n → Fin T) :
    distinct a i r ≤ min (load a i) T := by
  apply le_min
  · exact card_image_le
  · calc ((fiber a i).image r).card ≤ (univ : Finset (Fin T)).card := card_le_card (subset_univ _)
      _ = T := by simp

lemma X_le_Z (a : Assignment) (w : Leaves) : X a w ≤ Z (load a) := by
  apply div_le_div_of_nonneg_right _ D_pos.le
  apply sum_le_sum
  intro i _
  have h (r : Fin 10) : (distinct a i (w r) : ℝ) ≤ (min (load a i) T : ℝ) := by
    exact_mod_cast distinct_le_min a i (w r)
  simpa only [prod_const, card_univ, Fintype.card_fin] using
    prod_le_prod_nn (s := (univ : Finset (Fin 10)))
      (fun r _ => Nat.cast_nonneg (α := ℝ) (distinct a i (w r)))
      (fun r _ => h r)

lemma Y_le_Z (a : Assignment) : Y (load a) ≤ Z (load a) := by
  rw [← fixed_assignment]
  exact expect_le univ_nonempty fun w _ => X_le_Z a w

/-- Envelope sum_i v(load a i) -/
def envelope (a : Assignment) : ℝ := ∑ i, v (load a i)

lemma Z_le_envelope (a : Assignment) : Z (load a) ≤ envelope a := by
  unfold Z envelope v
  simp_rw [div_eq_mul_inv, ← sum_mul]
  apply mul_le_mul_of_nonneg_right _ (inv_nonneg.mpr D_pos.le)
  apply sum_le_sum
  intro i _
  apply pow_le_pow_left₀ (by positivity)
  exact_mod_cast min_le_left (load a i) T

lemma X_le_envelope (a : Assignment) (w : Leaves) : X a w ≤ envelope a :=
  (X_le_Z a w).trans (Z_le_envelope a)

lemma Y_le_envelope (a : Assignment) : Y (load a) ≤ envelope a :=
  (Y_le_Z a).trans (Z_le_envelope a)

/-- Single-bin contributions -/
def binX {j : ℕ} (w : Fin 10 → Fin j → Fin T) : ℝ :=
  (∏ r : Fin 10, ((univ.image (w r)).card : ℝ)) / D

def binY (j : ℕ) : ℝ := mean j ^ 10 / D

def binZ (j : ℕ) : ℝ := (min j T : ℝ) ^ 10 / D

/-- Exact binomial mass P(load a i = j) for general (m, M) -/
def binomMassGen (m M j : ℕ) : ℝ :=
  (m.choose j : ℝ) * (M - 1 : ℝ) ^ (m - j) / (M : ℝ) ^ m

def binomMass (j : ℕ) : ℝ := binomMassGen p L j

lemma binomMass_eq (j : ℕ) (hj : j ≤ p) :
    binomMass j = (p.choose j : ℝ) * (1 / (L : ℝ)) ^ j * (1 - 1 / (L : ℝ)) ^ (p - j) := by
  unfold binomMass binomMassGen
  have hL : (L : ℝ) ≠ 0 := L_pos.ne'
  have h1 : (1 - 1 / (L : ℝ)) = (L - 1 : ℝ) / L := by field_simp
  have hLp : (L : ℝ) ^ p = (L : ℝ) ^ j * (L : ℝ) ^ (p - j) := by
    rw [← pow_add, Nat.add_sub_of_le hj]
  rw [h1, one_div, inv_pow, div_pow, hLp]
  field_simp

lemma binomMass_nonneg (j : ℕ) : 0 ≤ binomMass j := by
  unfold binomMass binomMassGen
  have hL : (1 : ℝ) ≤ L := by norm_num [L_def]
  have h1 : (0 : ℝ) ≤ (L : ℝ) - 1 := by linarith
  positivity

/-! General single-bin conditioning over abstract `(m, M)` (avoids unfolding concrete 2^40 / 2^45) -/

def eInGen {m : ℕ} (j : ℕ) (s : Finset (Fin m)) (hs : s.card = j) : {k : Fin m // k ∈ s} ≃ Fin j :=
  Fintype.equivFinOfCardEq (by simp [hs])

def eOutGen {m : ℕ} (j : ℕ) (s : Finset (Fin m)) (hs : s.card = j) :
    {k : Fin m // k ∉ s} ≃ Fin (m - j) :=
  Fintype.equivFinOfCardEq (by
    rw [Fintype.card_subtype_compl, Fintype.card_fin, Fintype.card_coe, hs])

def eBinGen {M : ℕ} (i : Fin M) : {k : Fin M // k ≠ i} ≃ Fin (M - 1) :=
  Fintype.equivFinOfCardEq (by
    rw [Fintype.card_subtype_compl, Fintype.card_fin]
    have h1 : Fintype.card {k : Fin M // k = i} = 1 := Fintype.card_unique
    omega)

def assignEquivGen {m M : ℕ} (i : Fin M) (j : ℕ) (s : Finset (Fin m)) (hs : s.card = j) :
    {a : Fin m → Fin M // fiber a i = s} ≃ (Fin (m - j) → Fin (M - 1)) where
  toFun a idx :=
    let k := (eOutGen j s hs).symm idx
    eBinGen i ⟨a.1 k.1, by
      intro hEq
      have hk : k.1 ∈ fiber a.1 i := mem_filter.mpr ⟨mem_univ _, hEq⟩
      rw [a.2] at hk
      exact k.2 hk⟩
  invFun b :=
    ⟨fun k => if hk : k ∈ s then i else ((eBinGen i).symm (b (eOutGen j s hs ⟨k, hk⟩))).1, by
      ext k
      simp only [fiber, mem_filter, mem_univ, true_and]
      by_cases hk : k ∈ s
      · simp [hk]
      · simp only [hk, dite_false, iff_false]
        exact ((eBinGen i).symm (b (eOutGen j s hs ⟨k, hk⟩))).2⟩
  left_inv a := by
    apply Subtype.ext
    funext k
    by_cases hk : k ∈ s
    · simp only [hk, dite_true]
      have : k ∈ fiber a.1 i := a.2.symm ▸ hk
      exact (mem_filter.mp this).2.symm
    · simp only [hk, dite_false, Equiv.symm_apply_apply]
  right_inv b := by
    funext idx
    have hk : ((eOutGen j s hs).symm idx).1 ∉ s := ((eOutGen j s hs).symm idx).2
    simp only [hk, dite_false, Subtype.coe_eta, Equiv.apply_symm_apply]

def leavesEquivGen {m : ℕ} (j : ℕ) (s : Finset (Fin m)) (hs : s.card = j) :
    (Fin 10 → Fin m → Fin T) ≃ (Fin 10 → Fin j → Fin T) × (Fin 10 → Fin (m - j) → Fin T) where
  toFun w := (fun r idx => w r ((eInGen j s hs).symm idx).1,
              fun r idx => w r ((eOutGen j s hs).symm idx).1)
  invFun pw r k :=
    if hk : k ∈ s then pw.1 r (eInGen j s hs ⟨k, hk⟩) else pw.2 r (eOutGen j s hs ⟨k, hk⟩)
  left_inv w := by
    funext r k
    by_cases hk : k ∈ s <;> simp [hk]
  right_inv pw := by
    apply Prod.ext
    · funext r idx
      have hm : ((eInGen j s hs).symm idx).1 ∈ s := ((eInGen j s hs).symm idx).2
      simp [hm]
    · funext r idx
      have hm : ((eOutGen j s hs).symm idx).1 ∉ s := ((eOutGen j s hs).symm idx).2
      simp [hm]

private lemma distinct_in_eq_gen {m M : ℕ} (i : Fin M) (j : ℕ) (s : Finset (Fin m)) (hs : s.card = j)
    (a : {a : Fin m → Fin M // fiber a i = s}) (w : Fin 10 → Fin m → Fin T) (r : Fin 10) :
    distinct a.1 i (w r) = (univ.image ((leavesEquivGen j s hs w).1 r)).card := by
  unfold distinct
  rw [a.2]
  congr 1
  ext t
  simp only [mem_image, mem_univ, true_and, leavesEquivGen, Equiv.coe_fn_mk]
  constructor
  · rintro ⟨k, hk, rfl⟩
    exact ⟨eInGen j s hs ⟨k, hk⟩, by simp⟩
  · rintro ⟨idx, rfl⟩
    exact ⟨((eInGen j s hs).symm idx).1, ((eInGen j s hs).symm idx).2, rfl⟩

private lemma fiber_other_card_gen {m M : ℕ} (i : Fin M) (j : ℕ) (s : Finset (Fin m))
    (hs : s.card = j) (a : {a : Fin m → Fin M // fiber a i = s}) (k : {k : Fin M // k ≠ i}) :
    load a.1 k.1 = load (assignEquivGen i j s hs a) (eBinGen i k) := by
  unfold load
  refine Finset.card_bij (fun x hx => eOutGen j s hs ⟨x, by
    intro hxs
    rw [← a.2] at hxs
    exact k.2 ((mem_filter.mp hx).2.symm.trans (mem_filter.mp hxs).2)⟩) ?_ ?_ ?_
  · intro x hx
    have hx' : a.1 x = k.1 := (mem_filter.mp hx).2
    have hne : a.1 x ≠ i := fun h => k.2 (hx'.symm.trans h)
    have hEq : (⟨a.1 x, hne⟩ : {b : Fin M // b ≠ i}) = k := Subtype.ext hx'
    rw [fiber, mem_filter]
    refine ⟨mem_univ _, ?_⟩
    dsimp only [assignEquivGen, Equiv.coe_fn_mk]
    simp only [Equiv.symm_apply_apply]
    exact congrArg (eBinGen i) hEq
  · intro x₁ _ x₂ _ hEq
    exact congrArg Subtype.val ((eOutGen j s hs).injective hEq)
  · intro idx hidx
    rw [fiber, mem_filter] at hidx
    have hidx' : eBinGen i ⟨a.1 ((eOutGen j s hs).symm idx).1, _⟩ = eBinGen i k := hidx.2
    refine ⟨((eOutGen j s hs).symm idx).1, ?_, by simp⟩
    rw [fiber, mem_filter]
    exact ⟨mem_univ _, congrArg Subtype.val ((eBinGen i).injective hidx')⟩

private lemma distinct_other_eq_gen {m M : ℕ} (i : Fin M) (j : ℕ) (s : Finset (Fin m))
    (hs : s.card = j) (a : {a : Fin m → Fin M // fiber a i = s}) (w : Fin 10 → Fin m → Fin T)
    (k : {k : Fin M // k ≠ i}) (r : Fin 10) :
    distinct a.1 k.1 (w r) =
      distinct (assignEquivGen i j s hs a) (eBinGen i k) ((leavesEquivGen j s hs w).2 r) := by
  unfold distinct
  congr 1
  ext t
  simp only [mem_image, leavesEquivGen, Equiv.coe_fn_mk]
  constructor
  · rintro ⟨x, hx, rfl⟩
    have hax : a.1 x = k.1 := (mem_filter.mp hx).2
    have hxs : x ∉ s := by
      intro hxs
      rw [← a.2] at hxs
      exact k.2 (hax.symm.trans (mem_filter.mp hxs).2)
    have hne : a.1 x ≠ i := fun h => k.2 (hax.symm.trans h)
    have hEq : (⟨a.1 x, hne⟩ : {b : Fin M // b ≠ i}) = k := Subtype.ext hax
    refine ⟨eOutGen j s hs ⟨x, hxs⟩, ?_, by simp⟩
    rw [fiber, mem_filter]
    refine ⟨mem_univ _, ?_⟩
    dsimp only [assignEquivGen, Equiv.coe_fn_mk]
    simp only [Equiv.symm_apply_apply]
    exact congrArg (eBinGen i) hEq
  · rintro ⟨idx, hidx, rfl⟩
    rw [fiber, mem_filter] at hidx
    have hidx' : eBinGen i ⟨a.1 ((eOutGen j s hs).symm idx).1, _⟩ = eBinGen i k := hidx.2
    refine ⟨((eOutGen j s hs).symm idx).1, ?_, rfl⟩
    rw [fiber, mem_filter]
    exact ⟨mem_univ _, congrArg Subtype.val ((eBinGen i).injective hidx')⟩

lemma cond_X_eq_gen {m M : ℕ} (i : Fin M) (j : ℕ) (s : Finset (Fin m)) (hs : s.card = j)
    (a : {a : Fin m → Fin M // fiber a i = s}) (w : Fin 10 → Fin m → Fin T) :
    otherX a.1 w = binX (leavesEquivGen j s hs w).1 +
      otherX (assignEquivGen i j s hs a) (leavesEquivGen j s hs w).2 := by
  unfold otherX binX
  rw [← add_div, ← add_sum_erase _ _ (mem_univ i)]
  congr 1
  congr 1
  · apply prod_congr rfl
    intro r _
    rw [distinct_in_eq_gen i j s hs a w r]
  · refine Finset.sum_bij (fun k hk => eBinGen i ⟨k, (mem_erase.mp hk).1⟩) ?_ ?_ ?_ ?_
    · intro k _; exact mem_univ _
    · intro k₁ _ k₂ _ hEq
      exact congrArg Subtype.val ((eBinGen i).injective hEq)
    · intro b _
      refine ⟨((eBinGen i).symm b).1, mem_erase.mpr ⟨((eBinGen i).symm b).2, mem_univ _⟩, by simp⟩
    · intro k hk
      apply prod_congr rfl
      intro r _
      rw [distinct_other_eq_gen i j s hs a w ⟨k, (mem_erase.mp hk).1⟩ r]

lemma cond_Y_eq_gen {m M : ℕ} (i : Fin M) (j : ℕ) (s : Finset (Fin m)) (hs : s.card = j)
    (a : {a : Fin m → Fin M // fiber a i = s}) :
    otherY a.1 = binY j + otherY (assignEquivGen i j s hs a) := by
  unfold otherY binY
  rw [← add_div, ← add_sum_erase _ _ (mem_univ i)]
  congr 1
  congr 1
  · unfold load; rw [a.2, hs]
  · refine Finset.sum_bij (fun k hk => eBinGen i ⟨k, (mem_erase.mp hk).1⟩) ?_ ?_ ?_ ?_
    · intro k _; exact mem_univ _
    · intro k₁ _ k₂ _ hEq
      exact congrArg Subtype.val ((eBinGen i).injective hEq)
    · intro b _
      refine ⟨((eBinGen i).symm b).1, mem_erase.mpr ⟨((eBinGen i).symm b).2, mem_univ _⟩, by simp⟩
    · intro k hk
      rw [fiber_other_card_gen i j s hs a ⟨k, (mem_erase.mp hk).1⟩]

lemma cond_Z_eq_gen {m M : ℕ} (i : Fin M) (j : ℕ) (s : Finset (Fin m)) (hs : s.card = j)
    (a : {a : Fin m → Fin M // fiber a i = s}) :
    otherZ a.1 = binZ j + otherZ (assignEquivGen i j s hs a) := by
  unfold otherZ binZ
  rw [← add_div, ← add_sum_erase _ _ (mem_univ i)]
  congr 1
  congr 1
  · unfold load; rw [a.2, hs]
  · refine Finset.sum_bij (fun k hk => eBinGen i ⟨k, (mem_erase.mp hk).1⟩) ?_ ?_ ?_ ?_
    · intro k _; exact mem_univ _
    · intro k₁ _ k₂ _ hEq
      exact congrArg Subtype.val ((eBinGen i).injective hEq)
    · intro b _
      refine ⟨((eBinGen i).symm b).1, mem_erase.mpr ⟨((eBinGen i).symm b).2, mem_univ _⟩, by simp⟩
    · intro k hk
      rw [fiber_other_card_gen i j s hs a ⟨k, (mem_erase.mp hk).1⟩]

/-- Master single-bin conditioning theorem for abstract (m, M) -/
theorem cond_split_le_gen {m M : ℕ} (hM : 1 ≤ M) (i : Fin M) (j : ℕ)
    (F : (Fin m → Fin M) → (Fin 10 → Fin m → Fin T) → ℝ)
    (G : (Fin 10 → Fin j → Fin T) → (Fin (m - j) → Fin (M - 1)) →
         (Fin 10 → Fin (m - j) → Fin T) → ℝ)
    (hFG : ∀ (s : Finset (Fin m)) (hs : s.card = j)
      (a : {a : Fin m → Fin M // fiber a i = s}) (w : Fin 10 → Fin m → Fin T),
      F a.1 w ≤ G (leavesEquivGen j s hs w).1 (assignEquivGen i j s hs a)
        (leavesEquivGen j s hs w).2) :
    (𝔼 a : Fin m → Fin M, 𝔼 w : Fin 10 → Fin m → Fin T, if load a i = j then F a w else 0) ≤
      binomMassGen m M j * 𝔼 wIn : Fin 10 → Fin j → Fin T,
        𝔼 b : Fin (m - j) → Fin (M - 1), 𝔼 wOut : Fin 10 → Fin (m - j) → Fin T,
          G wIn b wOut := by
  rw [Fintype.expect_eq_sum_div_card]
  have hbi : ((univ : Finset (Fin m)).powersetCard j).biUnion
      (fun s => univ.filter (fun a : Fin m → Fin M => fiber a i = s)) =
      univ.filter (fun a : Fin m → Fin M => load a i = j) := by
    ext a
    simp only [mem_biUnion, mem_powersetCard, subset_univ, true_and, mem_filter, mem_univ]
    constructor
    · rintro ⟨s, hs, hfa⟩; unfold load; rw [hfa, hs]
    · intro h; exact ⟨fiber a i, h, rfl⟩
  have hsum : (∑ a : Fin m → Fin M, 𝔼 w : Fin 10 → Fin m → Fin T, if load a i = j then F a w else 0) =
      ∑ s ∈ (univ : Finset (Fin m)).powersetCard j,
        ∑ a ∈ univ.filter (fun a : Fin m → Fin M => fiber a i = s),
          𝔼 w : Fin 10 → Fin m → Fin T, F a w := by
    rw [← sum_biUnion, hbi, sum_filter]
    · apply sum_congr rfl
      intro a _
      by_cases h : load a i = j
      · simp [h]
      · simp [h]
    · intro s₁ _ s₂ _ hne
      dsimp only [Function.onFun]
      rw [Finset.disjoint_left]
      intro a h₁ h₂
      exact hne ((mem_filter.mp h₁).2.symm.trans (mem_filter.mp h₂).2)
  rw [hsum]
  have hterm : ∀ s ∈ (univ : Finset (Fin m)).powersetCard j,
      (∑ a ∈ univ.filter (fun a : Fin m → Fin M => fiber a i = s),
        𝔼 w : Fin 10 → Fin m → Fin T, F a w) ≤
        ((M - 1 : ℝ) ^ (m - j)) *
          𝔼 wIn : Fin 10 → Fin j → Fin T,
            𝔼 b : Fin (m - j) → Fin (M - 1), 𝔼 wOut : Fin 10 → Fin (m - j) → Fin T,
              G wIn b wOut := by
    intro s hs'
    have hs : s.card = j := (mem_powersetCard.mp hs').2
    have hsub : (∑ a ∈ univ.filter (fun a : Fin m → Fin M => fiber a i = s),
        𝔼 w : Fin 10 → Fin m → Fin T, F a w) =
      ∑ a : {a : Fin m → Fin M // fiber a i = s}, 𝔼 w : Fin 10 → Fin m → Fin T, F a.1 w := by
      symm
      refine Finset.sum_bij (fun a _ => a.1) ?_ ?_ ?_ ?_
      · intro a _; exact mem_filter.mpr ⟨mem_univ _, a.2⟩
      · intro a₁ _ a₂ _ hEq; exact Subtype.ext hEq
      · intro a ha; exact ⟨⟨a, (mem_filter.mp ha).2⟩, mem_univ _, rfl⟩
      · intro _ _; rfl
    rw [hsub]
    have hinner : ∀ a : {a : Fin m → Fin M // fiber a i = s},
        (𝔼 w : Fin 10 → Fin m → Fin T, F a.1 w) ≤
          𝔼 wIn : Fin 10 → Fin j → Fin T, 𝔼 wOut : Fin 10 → Fin (m - j) → Fin T,
            G wIn (assignEquivGen i j s hs a) wOut := by
      intro a
      calc (𝔼 w : Fin 10 → Fin m → Fin T, F a.1 w)
          ≤ 𝔼 w : Fin 10 → Fin m → Fin T, G (leavesEquivGen j s hs w).1
              (assignEquivGen i j s hs a) (leavesEquivGen j s hs w).2 :=
            expect_le_expect fun w _ => hFG s hs a w
        _ = 𝔼 pw : (Fin 10 → Fin j → Fin T) × (Fin 10 → Fin (m - j) → Fin T),
              G pw.1 (assignEquivGen i j s hs a) pw.2 :=
            Fintype.expect_equiv (leavesEquivGen j s hs) _ _ (fun _ => rfl)
        _ = 𝔼 wIn : Fin 10 → Fin j → Fin T, 𝔼 wOut : Fin 10 → Fin (m - j) → Fin T,
              G wIn (assignEquivGen i j s hs a) wOut := by
            rw [← univ_product_univ, expect_product]
    refine (sum_le_sum fun a _ => hinner a).trans ?_
    have heq : (∑ a : {a : Fin m → Fin M // fiber a i = s},
        𝔼 wIn : Fin 10 → Fin j → Fin T, 𝔼 wOut : Fin 10 → Fin (m - j) → Fin T,
          G wIn (assignEquivGen i j s hs a) wOut) =
      ∑ b : Fin (m - j) → Fin (M - 1),
        𝔼 wIn : Fin 10 → Fin j → Fin T, 𝔼 wOut : Fin 10 → Fin (m - j) → Fin T,
          G wIn b wOut :=
      Fintype.sum_equiv (assignEquivGen i j s hs) _ _ (fun _ => rfl)
    rw [heq]
    have hcard : (Fintype.card (Fin (m - j) → Fin (M - 1)) : ℝ) = (M - 1 : ℝ) ^ (m - j) := by
      rw [Fintype.card_fun, Fintype.card_fin, Fintype.card_fin, Nat.cast_pow, Nat.cast_sub hM]
      norm_num
    rw [← hcard, ← Fintype.card_mul_expect]
    rw [expect_comm]
  refine (div_le_div_of_nonneg_right (sum_le_sum hterm) (by positivity)).trans ?_
  rw [sum_const, card_powersetCard, card_univ, Fintype.card_fin, nsmul_eq_mul,
    Fintype.card_fun, Fintype.card_fin, Fintype.card_fin, Nat.cast_pow]
  unfold binomMassGen
  exact le_of_eq (by ring)

theorem cond_split_ge_gen {m M : ℕ} (hM : 1 ≤ M) (i : Fin M) (j : ℕ)
    (F : (Fin m → Fin M) → (Fin 10 → Fin m → Fin T) → ℝ)
    (G : (Fin 10 → Fin j → Fin T) → (Fin (m - j) → Fin (M - 1)) →
         (Fin 10 → Fin (m - j) → Fin T) → ℝ)
    (hGF : ∀ (s : Finset (Fin m)) (hs : s.card = j)
      (a : {a : Fin m → Fin M // fiber a i = s}) (w : Fin 10 → Fin m → Fin T),
      G (leavesEquivGen j s hs w).1 (assignEquivGen i j s hs a)
        (leavesEquivGen j s hs w).2 ≤ F a.1 w) :
    binomMassGen m M j * 𝔼 wIn : Fin 10 → Fin j → Fin T,
        𝔼 b : Fin (m - j) → Fin (M - 1), 𝔼 wOut : Fin 10 → Fin (m - j) → Fin T,
          G wIn b wOut ≤
      (𝔼 a : Fin m → Fin M, 𝔼 w : Fin 10 → Fin m → Fin T, if load a i = j then F a w else 0) := by
  have h := cond_split_le_gen hM i j (fun a w => -F a w) (fun wIn b wOut => -G wIn b wOut)
    (fun s hs a w => neg_le_neg (hGF s hs a w))
  have hlhs : (𝔼 a : Fin m → Fin M, 𝔼 w : Fin 10 → Fin m → Fin T, if load a i = j then -F a w else 0) =
      -(𝔼 a : Fin m → Fin M, 𝔼 w : Fin 10 → Fin m → Fin T, if load a i = j then F a w else 0) := by
    have hpt : ∀ a : Fin m → Fin M, ∀ w : Fin 10 → Fin m → Fin T,
        (if load a i = j then -F a w else 0) = (-1 : ℝ) * (if load a i = j then F a w else 0) := by
      intro a w; split <;> ring
    simp_rw [hpt, ← mul_expect]
    ring
  have hrhs : (𝔼 wIn : Fin 10 → Fin j → Fin T,
      𝔼 b : Fin (m - j) → Fin (M - 1), 𝔼 wOut : Fin 10 → Fin (m - j) → Fin T,
        -G wIn b wOut) =
      -(𝔼 wIn : Fin 10 → Fin j → Fin T,
        𝔼 b : Fin (m - j) → Fin (M - 1), 𝔼 wOut : Fin 10 → Fin (m - j) → Fin T,
          G wIn b wOut) := by
    have hpt : ∀ wIn b wOut, -G wIn b wOut = (-1 : ℝ) * G wIn b wOut := fun _ _ _ => by ring
    simp_rw [hpt, ← mul_expect]
    ring
  rw [hlhs, hrhs, mul_neg] at h
  linarith

theorem load_mass_eq_gen {m M : ℕ} (hM : 2 ≤ M) (i : Fin M) (j : ℕ) :
    (𝔼 a : Fin m → Fin M, if load a i = j then (1 : ℝ) else 0) = binomMassGen m M j := by
  have : Nonempty (Fin (M - 1)) := ⟨⟨0, by omega⟩⟩
  have hle := cond_split_le_gen (m := m) (by omega : 1 ≤ M) i j (fun _ _ => (1 : ℝ)) (fun _ _ _ => (1 : ℝ))
    (fun _ _ _ _ => le_rfl)
  have hge := cond_split_ge_gen (m := m) (by omega : 1 ≤ M) i j (fun _ _ => (1 : ℝ)) (fun _ _ _ => (1 : ℝ))
    (fun _ _ _ _ => le_rfl)
  simp only [Fintype.expect_const, mul_one] at hle hge
  exact le_antisymm hle hge

/-- Specialized R4 conditioning lemmas -/
theorem cond_split_le (i : Bin) (j : ℕ) (F : Assignment → Leaves → ℝ)
    (G : (Fin 10 → Fin j → Fin T) → (Fin (p - j) → Fin (L - 1)) →
         (Fin 10 → Fin (p - j) → Fin T) → ℝ)
    (hFG : ∀ (s : Finset (Fin p)) (hs : s.card = j)
      (a : {a : Assignment // fiber a i = s}) (w : Leaves),
      F a.1 w ≤ G (leavesEquivGen j s hs w).1 (assignEquivGen i j s hs a)
        (leavesEquivGen j s hs w).2) :
    (𝔼 a : Assignment, 𝔼 w : Leaves, if load a i = j then F a w else 0) ≤
      binomMass j * 𝔼 wIn : Fin 10 → Fin j → Fin T,
        𝔼 b : Fin (p - j) → Fin (L - 1), 𝔼 wOut : Fin 10 → Fin (p - j) → Fin T,
          G wIn b wOut :=
  cond_split_le_gen (by norm_num [L_def] : 1 ≤ L) i j F G hFG

theorem cond_split_ge (i : Bin) (j : ℕ) (F : Assignment → Leaves → ℝ)
    (G : (Fin 10 → Fin j → Fin T) → (Fin (p - j) → Fin (L - 1)) →
         (Fin 10 → Fin (p - j) → Fin T) → ℝ)
    (hGF : ∀ (s : Finset (Fin p)) (hs : s.card = j)
      (a : {a : Assignment // fiber a i = s}) (w : Leaves),
      G (leavesEquivGen j s hs w).1 (assignEquivGen i j s hs a)
        (leavesEquivGen j s hs w).2 ≤ F a.1 w) :
    binomMass j * 𝔼 wIn : Fin 10 → Fin j → Fin T,
        𝔼 b : Fin (p - j) → Fin (L - 1), 𝔼 wOut : Fin 10 → Fin (p - j) → Fin T,
          G wIn b wOut ≤
      (𝔼 a : Assignment, 𝔼 w : Leaves, if load a i = j then F a w else 0) :=
  cond_split_ge_gen (by norm_num [L_def] : 1 ≤ L) i j F G hGF

lemma cond_X_eq (i : Bin) (j : ℕ) (s : Finset (Fin p)) (hs : s.card = j)
    (a : {a : Assignment // fiber a i = s}) (w : Leaves) :
    X a.1 w = binX (leavesEquivGen j s hs w).1 +
      otherX (assignEquivGen i j s hs a) (leavesEquivGen j s hs w).2 :=
  cond_X_eq_gen i j s hs a w

lemma cond_Y_eq (i : Bin) (j : ℕ) (s : Finset (Fin p)) (hs : s.card = j)
    (a : {a : Assignment // fiber a i = s}) :
    Y (load a.1) = binY j + otherY (assignEquivGen i j s hs a) :=
  cond_Y_eq_gen i j s hs a

lemma cond_Z_eq (i : Bin) (j : ℕ) (s : Finset (Fin p)) (hs : s.card = j)
    (a : {a : Assignment // fiber a i = s}) :
    Z (load a.1) = binZ j + otherZ (assignEquivGen i j s hs a) :=
  cond_Z_eq_gen i j s hs a

/-- Exact marginal mass P(load a i = j) = binomMass j -/
theorem load_mass_eq (i : Bin) (j : ℕ) :
    (𝔼 a : Assignment, if load a i = j then (1 : ℝ) else 0) = binomMass j :=
  load_mass_eq_gen (by norm_num [L_def] : 2 ≤ L) i j

end ForsReversal
