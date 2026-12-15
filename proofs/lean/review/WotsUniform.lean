import Mathlib

/-!
# TASK-045361: exactly uniform bits from a uniform WOTS+C digit vector

Model. A vector of n digits of b bits is stored as its bit matrix x : Fin b → Fin n → Fin 2
(x i p = bit i of digit p). toDigits is the bijection to Fin n → Fin (2^b), with
digit p = Σ_i x i p * 2^i. S b n T is the set of vectors with digit sum T (R4: b = 4, n = 32,
T = 240). The column total of column i is the number of ones in bit position i; the profile is
the vector of the b column totals.

A function f on S (with the uniform law on S) gives an exactly uniform output on Fin M iff
every value has M * #{f = j} = #S. It is conditionally uniform given the profile iff the same
holds inside every profile class.
-/

open Finset

noncomputable section
open Classical

namespace Wots

abbrev Bits (b n : ℕ) := Fin b → Fin n → Fin 2

/-- Column total: number of ones in bit position i. -/
def colTotal {b n : ℕ} (x : Bits b n) (i : Fin b) : ℕ := ∑ p, ((x i p : Fin 2) : ℕ)

/-- Value of digit p. -/
def digit {b n : ℕ} (x : Bits b n) (p : Fin n) : ℕ := ∑ i : Fin b, ((x i p : Fin 2) : ℕ) * 2 ^ (i : ℕ)

/-- Bijection between bit matrices and digit vectors. -/
def toDigits {b n : ℕ} : Bits b n ≃ (Fin n → Fin (2 ^ b)) :=
  (Equiv.piComm _).trans (Equiv.piCongrRight fun _ => finFunctionFinEquiv)

lemma toDigits_val {b n : ℕ} (x : Bits b n) (p : Fin n) : ((toDigits x p : Fin (2 ^ b)) : ℕ) = digit x p := by
  simp [toDigits, digit, Equiv.piComm]

lemma digit_sum {b n : ℕ} (x : Bits b n) : ∑ p, digit x p = ∑ i : Fin b, 2 ^ (i : ℕ) * colTotal x i := by
  unfold digit colTotal
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [Finset.mul_sum]
  exact Finset.sum_congr rfl fun p _ => by ring

/-- The accepted digit set: digit sum T. -/
def S (b n T : ℕ) : Finset (Bits b n) := univ.filter fun x => ∑ p, digit x p = T

lemma mem_S_iff_digits {b n T : ℕ} (x : Bits b n) :
    x ∈ S b n T ↔ ∑ p, ((toDigits x p : Fin (2 ^ b)) : ℕ) = T := by
  simp [S, toDigits_val]

lemma mem_S_iff_cols {b n T : ℕ} (x : Bits b n) :
    x ∈ S b n T ↔ ∑ i : Fin b, 2 ^ (i : ℕ) * colTotal x i = T := by
  simp [S, digit_sum]

/-! ## Uniform outputs -/

/-- f is exactly uniform on Fin M. -/
def Uniform {α : Type*} {M : ℕ} (f : α → Fin M) : Prop :=
  ∀ j, M * Nat.card {a // f a = j} = Nat.card α

/-- f is uniform on Fin M conditionally on every value of the label L. -/
def CondUniform {α κ : Type*} (L : α → κ) {M : ℕ} (f : α → Fin M) : Prop :=
  ∀ k j, M * Nat.card {a // L a = k ∧ f a = j} = Nat.card {a // L a = k}

lemma card_fst_eq (M q : ℕ) (j : Fin M) : Nat.card {r : Fin M × Fin q // r.1 = j} = q := by
  rw [Nat.card_congr (show {r : Fin M × Fin q // r.1 = j} ≃ Fin q from
    { toFun := fun r => r.1.2
      invFun := fun s => ⟨(j, s), rfl⟩
      left_inv := fun r => by
        obtain ⟨⟨j', s⟩, h⟩ := r
        simp only at h
        subst h; rfl
      right_inv := fun s => rfl })]
  simp

/-- Generic counting fact: a conditionally uniform map to Fin M exists iff M divides every class. -/
theorem exists_condUniform_iff {α κ : Type*} [Finite α] (L : α → κ) {M : ℕ} (hM : 0 < M) :
    (∃ f : α → Fin M, CondUniform L f) ↔ ∀ k, M ∣ Nat.card {a // L a = k} := by
  constructor
  · rintro ⟨f, hf⟩ k
    exact ⟨_, (hf k ⟨0, hM⟩).symm⟩
  · intro h
    choose q hq using h
    have : Fintype α := Fintype.ofFinite α
    let e : ∀ k, {a // L a = k} ≃ Fin M × Fin (q k) := fun k =>
      (Fintype.equivFinOfCardEq (Nat.card_eq_fintype_card.symm.trans (hq k))).trans finProdFinEquiv.symm
    let f : α → Fin M := fun a => (e (L a) ⟨a, rfl⟩).1
    have hf : ∀ k (p : {a // L a = k}), f p.1 = (e k p).1 := by
      rintro k ⟨a, rfl⟩; rfl
    refine ⟨f, fun k j => ?_⟩
    have h1 : Nat.card {a // L a = k ∧ f a = j} = Nat.card {p : {a // L a = k} // (e k p).1 = j} :=
      Nat.card_congr ((Equiv.subtypeSubtypeEquivSubtypeInter (fun a => L a = k) (fun a => f a = j)).symm.trans
        (Equiv.subtypeEquivRight fun p => by rw [hf k p]))
    have h2 : Nat.card {p : {a // L a = k} // (e k p).1 = j} = Nat.card {r : Fin M × Fin (q k) // r.1 = j} :=
      Nat.card_congr (Equiv.subtypeEquiv (e k) fun _ => Iff.rfl)
    rw [h1, h2, card_fst_eq, hq k]

theorem exists_uniform_iff {α : Type*} [Finite α] {M : ℕ} (hM : 0 < M) :
    (∃ f : α → Fin M, Uniform f) ↔ M ∣ Nat.card α := by
  constructor
  · rintro ⟨f, hf⟩
    exact ⟨_, (hf ⟨0, hM⟩).symm⟩
  · intro h
    have c2 : Nat.card {a : α // (fun _ : α => ()) a = ()} = Nat.card α :=
      Nat.card_congr (Equiv.subtypeUnivEquiv fun a => rfl)
    obtain ⟨f, hf⟩ := (exists_condUniform_iff (fun _ : α => ()) hM).2
      (fun k => by cases k; rw [c2]; exact h)
    refine ⟨f, fun j => ?_⟩
    have c1 : Nat.card {a : α // (fun _ : α => ()) a = () ∧ f a = j} = Nat.card {a // f a = j} :=
      Nat.card_congr (Equiv.subtypeEquivRight fun a => by simp)
    have := hf () j
    rwa [c1, c2] at this

/-! ## Profile classes -/

lemma fin2_cases (v : Fin 2) : v = 0 ∨ v = 1 := by fin_cases v <;> simp

lemma card_col (n k : ℕ) : Nat.card {c : Fin n → Fin 2 // ∑ p, ((c p : Fin 2) : ℕ) = k} = n.choose k := by
  have hval : ∀ v : Fin 2, (if v = 1 then 1 else 0 : ℕ) = (v : ℕ) := by
    intro v; rcases fin2_cases v with h | h <;> simp [h]
  have hval' : ∀ (q : Prop) [Decidable q], (((if q then (1 : Fin 2) else 0 : Fin 2)) : ℕ) = if q then 1 else 0 := by
    intro q _; split_ifs <;> rfl
  have e : {c : Fin n → Fin 2 // ∑ p, ((c p : Fin 2) : ℕ) = k} ≃ {s : Finset (Fin n) // s.card = k} :=
    { toFun := fun c => ⟨univ.filter (fun p => c.1 p = 1),
        (Finset.card_filter _ _).trans ((Finset.sum_congr rfl fun p _ => hval (c.1 p)).trans c.2)⟩
      invFun := fun s => ⟨fun p => if p ∈ s.1 then 1 else 0, by
        rw [Finset.sum_congr rfl (fun p _ => hval' (p ∈ s.1)), ← Finset.card_filter]
        simpa using s.2⟩
      left_inv := fun c => by
        apply Subtype.ext; funext p
        rcases fin2_cases (c.1 p) with h | h <;> simp [h]
      right_inv := fun s => by
        apply Subtype.ext; ext p; simp }
  rw [Nat.card_congr e, Nat.card_eq_fintype_card, Fintype.card_finset_len, Fintype.card_fin]

/-- Size of a profile class among all bit matrices. -/
theorem card_profile {b n : ℕ} (k : Fin b → ℕ) :
    Nat.card {x : Bits b n // colTotal x = k} = ∏ i, n.choose (k i) := by
  have e : {x : Bits b n // colTotal x = k} ≃ ∀ i, {c : Fin n → Fin 2 // ∑ p, ((c p : Fin 2) : ℕ) = k i} :=
    (Equiv.subtypeEquivRight fun x => by rw [funext_iff]; rfl).trans Equiv.subtypePiEquivPi
  rw [Nat.card_congr e, Nat.card_pi]
  exact Finset.prod_congr rfl fun i _ => card_col n (k i)

/-- The type of accepted vectors, with the profile label. -/
abbrev SS (b n T : ℕ) := {x : Bits b n // x ∈ S b n T}

def profile {b n T : ℕ} (a : SS b n T) : Fin b → ℕ := colTotal a.1

/-- Size of a profile class inside S. -/
theorem card_class {b n T : ℕ} (k : Fin b → ℕ) :
    Nat.card {a : SS b n T // profile a = k} =
      if ∑ i : Fin b, 2 ^ (i : ℕ) * k i = T then ∏ i, n.choose (k i) else 0 := by
  split_ifs with hk
  · rw [← card_profile k]
    have e : {a : SS b n T // profile a = k} ≃ {x : Bits b n // colTotal x = k} :=
      (Equiv.subtypeSubtypeEquivSubtypeInter (fun x => x ∈ S b n T) (fun x => colTotal x = k)).trans
        (Equiv.subtypeEquivRight fun x => ⟨fun h => h.2, fun h => ⟨by rw [mem_S_iff_cols, h]; exact hk, h⟩⟩)
    exact Nat.card_congr e
  · rw [Nat.card_eq_zero]
    left
    refine ⟨fun a => hk ?_⟩
    have := (mem_S_iff_cols a.1.1).1 a.1.2
    rw [← a.2]; exact this

/-- Conditional uniformity given the column totals reduces to divisibility of class sizes. -/
theorem exists_condUniform_profile_iff {b n T M : ℕ} (hM : 0 < M) :
    (∃ f : SS b n T → Fin M, CondUniform profile f) ↔
      ∀ k : Fin b → ℕ, ∑ i : Fin b, 2 ^ (i : ℕ) * k i = T → M ∣ ∏ i, n.choose (k i) := by
  rw [exists_condUniform_iff profile hM]
  constructor
  · intro h k hk
    have := h k
    rwa [card_class, if_pos hk] at this
  · intro h k
    rw [card_class]
    split_ifs with hk
    · exact h k hk
    · exact dvd_zero M

end Wots


open Finset

namespace Wots

/-! ## Two-adic valuation of C(2^m, k) -/

lemma geom2 (t : ℕ) : ∑ i ∈ range t, 2 ^ i + 1 = 2 ^ t := by
  induction t with
  | zero => simp
  | succ t ih => rw [sum_range_succ, pow_succ]; omega

open Polynomial in
/-- C(2^m - 1, j) is odd for j < 2^m. -/
lemma choose_two_pow_sub_one_odd (m j : ℕ) (hj : j < 2 ^ m) : Odd ((2 ^ m - 1).choose j) := by
  rw [← ZMod.natCast_eq_one_iff_odd]
  have hpos : 1 ≤ 2 ^ m := Nat.one_le_two_pow
  have hne : (X + 1 : (ZMod 2)[X]) ≠ 0 := by
    have := X_add_C_ne_zero (1 : ZMod 2); simpa using this
  have h1 : (X + 1 : (ZMod 2)[X]) ^ (2 ^ m - 1) * (X + 1) = X ^ 2 ^ m + 1 := by
    rw [← pow_succ, Nat.sub_add_cancel hpos, add_pow_char_pow, one_pow]
  have h2 : (∑ i ∈ range (2 ^ m), (X : (ZMod 2)[X]) ^ i) * (X + 1) = X ^ 2 ^ m + 1 := by
    have := geom_sum_mul (X : (ZMod 2)[X]) (2 ^ m)
    rw [CharTwo.sub_eq_add, CharTwo.sub_eq_add] at this
    exact this
  have key : (X + 1 : (ZMod 2)[X]) ^ (2 ^ m - 1) = ∑ i ∈ range (2 ^ m), X ^ i :=
    mul_right_cancel₀ hne (h1.trans h2.symm)
  have hc := congrArg (fun P => Polynomial.coeff P j) key
  simp only [coeff_X_add_one_pow, finset_sum_coeff, coeff_X_pow] at hc
  rw [hc, Finset.sum_ite_eq]
  simp [hj]

/-- k = 2^e * o with o odd, e = v_2(k). -/
lemma two_adic_split (k : ℕ) (hk : 0 < k) :
    ∃ o, Odd o ∧ k = 2 ^ padicValNat 2 k * o := by
  obtain ⟨o, ho⟩ := (pow_padicValNat_dvd : 2 ^ padicValNat 2 k ∣ k)
  refine ⟨o, ?_, ho⟩
  rw [Nat.odd_iff]
  by_contra h
  have h2 : 2 ∣ o := by omega
  obtain ⟨o', rfl⟩ := h2
  have : 2 ^ (padicValNat 2 k + 1) ∣ k := ⟨o', by
    calc k = 2 ^ padicValNat 2 k * (2 * o') := ho
      _ = 2 ^ (padicValNat 2 k + 1) * o' := by rw [pow_succ]; ring⟩
  exact (pow_succ_padicValNat_not_dvd (p := 2) hk.ne') this

lemma choose_identity (m k : ℕ) (hk : 0 < k) :
    2 ^ m * (2 ^ m - 1).choose (k - 1) = (2 ^ m).choose k * k := by
  have := Nat.succ_mul_choose_eq (2 ^ m - 1) (k - 1)
  have hpos : 1 ≤ 2 ^ m := Nat.one_le_two_pow
  rwa [Nat.succ_eq_add_one, Nat.sub_add_cancel hpos, Nat.succ_eq_add_one, Nat.sub_add_cancel hk] at this

/-- Exponent attached to one column total. -/
def rho (m k : ℕ) : ℕ := if 0 < k ∧ k < 2 ^ m then m - padicValNat 2 k else 0

lemma val_lt (m k : ℕ) (hk0 : 0 < k) (hk : k < 2 ^ m) : padicValNat 2 k < m := by
  have h := (Nat.le_of_dvd hk0 (pow_padicValNat_dvd : 2 ^ padicValNat 2 k ∣ k)).trans_lt hk
  exact (Nat.pow_lt_pow_iff_right (by norm_num)).1 h

/-- Core binomial fact: 2^(m - v_2 k) divides C(2^m, k) exactly. -/
lemma choose_val (m k : ℕ) (hk0 : 0 < k) (hk : k < 2 ^ m) :
    2 ^ (m - padicValNat 2 k) ∣ (2 ^ m).choose k ∧ ¬ 2 ^ (m - padicValNat 2 k + 1) ∣ (2 ^ m).choose k := by
  set e := padicValNat 2 k
  obtain ⟨o, ho, hko⟩ := two_adic_split k hk0
  have hem : e < m := val_lt m k hk0 hk
  have hodd := choose_two_pow_sub_one_odd m (k - 1) (by omega)
  set c' := (2 ^ m - 1).choose (k - 1)
  have hid := choose_identity m k hk0
  have h2m : 2 ^ m = 2 ^ e * 2 ^ (m - e) := by rw [← pow_add, Nat.add_sub_cancel' hem.le]
  have hcan : 2 ^ (m - e) * c' = (2 ^ m).choose k * o := by
    have h' : 2 ^ e * (2 ^ (m - e) * c') = 2 ^ e * ((2 ^ m).choose k * o) := by
      have hh : (2 ^ m).choose k * k = (2 ^ m).choose k * (2 ^ e * o) :=
        congrArg (fun z => (2 ^ m).choose k * z) hko
      have h3 : 2 ^ e * (2 ^ (m - e) * c') = 2 ^ m * c' := by rw [h2m]; ring
      rw [h3, hid, hh]; ring
    exact Nat.eq_of_mul_eq_mul_left (by positivity) h'
  have hcop : Nat.Coprime (2 ^ (m - e)) o := Nat.Coprime.pow_left _ (Nat.coprime_two_left.2 ho)
  refine ⟨hcop.dvd_of_dvd_mul_right ⟨c', hcan.symm⟩, fun hdiv => ?_⟩
  have : 2 ^ (m - e + 1) ∣ 2 ^ (m - e) * c' := hcan ▸ Dvd.dvd.mul_right hdiv o
  rw [pow_succ] at this
  have h2 : 2 ∣ c' := Nat.dvd_of_mul_dvd_mul_left (by positivity) this
  exact (Nat.not_even_iff_odd.2 hodd) (even_iff_two_dvd.2 h2)

lemma rho_dvd (m k : ℕ) : 2 ^ rho m k ∣ (2 ^ m).choose k := by
  unfold rho
  split_ifs with h
  · exact (choose_val m k h.1 h.2).1
  · simp

/-! ## Covering argument -/

lemma low_bound (b t m : ℕ) (k : Fin b → ℕ) (hk : ∀ i, k i ≤ 2 ^ m) :
    ∑ i ∈ univ.filter (fun i : Fin b => ¬ t ≤ (i : ℕ)), 2 ^ (i : ℕ) * k i + 2 ^ m ≤ 2 ^ (m + t) := by
  have h1 : ∑ i ∈ univ.filter (fun i : Fin b => ¬ t ≤ (i : ℕ)), 2 ^ (i : ℕ) * k i ≤
      ∑ i ∈ univ.filter (fun i : Fin b => ¬ t ≤ (i : ℕ)), 2 ^ (i : ℕ) * 2 ^ m :=
    Finset.sum_le_sum fun i _ => Nat.mul_le_mul_left _ (hk i)
  have h2 : ∑ i ∈ univ.filter (fun i : Fin b => ¬ t ≤ (i : ℕ)), 2 ^ (i : ℕ) ≤ ∑ i ∈ range t, 2 ^ i := by
    calc ∑ i ∈ univ.filter (fun i : Fin b => ¬ t ≤ (i : ℕ)), 2 ^ (i : ℕ)
        = ∑ i ∈ (univ.filter (fun i : Fin b => ¬ t ≤ (i : ℕ))).map Fin.valEmbedding, 2 ^ i := by
          rw [Finset.sum_map]; rfl
      _ ≤ _ := ?_
    apply Finset.sum_le_sum_of_subset
    intro x hx
    simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and, Fin.valEmbedding_apply] at hx
    obtain ⟨i, hi, rfl⟩ := hx
    exact Finset.mem_range.2 (by omega)
  have h3 := geom2 t
  rw [← Finset.sum_mul] at h1
  calc _ ≤ (∑ i ∈ univ.filter (fun i : Fin b => ¬ t ≤ (i : ℕ)), 2 ^ (i : ℕ)) * 2 ^ m + 2 ^ m := by omega
    _ ≤ (∑ i ∈ range t, 2 ^ i) * 2 ^ m + 2 ^ m := by
        have := Nat.mul_le_mul_right (2 ^ m) h2; omega
    _ = 2 ^ (m + t) := by rw [← add_one_mul, h3, pow_add]; ring

lemma cover_point (m b : ℕ) (hb : 1 ≤ b) (hbm : b ≤ m) (k : Fin b → ℕ) (hk : ∀ i, k i ≤ 2 ^ m)
    (hs : ∑ i : Fin b, 2 ^ (i : ℕ) * k i = 2 ^ (m - 1) * (2 ^ b - 1)) (t : ℕ) (ht : t < b) :
    ∃ i : Fin b, t ≤ (i : ℕ) ∧ (i : ℕ) + 1 ≤ t + rho m (k i) := by
  by_contra hcon
  push_neg at hcon
  -- every high term is divisible by 2^(m+t)
  have hdiv : ∀ i : Fin b, t ≤ (i : ℕ) → 2 ^ (m + t) ∣ 2 ^ (i : ℕ) * k i := by
    intro i hi
    have hr := hcon i hi
    by_cases h0 : k i = 0
    · rw [h0]; simp
    by_cases hn : k i = 2 ^ m
    · rw [hn, ← pow_add]; exact pow_dvd_pow 2 (by omega)
    have hlt : k i < 2 ^ m := lt_of_le_of_ne (hk i) hn
    have hpos : 0 < k i := Nat.pos_of_ne_zero h0
    have hem := val_lt m (k i) hpos hlt
    unfold rho at hr
    rw [if_pos ⟨hpos, hlt⟩] at hr
    have : 2 ^ (m + t) ∣ 2 ^ (i : ℕ) * 2 ^ padicValNat 2 (k i) := by
      rw [← pow_add]; exact pow_dvd_pow 2 (by omega)
    exact this.trans (Nat.mul_dvd_mul_left _ pow_padicValNat_dvd)
  rw [← Finset.sum_filter_add_sum_filter_not univ (fun i : Fin b => t ≤ (i : ℕ))] at hs
  obtain ⟨h, hh⟩ := Finset.dvd_sum fun i hi => hdiv i (Finset.mem_filter.1 hi).2
  rw [hh] at hs
  have hL := low_bound b t m k hk
  set L := ∑ i ∈ univ.filter (fun i : Fin b => ¬ t ≤ (i : ℕ)), 2 ^ (i : ℕ) * k i
  -- arithmetic contradiction
  have hm1 : 1 ≤ m := le_trans hb hbm
  set A := 2 ^ (m - 1) with hA
  set Q := 2 ^ t with hQ
  set R := 2 ^ (b - 1 - t) with hR
  have e1 : 2 ^ m = 2 * A := by rw [hA, ← pow_succ']; congr 1; omega
  have e2 : 2 ^ (m + t) = 2 * A * Q := by rw [pow_add, e1]
  have e3 : 2 ^ b = 2 * Q * R := by
    rw [hQ, hR, ← pow_succ', ← pow_add]; congr 1; omega
  have hApos : 0 < A := by positivity
  have hQpos : 0 < Q := by positivity
  have hRpos : 1 ≤ R := Nat.one_le_two_pow
  rw [e2] at hs hL
  rw [e1] at hL
  rw [e3] at hs
  zify [show 1 ≤ 2 * Q * R by nlinarith] at hs hL
  have hD : (L : ℤ) + A = 2 * A * Q * ((R : ℤ) - h) := by linarith
  rcases le_or_gt ((R : ℤ) - h) 0 with hneg | hpos
  · have : 2 * (A : ℤ) * Q * ((R : ℤ) - h) ≤ 0 :=
      mul_nonpos_of_nonneg_of_nonpos (by positivity) hneg
    have : (0 : ℤ) ≤ L := by positivity
    have : (0 : ℤ) < A := by exact_mod_cast hApos
    linarith
  · have h1 : (1 : ℤ) ≤ (R : ℤ) - h := by omega
    have : 2 * (A : ℤ) * Q * 1 ≤ 2 * (A : ℤ) * Q * ((R : ℤ) - h) :=
      mul_le_mul_of_nonneg_left h1 (by positivity)
    have : (0 : ℤ) < A := by exact_mod_cast hApos
    linarith

/-- The covering argument: the column exponents sum to at least b. -/
theorem cover (m b : ℕ) (hb : 1 ≤ b) (hbm : b ≤ m) (k : Fin b → ℕ) (hk : ∀ i, k i ≤ 2 ^ m)
    (hs : ∑ i : Fin b, 2 ^ (i : ℕ) * k i = 2 ^ (m - 1) * (2 ^ b - 1)) :
    b ≤ ∑ i, rho m (k i) := by
  have hsub : range b ⊆ univ.biUnion (fun i : Fin b => Ico ((i : ℕ) + 1 - rho m (k i)) ((i : ℕ) + 1)) := by
    intro t ht
    obtain ⟨i, hi1, hi2⟩ := cover_point m b hb hbm k hk hs t (Finset.mem_range.1 ht)
    exact Finset.mem_biUnion.2 ⟨i, Finset.mem_univ _, Finset.mem_Ico.2 ⟨by omega, by omega⟩⟩
  calc b = (range b).card := (Finset.card_range b).symm
    _ ≤ (univ.biUnion (fun i : Fin b => Ico ((i : ℕ) + 1 - rho m (k i)) ((i : ℕ) + 1))).card :=
        Finset.card_le_card hsub
    _ ≤ ∑ i : Fin b, (Ico ((i : ℕ) + 1 - rho m (k i)) ((i : ℕ) + 1)).card := Finset.card_biUnion_le
    _ ≤ ∑ i : Fin b, rho m (k i) := Finset.sum_le_sum fun i _ => by rw [Nat.card_Ico]; omega

/-- Every class size at the balanced sum is divisible by 2^b. -/
theorem two_pow_dvd_class (m b : ℕ) (hb : 1 ≤ b) (hbm : b ≤ m) (k : Fin b → ℕ)
    (hs : ∑ i : Fin b, 2 ^ (i : ℕ) * k i = 2 ^ (m - 1) * (2 ^ b - 1)) :
    2 ^ b ∣ ∏ i, (2 ^ m).choose (k i) := by
  by_cases hk : ∀ i, k i ≤ 2 ^ m
  · have h1 : 2 ^ b ∣ 2 ^ (∑ i, rho m (k i)) := pow_dvd_pow 2 (cover m b hb hbm k hk hs)
    rw [← Finset.prod_pow_eq_pow_sum] at h1
    exact h1.trans (Finset.prod_dvd_prod_of_dvd _ _ fun i _ => rho_dvd m (k i))
  · push_neg at hk
    obtain ⟨i, hi⟩ := hk
    rw [Finset.prod_eq_zero (Finset.mem_univ i) (Nat.choose_eq_zero_of_lt hi)]
    exact dvd_zero _

/-- The extremal profile: only the top column is nonempty, with 2^m - 2^(m-b) ones. -/
def kstar (m b : ℕ) : Fin b → ℕ := fun i => if (i : ℕ) = b - 1 then 2 ^ m - 2 ^ (m - b) else 0

theorem kstar_sum (m b : ℕ) (hb : 1 ≤ b) (hbm : b ≤ m) :
    ∑ i : Fin b, 2 ^ (i : ℕ) * kstar m b i = 2 ^ (m - 1) * (2 ^ b - 1) := by
  rw [Fintype.sum_eq_single (⟨b - 1, by omega⟩ : Fin b) (fun i hi => by
    simp only [kstar]; rw [if_neg (fun h => hi (Fin.ext h))]; simp)]
  rw [show kstar m b ⟨b - 1, by omega⟩ = 2 ^ m - 2 ^ (m - b) by simp [kstar]]
  have e1 : 2 ^ m = 2 ^ (m - b) * 2 ^ (b - 1) * 2 := by
    rw [← pow_add, ← pow_succ]; congr 1; omega
  have e2 : 2 ^ (m - 1) = 2 ^ (m - b) * 2 ^ (b - 1) := by rw [← pow_add]; congr 1; omega
  have e3 : 2 ^ b = 2 ^ (b - 1) * 2 := by rw [← pow_succ]; congr 1; omega
  rw [e1, e2, e3]
  have : 1 ≤ 2 ^ (b - 1) := Nat.one_le_two_pow
  have : 1 ≤ 2 ^ (m - b) := Nat.one_le_two_pow
  zify [show 2 ^ (m - b) ≤ 2 ^ (m - b) * 2 ^ (b - 1) * 2 by nlinarith,
    show 1 ≤ 2 ^ (b - 1) * 2 by nlinarith]
  ring

theorem kstar_prod (m b : ℕ) (hb : 1 ≤ b) (_hbm : b ≤ m) :
    ∏ i, (2 ^ m).choose (kstar m b i) = (2 ^ m).choose (2 ^ (m - b)) := by
  rw [Fintype.prod_eq_single (⟨b - 1, by omega⟩ : Fin b) (fun i hi => by
    simp only [kstar]; rw [if_neg (fun h => hi (Fin.ext h))]; simp)]
  simp only [kstar]
  exact Nat.choose_symm (Nat.pow_le_pow_right (by norm_num) (Nat.sub_le m b))

theorem kstar_exact (m b : ℕ) (hb : 1 ≤ b) (hbm : b ≤ m) :
    2 ^ b ∣ (2 ^ m).choose (2 ^ (m - b)) ∧ ¬ 2 ^ (b + 1) ∣ (2 ^ m).choose (2 ^ (m - b)) := by
  have hlt : 2 ^ (m - b) < 2 ^ m := Nat.pow_lt_pow_right (by norm_num) (by omega)
  have h := choose_val m (2 ^ (m - b)) (by positivity) hlt
  rw [padicValNat.prime_pow] at h
  have : m - (m - b) = b := by omega
  rwa [this] at h

end Wots


namespace Wots

/-! ## Conditional uniform bits: the general power-of-two case -/

/-- For n = 2^m digits of b bits (1 ≤ b ≤ m) at sum n(2^b-1)/2, a conditionally uniform
output on 2^c symbols exists iff c ≤ b. -/
theorem cond_bits_general (m b c : ℕ) (hb : 1 ≤ b) (hbm : b ≤ m) :
    (∃ f : SS b (2 ^ m) (2 ^ (m - 1) * (2 ^ b - 1)) → Fin (2 ^ c), CondUniform profile f) ↔ c ≤ b := by
  rw [exists_condUniform_profile_iff (by positivity)]
  constructor
  · intro h
    have h1 := h (kstar m b) (kstar_sum m b hb hbm)
    rw [kstar_prod m b hb hbm] at h1
    by_contra hc
    push_neg at hc
    exact (kstar_exact m b hb hbm).2 ((pow_dvd_pow 2 hc).trans h1)
  · intro hc k hk
    exact (pow_dvd_pow 2 hc).trans (two_pow_dvd_class m b hb hbm k hk)

/-! ## R4 instance: 32 digits of 4 bits, sum 240 -/

lemma choose32_mod31 (k : ℕ) (hk : k ≤ 32) :
    k = 0 ∨ k = 1 ∨ k = 31 ∨ k = 32 ∨ 31 ∣ Nat.choose 32 k := by
  have H : (List.range 33).all (fun k => decide (k = 0 ∨ k = 1 ∨ k = 31 ∨ k = 32 ∨
      (Nat.factorial 32 / (Nat.factorial k * Nat.factorial (32 - k))) % 31 = 0)) = true := by
    decide +kernel
  rw [List.all_eq_true] at H
  have := H k (List.mem_range.2 (by omega))
  simp only [decide_eq_true_eq] at this
  rw [Nat.choose_eq_factorial_div_factorial hk]
  rcases this with h | h | h | h | h
  · exact Or.inl h
  · exact Or.inr (Or.inl h)
  · exact Or.inr (Or.inr (Or.inl h))
  · exact Or.inr (Or.inr (Or.inr (Or.inl h)))
  · exact Or.inr (Or.inr (Or.inr (Or.inr (Nat.dvd_of_mod_eq_zero h))))

lemma no_small_profile : ∀ a ∈ ({0, 1, 31, 32} : Finset ℕ), ∀ b ∈ ({0, 1, 31, 32} : Finset ℕ),
    ∀ c ∈ ({0, 1, 31, 32} : Finset ℕ), ∀ d ∈ ({0, 1, 31, 32} : Finset ℕ),
    a + 2 * b + 4 * c + 8 * d ≠ 240 := by decide

theorem thirtyone_dvd_class (k : Fin 4 → ℕ) (hk : ∑ i : Fin 4, 2 ^ (i : ℕ) * k i = 240) :
    31 ∣ ∏ i, (32 : ℕ).choose (k i) := by
  by_cases hbig : ∃ i, 32 < k i
  · obtain ⟨i, hi⟩ := hbig
    rw [Finset.prod_eq_zero (Finset.mem_univ i) (Nat.choose_eq_zero_of_lt hi)]
    exact dvd_zero _
  push_neg at hbig
  by_cases hsmall : ∀ i, k i ∈ ({0, 1, 31, 32} : Finset ℕ)
  · exfalso
    rw [Fin.sum_univ_four] at hk
    exact no_small_profile _ (hsmall 0) _ (hsmall 1) _ (hsmall 2) _ (hsmall 3) (by simpa using hk)
  push_neg at hsmall
  obtain ⟨i, hi⟩ := hsmall
  have := choose32_mod31 (k i) (hbig i)
  simp only [Finset.mem_insert, Finset.mem_singleton] at hi
  push_neg at hi
  rcases this with h | h | h | h | h
  · exact absurd h hi.1
  · exact absurd h hi.2.1
  · exact absurd h hi.2.2.1
  · exact absurd h hi.2.2.2
  · exact h.trans (Finset.dvd_prod_of_mem _ (Finset.mem_univ i))

theorem sixteen_dvd_class (k : Fin 4 → ℕ) (hk : ∑ i : Fin 4, 2 ^ (i : ℕ) * k i = 240) :
    16 ∣ ∏ i, (32 : ℕ).choose (k i) :=
  two_pow_dvd_class 5 4 (by norm_num) (by norm_num) k (by simpa using hk)

theorem dvd496_class (k : Fin 4 → ℕ) (hk : ∑ i : Fin 4, 2 ^ (i : ℕ) * k i = 240) :
    496 ∣ ∏ i, (32 : ℕ).choose (k i) :=
  Nat.Coprime.mul_dvd_of_dvd_of_dvd (by norm_num : Nat.Coprime 16 31)
    (sixteen_dvd_class k hk) (thirtyone_dvd_class k hk)

/-- Given the four column totals, the uniform output alphabets are exactly the divisors of 496. -/
theorem cond_alphabet_R4 (M : ℕ) (hM : 0 < M) :
    (∃ f : SS 4 32 240 → Fin M, CondUniform profile f) ↔ M ∣ 496 := by
  rw [exists_condUniform_profile_iff hM]
  constructor
  · intro h
    have h1 := h (kstar 5 4) (by simpa using kstar_sum 5 4 (by norm_num) (by norm_num))
    have h2 := kstar_prod 5 4 (by norm_num) (by norm_num)
    norm_num at h2
    rw [h2] at h1
    simpa [Nat.choose] using h1
  · intro h k hk
    exact h.trans (dvd496_class k hk)

/-- Largest conditionally uniform alphabet: 496 symbols. -/
theorem cond_alphabet_R4_max :
    (∃ f : SS 4 32 240 → Fin 496, CondUniform profile f) ∧
    ∀ M, 0 < M → (∃ f : SS 4 32 240 → Fin M, CondUniform profile f) → M ≤ 496 :=
  ⟨(cond_alphabet_R4 496 (by norm_num)).2 dvd_rfl,
   fun M hM h => Nat.le_of_dvd (by norm_num) ((cond_alphabet_R4 M hM).1 h)⟩

/-- Given the column totals: exactly 4 conditionally uniform bits. -/
theorem cond_bits_R4 (c : ℕ) :
    (∃ f : SS 4 32 240 → Fin (2 ^ c), CondUniform profile f) ↔ c ≤ 4 :=
  cond_bits_general 5 4 c (by norm_num) (by norm_num)

/-! ## Affine (GF(2)-linear plus constant) output bits -/

/-- Parity of the masked bits. -/
def parity {b n : ℕ} (a x : Bits b n) : Fin 2 := ∑ i, ∑ p, a i p * x i p

/-- Complement every bit (digit d ↦ 2^b - 1 - d). -/
def comp {b n : ℕ} (x : Bits b n) : Bits b n := fun i p => 1 - x i p

lemma comp_comp {b n : ℕ} (x : Bits b n) : comp (comp x) = x := by
  funext i p; simp only [comp]; rcases fin2_cases (x i p) with h | h <;> simp [h]

lemma colTotal_comp {b n : ℕ} (x : Bits b n) (i : Fin b) : colTotal (comp x) i + colTotal x i = n := by
  unfold colTotal comp
  rw [← Finset.sum_add_distrib]
  have : ∀ p, (((1 - x i p : Fin 2)) : ℕ) + ((x i p : Fin 2) : ℕ) = 1 := by
    intro p; rcases fin2_cases (x i p) with h | h <;> simp [h]
  simp [this]

lemma colTotal_le {b n : ℕ} (x : Bits b n) (i : Fin b) : colTotal x i ≤ n := by
  have := colTotal_comp x i; omega

lemma sum_two_pow (b : ℕ) : ∑ i : Fin b, 2 ^ (i : ℕ) + 1 = 2 ^ b := by
  rw [Fin.sum_univ_eq_sum_range (fun i => 2 ^ i)]; exact geom2 b

lemma comp_mem {b n T : ℕ} (hT : 2 * T = n * (2 ^ b - 1)) {x : Bits b n} (hx : x ∈ S b n T) :
    comp x ∈ S b n T := by
  rw [mem_S_iff_cols] at hx ⊢
  have h1 : ∑ i : Fin b, 2 ^ (i : ℕ) * colTotal (comp x) i + ∑ i : Fin b, 2 ^ (i : ℕ) * colTotal x i
      = n * (2 ^ b - 1) := by
    rw [← Finset.sum_add_distrib]
    simp only [← mul_add, colTotal_comp]
    have := sum_two_pow b
    rw [← Finset.sum_mul, show 2 ^ b - 1 = ∑ i : Fin b, 2 ^ (i : ℕ) by omega, mul_comm]
  omega

lemma parity_comp {b n : ℕ} (a x : Bits b n) (ha : ∑ i, ∑ p, a i p = 1) :
    parity a (comp x) = 1 - parity a x := by
  unfold parity comp
  simp only [mul_sub, mul_one, Finset.sum_sub_distrib, ha]

lemma fin2_flip (c P : Fin 2) : c + (1 - P) = 1 + (c + P) := by
  rcases fin2_cases c with h | h <;> rcases fin2_cases P with h' | h' <;> subst h <;> subst h' <;> decide

/-- Any odd-weight mask (plus any constant) gives an exactly uniform affine bit. -/
theorem affine_bit_uniform {b n T : ℕ} (hT : 2 * T = n * (2 ^ b - 1)) (a : Bits b n)
    (ha : ∑ i, ∑ p, a i p = 1) (c : Fin 2) :
    Uniform (fun s : SS b n T => c + parity a s.1) := by
  set f : SS b n T → Fin 2 := fun s => c + parity a s.1
  let σ : SS b n T → SS b n T := fun s => ⟨comp s.1, comp_mem hT s.2⟩
  have hσσ : ∀ s, σ (σ s) = s := fun s => Subtype.ext (comp_comp s.1)
  have hfσ : ∀ s, f (σ s) = 1 + f s := fun s => by
    simp only [f, σ, parity_comp a s.1 ha, fin2_flip]
  have e : {s // f s = 0} ≃ {s // f s = 1} :=
    { toFun := fun s => ⟨σ s.1, by rw [hfσ, s.2]; rfl⟩
      invFun := fun s => ⟨σ s.1, by rw [hfσ, s.2]; decide⟩
      left_inv := fun s => Subtype.ext (hσσ s.1)
      right_inv := fun s => Subtype.ext (hσσ s.1) }
  have h01 := Nat.card_congr e
  have hsplit : Nat.card {s // f s = 0} + Nat.card {s // f s = 1} = Nat.card (SS b n T) := by
    have e2 : {s // f s = 1} ≃ {s // ¬ f s = 0} :=
      Equiv.subtypeEquivRight fun s => by rcases fin2_cases (f s) with h | h <;> simp [h]
    rw [Nat.card_congr e2, Nat.card_eq_fintype_card, Nat.card_eq_fintype_card, Nat.card_eq_fintype_card,
      Fintype.card_subtype_compl]
    have : Fintype.card {s // f s = 0} ≤ Fintype.card (SS b n T) := Fintype.card_subtype_le _
    omega
  intro j
  rcases fin2_cases j with h | h <;> subst h <;> omega

/-- R4: an affine map gives one exactly uniform bit (e.g. the low bit of digit 0). -/
theorem affine_one_bit_R4 : ∃ (a : Bits 4 32) (c : Fin 2),
    Uniform (fun s : SS 4 32 240 => c + parity a s.1) := by
  refine ⟨fun i p => if i = 0 ∧ p = 0 then 1 else 0, 0, affine_bit_uniform (by norm_num) _ ?_ 0⟩
  rw [Fintype.sum_eq_single 0 (fun i hi => by simp [hi])]
  simp

end Wots

/-! ## Unconditional count: |S| for R4 and its 2-adic valuation -/

namespace Wots

/-- Row 32 of Pascal's triangle. -/
def row32 : List ℕ := [1, 32, 496, 4960, 35960, 201376, 906192, 3365856, 10518300, 28048800, 64512240, 129024480, 225792840, 347373600, 471435600, 565722720, 601080390, 565722720, 471435600, 347373600, 225792840, 129024480, 64512240, 28048800, 10518300, 3365856, 906192, 201376, 35960, 4960, 496, 32, 1]

def ch (k : ℕ) : ℕ := if k ≤ 32 then row32.getD k 0 else 0

lemma choose32_eq (k : ℕ) : (32 : ℕ).choose k = ch k := by
  unfold ch
  split_ifs with hk
  · have H : (List.range 33).all (fun k => decide
        (Nat.factorial 32 / (Nat.factorial k * Nat.factorial (32 - k)) = row32.getD k 0)) = true := by
      decide +kernel
    rw [List.all_eq_true] at H
    have := H k (List.mem_range.2 (by omega))
    simp only [decide_eq_true_eq] at this
    rw [Nat.choose_eq_factorial_div_factorial hk, this]
  · exact Nat.choose_eq_zero_of_lt (by omega)

lemma sum_range_list (n : ℕ) (f : ℕ → ℕ) :
    ∑ i ∈ range n, f i = ((List.range n).map f).sum := by
  induction n with
  | zero => simp
  | succ n ih => rw [sum_range_succ, ih, List.range_succ]; simp

/-- Profile of an R4 vector as a 4-tuple (columns 3, 2, 1, 0) of values in Fin 33. -/
def pf (a : SS 4 32 240) : Fin 33 × Fin 33 × Fin 33 × Fin 33 :=
  (⟨colTotal a.1 3, Nat.lt_succ_of_le (colTotal_le _ _)⟩,
   ⟨colTotal a.1 2, Nat.lt_succ_of_le (colTotal_le _ _)⟩,
   ⟨colTotal a.1 1, Nat.lt_succ_of_le (colTotal_le _ _)⟩,
   ⟨colTotal a.1 0, Nat.lt_succ_of_le (colTotal_le _ _)⟩)

lemma card_pf (d c b a : Fin 33) :
    Nat.card {x : SS 4 32 240 // pf x = (d, c, b, a)} =
      if (a : ℕ) + (2 * (b : ℕ) + 4 * c + 8 * d) = 240 then ch a * (ch b * ch c * ch d) else 0 := by
  have e : {x : SS 4 32 240 // pf x = (d, c, b, a)} ≃
      {x : SS 4 32 240 // profile x = ![(a : ℕ), b, c, d]} := by
    apply Equiv.subtypeEquivRight
    intro x
    constructor
    · intro h
      simp only [pf, Prod.mk.injEq, Fin.ext_iff] at h
      funext i
      fin_cases i <;> simp [profile, h.1, h.2.1, h.2.2.1, h.2.2.2]
    · intro h
      have h0 := congrFun h 0
      have h1 := congrFun h 1
      have h2 := congrFun h 2
      have h3 := congrFun h 3
      simp only [profile] at h0 h1 h2 h3
      simp only [pf, Prod.mk.injEq, Fin.ext_iff]
      simp_all
  rw [Nat.card_congr e, card_class]
  have hs : ∑ i : Fin 4, 2 ^ (i : ℕ) * ![(a : ℕ), b, c, d] i =
      (a : ℕ) + (2 * (b : ℕ) + 4 * c + 8 * d) := by
    simp [Fin.sum_univ_four]; ring
  have hp : ∏ i : Fin 4, (32 : ℕ).choose (![(a : ℕ), b, c, d] i) = ch a * (ch b * ch c * ch d) := by
    simp [Fin.prod_univ_four, choose32_eq, mul_assoc]
  rw [hs, hp]

lemma elim_a (R X : ℕ) :
    ∑ a : Fin 33, (if (a : ℕ) + R = 240 then ch a * X else 0) =
      if R ≤ 240 ∧ 240 - R ≤ 32 then ch (240 - R) * X else 0 := by
  rw [Fin.sum_univ_eq_sum_range (fun a => if a + R = 240 then ch a * X else 0)]
  split_ifs with h
  · rw [Finset.sum_eq_single (240 - R)]
    · rw [if_pos (by omega)]
    · intro i _ hi; rw [if_neg (by omega)]
    · intro hi; exact absurd (Finset.mem_range.2 (by omega)) hi
  · apply Finset.sum_eq_zero
    intro i hi
    rw [Finset.mem_range] at hi
    rw [if_neg (by omega)]

/-- The exact number of sum-240 WOTS+C digit vectors (R4: 32 digits of 4 bits). -/
def NR4 : ℕ := 5181241160064611531897369560287267312

theorem card_SS_R4 : Nat.card (SS 4 32 240) = NR4 := by
  rw [← Nat.card_congr (Equiv.sigmaFiberEquiv pf), Nat.card_sigma]
  simp only [Fintype.sum_prod_type, card_pf, elim_a]
  decide +kernel

lemma NR4_mod : NR4 % 32 = 16 := by decide +kernel

/-- Arbitrary maps: an exactly uniform output on Fin M exists iff M ∣ |S| = NR4. -/
theorem uncond_alphabet_R4 (M : ℕ) (hM : 0 < M) :
    (∃ f : SS 4 32 240 → Fin M, Uniform f) ↔ M ∣ NR4 := by
  rw [exists_uniform_iff hM, card_SS_R4]

/-- Arbitrary maps: at most (and exactly) 4 uniform bits; v2(|S|) = 4. -/
theorem uncond_bits_R4 (c : ℕ) :
    (∃ f : SS 4 32 240 → Fin (2 ^ c), Uniform f) ↔ c ≤ 4 := by
  rw [uncond_alphabet_R4 _ (by positivity)]
  have h16 : 16 ∣ NR4 := Nat.dvd_of_mod_eq_zero (by decide +kernel)
  have h32 : ¬ 32 ∣ NR4 := by
    intro h; have := Nat.mod_eq_zero_of_dvd h; rw [NR4_mod] at this; exact absurd this (by norm_num)
  constructor
  · intro h
    by_contra hc
    exact h32 ((pow_dvd_pow 2 (by omega : 5 ≤ c)).trans h)
  · intro hc
    exact (pow_dvd_pow 2 hc).trans h16

end Wots


/-! ## (3) No affine bit is conditionally uniform (R4) -/

namespace Wots

/-- The minimal class: only the top column is nonzero, with 30 ones. -/
def kc : Fin 4 → ℕ := ![0, 0, 0, 30]

lemma kc_sum : ∑ i : Fin 4, 2 ^ (i : ℕ) * kc i = 240 := by
  simp [Fin.sum_univ_four, kc]

lemma kc_prod : ∏ i : Fin 4, (32 : ℕ).choose (kc i) = 496 := by
  simp [Fin.prod_univ_four, kc, choose32_eq]
  decide +kernel

/-- Row 3 has zeros exactly on Z, other rows are zero. -/
def phi (Z : Finset (Fin 32)) : Bits 4 32 := fun i p => if i = 3 ∧ p ∉ Z then 1 else 0

lemma fin2_add_self (y : Fin 2) : y + y = 0 := by fin_cases y <;> rfl

lemma parity_phi (a : Bits 4 32) (Z : Finset (Fin 32)) :
    parity a (phi Z) = (∑ p, a 3 p) + ∑ p ∈ Z, a 3 p := by
  unfold parity phi
  rw [Fin.sum_univ_four]
  have h0 : ∀ i : Fin 4, i ≠ 3 → ∑ p, a i p * (if i = 3 ∧ p ∉ Z then 1 else 0) = 0 := by
    intro i hi
    apply Finset.sum_eq_zero
    intro p _
    rw [if_neg (fun h => hi h.1), mul_zero]
  rw [h0 0 (by decide), h0 1 (by decide), h0 2 (by decide), zero_add, zero_add, zero_add]
  have hpt : ∀ p, a 3 p * (if (3 : Fin 4) = 3 ∧ p ∉ Z then 1 else 0) =
      a 3 p + (if p ∈ Z then a 3 p else 0) := by
    intro p
    by_cases hp : p ∈ Z
    · simp [hp, fin2_add_self]
    · simp [hp]
  rw [Finset.sum_congr rfl (fun p _ => hpt p), Finset.sum_add_distrib, ← Finset.sum_filter]
  congr 2
  ext p; simp

lemma colTotal_phi (Z : Finset (Fin 32)) (hZ : Z.card = 2) : colTotal (phi Z) = kc := by
  funext i
  fin_cases i
  · simp [colTotal, phi, kc]
  · simp [colTotal, phi, kc]
  · simp [colTotal, phi, kc]
  · have hv : ∀ p : Fin 32, (((if (3 : Fin 4) = 3 ∧ p ∉ Z then 1 else 0 : Fin 2)) : ℕ) =
        if p ∈ Zᶜ then 1 else 0 := by
      intro p; by_cases hp : p ∈ Z <;> simp [hp]
    show ∑ p, (((if (3 : Fin 4) = 3 ∧ p ∉ Z then 1 else 0 : Fin 2)) : ℕ) = kc 3
    rw [Finset.sum_congr rfl (fun p _ => hv p), Finset.sum_boole, Finset.filter_mem_eq_inter,
      Finset.univ_inter, Finset.card_compl, hZ]
    simp [kc]

lemma row_zero (x : Bits 4 32) (i : Fin 4) (h : colTotal x i = 0) (p : Fin 32) : x i p = 0 := by
  have := (Finset.sum_eq_zero_iff.1 h) p (Finset.mem_univ p)
  exact Fin.ext this

lemma card_zeros (x : Bits 4 32) (h : colTotal x 3 = 30) :
    (univ.filter fun p => x 3 p = 0).card = 2 := by
  have hv : ∀ p : Fin 32, ((x 3 p : Fin 2) : ℕ) = if ¬ x 3 p = 0 then 1 else 0 := by
    intro p; rcases fin2_cases (x 3 p) with h | h <;> simp [h]
  have h1 : colTotal x 3 = (univ.filter fun p => ¬ x 3 p = 0).card := by
    unfold colTotal
    rw [Finset.sum_congr rfl (fun p _ => hv p), Finset.sum_boole]
    simp
  have h2 := Finset.filter_card_add_filter_neg_card_eq_card (s := (univ : Finset (Fin 32)))
    (fun p => x 3 p = 0)
  simp only [Finset.card_univ, Fintype.card_fin] at h2
  omega

set_option linter.constructorNameAsVariable false in
/-- The class kc with a condition on the affine bit, counted by 2-sets. -/
lemma card_kc_affine (a : Bits 4 32) (c : Fin 2) :
    Nat.card {x : Bits 4 32 // colTotal x = kc ∧ c + parity a x = 1} =
      ((powersetCard 2 (univ : Finset (Fin 32))).filter
        fun Z => c + ((∑ p, a 3 p) + ∑ p ∈ Z, a 3 p) = 1).card := by
  rw [Nat.card_eq_fintype_card, Fintype.card_subtype]
  symm
  apply Finset.card_bij (fun Z _ => phi Z)
  · intro Z hZ
    simp only [Finset.mem_filter, Finset.mem_powersetCard, Finset.mem_univ, true_and] at hZ ⊢
    exact ⟨colTotal_phi Z hZ.1.2, by rw [parity_phi]; exact hZ.2⟩
  · intro Z hZ Z' hZ' h
    ext p
    have := congrFun (congrFun h 3) p
    simp only [phi] at this
    by_cases hp : p ∈ Z <;> by_cases hp' : p ∈ Z' <;> simp_all
  · intro x hx
    simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hx
    obtain ⟨hcol, hpar⟩ := hx
    have hx3 : colTotal x 3 = 30 := by rw [hcol]; rfl
    have hz : ∀ i : Fin 4, i ≠ 3 → ∀ p, x i p = 0 := by
      intro i hi p
      apply row_zero x i _ p
      rw [hcol]
      fin_cases i <;> simp_all [kc]
    have hphi : phi (univ.filter fun p => x 3 p = 0) = x := by
      funext i p
      by_cases hi : i = 3
      · subst hi
        rcases fin2_cases (x 3 p) with h | h <;> simp [phi, h]
      · simp [phi, hi, hz i hi p]
    refine ⟨univ.filter fun p => x 3 p = 0, ?_, hphi⟩
    simp only [Finset.mem_filter, Finset.mem_powersetCard, Finset.subset_univ, true_and]
    refine ⟨card_zeros x hx3, ?_⟩
    rw [← parity_phi, hphi]; exact hpar

/-- 2-sets meeting the support of g in exactly one point: h(32 - h) of them. -/
lemma card_pairs_odd (g : Fin 32 → Fin 2) :
    ((powersetCard 2 (univ : Finset (Fin 32))).filter fun Z => ∑ p ∈ Z, g p = 1).card =
      (univ.filter fun p => g p = 1).card * (32 - (univ.filter fun p => g p = 1).card) := by
  set A := univ.filter fun p => g p = 1
  have hA : (32 - A.card) = Aᶜ.card := by rw [Finset.card_compl, Fintype.card_fin]
  rw [hA, ← Finset.card_product]
  symm
  apply Finset.card_bij (fun uv _ => ({uv.1, uv.2} : Finset (Fin 32)))
  · rintro ⟨u, v⟩ huv
    simp only [Finset.mem_product, Finset.mem_compl, A, Finset.mem_filter, Finset.mem_univ,
      true_and] at huv
    have hne : u ≠ v := fun h => huv.2 (h ▸ huv.1)
    simp only [Finset.mem_filter, Finset.mem_powersetCard, Finset.subset_univ, true_and]
    refine ⟨Finset.card_pair hne, ?_⟩
    rw [Finset.sum_pair hne, huv.1]
    rcases fin2_cases (g v) with h | h
    · rw [h]; rfl
    · exact absurd h huv.2
  · rintro ⟨u, v⟩ huv ⟨u', v'⟩ huv' h
    simp only [Finset.mem_product, Finset.mem_compl, A, Finset.mem_filter, Finset.mem_univ,
      true_and] at huv huv'
    have hu : u ∈ ({u', v'} : Finset (Fin 32)) := h ▸ Finset.mem_insert_self u {v}
    have hv : v ∈ ({u', v'} : Finset (Fin 32)) := h ▸ Finset.mem_insert_of_mem (Finset.mem_singleton_self v)
    simp only [Finset.mem_insert, Finset.mem_singleton] at hu hv
    have e1 : u = u' := by
      rcases hu with h1 | h1
      · exact h1
      · exact absurd (h1 ▸ huv.1) huv'.2
    have e2 : v = v' := by
      rcases hv with h1 | h1
      · exact absurd (h1 ▸ huv'.1) huv.2
      · exact h1
    rw [e1, e2]
  · intro Z hZ
    simp only [Finset.mem_filter, Finset.mem_powersetCard, Finset.subset_univ, true_and] at hZ
    obtain ⟨⟨x, y, hxy, rfl⟩, hs⟩ := And.intro (Finset.card_eq_two.1 hZ.1) hZ.2
    rw [Finset.sum_pair hxy] at hs
    rcases fin2_cases (g x) with hx | hx <;> rcases fin2_cases (g y) with hy | hy
    · rw [hx, hy] at hs; exact absurd hs (by decide)
    · refine ⟨(y, x), ?_, Finset.pair_comm y x⟩
      simp [A, hx, hy]
    · refine ⟨(x, y), ?_, rfl⟩
      simp [A, hx, hy]
    · rw [hx, hy] at hs; exact absurd hs (by decide)

/-- (3) No affine bit c + ⟨a, x⟩ over GF(2) is uniform conditionally on the column totals. -/
theorem affine_no_cond_bit (a : Bits 4 32) (c : Fin 2) :
    ¬ CondUniform profile (fun s : SS 4 32 240 => c + parity a s.1) := by
  intro hU
  have h1 := hU kc 1
  rw [card_class, if_pos kc_sum, kc_prod] at h1
  have e : {s : SS 4 32 240 // profile s = kc ∧ c + parity a s.1 = 1} ≃
      {x : Bits 4 32 // colTotal x = kc ∧ c + parity a x = 1} :=
    (Equiv.subtypeSubtypeEquivSubtypeInter (fun x => x ∈ S 4 32 240)
        (fun x => colTotal x = kc ∧ c + parity a x = 1)).trans
      (Equiv.subtypeEquivRight fun x => ⟨fun h => h.2,
        fun h => ⟨by rw [mem_S_iff_cols, h.1]; exact kc_sum, h⟩⟩)
  rw [Nat.card_congr e, card_kc_affine] at h1
  set g : Fin 32 → Fin 2 := a 3
  set P := powersetCard 2 (univ : Finset (Fin 32))
  have hP : P.card = 496 := by
    rw [Finset.card_powersetCard, Finset.card_univ, Fintype.card_fin, choose32_eq]; decide +kernel
  have hsplit := Finset.filter_card_add_filter_neg_card_eq_card (s := P) (fun Z => ∑ p ∈ Z, g p = 1)
  have hodd := card_pairs_odd g
  set h := (univ.filter fun p => g p = 1).card
  have hh : h ≤ 32 := by
    have := Finset.card_le_univ (univ.filter fun p => g p = 1); simpa using this
  rcases fin2_cases (c + ∑ p, g p) with ht | ht
  · have hf : (P.filter fun Z => c + ((∑ p, g p) + ∑ p ∈ Z, g p) = 1) =
        P.filter fun Z => ∑ p ∈ Z, g p = 1 := by
      apply Finset.filter_congr
      intro Z _
      rw [← add_assoc, ht, zero_add]
    rw [hf, hodd] at h1
    interval_cases h <;> omega
  · have hf : (P.filter fun Z => c + ((∑ p, g p) + ∑ p ∈ Z, g p) = 1) =
        P.filter fun Z => ¬ ∑ p ∈ Z, g p = 1 := by
      apply Finset.filter_congr
      intro Z _
      rw [← add_assoc, ht]
      rcases fin2_cases (∑ p ∈ Z, g p) with hz | hz <;> simp [hz]
    rw [hf] at h1
    rw [hodd, hP] at hsplit
    interval_cases h <;> omega

end Wots

/-! ## (1b) Numeric core: forced-ones counts via a meet-in-the-middle sum -/

namespace Wots

/-- Row 32 - u of Pascal's triangle, for u ≤ 4. -/
def tabs : ℕ → List ℕ
  | 0 => [1, 32, 496, 4960, 35960, 201376, 906192, 3365856, 10518300, 28048800, 64512240, 129024480, 225792840, 347373600, 471435600, 565722720, 601080390, 565722720, 471435600, 347373600, 225792840, 129024480, 64512240, 28048800, 10518300, 3365856, 906192, 201376, 35960, 4960, 496, 32, 1]
  | 1 => [1, 31, 465, 4495, 31465, 169911, 736281, 2629575, 7888725, 20160075, 44352165, 84672315, 141120525, 206253075, 265182525, 300540195, 300540195, 265182525, 206253075, 141120525, 84672315, 44352165, 20160075, 7888725, 2629575, 736281, 169911, 31465, 4495, 465, 31, 1]
  | 2 => [1, 30, 435, 4060, 27405, 142506, 593775, 2035800, 5852925, 14307150, 30045015, 54627300, 86493225, 119759850, 145422675, 155117520, 145422675, 119759850, 86493225, 54627300, 30045015, 14307150, 5852925, 2035800, 593775, 142506, 27405, 4060, 435, 30, 1]
  | 3 => [1, 29, 406, 3654, 23751, 118755, 475020, 1560780, 4292145, 10015005, 20030010, 34597290, 51895935, 67863915, 77558760, 77558760, 67863915, 51895935, 34597290, 20030010, 10015005, 4292145, 1560780, 475020, 118755, 23751, 3654, 406, 29, 1]
  | _ => [1, 28, 378, 3276, 20475, 98280, 376740, 1184040, 3108105, 6906900, 13123110, 21474180, 30421755, 37442160, 40116600, 37442160, 30421755, 21474180, 13123110, 6906900, 3108105, 1184040, 376740, 98280, 20475, 3276, 378, 28, 1]

/-- C(32 - u, k - u) if u ≤ k (else 0), via the tables. -/
def rr (u k : ℕ) : ℕ := if u ≤ k then (tabs u).getD (k - u) 0 else 0

lemma tabs_ok : ((List.range 5).all fun u => (List.range 33).all fun j =>
    decide ((tabs u).getD j 0 =
      if j ≤ 32 - u then (32 - u).factorial / (j.factorial * (32 - u - j).factorial) else 0)) = true := by
  decide +kernel

lemma rr_eq (u k : ℕ) (hu : u ≤ 4) (hk : k ≤ 32) :
    (if u ≤ k then (32 - u).choose (k - u) else 0) = rr u k := by
  unfold rr
  split_ifs with h
  · have H := tabs_ok
    simp only [List.all_eq_true, List.mem_range, decide_eq_true_eq] at H
    rw [H u (by omega) (k - u) (by omega)]
    split_ifs with h2
    · exact Nat.choose_eq_factorial_div_factorial h2
    · exact Nat.choose_eq_zero_of_lt (by omega)
  · rfl

def HsL (f0 f1 : ℕ → ℕ) (s : ℕ) : ℕ :=
  ((List.range 33).map fun b =>
    if 2 * b + s ≤ 240 ∧ 240 - (2 * b + s) ≤ 32 then f0 (240 - (2 * b + s)) * f1 b else 0).sum

def RmL (f2 f3 : ℕ → ℕ) (m : ℕ) : ℕ :=
  ((List.range 33).map fun d => if 2 * d ≤ m ∧ m - 2 * d ≤ 32 then f2 (m - 2 * d) * f3 d else 0).sum

def MIML (f0 f1 f2 f3 : ℕ → ℕ) : ℕ :=
  ((List.range 25).map fun m => HsL f0 f1 (4 * (36 + m)) * RmL f2 f3 (36 + m)).sum

/-- D(u): number of sum-240 vectors with u_i prescribed ones in bit row i. -/
def DuL (u0 u1 u2 u3 : ℕ) : ℕ := MIML (rr u0) (rr u1) (rr u2) (rr u3)

lemma DuL_all : ((List.range 5).all fun a => (List.range 5).all fun b =>
    (List.range 5).all fun c => (List.range 5).all fun d =>
      !(decide (2 ≤ a + b + c + d) && decide (a + b + c + d ≤ 4)) ||
        decide ((2 ^ (a + b + c + d) * DuL a b c d) % 32 = 0)) = true := by
  decide +kernel

lemma DuL_dvd (u0 u1 u2 u3 : ℕ) (h2 : 2 ≤ u0 + u1 + u2 + u3) (h4 : u0 + u1 + u2 + u3 ≤ 4) :
    32 ∣ 2 ^ (u0 + u1 + u2 + u3) * DuL u0 u1 u2 u3 := by
  have H := DuL_all
  simp only [List.all_eq_true, List.mem_range] at H
  have := H u0 (by omega) u1 (by omega) u2 (by omega) u3 (by omega)
  simp only [h2, h4, decide_true, Bool.and_self, Bool.not_true, Bool.false_or,
    decide_eq_true_eq] at this
  exact Nat.dvd_of_mod_eq_zero this

end Wots


/-! ## (1b) Structural part: bias expansion over forced sets -/

namespace Wots

set_option linter.constructorNameAsVariable false
set_option maxRecDepth 20000

def Hs (f0 f1 : ℕ → ℕ) (s : ℕ) : ℕ :=
  ∑ b ∈ range 33, if 2 * b + s ≤ 240 ∧ 240 - (2 * b + s) ≤ 32 then f0 (240 - (2 * b + s)) * f1 b else 0

def Rm (f2 f3 : ℕ → ℕ) (m : ℕ) : ℕ :=
  ∑ d ∈ range 33, if 2 * d ≤ m ∧ m - 2 * d ≤ 32 then f2 (m - 2 * d) * f3 d else 0

def MIM (f0 f1 f2 f3 : ℕ → ℕ) : ℕ := ∑ m ∈ range 25, Hs f0 f1 (4 * (36 + m)) * Rm f2 f3 (36 + m)

lemma Hs_zero (f0 f1 : ℕ → ℕ) (m : ℕ) (hm : m < 36 ∨ 61 ≤ m) : Hs f0 f1 (4 * m) = 0 := by
  unfold Hs
  apply Finset.sum_eq_zero
  intro b hb
  rw [Finset.mem_range] at hb
  rw [if_neg (by omega)]

lemma MIM97 (f0 f1 f2 f3 : ℕ → ℕ) :
    ∑ m ∈ range 97, Hs f0 f1 (4 * m) * Rm f2 f3 m = MIM f0 f1 f2 f3 := by
  rw [Finset.range_eq_Ico, ← Finset.sum_Ico_consecutive _ (show 0 ≤ 36 by norm_num)
    (show 36 ≤ 97 by norm_num), ← Finset.sum_Ico_consecutive _ (show 36 ≤ 61 by norm_num)
    (show 61 ≤ 97 by norm_num)]
  have h1 : ∑ m ∈ Ico 0 36, Hs f0 f1 (4 * m) * Rm f2 f3 m = 0 :=
    Finset.sum_eq_zero fun m hm => by
      rw [Finset.mem_Ico] at hm; rw [Hs_zero f0 f1 m (Or.inl hm.2), zero_mul]
  have h3 : ∑ m ∈ Ico 61 97, Hs f0 f1 (4 * m) * Rm f2 f3 m = 0 :=
    Finset.sum_eq_zero fun m hm => by
      rw [Finset.mem_Ico] at hm; rw [Hs_zero f0 f1 m (Or.inr hm.1), zero_mul]
  rw [h1, h3, zero_add, add_zero, Finset.sum_Ico_eq_sum_range]
  rfl

lemma MIM_eq (f0 f1 f2 f3 : ℕ → ℕ) : MIM f0 f1 f2 f3 = MIML f0 f1 f2 f3 := by
  simp only [MIM, Hs, Rm, MIML, HsL, RmL, sum_range_list]

lemma elimG (f0 : ℕ → ℕ) (R X : ℕ) :
    ∑ a : Fin 33, (if (a : ℕ) + R = 240 then f0 a * X else 0) =
      if R ≤ 240 ∧ 240 - R ≤ 32 then f0 (240 - R) * X else 0 := by
  rw [Fin.sum_univ_eq_sum_range (fun a => if a + R = 240 then f0 a * X else 0)]
  split_ifs with h
  · rw [Finset.sum_eq_single (240 - R)]
    · rw [if_pos (by omega)]
    · intro i _ hi; rw [if_neg (by omega)]
    · intro hi; exact absurd (Finset.mem_range.2 (by omega)) hi
  · apply Finset.sum_eq_zero
    intro i hi
    rw [Finset.mem_range] at hi
    rw [if_neg (by omega)]

lemma mim (f0 f1 f2 f3 : ℕ → ℕ) :
    ∑ d : Fin 33, ∑ c : Fin 33, ∑ b : Fin 33, ∑ a : Fin 33,
      (if (a : ℕ) + (2 * (b : ℕ) + 4 * c + 8 * d) = 240 then f0 a * (f1 b * f2 c * f3 d) else 0) =
      MIM f0 f1 f2 f3 := by
  rw [← MIM97]
  simp only [elimG]
  have hb : ∀ c d : Fin 33, (∑ b : Fin 33,
      if 2 * (b : ℕ) + 4 * c + 8 * d ≤ 240 ∧ 240 - (2 * (b : ℕ) + 4 * c + 8 * d) ≤ 32 then
        f0 (240 - (2 * (b : ℕ) + 4 * c + 8 * d)) * (f1 b * f2 c * f3 d) else 0) =
      f2 c * f3 d * Hs f0 f1 (4 * ((c : ℕ) + 2 * d)) := by
    intro c d
    rw [Fin.sum_univ_eq_sum_range (fun b => if 2 * b + 4 * (c : ℕ) + 8 * d ≤ 240 ∧
      240 - (2 * b + 4 * (c : ℕ) + 8 * d) ≤ 32 then
        f0 (240 - (2 * b + 4 * (c : ℕ) + 8 * d)) * (f1 b * f2 c * f3 d) else 0)]
    unfold Hs
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro b _
    rw [show 2 * b + 4 * ((c : ℕ) + 2 * d) = 2 * b + 4 * c + 8 * d by ring]
    split_ifs <;> ring
  simp only [hb]
  have hc : ∀ d : Fin 33, ∑ c : Fin 33, f2 c * f3 d * Hs f0 f1 (4 * ((c : ℕ) + 2 * d)) =
      ∑ c ∈ range 33, f2 c * f3 d * Hs f0 f1 (4 * (c + 2 * d)) := fun d =>
    Fin.sum_univ_eq_sum_range (fun c => f2 c * f3 d * Hs f0 f1 (4 * (c + 2 * d))) 33
  simp only [hc]
  rw [Fin.sum_univ_eq_sum_range (fun d => ∑ c ∈ range 33, f2 c * f3 d * Hs f0 f1 (4 * (c + 2 * d)))]
  have hm : ∀ d ∈ range 33, ∀ c ∈ range 33, f2 c * f3 d * Hs f0 f1 (4 * (c + 2 * d)) =
      ∑ m ∈ range 97, if c + 2 * d = m then Hs f0 f1 (4 * m) * (f2 c * f3 d) else 0 := by
    intro d hd c hc
    rw [Finset.mem_range] at hd hc
    rw [Finset.sum_ite_eq, if_pos (Finset.mem_range.2 (by omega))]
    ring
  rw [Finset.sum_congr rfl fun d hd => Finset.sum_congr rfl fun c hc => hm d hd c hc]
  rw [Finset.sum_congr rfl fun d _ => Finset.sum_comm, Finset.sum_comm]
  unfold Rm
  apply Finset.sum_congr rfl
  intro m _
  rw [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro d _
  split_ifs with h
  · rw [Finset.sum_eq_single (m - 2 * d)]
    · rw [if_pos (by omega)]
    · intro i _ hi; rw [if_neg (by omega)]
    · intro hi; exact absurd (Finset.mem_range.2 (by omega)) hi
  · rw [mul_zero]
    apply Finset.sum_eq_zero
    intro i hi
    rw [Finset.mem_range] at hi
    rw [if_neg (by omega)]

/-! ### Forced ones in one row -/

lemma sum_eq_card_ones (c : Fin 32 → Fin 2) :
    ∑ p, ((c p : Fin 2) : ℕ) = (univ.filter fun p => c p = 1).card := by
  rw [Finset.card_filter]
  exact Finset.sum_congr rfl fun p _ => by rcases fin2_cases (c p) with h | h <;> simp [h]

/-- C(32 - |V|, k - |V|) if |V| ≤ k, else 0. -/
def fr (V : Finset (Fin 32)) (k : ℕ) : ℕ := if V.card ≤ k then (32 - V.card).choose (k - V.card) else 0

lemma card_row_forced (U : Finset (Fin 32)) (k : ℕ) :
    Nat.card {c : Fin 32 → Fin 2 // ∑ p, ((c p : Fin 2) : ℕ) = k ∧ ∀ p ∈ U, c p = 1} = fr U k := by
  rw [Nat.card_eq_fintype_card, Fintype.card_subtype]
  unfold fr
  split_ifs with hk
  · have hc : 32 - U.card = Uᶜ.card := by rw [Finset.card_compl, Fintype.card_fin]
    rw [hc, ← Finset.card_powersetCard]
    apply Finset.card_nbij' (fun c => (univ.filter fun p => c p = 1) \ U)
      (fun s p => if p ∈ s ∪ U then 1 else 0)
    · intro c hc'
      simp only [Finset.coe_filter, Finset.mem_univ, true_and, Set.mem_setOf_eq] at hc'
      have hsub : U ⊆ univ.filter fun p => c p = 1 := fun p hp => by simp [hc'.2 p hp]
      simp only [Finset.mem_coe, Finset.mem_powersetCard]
      refine ⟨fun p hp => ?_, ?_⟩
      · simp only [Finset.mem_sdiff] at hp; simpa using hp.2
      · rw [Finset.card_sdiff_of_subset hsub, ← sum_eq_card_ones, hc'.1]
    · intro s hs
      simp only [Finset.mem_coe, Finset.mem_powersetCard] at hs
      simp only [Finset.coe_filter, Finset.mem_univ, true_and, Set.mem_setOf_eq]
      have hdis : s ∩ U = ∅ := by
        ext p; simp only [Finset.mem_inter, Finset.notMem_empty, iff_false, not_and]
        intro hp hpU; have := hs.1 hp; simp at this; exact this hpU
      refine ⟨?_, fun p hp => by simp [hp]⟩
      rw [sum_eq_card_ones]
      have hf : (univ.filter fun p => (if p ∈ s ∪ U then (1 : Fin 2) else 0) = 1) = s ∪ U := by
        ext p
        by_cases hp : p ∈ s ∪ U
        · simp only [Finset.mem_filter, Finset.mem_univ, true_and, if_pos hp]
          exact iff_of_true trivial hp
        · simp only [Finset.mem_filter, Finset.mem_univ, true_and, if_neg hp]
          exact iff_of_false (by decide) hp
      rw [hf]
      have := Finset.card_union_add_card_inter s U
      rw [hdis, Finset.card_empty, add_zero] at this
      omega
    · intro c hc'
      simp only [Finset.coe_filter, Finset.mem_univ, true_and, Set.mem_setOf_eq] at hc'
      funext p
      by_cases hpU : p ∈ U
      · simp [hpU, hc'.2 p hpU]
      · rcases fin2_cases (c p) with h | h <;> simp [hpU, h]
    · intro s hs
      simp only [Finset.mem_coe, Finset.mem_powersetCard] at hs
      ext p
      by_cases hp : p ∈ s
      · have : p ∉ U := by have := hs.1 hp; simpa using this
        simp [hp, this]
      · by_cases hpU : p ∈ U <;> simp [hp, hpU]
  · rw [Finset.card_eq_zero, Finset.filter_eq_empty_iff]
    rintro c _ ⟨h1, h2⟩
    have hsub : U ⊆ univ.filter fun p => c p = 1 := fun p hp => by simp [h2 p hp]
    have := Finset.card_le_card hsub
    rw [← sum_eq_card_ones, h1] at this
    omega

abbrev forced (U : Fin 4 → Finset (Fin 32)) (x : Bits 4 32) : Prop := ∀ i, ∀ p ∈ U i, x i p = 1

lemma card_forced_class (U : Fin 4 → Finset (Fin 32)) (k : Fin 4 → ℕ) :
    Nat.card {x : Bits 4 32 // colTotal x = k ∧ forced U x} = ∏ i, fr (U i) (k i) := by
  have e : {x : Bits 4 32 // colTotal x = k ∧ forced U x} ≃
      ∀ i, {c : Fin 32 → Fin 2 // ∑ p, ((c p : Fin 2) : ℕ) = k i ∧ ∀ p ∈ U i, c p = 1} :=
    (Equiv.subtypeEquivRight fun x => by rw [funext_iff, forced, ← forall_and]; rfl).trans
      Equiv.subtypePiEquivPi
  rw [Nat.card_congr e, Nat.card_pi]
  exact Finset.prod_congr rfl fun i _ => card_row_forced (U i) (k i)

def pfB (x : Bits 4 32) : Fin 33 × Fin 33 × Fin 33 × Fin 33 :=
  (⟨colTotal x 3, Nat.lt_succ_of_le (colTotal_le _ _)⟩,
   ⟨colTotal x 2, Nat.lt_succ_of_le (colTotal_le _ _)⟩,
   ⟨colTotal x 1, Nat.lt_succ_of_le (colTotal_le _ _)⟩,
   ⟨colTotal x 0, Nat.lt_succ_of_le (colTotal_le _ _)⟩)

lemma pfB_iff (x : Bits 4 32) (d c b a : Fin 33) :
    pfB x = (d, c, b, a) ↔ colTotal x = ![(a : ℕ), b, c, d] := by
  constructor
  · intro h
    simp only [pfB, Prod.mk.injEq, Fin.ext_iff] at h
    funext i
    fin_cases i <;> simp [h.1, h.2.1, h.2.2.1, h.2.2.2]
  · intro h
    have h0 := congrFun h 0
    have h1 := congrFun h 1
    have h2 := congrFun h 2
    have h3 := congrFun h 3
    simp only [pfB, Prod.mk.injEq, Fin.ext_iff]
    simp_all

lemma card_fiber_forced (U : Fin 4 → Finset (Fin 32)) (d c b a : Fin 33) :
    Nat.card {y : {x : Bits 4 32 // x ∈ S 4 32 240 ∧ forced U x} // pfB y.1 = (d, c, b, a)} =
      if (a : ℕ) + (2 * (b : ℕ) + 4 * c + 8 * d) = 240 then
        fr (U 0) a * (fr (U 1) b * fr (U 2) c * fr (U 3) d) else 0 := by
  rw [Nat.card_congr (Equiv.subtypeSubtypeEquivSubtypeInter
    (fun x => x ∈ S 4 32 240 ∧ forced U x) (fun x => pfB x = (d, c, b, a)))]
  split_ifs with hs
  · have e : {x // (x ∈ S 4 32 240 ∧ forced U x) ∧ pfB x = (d, c, b, a)} ≃
        {x // colTotal x = ![(a : ℕ), b, c, d] ∧ forced U x} :=
      Equiv.subtypeEquivRight fun x => by
        rw [pfB_iff]
        constructor
        · rintro ⟨⟨_, hf⟩, hc⟩; exact ⟨hc, hf⟩
        · rintro ⟨hc, hf⟩
          refine ⟨⟨?_, hf⟩, hc⟩
          rw [mem_S_iff_cols, hc]
          simp [Fin.sum_univ_four]
          omega
    rw [Nat.card_congr e, card_forced_class, Fin.prod_univ_four]
    have e0 : (![(a : ℕ), b, c, d] 0) = a := rfl
    have e1 : (![(a : ℕ), b, c, d] 1) = b := rfl
    have e2 : (![(a : ℕ), b, c, d] 2) = c := rfl
    have e3 : (![(a : ℕ), b, c, d] 3) = d := rfl
    rw [e0, e1, e2, e3]
    ring
  · rw [Nat.card_eq_zero]
    left
    refine ⟨fun y => hs ?_⟩
    obtain ⟨x, ⟨hS, _⟩, hp⟩ := y
    rw [pfB_iff] at hp
    rw [mem_S_iff_cols, hp] at hS
    simp [Fin.sum_univ_four] at hS
    omega

/-- Number of sum-240 vectors with the prescribed ones. -/
def cnt (U : Fin 4 → Finset (Fin 32)) : ℕ := ((S 4 32 240).filter (forced U)).card

lemma cnt_eq (U : Fin 4 → Finset (Fin 32)) :
    cnt U = ∑ d : Fin 33, ∑ c : Fin 33, ∑ b : Fin 33, ∑ a : Fin 33,
      (if (a : ℕ) + (2 * (b : ℕ) + 4 * c + 8 * d) = 240 then
        fr (U 0) a * (fr (U 1) b * fr (U 2) c * fr (U 3) d) else 0) := by
  have h : cnt U = Nat.card {x : Bits 4 32 // x ∈ S 4 32 240 ∧ forced U x} := by
    rw [cnt, ← Nat.card_eq_finsetCard]
    exact Nat.card_congr (Equiv.subtypeEquivRight fun x => Finset.mem_filter)
  rw [h, ← Nat.card_congr (Equiv.sigmaFiberEquiv
    (fun y : {x : Bits 4 32 // x ∈ S 4 32 240 ∧ forced U x} => pfB y.1)), Nat.card_sigma]
  simp only [Fintype.sum_prod_type, card_fiber_forced]

lemma cnt_eq_DuL (U : Fin 4 → Finset (Fin 32)) (hu : ∀ i, (U i).card ≤ 4) :
    cnt U = DuL (U 0).card (U 1).card (U 2).card (U 3).card := by
  rw [cnt_eq]
  have hf : ∀ i, ∀ k : Fin 33, fr (U i) k = rr (U i).card k := fun i k =>
    rr_eq _ _ (hu i) (Nat.lt_succ_iff.1 k.isLt)
  simp only [hf]
  rw [mim, MIM_eq]
  rfl

/-! ### From mask positions to rows -/

def rowsOf (T : Finset (Fin 4 × Fin 32)) : Fin 4 → Finset (Fin 32) :=
  fun i => univ.filter fun p => (i, p) ∈ T

lemma forced_rowsOf (T : Finset (Fin 4 × Fin 32)) (x : Bits 4 32) :
    forced (rowsOf T) x ↔ ∀ q ∈ T, x q.1 q.2 = 1 := by
  constructor
  · intro h q hq
    exact h q.1 q.2 (by simp [rowsOf, hq])
  · intro h i p hp
    simp only [rowsOf, Finset.mem_filter, Finset.mem_univ, true_and] at hp
    exact h (i, p) hp

lemma card_rowsOf (T : Finset (Fin 4 × Fin 32)) : ∑ i, (rowsOf T i).card = T.card := by
  rw [Finset.card_eq_sum_card_fiberwise (f := Prod.fst) (t := univ) (fun _ _ => Finset.mem_univ _)]
  apply Finset.sum_congr rfl
  intro i _
  apply Finset.card_nbij' (fun p => (i, p)) Prod.snd
  · intro p hp
    simp only [Finset.mem_coe, rowsOf, Finset.mem_filter, Finset.mem_univ, true_and] at hp
    simp [hp]
  · intro q hq
    simp only [Finset.mem_coe, Finset.mem_filter, rowsOf, Finset.mem_univ, true_and] at hq ⊢
    obtain ⟨hq, rfl⟩ := hq
    exact hq
  · intro p _; rfl
  · intro q hq
    simp only [Finset.mem_coe, Finset.mem_filter] at hq
    exact Prod.ext hq.2.symm rfl

lemma cnt_dvd (T : Finset (Fin 4 × Fin 32)) (h2 : 2 ≤ T.card) :
    (32 : ℤ) ∣ (-2) ^ T.card * (cnt (rowsOf T) : ℤ) := by
  by_cases h4 : T.card ≤ 4
  · have hs := card_rowsOf T
    have hu : ∀ i, (rowsOf T i).card ≤ 4 := fun i => by
      have := Finset.single_le_sum (f := fun i => (rowsOf T i).card) (fun _ _ => Nat.zero_le _)
        (Finset.mem_univ i)
      simp only at this
      omega
    rw [cnt_eq_DuL _ hu]
    rw [Fin.sum_univ_four] at hs
    obtain ⟨k, hk⟩ := DuL_dvd (rowsOf T 0).card (rowsOf T 1).card (rowsOf T 2).card
      (rowsOf T 3).card (by omega) (by omega)
    rw [hs] at hk
    refine ⟨(-1) ^ T.card * (k : ℤ), ?_⟩
    have hk' : (2 : ℤ) ^ T.card * (DuL (rowsOf T 0).card (rowsOf T 1).card (rowsOf T 2).card
        (rowsOf T 3).card : ℤ) = 32 * (k : ℤ) := by exact_mod_cast hk
    rw [show (-2 : ℤ) ^ T.card = (-1) ^ T.card * 2 ^ T.card by rw [← mul_pow]; norm_num]
    linear_combination (-1 : ℤ) ^ T.card * hk'
  · have h5 : 5 ≤ T.card := by omega
    apply Dvd.dvd.mul_right
    rw [show T.card = 5 + (T.card - 5) by omega, pow_add]
    exact Dvd.dvd.mul_right ⟨-1, by norm_num⟩ _

lemma card_S_R4 : (S 4 32 240).card = NR4 := by
  rw [← card_SS_R4, Nat.card_eq_finsetCard]

lemma cnt_empty : cnt (rowsOf ∅) = NR4 := by
  rw [cnt, Finset.filter_true_of_mem, card_S_R4]
  intro x _
  rw [forced_rowsOf]
  simp

lemma key4 (y : Bits 4 32) : ∑ i : Fin 4, 2 ^ (i : ℕ) * colTotal y i =
    colTotal y 0 + 2 * colTotal y 1 + 4 * colTotal y 2 + 8 * colTotal y 3 := by
  simp [Fin.sum_univ_four]

lemma comp_cols (x : Bits 4 32) (h : ∑ i : Fin 4, 2 ^ (i : ℕ) * colTotal x i = 240) :
    ∑ i : Fin 4, 2 ^ (i : ℕ) * colTotal (comp x) i = 240 := by
  rw [key4] at h ⊢
  have h0 := colTotal_comp x 0
  have h1 := colTotal_comp x 1
  have h2 := colTotal_comp x 2
  have h3 := colTotal_comp x 3
  omega

lemma cnt_single (q : Fin 4 × Fin 32) : 2 * cnt (rowsOf {q}) = NR4 := by
  have h1 : cnt (rowsOf {q}) = ((S 4 32 240).filter fun x => x q.1 q.2 = 1).card := by
    have hc : ∀ x ∈ S 4 32 240, forced (rowsOf {q}) x ↔ x q.1 q.2 = 1 := fun x _ => by
      rw [forced_rowsOf]; simp
    rw [cnt, Finset.filter_congr hc]
  have h2 : ((S 4 32 240).filter fun x => x q.1 q.2 = 1).card =
      ((S 4 32 240).filter fun x => ¬ x q.1 q.2 = 1).card := by
    apply Finset.card_nbij' comp comp
    · intro x hx
      simp only [Finset.coe_filter, Set.mem_setOf_eq] at hx ⊢
      refine ⟨?_, ?_⟩
      · rw [mem_S_iff_cols] at hx ⊢
        exact comp_cols x hx.1
      · simp [comp, hx.2]
    · intro x hx
      simp only [Finset.coe_filter, Set.mem_setOf_eq] at hx ⊢
      refine ⟨?_, ?_⟩
      · rw [mem_S_iff_cols] at hx ⊢
        exact comp_cols x hx.1
      · rcases fin2_cases (x q.1 q.2) with h | h
        · simp [comp, h]
        · exact absurd h hx.2
    · intro x _; exact comp_comp x
    · intro x _; exact comp_comp x
  have h3 := Finset.filter_card_add_filter_neg_card_eq_card (s := S 4 32 240)
    (fun x => x q.1 q.2 = 1)
  rw [h1, card_S_R4] at *
  omega

/-! ### The bias expansion -/

/-- Support of a mask as a set of positions. -/
def supp (a : Bits 4 32) : Finset (Fin 4 × Fin 32) := univ.filter fun q => a q.1 q.2 = 1

lemma parity_supp (a x : Bits 4 32) : parity a x = ∑ q ∈ supp a, x q.1 q.2 := by
  unfold parity supp
  rw [Finset.sum_filter, Fintype.sum_prod_type' (fun i p => if a i p = 1 then x i p else 0)]
  refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun p _ => ?_
  rcases fin2_cases (a i p) with h | h <;> simp [h]

lemma sign_prod {ι : Type*} [DecidableEq ι] (s : Finset ι) (y : ι → Fin 2) :
    ∏ q ∈ s, (1 + (-2) * (((y q : Fin 2) : ℕ) : ℤ)) = if ∑ q ∈ s, y q = 0 then 1 else -1 := by
  induction s using Finset.induction_on with
  | empty => simp
  | @insert q s hq ih =>
    rw [Finset.prod_insert hq, Finset.sum_insert hq, ih]
    rcases fin2_cases (y q) with h | h <;> rcases fin2_cases (∑ q ∈ s, y q) with h' | h' <;>
      rw [h, h'] <;> decide

/-- Signed count Σ_{x∈S} (-1)^{⟨a,x⟩}. -/
def bias (a : Bits 4 32) : ℤ :=
  ∑ x ∈ S 4 32 240, ∏ q ∈ supp a, (1 + (-2) * (((x q.1 q.2 : Fin 2) : ℕ) : ℤ))

lemma bias_eq_cards (a : Bits 4 32) :
    bias a = (((S 4 32 240).filter fun x => parity a x = 0).card : ℤ) -
      ((S 4 32 240).filter fun x => ¬ parity a x = 0).card := by
  unfold bias
  simp only [sign_prod, ← parity_supp]
  rw [Finset.sum_ite]
  simp only [Finset.sum_const, nsmul_eq_mul, mul_one, mul_neg]
  ring

lemma bias_expand (a : Bits 4 32) :
    bias a = ∑ T ∈ (supp a).powerset, (-2) ^ T.card * (cnt (rowsOf T) : ℤ) := by
  unfold bias
  simp only [Finset.prod_one_add]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro T _
  simp only [Finset.prod_mul_distrib, Finset.prod_const]
  rw [← Finset.mul_sum]
  refine congrArg (fun z => (-2 : ℤ) ^ T.card * z) ?_
  have hp : ∀ x : Bits 4 32, ∏ q ∈ T, (((x q.1 q.2 : Fin 2) : ℕ) : ℤ) =
      if ∀ q ∈ T, x q.1 q.2 = 1 then 1 else 0 := by
    intro x
    split_ifs with h
    · exact Finset.prod_eq_one fun q hq => by rw [h q hq]; rfl
    · push_neg at h
      obtain ⟨q, hq, hne⟩ := h
      have h0 : x q.1 q.2 = 0 := by rcases fin2_cases (x q.1 q.2) with h' | h' <;> simp_all
      exact Finset.prod_eq_zero hq (by rw [h0]; rfl)
  simp only [hp]
  rw [Finset.sum_boole, cnt, Finset.filter_congr (fun x _ => forced_rowsOf T x)]

/-- Main congruence: an even-size support gives bias ≡ 16 (mod 32), so bias ≠ 0. -/
theorem bias_ne_zero (a : Bits 4 32) (ha : Even (supp a).card) : bias a ≠ 0 := by
  rw [bias_expand, Finset.powerset_card_disjiUnion, Finset.sum_disjiUnion]
  obtain ⟨r, hr⟩ := ha
  rcases Nat.lt_or_ge (supp a).card 2 with hlt | hge
  · have h0 : (supp a).card = 0 := by omega
    rw [h0]
    simp only [zero_add, Finset.sum_range_one, Finset.powersetCard_zero, Finset.sum_singleton,
      Finset.card_empty, pow_zero, one_mul, cnt_empty]
    simp [NR4]
  · obtain ⟨n, hn⟩ : ∃ n, (supp a).card = n + 2 := ⟨(supp a).card - 2, by omega⟩
    rw [hn, Finset.sum_range_succ', Finset.sum_range_succ']
    have hX : (32 : ℤ) ∣ ∑ i ∈ range (n + 1), ∑ T ∈ (supp a).powersetCard (i + 1 + 1),
        (-2) ^ T.card * (cnt (rowsOf T) : ℤ) := by
      apply Finset.dvd_sum
      intro i _
      apply Finset.dvd_sum
      intro T hT
      rw [Finset.mem_powersetCard] at hT
      exact cnt_dvd T (by omega)
    have hone : ∑ T ∈ (supp a).powersetCard (0 + 1), (-2) ^ T.card * (cnt (rowsOf T) : ℤ) =
        -((n + 2 : ℕ) : ℤ) * NR4 := by
      rw [zero_add, Finset.powersetCard_one, Finset.sum_map]
      have : ∀ q ∈ supp a, (-2 : ℤ) ^ ({q} : Finset _).card * (cnt (rowsOf {q}) : ℤ) = -NR4 := by
        intro q _
        have := cnt_single q
        rw [Finset.card_singleton, pow_one]
        have h' : ((2 * cnt (rowsOf {q}) : ℕ) : ℤ) = (NR4 : ℤ) := by exact_mod_cast this
        push_cast at h'
        linarith
      rw [Finset.sum_congr rfl (fun q hq => by exact this q hq), Finset.sum_const, hn, nsmul_eq_mul]
      push_cast
      ring
    have hzero : ∑ T ∈ (supp a).powersetCard 0, (-2) ^ T.card * (cnt (rowsOf T) : ℤ) = NR4 := by
      rw [Finset.powersetCard_zero, Finset.sum_singleton, Finset.card_empty, pow_zero, one_mul,
        cnt_empty]
    rw [hone, hzero]
    obtain ⟨X, hXe⟩ := hX
    rw [hXe]
    have hr' : n + 2 = r + r := by omega
    rw [hr']
    push_cast
    unfold NR4
    omega

lemma sum_fin2_even {ι : Type*} [DecidableEq ι] (s : Finset ι) (y : ι → Fin 2) :
    ∑ q ∈ s, y q = 0 ↔ Even (s.filter fun q => y q = 1).card := by
  induction s using Finset.induction_on with
  | empty => simp
  | @insert q s hq ih =>
    rw [Finset.sum_insert hq, Finset.filter_insert]
    rcases fin2_cases (y q) with h | h
    · rw [h, zero_add, if_neg (by decide)]; exact ih
    · rw [h, if_pos rfl, Finset.card_insert_of_notMem (fun hm => hq (Finset.mem_filter.1 hm).1),
        Nat.even_add_one, ← ih]
      rcases fin2_cases (∑ q ∈ s, y q) with h' | h' <;> rw [h'] <;> decide

/-- Weight of a mask, mod 2. -/
def wt (a : Bits 4 32) : Fin 2 := ∑ i, ∑ p, a i p

lemma wt_even (a : Bits 4 32) (h : wt a = 0) : Even (supp a).card := by
  have : wt a = ∑ q : Fin 4 × Fin 32, a q.1 q.2 := (Fintype.sum_prod_type' (fun i p => a i p)).symm
  rw [this] at h
  exact (sum_fin2_even univ (fun q : Fin 4 × Fin 32 => a q.1 q.2)).1 h

/-- An affine bit with an even-weight mask (including the zero mask) splits S unevenly. -/
theorem even_mask_unbalanced (a : Bits 4 32) (ha : wt a = 0) (c : Fin 2) :
    ((S 4 32 240).filter fun x => c + parity a x = 0).card ≠
      ((S 4 32 240).filter fun x => c + parity a x = 1).card := by
  intro heq
  apply bias_ne_zero a (wt_even a ha)
  rw [bias_eq_cards]
  have hz : ∀ x : Bits 4 32, (parity a x = 0 ↔ c + parity a x = c) := fun x => by
    rcases fin2_cases (parity a x) with h | h <;> rcases fin2_cases c with hc | hc <;> rw [h, hc] <;> decide
  have hn : ∀ x : Bits 4 32, (¬ parity a x = 0 ↔ c + parity a x = c + 1) := fun x => by
    rcases fin2_cases (parity a x) with h | h <;> rcases fin2_cases c with hc | hc <;> rw [h, hc] <;> decide
  rw [Finset.filter_congr (fun x _ => hz x), Finset.filter_congr (fun x _ => hn x)]
  rcases fin2_cases c with hc | hc
  · subst hc
    rw [show (0 : Fin 2) + 1 = 1 from rfl, heq, sub_self]
  · subst hc
    rw [show (1 : Fin 2) + 1 = 0 from rfl, heq, sub_self]

lemma card_subtype_filter (P : Bits 4 32 → Prop) [DecidablePred P] :
    Nat.card {s : SS 4 32 240 // P s.1} = ((S 4 32 240).filter P).card := by
  rw [Nat.card_congr (Equiv.subtypeSubtypeEquivSubtypeInter (fun x => x ∈ S 4 32 240) P),
    ← Nat.card_eq_finsetCard]
  exact Nat.card_congr (Equiv.subtypeEquivRight fun x => Finset.mem_filter.symm)

/-- (1b) A single affine bit with an even-weight mask is never exactly uniform. -/
theorem even_mask_not_uniform (a : Bits 4 32) (ha : wt a = 0) (c : Fin 2) :
    ¬ Uniform (fun s : SS 4 32 240 => c + parity a s.1) := by
  intro hU
  have h0 := hU 0
  have h1 := hU 1
  rw [card_subtype_filter (fun x => c + parity a x = 0)] at h0
  rw [card_subtype_filter (fun x => c + parity a x = 1)] at h1
  exact even_mask_unbalanced a ha c (by omega)

lemma parity_add (a a' x : Bits 4 32) : parity (a + a') x = parity a x + parity a' x := by
  unfold parity
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun p _ => ?_
  simp only [Pi.add_apply, add_mul]

lemma wt_add (a a' : Bits 4 32) : wt (a + a') = wt a + wt a' := by
  unfold wt
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun i _ => ?_
  rw [← Finset.sum_add_distrib]
  rfl

lemma count_comp (φ : Bits 4 32 → Fin 2 × Fin 2) (ψ : Fin 2 × Fin 2 → Fin 2) (j : Fin 2) :
    ((S 4 32 240).filter fun x => ψ (φ x) = j).card =
      ∑ v, if ψ v = j then ((S 4 32 240).filter fun x => φ x = v).card else 0 := by
  rw [Finset.card_eq_sum_card_fiberwise (f := φ) (t := univ) (fun _ _ => Finset.mem_univ _)]
  apply Finset.sum_congr rfl
  intro v _
  rw [Finset.filter_filter]
  split_ifs with h
  · rw [Finset.filter_congr (fun x _ => (show (ψ (φ x) = j ∧ φ x = v) ↔ φ x = v from
      ⟨fun hh => hh.2, fun hh => ⟨hh ▸ h, hh⟩⟩))]
  · rw [Finset.card_eq_zero, Finset.filter_eq_empty_iff]
    intro x _ hh
    exact h (hh.2 ▸ hh.1)

/-- (1b) Two affine bits are never jointly exactly uniform on Fin 2 × Fin 2 (≅ Fin 4):
an affine map over GF(2) yields at most one exactly uniform bit. -/
theorem affine_at_most_one_bit (a a' : Bits 4 32) (c c' : Fin 2) :
    ¬ Uniform (fun s : SS 4 32 240 => finProdFinEquiv (c + parity a s.1, c' + parity a' s.1)) := by
  intro hU
  set φ : Bits 4 32 → Fin 2 × Fin 2 := fun x => (c + parity a x, c' + parity a' x) with hφ
  have hF : ∀ v, ((S 4 32 240).filter fun x => φ x = v).card = NR4 / 4 := by
    intro v
    have := hU (finProdFinEquiv v)
    rw [card_SS_R4] at this
    have e : Nat.card {s : SS 4 32 240 //
        finProdFinEquiv (c + parity a s.1, c' + parity a' s.1) = finProdFinEquiv v} =
        ((S 4 32 240).filter fun x => φ x = v).card := by
      rw [← card_subtype_filter (fun x => φ x = v)]
      exact Nat.card_congr (Equiv.subtypeEquivRight fun s => finProdFinEquiv.apply_eq_iff_eq)
    rw [e] at this
    omega
  have cnt2 : ∀ (ψ : Fin 2 × Fin 2 → Fin 2) (j : Fin 2),
      ((S 4 32 240).filter fun x => ψ (φ x) = j).card =
        (∑ v : Fin 2 × Fin 2, if ψ v = j then 1 else 0) * (NR4 / 4) := by
    intro ψ j
    rw [count_comp, Finset.sum_mul]
    apply Finset.sum_congr rfl
    intro v _
    split_ifs
    · rw [hF, one_mul]
    · rw [zero_mul]
  have s1 : ∀ j : Fin 2, (∑ v : Fin 2 × Fin 2, if v.1 = j then 1 else 0) = 2 := by decide
  have s2 : ∀ j : Fin 2, (∑ v : Fin 2 × Fin 2, if v.2 = j then 1 else 0) = 2 := by decide
  have s3 : ∀ j : Fin 2, (∑ v : Fin 2 × Fin 2, if v.1 + v.2 = j then 1 else 0) = 2 := by decide
  have e1 : ∀ j, ((S 4 32 240).filter fun x => c + parity a x = j).card = 2 * (NR4 / 4) :=
    fun j => (cnt2 (fun v => v.1) j).trans (by rw [s1 j])
  have e2 : ∀ j, ((S 4 32 240).filter fun x => c' + parity a' x = j).card = 2 * (NR4 / 4) :=
    fun j => (cnt2 (fun v => v.2) j).trans (by rw [s2 j])
  have e3 : ∀ j, ((S 4 32 240).filter fun x => (c + c') + parity (a + a') x = j).card =
      2 * (NR4 / 4) := by
    intro j
    refine Eq.trans ?_ ((cnt2 (fun v => v.1 + v.2) j).trans (by rw [s3 j]))
    apply congrArg Finset.card
    apply Finset.filter_congr
    intro x _
    show _ ↔ (c + parity a x) + (c' + parity a' x) = j
    have key : ∀ u v w z : Fin 2, u + v + (w + z) = (u + w) + (v + z) := by decide
    rw [parity_add, key]
  have bal : ∀ (m : Bits 4 32) (k : Fin 2), wt m = 0 →
      (∀ j, ((S 4 32 240).filter fun x => k + parity m x = j).card = 2 * (NR4 / 4)) → False :=
    fun m k hm h => even_mask_unbalanced m hm k (by rw [h 0, h 1])
  rcases fin2_cases (wt a) with ha | ha
  · exact bal a c ha e1
  · rcases fin2_cases (wt a') with ha' | ha'
    · exact bal a' c' ha' e2
    · have : wt (a + a') = 0 := by rw [wt_add, ha, ha']; rfl
      exact bal (a + a') (c + c') this e3

end Wots

#print axioms Wots.cond_bits_general
#print axioms Wots.cond_alphabet_R4
#print axioms Wots.cond_alphabet_R4_max
#print axioms Wots.cond_bits_R4
#print axioms Wots.exists_uniform_iff
#print axioms Wots.card_SS_R4
#print axioms Wots.uncond_alphabet_R4
#print axioms Wots.uncond_bits_R4
#print axioms Wots.affine_bit_uniform
#print axioms Wots.affine_one_bit_R4
#print axioms Wots.affine_no_cond_bit
#print axioms Wots.bias_ne_zero
#print axioms Wots.even_mask_not_uniform
#print axioms Wots.affine_at_most_one_bit
