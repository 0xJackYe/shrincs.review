/- Fixed-bit lower bound for the labelled reader. The retained state is
   everything available next call except the next byte. All fields before
   the pause may be zero, so any earlier index is in range. This is a
   structural framing result, with no cryptographic acceptance premise. -/
import Layout
import Necessity

namespace Labelled
open Layout Framing Wire
abbrev Byte := Fin 256

-- The schedule stores width minus one. Count only full 16-byte fields.
def full (d j : Nat) := (schedule d)[j]? = some 15

theorem positions (d j : Nat) :
    full d j ↔ if d = 0 then j < 361 else j = 0 ∨ 3 ≤ j ∧ j < 35+d := by
  by_cases h : d = 0
  · subst d
    change (List.replicate 361 (15 : Nat))[j]? = some 15 ↔ _
    rw [List.getElem?_replicate]
    split <;> simp_all
  · unfold full schedule
    rw [if_neg h, if_neg h]
    have small : indexBytes d ≤ 8 := by unfold indexBytes; split <;> omega
    match j with
    | 0 => simp
    | 1 => simp; omega
    | 2 => simp
    | k+3 =>
      simp only [List.getElem?_cons_succ, List.getElem?_replicate]
      split <;> simp_all <;> omega

def cumulative : Nat → Nat
| 0 => 361
| d+1 => cumulative d + (33 + (d+1))

private theorem twice (d : Nat) : 2*cumulative d = 722 + 67*d + d*d := by
  induction d with
  | zero => rfl
  | succ d ih =>
    rw [cumulative, Nat.succ_mul d (d+1), Nat.mul_succ d d]
    omega

theorem positionCount : cumulative 255 = 41416 := by
  have h := twice 255
  omega

def ordinal (d j : Nat) :=
  if d = 0 then j else cumulative (d-1) + (if j = 0 then 0 else j-2)

-- Exhibit a full-width position for each number in the count. The stateless
-- positions come first, followed by increasing positive depths.
theorem covers (d i : Nat) (hi : i < cumulative d) :
    ∃ b j, b ≤ d ∧ full b j ∧ ordinal b j = i := by
  induction d with
  | zero =>
    exact ⟨0, i, Nat.le_refl _, (positions 0 i).mpr (by simpa [cumulative] using hi), rfl⟩
  | succ d ih =>
    by_cases prior : i < cumulative d
    · obtain ⟨b, j, hb, hj, e⟩ := ih prior
      exact ⟨b, j, by omega, hj, e⟩
    · rw [cumulative] at hi
      by_cases first : i = cumulative d
      · exact ⟨d+1, 0, Nat.le_refl _, (positions _ _).mpr (by simp), by simp [ordinal, first]⟩
      · refine ⟨d+1, i - cumulative d + 2, Nat.le_refl _, (positions _ _).mpr ?_, ?_⟩
        · simp; omega
        · simp [ordinal]; omega

-- A fixed-length enumeration. Endianness here only chooses the order in
-- which arbitrary payload prefixes are enumerated.
def bytes : Nat → Nat → List Byte
| 0, _ => []
| n+1, p => ⟨p%256, Nat.mod_lt _ (by decide)⟩ :: bytes n (p/256)

def value : List Byte → Nat
| [] => 0
| b::bs => b.val + 256*value bs

theorem sizeBytes (n p : Nat) : (bytes n p).length = n := by
  induction n generalizing p with
  | zero => rfl
  | succ n ih => simp [bytes, ih]

theorem decode (n p : Nat) (hp : p < 256^n) : value (bytes n p) = p := by
  induction n generalizing p with
  | zero => simp [bytes, value] at *; omega
  | succ n ih =>
    rw [Nat.pow_succ] at hp
    rw [bytes, value, ih _ ((Nat.div_lt_iff_lt_mul (by decide)).mpr hp)]
    exact (Nat.add_comm _ _).trans (Nat.div_add_mod _ _)

def prior (d j : Nat) : List Byte :=
  List.replicate (total ((schedule d).take j)) 0

private theorem skip (ws rest : List Nat) (log : List (List Byte)) :
    ∃ history, run (start (ws ++ rest), log) (List.replicate (total ws) 0) =
      (start rest, history) := by
  induction ws generalizing log with
  | nil => exact ⟨log,rfl⟩
  | cons n ws ih =>
    let zs := List.replicate n (0 : Byte)
    have step := wholeField zs 0 [] (ws ++ rest) log
    rw [show zs.length = n from List.length_replicate] at step
    have eq (s : State Byte) (a b : List Byte) :
        run s (a ++ b) = run (run s a) b := List.foldl_append
    rw [List.cons_append, start, total, ← List.replicate_append_replicate,
      List.replicate_succ, eq, step]
    exact ih _

-- A real prefix in the schedule, followed by a single zero, emits
-- exactly the chosen field with its final zero byte.
theorem reachable (d j p : Nat) (ok : full d j) :
    ∃ history, run (start (schedule d), []) (prior d j ++ (bytes 15 p ++ [0])) =
      (start ((schedule d).drop (j+1)), (bytes 15 p ++ [0]) :: history) := by
  obtain ⟨bound, e⟩ := List.getElem?_eq_some_iff.mp ok
  have split := List.take_append_drop j (schedule d)
  rw [List.drop_eq_getElem_cons bound, e] at split
  obtain ⟨log, eq⟩ := skip ((schedule d).take j) (15 :: (schedule d).drop (j+1)) []
  rw [split] at eq
  have join (s : State Byte) (a b : List Byte) :
      run s (a ++ b) = run (run s a) b := List.foldl_append
  refine ⟨log, ?_⟩
  rw [join, prior, eq, start]
  have h := wholeField (bytes 14 (p/256) ++ [0]) (bytes 15 p).head! []
    ((schedule d).drop (j+1)) log
  rw [List.length_append, sizeBytes] at h
  exact h

structure Event where
  indicator : Nat
  number : Nat
  data : List Byte

-- The deterministic response to the next zero can see only the reader's
-- saved state. The contract is required only on the witnesses above.
theorem fixedBits (bits : Nat) (save : List Byte → Nat) (emitZero : Nat → Event)
    (fits : ∀ input, save input < 2^bits)
    (correct : ∀ d ≤ 255, ∀ j, full d j → ∀ p < 256^15,
      emitZero (save (⟨255-d, by omega⟩ :: (prior d j ++ bytes 15 p))) =
        ⟨255-d, j, bytes 15 p ++ [0]⟩) :
    136 ≤ bits := by
  have many : ∀ i : Nat, ∃ d j, i < 41416 → d ≤ 255 ∧ full d j ∧ ordinal d j = i := by
    intro i
    by_cases hi : i < 41416
    · rw [← positionCount] at hi
      obtain ⟨d, j, witness⟩ := covers 255 i hi
      exact ⟨d,j,fun _ => witness⟩
    · exact ⟨0,0,fun lt => False.elim (hi lt)⟩
  let d (i : Nat) := Classical.choose (many i)
  let j (i : Nat) := Classical.choose (Classical.choose_spec (many i))
  let encode (i p : Nat) :=
    save (⟨255-d i, by omega⟩ :: (prior (d i) (j i) ++ bytes 15 p))
  let read (s : Nat) :=
    let out := emitZero s
    (ordinal (255-out.indicator) out.number, value (out.data.take 15))
  have emits : ∀ i < 41416, ∀ p < 256^15, read (encode i p) = (i,p) := by
    intro i hi p hp
    have a : d i ≤ 255 ∧ full (d i) (j i) ∧ ordinal (d i) (j i) = i :=
      Classical.choose_spec (Classical.choose_spec (many i)) hi
    have take : (bytes 15 p ++ [0]).take 15 = bytes 15 p := by
      rw [List.take_append_of_le_length (by simp [sizeBytes])]
      exact List.take_of_length_le (by simp [sizeBytes])
    dsimp [read, encode]
    rw [correct (d i) a.1 _ a.2.1 p hp]
    simp only [Nat.sub_sub_self a.1, a.2.2, take, decode _ _ hp]
  have bound := Necessity.lower 41416 (256^15) (2^bits) (by decide) encode read
    (fun _ _ _ _ => fits _) emits
  apply Nat.le_of_not_gt
  intro low
  have le := Nat.pow_le_pow_right (by decide : 0 < 2) (show bits ≤ 135 by omega)
  have lt : 2^135 < 41416 * 256^15 := by decide
  exact Nat.not_le.mpr lt (Nat.le_trans bound le)

#print axioms positions
#print axioms positionCount
#print axioms covers
#print axioms decode
#print axioms reachable
#print axioms fixedBits
end Labelled
