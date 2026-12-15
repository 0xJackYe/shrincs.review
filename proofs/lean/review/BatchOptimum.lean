-- SPDX-License-Identifier: MIT
-- PRF-000033 / TASK-045368
import BatchUpper

/-!
# Reduction to 65 candidate counts

Clamping a larger shallow saving to 64 cannot raise R. Every count
up to 64 is realized by the corresponding three-run design.
-/

noncomputable section
namespace RoundedTree

theorem V_at_most {t B : ℕ} (ht : t ≤ 64) (hb : 1 ≤ B) : V B ≤ R t B := by
  rw [← design_exact t B ht hb]
  exact V_le (design_shape t ht) B

theorem optimizer {B : ℕ} (hb : 1 ≤ B) :
    ∃ t : ℕ, t ≤ 64 ∧ V B = R t B ∧ W (design t) B = V B := by
  obtain ⟨L, hL, e⟩ := choose_shape B
  let t := min (short L) 64
  have ht : t ≤ 64 := min_le_right _ _
  have hr : R t B ≤ V B := (clamp (short L) B).trans ((lower hL hb).trans_eq e)
  have he := (V_at_most ht hb).antisymm hr
  exact ⟨t, ht, he, (design_exact t B ht hb).trans he.symm⟩

theorem minimum {B : ℕ} (hb : 1 ≤ B) :
    IsLeast {v : ℕ | ∃ t : ℕ, t ≤ 64 ∧ R t B = v} (V B) := by
  obtain ⟨t, ht, he, _⟩ := optimizer hb
  refine ⟨⟨t, ht, he.symm⟩, ?_⟩
  rintro _ ⟨s, hs, rfl⟩
  exact V_at_most hs hb

theorem small_value : V 1 = 270 ∧ W (design 60) 1 = 270 := by
  have hc := V_at_most (t:=60) (B:=1) (by decide) (by decide)
  obtain ⟨t, ht, he, _⟩ := optimizer (B:=1) (by decide)
  rw [design_exact 60 1 (by decide) (by decide)]
  unfold R H at hc he ⊢
  omega

theorem transition : V 101 = 305 := by
  have hc := V_at_most (t:=51) (B:=101) (by decide) (by decide)
  obtain ⟨t, ht, he, _⟩ := optimizer (B:=101) (by decide)
  unfold R H at hc he
  omega

theorem large_value {B : ℕ} (hb : 102 ≤ B) :
    V B = 306 ∧ W (design 51) B = 306 := by
  have h : 1 ≤ B := by omega
  have hc := V_at_most (t:=51) (by decide) h
  obtain ⟨t, ht, he, _⟩ := optimizer h
  rw [design_exact 51 B (by decide) h]
  unfold R H at hc he ⊢
  omega

theorem old_design {B : ℕ} (hb : 120 ≤ B) : W (design 60) B = 360 := by
  rw [design_exact 60 B (by decide) (by omega)]
  unfold R H
  omega

end RoundedTree
