import WotsRadix
import WotsTable
open Finset
namespace Frontier
variable {k : ℕ}
def cost (j : Pos) := 2 ^ j.1.val
def weight (s : Finset Pos) := ∑ j ∈ s, cost j
def words := (univ : Finset Pos).powerset.filter fun s => weight s = 240
/-- The subset lists the one bits. Use the zero bits as affine coordinates,
which translates ordinary XOR by the sum of all labels. -/
def out (L : Labels k) (s : Finset Pos) := ∑ j ∈ univ \ s, L j
def W (L : Labels k) (u : V k) := ∑ s ∈ words, sg (dot (out L s) u)
def col (L : Labels k) (u : V k) (i : Fin 4) := wt fun j => dot (L (i,j)) u

theorem signs {ι : Type} (s : Finset ι) (f : ι → F) :
    (∏ j ∈ s, sg (f j)) = sg (∑ j ∈ s, f j) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [sg]
  | @insert j s h ih => rw [prod_insert h, sum_insert h, ih, sg_add]

theorem column_prod (a : Fin 32 → F) (w : ℕ) :
    (∏ j, ((base:ℤ)^w + sg (a j))) = factor w (wt a) := by
  have e : ∀ j, (base:ℤ)^w + sg (a j) =
      if a j ≠ 0 then (base:ℤ)^w - 1 else (base:ℤ)^w + 1 := by
    intro j; simp [sg, sub_eq_add_neg, apply_ite]
  simp only [e, prod_ite, prod_const]
  have h := card_filter_add_card_filter_not (s := univ) (fun j => a j ≠ 0)
  rw [card_univ, Fintype.card_fin] at h
  have hh : #{j | ¬ a j ≠ 0} = 32 - wt a := by unfold wt; omega
  rw [hh, factor, Nat.cast_mul, Nat.cast_pow, Nat.cast_pow, Nat.cast_sub (by
    exact Nat.one_le_pow _ _ (by decide : 0 < base))]
  simp [wt]

theorem expansion (L : Labels k) (u : V k) :
    (∑ s ∈ (univ : Finset Pos).powerset, (base:ℤ)^weight s * sg (dot (out L s) u)) =
    packed (col L u 0) (col L u 1) (col L u 2) (col L u 3) := by
  have p := prod_add (fun j : Pos => (base:ℤ)^cost j) (fun j => sg (dot (L j) u)) univ
  have e : ∀ s, dot (out L s) u = ∑ j ∈ univ \ s, dot (L j) u := by
    intro s; rw [dot_comm, out, map_sum]; exact sum_congr rfl fun j _ => dot_comm _ _
  simp only [← prod_pow_eq_pow_sum, weight, e, signs] at *
  rw [← p, Fintype.prod_prod_type]
  have aux (i : Fin 4) : (∏ j : Fin 32, ((base:ℤ)^cost (i,j) + sg (dot (L (i,j)) u))) =
      factor (2^i.val) (col L u i) := column_prod (fun j => dot (L (i,j)) u) _
  simp only [aux]
  simp only [Fin.prod_univ_succ, Fin.val_zero, Fin.val_succ, Fin.prod_univ_zero,
    mul_one, packed, Nat.cast_mul, col]
  simp [mul_assoc]

theorem W_eq (L : Labels k) (u : V k) :
    W L u = coeff (col L u 0) (col L u 1) (col L u 2) (col L u 3) := by
  have hc : (univ : Finset Pos).powerset.card = 2^128 := by simp [Pos]
  have hf : ∀ s, |sg (dot (out L s) u)| ≤ 1 := by intro s; unfold sg; split <;> decide
  have h := radix (univ : Finset Pos).powerset weight _ hf base (by rw [hc]; decide +kernel)
  rw [expansion] at h
  have hb : |W L u| ≤ (2:ℤ)^128 := calc
    _ ≤ _ := abs_sum_le_sum_abs _ _
    _ ≤ ∑ _s ∈ words, (1:ℤ) := sum_le_sum fun i _ => hf i
    _ ≤ _ := by
      have ht : words.card ≤ 2^128 := hc ▸ card_filter_le _ _
      rw [sum_const,nsmul_eq_mul,mul_one]; exact (show (words.card:ℤ) ≤ 2^128 by exact_mod_cast ht)
  let z := packed (col L u 0) (col L u 1) (col L u 2) (col L u 3)
  have h' : (readMid z : ℤ) = W L u % (base:ℤ) := by
    simpa only [readMid,z,W,words,Int.natCast_emod,Int.natCast_ediv,Nat.cast_add,Nat.cast_pow,
      Nat.cast_ofNat] using h
  have h1 := neg_le_abs (W L u)
  have h2 := le_abs_self (W L u)
  change W L u = center (readMid z)
  unfold center
  have bb : base = 2722258935367507707706996859454145691648 := by decide +kernel
  rw [bb] at h' ⊢
  split <;> omega
end Frontier
