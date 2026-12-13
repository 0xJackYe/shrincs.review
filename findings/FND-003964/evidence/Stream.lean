/- The event list is an external observer. Each width is recorded as
   the number of bytes before its last byte, so no empty field exists. -/
import Init

namespace Wire
variable {α : Type}

inductive Cursor (α : Type)
| field (left : Nat) (buf : List α) (later : List Nat)
| done
| bad

open Cursor
abbrev State (α : Type) := Cursor α × List (List α)

def start : List Nat → Cursor α
| [] => done
| n :: rest => field n [] rest

def push (s : State α) (x : α) : State α :=
  match s.1 with
  | field 0 bs ns => (start ns, (bs ++ [x]) :: s.2)
  | field (n+1) bs ns => (field n (bs ++ [x]) ns, s.2)
  | _ => (bad, s.2)

def run (s : State α) (xs : List α) : State α := xs.foldl push s

theorem chunks (parts : List (List α)) (s : State α) :
    parts.foldl run s = run s parts.flatten := by
  induction parts generalizing s with
  | nil => rfl
  | cons a parts ih =>
    rw [List.foldl_cons, ih]
    simp [run, List.foldl_append]

def total : List Nat → Nat
| [] => 0
| n :: ns => n + 1 + total ns

def remaining : Cursor α → Nat
| field n _ ns => n + 1 + total ns
| _ => 0

-- Exact completion on the width schedule, independently of any separate
-- content checks. Both truncation and extra data preclude completion.
theorem exactLength (xs : List α) (s : State α) :
    (run s xs).1 = done ↔ s.1 ≠ bad ∧ xs.length = remaining s.1 := by
  induction xs generalizing s with
  | nil =>
    rcases s with ⟨c, log⟩
    cases c <;> simp [run, remaining] <;> omega
  | cons a xs ih =>
    change (run (push s a) xs).1 = done ↔ _
    rw [ih]
    rcases s with ⟨c, log⟩
    cases c with
    | done | bad => simp [push, remaining]
    | field n bs ns =>
      cases n with
      | zero => cases ns <;> simp [push, start, remaining, total] <;> omega
      | succ k => simp [push, remaining] <;> omega

def safe : Cursor α → Prop
| field n bs ns => bs.length + n < 16 ∧ ∀ k ∈ ns, k < 16
| _ => True

theorem bounded (xs : List α) (s : State α) (h : safe s.1) :
    safe (run s xs).1 := by
  induction xs generalizing s with
  | nil => exact h
  | cons a xs ih =>
    change safe (run (push s a) xs).1
    apply ih
    rcases s with ⟨c, log⟩
    cases c with
    | done | bad => trivial
    | field n bs ns =>
      cases n with
      | zero =>
        cases ns with
        | nil => trivial
        | cons k ks =>
          simp [safe] at h
          simpa [push, start, safe] using h.2
      | succ n =>
        simp [safe] at h
        simp [push, safe]
        exact ⟨by omega, h.2⟩

theorem wholeField (xs : List α) (a : α) (bs : List α)
    (ns : List Nat) (log : List (List α)) :
    run (field xs.length bs ns, log) (a :: xs) =
    (start ns, (bs ++ (a :: xs)) :: log) := by
  induction xs generalizing a bs with
  | nil => rfl
  | cons b xs ih =>
    change run (field xs.length (bs ++ [a]) ns, log) (b :: xs) = _
    rw [ih]
    simp

-- A field is a head byte and a possibly empty tail.
def payload (v : α × List α) := v.1 :: v.2
def widths (vs : List (α × List α)) := vs.map fun v => v.2.length

theorem sameFields (vs : List (α × List α)) (log : List (List α)) :
    run (start (widths vs), log) (vs.map payload).flatten =
    (done, (vs.map payload).reverse ++ log) := by
  induction vs generalizing log with
  | nil => rfl
  | cons v vs ih =>
    rcases v with ⟨a, xs⟩
    change run (field xs.length [] (widths vs), log)
      ((a :: xs) ++ (vs.map payload).flatten) = _
    have h (s : State α) (u v : List α) : run s (u ++ v) = run (run s u) v :=
      List.foldl_append
    rw [h, wholeField, ih]
    simp [payload]

theorem refinement (vs : List (α × List α)) (parts : List (List α))
    (h : parts.flatten = (vs.map payload).flatten) :
    parts.foldl run (start (widths vs), []) = (done, (vs.map payload).reverse) := by
  rw [chunks, h, sameFields, List.append_nil]

#print axioms exactLength
#print axioms bounded
#print axioms refinement
end Wire
