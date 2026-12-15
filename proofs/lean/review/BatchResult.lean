-- SPDX-License-Identifier: MIT
-- PRF-000033 / TASK-045368
import BatchOptimum

/-!
# Unknown batch limit

For every fixed order, one of the two endpoint limits costs at least
22 more than the optimum for that limit. A single fixed design meets
the same bound at every intermediate limit as well.
-/

noncomputable section
namespace RoundedTree

def Protects (L : List ℕ) (c : ℕ) : Prop :=
  ∀ B : ℕ, 1 ≤ B → B ≤ 256 → W L B ≤ V B + c

theorem endpoint_loss {L : List ℕ} (h : Shape L) :
    ∃ B : ℕ, (B = 1 ∨ B = 256) ∧ V B + 22 ≤ W L B := by
  by_cases hs : short L ≤ 54
  · refine ⟨1, Or.inl rfl, ?_⟩
    have e := prefix_lower h (B:=1) (by decide)
    rw [small_value.1]
    omega
  · refine ⟨256, Or.inr rfl, ?_⟩
    have e := full_lower h (B:=256) (by decide)
    rw [(large_value (B:=256) (by decide)).1]
    unfold H at e
    omega

theorem uniform_gap (t B : ℕ) : R 54 B ≤ R t B + 22 := by
  unfold R H
  omega

theorem protects54 : Protects (design 54) 22 := by
  intro B hb _
  obtain ⟨t, _, he, _⟩ := optimizer hb
  rw [design_exact 54 B (by decide) hb, he]
  exact uniform_gap t B

theorem robust : IsLeast {c : ℕ | ∃ L, Shape L ∧ Protects L c} 22 := by
  refine ⟨⟨design 54, design_shape _ (by decide), protects54⟩, ?_⟩
  rintro c ⟨L, h, g⟩
  obtain ⟨B, hb, e⟩ := endpoint_loss h
  have := g B (by omega) (by omega)
  omega

theorem minimax :
    (∀ B : ℕ, 1 ≤ B → B ≤ 256 →
      IsLeast {v : ℕ | ∃ t : ℕ, t ≤ 64 ∧ R t B = v} (V B)) ∧
    (∀ t : ℕ, t ≤ 64 → Shape (design t) ∧
      ∀ B : ℕ, 1 ≤ B → B ≤ 256 → W (design t) B = R t B) ∧
    (V 1 = 270 ∧ W (design 60) 1 = 270) ∧
    V 101 = 305 ∧
    (∀ B : ℕ, 102 ≤ B → B ≤ 256 → V B = 306 ∧ W (design 51) B = 306) ∧
    (∀ B : ℕ, 120 ≤ B → B ≤ 256 → W (design 60) B = 360) ∧
    IsLeast {c : ℕ | ∃ L, Shape L ∧ Protects L c} 22 ∧
    Protects (design 54) 22 :=
  ⟨fun _ hb _ => minimum hb,
    fun t ht => ⟨design_shape t ht, fun B hb _ => design_exact t B ht hb⟩,
    small_value, transition, fun _ hb _ => large_value hb,
    fun _ hb _ => old_design hb, robust, protects54⟩

end RoundedTree
