-- SPDX-License-Identifier: MIT
-- PRF-000033 / TASK-045368
import BatchStats

/-!
# Cost for a common partition

For each batch, both sides have the same number of leaves and
the same overhead residue. The first argument is the chosen tree,
the second is the comparison tree.
-/

noncomputable section
namespace RoundedTree

def S (d : ℕ) := 531 + 16*d + (min d 64 + 7)/8
def bytes := tally S
def base (x : List ℕ) := 133*x.length + 4*x.sum
def fee (x : List ℕ) (w : ℕ) := (w + bytes x + 3)/4
def H (m B : ℕ) := min m ((m+3*B)/4)

def Positive (x : List ℕ) := ∀ d ∈ x, 0 < d
def Compact (x : List ℕ) := ∀ d ∈ x, 0 < d ∧ d ≤ 9

theorem base_append (x y : List ℕ) : base (x++y) = base x + base y := by
  simp only [base, List.length_append, List.sum_append]
  omega

theorem byte_floor {x : List ℕ} (h : Positive x) : 4*base x + extra x ≤ bytes x := by
  induction x with
  | nil => exact le_rfl
  | cons d xs ih =>
    obtain ⟨hd, hs⟩ := List.forall_mem_cons.mp h
    have i := ih hs
    have b : 532 + 16*d + flag d ≤ S d := by
      unfold flag S
      split <;> omega
    simp only [base, extra, bytes, tally, List.length_cons, List.sum_cons, List.map_cons] at i ⊢
    omega

theorem byte_eq {x : List ℕ} (h : Compact x) : bytes x = 4*base x + extra x := by
  induction x with
  | nil => rfl
  | cons d xs ih =>
    obtain ⟨⟨hd, ht⟩, hs⟩ := List.forall_mem_cons.mp h
    have i := ih hs
    have b : 532 + 16*d + flag d = S d := by
      unfold flag S
      split <;> omega
    simp only [base, extra, bytes, tally, List.length_cons, List.sum_cons, List.map_cons] at i ⊢
    omega

theorem balanced_fee (n : ℕ) : fee (List.replicate n 8) 0 = base (List.replicate n 8) := by
  rw [fee, bytes, replicate_tally, base, replicate_sum, List.length_replicate]
  change (0 + n*660 + 3)/4 = _
  omega

theorem fee_increment {x y : List ℕ} (hx : Compact x) (hy : Positive y) (w : ℕ) :
    fee x w + base y ≤ fee y w + base x + (extra x+3)/4 := by
  have lx := byte_eq hx
  have ly := byte_floor hy
  unfold fee
  omega

theorem H_step (x y k : ℕ) :
    (x+3)/4 + H y k ≤ H (x+y) (k+1) := by unfold H; omega

theorem H_mono {m n b c : ℕ} (hm : m ≤ n) (hb : b ≤ c) :
    H m b ≤ H n c := by unfold H; omega

inductive Play : List ℕ → List ℕ → ℕ → ℕ → ℕ → Prop
  | empty : Play [] [] 0 0 0
  | batch {x y u v : List ℕ} {k a b : ℕ} (h : Play u v k a b)
      (hn : 0 < x.length) (he : x.length = y.length) {w : ℕ} (hw : w ≤ 3) :
      Play (x++u) (y++v) (k+1) (fee x w + a) (fee y w + b)

theorem Play.single {x y : List ℕ} (hn : 0 < x.length) (he : x.length = y.length)
    {w : ℕ} (hw : w ≤ 3) : Play x y 1 (fee x w) (fee y w) := by
  simpa using Play.batch Play.empty hn he hw

theorem Play.length_eq {x y : List ℕ} {k a b : ℕ} (h : Play x y k a b) :
    x.length = y.length := by
  induction h with
  | empty => rfl
  | batch _ _ he _ ih => simp only [List.length_append, he, ih]

theorem Play.bound {x y : List ℕ} {k a b : ℕ} (h : Play x y k a b)
    (hx : Compact x) (hy : Positive y) :
    a + base y ≤ b + base x + H (extra x) k := by
  induction h with
  | empty => simp
  | @batch x y u v k a b h hn he w hw ih =>
    have hx₁ : Compact x := fun d hd => hx d (List.mem_append.mpr (.inl hd))
    have hy₁ : Positive y := fun d hd => hy d (List.mem_append.mpr (.inl hd))
    have g := ih (fun d hd => hx d (List.mem_append.mpr (.inr hd)))
      (fun d hd => hy d (List.mem_append.mpr (.inr hd)))
    have hh := H_step (extra x) (extra u) k
    have f := fee_increment hx₁ hy₁ w
    rw [base_append, base_append, append_extra]
    omega

end RoundedTree
