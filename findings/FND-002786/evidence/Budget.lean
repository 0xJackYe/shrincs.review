import Init

/- Worst-case opening size for independently populated packets of 257-state keys.
   Each internal edge costs a full 32-byte sibling hash. No layout metadata,
   authentication overhead, external state bits or sparse/default shortcuts. -/
namespace PackedState

/-- Even give the encoder the length for free. Count every string from the empty
    string through b bytes, including different strings with leading zeroes. -/
def words : Nat → Nat
  | 0 => 1
  | b + 1 => 256 * words b + 1

theorem words_bound (b : Nat) :
    words b ≤ 257 ^ b ∧ (2 ≤ b → words b < 257 ^ b) := by
  induction b with
  | zero => simp [words]
  | succ b ih =>
    have h₁ : 1 ≤ 257 ^ b := Nat.pow_pos (by decide)
    have h₂ : 1 ≤ b → 257 ≤ 257 ^ b := fun h =>
      Nat.pow_le_pow_right (n := 257) (i := 1) (by decide) h
    rw [words, Nat.pow_succ]
    constructor
    · omega
    · intro h
      have := h₂ (by omega)
      omega

/-- A fixed binary layout for k keys with a worst-case opening of at most b bytes.
    Each leaf can choose its own capacity and coding. Its only constraint is
    enough distinct byte strings to represent all possible joint states. -/
inductive Fits : Nat → Nat → Prop
  | packet {k b : Nat} (codes : 257 ^ k ≤ words b) : Fits k b
  | branch {l r b : Nat} (left : Fits l b) (right : Fits r b) :
      Fits (l + r) (b + 32)

/-- Up to b bytes buy at most b keys. For b >= 2, even b keys do not fit. -/
theorem packet_cost {k b : Nat} (codes : 257 ^ k ≤ words b) :
    k ≤ b ∧ (2 ≤ b → k < b) := by
  have h := words_bound b
  constructor
  · apply Nat.le_of_not_lt
    intro hlt
    have hpow : 257 ^ b < 257 ^ k := Nat.pow_lt_pow_right (by decide) hlt
    omega
  · intro hb
    apply Nat.lt_of_not_le
    intro hle
    have hpow : 257 ^ b ≤ 257 ^ k := Nat.pow_le_pow_right (by decide) hle
    have := h.2 hb
    omega

/-- Upper bound on the number of keys at a budget of 32*d bytes. -/
def limit : Nat → Nat
  | 0 => 0
  | d + 1 => max (32 * (d + 1) - 1) (2 * limit d)

/-- No balance, uniform packet size or power-of-two packing assumption. -/
theorem bound (d : Nat) {k b : Nat} (tree : Fits k b) (budget : b ≤ 32 * d) :
    k ≤ limit d := by
  induction d generalizing k b with
  | zero =>
    cases tree with
    | packet codes =>
      have := packet_cost codes
      omega
    | branch => omega
  | succ d ih =>
    rw [limit]
    cases tree with
    | packet codes =>
      apply Nat.le_trans _ (Nat.le_max_left _ _)
      have := packet_cost codes
      omega
    | branch l r =>
      apply Nat.le_trans _ (Nat.le_max_right _ _)
      have hl := ih l (by omega)
      have hr := ih r (by omega)
      omega

theorem below897 {k b : Nat} (tree : Fits k b) (budget : b ≤ 896) :
    k ≤ 4227858432 := by
  have h := bound 28 tree budget
  have c : limit 28 = 4227858432 := by decide
  exact c ▸ h

theorem minimum {b : Nat} (tree : Fits (2 ^ 32) b) : 897 ≤ b := by
  apply Classical.byContradiction
  intro h
  have := below897 tree (by omega)
  omega

theorem fixed_width (b : Nat) : 256 ^ b ≤ words b := by
  induction b with
  | zero => simp [words]
  | succ b ih =>
    rw [words, Nat.pow_succ]
    omega

/-- Repeat a packet with two equal subtrees at each level. -/
theorem balanced {k b : Nat} (codes : 257 ^ k ≤ 256 ^ b) (d : Nat) :
    Fits (k * 2 ^ d) (b + 32 * d) := by
  induction d with
  | zero => simpa using Fits.packet (Nat.le_trans codes (fixed_width b))
  | succ d ih =>
    rw [Nat.pow_succ, ← Nat.mul_assoc, Nat.mul_two, Nat.mul_succ, ← Nat.add_assoc]
    exact Fits.branch ih ih

theorem tight896 : Fits 4227858432 896 :=
  balanced (k := 63) (b := 64) (by decide) 26

theorem optimal32 : Fits (2 ^ 32) 897 :=
  balanced (k := 32) (b := 33) (by decide) 27

theorem optimal64 : Fits (2 ^ 32) 897 :=
  balanced (k := 64) (b := 65) (by decide) 26

set_option exponentiation.threshold 600
theorem min_bits32 : 2 ^ 256 < 257 ^ 32 ∧ 257 ^ 32 ≤ 2 ^ 257 := by decide
theorem min_bits64 : 2 ^ 512 < 257 ^ 64 ∧ 257 ^ 64 ≤ 2 ^ 513 := by decide

#print axioms minimum
#print axioms tight896
#print axioms optimal32
#print axioms optimal64

end PackedState
