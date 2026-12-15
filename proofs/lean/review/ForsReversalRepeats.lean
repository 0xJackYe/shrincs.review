import ForsReversalLaw

/-! Repeat probabilities ρ, ρ₄, product inequalities, and the 9-repeat tail bound R -/
open Finset
open scoped BigOperators
noncomputable section
namespace ForsReversal

lemma product_defect {A : Type} (f : A → ℝ) (s : Finset A)
    (hf : ∀ i ∈ s, 0 ≤ f i) (hu : ∀ i ∈ s, f i ≤ 1) :
    1 - ∏ i ∈ s, f i ≤ ∑ i ∈ s, (1 - f i) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | @insert i s hi ih =>
    rw [prod_insert hi, sum_insert hi]
    have hfi : f i ≤ 1 := hu i (mem_insert_self i s)
    have hfs : ∀ j ∈ s, 0 ≤ f j := fun j hj => hf j (mem_insert_of_mem hj)
    have hus : ∀ j ∈ s, f j ≤ 1 := fun j hj => hu j (mem_insert_of_mem hj)
    have hp : ∏ j ∈ s, f j ≤ 1 := by simpa using prod_le_prod_nn hfs hus
    have hih := ih hfs hus
    nlinarith [mul_nonneg (sub_nonneg.mpr hfi) (sub_nonneg.mpr hp)]

lemma bernoulli_sub (x : ℝ) (_hx0 : 0 ≤ x) (hx1 : x ≤ 1) (n : ℕ) :
    1 - (n : ℝ) * x ≤ (1 - x) ^ n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [pow_succ, Nat.cast_succ]
    have h1 : 0 ≤ 1 - x := by linarith
    have h2 : (1 - (n : ℝ) * x) * (1 - x) ≤ (1 - x) ^ n * (1 - x) :=
      mul_le_mul_of_nonneg_right ih h1
    nlinarith [mul_nonneg (Nat.cast_nonneg (α := ℝ) n) (sq_nonneg x)]

/-- No repeated leaf values in one coordinate row -/
def noRepeat1 {m : ℕ} (w : Fin m → Fin T) : Prop :=
  (univ.image w).card = m

instance {m : ℕ} (w : Fin m → Fin T) : Decidable (noRepeat1 w) :=
  inferInstanceAs (Decidable ((univ.image w).card = m))

/-- No repeated leaf values in any of the ten coordinate rows -/
def noRepeat {m : ℕ} (w : Fin 10 → Fin m → Fin T) : Prop :=
  ∀ r : Fin 10, noRepeat1 (w r)

instance {m : ℕ} (w : Fin 10 → Fin m → Fin T) : Decidable (noRepeat w) :=
  inferInstanceAs (Decidable (∀ r : Fin 10, noRepeat1 (w r)))

/-- Number of repeated positions in one row -/
def rep1 {m : ℕ} (w : Fin m → Fin T) : ℕ :=
  m - (univ.image w).card

/-- Total number of repeated positions across ten rows -/
def repeats {m : ℕ} (w : Fin 10 → Fin m → Fin T) : ℕ :=
  ∑ r : Fin 10, rep1 (w r)

lemma card_image_le_m {m : ℕ} (w : Fin m → Fin T) : (univ.image w).card ≤ m := by
  calc (univ.image w).card ≤ (univ : Finset (Fin m)).card := card_image_le
    _ = m := by simp

lemma repeats_eq_zero_iff {m : ℕ} (w : Fin 10 → Fin m → Fin T) :
    repeats w = 0 ↔ noRepeat w := by
  unfold repeats noRepeat noRepeat1 rep1
  rw [Finset.sum_eq_zero_iff]
  constructor
  · intro h r
    have h0 := h r (mem_univ r)
    have hle := card_image_le_m (w r)
    omega
  · intro h r _
    rw [h r]
    omega

lemma image_cons {m : ℕ} (x : Fin T) (w : Fin m → Fin T) :
    univ.image (Fin.cons x w : Fin (m + 1) → Fin T) = insert x (univ.image w) := by
  ext t
  simp only [mem_image, mem_univ, true_and, mem_insert]
  constructor
  · rintro ⟨k, rfl⟩
    refine Fin.cases ?_ ?_ k
    · left; simp
    · intro j; right; exact ⟨j, by simp⟩
  · rintro (rfl | ⟨j, rfl⟩)
    · exact ⟨0, by simp⟩
    · exact ⟨j.succ, by simp⟩

lemma noRepeat1_cons_iff {m : ℕ} (x : Fin T) (w : Fin m → Fin T) :
    noRepeat1 (Fin.cons x w : Fin (m + 1) → Fin T) ↔ noRepeat1 w ∧ x ∉ univ.image w := by
  unfold noRepeat1
  rw [image_cons]
  have hle := card_image_le_m w
  by_cases hx : x ∈ univ.image w
  · rw [insert_eq_of_mem hx]
    constructor <;> intro h <;> [omega; exact absurd hx h.2]
  · rw [card_insert_of_notMem hx]
    constructor <;> intro h
    · exact ⟨by omega, hx⟩
    · omega

/-- Exact probability of no repeats in one coordinate of m draws -/
theorem noRepeat1_prob (m : ℕ) (hm : m ≤ T) :
    (𝔼 w : Fin m → Fin T, if noRepeat1 w then (1 : ℝ) else 0) =
      ∏ k ∈ range m, (1 - (k : ℝ) / T) := by
  induction m with
  | zero =>
    simp [noRepeat1]
  | succ m ih =>
    rw [split_draw, prod_range_succ]
    have hstep (w : Fin m → Fin T) :
        (𝔼 x : Fin T, if noRepeat1 (Fin.cons x w : Fin (m + 1) → Fin T) then (1 : ℝ) else 0) =
          (if noRepeat1 w then (1 : ℝ) else 0) * (1 - (m : ℝ) / T) := by
      simp_rw [noRepeat1_cons_iff]
      by_cases hw : noRepeat1 w
      · simp only [hw, true_and, ite_true, one_mul]
        rw [Fintype.expect_eq_sum_div_card, sum_boole, Fintype.card_fin]
        have hcard : (univ.filter fun x : Fin T => x ∉ univ.image w).card = T - m := by
          have hc := card_filter_add_card_filter_not (s := (univ : Finset (Fin T)))
            (p := fun x => x ∈ univ.image w)
          have hmem : (univ.filter fun x : Fin T => x ∈ univ.image w).card = m := by
            rw [filter_mem_eq_inter, univ_inter]; exact hw
          rw [card_univ, Fintype.card_fin] at hc
          omega
        rw [hcard, Nat.cast_sub (by omega : m ≤ T)]
        have hT : (T : ℝ) ≠ 0 := T_pos.ne'
        field_simp
      · simp [hw]
    simp_rw [hstep]
    rw [← expect_mul, ih (by omega)]

/-- Exact probability of no repeats across all 10 coordinates -/
theorem noRepeat_prob (m : ℕ) (hm : m ≤ T) :
    (𝔼 w : Fin 10 → Fin m → Fin T, if noRepeat w then (1 : ℝ) else 0) =
      (∏ k ∈ range m, (1 - (k : ℝ) / T)) ^ 10 := by
  have hprod (w : Fin 10 → Fin m → Fin T) :
      (if noRepeat w then (1 : ℝ) else 0) =
        ∏ r : Fin 10, if noRepeat1 (w r) then (1 : ℝ) else 0 := by
    rw [prod_boole]
    by_cases h : noRepeat w
    · rw [ite_eq_left h, ite_eq_left (fun r _ => h r)]
    · rw [ite_eq_right h, ite_eq_right (by simpa [noRepeat] using h)]
  simp_rw [hprod]
  rw [prod_mean (fun _ (v : Fin m → Fin T) => if noRepeat1 v then (1 : ℝ) else 0)]
  simp_rw [noRepeat1_prob m hm, prod_const, card_univ, Fintype.card_fin]

/-- Lower weight factor g_m = 1 - 10 * choose(m, 2) / T -/
def gWeight (m : ℕ) : ℝ := 1 - 10 * (m.choose 2 : ℝ) / T

/-- Union-bound lower estimate for no repeats across 10 coordinates -/
lemma noRepeat_prob_ge (m : ℕ) (hm : m ≤ T) :
    gWeight m ≤ 𝔼 w : Fin 10 → Fin m → Fin T, if noRepeat w then (1 : ℝ) else 0 := by
  rw [noRepeat_prob m hm]
  set q : ℝ := ∏ k ∈ range m, (1 - (k : ℝ) / T)
  have hq0 : 0 ≤ q := prod_nonneg fun k hk => by
    have hk' : (k : ℝ) ≤ T := by exact_mod_cast (mem_range.mp hk).le.trans hm
    linarith [div_le_one_of_le₀ hk' T_pos.le]
  have hq1 : q ≤ 1 := by
    simpa only [prod_const_one] using prod_le_prod_nn (s := range m)
      (f := fun k => 1 - (k : ℝ) / T) (g := fun _ => (1 : ℝ))
      (fun k hk => by
        have hk' : (k : ℝ) ≤ T := by exact_mod_cast (mem_range.mp hk).le.trans hm
        linarith [div_le_one_of_le₀ hk' T_pos.le])
      (fun k _ => by linarith [div_nonneg (Nat.cast_nonneg (α := ℝ) k) T_pos.le])
  have h1 : 1 - q ≤ (m.choose 2 : ℝ) / T := by
    have hd := product_defect (fun k : ℕ => 1 - (k : ℝ) / T) (range m)
      (fun k hk => by
        have hk' : (k : ℝ) ≤ T := by exact_mod_cast (mem_range.mp hk).le.trans hm
        linarith [div_le_one_of_le₀ hk' T_pos.le])
      (fun k _ => by linarith [div_nonneg (Nat.cast_nonneg (α := ℝ) k) T_pos.le])
    refine hd.trans ?_
    simp_rw [sub_sub_cancel, div_eq_mul_inv, ← sum_mul]
    have hsum : (∑ k ∈ range m, (k : ℝ)) = (m.choose 2 : ℝ) := by
      rw [← Nat.cast_sum, Finset.sum_range_id, Nat.choose_two_right]
    rw [hsum]
  have hpow := bernoulli_sub (1 - q) (by linarith) (by linarith) 10
  rw [sub_sub_cancel] at hpow
  push_cast at hpow
  have h10 : 10 * (1 - q) ≤ 10 * (m.choose 2 : ℝ) / T := by
    rw [mul_div_assoc]
    exact mul_le_mul_of_nonneg_left h1 (by norm_num)
  unfold gWeight
  linarith

/-- No-repeat probability ρ at load 28 -/
def rho : ℝ := (∏ k ∈ range 28, (1 - (k : ℝ) / T)) ^ 10

lemma noRepeat_prob_28 :
    (𝔼 w : Fin 10 → Fin 28 → Fin T, if noRepeat w then (1 : ℝ) else 0) = rho :=
  noRepeat_prob 28 (by norm_num [T_def])

lemma rho_nonneg : 0 ≤ rho := by
  rw [← noRepeat_prob_28]
  exact expect_nonneg fun _ _ => by split <;> norm_num

lemma rho_le_one : rho ≤ 1 := by
  rw [← noRepeat_prob_28]
  exact expect_le univ_nonempty fun _ _ => by split <;> norm_num

lemma binX_noRepeat {m : ℕ} (w : Fin 10 → Fin m → Fin T) (h : noRepeat w) :
    binX w = v m := by
  unfold binX v
  congr 1
  have h1 : ∀ r : Fin 10, ((univ.image (w r)).card : ℝ) = m := fun r => by exact_mod_cast h r
  simp_rw [h1, prod_const, card_univ, Fintype.card_fin]

/-- Conditional mean at load m is at least gWeight m * v m -/
lemma binY_ge_gWeight_v (m : ℕ) (hm : m ≤ T) : gWeight m * v m ≤ binY m := by
  have hmean : binY m = 𝔼 w : Fin 10 → Fin m → Fin T, binX w := by
    unfold binY binX
    rw [← expect_div]
    congr 1
    have hp := expect_pow univ (fun w : Fin m → Fin T => ((univ.image w).card : ℝ)) 10
    rw [Fintype.piFinset_univ, distinct_mean_fin] at hp
    exact hp
  rw [hmean]
  have hpt (w : Fin 10 → Fin m → Fin T) :
      (if noRepeat w then (1 : ℝ) else 0) * v m ≤ binX w := by
    by_cases h : noRepeat w
    · rw [ite_eq_left h, one_mul, binX_noRepeat w h]
    · rw [ite_eq_right h, zero_mul]
      unfold binX
      exact div_nonneg (prod_nonneg fun _ _ => Nat.cast_nonneg _) D_pos.le
  calc gWeight m * v m
      ≤ (𝔼 w : Fin 10 → Fin m → Fin T, if noRepeat w then (1 : ℝ) else 0) * v m :=
        mul_le_mul_of_nonneg_right (noRepeat_prob_ge m hm) (v_nonneg m)
    _ = 𝔼 w : Fin 10 → Fin m → Fin T, (if noRepeat w then (1 : ℝ) else 0) * v m :=
        expect_mul _ _ _
    _ ≤ 𝔼 w : Fin 10 → Fin m → Fin T, binX w := expect_le_expect fun w _ => hpt w

/-- Fast 5-element natural vector for degree ≤ 4 repeat DP -/
structure Vec5 where
  c0 : ℕ
  c1 : ℕ
  c2 : ℕ
  c3 : ℕ
  c4 : ℕ

def Vec5.get (u : Vec5) : Fin 5 → ℕ
  | ⟨0, _⟩ => u.c0
  | ⟨1, _⟩ => u.c1
  | ⟨2, _⟩ => u.c2
  | ⟨3, _⟩ => u.c3
  | ⟨4, _⟩ => u.c4

def dpStep (t m : ℕ) (u : Vec5) : Vec5 where
  c0 := u.c0 * (t - m)
  c1 := u.c1 * (t - m + 1) + u.c0 * m
  c2 := u.c2 * (t - m + 2) + u.c1 * (m - 1)
  c3 := u.c3 * (t - m + 3) + u.c2 * (m - 2)
  c4 := u.c4 * (t - m + 4) + u.c3 * (m - 3)

def dpVec5 (t : ℕ) : ℕ → Vec5
  | 0 => ⟨1, 0, 0, 0, 0⟩
  | m + 1 => dpStep t m (dpVec5 t m)

def convStep (u v : Vec5) : Vec5 where
  c0 := u.c0 * v.c0
  c1 := u.c0 * v.c1 + u.c1 * v.c0
  c2 := u.c0 * v.c2 + u.c1 * v.c1 + u.c2 * v.c0
  c3 := u.c0 * v.c3 + u.c1 * v.c2 + u.c2 * v.c1 + u.c3 * v.c0
  c4 := u.c0 * v.c4 + u.c1 * v.c3 + u.c2 * v.c2 + u.c3 * v.c1 + u.c4 * v.c0

def convPow : ℕ → Vec5 → Vec5
  | 0, _ => ⟨1, 0, 0, 0, 0⟩
  | k + 1, v => convStep (convPow k v) v

lemma rep1_cons {m : ℕ} (x : Fin T) (w : Fin m → Fin T) :
    rep1 (Fin.cons x w : Fin (m + 1) → Fin T) =
      rep1 w + if x ∈ univ.image w then 1 else 0 := by
  unfold rep1
  rw [image_cons]
  have hle := card_image_le_m w
  by_cases hx : x ∈ univ.image w
  · rw [insert_eq_of_mem hx, ite_eq_left hx]; omega
  · rw [card_insert_of_notMem hx, ite_eq_right hx]; omega

lemma card_rep1_eq_dpVec5 (m : ℕ) (hm : m ≤ 28) :
    ∀ r : Fin 5, (univ.filter (fun w : Fin m → Fin T => rep1 w = r.1)).card = (dpVec5 T m).get r := by
  induction m with
  | zero =>
    intro r
    fin_cases r <;> simp [rep1, dpVec5, Vec5.get]
  | succ m ih =>
    have hm' : m ≤ 28 := by omega
    have hmT : m < T := by have hT : T = 8192 := T_def; omega
    have hsplit : ∀ r : ℕ,
        (univ.filter (fun w : Fin (m + 1) → Fin T => rep1 w = r)).card =
          ∑ w : Fin m → Fin T,
            (univ.filter (fun x : Fin T => rep1 w + (if x ∈ univ.image w then 1 else 0) = r)).card := by
      intro r
      rw [← Fintype.card_coe]
      trans ∑ p : Fin T × (Fin m → Fin T),
          if rep1 p.2 + (if p.1 ∈ univ.image p.2 then 1 else 0) = r then 1 else 0
      · rw [Fintype.card_coe, card_filter]
        refine Fintype.sum_equiv (Fin.consEquiv (fun _ : Fin (m + 1) => Fin T)).symm _ _ ?_
        intro w
        have hinv : Fin.cons (w 0) (Fin.tail w) = w := Fin.cons_self_tail w
        dsimp only [Fin.consEquiv, Equiv.coe_fn_symm_mk]
        conv_lhs => rw [← hinv]
        rw [rep1_cons]
        by_cases hx : w 0 ∈ univ.image (Fin.tail w) <;> simp [hx]
      · rw [Fintype.sum_prod_type_right]
        apply sum_congr rfl
        intro w _
        rw [card_filter]
    have hstep_gen : ∀ r : ℕ, r ≤ 4 →
        (univ.filter (fun w : Fin (m + 1) → Fin T => rep1 w = r)).card =
          (univ.filter (fun w : Fin m → Fin T => rep1 w = r)).card * (T - m + r) +
            if r = 0 then 0 else
              (univ.filter (fun w : Fin m → Fin T => rep1 w = r - 1)).card * (m - (r - 1)) := by
      intro r hr
      rw [hsplit r]
      have hterm (w : Fin m → Fin T) :
          (univ.filter (fun x : Fin T => rep1 w + (if x ∈ univ.image w then 1 else 0) = r)).card =
            (if rep1 w = r then T - m + r else 0) +
              (if r ≠ 0 ∧ rep1 w = r - 1 then m - (r - 1) else 0) := by
        have hle := card_image_le_m w
        have hmem : (univ.filter fun x : Fin T => x ∈ univ.image w).card = (univ.image w).card := by
          rw [filter_mem_eq_inter, univ_inter]
        have hnmem : (univ.filter fun x : Fin T => x ∉ univ.image w).card = T - (univ.image w).card := by
          have hc := card_filter_add_card_filter_not (s := (univ : Finset (Fin T)))
            (p := fun x => x ∈ univ.image w)
          rw [hmem, card_univ, Fintype.card_fin] at hc
          omega
        by_cases h1 : rep1 w = r
        · have hne : ¬ (r ≠ 0 ∧ rep1 w = r - 1) := by omega
          rw [ite_eq_left h1, ite_eq_right hne, add_zero]
          have hfilt : (univ.filter fun x : Fin T => rep1 w + (if x ∈ univ.image w then 1 else 0) = r) =
              univ.filter fun x : Fin T => x ∉ univ.image w := by
            ext x; simp only [mem_filter, mem_univ, true_and]
            by_cases hx : x ∈ univ.image w <;> simp [hx, h1]
          rw [hfilt, hnmem]
          unfold rep1 at h1
          omega
        · by_cases h2 : r ≠ 0 ∧ rep1 w = r - 1
          · rw [ite_eq_right h1, ite_eq_left h2, zero_add]
            have hfilt : (univ.filter fun x : Fin T => rep1 w + (if x ∈ univ.image w then 1 else 0) = r) =
                univ.filter fun x : Fin T => x ∈ univ.image w := by
              ext x; simp only [mem_filter, mem_univ, true_and]
              by_cases hx : x ∈ univ.image w <;> simp [hx] <;> omega
            rw [hfilt, hmem]
            unfold rep1 at h2
            omega
          · rw [ite_eq_right h1, ite_eq_right h2, add_zero]
            rw [card_eq_zero, filter_eq_empty_iff]
            intro x _
            by_cases hx : x ∈ univ.image w <;> simp [hx] <;> omega
      simp_rw [hterm, sum_add_distrib]
      congr 1
      · rw [sum_ite, sum_const_zero, add_zero, sum_const, smul_eq_mul]
      · by_cases hr0 : r = 0
        · simp [hr0]
        · simp only [hr0, ne_eq, not_false_eq_true, true_and, ite_false]
          rw [sum_ite, sum_const_zero, add_zero, sum_const, smul_eq_mul]
    intro r
    have hih := ih hm'
    fin_cases r
    · simpa [dpVec5, dpStep, Vec5.get, hih ⟨0, by decide⟩] using hstep_gen 0 (by decide)
    · simpa [dpVec5, dpStep, Vec5.get, hih ⟨0, by decide⟩, hih ⟨1, by decide⟩] using
        hstep_gen 1 (by decide)
    · simpa [dpVec5, dpStep, Vec5.get, hih ⟨1, by decide⟩, hih ⟨2, by decide⟩] using
        hstep_gen 2 (by decide)
    · simpa [dpVec5, dpStep, Vec5.get, hih ⟨2, by decide⟩, hih ⟨3, by decide⟩] using
        hstep_gen 3 (by decide)
    · simpa [dpVec5, dpStep, Vec5.get, hih ⟨3, by decide⟩, hih ⟨4, by decide⟩] using
        hstep_gen 4 (by decide)

lemma card_conv_eq_convPow (m : ℕ) (hm : m ≤ 28) (k : ℕ) :
    ∀ r : Fin 5,
      (univ.filter (fun w : Fin k → Fin m → Fin T => ∑ j : Fin k, rep1 (w j) = r.1)).card =
        (convPow k (dpVec5 T m)).get r := by
  induction k with
  | zero =>
    intro r
    fin_cases r <;> simp [convPow, Vec5.get]
  | succ k ih =>
    have hsplit : ∀ r : ℕ,
        (univ.filter (fun w : Fin (k + 1) → Fin m → Fin T => ∑ j, rep1 (w j) = r)).card =
          ∑ s ∈ range (r + 1),
            (univ.filter (fun w : Fin k → Fin m → Fin T => ∑ j, rep1 (w j) = s)).card *
              (univ.filter (fun row : Fin m → Fin T => rep1 row = r - s)).card := by
      intro r
      rw [card_filter]
      trans ∑ p : (Fin m → Fin T) × (Fin k → Fin m → Fin T),
          if rep1 p.1 + ∑ j, rep1 (p.2 j) = r then 1 else 0
      · refine Fintype.sum_equiv (Fin.consEquiv (fun _ : Fin (k + 1) => Fin m → Fin T)).symm _ _ ?_
        intro w
        simp only [Fin.consEquiv, Equiv.coe_fn_symm_mk, Fin.sum_univ_succ]
        rfl
      · rw [Fintype.sum_prod_type_right]
        have hinner (w : Fin k → Fin m → Fin T) :
            (∑ row : Fin m → Fin T, if rep1 row + ∑ j, rep1 (w j) = r then 1 else 0) =
              ∑ s ∈ range (r + 1),
                (if ∑ j, rep1 (w j) = s then 1 else 0) *
                  (univ.filter (fun row : Fin m → Fin T => rep1 row = r - s)).card := by
          by_cases hle : ∑ j, rep1 (w j) ≤ r
          · rw [sum_eq_single (∑ j, rep1 (w j))]
            · simp only [ite_true, one_mul, card_filter]
              apply sum_congr rfl
              intro row _
              by_cases h : rep1 row + ∑ j, rep1 (w j) = r
              · have h' : rep1 row = r - ∑ j, rep1 (w j) := by omega
                rw [ite_eq_left h, ite_eq_left h']
              · have h' : rep1 row ≠ r - ∑ j, rep1 (w j) := by omega
                rw [ite_eq_right h, ite_eq_right h']
            · intro s _ hne; simp [hne.symm]
            · intro hnot; exact absurd (mem_range.mpr (by omega)) hnot
          · have hzero1 : (∑ row : Fin m → Fin T, if rep1 row + ∑ j, rep1 (w j) = r then 1 else 0) = 0 :=
              sum_eq_zero fun row _ => ite_eq_right (by omega)
            have hzero2 : (∑ s ∈ range (r + 1),
                (if ∑ j, rep1 (w j) = s then 1 else 0) *
                  (univ.filter (fun row : Fin m → Fin T => rep1 row = r - s)).card) = 0 :=
              sum_eq_zero fun s hs => by
                have hs' := mem_range.mp hs
                simp [show ∑ j, rep1 (w j) ≠ s by omega]
            rw [hzero1, hzero2]
        simp_rw [hinner]
        rw [sum_comm]
        apply sum_congr rfl
        intro s _
        rw [← sum_mul, ← card_filter]
    have hdp := card_rep1_eq_dpVec5 m hm
    intro r
    fin_cases r
    · simp only [hsplit 0, sum_range_succ, range_zero, sum_empty, zero_add, Nat.sub_zero,
        ih ⟨0, by decide⟩, hdp ⟨0, by decide⟩, convPow, convStep, Vec5.get]
    · simp only [hsplit 1, sum_range_succ, range_zero, sum_empty, zero_add,
        show 1 - 0 = 1 by decide, show 1 - 1 = 0 by decide,
        ih ⟨0, by decide⟩, ih ⟨1, by decide⟩, hdp ⟨0, by decide⟩, hdp ⟨1, by decide⟩,
        convPow, convStep, Vec5.get]
    · simp only [hsplit 2, sum_range_succ, range_zero, sum_empty, zero_add,
        show 2 - 0 = 2 by decide, show 2 - 1 = 1 by decide, show 2 - 2 = 0 by decide,
        ih ⟨0, by decide⟩, ih ⟨1, by decide⟩, ih ⟨2, by decide⟩,
        hdp ⟨0, by decide⟩, hdp ⟨1, by decide⟩, hdp ⟨2, by decide⟩,
        convPow, convStep, Vec5.get]
    · simp only [hsplit 3, sum_range_succ, range_zero, sum_empty, zero_add,
        show 3 - 0 = 3 by decide, show 3 - 1 = 2 by decide, show 3 - 2 = 1 by decide,
        show 3 - 3 = 0 by decide,
        ih ⟨0, by decide⟩, ih ⟨1, by decide⟩, ih ⟨2, by decide⟩, ih ⟨3, by decide⟩,
        hdp ⟨0, by decide⟩, hdp ⟨1, by decide⟩, hdp ⟨2, by decide⟩, hdp ⟨3, by decide⟩,
        convPow, convStep, Vec5.get]
    · simp only [hsplit 4, sum_range_succ, range_zero, sum_empty, zero_add,
        show 4 - 0 = 4 by decide, show 4 - 1 = 3 by decide, show 4 - 2 = 2 by decide,
        show 4 - 3 = 1 by decide, show 4 - 4 = 0 by decide,
        ih ⟨0, by decide⟩, ih ⟨1, by decide⟩, ih ⟨2, by decide⟩, ih ⟨3, by decide⟩,
        ih ⟨4, by decide⟩,
        hdp ⟨0, by decide⟩, hdp ⟨1, by decide⟩, hdp ⟨2, by decide⟩, hdp ⟨3, by decide⟩,
        hdp ⟨4, by decide⟩,
        convPow, convStep, Vec5.get]

/-- Exact numerator and probability ρ₄ of at most 4 repeats at load 28 -/
def conv10 : Vec5 := convPow 10 (dpVec5 8192 28)

def rho4Num : ℕ := conv10.c0 + conv10.c1 + conv10.c2 + conv10.c3 + conv10.c4

def rho4 : ℝ := (rho4Num : ℝ) / (T : ℝ) ^ 280

lemma card_repeats_le4_gen (m : ℕ) (hm : m ≤ 28) :
    (univ.filter (fun w : Fin 10 → Fin m → Fin T => repeats w ≤ 4)).card =
      (convPow 10 (dpVec5 T m)).c0 + (convPow 10 (dpVec5 T m)).c1 +
      (convPow 10 (dpVec5 T m)).c2 + (convPow 10 (dpVec5 T m)).c3 +
      (convPow 10 (dpVec5 T m)).c4 := by
  have hpart : (univ.filter (fun w : Fin 10 → Fin m → Fin T => repeats w ≤ 4)).card =
      ∑ r : Fin 5, (univ.filter (fun w : Fin 10 → Fin m → Fin T => repeats w = r.1)).card := by
    rw [← card_biUnion]
    · congr 1
      ext w
      simp only [mem_filter, mem_univ, true_and, mem_biUnion]
      constructor
      · intro h; exact ⟨⟨repeats w, by omega⟩, rfl⟩
      · rintro ⟨r, hr⟩; omega
    · intro r₁ _ r₂ _ hne
      dsimp only [Function.onFun]
      rw [Finset.disjoint_left]
      intro w h₁ h₂
      apply hne
      exact Fin.ext ((mem_filter.mp h₁).2.symm.trans (mem_filter.mp h₂).2)
  rw [hpart]
  have hconv_r : ∀ r : Fin 5,
      (univ.filter (fun w : Fin 10 → Fin m → Fin T => repeats w = r.1)).card =
        (convPow 10 (dpVec5 T m)).get r := fun r => card_conv_eq_convPow m hm 10 r
  simp_rw [hconv_r]
  rw [Fin.sum_univ_five]
  simp [Vec5.get, add_assoc]

theorem repeats_le4_prob :
    (𝔼 w : Fin 10 → Fin 28 → Fin T, if repeats w ≤ 4 then (1 : ℝ) else 0) = rho4 := by
  rw [Fintype.expect_eq_sum_div_card, sum_boole]
  have hcard : (Fintype.card (Fin 10 → Fin 28 → Fin T) : ℝ) = (T : ℝ) ^ 280 := by
    simp only [Fintype.card_fun, Fintype.card_fin, Nat.cast_pow]
    rw [← pow_mul]
  rw [hcard]
  have hnum : (univ.filter (fun w : Fin 10 → Fin 28 → Fin T => repeats w ≤ 4)).card = rho4Num := by
    refine (card_repeats_le4_gen 28 le_rfl).trans ?_
    rw [T_def]
    rfl
  rw [hnum]
  rfl

lemma rho4_nonneg : 0 ≤ rho4 := by
  rw [← repeats_le4_prob]
  exact expect_nonneg fun _ _ => by split <;> norm_num

lemma rho4_le_one : rho4 ≤ 1 := by
  rw [← repeats_le4_prob]
  exact expect_le univ_nonempty fun _ _ => by split <;> norm_num

/-- Product inequalities relating binX to repeats -/
theorem binX_lower {m : ℕ} (hm : 0 < m) (w : Fin 10 → Fin m → Fin T) :
    (1 - (repeats w : ℝ) / m) * v m ≤ binX w := by
  have hmR : (0 : ℝ) < m := Nat.cast_pos.mpr hm
  have hle (r : Fin 10) : ((univ.image (w r)).card : ℝ) / m ≤ 1 :=
    (div_le_one hmR).mpr (by exact_mod_cast card_image_le_m (w r))
  have hd := product_defect (fun r : Fin 10 => ((univ.image (w r)).card : ℝ) / m) univ
    (fun r _ => div_nonneg (Nat.cast_nonneg _) hmR.le) (fun r _ => hle r)
  rw [prod_div_distrib, prod_const, card_univ, Fintype.card_fin] at hd
  have hsum : (∑ r : Fin 10, (1 - ((univ.image (w r)).card : ℝ) / m)) = (repeats w : ℝ) / m := by
    unfold repeats rep1
    rw [Nat.cast_sum, div_eq_mul_inv, sum_mul]
    apply sum_congr rfl
    intro r _
    rw [← div_eq_mul_inv, Nat.cast_sub (card_image_le_m (w r)), sub_div, div_self hmR.ne']
  rw [hsum] at hd
  unfold binX v
  have hmul := mul_le_mul_of_nonneg_right (show 1 - (repeats w : ℝ) / m ≤
      (∏ r : Fin 10, ((univ.image (w r)).card : ℝ)) / (m : ℝ) ^ 10 by linarith)
    (div_nonneg (pow_nonneg (Nat.cast_nonneg m) 10) D_pos.le)
  have hcancel : ((∏ r : Fin 10, ((univ.image (w r)).card : ℝ)) / (m : ℝ) ^ 10) *
      ((m : ℝ) ^ 10 / D) = (∏ r : Fin 10, ((univ.image (w r)).card : ℝ)) / D := by
    have hm10 : (m : ℝ) ^ 10 ≠ 0 := pow_ne_zero 10 hmR.ne'
    field_simp
  rwa [hcancel] at hmul

theorem binX_upper {m : ℕ} (hm : 0 < m) (w : Fin 10 → Fin m → Fin T) :
    binX w ≤ (1 - 1 / (m : ℝ)) ^ repeats w * v m := by
  have hmR : (0 : ℝ) < m := Nat.cast_pos.mpr hm
  have hm1 : (1 : ℝ) ≤ m := by exact_mod_cast hm
  have hfactor (r : Fin 10) :
      ((univ.image (w r)).card : ℝ) / m ≤ (1 - 1 / (m : ℝ)) ^ rep1 (w r) := by
    have heq : ((univ.image (w r)).card : ℝ) / m = 1 - (rep1 (w r) : ℝ) * (1 / (m : ℝ)) := by
      unfold rep1
      rw [Nat.cast_sub (card_image_le_m (w r))]
      field_simp
      ring
    rw [heq]
    exact bernoulli_sub (1 / (m : ℝ)) (by positivity) ((div_le_one hmR).mpr hm1) (rep1 (w r))
  have hprod := prod_le_prod_nn (s := (univ : Finset (Fin 10)))
    (fun r _ => div_nonneg (Nat.cast_nonneg _) hmR.le)
    (fun r _ => hfactor r)
  rw [prod_div_distrib, prod_const, card_univ, Fintype.card_fin, prod_pow_eq_pow_sum] at hprod
  unfold binX v repeats
  have hmul := mul_le_mul_of_nonneg_right hprod
    (div_nonneg (pow_nonneg (Nat.cast_nonneg m) 10) D_pos.le)
  have hcancel : ((∏ r : Fin 10, ((univ.image (w r)).card : ℝ)) / (m : ℝ) ^ 10) *
      ((m : ℝ) ^ 10 / D) = (∏ r : Fin 10, ((univ.image (w r)).card : ℝ)) / D := by
    have hm10 : (m : ℝ) ^ 10 ≠ 0 := pow_ne_zero 10 hmR.ne'
    field_simp
  rwa [hcancel] at hmul

/-- First-occurrence repeat indicator for sequential union bound at load 29 -/
def isRep {n : ℕ} (w : Fin n → Fin T) (k : Fin n) : Prop :=
  ∃ i : Fin n, i < k ∧ w i = w k

instance {n : ℕ} (w : Fin n → Fin T) (k : Fin n) : Decidable (isRep w k) :=
  inferInstanceAs (Decidable (∃ i : Fin n, i < k ∧ w i = w k))

lemma image_snoc {n : ℕ} (w : Fin n → Fin T) (x : Fin T) :
    univ.image (Fin.snoc w x : Fin (n + 1) → Fin T) = insert x (univ.image w) := by
  ext t
  simp only [mem_image, mem_univ, true_and, mem_insert]
  constructor
  · rintro ⟨k, rfl⟩
    refine Fin.lastCases ?_ ?_ k
    · left; simp
    · intro j; right; exact ⟨j, by simp⟩
  · rintro (rfl | ⟨j, rfl⟩)
    · exact ⟨Fin.last n, by simp⟩
    · exact ⟨j.castSucc, by simp⟩

lemma isRep_snoc_castSucc {n : ℕ} (w : Fin n → Fin T) (x : Fin T) (k : Fin n) :
    isRep (Fin.snoc w x : Fin (n + 1) → Fin T) k.castSucc ↔ isRep w k := by
  unfold isRep
  constructor
  · rintro ⟨i, hi, heq⟩
    refine Fin.lastCases ?_ ?_ i hi heq
    · intro hlt; exact absurd hlt (not_lt_of_ge (Fin.le_last _))
    · intro j hj heq'
      simp only [Fin.snoc_castSucc] at heq'
      exact ⟨j, Fin.castSucc_lt_castSucc_iff.mp hj, heq'⟩
  · rintro ⟨j, hj, heq⟩
    exact ⟨j.castSucc, Fin.castSucc_lt_castSucc_iff.mpr hj, by simp [heq]⟩

lemma isRep_snoc_last {n : ℕ} (w : Fin n → Fin T) (x : Fin T) :
    isRep (Fin.snoc w x : Fin (n + 1) → Fin T) (Fin.last n) ↔ x ∈ univ.image w := by
  unfold isRep
  simp only [mem_image, mem_univ, true_and]
  constructor
  · rintro ⟨i, hi, heq⟩
    refine Fin.lastCases ?_ ?_ i hi heq
    · intro hlt; exact absurd hlt (lt_irrefl _)
    · intro j _ heq'
      simp only [Fin.snoc_castSucc, Fin.snoc_last] at heq'
      exact ⟨j, heq'⟩
  · rintro ⟨j, heq⟩
    exact ⟨j.castSucc, Fin.castSucc_lt_last j, by simp [heq]⟩

lemma rep1_eq_card_isRep {n : ℕ} (w : Fin n → Fin T) :
    rep1 w = (univ.filter (isRep w)).card := by
  induction n with
  | zero =>
    simp [rep1]
  | succ n ih =>
    have hsnoc : Fin.snoc (Fin.init w) (w (Fin.last n)) = w := Fin.snoc_init_self w
    rw [← hsnoc]
    set w0 := Fin.init w
    set x := w (Fin.last n)
    have hrep : rep1 (Fin.snoc w0 x : Fin (n + 1) → Fin T) =
        rep1 w0 + if x ∈ univ.image w0 then 1 else 0 := by
      unfold rep1
      rw [image_snoc]
      have hle := card_image_le_m w0
      by_cases hx : x ∈ univ.image w0
      · rw [insert_eq_of_mem hx, ite_eq_left hx]; omega
      · rw [card_insert_of_notMem hx, ite_eq_right hx]; omega
    have hcard : (univ.filter (isRep (Fin.snoc w0 x : Fin (n + 1) → Fin T))).card =
        (univ.filter (isRep w0)).card + if x ∈ univ.image w0 then 1 else 0 := by
      simp only [card_filter, Fin.sum_univ_castSucc, isRep_snoc_castSucc, isRep_snoc_last]
    rw [hrep, hcard, ih w0]

lemma split_snoc {n : ℕ} (g : (Fin (n + 1) → Fin T) → ℝ) :
    (𝔼 w, g w) = 𝔼 w : Fin n → Fin T, 𝔼 x : Fin T, g (Fin.snoc w x) := by
  rw [← expect_product' univ univ (fun w x => g (Fin.snoc w x)), univ_product_univ]
  let e : (Fin n → Fin T) × Fin T ≃ (Fin (n + 1) → Fin T) :=
    { toFun := fun p => Fin.snoc p.1 p.2
      invFun := fun w => (Fin.init w, w (Fin.last n))
      left_inv := fun ⟨w, x⟩ => Prod.ext (by simp) (by simp)
      right_inv := fun w => Fin.snoc_init_self w }
  exact (Fintype.expect_equiv e _ _ (fun _ => rfl)).symm

/-- Sequential conditional bound on simultaneous repeat events in one row -/
lemma seq_isRep_bound {n : ℕ} (A : Finset (Fin n)) :
    (𝔼 w : Fin n → Fin T, ∏ k ∈ A, if isRep w k then (1 : ℝ) else 0) ≤
      ∏ k ∈ A, (k.1 : ℝ) / T := by
  induction n with
  | zero =>
    have hA : A = ∅ := eq_empty_of_isEmpty A
    subst hA
    simp
  | succ n ih =>
    rw [split_snoc]
    let A0 : Finset (Fin n) := univ.filter fun j => j.castSucc ∈ A
    have hprod_noLast (w : Fin n → Fin T) (x : Fin T) (hlast : Fin.last n ∉ A) :
        (∏ k ∈ A, if isRep (Fin.snoc w x : Fin (n + 1) → Fin T) k then (1 : ℝ) else 0) =
          ∏ j ∈ A0, if isRep w j then (1 : ℝ) else 0 := by
      refine Finset.prod_bij (fun k hk => ⟨k.1, by
        have hne : k ≠ Fin.last n := fun h => hlast (h ▸ hk)
        have hlt : k.1 < n + 1 := k.2
        have hne' : k.1 ≠ n := fun h => hne (Fin.ext h)
        omega⟩) ?_ ?_ ?_ ?_
      · intro k hk
        have hne : k ≠ Fin.last n := fun h => hlast (h ▸ hk)
        have hlt : k.1 < n := by have := k.2; have : k.1 ≠ n := fun h => hne (Fin.ext h); omega
        simp only [A0, mem_filter, mem_univ, true_and]
        have : (⟨k.1, hlt⟩ : Fin n).castSucc = k := Fin.ext rfl
        rwa [this]
      · intro k₁ _ k₂ _ hEq
        simp only [Fin.mk.injEq] at hEq; exact Fin.ext hEq
      · intro j hj
        refine ⟨j.castSucc, (mem_filter.mp hj).2, Fin.ext rfl⟩
      · intro k hk
        have hne : k ≠ Fin.last n := fun h => hlast (h ▸ hk)
        have hlt : k.1 < n := by have := k.2; have : k.1 ≠ n := fun h => hne (Fin.ext h); omega
        have hcast : (⟨k.1, hlt⟩ : Fin n).castSucc = k := Fin.ext rfl
        conv_lhs => rw [← hcast]
        simp only [isRep_snoc_castSucc]
    have hprod_A0_val (hlast : Fin.last n ∉ A) :
        (∏ k ∈ A, (k.1 : ℝ) / T) = ∏ j ∈ A0, (j.1 : ℝ) / T := by
      refine Finset.prod_bij (fun k hk => ⟨k.1, by
        have hne : k ≠ Fin.last n := fun h => hlast (h ▸ hk)
        have hlt : k.1 < n + 1 := k.2
        have hne' : k.1 ≠ n := fun h => hne (Fin.ext h)
        omega⟩) ?_ ?_ ?_ ?_
      · intro k hk
        have hne : k ≠ Fin.last n := fun h => hlast (h ▸ hk)
        have hlt : k.1 < n := by have := k.2; have : k.1 ≠ n := fun h => hne (Fin.ext h); omega
        simp only [A0, mem_filter, mem_univ, true_and]
        have : (⟨k.1, hlt⟩ : Fin n).castSucc = k := Fin.ext rfl
        rwa [this]
      · intro k₁ _ k₂ _ hEq
        simp only [Fin.mk.injEq] at hEq; exact Fin.ext hEq
      · intro j hj
        refine ⟨j.castSucc, (mem_filter.mp hj).2, Fin.ext rfl⟩
      · intro k _; rfl
    by_cases hlast : Fin.last n ∈ A
    · have hAerase : Fin.last n ∉ A.erase (Fin.last n) := notMem_erase _ _
      have hA0eq : (univ.filter fun j : Fin n => j.castSucc ∈ A.erase (Fin.last n)) = A0 := by
        ext j
        simp only [A0, mem_filter, mem_univ, true_and, mem_erase]
        exact ⟨fun h => h.2, fun h => ⟨(Fin.castSucc_lt_last j).ne, h⟩⟩
      have hstep (w : Fin n → Fin T) :
          (𝔼 x : Fin T, ∏ k ∈ A, if isRep (Fin.snoc w x : Fin (n + 1) → Fin T) k then (1 : ℝ) else 0) ≤
            ((n : ℝ) / T) * ∏ j ∈ A0, if isRep w j then (1 : ℝ) else 0 := by
        have hsplit_p (x : Fin T) :
            (∏ k ∈ A, if isRep (Fin.snoc w x : Fin (n + 1) → Fin T) k then (1 : ℝ) else 0) =
              (if x ∈ univ.image w then (1 : ℝ) else 0) *
                ∏ j ∈ A0, if isRep w j then (1 : ℝ) else 0 := by
          rw [← mul_prod_erase A _ hlast]
          simp only [isRep_snoc_last]
          congr 1
          have hno : ∀ (B : Finset (Fin (n + 1))), Fin.last n ∉ B →
              (∏ k ∈ B, if isRep (Fin.snoc w x : Fin (n + 1) → Fin T) k then (1 : ℝ) else 0) =
                ∏ j ∈ univ.filter (fun j : Fin n => j.castSucc ∈ B),
                  if isRep w j then (1 : ℝ) else 0 := by
            intro B hB
            refine Finset.prod_bij (fun k hk => ⟨k.1, by
              have hne : k ≠ Fin.last n := fun h => hB (h ▸ hk)
              have hlt : k.1 < n + 1 := k.2
              have hne' : k.1 ≠ n := fun h => hne (Fin.ext h)
              omega⟩) ?_ ?_ ?_ ?_
            · intro k hk
              have hne : k ≠ Fin.last n := fun h => hB (h ▸ hk)
              have hlt : k.1 < n := by have := k.2; have : k.1 ≠ n := fun h => hne (Fin.ext h); omega
              simp only [mem_filter, mem_univ, true_and]
              have : (⟨k.1, hlt⟩ : Fin n).castSucc = k := Fin.ext rfl
              rwa [this]
            · intro k₁ _ k₂ _ hEq; simp only [Fin.mk.injEq] at hEq; exact Fin.ext hEq
            · intro j hj; exact ⟨j.castSucc, (mem_filter.mp hj).2, Fin.ext rfl⟩
            · intro k hk
              have hne : k ≠ Fin.last n := fun h => hB (h ▸ hk)
              have hlt : k.1 < n := by have := k.2; have : k.1 ≠ n := fun h => hne (Fin.ext h); omega
              have hcast : (⟨k.1, hlt⟩ : Fin n).castSucc = k := Fin.ext rfl
              conv_lhs => rw [← hcast]
              simp only [isRep_snoc_castSucc]
          rw [hno (A.erase (Fin.last n)) hAerase, hA0eq]
        simp_rw [hsplit_p]
        rw [← expect_mul]
        apply mul_le_mul_of_nonneg_right _ (prod_nonneg fun _ _ => by split <;> norm_num)
        rw [Fintype.expect_eq_sum_div_card, sum_boole, filter_mem_eq_inter, univ_inter,
          Fintype.card_fin]
        exact div_le_div_of_nonneg_right (by exact_mod_cast card_image_le_m w) T_pos.le
      refine (expect_le_expect fun w _ => hstep w).trans ?_
      rw [← mul_expect]
      refine (mul_le_mul_of_nonneg_left (ih A0) (by positivity)).trans ?_
      rw [← mul_prod_erase A _ hlast]
      simp only [Fin.val_last]
      apply mul_le_mul_of_nonneg_left _ (by positivity)
      have hval : (∏ k ∈ A.erase (Fin.last n), (k.1 : ℝ) / T) = ∏ j ∈ A0, (j.1 : ℝ) / T := by
        rw [← hA0eq]
        refine Finset.prod_bij (fun k hk => ⟨k.1, by
          have hne : k ≠ Fin.last n := (mem_erase.mp hk).1
          have hlt : k.1 < n + 1 := k.2
          have hne' : k.1 ≠ n := fun h => hne (Fin.ext h)
          omega⟩) ?_ ?_ ?_ ?_
        · intro k hk
          have hne : k ≠ Fin.last n := (mem_erase.mp hk).1
          have hlt : k.1 < n := by have := k.2; have : k.1 ≠ n := fun h => hne (Fin.ext h); omega
          simp only [mem_filter, mem_univ, true_and]
          have : (⟨k.1, hlt⟩ : Fin n).castSucc = k := Fin.ext rfl
          rwa [this]
        · intro k₁ _ k₂ _ hEq; simp only [Fin.mk.injEq] at hEq; exact Fin.ext hEq
        · intro j hj; exact ⟨j.castSucc, (mem_filter.mp hj).2, Fin.ext rfl⟩
        · intro k _; rfl
      rw [hval]
    · simp_rw [hprod_noLast _ _ hlast, Fintype.expect_const, hprod_A0_val hlast]
      exact ih A0

/-- Elementary symmetric polynomial upper bound: k! * e_k(a) ≤ (∑ a)^k -/
lemma elemSymm_le {A : Type} [Fintype A] [DecidableEq A] (a : A → ℝ) (ha : ∀ u, 0 ≤ a u) (k : ℕ) :
    (k.factorial : ℝ) * (∑ S ∈ (univ : Finset A).powersetCard k, ∏ u ∈ S, a u) ≤
      (∑ u : A, a u) ^ k := by
  induction k with
  | zero =>
    simp
  | succ k ih =>
    have hstep : ((k + 1 : ℕ) : ℝ) * (∑ S ∈ (univ : Finset A).powersetCard (k + 1), ∏ u ∈ S, a u) ≤
        (∑ S ∈ (univ : Finset A).powersetCard k, ∏ u ∈ S, a u) * (∑ u : A, a u) := by
      have h1 : ∀ S ∈ (univ : Finset A).powersetCard (k + 1),
          ((k + 1 : ℕ) : ℝ) * (∏ u ∈ S, a u) =
            ∑ x ∈ S, a x * (∏ u ∈ S.erase x, a u) := by
        intro S hS
        have hcard : S.card = k + 1 := (mem_powersetCard.mp hS).2
        have hterm : ∀ x ∈ S, a x * (∏ u ∈ S.erase x, a u) = ∏ u ∈ S, a u :=
          fun x hx => mul_prod_erase S a hx
        rw [sum_congr rfl hterm, sum_const, hcard, nsmul_eq_mul]
      rw [mul_sum, sum_congr rfl h1]
      have hdouble :
          (∑ S ∈ (univ : Finset A).powersetCard (k + 1), ∑ x ∈ S, a x * ∏ u ∈ S.erase x, a u) =
            ∑ T ∈ (univ : Finset A).powersetCard k, ∑ x ∈ univ.filter (· ∉ T), a x * ∏ u ∈ T, a u := by
        rw [sum_sigma', sum_sigma']
        refine Finset.sum_bij (fun p _ => ⟨p.1.erase p.2, p.2⟩) ?_ ?_ ?_ ?_
        · intro ⟨S, x⟩ hp
          simp only [mem_sigma, mem_powersetCard, subset_univ, true_and] at hp
          simp only [mem_sigma, mem_powersetCard, subset_univ, true_and, mem_filter, mem_univ,
            notMem_erase, not_false_eq_true, and_true]
          rw [card_erase_of_mem hp.2, hp.1]; omega
        · intro ⟨S₁, x₁⟩ hp₁ ⟨S₂, x₂⟩ hp₂ hEq
          simp only [Sigma.mk.inj_iff, heq_eq_eq] at hEq
          rcases hEq with ⟨hEr, rfl⟩
          simp only [mem_sigma] at hp₁ hp₂
          have hS : S₁ = S₂ := by
            rw [← insert_erase hp₁.2, ← insert_erase hp₂.2, hEr]
          subst hS; rfl
        · intro ⟨T, x⟩ hp
          simp only [mem_sigma, mem_powersetCard, subset_univ, true_and, mem_filter, mem_univ] at hp
          refine ⟨⟨insert x T, x⟩, ?_, ?_⟩
          · simp only [mem_sigma, mem_powersetCard, subset_univ, true_and, mem_insert_self, and_true]
            rw [card_insert_of_notMem hp.2, hp.1]
          · simp [erase_insert hp.2]
        · intro ⟨S, x⟩ _; rfl
      rw [hdouble, sum_mul]
      apply sum_le_sum
      intro T _
      rw [mul_comm, sum_mul]
      exact sum_le_sum_of_subset_of_nonneg (subset_univ _)
        (fun x _ _ => mul_nonneg (ha x) (prod_nonneg fun u _ => ha u))
    rw [Nat.factorial_succ, Nat.cast_mul, mul_assoc, pow_succ]
    calc (k + 1 : ℕ) * ((k.factorial : ℝ) * ∑ S ∈ (univ : Finset A).powersetCard (k + 1), ∏ u ∈ S, a u)
        = (k.factorial : ℝ) * ((k + 1 : ℕ) * ∑ S ∈ (univ : Finset A).powersetCard (k + 1), ∏ u ∈ S, a u) := by ring
      _ ≤ (k.factorial : ℝ) * ((∑ S ∈ (univ : Finset A).powersetCard k, ∏ u ∈ S, a u) * ∑ u : A, a u) :=
          mul_le_mul_of_nonneg_left hstep (by positivity)
      _ = ((k.factorial : ℝ) * ∑ S ∈ (univ : Finset A).powersetCard k, ∏ u ∈ S, a u) * ∑ u : A, a u := by ring
      _ ≤ (∑ u : A, a u) ^ k * ∑ u : A, a u :=
          mul_le_mul_of_nonneg_right ih (sum_nonneg fun u _ => ha u)

/-- Union bound R = [10 * choose(29, 2) / T]^9 / 9! for ≥ 9 repeats in 29 draws -/
def R : ℝ := (10 * (Nat.choose 29 2 : ℝ) / T) ^ 9 / (Nat.factorial 9 : ℝ)

lemma R_nonneg : 0 ≤ R := by unfold R; positivity

lemma indicator_le_sum_powersetCard {A : Type} [Fintype A] [DecidableEq A]
    (p : A → Prop) [DecidablePred p] (k : ℕ) :
    (if k ≤ (univ.filter p).card then (1 : ℝ) else 0) ≤
      ∑ S ∈ (univ : Finset A).powersetCard k, ∏ u ∈ S, if p u then (1 : ℝ) else 0 := by
  by_cases hk : k ≤ (univ.filter p).card
  · rw [ite_eq_left hk]
    obtain ⟨S, hSsub, hScard⟩ := exists_subset_card_eq hk
    have hSmem : S ∈ (univ : Finset A).powersetCard k :=
      mem_powersetCard.mpr ⟨subset_univ _, hScard⟩
    have hSprod : (∏ u ∈ S, if p u then (1 : ℝ) else 0) = 1 :=
      prod_eq_one fun u hu => ite_eq_left (mem_filter.mp (hSsub hu)).2
    calc (1 : ℝ) = ∏ u ∈ S, if p u then (1 : ℝ) else 0 := hSprod.symm
      _ ≤ ∑ S ∈ (univ : Finset A).powersetCard k, ∏ u ∈ S, if p u then (1 : ℝ) else 0 :=
        single_le_sum (f := fun T' : Finset A => ∏ u ∈ T', if p u then (1 : ℝ) else 0)
          (fun _ _ => prod_nonneg fun _ _ => by split_ifs <;> norm_num) hSmem
  · rw [ite_eq_right hk]
    exact sum_nonneg fun _ _ => prod_nonneg fun _ _ => by split_ifs <;> norm_num

theorem repeats29_ge9_prob :
    (𝔼 w : Fin 10 → Fin 29 → Fin T, if 9 ≤ repeats w then (1 : ℝ) else 0) ≤ R := by
  let U := Fin 10 × Fin 29
  have hpt (w : Fin 10 → Fin 29 → Fin T) :
      (if 9 ≤ repeats w then (1 : ℝ) else 0) ≤
        ∑ S ∈ (univ : Finset U).powersetCard 9,
          ∏ u ∈ S, if isRep (w u.1) u.2 then (1 : ℝ) else 0 := by
    have hcard : (univ.filter fun u : U => isRep (w u.1) u.2).card = repeats w := by
      unfold repeats
      simp_rw [rep1_eq_card_isRep]
      rw [card_filter, Fintype.sum_prod_type]
      apply sum_congr rfl
      intro r _
      rw [card_filter]
    rw [← hcard]
    exact indicator_le_sum_powersetCard (fun u : U => isRep (w u.1) u.2) 9
  refine (expect_le_expect fun w _ => hpt w).trans ?_
  rw [expect_sum_comm]
  have hSbound (S : Finset U) :
      (𝔼 w : Fin 10 → Fin 29 → Fin T, ∏ u ∈ S, if isRep (w u.1) u.2 then (1 : ℝ) else 0) ≤
        ∏ u ∈ S, (u.2.1 : ℝ) / T := by
    let fiberS (r : Fin 10) : Finset (Fin 29) := univ.filter fun k => (r, k) ∈ S
    have hfactor (w : Fin 10 → Fin 29 → Fin T) :
        (∏ u ∈ S, if isRep (w u.1) u.2 then (1 : ℝ) else 0) =
          ∏ r : Fin 10, ∏ k ∈ fiberS r, if isRep (w r) k then (1 : ℝ) else 0 := by
      rw [← prod_fiberwise_of_maps_to (g := Prod.fst) (t := (univ : Finset (Fin 10)))
        (fun _ _ => mem_univ _)]
      apply prod_congr rfl
      intro r _
      refine Finset.prod_bij (fun u _ => u.2) ?_ ?_ ?_ ?_
      · intro ⟨r', k⟩ hu
        have hr' : r' = r := (mem_filter.mp hu).2
        subst hr'
        exact mem_filter.mpr ⟨mem_univ _, (mem_filter.mp hu).1⟩
      · intro ⟨r₁, k₁⟩ hu₁ ⟨r₂, k₂⟩ hu₂ hEq
        have hr₁ := (mem_filter.mp hu₁).2
        have hr₂ := (mem_filter.mp hu₂).2
        exact Prod.ext (hr₁.trans hr₂.symm) hEq
      · intro k hk
        exact ⟨(r, k), mem_filter.mpr ⟨(mem_filter.mp hk).2, rfl⟩, rfl⟩
      · intro ⟨r', k⟩ hu
        have hr' : r' = r := (mem_filter.mp hu).2
        subst hr'; rfl
    have hfactorR : (∏ u ∈ S, (u.2.1 : ℝ) / T) = ∏ r : Fin 10, ∏ k ∈ fiberS r, (k.1 : ℝ) / T := by
      rw [← prod_fiberwise_of_maps_to (g := Prod.fst) (t := (univ : Finset (Fin 10)))
        (fun _ _ => mem_univ _)]
      apply prod_congr rfl
      intro r _
      refine Finset.prod_bij (fun u _ => u.2) ?_ ?_ ?_ ?_
      · intro ⟨r', k⟩ hu
        have hr' : r' = r := (mem_filter.mp hu).2
        subst hr'
        exact mem_filter.mpr ⟨mem_univ _, (mem_filter.mp hu).1⟩
      · intro ⟨r₁, k₁⟩ hu₁ ⟨r₂, k₂⟩ hu₂ hEq
        exact Prod.ext ((mem_filter.mp hu₁).2.trans (mem_filter.mp hu₂).2.symm) hEq
      · intro k hk
        exact ⟨(r, k), mem_filter.mpr ⟨(mem_filter.mp hk).2, rfl⟩, rfl⟩
      · intro _ _; rfl
    simp_rw [hfactor]
    rw [prod_mean (fun r (v : Fin 29 → Fin T) => ∏ k ∈ fiberS r, if isRep v k then (1 : ℝ) else 0),
      hfactorR]
    exact prod_le_prod_nn (fun r _ => expect_nonneg fun _ _ => prod_nonneg fun _ _ => by split <;> norm_num)
      (fun r _ => seq_isRep_bound (fiberS r))
  refine (sum_le_sum fun S _ => hSbound S).trans ?_
  have helem := elemSymm_le (fun u : U => (u.2.1 : ℝ) / T) (fun _ => by positivity) 9
  have hsumU : (∑ u : U, (u.2.1 : ℝ) / T) = 10 * (Nat.choose 29 2 : ℝ) / T := by
    rw [Fintype.sum_prod_type]
    have hinner : (∑ k : Fin 29, (k.1 : ℝ) / T) = (Nat.choose 29 2 : ℝ) / T := by
      simp_rw [div_eq_mul_inv, ← sum_mul]
      rw [Fin.sum_univ_eq_sum_range (fun k => (k : ℝ)) 29, ← Nat.cast_sum,
        Finset.sum_range_id, Nat.choose_two_right]
    simp_rw [hinner, sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul]
    ring
  rw [hsumU] at helem
  unfold R
  rw [le_div_iff₀ (by positivity : (0 : ℝ) < Nat.factorial 9)]
  linarith

/-- Restrict j ≥ 29 leaf draws to the first 29 draws -/
def first29 {j : ℕ} (hj : 29 ≤ j) (w : Fin 10 → Fin j → Fin T) : Fin 10 → Fin 29 → Fin T :=
  fun r k => w r ⟨k.1, by omega⟩

lemma binX_first29_le {j : ℕ} (hj : 29 ≤ j) (w : Fin 10 → Fin j → Fin T) :
    binX (first29 hj w) ≤ binX w := by
  unfold binX first29
  apply div_le_div_of_nonneg_right _ D_pos.le
  apply prod_le_prod_nn (fun _ _ => Nat.cast_nonneg _)
  intro r _
  apply Nat.cast_le.mpr
  apply card_le_card
  intro t ht
  rcases mem_image.mp ht with ⟨k, _, rfl⟩
  exact mem_image.mpr ⟨⟨k.1, by omega⟩, mem_univ _, rfl⟩

lemma first29_ge9_prob {j : ℕ} (hj : 29 ≤ j) :
    (𝔼 w : Fin 10 → Fin j → Fin T, if 9 ≤ repeats (first29 hj w) then (1 : ℝ) else 0) ≤ R := by
  have heq : (𝔼 w : Fin 10 → Fin j → Fin T, if 9 ≤ repeats (first29 hj w) then (1 : ℝ) else 0) =
      𝔼 w : Fin 10 → Fin 29 → Fin T, if 9 ≤ repeats w then (1 : ℝ) else 0 := by
    let e : (Fin 10 → Fin j → Fin T) ≃
        (Fin 10 → Fin 29 → Fin T) × (Fin 10 → Fin (j - 29) → Fin T) :=
      { toFun := fun w => (first29 hj w, fun r k => w r ⟨29 + k.1, by omega⟩)
        invFun := fun p r k =>
          if hk : k.1 < 29 then p.1 r ⟨k.1, hk⟩ else p.2 r ⟨k.1 - 29, by omega⟩
        left_inv := fun w => by
          funext r k
          by_cases hk : k.1 < 29
          · simp [first29, dite_eq_left hk]
          · simp only [dite_eq_right hk]
            exact congrArg (w r) (Fin.ext (by dsimp; omega))
        right_inv := fun p => by
          apply Prod.ext
          · funext r k; simp [first29]
          · funext r k
            have hnot : ¬ (29 + k.1 < 29) := by omega
            simp only [dite_eq_right hnot]
            exact congrArg (p.2 r) (Fin.ext (by dsimp; omega)) }
    calc (𝔼 w : Fin 10 → Fin j → Fin T, if 9 ≤ repeats (first29 hj w) then (1 : ℝ) else 0)
        = 𝔼 p : (Fin 10 → Fin 29 → Fin T) × (Fin 10 → Fin (j - 29) → Fin T),
            if 9 ≤ repeats p.1 then (1 : ℝ) else 0 :=
          Fintype.expect_equiv e _ _ (fun _ => rfl)
      _ = 𝔼 w₁ : Fin 10 → Fin 29 → Fin T, 𝔼 _w₂ : Fin 10 → Fin (j - 29) → Fin T,
            if 9 ≤ repeats w₁ then (1 : ℝ) else 0 := by
          rw [← univ_product_univ, expect_product]
      _ = 𝔼 w₁ : Fin 10 → Fin 29 → Fin T, if 9 ≤ repeats w₁ then (1 : ℝ) else 0 := by
          simp_rw [Fintype.expect_const]
  rw [heq]
  exact repeats29_ge9_prob

end ForsReversal
