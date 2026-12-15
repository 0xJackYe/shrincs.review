import Mathlib

/-!
# Missing XOR sums of two WOTS+C digit vectors (shrincs.review TASK-045362)

Part 1: the balance criterion for binary weights, for arbitrary finite lists of column counts.
A multiset with k i copies of the weight 2^i (i < L) splits into two halves of equal weight
iff for every j < L with k j odd, the lower weight Σ_{i<j} 2^i k i is at least 2^j.
-/

open Finset

namespace WotsXor

/-- Weight of column counts k on the columns i < L. -/
def wt (L : ℕ) (k : ℕ → ℕ) : ℕ := ∑ i ∈ range L, 2 ^ i * k i

/-- Some choice of c i ≤ k i items per column has exactly half the weight. -/
def Balanced (L : ℕ) (k : ℕ → ℕ) : Prop :=
  ∃ c : ℕ → ℕ, (∀ i, c i ≤ k i) ∧ 2 * wt L c = wt L k

/-- The balance criterion. -/
def Crit (L : ℕ) (k : ℕ → ℕ) : Prop :=
  ∀ j < L, k j % 2 = 1 → 2 ^ j ≤ wt j k

lemma wt_congr {L : ℕ} {f g : ℕ → ℕ} (h : ∀ i < L, f i = g i) : wt L f = wt L g :=
  Finset.sum_congr rfl (fun i hi => by rw [h i (mem_range.1 hi)])

lemma wt_add (L : ℕ) (f g : ℕ → ℕ) : wt L (fun i => f i + g i) = wt L f + wt L g := by
  simp [wt, mul_add, Finset.sum_add_distrib]

/-! ### Necessity -/

theorem balanced_imp_crit (L : ℕ) (k : ℕ → ℕ) : Balanced L k → Crit L k := by
  rintro ⟨c, hc, hw⟩ j hj hodd
  set s : ℕ → ℤ := fun i => (k i : ℤ) - 2 * c i with hs
  have hw' : (2 : ℤ) * ∑ i ∈ range L, (2 : ℤ) ^ i * c i = ∑ i ∈ range L, (2 : ℤ) ^ i * k i := by
    have := congrArg (fun x : ℕ => (x : ℤ)) hw
    simpa [wt] using this
  have hsum : ∑ i ∈ range L, (2 : ℤ) ^ i * s i = 0 := by
    have e : ∑ i ∈ range L, (2 : ℤ) ^ i * s i
        = ∑ i ∈ range L, (2 : ℤ) ^ i * k i - 2 * ∑ i ∈ range L, (2 : ℤ) ^ i * c i := by
      rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl (fun i _ => ?_)
      simp only [hs]; ring
    rw [e, hw']; ring
  set A := ∑ i ∈ range j, (2 : ℤ) ^ i * s i with hA
  set B := ∑ i ∈ Ico j L, (2 : ℤ) ^ (i - j) * s i with hB
  have hsplit : A + 2 ^ j * B = 0 := by
    rw [← hsum, ← Finset.sum_range_add_sum_Ico _ (le_of_lt hj), hA, hB, Finset.mul_sum]
    congr 1
    refine Finset.sum_congr rfl (fun i hi => ?_)
    have := (mem_Ico.1 hi).1
    rw [← mul_assoc, ← pow_add, Nat.add_sub_cancel' this]
  have hBodd : B % 2 = 1 := by
    rw [hB, Finset.sum_eq_sum_Ico_succ_bot hj, Nat.sub_self, pow_zero, one_mul]
    have h2 : (2 : ℤ) ∣ ∑ i ∈ Ico (j + 1) L, (2 : ℤ) ^ (i - j) * s i := by
      refine Finset.dvd_sum (fun i hi => ?_)
      have : 1 ≤ i - j := by have := (mem_Ico.1 hi).1; omega
      exact Dvd.dvd.mul_right (dvd_pow_self 2 (by omega)) _
    obtain ⟨q, hq⟩ := h2
    rw [hq]
    have hk : (k j : ℤ) % 2 = 1 := by exact_mod_cast hodd
    simp only [hs]
    omega
  have hBne : B ≠ 0 := by intro h; rw [h] at hBodd; simp at hBodd
  have hlow : (2 : ℤ) ^ j ≤ |A| := by
    have : A = -(2 ^ j * B) := by linarith
    rw [this, abs_neg, abs_mul, abs_of_pos (by positivity)]
    have : 1 ≤ |B| := Int.one_le_abs hBne
    nlinarith [pow_pos (show (0 : ℤ) < 2 by norm_num) j]
  have hup : |A| ≤ ∑ i ∈ range j, (2 : ℤ) ^ i * k i := by
    refine (Finset.abs_sum_le_sum_abs _ _).trans (Finset.sum_le_sum (fun i _ => ?_))
    rw [abs_mul, abs_of_pos (by positivity)]
    apply mul_le_mul_of_nonneg_left _ (by positivity)
    have h1 : (c i : ℤ) ≤ k i := by exact_mod_cast hc i
    have h0 : (0 : ℤ) ≤ c i := by positivity
    rw [abs_le]; constructor <;> simp only [hs] <;> linarith
  have : (2 : ℤ) ^ j ≤ ((wt j k : ℕ) : ℤ) := by
    simp only [wt]; push_cast; linarith
  exact_mod_cast this

/-! ### Sufficiency -/

/-- Merge two items of column i into one item of column i+1. -/
def merge (k : ℕ → ℕ) (i : ℕ) : ℕ → ℕ := fun x =>
  if x = i then k i - 2 else if x = i + 1 then k (i + 1) + 1 else k x

lemma merge_below (k : ℕ → ℕ) (i : ℕ) (w : ℕ → ℕ) (m : ℕ) (hm : m ≤ i) :
    ∑ x ∈ range m, w x * merge k i x = ∑ x ∈ range m, w x * k x := by
  refine Finset.sum_congr rfl (fun x hx => ?_)
  have := mem_range.1 hx
  simp [merge, show x ≠ i by omega, show x ≠ i + 1 by omega]

lemma merge_at (k : ℕ → ℕ) (i : ℕ) (hk : 2 ≤ k i) (w : ℕ → ℕ) :
    ∑ x ∈ range (i + 1), w x * merge k i x + 2 * w i = ∑ x ∈ range (i + 1), w x * k x := by
  rw [Finset.sum_range_succ, Finset.sum_range_succ, merge_below k i w i le_rfl]
  have hm : merge k i i = k i - 2 := by simp [merge]
  rw [hm]
  obtain ⟨t, ht⟩ : ∃ t, k i = t + 2 := ⟨k i - 2, by omega⟩
  rw [ht, Nat.add_sub_cancel]
  ring

lemma merge_above (k : ℕ → ℕ) (i : ℕ) (hk : 2 ≤ k i) (w : ℕ → ℕ) (r : ℕ) :
    ∑ x ∈ range (i + 2 + r), w x * merge k i x + 2 * w i
      = ∑ x ∈ range (i + 2 + r), w x * k x + w (i + 1) := by
  induction r with
  | zero =>
    rw [Nat.add_zero, show i + 2 = (i + 1) + 1 by ring, Finset.sum_range_succ,
      Finset.sum_range_succ (fun x => w x * k x)]
    have h := merge_at k i hk w
    have h1 : merge k i (i + 1) = k (i + 1) + 1 := by simp [merge]
    rw [h1, mul_add, mul_one]
    linarith [h]
  | succ r ih =>
    rw [show i + 2 + (r + 1) = (i + 2 + r) + 1 by ring, Finset.sum_range_succ,
      Finset.sum_range_succ (fun x => w x * k x)]
    have h1 : merge k i (i + 2 + r) = k (i + 2 + r) := by
      simp only [merge, if_neg (show i + 2 + r ≠ i by omega),
        if_neg (show i + 2 + r ≠ i + 1 by omega)]
    rw [h1]
    linarith [ih]

lemma wt_merge (k : ℕ → ℕ) (i : ℕ) (hk : 2 ≤ k i) (r : ℕ) :
    wt (i + 2 + r) (merge k i) = wt (i + 2 + r) k := by
  have h := merge_above k i hk (fun x => 2 ^ x) r
  simp only [wt]
  rw [pow_succ] at h
  linarith [h]

/-- Lifting a balanced split back through a merge. -/
lemma balanced_of_merge (k : ℕ → ℕ) (i r : ℕ) (hk : 2 ≤ k i)
    (h : Balanced (i + 2 + r) (merge k i)) : Balanced (i + 2 + r) k := by
  obtain ⟨c', hc', hw⟩ := h
  rw [wt_merge k i hk r] at hw
  by_cases h1 : 1 ≤ c' (i + 1)
  · set c : ℕ → ℕ := fun x =>
      if x = i then c' i + 2 else if x = i + 1 then c' (i + 1) - 1 else c' x with hcdef
    have hmc : merge c i = c' := by
      funext x
      simp only [merge, hcdef]
      by_cases hx : x = i
      · subst hx; simp
      · by_cases hx1 : x = i + 1
        · subst hx1; simp; try omega
        · simp [hx, hx1]
    have hci : 2 ≤ c i := by simp [hcdef]
    refine ⟨c, fun x => ?_, ?_⟩
    · have := hc' x
      simp only [merge] at this
      simp only [hcdef]
      by_cases hx : x = i
      · subst hx; simp at this ⊢; try omega
      · by_cases hx1 : x = i + 1
        · subst hx1; simp at this ⊢; try omega
        · simp [hx, hx1] at this ⊢; exact this
    · rw [← wt_merge c i hci r, hmc, hw]
  · refine ⟨c', fun x => ?_, hw⟩
    have := hc' x
    simp only [merge] at this
    by_cases hx : x = i
    · subst hx; simp at this; try omega
    · by_cases hx1 : x = i + 1
      · subst hx1; simp at this; try omega
      · simp [hx, hx1] at this; exact this

/-- Total number of items. -/
def cnt (L : ℕ) (k : ℕ → ℕ) : ℕ := ∑ i ∈ range L, k i

lemma wt_zero_gap (k : ℕ → ℕ) (a : ℕ) :
    ∀ r, (∀ m, a ≤ m → m < a + r → k m = 0) → wt (a + r) k = wt a k := by
  intro r
  induction r with
  | zero => intro _; rfl
  | succ r ih =>
    intro h
    rw [show a + (r + 1) = (a + r) + 1 by ring, wt, Finset.sum_range_succ, ← wt,
      ih (fun m h1 h2 => h m h1 (by omega)), h (a + r) (by omega) (by omega)]
    simp

theorem crit_imp_balanced (L : ℕ) : ∀ (n : ℕ) (k : ℕ → ℕ), cnt L k = n → Crit L k → Balanced L k := by
  intro n
  induction n using Nat.strong_induction_on with
  | _ n ih =>
  intro k hn hC
  by_cases hall : ∀ j < L, k j % 2 = 0
  · refine ⟨fun x => k x / 2, fun x => Nat.div_le_self _ _, ?_⟩
    simp only [wt, Finset.mul_sum]
    refine Finset.sum_congr rfl (fun x hx => ?_)
    have := hall x (mem_range.1 hx)
    have e : 2 * (k x / 2) = k x := by omega
    calc 2 * (2 ^ x * (k x / 2)) = 2 ^ x * (2 * (k x / 2)) := by ring
      _ = 2 ^ x * k x := by rw [e]
  push_neg at hall
  have hP : ∃ j, j < L ∧ k j % 2 = 1 := by
    obtain ⟨j, hj, hk⟩ := hall; exact ⟨j, hj, by omega⟩
  classical
  set j := Nat.find hP with hjdef
  obtain ⟨hjL, hjodd⟩ := Nat.find_spec hP
  rw [← hjdef] at hjL hjodd
  have hmin : ∀ m < j, k m % 2 = 0 := by
    intro m hm
    have := Nat.find_min hP hm
    push_neg at this
    have := this (by omega)
    omega
  have hcj := hC j hjL hjodd
  -- some lower column has at least two items
  set s := (range j).filter (fun i => 2 ≤ k i) with hsdef
  have hs : s.Nonempty := by
    by_contra hne
    rw [Finset.not_nonempty_iff_eq_empty] at hne
    have hz : ∀ m, 0 ≤ m → m < 0 + j → k m = 0 := by
      intro m _ hm
      have : m ∉ s := by rw [hne]; simp
      simp only [hsdef, mem_filter, mem_range, not_and, not_le] at this
      have h1 := this (by omega)
      have h2 := hmin m (by omega)
      omega
    have := wt_zero_gap k 0 j hz
    rw [Nat.zero_add] at this
    rw [this] at hcj
    simp [wt] at hcj
  set i := s.max' hs with hidef
  have hi_mem : i ∈ s := s.max'_mem hs
  simp only [hsdef, mem_filter, mem_range] at hi_mem
  obtain ⟨hij, hki⟩ := hi_mem
  have hgap : ∀ m, i + 1 ≤ m → m < (i + 1) + (j - (i + 1)) → k m = 0 := by
    intro m h1 h2
    have hmj : m < j := by omega
    have hnot : m ∉ s := by
      intro hm
      have := s.le_max' m hm
      rw [← hidef] at this
      omega
    simp only [hsdef, mem_filter, mem_range, not_and, not_le] at hnot
    have := hnot hmj
    have := hmin m hmj
    omega
  have hwj : wt j k = wt (i + 1) k := by
    have := wt_zero_gap k (i + 1) (j - (i + 1)) hgap
    rwa [show i + 1 + (j - (i + 1)) = j by omega] at this
  obtain ⟨r, hr⟩ : ∃ r, L = i + 2 + r := ⟨L - (i + 2), by omega⟩
  set k' := merge k i with hk'
  -- the criterion survives the merge
  have hC' : Crit L k' := by
    intro m hm hodd
    rcases lt_or_ge m (i + 1) with hlt | hge
    · -- columns up to i: lower weights unchanged
      have hw : wt m k' = wt m k := merge_below k i (fun x => 2 ^ x) m (by omega)
      rw [hw]
      apply hC m hm
      by_cases hmi : m = i
      · rw [hmi] at hodd ⊢
        have hm : k' i = k i - 2 := by simp [hk', merge]
        rw [hm] at hodd; omega
      · simp [hk', merge, hmi, show m ≠ i + 1 by omega] at hodd; exact hodd
    · rcases Nat.eq_or_lt_of_le hge with heq | hgt
      · -- column i+1
        subst heq
        by_cases hj1 : i + 1 = j
        · exfalso
          have hm : k' (i + 1) = k (i + 1) + 1 := by simp [hk', merge]
          rw [hm, hj1] at hodd; omega
        · have hk1 : k (i + 1) = 0 := hgap (i + 1) le_rfl (by omega)
          have hwa := merge_at k i hki (fun x => 2 ^ x)
          change wt (i + 1) k' + 2 * 2 ^ i = wt (i + 1) k at hwa
          have hpow : 2 ^ (i + 2) ≤ 2 ^ j := Nat.pow_le_pow_right (by norm_num) (by omega)
          rw [pow_succ, pow_succ] at hpow
          rw [pow_succ]
          omega
      · -- columns above i+1: lower weights unchanged
        obtain ⟨r', hr'⟩ : ∃ r', m = i + 2 + r' := ⟨m - (i + 2), by omega⟩
        have hw : wt m k' = wt m k := by rw [hr']; exact wt_merge k i hki r'
        rw [hw]
        apply hC m hm
        simp [hk', merge, show m ≠ i by omega, show m ≠ i + 1 by omega] at hodd
        exact hodd
  have hcnt : cnt L k' < n := by
    have h := merge_above k i hki (fun _ => 1) r
    change ∑ x ∈ range (i + 2 + r), 1 * k' x + 2 * 1
      = ∑ x ∈ range (i + 2 + r), 1 * k x + 1 at h
    simp only [one_mul] at h
    rw [← hn, hr]
    simp only [cnt]
    omega
  have hb := ih (cnt L k') hcnt k' rfl hC'
  rw [hr] at hb ⊢
  exact balanced_of_merge k i r hki hb

/-- The general balance criterion (task: "for arbitrary finite lists of column counts"). -/
theorem balanced_iff_crit (L : ℕ) (k : ℕ → ℕ) : Balanced L k ↔ Crit L k :=
  ⟨balanced_imp_crit L k, crit_imp_balanced L _ k rfl⟩

end WotsXor


/-! ## Part 2: the digit-column model and the pair characterization -/

namespace WotsXor

open Finset

/-- A string of n digits of L bits, given by its L bit-columns:
X i is the set of digit positions whose bit i is 1. -/
abbrev Str (n L : ℕ) := Fin L → Finset (Fin n)

variable {n L : ℕ}

/-- Value of digit m: Σ_i 2^i (bit i of digit m). -/
def digit (X : Str n L) (m : Fin n) : ℕ := ∑ i : Fin L, 2 ^ (i : ℕ) * (if m ∈ X i then 1 else 0)

/-- Digit sum, computed by columns. -/
def tot (X : Str n L) : ℕ := ∑ i : Fin L, 2 ^ (i : ℕ) * (X i).card

lemma tot_eq_sum_digit (X : Str n L) : tot X = ∑ m, digit X m := by
  simp only [tot, digit]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  rw [← Finset.mul_sum, Finset.sum_boole]
  simp

/-- Bitwise XOR = columnwise symmetric difference. -/
def vxor (A B : Str n L) : Str n L := fun i => symmDiff (A i) (B i)

/-- Extend a Fin L-indexed count vector by zero. -/
def ext (g : Fin L → ℕ) : ℕ → ℕ := fun i => if h : i < L then g ⟨i, h⟩ else 0

lemma wt_ext (g : Fin L → ℕ) : wt L (ext g) = ∑ i : Fin L, 2 ^ (i : ℕ) * g i := by
  rw [wt, ← Fin.sum_univ_eq_sum_range (fun i => 2 ^ i * ext g i) L]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  simp [ext, i.isLt]

/-- Column counts of X. -/
def kc (X : Str n L) : ℕ → ℕ := ext (fun i => (X i).card)

lemma tot_eq_wt (X : Str n L) : tot X = wt L (kc X) := by rw [kc, wt_ext]; rfl

lemma card_symmDiff' (s t : Finset (Fin n)) :
    (symmDiff s t).card = (s \ t).card + (t \ s).card := by
  rw [symmDiff_def, Finset.sup_eq_union, Finset.card_union_of_disjoint disjoint_sdiff_sdiff]

lemma ext_le {f g : Fin L → ℕ} (h : ∀ i, f i ≤ g i) : ∀ i, ext f i ≤ ext g i := by
  intro i; unfold ext; split_ifs with hi
  · exact h _
  · exact le_rfl

/-- Pair characterization: x is the XOR of two strings with digit sum T, where
2 T = Σ_{i<L} 2^i n, iff the count vector and the complementary count vector are balanced. -/
theorem pair_iff (T : ℕ) (hT : 2 * T = wt L (fun _ => n)) (X : Str n L) :
    (∃ A B : Str n L, tot A = T ∧ tot B = T ∧ vxor A B = X) ↔
      Balanced L (kc X) ∧ Balanced L (fun i => n - kc X i) := by
  have hcompl : wt L (kc X) + wt L (fun i => n - kc X i) = wt L (fun _ => n) := by
    rw [← wt_add]
    refine wt_congr (fun i hi => ?_)
    have : kc X i ≤ n := by
      simp only [kc, ext, hi, dif_pos]
      exact (Finset.card_le_univ _).trans (by simp)
    omega
  constructor
  · rintro ⟨A, B, hA, hB, hX⟩
    have hBX : ∀ i, B i = symmDiff (A i) (X i) := by
      intro i; rw [← hX]; simp [vxor]
    set c := ext (fun i => (A i ∩ X i).card) with hc
    set d := ext (fun i => (A i \ X i).card) with hd
    have e1 : tot A = wt L c + wt L d := by
      rw [tot_eq_wt, ← wt_add]
      refine wt_congr (fun i hi => ?_)
      simp only [kc, hc, hd, ext, hi, dif_pos]
      exact (Finset.card_inter_add_card_sdiff _ _).symm
    have e2 : tot B + wt L c = wt L d + wt L (kc X) := by
      rw [tot_eq_wt, ← wt_add, ← wt_add]
      refine wt_congr (fun i hi => ?_)
      simp only [kc, hc, hd, ext, hi, dif_pos]
      rw [hBX, card_symmDiff']
      have := Finset.card_sdiff_add_card_inter (X ⟨i, hi⟩) (A ⟨i, hi⟩)
      rw [Finset.inter_comm] at this
      omega
    refine ⟨⟨c, ext_le (fun i => Finset.card_le_card Finset.inter_subset_right), by omega⟩,
      ⟨d, fun i => ?_, by omega⟩⟩
    simp only [hd, kc, ext]
    split_ifs with hi
    · have h1 : A ⟨i, hi⟩ \ X ⟨i, hi⟩ ⊆ (X ⟨i, hi⟩)ᶜ := by
        intro m hm; simp only [mem_sdiff] at hm; simp [hm.2]
      have := Finset.card_le_card h1
      rw [Finset.card_compl, Fintype.card_fin] at this
      exact this
    · exact Nat.zero_le _
  · rintro ⟨⟨c, hc, hcw⟩, ⟨d, hd, hdw⟩⟩
    have hcX : ∀ i : Fin L, c i ≤ (X i).card := by
      intro i; have := hc i; simpa [kc, ext, i.isLt] using this
    have hdX : ∀ i : Fin L, d i ≤ ((X i)ᶜ).card := by
      intro i; have := hd i; rw [Finset.card_compl, Fintype.card_fin]
      simpa [kc, ext, i.isLt] using this
    choose P hPs hPc using fun i : Fin L => Finset.exists_subset_card_eq (hcX i)
    choose Q hQs hQc using fun i : Fin L => Finset.exists_subset_card_eq (hdX i)
    set A : Str n L := fun i => P i ∪ Q i with hAdef
    have hdisj : ∀ i, Disjoint (P i) (Q i) := fun i =>
      Finset.disjoint_of_subset_left (hPs i)
        (Finset.disjoint_of_subset_right (hQs i) disjoint_compl_right)
    have hAX : ∀ i, A i \ X i = Q i := by
      intro i; ext m
      simp only [hAdef, mem_sdiff, mem_union]
      constructor
      · rintro ⟨h | h, hn⟩
        · exact absurd (hPs i h) hn
        · exact h
      · intro h
        have : m ∈ (X i)ᶜ := hQs i h
        exact ⟨Or.inr h, by simpa using this⟩
    have hXA : ∀ i, X i \ A i = X i \ P i := by
      intro i; ext m
      simp only [hAdef, mem_sdiff, mem_union, not_or]
      constructor
      · rintro ⟨h, h1, _⟩; exact ⟨h, h1⟩
      · rintro ⟨h, h1⟩
        refine ⟨h, h1, fun hq => ?_⟩
        have : m ∈ (X i)ᶜ := hQs i hq
        simp [h] at this
    refine ⟨A, vxor A X, ?_, ?_, ?_⟩
    rotate_right
    · funext i; simp [vxor]
    · rw [tot_eq_wt]
      have : wt L (kc A) = wt L c + wt L d := by
        rw [← wt_add]
        refine wt_congr (fun i hi => ?_)
        simp only [kc, ext, hi, dif_pos, hAdef]
        rw [Finset.card_union_of_disjoint (hdisj _), hPc, hQc]
      omega
    · rw [tot_eq_wt]
      have hk : wt L (kc X) = wt L c + wt L (fun i => kc X i - c i) := by
        rw [← wt_add]
        refine wt_congr (fun i hi => ?_)
        have := hc i
        omega
      have : wt L (kc (vxor A X)) = wt L d + wt L (fun i => kc X i - c i) := by
        rw [← wt_add]
        refine wt_congr (fun i hi => ?_)
        simp only [kc, ext, hi, dif_pos, vxor]
        rw [card_symmDiff', hAX, hXA, hQc, Finset.card_sdiff, Finset.inter_eq_left.2 (hPs _), hPc]
      omega

/-! ### The parity subspace -/

/-- H: the strings in which the digit least-significant bits (column 0) have even parity. -/
def InH (X : Str n (L + 1)) : Prop := Even (X 0).card

instance : DecidablePred (InH (n := n) (L := L)) := fun X => by unfold InH; infer_instance

lemma inH_of_tot (X : Str n (L + 1)) {T : ℕ} (hT : Even T) (h : tot X = T) : InH X := by
  unfold InH
  rw [tot, Fin.sum_univ_succ] at h
  simp only [Fin.val_zero, pow_zero, one_mul, Fin.val_succ, pow_succ] at h
  have : ∑ i : Fin L, 2 ^ (i : ℕ) * 2 * (X i.succ).card = 2 * ∑ i : Fin L, 2 ^ (i : ℕ) * (X i.succ).card := by
    rw [Finset.mul_sum]; refine Finset.sum_congr rfl (fun i _ => by ring)
  rw [this] at h
  rcases hT with ⟨t, ht⟩
  exact ⟨t - ∑ i : Fin L, 2 ^ (i : ℕ) * (X i.succ).card, by omega⟩

lemma inH_vxor {A B : Str n (L + 1)} (hA : InH A) (hB : InH B) : InH (vxor A B) := by
  unfold InH at *
  simp only [vxor]
  rw [Nat.even_iff] at *
  rw [card_symmDiff']
  have h1 := Finset.card_sdiff_add_card_inter (A 0) (B 0)
  have h2 := Finset.card_sdiff_add_card_inter (B 0) (A 0)
  rw [Finset.inter_comm] at h2
  omega

end WotsXor

/-! ## Part 3: WOTS+C parameters (32 digits of 4 bits, digit sum 240) -/

namespace WotsXor

open Finset

/-- Bit strings of the WOTS+C digit vectors: 32 digits of 4 bits, as 4 bit-columns. -/
abbrev Vec := Str 32 4

/-- Accepted digit vectors: digit sum 240 (WOTS_C_CHAIN_COUNT = 32, WOTS_C_CONSTANT_SUM = 240). -/
def S : Finset Vec := univ.filter (fun X => tot X = 240)
/-- H: even parity of the 32 digit least-significant bits. -/
def H : Finset Vec := univ.filter (fun X => InH X)
def SS : Finset Vec := image₂ vxor S S
def SSS : Finset Vec := image₂ vxor SS S

def crit4 (a b c d : ℕ) : Bool :=
  a % 2 == 0 && (b % 2 == 0 || 2 ≤ a) && (c % 2 == 0 || 4 ≤ a + 2 * b) &&
    (d % 2 == 0 || 8 ≤ a + 2 * b + 4 * c)

/-- Membership in H \ (S ⊕ S) in terms of the column counts. -/
def M (a b c d : ℕ) : Bool :=
  a % 2 == 0 && !(crit4 a b c d && crit4 (32 - a) (32 - b) (32 - c) (32 - d))

lemma crit_four (k : ℕ → ℕ) : Crit 4 k ↔ crit4 (k 0) (k 1) (k 2) (k 3) = true := by
  simp only [crit4, Bool.and_eq_true, Bool.or_eq_true, beq_iff_eq, decide_eq_true_eq]
  constructor
  · intro h
    have h0 := h 0 (by norm_num)
    have h1 := h 1 (by norm_num)
    have h2 := h 2 (by norm_num)
    have h3 := h 3 (by norm_num)
    simp only [wt, Finset.sum_range_succ, Finset.sum_range_zero] at h0 h1 h2 h3
    norm_num at h0 h1 h2 h3
    omega
  · intro h j hj hodd
    interval_cases j <;> simp only [wt, Finset.sum_range_succ, Finset.sum_range_zero] <;>
      norm_num <;> omega

lemma kc_val (X : Vec) (i : Fin 4) : kc X i = (X i).card := by
  simp [kc, ext, i.isLt]

lemma mem_SS (X : Vec) :
    X ∈ SS ↔ crit4 (X 0).card (X 1).card (X 2).card (X 3).card = true ∧
      crit4 (32 - (X 0).card) (32 - (X 1).card) (32 - (X 2).card) (32 - (X 3).card) = true := by
  have hT : 2 * 240 = wt 4 (fun _ => 32) := by simp [wt, Finset.sum_range_succ]
  have := pair_iff (n := 32) (L := 4) 240 hT X
  rw [balanced_iff_crit, balanced_iff_crit, crit_four, crit_four] at this
  have e : ∀ i : Fin 4, kc X (i : ℕ) = (X i).card := kc_val X
  rw [show kc X 0 = (X 0).card from e 0, show kc X 1 = (X 1).card from e 1,
    show kc X 2 = (X 2).card from e 2, show kc X 3 = (X 3).card from e 3] at this
  rw [← this]
  simp only [SS, S, mem_image₂, mem_filter, mem_univ, true_and]
  constructor
  · rintro ⟨A, hA, B, hB, h⟩; exact ⟨A, B, hA, hB, h⟩
  · rintro ⟨A, B, hA, hB, h⟩; exact ⟨A, hA, B, hB, h⟩

lemma mem_missing (X : Vec) :
    X ∈ H \ SS ↔ M (X 0).card (X 1).card (X 2).card (X 3).card = true := by
  rw [mem_sdiff, mem_SS]
  simp only [H, mem_filter, mem_univ, true_and, InH, Nat.even_iff, M, Bool.and_eq_true,
    Bool.not_eq_true', beq_iff_eq]
  constructor
  · rintro ⟨h0, h1⟩
    refine ⟨h0, ?_⟩
    cases h : crit4 (X 0).card (X 1).card (X 2).card (X 3).card <;>
      cases h' : crit4 (32 - (X 0).card) (32 - (X 1).card) (32 - (X 2).card)
        (32 - (X 3).card) <;> simp_all
  · rintro ⟨h0, h1⟩
    refine ⟨h0, fun ⟨a, b⟩ => ?_⟩
    rw [a, b] at h1; simp at h1

/-! ### Summing over column sets -/

def e4 {α : Type*} : (Fin 4 → α) ≃ α × α × α × α where
  toFun X := (X 0, X 1, X 2, X 3)
  invFun p := ![p.1, p.2.1, p.2.2.1, p.2.2.2]
  left_inv X := by funext i; fin_cases i <;> rfl
  right_inv p := rfl

lemma colsum (g : ℕ → ℕ) :
    ∑ Y : Finset (Fin 32), g Y.card = ∑ k ∈ range 33, (32).choose k * g k := by
  have := Finset.sum_powerset_apply_card g (x := (univ : Finset (Fin 32)))
  simp only [Finset.powerset_univ, Finset.card_univ, Fintype.card_fin, smul_eq_mul] at this
  exact this

lemma sum4 (G : ℕ → ℕ → ℕ → ℕ → ℕ) :
    ∑ X : Vec, G (X 0).card (X 1).card (X 2).card (X 3).card
      = ∑ a ∈ range 33, (32).choose a * ∑ b ∈ range 33, (32).choose b *
          ∑ c ∈ range 33, (32).choose c * ∑ d ∈ range 33, (32).choose d * G a b c d := by
  rw [← e4.symm.sum_comp]
  simp only [Fintype.sum_prod_type]
  change ∑ A : Finset (Fin 32), ∑ B : Finset (Fin 32), ∑ C : Finset (Fin 32),
      ∑ D : Finset (Fin 32), G A.card B.card C.card D.card = _
  rw [colsum (fun a => ∑ B : Finset (Fin 32), ∑ C : Finset (Fin 32), ∑ D : Finset (Fin 32),
    G a B.card C.card D.card)]
  refine Finset.sum_congr rfl (fun a _ => ?_)
  rw [colsum (fun b => ∑ C : Finset (Fin 32), ∑ D : Finset (Fin 32), G a b C.card D.card)]
  refine congrArg _ (Finset.sum_congr rfl (fun b _ => ?_))
  rw [colsum (fun c => ∑ D : Finset (Fin 32), G a b c D.card)]
  refine congrArg _ (Finset.sum_congr rfl (fun c _ => ?_))
  rw [colsum (fun d => G a b c d)]

/-! ### Checked arithmetic -/

def B32 (k : ℕ) : ℕ := [1, 32, 496, 4960, 35960, 201376, 906192, 3365856, 10518300, 28048800,
  64512240, 129024480, 225792840, 347373600, 471435600, 565722720, 601080390, 565722720,
  471435600, 347373600, 225792840, 129024480, 64512240, 28048800, 10518300, 3365856, 906192,
  201376, 35960, 4960, 496, 32, 1].getD k 0

lemma choose_eq_B32 : ∀ k < 33, (32).choose k = B32 k := by decide +kernel

lemma even_choose_sum : ∑ d ∈ range 33, (32).choose d * (if d % 2 = 0 then 1 else 0) = 2 ^ 31 := by
  decide +kernel

lemma odd_choose_sum : ∑ d ∈ range 33, (32).choose d * (if d % 2 = 1 then 1 else 0) = 2 ^ 31 := by
  decide +kernel

lemma M_mod (a b c d : ℕ) (hd : d ≤ 32) : M a b c d = M a b c (d % 2) := by
  have h1 : d % 2 % 2 = d % 2 := Nat.mod_mod _ _
  have h2 : (32 - d % 2) % 2 = (32 - d) % 2 := by omega
  simp only [M, crit4, h1, h2]

lemma parity_sum (f : ℕ → ℕ) :
    ∑ d ∈ range 33, (32).choose d * f (d % 2) = 2 ^ 31 * (f 0 + f 1) := by
  have : ∀ d, (32).choose d * f (d % 2)
      = f 0 * ((32).choose d * (if d % 2 = 0 then 1 else 0))
        + f 1 * ((32).choose d * (if d % 2 = 1 then 1 else 0)) := by
    intro d
    rcases Nat.mod_two_eq_zero_or_one d with h | h <;> simp [h, mul_comm]
  simp only [this, Finset.sum_add_distrib, ← Finset.mul_sum, even_choose_sum, odd_choose_sum]
  ring

/-- The reduced three-column sum, evaluated in the kernel (35937 terms, no native code). -/
lemma reduced_sum :
    (∑ a ∈ range 33, B32 a * ∑ b ∈ range 33, B32 b * ∑ c ∈ range 33, B32 c *
      (2 ^ 31 * ((if M a b c 0 then 1 else 0) + (if M a b c 1 then 1 else 0))))
      = 2 ^ 96 + 497 * 2 ^ 64 + 2355753 * 2 ^ 32 := by
  decide +kernel

/-! ### Main count -/

/-- Exact number of elements of H missing from S ⊕ S. -/
theorem missing_card : (H \ SS).card = 2 ^ 96 + 497 * 2 ^ 64 + 2355753 * 2 ^ 32 := by
  have h1 : H \ SS = univ.filter
      (fun X : Vec => M (X 0).card (X 1).card (X 2).card (X 3).card = true) := by
    ext X; rw [mem_missing, mem_filter]; simp
  rw [h1, Finset.card_filter, sum4 (fun a b c d => if M a b c d = true then 1 else 0),
    ← reduced_sum]
  refine Finset.sum_congr rfl (fun a ha => ?_)
  rw [choose_eq_B32 a (mem_range.1 ha)]
  refine congrArg _ (Finset.sum_congr rfl (fun b hb => ?_))
  rw [choose_eq_B32 b (mem_range.1 hb)]
  refine congrArg _ (Finset.sum_congr rfl (fun c hc => ?_))
  rw [choose_eq_B32 c (mem_range.1 hc)]
  refine congrArg _ ?_
  rw [← parity_sum (fun e => if M a b c e = true then 1 else 0)]
  refine Finset.sum_congr rfl (fun d hd => ?_)
  rw [M_mod a b c d (by have := mem_range.1 hd; omega)]

theorem missing_card_value : (H \ SS).card = 79228171682306260109283557376 := by
  rw [missing_card]; norm_num

/-! ### Three-fold sums -/

lemma mem_S' {X : Vec} : X ∈ S ↔ tot X = 240 := by unfold S; simp
lemma mem_H' {X : Vec} : X ∈ H ↔ InH X := by unfold H; simp
lemma mem_SS' {X : Vec} : X ∈ SS ↔ ∃ A ∈ S, ∃ B ∈ S, vxor A B = X := by unfold SS; exact mem_image₂
lemma mem_SSS' {X : Vec} : X ∈ SSS ↔ ∃ A ∈ SS, ∃ B ∈ S, vxor A B = X := by
  unfold SSS; exact mem_image₂

attribute [local irreducible] S H SS SSS

lemma S_sub_H {X : Vec} (hX : X ∈ S) : X ∈ H :=
  mem_H'.2 (inH_of_tot X (T := 240) ⟨120, rfl⟩ (mem_S'.1 hX))

lemma vxor_mem_H {A B : Vec} (hA : A ∈ H) (hB : B ∈ H) : vxor A B ∈ H :=
  mem_H'.2 (inH_vxor (mem_H'.1 hA) (mem_H'.1 hB))

lemma SS_sub_H {X : Vec} (hX : X ∈ SS) : X ∈ H := by
  obtain ⟨A, hA, B, hB, rfl⟩ := mem_SS'.1 hX
  exact vxor_mem_H (S_sub_H hA) (S_sub_H hB)

set_option linter.constructorNameAsVariable false in
lemma big_S : 601080390 ^ 4 ≤ S.card := by
  have hsub : Fintype.piFinset (fun _ : Fin 4 => powersetCard 16 (univ : Finset (Fin 32))) ⊆ S := by
    intro X hX
    rw [Fintype.mem_piFinset] at hX
    have h : ∀ i, (X i).card = 16 := fun i => (mem_powersetCard.1 (hX i)).2
    rw [mem_S']
    simp [tot, h, Fin.sum_univ_four]
  have := Finset.card_le_card hsub
  rw [Fintype.card_piFinset] at this
  simp only [card_powersetCard, card_univ, Fintype.card_fin, prod_const] at this
  rw [choose_eq_B32 16 (by norm_num)] at this
  exact this

lemma vxor_injective (h : Vec) : Function.Injective (vxor h) := by
  intro a b hab
  funext i
  have := congrFun hab i
  simp only [vxor] at this
  rw [← symmDiff_symmDiff_cancel_left (h i) (a i), this, symmDiff_symmDiff_cancel_left]

/-- Every element of H is a sum of three accepted digit vectors, and conversely. -/
theorem SSS_eq_H : SSS = H := by
  ext X
  constructor
  · intro hX
    obtain ⟨Y, hY, C, hC, rfl⟩ := mem_SSS'.1 hX
    exact vxor_mem_H (SS_sub_H hY) (S_sub_H hC)
  · intro hh
    by_contra hnot
    have hsub : S.image (vxor X) ⊆ H \ SS := by
      intro y hy
      obtain ⟨s, hs, rfl⟩ := mem_image.1 hy
      refine mem_sdiff.2 ⟨vxor_mem_H hh (S_sub_H hs), fun hm => hnot ?_⟩
      refine mem_SSS'.2 ⟨vxor X s, hm, s, hs, ?_⟩
      funext i; simp [vxor]
    have hle := Finset.card_le_card hsub
    rw [Finset.card_image_of_injective _ (vxor_injective X), missing_card] at hle
    have := le_trans big_S hle
    norm_num at this

end WotsXor

#print axioms WotsXor.balanced_iff_crit
#print axioms WotsXor.pair_iff
#print axioms WotsXor.tot_eq_sum_digit
#print axioms WotsXor.mem_SS
#print axioms WotsXor.missing_card
#print axioms WotsXor.missing_card_value
#print axioms WotsXor.big_S
#print axioms WotsXor.SSS_eq_H
