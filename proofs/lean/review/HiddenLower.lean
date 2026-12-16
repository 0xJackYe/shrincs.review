-- SPDX-License-Identifier: MIT
-- PRF-000038 / TASK-030524
import HiddenCyclic

/-! Finite witnesses at rational address densities and the first cutoff. -/

noncomputable section

open scoped ComplexConjugate
open Real
namespace HiddenCurve

variable {I W : Type} [Fintype I] [Fintype W]

def response (a : ℝ) (q : ℕ) (z : ℝ) := sin (q * delta a z) ^ 2

theorem rationalWitness {p r : ℝ} {q n k : ℕ} (hq : 1 ≤ q)
    (hp : p ∈ Set.Icc (0 : ℝ) 1) (hr : r ≤ 1) (hn : 0 < n) (hk : k ≤ n)
    (hz : (k : ℝ) / n ≤ r) :
    response (angle p q) q (k / (n : ℝ)) ∈ attainable p r q := by
  let : NeZero n := ⟨hn.ne'⟩
  let s := (Finset.univ : Finset (Fin k)).map (Fin.castLEEmb hk)
  have hs : density s = (k : ℝ) / n := by
    simp only [density, s, Finset.card_map, Finset.card_univ, Fintype.card_fin]
  have hz' : density s ≤ r := hs.le.trans hz
  have hs' : density s ∈ Set.Icc (0 : ℝ) 1 :=
    ⟨div_nonneg (Nat.cast_nonneg _) (n_pos n).le, hz'.trans hr⟩
  let a := angle p q
  let e := tilted n a
  have he : sq e = 1 := tilted_unit n a
  let c := turn e he (axis n)
  let b := fun w => turn e he (full s w)
  have rate : ∀ i, avg (uniform n) (fun w => flag (marks s w i = true)) ≤ r :=
    fun i => (mask_rate s i).trans hz'
  have ht : ip e (power c q e) = (cos (theta p) : ℂ) := by
    have h := turn_overlap he (axis n) (axis_ip n a) q
    rw [show q * a = theta p from angle_mul p hq] at h
    exact h
  have hu (w : Fin n) : ip e (power (b w) q e) =
      (cos (q * delta a (density s)) : ℂ) := by
    apply turn_overlap he (full s w)
    rw [cos_delta (angle_range p hq) hs']
    exact tilted_ip a s w
  have hx := realizes e he c (marks s) rate q b
    (fun w => full_turn s w e he) _ _ ht hu
  rw [sin_theta hp, hs] at hx
  exact hx

/-- When the unconstrained angle reaches a right angle, use only
the address budget needed to reach that first maximum. -/
theorem truncate {p r : ℝ} {q : ℕ} (hq : 1 ≤ q) (hr : r ∈ Set.Icc (0 : ℝ) 1) :
    ∃ z ∈ Set.Icc (0 : ℝ) r, response (angle p q) q z = curve p r q := by
  let a := angle p q
  have ha : a ∈ Set.Icc (0 : ℝ) (π/2) := angle_range p hq
  rcases le_total (q * delta a r) (π/2) with hc|hc
  · exact ⟨r, ⟨hr.1, le_rfl⟩, by rw [curve, min_eq_right hc]; rfl⟩
  let t := π/2 / q
  have hq' : (0 : ℝ) < q := by exact_mod_cast (show 0 < q from hq)
  have ht : q * t = π/2 := mul_div_cancel₀ _ hq'.ne'
  have hat : a ≤ t := div_le_div_of_nonneg_right (theta_le p) hq'.le
  have htd : t ≤ delta a r := by
    apply le_of_mul_le_mul_left _ hq'
    rw [ht]
    exact hc
  have hd : delta a r ≤ π := arccos_le_pi _
  have hta := cos_le_cos_of_nonneg_of_le_pi ha.1 (htd.trans hd) hat
  have hdt := cos_le_cos_of_nonneg_of_le_pi (ha.1.trans hat) hd htd
  rw [cos_delta ha hr] at hdt
  let z := (cos a - cos t) / (1 + cos a)
  have hpos : 0 < 1 + cos a := by linarith [cos_nn ha]
  have z0 : 0 ≤ z := div_nonneg (sub_nonneg.mpr hta) hpos.le
  have zr : z ≤ r := by
    apply (div_le_iff₀ hpos).mpr
    unfold kernel at hdt
    linarith
  have he : kernel a z = cos t := by
    unfold kernel
    have he : z * (1 + cos a) = cos a - cos t := div_mul_cancel₀ _ hpos.ne'
    linarith
  have hu : delta a z = t := by
    rw [delta, he, arccos_cos (ha.1.trans hat) (htd.trans hd)]
  refine ⟨z, ⟨z0, zr⟩, ?_⟩
  change sin (q * delta a z) ^ 2 = sin (min (π / 2) (q * delta a r)) ^ 2
  rw [min_eq_left hc, hu, ht]

end HiddenCurve
