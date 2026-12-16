import WotsModel
open Finset
namespace Frontier
variable {k r : ℕ}
def spec (L : Labels k) (u : V k) := if u = 0 then (0:ℤ) else W L u
def tr (f : V k → ℤ) (y : V k) := ∑ u, f u * sg (dot y u)
def J (f : V k → ℤ) := ∑ u, (f u)^2
/-- This is 2^(k+1) times the unnormalized variation T. -/
def mass (f : V k → ℤ) := ∑ y, |tr f y|
def cap (f : V k → ℤ) (p : ℤ) := ∀ u, |f u| ≤ p
def counts (L : Labels k) (y : V k) : ℤ := #{s ∈ words | out L s = y}

theorem W0 (L : Labels k) : W L 0 = M := by
  rw [W_eq]
  have e (i) : col L 0 i = 0 := by simp [col,wt]
  simp only [e]
  decide +kernel

theorem word_count : (words.card : ℤ) = M := by
  have h := W0 (k := 1) (fun _ => 0)
  simpa only [W,map_zero, show sg 0 = 1 by rfl, sum_const,nsmul_eq_mul,mul_one] using h

theorem invert (f : V k → ℤ) (x : V k) : tr (tr f) x = 2^k * f x := by
  unfold tr
  simp only [sum_mul, mul_assoc]
  rw [sum_comm]
  have h (u : V k) : (∑ y, sg (dot y u) * sg (dot x y)) = if u = x then (2:ℤ)^k else 0 := by
    simp_rw [dot_comm _ u]; exact delta _ _
  simp only [← mul_sum,h,mul_ite,mul_zero]; simp [mul_comm]

theorem count_formula (L : Labels k) (y : V k) :
    tr (spec L) y = 2^k * counts L y - M := by
  have e (u) : spec L u = W L u - (if u = 0 then M else 0) := by
    unfold spec; split <;> simp_all [W0]
  unfold tr
  simp only [e, sub_mul, sum_sub_distrib, ite_mul, zero_mul, sum_ite_eq', mem_univ,
    ↓reduceIte, map_zero, show sg 0 = 1 by rfl, mul_one]
  unfold W counts
  simp only [sum_mul]
  rw [sum_comm]
  simp only [delta, ← sum_boole, mul_sum, mul_ite, mul_one, mul_zero]

theorem parseval (f : V k → ℤ) : J (tr f) = 2^k * J f := by
  unfold J
  simp only [sq]
  conv => lhs; arg 2; ext y; lhs; unfold tr
  simp only [sum_mul, mul_assoc]
  rw [sum_comm,mul_sum]
  refine sum_congr rfl fun x _ => ?_
  rw [← mul_sum]
  have e : (∑ y, sg (dot y x) * tr f y) = tr (tr f) x :=
    sum_congr rfl fun y _ => by rw [dot_comm,mul_comm]
  rw [e,invert]; ring

theorem collision (L : Labels k) :
    J (spec L) = 2^k * (∑ y, counts L y ^ 2) - M^2 := by
  have e : tr (counts L) = W L := by
    funext u
    unfold tr counts W
    simp only [← sum_boole, sum_mul, ite_mul, one_mul, zero_mul]
    rw [sum_comm]; simp [dot_comm u]
  have h := parseval (counts L)
  rw [e] at h
  change J (spec L) = 2^k * J (counts L) - M^2
  rw [← h]
  have q (u) : spec L u ^ 2 = W L u ^ 2 - if u = 0 then M^2 else 0 := by
    by_cases hu : u = 0 <;> simp [spec,hu,W0]
  simp [J,q,sum_sub_distrib]

theorem peak_mass (f : V k → ℤ) (x : V k) : 2^k * |f x| ≤ mass f := by
  rw [← abs_of_nonneg (show (0:ℤ) ≤ 2^k from (pow_pos (by decide) _).le), ← abs_mul, ← invert]
  unfold tr mass
  refine (abs_sum_le_sum_abs _ _).trans (sum_le_sum fun y _ => ?_)
  rw [abs_mul,show |sg (dot x y)| = 1 by unfold sg; split <;> decide, mul_one]
  exact le_rfl

theorem restrict_J (f : V k → ℤ) (L : V r →ₗ[F] V k) (hl : Function.Injective L) :
    J (f ∘ L) ≤ J f := by
  unfold J
  rw [show (∑ u, (f ∘ L) u ^ 2) = ∑ u ∈ univ.image L, f u ^ 2 from
    (sum_image (f := fun u => f u ^ 2) hl.injOn).symm]
  exact sum_le_sum_of_subset_of_nonneg (subset_univ _) fun _ _ _ => sq_nonneg _

theorem restrict_mass (f : V k → ℤ) (L : V r →ₗ[F] V k) :
    2^k * mass (f ∘ L) ≤ 2^r * mass f := by
  have eq (z : V r) : 2^k * tr (f ∘ L) z =
      ∑ y, tr f y * (if pull L y = z then (2:ℤ)^r else 0) := by
    simp only [← delta, mul_sum]
    rw [sum_comm (s := (univ : Finset (V k)))]
    unfold tr
    rw [mul_sum]
    refine sum_congr rfl fun x _ => ?_
    rw [← mul_assoc,Function.comp_apply,← invert]
    conv => lhs; lhs; unfold tr
    rw [sum_mul]
    exact sum_congr rfl fun y _ => by rw [pull_dot,dot_comm (L x),mul_assoc]
  unfold mass
  rw [mul_sum]
  calc
    _ ≤ ∑ z : V r, ∑ y, |tr f y * (if pull L y = z then (2:ℤ)^r else 0)| := by
      refine sum_le_sum fun z _ => ?_
      rw [← abs_of_nonneg (show (0:ℤ) ≤ 2^k from (pow_pos (by decide) _).le), ← abs_mul,eq]
      exact abs_sum_le_sum_abs _ _
    _ = _ := by
      rw [sum_comm,mul_sum]
      refine sum_congr rfl fun y _ => ?_
      simp [mul_ite, apply_ite abs, abs_mul, mul_comm]
end Frontier
