/- Serial history at one packet. The current rank is a specification ghost
   for what the trusted root commits to, never an extra device register.
   Logs are observers only. A call means the start of cryptographic use.
   No code in this model performs cryptography. -/
import Intent

namespace RootCommit
open PackedState

inductive Phase
| cold
| staged (i s y : Nat)
| written (i s : Nat)
| armed (i s : Nat)

open Phase
abbrev Log := List (Nat × Nat)

-- Atomic writes appear as complete events. A cut during a write resolves
-- to either adjacent state. A durable write consumes its slot even
-- before the reply arrives. Restart erases all volatile authorization.
inductive Run (n origin : Nat) : Nat → Nat → Phase → Log → Log → Prop
| init (valid : origin < 257^n) : Run n origin origin origin cold [] []
| stage {x w i s y : Nat} {cs us : Log}
    (prior : Run n origin x w cold cs us)
    (read : recover n w (exactOpening x) = some x)
    (ok : reserve 257 n x i = some (s,y)) :
    Run n origin x (intent n x i) (staged i s y) cs us
| commit {x i s y : Nat} {cs us : Log}
    (prior : Run n origin x (intent n x i) (staged i s y) cs us) :
    Run n origin y (intent n x i) (written i s) ((i,s)::cs) us
-- Only a positive durable acknowledgement in this uninterrupted operation
-- can promote written to armed. A missing or uncertain reply interrupts it.
| ack {x w i s : Nat} {cs us : Log}
    (prior : Run n origin x w (written i s) cs us) :
    Run n origin x w (armed i s) cs us
| invoke {x w i s : Nat} {cs us : Log}
    (prior : Run n origin x w (armed i s) cs us) :
    Run n origin x w cold cs ((i,s)::us)
| interrupt {x w : Nat} {p : Phase} {cs us : Log}
    (prior : Run n origin x w p cs us) :
    Run n origin x w cold cs us
| normalize {x w : Nat} {cs us : Log}
    (prior : Run n origin x w cold cs us)
    (read : recover n w (exactOpening x) = some x) :
    Run n origin x x cold cs us

def status (n x : Nat) (cs us : Log) : Phase → Prop
| cold => True
| staged i s y => reserve 257 n x i = some (s,y)
| written i s => (i,s) ∈ cs ∧ (i,s) ∉ us
| armed i s => (i,s) ∈ cs ∧ (i,s) ∉ us

structure Good (n origin x w : Nat) (p : Phase) (cs us : Log) : Prop where
  durable : History 257 n origin x cs
  available : recover n w (exactOpening x) = some x
  unique : us.Nodup
  included : us ⊆ cs
  volatile : status n x cs us p

variable {n origin x w : Nat} {p : Phase} {cs us : Log}

theorem invariant (h : Run n origin x w p cs us) : Good n origin x w p cs us := by
  induction h with
  | init ok => exact ⟨History.start ok, plain ok, List.nodup_nil, fun _ a => a, trivial⟩
  | stage _ _ ok ih =>
    exact ⟨ih.durable, (bothCuts ok).1, ih.unique, ih.included, ok⟩
  | @commit x i s y cs us _ ih =>
    have ok : reserve 257 n x i = some (s,y) := ih.volatile
    have extended := History.commit ih.durable ok
    have fresh := (List.nodup_cons.mp (no_reuse (by decide) extended).2.1).1
    exact ⟨extended, (bothCuts ok).2, ih.unique,
      fun _ hz => List.mem_cons_of_mem _ (ih.included hz),
      List.mem_cons_self, fun hu => fresh (ih.included hu)⟩
  | ack _ ih =>
    exact ⟨ih.durable, ih.available, ih.unique, ih.included, ih.volatile⟩
  | @invoke x w i s cs us _ ih =>
    have auth : (i,s) ∈ cs ∧ (i,s) ∉ us := ih.volatile
    refine ⟨ih.durable, ih.available, List.nodup_cons.mpr ⟨auth.2, ih.unique⟩, ?_, trivial⟩
    intro z hz
    rcases List.mem_cons.mp hz with rfl | tail
    · exact auth.1
    · exact ih.included tail
  | interrupt _ ih => exact ⟨ih.durable, ih.available, ih.unique, ih.included, trivial⟩
  | normalize _ _ ih =>
    exact ⟨ih.durable, plain (no_reuse (by decide) ih.durable).1,
      ih.unique, ih.included, trivial⟩

theorem neverTwice (h : Run n origin x w p cs us) :
    cs.Nodup ∧ us.Nodup ∧ ∀ i s, (i,s) ∈ us → s < digit 257 x i := by
  have good := invariant h
  have past := no_reuse (by decide) good.durable
  exact ⟨past.2.1, good.unique, fun i s used => (past.2.2 i s (good.included used)).2.2⟩

-- If the device advanced even though the acknowledgement was lost,
-- every new reservation is different from that committed pair.
theorem cannotReissue (h : Run n origin x w p cs us)
    {i s y : Nat} (ok : reserve 257 n x i = some (s,y)) : (i,s) ∉ cs := by
  have full := History.commit (invariant h).durable ok
  exact (List.nodup_cons.mp (no_reuse (by decide) full).2.1).1

theorem recoveredWithoutPermit (h : Run n origin x w p cs us) :
    recover n w (exactOpening x) = some x ∧ Run n origin x x cold cs us :=
  ⟨(invariant h).available, Run.normalize (Run.interrupt h) (invariant h).available⟩

theorem terminalPersists (h : Run n origin x w p cs us) {i : Nat}
    (last : (i,255) ∈ cs) : reserve 257 n x i = none := by
  have gt := (no_reuse (by decide) (invariant h).durable).2.2 i 255 last
  have lt : digit 257 x i < 257 := by
    rw [digit_formula]
    exact Nat.mod_lt _ (by decide)
  exact reject_terminal (by omega)

#print axioms invariant
#print axioms neverTwice
#print axioms cannotReissue
#print axioms recoveredWithoutPermit
#print axioms terminalPersists
end RootCommit
