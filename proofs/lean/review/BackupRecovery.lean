/-
TASK-030536 — exact capacity theorem for 2-of-3 public backup recovery.

Model (task text, "Scope for formal verification" and "What recovery must reproduce"):
* three finite nonempty source alphabets `S₁ S₂ S₃` (possible public-key lists of signers 1,2,3);
* three backup alphabets `T₁ T₂ T₃`, in the bit case `Bits bᵢ = Fin bᵢ → Bool`;
* each backup encoder `eᵢ` sees all three source values;
* after erasure of signer `i`, the decoder `dᵢ` sees only the two surviving source values and
  the two surviving backups, and must return the lost source value, for every triple
  (deterministic, zero-error).
-/
import Mathlib

namespace BackupRecovery

open Fintype

/-- A deterministic zero-error 2-of-3 public backup code. -/
structure Code (S₁ S₂ S₃ T₁ T₂ T₃ : Type*) where
  e₁ : S₁ → S₂ → S₃ → T₁
  e₂ : S₁ → S₂ → S₃ → T₂
  e₃ : S₁ → S₂ → S₃ → T₃
  d₁ : S₂ → S₃ → T₂ → T₃ → S₁
  d₂ : S₁ → S₃ → T₁ → T₃ → S₂
  d₃ : S₁ → S₂ → T₁ → T₂ → S₃
  ok₁ : ∀ x y z, d₁ y z (e₂ x y z) (e₃ x y z) = x
  ok₂ : ∀ x y z, d₂ x z (e₁ x y z) (e₃ x y z) = y
  ok₃ : ∀ x y z, d₃ x y (e₁ x y z) (e₂ x y z) = z

/-- Bit strings of length `b`. -/
abbrev Bits (b : ℕ) := Fin b → Bool

/-- Addition on `Bits b` (from Mathlib's Boolean ring `Bool`) is bitwise XOR. -/
theorem bits_add_apply {b : ℕ} (u v : Bits b) (k : Fin b) : (u + v) k = xor (u k) (v k) := rfl

/-- Subtraction on `Bits b` is also bitwise XOR. -/
theorem bits_sub_apply {b : ℕ} (u v : Bits b) (k : Fin b) : (u - v) k = xor (u k) (v k) := by
  rw [Pi.sub_apply]
  generalize u k = p
  generalize v k = q
  cases p <;> cases q <;> rfl

theorem card_bits (b : ℕ) : card (Bits b) = 2 ^ b := by simp

section Necessity

variable {S₁ S₂ S₃ T₁ T₂ T₃ : Type*}
  [Fintype S₁] [Fintype S₂] [Fintype S₃] [Fintype T₁] [Fintype T₂] [Fintype T₃]

/-- Pigeonhole: with both survivors' lists fixed, the lost list is an injective function of
the two surviving backups. -/
theorem necessity [Nonempty S₁] [Nonempty S₂] [Nonempty S₃]
    (c : Code S₁ S₂ S₃ T₁ T₂ T₃) :
    card S₁ ≤ card T₂ * card T₃ ∧ card S₂ ≤ card T₁ * card T₃ ∧
      card S₃ ≤ card T₁ * card T₂ := by
  obtain ⟨x₀⟩ := ‹Nonempty S₁›
  obtain ⟨y₀⟩ := ‹Nonempty S₂›
  obtain ⟨z₀⟩ := ‹Nonempty S₃›
  refine ⟨?_, ?_, ?_⟩
  · rw [← card_prod]
    refine card_le_of_injective (fun x => (c.e₂ x y₀ z₀, c.e₃ x y₀ z₀)) ?_
    intro x x' h
    simp only [Prod.mk.injEq] at h
    rw [← c.ok₁ x y₀ z₀, ← c.ok₁ x' y₀ z₀, h.1, h.2]
  · rw [← card_prod]
    refine card_le_of_injective (fun y => (c.e₁ x₀ y z₀, c.e₃ x₀ y z₀)) ?_
    intro y y' h
    simp only [Prod.mk.injEq] at h
    rw [← c.ok₂ x₀ y z₀, ← c.ok₂ x₀ y' z₀, h.1, h.2]
  · rw [← card_prod]
    refine card_le_of_injective (fun z => (c.e₁ x₀ y₀ z, c.e₂ x₀ y₀ z)) ?_
    intro z z' h
    simp only [Prod.mk.injEq] at h
    rw [← c.ok₃ x₀ y₀ z, ← c.ok₃ x₀ y₀ z', h.1, h.2]

end Necessity

section Sufficiency

variable {S₁ S₂ S₃ T₁ T₂ T₃ : Type*}

/-- The rank/split/XOR layout over additive groups.  `f₁ x = (s₁₂, s₁₃)` splits signer 1's
(rank of) list into a part stored in backup 2 and a part stored in backup 3, etc.
Backup `j` stores the sum (XOR, for bit strings) of the two parts addressed to it. -/
noncomputable def groupCode [Nonempty S₁] [Nonempty S₂] [Nonempty S₃]
    [AddCommGroup T₁] [AddCommGroup T₂] [AddCommGroup T₃]
    (f₁ : S₁ → T₂ × T₃) (f₂ : S₂ → T₁ × T₃) (f₃ : S₃ → T₁ × T₂)
    (h₁ : Function.Injective f₁) (h₂ : Function.Injective f₂) (h₃ : Function.Injective f₃) :
    Code S₁ S₂ S₃ T₁ T₂ T₃ where
  e₁ _ y z := (f₂ y).1 + (f₃ z).1
  e₂ x _ z := (f₁ x).1 + (f₃ z).2
  e₃ x y _ := (f₁ x).2 + (f₂ y).2
  d₁ y z m₂ m₃ := Function.invFun f₁ (m₂ - (f₃ z).2, m₃ - (f₂ y).2)
  d₂ x z m₁ m₃ := Function.invFun f₂ (m₁ - (f₃ z).1, m₃ - (f₁ x).2)
  d₃ x y m₁ m₂ := Function.invFun f₃ (m₁ - (f₂ y).1, m₂ - (f₁ x).1)
  ok₁ x y z := by simpa using Function.leftInverse_invFun h₁ x
  ok₂ x y z := by simpa using Function.leftInverse_invFun h₂ y
  ok₃ x y z := by simpa using Function.leftInverse_invFun h₃ z

variable [Fintype S₁] [Fintype S₂] [Fintype S₃] [Fintype T₁] [Fintype T₂] [Fintype T₃]

/-- Sufficiency over finite additive groups (e.g. bit strings with XOR). -/
theorem sufficiency_group [Nonempty S₁] [Nonempty S₂] [Nonempty S₃]
    [AddCommGroup T₁] [AddCommGroup T₂] [AddCommGroup T₃]
    (h₁ : card S₁ ≤ card T₂ * card T₃) (h₂ : card S₂ ≤ card T₁ * card T₃)
    (h₃ : card S₃ ≤ card T₁ * card T₂) : Nonempty (Code S₁ S₂ S₃ T₁ T₂ T₃) := by
  rw [← card_prod] at h₁ h₂ h₃
  obtain ⟨f₁⟩ := Function.Embedding.nonempty_of_card_le h₁
  obtain ⟨f₂⟩ := Function.Embedding.nonempty_of_card_le h₂
  obtain ⟨f₃⟩ := Function.Embedding.nonempty_of_card_le h₃
  exact ⟨groupCode f₁ f₂ f₃ f₁.injective f₂.injective f₃.injective⟩

/-- Sufficiency for arbitrary finite backup alphabets (no group structure assumed). -/
theorem sufficiency [Nonempty S₁] [Nonempty S₂] [Nonempty S₃]
    (h₁ : card S₁ ≤ card T₂ * card T₃) (h₂ : card S₂ ≤ card T₁ * card T₃)
    (h₃ : card S₃ ≤ card T₁ * card T₂) : Nonempty (Code S₁ S₂ S₃ T₁ T₂ T₃) := by
  have p₁ : 0 < card S₁ := card_pos
  have p₂ : 0 < card S₂ := card_pos
  have hT₁ : card T₁ ≠ 0 := by
    intro h; rw [h, zero_mul] at h₂; omega
  have hT₂ : card T₂ ≠ 0 := by
    intro h; rw [h, zero_mul] at h₁; omega
  have hT₃ : card T₃ ≠ 0 := by
    intro h; rw [h, mul_zero] at h₁; omega
  haveI : NeZero (card T₁) := ⟨hT₁⟩
  haveI : NeZero (card T₂) := ⟨hT₂⟩
  haveI : NeZero (card T₃) := ⟨hT₃⟩
  letI : AddCommGroup T₁ := (Fintype.equivFin T₁).addCommGroup
  letI : AddCommGroup T₂ := (Fintype.equivFin T₂).addCommGroup
  letI : AddCommGroup T₃ := (Fintype.equivFin T₃).addCommGroup
  exact sufficiency_group h₁ h₂ h₃

/-- **Theorem 1, arbitrary finite alphabets.** A zero-error code exists iff, for each lost
signer `i` with survivors `j,k`, `|Sᵢ| ≤ |Tⱼ|·|Tₖ|`. -/
theorem code_exists_iff [Nonempty S₁] [Nonempty S₂] [Nonempty S₃] :
    Nonempty (Code S₁ S₂ S₃ T₁ T₂ T₃) ↔
      card S₁ ≤ card T₂ * card T₃ ∧ card S₂ ≤ card T₁ * card T₃ ∧
        card S₃ ≤ card T₁ * card T₂ :=
  ⟨fun ⟨c⟩ => necessity c, fun ⟨h₁, h₂, h₃⟩ => sufficiency h₁ h₂ h₃⟩

end Sufficiency

section BitsAndBytes

variable {S₁ S₂ S₃ : Type*} [Fintype S₁] [Fintype S₂] [Fintype S₃]
  [Nonempty S₁] [Nonempty S₂] [Nonempty S₃]

/-- **Theorem 1 (bit form).** Fixed-length backups of `b₁ b₂ b₃` bits allow a zero-error code
iff `|Sᵢ| ≤ 2^(bⱼ+bₖ)` for every lost signer `i` and survivors `j,k`. -/
theorem bits_code_exists_iff (b₁ b₂ b₃ : ℕ) :
    Nonempty (Code S₁ S₂ S₃ (Bits b₁) (Bits b₂) (Bits b₃)) ↔
      card S₁ ≤ 2 ^ (b₂ + b₃) ∧ card S₂ ≤ 2 ^ (b₁ + b₃) ∧ card S₃ ≤ 2 ^ (b₁ + b₂) := by
  rw [code_exists_iff]
  simp only [card_bits, pow_add]

/-- **Theorem 1 (ceil-log form, as in the task).** `b_j + b_k ≥ ⌈log₂ N_i⌉` for each `i`. -/
theorem bits_code_exists_iff_clog (b₁ b₂ b₃ : ℕ) :
    Nonempty (Code S₁ S₂ S₃ (Bits b₁) (Bits b₂) (Bits b₃)) ↔
      Nat.clog 2 (card S₁) ≤ b₂ + b₃ ∧ Nat.clog 2 (card S₂) ≤ b₁ + b₃ ∧
        Nat.clog 2 (card S₃) ≤ b₁ + b₂ := by
  rw [bits_code_exists_iff]
  simp only [Nat.clog_le_iff_le_pow (by norm_num : 1 < 2)]

/-- **Byte corollary.** `B` bytes per signer suffice iff every `|Sᵢ| ≤ 2^(16B)`. -/
theorem bytes_code_exists_iff (B : ℕ) :
    Nonempty (Code S₁ S₂ S₃ (Bits (8 * B)) (Bits (8 * B)) (Bits (8 * B))) ↔
      card S₁ ≤ 2 ^ (16 * B) ∧ card S₂ ≤ 2 ^ (16 * B) ∧ card S₃ ≤ 2 ^ (16 * B) := by
  rw [bits_code_exists_iff]
  have : 8 * B + 8 * B = 16 * B := by ring
  rw [this]

/-- **Least common byte size.** With `N = max |Sᵢ|`, `B` bytes per signer suffice iff
`B ≥ B_* = ⌈⌈log₂ N⌉ / 16⌉`. -/
theorem bytes_code_exists_iff_Bstar (B : ℕ) :
    Nonempty (Code S₁ S₂ S₃ (Bits (8 * B)) (Bits (8 * B)) (Bits (8 * B))) ↔
      (Nat.clog 2 (max (max (card S₁) (card S₂)) (card S₃)) + 15) / 16 ≤ B := by
  rw [bytes_code_exists_iff]
  have key : (Nat.clog 2 (max (max (card S₁) (card S₂)) (card S₃)) + 15) / 16 ≤ B ↔
      Nat.clog 2 (max (max (card S₁) (card S₂)) (card S₃)) ≤ 16 * B := by omega
  rw [key, Nat.clog_le_iff_le_pow (by norm_num : 1 < 2)]
  simp only [max_le_iff, and_assoc]

end BitsAndBytes

/-- All-strings model: every `L`-bit list is possible for every signer. -/
theorem allStrings_iff (L b₁ b₂ b₃ : ℕ) :
    Nonempty (Code (Bits L) (Bits L) (Bits L) (Bits b₁) (Bits b₂) (Bits b₃)) ↔
      L ≤ b₂ + b₃ ∧ L ≤ b₁ + b₃ ∧ L ≤ b₁ + b₂ := by
  rw [bits_code_exists_iff, card_bits]
  simp only [Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)]

/-- Task instance: 1,000 keys × 48 bytes = 384,000-bit lists.  24,000 bytes per signer suffice
and 23,999 do not. -/
theorem allStrings_24000 :
    Nonempty (Code (Bits 384000) (Bits 384000) (Bits 384000)
        (Bits (8 * 24000)) (Bits (8 * 24000)) (Bits (8 * 24000))) ∧
      ¬ Nonempty (Code (Bits 384000) (Bits 384000) (Bits 384000)
        (Bits (8 * 23999)) (Bits (8 * 23999)) (Bits (8 * 23999))) := by
  refine ⟨(allStrings_iff _ _ _ _).2 (by norm_num), fun h => ?_⟩
  have := (allStrings_iff _ _ _ _).1 h
  omega

/-- Unequal capacities from the task: 0, 48,000, 48,000 bytes also work for 384,000-bit lists. -/
theorem allStrings_unequal :
    Nonempty (Code (Bits 384000) (Bits 384000) (Bits 384000)
        (Bits 0) (Bits (8 * 48000)) (Bits (8 * 48000))) :=
  (allStrings_iff _ _ _ _).2 (by norm_num)

end BackupRecovery

#print axioms BackupRecovery.bits_add_apply
#print axioms BackupRecovery.bits_sub_apply
#print axioms BackupRecovery.necessity
#print axioms BackupRecovery.sufficiency_group
#print axioms BackupRecovery.sufficiency
#print axioms BackupRecovery.code_exists_iff
#print axioms BackupRecovery.bits_code_exists_iff
#print axioms BackupRecovery.bits_code_exists_iff_clog
#print axioms BackupRecovery.bytes_code_exists_iff
#print axioms BackupRecovery.bytes_code_exists_iff_Bstar
#print axioms BackupRecovery.allStrings_iff
#print axioms BackupRecovery.allStrings_24000
#print axioms BackupRecovery.allStrings_unequal
