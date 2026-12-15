-- SPDX-License-Identifier: MIT
-- Finite circuits with private registers. Only Lean's standard library is used.
import Std
set_option autoImplicit false

namespace StageMax

/-- A finite, nonempty alphabet with no multiplicities in its enumeration. -/
structure Alphabet (I : Type) where
  all : List I
  distinct : all.Nodup
  mem : ∀ i, i ∈ all
  first : I

/-- Only the following arithmetic of the probability weights is used.
    In the Hilbert space interpretation R is the reals and C the complex numbers. -/
class Weight (R : Type) extends Zero R, OfNat R 1, Add R, Mul R where
  zero_add : ∀ a : R, 0 + a = a
  add_comm : ∀ a b : R, a + b = b + a
  add_assoc : ∀ a b c : R, a + b + c = a + (b + c)
  zero_mul : ∀ a : R, 0 * a = 0
  mul_zero : ∀ a : R, a * 0 = 0
  one_mul : ∀ a : R, 1 * a = a
  add_mul : ∀ a b c : R, (a+b)*c = a*c+b*c

section Sums
variable {I J R : Type} [Weight R]

def total (l : List I) (f : I → R) : R := l.foldr (fun i a => f i + a) 0

@[simp] theorem total_nil (f : I → R) : total [] f = 0 := rfl
@[simp] theorem total_cons (i : I) (l : List I) (f : I → R) :
    total (i::l) f = f i + total l f := rfl

theorem add_shuffle (a b c d : R) : a+b+(c+d) = a+c+(b+d) := by
  rw [Weight.add_assoc, Weight.add_assoc, ← Weight.add_assoc b c d,
      Weight.add_comm b c, Weight.add_assoc]

@[simp] theorem total_zero (l : List I) :
    total l (fun _ => (0:R)) = 0 := by
  induction l with
  | nil => rfl
  | cons i l ih => rw [total_cons, ih, Weight.zero_add]

theorem total_plus (l : List I) (f g : I → R) :
    total l (fun i => f i + g i) = total l f + total l g := by
  induction l with
  | nil => exact (Weight.zero_add _).symm
  | cons i l ih => rw [total_cons, ih, total_cons, total_cons, add_shuffle]

theorem total_exchange (l : List I) (s : List J) (f : I → J → R) :
    total l (fun i => total s (f i)) = total s (fun j => total l (fun i => f i j)) := by
  induction l with
  | nil => simp
  | cons i l ih =>
    simp only [total_cons]
    rw [ih, total_plus]

theorem total_perm {l l' : List I} (h : l.Perm l') (f : I → R) :
    total l f = total l' f := by
  induction h with
  | nil => rfl
  | cons x _ ih => rw [total_cons, total_cons, ih]
  | swap x y l =>
    simp only [total_cons]
    rw [← Weight.add_assoc, Weight.add_comm (f y) (f x), Weight.add_assoc]
  | trans _ _ h k => exact h.trans k

end Sums

/-- Vector operations and squared norm. Frames below consist only of finite
    products of scalar coordinates. -/
structure Frame (C R V : Type) where
  nil : V
  add : V → V → V
  scale : C → V → V
  norm2 : V → R

/-- A unitary is a bijective linear map preserving the squared norm.
    The inverse is data, including on the unused workspace. -/
structure U {C R V : Type} (F : Frame C R V) where
  go : V → V
  back : V → V
  left : ∀ v, back (go v) = v
  right : ∀ v, go (back v) = v
  zero : go F.nil = F.nil
  add : ∀ v w, go (F.add v w) = F.add (go v) (go w)
  scale : ∀ c v, go (F.scale c v) = F.scale c (go v)
  norm2 : ∀ v, F.norm2 (go v) = F.norm2 v

section Gates
variable {C R I V : Type} {F : Frame C R V}

def identityGate (A : Frame C R V) : U A :=
  ⟨id,id,fun _ => rfl,fun _ => rfl,rfl,fun _ _ => rfl,fun _ _ => rfl,fun _ => rfl⟩

def U.before (g k : U F) : U F where
  go v := k.go (g.go v)
  back v := g.back (k.back v)
  left v := by simp only [k.left, g.left]
  right v := by simp only [g.right, k.right]
  zero := by simp only [g.zero, k.zero]
  add v w := by simp only [g.add, k.add]
  scale c v := by simp only [g.scale, k.scale]
  norm2 v := by simp only [k.norm2, g.norm2]

def lanes (S : (I → R) → R) (A : Frame C R V) : Frame C R (I → V) where
  nil _ := A.nil
  add v w i := A.add (v i) (w i)
  scale c v i := A.scale c (v i)
  norm2 v := S fun i => A.norm2 (v i)

def onLanes (S : (I → R) → R) (g : I → U F) : U (lanes S F) where
  go v i := (g i).go (v i)
  back v i := (g i).back (v i)
  left v := funext fun i => (g i).left (v i)
  right v := funext fun i => (g i).right (v i)
  zero := funext fun i => (g i).zero
  add v w := funext fun i => (g i).add (v i) (w i)
  scale c v := funext fun i => (g i).scale c (v i)
  norm2 v := congrArg S (funext fun i => (g i).norm2 (v i))

end Gates

/-- The scratch register is prepared in a fixed unit vector whose entries
    all equal chi. Thus a basis permutation fixes it. -/
structure Register (B C R : Type) [Zero C] [Add C] [Mul C] [Weight R] where
  basis : Alphabet B
  sq : C → R
  sq0 : sq 0 = 0
  sqmul : ∀ a b, sq (a*b) = sq a * sq b
  chi : C
  chi0 : chi * 0 = 0
  normalized : total basis.all (fun _ => sq chi) = 1

def Tape : Nat → Type
  | 0 => Unit
  | n+1 => Bool × Tape n

def blank : (n : Nat) → Tape n
  | 0 => ()
  | n+1 => (false, blank n)

def tapeSum {R : Type} [Weight R] : (n : Nat) → (Tape n → R) → R
  | 0, f => f ()
  | n+1, f => tapeSum n (fun t => f (false,t)) + tapeSum n (fun t => f (true,t))

abbrev Cell (B C : Type) := B → B → C
abbrev Buffer (B C : Type) (n : Nat) := Tape n → Cell B C

section Coordinates
variable {B C R : Type} [Zero C] [Add C] [Mul C] [Weight R] (p : Register B C R)

def Register.wire : Frame C R (B → C) :=
  lanes (total p.basis.all) ⟨0,(· + ·),(· * ·),p.sq⟩

def Register.cell : Frame C R (Cell B C) := lanes (total p.basis.all) p.wire

def Register.space (n : Nat) : Frame C R (Buffer B C n) := lanes (tapeSum n) p.cell

def liftGate (n : Nat) (g : U p.wire) : U (p.space n) :=
  onLanes (tapeSum n) (fun _ => onLanes (total p.basis.all) (fun _ => g))

def swapCell : U p.cell where
  go v s b := v b s
  back v s b := v b s
  left _ := rfl
  right _ := rfl
  zero := rfl
  add _ _ := rfl
  scale _ _ := rfl
  norm2 v := total_exchange p.basis.all p.basis.all (fun i j => p.sq (v j i))

def swapWires (n : Nat) : U (p.space n) :=
  onLanes (tapeSum n) fun _ => swapCell p

end Coordinates

section Control
variable {B C R : Type} [Zero C] [Add C] [Mul C] [Weight R] (p : Register B C R)
variable {n : Nat}

def side (b : Bool) (v : Buffer B C (n+1)) : Buffer B C n := fun t => v (b,t)

theorem add_congr {a b c d : R} (h : a = c) (k : b = d) : a + b = c + d := by rw [h, k]

def parallel (g : Bool → U (p.space n)) : U (p.space (n+1)) where
  go v i := (g i.1).go (side i.1 v) i.2
  back v i := (g i.1).back (side i.1 v) i.2
  left v := funext fun i => congrFun ((g i.1).left (side i.1 v)) i.2
  right v := funext fun i => congrFun ((g i.1).right (side i.1 v)) i.2
  zero := funext fun i => congrFun (g i.1).zero i.2
  add v w := funext fun i => congrFun ((g i.1).add (side i.1 v) (side i.1 w)) i.2
  scale c v := funext fun i => congrFun ((g i.1).scale c (side i.1 v)) i.2
  norm2 v := add_congr ((g false).norm2 (side false v)) ((g true).norm2 (side true v))

theorem sumPair {I : Type} (l : List I) (f g h k : I → R)
    (he : ∀ i, f i + g i = h i + k i) :
    total l f + total l g = total l h + total l k := by
  rw [← total_plus, ← total_plus, funext he]

theorem tapePair (n : Nat) (f g h k : Tape n → R)
    (he : ∀ i, f i + g i = h i + k i) :
    tapeSum n f + tapeSum n g = tapeSum n h + tapeSum n k := by
  induction n with
  | zero => exact he ()
  | succ n ih =>
    simp only [tapeSum]
    rw [add_shuffle, ih _ _ (fun t => h (false,t)) (fun t => k (false,t)) (fun t => he (false,t)),
        ih _ _ (fun t => h (true,t)) (fun t => k (true,t)) (fun t => he (true,t)), add_shuffle]

/-- A fresh private bit is toggled by the basis predicate. No observation occurs. -/
def toggle (test : B → Bool) (n : Nat) (v : Buffer B C (n+1)) : Buffer B C (n+1) :=
  fun i s x => v ((if test x then !i.1 else i.1), i.2) s x

omit [Zero C] [Add C] [Mul C] in
theorem toggle_twice (test : B → Bool) (n : Nat) (v : Buffer B C (n+1)) :
    toggle test n (toggle test n v) = v := by
  funext i s x
  cases i with
  | mk a t => cases a <;> cases hx : test x <;> simp [toggle, hx]

def copyBit (n : Nat) (test : B → Bool) : U (p.space (n+1)) where
  go := toggle test n
  back := toggle test n
  left := toggle_twice test n
  right := toggle_twice test n
  zero := rfl
  add _ _ := rfl
  scale _ _ := rfl
  norm2 v := by
    simp only [Register.space, Register.cell, Register.wire, lanes, tapeSum]
    apply tapePair
    intro t
    apply sumPair
    intro s
    apply sumPair
    intro x
    cases hx : test x
    · simp [toggle, hx]
    · simp only [toggle, hx, if_true, Bool.not_false, Bool.not_true]
      exact Weight.add_comm _ _

end Control

section Permutations
variable {I R : Type}

theorem enum_perm (xs ys : List I) (hd : xs.Nodup) (hl : xs.length = ys.length)
    (sub : ∀ x, x ∈ xs → x ∈ ys) : xs.Perm ys := by
  classical
  induction xs generalizing ys with
  | nil =>
    rw [List.eq_nil_of_length_eq_zero hl.symm]
  | cons x xs ih =>
    have hx := sub x (List.mem_cons.mpr (Or.inl rfl))
    obtain ⟨hn,ht⟩ := List.nodup_cons.mp hd
    apply List.cons_perm_iff_perm_erase.mpr
    refine ⟨hx, ih (ys.erase x) ht ?_ ?_⟩
    · rw [List.length_erase_of_mem hx, ←hl]
      rfl
    · intro z hz
      have hne : z ≠ x := fun e => hn (e ▸ hz)
      exact (List.mem_erase_of_ne hne).mpr (sub z (List.mem_cons.mpr (.inr hz)))

theorem total_map [Weight R] (xs : List I) (f : I → I) (g : I → R) :
    total xs (fun x => g (f x)) = total (xs.map f) g := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp only [List.map_cons, total_cons, ih]

/-- Forward and inverse maps of an ordinary basis permutation. -/
structure Permute (B : Type) where
  push : B → B
  pull : B → B
  push_pull : ∀ x, push (pull x) = x
  pull_push : ∀ x, pull (push x) = x

theorem perm_total [Weight R] (b : Alphabet I) (u : Permute I) (g : I → R) :
    total b.all (fun x => g (u.pull x)) = total b.all g := by
  rw [total_map]
  apply total_perm
  apply List.Perm.symm
  apply enum_perm _ _ b.distinct (List.length_map b.all u.pull).symm
  intro x _
  exact List.mem_map.mpr ⟨u.push x, b.mem _, u.pull_push _⟩

/-- Translation by any element and its inverse. Commutativity plays no role. -/
structure Shift (Y : Type) where
  plus : Y → Y → Y
  minus : Y → Y → Y
  cancel : ∀ y a, minus (plus y a) a = y
  undo : ∀ y a, plus (minus y a) a = y

def query {X Y E : Type} (s : Shift Y) (H : X → Y) : Permute (X × Y × E) where
  push i := (i.1, s.plus i.2.1 (H i.1), i.2.2)
  pull i := (i.1, s.minus i.2.1 (H i.1), i.2.2)
  push_pull i := by simp only [s.undo]
  pull_push i := by simp only [s.cancel]

end Permutations

section Physical
variable {B C R : Type} [Zero C] [Add C] [Mul C] [Weight R] (p : Register B C R)

def permGate (o : Permute B) : U p.wire where
  go v i := v (o.pull i)
  back v i := v (o.push i)
  left v := funext fun i => congrArg v (o.pull_push i)
  right v := funext fun i => congrArg v (o.push_pull i)
  zero := rfl
  add _ _ := rfl
  scale _ _ := rfl
  norm2 v := perm_total p.basis o (fun i => p.sq (v i))

def ordinary (n : Nat) (o : Permute B) : U (p.space n) :=
  liftGate p n (permGate p o)

end Physical

section Init
variable {B C R I : Type} [Zero C] [Add C] [Mul C] [Weight R] (p : Register B C R)

/-- Only the all-false sector is initially occupied. -/
def vacant : (n : Nat) → Tape n → Bool
  | 0, _ => true
  | n+1, i => if i.1 then false else vacant n i.2

def prepare (n : Nat) (v : B → C) : Buffer B C n :=
  fun i _ x => if vacant n i then p.chi * v x else 0

def project [DecidableEq I] (m : B → I) (a : I) (v : B → C) : B → C :=
  fun x => if m x = a then v x else 0

def screen [DecidableEq I] {n : Nat} (m : Tape n → B → I) (a : I)
    (v : Buffer B C n) : Buffer B C n :=
  fun i s x => if m i x = a then v i s x else 0

theorem screen_prepare [DecidableEq I] (n : Nat) (m : B → I) (a : I) (v : B → C) :
    screen (n:=n) (fun _ => m) a (prepare p n v) = prepare p n (project m a v) := by
  funext i s x
  by_cases h : m x = a <;> simp [screen, prepare, project, h, p.chi0]

theorem lift_prepare (n : Nat) (g : U p.wire) (v : B → C) :
    (liftGate p n g).go (prepare p n v) = prepare p n (g.go v) := by
  funext i s
  change g.go (fun x => if vacant n i then p.chi * v x else 0) =
    fun x => if vacant n i then p.chi * g.go v x else 0
  cases he : vacant n i <;> simp only [Bool.false_eq_true, if_false, if_true]
  · exact g.zero
  · exact g.scale p.chi v

theorem copy_prepare (n : Nat) (f : B → Bool) (v : B → C) (b : Bool) :
    side b ((copyBit p n f).go (prepare p (n+1) v)) =
      prepare p n (project f b v) := by
  funext t s x
  change toggle f n (prepare p (n+1) v) (b,t) s x = _
  cases b <;> cases hx : f x <;> simp [toggle,prepare,project,vacant,hx,p.chi0]

theorem parked (n : Nat) (o : Permute B) (v : B → C) :
    (ordinary p n o).go ((swapWires p n).go (prepare p n v)) =
      (swapWires p n).go (prepare p n v) := rfl

end Init

/-- Each tick represents one unconditional use of the ordinary gate.
    All other operations are fixed before the oracle is supplied. -/
inductive Circuit {B C R : Type} [Zero C] [Add C] [Mul C] [Weight R]
    (p : Register B C R) (n : Nat) : Nat → Type where
  | last (g : U (p.space n)) : Circuit p n 0
  | tick {q : Nat} (g : U (p.space n)) (tail : Circuit p n q) : Circuit p n (q+1)

section Circuit
variable {B C R : Type} [Zero C] [Add C] [Mul C] [Weight R] {p : Register B C R}
variable {n q : Nat}

def Circuit.realize (o : Permute B) : {q : Nat} → Circuit p n q → U (p.space n)
  | _, .last g => g
  | _, .tick g t => g.before ((ordinary p n o).before (t.realize o))

def Circuit.gates : {q : Nat} → Circuit p n q → Nat × Nat
  | _, .last _ => (0,1)
  | _, .tick _ t => (t.gates.1+1,t.gates.2+1)

theorem Circuit.count (c : Circuit p n q) : c.gates = (q,q+1) := by
  induction c with
  | last _ => rfl
  | tick g t ih => simp only [gates, ih]

def Circuit.pre (u : U (p.space n)) : {q : Nat} → Circuit p n q → Circuit p n q
  | _, .last g => .last (u.before g)
  | _, .tick g t => .tick (u.before g) t

theorem Circuit.pre_go (c : Circuit p n q) (u : U (p.space n)) (o : Permute B)
    (v : Buffer B C n) :
    ((c.pre u).realize o).go v = (c.realize o).go (u.go v) := by cases c <;> rfl

def pick {A : Type} (x y : A) (b : Bool) : A := if b then y else x

def zipGates : {q : Nat} → Circuit p n q → Circuit p n q → Circuit p (n+1) q
  | _, .last g, .last h => .last (parallel p (pick g h))
  | _, .tick g a, .tick h b => .tick (parallel p (pick g h)) (zipGates a b)

theorem zip_go (a b : Circuit p n q) (o : Permute B) (v : Buffer B C (n+1))
    (bit : Bool) :
    side bit (((zipGates a b).realize o).go v) =
      ((pick a b bit).realize o).go (side bit v) := by
  induction a generalizing v with
  | last g => cases b; cases bit <;> rfl
  | tick g a ih =>
    cases b with
    | tick h b =>
      change side bit (((zipGates a b).realize o).go
        ((ordinary p (n+1) o).go ((parallel p (pick g h)).go v))) = _
      rw [ih]
      cases bit <;> rfl

variable (p) (n)

def restore : (q : Nat) → Circuit p n q
  | 0 => .last (swapWires p n)
  | q+1 => .tick (identityGate _) (restore q)

def padding (q : Nat) : Circuit p n q := (restore p n q).pre (swapWires p n)

theorem restore_go (q : Nat) (o : Permute B) (v : B → C) :
    ((restore p n q).realize o).go ((swapWires p n).go (prepare p n v)) =
      prepare p n v := by
  induction q with
  | zero => rfl
  | succ q ih =>
    change ((restore p n q).realize o).go
      ((ordinary p n o).go ((swapWires p n).go (prepare p n v))) = _
    rw [parked, ih]

theorem padding_go (q : Nat) (o : Permute B) (v : B → C) :
    ((padding p n q).realize o).go (prepare p n v) = prepare p n v := by
  rw [padding, Circuit.pre_go, restore_go]

end Circuit

section Schedules
variable {I M W : Type}

/-- Maximum over the syntax, including labels of probability zero. -/
def largest : List I → (I → Nat) → Nat
  | [], _ => 0
  | x::xs, f => max (f x) (largest xs f)

theorem le_largest (xs : List I) (f : I → Nat) (i : I) (h : i ∈ xs) :
    f i ≤ largest xs f := by
  induction xs with
  | nil => cases h
  | cons x xs ih =>
    rw [largest]
    rcases List.mem_cons.mp h with rfl | ht
    · exact Nat.le_max_left _ _
    · exact Nat.le_trans (ih ht) (Nat.le_max_right _ _)

theorem hits_largest (xs : List I) (f : I → Nat) (h : xs ≠ []) :
    ∃ x, x ∈ xs ∧ largest xs f = f x := by
  induction xs with
  | nil => exact False.elim (h rfl)
  | cons a xs ih =>
    rw [largest]
    by_cases hs : largest xs f ≤ f a
    · exact ⟨a, by simp, Nat.max_eq_left hs⟩
    · have hx : xs ≠ [] := by intro e; subst xs; exact hs (Nat.zero_le _)
      obtain ⟨b,hb,he⟩ := ih hx
      exact ⟨b, List.mem_cons.mpr (.inr hb), (Nat.max_eq_right (by omega)).trans he⟩

structure Public (M W : Type) where
  msg : Alphabet M
  ans : Alphabet W

def Public.top (d : Public M W) (f : M → W → Nat) :=
  largest d.msg.all fun m => largest d.ans.all (f m)

theorem Public.upper (d : Public M W) (f : M → W → Nat) (m : M) (w : W) :
    f m w ≤ d.top f :=
  Nat.le_trans (le_largest _ _ _ (d.ans.mem w))
    (le_largest _ (fun m => largest d.ans.all (f m)) _ (d.msg.mem m))

theorem Alphabet.nonempty (a : Alphabet I) : a.all ≠ [] := by
  intro e
  have h := a.mem a.first
  rw [e] at h
  cases h

theorem Public.witness (d : Public M W) (f : M → W → Nat) :
    ∃ m w, d.top f = f m w := by
  obtain ⟨m,_,hm⟩ := hits_largest _ (fun m => largest d.ans.all (f m)) d.msg.nonempty
  obtain ⟨w,_,hw⟩ := hits_largest _ (f m) d.ans.nonempty
  exact ⟨m,w,hm.trans hw⟩

abbrev Schedule := Nat → Nat
def later (q : Schedule) : Schedule := fun i => q (i+1)
def spend (q : Schedule) : Schedule := fun i => q i + if i = 0 then 1 else 0
def less (q : Schedule) : Schedule := fun i => if i = 0 then q i - 1 else q i

end Schedules

/-- r is the number of public exchanges left on every path.
    A terminal measurement has no continuation. -/
inductive Tree {B C R : Type} [Zero C] [Add C] [Mul C] [Weight R]
    (p : Register B C R) (M W : Type) : Nat → Type where
  | stop (read : B → Bool) : Tree p M W 0
  | call {r : Nat} (read : B → M) (k : M → W → Tree p M W r) : Tree p M W (r+1)
  | gate {r : Nat} (u : U p.wire) (a : Tree p M W r) : Tree p M W r
  | ask {r : Nat} (a : Tree p M W r) : Tree p M W r
  | test {r : Nat} (f : B → Bool) (a b : Tree p M W r) : Tree p M W r

section Maxima
variable {B C R M W : Type} [Zero C] [Add C] [Mul C] [Weight R] {p : Register B C R}
variable (d : Public M W)

def Tree.width : {r : Nat} → Tree p M W r → Nat
  | _, .stop _ => 0
  | _, .call _ k => d.top fun m w => (k m w).width
  | _, .gate _ a => a.width
  | _, .ask a => a.width
  | _, .test _ a b => max (a.width) (b.width) + 1

def Tree.peak : {r : Nat} → Tree p M W r → Schedule
  | _, .stop _ => fun _ => 0
  | _, .call _ k => fun
    | 0 => 0
    | i+1 => d.top fun m w => (k m w).peak i
  | _, .gate _ a => a.peak
  | _, .ask a => spend (a.peak)
  | _, .test _ a b => fun i => max (a.peak i) (b.peak i)

/-- Query counts of complete paths. An existential chooses a whole
    syntactic path, independently for each maximum being witnessed. -/
inductive Path : {r : Nat} → Tree p M W r → Schedule → Prop where
  | stop (f : B → Bool) : Path (.stop f) (fun _ => 0)
  | call {r} {f : B → M} {k : M → W → Tree p M W r} {s : Schedule}
      (m : M) (w : W) : Path (k m w) s → Path (.call f k) (fun | 0 => 0 | i+1 => s i)
  | gate {r} {a : Tree p M W r} {s} (g : U p.wire) : Path a s → Path (.gate g a) s
  | ask {r} {a : Tree p M W r} {s} : Path a s → Path (.ask a) (spend s)
  | no {r} {f : B → Bool} {a b : Tree p M W r} {s} : Path a s → Path (.test f a b) s
  | yes {r} {f : B → Bool} {a b : Tree p M W r} {s} : Path b s → Path (.test f a b) s

end Maxima

section Extremes
variable {B C R M W : Type} [Zero C] [Add C] [Mul C] [Weight R] {p : Register B C R}
variable (d : Public M W) {r : Nat}

theorem peak_upper {t : Tree p M W r} {s : Schedule} (path : Path t s) (i : Nat) :
    s i ≤ t.peak d i := by
  induction path generalizing i with
  | stop f => exact Nat.le_refl _
  | @call r f k s m w hp ih =>
    rw [Tree.peak]
    cases i with
    | zero => exact Nat.zero_le _
    | succ i =>
      exact Nat.le_trans (ih i) (d.upper (fun m w => (k m w).peak d i) m w)
  | gate _ _ ih => exact ih i
  | ask hp ih => exact Nat.add_le_add_right (ih i) _
  | no _ ih => exact Nat.le_trans (ih i) (Nat.le_max_left _ _)
  | yes _ ih => exact Nat.le_trans (ih i) (Nat.le_max_right _ _)

theorem peak_path (t : Tree p M W r) (i : Nat) :
    ∃ s, Path t s ∧ s i = t.peak d i := by
  induction t generalizing i with
  | stop f => exact ⟨_, .stop f, rfl⟩
  | call f k ih =>
    rw [Tree.peak]
    cases i with
    | zero =>
      obtain ⟨s,h,_⟩ := ih d.msg.first d.ans.first 0
      exact ⟨_, .call _ _ h, rfl⟩
    | succ i =>
      obtain ⟨m,w,hw⟩ := d.witness (fun m w => (k m w).peak d i)
      obtain ⟨s,h,he⟩ := ih m w i
      exact ⟨_, .call m w h, he.trans hw.symm⟩
  | gate g _ ih =>
    obtain ⟨s,h,he⟩ := ih i
    exact ⟨_, .gate g h, he⟩
  | ask a ih =>
    obtain ⟨s,h,he⟩ := ih i
    exact ⟨_, .ask h, congrArg (fun x => x + if i = 0 then 1 else 0) he⟩
  | test f a b ia ib =>
    by_cases h : a.peak d i ≤ b.peak d i
    · obtain ⟨s,hp,he⟩ := ib i
      exact ⟨_, .yes hp, he.trans (Nat.max_eq_right h).symm⟩
    · obtain ⟨s,hp,he⟩ := ia i
      have e := Nat.max_eq_left (Nat.le_of_not_le h)
      exact ⟨_, .no hp, he.trans e.symm⟩

end Extremes

/-- At a public boundary the only measurement is 'out' with values in M.
    The log maps describe a decoder on the final tape. No intermediate
    measurement of the tape belongs to this syntax. -/
inductive Program {B C R : Type} [Zero C] [Add C] [Mul C] [Weight R]
    (p : Register B C R) (M W : Type) (n : Nat) : Nat → Schedule → Type where
  | stop {q : Schedule} (c : Circuit p n (q 0)) (log : Tape n → List Bool)
      (out : Tape n → B → Bool) : Program p M W n 0 q
  | call {r : Nat} {q : Schedule} (c : Circuit p n (q 0)) (log : Tape n → List Bool)
      (out : Tape n → B → M) (next : M → W → Program p M W n r (later q)) :
      Program p M W n (r+1) q

section Operations
variable {B C R M W : Type} [Zero C] [Add C] [Mul C] [Weight R] {p : Register B C R}
variable {r n : Nat} {q : Schedule}

def Program.front (g : U (p.space n)) : Program p M W n r q → Program p M W n r q
  | .stop c h out => .stop (c.pre g) h out
  | .call c h out k => .call (c.pre g) h out k

def Program.mark (b : Bool) : Program p M W n r q → Program p M W n r q
  | .stop c h out => .stop c (fun t => b :: h t) out
  | .call c h out k => .call c (fun t => b :: h t) out k

def tickAt {j : Nat} (hj : 0 < j) (c : Circuit p n (j-1)) : Circuit p n j :=
  match j with
  | 0 => False.elim (by omega)
  | _+1 => .tick (identityGate _) c

theorem tickAt_go {j : Nat} (hj : 0 < j) (c : Circuit p n (j-1)) (o : Permute B)
    (v : Buffer B C n) :
    ((tickAt hj c).realize o).go v = (c.realize o).go ((ordinary p n o).go v) := by
  cases j with
  | zero => omega
  | succ => rfl

def Program.use (hq : 0 < q 0) : Program p M W n r (less q) → Program p M W n r q
  | .stop c h out => .stop (tickAt hq c) h out
  | .call c h out k => .call (tickAt hq c) h out k

def blend {A : Type} (a b : Tape n → A) : Tape (n+1) → A :=
  fun t => pick a b t.1 t.2

def together : {r : Nat} → {q : Schedule} → Program p M W n r q → Program p M W n r q →
    Program p M W (n+1) r q
  | _, _, .stop c h out, .stop c' h' out' =>
    .stop (zipGates c c') (blend h h') (blend out out')
  | _, _, .call c h out k, .call c' h' out' k' =>
    .call (zipGates c c') (blend h h') (blend out out') (fun m w => together (k m w) (k' m w))

end Operations

section Lowering
variable {B C R M W : Type} [Zero C] [Add C] [Mul C] [Weight R] {p : Register B C R}
variable (d : Public M W)

def Enough {r : Nat} (a : Tree p M W r) (s : Schedule) := ∀ i, a.peak d i ≤ s i

theorem width_next {r : Nat} {f : B → M} {k : M → W → Tree p M W r} {n : Nat}
    (h : (Tree.call f k).width d ≤ n) (m : M) (w : W) : (k m w).width d ≤ n := by
  rw [Tree.width] at h
  exact Nat.le_trans (d.upper (fun m w => (k m w).width d) m w) h

theorem next_enough {r : Nat} {f : B → M} {k : M → W → Tree p M W r} {s : Schedule}
    (h : Enough d (Tree.call f k) s) (m : M) (w : W) : Enough d (k m w) (later s) := by
  intro i
  have e := h (i+1)
  rw [Tree.peak] at e
  exact Nat.le_trans (d.upper (fun m w => (k m w).peak d i) m w) e

theorem ask_room {r : Nat} {a : Tree p M W r} {s : Schedule}
    (h : Enough d a.ask s) : 0 < s 0 := by
  have e := h 0
  simp only [Tree.peak, spend, if_true] at e
  omega

theorem less_enough {r : Nat} {a : Tree p M W r} {s : Schedule}
    (h : Enough d a.ask s) : Enough d a (less s) := by
  intro i
  have e := h i
  simp only [Tree.peak, spend] at e
  unfold less
  split <;> split at e <;> omega

/-- Build all branches at the common schedule. The induction permits excess
    capacity so that sibling programs can be zipped without a controlled oracle. -/
def build : {r : Nat} → (a : Tree p M W r) → (n : Nat) → (s : Schedule) →
    a.width d ≤ n → Enough d a s → Program p M W n r s
  | _, .stop f, n, s, _, _ => .stop (padding p n (s 0)) (fun _ => []) (fun _ => f)
  | _, .call f k, n, s, hw, hs =>
    .call (padding p n (s 0)) (fun _ => []) (fun _ => f)
      (fun m w => build (k m w) n (later s) (width_next d hw m w) (next_enough d hs m w))
  | _, .gate g a, n, s, hw, hs => (build a n s hw hs).front (liftGate p n g)
  | _, .ask a, n, s, hw, hs =>
    Program.use (ask_room d hs) (build a n (less s) hw (less_enough d hs))
  | _, .test _ a b, 0, _, hw, _ => False.elim (by rw [Tree.width] at hw; omega)
  | _, .test f a b, n+1, s, hw, hs =>
    let ha := build a n s (by rw [Tree.width] at hw; omega)
      (fun i => Nat.le_trans (Nat.le_max_left _ _) (hs i))
    let hb := build b n s (by rw [Tree.width] at hw; omega)
      (fun i => Nat.le_trans (Nat.le_max_right _ _) (hs i))
    (together (ha.mark false) (hb.mark true)).front (copyBit p n f)

def compile {r : Nat} (a : Tree p M W r) :
    Program p M W (a.width d) r (a.peak d) :=
  build d a (a.width d) (a.peak d) (Nat.le_refl _) (fun _ => Nat.le_refl _)

end Lowering

section Readout
variable {R I : Type} [Weight R]

theorem sum_scale (l : List I) (f : I → R) (x : R) :
    total l (fun i => f i * x) = total l f * x := by
  induction l with
  | nil => exact (Weight.zero_mul _).symm
  | cons i l ih => rw [total_cons, total_cons, ih, Weight.add_mul]

theorem blank_sum (n : Nat) (x : R) :
    tapeSum n (fun t => if vacant n t then x else 0) = x := by
  have hz : ∀ k, tapeSum k (fun _ => (0:R)) = 0 := by
    intro k
    induction k with
    | zero => rfl
    | succ k ih => simp only [tapeSum, ih, Weight.zero_add]
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [tapeSum, vacant, Bool.false_eq_true, if_false, if_true, hz, ih]
    rw [Weight.add_comm, Weight.zero_add]

variable {B C : Type} [Zero C] [Add C] [Mul C] (p : Register B C R)

/-- Squared norm on the selected computational basis outcomes. -/
def score (v : B → C) (accept : B → Bool) : R :=
  total p.basis.all fun x => if accept x then p.sq (v x) else 0

def observe {n : Nat} (v : Buffer B C n) (accept : Tape n → B → Bool) : R :=
  tapeSum n fun t => total p.basis.all fun s => score p (v t s) (accept t)

theorem prepare_score (n : Nat) (v : B → C) (accept : B → Bool) :
    observe p (prepare p n v) (fun _ => accept) = score p v accept := by
  apply Eq.trans _ (blank_sum n (score p v accept))
  apply congrArg (tapeSum n)
  funext i
  cases he : vacant n i
  · simp [prepare, he, score, p.sq0]
  · simp only [prepare, he, if_true, score, p.sqmul]
    rw [total_exchange p.basis.all p.basis.all
      (fun _ x => if accept x then p.sq p.chi * p.sq (v x) else 0)]
    apply congrArg (total p.basis.all)
    funext x
    cases hx : accept x
    · simp
    · simp only [if_true]
      rw [sum_scale p.basis.all (fun _ => p.sq p.chi), p.normalized, Weight.one_mul]

theorem prepare_norm (n : Nat) (v : B → C) :
    (p.space n).norm2 (prepare p n v) = p.wire.norm2 v :=
  prepare_score p n v (fun _ => true)

end Readout

/-- Ordered public history. The private record contains one list per stage,
    so [] and [false] are different records. -/
def Exchanges (M W : Type) : Nat → Type
  | 0 => Unit
  | r+1 => (M × W) × Exchanges M W r

abbrev Log := List (List Bool)
abbrev Event := Log → Bool → Bool

def record (b : Bool) : Log → Log
  | [] => [[b]]
  | h::hs => (b::h)::hs

abbrev Stream (B : Type) := Nat → Permute B

def dropGate {B : Type} (o : Stream B) : Stream B := fun i => o (i+1)

section Semantics
variable {B C R M W : Type} [Zero C] [Add C] [Mul C] [Weight R] {p : Register B C R}
variable [DecidableEq M]

/-- Fix all external choices. Internal observations branch by projection.
    Unnormalized vectors account for the probability of each observation. -/
def measured : {r : Nat} → Tree p M W r → Exchanges M W r → Stream B →
    (B → C) → Event → R
  | _, .stop f, _, _, v, a => score p v (fun x => a [[]] (f x))
  | _, .call f k, e, o, v, a =>
    measured (k e.1.1 e.1.2) e.2 (dropGate o) (project f e.1.1 v)
      (fun l y => a ([]::l) y)
  | _, .gate u t, e, o, v, a => measured t e o (u.go v) a
  | _, .ask t, e, o, v, a => measured t e o ((permGate p (o 0)).go v) a
  | _, .test f t u, e, o, v, a =>
    measured t e o (project f false v) (fun l y => a (record false l) y) +
    measured u e o (project f true v) (fun l y => a (record true l) y)

/-- A fixed public history selects a continuation. Logs are read from t
    only in the last observe operation. Until then, even the map which
    reconstructs the earlier records is just part of the final predicate. -/
def deferred {n : Nat} : {r : Nat} → {q : Schedule} → Program p M W n r q →
    Exchanges M W r → Stream B → Buffer B C n → (Tape n → Event) → R
  | _, _, .stop c h f, _, o, v, a =>
    observe p ((c.realize (o 0)).go v) (fun t x => a t [h t] (f t x))
  | _, _, .call c h f k, e, o, v, a =>
    deferred (k e.1.1 e.1.2) e.2 (dropGate o)
      (screen f e.1.1 ((c.realize (o 0)).go v))
      (fun t l y => a t (h t :: l) y)

variable {n r : Nat} {q : Schedule}

theorem front_run (g : U (p.space n)) (c : Program p M W n r q)
    (e : Exchanges M W r) (o : Stream B) (v : Buffer B C n) (a : Tape n → Event) :
    deferred (c.front g) e o v a = deferred c e o (g.go v) a := by
  cases c <;> simp only [Program.front, deferred, Circuit.pre_go]

theorem mark_run (b : Bool) (c : Program p M W n r q)
    (e : Exchanges M W r) (o : Stream B) (v : Buffer B C n) (a : Tape n → Event) :
    deferred (c.mark b) e o v a = deferred c e o v (fun t l y => a t (record b l) y) := by
  cases c <;> simp only [Program.mark, deferred, record]

theorem use_run (hq : 0 < q 0) (c : Program p M W n r (less q))
    (e : Exchanges M W r) (o : Stream B) (v : Buffer B C n) (a : Tape n → Event) :
    deferred (Program.use hq c) e o v a =
      deferred c e o ((ordinary p n (o 0)).go v) a := by
  cases c <;> simp only [Program.use, deferred, tickAt_go]

end Semantics

section Merge
variable {B C R M W : Type} [Zero C] [Add C] [Mul C] [Weight R] {p : Register B C R}
variable {n r : Nat} {q : Schedule}

theorem split_final (v : Buffer B C (n+1)) (a : Tape (n+1) → B → Bool) :
    observe p v a =
      observe p (side false v) (fun t => a (false,t)) +
      observe p (side true v) (fun t => a (true,t)) := rfl

variable [DecidableEq M]

omit [Add C] [Mul C] in
theorem split_public (v : Buffer B C (n+1)) (a b : Tape n → B → M)
    (m : M) (bit : Bool) :
    side bit (screen (blend a b) m v) =
    screen (pick a b bit) m (side bit v) := rfl

/-- The two sectors remain separate for every future public exchange.
    This holds on arbitrary input amplitudes, including coherent superpositions. -/
theorem together_run (a b : Program p M W n r q)
    (e : Exchanges M W r) (o : Stream B) (v : Buffer B C (n+1)) (f : Tape (n+1) → Event) :
    deferred (together a b) e o v f =
      deferred a e o (side false v) (fun t => f (false,t)) +
      deferred b e o (side true v) (fun t => f (true,t)) := by
  induction a generalizing o v f with
  | stop c h out =>
    cases b with
    | stop c' h' out' =>
      rw [together, deferred, split_final, zip_go, zip_go, deferred, deferred]
      rfl
  | call c h out k ih =>
    cases b with
    | call c' h' out' k' =>
      rw [together, deferred, ih, split_public, split_public, zip_go, zip_go, deferred, deferred]
      rfl

end Merge

section Equality
variable {B C R M W : Type} [Zero C] [Add C] [Mul C] [Weight R] {p : Register B C R}
variable [DecidableEq M] (d : Public M W) {r : Nat}

/-- Exact equality for an arbitrary fixed sequence of external oracle
    permutations and an arbitrary event on the private record and output. -/
theorem build_eq (t : Tree p M W r) (n : Nat) (s : Schedule)
    (hw : t.width d ≤ n) (hs : Enough d t s) (e : Exchanges M W r)
    (o : Stream B) (v : B → C) (a : Event) :
    deferred (build d t n s hw hs) e o (prepare p n v) (fun _ => a) =
      measured t e o v a := by
  induction t generalizing n s o v a with
  | stop f => rw [build, deferred, padding_go, prepare_score, measured]
  | call f k ih =>
    rw [build, deferred, padding_go, screen_prepare, measured]
    apply ih
  | gate g t ih =>
    rw [build, front_run, lift_prepare, measured]
    apply ih
  | ask t ih =>
    rw [build, use_run, ordinary, lift_prepare, measured]
    apply ih
  | test f t u it iu =>
    cases n with
    | zero => rw [Tree.width] at hw; omega
    | succ n =>
      rw [build, front_run, together_run, mark_run, mark_run, copy_prepare,
          copy_prepare, measured]
      apply add_congr
      · apply it
      · apply iu

end Equality

section Layout

def tapes : (n : Nat) → List (Tape n)
  | 0 => [()]
  | n+1 => (tapes n).map (fun i => (false,i)) ++ (tapes n).map (fun i => (true,i))

theorem covers_tapes (n : Nat) (i : Tape n) : i ∈ tapes n := by
  induction n with
  | zero => cases i; exact List.mem_cons_self () []
  | succ n ih =>
    cases i with
    | mk b t =>
      rw [tapes, List.mem_append]
      cases b
      · exact Or.inl (List.mem_map.mpr ⟨t, ih t, rfl⟩)
      · exact Or.inr (List.mem_map.mpr ⟨t, ih t, rfl⟩)

theorem tape_size (n : Nat) : (tapes n).length = 2^n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [tapes, List.length_append, List.length_map, List.length_map, ih, Nat.pow_succ]
    omega

/-- The all-false sector is unique. Unused bits are not read as outcomes. -/
theorem only_blank (n : Nat) (t : Tape n) : vacant n t = true ↔ t = blank n := by
  induction n with
  | zero => cases t; exact ⟨fun _ => rfl, fun _ => rfl⟩
  | succ n ih =>
    cases t with
    | mk b i => change (if b then false else vacant n i) = true ↔
                    (b,i) = (false,blank n)
                cases b <;> simp [ih]

variable {B C R M W : Type} [Zero C] [Add C] [Mul C] [Weight R] {p : Register B C R}
variable {n r : Nat} {s : Schedule}

/-- Extract the literal circuit at a given public prefix. Suffix entries
    of e cannot influence it. -/
def stageAt : {r : Nat} → {s : Schedule} → Program p M W n r s →
    Exchanges M W r → (i : Nat) → i ≤ r → Circuit p n (s i)
  | _, _, .stop c _ _, _, 0, _ => c
  | _, _, .stop _ _ _, _, _+1, h => False.elim (by omega)
  | _, _, .call c _ _ _, _, 0, _ => c
  | _, _, .call _ _ _ k, e, i+1, h =>
    stageAt (k e.1.1 e.1.2) e.2 i (Nat.le_of_succ_le_succ h)

def IsUnitary {V : Type} (F : Frame C R V) (op : V → V) : Prop :=
  (∃ inv : V → V, (∀ v, inv (op v) = v) ∧ (∀ v, op (inv v) = v)) ∧
  op F.nil = F.nil ∧ (∀ v w, op (F.add v w) = F.add (op v) (op w)) ∧
  (∀ c v, op (F.scale c v) = F.scale c (op v)) ∧ (∀ v, F.norm2 (op v) = F.norm2 v)

omit [Zero C] [Add C] [Mul C] [Weight R] in
theorem U.isUnitary {V : Type} {F : Frame C R V} (g : U F) : IsUnitary F g.go :=
  ⟨⟨g.back,g.left,g.right⟩,g.zero,g.add,g.scale,g.norm2⟩

end Layout

/-- Each message selects a law on public replies. The draw used by game
    one is uniform over Y and independent of all previous choices. -/
structure Sampler {M W Y : Type} (d : Public M W) (ys : Alphabet Y)
    (R : Type) [Weight R] [LE R] where
  probability : M → W → R
  nonnegative : ∀ m w, 0 ≤ probability m w
  sums : ∀ m, total d.ans.all (probability m) = 1
  each : R
  pos : 0 ≤ each
  uniform : total ys.all (fun _ => each) = 1

section Games
variable {X Y Z E M C R : Type} [Weight R] [LE R] [DecidableEq X]
variable {d : Public M (X × Z)} {ys : Alphabet Y}
variable (sh : Shift Y) (law : Sampler d ys R) (game : Bool)

/-- Replacing the value at one address leaves all other values unchanged. -/
def setAt (H : X → Y) (x : X) (a : Y) : X → Y :=
  fun i => if i = x then a else H i

def withHead {B : Type} (o : Permute B) (stream : Stream B) : Stream B
  | 0 => o
  | i+1 => stream i

/-- Give a fixed public transcript its reply weights and sum all hidden
    replacement choices in temporal order. No state or private record
    enters the choice of the next reply distribution. -/
def mix : {r : Nat} → Exchanges M (X × Z) r → (X → Y) →
    (Stream (X × Y × E) → R) → R
  | 0, _, H, run => run (fun _ => query sh H)
  | _+1, e, H, run =>
    let cont := fun tail => run (withHead (query sh H) tail)
    law.probability e.1.1 e.1.2 *
      (if game then total ys.all (fun y =>
        law.each * mix e.2 (setAt H e.1.2.1 y) cont)
       else mix e.2 H cont)

def exactEvent (log : Log) (answer : Bool) : Event :=
  fun h b => decide (h = log ∧ b = answer)

variable [Zero C] [Add C] [Mul C] [DecidableEq M]
variable {p : Register (X × Y × E) C R} {r n : Nat} {s : Schedule}

def sourceJoint (t : Tree p M (X × Z) r) (H : X → Y) (v : (X × Y × E) → C)
    (e : Exchanges M (X × Z) r) (log : Log) (answer : Bool) :=
  mix sh law game e H (fun o => measured t e o v (exactEvent log answer))

def circuitJoint (c : Program p M (X × Z) n r s) (H : X → Y)
    (v : (X × Y × E) → C) (e : Exchanges M (X × Z) r) (log : Log) (answer : Bool) :=
  mix sh law game e H (fun o =>
    deferred c e o (prepare p n v) (fun _ => exactEvent log answer))

theorem joint (t : Tree p M (X × Z) r) (H : X → Y) (v : (X × Y × E) → C)
    (e : Exchanges M (X × Z) r) (log : Log) (answer : Bool) :
    circuitJoint sh law game (compile d t) H v e log answer =
    sourceJoint sh law game t H v e log answer := by
  unfold circuitJoint sourceJoint compile
  apply congrArg (mix sh law game e H)
  funext o
  exact build_eq d t _ _ _ _ e o v (exactEvent log answer)

end Games

section Statement
variable {X Y Z E M C R : Type} [Zero C] [Add C] [Mul C] [Weight R] [LE R]
variable [DecidableEq X] [DecidableEq M]
variable {p : Register (X × Y × E) C R} {r : Nat} (d : Public M (X × Z))

/-- All external choices are quantified after fixing the compiled program.
    The input vector need not be normalized for equality of the weights.
    For a unit vector they are joint probabilities. -/
structure Certificate (t : Tree p M (X × Z) r)
    (a : Program p M (X × Z) (t.width d) r (t.peak d)) : Prop where
  privateSpace : (tapes (t.width d)).length = 2^(t.width d) ∧
    (∀ i, i ∈ tapes (t.width d)) ∧
    (∀ i, vacant (t.width d) i = true ↔ i = blank (t.width d))
  initialization : ∀ v, (p.space (t.width d)).norm2 (prepare p (t.width d) v) = p.wire.norm2 v
  maximum : ∀ i, (∀ s, Path t s → s i ≤ t.peak d i) ∧
    (∃ s, Path t s ∧ s i = t.peak d i)
  physical : ∀ e i (hi : i ≤ r),
    (stageAt a e i hi).gates = (t.peak d i, t.peak d i + 1)
  unitary : ∀ e i (hi : i ≤ r) (sh : Shift Y) (H : X → Y),
    IsUnitary (p.space (t.width d))
      (((stageAt a e i hi).realize (query sh H)).go)
  restored : ∀ n j (sh : Shift Y) (H : X → Y) v,
    ((padding p n j).realize (query sh H)).go (prepare p n v) = prepare p n v
  fixed : ∀ e o v f,
    deferred a e o (prepare p (t.width d) v) (fun _ => f) = measured t e o v f
  bothGames : ∀ (ys : Alphabet Y) (sh : Shift Y) (law : Sampler d ys R)
      (game : Bool) H v e log answer,
    circuitJoint sh law game a H v e log answer = sourceJoint sh law game t H v e log answer

theorem compile_joint (t : Tree p M (X × Z) r) : Certificate d t (compile d t) where
  privateSpace := ⟨tape_size _, covers_tapes _, only_blank _⟩
  initialization := prepare_norm p _
  maximum i := ⟨fun _ h => peak_upper d h i, peak_path d t i⟩
  physical e i hi := (stageAt (compile d t) e i hi).count
  unitary e i hi sh H := ((stageAt (compile d t) e i hi).realize (query sh H)).isUnitary
  restored n j sh H v := padding_go p n j (query sh H) v
  fixed e o v f := build_eq d t _ _ _ _ e o v f
  bothGames _ sh law game H v e log answer := joint sh law game t H v e log answer

end Statement

section Examples
variable {B C R M W : Type} [Zero C] [Add C] [Mul C] [Weight R] (p : Register B C R)
variable (d : Public M W)

/-- Either one early query or two late ones, with a zero-query middle
    stage. Even a constant test must retain both syntactic branches. -/
def separate (m : M) (f : B → Bool) : Tree p M W 2 :=
  .test f
    (.ask (.call (fun _ => m) fun _ _ =>
      .call (fun _ => m) fun _ _ => .stop f))
    (.call (fun _ => m) fun _ _ =>
      .call (fun _ => m) fun _ _ => .ask (.ask (.stop f)))

theorem constant_top (i : Nat) : d.top (fun _ _ => i) = i := by
  obtain ⟨_,_,h⟩ := d.witness (fun _ _ => i)
  exact h

theorem separate_budget (m : M) (f : B → Bool) :
    let q := (separate (W:=W) p m f).peak d
    q 0 = 1 ∧ q 1 = 0 ∧ q 2 = 2 := by
  simp [separate, Tree.peak, spend, constant_top]

theorem no_total_three (m : M) (f : B → Bool) (s : Schedule)
    (h : Path (separate (W:=W) p m f) s) : s 0 + s 1 + s 2 ≤ 2 := by
  unfold separate at h
  cases h with
  | no h =>
    cases h with
    | ask h =>
      cases h with
      | call _ _ h =>
        cases h with
        | call _ _ h => cases h; decide
  | yes h =>
    cases h with
    | call _ _ h =>
      cases h with
      | call _ _ h =>
        cases h with
        | ask h =>
          cases h with
          | ask h => cases h; decide

theorem absent_ne_false : exactEvent [[]] false [[false]] false = false ∧
    exactEvent [[false]] false [[false]] false = true := by decide

end Examples

#print axioms StageMax.compile_joint
end StageMax
