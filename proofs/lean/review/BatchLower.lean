-- SPDX-License-Identifier: MIT
-- PRF-000033 / TASK-045368
import BatchGame

/-!
# Two witnesses against every ordering

Use all leaves against the balanced comparator. The witness for
64 uses a single zero-overhead batch. The same lower bounds apply
no matter where the designer puts the shallow leaves.
-/

noncomputable section
namespace RoundedTree

theorem full_lower {L : List ℕ} (h : Shape L) {B : ℕ} (hb : 1 ≤ B) :
    4 * short L + H (2 * short L) B ≤ W L B := by
  have len := h.1
  obtain ⟨k, a, hk, p, hp⟩ := matches_limit hb (x := L) h.pos (by omega)
  rw [len] at p
  have u := upper_W L B L [] balanced [] k a (base balanced)
    (List.append_nil _) (by rw [List.append_nil]; exact balanced_shape) hk p
  have z : base balanced = 133*256 + 4*(8*256) := by
    rw [balanced, base, List.length_replicate, replicate_sum]
  rw [z] at u
  have hi := depth_identity L
  obtain ⟨hc, hd⟩ := h.balance
  unfold base at hp
  unfold H at hp ⊢
  omega

theorem best64_data : best64.length = 64 ∧ fee best64 0 = 133*64 + 4*385 := by
  constructor
  · simp only [best64, List.length_append, List.length_replicate,
      List.length_cons, List.length_nil]
  · rw [fee, bytes, best64, append_tally, replicate_tally]
    decide

theorem prefix_lower {L : List ℕ} (h : Shape L) {B : ℕ} (hb : 1 ≤ B) :
    508 - 4 * short L ≤ W L B := by
  let x := L.take 64
  let xs := L.drop 64
  have hu : x ++ xs = L := List.take_append_drop 64 L
  have len : x.length = 64 := by
    rw [show x = L.take 64 from rfl, List.length_take, h.1]
    decide
  have px : Positive x := fun d hd => h.pos d (List.mem_of_mem_take hd)
  obtain ⟨r, hr⟩ := prefix_shape
  have p : Play x best64 1 (fee x 0) (fee best64 0) :=
    Play.single (by omega) (len.trans best64_data.1.symm) (by decide)
  have bound := upper_W L B x xs best64 r 1 _ _ hu hr hb p
  rw [best64_data.2] at bound
  have s : short L = short x + short xs := by
    conv => lhs; rw [← hu]
    exact append_tally _ _ _
  have hi := depth_identity x
  have lo := byte_floor px
  unfold base at lo
  unfold fee at bound
  omega

theorem lower {L : List ℕ} (h : Shape L) {B : ℕ} (hb : 1 ≤ B) :
    R (short L) B ≤ W L B :=
  max_le (prefix_lower h hb) (full_lower h hb)

theorem clamp (t B : ℕ) : R (min t 64) B ≤ R t B := by
  unfold R H
  omega

end RoundedTree
