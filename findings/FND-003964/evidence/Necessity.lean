/- Information lower bound for the atomic, labelled field interface.
   Ordinals and fixed-length base-256 prefixes are natural numbers.
   See README.md for the link to actual byte strings. -/
import Init

namespace Necessity

private theorem uniqueImage (f : Nat → Nat) (xs : List Nat)
    (h : xs.Nodup)
    (inj : ∀ i ∈ xs, ∀ j ∈ xs, f i = f j → i = j) :
    (xs.map f).Nodup := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    rw [List.nodup_cons] at h
    rw [List.map_cons, List.nodup_cons]
    constructor
    · intro mem
      obtain ⟨y, hy, eq⟩ := List.mem_map.mp mem
      have same := inj y (List.mem_cons_of_mem _ hy) x (by simp) eq
      exact h.1 (same ▸ hy)
    · exact ih h.2 (fun i hi j hj =>
        inj i (List.mem_cons_of_mem _ hi) j (List.mem_cons_of_mem _ hj))

-- Every decoding strategy needs at least ordinals * payloads states.
-- The decoder sees just the retained state and a fixed final octet.
theorem lower (ordinals payloads states : Nat) (pos : payloads > 0)
    (encode : Nat → Nat → Nat) (emitZero : Nat → Nat × Nat)
    (fits : ∀ j < ordinals, ∀ p < payloads, encode j p < states)
    (complete : ∀ j < ordinals, ∀ p < payloads, emitZero (encode j p) = (j, p)) :
    ordinals * payloads ≤ states := by
  let f := fun i => encode (i / payloads) (i % payloads)
  let xs := List.range (ordinals * payloads)
  have quot (i : Nat) (hi : i ∈ xs) : i / payloads < ordinals :=
    (Nat.div_lt_iff_lt_mul pos).mpr (List.mem_range.mp hi)
  have decode (i : Nat) (hi : i ∈ xs) : emitZero (f i) = (i / payloads, i % payloads) :=
    complete _ (quot i hi) _ (Nat.mod_lt i pos)
  have inj : ∀ i ∈ xs, ∀ j ∈ xs, f i = f j → i = j := by
    intro i hi j hj e
    have he := congrArg emitZero e
    rw [decode i hi, decode j hj, Prod.mk.injEq] at he
    calc
      i = payloads * (i/payloads) + i%payloads := (Nat.div_add_mod i payloads).symm
      _ = payloads * (j/payloads) + j%payloads := by rw [he.1, he.2]
      _ = j := Nat.div_add_mod j payloads
  have subset : xs.map f ⊆ List.range states := by
    intro y hy
    obtain ⟨i, hi, rfl⟩ := List.mem_map.mp hy
    exact List.mem_range.mpr (fits _ (quot i hi) _ (Nat.mod_lt i pos))
  have result := (uniqueImage f xs List.nodup_range inj).length_le_of_subset subset
  simpa [xs] using result

theorem shortEncodingImpossible
    (encode : Nat → Nat → Nat) (emitZero : Nat → Nat × Nat)
    (fits : ∀ j < 361, ∀ p < 256^15, encode j p < (256^17 - 1) / 255)
    (complete : ∀ j < 361, ∀ p < 256^15, emitZero (encode j p) = (j,p)) :
    False := by
  have bound := lower 361 (256^15) _ (by decide) encode emitZero fits complete
  have small : (256^17 - 1) / 255 < 361 * 256^15 := by decide
  exact Nat.not_le.mpr small bound

-- Even if the reader returns only completed field payloads, the
-- accepted continuation lengths identify the current stateless ordinal.
-- This decoder is a mathematical witness. No search runs in the reader.
private def suffix (j : Nat) : Nat := 1 + 16*(360-j)

private noncomputable def infer (finish : Nat → Nat → Bool) (s : Nat) : Nat := by
  classical
  exact if h : ∃ j, j < 361 ∧ finish s (suffix j) = true then Classical.choose h else 0

theorem unlabelledImpossible
    (encode : Nat → Nat → Nat) (payload : Nat → Nat) (finish : Nat → Nat → Bool)
    (fits : ∀ j < 361, ∀ p < 256^15, encode j p < (256^17 - 1) / 255)
    (atomic : ∀ j < 361, ∀ p < 256^15, payload (encode j p) = p)
    (exactSize : ∀ j < 361, ∀ p < 256^15, ∀ n,
       finish (encode j p) n = true ↔ n = 1 + 16*(360-j)) :
    False := by
  apply shortEncodingImpossible encode (fun s => (infer finish s, payload s)) fits
  intro j hj p hp
  have witness : ∃ i, i < 361 ∧ finish (encode j p) (suffix i) = true :=
    ⟨j, hj, (exactSize j hj p hp _).mpr rfl⟩
  have good := Classical.choose_spec witness
  have len := (exactSize j hj p hp _).mp good.2
  have unique (i : Nat) (hi : i < 361) (he : suffix i = 1 + 16*(360-j)) : i = j := by
    unfold suffix at he
    omega
  have found : infer finish (encode j p) = j := by
    unfold infer
    rw [dif_pos witness]
    exact unique _ good.1 len
  rw [found, atomic j hj p hp]

#print axioms unlabelledImpossible

#print axioms shortEncodingImpossible
end Necessity
