/- Connect R1's layouts to the arbitrary chunking and position theorems. -/
import Position
import Stream

namespace Layout
open Wire Framing

-- Each item is one less than a field width. The indicator was consumed.
def schedule (d : Nat) :=
  if d = 0 then List.replicate (1 + 10*14 + 5*44) 15
  else 15 :: (indexBytes d - 1) :: 1 :: List.replicate (32+d) 15

def size (d : Nat) := if d = 0 then 5777 else 531 + indexBytes d + 16*d

private theorem repeated (n : Nat) :
    total (List.replicate n 15) = 16 * n := by
  induction n with
  | zero => rfl
  | succ n ih => rw [List.replicate_succ, total, ih]; omega

theorem layout (d : Nat) (hd : d ≤ 255) :
    (schedule d).length = count d ∧
    1 + total (schedule d) = size d ∧
    (∀ n ∈ schedule d, n < 16) := by
  by_cases h : d = 0
  · subst d
    rw [show schedule 0 = List.replicate 361 15 from rfl, List.length_replicate, repeated]
    refine ⟨by decide, by decide, ?_⟩
    intro n hn
    have e := (List.mem_replicate.mp hn).2
    omega
  · have := indexShape d (by omega) hd
    simp only [schedule, count, size, if_neg h, List.length_cons, List.length_replicate]
    rw [total, total, total, repeated]
    refine ⟨by omega, by omega, ?_⟩
    simp only [List.mem_cons, List.mem_replicate]
    intro n hn
    omega

-- One theorem for every byte indicator (d = 255 - indicator), any byte
-- string and any chunking. Only the length predicate is tested here.
theorem check {α : Type} (d : Nat) (hd : d ≤ 255) (chunksIn : List (List α)) :
    let s : State α := (start (schedule d), [])
    safe (chunksIn.foldl run s).1 ∧
    ((chunksIn.foldl run s).1 = Cursor.done ↔
      1 + chunksIn.flatten.length = size d) := by
  intro s
  have h := layout d hd
  have hs : safe s.1 ∧ s.1 ≠ Cursor.bad ∧ remaining s.1 = total (schedule d) := by
    have all := h.2.2
    dsimp [s]
    cases e : schedule d with
    | nil => simp [start, safe, remaining, total]
    | cons n ns =>
      rw [e] at all
      simp [start, safe, remaining, total]
      simpa using all
  rw [chunks, exactLength, hs.2.2, ← h.2.1]
  exact ⟨bounded _ _ hs.1,
    ⟨fun h1 => by rw [h1.2], fun h1 => ⟨hs.2.1, Nat.add_left_cancel h1⟩⟩⟩

theorem output {α : Type} (d : Nat) (vs : List (α × List α))
    (parts : List (List α)) (widthsOK : widths vs = schedule d)
    (inputOK : parts.flatten = (vs.map payload).flatten) :
    parts.foldl run (start (schedule d), []) =
      (Cursor.done, (vs.map payload).reverse) := by
  rw [← widthsOK]
  exact refinement vs parts inputOK

#print axioms layout
#print axioms check
#print axioms output
end Layout
