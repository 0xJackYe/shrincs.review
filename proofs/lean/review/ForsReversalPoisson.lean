import ForsReversalDiffuse
import ForsReversalRepeats

/-! Poissonization, independent-fiber factorization, and concentration of the remaining bins -/
open Finset Real
open scoped BigOperators
noncomputable section
namespace ForsReversal

/-! ### Elementary exponential inequalities -/

lemma exp_neg_le_quad (x : ℝ) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    exp (-x) ≤ 1 - x + x ^ 2 := by
  have habs : |-x| ≤ 1 := by rw [abs_neg, abs_of_nonneg hx0]; exact hx1
  have h := (le_abs_self _).trans (abs_exp_sub_one_sub_id_le habs)
  linarith

lemma one_sub_exp_neg_ge (x : ℝ) (hx0 : 0 ≤ x) (hx1 : x ≤ 1) :
    x - x ^ 2 ≤ 1 - exp (-x) := by
  linarith [exp_neg_le_quad x hx0 hx1]

lemma exp_neg_ge (x : ℝ) : 1 - x ≤ exp (-x) := by
  linarith [add_one_le_exp (-x)]

lemma exp_neg105_le : exp (-(105 : ℝ)) ≤ 1 / (2 : ℝ) ^ 150 := by
  have h2 : (2 : ℝ) ≤ exp (7 / 10 : ℝ) := by
    have h := Real.sum_le_exp_of_nonneg (by norm_num : (0 : ℝ) ≤ 7 / 10) 6
    norm_num [sum_range_succ, Nat.factorial] at h
    linarith
  have hpow := pow_le_pow_left₀ (by norm_num) h2 150
  rw [← exp_nat_mul] at hpow
  have h105 : (2 : ℝ) ^ 150 ≤ exp 105 := hpow.trans (exp_le_exp.mpr (by norm_num))
  rw [exp_neg, one_div]
  exact (inv_le_inv₀ (exp_pos 105) (by positivity)).mpr h105

lemma exp_neg150_le : exp (-(150 : ℝ)) ≤ 1 / (2 : ℝ) ^ 150 :=
  (exp_le_exp.mpr (by norm_num : -(150 : ℝ) ≤ -105)).trans exp_neg105_le

/-! ### Poisson mode lower bound via `Complex.exp_bound'` -/

lemma term_le_mode (m k : ℕ) :
    (m : ℝ) ^ k / (k.factorial : ℝ) ≤ (m : ℝ) ^ m / (m.factorial : ℝ) := by
  rcases le_or_gt k m with hle | hgt
  · obtain ⟨d, hd⟩ := Nat.exists_eq_add_of_le hle
    have hgen : ∀ d k : ℕ, k + d ≤ m →
        (m : ℝ) ^ k / (k.factorial : ℝ) ≤ (m : ℝ) ^ (k + d) / ((k + d).factorial : ℝ) := by
      intro d
      induction d with
      | zero => intro k _; simp
      | succ d ih =>
        intro k hk
        have h1 : (m : ℝ) ^ k / (k.factorial : ℝ) ≤
            (m : ℝ) ^ (k + 1) / ((k + 1).factorial : ℝ) := by
          rw [pow_succ, Nat.factorial_succ, Nat.cast_mul, div_le_div_iff₀ (by positivity) (by positivity)]
          have hkm : (k + 1 : ℝ) ≤ (m : ℝ) := by exact_mod_cast (by omega : k + 1 ≤ m)
          have hfac : (0 : ℝ) ≤ (k.factorial : ℝ) := by positivity
          have hpow : (0 : ℝ) ≤ (m : ℝ) ^ k := by positivity
          push_cast
          nlinarith [mul_nonneg hpow hfac]
        have h2 := ih (k + 1) (by omega)
        have heq : k + 1 + d = k + (d + 1) := by omega
        rw [heq] at h2
        exact h1.trans h2
    have h := hgen d k (by omega)
    rwa [← hd] at h
  · have hle : m ≤ k := le_of_lt hgt
    obtain ⟨d, rfl⟩ := Nat.exists_eq_add_of_le hle
    clear hgt hle
    induction d with
    | zero => simp
    | succ d ih =>
      have hstep : (m : ℝ) ^ (m + d + 1) / ((m + d + 1).factorial : ℝ) ≤
          (m : ℝ) ^ (m + d) / ((m + d).factorial : ℝ) := by
        rw [pow_succ, Nat.factorial_succ, Nat.cast_mul, div_le_div_iff₀ (by positivity) (by positivity)]
        have hmk : (m : ℝ) ≤ ((m + d + 1 : ℕ) : ℝ) := by exact_mod_cast (by omega : m ≤ m + d + 1)
        have hfac : (0 : ℝ) ≤ ((m + d).factorial : ℝ) := by positivity
        have hpow : (0 : ℝ) ≤ (m : ℝ) ^ (m + d) := by positivity
        nlinarith [mul_nonneg hpow hfac]
      exact hstep.trans ih

lemma poisson_mode_bound (m : ℕ) :
    exp (m : ℝ) * (m.factorial : ℝ) ≤ (2 * (m : ℝ) + 2) * (m : ℝ) ^ m := by
  have hx : ‖((m : ℝ) : ℂ)‖ / ((2 * m).succ : ℝ) ≤ 1 / 2 := by
    rw [Complex.norm_real, Real.norm_of_nonneg (Nat.cast_nonneg m), div_le_div_iff₀ (by positivity) (by norm_num)]
    push_cast
    linarith
  have hcb := Complex.exp_bound' (x := ((m : ℝ) : ℂ)) (n := 2 * m) hx
  rw [Complex.norm_real, Real.norm_of_nonneg (Nat.cast_nonneg m)] at hcb
  have hreal : Complex.exp ((m : ℝ) : ℂ) - ∑ k ∈ range (2 * m), ((m : ℝ) : ℂ) ^ k / (k.factorial : ℂ) =
      ((Real.exp (m : ℝ) - ∑ k ∈ range (2 * m), (m : ℝ) ^ k / (k.factorial : ℝ) : ℝ) : ℂ) := by
    rw [Complex.ofReal_sub, Complex.ofReal_exp, Complex.ofReal_sum]
    congr 1
    apply sum_congr rfl
    intro k _
    push_cast
    rfl
  rw [hreal, Complex.norm_real, Real.norm_eq_abs] at hcb
  have hdiff : Real.exp (m : ℝ) - ∑ k ∈ range (2 * m), (m : ℝ) ^ k / (k.factorial : ℝ) ≤
      (m : ℝ) ^ (2 * m) / ((2 * m).factorial : ℝ) * 2 :=
    (le_abs_self _).trans hcb
  have hsum : ∑ k ∈ range (2 * m), (m : ℝ) ^ k / (k.factorial : ℝ) ≤
      (2 * (m : ℝ)) * ((m : ℝ) ^ m / (m.factorial : ℝ)) := by
    calc ∑ k ∈ range (2 * m), (m : ℝ) ^ k / (k.factorial : ℝ)
        ≤ ∑ _k ∈ range (2 * m), ((m : ℝ) ^ m / (m.factorial : ℝ)) :=
          sum_le_sum fun k _ => term_le_mode m k
      _ = (2 * (m : ℝ)) * ((m : ℝ) ^ m / (m.factorial : ℝ)) := by
          rw [sum_const, card_range, nsmul_eq_mul, Nat.cast_mul, Nat.cast_ofNat]
  have htail : (m : ℝ) ^ (2 * m) / ((2 * m).factorial : ℝ) * 2 ≤
      ((m : ℝ) ^ m / (m.factorial : ℝ)) * 2 :=
    mul_le_mul_of_nonneg_right (term_le_mode m (2 * m)) (by norm_num)
  have hexp : Real.exp (m : ℝ) ≤ (2 * (m : ℝ) + 2) * ((m : ℝ) ^ m / (m.factorial : ℝ)) := by
    linarith
  have hfac_pos : (0 : ℝ) < (m.factorial : ℝ) := by positivity
  have hmul := mul_le_mul_of_nonneg_right hexp hfac_pos.le
  rwa [mul_div_assoc', div_mul_cancel₀ _ hfac_pos.ne'] at hmul

/-! ### Poissonization of product functions over abstract `(m, M)` -/

private lemma load_other_card_gen {m M : ℕ} (i : Fin M) (j : ℕ) (s : Finset (Fin m))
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

lemma prod_load_split_gen {m M : ℕ} (i : Fin (M + 1)) (j : ℕ)
    (s : Finset (Fin m)) (hs : s.card = j)
    (b : {b : Fin m → Fin (M + 1) // fiber b i = s}) (g : ℕ → ℝ) :
    (∏ k : Fin (M + 1), g (load b.1 k)) =
      g j * ∏ k : Fin M, g (load (assignEquivGen i j s hs b) k) := by
  rw [← mul_prod_erase _ _ (mem_univ i)]
  congr 1
  · unfold load; rw [b.2, hs]
  · refine Finset.prod_bij (fun k hk => eBinGen i ⟨k, (mem_erase.mp hk).1⟩) ?_ ?_ ?_ ?_
    · intro k _; exact mem_univ _
    · intro k₁ _ k₂ _ hEq
      exact congrArg Subtype.val ((eBinGen i).injective hEq)
    · intro x _
      refine ⟨((eBinGen i).symm x).1, mem_erase.mpr ⟨((eBinGen i).symm x).2, mem_univ _⟩, by simp⟩
    · intro k hk
      congr 1
      exact load_other_card_gen i j s hs b ⟨k, (mem_erase.mp hk).1⟩

lemma sum_prod_load_le (M : ℕ) :
    ∀ (m : ℕ) (g : ℕ → ℝ), (∀ n, 0 ≤ g n) → ∀ lam : ℝ, 0 ≤ lam →
      (lam ^ m / (m.factorial : ℝ)) * ∑ b : Fin m → Fin M, ∏ k : Fin M, g (load b k) ≤
        (∑ n ∈ range (m + 1), lam ^ n / (n.factorial : ℝ) * g n) ^ M := by
  induction M with
  | zero =>
    intro m g _ lam _
    rw [pow_zero]
    cases m with
    | zero =>
      simp [sum_const]
    | succ m =>
      have hempty : IsEmpty (Fin (m + 1) → Fin 0) :=
        ⟨fun f => Fin.elim0 (f ⟨0, Nat.zero_lt_succ m⟩)⟩
      simp [univ_eq_empty]
  | succ M ih =>
    intro m g hg lam hlam
    let lastBin : Fin (M + 1) := Fin.last M
    have hsplit : (∑ b : Fin m → Fin (M + 1), ∏ k : Fin (M + 1), g (load b k)) =
        ∑ j ∈ range (m + 1),
          ∑ b : Fin m → Fin (M + 1) with load b lastBin = j, ∏ k : Fin (M + 1), g (load b k) := by
      rw [← sum_biUnion]
      · congr 1
        ext b
        simp only [mem_univ, mem_biUnion, mem_range, mem_filter, true_and, true_iff]
        refine ⟨load b lastBin, Nat.lt_succ_of_le ?_, rfl⟩
        calc load b lastBin = (fiber b lastBin).card := rfl
          _ ≤ (univ : Finset (Fin m)).card := card_le_univ _
          _ = m := by simp
      · intro j₁ _ j₂ _ hne
        change Disjoint _ _
        rw [Finset.disjoint_left]
        intro b hb1 hb2
        rw [mem_filter] at hb1 hb2
        exact hne (hb1.2.symm.trans hb2.2)
    have hterm : ∀ j ∈ range (m + 1),
        (∑ b : Fin m → Fin (M + 1) with load b lastBin = j, ∏ k : Fin (M + 1), g (load b k)) =
          (m.choose j : ℝ) * g j * ∑ b' : Fin (m - j) → Fin M, ∏ k : Fin M, g (load b' k) := by
      intro j _
      have hbi : (powersetCard j (univ : Finset (Fin m))).biUnion
          (fun s => univ.filter fun b : Fin m → Fin (M + 1) => fiber b lastBin = s) =
          univ.filter fun b : Fin m → Fin (M + 1) => load b lastBin = j := by
        ext b
        simp only [mem_biUnion, mem_powersetCard, subset_univ, true_and, mem_filter, mem_univ]
        constructor
        · rintro ⟨s, hs, rfl⟩; exact hs
        · intro h; exact ⟨fiber b lastBin, h, rfl⟩
      rw [← hbi, sum_biUnion]
      · have hfib : ∀ s ∈ powersetCard j (univ : Finset (Fin m)),
            (∑ b : Fin m → Fin (M + 1) with fiber b lastBin = s, ∏ k : Fin (M + 1), g (load b k)) =
              g j * ∑ b' : Fin (m - j) → Fin M, ∏ k : Fin M, g (load b' k) := by
          intro s hs
          have hscard : s.card = j := (mem_powersetCard.mp hs).2
          have hsub : (∑ b : Fin m → Fin (M + 1) with fiber b lastBin = s,
                ∏ k : Fin (M + 1), g (load b k)) =
              ∑ b : {b : Fin m → Fin (M + 1) // fiber b lastBin = s},
                ∏ k : Fin (M + 1), g (load b.1 k) :=
            Finset.sum_subtype (p := fun b : Fin m → Fin (M + 1) => fiber b lastBin = s)
              (univ.filter fun b => fiber b lastBin = s)
              (fun b => by simp) (fun b => ∏ k : Fin (M + 1), g (load b k))
          rw [hsub]
          have hrew : (∑ b : {b : Fin m → Fin (M + 1) // fiber b lastBin = s},
              ∏ k : Fin (M + 1), g (load b.1 k)) =
              ∑ b : {b : Fin m → Fin (M + 1) // fiber b lastBin = s},
                g j * ∏ k : Fin M, g (load (assignEquivGen lastBin j s hscard b) k) := by
            apply sum_congr rfl
            intro b _
            exact prod_load_split_gen lastBin j s hscard b g
          rw [hrew, ← mul_sum]
          congr 1
          exact Fintype.sum_equiv (assignEquivGen lastBin j s hscard) _ _ (fun _ => rfl)
        rw [sum_congr rfl hfib, sum_const, card_powersetCard, card_univ, Fintype.card_fin,
          nsmul_eq_mul, mul_assoc]
      · intro s₁ _ s₂ _ hne
        change Disjoint _ _
        rw [Finset.disjoint_left]
        intro b hb1 hb2
        rw [mem_filter] at hb1 hb2
        exact hne (hb1.2.symm.trans hb2.2)
    rw [hsplit, sum_congr rfl hterm, mul_sum]
    have hcoeff : ∀ j ∈ range (m + 1),
        (lam ^ m / (m.factorial : ℝ)) * ((m.choose j : ℝ) * g j *
          ∑ b' : Fin (m - j) → Fin M, ∏ k : Fin M, g (load b' k)) =
          (lam ^ j / (j.factorial : ℝ) * g j) *
            ((lam ^ (m - j) / ((m - j).factorial : ℝ)) *
              ∑ b' : Fin (m - j) → Fin M, ∏ k : Fin M, g (load b' k)) := by
      intro j hj
      have hjle : j ≤ m := Nat.lt_succ_iff.mp (mem_range.mp hj)
      have hch : (m.choose j : ℝ) * (j.factorial : ℝ) * ((m - j).factorial : ℝ) = (m.factorial : ℝ) := by
        exact_mod_cast Nat.choose_mul_factorial_mul_factorial hjle
      have hpow : lam ^ m = lam ^ j * lam ^ (m - j) := by
        rw [← pow_add, Nat.add_sub_of_le hjle]
      rw [hpow]
      have hm_ne : (m.factorial : ℝ) ≠ 0 := by positivity
      have hj_ne : (j.factorial : ℝ) ≠ 0 := by positivity
      have hmj_ne : ((m - j).factorial : ℝ) ≠ 0 := by positivity
      field_simp [hm_ne, hj_ne, hmj_ne]
      linear_combination hch * (lam ^ j * lam ^ (m - j) * g j *
        ∑ b' : Fin (m - j) → Fin M, ∏ k : Fin M, g (load b' k))
    rw [sum_congr rfl hcoeff]
    have hle_each : ∀ j ∈ range (m + 1),
        (lam ^ j / (j.factorial : ℝ) * g j) *
          ((lam ^ (m - j) / ((m - j).factorial : ℝ)) *
            ∑ b' : Fin (m - j) → Fin M, ∏ k : Fin M, g (load b' k)) ≤
        (lam ^ j / (j.factorial : ℝ) * g j) *
          (∑ n ∈ range (m + 1), lam ^ n / (n.factorial : ℝ) * g n) ^ M := by
      intro j hj
      have hnonneg : 0 ≤ lam ^ j / (j.factorial : ℝ) * g j :=
        mul_nonneg (div_nonneg (pow_nonneg hlam j) (by positivity)) (hg j)
      refine mul_le_mul_of_nonneg_left ?_ hnonneg
      refine (ih (m - j) g hg lam hlam).trans ?_
      refine pow_le_pow_left₀ (sum_nonneg fun n _ => mul_nonneg (div_nonneg (pow_nonneg hlam n) (by positivity)) (hg n)) ?_ M
      exact sum_le_sum_of_subset_of_nonneg (range_mono (by omega))
        (fun n _ _ => mul_nonneg (div_nonneg (pow_nonneg hlam n) (by positivity)) (hg n))
    refine (sum_le_sum hle_each).trans ?_
    rw [← sum_mul, pow_succ']

theorem poissonize_prod {m M : ℕ} (hm : 1 ≤ m) (hM : 1 ≤ M) (g : ℕ → ℝ) (hg : ∀ n, 0 ≤ g n) :
    (𝔼 b : Fin m → Fin M, ∏ k : Fin M, g (load b k)) ≤
      (2 * (m : ℝ) + 2) *
        (exp (-((m : ℝ) / (M : ℝ))) *
          ∑ n ∈ range (m + 1), ((m : ℝ) / (M : ℝ)) ^ n / (n.factorial : ℝ) * g n) ^ M := by
  have hm_pos : (0 : ℝ) < (m : ℝ) := by exact_mod_cast hm
  have hM_pos : (0 : ℝ) < (M : ℝ) := by exact_mod_cast hM
  set lam : ℝ := (m : ℝ) / (M : ℝ)
  have hlam : 0 ≤ lam := div_nonneg hm_pos.le hM_pos.le
  have hsum := sum_prod_load_le M m g hg lam hlam
  rw [Fintype.expect_eq_sum_div_card, Fintype.card_fun, Fintype.card_fin, Fintype.card_fin, Nat.cast_pow]
  have hlam_pow : lam ^ m * (M : ℝ) ^ m = (m : ℝ) ^ m := by
    rw [← mul_pow]
    simp [lam, div_mul_cancel₀ _ hM_pos.ne']
  have hS_nonneg : 0 ≤ ∑ b : Fin m → Fin M, ∏ k : Fin M, g (load b k) :=
    sum_nonneg fun _ _ => prod_nonneg fun _ _ => hg _
  have hmode := poisson_mode_bound m
  have hexp_M : exp (-lam) ^ M = exp (-(m : ℝ)) := by
    rw [← exp_nat_mul]
    congr 1
    simp only [lam]
    field_simp [hM_pos.ne']
  rw [mul_pow, hexp_M]
  have hfactor : (∑ b : Fin m → Fin M, ∏ k : Fin M, g (load b k)) / (M : ℝ) ^ m ≤
      (m.factorial : ℝ) / (m : ℝ) ^ m * (∑ n ∈ range (m + 1), lam ^ n / (n.factorial : ℝ) * g n) ^ M := by
    have hfac_pos : (0 : ℝ) < (m.factorial : ℝ) := by positivity
    have hmpow_pos : (0 : ℝ) < (m : ℝ) ^ m := pow_pos hm_pos m
    have hMpow_pos : (0 : ℝ) < (M : ℝ) ^ m := pow_pos hM_pos m
    have hlam_pos : (0 : ℝ) < lam ^ m := pow_pos (div_pos hm_pos hM_pos) m
    have h1 := mul_le_mul_of_nonneg_left hsum (div_nonneg hfac_pos.le hmpow_pos.le)
    have hlhs : (m.factorial : ℝ) / (m : ℝ) ^ m * ((lam ^ m / (m.factorial : ℝ)) *
        ∑ b : Fin m → Fin M, ∏ k : Fin M, g (load b k)) =
        (∑ b : Fin m → Fin M, ∏ k : Fin M, g (load b k)) / (M : ℝ) ^ m := by
      have hdiv : lam ^ m / (m : ℝ) ^ m = 1 / (M : ℝ) ^ m := by
        rw [div_eq_div_iff hmpow_pos.ne' hMpow_pos.ne', one_mul, hlam_pow]
      calc (m.factorial : ℝ) / (m : ℝ) ^ m * ((lam ^ m / (m.factorial : ℝ)) *
            ∑ b : Fin m → Fin M, ∏ k : Fin M, g (load b k))
          = (lam ^ m / (m : ℝ) ^ m) * ∑ b : Fin m → Fin M, ∏ k : Fin M, g (load b k) := by
            field_simp [hfac_pos.ne', hmpow_pos.ne']
        _ = (1 / (M : ℝ) ^ m) * ∑ b : Fin m → Fin M, ∏ k : Fin M, g (load b k) := by rw [hdiv]
        _ = (∑ b : Fin m → Fin M, ∏ k : Fin M, g (load b k)) / (M : ℝ) ^ m := by ring
    rwa [hlhs] at h1
  refine hfactor.trans ?_
  have hRHS_nn : 0 ≤ (∑ n ∈ range (m + 1), lam ^ n / (n.factorial : ℝ) * g n) ^ M :=
    pow_nonneg (sum_nonneg fun n _ => mul_nonneg (div_nonneg (pow_nonneg hlam n) (by positivity)) (hg n)) M
  have hcmp : (m.factorial : ℝ) / (m : ℝ) ^ m ≤ (2 * (m : ℝ) + 2) * exp (-(m : ℝ)) := by
    rw [exp_neg, div_le_iff₀ (pow_pos hm_pos m)]
    have hmul := mul_le_mul_of_nonneg_right hmode (exp_pos (m : ℝ)).le
    have hinv : exp (m : ℝ) * (exp (m : ℝ))⁻¹ = 1 := mul_inv_cancel₀ (exp_pos (m : ℝ)).ne'
    have h2 := mul_le_mul_of_nonneg_left hmode (inv_nonneg.mpr (exp_pos (m : ℝ)).le)
    calc (m.factorial : ℝ)
        = (exp (m : ℝ))⁻¹ * (exp (m : ℝ) * (m.factorial : ℝ)) := by
          rw [← mul_assoc, inv_mul_cancel₀ (exp_pos (m : ℝ)).ne', one_mul]
      _ ≤ (exp (m : ℝ))⁻¹ * ((2 * (m : ℝ) + 2) * (m : ℝ) ^ m) := h2
      _ = (2 * (m : ℝ) + 2) * (exp (m : ℝ))⁻¹ * (m : ℝ) ^ m := by ring
  calc (m.factorial : ℝ) / (m : ℝ) ^ m * (∑ n ∈ range (m + 1), lam ^ n / (n.factorial : ℝ) * g n) ^ M
      ≤ ((2 * (m : ℝ) + 2) * exp (-(m : ℝ))) *
          (∑ n ∈ range (m + 1), lam ^ n / (n.factorial : ℝ) * g n) ^ M :=
        mul_le_mul_of_nonneg_right hcmp hRHS_nn
    _ = (2 * (m : ℝ) + 2) * (exp (-(m : ℝ)) *
          (∑ n ∈ range (m + 1), lam ^ n / (n.factorial : ℝ) * g n) ^ M) := by ring

/-! ### Independent-fiber leaf factorization -/

/-- Exact no-repeat probability across 10 coordinates at load n -/
def noRepProb (n : ℕ) : ℝ := (∏ k ∈ range n, (1 - (k : ℝ) / T)) ^ 10

lemma noRepProb_eq_expect (n : ℕ) (hn : n ≤ T) :
    (𝔼 w : Fin 10 → Fin n → Fin T, if noRepeat w then (1 : ℝ) else 0) = noRepProb n :=
  noRepeat_prob n hn

lemma noRepProb_ge_gWeight (n : ℕ) (hn : n ≤ T) : gWeight n ≤ noRepProb n := by
  rw [← noRepProb_eq_expect n hn]
  exact noRepeat_prob_ge n hn

/-- No repeated leaf values in bin k under assignment b and leaves w -/
def noRepBin {m M : ℕ} (b : Fin m → Fin M) (k : Fin M) (w : Fin 10 → Fin m → Fin T) : Prop :=
  ∀ r : Fin 10, distinct b k (w r) = load b k

instance {m M : ℕ} (b : Fin m → Fin M) (k : Fin M) (w : Fin 10 → Fin m → Fin T) :
    Decidable (noRepBin b k w) :=
  inferInstanceAs (Decidable (∀ r : Fin 10, distinct b k (w r) = load b k))

noncomputable def fiberEquiv {m M : ℕ} (b : Fin m → Fin M) (k : Fin M) :
    Fin (load b k) ≃ {x : Fin m // x ∈ fiber b k} :=
  (Fintype.equivFinOfCardEq (by rw [Fintype.card_coe]; rfl)).symm

noncomputable def sigmaFiberEquiv {m M : ℕ} (b : Fin m → Fin M) :
    (Σ k : Fin M, Fin (load b k)) ≃ Fin m where
  toFun p := (fiberEquiv b p.1 p.2).1
  invFun x := ⟨b x, (fiberEquiv b (b x)).symm ⟨x, by simp [fiber]⟩⟩
  left_inv p := by
    rcases p with ⟨k, idx⟩
    have hmem : (fiberEquiv b k idx).1 ∈ fiber b k := (fiberEquiv b k idx).2
    have hbk : b (fiberEquiv b k idx).1 = k := (mem_filter.mp hmem).2
    refine Sigma.ext hbk ?_
    dsimp only
    generalize_proofs hmem'
    have heq : ∀ (k' : Fin M) (hk' : k' = k) (hm : (fiberEquiv b k idx).1 ∈ fiber b k'),
        HEq ((fiberEquiv b k').symm ⟨(fiberEquiv b k idx).1, hm⟩) idx := by
      rintro _ rfl hm
      simp
    exact heq _ hbk hmem'
  right_inv x := by simp

noncomputable def leavesFiberEquiv {m M : ℕ} (b : Fin m → Fin M) :
    (Fin 10 → Fin m → Fin T) ≃ (∀ k : Fin M, Fin 10 → Fin (load b k) → Fin T) where
  toFun w k r idx := w r (sigmaFiberEquiv b ⟨k, idx⟩)
  invFun u r x := u (sigmaFiberEquiv b |>.symm x).1 r (sigmaFiberEquiv b |>.symm x).2
  left_inv w := by
    funext r x
    simp
  right_inv u := by
    funext k r idx
    dsimp only
    rw [Equiv.symm_apply_apply]

lemma image_fiber_eq {m M : ℕ} (b : Fin m → Fin M) (k : Fin M)
    (w : Fin 10 → Fin m → Fin T) (r : Fin 10) :
    (fiber b k).image (w r) = univ.image (leavesFiberEquiv b w k r) := by
  ext t
  simp only [mem_image, mem_univ, true_and, leavesFiberEquiv, Equiv.coe_fn_mk, sigmaFiberEquiv]
  constructor
  · rintro ⟨x, hx, rfl⟩
    refine ⟨(fiberEquiv b k).symm ⟨x, hx⟩, ?_⟩
    simp
  · rintro ⟨idx, rfl⟩
    exact ⟨(fiberEquiv b k idx).1, (fiberEquiv b k idx).2, rfl⟩

lemma noRepBin_iff_noRepeat {m M : ℕ} (b : Fin m → Fin M) (k : Fin M)
    (w : Fin 10 → Fin m → Fin T) :
    noRepBin b k w ↔ noRepeat (leavesFiberEquiv b w k) := by
  unfold noRepBin noRepeat noRepeat1 distinct
  constructor <;> intro h r
  · rw [← image_fiber_eq b k w r]; exact h r
  · rw [image_fiber_eq b k w r]; exact h r

theorem leaves_noRep_prod {m M : ℕ} (b : Fin m → Fin M) (f0 f1 : ℕ → ℝ)
    (hb : ∀ k : Fin M, load b k ≤ T) :
    (𝔼 w : Fin 10 → Fin m → Fin T,
      ∏ k : Fin M, if noRepBin b k w then f1 (load b k) else f0 (load b k)) =
    ∏ k : Fin M,
      (noRepProb (load b k) * f1 (load b k) + (1 - noRepProb (load b k)) * f0 (load b k)) := by
  have heq : (𝔼 w : Fin 10 → Fin m → Fin T,
      ∏ k : Fin M, if noRepBin b k w then f1 (load b k) else f0 (load b k)) =
      𝔼 u : (∀ k : Fin M, Fin 10 → Fin (load b k) → Fin T),
        ∏ k : Fin M, if noRepeat (u k) then f1 (load b k) else f0 (load b k) := by
    refine Fintype.expect_equiv (leavesFiberEquiv b) _ _ fun w => ?_
    apply prod_congr rfl
    intro k _
    simp only [noRepBin_iff_noRepeat b k w]
  rw [heq, prod_mean_dep (fun k (u : Fin 10 → Fin (load b k) → Fin T) =>
    if noRepeat u then f1 (load b k) else f0 (load b k))]
  apply prod_congr rfl
  intro k _
  have hpt (u : Fin 10 → Fin (load b k) → Fin T) :
      (if noRepeat u then f1 (load b k) else f0 (load b k)) =
        (if noRepeat u then (1 : ℝ) else 0) * (f1 (load b k) - f0 (load b k)) + f0 (load b k) := by
    split <;> ring
  have hlin : (𝔼 u : Fin 10 → Fin (load b k) → Fin T,
        if noRepeat u then f1 (load b k) else f0 (load b k)) =
      (𝔼 u : Fin 10 → Fin (load b k) → Fin T, if noRepeat u then (1 : ℝ) else 0) *
        (f1 (load b k) - f0 (load b k)) + f0 (load b k) := by
    simp_rw [hpt]
    have hcard_pos : (0 : ℝ) < (Fintype.card (Fin 10 → Fin (load b k) → Fin T) : ℝ) := by
      have : Nonempty (Fin T) := ⟨⟨0, by norm_num [T_def]⟩⟩
      exact Nat.cast_pos.mpr Fintype.card_pos
    simp only [Fintype.expect_eq_sum_div_card, Finset.sum_add_distrib, ← Finset.sum_mul,
      Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
    field_simp [hcard_pos.ne']
  rw [hlin, noRepProb_eq_expect (load b k) (hb k)]
  ring

/-! ### Pointwise comparisons for `otherX`, `otherY`, `otherZ` -/

lemma mean_le_min (n : ℕ) : mean n ≤ (min n T : ℝ) := by
  unfold mean
  refine le_min ?_ ?_
  · have hb := bernoulli_sub (1 / (T : ℝ)) (by positivity) (by norm_num [T_def]) n
    have hT : (0 : ℝ) < T := T_pos
    have h1 : (n : ℝ) * (1 / (T : ℝ)) = (n : ℝ) / T := by ring
    have h2 : 1 - (1 - 1 / (T : ℝ)) ^ n ≤ (n : ℝ) / T := by linarith
    calc (T : ℝ) * (1 - (1 - 1 / (T : ℝ)) ^ n) ≤ (T : ℝ) * ((n : ℝ) / T) :=
          mul_le_mul_of_nonneg_left h2 hT.le
      _ = (n : ℝ) := by field_simp [hT.ne']
  · have hpow : (0 : ℝ) ≤ (1 - 1 / (T : ℝ)) ^ n := pow_nonneg (by norm_num [T_def]) n
    have hT : (0 : ℝ) ≤ T := T_pos.le
    nlinarith

lemma otherX_le_otherZ {m M : ℕ} (b : Fin m → Fin M) (w : Fin 10 → Fin m → Fin T) :
    otherX b w ≤ otherZ b := by
  unfold otherX otherZ
  apply div_le_div_of_nonneg_right _ D_pos.le
  apply sum_le_sum
  intro k _
  have h1 : (∏ r : Fin 10, (distinct b k (w r) : ℝ)) ≤ ∏ _r : Fin 10, (min (load b k) T : ℝ) :=
    prod_le_prod_nn (fun r _ => Nat.cast_nonneg _)
      (fun r _ => by exact_mod_cast distinct_le_min b k (w r))
  simpa only [prod_const, card_univ, Fintype.card_fin] using h1

lemma otherY_le_otherZ {m M : ℕ} (b : Fin m → Fin M) :
    otherY b ≤ otherZ b := by
  unfold otherY otherZ
  apply div_le_div_of_nonneg_right _ D_pos.le
  apply sum_le_sum
  intro k _
  exact pow_le_pow_left₀ (mean_nonneg _) (mean_le_min (load b k)) 10

lemma otherZ_eq_sum_v {m M : ℕ} (b : Fin m → Fin M) (hb : ∀ k : Fin M, load b k ≤ 10) :
    otherZ b = ∑ k : Fin M, v (load b k) := by
  unfold otherZ v
  rw [div_eq_mul_inv, sum_mul]
  apply sum_congr rfl
  intro k _
  rw [div_eq_mul_inv]
  congr 2
  have hle : load b k ≤ T := (hb k).trans (by norm_num [T_def])
  exact_mod_cast min_eq_left hle

lemma otherX_ge_noRep {m M : ℕ} (b : Fin m → Fin M) (w : Fin 10 → Fin m → Fin T) :
    (∑ k : Fin M, if noRepBin b k w then v (load b k) else 0) ≤ otherX b w := by
  unfold otherX v
  rw [div_eq_mul_inv, sum_mul]
  apply sum_le_sum
  intro k _
  rw [div_eq_mul_inv]
  by_cases h : noRepBin b k w
  · rw [ite_eq_left h]
    have hprod : (∏ r : Fin 10, (distinct b k (w r) : ℝ)) = (load b k : ℝ) ^ 10 := by
      have h1 : ∀ r : Fin 10, (distinct b k (w r) : ℝ) = (load b k : ℝ) :=
        fun r => by exact_mod_cast h r
      simp_rw [h1, prod_const, card_univ, Fintype.card_fin]
    rw [hprod]
  · rw [ite_eq_right h]
    exact mul_nonneg (prod_nonneg fun _ _ => Nat.cast_nonneg _) (inv_nonneg.mpr D_pos.le)

lemma otherY_ge_gWeight {m M : ℕ} (b : Fin m → Fin M) (hb : ∀ k : Fin M, load b k ≤ T) :
    (∑ k : Fin M, gWeight (load b k) * v (load b k)) ≤ otherY b := by
  unfold otherY
  rw [div_eq_mul_inv, sum_mul]
  apply sum_le_sum
  intro k _
  have h := binY_ge_gWeight_v (load b k) (hb k)
  unfold binY at h
  rwa [div_eq_mul_inv] at h

/-! ### Concentration bounds for the remaining bins -/

/-- Exponential tilting parameter t = 100000 -/
def tPois : ℝ := 100000

/-- Upper majorant on exp(tPois * v n) - 1 for n ≤ 10 -/
def uPoisUp (n : ℕ) : ℝ :=
  if n = 0 then 0
  else if n ≤ 8 then tPois * v n + (tPois * v n) ^ 2
  else if n = 9 then (3 : ℝ) ^ 3
  else (3 : ℝ) ^ 8

lemma uPoisUp_nn (n : ℕ) : 0 ≤ uPoisUp n := by
  unfold uPoisUp
  split_ifs
  · exact le_rfl
  · exact add_nonneg (mul_nonneg (by norm_num [tPois]) (v_nonneg n)) (sq_nonneg _)
  · positivity
  · positivity

lemma exp_tPois_v_le (n : ℕ) (hn : n ≤ 10) :
    exp (tPois * v n) ≤ 1 + uPoisUp n := by
  unfold uPoisUp
  split_ifs with h0 h8 h9
  · subst h0; simp [v]
  · have hnn : 0 ≤ tPois * v n := mul_nonneg (by norm_num [tPois]) (v_nonneg n)
    have hle1 : tPois * v n ≤ 1 := by
      calc tPois * v n ≤ tPois * v 8 := mul_le_mul_of_nonneg_left (v_mono h8) (by norm_num [tPois])
        _ ≤ 1 := by norm_num [tPois, v, D]
    exact exp_small _ hnn hle1
  · subst h9
    refine (exp_large _ 3 (by norm_num [tPois, v, D])).trans (le_add_of_nonneg_left zero_le_one)
  · have h10 : n = 10 := by omega
    subst h10
    refine (exp_large _ 8 (by norm_num [tPois, v, D])).trans (le_add_of_nonneg_left zero_le_one)

/-- Lower minorant on 1 - exp(-tPois * v n) * gWeight n for n ≤ 8 -/
def uPoisLo (n : ℕ) : ℝ :=
  if 1 ≤ n ∧ n ≤ 8 then gWeight n * (tPois * v n - (tPois * v n) ^ 2) else 0

lemma gWeight_pos_le10 (n : ℕ) (hn : n ≤ 10) : 0 ≤ gWeight n := by
  unfold gWeight
  have hch : n.choose 2 ≤ (10 : ℕ).choose 2 := Nat.choose_le_choose 2 hn
  have hch' : (n.choose 2 : ℝ) ≤ ((10 : ℕ).choose 2 : ℝ) := by exact_mod_cast hch
  have h10 : ((10 : ℕ).choose 2 : ℝ) = 45 := by norm_num [Nat.choose]
  rw [h10] at hch'
  have hT : (T : ℝ) = 8192 := by norm_num [T_def]
  rw [hT]
  linarith

lemma gWeight_le_one (n : ℕ) : gWeight n ≤ 1 := by
  unfold gWeight
  have h : 0 ≤ 10 * (n.choose 2 : ℝ) / T := div_nonneg (by positivity) T_pos.le
  linarith

lemma uPoisLo_nn (n : ℕ) : 0 ≤ uPoisLo n := by
  unfold uPoisLo
  split_ifs with h
  · have hg := gWeight_pos_le10 n (by omega)
    have hnn : 0 ≤ tPois * v n := mul_nonneg (by norm_num [tPois]) (v_nonneg n)
    have hle1 : tPois * v n ≤ 1 := by
      calc tPois * v n ≤ tPois * v 8 := mul_le_mul_of_nonneg_left (v_mono h.2) (by norm_num [tPois])
        _ ≤ 1 := by norm_num [tPois, v, D]
    exact mul_nonneg hg (by nlinarith)
  · exact le_rfl

set_option maxHeartbeats 1000000 in
/-- Numerical upper-tail Poisson exponent bound -/
lemma poisson_up_num :
    (L : ℝ) * (1 - (312499 : ℝ) / 10000000 + ((312499 : ℝ) / 10000000) ^ 2) *
      ∑ n ∈ range 11, ((1 / 32 : ℝ) ^ n / (n.factorial : ℝ) * uPoisUp n) ≤
      214 / 1000 * tPois - 150 := by
  norm_num [sum_range_succ, uPoisUp, tPois, v, D, L_def, Nat.factorial]

set_option maxHeartbeats 1000000 in
/-- Numerical lower-tail Poisson exponent bound -/
lemma poisson_lo_num :
    210 / 1000 * tPois + 105 ≤
      ((L : ℝ) - 1) * (1 - 1 / 32 : ℝ) *
        ∑ n ∈ range 9, (((312499 : ℝ) / 10000000) ^ n / (n.factorial : ℝ) * uPoisLo n) := by
  norm_num [sum_range_succ, uPoisLo, gWeight, tPois, v, D, L_def, T_def, Nat.factorial, Nat.choose]

/-- Concentration event for the remaining M bins -/
def otherGood {m M : ℕ} (b : Fin m → Fin M) (w : Fin 10 → Fin m → Fin T) : Prop :=
  (210 : ℝ) / 1000 ≤ otherX b w ∧ otherX b w ≤ 214 / 1000 ∧
  (210 : ℝ) / 1000 ≤ otherY b ∧ otherY b ≤ 214 / 1000 ∧
  (210 : ℝ) / 1000 ≤ otherZ b ∧ otherZ b ≤ 214 / 1000

instance {m M : ℕ} (b : Fin m → Fin M) (w : Fin 10 → Fin m → Fin T) :
    Decidable (otherGood b w) := by
  unfold otherGood
  infer_instance

/-- Upper tail bound on `otherZ b > 214/1000` given all loads ≤ 10 -/
lemma otherZ_upper_tail_gen {m M : ℕ} (hm10 : 10 ≤ m) (hM1 : 1 ≤ M)
    (hlam_lo : (312499 : ℝ) / 10000000 ≤ (m : ℝ) / (M : ℝ))
    (hlam_hi : (m : ℝ) / (M : ℝ) ≤ 1 / 32)
    (hM_hi : (M : ℝ) ≤ (L : ℝ)) :
    (𝔼 b : Fin m → Fin M,
      if (∀ k : Fin M, load b k ≤ 10) ∧ (214 : ℝ) / 1000 < otherZ b then (1 : ℝ) else 0) ≤
      (2 * (m : ℝ) + 2) * (1 / (2 : ℝ) ^ 150) := by
  set lam : ℝ := (m : ℝ) / (M : ℝ)
  have hlam0 : 0 ≤ lam := le_trans (by norm_num) hlam_lo
  have hlam1 : lam ≤ 1 := hlam_hi.trans (by norm_num)
  let g : ℕ → ℝ := fun n => if n ≤ 10 then exp (tPois * v n) else 0
  have hg : ∀ n, 0 ≤ g n := fun n => by dsimp only [g]; split_ifs <;> positivity
  have hmarkov : ∀ b : Fin m → Fin M,
      (if (∀ k : Fin M, load b k ≤ 10) ∧ (214 : ℝ) / 1000 < otherZ b then (1 : ℝ) else 0) ≤
        exp (-(214 / 1000 * tPois)) * ∏ k : Fin M, g (load b k) := by
    intro b
    split_ifs with h
    · have hprod : (∏ k : Fin M, g (load b k)) = exp (tPois * otherZ b) := by
        rw [otherZ_eq_sum_v b h.1, mul_sum, exp_sum]
        apply prod_congr rfl
        intro k _
        simp [g, h.1 k]
      rw [hprod, ← exp_add]
      have harg : 0 ≤ -(214 / 1000 * tPois) + tPois * otherZ b := by
        have ht : (0 : ℝ) < tPois := by norm_num [tPois]
        nlinarith [h.2]
      exact one_le_exp harg
    · exact mul_nonneg (exp_pos _).le (prod_nonneg fun _ _ => hg _)
  refine (expect_le_expect fun b _ => hmarkov b).trans ?_
  rw [← mul_expect]
  have hpois := poissonize_prod (by omega : 1 ≤ m) hM1 g hg
  refine (mul_le_mul_of_nonneg_left hpois (exp_pos _).le).trans ?_
  have hsum_le : ∑ n ∈ range (m + 1), lam ^ n / (n.factorial : ℝ) * g n ≤
      exp lam + ∑ n ∈ range 11, lam ^ n / (n.factorial : ℝ) * uPoisUp n := by
    have hpt : ∀ n ∈ range (m + 1),
        lam ^ n / (n.factorial : ℝ) * g n ≤
          lam ^ n / (n.factorial : ℝ) +
            if n ≤ 10 then lam ^ n / (n.factorial : ℝ) * uPoisUp n else 0 := by
      intro n _
      have hc : 0 ≤ lam ^ n / (n.factorial : ℝ) := div_nonneg (pow_nonneg hlam0 n) (by positivity)
      dsimp only [g]
      split_ifs with hn
      · have h1 := exp_tPois_v_le n hn
        nlinarith
      · linarith
    refine (sum_le_sum hpt).trans ?_
    rw [sum_add_distrib]
    refine add_le_add (Real.sum_le_exp_of_nonneg hlam0 (m + 1)) ?_
    have hsub : range 11 ⊆ range (m + 1) := range_mono (by omega)
    rw [← sum_filter]
    have hfilt : (range (m + 1)).filter (fun n => n ≤ 10) = range 11 := by
      ext n; simp only [mem_filter, mem_range]; omega
    rw [hfilt]
  have hbase : exp (-lam) * ∑ n ∈ range (m + 1), lam ^ n / (n.factorial : ℝ) * g n ≤
      exp (exp (-lam) * ∑ n ∈ range 11, lam ^ n / (n.factorial : ℝ) * uPoisUp n) := by
    calc exp (-lam) * ∑ n ∈ range (m + 1), lam ^ n / (n.factorial : ℝ) * g n
        ≤ exp (-lam) * (exp lam + ∑ n ∈ range 11, lam ^ n / (n.factorial : ℝ) * uPoisUp n) :=
          mul_le_mul_of_nonneg_left hsum_le (exp_pos _).le
      _ = 1 + exp (-lam) * ∑ n ∈ range 11, lam ^ n / (n.factorial : ℝ) * uPoisUp n := by
          rw [mul_add, ← exp_add, neg_add_cancel, exp_zero]
      _ ≤ exp (exp (-lam) * ∑ n ∈ range 11, lam ^ n / (n.factorial : ℝ) * uPoisUp n) := by
          linarith [add_one_le_exp (exp (-lam) * ∑ n ∈ range 11, lam ^ n / (n.factorial : ℝ) * uPoisUp n)]
  have hbase_nn : 0 ≤ exp (-lam) * ∑ n ∈ range (m + 1), lam ^ n / (n.factorial : ℝ) * g n :=
    mul_nonneg (exp_pos _).le (sum_nonneg fun n _ => mul_nonneg (div_nonneg (pow_nonneg hlam0 n) (by positivity)) (hg n))
  have hpow := pow_le_pow_left₀ hbase_nn hbase M
  rw [← exp_nat_mul] at hpow
  have hexp_neg_hi : exp (-lam) ≤ 1 - (312499 : ℝ) / 10000000 + ((312499 : ℝ) / 10000000) ^ 2 := by
    refine (exp_neg_le_quad lam hlam0 hlam1).trans ?_
    nlinarith [hlam_lo, hlam_hi]
  have hS_hi : ∑ n ∈ range 11, lam ^ n / (n.factorial : ℝ) * uPoisUp n ≤
      ∑ n ∈ range 11, (1 / 32 : ℝ) ^ n / (n.factorial : ℝ) * uPoisUp n :=
    sum_le_sum fun n _ =>
      mul_le_mul_of_nonneg_right
        (div_le_div_of_nonneg_right (pow_le_pow_left₀ hlam0 hlam_hi n) (by positivity))
        (uPoisUp_nn n)
  have hS_nn : 0 ≤ ∑ n ∈ range 11, lam ^ n / (n.factorial : ℝ) * uPoisUp n :=
    sum_nonneg fun n _ => mul_nonneg (div_nonneg (pow_nonneg hlam0 n) (by positivity)) (uPoisUp_nn n)
  have harg_le : (M : ℝ) * (exp (-lam) * ∑ n ∈ range 11, lam ^ n / (n.factorial : ℝ) * uPoisUp n) ≤
      214 / 1000 * tPois - 150 := by
    calc (M : ℝ) * (exp (-lam) * ∑ n ∈ range 11, lam ^ n / (n.factorial : ℝ) * uPoisUp n)
        ≤ (L : ℝ) * ((1 - (312499 : ℝ) / 10000000 + ((312499 : ℝ) / 10000000) ^ 2) *
            ∑ n ∈ range 11, (1 / 32 : ℝ) ^ n / (n.factorial : ℝ) * uPoisUp n) := by
          refine mul_le_mul hM_hi
            (mul_le_mul hexp_neg_hi hS_hi hS_nn (by norm_num))
            (mul_nonneg (exp_pos _).le hS_nn) L_pos.le
      _ = (L : ℝ) * (1 - (312499 : ℝ) / 10000000 + ((312499 : ℝ) / 10000000) ^ 2) *
            ∑ n ∈ range 11, (1 / 32 : ℝ) ^ n / (n.factorial : ℝ) * uPoisUp n := by ring
      _ ≤ 214 / 1000 * tPois - 150 := poisson_up_num
  calc exp (-(214 / 1000 * tPois)) * ((2 * (m : ℝ) + 2) *
          (exp (-lam) * ∑ n ∈ range (m + 1), lam ^ n / (n.factorial : ℝ) * g n) ^ M)
      ≤ exp (-(214 / 1000 * tPois)) * ((2 * (m : ℝ) + 2) *
          exp ((M : ℝ) * (exp (-lam) * ∑ n ∈ range 11, lam ^ n / (n.factorial : ℝ) * uPoisUp n))) :=
        mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hpow (by positivity)) (exp_pos _).le
    _ = (2 * (m : ℝ) + 2) *
          exp (-(214 / 1000 * tPois) + (M : ℝ) * (exp (-lam) * ∑ n ∈ range 11, lam ^ n / (n.factorial : ℝ) * uPoisUp n)) := by
        rw [mul_left_comm, ← exp_add]
    _ ≤ (2 * (m : ℝ) + 2) * exp (-(150 : ℝ)) :=
        mul_le_mul_of_nonneg_left (exp_le_exp.mpr (by linarith)) (by positivity)
    _ ≤ (2 * (m : ℝ) + 2) * (1 / (2 : ℝ) ^ 150) :=
        mul_le_mul_of_nonneg_left exp_neg150_le (by positivity)

/-- Shared lower-tail Poissonization bound for any nonnegative product `g` satisfying
    `g n ≤ 1 - uPoisLo n` for `n ≤ 10` and `g n = 0` for `n > 10` -/
lemma lower_tail_pois_core {m M : ℕ} (hm10 : 10 ≤ m) (hM1 : 1 ≤ M)
    (hlam_lo : (312499 : ℝ) / 10000000 ≤ (m : ℝ) / (M : ℝ))
    (hlam_hi : (m : ℝ) / (M : ℝ) ≤ 1 / 32)
    (hM_lo : (L : ℝ) - 1 ≤ (M : ℝ))
    (g : ℕ → ℝ) (hg_nn : ∀ n, 0 ≤ g n) (hg_le : ∀ n, g n ≤ 1 - uPoisLo n) :
    exp (210 / 1000 * tPois) * (𝔼 b : Fin m → Fin M, ∏ k : Fin M, g (load b k)) ≤
      (2 * (m : ℝ) + 2) * (1 / (2 : ℝ) ^ 150) := by
  set lam : ℝ := (m : ℝ) / (M : ℝ)
  have hlam0 : 0 ≤ lam := le_trans (by norm_num) hlam_lo
  have hpois := poissonize_prod (by omega : 1 ≤ m) hM1 g hg_nn
  refine (mul_le_mul_of_nonneg_left hpois (exp_pos _).le).trans ?_
  have hsum_le : ∑ n ∈ range (m + 1), lam ^ n / (n.factorial : ℝ) * g n ≤
      exp lam - ∑ n ∈ range 9, lam ^ n / (n.factorial : ℝ) * uPoisLo n := by
    have hpt : ∀ n ∈ range (m + 1),
        lam ^ n / (n.factorial : ℝ) * g n ≤
          lam ^ n / (n.factorial : ℝ) -
            lam ^ n / (n.factorial : ℝ) * uPoisLo n := by
      intro n _
      have hc : 0 ≤ lam ^ n / (n.factorial : ℝ) := div_nonneg (pow_nonneg hlam0 n) (by positivity)
      have h1 := hg_le n
      nlinarith
    refine (sum_le_sum hpt).trans ?_
    rw [sum_sub_distrib]
    refine sub_le_sub (Real.sum_le_exp_of_nonneg hlam0 (m + 1)) ?_
    exact sum_le_sum_of_subset_of_nonneg (range_mono (by omega))
      (fun n _ _ => mul_nonneg (div_nonneg (pow_nonneg hlam0 n) (by positivity)) (uPoisLo_nn n))
  have hbase : exp (-lam) * ∑ n ∈ range (m + 1), lam ^ n / (n.factorial : ℝ) * g n ≤
      exp (-(exp (-lam) * ∑ n ∈ range 9, lam ^ n / (n.factorial : ℝ) * uPoisLo n)) := by
    calc exp (-lam) * ∑ n ∈ range (m + 1), lam ^ n / (n.factorial : ℝ) * g n
        ≤ exp (-lam) * (exp lam - ∑ n ∈ range 9, lam ^ n / (n.factorial : ℝ) * uPoisLo n) :=
          mul_le_mul_of_nonneg_left hsum_le (exp_pos _).le
      _ = 1 - exp (-lam) * ∑ n ∈ range 9, lam ^ n / (n.factorial : ℝ) * uPoisLo n := by
          rw [mul_sub, ← exp_add, neg_add_cancel, exp_zero]
      _ ≤ exp (-(exp (-lam) * ∑ n ∈ range 9, lam ^ n / (n.factorial : ℝ) * uPoisLo n)) := by
          linarith [add_one_le_exp (-(exp (-lam) * ∑ n ∈ range 9, lam ^ n / (n.factorial : ℝ) * uPoisLo n))]
  have hbase_nn : 0 ≤ exp (-lam) * ∑ n ∈ range (m + 1), lam ^ n / (n.factorial : ℝ) * g n :=
    mul_nonneg (exp_pos _).le (sum_nonneg fun n _ => mul_nonneg (div_nonneg (pow_nonneg hlam0 n) (by positivity)) (hg_nn n))
  have hpow := pow_le_pow_left₀ hbase_nn hbase M
  rw [← exp_nat_mul] at hpow
  have hexp_neg_lo : (1 - 1 / 32 : ℝ) ≤ exp (-lam) := by
    linarith [exp_neg_ge lam, hlam_hi]
  have hS_lo : ∑ n ∈ range 9, ((312499 : ℝ) / 10000000) ^ n / (n.factorial : ℝ) * uPoisLo n ≤
      ∑ n ∈ range 9, lam ^ n / (n.factorial : ℝ) * uPoisLo n :=
    sum_le_sum fun n _ =>
      mul_le_mul_of_nonneg_right
        (div_le_div_of_nonneg_right (pow_le_pow_left₀ (by norm_num) hlam_lo n) (by positivity))
        (uPoisLo_nn n)
  have hS_lo_nn : 0 ≤ ∑ n ∈ range 9, ((312499 : ℝ) / 10000000) ^ n / (n.factorial : ℝ) * uPoisLo n :=
    sum_nonneg fun n _ => mul_nonneg (div_nonneg (by positivity) (by positivity)) (uPoisLo_nn n)
  have harg_ge : 210 / 1000 * tPois + 105 ≤
      (M : ℝ) * (exp (-lam) * ∑ n ∈ range 9, lam ^ n / (n.factorial : ℝ) * uPoisLo n) := by
    calc 210 / 1000 * tPois + 105
        ≤ ((L : ℝ) - 1) * (1 - 1 / 32 : ℝ) *
            ∑ n ∈ range 9, ((312499 : ℝ) / 10000000) ^ n / (n.factorial : ℝ) * uPoisLo n :=
          poisson_lo_num
      _ = ((L : ℝ) - 1) * ((1 - 1 / 32 : ℝ) *
            ∑ n ∈ range 9, ((312499 : ℝ) / 10000000) ^ n / (n.factorial : ℝ) * uPoisLo n) := by ring
      _ ≤ (M : ℝ) * (exp (-lam) * ∑ n ∈ range 9, lam ^ n / (n.factorial : ℝ) * uPoisLo n) := by
          refine mul_le_mul hM_lo
            (mul_le_mul hexp_neg_lo hS_lo hS_lo_nn (exp_pos _).le)
            (mul_nonneg (by norm_num) hS_lo_nn) (by positivity)
  calc exp (210 / 1000 * tPois) * ((2 * (m : ℝ) + 2) *
          (exp (-lam) * ∑ n ∈ range (m + 1), lam ^ n / (n.factorial : ℝ) * g n) ^ M)
      ≤ exp (210 / 1000 * tPois) * ((2 * (m : ℝ) + 2) *
          exp ((M : ℝ) * -(exp (-lam) * ∑ n ∈ range 9, lam ^ n / (n.factorial : ℝ) * uPoisLo n))) :=
        mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left hpow (by positivity)) (exp_pos _).le
    _ = (2 * (m : ℝ) + 2) *
          exp (210 / 1000 * tPois - (M : ℝ) * (exp (-lam) * ∑ n ∈ range 9, lam ^ n / (n.factorial : ℝ) * uPoisLo n)) := by
        rw [mul_left_comm, ← exp_add]; congr 2; ring
    _ ≤ (2 * (m : ℝ) + 2) * exp (-(105 : ℝ)) :=
        mul_le_mul_of_nonneg_left (exp_le_exp.mpr (by linarith)) (by positivity)
    _ ≤ (2 * (m : ℝ) + 2) * (1 / (2 : ℝ) ^ 150) :=
        mul_le_mul_of_nonneg_left exp_neg105_le (by positivity)

/-- Lower tail bound on `otherX b w < 210/1000` given all loads ≤ 10 -/
lemma otherX_lower_tail_gen {m M : ℕ} (hm10 : 10 ≤ m) (hM1 : 1 ≤ M)
    (hlam_lo : (312499 : ℝ) / 10000000 ≤ (m : ℝ) / (M : ℝ))
    (hlam_hi : (m : ℝ) / (M : ℝ) ≤ 1 / 32)
    (hM_lo : (L : ℝ) - 1 ≤ (M : ℝ)) :
    (𝔼 b : Fin m → Fin M, 𝔼 w : Fin 10 → Fin m → Fin T,
      if (∀ k : Fin M, load b k ≤ 10) ∧ otherX b w < (210 : ℝ) / 1000 then (1 : ℝ) else 0) ≤
      (2 * (m : ℝ) + 2) * (1 / (2 : ℝ) ^ 150) := by
  let g : ℕ → ℝ := fun n =>
    if n ≤ 10 then noRepProb n * exp (-(tPois * v n)) + (1 - noRepProb n) * 1 else 0
  have hg_nn : ∀ n, 0 ≤ g n := by
    intro n
    dsimp only [g]
    split_ifs with hn
    · have hnr_nn : 0 ≤ noRepProb n := by
        rw [← noRepProb_eq_expect n (hn.trans (by norm_num [T_def]))]
        exact expect_nonneg fun _ _ => by split <;> norm_num
      have hnr_le : noRepProb n ≤ 1 := by
        rw [← noRepProb_eq_expect n (hn.trans (by norm_num [T_def]))]
        exact expect_le univ_nonempty fun _ _ => by split <;> norm_num
      exact add_nonneg (mul_nonneg hnr_nn (exp_pos _).le) (by linarith)
    · exact le_rfl
  have hg_le : ∀ n, g n ≤ 1 - uPoisLo n := by
    intro n
    dsimp only [g, uPoisLo]
    split_ifs with h10 h18
    · have hge := noRepProb_ge_gWeight n (h10.trans (by norm_num [T_def]))
      have hnn : 0 ≤ tPois * v n := mul_nonneg (by norm_num [tPois]) (v_nonneg n)
      have hle1 : tPois * v n ≤ 1 := by
        calc tPois * v n ≤ tPois * v 8 := mul_le_mul_of_nonneg_left (v_mono h18.2) (by norm_num [tPois])
          _ ≤ 1 := by norm_num [tPois, v, D]
      have hexp := one_sub_exp_neg_ge (tPois * v n) hnn hle1
      have h1m_nn : 0 ≤ 1 - exp (-(tPois * v n)) := by
        have : exp (-(tPois * v n)) ≤ 1 := exp_le_one_iff.mpr (by linarith)
        linarith
      have hprod : gWeight n * (tPois * v n - (tPois * v n) ^ 2) ≤
          noRepProb n * (1 - exp (-(tPois * v n))) :=
        mul_le_mul hge hexp (by nlinarith) (by linarith [gWeight_pos_le10 n h10])
      linarith
    · have hnr_nn : 0 ≤ noRepProb n := by
        rw [← noRepProb_eq_expect n (h10.trans (by norm_num [T_def]))]
        exact expect_nonneg fun _ _ => by split <;> norm_num
      have hexp_le : exp (-(tPois * v n)) ≤ 1 :=
        exp_le_one_iff.mpr (by linarith [mul_nonneg (by norm_num [tPois] : (0 : ℝ) ≤ tPois) (v_nonneg n)])
      nlinarith
    · omega
    · norm_num
  have hinner : ∀ b : Fin m → Fin M,
      (𝔼 w : Fin 10 → Fin m → Fin T,
        if (∀ k : Fin M, load b k ≤ 10) ∧ otherX b w < (210 : ℝ) / 1000 then (1 : ℝ) else 0) ≤
        exp (210 / 1000 * tPois) * ∏ k : Fin M, g (load b k) := by
    intro b
    by_cases hb : ∀ k : Fin M, load b k ≤ 10
    · have hpt : ∀ w : Fin 10 → Fin m → Fin T,
          (if (∀ k : Fin M, load b k ≤ 10) ∧ otherX b w < (210 : ℝ) / 1000 then (1 : ℝ) else 0) ≤
            exp (210 / 1000 * tPois) *
              ∏ k : Fin M, if noRepBin b k w then exp (-(tPois * v (load b k))) else 1 := by
        intro w
        have hprod_eq : (∏ k : Fin M, if noRepBin b k w then exp (-(tPois * v (load b k))) else 1) =
            exp (-(tPois * ∑ k : Fin M, if noRepBin b k w then v (load b k) else 0)) := by
          rw [mul_sum, ← sum_neg_distrib, exp_sum]
          apply prod_congr rfl
          intro k _
          split_ifs <;> simp
        rw [hprod_eq]
        split_ifs with h
        · rw [← exp_add]
          have hlow := otherX_ge_noRep b w
          have ht : (0 : ℝ) < tPois := by norm_num [tPois]
          exact one_le_exp (by nlinarith [h.2])
        · positivity
      refine (expect_le_expect fun w _ => hpt w).trans ?_
      rw [← mul_expect, leaves_noRep_prod b (fun _ => 1) (fun n => exp (-(tPois * v n)))
        (fun k => (hb k).trans (by norm_num [T_def]))]
      apply le_of_eq
      congr 1
      apply prod_congr rfl
      intro k _
      simp [g, hb k]
    · have hzero : ∀ w : Fin 10 → Fin m → Fin T,
          (if (∀ k : Fin M, load b k ≤ 10) ∧ otherX b w < (210 : ℝ) / 1000 then (1 : ℝ) else 0) = 0 :=
        fun w => by simp [hb]
      simp_rw [hzero, Fintype.expect_const]
      exact mul_nonneg (exp_pos _).le (prod_nonneg fun _ _ => hg_nn _)
  refine (expect_le_expect fun b _ => hinner b).trans ?_
  rw [← mul_expect]
  exact lower_tail_pois_core hm10 hM1 hlam_lo hlam_hi hM_lo g hg_nn hg_le

/-- Lower tail bound on `otherY b < 210/1000` given all loads ≤ 10 -/
lemma otherY_lower_tail_gen {m M : ℕ} (hm10 : 10 ≤ m) (hM1 : 1 ≤ M)
    (hlam_lo : (312499 : ℝ) / 10000000 ≤ (m : ℝ) / (M : ℝ))
    (hlam_hi : (m : ℝ) / (M : ℝ) ≤ 1 / 32)
    (hM_lo : (L : ℝ) - 1 ≤ (M : ℝ)) :
    (𝔼 b : Fin m → Fin M,
      if (∀ k : Fin M, load b k ≤ 10) ∧ otherY b < (210 : ℝ) / 1000 then (1 : ℝ) else 0) ≤
      (2 * (m : ℝ) + 2) * (1 / (2 : ℝ) ^ 150) := by
  let g : ℕ → ℝ := fun n => if n ≤ 10 then exp (-(tPois * (gWeight n * v n))) else 0
  have hg_nn : ∀ n, 0 ≤ g n := fun n => by dsimp only [g]; split_ifs <;> positivity
  have hg_le : ∀ n, g n ≤ 1 - uPoisLo n := by
    intro n
    dsimp only [g, uPoisLo]
    split_ifs with h10 h18
    · have hg0 := gWeight_pos_le10 n h10
      have hg1 := gWeight_le_one n
      have htv0 : 0 ≤ tPois * v n := mul_nonneg (by norm_num [tPois]) (v_nonneg n)
      have htv1 : tPois * v n ≤ 1 := by
        calc tPois * v n ≤ tPois * v 8 := mul_le_mul_of_nonneg_left (v_mono h18.2) (by norm_num [tPois])
          _ ≤ 1 := by norm_num [tPois, v, D]
      have hx0 : 0 ≤ tPois * (gWeight n * v n) := by nlinarith
      have hx1 : tPois * (gWeight n * v n) ≤ 1 := by nlinarith
      have hq := exp_neg_le_quad (tPois * (gWeight n * v n)) hx0 hx1
      have hsq : (tPois * (gWeight n * v n)) ^ 2 ≤ gWeight n * (tPois * v n) ^ 2 := by
        have hrew : (tPois * (gWeight n * v n)) ^ 2 = (gWeight n) ^ 2 * (tPois * v n) ^ 2 := by ring
        rw [hrew]
        exact mul_le_mul_of_nonneg_right (by nlinarith) (sq_nonneg _)
      linarith
    · have hg0 := gWeight_pos_le10 n h10
      have htv0 : 0 ≤ tPois * v n := mul_nonneg (by norm_num [tPois]) (v_nonneg n)
      have : exp (-(tPois * (gWeight n * v n))) ≤ 1 := exp_le_one_iff.mpr (by nlinarith)
      linarith
    · omega
    · norm_num
  have hmarkov : ∀ b : Fin m → Fin M,
      (if (∀ k : Fin M, load b k ≤ 10) ∧ otherY b < (210 : ℝ) / 1000 then (1 : ℝ) else 0) ≤
        exp (210 / 1000 * tPois) * ∏ k : Fin M, g (load b k) := by
    intro b
    split_ifs with h
    · have hprod : (∏ k : Fin M, g (load b k)) =
          exp (-(tPois * ∑ k : Fin M, gWeight (load b k) * v (load b k))) := by
        rw [mul_sum, ← sum_neg_distrib, exp_sum]
        apply prod_congr rfl
        intro k _
        simp [g, h.1 k]
      rw [hprod, ← exp_add]
      have hlow := otherY_ge_gWeight b (fun k => (h.1 k).trans (by norm_num [T_def]))
      have ht : (0 : ℝ) < tPois := by norm_num [tPois]
      exact one_le_exp (by nlinarith [h.2])
    · exact mul_nonneg (exp_pos _).le (prod_nonneg fun _ _ => hg_nn _)
  refine (expect_le_expect fun b _ => hmarkov b).trans ?_
  rw [← mul_expect]
  exact lower_tail_pois_core hm10 hM1 hlam_lo hlam_hi hM_lo g hg_nn hg_le

/-- Probability that some remaining bin exceeds load 10 -/
lemma max_load_gt10_gen {m M : ℕ} [NeZero M] (h32 : 32 * m ≤ M) (hM_hi : (M : ℝ) ≤ (L : ℝ)) :
    (𝔼 b : Fin m → Fin M, if ¬ (∀ k : Fin M, load b k ≤ 10) then (1 : ℝ) else 0) ≤
      (L : ℝ) * b 11 := by
  have hpt : ∀ b : Fin m → Fin M,
      (if ¬ (∀ k : Fin M, load b k ≤ 10) then (1 : ℝ) else 0) ≤
        ∑ k : Fin M, hit 11 (load b k) := by
    intro b
    by_cases h : ∀ k : Fin M, load b k ≤ 10
    · rw [ite_eq_right (not_not.mpr h)]
      exact sum_nonneg fun k _ => hit_nn 11 (load b k)
    · rw [ite_eq_left h]
      obtain ⟨k, hk⟩ : ∃ k : Fin M, 10 < load b k := by
        by_contra hall
        exact h fun k => by by_contra hk; exact hall ⟨k, by omega⟩
      have hhit : hit 11 (load b k) = 1 := by simp [hit, Nat.succ_le_of_lt hk]
      calc (1 : ℝ) = hit 11 (load b k) := hhit.symm
        _ ≤ ∑ j : Fin M, hit 11 (load b j) :=
          single_le_sum (f := fun j : Fin M => hit 11 (load b j))
            (fun j _ => hit_nn 11 (load b j)) (mem_univ k)
  refine (expect_le_expect fun b _ => hpt b).trans ?_
  rw [expect_sum_comm]
  calc ∑ k : Fin M, 𝔼 b : Fin m → Fin M, hit 11 (load b k)
      ≤ ∑ _k : Fin M, b 11 := sum_le_sum fun k _ => marginal_tail_gen m 11 h32 k
    _ = (M : ℝ) * b 11 := by rw [sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul]
    _ ≤ (L : ℝ) * b 11 := mul_le_mul_of_nonneg_right hM_hi (b_nonneg 11)

/-- Combined remaining-bin concentration bound over abstract `(m, M)` -/
theorem other_good_bound_gen {m M : ℕ} [NeZero M] (hm10 : 10 ≤ m) (hM1 : 1 ≤ M)
    (h32 : 32 * m ≤ M)
    (hlam_lo : (312499 : ℝ) / 10000000 ≤ (m : ℝ) / (M : ℝ))
    (hlam_hi : (m : ℝ) / (M : ℝ) ≤ 1 / 32)
    (hM_lo : (L : ℝ) - 1 ≤ (M : ℝ))
    (hM_hi : (M : ℝ) ≤ (L : ℝ))
    (hm_hi : (m : ℝ) ≤ (p : ℝ)) :
    (𝔼 b : Fin m → Fin M, 𝔼 w : Fin 10 → Fin m → Fin T,
      if ¬ otherGood b w then (1 : ℝ) else 0) ≤
      (L : ℝ) * b 11 + 3 * (2 * (p : ℝ) + 2) * (1 / (2 : ℝ) ^ 150) := by
  have hpt : ∀ (b : Fin m → Fin M) (w : Fin 10 → Fin m → Fin T),
      (if ¬ otherGood b w then (1 : ℝ) else 0) ≤
        (if ¬ (∀ k : Fin M, load b k ≤ 10) then (1 : ℝ) else 0) +
        (if (∀ k : Fin M, load b k ≤ 10) ∧ (214 : ℝ) / 1000 < otherZ b then (1 : ℝ) else 0) +
        (if (∀ k : Fin M, load b k ≤ 10) ∧ otherX b w < (210 : ℝ) / 1000 then (1 : ℝ) else 0) +
        (if (∀ k : Fin M, load b k ≤ 10) ∧ otherY b < (210 : ℝ) / 1000 then (1 : ℝ) else 0) := by
    intro b w
    by_cases hgood : otherGood b w
    · rw [ite_eq_right (not_not.mpr hgood)]
      positivity
    · rw [ite_eq_left hgood]
      by_cases h10 : ∀ k : Fin M, load b k ≤ 10
      · have hnot : (214 : ℝ) / 1000 < otherZ b ∨ otherX b w < (210 : ℝ) / 1000 ∨
            otherY b < (210 : ℝ) / 1000 := by
          by_contra! hall
          rcases hall with ⟨hz, hx, hy⟩
          apply hgood
          have hxz := otherX_le_otherZ b w
          have hyz := otherY_le_otherZ b
          exact ⟨hx, hxz.trans hz, hy, hyz.trans hz, hy.trans hyz, hz⟩
        rcases hnot with hz | hx | hy
        · have h1 : (if (∀ k : Fin M, load b k ≤ 10) ∧ (214 : ℝ) / 1000 < otherZ b then (1 : ℝ) else 0) = 1 :=
            ite_eq_left ⟨h10, hz⟩
          have h0a : (0 : ℝ) ≤ if ¬ (∀ k : Fin M, load b k ≤ 10) then 1 else 0 := by split <;> norm_num
          have h0b : (0 : ℝ) ≤ if (∀ k : Fin M, load b k ≤ 10) ∧ otherX b w < 210 / 1000 then 1 else 0 := by split <;> norm_num
          have h0c : (0 : ℝ) ≤ if (∀ k : Fin M, load b k ≤ 10) ∧ otherY b < 210 / 1000 then 1 else 0 := by split <;> norm_num
          linarith
        · have h1 : (if (∀ k : Fin M, load b k ≤ 10) ∧ otherX b w < (210 : ℝ) / 1000 then (1 : ℝ) else 0) = 1 :=
            ite_eq_left ⟨h10, hx⟩
          have h0a : (0 : ℝ) ≤ if ¬ (∀ k : Fin M, load b k ≤ 10) then 1 else 0 := by split <;> norm_num
          have h0b : (0 : ℝ) ≤ if (∀ k : Fin M, load b k ≤ 10) ∧ (214 : ℝ) / 1000 < otherZ b then 1 else 0 := by split <;> norm_num
          have h0c : (0 : ℝ) ≤ if (∀ k : Fin M, load b k ≤ 10) ∧ otherY b < 210 / 1000 then 1 else 0 := by split <;> norm_num
          linarith
        · have h1 : (if (∀ k : Fin M, load b k ≤ 10) ∧ otherY b < (210 : ℝ) / 1000 then (1 : ℝ) else 0) = 1 :=
            ite_eq_left ⟨h10, hy⟩
          have h0a : (0 : ℝ) ≤ if ¬ (∀ k : Fin M, load b k ≤ 10) then 1 else 0 := by split <;> norm_num
          have h0b : (0 : ℝ) ≤ if (∀ k : Fin M, load b k ≤ 10) ∧ (214 : ℝ) / 1000 < otherZ b then 1 else 0 := by split <;> norm_num
          have h0c : (0 : ℝ) ≤ if (∀ k : Fin M, load b k ≤ 10) ∧ otherX b w < 210 / 1000 then 1 else 0 := by split <;> norm_num
          linarith
      · have h1 : (if ¬ (∀ k : Fin M, load b k ≤ 10) then (1 : ℝ) else 0) = 1 := ite_eq_left h10
        have h0b : (0 : ℝ) ≤ if (∀ k : Fin M, load b k ≤ 10) ∧ (214 : ℝ) / 1000 < otherZ b then 1 else 0 := by split <;> norm_num
        have h0c : (0 : ℝ) ≤ if (∀ k : Fin M, load b k ≤ 10) ∧ otherX b w < 210 / 1000 then 1 else 0 := by split <;> norm_num
        have h0d : (0 : ℝ) ≤ if (∀ k : Fin M, load b k ≤ 10) ∧ otherY b < 210 / 1000 then 1 else 0 := by split <;> norm_num
        linarith
  have hstep : (𝔼 b : Fin m → Fin M, 𝔼 w : Fin 10 → Fin m → Fin T,
      if ¬ otherGood b w then (1 : ℝ) else 0) ≤
      (𝔼 b : Fin m → Fin M, if ¬ (∀ k : Fin M, load b k ≤ 10) then (1 : ℝ) else 0) +
      (𝔼 b : Fin m → Fin M, if (∀ k : Fin M, load b k ≤ 10) ∧ (214 : ℝ) / 1000 < otherZ b then (1 : ℝ) else 0) +
      (𝔼 b : Fin m → Fin M, 𝔼 w : Fin 10 → Fin m → Fin T,
        if (∀ k : Fin M, load b k ≤ 10) ∧ otherX b w < (210 : ℝ) / 1000 then (1 : ℝ) else 0) +
      (𝔼 b : Fin m → Fin M, if (∀ k : Fin M, load b k ≤ 10) ∧ otherY b < (210 : ℝ) / 1000 then (1 : ℝ) else 0) := by
    refine (expect_le_expect fun b _ => expect_le_expect fun w _ => hpt b w).trans ?_
    simp_rw [expect_add_distrib, Fintype.expect_const]
    exact le_rfl
  refine hstep.trans ?_
  have h1 := max_load_gt10_gen (m := m) (M := M) h32 hM_hi
  have h2 := otherZ_upper_tail_gen (m := m) (M := M) hm10 hM1 hlam_lo hlam_hi hM_hi
  have h3 := otherX_lower_tail_gen (m := m) (M := M) hm10 hM1 hlam_lo hlam_hi hM_lo
  have h4 := otherY_lower_tail_gen (m := m) (M := M) hm10 hM1 hlam_lo hlam_hi hM_lo
  have hm_bound : (2 * (m : ℝ) + 2) * (1 / (2 : ℝ) ^ 150) ≤ (2 * (p : ℝ) + 2) * (1 / (2 : ℝ) ^ 150) :=
    mul_le_mul_of_nonneg_right (by linarith) (by positivity)
  linarith

/-- Specialized remaining-bin concentration bound for `j ∈ {28, 29, 30, 31}` -/
theorem other_good_bound (j : ℕ) (hj1 : 28 ≤ j) (hj2 : j ≤ 31) :
    (𝔼 b : Fin (p - j) → Fin (L - 1), 𝔼 w : Fin 10 → Fin (p - j) → Fin T,
      if ¬ otherGood b w then (1 : ℝ) else 0) ≤
      (L : ℝ) * b 11 + 3 * (2 * (p : ℝ) + 2) * (1 / (2 : ℝ) ^ 150) := by
  have : NeZero (L - 1) := ⟨by norm_num [L_def]⟩
  have hm10 : 10 ≤ p - j := by
    have : 41 ≤ p := by norm_num [p_def]
    omega
  have hM1 : 1 ≤ L - 1 := by norm_num [L_def]
  have h32 : 32 * (p - j) ≤ L - 1 := by
    have hpL : 32 * p = L := by norm_num [p_def, L_def]
    have hjp : j ≤ p := by
      have : 31 ≤ p := by norm_num [p_def]
      omega
    omega
  have hM_cast : ((L - 1 : ℕ) : ℝ) = (L : ℝ) - 1 := by
    rw [Nat.cast_sub (by norm_num [L_def] : 1 ≤ L), Nat.cast_one]
  have hm_cast : ((p - j : ℕ) : ℝ) = (p : ℝ) - (j : ℝ) := by
    have hjp : j ≤ p := by
      have : 31 ≤ p := by norm_num [p_def]
      omega
    rw [Nat.cast_sub hjp]
  have hlam_lo : (312499 : ℝ) / 10000000 ≤ ((p - j : ℕ) : ℝ) / ((L - 1 : ℕ) : ℝ) := by
    rw [hm_cast, hM_cast, div_le_div_iff₀ (by norm_num) (by norm_num [L_def])]
    have hjr : (j : ℝ) ≤ 31 := by exact_mod_cast hj2
    have hnum : (312499 : ℝ) * ((L : ℝ) - 1) ≤ 10000000 * ((p : ℝ) - 31) := by norm_num [p_def, L_def]
    linarith
  have hlam_hi : ((p - j : ℕ) : ℝ) / ((L - 1 : ℕ) : ℝ) ≤ 1 / 32 := by
    rw [hm_cast, hM_cast, div_le_div_iff₀ (by norm_num [L_def]) (by norm_num)]
    have hjr : (28 : ℝ) ≤ (j : ℝ) := by exact_mod_cast hj1
    have hnum : ((p : ℝ) - 28) * 32 ≤ 1 * ((L : ℝ) - 1) := by norm_num [p_def, L_def]
    linarith
  have hM_lo : (L : ℝ) - 1 ≤ ((L - 1 : ℕ) : ℝ) := by rw [hM_cast]
  have hM_hi : ((L - 1 : ℕ) : ℝ) ≤ (L : ℝ) := by rw [hM_cast]; linarith
  have hm_hi : ((p - j : ℕ) : ℝ) ≤ (p : ℝ) := by
    rw [hm_cast]; linarith [Nat.cast_nonneg (α := ℝ) j]
  exact other_good_bound_gen hm10 hM1 h32 hlam_lo hlam_hi hM_lo hM_hi hm_hi

end ForsReversal
