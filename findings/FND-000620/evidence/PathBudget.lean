import Std

/-!
Arithmetic certificate for sequential path preparation at height 26.
All costs below count SHA-256 compressions. The proof of the schedule
in the accompanying text explains why these recurrences apply.
-/
namespace PathBudget

-- A partial tree of height h has one pending digest per set bit
-- in the count of child roots consumed. The next insertion merges
-- once per trailing one. A completed tree moves to the output list.
def pending : Nat → Nat → Nat
  | 0, _ => 0
  | h + 1, n => pending h (n / 2) + n % 2

def carries : Nat → Nat → Nat
  | 0, _ => 0
  | h + 1, n => if n % 2 = 0 then 0 else carries h (n / 2) + 1

theorem stack_limit (h n : Nat) : pending h n ≤ h ∧ carries h n ≤ h := by
  induction h generalizing n with
  | zero => exact ⟨Nat.le_refl _, Nat.le_refl _⟩
  | succ h ih =>
    have p := ih (n / 2)
    constructor
    · rw [pending]
      exact Nat.add_le_add p.1 (Nat.le_of_lt_succ (Nat.mod_lt n (by decide)))
    · rw [carries]
      split
      · exact Nat.zero_le _
      · exact Nat.succ_le_succ p.2

-- At height j there are 12-j finished siblings in the decreasing order.
theorem live (j : Fin 13) (n : Nat) :
    12 - j.val + pending j.val n ≤ 12 ∧ carries j.val n ≤ 12 := by
  have room : ∀ i : Fin 13, 12 - i.val + i.val ≤ 12 ∧ i.val ≤ 12 := by
    decide +kernel
  have p := stack_limit j.val n
  exact ⟨Nat.le_trans (Nat.add_le_add_left p.1 _) (room j).1,
         Nat.le_trans p.2 (room j).2⟩

def forest : Nat → Nat
  | 0 => 0
  | n + 1 => 2^n + forest n

def b := 2^13
def leaf := 32 * 16 + (22 + 32 * 16 + 9 + 63) / 64
def low := (b - 1) * leaf + (b - 1 - 13)
def ahead := b * leaf + (b - 1) + 12
def personal := 7 + 32 + 240 + 2^16

theorem schedule :
    forest 13 = b - 1 ∧ b * b = 2^26 ∧
    leaf = 521 ∧ low = 4275689 ∧ ahead = 4276235 ∧
    personal = 65815 ∧ low + ahead + personal = 8617739 ∧
    5 * (low + ahead + personal) < 10^9 := by decide +kernel

-- Either two complete paths plus the lower forest, or a current path,
-- a partial upper forest and a height-13 root computation. Reserve one
-- additional digest for a hash output separate from its inputs.
theorem digest_bytes :
    16 * (13 + 13) = 416 ∧
    16 * (max (13 + 13 + 13) (13 + 12 + 14) + 1) = 640 := by decide +kernel

-- Lower height r gives w consecutive calls. Each must build w-1 leaves
-- for its own path. Fit the jobs for the next path into these w calls.
def width (r : Nat) := 2^r
def jobs (r : Nat) := 2^(26-r) - 1
def peak (r : Nat) := (jobs r + width r - 1) / width r
def fresh (r : Nat) := width r - 1 + width r * peak r

theorem split_scan : ∀ r : Fin 27,
    jobs r ≤ width r * peak r ∧
    (peak r = 0 ∨ width r * (peak r - 1) < jobs r) ∧
    (r.val = 13 ∨ 20479 ≤ fresh r) := by decide +kernel

theorem unique_minimum :
    peak 13 = 1 ∧ fresh 13 = 16383 ∧
    8617739 < 20479 * leaf := by decide +kernel

#print axioms stack_limit
#print axioms live
#print axioms schedule
#print axioms digest_bytes
#print axioms split_scan
#print axioms unique_minimum

end PathBudget
