import CrowdedUpper
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Series
import Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp
open Finset Real
open scoped BigOperators
noncomputable section
namespace Crowded
attribute [local irreducible] L p D
set_option maxRecDepth 8192
set_option maxHeartbeats 1600000

def poly (u : ℝ) : ℕ → ℝ
  | 0 => 1 / (128-u)
  | n+1 => 4*poly u n + 2*u*(poly u n)^2

lemma poly_nn (u : ℝ) (h : 0 ≤ u) (hu : u < 128) (n : ℕ) : 0 ≤ poly u n := by
  induction n with
  | zero => exact div_nonneg zero_le_one (sub_nonneg.mpr hu.le)
  | succ n ih => rw [poly]; positivity

lemma doubleStep (x y u b : ℝ) (h : cosh y ≤ 1+x^2*b) (hx : x^2 ≤ u)
    (hb : 0 ≤ b) : cosh (2*y) ≤ 1+x^2*(4*b+2*u*b^2) := by
  have hs := pow_le_pow_left₀ (cosh_pos _).le h 2
  rw [two_mul,cosh_add]
  linarith only [hs,cosh_sq_sub_sinh_sq y,mul_le_mul_of_nonneg_right hx
    (mul_nonneg (sq_nonneg x) (sq_nonneg b))]

lemma envelope (x u : ℝ) (hx : x^2 ≤ u) (hu : u < 128) :
    cosh x ≤ 1+x^2*poly u 3 := by
  have h0 := (sq_nonneg x).trans hx
  have h : cosh (x/8) ≤ 1+x^2*poly u 0 := by
    refine (cosh_le_exp_half_sq _).trans ((geomExp _ (by linarith only [hx,hu])).trans ?_)
    rw [poly,show (x/8)^2/2 = x^2/128 by ring]
    have h1 : 0 < 128-u := by linarith
    have h2 : 0 < 1-x^2/128 := by linarith
    rw [mul_one_div]
    apply add_le_add le_rfl
    rw [div_le_div_iff₀ h2 h1]
    linarith only [mul_le_mul_of_nonneg_right hx (sq_nonneg x)]
  have a : cosh (x/4) ≤ 1+x^2*poly u 1 := by
    rw [show x/4 = 2*(x/8) by ring]
    exact doubleStep _ _ _ _ h hx (poly_nn u h0 hu 0)
  have b : cosh (x/2) ≤ 1+x^2*poly u 2 := by
    rw [show x/2 = 2*(x/4) by ring]
    exact doubleStep _ _ _ _ a hx (poly_nn u h0 hu 1)
  have c := doubleStep _ _ _ _ b hx (poly_nn u h0 hu 2)
  rw [show 2*(x/2) = x by ring] at c
  exact c

def rate (e : Bool) : ℝ := if e then 2000000 else 1000000
def budget (e : Bool) : ℝ := if e then 82 else 81
def variance (e : Bool) (j : ℕ) : ℝ :=
  if e then 1/(j:ℝ) + (j.choose 2 : ℝ)/8192 else 1
def radius (e : Bool) (j : ℕ) := (rate e * v j)^2
def priceAt (e : Bool) (j : ℕ) := radius e j * variance e j * poly (radius e j) 3

lemma radius_small (e : Bool) (j : ℕ) (hj : j ≤ 7) : radius e j < 128 := by
  have ht : 0 ≤ rate e := by cases e <;> norm_num [rate]
  have hv : 0 ≤ v j := by unfold v D; positivity
  exact (pow_le_pow_left₀ (mul_nonneg ht hv) (mul_le_mul_of_nonneg_left (v_mono hj) ht) 2).trans_lt
    (by cases e <;> norm_num [rate,v,D])

lemma price_nn (e : Bool) (j : ℕ) (hj : j < 8) : 0 ≤ priceAt e j := by
  have h : 0 ≤ radius e j := sq_nonneg _
  have k : 0 ≤ variance e j := by unfold variance; split <;> positivity
  exact mul_nonneg (mul_nonneg h k) (poly_nn _ h (radius_small _ _ (show j ≤ 7 by omega)) _)

def guard (e : Bool) (m : ℕ) := 1 + ∑ j ∈ range 8, hit j m * priceAt e j

lemma guard_ge (e : Bool) (m : ℕ) : 1 ≤ guard e m :=
  le_add_of_nonneg_right (sum_nonneg fun j hj =>
    mul_nonneg (hit_nn _ _) (price_nn e j (mem_range.mp hj)))

lemma guard_at (e : Bool) (m : ℕ) (hm : m ≤ 7) : 1 + priceAt e m ≤ guard e m := by
  apply add_le_add le_rfl
  refine le_trans ?_ (single_le_sum (f := fun j => hit j m * priceAt e j) (fun j hj =>
    mul_nonneg (hit_nn _ _) (price_nn e j (mem_range.mp hj))) (mem_range.mpr (by omega : m < 8)))
  simp [hit]

lemma guard_mono (e : Bool) : Monotone (guard e) := by
  intro x y h
  exact add_le_add le_rfl (sum_le_sum fun j hj =>
    mul_le_mul_of_nonneg_right (hit_mono j h) (price_nn e j (mem_range.mp hj)))

lemma arithmetic (e : Bool) :
    (∑ j ∈ range 8, upper j * priceAt e j) ≤ budget e / L := by
  cases e <;> norm_num [sum_range_succ,priceAt,radius,variance,rate,v,D,poly,upper,budget,L,
    Nat.factorial,Nat.choose]

lemma singleGuard (e : Bool) (i : Tree) :
    (𝔼 a : Draws, guard e (count a i)) ≤ exp (budget e / L) := by
  unfold guard
  rw [expect_add_distrib,Fintype.expect_const,expect_sum_comm,add_comm]
  refine le_trans ?_ (add_one_le_exp _)
  refine add_le_add (le_trans ?_ (arithmetic e)) le_rfl
  refine sum_le_sum fun j hj => ?_
  rw [← expect_mul]
  exact mul_le_mul_of_nonneg_right (hit_bound i j) (price_nn e j (mem_range.mp hj))

lemma tensorGuard (e : Bool) (u : Finset Tree) :
    (𝔼 a : Draws, ∏ i ∈ u, guard e (count a i)) ≤ exp (budget e / L)^u.card := by
  have hn (j : ℕ) := zero_le_one.trans (guard_ge e j)
  induction u using Finset.induction_on with
  | empty => simp
  | @insert i u hi ih =>
    have h : off i (fun l => ∏ k ∈ u, guard e (l k)) := by
      intro l m hm
      exact product_le u (fun _ _ => hn _) (fun k hk =>
        guard_mono e (hm k (fun eq => hi (eq ▸ hk))))
    simp only [prod_insert hi,card_insert_of_notMem hi,pow_succ']
    exact (correlation i p _ _ (guard_mono e) h).trans
      (mul_le_mul (singleGuard e i) ih
        (expect_nonneg fun _ _ => prod_nonneg fun _ _ => hn _) (exp_pos _).le)

theorem allGuard (e : Bool) :
    (𝔼 a : Draws, ∏ i, guard e (count a i)) ≤ exp (budget e) := by
  refine (tensorGuard e univ).trans ?_
  rw [card_univ,Fintype.card_fin,← exp_nat_mul,exp_le_exp]
  cases e <;> norm_num [L,budget]

end Crowded
#print axioms Crowded.allGuard
