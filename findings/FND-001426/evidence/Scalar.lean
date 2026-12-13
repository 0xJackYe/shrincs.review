import Init

/- Independent integer certificates for the two probability estimates.
   d = N - 1. No probability library, oracle implementation or project import.
   Lean 4.33.1. -/
namespace RowBounds

-- (1 + 1/d)^m ≥ 1 + m/d, with denominators cleared.
theorem reciprocal (d m : Nat) :
    (d + m) * d^m ≤ d * (d + 1)^m := by
  induction m with
  | zero => simp
  | succ m ih =>
    rw [Nat.pow_succ, Nat.pow_succ, ← Nat.mul_assoc d ((d+1)^m)]
    refine Nat.le_trans ?_ (Nat.mul_le_mul_right (d+1) ih)
    have h := Nat.mul_le_mul_right (d^m) (Nat.le_add_right d m)
    rw [← Nat.add_assoc, Nat.add_mul, Nat.one_mul, Nat.mul_add, Nat.mul_one,
        Nat.mul_assoc, Nat.mul_comm (d^m) d]
    exact Nat.add_le_add_left h _

-- k observed misses, m unobserved competitors, m+k=d.
-- 2*(d/(d+1))^m - 1 ≤ k/(d+m).
theorem classical (d m k : Nat) (partition : m + k = d) :
    (d + m) * (2 * d^m) ≤ (d + m + k) * (d + 1)^m := by
  have h : d + m + k = 2 * d := by omega
  rw [h, Nat.mul_left_comm, Nat.mul_assoc]
  exact Nat.mul_le_mul_left 2 (reciprocal d m)

-- k/(d+m) ≤ (2q+1)/(d+1) whenever 1 ≤ d and k ≤ q.
theorem compareRow (d m k q : Nat) (hd : 0 < d) (hk : k ≤ q) :
    k * (d + 1) ≤ (2*q + 1) * (d + m) := by
  have h : d + 1 ≤ 2 * (d + m) := by omega
  refine Nat.le_trans (Nat.mul_le_mul hk h) ?_
  rw [← Nat.mul_assoc, Nat.mul_comm q 2]
  exact Nat.mul_le_mul_right _ (by omega)

-- N = d+1 is divisible by 8, N ≥ 64. This includes N = 2^128.
-- ρ = (d/(d+1))^d ≤ 2/5, so the reference payoff for guessing zero is ≤ -1/5.
theorem reference (d s : Nat) (blocks : s*8 = d+1) (size : 63 ≤ d) :
    5 * d^d ≤ 2 * (d + 1)^d := by
  have h : 9 * d^s ≤ 8 * (d + 1)^s := by
    apply Nat.le_of_mul_le_mul_left (c := d) _ (by omega)
    calc
      d * (9 * d^s) = (d * 9) * d^s := by rw [Nat.mul_assoc]
      _ ≤ (8 * (d+s)) * d^s := Nat.mul_le_mul_right _ (by omega)
      _ ≤ 8 * (d * (d+1)^s) := by
        rw [Nat.mul_assoc]
        exact Nat.mul_le_mul_left _ (reciprocal d s)
      _ = d * (8 * (d+1)^s) := by ac_rfl
  have scaled := Nat.pow_le_pow_left h 8
  rw [Nat.mul_pow, Nat.mul_pow, ← Nat.pow_mul, ← Nat.pow_mul, blocks,
      Nat.pow_succ d d, Nat.pow_succ (d+1) d] at scaled
  apply Nat.le_of_mul_le_mul_left (c := 2 * 9^8 * d) _ (by omega)
  calc
    2 * 9^8 * d * (5 * d^d) = 10 * (9^8 * (d^d * d)) := by
      change 2 * 9^8 * d * (5 * d^d) = (2 * 5) * (9^8 * (d^d * d))
      ac_rfl
    _ ≤ 10 * (8^8 * ((d+1)^d * (d+1))) := Nat.mul_le_mul_left _ scaled
    _ = (10 * 8^8 * (d+1)) * (d+1)^d := by ac_rfl
    _ ≤ (2 * 9^8 * d * 2) * (d+1)^d := Nat.mul_le_mul_right _ (by omega)
    _ = 2 * 9^8 * d * (2 * (d+1)^d) := by rw [Nat.mul_assoc _ 2]

theorem shrincs (d : Nat) (hn : d+1 = 2^128) :
    5 * d^d ≤ 2 * (d+1)^d := by
  exact reference d (2^125) (by omega) (by omega)

-- Once the signed reference and norm estimates have been established, bound
-- the real signed payoff. The assumptions are multiplied through by 5.
open Lean.Grind
theorem payoff {R : Type} [CommRing R] [LE R] [LT R]
    [Std.IsLinearOrder R] [Std.LawfulOrderLT R] [OrderedRing R]
    (a e original referenceScore : R)
    (bias : 5 * referenceScore ≤ -(a*a))
    (perturb : original ≤ referenceScore + 2*a*e + e*e) :
    original ≤ 6*e*e := by
  have sq : 0 ≤ (a-5*e)^2 := OrderedRing.sq_nonneg
  grind

end RowBounds
