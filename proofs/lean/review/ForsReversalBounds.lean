import ForsReversalPoisson

/-! Binomial mass enclosures, threshold comparisons, aggregation, and the six target inequalities -/
open Finset Real
open scoped BigOperators
noncomputable section
namespace ForsReversal

/-! ### Tail probabilities of the scaled variables X, Y, Z -/

def xTail (c : ℝ) : ℝ :=
  𝔼 a : Assignment, 𝔼 w : Leaves, if c < X a w then (1 : ℝ) else 0

def yTail (c : ℝ) : ℝ :=
  𝔼 a : Assignment, if c < Y (load a) then (1 : ℝ) else 0

def zTail (c : ℝ) : ℝ :=
  𝔼 a : Assignment, if c < Z (load a) then (1 : ℝ) else 0

/-! ### Falling-factorial choose representation and alternating binomial series -/

def descFact (n : ℝ) (k : ℕ) : ℝ := ∏ i ∈ range k, (n - (i : ℝ))

lemma descFactorial_eq_prod (n k : ℕ) :
    n.descFactorial k = ∏ i ∈ range k, (n - i) := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [Nat.descFactorial_succ, prod_range_succ, ih, mul_comm]

lemma choose_eq_descFact_div (n k : ℕ) (hk : k ≤ n) :
    (n.choose k : ℝ) = descFact (n : ℝ) k / (k.factorial : ℝ) := by
  have h1 : (n.descFactorial k : ℝ) = (k.factorial : ℝ) * (n.choose k : ℝ) := by
    exact_mod_cast Nat.descFactorial_eq_factorial_mul_choose n k
  have h2 : (n.descFactorial k : ℝ) = descFact (n : ℝ) k := by
    rw [descFactorial_eq_prod, Nat.cast_prod]
    unfold descFact
    apply prod_congr rfl
    intro i hi
    have hle : i ≤ n := (mem_range.mp hi).le.trans hk
    rw [Nat.cast_sub hle]
  have hfac : (k.factorial : ℝ) ≠ 0 := by positivity
  rw [eq_div_iff hfac, mul_comm, ← h1, h2]

lemma alt_sum_nonneg_gen :
    ∀ m : ℕ, ∀ g : ℕ → ℝ, (∀ k, 0 ≤ g k) → (∀ k, g (k + 1) ≤ g k) →
      0 ≤ ∑ k ∈ range m, (-1 : ℝ) ^ k * g k := by
  intro m
  induction m using Nat.strong_induction_on with
  | _ m ih =>
    intro g hnn hanti
    rcases m with _ | _ | m
    · simp
    · simp [hnn 0]
    · have hsplit : (∑ k ∈ range (m + 2), (-1 : ℝ) ^ k * g k) =
          (g 0 - g 1) + ∑ k ∈ range m, (-1 : ℝ) ^ k * g (k + 2) := by
        rw [show m + 2 = 2 + m by omega, sum_range_add, sum_range_succ, sum_range_one]
        have htail : (∑ x ∈ range m, (-1 : ℝ) ^ (2 + x) * g (2 + x)) =
            ∑ k ∈ range m, (-1 : ℝ) ^ k * g (k + 2) := by
          apply sum_congr rfl
          intro k _
          rw [pow_add, show (-1 : ℝ) ^ 2 = 1 by norm_num, one_mul, add_comm 2 k]
        rw [htail]
        ring
      rw [hsplit]
      have h01 : 0 ≤ g 0 - g 1 := by linarith [hanti 0]
      have hrec := ih m (by omega) (fun k => g (k + 2)) (fun k => hnn (k + 2)) (fun k => hanti (k + 2))
      linarith

lemma binom_term_anti (n : ℕ) (x : ℝ) (hx0 : 0 ≤ x) (hnx : (n : ℝ) * x ≤ 1) (k : ℕ) :
    ((n.choose (k + 1) : ℝ) * x ^ (k + 1)) ≤ (n.choose k : ℝ) * x ^ k := by
  have hch : (n.choose (k + 1) : ℝ) * ((k + 1 : ℕ) : ℝ) = (n.choose k : ℝ) * ((n - k : ℕ) : ℝ) := by
    exact_mod_cast Nat.choose_succ_right_eq n k
  have hkpos : (0 : ℝ) < ((k + 1 : ℕ) : ℝ) := by positivity
  have h1 : (n.choose (k + 1) : ℝ) = (n.choose k : ℝ) * ((n - k : ℕ) : ℝ) / ((k + 1 : ℕ) : ℝ) := by
    rw [eq_div_iff hkpos.ne']; exact hch
  rw [h1, pow_succ]
  have hnk : ((n - k : ℕ) : ℝ) ≤ (n : ℝ) := by exact_mod_cast Nat.sub_le n k
  have hdiv : ((n - k : ℕ) : ℝ) / ((k + 1 : ℕ) : ℝ) ≤ (n : ℝ) := by
    rw [div_le_iff₀ hkpos]
    have h1le : (1 : ℝ) ≤ ((k + 1 : ℕ) : ℝ) := by exact_mod_cast Nat.succ_pos k
    nlinarith [Nat.cast_nonneg (α := ℝ) n]
  have hcoeff : ((n - k : ℕ) : ℝ) / ((k + 1 : ℕ) : ℝ) * x ≤ 1 := by
    calc ((n - k : ℕ) : ℝ) / ((k + 1 : ℕ) : ℝ) * x ≤ (n : ℝ) * x :=
          mul_le_mul_of_nonneg_right hdiv hx0
      _ ≤ 1 := hnx
  have hnn : 0 ≤ (n.choose k : ℝ) * x ^ k := mul_nonneg (Nat.cast_nonneg _) (pow_nonneg hx0 k)
  calc (n.choose k : ℝ) * ((n - k : ℕ) : ℝ) / ((k + 1 : ℕ) : ℝ) * (x ^ k * x)
      = ((n.choose k : ℝ) * x ^ k) * (((n - k : ℕ) : ℝ) / ((k + 1 : ℕ) : ℝ) * x) := by ring
    _ ≤ ((n.choose k : ℝ) * x ^ k) * 1 := mul_le_mul_of_nonneg_left hcoeff hnn
    _ = (n.choose k : ℝ) * x ^ k := mul_one _

lemma one_sub_pow_eq_alt (n : ℕ) (x : ℝ) :
    (1 - x) ^ n = ∑ k ∈ range (n + 1), (-1 : ℝ) ^ k * (n.choose k : ℝ) * x ^ k := by
  have h := add_pow (-x) (1 : ℝ) n
  rw [show -x + 1 = 1 - x by ring] at h
  rw [h]
  apply sum_congr rfl
  intro k _
  rw [one_pow, mul_one, neg_eq_neg_one_mul, mul_pow]
  ring

lemma one_sub_pow_bounds (n : ℕ) (hn : 9 ≤ n) (x : ℝ) (hx0 : 0 ≤ x) (hnx : (n : ℝ) * x ≤ 1) :
    (∑ k ∈ range 8, (-1 : ℝ) ^ k * (n.choose k : ℝ) * x ^ k) ≤ (1 - x) ^ n ∧
    (1 - x) ^ n ≤ (∑ k ∈ range 9, (-1 : ℝ) ^ k * (n.choose k : ℝ) * x ^ k) := by
  let f : ℕ → ℝ := fun k => (n.choose k : ℝ) * x ^ k
  have hf_nn : ∀ k, 0 ≤ f k := fun k => mul_nonneg (Nat.cast_nonneg _) (pow_nonneg hx0 k)
  have hf_anti : ∀ k, f (k + 1) ≤ f k := binom_term_anti n x hx0 hnx
  have hfull : (1 - x) ^ n = ∑ k ∈ range (n + 1), (-1 : ℝ) ^ k * f k := by
    rw [one_sub_pow_eq_alt]
    apply sum_congr rfl
    intro k _; dsimp only [f]; ring
  constructor
  · rw [hfull, show n + 1 = 8 + (n + 1 - 8) by omega, sum_range_add]
    have htail : 0 ≤ ∑ k ∈ range (n + 1 - 8), (-1 : ℝ) ^ (8 + k) * f (8 + k) := by
      have heq : (∑ k ∈ range (n + 1 - 8), (-1 : ℝ) ^ (8 + k) * f (8 + k)) =
          ∑ k ∈ range (n + 1 - 8), (-1 : ℝ) ^ k * f (8 + k) := by
        apply sum_congr rfl
        intro k _
        rw [pow_add, show (-1 : ℝ) ^ 8 = 1 by norm_num, one_mul]
      rw [heq]
      exact alt_sum_nonneg_gen (n + 1 - 8) (fun k => f (8 + k)) (fun k => hf_nn _) (fun k => hf_anti _)
    have hfront : (∑ k ∈ range 8, (-1 : ℝ) ^ k * (n.choose k : ℝ) * x ^ k) =
        ∑ k ∈ range 8, (-1 : ℝ) ^ k * f k := by
      apply sum_congr rfl; intro k _; dsimp only [f]; ring
    linarith
  · rw [hfull, show n + 1 = 9 + (n + 1 - 9) by omega, sum_range_add]
    have htail : ∑ k ∈ range (n + 1 - 9), (-1 : ℝ) ^ (9 + k) * f (9 + k) ≤ 0 := by
      have heq : (∑ k ∈ range (n + 1 - 9), (-1 : ℝ) ^ (9 + k) * f (9 + k)) =
          -(∑ k ∈ range (n + 1 - 9), (-1 : ℝ) ^ k * f (9 + k)) := by
        rw [← sum_neg_distrib]
        apply sum_congr rfl
        intro k _
        rw [pow_add, show (-1 : ℝ) ^ 9 = -1 by norm_num]; ring
      rw [heq]
      linarith [alt_sum_nonneg_gen (n + 1 - 9) (fun k => f (9 + k)) (fun k => hf_nn _) (fun k => hf_anti _)]
    have hfront : (∑ k ∈ range 9, (-1 : ℝ) ^ k * (n.choose k : ℝ) * x ^ k) =
        ∑ k ∈ range 9, (-1 : ℝ) ^ k * f k := by
      apply sum_congr rfl; intro k _; dsimp only [f]; ring
    linarith

/-! ### Exact mass `Q j = L * binomMass j` and falling-factorial enclosures -/

def Q (j : ℕ) : ℝ := (L : ℝ) * binomMass j

lemma Q_nonneg (j : ℕ) : 0 ≤ Q j :=
  mul_nonneg L_pos.le (binomMass_nonneg j)

def QLo (j : ℕ) : ℝ :=
  (L : ℝ) * (descFact (p : ℝ) j / (j.factorial : ℝ)) * (1 / (L : ℝ)) ^ j *
    ∑ k ∈ range 8, (-1 : ℝ) ^ k * (descFact ((p : ℝ) - (j : ℝ)) k / (k.factorial : ℝ)) * (1 / (L : ℝ)) ^ k

def QHi (j : ℕ) : ℝ :=
  (L : ℝ) * (descFact (p : ℝ) j / (j.factorial : ℝ)) * (1 / (L : ℝ)) ^ j *
    ∑ k ∈ range 9, (-1 : ℝ) ^ k * (descFact ((p : ℝ) - (j : ℝ)) k / (k.factorial : ℝ)) * (1 / (L : ℝ)) ^ k

lemma Q_bounds (j : ℕ) (hj : j ≤ 31) : QLo j ≤ Q j ∧ Q j ≤ QHi j := by
  have hp40 : 40 ≤ p := by norm_num [p_def]
  have hjp : j ≤ p := by omega
  have h9 : 9 ≤ p - j := by omega
  have hnx : ((p - j : ℕ) : ℝ) * (1 / (L : ℝ)) ≤ 1 := by
    rw [Nat.cast_sub hjp]
    have hj0 : (0 : ℝ) ≤ (j : ℝ) := Nat.cast_nonneg j
    have hL : (0 : ℝ) < (L : ℝ) := L_pos
    rw [mul_one_div, div_le_one hL]
    have hpL : (p : ℝ) ≤ (L : ℝ) := by norm_num [p_def, L_def]
    linarith
  have hpow := one_sub_pow_bounds (p - j) h9 (1 / (L : ℝ)) (by positivity) hnx
  have hch_p : (p.choose j : ℝ) = descFact (p : ℝ) j / (j.factorial : ℝ) :=
    choose_eq_descFact_div p j hjp
  have hch_pj : ∀ k : ℕ, k ≤ 8 →
      ((p - j).choose k : ℝ) = descFact ((p : ℝ) - (j : ℝ)) k / (k.factorial : ℝ) := by
    intro k hk
    rw [choose_eq_descFact_div (p - j) k (by omega), Nat.cast_sub hjp]
  have hQeq : Q j = (L : ℝ) * (descFact (p : ℝ) j / (j.factorial : ℝ)) * (1 / (L : ℝ)) ^ j *
      (1 - 1 / (L : ℝ)) ^ (p - j) := by
    unfold Q binomMass binomMassGen
    have hLne : (L : ℝ) ≠ 0 := L_pos.ne'
    have hpowL : (L : ℝ) ^ p = (L : ℝ) ^ j * (L : ℝ) ^ (p - j) := by
      rw [← pow_add, Nat.add_sub_of_le hjp]
    have h1m : ((L : ℝ) - 1) / (L : ℝ) = 1 - 1 / (L : ℝ) := by field_simp [hLne]
    rw [hch_p, hpowL, ← h1m, div_pow, one_pow, div_pow]
    field_simp [hLne]
  have hbase_nn : 0 ≤ (L : ℝ) * (descFact (p : ℝ) j / (j.factorial : ℝ)) * (1 / (L : ℝ)) ^ j := by
    rw [← hch_p]
    positivity
  have hsum8 : (∑ k ∈ range 8, (-1 : ℝ) ^ k * ((p - j).choose k : ℝ) * (1 / (L : ℝ)) ^ k) =
      ∑ k ∈ range 8, (-1 : ℝ) ^ k * (descFact ((p : ℝ) - (j : ℝ)) k / (k.factorial : ℝ)) * (1 / (L : ℝ)) ^ k := by
    apply sum_congr rfl
    intro k hk
    rw [hch_pj k (by have := mem_range.mp hk; omega)]
  have hsum9 : (∑ k ∈ range 9, (-1 : ℝ) ^ k * ((p - j).choose k : ℝ) * (1 / (L : ℝ)) ^ k) =
      ∑ k ∈ range 9, (-1 : ℝ) ^ k * (descFact ((p : ℝ) - (j : ℝ)) k / (k.factorial : ℝ)) * (1 / (L : ℝ)) ^ k := by
    apply sum_congr rfl
    intro k hk
    rw [hch_pj k (by have := mem_range.mp hk; omega)]
  rw [hQeq]
  unfold QLo QHi
  rw [← hsum8, ← hsum9]
  exact ⟨mul_le_mul_of_nonneg_left hpow.1 hbase_nn, mul_le_mul_of_nonneg_left hpow.2 hbase_nn⟩

/-! ### Scaled rational enclosures (scaled by `S0 = 1 / 2^193`) -/

irreducible_def S0 : ℝ := 1 / (2 : ℝ) ^ 193

lemma S0_pos : 0 < S0 := by
  rw [S0_def, show (193 : ℕ) = 16 * 12 + 1 by rfl, pow_succ, pow_mul]
  positivity

set_option maxHeartbeats 2000000 in
set_option exponentiation.threshold 2000 in
lemma Q28_enc :
    (1007458232446041 : ℝ) / 10 ^ 15 * S0 ≤ Q 28 ∧
    Q 28 ≤ (1007458232446042 : ℝ) / 10 ^ 15 * S0 := by
  have h := Q_bounds 28 (by omega)
  constructor
  · exact le_trans (by norm_num [QLo, S0_def, descFact, prod_range_succ, sum_range_succ, p_def, L_def, Nat.factorial]) h.1
  · exact le_trans h.2 (by norm_num [QHi, S0_def, descFact, prod_range_succ, sum_range_succ, p_def, L_def, Nat.factorial])

set_option maxHeartbeats 2000000 in
set_option exponentiation.threshold 2000 in
lemma Q29_enc :
    (1085623095280 : ℝ) / 10 ^ 15 * S0 ≤ Q 29 ∧
    Q 29 ≤ (1085623095281 : ℝ) / 10 ^ 15 * S0 := by
  have h := Q_bounds 29 (by omega)
  constructor
  · exact le_trans (by norm_num [QLo, S0_def, descFact, prod_range_succ, sum_range_succ, p_def, L_def, Nat.factorial]) h.1
  · exact le_trans h.2 (by norm_num [QHi, S0_def, descFact, prod_range_succ, sum_range_succ, p_def, L_def, Nat.factorial])

set_option maxHeartbeats 2000000 in
set_option exponentiation.threshold 2000 in
lemma Q30_enc :
    (1130857390 : ℝ) / 10 ^ 15 * S0 ≤ Q 30 ∧
    Q 30 ≤ (1130857391 : ℝ) / 10 ^ 15 * S0 := by
  have h := Q_bounds 30 (by omega)
  constructor
  · exact le_trans (by norm_num [QLo, S0_def, descFact, prod_range_succ, sum_range_succ, p_def, L_def, Nat.factorial]) h.1
  · exact le_trans h.2 (by norm_num [QHi, S0_def, descFact, prod_range_succ, sum_range_succ, p_def, L_def, Nat.factorial])

set_option maxHeartbeats 2000000 in
set_option exponentiation.threshold 2000 in
lemma Q31_enc :
    (1139977 : ℝ) / 10 ^ 15 * S0 ≤ Q 31 ∧
    Q 31 ≤ (1139978 : ℝ) / 10 ^ 15 * S0 := by
  have h := Q_bounds 31 (by omega)
  constructor
  · exact le_trans (by norm_num [QLo, S0_def, descFact, prod_range_succ, sum_range_succ, p_def, L_def, Nat.factorial]) h.1
  · exact le_trans h.2 (by norm_num [QHi, S0_def, descFact, prod_range_succ, sum_range_succ, p_def, L_def, Nat.factorial])

def hMass : ℝ := Q 29 + Q 30 + Q 31

lemma hMass_enc :
    (1086755092647 : ℝ) / 10 ^ 15 * S0 ≤ hMass ∧
    hMass ≤ (1086755092650 : ℝ) / 10 ^ 15 * S0 := by
  unfold hMass
  have h29 := Q29_enc
  have h30 := Q30_enc
  have h31 := Q31_enc
  constructor <;> linarith

/-- Exact integer numerator for ρ = rhoNum / T^280 -/
def rhoNum : ℕ := (∏ k ∈ range 28, (8192 - k)) ^ 10

lemma rho_eq_num_div : rho = (rhoNum : ℝ) / (T : ℝ) ^ 280 := by
  unfold rho
  have hrhoNum : rhoNum = (∏ k ∈ range 28, (T - k)) ^ 10 := by
    unfold rhoNum
    rw [T_def]
  rw [hrhoNum]
  have hprod : (∏ k ∈ range 28, (1 - (k : ℝ) / T)) =
      ((∏ k ∈ range 28, (T - k) : ℕ) : ℝ) / (T : ℝ) ^ 28 := by
    have hpow : (T : ℝ) ^ 28 = ∏ _k ∈ range 28, (T : ℝ) := by rw [prod_const, card_range]
    rw [Nat.cast_prod, hpow, ← prod_div_distrib]
    apply prod_congr rfl
    intro k hk
    have hkle : k ≤ T := (mem_range.mp hk).le.trans (by norm_num [T_def])
    rw [Nat.cast_sub hkle, sub_div, div_self T_pos.ne']
  rw [hprod, div_pow, ← pow_mul, Nat.cast_pow]

set_option exponentiation.threshold 500 in
lemma rho_num_lo_nat : 630058268253 * 8192 ^ 280 ≤ rhoNum * 10 ^ 12 := by decide
set_option exponentiation.threshold 500 in
lemma rho_num_hi_nat : rhoNum * 10 ^ 12 ≤ 630058268254 * 8192 ^ 280 := by decide

lemma rho_enc :
    (630058268253 : ℝ) / 10 ^ 12 ≤ rho ∧ rho ≤ (630058268254 : ℝ) / 10 ^ 12 := by
  rw [rho_eq_num_div, show (280 : ℕ) = 28 * 10 by rfl, pow_mul]
  have hT280 : (0 : ℝ) < ((T : ℝ) ^ 28) ^ 10 := by have := T_pos; positivity
  constructor
  · rw [div_le_div_iff₀ (by norm_num) hT280]
    have h : ((630058268253 * T ^ 280 : ℕ) : ℝ) ≤ ((rhoNum * 10 ^ 12 : ℕ) : ℝ) :=
      Nat.cast_le.mpr (by rw [T_def]; exact rho_num_lo_nat)
    push_cast at h
    rw [show (280 : ℕ) = 28 * 10 by rfl, pow_mul] at h
    linarith
  · rw [div_le_div_iff₀ hT280 (by norm_num)]
    have h : ((rhoNum * 10 ^ 12 : ℕ) : ℝ) ≤ ((630058268254 * T ^ 280 : ℕ) : ℝ) :=
      Nat.cast_le.mpr (by rw [T_def]; exact rho_num_hi_nat)
    push_cast at h
    rw [show (280 : ℕ) = 28 * 10 by rfl, pow_mul] at h
    linarith

set_option exponentiation.threshold 500 in
lemma rho4_num_lo_nat : 999890543208 * 8192 ^ 280 ≤ rho4Num * 10 ^ 12 := by decide
set_option exponentiation.threshold 500 in
lemma rho4_num_hi_nat : rho4Num * 10 ^ 12 ≤ 999890543209 * 8192 ^ 280 := by decide

lemma rho4_enc :
    (999890543208 : ℝ) / 10 ^ 12 ≤ rho4 ∧ rho4 ≤ (999890543209 : ℝ) / 10 ^ 12 := by
  unfold rho4
  rw [show (280 : ℕ) = 28 * 10 by rfl, pow_mul]
  have hT280 : (0 : ℝ) < ((T : ℝ) ^ 28) ^ 10 := by have := T_pos; positivity
  constructor
  · rw [div_le_div_iff₀ (by norm_num) hT280]
    have h : ((999890543208 * T ^ 280 : ℕ) : ℝ) ≤ ((rho4Num * 10 ^ 12 : ℕ) : ℝ) :=
      Nat.cast_le.mpr (by rw [T_def]; exact rho4_num_lo_nat)
    push_cast at h
    rw [show (280 : ℕ) = 28 * 10 by rfl, pow_mul] at h
    linarith
  · rw [div_le_div_iff₀ hT280 (by norm_num)]
    have h : ((rho4Num * 10 ^ 12 : ℕ) : ℝ) ≤ ((999890543209 * T ^ 280 : ℕ) : ℝ) :=
      Nat.cast_le.mpr (by rw [T_def]; exact rho4_num_hi_nat)
    push_cast at h
    rw [show (280 : ℕ) = 28 * 10 by rfl, pow_mul] at h
    linarith

/-! ### Error terms and unified error bound `E_common` -/

def dDiff : ℝ := 1 / (2 : ℝ) ^ 400 + (L : ℝ) * ((L : ℝ) - 1) / 2 * (b 21) ^ 2
def dHi : ℝ := (L : ℝ) * b 32
def dPairs : ℝ := (L : ℝ) * ((L : ℝ) - 1) / 2 * (b 28) ^ 2
def dOther : ℝ := (L : ℝ) * b 11 + 3 * (2 * (p : ℝ) + 2) * (1 / (2 : ℝ) ^ 150)

def E_common : ℝ := dDiff + dHi + dPairs + (Q 28 + hMass) * dOther + hMass * R

lemma dDiff_nn : 0 ≤ dDiff := by
  unfold dDiff
  have : (1 : ℝ) ≤ L := by norm_num [L_def]
  have : 0 ≤ (L : ℝ) - 1 := by linarith
  have : 0 ≤ b 21 := b_nonneg 21
  positivity

lemma dHi_nn : 0 ≤ dHi := by unfold dHi; exact mul_nonneg L_pos.le (b_nonneg 32)

lemma dPairs_nn : 0 ≤ dPairs := by
  unfold dPairs
  have : (1 : ℝ) ≤ L := by norm_num [L_def]
  have : 0 ≤ (L : ℝ) - 1 := by linarith
  have : 0 ≤ b 28 := b_nonneg 28
  positivity

lemma dOther_nn : 0 ≤ dOther := by unfold dOther; exact add_nonneg (mul_nonneg L_pos.le (b_nonneg 11)) (by positivity)

set_option maxHeartbeats 1000000 in
set_option exponentiation.threshold 500 in
lemma dDiff_bound : dDiff ≤ (1 : ℝ) / 10 ^ 15 * S0 := by
  norm_num [dDiff, S0_def, b, L_def, Nat.factorial]

set_option maxHeartbeats 1000000 in
set_option exponentiation.threshold 500 in
lemma dHi_bound : dHi ≤ (1149 : ℝ) / 10 ^ 15 * S0 := by
  norm_num [dHi, S0_def, b, L_def, Nat.factorial]

set_option maxHeartbeats 1000000 in
set_option exponentiation.threshold 500 in
lemma dPairs_bound : dPairs ≤ (1 : ℝ) / 10 ^ 15 * S0 := by
  norm_num [dPairs, S0_def, b, L_def, Nat.factorial]

set_option maxHeartbeats 1000000 in
set_option exponentiation.threshold 500 in
lemma dOther_bound : dOther ≤ (24465 : ℝ) / 10 ^ 15 := by
  norm_num [dOther, b, L_def, p_def, Nat.factorial]

set_option maxHeartbeats 1000000 in
lemma R_bound : R ≤ (4972 : ℝ) / 10 ^ 12 := by
  norm_num [R, T_def, Nat.choose, Nat.factorial]

lemma E_common_bound : E_common ≤ (31250 : ℝ) / 10 ^ 15 * S0 := by
  unfold E_common
  have hQ28 := Q28_enc.2
  have hh := hMass_enc.2
  have hdd := dDiff_bound
  have hdh := dHi_bound
  have hdp := dPairs_bound
  have hdo := dOther_bound
  have hR := R_bound
  have hS := S0_pos.le
  have hQh_nn : 0 ≤ Q 28 + hMass := add_nonneg (Q_nonneg 28) (by unfold hMass; linarith [Q_nonneg 29, Q_nonneg 30, Q_nonneg 31])
  have hh_nn : 0 ≤ hMass := by unfold hMass; linarith [Q_nonneg 29, Q_nonneg 30, Q_nonneg 31]
  have hterm1 : (Q 28 + hMass) * dOther ≤ ((1007458232446042 + 1086755092650 : ℝ) / 10 ^ 15 * S0) * ((24465 : ℝ) / 10 ^ 15) := by
    refine mul_le_mul (by linarith) hdo dOther_nn (by positivity)
  have hterm2 : hMass * R ≤ ((1086755092650 : ℝ) / 10 ^ 15 * S0) * ((4972 : ℝ) / 10 ^ 12) := by
    refine mul_le_mul hh hR R_nonneg (by positivity)
  have hcomb : (1 : ℝ) / 10 ^ 15 + 1149 / 10 ^ 15 + 1 / 10 ^ 15 +
      (1007458232446042 + 1086755092650 : ℝ) / 10 ^ 15 * (24465 / 10 ^ 15) +
      1086755092650 / 10 ^ 15 * (4972 / 10 ^ 12) ≤ 31250 / 10 ^ 15 := by norm_num
  have hcomb_S := mul_le_mul_of_nonneg_right hcomb hS
  linarith

/-! ### Threshold arithmetic at loads 28 and 29..31 -/

lemma thresh_28_noRep_gt_230 : (230 : ℝ) / 100 < v 28 + 210 / 1000 := by
  norm_num [v, D]

lemma thresh_28_rep1_lt_226 : (1 - 1 / (28 : ℝ)) ^ 1 * v 28 + 214 / 1000 < 226 / 100 := by
  norm_num [v, D]

lemma thresh_28_binY_gt_226 : (226 : ℝ) / 100 < binY 28 + 210 / 1000 := by
  norm_num [binY, mean, T_def, D]

lemma thresh_28_binY_lt_230 : binY 28 + 214 / 1000 < 230 / 100 := by
  norm_num [binY, mean, T_def, D]

lemma thresh_28_rep4_gt_1999 : (1 - (4 : ℝ) / 28) * v 28 + 210 / 1000 > 1999 / 1000 := by
  norm_num [v, D]

lemma thresh_28_rep5_lt_1999 : (1 - 1 / (28 : ℝ)) ^ 5 * v 28 + 214 / 1000 < 1999 / 1000 := by
  norm_num [v, D]

lemma thresh_29_binY_gt_230 : (230 : ℝ) / 100 < binY 29 + 210 / 1000 := by
  norm_num [binY, mean, T_def, D]

lemma thresh_29_rep8_gt_230 : (1 - (8 : ℝ) / 29) * v 29 + 210 / 1000 > 230 / 100 := by
  norm_num [v, D]

lemma binY_mono : Monotone binY := by
  intro m₁ m₂ h
  unfold binY
  exact div_le_div_of_nonneg_right (pow_le_pow_left₀ (mean_nonneg _) (mean_mono h) 10) D_pos.le

lemma binZ_ge_binY (m : ℕ) : binY m ≤ binZ m := by
  unfold binY binZ
  exact div_le_div_of_nonneg_right (pow_le_pow_left₀ (mean_nonneg _) (mean_le_min m) 10) D_pos.le

/-! ### Generic Upper-Bound and Bonferroni Lower-Bound Aggregation Lemmas -/

lemma tail_upper_agg (c : ℝ) (hc : (1999 : ℝ) / 1000 ≤ c)
    (S : Assignment → Leaves → ℝ) (hS : ∀ a w, S a w ≤ envelope a)
    (u28 : ℝ)
    (h28 : ∀ i : Bin,
      (𝔼 a : Assignment, 𝔼 w : Leaves, if load a i = 28 ∧ c < S a w then (1 : ℝ) else 0) ≤
        binomMass 28 * u28) :
    (𝔼 a : Assignment, 𝔼 w : Leaves, if c < S a w then (1 : ℝ) else 0) ≤
      dDiff + dHi + u28 * Q 28 + hMass := by
  have hpt : ∀ (a : Assignment) (w : Leaves),
      (if c < S a w then (1 : ℝ) else 0) ≤
        (if (∀ i, load a i ≤ 27) ∧ (1999 : ℝ) / 1000 < envelope a then (1 : ℝ) else 0) +
        highCount 32 a +
        (∑ i : Bin, if load a i = 28 ∧ c < S a w then (1 : ℝ) else 0) +
        (∑ i : Bin, if load a i = 29 then (1 : ℝ) else 0) +
        (∑ i : Bin, if load a i = 30 then (1 : ℝ) else 0) +
        (∑ i : Bin, if load a i = 31 then (1 : ℝ) else 0) := by
    intro a w
    have h0a : (0 : ℝ) ≤ if (∀ i, load a i ≤ 27) ∧ (1999 : ℝ) / 1000 < envelope a then 1 else 0 := by split <;> norm_num
    have h0b : (0 : ℝ) ≤ highCount 32 a := highCount_nn 32 a
    have h0c : (0 : ℝ) ≤ ∑ i : Bin, if load a i = 28 ∧ c < S a w then (1 : ℝ) else 0 := sum_nonneg fun _ _ => by split <;> norm_num
    have h0d : (0 : ℝ) ≤ ∑ i : Bin, if load a i = 29 then (1 : ℝ) else 0 := sum_nonneg fun _ _ => by split <;> norm_num
    have h0e : (0 : ℝ) ≤ ∑ i : Bin, if load a i = 30 then (1 : ℝ) else 0 := sum_nonneg fun _ _ => by split <;> norm_num
    have h0f : (0 : ℝ) ≤ ∑ i : Bin, if load a i = 31 then (1 : ℝ) else 0 := sum_nonneg fun _ _ => by split <;> norm_num
    by_cases hlt : c < S a w
    · rw [ite_eq_left hlt]
      by_cases hall27 : ∀ i, load a i ≤ 27
      · have henv : (1999 : ℝ) / 1000 < envelope a := lt_of_le_of_lt hc (lt_of_lt_of_le hlt (hS a w))
        have h1 : (if (∀ i, load a i ≤ 27) ∧ (1999 : ℝ) / 1000 < envelope a then (1 : ℝ) else 0) = 1 :=
          ite_eq_left ⟨hall27, henv⟩
        linarith
      · push Not at hall27
        obtain ⟨i, hi⟩ := hall27
        by_cases h32 : 32 ≤ load a i
        · have hhit : (1 : ℝ) ≤ highCount 32 a := by
            unfold highCount
            have : hit 32 (load a i) = 1 := by simp [hit, h32]
            simpa only [this] using single_le_sum (fun k _ => hit_nn 32 (load a k)) (mem_univ i)
          linarith
        · have hcases : load a i = 28 ∨ load a i = 29 ∨ load a i = 30 ∨ load a i = 31 := by omega
          rcases hcases with h28' | h29' | h30' | h31'
          · have h1 : (1 : ℝ) ≤ ∑ k : Bin, if load a k = 28 ∧ c < S a w then 1 else 0 := by
              have : (if load a i = 28 ∧ c < S a w then (1 : ℝ) else 0) = 1 := ite_eq_left ⟨h28', hlt⟩
              simpa only [this] using single_le_sum (f := fun k : Bin => if load a k = 28 ∧ c < S a w then (1 : ℝ) else 0)
                (fun _ _ => by split <;> norm_num) (mem_univ i)
            linarith
          · have h1 : (1 : ℝ) ≤ ∑ k : Bin, if load a k = 29 then 1 else 0 := by
              have : (if load a i = 29 then (1 : ℝ) else 0) = 1 := ite_eq_left h29'
              simpa only [this] using single_le_sum (f := fun k : Bin => if load a k = 29 then (1 : ℝ) else 0)
                (fun _ _ => by split <;> norm_num) (mem_univ i)
            linarith
          · have h1 : (1 : ℝ) ≤ ∑ k : Bin, if load a k = 30 then 1 else 0 := by
              have : (if load a i = 30 then (1 : ℝ) else 0) = 1 := ite_eq_left h30'
              simpa only [this] using single_le_sum (f := fun k : Bin => if load a k = 30 then (1 : ℝ) else 0)
                (fun _ _ => by split <;> norm_num) (mem_univ i)
            linarith
          · have h1 : (1 : ℝ) ≤ ∑ k : Bin, if load a k = 31 then 1 else 0 := by
              have : (if load a i = 31 then (1 : ℝ) else 0) = 1 := ite_eq_left h31'
              simpa only [this] using single_le_sum (f := fun k : Bin => if load a k = 31 then (1 : ℝ) else 0)
                (fun _ _ => by split <;> norm_num) (mem_univ i)
            linarith
    · rw [ite_eq_right hlt]; linarith
  refine (expect_le_expect fun a _ => expect_le_expect fun w _ => hpt a w).trans ?_
  simp_rw [expect_add_distrib, Fintype.expect_const, expect_sum_comm]
  have hQ : ∀ j : ℕ, (∑ i : Bin, 𝔼 a : Assignment, if load a i = j then (1 : ℝ) else 0) = Q j := by
    intro j
    simp_rw [load_mass_eq, sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul]
    rfl
  have hsum28 : (∑ i : Bin, 𝔼 a : Assignment, 𝔼 w : Leaves, if load a i = 28 ∧ c < S a w then (1 : ℝ) else 0) ≤
      u28 * Q 28 := by
    calc _ ≤ ∑ _i : Bin, binomMass 28 * u28 := sum_le_sum fun i _ => h28 i
      _ = (L : ℝ) * (binomMass 28 * u28) := by rw [sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul]
      _ = u28 * Q 28 := by unfold Q; ring
  have hdiff : (𝔼 a : Assignment, if (∀ i, load a i ≤ 27) ∧ (1999 : ℝ) / 1000 < envelope a then (1 : ℝ) else 0) ≤ dDiff :=
    diffuse_bound
  have hhi : (𝔼 a : Assignment, highCount 32 a) ≤ dHi := highCount_bound 32
  rw [hQ 29, hQ 30, hQ 31]
  unfold hMass
  linarith

lemma tail_lower_agg (c : ℝ) (S : Assignment → Leaves → ℝ)
    (G28 G29 G30 G31 : Bin → Assignment → Leaves → Prop)
    [∀ i a w, Decidable (G28 i a w)] [∀ i a w, Decidable (G29 i a w)]
    [∀ i a w, Decidable (G30 i a w)] [∀ i a w, Decidable (G31 i a w)]
    (h28_imp : ∀ i a w, G28 i a w → load a i = 28 ∧ c < S a w)
    (h29_imp : ∀ i a w, G29 i a w → load a i = 29 ∧ c < S a w)
    (h30_imp : ∀ i a w, G30 i a w → load a i = 30 ∧ c < S a w)
    (h31_imp : ∀ i a w, G31 i a w → load a i = 31 ∧ c < S a w)
    (l28 l29 l30 l31 : ℝ)
    (hl28 : ∀ i : Bin, binomMass 28 * l28 ≤ 𝔼 a : Assignment, 𝔼 w : Leaves, if G28 i a w then (1 : ℝ) else 0)
    (hl29 : ∀ i : Bin, binomMass 29 * l29 ≤ 𝔼 a : Assignment, 𝔼 w : Leaves, if G29 i a w then (1 : ℝ) else 0)
    (hl30 : ∀ i : Bin, binomMass 30 * l30 ≤ 𝔼 a : Assignment, 𝔼 w : Leaves, if G30 i a w then (1 : ℝ) else 0)
    (hl31 : ∀ i : Bin, binomMass 31 * l31 ≤ 𝔼 a : Assignment, 𝔼 w : Leaves, if G31 i a w then (1 : ℝ) else 0) :
    l28 * Q 28 + l29 * Q 29 + l30 * Q 30 + l31 * Q 31 - dPairs ≤
      𝔼 a : Assignment, 𝔼 w : Leaves, if c < S a w then (1 : ℝ) else 0 := by
  have hpt : ∀ (a : Assignment) (w : Leaves),
      (∑ i : Bin, if G28 i a w then (1 : ℝ) else 0) +
      (∑ i : Bin, if G29 i a w then (1 : ℝ) else 0) +
      (∑ i : Bin, if G30 i a w then (1 : ℝ) else 0) +
      (∑ i : Bin, if G31 i a w then (1 : ℝ) else 0) - pairs 28 a ≤
      if c < S a w then (1 : ℝ) else 0 := by
    intro a w
    let Gall (i : Bin) : Prop := G28 i a w ∨ G29 i a w ∨ G30 i a w ∨ G31 i a w
    let N : ℕ := (univ.filter Gall).card
    let K : ℕ := (univ.filter fun i : Bin => 28 ≤ load a i).card
    have hNK : N ≤ K := by
      apply card_le_card
      intro i hi
      simp only [mem_filter, mem_univ, true_and, Gall] at hi ⊢
      rcases hi with h | h | h | h
      · have := (h28_imp i a w h).1; omega
      · have := (h29_imp i a w h).1; omega
      · have := (h30_imp i a w h).1; omega
      · have := (h31_imp i a w h).1; omega
    have hNsum : (∑ i : Bin, if G28 i a w then (1 : ℝ) else 0) +
        (∑ i : Bin, if G29 i a w then (1 : ℝ) else 0) +
        (∑ i : Bin, if G30 i a w then (1 : ℝ) else 0) +
        (∑ i : Bin, if G31 i a w then (1 : ℝ) else 0) = (N : ℝ) := by
      simp only [← sum_add_distrib]
      have hterm : ∀ i : Bin,
          (if G28 i a w then (1 : ℝ) else 0) + (if G29 i a w then (1 : ℝ) else 0) +
          (if G30 i a w then (1 : ℝ) else 0) + (if G31 i a w then (1 : ℝ) else 0) =
          if Gall i then (1 : ℝ) else 0 := by
        intro i
        by_cases h1 : G28 i a w
        · have hl := (h28_imp i a w h1).1
          have h2 : ¬ G29 i a w := fun h => by have := (h29_imp i a w h).1; omega
          have h3 : ¬ G30 i a w := fun h => by have := (h30_imp i a w h).1; omega
          have h4 : ¬ G31 i a w := fun h => by have := (h31_imp i a w h).1; omega
          simp [Gall, h1, h2, h3, h4]
        · by_cases h2 : G29 i a w
          · have hl := (h29_imp i a w h2).1
            have h3 : ¬ G30 i a w := fun h => by have := (h30_imp i a w h).1; omega
            have h4 : ¬ G31 i a w := fun h => by have := (h31_imp i a w h).1; omega
            simp [Gall, h1, h2, h3, h4]
          · by_cases h3 : G30 i a w
            · have hl := (h30_imp i a w h3).1
              have h4 : ¬ G31 i a w := fun h => by have := (h31_imp i a w h).1; omega
              simp [Gall, h1, h2, h3, h4]
            · by_cases h4 : G31 i a w
              · simp [Gall, h1, h2, h3, h4]
              · simp [Gall, h1, h2, h3, h4]
      simp_rw [hterm, sum_boole]
      rfl
    have hKeq : highCount 28 a = (K : ℝ) := by
      unfold highCount hit
      rw [sum_boole]
    have hpairs : pairs 28 a = (K : ℝ) * ((K : ℝ) - 1) / 2 := by
      rw [pairs_eq_choose_highCount 28 a, hKeq]
    rw [hNsum, hpairs]
    by_cases hN0 : N = 0
    · rw [hN0, Nat.cast_zero]
      have hK_nn : (0 : ℝ) ≤ (K : ℝ) * ((K : ℝ) - 1) / 2 := by
        rw [← hpairs]; exact pairs_nn 28 a
      have hrhs_nn : (0 : ℝ) ≤ if c < S a w then (1 : ℝ) else 0 := by split <;> norm_num
      linarith
    · have hne : (univ.filter Gall).Nonempty := card_pos.mp (Nat.pos_of_ne_zero hN0)
      obtain ⟨i, hi⟩ := hne
      have hG : Gall i := (mem_filter.mp hi).2
      have hlt : c < S a w := by
        rcases hG with h | h | h | h
        · exact (h28_imp i a w h).2
        · exact (h29_imp i a w h).2
        · exact (h30_imp i a w h).2
        · exact (h31_imp i a w h).2
      rw [ite_eq_left hlt]
      exact bonferroni_nat N K hNK
  have hexp := expect_le_expect fun a (_ : a ∈ univ) => expect_le_expect fun w (_ : w ∈ univ) => hpt a w
  simp_rw [expect_sub_distrib, expect_add_distrib, Fintype.expect_const, expect_sum_comm] at hexp
  have hsum_ge : ∀ (j : ℕ) (lj : ℝ) (Gj : Bin → Assignment → Leaves → Prop) [∀ i a w, Decidable (Gj i a w)],
      (∀ i : Bin, binomMass j * lj ≤ 𝔼 a : Assignment, 𝔼 w : Leaves, if Gj i a w then (1 : ℝ) else 0) →
      lj * Q j ≤ ∑ i : Bin, 𝔼 a : Assignment, 𝔼 w : Leaves, if Gj i a w then (1 : ℝ) else 0 := by
    intro j lj Gj _ hlj
    calc lj * Q j = (L : ℝ) * (binomMass j * lj) := by unfold Q; ring
      _ = ∑ _i : Bin, binomMass j * lj := by rw [sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul]
      _ ≤ ∑ i : Bin, 𝔼 a : Assignment, 𝔼 w : Leaves, if Gj i a w then (1 : ℝ) else 0 := sum_le_sum fun i _ => hlj i
  have h1 := hsum_ge 28 l28 G28 hl28
  have h2 := hsum_ge 29 l29 G29 hl29
  have h3 := hsum_ge 30 l30 G30 hl30
  have h4 := hsum_ge 31 l31 G31 hl31
  have hp := pairs_bound 28
  unfold dPairs
  linarith

/-! ### Helper conditioning bounds for j = 28 and j ∈ {29, 30, 31} -/

/-- Event that bin i has load j, in-bin leaves satisfy PIn, and remaining bins satisfy otherGood -/
def condEvent (i : Bin) (j : ℕ) (PIn : (Fin 10 → Fin j → Fin T) → Prop)
    (a : Assignment) (w : Leaves) : Prop :=
  ∃ hs : (fiber a i).card = j,
    PIn (leavesEquivGen j (fiber a i) hs w).1 ∧
    otherGood (assignEquivGen i j (fiber a i) hs ⟨a, rfl⟩) (leavesEquivGen j (fiber a i) hs w).2

instance (i : Bin) (j : ℕ) (PIn : (Fin 10 → Fin j → Fin T) → Prop) [∀ u, Decidable (PIn u)]
    (a : Assignment) (w : Leaves) : Decidable (condEvent i j PIn a w) := by
  unfold condEvent
  infer_instance

lemma condEvent_lower (i : Bin) (j : ℕ) (hj1 : 28 ≤ j) (hj2 : j ≤ 31)
    (PIn : (Fin 10 → Fin j → Fin T) → Prop) [∀ u, Decidable (PIn u)]
    (pIn : ℝ) (hpIn : pIn ≤ 𝔼 wIn : Fin 10 → Fin j → Fin T, if PIn wIn then (1 : ℝ) else 0) :
    binomMass j * (pIn - dOther) ≤
      𝔼 a : Assignment, 𝔼 w : Leaves, if condEvent i j PIn a w then (1 : ℝ) else 0 := by
  have heq : (𝔼 a : Assignment, 𝔼 w : Leaves, if condEvent i j PIn a w then (1 : ℝ) else 0) =
      𝔼 a : Assignment, 𝔼 w : Leaves, if load a i = j then (if condEvent i j PIn a w then (1 : ℝ) else 0) else 0 := by
    apply expect_congr rfl; intro a _
    apply expect_congr rfl; intro w _
    by_cases h : condEvent i j PIn a w
    · have hlj : load a i = j := h.1
      simp [h, hlj]
    · simp [h]
  rw [heq]
  have hge := cond_split_ge i j
    (fun a w => if condEvent i j PIn a w then (1 : ℝ) else 0)
    (fun wIn b wOut => (if PIn wIn then (1 : ℝ) else 0) - (if ¬ otherGood b wOut then (1 : ℝ) else 0))
    (fun s hs a w => by
      rcases a with ⟨a, rfl⟩
      dsimp only
      by_cases hP : PIn (leavesEquivGen j (fiber a i) hs w).1
      · by_cases hG : otherGood (assignEquivGen i j (fiber a i) hs ⟨a, rfl⟩)
            (leavesEquivGen j (fiber a i) hs w).2
        · have hce : condEvent i j PIn a w := ⟨hs, hP, hG⟩
          simp [hP, hG, hce]
        · have hrhs : (0 : ℝ) ≤ if condEvent i j PIn a w then 1 else 0 := by split <;> norm_num
          simp [hP, hG]; linarith
      · by_cases hG : otherGood (assignEquivGen i j (fiber a i) hs ⟨a, rfl⟩)
            (leavesEquivGen j (fiber a i) hs w).2 <;>
          (simp [hP, hG]; split <;> norm_num))
  refine le_trans ?_ hge
  apply mul_le_mul_of_nonneg_left _ (binomMass_nonneg j)
  have : Nonempty (Fin (L - 1)) := ⟨⟨0, by norm_num [L_def]⟩⟩
  simp only [expect_sub_distrib, Fintype.expect_const]
  have hother := other_good_bound j hj1 hj2
  unfold dOther
  linarith

lemma cond_upper_by_in (i : Bin) (j : ℕ) (hj1 : 28 ≤ j) (hj2 : j ≤ 31)
    (P : Assignment → Leaves → Prop) [∀ a w, Decidable (P a w)]
    (PIn : (Fin 10 → Fin j → Fin T) → Prop) [∀ u, Decidable (PIn u)]
    (himp : ∀ (s : Finset (Fin p)) (hs : s.card = j)
      (a : {a : Assignment // fiber a i = s}) (w : Leaves),
      P a.1 w → otherGood (assignEquivGen i j s hs a) (leavesEquivGen j s hs w).2 →
      PIn (leavesEquivGen j s hs w).1)
    (pIn : ℝ) (hpIn : (𝔼 wIn : Fin 10 → Fin j → Fin T, if PIn wIn then (1 : ℝ) else 0) ≤ pIn) :
    (𝔼 a : Assignment, 𝔼 w : Leaves, if load a i = j ∧ P a w then (1 : ℝ) else 0) ≤
      binomMass j * (pIn + dOther) := by
  have heq : (𝔼 a : Assignment, 𝔼 w : Leaves, if load a i = j ∧ P a w then (1 : ℝ) else 0) =
      𝔼 a : Assignment, 𝔼 w : Leaves, if load a i = j then (if P a w then (1 : ℝ) else 0) else 0 := by
    apply expect_congr rfl; intro a _
    apply expect_congr rfl; intro w _
    by_cases h : load a i = j <;> simp [h]
  rw [heq]
  have hle := cond_split_le i j
    (fun a w => if P a w then (1 : ℝ) else 0)
    (fun wIn b wOut => (if PIn wIn then (1 : ℝ) else 0) + (if ¬ otherGood b wOut then (1 : ℝ) else 0))
    (fun s hs a w => by
      by_cases hP : P a.1 w
      · by_cases hG : otherGood (assignEquivGen i j s hs a) (leavesEquivGen j s hs w).2
        · have hI := himp s hs a w hP hG
          simp [hP, hG, hI]
        · have h1 : (0 : ℝ) ≤ if PIn (leavesEquivGen j s hs w).1 then 1 else 0 := by split <;> norm_num
          simp [hP, hG]; linarith
      · rw [ite_eq_right hP]; positivity)
  refine hle.trans ?_
  apply mul_le_mul_of_nonneg_left _ (binomMass_nonneg j)
  have : Nonempty (Fin (L - 1)) := ⟨⟨0, by norm_num [L_def]⟩⟩
  simp only [expect_add_distrib, Fintype.expect_const]
  have hother := other_good_bound j hj1 hj2
  unfold dOther
  linarith

/-! ### The 7 Enclosures (each within `E_common`) -/

lemma x_at_29_31_good (i : Bin) (j : ℕ) (hj : 29 ≤ j) (c : ℝ) (hc : c ≤ 230 / 100)
    (a : Assignment) (w : Leaves)
    (hce : condEvent i j (fun wIn => repeats (first29 hj wIn) ≤ 8) a w) :
    load a i = j ∧ c < X a w := by
  obtain ⟨hs, hrep, hgood⟩ := hce
  refine ⟨hs, ?_⟩
  have hX := cond_X_eq i j (fiber a i) hs ⟨a, rfl⟩ w
  have h1 : (1 - (8 : ℝ) / 29) * v 29 ≤ binX (leavesEquivGen j (fiber a i) hs w).1 := by
    have hlow := binX_lower (by norm_num : 0 < 29) (first29 hj (leavesEquivGen j (fiber a i) hs w).1)
    have hmono := binX_first29_le hj (leavesEquivGen j (fiber a i) hs w).1
    have hrepR : (repeats (first29 hj (leavesEquivGen j (fiber a i) hs w).1) : ℝ) ≤ 8 := by exact_mod_cast hrep
    have hv := v_nonneg 29
    have hdiv : (1 - (8 : ℝ) / 29) ≤ 1 - (repeats (first29 hj (leavesEquivGen j (fiber a i) hs w).1) : ℝ) / 29 := by linarith
    exact (mul_le_mul_of_nonneg_right hdiv hv).trans (hlow.trans hmono)
  have hoth : (210 : ℝ) / 1000 ≤ otherX (assignEquivGen i j (fiber a i) hs ⟨a, rfl⟩) (leavesEquivGen j (fiber a i) hs w).2 :=
    hgood.1
  have hth := thresh_29_rep8_gt_230
  have hXval : c < binX (leavesEquivGen j (fiber a i) hs w).1 +
      otherX (assignEquivGen i j (fiber a i) hs ⟨a, rfl⟩) (leavesEquivGen j (fiber a i) hs w).2 := by
    linarith
  rwa [← hX] at hXval

lemma first29_le8_prob_ge {j : ℕ} (hj : 29 ≤ j) :
    1 - R ≤ 𝔼 w : Fin 10 → Fin j → Fin T, if repeats (first29 hj w) ≤ 8 then (1 : ℝ) else 0 := by
  have hpt : ∀ w : Fin 10 → Fin j → Fin T,
      (if repeats (first29 hj w) ≤ 8 then (1 : ℝ) else 0) =
        1 - (if 9 ≤ repeats (first29 hj w) then (1 : ℝ) else 0) := by
    intro w
    by_cases h : repeats (first29 hj w) ≤ 8
    · have hnot : ¬ (9 ≤ repeats (first29 hj w)) := by omega
      simp [h, hnot]
    · have h9 : 9 ≤ repeats (first29 hj w) := by omega
      simp [h, h9]
  simp_rw [hpt, expect_sub_distrib, Fintype.expect_const]
  linarith [first29_ge9_prob hj]

lemma xTail_226_230_enc (c : ℝ) (hc1 : (226 : ℝ) / 100 ≤ c) (hc2 : c ≤ 230 / 100) :
    |xTail c - (rho * Q 28 + hMass)| ≤ E_common := by
  rw [abs_le]
  constructor
  · -- Lower bound
    have hlow := tail_lower_agg c X
      (condEvent · 28 noRepeat)
      (condEvent · 29 (fun wIn => repeats (first29 (by omega) wIn) ≤ 8))
      (condEvent · 30 (fun wIn => repeats (first29 (by omega) wIn) ≤ 8))
      (condEvent · 31 (fun wIn => repeats (first29 (by omega) wIn) ≤ 8))
      (fun i a w hce => by
        obtain ⟨hs, hnr, hgood⟩ := hce
        refine ⟨hs, ?_⟩
        have hX := cond_X_eq i 28 (fiber a i) hs ⟨a, rfl⟩ w
        have hbin := binX_noRepeat _ hnr
        have hoth := hgood.1
        have hth := thresh_28_noRep_gt_230
        have hXval : c < binX (leavesEquivGen 28 (fiber a i) hs w).1 +
            otherX (assignEquivGen i 28 (fiber a i) hs ⟨a, rfl⟩) (leavesEquivGen 28 (fiber a i) hs w).2 := by
          linarith
        rwa [← hX] at hXval)
      (fun i a w hce => x_at_29_31_good i 29 (by omega) c hc2 a w hce)
      (fun i a w hce => x_at_29_31_good i 30 (by omega) c hc2 a w hce)
      (fun i a w hce => x_at_29_31_good i 31 (by omega) c hc2 a w hce)
      (rho - dOther) (1 - R - dOther) (1 - R - dOther) (1 - R - dOther)
      (fun i => condEvent_lower i 28 (by omega) (by omega) noRepeat rho (by rw [noRepeat_prob_28]))
      (fun i => condEvent_lower i 29 (by omega) (by omega) _ (1 - R) (first29_le8_prob_ge (by omega)))
      (fun i => condEvent_lower i 30 (by omega) (by omega) _ (1 - R) (first29_le8_prob_ge (by omega)))
      (fun i => condEvent_lower i 31 (by omega) (by omega) _ (1 - R) (first29_le8_prob_ge (by omega)))
    change _ ≤ xTail c at hlow
    unfold E_common hMass at *
    linarith [dDiff_nn, dHi_nn]
  · -- Upper bound
    have hup := tail_upper_agg c (by linarith) X X_le_envelope (rho + dOther) (fun i =>
      cond_upper_by_in i 28 (by omega) (by omega) (fun a w => c < X a w) noRepeat
        (fun s hs a w hlt hgood => by
          by_contra hnr
          have hrep1 : 1 ≤ repeats (leavesEquivGen 28 s hs w).1 := by
            by_contra h0
            have h0' : repeats (leavesEquivGen 28 s hs w).1 = 0 := by omega
            exact hnr ((repeats_eq_zero_iff _).mp h0')
          have hup_bin : binX (leavesEquivGen 28 s hs w).1 ≤ (1 - 1 / (28 : ℝ)) ^ 1 * v 28 := by
            refine (binX_upper (by norm_num : 0 < 28) _).trans ?_
            exact mul_le_mul_of_nonneg_right
              (pow_le_pow_of_le_one (by norm_num) (by norm_num) hrep1) (v_nonneg 28)
          have hX := cond_X_eq i 28 s hs a w
          have hoth := hgood.2.1
          have hth := thresh_28_rep1_lt_226
          have hXle : X a.1 w < c := by
            rw [hX]; linarith
          exact hlt.not_ge hXle.le)
        rho (by rw [noRepeat_prob_28]))
    change xTail c ≤ _ at hup
    have h1 : 0 ≤ hMass * dOther := mul_nonneg (by unfold hMass; linarith [Q_nonneg 29, Q_nonneg 30, Q_nonneg 31]) dOther_nn
    have h2 : 0 ≤ hMass * R := mul_nonneg (by unfold hMass; linarith [Q_nonneg 29, Q_nonneg 30, Q_nonneg 31]) R_nonneg
    unfold E_common hMass at *
    linarith [dPairs_nn]

lemma xTail_226_enc : |xTail (226 / 100) - (rho * Q 28 + hMass)| ≤ E_common :=
  xTail_226_230_enc (226 / 100) le_rfl (by norm_num)

lemma xTail_230_enc : |xTail (230 / 100) - (rho * Q 28 + hMass)| ≤ E_common :=
  xTail_226_230_enc (230 / 100) (by norm_num) le_rfl

lemma yTail_eq_leaves (c : ℝ) :
    yTail c = 𝔼 a : Assignment, 𝔼 _w : Leaves, if c < Y (load a) then (1 : ℝ) else 0 := by
  unfold yTail
  simp_rw [Fintype.expect_const]

lemma zTail_eq_leaves (c : ℝ) :
    zTail c = 𝔼 a : Assignment, 𝔼 _w : Leaves, if c < Z (load a) then (1 : ℝ) else 0 := by
  unfold zTail
  simp_rw [Fintype.expect_const]

lemma y_at_29_31_good (i : Bin) (j : ℕ) (hj : 29 ≤ j) (c : ℝ) (hc : c ≤ 230 / 100)
    (a : Assignment) (w : Leaves) (hce : condEvent i j (fun _ => True) a w) :
    load a i = j ∧ c < Y (load a) := by
  obtain ⟨hs, _, hgood⟩ := hce
  refine ⟨hs, ?_⟩
  have hY := cond_Y_eq i j (fiber a i) hs ⟨a, rfl⟩
  have hbin : binY 29 ≤ binY j := binY_mono hj
  have hoth := hgood.2.2.1
  have hth := thresh_29_binY_gt_230
  have hYval : c < binY j + otherY (assignEquivGen i j (fiber a i) hs ⟨a, rfl⟩) := by linarith
  rwa [← hY] at hYval

lemma yTail_226_1999_enc (c : ℝ) (hc1 : (1999 : ℝ) / 1000 ≤ c) (hc2 : c ≤ 226 / 100) :
    |yTail c - (Q 28 + hMass)| ≤ E_common := by
  rw [yTail_eq_leaves, abs_le]
  constructor
  · have hlow := tail_lower_agg c (fun a _ => Y (load a))
      (condEvent · 28 (fun _ => True))
      (condEvent · 29 (fun _ => True))
      (condEvent · 30 (fun _ => True))
      (condEvent · 31 (fun _ => True))
      (fun i a w hce => by
        obtain ⟨hs, _, hgood⟩ := hce
        refine ⟨hs, ?_⟩
        have hY := cond_Y_eq i 28 (fiber a i) hs ⟨a, rfl⟩
        have hoth := hgood.2.2.1
        have hth := thresh_28_binY_gt_226
        have hYval : c < binY 28 + otherY (assignEquivGen i 28 (fiber a i) hs ⟨a, rfl⟩) := by linarith
        rwa [← hY] at hYval)
      (fun i a w hce => y_at_29_31_good i 29 (by omega) c (by linarith) a w hce)
      (fun i a w hce => y_at_29_31_good i 30 (by omega) c (by linarith) a w hce)
      (fun i a w hce => y_at_29_31_good i 31 (by omega) c (by linarith) a w hce)
      (1 - dOther) (1 - dOther) (1 - dOther) (1 - dOther)
      (fun i => condEvent_lower i 28 (by omega) (by omega) _ 1 (by simp))
      (fun i => condEvent_lower i 29 (by omega) (by omega) _ 1 (by simp))
      (fun i => condEvent_lower i 30 (by omega) (by omega) _ 1 (by simp))
      (fun i => condEvent_lower i 31 (by omega) (by omega) _ 1 (by simp))
    have hR : 0 ≤ (Q 29 + Q 30 + Q 31) * R := mul_nonneg (by linarith [Q_nonneg 29, Q_nonneg 30, Q_nonneg 31]) R_nonneg
    unfold E_common hMass at *
    linarith [dDiff_nn, dHi_nn]
  · have hup := tail_upper_agg c hc1 (fun a _ => Y (load a)) (fun a _ => Y_le_envelope a) 1 (fun i => by
      have hle : (𝔼 a : Assignment, 𝔼 _w : Leaves, if load a i = 28 ∧ c < Y (load a) then (1 : ℝ) else 0) ≤
          𝔼 a : Assignment, if load a i = 28 then (1 : ℝ) else 0 := by
        simp_rw [Fintype.expect_const]
        exact expect_le_expect fun a _ => by by_cases h : load a i = 28 <;> simp [h]; split_ifs <;> norm_num
      rw [load_mass_eq] at hle
      simpa [mul_one] using hle)
    have h1 : 0 ≤ (Q 28 + (Q 29 + Q 30 + Q 31)) * dOther :=
      mul_nonneg (by linarith [Q_nonneg 28, Q_nonneg 29, Q_nonneg 30, Q_nonneg 31]) dOther_nn
    have h2 : 0 ≤ (Q 29 + Q 30 + Q 31) * R :=
      mul_nonneg (by linarith [Q_nonneg 29, Q_nonneg 30, Q_nonneg 31]) R_nonneg
    unfold E_common hMass at *
    linarith [dPairs_nn]

lemma yTail_226_enc : |yTail (226 / 100) - (Q 28 + hMass)| ≤ E_common :=
  yTail_226_1999_enc (226 / 100) (by norm_num) le_rfl

lemma yTail_1999_enc : |yTail (1999 / 1000) - (Q 28 + hMass)| ≤ E_common :=
  yTail_226_1999_enc (1999 / 1000) le_rfl (by norm_num)

lemma yTail_230_enc : |yTail (230 / 100) - hMass| ≤ E_common := by
  rw [yTail_eq_leaves, abs_le]
  constructor
  · have hlow := tail_lower_agg (230 / 100) (fun a _ => Y (load a))
      (fun _ _ _ => False)
      (condEvent · 29 (fun _ => True))
      (condEvent · 30 (fun _ => True))
      (condEvent · 31 (fun _ => True))
      (fun _ _ _ h => False.elim h)
      (fun i a w hce => y_at_29_31_good i 29 (by omega) (230 / 100) le_rfl a w hce)
      (fun i a w hce => y_at_29_31_good i 30 (by omega) (230 / 100) le_rfl a w hce)
      (fun i a w hce => y_at_29_31_good i 31 (by omega) (230 / 100) le_rfl a w hce)
      0 (1 - dOther) (1 - dOther) (1 - dOther)
      (fun _ => by simp)
      (fun i => condEvent_lower i 29 (by omega) (by omega) _ 1 (by simp))
      (fun i => condEvent_lower i 30 (by omega) (by omega) _ 1 (by simp))
      (fun i => condEvent_lower i 31 (by omega) (by omega) _ 1 (by simp))
    have h1 : 0 ≤ Q 28 * dOther := mul_nonneg (Q_nonneg 28) dOther_nn
    have h2 : 0 ≤ (Q 29 + Q 30 + Q 31) * R := mul_nonneg (by linarith [Q_nonneg 29, Q_nonneg 30, Q_nonneg 31]) R_nonneg
    unfold E_common hMass at *
    linarith [dDiff_nn, dHi_nn]
  · have hup := tail_upper_agg (230 / 100) (by norm_num) (fun a _ => Y (load a)) (fun a _ => Y_le_envelope a)
      dOther (fun i =>
        have hsub := cond_upper_by_in i 28 (by omega) (by omega) (fun a _ => (230 : ℝ) / 100 < Y (load a))
          (fun _ => False)
          (fun s hs a w hlt hgood => by
            have hY := cond_Y_eq i 28 s hs a
            have hoth := hgood.2.2.2.1
            have hth := thresh_28_binY_lt_230
            have hYle : Y (load a.1) < 230 / 100 := by rw [hY]; linarith
            exact hlt.not_ge hYle.le)
          0 (by simp)
        by simpa only [zero_add] using hsub)
    have h1 : 0 ≤ (Q 29 + Q 30 + Q 31) * dOther :=
      mul_nonneg (by linarith [Q_nonneg 29, Q_nonneg 30, Q_nonneg 31]) dOther_nn
    have h2 : 0 ≤ (Q 29 + Q 30 + Q 31) * R :=
      mul_nonneg (by linarith [Q_nonneg 29, Q_nonneg 30, Q_nonneg 31]) R_nonneg
    unfold E_common hMass at *
    linarith [dPairs_nn]

lemma zTail_1999_enc : |zTail (1999 / 1000) - (Q 28 + hMass)| ≤ E_common := by
  rw [zTail_eq_leaves, abs_le]
  constructor
  · have hlow := tail_lower_agg (1999 / 1000) (fun a _ => Z (load a))
      (condEvent · 28 (fun _ => True))
      (condEvent · 29 (fun _ => True))
      (condEvent · 30 (fun _ => True))
      (condEvent · 31 (fun _ => True))
      (fun i a w hce => by
        obtain ⟨hs, _, hgood⟩ := hce
        refine ⟨hs, ?_⟩
        have hZ := cond_Z_eq i 28 (fiber a i) hs ⟨a, rfl⟩
        have hbin := binZ_ge_binY 28
        have hoth := hgood.2.2.2.2.1
        have hth := thresh_28_binY_gt_226
        have hZval : (1999 : ℝ) / 1000 < binZ 28 + otherZ (assignEquivGen i 28 (fiber a i) hs ⟨a, rfl⟩) := by linarith
        rwa [← hZ] at hZval)
      (fun i a w hce => by
        obtain ⟨hs, hY⟩ := y_at_29_31_good i 29 (by omega) (1999 / 1000) (by norm_num) a w hce
        exact ⟨hs, lt_of_lt_of_le hY (otherY_le_otherZ a)⟩)
      (fun i a w hce => by
        obtain ⟨hs, hY⟩ := y_at_29_31_good i 30 (by omega) (1999 / 1000) (by norm_num) a w hce
        exact ⟨hs, lt_of_lt_of_le hY (otherY_le_otherZ a)⟩)
      (fun i a w hce => by
        obtain ⟨hs, hY⟩ := y_at_29_31_good i 31 (by omega) (1999 / 1000) (by norm_num) a w hce
        exact ⟨hs, lt_of_lt_of_le hY (otherY_le_otherZ a)⟩)
      (1 - dOther) (1 - dOther) (1 - dOther) (1 - dOther)
      (fun i => condEvent_lower i 28 (by omega) (by omega) _ 1 (by simp))
      (fun i => condEvent_lower i 29 (by omega) (by omega) _ 1 (by simp))
      (fun i => condEvent_lower i 30 (by omega) (by omega) _ 1 (by simp))
      (fun i => condEvent_lower i 31 (by omega) (by omega) _ 1 (by simp))
    have hR : 0 ≤ (Q 29 + Q 30 + Q 31) * R := mul_nonneg (by linarith [Q_nonneg 29, Q_nonneg 30, Q_nonneg 31]) R_nonneg
    unfold E_common hMass at *
    linarith [dDiff_nn, dHi_nn]
  · have hup := tail_upper_agg (1999 / 1000) le_rfl (fun a _ => Z (load a)) (fun a _ => Z_le_envelope a) 1 (fun i => by
      have hle : (𝔼 a : Assignment, 𝔼 _w : Leaves, if load a i = 28 ∧ (1999 : ℝ) / 1000 < Z (load a) then (1 : ℝ) else 0) ≤
          𝔼 a : Assignment, if load a i = 28 then (1 : ℝ) else 0 := by
        simp_rw [Fintype.expect_const]
        exact expect_le_expect fun a _ => by by_cases h : load a i = 28 <;> simp [h]; split_ifs <;> norm_num
      rw [load_mass_eq] at hle
      simpa [mul_one] using hle)
    have h1 : 0 ≤ (Q 28 + (Q 29 + Q 30 + Q 31)) * dOther :=
      mul_nonneg (by linarith [Q_nonneg 28, Q_nonneg 29, Q_nonneg 30, Q_nonneg 31]) dOther_nn
    have h2 : 0 ≤ (Q 29 + Q 30 + Q 31) * R :=
      mul_nonneg (by linarith [Q_nonneg 29, Q_nonneg 30, Q_nonneg 31]) R_nonneg
    unfold E_common hMass at *
    linarith [dPairs_nn]

lemma xTail_1999_enc : |xTail (1999 / 1000) - (rho4 * Q 28 + hMass)| ≤ E_common := by
  rw [abs_le]
  constructor
  · have hlow := tail_lower_agg (1999 / 1000) X
      (condEvent · 28 (fun wIn => repeats wIn ≤ 4))
      (condEvent · 29 (fun wIn => repeats (first29 (by omega) wIn) ≤ 8))
      (condEvent · 30 (fun wIn => repeats (first29 (by omega) wIn) ≤ 8))
      (condEvent · 31 (fun wIn => repeats (first29 (by omega) wIn) ≤ 8))
      (fun i a w hce => by
        obtain ⟨hs, hrep, hgood⟩ := hce
        refine ⟨hs, ?_⟩
        have hX := cond_X_eq i 28 (fiber a i) hs ⟨a, rfl⟩ w
        have hlow_bin : (1 - (4 : ℝ) / 28) * v 28 ≤ binX (leavesEquivGen 28 (fiber a i) hs w).1 := by
          have hb := binX_lower (by norm_num : 0 < 28) (leavesEquivGen 28 (fiber a i) hs w).1
          have hrepR : (repeats (leavesEquivGen 28 (fiber a i) hs w).1 : ℝ) ≤ 4 := by exact_mod_cast hrep
          exact (mul_le_mul_of_nonneg_right (by linarith) (v_nonneg 28)).trans hb
        have hoth := hgood.1
        have hth := thresh_28_rep4_gt_1999
        have hXval : (1999 : ℝ) / 1000 < binX (leavesEquivGen 28 (fiber a i) hs w).1 +
            otherX (assignEquivGen i 28 (fiber a i) hs ⟨a, rfl⟩) (leavesEquivGen 28 (fiber a i) hs w).2 := by
          linarith
        rwa [← hX] at hXval)
      (fun i a w hce => x_at_29_31_good i 29 (by omega) (1999 / 1000) (by norm_num) a w hce)
      (fun i a w hce => x_at_29_31_good i 30 (by omega) (1999 / 1000) (by norm_num) a w hce)
      (fun i a w hce => x_at_29_31_good i 31 (by omega) (1999 / 1000) (by norm_num) a w hce)
      (rho4 - dOther) (1 - R - dOther) (1 - R - dOther) (1 - R - dOther)
      (fun i => condEvent_lower i 28 (by omega) (by omega) _ rho4 (by rw [repeats_le4_prob]))
      (fun i => condEvent_lower i 29 (by omega) (by omega) _ (1 - R) (first29_le8_prob_ge (by omega)))
      (fun i => condEvent_lower i 30 (by omega) (by omega) _ (1 - R) (first29_le8_prob_ge (by omega)))
      (fun i => condEvent_lower i 31 (by omega) (by omega) _ (1 - R) (first29_le8_prob_ge (by omega)))
    change _ ≤ xTail (1999 / 1000) at hlow
    unfold E_common hMass at *
    linarith [dDiff_nn, dHi_nn]
  · have hup := tail_upper_agg (1999 / 1000) le_rfl X X_le_envelope (rho4 + dOther) (fun i =>
      cond_upper_by_in i 28 (by omega) (by omega) (fun a w => (1999 : ℝ) / 1000 < X a w)
        (fun wIn => repeats wIn ≤ 4)
        (fun s hs a w hlt hgood => by
          by_contra hrep
          have h5 : 5 ≤ repeats (leavesEquivGen 28 s hs w).1 := by omega
          have hup_bin : binX (leavesEquivGen 28 s hs w).1 ≤ (1 - 1 / (28 : ℝ)) ^ 5 * v 28 := by
            refine (binX_upper (by norm_num : 0 < 28) _).trans ?_
            exact mul_le_mul_of_nonneg_right
              (pow_le_pow_of_le_one (by norm_num) (by norm_num) h5) (v_nonneg 28)
          have hX := cond_X_eq i 28 s hs a w
          have hoth := hgood.2.1
          have hth := thresh_28_rep5_lt_1999
          have hXle : X a.1 w < 1999 / 1000 := by rw [hX]; linarith
          exact hlt.not_ge hXle.le)
        rho4 (by rw [repeats_le4_prob]))
    change xTail (1999 / 1000) ≤ _ at hup
    have h1 : 0 ≤ (Q 29 + Q 30 + Q 31) * dOther :=
      mul_nonneg (by linarith [Q_nonneg 29, Q_nonneg 30, Q_nonneg 31]) dOther_nn
    have h2 : 0 ≤ (Q 29 + Q 30 + Q 31) * R :=
      mul_nonneg (by linarith [Q_nonneg 29, Q_nonneg 30, Q_nonneg 31]) R_nonneg
    unfold E_common hMass at *
    linarith [dPairs_nn]

/-! ### The Six Target Inequalities -/

lemma xTail_anti {c₁ c₂ : ℝ} (hc : c₁ ≤ c₂) : xTail c₂ ≤ xTail c₁ := by
  unfold xTail
  exact expect_le_expect fun a _ => expect_le_expect fun w _ => by
    split_ifs with h₁ h₂
    · exact le_rfl
    · exact absurd (lt_of_le_of_lt hc h₁) h₂
    · norm_num
    · exact le_rfl

/-- Target 1: `928 * y(2.30) < y(2.26) < 929 * y(2.30)` -/
theorem y_ratio_bounds :
    928 * yTail (230 / 100) < yTail (226 / 100) ∧
    yTail (226 / 100) < 929 * yTail (230 / 100) := by
  have hy226 := abs_le.mp yTail_226_enc
  have hy230 := abs_le.mp yTail_230_enc
  have hQ := Q28_enc
  have hh := hMass_enc
  have hE := E_common_bound
  have hS := S0_pos
  constructor
  · have hc : (928 : ℝ) * ((1086755092650 + 31250 : ℝ) / 10 ^ 15) <
        (1007458232446041 + 1086755092647 - 31250 : ℝ) / 10 ^ 15 := by norm_num
    have hcs := mul_lt_mul_of_pos_right hc hS
    linarith
  · have hc : (1007458232446042 + 1086755092650 + 31250 : ℝ) / 10 ^ 15 <
        929 * ((1086755092647 - 31250 : ℝ) / 10 ^ 15) := by norm_num
    have hcs := mul_lt_mul_of_pos_right hc hS
    linarith

/-- Target 2: `0 ≤ 9,000,000,000 * (x(2.26) - x(2.30)) < x(2.30)` -/
theorem x_diff_bounds :
    0 ≤ (9000000000 : ℝ) * (xTail (226 / 100) - xTail (230 / 100)) ∧
    (9000000000 : ℝ) * (xTail (226 / 100) - xTail (230 / 100)) < xTail (230 / 100) := by
  have hx226 := abs_le.mp xTail_226_enc
  have hx230 := abs_le.mp xTail_230_enc
  have hQ := Q28_enc
  have hh := hMass_enc
  have hrho := rho_enc
  have hE := E_common_bound
  have hS := S0_pos
  have hmono : xTail (230 / 100) ≤ xTail (226 / 100) := xTail_anti (by norm_num)
  constructor
  · linarith
  · have hrhoQ : (630058268253 : ℝ) / 10 ^ 12 * ((1007458232446041 : ℝ) / 10 ^ 15 * S0) ≤ rho * Q 28 :=
      mul_le_mul hrho.1 hQ.1 (mul_nonneg (by positivity) hS.le) (by linarith)
    have hc : (9000000000 : ℝ) * (2 * (31250 : ℝ) / 10 ^ 15) <
        (630058268253 : ℝ) / 10 ^ 12 * ((1007458232446041 : ℝ) / 10 ^ 15) +
          (1086755092647 - 31250 : ℝ) / 10 ^ 15 := by norm_num
    have hcs := mul_lt_mul_of_pos_right hc hS
    linarith

/-- Target 3: `x(2.26) < y(2.26)` yet `x(2.30) > 580 * y(2.30)` -/
theorem reversal_bounds :
    xTail (226 / 100) < yTail (226 / 100) ∧
    580 * yTail (230 / 100) < xTail (230 / 100) := by
  have hx226 := abs_le.mp xTail_226_enc
  have hx230 := abs_le.mp xTail_230_enc
  have hy226 := abs_le.mp yTail_226_enc
  have hy230 := abs_le.mp yTail_230_enc
  have hQ := Q28_enc
  have hh := hMass_enc
  have hrho := rho_enc
  have hE := E_common_bound
  have hS := S0_pos
  have hrhoQ_lo : (630058268253 : ℝ) / 10 ^ 12 * ((1007458232446041 : ℝ) / 10 ^ 15 * S0) ≤ rho * Q 28 :=
    mul_le_mul hrho.1 hQ.1 (mul_nonneg (by positivity) hS.le) (by linarith)
  have hrhoQ_hi : rho * Q 28 ≤ (630058268254 : ℝ) / 10 ^ 12 * ((1007458232446042 : ℝ) / 10 ^ 15 * S0) :=
    mul_le_mul hrho.2 hQ.2 (Q_nonneg 28) (by positivity)
  constructor
  · have hc : (630058268254 : ℝ) / 10 ^ 12 * ((1007458232446042 : ℝ) / 10 ^ 15) +
        (1086755092650 + 31250 : ℝ) / 10 ^ 15 <
        (1007458232446041 + 1086755092647 - 31250 : ℝ) / 10 ^ 15 := by norm_num
    have hcs := mul_lt_mul_of_pos_right hc hS
    linarith
  · have hc : (580 : ℝ) * ((1086755092650 + 31250 : ℝ) / 10 ^ 15) <
        (630058268253 : ℝ) / 10 ^ 12 * ((1007458232446041 : ℝ) / 10 ^ 15) +
          (1086755092647 - 31250 : ℝ) / 10 ^ 15 := by norm_num
    have hcs := mul_lt_mul_of_pos_right hc hS
    linarith

lemma rel_diff_common (u : ℝ) (hu : |u - (Q 28 + hMass)| ≤ E_common) :
    (109 : ℝ) / 10 ^ 6 < (u - xTail (1999 / 1000)) / u ∧
    (u - xTail (1999 / 1000)) / u < 110 / 10 ^ 6 := by
  have hu' := abs_le.mp hu
  have hx := abs_le.mp xTail_1999_enc
  have hQ := Q28_enc
  have hh := hMass_enc
  have hrho4 := rho4_enc
  have hE := E_common_bound
  have hS := S0_pos
  have hu_pos : 0 < u := by
    have hc : (0 : ℝ) < (1007458232446041 + 1086755092647 - 31250 : ℝ) / 10 ^ 15 := by norm_num
    have hcs := mul_lt_mul_of_pos_right hc hS
    linarith
  have h1m_lo : (1 - (999890543209 : ℝ) / 10 ^ 12) * ((1007458232446041 : ℝ) / 10 ^ 15 * S0) ≤ (1 - rho4) * Q 28 :=
    mul_le_mul (by linarith) hQ.1 (mul_nonneg (by positivity) hS.le) (by linarith)
  have h1m_hi : (1 - rho4) * Q 28 ≤ (1 - (999890543208 : ℝ) / 10 ^ 12) * ((1007458232446042 : ℝ) / 10 ^ 15 * S0) :=
    mul_le_mul (by linarith) hQ.2 (Q_nonneg 28) (by norm_num)
  constructor
  · rw [lt_div_iff₀ hu_pos]
    have hc : (109 : ℝ) / 10 ^ 6 * ((1007458232446042 + 1086755092650 + 31250 : ℝ) / 10 ^ 15) <
        (1 - (999890543209 : ℝ) / 10 ^ 12) * ((1007458232446041 : ℝ) / 10 ^ 15) -
          2 * ((31250 : ℝ) / 10 ^ 15) := by norm_num
    have hcs := mul_lt_mul_of_pos_right hc hS
    linarith
  · rw [div_lt_iff₀ hu_pos]
    have hc : (1 - (999890543208 : ℝ) / 10 ^ 12) * ((1007458232446042 : ℝ) / 10 ^ 15) +
          2 * ((31250 : ℝ) / 10 ^ 15) <
        (110 : ℝ) / 10 ^ 6 * ((1007458232446041 + 1086755092647 - 31250 : ℝ) / 10 ^ 15) := by norm_num
    have hcs := mul_lt_mul_of_pos_right hc hS
    linarith

/-- Target 4: Relative difference `(y(1.999) - x(1.999)) / y(1.999)` in `(109 ppm, 110 ppm)` -/
theorem rel_diff_y_1999 :
    (109 : ℝ) / 10 ^ 6 < (yTail (1999 / 1000) - xTail (1999 / 1000)) / yTail (1999 / 1000) ∧
    (yTail (1999 / 1000) - xTail (1999 / 1000)) / yTail (1999 / 1000) < 110 / 10 ^ 6 :=
  rel_diff_common (yTail (1999 / 1000)) yTail_1999_enc

/-- Target 5: Relative difference `(z(1.999) - x(1.999)) / z(1.999)` in `(109 ppm, 110 ppm)` -/
theorem rel_diff_z_1999 :
    (109 : ℝ) / 10 ^ 6 < (zTail (1999 / 1000) - xTail (1999 / 1000)) / zTail (1999 / 1000) ∧
    (zTail (1999 / 1000) - xTail (1999 / 1000)) / zTail (1999 / 1000) < 110 / 10 ^ 6 :=
  rel_diff_common (zTail (1999 / 1000)) zTail_1999_enc

/-- Target 6: `2^-193 < z(1.999) < 2^-192` -/
theorem z_1999_bounds :
    1 / (2 : ℝ) ^ 193 < zTail (1999 / 1000) ∧ zTail (1999 / 1000) < 1 / (2 : ℝ) ^ 192 := by
  have hz := abs_le.mp zTail_1999_enc
  have hQ := Q28_enc
  have hh := hMass_enc
  have hE := E_common_bound
  have hS := S0_pos
  have h2S : (1 : ℝ) / (2 : ℝ) ^ 192 = 2 * S0 := by
    rw [S0_def, show (193 : ℕ) = 192 + 1 by rfl, pow_succ]
    ring
  rw [← S0_def, h2S]
  constructor
  · have hc : (1 : ℝ) < (1007458232446041 + 1086755092647 - 31250 : ℝ) / 10 ^ 15 := by norm_num
    have hcs := mul_lt_mul_of_pos_right hc hS
    linarith
  · have hc : (1007458232446042 + 1086755092650 + 31250 : ℝ) / 10 ^ 15 < 2 := by norm_num
    have hcs := mul_lt_mul_of_pos_right hc hS
    linarith

end ForsReversal
