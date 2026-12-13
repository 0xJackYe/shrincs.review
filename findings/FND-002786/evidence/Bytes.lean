import Init

/- Arithmetic lemmas for the byte loops in packed_state.c.
   These certify the natural-number identities and ranges, not C execution. -/
namespace PackedState

theorem divide_byte {u v : Nat} (hu : u ≤ 256) (hv : v ≤ 255) :
    let borrow := if v < u then 1 else 0
    let q := u - borrow
    let d := v + 257 * borrow - u
    borrow ≤ u ∧ u ≤ v + 257 * borrow ∧ v + 257 * borrow ≤ 512 ∧
    q ≤ 255 ∧ d ≤ 256 ∧ 256 * u + v = 257 * q + d := by
  dsimp
  split <;> omega

theorem power_byte {v c : Nat} (hv : v ≤ 255) (hc : c ≤ 256) :
    let low := v + c
    let next := v + low / 256
    low ≤ 511 ∧ next ≤ 256 ∧
    257 * v + c = 256 * next + low % 256 := by
  dsimp
  omega

theorem sum_byte {a b c : Nat} (ha : a ≤ 255) (hb : b ≤ 255) (hc : c ≤ 1) :
    let s := a + b + c
    s ≤ 511 ∧ s / 256 ≤ 1 ∧ s = 256 * (s / 256) + s % 256 := by
  dsimp
  omega

theorem subtract_byte {a b c : Nat} (ha : a ≤ 255) (hb : b ≤ 255) (hc : c ≤ 1) :
    let d := 256 + a - b - c
    let borrow := if d < 256 then 1 else 0
    b + c ≤ 256 + a ∧ d ≤ 511 ∧ borrow ≤ 1 ∧
    a + 256 * borrow = b + c + d % 256 := by
  dsimp
  split <;> omega

/-- Read a big-endian sequence, starting with a known prefix. -/
def be : Nat → List Nat → Nat
  | a, [] => a
  | a, v :: vs => be (256 * a + v) vs

def octets (xs : List Nat) : Prop := ∀ v ∈ xs, v ≤ 255

/-- Functional model of one complete pop_digit pass. -/
def pop : Nat → List Nat → List Nat × Nat
  | u, [] => ([], u)
  | u, v :: vs =>
    let b := if v < u then 1 else 0
    let tail := pop (v + 257 * b - u) vs
    ((u - b) :: tail.1, tail.2)

theorem pass_spec (xs : List Nat) (good : octets xs) (u : Nat) (hu : u ≤ 256) :
    octets (pop u xs).1 ∧ (pop u xs).2 ≤ 256 ∧
    ∀ q, be (257 * q + u) xs = 257 * be q (pop u xs).1 + (pop u xs).2 := by
  induction xs generalizing u with
  | nil => simp [be, pop, octets, hu]
  | cons v vs ih =>
    have hv := good v (by simp)
    have htail : octets vs := fun w hw => good w (by simp [hw])
    obtain ⟨_, _, _, hq, hd, he⟩ := divide_byte hu hv
    obtain ⟨ok, rem, eq⟩ := ih htail _ hd
    rw [pop]
    refine ⟨?_, rem, ?_⟩
    · intro w hw
      rcases List.mem_cons.mp hw with rfl | h
      · exact hq
      · exact ok _ h
    · intro q
      simp only [be]
      rw [← eq]
      congr 1
      omega

def strip (xs : List Nat) : Nat → List Nat
  | 0 => xs
  | i + 1 => (pop 0 (strip xs i)).1

theorem strip_spec {xs : List Nat} (good : octets xs) (i : Nat) :
    octets (strip xs i) ∧ be 0 (strip xs i) = be 0 xs / 257 ^ i := by
  induction i with
  | zero => simp [strip, good]
  | succ i ih =>
    obtain ⟨ok, rem, eq⟩ := pass_spec _ ih.1 0 (by decide)
    have h := eq 0
    simp only [Nat.mul_zero, Nat.add_zero] at h
    rw [strip, Nat.pow_succ, ← Nat.div_div_eq_div_mul, ← ih.2]
    exact ⟨ok, by omega⟩

/-- This is the closed form used by digit_formula in Counters.lean. -/
theorem read_digit {xs : List Nat} (good : octets xs) (i : Nat) :
    (pop 0 (strip xs i)).2 = (be 0 xs / 257 ^ i) % 257 := by
  obtain ⟨ok, value⟩ := strip_spec good i
  obtain ⟨_, rem, eq⟩ := pass_spec _ ok 0 (by decide)
  have h := eq 0
  simp only [Nat.mul_zero, Nat.add_zero] at h
  rw [← value, h, Nat.mul_add_mod, Nat.mod_eq_of_lt (by omega)]

theorem zero_bytes (xs : List Nat) (a : Nat) :
    be a xs = 0 ↔ a = 0 ∧ ∀ v ∈ xs, v = 0 := by
  induction xs generalizing a with
  | nil => simp [be]
  | cons v vs ih =>
    rw [be, ih]
    simp [and_assoc, Nat.mul_eq_zero]

theorem canonical_bytes {xs : List Nat} (good : octets xs) :
    (∀ v ∈ strip xs 32, v = 0) ↔ be 0 xs < 257 ^ 32 := by
  have h := zero_bytes (strip xs 32) 0
  rw [(strip_spec good 32).2, Nat.div_eq_zero_iff] at h
  simpa using h.symm

#print axioms divide_byte
#print axioms power_byte
#print axioms sum_byte
#print axioms subtract_byte
#print axioms read_digit
#print axioms canonical_bytes
end PackedState
