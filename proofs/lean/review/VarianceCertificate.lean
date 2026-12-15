-- SPDX-License-Identifier: MIT
-- PRF-000022 / TASK-031021
import VarianceFormulas
import VarianceIntervals

/-!
# Finite expressions for checking the full-load formulas

The expressions below are parameterized by the exponents of the
instance count, leaf count and denominator. Each has a real-value
lemma relating it to the probabilistic development.
-/

open Finset
open scoped BigOperators
noncomputable section
namespace DrawVariance
namespace Certificate
open Enclosure Enclosure.Term

def A (e j : ℕ) : Term := (1 - inv2 e)^j
def W (e k j : ℕ) : Term := num (2^e)^k * (-1:Term)^j * choose k j
def P (n b : ℕ) (x : Term) : Term := (1 + (x-1) * inv2 b)^n
def R (n b : ℕ) (x y : Term) : Term :=
  (1 + (x-1) * inv2 b + (y-1) * inv2 b)^n

def dif (n b e k r : ℕ) : Term :=
  series (fun j => W e k j * (A e j - 1)^r * P (n-r) b (A e j)) (k+1)

def cross (n b e k : ℕ) : Term :=
  series (fun i => series (fun j =>
    W e k i * W e k j * R n b (A e i) (A e j)) (k+1)) (k+1)

def high (e k i j : ℕ) : Term :=
  let t := num (2^e)
  (t - 2*t^2)^j * (t*(t-1))^(i-j) * choose i j * (t^2)^(k-i) * choose k i

def second (n b e k : ℕ) : Term :=
  series (fun i => series (fun j => high e k i j *
    P n b (A e j * (1 - 2 * inv2 e)^(i-j))) (i+1)) (k+1)

def covar (b r : ℕ) : Term :=
  let l := num (2^b)
  let rate := inv2 b
  l * (rate*(1-rate))^r + l * (l-1) * (-(rate^2))^r

def part (n b e k z r : ℕ) : Term :=
  choose n r * ((dif n b e k r * inv2 z)^2 * covar b r)

def repeatPart (n b e k z : ℕ) : Term :=
  num (2^b) * (second n b e k - dif n b e (2*k) 0) * (inv2 z)^2

def whole (n b e k z : ℕ) : Term :=
  let l := num (2^b)
  (l * second n b e k + l * (l-1) * cross n b e k) * (inv2 z)^2 -
    (l * dif n b e k 0 * inv2 z)^2

lemma A_eq (e j : ℕ) : (A e j).value = base (2^e) j := by
  simp only [A, value_pow, value_sub, value_one, value_inv2, base, a₁, Nat.cast_pow,
    Nat.cast_ofNat]

lemma W_eq (e k j : ℕ) : (W e k j).value = coef (2^e) k j := by
  simp only [W, value_mul, value_pow, value_num, value_neg, value_one, value_choose, coef]

lemma P_eq (n b : ℕ) (x : Term) : (P n b x).value = pg n (2^b) x.value := by
  simp only [P, value_pow, value_add, value_mul, value_sub, value_one, value_inv2,
    pg, Nat.cast_pow, Nat.cast_ofNat]

lemma R_eq (n b : ℕ) (x y : Term) :
    (R n b x y).value = pg₂ n (2^b) x.value y.value := by
  simp only [R, value_pow, value_add, value_mul, value_sub, value_one, value_inv2,
    pg₂, Nat.cast_pow, Nat.cast_ofNat]

theorem dif_eq (n b e k r : ℕ) :
    (dif n b e k r).value = d n (2^b) (2^e) k r := by
  simp only [dif, value_series, value_mul, value_pow, value_sub, value_one, A_eq,
    W_eq, P_eq, d]

theorem cross_eq (n b e k : ℕ) :
    (cross n b e k).value = Epair n (2^b) (2^e) k := by
  simp only [cross, value_series, value_mul, R_eq, A_eq, W_eq, Epair]

lemma high_eq (e k i j : ℕ) : (high e k i j).value = weight (2^e) k i j := by
  simp only [high, value_pow, value_mul, value_sub, value_num, value_two, value_one,
    value_choose, weight]

theorem second_eq (n b e k : ℕ) :
    (second n b e k).value = E₂ n (2^b) (2^e) k := by
  simp only [second, value_series, value_mul, value_pow, value_sub, value_two, value_one,
    value_inv2, high_eq, P_eq, A_eq, E₂, atom, a₂, Nat.cast_pow, Nat.cast_ofNat,
    div_eq_mul_inv, one_mul]

lemma covar_eq (b r : ℕ) : (covar b r).value = gram (2^b) r := by
  simp only [covar, value_add, value_mul, value_sub, value_pow, value_neg, value_one,
    value_num, value_inv2, gram, h, Nat.cast_pow, Nat.cast_ofNat]

theorem part_eq (n b e k z r : ℕ) :
    (part n b e k z r).value = V n (2^b) (2^e) k (2^z) r := by
  simp only [part, value_mul, value_pow, value_choose, value_inv2, covar_eq,
    dif_eq, V, div_eq_mul_inv, one_mul]

theorem repeat_eq (n b e k z : ℕ) :
    (repeatPart n b e k z).value = B n (2^b) (2^e) k (2^z) := by
  rw [noise_closed]
  simp only [repeatPart, value_mul, value_sub, value_pow, value_num, value_inv2,
    second_eq, dif_eq, bClosed, div_eq_mul_inv, one_mul, inv_pow]

theorem whole_eq (n b e k z : ℕ) :
    (whole n b e k z).value = total n (2^b) (2^e) k (2^z) := by
  rw [total_closed]
  simp only [whole, value_mul, value_add, value_sub, value_pow, value_num, value_one,
    value_inv2, second_eq, cross_eq, dif_eq, totalClosed, div_eq_mul_inv, one_mul, inv_pow]

end Certificate

end DrawVariance
end
