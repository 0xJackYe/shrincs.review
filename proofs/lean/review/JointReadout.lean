-- SPDX-License-Identifier: MIT
import Mathlib.Tactic.LinearCombination
import Mathlib.Algebra.BigOperators.Associated
import Mathlib.Data.Nat.Prime.Basic
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Analysis.Complex.Basic
import Mathlib.LinearAlgebra.Matrix.Rank
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.FunProp
import Mathlib.Data.Finset.Powerset

/-! Certain joint readout (TASK-031023). All arrays use orthonormal coordinates.
The main result is joint_readout. See phase for the normalized equality case,
schmidt for the full flattening and pre_tensor/post_tensor for the two effects. -/

open Finset
noncomputable section
namespace JointReadout

/-- Group sizes are m+1 and n+1. Use the normalized constant vector and
an orthonormal basis of the zero-sum subspace in each group. -/
structure Cell where
  m : ℕ
  n : ℕ

def Cell.p (a : Cell) : ℝ := (a.m + 1 : ℝ) / (a.m + 1 + (a.n + 1) : ℝ)

theorem Cell.pos (a : Cell) : 0 < a.p := by unfold Cell.p; positivity
theorem Cell.lt (a : Cell) : a.p < 1 := by
  unfold Cell.p
  rw [div_lt_one (by positivity)]
  linarith [Nat.cast_nonneg (α := ℝ) a.n]

variable {I : Type} [Fintype I] [DecidableEq I] (c : I → Cell)

def r (S : Finset I) := ∏ i ∈ S, (c i).p
def d (S : Finset I) := 1 - r c S
def w (S : Finset I) := r c S * ∏ i ∈ Sᶜ, (1 - (c i).p)
def b (S : Finset I) := Real.sqrt (w c S)

omit [Fintype I] [DecidableEq I] in
lemma rp (S : Finset I) : 0 < r c S := prod_pos fun i _ => (c i).pos
lemma wp (S : Finset I) : 0 < w c S :=
  mul_pos (rp c S) (prod_pos fun i _ => sub_pos.mpr (c i).lt)
lemma bp (S : Finset I) : 0 < b c S := Real.sqrt_pos_of_pos (wp c S)
lemma bs (S : Finset I) : b c S ^ 2 = w c S := Real.sq_sqrt (wp c S).le

omit [Fintype I] in
lemma gap {S : Finset I} {i : I} (h : i ∈ S) : 1 - (c i).p ≤ d c S := by
  apply sub_le_sub_left
  unfold r
  rw [← mul_prod_erase S _ h]
  exact mul_le_of_le_one_right (c i).pos.le
    (prod_le_one₀ (fun j _ => (c j).pos.le) fun j _ => (c j).lt.le)

def Root (x : ℝ) : Prop :=
  0 < x ∧ (∀ i, x < 1 - (c i).p) ∧ ∑ S, w c S / (d c S - x) = 0

variable {c} {x : ℝ}

lemma above (hx : Root c x) {S : Finset I} (h : S ≠ ∅) : x < d c S := by
  obtain ⟨i, hi⟩ := nonempty_iff_ne_empty.mpr h
  exact (hx.2.1 i).trans_le (gap c hi)

lemma denom (hx : Root c x) (S : Finset I) : d c S - x ≠ 0 := by
  by_cases h : S = ∅
  · simp [h, d, r, hx.1.ne']
  exact (sub_pos.mpr (above hx h)).ne'

variable (c)

/-- Multiply the secular equation by x to remove the pole at zero.
At the product benchmark the singleton alone balances the empty term. -/
theorem root_exists [Nontrivial I] :
    ∃ x, Root c x ∧ ∀ i, x < (1 - (c i).p)^2 := by
  obtain ⟨i, _, hi⟩ := exists_min_image univ (fun j => 1 - (c j).p) univ_nonempty
  let a := 1 - (c i).p
  have ha : 0 < a := sub_pos.mpr (c i).lt
  have hlt : a^2 < a := by nlinarith [show a < 1 from sub_lt_self _ (c i).pos]
  let T : Finset (Finset I) := univ.erase ∅
  have hd : ∀ S ∈ T, a^2 < d c S := by
    intro S hS
    obtain ⟨j,hj⟩ := nonempty_iff_ne_empty.mpr (mem_erase.mp hS).1
    exact hlt.trans_le ((hi j (mem_univ _)).trans (gap c hj))
  let f := fun y : ℝ => ∑ S ∈ T, w c S * y / (d c S - y)
  have hc : ContinuousOn f (Set.Icc 0 (a^2)) := by
    apply continuousOn_finsetSum
    intro S hS
    exact (continuousOn_const.mul continuousOn_id).div (continuousOn_const.sub continuousOn_id)
      fun y hy => (sub_pos.mpr (hy.2.trans_lt (hd S hS))).ne'
  have hu : w c ∅ < f (a^2) := by
    have hs : ({i} : Finset I) ∈ T := by simp [T]
    have he : w c {i} * a^2 / (d c {i} - a^2) = w c ∅ := by
      rw [div_eq_iff (sub_pos.mpr (hd _ hs)).ne']
      simp only [w, d, r, prod_singleton, prod_empty, one_mul, sdiff_empty,
        compl_eq_univ_sdiff, sdiff_singleton_eq_erase]
      rw [← mul_prod_erase univ (fun j => 1 - (c j).p) (mem_univ i)]
      dsimp [a]
      ring
    unfold f
    rw [← add_sum_erase _ _ hs, he]
    apply lt_add_of_pos_right
    obtain ⟨j,hj⟩ := exists_ne i
    exact sum_pos (fun S hS => div_pos (mul_pos (wp c S) (pow_pos ha 2))
      (sub_pos.mpr (hd _ (mem_erase.mp hS).2))) ⟨{j}, by simp [T,hj]⟩
  obtain ⟨y, hy, eq⟩ := intermediate_value_Icc (sq_nonneg a) hc
    (show w c ∅ ∈ Set.Icc (f 0) (f (a^2)) from
      ⟨by simpa [f] using (wp c ∅).le, hu.le⟩)
  have yp : 0 < y := hy.1.lt_of_ne (by
    rintro rfl
    exact (wp c ∅).ne (by simpa [f] using eq))
  have yl := hy.2.lt_of_ne (by intro h; rw [h] at eq; exact hu.ne eq.symm)
  refine ⟨y, ⟨yp, fun j => (yl.trans hlt).trans_le (hi j (mem_univ _)), ?_⟩, ?_⟩
  · apply mul_right_cancel₀ yp.ne'
    rw [zero_mul, ← add_sum_erase _ _ (mem_univ (∅ : Finset I)), add_mul, sum_mul]
    simp only [div_mul_eq_mul_div]
    change w c ∅ * y / (d c ∅ - y) + f y = 0
    simp [eq, d, r, div_neg_eq_neg_div, mul_div_cancel_right₀ _ yp.ne']
  · intro j
    exact yl.trans_le (pow_le_pow_left₀ ha.le (hi j (mem_univ _)) 2)

open Complex (normSq)

/-! The constrained diagonal form -/

abbrev Plane (I : Type) := Finset I → ℂ
def mass (v : Plane I) := ∑ S, normSq (v S)
def miss (v : Plane I) := ∑ S, (b c S : ℂ) * v S
def excess (x : ℝ) (v : Plane I) := ∑ S, (d c S - x) * normSq (v S)
def ray (x : ℝ) (S : Finset I) : ℂ := ↑(b c S / (d c S - x))

variable {c}

lemma full (hx : Root c x) (S : Finset I) : ray c x S ≠ 0 :=
  Complex.ofReal_ne_zero.mpr (div_ne_zero (bp c S).ne' (denom hx S))

lemma ray_miss (hx : Root c x) : miss c (ray c x) = 0 := by
  unfold miss ray
  simp only [← Complex.ofReal_mul, ← Complex.ofReal_sum, ← mul_div_assoc,
    ← sq, bs, hx.2.2, Complex.ofReal_zero]

lemma ray_cost (hx : Root c x) (k : ℂ) : excess c x (k • ray c x) = 0 := by
  calc
    _ = ∑ S, normSq k * (w c S / (d c S - x)) := by
      apply sum_congr rfl
      intro S _
      simp only [Pi.smul_apply, smul_eq_mul, ray, map_mul, Complex.normSq_ofReal]
      rw [← bs c S]
      have := denom hx S
      field_simp
    _ = 0 := by rw [← mul_sum, hx.2.2, mul_zero]

lemma shift (hx : Root c x) {v : Plane I} (hv : miss c v = 0) (k : ℂ) :
    excess c x (v - k • ray c x) = excess c x v := by
  have hz : ∑ S, 2 * ((b c S : ℂ) * v S * starRingEnd ℂ k).re = 0 := by
    rw [← mul_sum, ← Complex.re_sum, ← sum_mul, show ∑ S, (b c S : ℂ) * v S = 0 from hv]
    simp
  calc
    _ = excess c x v + excess c x (k • ray c x) -
          ∑ S, 2 * ((b c S : ℂ) * v S * starRingEnd ℂ k).re := by
      unfold excess
      rw [← sum_add_distrib, ← sum_sub_distrib]
      apply sum_congr rfl
      intro S _
      simp only [Pi.sub_apply, Complex.normSq_sub, Pi.smul_apply, smul_eq_mul, ray,
        map_mul, Complex.conj_ofReal, ← mul_assoc, Complex.mul_re, Complex.mul_im,
        Complex.ofReal_re, Complex.ofReal_im]
      have := denom hx S
      field_simp
      ring
    _ = _ := by rw [ray_cost hx, hz]; ring

theorem plane_bound (hx : Root c x) {v : Plane I} (hv : miss c v = 0) :
    0 ≤ excess c x v ∧ (excess c x v = 0 ↔ ∃ k : ℂ, v = k • ray c x) := by
  let k := v ∅ / ray c x ∅
  let u := v - k • ray c x
  have hu : u ∅ = 0 := by simp [u, k, div_mul_cancel₀ _ (full hx ∅)]
  have he : excess c x u = excess c x v := shift hx hv k
  have hn : ∀ S ∈ (univ : Finset (Finset I)), 0 ≤ (d c S - x) * normSq (u S) := by
    intro S _
    by_cases h : S = ∅
    · simp [h, hu]
    exact mul_nonneg (sub_pos.mpr (above hx h)).le (Complex.normSq_nonneg _)
  refine ⟨he ▸ (show 0 ≤ excess c x u from sum_nonneg hn), ?_, ?_⟩
  · intro h
    have h0 := (sum_eq_zero_iff_of_nonneg hn).mp (he.trans h)
    refine ⟨k, sub_eq_zero.mp ?_⟩
    funext S
    change u S = 0
    by_cases hs : S = ∅
    · rwa [hs]
    exact Complex.normSq_eq_zero.mp
      ((mul_eq_zero.mp (h0 S (mem_univ _))).resolve_left (denom hx S))
  · rintro ⟨k', rfl⟩
    exact ray_cost hx k'

/-! Rank of a Cauchy kernel by elimination -/

section Cauchy

variable {U V : Type} {z : ℂ} {a : U → ℂ} {t : V → ℂ}

/-- Eliminate one column by comparing every row to a pivot row. -/
private lemma eliminate [DecidableEq U] [DecidableEq V]
    (hz : z ≠ 0) (ha : Function.Injective a) (ht : Function.Injective t)
    (hd : ∀ i j, z - a i * t j ≠ 0)
    (T : Finset V) (R : Finset U) (hcard : T.card ≤ R.card)
    (v : V → ℂ) (h : ∀ i ∈ R, ∑ j ∈ T, v j / (z - a i * t j) = 0) :
    ∀ j ∈ T, v j = 0 := by
  induction T using Finset.induction_on generalizing R v with
  | empty => simp
  | @insert k T hk ih =>
    rw [card_insert_of_notMem hk] at hcard
    obtain ⟨l,hl⟩ := card_pos.mp (by omega : 0 < R.card)
    let u := fun j => v j * (t j - t k) / (z - a l * t j)
    have hu : ∀ i ∈ R.erase l, ∑ j ∈ T, u j / (z - a i * t j) = 0 := by
      intro i hi
      apply mul_left_cancel₀ (mul_ne_zero hz (sub_ne_zero.mpr (ha.ne (mem_erase.mp hi).1)))
      rw [mul_zero, mul_sum]
      calc
        _ = (z - a i * t k) * (∑ j ∈ insert k T, v j / (z - a i * t j)) -
            (z - a l * t k) * (∑ j ∈ insert k T, v j / (z - a l * t j)) := by
          rw [mul_sum, mul_sum, ← sum_sub_distrib, sum_insert hk]
          simp only [mul_div_cancel₀ _ (hd _ _), sub_self, zero_add]
          apply sum_congr rfl
          intro j _
          dsimp [u]
          have hi' := hd i j
          have hl' := hd l j
          field_simp
          ring
        _ = 0 := by rw [h i (mem_erase.mp hi).2, h l hl]; ring
    have h0 : ∀ j ∈ T, v j = 0 := by
      intro j hj
      have eq := ih (R.erase l) (by rw [card_erase_of_mem hl]; omega) u hu j hj
      by_contra hn
      exact div_ne_zero (mul_ne_zero hn (sub_ne_zero.mpr
        (ht.ne (show j ≠ k by rintro rfl; contradiction)))) (hd l j) eq
    intro j hj
    rcases mem_insert.mp hj with rfl | hj
    · have eq := h l hl
      rw [sum_insert hk, sum_eq_zero (fun j hj => by rw [h0 j hj, zero_div]), add_zero] at eq
      exact (div_eq_zero_iff.mp eq).resolve_right (hd _ _)
    exact h0 j hj

variable [Fintype U] [Fintype V]

def kernelMat (z : ℂ) (a : U → ℂ) (t : V → ℂ) : Matrix U V ℂ :=
  Matrix.of fun i j => 1 / (z - a i * t j)

lemma kernel_width (hz : z ≠ 0) (ha : Function.Injective a) (ht : Function.Injective t)
    (hd : ∀ i j, z - a i * t j ≠ 0) (hc : Fintype.card V ≤ Fintype.card U) :
    (kernelMat z a t).rank = Fintype.card V := by
  classical
  rw [Matrix.rank_eq_finrank_span_cols]
  apply finrank_span_eq_card
  rw [Fintype.linearIndependent_iff]
  intro v h j
  apply eliminate hz ha ht hd univ univ (by simpa using hc) v _ j (mem_univ _)
  intro i _
  simpa [Finset.sum_apply, Matrix.col, kernelMat, Function.swap, div_eq_mul_inv] using congrFun h i

lemma kernel_rank (hz : z ≠ 0) (ha : Function.Injective a) (ht : Function.Injective t)
    (hd : ∀ i j, z - a i * t j ≠ 0) :
    (kernelMat z a t).rank = min (Fintype.card U) (Fintype.card V) := by
  rcases le_total (Fintype.card V) (Fintype.card U) with h|h
  · rw [min_eq_right h, kernel_width hz ha ht hd h]
  have e : (kernelMat z a t).transpose = kernelMat z t a := by
    ext i j
    simp [kernelMat, mul_comm]
  rw [min_eq_left h, ← Matrix.rank_transpose, e]
  exact kernel_width hz ht ha (fun i j => by rw [mul_comm]; exact hd j i) h

omit [Fintype U] in
lemma repeat_rank {A B : Type} [Fintype B] (M : Matrix U V ℂ)
    {f : A → U} {g : B → V} (hf : Function.Surjective f) (hg : Function.Surjective g) :
    (M.submatrix f g).rank = M.rank := by
  apply le_antisymm (M.rank_submatrix_le _ _)
  have h := (M.submatrix f g).rank_submatrix_le (Function.surjInv hf) (Function.surjInv hg)
  simpa [Matrix.submatrix_submatrix, Function.comp_def, Function.surjInv_eq] using! h

lemma scale_rank (M : Matrix U V ℂ) (u : U → ℂ) (v : V → ℂ)
    (hu : ∀ i, u i ≠ 0) (hv : ∀ j, v j ≠ 0) :
    (Matrix.of fun i j => u i * M i j * v j).rank = M.rank := by
  classical
  have e : Matrix.of (fun i j => u i * M i j * v j) =
      Matrix.diagonal u * M * Matrix.diagonal v := by
    ext i j
    simp [Matrix.mul_diagonal, Matrix.diagonal_mul]
  rw [e, Matrix.rank_mul_eq_left_of_det_ne_zero, Matrix.rank_mul_eq_right_of_det_ne_zero]
  · rw [Matrix.det_diagonal]; exact prod_ne_zero_iff.mpr fun i _ => hu i
  · rw [Matrix.det_diagonal]; exact prod_ne_zero_iff.mpr fun i _ => hv i

end Cauchy

/- Orthogonal direct sum coordinates for the tensor product. At a plane
site the bit S selects uniform or contrast. At a deviation site it must
be zero. A left deviation is marked, a right deviation unmarked. -/
abbrev Tag (a : Cell) := Option (Fin a.m ⊕ Fin a.n)
abbrev Sector (c : I → Cell) := (i : I) → Tag (c i)
abbrev State (c : I → Cell) := Sector c → Plane I
def plain (c : I → Cell) : Sector c := fun _ => none
def marked {c : I → Cell} (s : Sector c) := ∃ i j, s i = some (.inl j)
open scoped Classical

def legal (v : State c) := ∀ s S, (∃ i ∈ S, s i ≠ none) → v s S = 0
def total (v : State c) := ∑ s, mass (v s)
def cost {c : I → Cell} (s : Sector c) (u : Plane I) :=
  if marked s then mass u else ∑ S, d c S * normSq (u S)
def before (v : State c) := ∑ s, cost s (v s)

/-- On inactive sites the artificial uniform coordinate in miss introduced
a factor sqrt(1-p). Remove it to get the actual all-unmarked amplitude. -/
def pad {c : I → Cell} (s : Sector c) : ℝ :=
  ∏ i, if s i = none then 1 else Real.sqrt (1 - (c i).p)
def lost {c : I → Cell} (s : Sector c) (u : Plane I) : ℂ :=
  if marked s then 0 else miss c u / (pad s : ℂ)
def after (v : State c) := 1 - ∑ s, normSq (lost s (v s))
def Feasible (v : State c) := legal v ∧ total v = 1 ∧ after v = 1

lemma certainty {v : State c} :
    after v = 1 ↔ ∀ s, ¬marked s → miss c (v s) = 0 := by
  unfold after
  rw [sub_eq_self, sum_eq_zero_iff_of_nonneg (fun _ _ => Complex.normSq_nonneg _)]
  have hp : ∀ s : Sector c, (pad s : ℂ) ≠ 0 := by
    intro s
    apply Complex.ofReal_ne_zero.mpr
    apply ne_of_gt
    apply prod_pos
    intro i _
    split
    · exact one_pos
    exact Real.sqrt_pos_of_pos (sub_pos.mpr (c i).lt)
  simp [lost, hp, ite_eq_left_iff]

omit [Fintype I] [DecidableEq I] in
lemma not_marked (c : I → Cell) : ¬marked (plain c) := by simp [marked, plain]

def embed (c : I → Cell) (u : Plane I) : State c := fun s => if s = plain c then u else 0

lemma sector_bound [Nonempty I] (hx : Root c x) {v : State c} (hv : Feasible v)
    (s : Sector c) :
    0 ≤ cost s (v s) - x * mass (v s) ∧
    (cost s (v s) - x * mass (v s) = 0 →
      ∃ k : ℂ, v s = embed c (k • ray c x) s) := by
  by_cases h : marked s
  · simp only [cost, h, ↓reduceIte, ← one_sub_mul]
    obtain ⟨i⟩ := ‹Nonempty I›
    have hx1 := sub_pos.mpr ((hx.2.1 i).trans (sub_lt_self _ (c i).pos))
    have hm : 0 ≤ mass (v s) := sum_nonneg fun _ _ => Complex.normSq_nonneg _
    refine ⟨mul_nonneg hx1.le hm, fun he => ⟨0, ?_⟩⟩
    have hz := (mul_eq_zero.mp he).resolve_left hx1.ne'
    simp only [embed, zero_smul, ite_self]
    funext S
    exact Complex.normSq_eq_zero.mp
      ((sum_eq_zero_iff_of_nonneg (fun _ _ => Complex.normSq_nonneg _)).mp hz S (mem_univ _))
  · have e : cost s (v s) - x * mass (v s) = excess c x (v s) := by
      simp only [cost, h, ↓reduceIte, mass, mul_sum, ← sum_sub_distrib, excess, sub_mul]
    rw [e]
    obtain ⟨hn, he⟩ := plane_bound hx (certainty.mp hv.2.2 s h)
    refine ⟨hn, fun hz => ?_⟩
    obtain ⟨k,hk⟩ := he.mp hz
    refine ⟨k, ?_⟩
    rw [embed]
    split
    · exact hk
    next hs =>
      obtain ⟨i,hi⟩ := Function.ne_iff.mp hs
      have h0 := hv.1 s {i} ⟨i, mem_singleton_self _, hi⟩
      rw [hk, Pi.smul_apply, smul_eq_mul] at h0
      rw [hk, (mul_eq_zero.mp h0).resolve_right (full hx _), zero_smul]

theorem minimum [Nonempty I] (hx : Root c x) {v : State c} (hv : Feasible v) :
    x ≤ before v ∧ (before v = x ↔ ∃ k : ℂ, v = embed c (k • ray c x)) := by
  have e : before v - x = ∑ s, (cost s (v s) - x * mass (v s)) := by
    rw [sum_sub_distrib, ← mul_sum, show ∑ s, mass (v s) = 1 from hv.2.1, mul_one]
    rfl
  have hn := fun s (_ : s ∈ univ) => (sector_bound hx hv s).1
  rw [← sub_nonneg, ← sub_eq_zero, e, sum_eq_zero_iff_of_nonneg hn]
  refine ⟨sum_nonneg hn, ?_, ?_⟩
  · intro h
    obtain ⟨k,hk⟩ := (sector_bound hx hv (plain c)).2 (h _ (mem_univ _))
    refine ⟨k, funext fun s => ?_⟩
    by_cases hs : s = plain c
    · rwa [hs]
    obtain ⟨j,hj⟩ := (sector_bound hx hv s).2 (h _ (mem_univ _))
    rw [hj]
    simp [embed, hs]
  · rintro ⟨k,rfl⟩ s _
    by_cases hs : s = plain c
    · subst s
      simpa [embed, cost, not_marked, mass, excess, sub_mul, sum_sub_distrib, mul_sum]
        using ray_cost hx k
    simp [embed, hs, cost, mass]

lemma embedded_mass (c : I → Cell) (u : Plane I) : total (embed c u) = mass u := by
  unfold total
  rw [sum_eq_single (plain c)]
  · simp [embed]
  · intro s _ hs; simp [embed, hs, mass]
  · simp

omit [DecidableEq I] in
lemma mass_scale (k : ℂ) (u : Plane I) : mass (k • u) = normSq k * mass u := by
  simp [mass, mul_sum]

theorem attain [Nonempty I] (hx : Root c x) : ∃ v : State c, Feasible v ∧ before v = x := by
  have hp : 0 < mass (ray c x) :=
    sum_pos (fun S _ => Complex.normSq_pos.mpr (full hx S)) univ_nonempty
  let k : ℂ := ↑(Real.sqrt (mass (ray c x)))⁻¹
  have hv : Feasible (embed c (k • ray c x)) := by
    refine ⟨?_, ?_, certainty.mpr ?_⟩
    · rintro s S ⟨i, _, hi⟩
      have hs : s ≠ plain c := fun e => hi (congrFun e i)
      simp [embed, hs]
    · rw [embedded_mass, mass_scale]
      simp only [k, Complex.normSq_ofReal, ← sq, inv_pow, Real.sq_sqrt hp.le,
        inv_mul_cancel₀ hp.ne']
    · intro s _
      by_cases hs : s = plain c
      · simp only [embed, hs, ↓reduceIte, miss, Pi.smul_apply, smul_eq_mul]
        simp_rw [mul_left_comm _ k, ← mul_sum]
        exact mul_eq_zero_of_right k (ray_miss hx)
      simp [embed, hs, miss]
  exact ⟨_, hv, (minimum hx hv).2.mpr ⟨k, rfl⟩⟩

theorem unique_root [Nonempty I] {y : ℝ} (hx : Root c x) (hy : Root c y) : x = y := by
  obtain ⟨v,hv,ev⟩ := attain hx
  obtain ⟨u,hu,eu⟩ := attain hy
  exact le_antisymm ((minimum hx hu).1.trans_eq eu) ((minimum hy hv).1.trans_eq ev)

theorem phase [Nonempty I] (hx : Root c x) {v u : State c}
    (hv : Feasible v) (hu : Feasible u) (ev : before v = x) (eu : before u = x) :
    ∃ z : ℂ, normSq z = 1 ∧ v = z • u := by
  obtain ⟨k,rfl⟩ := (minimum hx hv).2.mp ev
  obtain ⟨l,rfl⟩ := (minimum hx hu).2.mp eu
  have h := hv.2.1
  have g := hu.2.1
  rw [embedded_mass, mass_scale] at h g
  have hl := left_ne_zero_of_mul (g.trans_ne one_ne_zero)
  have hh := mul_right_cancel₀ (right_ne_zero_of_mul (g.trans_ne one_ne_zero)) (h.trans g.symm)
  refine ⟨k/l, by rw [map_div₀, hh, div_self hl], ?_⟩
  funext s
  by_cases hs : s = plain c
  · simp [embed, hs, smul_smul, div_mul_cancel₀ _ (Complex.normSq_eq_zero.not.mp hl)]
  simp [embed, hs]

/-! Separating the row and column factors -/

def weightAt (a : Cell) (onBit : Prop) [Decidable onBit] :=
  Real.sqrt (if onBit then a.p else 1 - a.p)

lemma weights (c : I → Cell) (S : Finset I) :
    b c S = ∏ i, weightAt (c i) (i ∈ S) := by
  unfold weightAt b
  rw [← Real.sqrt_prod, prod_ite]
  · have e : univ.filter (fun i => i ∉ S) = Sᶜ := by ext; simp
    simp [e,w,r]
  · intro i _
    split
    · exact (c i).pos.le
    exact (sub_pos.mpr (c i).lt).le

abbrev Bits (L : Finset I) := ↥L.powerset
def factor (c : I → Cell) (L S : Finset I) := ∏ i ∈ L, weightAt (c i) (i ∈ S)

omit [Fintype I] in
lemma factor_pos (c : I → Cell) (L S : Finset I) : 0 < factor c L S := by
  apply prod_pos
  intro i _
  apply Real.sqrt_pos_of_pos
  split
  · exact (c i).pos
  exact sub_pos.mpr (c i).lt

lemma cut_formula (c : I → Cell) (L : Finset I) (S : Bits L) (T : Bits Lᶜ) :
    r c (S.val ∪ T.val) = r c S * r c T ∧
    b c (S.val ∪ T.val) = factor c L S * factor c Lᶜ T := by
  have hs := mem_powerset.mp S.property
  have ht := mem_powerset.mp T.property
  refine ⟨prod_union (Disjoint.mono hs ht disjoint_compl_right), ?_⟩
  rw [weights, ← prod_mul_prod_compl L]
  congr 1
  · apply prod_congr rfl
    intro i hi
    have hn : i ∉ T.val := fun h => mem_compl.mp (ht h) hi
    simp [hn]
  · apply prod_congr rfl
    intro i hi
    have hn : i ∉ S.val := fun h => mem_compl.mp hi (hs h)
    simp [hn]

def values (c : I → Cell) (L : Finset I) := L.powerset.image (r c)
def node (c : I → Cell) (L : Finset I) (S : Bits L) : ↥(values c L) :=
  ⟨r c S, mem_image_of_mem _ S.property⟩

omit [Fintype I] [DecidableEq I] in
lemma onto_node (c : I → Cell) (L : Finset I) : Function.Surjective (node c L) := by
  rintro ⟨y,hy⟩
  obtain ⟨S,hS,rfl⟩ := mem_image.mp hy
  exact ⟨⟨S,hS⟩,rfl⟩

def block (u : Plane I) (L : Finset I) : Matrix (Bits L) (Bits Lᶜ) ℂ :=
  Matrix.of fun S T => u (S.val ∪ T.val)

theorem block_rank [Nonempty I] (hx : Root c x) {k : ℂ} (hk : k ≠ 0) (L : Finset I) :
    (block (k • ray c x) L).rank = min (values c L).card (values c Lᶜ).card := by
  let a := fun y : ↥(values c L) => (y.val : ℂ)
  let t := fun y : ↥(values c Lᶜ) => (y.val : ℂ)
  let z : ℂ := ↑(1 - x)
  have hd : ∀ i j, z - a i * t j ≠ 0 := by
    intro i j
    obtain ⟨S,rfl⟩ := onto_node c L i
    obtain ⟨T,rfl⟩ := onto_node c Lᶜ j
    have h := Complex.ofReal_ne_zero.mpr (denom hx (S.val ∪ T.val))
    rw [d, (cut_formula c L S T).1] at h
    dsimp [a,t,z,node]
    push_cast at *
    convert h using 2
    ring
  obtain ⟨i⟩ := ‹Nonempty I›
  have hz : z ≠ 0 := Complex.ofReal_ne_zero.mpr
    (sub_pos.mpr ((hx.2.1 i).trans (sub_lt_self _ (c i).pos))).ne'
  let M := (kernelMat z a t).submatrix (node c L) (node c Lᶜ)
  let u := fun S : Bits L => k * (factor c L S : ℂ)
  let v := fun T : Bits Lᶜ => (factor c Lᶜ T : ℂ)
  have e : block (k • ray c x) L = Matrix.of (fun S T => u S * M S T * v T) := by
    ext S T
    obtain ⟨hr,hb⟩ := cut_formula c L S T
    simp only [block, Matrix.of_apply, Pi.smul_apply, smul_eq_mul, ray, d, hr, hb,
      M, Matrix.submatrix_apply, kernelMat, u, v, z, a, t, node]
    push_cast
    rw [show (1 : ℂ) - ↑(r c S) * ↑(r c T) - ↑x = 1 - ↑x - ↑(r c S) * ↑(r c T) by ring]
    ring
  rw [e, scale_rank M u v (fun S => mul_ne_zero hk
    (Complex.ofReal_ne_zero.mpr (factor_pos c L S).ne'))
    (fun T => Complex.ofReal_ne_zero.mpr (factor_pos c Lᶜ T).ne')]
  unfold M
  rw [repeat_rank _ (onto_node c L) (onto_node c Lᶜ),
    kernel_rank hz (fun _ _ h => Subtype.ext (Complex.ofReal_injective h))
      (fun _ _ h => Subtype.ext (Complex.ofReal_injective h)) hd]
  simp

/-- Restrict the deviation labels to one side, with a unique extension by
none on the other. Illegal bit combinations are padded by zero. -/
abbrev Side (c : I → Cell) (L : Finset I) :=
  {s : Sector c // ∀ i ∉ L, s i = none} × Bits L

def joinTags {L : Finset I} (A : Side c L) (B : Side c Lᶜ) : Sector c :=
  fun i => if i ∈ L then A.1.val i else B.1.val i

def flatten (v : State c) (L : Finset I) : Matrix (Side c L) (Side c Lᶜ) ℂ :=
  Matrix.of fun A B => v (joinTags A B) (A.2.val ∪ B.2.val)

lemma joined {L : Finset I} (A : Side c L) (B : Side c Lᶜ) :
    joinTags A B = plain c ↔ A.1.val = plain c ∧ B.1.val = plain c := by
  constructor
  · intro h
    constructor <;> funext i <;> have he := congrFun h i
    · by_cases hi : i ∈ L
      · simpa [joinTags, hi] using he
      exact A.1.property i hi
    · by_cases hi : i ∈ L
      · exact B.1.property i (by simpa)
      simpa [joinTags, hi] using he
  · rintro ⟨h,g⟩
    funext i
    simp [joinTags,h,g]

def mask (c : I → Cell) (L : Finset I) (A : Side c L) : ℂ :=
  if A.1.val = plain c then 1 else 0

lemma flattened (c : I → Cell) (u : Plane I) (L : Finset I) :
    (flatten (embed c u) L).rank = (block u L).rank := by
  let M := (block u L).submatrix (fun A : Side c L => A.2) (fun B : Side c Lᶜ => B.2)
  have e : flatten (embed c u) L =
      Matrix.diagonal (mask c L) * M * Matrix.diagonal (mask c Lᶜ) := by
    ext A B
    simp only [flatten, Matrix.of_apply, embed, joined, Matrix.mul_diagonal,
      Matrix.diagonal_mul, mask, M, Matrix.submatrix_apply, block]
    by_cases ha : A.1.val = plain c <;> by_cases hb : B.1.val = plain c <;> simp [ha,hb]
  apply le_antisymm
  · rw [e]
    exact (Matrix.rank_mul_le_left _ _).trans ((Matrix.rank_mul_le_right _ _).trans
      ((block u L).rank_submatrix_le _ _))
  let f := fun (D : Finset I) (S : Bits D) => (⟨⟨plain c, fun _ _ => rfl⟩, S⟩ : Side c D)
  have he : (flatten (embed c u) L).submatrix (f L) (f Lᶜ) = block u L := by
    ext S T
    simp [flatten, f, embed, joined, block]
  exact he ▸ (flatten (embed c u) L).rank_submatrix_le (f L) (f Lᶜ)

theorem schmidt [Nonempty I] (hx : Root c x) {v : State c} (hv : Feasible v)
    (he : before v = x) (L : Finset I) :
    (flatten v L).rank = min (values c L).card (values c Lᶜ).card := by
  obtain ⟨k,rfl⟩ := (minimum hx hv).2.mp he
  have h := hv.2.1
  rw [embedded_mass, mass_scale] at h
  have hk : k ≠ 0 := Complex.normSq_eq_zero.not.mp (left_ne_zero_of_mul (h.trans_ne one_ne_zero))
  rw [flattened, block_rank hx hk]

/-! Special density families and the two-cell example -/

omit [Fintype I] [DecidableEq I] in
lemma equal_count {p : ℝ} (hp : 0 < p) (hl : p < 1) (he : ∀ i, (c i).p = p)
    (L : Finset I) : (values c L).card = L.card + 1 := by
  have e : values c L = (range (L.card+1)).image (fun n => p ^ n) := by
    ext y
    simp only [values, mem_image, mem_powerset, r, he, prod_const, mem_range, Nat.lt_succ_iff]
    constructor
    · rintro ⟨S,hS,rfl⟩
      exact ⟨_,card_le_card hS,rfl⟩
    · rintro ⟨n,hn,rfl⟩
      obtain ⟨S,hS,rfl⟩ := exists_subset_card_eq hn
      exact ⟨S,hS,rfl⟩
  rw [e, card_image_of_injective _ (pow_right_strictAnti₀ hp hl).injective, card_range]

omit [Fintype I] [DecidableEq I] in
lemma prime_count (q : I → ℕ) (hp : ∀ i, (q i).Prime) (hi : Function.Injective q)
    (he : ∀ i, (c i).p = (q i : ℝ)⁻¹) (L : Finset I) :
    (values c L).card = 2 ^ L.card := by
  have inj : Function.Injective (r c) := by
    intro S T h
    simp only [r, he, prod_inv_distrib, inv_inj, ← Nat.cast_prod, Nat.cast_inj] at h
    have mem : ∀ (U : Finset I) (i : I), i ∈ U ↔ q i ∣ ∏ j ∈ U, q j := by
      intro U i
      rw [(hp i).prime.dvd_finsetProd_iff]
      constructor
      · intro h'; exact ⟨i,h',dvd_refl _⟩
      · rintro ⟨j,hj,hij⟩
        rwa [hi ((Nat.prime_dvd_prime_iff_eq (hp i) (hp j)).mp hij)]
    ext i
    rw [mem S,mem T,h]
  rw [values, card_image_of_injective _ inj, card_powerset]

theorem equal_rank [Nonempty I] (hx : Root c x) {v : State c} (hv : Feasible v)
    (ev : before v = x) (L : Finset I) {p : ℝ} (he : ∀ i, (c i).p = p) :
    (flatten v L).rank = 1 + min L.card (Fintype.card I - L.card) := by
  obtain ⟨i⟩ := ‹Nonempty I›
  have h := equal_count (he i ▸ (c i).pos : 0 < p) (he i ▸ (c i).lt : p < 1) he
  rw [schmidt hx hv ev, h, h, card_compl]
  omega

theorem prime_rank [Nonempty I] (hx : Root c x) {v : State c} (hv : Feasible v)
    (ev : before v = x) (L : Finset I) (q : I → ℕ) (hp : ∀ i, (q i).Prime)
    (hi : Function.Injective q) (he : ∀ i, (c i).p = (q i : ℝ)⁻¹) :
    (flatten v L).rank = 2 ^ min L.card (Fintype.card I - L.card) := by
  have h := prime_count q hp hi he
  rw [schmidt hx hv ev, h, h, card_compl]
  exact ((pow_right_mono₀ (show (1:ℕ) ≤ 2 by decide)).map_min).symm

def binary (_ : Bool) : Cell := ⟨0,0⟩

theorem binary_root : Root binary ((13 - Real.sqrt 73) / 32) := by
  have hs := Real.sq_sqrt (show (0:ℝ) ≤ 73 by norm_num)
  have hp := Real.sqrt_nonneg 73
  have h1 : 0 < (13 - Real.sqrt 73) / 32 := by nlinarith
  have h2 : (13 - Real.sqrt 73) / 32 < 1/2 := by linarith
  have h3 : (13 - Real.sqrt 73) / 32 < 3/4 := by linarith
  have p : ∀ i, (binary i).p = 1/2 := by intro i; norm_num [binary, Cell.p]
  refine ⟨h1, fun i => by rw [p]; linarith, ?_⟩
  have e : (univ : Finset (Finset Bool)) = {∅,{false},{true},{false,true}} := by decide
  have e0 : (∅ : Finset Bool)ᶜ = {false,true} := by decide
  have e1 : ({false} : Finset Bool)ᶜ = {true} := by decide
  have e2 : ({true} : Finset Bool)ᶜ = {false} := by decide
  have e3 : ({false,true} : Finset Bool)ᶜ = ∅ := by decide
  rw [e, sum_insert (by decide), sum_insert (by decide), sum_insert (by decide), sum_singleton]
  simp only [w,d,r,e0,e1,e2,e3,prod_insert (by decide : false ∉ ({true} : Finset Bool)),
    prod_singleton, prod_empty, p]
  have h4 : (13:ℝ) - Real.sqrt 73 ≠ 0 := by linarith
  have h5 : (1:ℝ) - 1/2 - (13 - Real.sqrt 73)/32 ≠ 0 := by linarith
  have h6 : (1:ℝ) - 1/2 * (1/2) - (13 - Real.sqrt 73)/32 ≠ 0 := by linarith
  rw [sub_self, zero_sub]
  field_simp (disch := linarith)
  nlinarith [show (Real.sqrt 73)^3 = 73 * Real.sqrt 73 by rw [pow_succ, hs]]

theorem binary_minimum :
    (∃ v : State binary, Feasible v ∧ before v = (13 - Real.sqrt 73) / 32) ∧
    (∀ v : State binary, Feasible v → (13 - Real.sqrt 73) / 32 ≤ before v) ∧
    (13 - Real.sqrt 73) / 32 < 1/4 := by
  obtain ⟨y,hy,hu⟩ := root_exists binary
  rw [unique_root hy binary_root] at hu
  exact ⟨attain binary_root, fun _ hv => (minimum binary_root hv).1,
    by convert hu false using 1; norm_num [binary, Cell.p]⟩

/-! Local measurement and the independent-input benchmark -/

namespace Cell

/-- Orthonormal coordinates: empty, uniform on all letters, contrast,
then the zero-sum spaces of the two groups. The contrast is negative
on the marked group. Thus the swap changes just two coordinates. -/
structure Ket (a : Cell) where
  empty : ℂ
  uniform : ℂ
  contrast : ℂ
  left : Fin a.m → ℂ
  right : Fin a.n → ℂ

variable {a : Cell}
def swap (v : Ket a) : Ket a := { v with empty := v.uniform, uniform := v.empty }
def markedAmp (v : Ket a) : ℂ :=
  Real.sqrt a.p * v.uniform - Real.sqrt (1-a.p) * v.contrast
def unmarkedAmp (v : Ket a) : ℂ :=
  Real.sqrt (1-a.p) * v.uniform + Real.sqrt a.p * v.contrast
def leftMass (v : Ket a) := ∑ i, normSq (v.left i)
def rightMass (v : Ket a) := ∑ i, normSq (v.right i)
def hit (v : Ket a) := normSq (markedAmp v) + leftMass v
def fail (v : Ket a) := normSq v.empty + normSq (unmarkedAmp v) + rightMass v
def size (v : Ket a) :=
  normSq v.empty + normSq v.uniform + normSq v.contrast + leftMass v + rightMass v

theorem involution (v : Ket a) : swap (swap v) = v := rfl

theorem balance (v : Ket a) : hit v + fail v = size v := by
  have h := Real.sq_sqrt a.pos.le
  have g := Real.sq_sqrt (sub_pos.mpr a.lt).le
  unfold hit fail size markedAmp unmarkedAmp
  rw [Complex.normSq_sub, Complex.normSq_add]
  simp only [map_mul, Complex.normSq_ofReal, Complex.conj_ofReal, Complex.mul_re,
    Complex.mul_im, Complex.ofReal_re, Complex.ofReal_im]
  linear_combination (normSq v.uniform + normSq v.contrast) * h +
    (normSq v.uniform + normSq v.contrast) * g

theorem swap_size (v : Ket a) : size (swap v) = size v := by
  simp only [size, swap, leftMass, rightMass]
  ring

/-- A post-swap letter state has no empty component. Before the
swap the uniform coordinate is absent and the contrast costs 1-p. -/
theorem recorded (v : Ket a) (h : v.empty = 0) :
    hit (swap v) = (1-a.p) * normSq v.contrast + leftMass v := by
  simp [hit, swap, markedAmp, h, Complex.normSq_ofReal, ← sq,
    Real.sq_sqrt (sub_pos.mpr a.lt).le, leftMass]

theorem perfect (v : Ket a) (h : v.empty = 0) (hn : size v = 1) (hf : fail v = 0) :
    (1-a.p)^2 ≤ hit (swap v) := by
  have hl : 0 ≤ leftMass v := sum_nonneg fun _ _ => Complex.normSq_nonneg _
  have hr : 0 ≤ rightMass v := sum_nonneg fun _ _ => Complex.normSq_nonneg _
  have hu : unmarkedAmp v = 0 := Complex.normSq_eq_zero.mp (by
    unfold fail at hf
    linarith [Complex.normSq_nonneg v.empty, Complex.normSq_nonneg (unmarkedAmp v)])
  have h0 : rightMass v = 0 := by unfold fail at hf; simp [hu,h] at hf; exact hf
  have he := congrArg normSq (eq_neg_of_add_eq_zero_left hu)
  simp only [Complex.normSq_neg, map_mul, Complex.normSq_ofReal, ← sq,
    Real.sq_sqrt a.pos.le, Real.sq_sqrt (sub_pos.mpr a.lt).le] at he
  simp [size,h,h0] at hn
  have hc : normSq v.contrast = (1-a.p) * (1-leftMass v) := by
    linear_combination (1-a.p) * hn - he
  rw [recorded v h,hc]
  have hl' : (1-a.p)^2 ≤ 1 := by nlinarith [a.lt,a.pos]
  nlinarith [mul_le_mul_of_nonneg_right hl' hl]

def uniformKet (a : Cell) : Ket a := ⟨0,1,0,0,0⟩
def markedKet (a : Cell) : Ket a := ⟨0, Real.sqrt a.p, -↑(Real.sqrt (1-a.p)),0,0⟩

lemma examples (a : Cell) :
    (uniformKet a).empty = 0 ∧ size (uniformKet a) = 1 ∧ hit (swap (uniformKet a)) = 0 ∧
    (markedKet a).empty = 0 ∧ size (markedKet a) = 1 ∧ fail (markedKet a) = 0 ∧
    hit (swap (markedKet a)) = (1-a.p)^2 := by
  rw [recorded _ (show (uniformKet a).empty = 0 from rfl),
    recorded _ (show (markedKet a).empty = 0 from rfl)]
  simp [uniformKet, markedKet, size, fail, leftMass, rightMass, unmarkedAmp,
    Complex.normSq_ofReal, ← sq, Real.sq_sqrt a.pos.le, Real.sq_sqrt (sub_pos.mpr a.lt).le,
    mul_comm]

end Cell

/-- Independent local states, specified after decompression. -/
abbrev ProductInput (c : I → Cell) := (i : I) → (c i).Ket
def productCost (v : ProductInput c) := 1 - ∏ i, (1 - (Cell.hit (Cell.swap (v i))))
def productOK (v : ProductInput c) :=
  (∀ i, (v i).empty = 0 ∧ Cell.size (v i) = 1) ∧ ∏ i, Cell.fail (v i) = 0

omit [DecidableEq I] in
theorem product_bound (v : ProductInput c) (hv : productOK v) :
    ∃ i, (1-(c i).p)^2 ≤ productCost v := by
  classical
  obtain ⟨i,_,hi⟩ := prod_eq_zero_iff.mp hv.2
  refine ⟨i, (Cell.perfect (v i) (hv.1 i).1 (hv.1 i).2 hi).trans ?_⟩
  have he : ∀ j, 0 ≤ 1 - Cell.hit (Cell.swap (v j)) := by
    intro j
    have h := Cell.balance (Cell.swap (v j))
    rw [Cell.swap_size,(hv.1 j).2] at h
    have h0 : 0 ≤ Cell.fail (Cell.swap (v j)) := by
      unfold Cell.fail Cell.rightMass
      exact add_nonneg (add_nonneg (Complex.normSq_nonneg _) (Complex.normSq_nonneg _))
        (sum_nonneg fun _ _ => Complex.normSq_nonneg _)
    linarith
  unfold productCost
  rw [← mul_prod_erase univ _ (mem_univ i)]
  have h := mul_le_of_le_one_right (he i)
    (prod_le_one₀ (f := fun j => 1 - Cell.hit (Cell.swap (v j))) (s := univ.erase i) (fun j _ => he j) (fun j _ => sub_le_self _
      (add_nonneg (Complex.normSq_nonneg _) (sum_nonneg fun _ _ => Complex.normSq_nonneg _))))
  linarith

theorem product_attain (c : I → Cell) (i : I) :
    ∃ v : ProductInput c, productOK v ∧ productCost v = (1-(c i).p)^2 := by
  let v : ProductInput c := fun j => if j = i then (c j).markedKet else (c j).uniformKet
  refine ⟨v, ⟨?_, prod_eq_zero (mem_univ i) ?_⟩, ?_⟩
  · intro j
    obtain ⟨a,b,_,d,e,_⟩ := (c j).examples
    unfold v
    split
    · exact ⟨d,e⟩
    exact ⟨a,b⟩
  · simpa [v] using (c i).examples.2.2.2.2.2.1
  · unfold productCost
    rw [prod_eq_single i]
    · simp [v, (c i).examples.2.2.2.2.2.2]
    · intro j _ hj; simp [v,hj,(c j).examples.2.2.1]
    · simp

/- Tensor the local effects. On a plane bit the pre-swap no-mark
eigenvalue is 1 or p by Cell.recorded. The post-swap unmarked bra
is the row of Cell.unmarkedAmp. Deviation spaces pass or vanish. -/
def preNo (a : Cell) (s : Tag a) (bit : Prop) [Decidable bit] : ℝ :=
  match s with
  | none => if bit then a.p else 1
  | some (.inl _) => 0
  | some (.inr _) => 1

def postNo (a : Cell) (s : Tag a) (bit : Prop) [Decidable bit] : ℝ :=
  match s with
  | none => weightAt a bit
  | some (.inl _) => 0
  | some (.inr _) => 1

lemma plane_columns (a : Cell) :
    ∀ bit : Prop, ∀ [_h : Decidable bit],
      let v : a.Ket := ⟨0, if bit then 0 else 1, if bit then 1 else 0, 0, 0⟩
      1 - Cell.hit (Cell.swap v) = preNo a none bit ∧
      Cell.unmarkedAmp v = ↑(postNo a none bit) := by
  intro bit h v
  rw [Cell.recorded v (by rfl)]
  by_cases e : bit <;>
    simp [v, preNo, postNo, weightAt, Cell.unmarkedAmp, Cell.leftMass, e]

lemma pre_tensor {v : State c} (hv : legal v) (s : Sector c) :
    cost s (v s) =
      ∑ S, (1 - ∏ i, preNo (c i) (s i) (i ∈ S)) * normSq (v s S) := by
  unfold cost
  split
  next h =>
    obtain ⟨i,j,hi⟩ := h
    apply sum_congr rfl
    intro S _
    rw [prod_eq_zero (mem_univ i) (by simp [hi,preNo]), sub_zero, one_mul]
  next h =>
    apply sum_congr rfl
    intro S _
    by_cases hz : ∃ i ∈ S, s i ≠ none
    · simp [hv s S hz]
    have e : (∏ i, preNo (c i) (s i) (i ∈ S)) =
        ∏ i, if i ∈ S then (c i).p else 1 := by
      apply prod_congr rfl
      intro i _
      by_cases hi : i ∈ S
      · have hs : s i = none := by by_contra hh; exact hz ⟨i,hi,hh⟩
        simp [hs,preNo,hi]
      cases hs : s i with
      | none => simp [preNo, hi]
      | some t =>
        cases t with
        | inl j => exact (h ⟨i,j,hs⟩).elim
        | inr j => simp [preNo, hi]
    rw [e,prod_ite]
    simp [d,r]

lemma post_tensor {v : State c} (hv : legal v) (s : Sector c) :
    lost s (v s) =
      ∑ S, (↑(∏ i, postNo (c i) (s i) (i ∈ S)) : ℂ) * v s S := by
  unfold lost
  split
  next h =>
    obtain ⟨i,j,hi⟩ := h
    exact (sum_eq_zero (fun S _ => by
      rw [prod_eq_zero (mem_univ i) (by simp [hi, postNo])]; simp)).symm
  next h =>
    have hp : 0 < pad s := by
      apply prod_pos
      intro i _
      split
      · exact one_pos
      exact Real.sqrt_pos_of_pos (sub_pos.mpr (c i).lt)
    rw [div_eq_iff (Complex.ofReal_ne_zero.mpr hp.ne'), sum_mul]
    apply sum_congr rfl
    intro S _
    by_cases hz : ∃ i ∈ S, s i ≠ none
    · simp [hv s S hz]
    have e : b c S = (∏ i, postNo (c i) (s i) (i ∈ S)) * pad s := by
      rw [weights, pad, ← prod_mul_distrib]
      apply prod_congr rfl
      intro i _
      cases hs : s i with
      | none => simp [postNo]
      | some t =>
        have hi : i ∉ S := fun hh => hz ⟨i,hh,by simp [hs]⟩
        cases t with
        | inl j => exact (h ⟨i,j,hs⟩).elim
        | inr j => simp [postNo,weightAt,hi]
    rw [e,Complex.ofReal_mul]
    ring

/-- Joint minimum, the minimizing ray, rank on every cut and strict
separation from the optimum over independent inputs. -/
theorem joint_readout [Nontrivial I] (c : I → Cell) :
    ∃ x, Root c x ∧ (∀ y, Root c y → y = x) ∧
      (∃ v : State c, Feasible v ∧ before v = x) ∧
      (∀ v : State c, Feasible v → x ≤ before v ∧
        (before v = x ↔ ∃ k : ℂ, v = embed c (k • ray c x)) ∧
        (before v = x → ∀ L, (flatten v L).rank =
          min (values c L).card (values c Lᶜ).card)) ∧
      ∃ i, x < (1-(c i).p)^2 ∧
        (∃ u : ProductInput c, productOK u ∧ productCost u = (1-(c i).p)^2) ∧
        ∀ u : ProductInput c, productOK u → (1-(c i).p)^2 ≤ productCost u := by
  obtain ⟨x,hx,hl⟩ := root_exists c
  obtain ⟨i,_,hi⟩ := exists_min_image univ (fun j => (1-(c j).p)^2) univ_nonempty
  refine ⟨x,hx,fun _ hy => unique_root hy hx,attain hx,?_,i,hl i,product_attain c i,?_⟩
  · intro v hv
    exact ⟨(minimum hx hv).1,(minimum hx hv).2,schmidt hx hv⟩
  · intro u hu
    obtain ⟨j,hj⟩ := product_bound u hu
    exact (hi j (mem_univ _)).trans hj

#print axioms joint_readout
#print axioms phase
#print axioms equal_rank
#print axioms prime_rank
#print axioms binary_minimum
#print axioms Cell.balance
#print axioms plane_columns
#print axioms pre_tensor
#print axioms post_tensor

end JointReadout
