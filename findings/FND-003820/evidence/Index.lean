/- Positions are absolute root-to-node bit strings. Cache validity is
   conditional on faithful storage of entries off the last selected path.
   It is an availability condition only. Every read must still authenticate. -/
import Merkle

namespace RootCommit.Merkle

variable {H : Type} (h : Hash H)
abbrev Cache (H : Type) := Pos → H

def canonical (a : Ranks) (d : Nat) : Cache H :=
  fun z => tree h (fun q => a (z ++ q)) (d - z.length)

def On (p z : Pos) : Prop := ∃ tail, p = z ++ tail

def Outside (p : Pos) (c target : Cache H) : Prop :=
  ∀ z, ¬ On p z → c z = target z

def siblings : Pos → List Pos
| [] => []
| b::p => [!b] :: (siblings p).map (fun z => b::z)

theorem canonicalPath (a : Ranks) (p : Pos) :
    (siblings p).map (canonical h a p.length) = path h a p := by
  induction p generalizing a with
  | nil => rfl
  | cons b p ih =>
    rw [siblings, List.map_cons, List.map_map, path, ← ih]
    congr 1
    · simp [canonical, below]

theorem offPath {p z : Pos} (mem : z ∈ siblings p) : ¬ On p z := by
  induction p generalizing z with
  | nil => simp [siblings] at mem
  | cons b p ih =>
    rw [siblings, List.mem_cons, List.mem_map] at mem
    rcases mem with rfl | ⟨w, hw, rfl⟩
    · rintro ⟨t, e⟩
      cases b <;> simp at e
    · rintro ⟨t, e⟩
      exact ih hw ⟨t, (List.cons.inj e).2⟩

-- After a root change, a formerly correct cache can be stale only
-- at prefixes of the changed packet. This holds for repeated advances.
theorem staysOutside {p : Pos} {a : Ranks} {c : Cache H} (y : Nat)
    (valid : Outside p c (canonical h a p.length)) :
    Outside p c (canonical h (change a p y) p.length) := by
  intro z off
  rw [valid z off]
  have sub : (fun q => change a p y (z ++ q)) = (fun q => a (z ++ q)) := by
    funext q
    exact if_neg (fun eq => off ⟨q, eq.symm⟩)
  unfold canonical
  rw [sub]

theorem restartPath {p : Pos} {a : Ranks} {c : Cache H}
    (valid : Outside p c (canonical h a p.length)) :
    (siblings p).map c = path h a p := by
  rw [← canonicalPath]
  apply List.map_congr_left
  exact fun z mem => valid z (offPath mem)

-- The operation can be interrupted after ANY subset of path entries.
-- Values written to these entries do not affect the restart path.
theorem interruptedRepair {p : Pos} {a : Ranks} {c partialCache : Cache H}
    (valid : Outside p c (canonical h a p.length))
    (onlyPath : ∀ z, ¬ On p z → partialCache z = c z) :
    (siblings p).map partialCache = path h a p :=
  restartPath h (fun z off => (onlyPath z off).trans (valid z off))

-- Only after all stale path hashes are repaired can the cursor move.
theorem readyToSwitch {p : Pos} {a : Ranks} {fixed : Cache H}
    (outside : Outside p fixed (canonical h a p.length))
    (inside : ∀ z, On p z → fixed z = canonical h a p.length z)
    (q : Pos) (same : q.length = p.length) :
    fixed = canonical h a p.length ∧
    Outside q fixed (canonical h a q.length) ∧
    (siblings q).map fixed = path h a q := by
  have done : fixed = canonical h a p.length := by
    funext z
    by_cases hz : On p z
    · exact inside z hz
    · exact outside z hz
  have clean : Outside q fixed (canonical h a q.length) := by
    rw [done, same]
    exact fun _ _ => rfl
  exact ⟨done, clean, restartPath h clean⟩

-- Counting exactly how many of a distinct target's siblings lie on
-- the old cursor path also bounds the independent digest reads.
def overlap (p q : Pos) :=
  ((siblings q).filter (fun z => z.isPrefixOf p)).length

theorem fork (p q : Pos) (same : q.length = p.length) :
    overlap p q = if p = q then 0 else 1 := by
  induction q generalizing p with
  | nil => cases p <;> simp_all [overlap, siblings]
  | cons b q ih =>
    cases p with
    | nil => simp at same
    | cons c p =>
      have len := Nat.succ.inj same
      by_cases eq : c = b
      · subst c
        have next : overlap (b::p) (b::q) = overlap p q := by
          cases b <;> simp [overlap, siblings, List.isPrefixOf, List.filter_map,
            Function.comp_def]
        simpa [next] using ih p len
      · cases b <;> cases c <;> simp_all [overlap, siblings, List.isPrefixOf,
          List.filter_map, Function.comp_def]

-- For prefix z, the hash at z is just a partial fold of the cursor
-- opening, starting at the packet and stopping after reaching z.
def rebuilt (p : Pos) (x : Nat) (ss : List H) (z : Pos) : H :=
  fold h x (p.drop z.length) (ss.drop z.length)

theorem partialFold (a : Ranks) (z r : Pos) :
    rebuilt h (z ++ r) (a (z ++ r)) (path h a (z ++ r)) z =
      canonical h a (z ++ r).length z := by
  induction z generalizing a with
  | nil => simpa [rebuilt, canonical] using reconstruct h a r
  | cons b z ih =>
    simpa [rebuilt, canonical, path, below] using ih (below a b)

def overlay (c : Cache H) (p : Pos) (x : Nat) (ss : List H) : Cache H :=
  fun z => if z.isPrefixOf p then rebuilt h p x ss z else c z

-- One unmodified sibling path supplies every replacement value.
-- This statement includes a virtual root. The device root is only
-- compared, never rewritten during cache recovery.
theorem nextPath {a : Ranks} {p q : Pos} {c : Cache H}
    (valid : Outside p c (canonical h a p.length)) (same : q.length = p.length) :
    let fixed := overlay h c p (a p) ((siblings p).map c)
    fixed = canonical h a p.length ∧
    Outside q fixed (canonical h a q.length) ∧
    (siblings q).map fixed = path h a q := by
  rw [restartPath h valid]
  apply readyToSwitch h _ _ q same
  · intro z off
    have miss : ¬ z.isPrefixOf p := by
      intro on
      exact off (List.prefix_iff_exists_eq_append.mp (List.isPrefixOf_iff_prefix.mp on))
    rw [overlay, if_neg miss]
    exact valid z off
  · intro z on
    have hit : z.isPrefixOf p :=
      List.isPrefixOf_iff_prefix.mpr (List.prefix_iff_exists_eq_append.mpr on)
    rw [overlay, if_pos hit]
    obtain ⟨r, rfl⟩ := on
    exact partialFold h a z r

theorem siblingsLength (q : Pos) : (siblings q).length = q.length := by
  induction q with
  | nil => rfl
  | cons b q ih => simp [siblings, ih]

-- One marker, two packet reads, and sibling lookups excluding the
-- unique value supplied by the cursor overlay.
theorem switchedBytes (p q : Pos) (hp : p.length = 27) (hq : q.length = 27)
    (ne : p ≠ q) :
    4 + 2 * 33 + 32 * ((siblings p).length + ((siblings q).length - overlap p q)) =
      1766 := by
  rw [fork p q (hq.trans hp.symm), if_neg ne, siblingsLength, siblingsLength, hp, hq]

#print axioms partialFold
#print axioms nextPath
#print axioms switchedBytes
#print axioms canonicalPath
#print axioms offPath
#print axioms staysOutside
#print axioms restartPath
#print axioms interruptedRepair
#print axioms readyToSwitch
#print axioms fork
end RootCommit.Merkle
