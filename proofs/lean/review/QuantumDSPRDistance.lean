import Std

/-!
# A finite quantum distance bound for multi-target SM-DSPR

For every strategy in the finite query model, N times the final squared
distance is at most 4q². The budget q for direct queries is shared across both
stages. Disclosure may depend on the classical history.

The comparison experiment follows the SM-DSPR argument at
dcaa95391052aec4d44eb38a7bab99aa7495b1c1 in the Security-Analysis fork
of stutxo. This is an original formalization using only the standard library.
This file proves the finite distance estimate only.

Main declarations in ShrincsDistance
* Program and run specify the computation.
* independent derives invariance from a reachable reference prefix.
* slot_disagreement and slot_disturbance include both active phases.
* distance_bound accumulates the estimate for a fixed background.
* finite_distance normalizes over the full experiment.
* R1.finite_collection uses the R1 alphabets and bitwise XOR.
-/

/-! ## 1. Sums -/

/-! Finite sums over explicit enumerations. No measure library is required. -/

set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind Lean.Grind.OrderedRing
attribute [local instance] Semiring.natCast

variable {A B F : Type} [CommRing F]

def tot (xs : List A) (f : A → F) : F := xs.foldr (fun a s => f a + s) 0

theorem tot_nil (f : A → F) : tot [] f = 0 := rfl
theorem tot_cons (a : A) (xs : List A) (f : A → F) :
    tot (a :: xs) f = f a + tot xs f := rfl

theorem tot_congr (xs : List A) (f g : A → F) (h : ∀ a, f a = g a) :
    tot xs f = tot xs g := by rw [funext h]

theorem tot_const (xs : List A) (c : F) : tot xs (fun _ => c) = (xs.length : F)*c := by
  induction xs with
  | nil => simp only [tot_nil, List.length_nil, Semiring.natCast_zero, Semiring.zero_mul]
  | cons a xs ih =>
    rw [tot_cons, ih, List.length_cons, Semiring.natCast_succ]
    grind

theorem tot_zero (xs : List A) : tot xs (fun _ => (0 : F)) = 0 := by
  rw [tot_const, Semiring.mul_zero]

theorem tot_add (xs : List A) (f g : A → F) :
    tot xs (fun a => f a + g a) = tot xs f + tot xs g := by
  induction xs with
  | nil => simp only [tot_nil]; grind
  | cons a xs ih => simp only [tot_cons, ih]; grind

theorem tot_sub (xs : List A) (f g : A → F) :
    tot xs (fun a => f a - g a) = tot xs f - tot xs g := by
  induction xs with
  | nil => simp only [tot_nil]; grind
  | cons a xs ih => simp only [tot_cons, ih]; grind

theorem tot_mul (xs : List A) (c : F) (f : A → F) :
    tot xs (fun a => c * f a) = c * tot xs f := by
  induction xs with
  | nil => simp only [tot_nil, Semiring.mul_zero]
  | cons a xs ih => simp only [tot_cons, ih]; grind

theorem tot_swap (xs : List A) (ys : List B) (f : A → B → F) :
    tot xs (fun x => tot ys (f x)) = tot ys (fun y => tot xs (fun x => f x y)) := by
  induction xs with
  | nil => simp only [tot_nil, tot_zero]
  | cons x xs ih => simp only [tot_cons, ih, tot_add]

private theorem tot_isolate [DecidableEq A] (xs : List A) (hn : xs.Nodup) (i : A) (f : A → F) :
    tot xs (fun a => if a = i then f a else 0) = if i ∈ xs then f i else 0 := by
  induction xs with
  | nil => simp [tot_nil]
  | cons a xs ih =>
    obtain ⟨ha, hx⟩ := List.nodup_cons.mp hn
    rw [tot_cons, ih hx]
    by_cases h : a = i
    · subst a; simp [ha, Semiring.add_zero]
    · simp [h, Ne.symm h]; grind

theorem tot_point [DecidableEq A] (xs : List A) (hn : xs.Nodup) (hc : ∀ a, a ∈ xs)
    (i : A) (f : A → F) :
    tot xs (fun a => if a = i then f a else 0) = f i := by
  rw [tot_isolate xs hn, ite_eq_left (hc i)]

theorem tot_equiv (xs : List A) (hn : xs.Nodup) (hc : ∀ a, a ∈ xs)
    (p : A → A) (hp : ∀ a, p (p a) = a) (f : A → F) :
    tot xs (fun a => f (p a)) = tot xs f := by
  classical
  calc
    _ = tot xs (fun a => tot xs (fun b => if b = p a then f b else 0)) := by
      exact tot_congr _ _ _ (fun a => (tot_point xs hn hc (p a) f).symm)
    _ = tot xs (fun b => tot xs (fun a => if a = p b then f (p a) else 0)) := by
      rw [tot_swap]
      apply tot_congr; intro b
      apply tot_congr; intro a
      by_cases h : b = p a
      · subst b; simp [hp]
      · have g : a ≠ p b := fun e => h (by rw [e, hp])
        simp [h, g]
    _ = tot xs f := by
      apply tot_congr; intro b
      rw [tot_point xs hn hc (p b) (fun a => f (p a)), hp]

variable [LE F] [LT F] [LawfulOrderLT F] [IsLinearOrder F] [OrderedRing F]

theorem tot_mono (xs : List A) (f g : A → F) (h : ∀ a, f a ≤ g a) :
    tot xs f ≤ tot xs g := by
  induction xs with
  | nil => exact le_refl _
  | cons a xs ih =>
    have := h a
    simp only [tot_cons]
    grind

theorem tot_nonneg (xs : List A) (f : A → F) (h : ∀ a, 0 ≤ f a) : 0 ≤ tot xs f := by
  simpa only [tot_zero] using tot_mono xs (fun _ => 0) f h

end ShrincsDistance

/-! ## 2. Balance -/

/-! Exchangeable labels. The swaps act on complete finite samples.
Weights need only be invariant under the specified swaps. -/

set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind
attribute [local instance] Semiring.natCast

structure Universe (W : Type) where
  points : List W
  nodup : points.Nodup
  cover : ∀ w, w ∈ points

variable {W Y F : Type} [DecidableEq Y] [CommRing F]

theorem balance (u : Universe W) (ys : List Y) (hn : ys.Nodup) (hc : ∀ y, y ∈ ys)
    (target : Y) (label : W → Y) (shift : Y → W → W)
    (inv : ∀ z w, shift z (shift z w) = w)
    (hit : ∀ z w, label (shift z w) = target ↔ label w = z)
    (f : W → F) (fixed : ∀ z w, f (shift z w) = f w) :
    (ys.length : F) * tot u.points (fun w => if label w = target then f w else 0)
      = tot u.points f := by
  rw [← tot_const]
  calc
    _ = tot ys (fun z => tot u.points (fun w => if z = label w then f w else 0)) := by
      apply tot_congr
      intro z
      rw [← tot_equiv u.points u.nodup u.cover (shift z) (inv z)
        (fun w => if label w = target then f w else 0)]
      apply tot_congr
      intro w
      simp only [hit, fixed, eq_comm (a := z) (b := label w)]
    _ = tot u.points f := by
      rw [tot_swap]
      apply tot_congr
      intro w
      exact tot_point ys hn hc (label w) (fun _ => f w)
end ShrincsDistance

/-! ## 3. Finite -/

/-!
Enumeration witnesses for the finite experiment. These proofs establish
existence for the full product of tables, including all functions on a
finite domain. They do not attempt to materialize the tables.
-/

set_option autoImplicit false
namespace ShrincsDistance.Universe
variable {A B : Type}

/-- Turn a covering list into a complete enumeration with multiplicity one. -/
private theorem thin (xs : List A) :
    ∃ ys : List A, ys.Nodup ∧ ∀ x, x ∈ ys ↔ x ∈ xs := by
  classical
  induction xs with
  | nil => exact ⟨[], List.nodup_nil, fun _ => Iff.rfl⟩
  | cons a xs ih =>
    obtain ⟨ys,hn,hs⟩ := ih
    by_cases h : a ∈ ys
    · refine ⟨ys, hn, ?_⟩
      intro x
      simp only [List.mem_cons, ← hs]
      grind
    · refine ⟨a :: ys, List.nodup_cons.mpr ⟨h,hn⟩, ?_⟩
      intro x
      simp only [List.mem_cons, hs]

noncomputable def fromCover (xs : List A) (cover : ∀ a, a ∈ xs) : Universe A where
  points := (thin xs).choose
  nodup := (thin xs).choose_spec.1
  cover a := ((thin xs).choose_spec.2 a).mpr (cover a)

def fin (n : Nat) : Universe (Fin n) :=
  ⟨List.finRange n, List.nodup_finRange n, List.mem_finRange⟩

def bool : Universe Bool :=
  ⟨[false,true], by decide, fun b => by cases b <;> decide⟩

def unit : Universe Unit :=
  ⟨[()], by decide, fun x => by cases x; decide⟩

def bits (n : Nat) : Universe (BitVec n) where
  points := (List.finRange (2^n)).map BitVec.ofFin
  nodup := List.Pairwise.map BitVec.ofFin
    (fun _ _ h e => h (congrArg BitVec.toFin e)) (List.nodup_finRange (2^n))
  cover x := List.mem_map.mpr ⟨x.toFin, List.mem_finRange _, BitVec.ofFin_toFin x⟩

theorem length_bits (n : Nat) : (bits n).points.length = 2^n := by
  simp only [bits, List.length_map, List.length_finRange]

theorem length_fin (n : Nat) : (fin n).points.length = n := List.length_finRange

noncomputable def image (u : Universe A) (f : A → B) (hf : Function.Surjective f) :
    Universe B :=
  fromCover (u.points.map f) fun b => by
    obtain ⟨a, ha⟩ := hf b
    exact List.mem_map.mpr ⟨a, u.cover a, ha⟩

noncomputable def pair (u : Universe A) (v : Universe B) : Universe (A × B) :=
  fromCover (u.points.flatMap (fun x => v.points.map (fun y => (x,y)))) fun ab =>
    List.mem_flatMap.mpr ⟨ab.1, u.cover _, List.mem_map.mpr ⟨ab.2, v.cover _, rfl⟩⟩

noncomputable def sum (u : Universe A) (v : Universe B) : Universe (A ⊕ B) :=
  fromCover (u.points.map Sum.inl ++ v.points.map Sum.inr) fun x => by
    cases x with
    | inl a => exact List.mem_append.mpr (.inl (List.mem_map.mpr ⟨a, u.cover _, rfl⟩))
    | inr b => exact List.mem_append.mpr (.inr (List.mem_map.mpr ⟨b, v.cover _, rfl⟩))

noncomputable def subtype (u : Universe A) (P : A → Prop) : Universe {a : A // P a} := by
  classical
  refine fromCover (u.points.filterMap fun x => if h : P x then some ⟨x,h⟩ else none) ?_
  intro a
  exact List.mem_filterMap.mpr ⟨a.val, u.cover _, by simp [a.property]⟩

/-- Starting with the default function g, allow all assignments at each listed input. -/
private def fill [DecidableEq A] (ys : List B) (g : A → B) : List A → List (A → B)
  | [] => [g]
  | x :: xs => (fill ys g xs).flatMap fun f => ys.map fun y a => if a = x then y else f a

private theorem coversFill [DecidableEq A] (v : Universe B) (g f : A → B) (xs : List A) :
    ∃ h ∈ fill v.points g xs, ∀ a ∈ xs, h a = f a := by
  induction xs with
  | nil => exact ⟨g, by simp [fill], by simp⟩
  | cons x xs ih =>
    obtain ⟨h, hm, he⟩ := ih
    refine ⟨fun a => if a = x then f x else h a,
      List.mem_flatMap.mpr ⟨h,hm,List.mem_map.mpr ⟨f x, v.cover _,rfl⟩⟩, ?_⟩
    intro a ha
    dsimp only
    split
    · subst a; rfl
    · exact he a ((List.mem_cons.mp ha).resolve_left (by assumption))

/-- The nonempty case needs a default function only to initialize the enumeration.
The empty case handles a nonempty domain with an empty codomain. -/
noncomputable def maps (u : Universe A) (v : Universe B) : Universe (A → B) := by
  classical
  by_cases h : Nonempty (A → B)
  · refine fromCover (fill v.points (Classical.choice h) u.points) ?_
    intro f
    obtain ⟨w, hw, he⟩ := coversFill v (Classical.choice h) f u.points
    rwa [← show w = f from funext (fun a => he a (u.cover a))]
  · exact ⟨[], List.nodup_nil, fun f => (h ⟨f⟩).elim⟩

end ShrincsDistance.Universe

/-! ## 4. Mask -/

/-!
For a fixed challenge answer y, one raw table entry and one independent
replacement label can be recoded as a hidden label and a visible label.
The recoding is an involution. Changing the hidden label by transposition
therefore permutes the original sample space and fixes the masked answer.
-/

set_option autoImplicit false
namespace ShrincsDistance

variable {Y L : Type} [DecidableEq Y]

/-- For each answer y, the same label type indexes all answers different from y. -/
structure Codec (Y L : Type) [DecidableEq Y] where
  decode : Y → L → Y
  encode : Y → Y → L
  avoids : ∀ y l, decode y l ≠ y
  encode_decode : ∀ y l, encode y (decode y l) = l
  decode_encode : ∀ y z, z ≠ y → decode y (encode y z) = z

def swapVal (a b x : Y) : Y := if x = a then b else if x = b then a else x

theorem swapVal_swapVal (a b x : Y) : swapVal a b (swapVal a b x) = x := by
  unfold swapVal
  grind

theorem swapVal_hit (a b x : Y) : swapVal a b x = a ↔ x = b := by
  unfold swapVal
  grind

theorem swapVal_hit_right (a b x : Y) : swapVal a b x = b ↔ x = a := by
  unfold swapVal
  grind

def mask (c : Codec Y L) (y : Y) (r : Y × L) : Y :=
  if r.1 = y then c.decode y r.2 else r.1

def hidden (c : Codec Y L) (y : Y) (r : Y × L) : Y :=
  if r.1 = y then y else c.decode y r.2

theorem hidden_hit (c : Codec Y L) (y : Y) (r : Y × L) :
    hidden c y r = y ↔ r.1 = y := by
  simp [hidden, c.avoids]

theorem mask_ne (c : Codec Y L) (y : Y) (r : Y × L) : mask c y r ≠ y := by
  unfold mask
  split
  · exact c.avoids _ _
  · assumption

/-- On a hit, retain the input pair. On a miss, exchange the two nonmatching
values, converting between label and answer as appropriate. -/
def recodeCell (c : Codec Y L) (y : Y) (r : Y × L) : Y × L :=
  (hidden c y r, c.encode y (mask c y r))

theorem recodeCell_twice (c : Codec Y L) (y : Y) (r : Y × L) :
    recodeCell c y (recodeCell c y r) = r := by
  obtain ⟨x,l⟩ := r
  by_cases h : x = y
  · simp [recodeCell, hidden, mask, h, c.encode_decode]
  · simp [recodeCell, hidden, mask, h, c.encode_decode, c.decode_encode _ _ h, c.avoids]

def shift (c : Codec Y L) (y z : Y) (r : Y × L) : Y × L :=
  recodeCell c y (swapVal y z (hidden c y r), (recodeCell c y r).2)

theorem shift_code (c : Codec Y L) (y z : Y) (r : Y × L) :
    recodeCell c y (shift c y z r) =
      (swapVal y z (hidden c y r), (recodeCell c y r).2) :=
  recodeCell_twice c y _

theorem hidden_shift_swap (c : Codec Y L) (y z : Y) (r : Y × L) :
    hidden c y (shift c y z r) = swapVal y z (hidden c y r) :=
  congrArg Prod.fst (shift_code c y z r)

theorem hidden_shift (c : Codec Y L) (y z : Y) (r : Y × L) :
    hidden c y (shift c y z r) = y ↔ hidden c y r = z := by
  rw [hidden_shift_swap, swapVal_hit]

theorem mask_shift (c : Codec Y L) (y z : Y) (r : Y × L) :
    mask c y (shift c y z r) = mask c y r := by
  have eq : c.encode y (mask c y (shift c y z r)) = c.encode y (mask c y r) :=
    congrArg Prod.snd (shift_code c y z r)
  have := congrArg (c.decode y) eq
  rwa [c.decode_encode _ _ (mask_ne _ _ _), c.decode_encode _ _ (mask_ne _ _ _)] at this

theorem shift_shift (c : Codec Y L) (y z : Y) (r : Y × L) :
    shift c y z (shift c y z r) = r := by
  rw [shift, hidden_shift_swap, swapVal_swapVal, shift_code]
  exact recodeCell_twice c y r

/-- Given any two distinct elements, construct a codec without imposing
an ordering or a group structure on the answer alphabet. -/
def otherCodec (base alt : Y) (hne : alt ≠ base) : Codec Y {x : Y // x ≠ base} where
  decode y l := swapVal y base l.1
  encode y z :=
    if h : z = y then ⟨alt,hne⟩ else
      ⟨swapVal y base z, fun he => h ((swapVal_hit_right _ _ _).mp he)⟩
  avoids y l := fun he => l.2 ((swapVal_hit _ _ _).mp he)
  encode_decode y l := by
    have h : swapVal y base l.1 ≠ y := fun he => l.2 ((swapVal_hit _ _ _).mp he)
    apply Subtype.ext
    simp [h, swapVal_swapVal]
  decode_encode y z h := by
    simp [h, swapVal_swapVal]

end ShrincsDistance

/-! ## 5. World -/

/-!
Sample space for the hidden parameter, the row of original answers and
its independent replacement labels. A twist permutes a single hidden
label while preserving the visible answer at that address.
-/
set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind
attribute [local instance] Semiring.natCast

abbrev Cell (T Y A : Type) := T × (Y ⊕ A)
abbrev World (P T Y A L : Type) := P × (Cell T Y A → Y × L)
abbrev Address (P T Y A : Type) := P × Cell T Y A

variable {P T Y A L F : Type} [CommRing F]

theorem seed_balance [DecidableEq P] (u : Universe (World P T Y A L)) (ps : Universe P)
    (p : P) (f : World P T Y A L → F)
    (inv : ∀ (p' : P) (w : World P T Y A L), f (p', w.2) = f w) :
    (ps.points.length : F)*tot u.points (fun w => if w.1 = p then f w else 0)
      = tot u.points f := by
  refine balance u ps.points ps.nodup ps.cover p Prod.fst
    (fun z w => (swapVal p z w.1, w.2)) ?_ ?_ f ?_
  · intro z w; simp [swapVal_swapVal]
  · intro z w; exact swapVal_hit p z w.1
  · intro z w; exact inv _ w

variable [DecidableEq Y]

variable [DecidableEq T] [DecidableEq A]

def twist (c : Codec Y L) (i : Cell T Y A) (y z : Y) (w : World P T Y A L) :
    World P T Y A L := (w.1, fun j => if j = i then shift c y z (w.2 i) else w.2 j)

theorem twist_same (c : Codec Y L) (i : Cell T Y A) (y z : Y) (w : World P T Y A L) :
    (twist c i y z w).2 i = shift c y z (w.2 i) := by simp [twist]

theorem twist_other (c : Codec Y L) (i j : Cell T Y A) (y z : Y) (w : World P T Y A L)
    (h : j ≠ i) : (twist c i y z w).2 j = w.2 j := by simp [twist, h]

theorem twist_twice (c : Codec Y L) (i : Cell T Y A) (y z : Y) (w : World P T Y A L) :
    twist c i y z (twist c i y z w) = w := by
  refine Prod.ext rfl ?_
  funext j
  by_cases h : j = i
  · subst j; rw [twist_same, twist_same, shift_shift]
  · rw [twist_other _ _ _ _ _ _ h, twist_other _ _ _ _ _ _ h]

theorem twist_balance (c : Codec Y L) (u : Universe (World P T Y A L)) (ys : Universe Y)
    (i : Cell T Y A) (y : Y) (f : World P T Y A L → F)
    (inv : ∀ z w, f (twist c i y z w) = f w) :
    (ys.points.length : F)*tot u.points (fun w => if (w.2 i).1 = y then f w else 0)
      = tot u.points f := by
  have h := balance u ys.points ys.nodup ys.cover y (fun w => hidden c y (w.2 i))
    (twist c i y) (twist_twice c i y) (by intro z w; rw [twist_same, hidden_shift]) f inv
  simpa only [hidden_hit] using h
end ShrincsDistance

/-! ## 6. Vector -/

/-!
A query permutes the answer register at each address. Real and
imaginary parts may be indexed separately in the work register. All
distances and norms in this file are squared Euclidean quantities.
-/
set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind Lean.Grind.OrderedRing
attribute [local instance] Semiring.natCast

abbrev Vec (A Y J F : Type) := A → Y → J → F

structure Basis (A Y J : Type) where
  addr : List A
  out : List Y
  work : List J
  nodup : out.Nodup
  cover : ∀ y, y ∈ out
  xor : Y → Y → Y
  twice : ∀ v y, xor v (xor v y) = y

variable {A Y J F : Type}

def ask (b : Basis A Y J) (f : A → Y) (v : Vec A Y J F) : Vec A Y J F :=
  fun a y j => v a (b.xor (f a) y) j

variable [CommRing F]

def slice (b : Basis A Y J) (v : Vec A Y J F) (a : A) : F :=
  tot b.out (fun y => tot b.work (fun j => (v a y j)^2))

def norm (b : Basis A Y J) (v : Vec A Y J F) : F := tot b.addr (slice b v)

def dist (b : Basis A Y J) (v w : Vec A Y J F) : F :=
  norm b (fun a y j => v a y j - w a y j)

theorem slice_ask (b : Basis A Y J) (f : A → Y) (v : Vec A Y J F) (a : A) :
    slice b (ask b f v) a = slice b v a := by
  exact tot_equiv b.out b.nodup b.cover (b.xor (f a)) (b.twice (f a))
    (fun y => tot b.work (fun j => (v a y j)^2))

theorem norm_ask (b : Basis A Y J) (f : A → Y) (v : Vec A Y J F) :
    norm b (ask b f v) = norm b v :=
  tot_congr _ _ _ (slice_ask b f v)

theorem dist_ask (b : Basis A Y J) (f : A → Y) (v w : Vec A Y J F) :
    dist b (ask b f v) (ask b f w) = dist b v w :=
  norm_ask b f (fun a y j => v a y j - w a y j)

theorem dist_self (b : Basis A Y J) (v : Vec A Y J F) :
    dist b v v = 0 := by
  have zero (x : F) : (x-x)^2 = 0 := by grind
  unfold dist norm slice
  simp only [zero, tot_zero]

variable [LE F] [LT F] [LawfulOrderLT F] [IsLinearOrder F] [OrderedRing F]

theorem slice_nn (b : Basis A Y J) (v : Vec A Y J F) (a : A) :
    0 ≤ slice b v a :=
  tot_nonneg _ _ fun _ => tot_nonneg _ _ fun _ => sq_nonneg

theorem norm_nn (b : Basis A Y J) (v : Vec A Y J F) : 0 ≤ norm b v :=
  tot_nonneg _ _ (slice_nn b v)

theorem dist_nn (b : Basis A Y J) (v w : Vec A Y J F) : 0 ≤ dist b v w :=
  norm_nn b (fun a y j => v a y j - w a y j)

private theorem diff_slice (b : Basis A Y J) (v w : Vec A Y J F) (a : A) :
    slice b (fun a y j => v a y j - w a y j) a ≤
      2 * slice b v a + 2 * slice b w a := by
  unfold slice
  simp only [← tot_mul, ← tot_add]
  apply tot_mono; intro y
  apply tot_mono; intro j
  have := sq_nonneg (a := v a y j + w a y j)
  grind

/-- Only addresses with distinct replies contribute to the disturbance. -/
theorem dist_bound [DecidableEq Y] (b : Basis A Y J) (f g : A → Y) (v : Vec A Y J F) :
    dist b (ask b f v) (ask b g v) ≤
      4 * tot b.addr (fun a => if f a = g a then 0 else slice b v a) := by
  unfold dist norm
  rw [← tot_mul]
  apply tot_mono; intro a
  by_cases h : f a = g a
  · have zero (x : F) : (x-x)^2 = 0 := by grind
    simp only [slice, ask, h, ↓reduceIte, zero, tot_zero, Semiring.mul_zero]
    exact le_refl _
  · have e := diff_slice b (ask b f v) (ask b g v) a
    rw [slice_ask, slice_ask] at e
    rw [ite_eq_right h]
    grind

/-- The nonnegative slack is the sum of squares of u-v-i(v-w). -/
theorem weighted (b : Basis A Y J) (u v w : Vec A Y J F) (i : F) :
    i * dist b u w ≤
      (i+1) * dist b u v + i * (i+1) * dist b v w := by
  unfold dist norm slice
  simp only [← tot_mul, ← tot_add]
  apply tot_mono; intro a
  apply tot_mono; intro y
  apply tot_mono; intro j
  have := sq_nonneg (a := (u a y j - v a y j) - i * (v a y j - w a y j))
  grind

end ShrincsDistance

/-! ## 7. Metric -/

/-! Definiteness of the squared distance. -/
set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind Lean.Grind.OrderedRing
attribute [local instance] Semiring.natCast

variable {A Y J F : Type} [CommRing F] [LE F] [LT F] [LawfulOrderLT F]
    [IsLinearOrder F] [OrderedRing F]

private theorem zero_mem {X : Type} (xs : List X) (f : X → F)
    (hn : ∀ x, 0 ≤ f x) (h : tot xs f = 0) : ∀ x ∈ xs, f x = 0 := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    rw [tot_cons] at h
    have := hn a
    have := tot_nonneg xs f hn
    have hx : tot xs f = 0 := by grind
    intro x hmem
    rcases List.mem_cons.mp hmem with e|hin
    · subst x; grind
    · exact ih hx x hin

theorem zero_sum {X : Type} (xs : List X) (hc : ∀ x, x ∈ xs) (f : X → F)
    (hn : ∀ x, 0 ≤ f x) (h : tot xs f = 0) : ∀ x, f x = 0 :=
  fun x => zero_mem xs f hn h x (hc x)

theorem dist_zero_eq (b : Basis A Y J) (ha : ∀ a, a ∈ b.addr) (hj : ∀ j, j ∈ b.work)
    (v w : Vec A Y J F) (h : dist b v w = 0) : v = w := by
  let d : Vec A Y J F := fun a y j => v a y j - w a y j
  funext a y j
  have slice0 := zero_sum b.addr ha (slice b d) (slice_nn b d) h a
  have block0 := zero_sum b.out b.cover
    (fun z => tot b.work (fun k => (d a z k)^2))
    (fun _ => tot_nonneg _ _ fun _ => sq_nonneg) slice0 y
  have cell0 := zero_sum b.work hj (fun k => (d a y k)^2)
    (fun _ => sq_nonneg) block0 j
  change (v a y j - w a y j)^2 = 0 at cell0
  by_cases hpos : 0 < v a y j - w a y j
  · have eq : (v a y j - w a y j) * (v a y j - w a y j) = 0 := by grind
    have := mul_pos hpos hpos
    rw [eq] at this
    grind
  by_cases hneg : 0 < w a y j - v a y j
  · have eq : (w a y j - v a y j) * (w a y j - v a y j) = 0 := by grind
    have := mul_pos hneg hneg
    rw [eq] at this
    grind
  grind
end ShrincsDistance

/-! ## 8. BitBasis -/

/-! Concrete answer register for any fixed bit width. -/
set_option autoImplicit false
namespace ShrincsDistance

def wordsOf (k : Nat) : List (BitVec k) :=
  (List.finRange (2^k)).map BitVec.ofFin

theorem wordsOf_nodup (k : Nat) : (wordsOf k).Nodup := by
  apply List.pairwise_map.mpr
  apply List.Pairwise.imp _ (List.nodup_finRange (2^k))
  intro i j h e
  exact h (congrArg BitVec.toFin e)

theorem wordsOf_cover (k : Nat) (w : BitVec k) : w ∈ wordsOf k :=
  List.mem_map.mpr ⟨w.toFin, List.mem_finRange _, BitVec.ofFin_toFin w⟩

theorem wordsOf_length (k : Nat) : (wordsOf k).length = 2^k := by
  rw [wordsOf, List.length_map, List.length_finRange]

variable {A J : Type}

def bitBasis (k : Nat) (addresses : List A) (aux : List J) :
    Basis A (BitVec k) J where
  addr := addresses
  out := wordsOf k
  work := aux
  nodup := wordsOf_nodup k
  cover := wordsOf_cover k
  xor := fun v y => v ^^^ y
  twice := by
    intro v y
    rw [← BitVec.xor_assoc, BitVec.xor_self, BitVec.zero_xor]

theorem bitBasis_size (k : Nat) (addresses : List A) (aux : List J) :
    (bitBasis k addresses aux).out.length = 2^k := wordsOf_length k

end ShrincsDistance

/-! ## 9. Setup -/

/-! A classical history is carried by the path in the tree. The register
below needs to retain only its reservations and the two free-call counters.
All sums over worlds are unnormalised. The background table is fixed. -/
set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind Lean.Grind.OrderedRing
attribute [local instance] Semiring.natCast

variable {P T Y A L J F : Type} [DecidableEq P] [DecidableEq T] [DecidableEq Y] [DecidableEq A]

structure Model (P T Y A L J : Type) [DecidableEq Y] where
  basis : Basis (Address P T Y A) Y J
  addresses : ∀ a, a ∈ basis.addr
  work : ∀ j, j ∈ basis.work
  onceA : basis.addr.Nodup
  onceJ : basis.work.Nodup
  all : Universe (World P T Y A L)
  seeds : Universe P
  codec : Codec Y L
  large : basis.out.length ≤ seeds.points.length
  legal : Cell T Y A → Bool
  cap : Nat
  helperCap : Nat
  bg : Address P T Y A → Y

abbrev Ket (P T Y A J F : Type) := Vec (Address P T Y A) Y J F
abbrev State (P T Y A L J F : Type) := World P T Y A L → Ket P T Y A J F
abbrev Model.size (g : Model P T Y A L J) := g.basis.out.length
def Model.outputs (g : Model P T Y A L J) : Universe Y :=
  ⟨g.basis.out, g.basis.nodup, g.basis.cover⟩

inductive Mark (Y : Type) where
  | free
  | used
  | target (x y : Y)
  deriving DecidableEq

structure Book (T Y : Type) where
  after : Bool
  mark : T → Mark Y
  count : Nat
  helpers : Nat

def start : Book T Y := ⟨false, fun _ => .free, 0, 0⟩

def alt (s : Book T Y) (i : Cell T Y A) : Option Y :=
  match s.mark i.1, i.2 with
  | .target x y, .inl z => if z = x then none else some y
  | _, _ => none

def seen (s : Book T Y) (i : Cell T Y A) : Prop :=
  s.mark i.1 ≠ .free ∧ alt s i = none

def view (g : Model P T Y A L J) (s : Book T Y) (w : World P T Y A L) (i : Cell T Y A) : Y :=
  match alt s i with
  | none => (w.2 i).1
  | some y => mask g.codec y (w.2 i)

/-- After disclosure one can see the parameter and the whole modified table.
Before disclosure we safely overestimate what is visible at collection tweaks. -/
def Same (g : Model P T Y A L J) (s : Book T Y) (w u : World P T Y A L) : Prop :=
  if s.after then w.1 = u.1 ∧ ∀ i, view g s w i = view g s u i
  else ∀ i, seen s i → (w.2 i).1 = (u.2 i).1

def Stable (g : Model P T Y A L J) (s : Book T Y) (v : State P T Y A L J F) : Prop :=
  ∀ w u, Same g s w u → v w = v u

def realAns (g : Model P T Y A L J) (w : World P T Y A L) (a : Address P T Y A) : Y :=
  if w.1 = a.1 then (w.2 a.2).1 else g.bg a

def refAns (g : Model P T Y A L J) (s : Book T Y) (w : World P T Y A L) (a : Address P T Y A) : Y :=
  if s.after && decide (w.1 = a.1) then view g s w a.2 else g.bg a

def askR (g : Model P T Y A L J) (v : State P T Y A L J F) : State P T Y A L J F :=
  fun w => ask g.basis (realAns g w) (v w)
def askS (g : Model P T Y A L J) (s : Book T Y) (v : State P T Y A L J F) :
    State P T Y A L J F := fun w => ask g.basis (refAns g s w) (v w)

variable [CommRing F]
def mass (g : Model P T Y A L J) (v : State P T Y A L J F) : F :=
  tot g.all.points (fun w => norm g.basis (v w))
def gap (g : Model P T Y A L J) (u v : State P T Y A L J F) : F :=
  tot g.all.points (fun w => dist g.basis (u w) (v w))
end ShrincsDistance

/-! ## 10. Concrete -/

/-!
The ideal experiment at any positive bit width. This establishes that the
finite enumeration hypotheses have witnesses even for 128-bit registers.
No table needs to be evaluated. The independent background oracle is fixed
throughout each comparison.
-/

set_option autoImplicit false
namespace ShrincsDistance

variable {T A J : Type}

private theorem bitDistinct (k : Nat) : (1 : BitVec (k+1)) ≠ 0 := by
  intro h
  have e := congrArg BitVec.toNat h
  simp at e

noncomputable def idealBits (k : Nat) (ts : Universe T) (aspace : Universe A) (js : Universe J)
    (legal : Cell T (BitVec (k+1)) A → Bool) (cap helperCap : Nat)
    (bg : Address (BitVec (k+1)) T (BitVec (k+1)) A → BitVec (k+1)) :
    Model (BitVec (k+1)) T (BitVec (k+1)) A {x : BitVec (k+1) // x ≠ 0} J :=
  let ys := Universe.bits (k+1)
  let labels := ys.subtype (fun x => x ≠ 0)
  let cells := ts.pair (ys.sum aspace)
  let addresses := ys.pair cells
  let worlds := ys.pair (cells.maps (ys.pair labels))
  { basis := bitBasis (k+1) addresses.points js.points
    addresses := addresses.cover
    work := js.cover
    onceA := addresses.nodup
    onceJ := js.nodup
    all := worlds
    seeds := ys
    codec := otherCodec 0 1 (bitDistinct k)
    large := Nat.le_refl _
    legal := legal
    cap := cap
    helperCap := helperCap
    bg := bg }

theorem idealBits_size (k : Nat) (ts : Universe T) (aspace : Universe A) (js : Universe J)
    (legal : Cell T (BitVec (k+1)) A → Bool) (cap helperCap : Nat)
    (bg : Address (BitVec (k+1)) T (BitVec (k+1)) A → BitVec (k+1)) :
    (idealBits k ts aspace js legal cap helperCap bg).size = 2^(k+1) :=
  wordsOf_length (k+1)

noncomputable def ideal128 [DecidableEq T] [DecidableEq A] [DecidableEq J]
    (ts : Universe T) (aspace : Universe A) (js : Universe J)
    (legal : Cell T (BitVec 128) A → Bool) (cap helperCap : Nat)
    (bg : Address (BitVec 128) T (BitVec 128) A → BitVec 128) :
    Model (BitVec 128) T (BitVec 128) A {x : BitVec 128 // x ≠ 0} J :=
  idealBits 127 ts aspace js legal cap helperCap bg

theorem ideal128_size [DecidableEq T] [DecidableEq A] [DecidableEq J]
    (ts : Universe T) (aspace : Universe A) (js : Universe J)
    (legal : Cell T (BitVec 128) A → Bool) (cap helperCap : Nat)
    (bg : Address (BitVec 128) T (BitVec 128) A → BitVec 128) :
    (ideal128 ts aspace js legal cap helperCap bg).size = 2^128 :=
  idealBits_size 127 ts aspace js legal cap helperCap bg

end ShrincsDistance

/-! ## 11. Classical -/

/-! Classical interfaces. A refusal observes no entry. An accepted challenge
reads one cell and bars every collection member at that tweak, in either
order. We track the whole row at a collection-only tweak as potentially
visible. This is safe because it can never become a challenge tweak. -/
set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind Lean.Grind.OrderedRing
attribute [local instance] Semiring.natCast

variable {P T Y A L J F : Type} [DecidableEq T] [DecidableEq Y]

inductive Call (T Y A : Type) where
  | challenge (t : T) (x : Y)
  | collect (i : Cell T Y A)

def position : Call T Y A → Cell T Y A
  | .challenge t x => (t, .inl x)
  | .collect i => i

def permits (g : Model P T Y A L J) (s : Book T Y) (r : Call T Y A) : Bool :=
  !s.after && g.legal (position r) &&
  match r with
  | .challenge t _ => decide (s.count < g.cap ∧ s.mark t = .free)
  | .collect i => decide (s.helpers < g.helperCap ∧
        (s.mark i.1 = .free ∨ s.mark i.1 = .used))

def record (s : Book T Y) (r : Call T Y A) (y : Y) : Book T Y :=
  match r with
  | .challenge t x => {s with count := s.count + 1, mark := fun a => if a = t then .target x y else s.mark a}
  | .collect i => {s with helpers := s.helpers + 1, mark := fun a => if a = i.1 then .used else s.mark a}

def reply (g : Model P T Y A L J) (s : Book T Y) (r : Call T Y A)
    (w : World P T Y A L) : Option Y :=
  if permits g s r then some (w.2 (position r)).1 else none

def advance (g : Model P T Y A L J) (s : Book T Y) (r : Call T Y A) (o : Option Y) :
    Book T Y := if permits g s r then o.elim s (record s r) else s

omit [DecidableEq Y] in
private theorem retained (s : Book T Y) (r : Call T Y A) (y : Y)
    (i : Cell T Y A) (h : i.1 ≠ (position r).1) :
    (record s r y).mark i.1 = s.mark i.1 := by
  cases r <;> simp [position] at h <;> simp [record, h]

theorem record_seen (s : Book T Y) (r : Call T Y A) (y : Y) :
    seen (record s r y) (position r) := by
  cases r <;> simp [seen, alt, record, position]

theorem record_old (g : Model P T Y A L J) (s : Book T Y) (r : Call T Y A)
    (y : Y) (ok : permits g s r = true) (i : Cell T Y A) (old : seen s i) :
    seen (record s r y) i := by
  by_cases e : i.1 = (position r).1
  · cases r with
    | challenge t x =>
      simp [permits] at ok
      exact (old.1 (e ▸ ok.2.2)).elim
    | collect j =>
      simp [position] at e
      simp [seen, alt, record, e]
  · unfold seen alt
    rw [retained s r y i e]
    exact old

omit [DecidableEq T] in
theorem reveal_same (g : Model P T Y A L J) (s : Book T Y) (w u : World P T Y A L)
    (h : Same g {s with after := true} w u) :
    Same g s w u ∧ w.1 = u.1 := by
  have hh : w.1 = u.1 ∧ ∀ i, view g s w i = view g s u i := h
  refine ⟨?_, hh.1⟩
  unfold Same
  split
  · exact hh
  · intro i hi
    have := hh.2 i
    simpa only [view, hi.2] using this

/-- On each fixed reply branch, identical new views suffice to identify
the old view and the branch indicator. Even zero-probability histories work. -/
theorem call_same (g : Model P T Y A L J) (s : Book T Y) (r : Call T Y A) (o : Option Y)
    (w u : World P T Y A L) (h : Same g (advance g s r o) w u) :
    Same g s w u ∧ (o = reply g s r w ↔ o = reply g s r u) := by
  cases ok : permits g s r with
  | false =>
    simp [advance, ok] at h
    exact ⟨h, by simp [reply, ok]⟩
  | true =>
    have early : s.after = false := by
      have hh := (Bool.and_eq_true _ _).mp ok
      simpa using ((Bool.and_eq_true _ _).mp hh.1).1
    cases o with
    | none =>
      simp [advance, ok] at h
      exact ⟨h, by simp [reply, ok]⟩
    | some y =>
      have phase : (record s r y).after = false := by cases r <;> exact early
      simp only [advance, ok, ↓reduceIte, Option.elim, Same, phase, Bool.false_eq_true] at h
      constructor
      · simp only [Same, early, Bool.false_eq_true, ↓reduceIte]
        exact fun i hi => h i (record_old g s r y ok i hi)
      · simp only [reply, ok, ↓reduceIte, h _ (record_seen s r y)]
end ShrincsDistance

/-! ## 12. Move -/

/-!
Between two direct queries the player may apply any world-independent joint
isometry into a finite family of branches, retaining the outcome as a
classical label. The conservation laws are for arbitrary vector pairs,
not for the particular executions being compared.
-/
set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind Lean.Grind.OrderedRing
attribute [local instance] Semiring.natCast

variable {P T Y A L J F : Type} [DecidableEq P] [DecidableEq T] [DecidableEq Y]

variable {O : Type} [CommRing F]

def dark : Ket P T Y A J F := fun _ _ _ => 0
structure Instrument (g : Model P T Y A L J) (F O : Type) [CommRing F] where
  outcomes : Universe O
  run : O → Ket P T Y A J F → Ket P T Y A J F
  zero : ∀ o, run o dark = dark
  energy : ∀ v, tot outcomes.points (fun o => norm g.basis (run o v)) = norm g.basis v
  isometry : ∀ u v, tot outcomes.points (fun o => dist g.basis (run o u) (run o v)) =
    dist g.basis u v

inductive Move (g : Model P T Y A L J) (F : Type) [CommRing F] : Type → Type 1 where
  | measure {D : Type} (m : Instrument g F D) : Move g F D
  | call (r : Call T Y A) : Move g F (Option Y)
  | reveal : Move g F P

variable {g : Model P T Y A L J}

def Move.labels : Move g F O → List O
  | .measure m => m.outcomes.points
  | .call _ => none :: g.basis.out.map some
  | .reveal => g.seeds.points

def Move.next (s : Book T Y) : Move g F O → O → Book T Y
  | .measure _, _ => s
  | .call r, o => advance g s r o
  | .reveal, _ => {s with after := true}

def Move.apply (s : Book T Y) (v : State P T Y A L J F) :
    Move g F O → O → State P T Y A L J F
  | .measure m, o => fun w => m.run o (v w)
  | .call r, o => fun w => if o = reply g s r w then v w else dark
  | .reveal, o => fun w => if o = w.1 then v w else dark

/-- Observation stability is propagated through the actual operation, including
the indicator of a classical outcome. We never divide by a branch probability. -/
theorem move_stable (s : Book T Y) (v : State P T Y A L J F) (hv : Stable g s v)
    (m : Move g F O) (o : O) : Stable g (m.next s o) (m.apply s v o) := by
  intro w u he
  cases m with
  | measure m => exact congrArg (m.run o) (hv w u he)
  | call r =>
    obtain ⟨prior,e⟩ := call_same g s r o w u he
    simp only [Move.apply, hv w u prior, e]
  | reveal =>
    obtain ⟨prior,e⟩ := reveal_same g s w u he
    simp only [Move.apply, hv w u prior, e]

omit [DecidableEq Y] [DecidableEq P] [DecidableEq T] in
theorem dark_zero (b : Basis (Address P T Y A) Y J) :
    norm b (dark : Ket P T Y A J F) = 0 := by
  unfold norm slice
  simp only [dark, show (0:F)^2 = 0 by grind, tot_zero]

omit [DecidableEq P] [DecidableEq T] in
private theorem reply_sum (g : Model P T Y A L J) (x : Option Y) (k : F) :
    tot (none :: g.basis.out.map some) (fun o => if o = x then k else 0) = k := by
  have hn : (none :: g.basis.out.map some).Nodup := by
    refine List.nodup_cons.mpr ⟨by simp, List.pairwise_map.mpr ?_⟩
    exact List.Pairwise.imp (by simp) g.basis.nodup
  have hc : ∀ y, y ∈ (none :: g.basis.out.map some) := by
    intro y
    cases y with
    | none => simp
    | some a => simp [g.basis.cover]
  exact tot_point _ hn hc x (fun _ => k)

omit [DecidableEq T] in
theorem move_mass (s : Book T Y) (v : State P T Y A L J F) (m : Move g F O) :
    tot m.labels (fun o => mass g (m.apply s v o)) = mass g v := by
  unfold mass
  rw [tot_swap]
  apply tot_congr; intro w
  cases m with
  | measure m => exact m.energy (v w)
  | call r =>
    simp only [Move.labels, Move.apply, apply_ite (norm g.basis), dark_zero]
    exact reply_sum g _ _
  | reveal =>
    simp only [Move.labels, Move.apply, apply_ite (norm g.basis), dark_zero]
    exact tot_point _ g.seeds.nodup g.seeds.cover w.1 (fun _ => norm g.basis (v w))

omit [DecidableEq T] in
theorem move_gap (s : Book T Y) (u v : State P T Y A L J F) (m : Move g F O) :
    tot m.labels (fun o => gap g (m.apply s u o) (m.apply s v o)) = gap g u v := by
  unfold gap
  rw [tot_swap]
  apply tot_congr; intro w
  have sel (p : Prop) [Decidable p] :
      dist g.basis (if p then u w else dark) (if p then v w else dark) =
      if p then dist g.basis (u w) (v w) else 0 := by
    split <;> simp only [dist_self]
  cases m with
  | measure m => exact m.isometry (u w) (v w)
  | call r =>
    simp only [Move.labels, Move.apply, sel]
    exact reply_sum g _ _
  | reveal =>
    simp only [Move.labels, Move.apply, sel]
    exact tot_point _ g.seeds.nodup g.seeds.cover w.1 (fun _ => dist g.basis (u w) (v w))
end ShrincsDistance

/-! ## 13. Measurement -/

/-!
Project onto the coordinates with a specified classical label. With
realified amplitudes, assign both parts of each complex coordinate the
same label for a computational-basis measurement. The more general real
coordinate statement below needs no identifications among labels.
-/
set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind

variable {P T Y A L J F O : Type} [CommRing F] [DecidableEq O]

def project (label : Address P T Y A → Y → J → O) (o : O)
    (v : Ket P T Y A J F) : Ket P T Y A J F :=
  fun a y j => if o = label a y j then v a y j else 0

theorem project_zero (label : Address P T Y A → Y → J → O) (o : O) :
    project label o (dark : Ket P T Y A J F) = dark := by
  funext a y j
  simp only [project, dark, ite_self]

theorem project_energy (b : Basis (Address P T Y A) Y J) (os : Universe O)
    (label : Address P T Y A → Y → J → O) (v : Ket P T Y A J F) :
    tot os.points (fun o => norm b (project label o v)) = norm b v := by
  unfold norm slice
  rw [tot_swap]; apply tot_congr; intro a
  rw [tot_swap]; apply tot_congr; intro y
  rw [tot_swap]; apply tot_congr; intro j
  rw [← tot_point os.points os.nodup os.cover (label a y j)
    (fun _ => (v a y j)^2)]
  apply tot_congr; intro o
  unfold project
  split <;> grind

theorem project_distance (b : Basis (Address P T Y A) Y J) (os : Universe O)
    (label : Address P T Y A → Y → J → O) (u v : Ket P T Y A J F) :
    tot os.points (fun o => dist b (project label o u) (project label o v)) =
      dist b u v := by
  let d : Ket P T Y A J F := fun a y j => u a y j - v a y j
  have eq (o : O) :
      dist b (project label o u) (project label o v) = norm b (project label o d) := by
    unfold dist
    apply congrArg (norm b)
    funext a y j
    unfold project d
    split <;> grind
  exact (tot_congr _ _ _ eq).trans (project_energy b os label d)

variable [DecidableEq Y]

/-- Every input coefficient is routed to precisely one outcome. -/
def measurement (g : Model P T Y A L J) (F : Type) [CommRing F] (os : Universe O)
    (label : Address P T Y A → Y → J → O) : Instrument g F O where
  outcomes := os
  run := project label
  zero := project_zero label
  energy := project_energy g.basis os label
  isometry := project_distance g.basis os label

/-- Measuring the XOR answer only, keeping the address and workspace. -/
def measureAnswer (g : Model P T Y A L J) (F : Type) [CommRing F] : Instrument g F Y :=
  measurement g F g.outputs (fun _ y _ => y)

end ShrincsDistance

/-! ## 14. Matrix -/

/-!
A finite matrix with orthonormal columns induces an instrument. Rows are
indexed jointly by the recorded outcome and the output coordinate. All
coefficients are realified, and all identities are over a commutative ring.
-/
set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind

variable {X B P T Y A L J F O : Type} [CommRing F]

def pairs (xs : List X) (ys : List B) : List (X × B) :=
  xs.flatMap fun x => ys.map (Prod.mk x)

private theorem tot_append' (xs ys : List X) (f : X → F) :
    tot (xs ++ ys) f = tot xs f + tot ys f := by
  induction xs with
  | nil => rw [List.nil_append, tot_nil]; grind
  | cons x xs ih => rw [List.cons_append, tot_cons, ih, tot_cons]; grind

private theorem tot_map' (xs : List X) (p : X → B) (f : B → F) :
    tot (xs.map p) f = tot xs (fun x => f (p x)) := by
  induction xs with
  | nil => rfl
  | cons x xs ih => rw [List.map_cons, tot_cons, ih, tot_cons]

private theorem tot_pairs (xs : List X) (ys : List B) (f : X × B → F) :
    tot (pairs xs ys) f = tot xs (fun x => tot ys (fun y => f (x,y))) := by
  unfold pairs
  induction xs with
  | nil => rfl
  | cons x xs ih => rw [List.flatMap_cons, tot_append', tot_map', ih, tot_cons]

private def Picks (F : Type) [CommRing F] [DecidableEq X] (xs : List X) : Prop :=
  ∀ i (f : X → F), tot xs (fun x => if x = i then f x else 0) = f i

private theorem pairs_pick [DecidableEq X] [DecidableEq B] (xs : List X) (ys : List B)
    (hx : Picks F xs) (hy : Picks F ys) : Picks F (pairs xs ys) := by
  rintro ⟨a,b⟩ f
  rw [tot_pairs]
  refine Eq.trans ?_ (hx a (fun x => f (x,b)))
  apply tot_congr; intro x
  by_cases h : x = a
  · subst x
    simp only [Prod.mk.injEq, true_and, ↓reduceIte]
    exact hy b (fun y => f (a,y))
  · simp [h, tot_zero]

private theorem expand_square (xs : List X) (f : X → F) :
    (tot xs f)^2 = tot xs (fun i => tot xs (fun j => f i * f j)) := by
  simp only [tot_mul]
  have h := tot_mul xs (tot xs f) f
  refine Eq.trans ?_ (Eq.trans h.symm ?_)
  · grind
  · apply tot_congr; intro i; grind

/-- The Gram matrix of columns is the identity. -/
def Orthonormal [DecidableEq X] (rows : List B) (m : B → X → F) : Prop :=
  ∀ i j, tot rows (fun r => m r i * m r j) = if j = i then 1 else 0

private theorem linear_energy [DecidableEq X] (xs : List X) (rows : List B)
    (m : B → X → F) (hx : Picks F xs) (h : Orthonormal rows m) (v : X → F) :
    tot rows (fun r => (tot xs (fun i => m r i * v i))^2) = tot xs (fun i => (v i)^2) := by
  calc
    _ = tot rows (fun r => tot xs (fun i => tot xs (fun j =>
        (v i * v j) * (m r i * m r j)))) := by
      apply tot_congr; intro r
      rw [expand_square]
      apply tot_congr; intro i
      apply tot_congr; intro j; grind
    _ = _ := by
      rw [tot_swap]
      apply tot_congr; intro i
      rw [tot_swap]
      refine Eq.trans ?_ (Eq.trans (hx i (fun j => v i * v j)) ?_)
      · apply tot_congr; intro j
        rw [tot_mul, h i j]
        split <;> grind
      · grind

abbrev Coord (P T Y A J : Type) := Address P T Y A × Y × J
abbrev Transition (P T Y A J O F : Type) := (O × Coord P T Y A J) → Coord P T Y A J → F

def coordinates (b : Basis B Y J) := pairs b.addr (pairs b.out b.work)

def matrixRun (b : Basis (Address P T Y A) Y J) (m : Transition P T Y A J O F)
    (o : O) (v : Ket P T Y A J F) : Ket P T Y A J F :=
  fun a y j => tot (coordinates b) (fun i => m (o,a,y,j) i * v i.1 i.2.1 i.2.2)

variable [DecidableEq P] [DecidableEq T] [DecidableEq Y] [DecidableEq A] [DecidableEq J]

theorem matrix_energy (g : Model P T Y A L J) (os : Universe O) (m : Transition P T Y A J O F)
    (h : Orthonormal (pairs os.points (coordinates g.basis)) m) (v : Ket P T Y A J F) :
    tot os.points (fun o => norm g.basis (matrixRun g.basis m o v)) = norm g.basis v := by
  have pick : Picks F (coordinates g.basis) := pairs_pick _ _
    (tot_point _ g.onceA g.addresses)
    (pairs_pick _ _ (tot_point _ g.basis.nodup g.basis.cover) (tot_point _ g.onceJ g.work))
  have he := linear_energy _ _ _ pick h (fun i => v i.1 i.2.1 i.2.2)
  unfold norm slice matrixRun
  simpa only [coordinates, tot_pairs] using he

def matrixInstrument (g : Model P T Y A L J) (os : Universe O) (m : Transition P T Y A J O F)
    (h : Orthonormal (pairs os.points (coordinates g.basis)) m) : Instrument g F O where
  outcomes := os
  run := matrixRun g.basis m
  zero := by
    intro o; funext a y j
    unfold matrixRun dark
    refine Eq.trans ?_ (tot_zero (coordinates g.basis))
    apply tot_congr; intro i; grind
  energy := matrix_energy g os m h
  isometry := by
    intro u v
    let d : Ket P T Y A J F := fun a y j => u a y j - v a y j
    refine Eq.trans ?_ (matrix_energy g os m h d)
    apply tot_congr; intro o
    unfold dist
    apply congrArg (norm g.basis)
    funext a y j
    unfold matrixRun d
    rw [← tot_sub]
    apply tot_congr; intro i; grind

end ShrincsDistance

/-! ## 15. Complex -/

/-!
For a matrix with entries encoded as pairs of scalars, realification
replaces each entry by its two-by-two matrix of multiplication. The two
column identities below are the real and imaginary components of M†M = I.
-/
set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind

variable {X B F : Type} [CommRing F]

/-- False selects the real component and true selects the imaginary one. -/
def realify (m : B → X → F × F) (r : B × Bool) (i : X × Bool) : F :=
  let z := m r.1 i.1
  match r.2, i.2 with
  | false, false => z.1
  | false, true => -z.2
  | true, false => z.2
  | true, true => z.1

def ComplexOrthonormal [DecidableEq X] (rows : List B) (m : B → X → F × F) : Prop :=
  ∀ i j,
    tot rows (fun r => (m r i).1 * (m r j).1 + (m r i).2 * (m r j).2) =
      (if j = i then 1 else 0) ∧
    tot rows (fun r => (m r i).1 * (m r j).2 - (m r i).2 * (m r j).1) = 0

private theorem tot_components (rows : List B) (f : B × Bool → F) :
    tot (pairs rows [false, true]) f = tot rows (fun r => f (r,false) + f (r,true)) := by
  induction rows with
  | nil => rfl
  | cons r rs ih =>
    change f (r,false) + (f (r,true) + tot (pairs rs [false,true]) f) =
      (f (r,false) + f (r,true)) + tot rs (fun x => f (x,false) + f (x,true))
    rw [ih]; grind

/-- Equal component indices give the real Gram equation. Opposite component
indices give the imaginary equation in one of the two column orders. -/
theorem realify_orthonormal [DecidableEq X] (rows : List B) (m : B → X → F × F)
    (h : ComplexOrthonormal rows m) :
    Orthonormal (pairs rows [false, true]) (realify m) := by
  rintro ⟨i,u⟩ ⟨j,v⟩
  rw [tot_components]
  cases u <;> cases v <;> simp [realify]
  · exact (h i j).1
  · refine Eq.trans ?_ (h j i).2
    apply tot_congr; intro r; grind
  · refine Eq.trans ?_ (h i j).2
    apply tot_congr; intro r; grind
  · refine Eq.trans ?_ (h i j).1
    apply tot_congr; intro r; grind

end ShrincsDistance

/-! ## 16. Query -/

/-!
Query stability on each classical branch and the resulting bound on the
reference mass where the two oracle answers can differ.
-/
set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind Lean.Grind.OrderedRing
attribute [local instance] Semiring.natCast

variable {P T Y A L J F : Type} [DecidableEq Y]

theorem query_stable [DecidableEq P] (g : Model P T Y A L J) (s : Book T Y)
    (v : State P T Y A L J F) (hv : Stable g s v) : Stable g s (askS g s v) := by
  intro w u hu
  have eq : refAns g s w = refAns g s u := by
    funext a
    cases hs : s.after with
    | false => simp [refAns, hs]
    | true =>
      simp only [Same, hs, ↓reduceIte] at hu
      simp only [refAns, hs, hu.1, hu.2]
  unfold askS
  rw [eq, hv w u hu]

variable [DecidableEq T] [DecidableEq A]

theorem stable_twist (g : Model P T Y A L J) (s : Book T Y)
    (v : State P T Y A L J F) (hv : Stable g s v) (ha : s.after = true)
    (i : Cell T Y A) (y z : Y) (hi : alt s i = some y) (w : World P T Y A L) :
    v (twist g.codec i y z w) = v w := by
  apply hv
  simp only [Same, ha, ↓reduceIte]
  refine ⟨rfl, ?_⟩
  intro j
  by_cases e : j = i
  · subst j
    simp only [view, hi, twist_same, mask_shift]
  · unfold view
    rw [twist_other _ _ _ _ _ _ e]

variable [DecidableEq P] [CommRing F] [LE F] [LT F] [LawfulOrderLT F]
    [IsLinearOrder F] [OrderedRing F]

/-- At a fixed address the exceptional labels lie in a single fiber.
The pre-disclosure fiber fixes the parameter. The post-disclosure fiber
fixes the match flag at an alternative address, ignoring the additional
constraint that the queried parameter be correct. -/
theorem address_bound (g : Model P T Y A L J) (s : Book T Y)
    (v : State P T Y A L J F) (hv : Stable g s v) (a : Address P T Y A) :
    (g.size : F) * tot g.all.points (fun w =>
      if realAns g w a = refAns g s w a then 0 else slice g.basis (v w) a)
    ≤ tot g.all.points (fun w => slice g.basis (v w) a) := by
  let f : World P T Y A L → F := fun w => slice g.basis (v w) a
  have hn : ∀ w, 0 ≤ f w := fun w => slice_nn g.basis (v w) a
  let d : World P T Y A L → F := fun w =>
    if realAns g w a = refAns g s w a then 0 else f w
  change (g.size : F) * tot g.all.points d ≤ tot g.all.points f
  cases hs : s.after with
  | false =>
    let e : World P T Y A L → F := fun w => if w.1 = a.1 then f w else 0
    have le : tot g.all.points d ≤ tot g.all.points e := by
      apply tot_mono; intro w
      have := hn w
      by_cases hw : w.1 = a.1
      · simp only [e, d, hw, ↓reduceIte]; split <;> grind
      · simp [e, d, realAns, refAns, hs, hw]
    have eq : (g.seeds.points.length : F) * tot g.all.points e = tot g.all.points f := by
      apply seed_balance g.all g.seeds a.1 f
      intro p w
      have h := hv (p, w.2) w (by simp [Same, hs])
      unfold f; rw [h]
    have nn : 0 ≤ tot g.all.points e := by
      apply tot_nonneg; intro w
      unfold e; split
      · exact hn w
      · exact le_refl _
    calc
      _ ≤ (g.size : F) * tot g.all.points e :=
        mul_le_mul_of_nonneg_left le natCast_nonneg
      _ ≤ (g.seeds.points.length : F) * tot g.all.points e :=
        mul_le_mul_of_nonneg_right (natCast_le_natCast_of_le _ _ g.large) nn
      _ = _ := eq
  | true =>
    cases hi : alt s a.2 with
    | none =>
      have hz : tot g.all.points d = 0 := by
        rw [← tot_zero g.all.points (F := F)]
        apply tot_congr; intro w
        simp [d, realAns, refAns, view, hs, hi]
      rw [hz, Semiring.mul_zero]
      exact tot_nonneg _ _ hn
    | some y =>
      let e : World P T Y A L → F := fun w => if (w.2 a.2).1 = y then f w else 0
      have le : tot g.all.points d ≤ tot g.all.points e := by
        apply tot_mono; intro w
        have := hn w
        by_cases hit : (w.2 a.2).1 = y
        · simp only [e, d, hit, ↓reduceIte]; split <;> grind
        · simp [e, d, realAns, refAns, view, hs, hi, mask, hit]
      have eq : (g.size : F) * tot g.all.points e = tot g.all.points f := by
        apply twist_balance g.codec g.all g.outputs a.2 y f
        intro z w
        unfold f
        rw [stable_twist g s v hv hs a.2 y z hi w]
      exact le_trans (mul_le_mul_of_nonneg_left le (natCast_nonneg (a := g.size)))
        (le_of_eq eq)

/-- The reference mass of addresses where the real and comparison replies
differ, summed over all sampled worlds and scaled by the output size. -/
theorem disagreement (g : Model P T Y A L J) (s : Book T Y)
    (v : State P T Y A L J F) (hv : Stable g s v) :
    (g.size : F) * tot g.all.points (fun w => tot g.basis.addr (fun a =>
      if realAns g w a = refAns g s w a then 0 else slice g.basis (v w) a))
    ≤ mass g v := by
  unfold mass norm
  rw [tot_swap, tot_swap g.all.points, ← tot_mul]
  apply tot_mono; intro a
  exact address_bound g s v hv a

/-- The two query operations are both applied to the reference prefix. -/
theorem local_bound (g : Model P T Y A L J) (s : Book T Y)
    (v : State P T Y A L J F) (hv : Stable g s v) :
    (g.size : F) * gap g (askR g v) (askS g s v) ≤ 4 * mass g v := by
  have e := tot_mono g.all.points _ _ (fun w =>
    dist_bound g.basis (realAns g w) (refAns g s w) (v w))
  rw [tot_mul] at e
  have h := mul_le_mul_of_nonneg_left e (natCast_nonneg (a := g.size))
  have := disagreement g s v hv
  unfold gap askR askS
  grind

end ShrincsDistance

/-! ## 17. Potential -/

set_option autoImplicit false

namespace ShrincsDistance

open Std Lean.Grind Lean.Grind.OrderedRing
attribute [local instance] Semiring.natCast

variable {F : Type} [CommRing F] [LE F] [LT F] [LawfulOrderLT F]
  [IsLinearOrder F] [OrderedRing F]

/-- At depth i > 0, clear the denominator i in the bound on final distance z.
At the root, require the bound only when the initial distance d vanishes. -/
def Safe (n q i : Nat) (m d z : F) : Prop :=
  if i = 0 then (d = 0 → (n:F)*z ≤ 4*(q:F)^2*m)
  else (i:F)*(n:F)*z ≤ (q:F)*(n:F)*d + 4*(i:F)*(q:F)*((q-i : Nat):F)*m

/-- A branch stopping early consumes no extra budget. -/
theorem safe_leaf (n q i : Nat) (m d : F) (hi : i ≤ q) (hm : 0 ≤ m) (hd : 0 ≤ d) :
    Safe n q i m d d := by
  have four : (0:F) ≤ 4 := by grind
  unfold Safe
  split
  · intro h
    rw [h, Semiring.mul_zero]
    exact mul_nonneg (mul_nonneg four sq_nonneg) hm
  · have hiq : (i:F) ≤ (q:F) := by
      have ex : (i:F) + ((q-i : Nat):F) = (q:F) := by
        rw [← Semiring.natCast_add, Nat.add_sub_of_le hi]
      have hqi : (0:F) ≤ ((q-i : Nat):F) := natCast_nonneg
      grind
    have hmain := mul_le_mul_of_nonneg_right
      (mul_le_mul_of_nonneg_right hiq (natCast_nonneg (a := n))) hd
    have hrest : (0:F) ≤ 4*(i:F)*(q:F)*((q-i : Nat):F)*m :=
      mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg four natCast_nonneg)
        natCast_nonneg) natCast_nonneg) hm
    grind

/-- Nonnegative initial distances make the root implication additive. -/
theorem safe_add (n q i : Nat) (m d z m' d' z' : F) (hd : 0 ≤ d) (hd' : 0 ≤ d')
    (h : Safe n q i m d z) (h' : Safe n q i m' d' z') :
    Safe n q i (m+m') (d+d') (z+z') := by
  by_cases hi : i = 0
  · simp only [Safe, hi, ↓reduceIte] at h h' ⊢
    intro hsum
    have a := h (by grind)
    have b := h' (by grind)
    grind
  · simp only [Safe, hi, ↓reduceIte] at h h' ⊢
    grind

/-- Charge one query. Multiplying by the positive factor i+1 clears the
next depth, and the remaining budget absorbs the local disturbance. -/
theorem safe_step (n q i : Nat) (m d e t z : F) (hi : i < q)
    (localBound : (n:F)*e ≤ 4*m)
    (step : (i:F)*t ≤ ((i:F)+1)*d + (i:F)*((i:F)+1)*e)
    (first : d = 0 → t ≤ e) (h : Safe n q (i+1) m t z) :
    Safe n q i m d z := by
  simp only [Safe, Nat.succ_ne_zero, ↓reduceIte, Semiring.natCast_succ] at h
  have rem : ((q-i : Nat):F) = ((q-(i+1) : Nat):F) + 1 := by
    rw [show q-i=q-(i+1)+1 by omega, Semiring.natCast_succ]
  have hn : (0:F) ≤ (n:F) := natCast_nonneg
  have hq : (0:F) ≤ (q:F) := natCast_nonneg
  unfold Safe
  split
  · next h0 =>
    subst i
    intro hd
    have ht := mul_le_mul_of_nonneg_left (first hd) hn
    have hm := mul_le_mul_of_nonneg_left (le_trans ht localBound) hq
    simp only [Semiring.natCast_zero, Nat.sub_zero] at h rem
    rw [rem] at hm h ⊢
    grind
  · have hi0 : (0:F) ≤ (i:F) := natCast_nonneg
    have hip : (0:F) < (i:F)+1 := by grind
    have ha := mul_le_mul_of_nonneg_left h hi0
    have hb := mul_le_mul_of_nonneg_left step (mul_nonneg hq hn)
    have hc := mul_le_mul_of_nonneg_left localBound
      (mul_nonneg (mul_nonneg hi0 (le_of_lt hip)) hq)
    rw [rem]
    apply Classical.byContradiction
    intro bad
    have hbad := mul_lt_mul_of_pos_left (not_le.mp bad) hip
    grind

end ShrincsDistance

/-! ## 18. Steps -/

/-! Lift the single-query estimate to the sum over worlds, and combine
independent child bounds at a branch. -/
set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind Lean.Grind.OrderedRing
attribute [local instance] Semiring.natCast

variable {P T Y A L J F : Type} [DecidableEq Y] [CommRing F]

theorem gap_self (g : Model P T Y A L J) (v : State P T Y A L J F) :
    gap g v v = 0 := by
  simp only [gap, dist_self, tot_zero]

variable [LE F] [LT F] [LawfulOrderLT F] [IsLinearOrder F] [OrderedRing F]

theorem mass_nn (g : Model P T Y A L J) (v : State P T Y A L J F) :
    0 ≤ mass g v :=
  tot_nonneg _ _ fun _ => norm_nn _ _

theorem gap_nn (g : Model P T Y A L J) (u v : State P T Y A L J F) :
    0 ≤ gap g u v :=
  tot_nonneg _ _ fun _ => dist_nn _ _ _

theorem safe_query [DecidableEq P] (g : Model P T Y A L J) (s : Book T Y)
    (u v : State P T Y A L J F) (q i : Nat) (z : F) (hi : i < q)
    (hl : (g.size : F) * gap g (askR g v) (askS g s v) ≤ 4 * mass g v)
    (h : Safe g.size q (i+1) (mass g (askS g s v)) (gap g (askR g u) (askS g s v)) z) :
    Safe g.size q i (mass g v) (gap g u v) z := by
  have preserve : mass g (askS g s v) = mass g v := by
    simp only [mass, askS, norm_ask]
  rw [preserve] at h
  refine safe_step _ _ _ _ _ _ _ _ hi hl ?_ ?_ h
  · unfold gap
    simp only [← tot_mul, ← tot_add]
    apply tot_mono; intro w
    have hw := weighted g.basis (askR g u w) (askR g v w) (askS g s v w) (i:F)
    unfold askR at hw
    rw [dist_ask] at hw
    exact hw
  · intro h0
    have hEq : u = v := by
      funext w
      exact dist_zero_eq g.basis g.addresses g.work (u w) (v w)
        (zero_sum g.all.points g.all.cover (fun x => dist g.basis (u x) (v x))
          (fun _ => dist_nn _ _ _) h0 w)
    rw [hEq]
    exact le_refl _

theorem safe_sum {O : Type} (os : List O) (n q i : Nat) (m d z : O → F)
    (hd : ∀ o, 0 ≤ d o) (h : ∀ o, Safe n q i (m o) (d o) (z o)) :
    Safe n q i (tot os m) (tot os d) (tot os z) := by
  induction os with
  | nil =>
    simp only [tot_nil, Safe, Semiring.mul_zero]
    split <;> grind
  | cons o os ih =>
    exact safe_add _ _ _ _ _ _ _ _ _ (hd o) (tot_nonneg os d hd) (h o) ih

end ShrincsDistance

/-! ## 19. Program -/

/-!
A finite tree with an upper bound on the number of direct calls along
any path. Query slots can be spent in either phase. Branches stop early
without consuming unused slots. A measurement takes a fixed joint isometry
on the private vector and returns a classical outcome. Subsequent choices
may use its value and all earlier classical replies.
-/
set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind Lean.Grind.OrderedRing
attribute [local instance] Semiring.natCast

variable {P T Y A L J F : Type} [DecidableEq P] [DecidableEq T] [DecidableEq Y]

variable [CommRing F] {g : Model P T Y A L J} {k : Nat}

inductive Program (g : Model P T Y A L J) (F : Type) [CommRing F] : Nat → Type 1 where
  | stop {n} (out : Option (T × Bool)) : Program g F n
  | direct {n} (rest : Program g F n) : Program g F (n + 1)
  | fork {n} {O : Type} (m : Move g F O) (next : O → Program g F n) : Program g F n

/-- A terminal observable on two world-indexed vectors in the same classical branch. -/
abbrev Observable (P T Y A L J F : Type) :=
  Book T Y → State P T Y A L J F → State P T Y A L J F → Option (T × Bool) → F

def run (f : Observable P T Y A L J F) :
    {n : Nat} → Program g F n → Book T Y → State P T Y A L J F → State P T Y A L J F → F
  | _, .stop o, s, u, v => f s u v o
  | _, .direct rest, s, u, v => run f rest s (askR g u) (askS g s v)
  | _, .fork m next, s, u, v => tot m.labels fun o =>
      run f (next o) (m.next s o) (m.apply s u o) (m.apply s v o)

/-- Every branch obtained by following the reference oracle, including
impossible branches with zero amplitude. The initial vector is constant
over the sampled parameter and the whole challenge row. -/
inductive Prefix (g : Model P T Y A L J) (F : Type) [CommRing F] :
    Book T Y → State P T Y A L J F → Prop where
  | init (x : Ket P T Y A J F) : Prefix g F start (fun _ => x)
  | direct {s v} (h : Prefix g F s v) : Prefix g F s (askS g s v)
  | branch {s v} {O : Type} (h : Prefix g F s v) (m : Move g F O) (o : O) :
      Prefix g F (m.next s o) (m.apply s v o)

theorem independent {s : Book T Y} {v : State P T Y A L J F} (h : Prefix g F s v) :
    Stable g s v := by
  induction h with
  | init => exact fun _ _ _ => rfl
  | direct _ ih => exact query_stable _ _ _ ih
  | branch _ m o ih => exact move_stable _ _ ih m o

def distance (p : Program g F k) (s : Book T Y) (u v : State P T Y A L J F) : F :=
  run (fun _ x y _ => gap g x y) p s u v

/-- Both runs conserve total mass. -/
theorem real_mass (p : Program g F k) (s : Book T Y) (u v : State P T Y A L J F) :
    run (fun _ x _ _ => mass g x) p s u v = mass g u := by
  induction p generalizing s u v with
  | stop o => rfl
  | direct p ih =>
    rw [run, ih]
    simp only [mass, askR, norm_ask]
  | fork m next ih =>
    rw [run]
    exact (tot_congr _ _ _ (fun o => ih o _ _ _)).trans (move_mass s u m)

theorem ref_mass (p : Program g F k) (s : Book T Y) (u v : State P T Y A L J F) :
    run (fun _ _ y _ => mass g y) p s u v = mass g v := by
  induction p generalizing s u v with
  | stop o => rfl
  | direct p ih =>
    rw [run, ih]
    simp only [mass, askS, norm_ask]
  | fork m next ih =>
    rw [run]
    exact (tot_congr _ _ _ (fun o => ih o _ _ _)).trans (move_mass s v m)
end ShrincsDistance

/-! ## 20. Results -/

/-!
Main distance bound, uniformly in the size of the tree and in
the two classical budgets. All probabilities use one common denominator,
the initial mass. The proof does not divide by a branch probability.
-/
set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind Lean.Grind.OrderedRing
attribute [local instance] Semiring.natCast

variable {P T Y A L J F : Type} [DecidableEq P] [DecidableEq T] [DecidableEq Y] [DecidableEq A]

variable [CommRing F] [LE F] [LT F] [LawfulOrderLT F] [IsLinearOrder F] [OrderedRing F]
variable {g : Model P T Y A L J} {k q : Nat}

/-- The single-slot inequality on any reachable reference branch. -/
theorem prefix_bound {s : Book T Y} {v : State P T Y A L J F} (h : Prefix g F s v) :
    (g.size : F) * gap g (askR g v) (askS g s v) ≤ 4 * mass g v :=
  local_bound g s v (independent h)

/-- The invariant is additive across classical branches, even if they make
different numbers of calls before and after the reveal. -/
theorem tree_safe (p : Program g F k) (s : Book T Y) (u v : State P T Y A L J F)
    (q i : Nat) (budget : i + k ≤ q) (hv : Prefix g F s v) :
    Safe g.size q i (mass g v) (gap g u v) (distance p s u v) := by
  unfold distance
  induction p generalizing s u v i with
  | stop o =>
    rw [run]
    exact safe_leaf _ _ _ _ _ (by omega) (mass_nn _ _) (gap_nn _ _ _)
  | direct p ih =>
    rw [run]
    exact safe_query g s u v q i _ (by omega) (prefix_bound hv)
      (ih s _ _ (i+1) (by omega) (.direct hv))
  | fork m next ih =>
    rw [run]
    have h := safe_sum m.labels g.size q i
      (fun o => mass g (m.apply s v o))
      (fun o => gap g (m.apply s u o) (m.apply s v o))
      (fun o => run (fun _ x y _ => gap g x y) (next o) (m.next s o)
        (m.apply s u o) (m.apply s v o))
      (fun _ => gap_nn _ _ _) (fun o => ih o _ _ _ i budget (.branch hv m o))
    rw [move_mass, move_gap] at h
    exact h

/-- N times the final squared distance is at most 4q² times the initial mass. -/
theorem distance_bound (p : Program g F q) (x : Ket P T Y A J F) :
    (g.size : F) * distance p start (fun _ => x) (fun _ => x) ≤
      4 * (q:F)^2 * mass g (fun _ => x) := by
  have h := tree_safe p start (fun _ => x) (fun _ => x) q 0 (by omega) (.init x)
  exact h (gap_self _ _)
end ShrincsDistance

/-! ## 21. Slots -/

/-!
Slot i means the (i+1)-st direct query on each path. The path can stop
without reaching it, or reach it on either side of disclosure. Outcomes
are recorded in orthogonal branches, so their unnormalised weights add.
-/

set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind Lean.Grind.OrderedRing
attribute [local instance] Semiring.natCast

variable {P T Y A L J F : Type} [DecidableEq P] [DecidableEq T] [DecidableEq Y]
    [CommRing F] {g : Model P T Y A L J} {q : Nat}

abbrev AtQuery (P T Y A L J F : Type) := Book T Y → State P T Y A L J F → F

/-- Apply f just before the requested query, using only the reference run. -/
def slot (f : AtQuery P T Y A L J F) :
    Nat → {n : Nat} → Program g F n → Book T Y → State P T Y A L J F → F
  | _, _, .stop _, _, _ => 0
  | 0, _, .direct _, s, v => f s v
  | i+1, _, .direct rest, s, v => slot f i rest s (askS g s v)
  | i, _, .fork m next, s, v => tot m.labels fun o =>
      slot f i (next o) (m.next s o) (m.apply s v o)

def phaseMass (g : Model P T Y A L J) (after : Bool) : AtQuery P T Y A L J F :=
  fun s v => if s.after = after then mass g v else 0

def activeMass (g : Model P T Y A L J) : AtQuery P T Y A L J F :=
  fun _ v => mass g v

def disagreementMass (g : Model P T Y A L J) : AtQuery P T Y A L J F :=
  fun s v => tot g.all.points fun w => tot g.basis.addr fun a =>
    if realAns g w a = refAns g s w a then 0 else slice g.basis (v w) a

def disturbance (g : Model P T Y A L J) : AtQuery P T Y A L J F :=
  fun s v => gap g (askR g v) (askS g s v)

/-- There is no cost for branches that halt before their i-th slot. -/
theorem slot_past (i : Nat) (p : Program g F q) (s : Book T Y) (v : State P T Y A L J F)
    (f : AtQuery P T Y A L J F) (h : q ≤ i) : slot f i p s v = 0 := by
  induction p generalizing i s v with
  | stop => rfl
  | direct p ih =>
    cases i with
    | zero => omega
    | succ i => rw [slot]; exact ih _ _ _ (by omega)
  | fork m next ih =>
    rw [slot, ← tot_zero m.labels (F := F)]
    apply tot_congr; intro o
    exact ih o i _ _ h

theorem slot_split (i : Nat) (p : Program g F q) (s : Book T Y) (v : State P T Y A L J F) :
    slot (activeMass g) i p s v =
      slot (phaseMass g false) i p s v + slot (phaseMass g true) i p s v := by
  induction p generalizing i s v with
  | stop => simp only [slot, Semiring.add_zero]
  | direct p ih =>
    cases i with
    | zero =>
      simp only [slot, activeMass, phaseMass]
      cases s.after <;> simp <;> grind
    | succ i => rw [slot, slot, slot]; exact ih _ _ _
  | fork m next ih =>
    rw [slot, slot, slot, ← tot_add]
    apply tot_congr; intro o
    exact ih o i _ _

variable [LE F] [LT F] [LawfulOrderLT F] [IsLinearOrder F] [OrderedRing F]

/-- A scaled local inequality on all reachable prefixes applies to the whole
i-th slot. No sign assumption on the observables is necessary. -/
theorem slot_dominate (i : Nat) (p : Program g F q) (s : Book T Y) (v : State P T Y A L J F)
    (f h : AtQuery P T Y A L J F) (a b : F)
    (step : ∀ s v, Prefix g F s v → a * f s v ≤ b * h s v) (hv : Prefix g F s v) :
    a * slot f i p s v ≤ b * slot h i p s v := by
  induction p generalizing i s v with
  | stop => simp only [slot, Semiring.mul_zero]; exact le_refl _
  | direct p ih =>
    cases i with
    | zero => exact step _ _ hv
    | succ i => rw [slot, slot]; exact ih _ _ _ (.direct hv)
  | fork m next ih =>
    rw [slot, slot, ← tot_mul, ← tot_mul m.labels b]
    apply tot_mono; intro o
    exact ih o i _ _ (.branch hv m o)

theorem slot_mass (i : Nat) (p : Program g F q) (s : Book T Y) (v : State P T Y A L J F) :
    slot (activeMass g) i p s v ≤ mass g v := by
  induction p generalizing i s v with
  | stop => exact mass_nn _ _
  | direct p ih =>
    cases i with
    | zero => exact le_refl _
    | succ i =>
      rw [slot]
      have h := ih i s (askS g s v)
      simpa only [mass, askS, norm_ask] using h
  | fork m next ih =>
    rw [slot, ← move_mass s v m]
    apply tot_mono; intro o
    exact ih o i _ _

/-- Initial mass covers the sum of pre- and post-disclosure active weights. -/
theorem slot_active (i : Nat) (p : Program g F q) (x : Ket P T Y A J F) :
    slot (phaseMass g false) i p start (fun _ => x) +
      slot (phaseMass g true) i p start (fun _ => x) ≤ mass g (fun _ => x) := by
  rw [← slot_split]
  exact slot_mass _ _ _ _

variable [DecidableEq A]

theorem slot_disagreement (i : Nat) (p : Program g F q) (x : Ket P T Y A J F) :
    (g.size : F) * slot (disagreementMass g) i p start (fun _ => x) ≤
      slot (phaseMass g false) i p start (fun _ => x) +
      slot (phaseMass g true) i p start (fun _ => x) := by
  rw [← slot_split, ← Semiring.one_mul (slot (activeMass g) i p start (fun _ => x))]
  apply slot_dominate _ _ _ _ _ _ _ _ _ (.init x)
  intro s v hv
  rw [Semiring.one_mul]
  exact disagreement g s v (independent hv)

theorem slot_disturbance (i : Nat) (p : Program g F q) (x : Ket P T Y A J F) :
    (g.size : F) * slot (disturbance g) i p start (fun _ => x) ≤
      4 * (slot (phaseMass g false) i p start (fun _ => x) +
        slot (phaseMass g true) i p start (fun _ => x)) := by
  rw [← slot_split]
  exact slot_dominate _ _ _ _ _ _ _ _ (fun _ _ h => prefix_bound h) (.init x)

end ShrincsDistance

/-! ## 22. Average -/

/-!
Sample every background function once, independently of the parameter,
raw row and replacement labels. Keep the strategy fixed. All background functions and worlds have the same weight.
-/
set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind Lean.Grind.OrderedRing
attribute [local instance] Semiring.natCast

variable {P T Y A L J F : Type} [DecidableEq P] [DecidableEq T] [DecidableEq Y] [DecidableEq A]

abbrev Table (P T Y A : Type) := Address P T Y A → Y

def Model.setTable (g : Model P T Y A L J) (r : Table P T Y A) : Model P T Y A L J :=
  { g with bg := r }

noncomputable def Model.tables (g : Model P T Y A L J) : Universe (Table P T Y A) :=
  Universe.maps ⟨g.basis.addr, g.onceA, g.addresses⟩ g.outputs

variable {g : Model P T Y A L J} {q : Nat}
section Change
variable [CommRing F] {O : Type}

/-- Retag the operation, without changing its matrix elements or choices. -/
def Move.setTable (r : Table P T Y A) : Move g F O → Move (g.setTable r) F O
  | .measure m => .measure ⟨m.outcomes, m.run, m.zero, m.energy, m.isometry⟩
  | .call c => .call c
  | .reveal => .reveal

def Program.setTable (r : Table P T Y A) :
    {n : Nat} → Program g F n → Program (g.setTable r) F n
  | _, .stop o => .stop o
  | _, .direct rest => .direct (rest.setTable r)
  | _, .fork m next => .fork (m.setTable r) (fun o => (next o).setTable r)

omit [DecidableEq P] [DecidableEq T] [DecidableEq A] in
theorem initial_mass (g : Model P T Y A L J) (x : Ket P T Y A J F) :
    mass g (fun _ => x) = (g.all.points.length:F) * norm g.basis x :=
  tot_const _ _

noncomputable def sumDistance (p : Program g F q) (x : Ket P T Y A J F) : F :=
  tot g.tables.points (fun r => distance (p.setTable r) start (fun _ => x) (fun _ => x))

noncomputable def samples (g : Model P T Y A L J) (F : Type) [CommRing F] : F :=
  (g.tables.points.length:F) * (g.all.points.length:F)
end Change

section Aggregate
variable [CommRing F] [LE F] [LT F] [LawfulOrderLT F] [IsLinearOrder F] [OrderedRing F]

theorem sum_distance_bound (p : Program g F q) (x : Ket P T Y A J F)
    (hx : norm g.basis x = 1) :
    (g.size:F) * sumDistance p x ≤ 4 * (q:F)^2 * samples g F := by
  have h := tot_mono g.tables.points _ _ (fun r => distance_bound (p.setTable r) x)
  simp only [initial_mass, Model.size, Model.setTable, hx, Semiring.mul_one, tot_mul, tot_const] at h
  exact h
end Aggregate
end ShrincsDistance

/-! ## 23. Coupling -/

/-!
The coupled real experiment draws a full background table and an independent
row. Exchange the row at the hidden parameter with this independent draw.
The operation fixes the parameter and all replacement labels, and is its own
inverse. Thus the real oracle and parameter have the ordinary product law.
-/
set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind

variable {P T Y A L J F : Type}

/-- Any complete product enumeration may be summed one coordinate at a time. -/
theorem tot_product {X B : Type} [CommRing F] (u : Universe X) (v : Universe B)
    (z : Universe (X × B)) (f : X × B → F) :
    tot z.points f = tot u.points (fun x => tot v.points (fun b => f (x,b))) := by
  classical
  symm
  calc
    _ = tot u.points (fun x => tot v.points (fun b =>
          tot z.points (fun p => if p = (x,b) then f p else 0))) := by
      apply tot_congr; intro x
      apply tot_congr; intro b
      exact (tot_point z.points z.nodup z.cover (x,b) f).symm
    _ = tot z.points (fun p => tot u.points (fun x => tot v.points
          (fun b => if p = (x,b) then f p else 0))) := by
      rw [tot_swap z.points]
      apply tot_congr; intro x
      rw [tot_swap]
    _ = tot z.points f := by
      apply tot_congr; rintro ⟨a,c⟩
      refine Eq.trans ?_ (tot_point u.points u.nodup u.cover a (fun _ => f (a,c)))
      apply tot_congr; intro x
      by_cases h : x = a
      · subst x
        simp only [Prod.mk.injEq, true_and, ↓reduceIte, eq_comm (a := c)]
        exact tot_point v.points v.nodup v.cover c (fun _ => f (a,c))
      · simp [Ne.symm h, h, tot_zero]

variable [DecidableEq P]

def swapRow (s : Table P T Y A × World P T Y A L) : Table P T Y A × World P T Y A L :=
  ((fun a => if s.2.1 = a.1 then (s.2.2 a.2).1 else s.1 a),
    s.2.1, fun i => (s.1 (s.2.1,i), (s.2.2 i).2))

theorem swapRow_twice (s : Table P T Y A × World P T Y A L) : swapRow (swapRow s) = s := by
  refine Prod.ext ?_ (Prod.ext rfl ?_)
  · funext a
    obtain ⟨r,p,w⟩ := s
    obtain ⟨q,i⟩ := a
    by_cases h : p = q
    · subst q; simp [swapRow]
    · simp [swapRow,h]
  · funext i; simp [swapRow]

theorem swapRow_bijective :
    Function.Injective (swapRow (P:=P) (T:=T) (Y:=Y) (A:=A) (L:=L)) ∧
    Function.Surjective (swapRow (P:=P) (T:=T) (Y:=Y) (A:=A) (L:=L)) := by
  constructor
  · intro a b h
    simpa only [swapRow_twice] using congrArg swapRow h
  · exact fun a => ⟨swapRow a, swapRow_twice a⟩

variable [DecidableEq Y]

theorem realAns_swapRow (g : Model P T Y A L J) (r : Table P T Y A) (w : World P T Y A L) :
    realAns (g.setTable r) w = (swapRow (r,w)).1 := rfl

theorem real_law [CommRing F] (g : Model P T Y A L J) (f : P → Table P T Y A → F) :
    tot g.tables.points (fun r => tot g.all.points (fun w => f w.1 (realAns (g.setTable r) w))) =
    tot g.tables.points (fun r => tot g.all.points (fun w => f w.1 r)) := by
  let z := g.tables.pair g.all
  have h := tot_equiv z.points z.nodup z.cover swapRow swapRow_twice (fun s => f s.2.1 s.1)
  rw [tot_product g.tables g.all z, tot_product g.tables g.all z] at h
  exact h

end ShrincsDistance

/-! ## 24. Normalized -/

/-! Normalize by the number of samples in the entire game. -/
set_option autoImplicit false
namespace ShrincsDistance
open Std Lean.Grind Lean.Grind.OrderedRing
attribute [local instance] Semiring.natCast

variable {P T Y A L J F : Type} [DecidableEq P] [DecidableEq T] [DecidableEq Y] [DecidableEq A]

variable [Field F] [LE F] [LT F] [LawfulOrderLT F] [IsLinearOrder F] [OrderedRing F]
variable {g : Model P T Y A L J} {q : Nat}

omit [DecidableEq P] [DecidableEq T] [DecidableEq A] in
theorem samples_pos (g : Model P T Y A L J) (hn : 0 < g.size) :
    0 < samples g F := by
  have hp := Nat.lt_of_lt_of_le hn g.large
  let y := g.basis.out[0]'hn
  let p := g.seeds.points[0]'hp
  let w : World P T Y A L := (p, fun _ => (y, g.codec.encode y y))
  have a := List.length_pos_of_mem (g.tables.cover g.bg)
  have b := List.length_pos_of_mem (g.all.cover w)
  have r := natCast_lt_natCast_of_lt (R := F) _ _ a
  have s := natCast_lt_natCast_of_lt (R := F) _ _ b
  rw [Semiring.natCast_zero] at r s
  exact mul_pos r s

noncomputable def squaredDistance (p : Program g F q) (x : Ket P T Y A J F) : F :=
  sumDistance p x / samples g F

/-- The requested bound, with independent uniform background, seed and row.
The initial vector is constant over the samples. No conditioning on
positive-probability histories is needed, including when q is zero. -/
theorem finite_distance (p : Program g F q) (x : Ket P T Y A J F)
    (hn : 64 ≤ g.size) (hx : norm g.basis x = 1) :
    (g.size:F) * squaredDistance p x ≤ 4 * (q:F)^2 := by
  have hd := samples_pos (F := F) g (by omega)
  have he := Field.mul_inv_cancel (a := samples g F) (by grind)
  have h := sum_distance_bound p x hx
  by_cases e : (g.size:F) * squaredDistance p x ≤ 4 * (q:F)^2
  · exact e
  · have hh := mul_lt_mul_of_pos_left
      (show 4 * (q:F)^2 < (g.size:F) * squaredDistance p x by grind) hd
    have eq : samples g F * ((g.size:F) * squaredDistance p x) =
        (g.size:F) * sumDistance p x := by
      rw [squaredDistance, Field.div_eq_mul_inv]
      calc
        _ = (samples g F * (samples g F)⁻¹) * ((g.size:F) * sumDistance p x) := by grind
        _ = _ := by rw [he, Semiring.one_mul]
    rw [eq] at hh
    grind

abbrev Word128 := BitVec 128
/-! Concrete type choices for the ideal collection in R1, pages 6–11.
The 176-bit address is split into prefix, type and payload. The disjoint
sum keeps the message spaces of the five auxiliary members separate. -/
namespace R1
abbrev Tweak := BitVec 72 × BitVec 8 × BitVec 96
abbrev Aux := BitVec 256 ⊕ BitVec 1280 ⊕ BitVec 4480 ⊕ BitVec 4096 ⊕ BitVec 272

noncomputable def tweaks : Universe Tweak :=
  (Universe.bits 72).pair ((Universe.bits 8).pair (Universe.bits 96))

noncomputable def members : Universe Aux :=
  (Universe.bits 256).sum ((Universe.bits 1280).sum ((Universe.bits 4480).sum
    ((Universe.bits 4096).sum (Universe.bits 272))))

def legal (i : Cell Tweak Word128 Aux) : Bool :=
  match i.2 with
  | .inr (.inr (.inr (.inr (.inr _)))) => decide (i.1.2.1 = 22 ∧ i.1.2.2 = 0)
  | _ => true

example : legal ((0,22,0), .inr (.inr (.inr (.inr (.inr 0))))) = true := by decide
example : legal ((0,22,1), .inr (.inr (.inr (.inr (.inr 0))))) = false := by decide
example : legal ((0,21,0), .inr (.inr (.inr (.inr (.inr 0))))) = false := by decide
example (t : Tweak) (x : Word128) : legal (t,.inl x) = true := rfl

noncomputable def game [DecidableEq J] (js : Universe J) (p helpers : Nat) :=
  ideal128 tweaks members js legal p helpers (fun _ => 0)

omit [DecidableEq P] [DecidableEq T] [DecidableEq Y] in
theorem finite_collection [DecidableEq J] (js : Universe J) (p helpers : Nat)
    (a : Program (game js p helpers) F q) (x : Ket Word128 Tweak Word128 Aux J F)
    (hx : norm (game js p helpers).basis x = 1) :
    (↑(2^128:Nat) : F) * squaredDistance a x ≤ 4 * (q:F)^2 := by
  have e : (game js p helpers).size = 2^128 :=
    ideal128_size tweaks members js legal p helpers (fun _ => 0)
  have hn : 64 ≤ (game js p helpers).size := by rw [e]; decide
  have h := finite_distance a x hn hx
  rw [e] at h
  exact h
end R1
end ShrincsDistance

#check ShrincsDistance.finite_distance
#check ShrincsDistance.R1.finite_collection
#print axioms ShrincsDistance.independent
#print axioms ShrincsDistance.matrixInstrument
#print axioms ShrincsDistance.realify_orthonormal
#print axioms ShrincsDistance.real_law
#print axioms ShrincsDistance.real_mass
#print axioms ShrincsDistance.ref_mass
#print axioms ShrincsDistance.prefix_bound
#print axioms ShrincsDistance.slot_active
#print axioms ShrincsDistance.slot_disagreement
#print axioms ShrincsDistance.slot_disturbance
#print axioms ShrincsDistance.slot_past
#print axioms ShrincsDistance.distance_bound
#print axioms ShrincsDistance.finite_distance
#print axioms ShrincsDistance.R1.finite_collection
