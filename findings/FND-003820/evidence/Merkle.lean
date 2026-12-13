/- Ordered Merkle openings. Positions are fixed-length bit strings, most
   significant direction first. Siblings are listed root first here, so
   evaluation hashes the leaf before walking back up, as in the wire fold. -/
import Wallet

namespace RootCommit.Merkle
open PackedState

abbrev Pos := List Bool
abbrev Ranks := Pos → Nat

def below (a : Ranks) (b : Bool) : Ranks := fun p => a (b :: p)
def change (a : Ranks) (p : Pos) (y : Nat) : Ranks := fun q => if q = p then y else a q

variable {H : Type}
structure Hash (H : Type) where
  leaf : Nat → H
  pair : H → H → H

variable (h : Hash H)

def tree (a : Ranks) : Nat → H
| 0 => h.leaf (a [])
| d+1 => h.pair (tree (below a false) d) (tree (below a true) d)

def path (a : Ranks) : Pos → List H
| [] => []
| b::p => tree h (below a (!b)) p.length :: path (below a b) p

def join (b : Bool) (node sibling : H) :=
  if b then h.pair sibling node else h.pair node sibling

def fold (x : Nat) : Pos → List H → H
| [], _ => h.leaf x
| _::_, [] => h.leaf x  -- length mismatches are rejected before folding
| b::p, sib::ss => join h b (fold x p ss) sib

theorem pathLength (a : Ranks) (p : Pos) : (path h a p).length = p.length := by
  induction p generalizing a with
  | nil => rfl
  | cons _ _ ih => simp [path, ih]

theorem reconstruct (a : Ranks) (p : Pos) :
    fold h (a p) p (path h a p) = tree h a p.length := by
  induction p generalizing a with
  | nil => rfl
  | cons b p ih =>
    have sub := ih (below a b)
    change fold h (a (b::p)) p _ = _ at sub
    rw [path, fold, sub]
    cases b <;> rfl

theorem sameSide (a : Ranks) (b : Bool) (p : Pos) (y : Nat) :
    below (change a (b::p) y) b = change (below a b) p y := by
  funext q
  simp [below, change]

theorem otherSide (a : Ranks) (b : Bool) (p : Pos) (y : Nat) :
    below (change a (b::p) y) (!b) = below a (!b) := by
  funext q
  cases b <;> simp [below, change]

-- Every sibling used to authenticate the old packet remains correct.
theorem pathPreserved (a : Ranks) (p : Pos) (y : Nat) :
    path h (change a p y) p = path h a p := by
  induction p generalizing a with
  | nil => rfl
  | cons b p ih => rw [path, otherSide, sameSide, ih, path]

theorem replacement (a : Ranks) (p : Pos) (y : Nat) :
    fold h y p (path h a p) = tree h (change a p y) p.length := by
  have eq := reconstruct h (change a p y) p
  rw [pathPreserved, show change a p y p = y by simp [change]] at eq
  exact eq

-- Local collision exclusion only for the two actual inputs at each
-- compared node. No global injectivity of a finite hash is assumed.
def Clear (a : Ranks) (x : Nat) : Pos → List H → Prop
| [], [] => h.leaf x = h.leaf (a []) → x = a []
| b::p, sib::ss =>
  let c := fold h x p ss
  let v := tree h (below a b) p.length
  let u := tree h (below a (!b)) p.length
  (join h b c sib = join h b v u → c = v ∧ sib = u) ∧
    Clear (below a b) x p ss
| _, _ => False

theorem opening {a : Ranks} {x : Nat} {p : Pos} {ss : List H}
    (clear : Clear h a x p ss) (matchesRoot : fold h x p ss = tree h a p.length) :
    x = a p ∧ ss = path h a p := by
  induction p generalizing a ss with
  | nil =>
    cases ss with
    | nil => exact ⟨clear matchesRoot, rfl⟩
    | cons => exact False.elim clear
  | cons b p ih =>
    cases ss with
    | nil => exact False.elim clear
    | cons sib rest =>
      rw [Clear] at clear
      have top : tree h a (b::p).length =
          join h b (tree h (below a b) p.length) (tree h (below a (!b)) p.length) := by
        cases b <;> rfl
      rw [top, fold] at matchesRoot
      obtain ⟨sub, sibling⟩ := clear.1 matchesRoot
      obtain ⟨old, tail⟩ := ih clear.2 sub
      exact ⟨old, by rw [path, sibling, tail]⟩

variable [DecidableEq H]

def accepts (root : H) (p : Pos) (ss : List H) (x : Nat) :=
  decide (ss.length = p.length ∧ fold h x p ss = root)

-- Connect the real filter, root replacement, and the serial wallet history.
theorem checkedUpdate {n w x i s y : Nat} {a : Pos → Frame} {start : Pos → Nat}
    {p : Pos} {ss : List H}
    (hist : Wallet n start a)
    (binding : ∀ z ∈ candidates n w, Clear h (fun q => (a q).rank) z p ss)
    (read : recover n w (accepts h (tree h (fun q => (a q).rank) p.length) p ss) = some x)
    (ok : reserve 257 n x i = some (s,y)) :
    let ranks : Ranks := fun q => (a q).rank
    x = ranks p ∧ ss = path h ranks p ∧
    (i,s) ∉ (a p).committed ∧ (i,s) ∉ (a p).used ∧
    fold h y p ss = tree h (change ranks p y) p.length ∧
    (∀ q, q ≠ p → change ranks p y q = ranks q) ∧
    (∀ j, digit 257 y j = if j = i then digit 257 x j + 1 else digit 257 x j) := by
  let ranks : Ranks := fun q => (a q).rank
  let good := accepts h (tree h ranks p.length) p ss
  have selected : x ∈ (candidates n w).filter good := by
    change recover n w good = some x at read
    unfold recover at read
    split at read
    · rename_i _ eq
      cases read
      rw [eq]
      simp
    · contradiction
  obtain ⟨mem, accept⟩ := List.mem_filter.mp selected
  have matchRoot := (of_decide_eq_true accept).2
  obtain ⟨old, proof⟩ := opening h (binding x mem) matchRoot
  have exactStep : reserve 257 n (a p).rank i = some (s,y) := old ▸ ok
  have fresh := cannotReissue (projects hist p) exactStep
  have adv := ok
  unfold reserve at adv
  split at adv
  · rename_i valid
    obtain ⟨hx, hi, live⟩ := valid
    have delta := (step (by decide) hx hi live).2
    refine ⟨old, proof, fresh, fun used => fresh ((invariant (projects hist p)).included used),
      ?_, ?_, ?_⟩
    · rw [proof]
      exact replacement h ranks p y
    · intro q diff
      exact if_neg diff
    · rw [(inspect ok).2.2.2.1]
      intro j
      rw [delta]
      by_cases e : i = j
      · simp [e]
      · simp [e, Ne.symm e]
  · contradiction

#print axioms pathLength
#print axioms reconstruct
#print axioms pathPreserved
#print axioms replacement
#print axioms opening
#print axioms checkedUpdate
end RootCommit.Merkle
