-- SPDX-License-Identifier: MIT
-- PRF-000033 / TASK-045368
import BatchWitness

/-!
# Worst excess and optimal excess

Bounding the excess against every comparator is equivalent to bounding
it against the cheapest one for the same schedule. Both the number
of batches and the prefix length can be zero.
-/

noncomputable section
namespace RoundedTree

def Upper (L : List ℕ) (B c : ℕ) : Prop :=
  ∀ (x xs y ys : List ℕ) (k a b : ℕ), x ++ xs = L → Shape (y ++ ys) →
    k ≤ B → Play x y k a b → a ≤ b + c

def W (L : List ℕ) (B : ℕ) := sInf {c : ℕ | Upper L B c}
def V (B : ℕ) := sInf {v : ℕ | ∃ L, Shape L ∧ W L B = v}

def R (t B : ℕ) := max (508 - 4*t) (4*t + H (2*t) B)

theorem Play.bounded {x y : List ℕ} {k a b : ℕ} (h : Play x y k a b) :
    a ≤ bytes x + k := by
  induction h with
  | empty => omega
  | @batch x y u v k a b g hn he w hw ih =>
    rw [show bytes (x++u) = bytes x + bytes u from append_tally S x u]
    unfold fee
    omega

theorem upper_W (L : List ℕ) (B : ℕ) : Upper L B (W L B) := by
  apply Nat.sInf_mem (s := {c : ℕ | Upper L B c})
  refine ⟨bytes L + B, ?_⟩
  intro x xs y ys k a b he _ hk p
  rw [← he, show bytes (x++xs) = bytes x + bytes xs from append_tally S x xs]
  have := p.bounded
  omega

theorem W_le {L : List ℕ} {B c : ℕ} (v : Upper L B c) : W L B ≤ c :=
  Nat.sInf_le (s := {z : ℕ | Upper L B z}) v

theorem W_tight {L : List ℕ} (h : Shape L) (B : ℕ) :
    ∃ (x xs y ys : List ℕ) (k a b : ℕ), x++xs = L ∧ Shape (y++ys) ∧
      k ≤ B ∧ Play x y k a b ∧ a = b + W L B := by
  by_cases hz : W L B = 0
  · exact ⟨[], L, [], L, 0, 0, 0, rfl, h, Nat.zero_le B, .empty, by rw [hz]⟩
  have hn : ¬ Upper L B (W L B - 1) := by
    intro hu
    have := W_le hu
    omega
  unfold Upper at hn
  push Not at hn
  obtain ⟨x, xs, y, ys, k, a, b, he, hs, hk, p, hg⟩ := hn
  have := upper_W L B x xs y ys k a b he hs hk p
  exact ⟨x, xs, y, ys, k, a, b, he, hs, hk, p, by omega⟩

theorem choose_shape (B : ℕ) : ∃ L, Shape L ∧ W L B = V B :=
  Nat.sInf_mem (s := {v : ℕ | ∃ L, Shape L ∧ W L B = v})
    ⟨W balanced B, balanced, balanced_shape, rfl⟩

theorem V_le {L : List ℕ} (h : Shape L) (B : ℕ) : V B ≤ W L B :=
  Nat.sInf_le (s := {v : ℕ | ∃ l, Shape l ∧ W l B = v}) ⟨L, h, rfl⟩

end RoundedTree
