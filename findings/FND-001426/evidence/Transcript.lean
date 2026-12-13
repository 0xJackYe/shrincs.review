import Init

/- The fixed-coins part of a finite classical decision tree.
   An address includes the function, seed, tweak and input. A path records
   every table read, including repeated addresses, and an arbitrary output.
   This lemma characterizes the set of whole tables giving that same path.
   It does not assert independence for quantum reads. -/
namespace ClassicalPath

inductive Tree (X Y Z : Type) where
  | done (result : Z)
  | read (atCell : X) (next : Y → Tree X Y Z)

variable {X Y Z : Type}

def trace (f : X → Y) : Tree X Y Z → List (X × Y) × Z
  | .done z => ([], z)
  | .read x next =>
    let t := trace f (next (f x))
    ((x, f x) :: t.1, t.2)

def agrees (g : X → Y) : List (X × Y) → Prop
  | [] => True
  | (x, y) :: xs => g x = y ∧ agrees g xs

theorem samePath (f g : X → Y) (t : Tree X Y Z) :
    trace g t = trace f t ↔ agrees g (trace f t).1 := by
  induction t with
  | done => simp [trace, agrees]
  | read x next ih =>
    by_cases hit : g x = f x
    · simp only [trace, Prod.mk.injEq, List.cons.injEq, hit,
        true_and, agrees]
      simpa only [Prod.ext_iff] using ih (f x)
    · simp [trace, agrees, hit]

end ClassicalPath
