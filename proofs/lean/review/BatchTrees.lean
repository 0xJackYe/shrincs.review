-- SPDX-License-Identifier: MIT
-- PRF-000033 / TASK-045368
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Algebra.Order.BigOperators.Expect
import Mathlib.Data.Nat.Choose.Sum
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp

/-!
# Ordered shapes

Every full binary tree has a list of leaf depths. Permutation lets the
designer fix any counter order. Our three explicit witnesses even use
the left-to-right order. Forests support joining equal-depth siblings.
-/

noncomputable section
namespace RoundedTree

inductive Tree
  | tip
  | fork (l r : Tree)

def levels (d : ℕ) : Tree → List ℕ
  | .tip => [d]
  | .fork l r => levels (d+1) l ++ levels (d+1) r

def Shape (L : List ℕ) : Prop :=
  L.length = 256 ∧ ∃ t, L.Perm (levels 0 t)

def Forest (d n : ℕ) (L : List ℕ) : Prop :=
  ∃ ts : List Tree, ts.length = n ∧ ts.flatMap (levels d) = L

theorem direct (d n : ℕ) : Forest d n (List.replicate n d) := by
  refine ⟨List.replicate n .tip, List.length_replicate, ?_⟩
  induction n with
  | zero => rfl
  | succ n ih => simp only [List.replicate_succ, List.flatMap_cons, ih, levels,
      List.cons_append, List.nil_append]

theorem Forest.cat {d n m : ℕ} {L R : List ℕ} (h : Forest d n L) (g : Forest d m R) :
    Forest d (n+m) (L++R) := by
  obtain ⟨u, hu, rfl⟩ := h
  obtain ⟨v, hv, rfl⟩ := g
  exact ⟨u ++ v, by simp [hu, hv], List.flatMap_append⟩

theorem Forest.pair {d n : ℕ} {L : List ℕ} (h : Forest (d+1) (2*n) L) :
    Forest d n L := by
  obtain ⟨u, hu, rfl⟩ := h
  induction n generalizing u with
  | zero =>
    simp only [Nat.mul_zero, List.length_eq_zero_iff] at hu
    subst u
    exact ⟨[], rfl, rfl⟩
  | succ n ih =>
    match u with
    | [] => simp at hu
    | [_] => simp at hu; omega
    | a::b::xs =>
      simp only [List.length_cons] at hu
      obtain ⟨ys, hy, hf⟩ := ih xs (by omega)
      exact ⟨Tree.fork a b :: ys, by simp [hy], by
        simp only [List.flatMap_cons, levels, hf, List.append_assoc]⟩

theorem Forest.realize {d : ℕ} {L : List ℕ} (h : Forest d (2^d) L) :
    ∃ t, levels 0 t = L := by
  induction d with
  | zero =>
    obtain ⟨u, hu, rfl⟩ := h
    obtain ⟨t, ht⟩ : ∃ t, u = [t] := ⟨_, List.eq_cons_of_length_one hu⟩
    exact ⟨t, by simp [ht]⟩
  | succ d ih =>
    rw [pow_succ'] at h
    exact ih h.pair

theorem Forest.shape {d : ℕ} {L : List ℕ} (h : Forest d (2^d) L) (hL : L.length = 256) :
    Shape L := by
  obtain ⟨t, ht⟩ := h.realize
  exact ⟨hL, t, ht ▸ List.Perm.refl L⟩

def design (t : ℕ) := List.replicate t 7 ++
  (List.replicate (256-3*t) 8 ++ List.replicate (2*t) 9)

theorem design_shape (t : ℕ) (ht : t ≤ 64) : Shape (design t) := by
  have a : Forest 8 (2*(128-t)) (List.replicate (256-3*t) 8 ++
      List.replicate (2*t) 9) := by
    rw [show 2*(128-t) = 256-3*t+t by omega]
    exact (direct 8 _).cat (Forest.pair (d := 8) (direct 9 _))
  have b : Forest 7 (2^7) (design t) := by
    rw [show (2:ℕ)^7 = t + (128-t) by omega]
    exact (direct 7 t).cat a.pair
  exact b.shape (by simp only [design, List.length_append, List.length_replicate]; omega)

def balanced := List.replicate 256 8

theorem balanced_shape : Shape balanced :=
  (show Forest 8 (2^8) balanced from direct 8 256).shape List.length_replicate

def best64 := List.replicate 63 6 ++ [7]

theorem prefix_shape : ∃ rest, Shape (best64 ++ rest) := by
  let s := List.replicate 64 14 ++ List.replicate 128 15
  have h : Forest 14 (2^7) s :=
    (direct 14 64).cat (Forest.pair (d := 14) (n := 64) (direct 15 128))
  have u : Forest 7 1 s :=
    ((((((h.pair).pair).pair).pair).pair).pair).pair
  have v : Forest 6 1 ([7] ++ s) := ((direct 7 1).cat u).pair
  have z : Forest 6 (2^6) (best64 ++ s) := by
    rw [best64, List.append_assoc]
    exact (direct 6 63).cat v
  exact ⟨s, z.shape (by simp only [s, best64, List.length_append, List.length_replicate,
    List.length_cons, List.length_nil])⟩

theorem levels_ge (t : Tree) (d : ℕ) : ∀ a ∈ levels d t, d ≤ a := by
  induction t generalizing d with
  | tip => simp [levels]
  | fork l r ih jh =>
    intro a ha
    rw [levels] at ha
    rcases List.mem_append.mp ha with h | h
    · exact (Nat.le_succ d).trans (ih _ a h)
    · exact (Nat.le_succ d).trans (jh _ a h)

theorem Shape.pos {L : List ℕ} (h : Shape L) : ∀ a ∈ L, 0 < a := by
  obtain ⟨hL, t, ht⟩ := h
  cases t with
  | tip =>
    have e := ht.length_eq
    simp [levels, hL] at e
  | fork l r =>
    intro a ha
    have m := ht.mem_iff.mp ha
    rw [levels] at m
    rcases List.mem_append.mp m with m | m
    · exact levels_ge l 1 a m
    · exact levels_ge r 1 a m

end RoundedTree
