import Mathlib

/-!
# One-cell check (shrincs.review TASK-030543), exact rational verification for N = 2, 4, 8

Walsh basis w_h indexed by n-bit strings (h : Fin (2^n)), w_0 constant.
B_0 = I; for g ≠ 0, B_g fixes w_0, negates w_g and maps w_h to w_(h xor g) otherwise.
C = (1/N) Σ_g B_g.  Computational basis: e_x = N^(-1/2) Σ_h (-1)^(popcount (x and h)) w_h,
so the computational matrix of C is (1/N) H Ĉ H with the ±1 Hadamard matrix H (H H = N I).
All matrices here are real rational, so C* = Cᵀ.
Eff = (1/N) C*C + (1 - 1/N) |0⟩⟨0| is the averaged effect (matching label weight 1/N, missing
label weight 1 - 1/N, missing label effect = computational zero projector, y = 0).
u = e_0 - (1/N) 1 spans the centered target; S = u⊥ is the centered-target complement.
-/

namespace OneCell

open Matrix

def bits : ℕ → ℕ → ℕ
  | 0, _ => 0
  | k + 1, m => m % 2 + bits k (m / 2)

/-- (-1)^(popcount (x and h)) on n-bit strings. -/
def sgn (n x h : ℕ) : ℚ := if bits n (x &&& h) % 2 = 0 then 1 else -1

abbrev V (n : ℕ) := Fin (2 ^ n)

/-- B_g in Walsh coordinates; column h is B_g w_h. -/
def B (n : ℕ) (g : V n) : Matrix (V n) (V n) ℚ := fun i h =>
  if g.val = 0 ∨ h.val = 0 then (if i = h then 1 else 0)
  else if h = g then (if i = h then -1 else 0)
  else if i.val = h.val ^^^ g.val then 1 else 0

def Chat (n : ℕ) : Matrix (V n) (V n) ℚ := (1 / (2 ^ n : ℚ)) • ∑ g, B n g

/-- Claimed form: 1 on the constant, (J - I)/N on the other Walsh coordinates. -/
def ChatClaim (n : ℕ) : Matrix (V n) (V n) ℚ := fun i j =>
  if i.val = 0 ∧ j.val = 0 then 1
  else if i.val = 0 ∨ j.val = 0 ∨ i = j then 0 else 1 / (2 ^ n : ℚ)

def H (n : ℕ) : Matrix (V n) (V n) ℚ := fun x h => sgn n x.val h.val

def Ccomp (n : ℕ) : Matrix (V n) (V n) ℚ := (1 / (2 ^ n : ℚ)) • (H n * Chat n * H n)

def Gram (n : ℕ) : Matrix (V n) (V n) ℚ := (Ccomp n)ᵀ * Ccomp n

def P0 (n : ℕ) : Matrix (V n) (V n) ℚ := fun i j => if i.val = 0 ∧ j.val = 0 then 1 else 0

def Eff (n : ℕ) : Matrix (V n) (V n) ℚ :=
  (1 / (2 ^ n : ℚ)) • Gram n + (1 - 1 / (2 ^ n : ℚ)) • P0 n

def one (n : ℕ) : V n → ℚ := fun _ => 1
def u (n : ℕ) : V n → ℚ := fun i => (if i.val = 0 then 1 else 0) - 1 / (2 ^ n : ℚ)
/-- Orthogonal projection onto u⊥. -/
def projS (n : ℕ) (w : V n → ℚ) : V n → ℚ :=
  w - (dotProduct (u n) w / dotProduct (u n) (u n)) • u n
/-- f_j = e_j - e_(N-1), 1 ≤ j ≤ N-2: zero sum, zero at 0. -/
def f (n : ℕ) (j : V n) : V n → ℚ := fun i =>
  (if i = j then 1 else 0) - (if i.val = 2 ^ n - 1 then 1 else 0)

/-- Everything the task states about the one-cell example, at size N = 2^n. -/
def Check (n : ℕ) : Prop :=
  (∀ g, (B n g)ᵀ * B n g = 1) ∧
  Chat n = ChatClaim n ∧
  H n * H n = (2 ^ n : ℚ) • (1 : Matrix (V n) (V n) ℚ) ∧
  (∀ x : V n, x.val ≠ 0 → Gram n ⟨0, by positivity⟩ x = 4 * (2 ^ n - 1) / (2 ^ n) ^ 3) ∧
  dotProduct (u n) (one n) = 0 ∧
  projS n (Eff n *ᵥ one n) = (2 / 2 ^ n - 1 / (2 ^ n) ^ 2 : ℚ) • one n ∧
  (∀ j : V n, 0 < j.val → j.val < 2 ^ n - 1 →
    dotProduct (u n) (f n j) = 0 ∧ Eff n *ᵥ f n j = (1 / (2 ^ n) ^ 3 : ℚ) • f n j)

instance (n : ℕ) : Decidable (Check n) := by unfold Check; infer_instance

theorem check_N2 : Check 1 := by decide +kernel
theorem check_N4 : Check 2 := by decide +kernel
theorem check_N8 : Check 3 := by decide +kernel

/-- The compressed constant-direction eigenvalue equals the d = 1 bound coefficient. -/
theorem eig_eq_bound (N : ℝ) (hN : N ≠ 0) : 2 / N - 1 / N ^ 2 = 1 - (1 - 1 / N) ^ 2 := by
  field_simp; ring

end OneCell

#print axioms OneCell.check_N2
#print axioms OneCell.check_N4
#print axioms OneCell.check_N8
#print axioms OneCell.eig_eq_bound
