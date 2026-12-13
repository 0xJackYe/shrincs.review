/- SHRINCS R1 field reader. Bounds on the control bytes of frame.c.
   The structural model treats byte arrivals as symbols, independently
   of the signature verification that consumes completed fields. -/
import Init

namespace Framing

def count (d : Nat) := if d = 0 then 361 else 35 + d

def base (d : Nat) : Nat :=
  if d = 0 then 3 else if d ≤ 128 then 364 + (d-1)*163
  else 21228 + (d-129)*290

def depth (p : Nat) : Nat :=
  if p < 364 then 0 else if p < 21228 then 1 + (p-364)/163
  else 129 + (p-21228)/290

theorem position (d j : Nat) (hd : d ≤ 255) (hj : j < count d) :
    3 ≤ base d + j ∧ base d + j < 61440 ∧
    depth (base d+j) = d ∧ base d+j-base d = j := by
  unfold count at hj
  unfold depth base
  split at hj <;> (repeat' split) <;> omega

def ctrl (p n : Nat) := if n = 15 then p else 61440 + (p/256)*16 + n
def unpackCount (c : Nat) := if c < 61440 then 15 else c%16
def unpackPos (c b : Nat) := if c < 61440 then c else c/16%256*256 + b

-- Byte 14 stores the low byte of the position when n < 15.
-- At n = 15 it is an unconstrained payload byte.
theorem packing (p n b : Nat) (hp : 3 ≤ p) (hi : p < 61440)
    (hn : n ≤ 15) (hb : n < 15 → b = p%256) :
    3 ≤ ctrl p n ∧ ctrl p n < 65536 ∧ unpackCount (ctrl p n) = n ∧
    unpackPos (ctrl p n) b = p ∧ (n = 15 ↔ ctrl p n < 61440) := by
  unfold unpackCount unpackPos ctrl
  (repeat' split) <;> omega

theorem controlBytes (c : Nat) (h : c < 65536) :
    c/256 < 256 ∧ c%256 < 256 ∧ (c/256)*256 + c%256 = c := by omega

def indexBytes (d : Nat) := if d ≥ 64 then 8 else (d+7)/8

theorem indexShape (d : Nat) (lo : 1 ≤ d) (hi : d ≤ 255) :
    1 ≤ indexBytes d ∧ indexBytes d ≤ 8 ∧
    indexBytes d = (min d 64 + 7)/8 ∧
    (d ≥ 64 ∨ d%8 = 0 → 8*indexBytes d ≤ d) ∧
    (d < 64 → d%8 ≠ 0 → d = 8*(indexBytes d - 1) + d%8) := by
  unfold indexBytes
  split <;> omega

-- For a partially filled leading byte, lower bytes cannot affect the test.
theorem firstOctet (x rest bits r : Nat) (hr : rest < 2^bits) :
    x*2^bits + rest < 2^(r+bits) ↔ x < 2^r := by
  rw [Nat.pow_add]
  constructor
  · intro lt
    apply Nat.lt_of_not_ge
    intro ge
    have := Nat.mul_le_mul_right (2^bits) ge
    omega
  · intro lt
    have step := Nat.mul_le_mul_right (2^bits) lt
    rw [Nat.succ_mul] at step
    omega

theorem sizes (d : Nat) (lo : 1 ≤ d) (hi : d ≤ 255) :
    1 + 16 + indexBytes d + 2 + 16*32 + 16*d = 531 + indexBytes d + 16*d ∧
    548 ≤ 531 + indexBytes d + 16*d ∧ 531 + indexBytes d + 16*d ≤ 4619 := by
  have := indexShape d lo hi
  omega

theorem stateless :
    1 + 16 * (1 + 10 * (1+13) + 5 * (35+9)) = 5777 := by decide

-- Each stateless ordinal admits every fifteen-byte field prefix.
-- At most sixteen stored bytes, even with an out-of-band byte count.
theorem capacity : (256^17 - 1) / 255 < 361 * 256^15 := by decide

#print axioms position
#print axioms packing
#print axioms indexShape
#print axioms firstOctet
#print axioms capacity
end Framing
