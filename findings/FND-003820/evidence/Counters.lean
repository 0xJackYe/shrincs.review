import Init

/- Packet arithmetic only. One fixed association of keys to positions, positive
   radix r, n positions, r-1 usable slots per key and r-1 as the exhausted digit.
   The log below records committed reservations, including abandoned ones. -/
namespace PackedState

def pack (r : Nat) : List Nat → Nat
  | [] => 0
  | d :: ds => d + r * pack r ds

def unpack (r : Nat) : Nat → Nat → List Nat
  | 0, _ => []
  | n + 1, x => x % r :: unpack r n (x / r)

def digit (r x : Nat) : Nat → Nat
  | 0 => x % r
  | i + 1 => digit r (x / r) i

variable {r n i x : Nat}

theorem codec (hr : 0 < r) (xs : List Nat) (ok : ∀ d ∈ xs, d < r) :
    pack r xs < r ^ xs.length ∧ unpack r xs.length (pack r xs) = xs := by
  induction xs with
  | nil => simp [pack, unpack]
  | cons d ds ih =>
    have hd := ok d (by simp)
    obtain ⟨lt, eq⟩ := ih (fun v hv => ok v (by simp [hv]))
    have high : (d + r * pack r ds) / r = pack r ds := by
      rw [Nat.add_mul_div_left _ _ hr, Nat.div_eq_of_lt hd, Nat.zero_add]
    rw [List.length_cons, pack]
    constructor
    · rw [Nat.pow_succ, ← Nat.div_lt_iff_lt_mul hr, high]
      exact lt
    · rw [unpack, high, Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt hd, eq]

theorem canonical (n : Nat) (valid : x < r ^ n) :
    pack r (unpack r n x) = x := by
  induction n generalizing x with
  | zero => simp [unpack, pack] at *; omega
  | succ n ih =>
    rw [Nat.pow_succ] at valid
    have hr : 0 < r := Nat.pos_of_ne_zero (by intro e; simp [e] at valid)
    rw [unpack, pack, ih ((Nat.div_lt_iff_lt_mul hr).mpr valid), Nat.mod_add_div]

theorem lookup (hi : i < n) : (unpack r n x)[i]? = some (digit r x i) := by
  induction n generalizing i x with
  | zero => omega
  | succ n ih =>
    cases i with
    | zero => rfl
    | succ i => exact ih (by omega)

theorem digit_formula (r x i : Nat) : digit r x i = (x / r ^ i) % r := by
  induction i generalizing x with
  | zero => simp [digit]
  | succ i ih => rw [digit, ih, Nat.div_div_eq_div_mul, Nat.pow_succ']

private theorem low_step (h : x % r + 1 < r) :
    (x + 1) / r = x / r ∧ (x + 1) % r = x % r + 1 := by
  constructor
  · have := Nat.div_add_mod' x r
    apply Nat.div_eq_of_lt_le
    · omega
    · rw [Nat.succ_mul]
      omega
  · rw [← Nat.mod_add_mod, Nat.mod_eq_of_lt h]

/-- Advancing a live digit cannot overflow the packet or carry into another key. -/
theorem step (hr : 0 < r) (valid : x < r ^ n) (hi : i < n)
    (live : digit r x i + 1 < r) :
    x + r ^ i < r ^ n ∧
    ∀ j, digit r (x + r ^ i) j = digit r x j + (if i = j then 1 else 0) := by
  induction n generalizing i x with
  | zero => omega
  | succ n ih =>
    rw [Nat.pow_succ, ← Nat.div_lt_iff_lt_mul hr] at valid ⊢
    cases i with
    | zero =>
      rw [digit] at live
      obtain ⟨div, rem⟩ := low_step live
      rw [Nat.pow_zero]
      constructor
      · exact div ▸ valid
      · intro j
        cases j with
        | zero => simpa [digit] using rem
        | succ j => simp [digit, div]
    | succ i =>
      rw [digit] at live
      obtain ⟨lt, eq⟩ := ih valid (i := i) (by omega) live
      rw [Nat.pow_succ', Nat.add_mul_div_left _ _ hr]
      refine ⟨lt, ?_⟩
      intro j
      cases j with
      | zero => simp [digit, Nat.add_mul_mod_self_left]
      | succ j => simp [digit, Nat.add_mul_div_left _ _ hr, eq j]

/-- Compute a proposal (old slot, new packet). The caller must first authenticate
    the current packet and durably commit its successor before using the slot. -/
def reserve (r n x i : Nat) : Option (Nat × Nat) :=
  if x < r ^ n ∧ i < n ∧ digit r x i + 1 < r then
    some (digit r x i, x + r ^ i)
  else none

theorem reject_terminal (terminal : digit r x i = r - 1) :
    reserve r n x i = none := by
  have : ¬ digit r x i + 1 < r := by omega
  simp [reserve, this]

theorem reject_invalid (bad : r ^ n ≤ x ∨ n ≤ i) : reserve r n x i = none := by
  unfold reserve
  split
  · omega
  · rfl

theorem last_slot (valid : x < r ^ n) (hi : i < n) (last : digit r x i + 2 = r) :
    reserve r n x i = some (digit r x i, x + r ^ i) ∧
    reserve r n (x + r ^ i) i = none := by
  have live : digit r x i + 1 < r := by omega
  constructor
  · simp [reserve, valid, hi, live]
  · apply reject_terminal
    rw [(step (by omega) valid hi live).2 i, if_pos rfl]
    omega

/-- Newest event first. An event consumes its slot at durable commit, even if
    no signature follows. Rejections and periods of inactivity add no events.
    The only assumptions about storage are embodied by using the latest
    committed packet and a single serialized stream for this fixed layout. -/
inductive History (r n origin : Nat) : Nat → List (Nat × Nat) → Prop
  | start (valid : origin < r ^ n) : History r n origin origin []
  | commit {x y : Nat} {log : List (Nat × Nat)} {i s : Nat} (prior : History r n origin x log)
      (ok : reserve r n x i = some (s, y)) : History r n origin y ((i, s) :: log)

theorem no_reuse {origin : Nat} {log : List (Nat × Nat)} (hr : 0 < r) (hist : History r n origin x log) :
    x < r ^ n ∧ log.Nodup ∧
    ∀ j s, (j, s) ∈ log → j < n ∧ s + 1 < r ∧ s < digit r x j := by
  induction hist with
  | start valid => simp [valid]
  | @commit x y log i s prior ok ih =>
    unfold reserve at ok
    split at ok
    · rename_i h
      obtain ⟨valid, hi, live⟩ := h
      simp only [Option.some.injEq, Prod.mk.injEq] at ok
      obtain ⟨rfl, rfl⟩ := ok
      obtain ⟨lt, eq⟩ := step hr valid hi live
      obtain ⟨_, nd, earlier⟩ := ih
      refine ⟨lt, List.nodup_cons.mpr ⟨?_, nd⟩, ?_⟩
      · intro hmem
        exact (Nat.lt_irrefl _) (earlier _ _ hmem).2.2
      · intro j t hmem
        rw [eq j]
        rcases List.mem_cons.mp hmem with hnew | hold
        · cases hnew
          exact ⟨hi, live, by simp⟩
        · obtain ⟨hj, ht, hsmall⟩ := earlier j t hold
          exact ⟨hj, ht, by omega⟩
    · contradiction

/-- Retrospective partition of one key's reservations by slot outcome. -/
def countAt (j : Nat) (keep : Nat → Bool) : List (Nat × Nat) → Nat
  | [] => 0
  | (i, s) :: log => countAt j keep log + (if i = j ∧ keep s then 1 else 0)

/-- A counter counts completed AND abandoned commitments. No outcome is
    required at commit time. The policy never reopens a slot on failure. -/
theorem accounting {origin : Nat} {log : List (Nat × Nat)} (hr : 0 < r)
    (hist : History r n origin x log) (j : Nat) (done : Nat → Bool) :
    digit r x j = digit r origin j + countAt j done log +
      countAt j (fun s => !done s) log := by
  induction hist with
  | start valid => simp [countAt]
  | @commit x y log i s prior ok ih =>
    unfold reserve at ok
    split at ok
    · rename_i h
      obtain ⟨valid, hi, live⟩ := h
      simp only [Option.some.injEq, Prod.mk.injEq] at ok
      obtain ⟨rfl, rfl⟩ := ok
      rw [(step hr valid hi live).2 j]
      by_cases same : i = j
      · subst i
        cases hd : done (digit r x j) <;> simp [countAt, hd] <;> omega
      · simp [countAt, same, ih]
    · contradiction

#print axioms accounting
#print axioms codec
#print axioms canonical
#print axioms lookup
#print axioms digit_formula
#print axioms step
#print axioms reject_invalid
#print axioms last_slot
#print axioms no_reuse

end PackedState
