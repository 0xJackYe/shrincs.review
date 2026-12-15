-- SPDX-License-Identifier: MIT
-- PRF-000032 / TASK-045367
import MeanSplits

/-!
# Uniform coins and the nine adjacent comparisons

Process a prefix of equal trials while carrying the already split coins
as the suffix. At fixed mean, decreasing the budget decreases coverage.
-/

open Finset
noncomputable section
namespace FixedMean

theorem rotate_two {α : Type} (x : α) (l t : List α) :
    (x::x::(l ++ t)).Perm (l ++ x::x::t) := by
  have h : ([x,x] ++ l).Perm (l ++ [x,x]) := List.perm_append_comm
  simpa only [List.append_assoc, List.cons_append, List.nil_append] using h.append_right t

theorem split_run (k : ℕ) (x : ℝ) (tail : List ℝ)
    (hx : 0 ≤ x) (hx' : x+x ≤ 1) (ht : Valid tail)
    (hs : (k:ℝ)*(x+x) + tail.sum ≤ 1/32) :
    Splits (List.replicate k (x+x) ++ tail) (List.replicate (2*k) x ++ tail) := by
  induction k generalizing tail with
  | zero => simpa using (Splits.reorder (List.Perm.refl tail))
  | succ k ih =>
    let l := List.replicate k (x+x)
    have hv : Valid (l ++ tail) := by
      intro p hp
      rcases List.mem_append.mp hp with hl | hu
      · rw [(List.mem_replicate.mp hl).2]
        exact ⟨add_nonneg hx hx, hx'⟩
      · exact ht p hu
    have ht' : Valid (x::x::tail) :=
      valid_cons.mpr ⟨⟨hx, by linarith⟩, valid_cons.mpr ⟨⟨hx, by linarith⟩, ht⟩⟩
    rw [Nat.cast_succ] at hs
    have cut := Splits.cut hx hx hv (by
      simp only [l, List.sum_append, List.sum_replicate, nsmul_eq_mul]
      linarith only [hs])
    have sub := ih (x::x::tail) ht' (by
      simp only [List.sum_cons]
      linarith only [hs])
    have path := cut.join ((Splits.reorder (rotate_two x l tail)).join sub)
    rw [List.replicate_succ, List.cons_append, Nat.mul_succ, List.replicate_add,
      List.append_assoc]
    exact path

def weight (n : ℕ) : ℝ := 1 / (32 * (n:ℝ))
def trials (n : ℕ) : List ℝ := List.replicate n (weight n)
def G (n : ℕ) : ℝ := av (trials n) f

theorem mass_eq (n : ℕ) (hn : 0 < n) : (trials n).sum = 1/32 := by
  rw [trials, List.sum_replicate, nsmul_eq_mul, weight]
  have h : 0 < (n:ℝ) := by positivity
  field_simp

theorem wider (n : ℕ) (hn : 0 < n) : Splits (trials n) (trials (2*n)) := by
  have h : 0 < (n:ℝ) := by positivity
  have he : weight n = weight (2*n) + weight (2*n) := by
    unfold weight
    push_cast
    field_simp
    ring
  have hu : weight n ≤ 1 := by
    have h₁ : (1:ℝ) ≤ n := by exact_mod_cast hn
    rw [weight, div_le_iff₀ (by positivity)]
    linarith
  have hm := mass_eq n hn
  rw [trials, List.sum_replicate, nsmul_eq_mul, he] at hm
  have a := split_run n (weight (2*n)) [] (by unfold weight; positivity)
    (he ▸ hu) (by simp [Valid]) (by simpa only [List.sum_nil, add_zero] using hm.le)
  rw [trials, trials, he]
  simpa only [List.append_nil] using a

theorem release (n : ℕ) (hn : 0 < n) :
    dropSq (trials n) (trials (2*n)) = 1/(4096*(n:ℝ)) := by
  have h : 0 < (n:ℝ) := by positivity
  simp only [dropSq, squares, trials, List.map_replicate, List.sum_replicate,
    nsmul_eq_mul, weight, Nat.cast_mul, Nat.cast_ofNat]
  field_simp
  ring

theorem doubling (n : ℕ) (hn : 0 < n) :
    980 < 4096*(n:ℝ)*8192^10*(G (2*n) - G n) ∧
    4096*(n:ℝ)*8192^10*(G (2*n) - G n) < 3400 := by
  have h : 0 < (n:ℝ) := by positivity
  have a := (wider n hn).strict (by rw [release n hn]; positivity)
  rw [release n hn, gain] at a
  have lo := mul_lt_mul_of_pos_left a.1 (show 0 < 4096*(n:ℝ) by positivity)
  have hi := mul_lt_mul_of_pos_left a.2 (show 0 < 4096*(n:ℝ) by positivity)
  field_simp at lo hi
  unfold G
  constructor <;> linarith only [lo, hi]

def budget (p : ℕ) := 2^(40-p)

theorem nine (p : ℕ) (hp : p < 9) :
    980 < 4096*(budget (p+1):ℝ)*8192^10*(G (budget p) - G (budget (p+1))) ∧
    4096*(budget (p+1):ℝ)*8192^10*(G (budget p) - G (budget (p+1))) < 3400 := by
  have h : budget p = 2 * budget (p+1) := by
    unfold budget
    rw [show 40-p = 40-(p+1)+1 by omega, pow_succ']
  rw [h]
  exact doubling _ (by unfold budget; positivity)

theorem decreases (p : ℕ) (hp : p < 9) : G (budget (p+1)) < G (budget p) := by
  by_contra! h
  have hu := mul_nonpos_of_nonneg_of_nonpos
    (show 0 ≤ 4096*(budget (p+1):ℝ)*8192^10 by positivity) (sub_nonpos.mpr h)
  linarith only [hu, (nine p hp).1]

end FixedMean
