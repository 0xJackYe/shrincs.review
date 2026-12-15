-- SPDX-License-Identifier: MIT
-- PRF-000033 / TASK-045368
import BatchKraft

/-!
# Shallow savings and deep costs

The count of deep leaves matters in addition to the sum of their
depth increments. Each consumes at least one extra index byte.
-/

noncomputable section
namespace RoundedTree

def tally (f : ℕ → ℕ) (l : List ℕ) := (l.map f).sum

def flag (d : ℕ) := if 8 < d then 1 else 0
def short (l : List ℕ) := tally (fun d => 8-d) l
def long (l : List ℕ) := tally (fun d => d-8) l
def extra (l : List ℕ) := tally flag l

theorem append_tally (f : ℕ → ℕ) (l r : List ℕ) :
    tally f (l++r) = tally f l + tally f r := by simp [tally]

theorem replicate_tally (f : ℕ → ℕ) (n d : ℕ) :
    tally f (List.replicate n d) = n * f d := by
  simp [tally, List.sum_replicate]

theorem append_extra (l r : List ℕ) : extra (l++r) = extra l + extra r :=
  append_tally _ _ _

theorem replicate_sum (n d : ℕ) : (List.replicate n d).sum = n*d := by
  simp [List.sum_replicate]

theorem depth_identity (L : List ℕ) : L.sum + short L = 8*L.length + long L := by
  induction L with
  | nil => rfl
  | cons d l ih =>
    simp only [short, long, tally, List.map_cons, List.sum_cons, List.length_cons] at *
    omega

theorem extra_le (L : List ℕ) : extra L ≤ long L := by
  induction L with
  | nil => exact le_rfl
  | cons d l ih =>
    simp only [extra, long, tally, List.map_cons, List.sum_cons] at *
    have hd : flag d ≤ d-8 := by unfold flag; split <;> omega
    omega

theorem slot_charge (d : ℕ) :
    4 * (↑(8-d : ℕ):ℚ) + 4 ≤ 4 * wt 8 d + ↑(d-8 : ℕ) + flag d := by
  by_cases h : 11 ≤ d
  · have hd : (3:ℚ) ≤ ↑(d-8 : ℕ) := by exact_mod_cast (show 3 ≤ d-8 by omega)
    have hw : 0 < wt 8 d := by unfold wt; positivity
    rw [show 8-d = 0 by omega, show flag d = 1 by simp [flag, show 8 < d by omega]]
    push_cast
    linarith only [hd, hw]
  · have e : d=0 ∨ d=1 ∨ d=2 ∨ d=3 ∨ d=4 ∨ d=5 ∨ d=6 ∨ d=7 ∨
        d=8 ∨ d=9 ∨ d=10 := by omega
    rcases e with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> norm_num [flag, wt]

theorem charges (L : List ℕ) :
    4*(short L : ℚ) + 4*(L.length:ℚ) ≤
      4 * mass 8 L + (long L:ℚ) + (extra L:ℚ) := by
  induction L with
  | nil => simp [mass, short, long, extra, tally]
  | cons d l ih =>
    rw [show short (d::l) = 8-d + short l by rfl,
        show long (d::l) = d-8 + long l by rfl,
        show extra (d::l) = flag d + extra l by rfl,
        show mass 8 (d::l) = wt 8 d + mass 8 l by simp [mass],
        List.length_cons]
    simp only [Nat.cast_add, Nat.cast_one]
    linarith only [ih, slot_charge d]

theorem Shape.balance {L : List ℕ} (h : Shape L) :
    4 * short L ≤ long L + extra L ∧ 2 * short L ≤ long L := by
  have z := charges L
  rw [h.kraft, h.1] at z
  have y : 4*(short L:ℚ) ≤ (long L:ℚ) + extra L := by
    norm_num only [Nat.cast_ofNat] at z
    linarith only [z]
  have g : 4 * short L ≤ long L + extra L := by exact_mod_cast y
  exact ⟨g, by have := extra_le L; omega⟩

end RoundedTree
