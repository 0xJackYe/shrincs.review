import Counters
import Budget

/- Extension of the compact packet to one pending reservation. A marker only
   records a past commit. It never authorizes another use of the retired slot.
   The format must be fixed and authenticated independently of the packet. -/
namespace PackedState

def rank (n w : Nat) := w % 257 ^ n
def tag (n w : Nat) := w / 257 ^ n
def marked (n y i phase : Nat) := y + 257 ^ n * (i + n * phase + 1)

/-- The whole packet is rejected for an out-of-range tag or for a marker naming
    a key with no previously committed slot. The validated result is the
    advanced rank to retain on settlement, with no slot or signing permit. -/
def settle (n phases w : Nat) : Option Nat :=
  let t := tag n w
  let y := rank n w
  if t = 0 ∨ (t ≤ n * phases ∧ 0 < digit 257 y ((t - 1) % n)) then
    some y
  else none

variable {n phases i phase y x w : Nat}

theorem fields (hy : y < 257 ^ n) (hi : i < n) :
    let w := marked n y i phase
    rank n w = y ∧ tag n w = i + n * phase + 1 ∧
    (tag n w - 1) % n = i ∧ (tag n w - 1) / n = phase := by
  have hn : 0 < n := by omega
  have hpos : 0 < 257 ^ n := Nat.pow_pos (by decide)
  simp [marked, rank, tag, Nat.add_mul_div_left _ _ hpos,
    Nat.div_eq_of_lt hy, Nat.mod_eq_of_lt hy, Nat.add_mul_div_left _ _ hn,
    Nat.div_eq_of_lt hi, Nat.mod_eq_of_lt hi]

theorem tag_range (hi : i < n) (hp : phase < phases) :
    i + n * phase + 1 ≤ n * phases := by
  have := Nat.mul_le_mul_left n hp
  rw [Nat.mul_succ] at this
  omega

theorem fits_mark (hy : y < 257 ^ n) (hi : i < n) (hp : phase < phases) :
    marked n y i phase < (n * phases + 1) * 257 ^ n := by
  rw [← Nat.div_lt_iff_lt_mul (Nat.pow_pos (by decide : 0 < 257))]
  change tag n (marked n y i phase) < n * phases + 1
  rw [(fields hy hi).2.1]
  exact Nat.lt_succ_of_le (tag_range hi hp)

theorem settle_mark (hy : y < 257 ^ n) (hi : i < n) (hp : phase < phases)
    (used : 0 < digit 257 y i) :
    settle n phases (marked n y i phase) = some y := by
  obtain ⟨hr, ht, hk, _⟩ := fields (phase := phase) hy hi
  unfold settle
  dsimp
  rw [hr, hk, ht, if_pos (Or.inr ⟨tag_range hi hp, used⟩)]

theorem commit_then_settle (valid : x < 257 ^ n) (hi : i < n)
    (hp : phase < phases) (live : digit 257 x i + 1 < 257) :
    let y := x + 257 ^ i
    settle n phases (marked n y i phase) = some y ∧
    digit 257 y i = digit 257 x i + 1 ∧
    (∀ j, i ≠ j → digit 257 y j = digit 257 x j) := by
  obtain ⟨hy, advance⟩ := step (by decide) valid hi live
  have eq := advance i
  rw [if_pos rfl] at eq
  exact ⟨settle_mark hy hi hp (by omega), eq, fun j h => by simp [advance j, h]⟩

theorem reject_bad_tag (bad : n * phases < tag n w) :
    settle n phases w = none := by
  unfold settle
  dsimp
  split
  · omega
  · rfl

theorem reject_unused (pending : 0 < tag n w)
    (unused : digit 257 (rank n w) ((tag n w - 1) % n) = 0) :
    settle n phases w = none := by
  simp [settle, unused, Nat.ne_of_gt pending]

theorem settled (ok : settle n phases w = some y) :
    y = rank n w ∧ y < 257 ^ n ∧ settle n phases y = some y := by
  unfold settle at ok
  dsimp at ok
  split at ok
  · cases ok
    have hy : rank n w < 257 ^ n := Nat.mod_lt _ (Nat.pow_pos (by decide))
    have idle : tag n (rank n w) = 0 := Nat.div_eq_of_lt hy
    have same : rank n (rank n w) = rank n w := Nat.mod_eq_of_lt hy
    exact ⟨rfl, hy, by simp [settle, idle, same]⟩
  · contradiction

theorem terminal_after_settle (valid : x < 257 ^ n) (hi : i < n)
    (hp : phase < phases) (last : digit 257 x i = 255) :
    settle n phases (marked n (x + 257 ^ i) i phase) = some (x + 257 ^ i) ∧
    reserve 257 n (x + 257 ^ i) i = none :=
  ⟨(commit_then_settle valid hi hp (by omega)).1, (last_slot valid hi (by omega)).2⟩

/-- A commit consumes the slot before publishing its marker. Settlement has
    no slot output, so reboot and completion have the same state transition. -/
inductive Journal (n phases origin : Nat) : Nat → List (Nat × Nat) → Prop
  | start (valid : origin < 257 ^ n) : Journal n phases origin origin []
  | commit {x y i s phase : Nat} {log : List (Nat × Nat)}
      (prior : Journal n phases origin x log) (idle : x < 257 ^ n)
      (allowed : phase < phases) (ok : reserve 257 n x i = some (s, y)) :
      Journal n phases origin (marked n y i phase) ((i, s) :: log)
  | finish {w y : Nat} {log : List (Nat × Nat)}
      (prior : Journal n phases origin w log) (ok : settle n phases w = some y) :
      Journal n phases origin y log

theorem projection {origin : Nat} {log : List (Nat × Nat)}
    (hist : Journal n phases origin w log) : History 257 n origin (rank n w) log := by
  induction hist with
  | start valid =>
    rw [rank, Nat.mod_eq_of_lt valid]
    exact History.start valid
  | @commit x y i s phase log prior idle allowed ok ih =>
    rw [rank, Nat.mod_eq_of_lt idle] at ih
    have h := History.commit ih ok
    have hy := (no_reuse (by decide) h).1
    rw [rank, marked, Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt hy]
    exact h
  | @finish w y log prior ok ih =>
    obtain ⟨hy, lt, _⟩ := settled ok
    rw [rank, Nat.mod_eq_of_lt lt, hy]
    exact ih

theorem journal_unique {origin : Nat} {log : List (Nat × Nat)}
    (hist : Journal n phases origin w log) : log.Nodup :=
  (no_reuse (by decide) (projection hist)).2.1

/-- All idle ranks plus one marked key at any nonzero digit, with every
    other digit independent. Assumes all the phase choices must be distinct. -/
def required (n phases : Nat) := 257 ^ n + n * phases * 256 * 257 ^ (n - 1)

theorem labels32 :
    (32 * 7 + 1) * 257 ^ 32 ≤ 256 ^ 33 ∧ words 33 < required 32 8 := by decide

theorem labels64 :
    (64 * 3 + 1) * 257 ^ 64 ≤ 256 ^ 65 ∧ words 65 < required 64 4 := by decide

#print axioms reject_bad_tag
#print axioms reject_unused
#print axioms settled
#print axioms terminal_after_settle
#print axioms fields
#print axioms fits_mark
#print axioms settle_mark
#print axioms commit_then_settle
#print axioms journal_unique
#print axioms labels32
#print axioms labels64
end PackedState
