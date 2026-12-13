/- A whole wallet with fixed packet identities. A step may affect only
   one packet. All others must already be canonical and idle. Device root
   binding, serialization, and the atomic old/new write model are premises. -/
import Recovery

namespace RootCommit
open PackedState Phase

structure Frame where
  rank : Nat
  word : Nat
  phase : Phase
  committed : Log
  used : Log

def Quiet (f : Frame) : Prop := f.word = f.rank ∧ f.phase = cold

def Local (n origin : Nat) (f : Frame) : Prop :=
  Run n origin f.rank f.word f.phase f.committed f.used

inductive Move (n : Nat) : Frame → Frame → Prop
| prepare {x w i s y : Nat} {cs us : Log}
    (ok : reserve 257 n x i = some (s,y)) :
    Move n ⟨x,w,cold,cs,us⟩ ⟨x,intent n x i,staged i s y,cs,us⟩
| commit {x i s y : Nat} {cs us : Log} :
    Move n ⟨x,intent n x i,staged i s y,cs,us⟩
      ⟨y,intent n x i,written i s,(i,s)::cs,us⟩
| ack {x w i s : Nat} {cs us : Log} :
    Move n ⟨x,w,written i s,cs,us⟩ ⟨x,w,armed i s,cs,us⟩
| call {x w i s : Nat} {cs us : Log} :
    Move n ⟨x,w,armed i s,cs,us⟩ ⟨x,w,cold,cs,(i,s)::us⟩
| clean {x w : Nat} {cs us : Log} :
    Move n ⟨x,w,cold,cs,us⟩ ⟨x,x,cold,cs,us⟩

variable {n o : Nat} {f g : Frame}

theorem project (prior : Local n o f) (step : Move n f g) : Local n o g := by
  cases step with
  | prepare ok => exact Run.stage prior (invariant prior).available ok
  | commit => exact Run.commit prior
  | ack => exact Run.ack prior
  | call => exact Run.invoke prior
  | clean => exact Run.normalize prior (invariant prior).available

-- The index type can be Fin (2^27). No need to enumerate all positions.
variable {I : Type} [DecidableEq I]
def put (a : I → Frame) (k : I) (v : Frame) (j : I) : Frame :=
  if j = k then v else a j

def restart (a : I → Frame) (j : I) : Frame := {a j with phase := cold}

inductive Wallet (n : Nat) (start : I → Nat) : (I → Frame) → Prop
| init (valid : ∀ j, start j < 257^n) :
    Wallet n start (fun j => ⟨start j,start j,cold,[],[]⟩)
| tick {a : I → Frame} {k : I} {v : Frame}
    (past : Wallet n start a)
    (others : ∀ j, j ≠ k → Quiet (a j))
    (step : Move n (a k) v) : Wallet n start (put a k v)
| cut {a : I → Frame} (past : Wallet n start a) : Wallet n start (restart a)

variable {start : I → Nat} {a : I → Frame}

theorem projects (h : Wallet n start a) (j : I) : Local n (start j) (a j) := by
  induction h with
  | init valid => exact Run.init (valid j)
  | @tick a k v _ _ step ih =>
    by_cases eq : j = k
    · subst k
      simpa [put] using project ih step
    · simpa [put, eq] using ih
  | cut _ ih => exact Run.interrupt ih

theorem onePending (h : Wallet n start a) {i j : I} (ne : i ≠ j) :
    Quiet (a i) ∨ Quiet (a j) := by
  induction h with
  | init => exact Or.inl ⟨rfl, rfl⟩
  | @tick a k v _ others _ _ =>
    by_cases eq : i = k
    · subst k
      exact Or.inr (by simpa [put, Ne.symm ne] using others j (Ne.symm ne))
    · exact Or.inl (by simpa [put, eq] using others i eq)
  | cut _ ih =>
    rcases ih with left | right
    · exact Or.inl ⟨left.1,rfl⟩
    · exact Or.inr ⟨right.1,rfl⟩

theorem afterCrash (h : Wallet n start a) (j : I) :
    (restart a j).phase = cold ∧
    recover n (restart a j).word (exactOpening (a j).rank) = some (a j).rank ∧
    (a j).committed.Nodup ∧ (a j).used.Nodup ∧
    ∀ i s, (i,s) ∈ (a j).used → s < digit 257 (a j).rank i :=
  ⟨rfl, (invariant (projects h j)).available, neverTwice (projects h j)⟩

-- Even if a different record was presented, a successful sound opening
-- cannot roll the next reservation back into a previously committed pair.
theorem freshOpening (h : Wallet n start a) (j : I)
    {w z i s y : Nat} {opens : Nat → Bool}
    (binding : Sound n w (a j).rank opens)
    (read : recover n w opens = some z) (ok : reserve 257 n z i = some (s,y)) :
    (i,s) ∉ (a j).committed ∧ (i,s) ∉ (a j).used := by
  have eq := recoveredIsCurrent binding read
  subst z
  have fresh := cannotReissue (projects h j) ok
  exact ⟨fresh, fun used => fresh ((invariant (projects h j)).included used)⟩

-- Reachable endpoints alone do not distinguish two executions that
-- happen to have the same state. Follow one specific restart through
-- any finite suffix of wallet moves, including further interruptions.
inductive Follows (n : Nat) (first : I → Frame) : (I → Frame) → Prop
| refl : Follows n first first
| tick {b : I → Frame} {k : I} {v : Frame}
    (prior : Follows n first b)
    (others : ∀ j, j ≠ k → Quiet (b j))
    (step : Move n (b k) v) : Follows n first (put b k v)
| cut {b : I → Frame} (prior : Follows n first b) :
    Follows n first (restart b)

-- A retired pair has no outstanding operation, even one that has yet
-- to observe the acknowledgement. The record below is a proof invariant.
def Inactive (q : Nat × Nat) : Phase → Prop
| cold => True
| staged i s _ | written i s | armed i s => q ≠ (i,s)

structure Abandoned (q : Nat × Nat) (f : Frame) : Prop where
  committed : q ∈ f.committed
  unused : q ∉ f.used
  inactive : Inactive q f.phase

variable {q : Nat × Nat} {b : I → Frame}

private theorem keepAbandoned (prior : Local n o f) (old : Abandoned q f)
    (step : Move n f g) : Abandoned q g := by
  cases step with
  | prepare ok =>
    refine ⟨old.committed, old.unused, ?_⟩
    intro eq
    subst q
    exact cannotReissue prior ok old.committed
  | commit =>
    exact ⟨List.mem_cons_of_mem _ old.committed, old.unused, old.inactive⟩
  | ack => exact ⟨old.committed, old.unused, old.inactive⟩
  | call =>
    refine ⟨old.committed, ?_, trivial⟩
    intro mem
    exact (List.mem_cons.mp mem).elim old.inactive old.unused
  | clean => exact ⟨old.committed, old.unused, trivial⟩

private theorem keepAlong (h : Wallet n start a) (j : I)
    (old : Abandoned q (a j)) (future : Follows n a b) :
    Wallet n start b ∧ Abandoned q (b j) := by
  induction future with
  | refl => exact ⟨h, old⟩
  | @tick b k v _ others step ih =>
    refine ⟨Wallet.tick ih.1 others step, ?_⟩
    by_cases eq : j = k
    · subst k
      simpa [put] using keepAbandoned (projects ih.1 j) ih.2 step
    · simpa [put, eq] using ih.2
  | cut _ ih =>
    exact ⟨Wallet.cut ih.1, ih.2.committed, ih.2.unused, trivial⟩

-- Starting at the actual restart is essential. Immediately before it,
-- an acknowledged but unused pair can still be called legitimately.
theorem abandonedForever (h : Wallet n start a) (j : I)
    (committed : q ∈ (a j).committed) (unused : q ∉ (a j).used)
    (future : Follows n (restart a) b) : Abandoned q (b j) :=
  (keepAlong (Wallet.cut h) j ⟨committed, unused, trivial⟩ future).2

theorem lostAckNeverInvoked (h : Wallet n start a) (j : I) {i s : Nat}
    (lost : (a j).phase = written i s)
    (future : Follows n (restart a) b) :
    (i,s) ∈ (b j).committed ∧ (i,s) ∉ (b j).used ∧ (b j).phase ≠ armed i s := by
  have status := (invariant (projects h j)).volatile
  rw [lost] at status
  have retired := abandonedForever h j status.1 status.2 future
  refine ⟨retired.committed, retired.unused, ?_⟩
  intro eq
  have inactive := retired.inactive
  rw [eq] at inactive
  exact inactive rfl

#print axioms abandonedForever
#print axioms lostAckNeverInvoked

#print axioms projects
#print axioms onePending
#print axioms afterCrash
#print axioms freshOpening
end RootCommit
