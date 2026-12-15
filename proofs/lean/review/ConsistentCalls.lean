-- SPDX-License-Identifier: MIT
-- PRF-000006, TASK-030520. Finite comparison with consistent calls.
import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity

open scoped BigOperators
noncomputable section
namespace ConsistentCalls

abbrev Vec (B : Type) := B → ℂ
variable {B : Type} [Fintype B]

def mass (v : Vec B) : ℝ := ∑ i, ‖v i‖ ^ 2

theorem mass_nn (v : Vec B) : 0 ≤ mass v :=
  Finset.sum_nonneg fun _ _ => sq_nonneg _

open Classical in
def cut (p : B → Prop) (v : Vec B) : Vec B :=
  fun i => if p i then v i else 0

theorem cut_le (p : B → Prop) (v : Vec B) : mass (cut p v) ≤ mass v := by
  apply Finset.sum_le_sum
  intro i _
  by_cases h : p i
  · simp [cut, h]
  · simp [cut, h]

theorem cut_mono {p q : B → Prop} (h : ∀ i, p i → q i) (v : Vec B) :
    mass (cut p v) ≤ mass (cut q v) := by
  apply Finset.sum_le_sum
  intro i _
  by_cases hi : p i
  · simp [cut, hi, h i hi]
  · simp [cut, hi]

theorem mass_split (p : B → Prop) (v : Vec B) :
    mass (cut p v) + mass (cut (fun i => ¬p i) v) = mass v := by
  unfold mass
  rw [← Finset.sum_add_distrib]
  exact Finset.sum_congr rfl fun i _ => by by_cases h : p i <;> simp [cut, h]

abbrev Addr (C R : Type) := C × R

/-- The three coordinates are the active table, the private registers (one
per address), and workspace. Zero denotes a uniform vector in label basis. -/
abbrev Basis (C R L W : Type) := (Addr C R → L) × (Addr C R → L) × W
abbrev State (C R L W : Type) := Vec (Basis C R L W)

variable {C R L W : Type} [DecidableEq C] [DecidableEq R]

def exch (x : Addr C R) (i : Basis C R L W) : Basis C R L W :=
  (Function.update i.1 x (i.2.1 x), Function.update i.2.1 x (i.1 x), i.2.2)

theorem twice (x : Addr C R) : Function.Involutive (@exch C R L W _ _ x) := by
  intro i
  simp [exch]

variable [Zero L]

def quiet (i : Basis C R L W) : Prop := ∀ x, i.2.1 x = 0

def live (s : Finset (Addr C R)) (v : State C R L W) : Prop :=
  ∀ i, v i ≠ 0 → ∀ x, x ∉ s → i.2.1 x = 0

def update (s : Finset (Addr C R)) (x : Addr C R) (b : State C R L W) : State C R L W :=
  if x ∈ s then b else fun i => b (exch x i)

theorem live_update {s : Finset (Addr C R)} {b : State C R L W}
    (hb : live s b) (x : Addr C R) : live (insert x s) (update s x b) := by
  intro i hi y hy
  simp only [Finset.mem_insert, not_or] at hy
  by_cases hx : x ∈ s
  · exact hb i (by simpa [update, hx] using hi) y hy.2
  · have h := hb (exch x i) (by simpa [update, hx] using hi) y hy.2
    simpa [exch, hy.1] using h

variable [Fintype C] [Fintype R] [Fintype L] [Fintype W]

omit [Zero L] in
theorem update_mass (s : Finset (Addr C R)) (x : Addr C R) (b : State C R L W) :
    mass (update s x b) = mass b := by
  by_cases h : x ∈ s
  · simp [update, h]
  · simp only [update, if_neg h, mass]
    exact Equiv.sum_comp (twice x).toPerm (fun i : Basis C R L W => ‖b i‖ ^ 2)

def hit (s : Finset (Addr C R)) (x : Addr C R) (i : Basis C R L W) : Prop :=
  x ∉ s ∧ i.1 x ≠ 0

def charge (s : Finset (Addr C R)) (x : Addr C R) (v : State C R L W) : ℝ :=
  mass (cut (hit s x) v)

def err (a b : State C R L W) : ℝ := mass (a - cut quiet b)

/- Only the zero-label component contributes to the private projection.
A fresh exchange suppresses precisely the active nonzero component. -/
omit [Fintype C] [Fintype R] [Fintype L] [Fintype W] in
theorem sandwich {s : Finset (Addr C R)} {b : State C R L W}
    (hb : live s b) (x : Addr C R) :
    cut quiet (update s x b) = cut (fun i => ¬hit s x i) (cut quiet b) := by
  funext i
  by_cases h : x ∈ s
  · simp [update, h, cut, hit]
  by_cases hi : quiet i
  · by_cases hx : i.1 x = 0
    · have ex : exch x i = i := by
        have e : i.1 x = i.2.1 x := hx.trans (hi x).symm
        simp only [exch]
        rw [show Function.update i.1 x (i.2.1 x) = i.1 by rw [← e]; simp,
            show Function.update i.2.1 x (i.1 x) = i.2.1 by rw [e]; simp]
      simp [cut, hi, update, h, hit, hx, ex]
    · have u : b (exch x i) = 0 := by
        by_contra hu
        exact hx (by simpa [exch] using hb _ hu x h)
      simp [cut, hi, hit, update, h, hx, u]
  · simp [cut, hi]

theorem exchange_step {s : Finset (Addr C R)} {a b : State C R L W}
    (ha : live ∅ a) (hb : live s b) (x : Addr C R) :
    err a (update s x b) ≤ err a b + charge s x a ∧
    mass (a - update s x b) ≤ mass (a - b) + charge s x a + charge s x b := by
  classical
  have total (v : State C R L W) :
      mass (a - v) + mass (cut quiet v) = err a v + mass v := by
    unfold err mass
    rw [← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro i _
    by_cases hi : quiet i
    · simp [cut, hi]
    · have z : a i = 0 := by
        by_contra h
        exact hi (fun y => ha i h y (Finset.notMem_empty y))
      simp [cut, hi, z]
  have f : err a (update s x b) ≤ err a b + charge s x a := by
    unfold err charge
    rw [sandwich hb x]
    unfold mass
    rw [← Finset.sum_add_distrib]
    apply Finset.sum_le_sum
    intro i _
    by_cases hi : hit s x i
    · simpa only [Pi.sub_apply, cut, if_pos hi, if_neg (not_not.mpr hi), sub_zero] using
        le_add_of_nonneg_left (a := ‖a i‖ ^ 2) (sq_nonneg ‖a i - cut quiet b i‖)
    · simp [cut, hi]
  have g : mass (cut quiet b) ≤ mass (cut quiet (update s x b)) + charge s x b := by
    rw [sandwich hb x]
    unfold charge mass
    rw [← Finset.sum_add_distrib]
    apply Finset.sum_le_sum
    intro i _
    by_cases hi : hit s x i
    · by_cases hq : quiet i <;> simp [cut, hi, hq]
    · simp [cut, hi]
  exact ⟨f, by linarith only [total b, total (update s x b), update_mass s x b, f, g]⟩

/-- First moments of nonnegative integer weights in any finite basis. -/
def moment (f : B → ℕ) (v : Vec B) : ℝ :=
  ∑ i, (f i : ℝ) * ‖v i‖ ^ 2

theorem moment_nn (f : B → ℕ) (v : Vec B) : 0 ≤ moment f v :=
  Finset.sum_nonneg fun _ _ => mul_nonneg (Nat.cast_nonneg _) (sq_nonneg _)

theorem layers (f : B → ℕ) (v : Vec B) (m : ℕ) (h : ∀ i, f i ≤ m) :
    moment f v = ∑ n ∈ Finset.range m, mass (cut (fun i => n < f i) v) := by
  classical
  unfold moment mass
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro i _
  have hf : (Finset.range m).filter (fun n => n < f i) = Finset.range (f i) := by
    ext n
    simp only [Finset.mem_filter, Finset.mem_range]
    exact ⟨And.right, fun hh => ⟨lt_of_lt_of_le hh (h i), hh⟩⟩
  calc
    _ = ∑ _ ∈ (Finset.range m).filter (fun n => n < f i), ‖v i‖ ^ 2 := by
      simp [hf]
    _ = _ := by
      rw [Finset.sum_filter]
      apply Finset.sum_congr rfl
      intro n _
      by_cases he : n < f i <;> simp [cut, he]

/-- Output coordinate j only depends on permitted input coordinates. -/
def respects (rel : B → B → Prop) (T : Vec B → Vec B) : Prop :=
  ∀ v w j, (∀ i, rel i j → v i = w i) → T v j = T w j

theorem transport {T : Vec B → Vec B} {rel : B → B → Prop} (can : respects rel T)
    (iso : ∀ v, mass (T v) = mass v) {f g : B → ℕ}
    (ok : ∀ i j, rel i j → g j ≤ f i) (v : Vec B) :
    moment g (T v) ≤ moment f v := by
  let m := Finset.univ.sup f + Finset.univ.sup g
  have hf : ∀ i, f i ≤ m := fun i =>
    le_trans (Finset.le_sup (f := f) (Finset.mem_univ i)) (Nat.le_add_right _ _)
  have hg : ∀ i, g i ≤ m := fun i =>
    le_trans (Finset.le_sup (f := g) (Finset.mem_univ i)) (Nat.le_add_left _ _)
  rw [layers g _ m hg, layers f v m hf]
  apply Finset.sum_le_sum
  intro n _
  let u := cut (fun i => n < f i) v
  have e : cut (fun j => n < g j) (T v) = cut (fun j => n < g j) (T u) := by
    funext j
    by_cases hj : n < g j
    · have eq : T v j = T u j := by
        apply can
        intro i hij
        simp [u, cut, lt_of_lt_of_le hj (ok i j hij)]
      simp [cut, hj, eq]
    · simp [cut, hj]
  rw [e]
  exact (cut_le _ (T u)).trans (iso u).le

/-- Common operations pay d=0 and queries d=1. The exceptional set
may depend on both basis coordinates, so a query need not have a fixed
classical address. Private registers never mix. -/
def localStep (s : Finset (Addr C R)) (d : ℕ) (i j : Basis C R L W) : Prop :=
  i.2.1 = j.2.1 ∧ ∃ K : Finset (Addr C R), K.card ≤ d ∧
    ∀ x, x ∉ s → x ∉ K → i.1 x = j.1 x

structure Gate (s : Finset (Addr C R)) (d : ℕ) (T : State C R L W → State C R L W) : Prop where
  sub : ∀ v u, T (v - u) = T v - T u
  iso : ∀ v, mass (T v) = mass v
  loc : respects (localStep s d) T

section Gates
variable {s : Finset (Addr C R)} {d : ℕ} {T : State C R L W → State C R L W}

omit [Zero L] in
theorem Gate.zero (g : Gate s d T) : T 0 = 0 := by
  simpa using g.sub 0 0

theorem Gate.fresh (g : Gate s d T) (t : Finset (Addr C R)) {v : State C R L W}
    (hv : live t v) : live t (T v) := by
  intro j hj x hx
  by_contra h
  apply hj
  rw [← Pi.zero_apply (M := fun _ : Basis C R L W => ℂ) j, ← g.zero]
  apply g.loc
  intro i hi
  by_contra hh
  exact h (by rw [← hi.1]; exact hv i hh x hx)

theorem Gate.comm (g : Gate s d T) (v : State C R L W) :
    cut quiet (T v) = T (cut quiet v) := by
  funext j
  have eq (i) (h : localStep s d i j) : quiet i ↔ quiet j := by
    simp only [quiet, h.1]
  by_cases hj : quiet j
  · rw [show cut quiet (T v) j = T v j by simp [cut, hj]]
    exact g.loc _ _ j fun i hi => by simp [cut, (eq i hi).mpr hj]
  · have hl : T (cut quiet v) j = T 0 j := by
      apply g.loc
      intro i hi
      simp [cut, mt (eq i hi).mp hj]
    simp [hl, g.zero, cut, hj]

theorem Gate.same (g : Gate s d T) (a b : State C R L W) :
    err (T a) (T b) = err a b ∧ mass (T a - T b) = mass (a - b) := by
  unfold err
  rw [g.comm, ← g.sub, ← g.sub, g.iso, g.iso]
  exact ⟨rfl, rfl⟩

end Gates

open Classical in
def cost (s : Finset (Addr C R)) (w : C → ℕ) (i : Basis C R L W) : ℕ :=
  ∑ x, if hit s x i then w x.1 else 0

def pot (s : Finset (Addr C R)) (w : C → ℕ) (v : State C R L W) : ℝ :=
  moment (cost s w) v

theorem Gate.growth {s : Finset (Addr C R)} {d : ℕ} {T : State C R L W → State C R L W}
    (g : Gate s d T) {w : C → ℕ} {r : ℕ} (hw : ∀ c, w c ≤ r)
    (v : State C R L W) :
    pot s w (T v) ≤ pot s w v + (r : ℝ) * d * mass v := by
  classical
  have ok (i j : Basis C R L W) (h : localStep s d i j) :
      cost s w j ≤ cost s w i + r * d := by
    obtain ⟨K, hk, hK⟩ := h.2
    unfold cost
    calc
      _ ≤ ∑ x, ((if hit s x i then w x.1 else 0) + if x ∈ K then r else 0) := by
        apply Finset.sum_le_sum
        intro x _
        by_cases hx : x ∈ K
        · rw [if_pos hx]
          have := hw x.1
          split <;> omega
        · by_cases hy : x ∈ s
          · simp [hit, hy, hx]
          · by_cases ht : j.1 x = 0 <;> simp [hit, hK x hy hx, hx, hy, ht]
      _ ≤ _ := by
        have a : (∑ x, if x ∈ K then r else 0) = K.card * r := by
          rw [← Finset.sum_filter]
          simp
        rw [Finset.sum_add_distrib, a, mul_comm K.card]
        exact Nat.add_le_add_left (Nat.mul_le_mul_left r hk) _
  have h := transport g.loc g.iso (f := fun i => cost s w i + r * d) ok v
  simpa [pot, moment, mass, add_mul, Finset.sum_add_distrib, Finset.mul_sum] using h

/-- Every call uses one unit for its whole column, including a repeat. -/
def dec (w : C → ℕ) (c : C) : C → ℕ :=
  fun z => if z = c then w z - 1 else w z

open Classical in
def countCol (s : Finset (Addr C R)) (c : C) (i : Basis C R L W) : ℕ :=
  ∑ z : R, if hit s (c,z) i then 1 else 0

theorem moment_col (s : Finset (Addr C R)) (c : C) (v : State C R L W) :
    moment (countCol s c) v = ∑ z : R, charge s (c,z) v := by
  classical
  unfold moment countCol charge mass
  rw [Finset.sum_comm (f := fun z i => ‖cut (hit s (c,z)) v i‖ ^ 2)]
  apply Finset.sum_congr rfl
  intro i _
  rw [Nat.cast_sum, Finset.sum_mul]
  apply Finset.sum_congr rfl
  intro z _
  by_cases hz : hit s (c,z) i <;> simp [cut, hz]

omit [Fintype L] [Fintype W] in
theorem loss {w : C → ℕ} {c : C} (hw : 0 < w c) (s : Finset (Addr C R))
    (y : R) (i : Basis C R L W) :
    cost (insert (c,y) s) (dec w c) i + countCol s c i ≤ cost s w i := by
  classical
  have h : countCol s c i =
      ∑ x : Addr C R, if x.1 = c ∧ hit s x i then 1 else 0 := by
    rw [Fintype.sum_prod_type, Finset.sum_eq_single c]
    · simp [countCol]
    · intro b _ hb
      simp [hb]
    · simp
  rw [h]
  unfold cost
  rw [← Finset.sum_add_distrib]
  apply Finset.sum_le_sum
  rintro ⟨z,r⟩ _
  by_cases hz : z = c
  · subst z
    by_cases h3 : r = y
    · subst r
      by_cases h1 : (c,y) ∈ s <;> by_cases h2 : i.1 (c,y) = 0 <;>
        simp [hit, h1, h2]
      omega
    · by_cases h1 : (c,r) ∈ s <;> by_cases h2 : i.1 (c,r) = 0 <;>
        simp [dec, hit, h1, h2, h3]
      omega
  · by_cases h1 : (z,r) ∈ s <;> by_cases h2 : i.1 (z,r) = 0 <;>
      simp [dec, hit, hz, h1, h2]

theorem debit {w : C → ℕ} {c : C} (hw : 0 < w c) (s : Finset (Addr C R))
    (y : R) (v : State C R L W) :
    pot (insert (c,y) s) (dec w c) v + ∑ z : R, charge s (c,z) v ≤ pot s w v := by
  rw [← moment_col]
  unfold pot moment
  rw [← Finset.sum_add_distrib]
  apply Finset.sum_le_sum
  intro i _
  rw [← add_mul, ← Nat.cast_add]
  exact mul_le_mul_of_nonneg_right (Nat.cast_le.mpr (loss hw s y i)) (sq_nonneg _)

theorem debit_swap {w : C → ℕ} {c : C} (hw : 0 < w c) (s : Finset (Addr C R))
    (y : R) (v : State C R L W) :
    pot (insert (c,y) s) (dec w c) (update s (c,y) v) +
      ∑ z : R, charge s (c,z) v ≤ pot s w v := by
  classical
  by_cases h : (c,y) ∈ s
  · simpa [update, h] using debit hw s y v
  let f : Basis C R L W → ℕ := cost (insert (c,y) s) (dec w c)
  have fix (i : Basis C R L W) : f (exch (c,y) i) = f i := by
    apply Finset.sum_congr rfl
    intro x _
    by_cases hx : x = (c,y)
    · subst x
      simp [hit]
    · simp [hit, exch, hx]
  have keep : moment f (update s (c,y) v) = moment f v := by
    unfold moment
    rw [← Equiv.sum_comp (twice (C := C) (R := R) (L := L) (W := W) (c,y)).toPerm
      (fun i => (f i : ℝ) * ‖v i‖ ^ 2)]
    apply Finset.sum_congr rfl
    intro i _
    change _ = (f (exch (c,y) i) : ℝ) * ‖v (exch (c,y) i)‖ ^ 2
    rw [fix]
    simp [update, h]
  unfold pot
  rw [keep]
  exact debit hw s y v

section Tests

/-- Finite Minkowski, used for amplitudes and again for classical branches. -/
theorem combine (u v w : B → ℝ) (hn : ∀ i, 0 ≤ u i) (h : ∀ i, u i ≤ v i + w i) :
    Real.sqrt (∑ i, u i ^ 2) ≤ Real.sqrt (∑ i, v i ^ 2) + Real.sqrt (∑ i, w i ^ 2) := by
  have hv : 0 ≤ ∑ i, v i ^ 2 := Finset.sum_nonneg fun _ _ => sq_nonneg _
  have hw : 0 ≤ ∑ i, w i ^ 2 := Finset.sum_nonneg fun _ _ => sq_nonneg _
  have cs : ∑ i, v i * w i ≤ Real.sqrt (∑ i, v i ^ 2) * Real.sqrt (∑ i, w i ^ 2) := by
    rw [← Real.sqrt_mul hv]
    exact Real.le_sqrt_of_sq_le (Finset.sum_mul_sq_le_sq_mul_sq Finset.univ v w)
  apply Real.sqrt_le_iff.mpr
  refine ⟨add_nonneg (Real.sqrt_nonneg _) (Real.sqrt_nonneg _), ?_⟩
  have hh : ∑ i, u i ^ 2 ≤ ∑ i, (v i ^ 2 + w i ^ 2 + 2 * (v i * w i)) := by
    apply Finset.sum_le_sum
    intro i _
    calc
      _ ≤ (v i + w i) ^ 2 := pow_le_pow_left₀ (hn i) (h i) 2
      _ = _ := by ring
  rw [Finset.sum_add_distrib, Finset.sum_add_distrib, ← Finset.mul_sum] at hh
  nlinarith only [hh, cs, Real.sq_sqrt hv, Real.sq_sqrt hw]

theorem triangle (e p : B → Prop) (a b : Vec B) :
    Real.sqrt (mass (cut e a)) ≤ Real.sqrt (mass (cut e b)) + Real.sqrt (mass (a - cut p b)) := by
  apply combine (fun i => ‖cut e a i‖) (fun i => ‖cut e b i‖)
    (fun i => ‖(a - cut p b) i‖) (fun _ => norm_nonneg _)
  intro i
  by_cases he : e i
  · by_cases hp : p i
    · simpa [cut, he, hp, add_comm] using (sub_le_iff_le_add.mp (norm_sub_norm_le (a i) (b i)))
    · simp [cut, he, hp]
  · simp [cut, he]

def avg (v : B → ℝ) : ℝ := (∑ i, v i) / Fintype.card B

theorem avg_triangle (a b f : B → ℝ) (ha : ∀ i, 0 ≤ a i)
    (hb : ∀ i, 0 ≤ b i) (hf : ∀ i, 0 ≤ f i)
    (h : ∀ i, Real.sqrt (a i) ≤ Real.sqrt (b i) + Real.sqrt (f i)) :
    Real.sqrt (avg a) ≤ Real.sqrt (avg b) + Real.sqrt (avg f) := by
  have t := combine (fun i => Real.sqrt (a i)) (fun i => Real.sqrt (b i))
    (fun i => Real.sqrt (f i)) (fun _ => Real.sqrt_nonneg _) h
  simp only [Real.sq_sqrt (ha _), Real.sq_sqrt (hb _), Real.sq_sqrt (hf _)] at t
  have nn (x : B → ℝ) (hx : ∀ i, 0 ≤ x i) : 0 ≤ ∑ i, x i :=
    Finset.sum_nonneg (fun i _ => hx i)
  unfold avg
  rw [Real.sqrt_div (nn a ha), Real.sqrt_div (nn b hb), Real.sqrt_div (nn f hf), ← add_div]
  exact div_le_div_of_nonneg_right t (Real.sqrt_nonneg _)
end Tests

/-- Tests may depend on the active table and work registers. Classical
history is encoded by the path to the leaf, so the choice of test can vary. -/
abbrev Event (C R L W : Type) := (Addr C R → L) → W → Prop

def accepts (e : Event C R L W) (v : State C R L W) : ℝ :=
  mass (cut (fun i => e i.1 i.2.2) v)

structure Stats where
  realP : ℝ
  progP : ℝ
  projected : ℝ
  full : ℝ

def meanStats (k : R → Stats) : Stats :=
  ⟨avg (fun y => (k y).realP), avg (fun y => (k y).progP),
    avg (fun y => (k y).projected), avg (fun y => (k y).full)⟩

/-- A single finite control tree, shared between experiments. -/
inductive Tree (C R L W : Type)
| stop (e : Event C R L W)
| step (d : ℕ) (T : State C R L W → State C R L W) (next : Tree C R L W)
| call (c : C) (k : R → Tree C R L W)

namespace Tree

/-- Validity checks the remaining direct query budget and remaining call
allowances at every node, even on repeated requests. -/
def valid : Tree C R L W → Finset (Addr C R) → (C → ℕ) → ℕ → Prop
  | .stop _, _, _, _ => True
  | .step d T t, s, w, q => d ≤ 1 ∧ d ≤ q ∧ Gate s d T ∧ t.valid s w (q - d)
  | .call c k, s, w, q => 0 < w c ∧ ∀ y, (k y).valid (insert (c,y) s) (dec w c) q

/-- Only b changes at a call. Both arms see the same row. The final
probabilities on a branch use the original vectors, with no postselection. -/
def run : Tree C R L W → Finset (Addr C R) → State C R L W → State C R L W → Stats
  | .stop e, _, a, b => ⟨accepts e a, accepts e b, err a b, mass (a - b)⟩
  | .step _ T t, s, a, b => t.run s (T a) (T b)
  | .call c k, s, a, b =>
      meanStats fun y => (k y).run (insert (c,y) s) a (update s (c,y) b)

theorem events (t : Tree C R L W) (s : Finset (Addr C R)) (a b : State C R L W) :
    let z := t.run s a b
    0 ≤ z.realP ∧ 0 ≤ z.progP ∧ 0 ≤ z.projected ∧
      Real.sqrt z.realP ≤ Real.sqrt z.progP + Real.sqrt z.projected := by
  induction t generalizing s a b with
  | stop e =>
    simp only [run, accepts, err]
    exact ⟨mass_nn _, mass_nn _, mass_nn _, triangle _ quiet a b⟩
  | step d T t ih => exact ih s (T a) (T b)
  | call c k ih =>
    have h (y : R) := ih y (insert (c,y) s) a (update s (c,y) b)
    have nn (v : R → ℝ) (hv : ∀ y, 0 ≤ v y) : 0 ≤ avg v :=
      div_nonneg (Finset.sum_nonneg fun i _ => hv i) (Nat.cast_nonneg _)
    simp only [run, meanStats]
    exact ⟨nn _ (fun y => (h y).1), nn _ (fun y => (h y).2.1),
      nn _ (fun y => (h y).2.2.1),
      avg_triangle _ _ _ (fun y => (h y).1) (fun y => (h y).2.1)
        (fun y => (h y).2.2.1) (fun y => (h y).2.2.2)⟩

variable [Nonempty R]

/- If each branch pays its own charge but receives the same total
decrease, summing over all rows cancels the charges exactly. -/
omit [DecidableEq R] in
private theorem telescope (p z : R → ℝ) (A : ℝ)
    (h : ∀ y, Fintype.card R * p y + ∑ u, z u ≤ A + Fintype.card R * z y) :
    (Fintype.card R : ℝ) * avg p ≤ A := by
  have hp : 0 < (Fintype.card R : ℝ) := by exact_mod_cast Fintype.card_pos
  have g := Finset.sum_le_sum (s := Finset.univ) (fun y _ => h y)
  rw [Finset.sum_add_distrib, Finset.sum_add_distrib, ← Finset.mul_sum,
    ← Finset.mul_sum, Finset.sum_const, Finset.sum_const] at g
  simp only [Finset.card_univ, nsmul_eq_mul] at g
  unfold avg
  rw [mul_div_cancel₀ _ hp.ne']
  apply le_of_mul_le_mul_left _ hp
  linarith only [g]

theorem budget (t : Tree C R L W) (r q : ℕ) (s : Finset (Addr C R)) (w : C → ℕ)
    (a b : State C R L W) (good : t.valid s w q) (hw : ∀ c, w c ≤ r)
    (ha : live ∅ a) (hb : live s b) (na : mass a = 1) (nb : mass b = 1) :
    let z := t.run s a b
    (Fintype.card R : ℝ) * z.projected ≤ Fintype.card R * err a b + pot s w a + r * (q : ℝ) ∧
    (Fintype.card R : ℝ) * z.full ≤ Fintype.card R * mass (a - b) +
      pot s w a + pot s w b + 2 * r * (q : ℝ) := by
  induction t generalizing q s w a b with
  | stop e =>
    simp only [run]
    have hpa : 0 ≤ pot s w a := moment_nn _ _
    have hpb : 0 ≤ pot s w b := moment_nn _ _
    have hq : 0 ≤ (r : ℝ) * q := by positivity
    constructor <;> linarith
  | step d T t ih =>
    obtain ⟨_, hd, g, next⟩ := good
    have h := ih (q-d) s w (T a) (T b) next hw (g.fresh ∅ ha) (g.fresh s hb)
      ((g.iso a).trans na) ((g.iso b).trans nb)
    have ga := g.growth hw a
    have gb := g.growth hw b
    rw [na] at ga
    rw [nb] at gb
    obtain ⟨hp, hf⟩ := h
    rw [(g.same a b).1, Nat.cast_sub hd] at hp
    rw [(g.same a b).2, Nat.cast_sub hd] at hf
    simp only [run]
    exact ⟨by linarith only [hp, ga], by linarith only [hf, ga, gb]⟩
  | call c k ih =>
    obtain ⟨hc, future⟩ := good
    have hw' (u : C) : dec w c u ≤ r := by
      unfold dec
      split
      · exact (Nat.sub_le _ _).trans (hw u)
      · exact hw u
    have h (y : R) := ih y q (insert (c,y) s) (dec w c) a (update s (c,y) b)
      (future y) hw' ha (live_update hb _) na ((update_mass _ _ _).trans nb)
    have nn : (0 : ℝ) ≤ Fintype.card R := Nat.cast_nonneg _
    simp only [run, meanStats]
    constructor
    · apply telescope _ (fun u => charge s (c,u) a)
      intro y
      have inc := mul_le_mul_of_nonneg_left (exchange_step ha hb (c,y)).1 nn
      linarith only [inc, (h y).1, debit hc s y a]
    · apply telescope _ (fun u => charge s (c,u) a + charge s (c,u) b)
      intro y
      rw [Finset.sum_add_distrib]
      have inc := mul_le_mul_of_nonneg_left (exchange_step ha hb (c,y)).2 nn
      linarith only [inc, (h y).2, debit hc s y a, debit_swap hc s y b]

end Tree

def Clean (v : State C R L W) : Prop :=
  mass v = 1 ∧ live ∅ v ∧ ∀ i, v i ≠ 0 → ∀ x, i.1 x = 0

theorem clean_bounds {v : State C R L W} (hv : Clean v) (w : C → ℕ) :
    pot ∅ w v = 0 ∧ err v v = 0 := by
  classical
  constructor
  · unfold pot moment
    apply Finset.sum_eq_zero
    intro i _
    by_cases hi : v i = 0
    · simp [hi]
    · have h : cost ∅ w i = 0 := by
        apply Finset.sum_eq_zero
        intro x _
        simp [hit, hv.2.2 i hi x]
      rw [h]
      simp
  · have eq : cut quiet v = v := by
      funext i
      by_cases hi : v i = 0
      · simp [cut, hi]
      have hq : quiet i := fun x => hv.2.1 i hi x (Finset.notMem_empty x)
      simp [cut, hq]
    simp [err, eq, mass]

def Tree.start (t : Tree C R L W) (v : State C R L W) : Stats := t.run ∅ v v

variable [Nonempty R]

/-- The two constants differ by a factor of two in squared units. -/
theorem bounds (t : Tree C R L W) (v : State C R L W) (r q : ℕ)
    (hv : Clean v) (h : t.valid ∅ (fun _ => r) q) :
    (Fintype.card R : ℝ) * (t.start v).full ≤ 2 * r * (q : ℝ) ∧
    Real.sqrt (t.start v).realP ≤ Real.sqrt (t.start v).progP +
      Real.sqrt (r * (q : ℝ) / Fintype.card R) := by
  have hm : mass (v - v) = 0 := by simp [mass]
  obtain ⟨hp, he⟩ := clean_bounds hv (fun _ => r)
  obtain ⟨hs, hd⟩ := t.budget r q ∅ _ v v h (fun _ => le_rfl) hv.2.1 hv.2.1 hv.1 hv.1
  simp only [hp, he, hm, mul_zero, zero_add] at hs hd
  have hn : 0 < (Fintype.card R : ℝ) := by exact_mod_cast Fintype.card_pos
  have hh : (t.start v).projected ≤ r * (q : ℝ) / Fintype.card R := by
    rw [le_div_iff₀ hn, mul_comm]
    exact hs
  exact ⟨hd, le_trans (t.events ∅ v v).2.2.2
    (add_le_add_right (Real.sqrt_le_sqrt hh) _)⟩

theorem no_programmed_success (t : Tree C R L W) (v : State C R L W) (r q : ℕ)
    (hv : Clean v) (h : t.valid ∅ (fun _ => r) q) (h1 : (t.start v).progP = 0) :
    (t.start v).realP ≤ r * (q : ℝ) / Fintype.card R := by
  have h' := (bounds t v r q hv h).2
  rw [h1, Real.sqrt_zero, zero_add] at h'
  have hnn : 0 ≤ r * (q : ℝ) / Fintype.card R := by positivity
  exact (Real.sqrt_le_sqrt_iff hnn).mp h'

/-- If the mean squared distance vanishes, then every row branch
has zero distance. No loss can hide behind a zero-weight branch. -/
theorem Tree.zero_full (t : Tree C R L W) (s : Finset (Addr C R)) (a b : State C R L W) :
    let z := t.run s a b
    0 ≤ z.full ∧ (z.full ≤ 0 → z.realP = z.progP) := by
  induction t generalizing s a b with
  | stop e =>
    refine ⟨mass_nn (a - b), fun h => ?_⟩
    have h0 : mass (a - b) = 0 := le_antisymm h (mass_nn _)
    have hab : a = b := by
      apply sub_eq_zero.mp
      funext i
      have hle : ‖(a - b) i‖ ^ 2 ≤ mass (a - b) :=
        Finset.single_le_sum (f := fun j => ‖(a - b) j‖ ^ 2)
          (fun _ _ => sq_nonneg _) (Finset.mem_univ i)
      rw [h0] at hle
      exact norm_eq_zero.mp (by nlinarith only [hle, norm_nonneg ((a - b) i)])
    subst b
    rfl
  | step d T t ih => exact ih s (T a) (T b)
  | call c k ih =>
    let z (y : R) := (k y).run (insert (c,y) s) a (update s (c,y) b)
    have g (y : R) := ih y (insert (c,y) s) a (update s (c,y) b)
    have hn : 0 < (Fintype.card R : ℝ) := by exact_mod_cast Fintype.card_pos
    change 0 ≤ avg (fun y => (z y).full) ∧
      (avg (fun y => (z y).full) ≤ 0 →
       avg (fun y => (z y).realP) = avg (fun y => (z y).progP))
    refine ⟨div_nonneg (Finset.sum_nonneg fun i _ => (g i).1) hn.le, fun h => ?_⟩
    have ht := (div_le_iff₀ hn).mp h
    rw [zero_mul] at ht
    apply congrArg avg
    funext i
    exact (g i).2 (le_trans (Finset.single_le_sum (f := fun j => (z j).full)
      (fun j _ => (g j).1) (Finset.mem_univ i)) ht)

theorem no_queries (t : Tree C R L W) (v : State C R L W) (r : ℕ)
    (hv : Clean v) (h : t.valid ∅ (fun _ => r) 0) :
    (t.start v).full = 0 ∧ (t.start v).realP = (t.start v).progP := by
  have hd := (bounds t v r 0 hv h).1
  simp only [Nat.cast_zero, mul_zero] at hd
  have hn : 0 < (Fintype.card R : ℝ) := by exact_mod_cast Fintype.card_pos
  have hz := nonpos_of_mul_nonpos_right hd hn
  have g := t.zero_full ∅ v v
  exact ⟨le_antisymm hz g.1, g.2 hz⟩

theorem parameters (t : Tree C R L W) (v : State C R L W) (q : ℕ)
    (hv : Clean v) (h : t.valid ∅ (fun _ => 2^40) q)
    (hn : Fintype.card R = 2^128) :
    (t.start v).full ≤ (q : ℝ) / 2^87 := by
  have hd := (bounds t v (2^40) q hv h).1
  rw [hn] at hd
  rw [le_div_iff₀ (by norm_num : (0:ℝ) < 2^87)]
  norm_num at hd
  linarith only [hd]

namespace Sharp

open Classical in
def atom (i : B) : Vec B := fun j => if j = i then 1 else 0

theorem point (i : B) : mass (atom i) = 1 := by
  classical
  unfold mass
  rw [Finset.sum_eq_single i]
  · simp [atom]
  · intro j _ h
    simp [atom, h]
  · simp

theorem apart {i j : B} (h : i ≠ j) : mass (atom i - atom j) = 2 := by
  classical
  have e : mass (atom i - atom j) = mass (atom i) + mass (atom j) := by
    unfold mass
    rw [← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl
    intro k _
    by_cases hi : k = i
    · subst k
      simp [atom, h]
    · simp [atom, hi]
  rw [e, point, point]
  norm_num

omit [Fintype B] in
theorem moved {f : B → B} (h : Function.Involutive f) (i : B) :
    (fun j => atom i (f j)) = atom (f i) := by
  classical
  funext j
  have iff : f j = i ↔ j = f i :=
    ⟨fun e => (h j).symm.trans (congrArg f e), fun e => e.symm ▸ h i⟩
  simp [atom, iff]

omit [Fintype B] in
theorem atomic (p : B → Prop) (i : B) :
    cut p (atom i) = @ite (Vec B) (p i) (Classical.propDecidable _) (atom i) 0 := by
  classical
  funext j
  by_cases hi : p i <;> by_cases hj : j = i <;> simp [cut, atom, hj, hi]

abbrev Small (R : Type) := Basis Unit R (Fin 2) Unit
def x (r : R) : Addr Unit R := ((),r)
def origin (R : Type) : Small R := (fun _ => 0, fun _ => 0, ())

/-- Toggle the label at one fixed address. The other rows never change. -/
def flip (r : R) (i : Small R) : Small R :=
  ((fun y => if y = x r then 1 - i.1 y else i.1 y), i.2)

omit [Fintype R] [Nonempty R] in
theorem invol (r : R) : Function.Involutive (flip r) := by
  intro i
  refine Prod.ext ?_ rfl
  funext y
  by_cases h : y = x r <;> simp [flip, h]

def direct (r : R) (v : Vec (Small R)) : Vec (Small R) := fun j => v (flip r j)

omit [Nonempty R] in
theorem direct_ok (r : R) : Gate ∅ 1 (direct r) := by
  refine ⟨fun _ _ => rfl, ?_, ?_⟩
  · intro v
    exact Equiv.sum_comp (invol r).toPerm (fun i => ‖v i‖ ^ 2)
  · intro v u j h
    apply h (flip r j)
    refine ⟨rfl, {x r}, by simp, ?_⟩
    intro y _ hy
    simp only [Finset.mem_singleton] at hy
    simp [flip, hy]

def pick (y : R) : Event Unit R (Fin 2) Unit := fun a _ => a (x y) = 1
def exampleTree (r : R) : Tree Unit R (Fin 2) Unit :=
  .step 1 (direct r) (.call () (fun y => .stop (pick y)))

omit [Nonempty R] in
theorem valid_example (r : R) : (exampleTree r).valid ∅ (fun _ => 1) 1 := by
  simp [exampleTree, Tree.valid, direct_ok]

omit [Nonempty R] in
theorem clean : Clean (atom (origin R)) := by
  refine ⟨point _, ?_, ?_⟩
  · intro i h
    have hi : i = origin R := by by_contra hh; simp [atom, hh] at h
    subst i
    exact fun _ _ => rfl
  · intro i h
    have hi : i = origin R := by by_contra hh; simp [atom, hh] at h
    subst i
    exact fun _ => rfl

omit [Nonempty R] in
/-- One uniform request. The sampled row is also used for the final
active-label test. Only the branch hitting the fixed row contributes. -/
theorem exact_values (r : R) :
    let z := (exampleTree r).start (atom (origin R))
    z.realP = 1 / Fintype.card R ∧ z.progP = 0 ∧
      z.projected = 1 / Fintype.card R ∧ z.full = 2 / Fintype.card R := by
  let left := flip r (origin R)
  let right := exch (x r) left
  have hne : left ≠ right := by
    intro h
    have e := congrArg (fun i : Small R => i.1 (x r)) h
    simp [left, right, exch, flip, origin] at e
  have ha : direct r (atom (origin R)) = atom left := moved (invol r) _
  have hb (y : R) : update ∅ (x y) (atom left) = atom (exch (x y) left) := by
    simpa [update] using moved (twice (x y)) left
  have hi : pick r left.1 left.2.2 := by simp [pick, left, flip, origin]
  have hj : ¬pick r right.1 right.2.2 := by simp [pick, right, left, flip, origin, exch]
  have hq : ¬quiet right := by
    intro h
    have he := h (x r)
    simp [right, left, flip, origin, exch] at he
  have hz : quiet left := fun _ => rfl
  have zero : mass (0 : Vec (Small R)) = 0 := by simp [mass]
  let branch := fun y : R =>
    (Tree.stop (pick y)).run {x y} (atom left) (update ∅ (x y) (atom left))
  have shape (y : R) : branch y =
      if y = r then ⟨1,0,1,2⟩ else ⟨0,0,0,0⟩ := by
    unfold branch
    rw [hb]
    by_cases h : y = r
    · subst y
      change (Tree.stop (pick r)).run {x r} (atom left) (atom right) = _
      simp only [Tree.run, accepts, err, atomic, hi, hj, hq, if_true, if_false,
        sub_zero, point, zero, apart hne]
    · have hxy : x y ≠ x r := by simp [x, h]
      have miss : ¬pick y left.1 left.2.2 := by simp [pick, left, flip, origin, hxy]
      have e : exch (x y) left = left := by
        have e₁ : left.2.1 (x y) = left.1 (x y) := by simp [left, origin, flip, hxy]
        unfold exch
        rw [e₁, Function.update_eq_self, ← e₁, Function.update_eq_self]
      rw [e]
      simp only [h, if_false, Tree.run, accepts, err, atomic, miss, hz, if_true, sub_self, zero]
  have start : (exampleTree r).start (atom (origin R)) = meanStats branch := by
    simp only [Tree.start, exampleTree, Tree.run, ha]
    rfl
  rw [start]
  simp [meanStats, avg, shape, apply_ite]

theorem sharp (r : R) :
    let z := (exampleTree r).start (atom (origin R))
    Clean (atom (origin R)) ∧ (exampleTree r).valid ∅ (fun _ => 1) 1 ∧
    (Fintype.card R : ℝ) * z.full = 2 * 1 * 1 ∧
    Real.sqrt z.realP = Real.sqrt z.progP +
      Real.sqrt (1 * (1:ℝ) / Fintype.card R) := by
  obtain ⟨h₀, h₁, _, hd⟩ := exact_values r
  have hn : (Fintype.card R : ℝ) ≠ 0 := by exact_mod_cast Fintype.card_pos.ne'
  refine ⟨clean, valid_example _, ?_, ?_⟩
  · rw [hd, mul_div_cancel₀ _ hn]
    norm_num
  · simp [h₀, h₁]

end Sharp
end ConsistentCalls
end
