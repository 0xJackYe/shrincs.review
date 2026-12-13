/- A host intent is a list of possible canonical ranks. Its bytes never
   confer authority. Only a successful opening against the current trusted
   device root selects a candidate. All claims concern a single fixed packet. -/
import Counters

namespace RootCommit
open PackedState

def intent (n x i : Nat) := x + 257^n * (i+1)

-- A zero tag denotes a canonical rank. A nonzero tag names the digit
-- to increment in the OLD rank. This is a distinct format from Journal.
def candidates (n w : Nat) : List Nat :=
  let x := w % 257^n
  let t := w / 257^n
  if t = 0 then [x]
  else match reserve 257 n x (t-1) with
    | none => []
    | some (_, y) => [x, y]

def recover (n w : Nat) (opens : Nat → Bool) : Option Nat :=
  match (candidates n w).filter opens with
  | [v] => some v
  | _ => none

variable {n x y i s w : Nat}

theorem canonicalRecord (hx : x < 257^n) : candidates n x = [x] := by
  simp [candidates, Nat.div_eq_of_lt hx, Nat.mod_eq_of_lt hx]

theorem inspect (ok : reserve 257 n x i = some (s,y)) :
    x < 257^n ∧ i < n ∧ s = digit 257 x i ∧ y = x + 257^i ∧ x < y ∧
    y < 257^n ∧ digit 257 y i = s+1 := by
  unfold reserve at ok
  split at ok
  · rename_i good
    obtain ⟨hx, hi, live⟩ := good
    simp only [Option.some.injEq, Prod.mk.injEq] at ok
    obtain ⟨rfl, rfl⟩ := ok
    have adv := step (by decide) hx hi live
    have change := adv.2 i
    rw [if_pos rfl] at change
    exact ⟨hx, hi, rfl, rfl, Nat.lt_add_of_pos_right (Nat.pow_pos (by decide)),
      adv.1, change⟩
  · contradiction

theorem prepared (ok : reserve 257 n x i = some (s,y)) :
    candidates n (intent n x i) = [x,y] := by
  have hx := (inspect ok).1
  have pos : 0 < 257^n := Nat.pow_pos (by decide)
  simp [candidates, intent, Nat.add_mul_mod_self_left, Nat.add_mul_div_left _ _ pos,
    Nat.mod_eq_of_lt hx, Nat.div_eq_of_lt hx, ok]

theorem fits (ok : reserve 257 32 x i = some (s,y)) :
    intent 32 x i < 256^33 := by
  have hx := (inspect ok).1
  have hi := (inspect ok).2.1
  have bound : 33 * 257^32 ≤ 256^33 := by decide
  have mult := Nat.mul_le_mul_left (257^32) (show i+1 ≤ 32 by omega)
  unfold intent
  omega

-- Binding only on opening candidates actually considered at this position.
-- There is no global injectivity assumption on a fixed-length hash function.
def Sound (n w current : Nat) (opens : Nat → Bool) : Prop :=
  ∀ z ∈ candidates n w, opens z = true → z = current

theorem recoveredIsCurrent {opens : Nat → Bool} {z : Nat}
    (h : Sound n w x opens) (ok : recover n w opens = some z) : z = x := by
  unfold recover at ok
  split at ok
  · rename_i _ eq
    cases ok
    have mem : z ∈ (candidates n w).filter opens := by rw [eq]; simp
    exact h z (List.mem_filter.mp mem).1 (List.mem_filter.mp mem).2
  · contradiction

def exactOpening (current z : Nat) : Bool := decide (z = current)

theorem plain (hx : x < 257^n) :
    recover n x (exactOpening x) = some x := by
  simp [recover, canonicalRecord hx, exactOpening]

theorem bothCuts (ok : reserve 257 n x i = some (s,y)) :
    recover n (intent n x i) (exactOpening x) = some x ∧
    recover n (intent n x i) (exactOpening y) = some y := by
  have lt := (inspect ok).2.2.2.2.1
  simp [recover, prepared ok, exactOpening, Nat.ne_of_lt lt, Nat.ne_of_gt lt]

theorem ambiguous (ok : reserve 257 n x i = some (s,y)) :
    recover n (intent n x i) (fun _ => true) = none := by
  simp [recover, prepared ok]

theorem unavailable : recover n w (fun _ => false) = none := by
  have empty (xs : List Nat) : xs.filter (fun _ => false) = [] := by
    induction xs with
    | nil => rfl
    | cons a xs ih => simp [ih]
  simp [recover, empty]

#print axioms inspect
#print axioms prepared
#print axioms fits
#print axioms recoveredIsCurrent
#print axioms bothCuts
#print axioms ambiguous
#print axioms unavailable
end RootCommit
