/- A height-k block has 2^k packet ranks. Only digests at the block
   roots and above are stored, excluding the global root. The total maps
   used in Index have a common dummy extension at out-of-layout lengths.
   All bounds below count logical bytes for the indicated read policy. -/
import Index

namespace RootCommit.Merkle

variable {H : Type} (h : Hash H)

-- Retain all non-root nodes whose subtree contains a whole block.
-- For k >= d the entire tree forms a single block, with no stored hashes.
def Retained (d k : Nat) (z : Pos) : Prop := z ≠ [] ∧ z.length ≤ d - k

instance (d k : Nat) (z : Pos) : Decidable (Retained d k z) := by
  unfold Retained
  infer_instance

def StoredOutside (p : Pos) (k : Nat) (c target : Cache H) : Prop :=
  ∀ z, ¬ On p z → Retained p.length k z → c z = target z

-- raw may contain any value at the cursor. A recomputed subtree that
-- contains that value is replaced during overlay, never used as a sibling
-- on the path authenticating the cursor.
def mixed (d k : Nat) (c : Cache H) (raw : Ranks) : Cache H :=
  fun z => if Retained d k z then c z else canonical h raw d z

variable {k : Nat} {p q : Pos} {a raw : Ranks} {c : Cache H}

theorem mixedOutside
    (stored : StoredOutside p k c (canonical h a p.length))
    (plain : ∀ z, z ≠ p → raw z = a z) :
    Outside p (mixed h p.length k c raw) (canonical h a p.length) := by
  intro z off
  unfold mixed
  split
  · exact stored z off ‹_›
  · have same : (fun r => raw (z ++ r)) = (fun r => a (z ++ r)) := by
      funext r
      exact plain _ (fun eq => off ⟨r, eq.symm⟩)
    unfold canonical
    rw [same]

theorem blockPath
    (stored : StoredOutside p k c (canonical h a p.length))
    (plain : ∀ z, z ≠ p → raw z = a z) :
    (siblings p).map (mixed h p.length k c raw) = path h a p :=
  restartPath h (mixedOutside h stored plain)

-- The overlay is a mathematical view. The only digest repairs needed
-- before moving the cursor are retained entries along its path. Packet
-- normalization and durability ordering are separate obligations.
theorem blockOverlay
    (stored : StoredOutside p k c (canonical h a p.length))
    (plain : ∀ z, z ≠ p → raw z = a z) (same : q.length = p.length) :
    let m := mixed h p.length k c raw
    let fixed := overlay h m p (a p) ((siblings p).map m)
    fixed = canonical h a p.length ∧
    Outside q fixed (canonical h a q.length) ∧
    (siblings q).map fixed = path h a q :=
  nextPath h (mixedOutside h stored plain) same

-- Splitting after the top t levels yields the path through the block
-- index. The remaining sibling subtrees all lie within the selected block.
theorem upperSiblings (p : Pos) (t : Nat) :
    (siblings p).take t = siblings (p.take t) := by
  induction p generalizing t with
  | nil => simp [siblings]
  | cons b p ih =>
    cases t with
    | zero => rfl
    | succ t => simp only [siblings, List.take_succ_cons, ← List.map_take, ih]

theorem lowerLocal {z : Pos} {t : Nat} (mem : z ∈ siblings p) (low : t < z.length) :
    z.take t = p.take t := by
  induction p generalizing z t with
  | nil => simp [siblings] at mem
  | cons b p ih =>
    rw [siblings, List.mem_cons, List.mem_map] at mem
    rcases mem with rfl | ⟨w, hw, rfl⟩
    · cases t with
      | zero => rfl
      | succ t => simp at low
    · cases t with
      | zero => rfl
      | succ t => simp [ih hw (Nat.lt_of_succ_lt_succ low)]

-- All descendant packet positions accessed to reconstruct a lower sibling
-- are in the selected block. No unrelated packet block must be fetched.
theorem lowerDescendant {z : Pos} {t : Nat} (mem : z ∈ siblings p)
    (low : t < z.length) (r : Pos) :
    (z ++ r).take t = p.take t :=
  (List.take_append_of_le_length (Nat.le_of_lt low)).trans (lowerLocal mem low)

-- Two children and all their retained descendants, excluding the root.
def retainedNodes : Nat → Nat
| 0 => 0
| t+1 => 2 * (1 + retainedNodes t)

theorem retainedCount (t : Nat) : retainedNodes t + 2 = 2^(t+1) := by
  induction t with
  | zero => rfl
  | succ t ih =>
    rw [retainedNodes, Nat.pow_succ, ← ih]
    omega

def blockPos (p : Pos) (k : Nat) := p.take (p.length - k)

theorem blockLength (p : Pos) (k : Nat) : (blockPos p k).length = p.length - k :=
  List.length_take_of_le (Nat.sub_le _ _)

private theorem siblingDepth {z : Pos} (mem : z ∈ siblings p) :
    z.length ≤ p.length := by
  induction p generalizing z with
  | nil => simp [siblings] at mem
  | cons b p ih =>
    rw [siblings, List.mem_cons, List.mem_map] at mem
    rcases mem with rfl | ⟨w, hw, rfl⟩
    · simp
    · exact Nat.succ_le_succ (ih hw)

-- For an upper sibling the full overlay tests the same prefix as a
-- block-level overlay. Thus the single saved digest lies on the cursor.
theorem upperHit (p q : Pos) (k : Nat) (same : q.length = p.length) :
    overlap p (blockPos q k) = overlap (blockPos p k) (blockPos q k) := by
  unfold overlap
  congr 1
  apply List.filter_congr
  intro z mem
  have bound := siblingDepth mem
  rw [blockLength, same] at bound
  rw [Bool.eq_iff_iff, List.isPrefixOf_iff_prefix, List.isPrefixOf_iff_prefix,
    List.prefix_iff_eq_take, List.prefix_iff_eq_take, blockPos, List.take_take,
    Nat.min_eq_left bound]

-- This read policy fetches each touched block once and uses a 4-byte
-- cursor. For a distinct block, one sibling in its upper proof is rebuilt
-- from the cursor overlay. Duplicated off-cursor siblings may be read twice.
def readBudget (p q : Pos) (k : Nat) :=
  let t := p.length - k
  let perBlock := 33 * 2^(p.length - t)
  let initial := 4 + perBlock + 32 * ((siblings p).take t).length
  if blockPos p k = blockPos q k then initial
  else initial + perBlock +
    32 * (((siblings q).take t).length - overlap p (blockPos q k))

theorem blockBudget (p q : Pos) (k : Nat) (same : q.length = p.length)
    (fits : k ≤ p.length) :
    let t := p.length - k
    let first := 4 + 33 * 2^k + 32 * t
    readBudget p q k = if blockPos p k = blockPos q k then first
      else first + 33 * 2^k + 32 * (t - 1) := by
  have equal : (blockPos q k).length = (blockPos p k).length := by
    rw [blockLength, blockLength, same]
  have upper : ∀ r : Pos, r.length = p.length →
      ((siblings r).take (p.length - k)).length = p.length - k := by
    intro r len
    rw [upperSiblings, siblingsLength, List.length_take_of_le (by omega)]
  simp only [readBudget, upper p rfl, upper q same, Nat.sub_sub_self fits,
    upperHit p q k same, fork _ _ equal]
  split <;> rfl

theorem budgetAtTen (hp : p.length = 27) (hq : q.length = 27) :
    32 * retainedNodes (27 - 10) = 8388544 ∧
    readBudget p q 10 = (if blockPos p 10 = blockPos q 10 then 34340 else 68644) ∧
    readBudget p q 10 ≤ 68644 := by
  have eq := blockBudget p q 10 (hq.trans hp.symm) (by omega)
  rw [hp] at eq
  rw [eq]
  split <;> decide

#print axioms lowerDescendant
#print axioms upperHit
#print axioms retainedCount
#print axioms blockBudget
#print axioms budgetAtTen

#print axioms mixedOutside
#print axioms blockPath
#print axioms blockOverlay
#print axioms upperSiblings
#print axioms lowerLocal
end RootCommit.Merkle
