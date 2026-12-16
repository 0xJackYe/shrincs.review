-- SPDX-License-Identifier: MIT
-- PRF-000038 / TASK-030524
import HiddenLower

/-! The supremum is over finite models only. No limit Hilbert space is needed. -/

noncomputable section

open scoped ComplexConjugate
open Real
namespace HiddenCurve

variable {I W : Type} [Fintype I] [Fintype W]

theorem approximate {z ε : ℝ} (hz : z ∈ Set.Icc (0 : ℝ) 1) (he : 0 < ε) :
    ∃ n k : ℕ, 0 < n ∧ k ≤ n ∧ (k : ℝ) / n ≤ z ∧ dist ((k : ℝ) / n) z < ε := by
  obtain ⟨n, hn⟩ := exists_nat_gt (1 / ε)
  have hn' : (0 : ℝ) < n := (one_div_pos.mpr he).trans hn
  let k := ⌊z * n⌋₊
  have hk : (k : ℝ) ≤ z * n := Nat.floor_le (mul_nonneg hz.1 hn'.le)
  have hkn : (k : ℝ) ≤ n := hk.trans (mul_le_of_le_one_left hn'.le hz.2)
  have hl := (div_le_iff₀ hn').mpr hk
  refine ⟨n, k, by exact_mod_cast hn', by exact_mod_cast hkn, hl, ?_⟩
  rw [Real.dist_eq, abs_of_nonpos (sub_nonpos.mpr hl), neg_sub]
  have hε := (div_lt_iff₀ he).mp hn
  have hlt : z * n < (k : ℝ) + 1 := Nat.lt_floor_add_one _
  rw [sub_lt_comm, lt_div_iff₀ hn']
  linarith

theorem response_cont (a : ℝ) (q : ℕ) : Continuous (response a q) := by
  have h : Continuous (fun z => kernel a z) :=
    ((continuous_const.sub continuous_id).mul continuous_const).sub continuous_id
  exact (continuous_sin.comp (continuous_const.mul (continuous_arccos.comp h))).pow 2

/-- For any positive tolerance a finite cyclic example uses at most the
allowed fraction and has score within the tolerance of the stated curve. -/
theorem near {p r ε : ℝ} {q : ℕ} (hq : 1 ≤ q) (hp : p ∈ Set.Icc (0 : ℝ) 1)
    (hr : r ∈ Set.Icc (0 : ℝ) 1) (he : 0 < ε) :
    ∃ x ∈ attainable p r q, dist x (curve p r q) < ε := by
  obtain ⟨z, hz, hit⟩ := truncate (p := p) hq hr
  obtain ⟨η, hη, lift⟩ := Metric.continuousAt_iff.mp
    ((response_cont (angle p q) q).continuousAt (x := z)) ε he
  obtain ⟨n, k, hn, hk, hle, hd⟩ := approximate ⟨hz.1, hz.2.trans hr.2⟩ hη
  refine ⟨_, rationalWitness hq hp hr.2 hn hk (hle.trans hz.2), ?_⟩
  rw [← hit]
  exact lift hd

/-- Sharp acceptance for a finite hidden draw shared by all q slots.
Each basis of blocks may depend on the slot but is fixed before that draw. -/
theorem sharp {p r : ℝ} {q : ℕ} (hq : 1 ≤ q) (hp : p ∈ Set.Icc (0 : ℝ) 1)
    (hr : r ∈ Set.Icc (0 : ℝ) 1) :
    IsLUB (attainable p r q)
      (sin (min (π/2) (q * arccos ((1-r) * cos (arcsin (√p) / q) - r))) ^ 2) := by
  change IsLUB (attainable p r q) (curve p r q)
  constructor
  · rintro x ⟨I, W, fi, fw, d, m, hb, rfl⟩
    exact upper hq hp hr m hb
  · intro b hb
    by_contra! lt
    obtain ⟨x, hx, hd⟩ := near hq hp hr (sub_pos.mpr lt)
    rw [Real.dist_eq, abs_lt] at hd
    linarith [hb hx, hd.1]


/-- Orthogonality to the entire range implies idempotence, so the
projector interface cannot inflate scores using a contraction. -/
theorem Test.idempotent (P : Test I) (x : H I) :
    P.project (P.project x) = P.project x := by
  apply Eq.symm
  apply sub_eq_zero.mp
  apply sq_zero
  rw [sq, dot_sub, P.orth, P.orth, sub_zero]

/-- At p = 0, r = 1 and q = 1 the unclipped answer would be zero.
Two addresses, exactly one marked for each label, attain one. -/
theorem clipping_example :
    response (angle 0 1) 1 1 = 0 ∧ (1 : ℝ) ∈ attainable 0 1 1 := by
  have hz : ((1 : ℕ) : ℝ) / ((2 : ℕ) : ℝ) ≤ 1 := by norm_num
  have h := rationalWitness (p := 0) (q := 1) le_rfl ⟨le_rfl, zero_le_one⟩
    le_rfl (by decide : 0 < 2) (by decide : 1 ≤ 2) hz
  have right : response (angle 0 1) 1 (((1 : ℕ) : ℝ) / ((2 : ℕ) : ℝ)) = 1 := by
    norm_num [response, angle, theta, delta, kernel, arccos_zero, sin_pi_div_two]
  rw [right] at h
  refine ⟨?_, h⟩
  norm_num [response, angle, theta, delta, kernel, arccos_neg_one, sin_pi]

end HiddenCurve
