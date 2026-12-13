import Journal

/- A global limit on pending labels. The counting premise allows free packet
   lengths, nonuniform packet populations and arbitrary fixed binary trees. -/
namespace PackedState

inductive LabelFits (p : Nat) : Nat → Nat → Prop
  | packet {k b : Nat} (codes : required k p ≤ words b) : LabelFits p k b
  | branch {l r b : Nat} (left : LabelFits p l b) (right : LabelFits p r b) :
      LabelFits p (l + r) (b + 32)

/-- Enough to exclude the two packet sizes that were tight without markers.
    Elsewhere the looser upper bound for just the idle states suffices. -/
def leaf8 (d : Nat) := if d = 1 then 31 else if d = 2 then 63 else 32 * d

def limit8 : Nat → Nat
  | 0 => 1
  | d + 1 => max (leaf8 (d + 1)) (2 * limit8 d)

theorem idle_count {k b p : Nat} (codes : required k p ≤ words b) :
    257 ^ k ≤ words b := Nat.le_trans (Nat.le_add_right _ _) codes

theorem marked_packet {k b d : Nat} (codes : required k 8 ≤ words b)
    (budget : b ≤ 32 * (d + 1) + 1) : k ≤ leaf8 (d + 1) := by
  have hk := packet_cost (idle_count codes)
  unfold leaf8
  split
  · rename_i one
    by_cases small : k ≤ 31
    · exact small
    · have h : k = 32 := by omega
      have width : b = 33 := by omega
      subst k b
      exact False.elim ((Nat.not_le_of_gt labels32.2) codes)
  · split
    · rename_i two
      by_cases small : k ≤ 63
      · exact small
      · have h : k = 64 := by omega
        have width : b = 65 := by omega
        subst k b
        exact False.elim ((Nat.not_le_of_gt (by decide : words 65 < required 64 8)) codes)
    · omega

theorem eight_bound (d : Nat) {k b : Nat} (tree : LabelFits 8 k b)
    (budget : b ≤ 32 * d + 1) : k ≤ limit8 d := by
  induction d generalizing k b with
  | zero =>
    cases tree with
    | packet codes => exact Nat.le_trans (packet_cost (idle_count codes)).1 budget
    | branch => omega
  | succ d ih =>
    rw [limit8]
    cases tree with
    | packet codes => exact Nat.le_trans (marked_packet codes budget) (Nat.le_max_left _ _)
    | branch l r =>
      apply Nat.le_trans _ (Nat.le_max_right _ _)
      have hl := ih l (by omega)
      have hr := ih r (by omega)
      omega

theorem eight_at_897 {k b : Nat} (tree : LabelFits 8 k b) (budget : b ≤ 897) :
    k ≤ 4227858432 := by
  have h := eight_bound 28 tree budget
  have calc8 : limit8 28 = 4227858432 := by decide
  exact calc8 ▸ h

theorem eight_minimum {b : Nat} (tree : LabelFits 8 (2 ^ 32) b) : 898 ≤ b := by
  apply Nat.le_of_not_lt
  intro below
  have := eight_at_897 tree (by omega)
  omega

/-- A rectangular encoding gives every tag its own interval of packet ranks.
    The tagged rank fits by fits_mark. Some of these codes are left unused. -/
theorem rectangular {k p b : Nat} (cover : required k p ≤ (k * p + 1) * 257 ^ k)
    (width : (k * p + 1) * 257 ^ k ≤ 256 ^ b) (d : Nat) :
    LabelFits p (k * 2 ^ d) (b + 32 * d) := by
  induction d with
  | zero =>
    have codes := Nat.le_trans cover (Nat.le_trans width (fixed_width b))
    simpa using LabelFits.packet codes
  | succ d ih =>
    rw [Nat.pow_succ, ← Nat.mul_assoc, Nat.mul_two, Nat.mul_succ, ← Nat.add_assoc]
    exact LabelFits.branch ih ih

theorem seven_at_897 : LabelFits 7 (2 ^ 32) 897 :=
  rectangular (k := 32) (b := 33) (p := 7) (by decide) labels32.1 27

theorem eight_tight_at_897 : LabelFits 8 4227858432 897 :=
  rectangular (k := 63) (b := 65) (p := 8) (by decide) (by decide) 26

theorem eight_at_898 : LabelFits 8 (2 ^ 32) 898 :=
  rectangular (k := 32) (b := 34) (p := 8) (by decide) (by decide) 27

#print axioms eight_minimum
#print axioms seven_at_897
#print axioms eight_tight_at_897
#print axioms eight_at_898
end PackedState
