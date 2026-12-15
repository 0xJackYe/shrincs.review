-- SPDX-License-Identifier: MIT
-- PRF-000033 / TASK-045368
import BatchCost

/-!
# Attaining the rounding term

Against depth eight, zero overhead already suffices. A cut immediately
after the first deep leaf produces a nonempty batch with one extra
byte. Recurse on the remaining prefix while another cut is useful.
-/

noncomputable section
namespace RoundedTree

theorem first_extra {x : List ℕ} (h : 0 < extra x) :
    ∃ u v : List ℕ, x = u++v ∧ extra u = 1 := by
  induction x with
  | nil => exact False.elim ((lt_irrefl 0) h)
  | cons d xs ih =>
    change 0 < flag d + extra xs at h
    by_cases hd : 8 < d
    · exact ⟨[d], xs, rfl, by simp [extra, tally, flag, hd]⟩
    · have hf : flag d = 0 := if_neg hd
      obtain ⟨u, v, hu, he⟩ := ih (by omega)
      refine ⟨d::u, v, by rw [hu]; rfl, ?_⟩
      change flag d + extra u = 1
      omega

theorem len_of_extra {x : List ℕ} (h : 0 < extra x) : 0 < x.length := by
  cases x with
  | nil => exact False.elim ((lt_irrefl 0) h)
  | cons => exact Nat.succ_pos _

def Matches (x : List ℕ) (B : ℕ) : Prop :=
  ∃ k a : ℕ, k ≤ B ∧ Play x (List.replicate x.length 8) k a
    (base (List.replicate x.length 8)) ∧ base x + H (extra x) B ≤ a

theorem one_group {x : List ℕ} (hp : Positive x) (hn : 0 < x.length) {B : ℕ}
    (hb : 1 ≤ B) (hm : H (extra x) B ≤ (extra x+3)/4) : Matches x B := by
  refine ⟨1, fee x 0, hb, ?_, ?_⟩
  · rw [← balanced_fee]
    exact Play.single hn List.length_replicate.symm (by decide)
  · have h := byte_floor hp
    unfold fee
    omega

theorem match_succ (B : ℕ) {x : List ℕ} (hp : Positive x) (hn : 0 < x.length) :
    Matches x (B+1) := by
  induction B generalizing x with
  | zero => exact one_group hp hn (by decide) (by unfold H; omega)
  | succ B ih =>
    by_cases low : extra x ≤ 1
    · exact one_group hp hn (by omega) (by unfold H; omega)
    obtain ⟨u, v, rfl, hu⟩ := first_extra (x := x) (by omega)
    rw [append_extra] at low
    have hpu : Positive u := fun d hd => hp d (List.mem_append.mpr (.inl hd))
    have hpv : Positive v := fun d hd => hp d (List.mem_append.mpr (.inr hd))
    have hv : 0 < extra v := by omega
    obtain ⟨k, a, hk, play, bound⟩ := ih hpv (len_of_extra hv)
    have cut := Play.batch (x := u) (y := List.replicate u.length 8) play
      (len_of_extra (by omega)) List.length_replicate.symm (w := 0) (by decide)
    rw [balanced_fee] at cut
    refine ⟨k+1, fee u 0 + a, by omega, ?_, ?_⟩
    · rw [List.length_append, List.replicate_add, base_append]
      exact cut
    · rw [base_append, append_extra]
      have g := byte_floor hpu
      unfold H at bound ⊢
      unfold fee
      omega

theorem matches_limit {B : ℕ} (hb : 1 ≤ B) {x : List ℕ} (hp : Positive x)
    (hn : 0 < x.length) : Matches x B := by
  cases B with
  | zero => omega
  | succ n => exact match_succ n hp hn

end RoundedTree
