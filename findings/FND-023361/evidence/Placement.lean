/- One flag at every node of a full binary tree. A flag saves a digest.
   The visit rules specify a cold traversal for a finite selection of
   distinct leaves. All numeric results below are for this rule alone. -/
import Init

namespace NodePlacement

inductive Tree : Nat → Type where
  | word (saved : Bool) : Tree 0
  | fork {h} (saved : Bool) (left right : Tree h) : Tree (h + 1)

def bit (b : Bool) := if b then 1 else 0

def count {h} : Tree h → Nat
  | .word b => bit b
  | .fork b x y => count x + count y + bit b

structure Bill where
  words : Nat
  digests : Nat
  hashes : Nat

def raw : Bill := ⟨1, 0, 1⟩
def cache : Bill := ⟨0, 1, 0⟩
def combine (x y : Bill) : Bill :=
  ⟨x.words + y.words, x.digests + y.digests, x.hashes + y.hashes + 1⟩

-- Visit t n b says a choice of n leaves in t has bill b.
-- A request in a subtree prevents using the saved digest at its root.
inductive Visit : {h : Nat} → Tree h → Nat → Bill → Prop where
  | picked (b) : Visit (.word b) 1 raw
  | skipped : Visit (.word false) 0 raw
  | hit : Visit (.word true) 0 cache
  | stop {h} (x y : Tree h) : Visit (.fork true x y) 0 cache
  | descend {h} {x y : Tree h} {b i j r s}
      (go : b = false ∨ 0 < i + j) (l : Visit x i r) (d : Visit y j s) :
      Visit (.fork b x y) (i + j) (combine r s)

structure Price where
  packet : Nat
  digest : Nat

def bytes : Price := ⟨33, 32⟩
def units : Price := ⟨2, 1⟩
def charge (q : Price) (r : Bill) := q.packet * r.words + q.digest * r.digests

theorem price_raw (q) : charge q raw = q.packet := by simp [charge, raw]

theorem price_cache (q) : charge q cache = q.digest := by simp [charge, cache]

theorem price_combine (q x y) :
    charge q (combine x y) = charge q x + charge q y := by
  simp only [combine, charge, Nat.mul_add]
  omega

theorem work_account {h} {x : Tree h} {i r} (v : Visit x i r) :
    charge units r = r.hashes + 1 := by
  induction v with
  | descend go l d il id =>
    rw [price_combine, il, id]
    simp only [combine]
    omega
  | _ => rfl

structure Stat where
  idle : Nat
  one : Nat
  peak : Nat
  deriving DecidableEq

def base (q : Price) (b : Bool) : Stat :=
  ⟨if b then q.digest else q.packet, q.packet, q.packet⟩

def step (q : Price) (b : Bool) (x y : Stat) : Stat :=
  ⟨if b then q.digest else x.idle + y.idle,
   max (x.one + y.idle) (x.idle + y.one),
   max (x.one + y.one) (max (x.peak + y.idle) (x.idle + y.peak))⟩

def stat (q : Price) {h} : Tree h → Stat
  | .word b => base q b
  | .fork b x y => step q b (stat q x) (stat q y)

def Bounded (a : Stat) (i c : Nat) : Prop :=
  (i = 0 → c = a.idle) ∧ (i = 1 → c ≤ a.one) ∧ (1 ≤ i → i ≤ 2 → c ≤ a.peak)

theorem from_left {x y z : Nat} (h : x ≤ y) : x ≤ max y z :=
  Nat.le_trans h (Nat.le_max_left y z)

theorem from_right {x y z : Nat} (h : x ≤ z) : x ≤ max y z :=
  Nat.le_trans h (Nat.le_max_right y z)

theorem joined_bounds {x y i j a d b} (q) (go : b = false ∨ 0 < i + j)
    (l : Bounded x i a) (r : Bounded y j d) :
    Bounded (step q b x y) (i + j) (a + d) := by
  rcases l with ⟨l₀, l₁, l₂⟩
  rcases r with ⟨r₀, r₁, r₂⟩
  simp only [Bounded, step]
  refine ⟨fun h => ?_, fun h => ?_, fun h k => ?_⟩
  · have hb : b = false := go.resolve_right (by omega)
    rw [hb, l₀ (by omega), r₀ (by omega)]
    rfl
  · rcases (show (i = 1 ∧ j = 0) ∨ (i = 0 ∧ j = 1) by omega) with ⟨e,f⟩ | ⟨e,f⟩
    · exact from_left (Nat.add_le_add (l₁ e) (Nat.le_of_eq (r₀ f)))
    · exact from_right (Nat.add_le_add (Nat.le_of_eq (l₀ e)) (r₁ f))
  · by_cases z : j = 0
    · exact from_right (from_left
        (Nat.add_le_add (l₂ (by omega) (by omega)) (Nat.le_of_eq (r₀ z))))
    by_cases w : i = 0
    · exact from_right (from_right
        (Nat.add_le_add (Nat.le_of_eq (l₀ w)) (r₂ (by omega) (by omega))))
    exact from_left (Nat.add_le_add (l₁ (by omega)) (r₁ (by omega)))

theorem upper (q) {h} {x : Tree h} {i r} (v : Visit x i r) :
    Bounded (stat q x) i (charge q r) := by
  induction v with
  | descend go l d il id =>
    rw [stat, price_combine]
    exact joined_bounds q go il id
  | _ => simp [Bounded, stat, base, step, price_raw, price_cache]

def Reached (q) {h} (x : Tree h) (i c : Nat) :=
  ∃ r, Visit x i r ∧ charge q r = c

theorem merge_reached {q h} {x y : Tree h} {b i j a d}
    (go : b = false ∨ 0 < i + j) (l : Reached q x i a) (r : Reached q y j d) :
    Reached q (.fork b x y) (i + j) (a + d) := by
  obtain ⟨c,lc,rfl⟩ := l
  obtain ⟨e,re,rfl⟩ := r
  exact ⟨_, .descend go lc re, price_combine q c e⟩

theorem max_witness {P : Nat → Prop} {a d} (x : P a) (y : P d) : P (max a d) := by
  rcases Nat.le_total a d with h | h
  · rwa [Nat.max_eq_right h]
  · rwa [Nat.max_eq_left h]

def Peak (q) {h} (x : Tree h) (c : Nat) :=
  ∃ i, 1 ≤ i ∧ i ≤ 2 ∧ Reached q x i c

theorem exact_prices (q) {h} (t : Tree h) :
    Reached q t 0 (stat q t).idle ∧
    Reached q t 1 (stat q t).one ∧ Peak q t (stat q t).peak := by
  induction t with
  | word b =>
    have a : Reached q (.word b) 1 q.packet := ⟨_, .picked b, price_raw q⟩
    refine ⟨?_, a, 1, by decide, by decide, a⟩
    cases b
    · exact ⟨_, .skipped, price_raw q⟩
    · exact ⟨_, .hit, price_cache q⟩
  | fork b x y ix iy =>
    obtain ⟨x₀,x₁,i,i₁,i₂,xi⟩ := ix
    obtain ⟨y₀,y₁,j,j₁,j₂,yj⟩ := iy
    simp only [stat, step]
    refine ⟨?_, max_witness ?_ ?_, max_witness ?_ (max_witness ?_ ?_)⟩
    · cases b
      · exact merge_reached (.inl rfl) x₀ y₀
      · exact ⟨_, .stop x y, price_cache q⟩
    · exact merge_reached (.inr (by decide)) x₁ y₀
    · exact merge_reached (.inr (by decide)) x₀ y₁
    · exact ⟨2, by decide, by decide, merge_reached (.inr (by decide)) x₁ y₁⟩
    · exact ⟨i+0, by omega, by omega, merge_reached (.inr (by omega)) xi y₀⟩
    · exact ⟨0+j, by omega, by omega, merge_reached (.inr (by omega)) x₀ yj⟩

theorem exact_limit (q) {h} (t : Tree h) (n : Nat) :
    (stat q t).peak ≤ n ↔
    ∀ i r, Visit t i r → 1 ≤ i → i ≤ 2 → charge q r ≤ n := by
  constructor
  · exact fun h _ _ v i j => Nat.le_trans ((upper q v).2.2 i j) h
  · intro h
    obtain ⟨i,lo,hi,r,v,eq⟩ := (exact_prices q t).2.2
    rw [← eq]
    exact h i r v lo hi


-- A request has one bit per leaf. The two directions below rule out
-- fictitious maxima and missing requests in the relational cost model.
inductive Request : Nat → Type where
  | tip (selected : Bool) : Request 0
  | both {h} (l r : Request h) : Request (h + 1)

def size {h} : Request h → Nat
  | .tip b => bit b
  | .both l r => size l + size r

def empty : (h : Nat) → Request h
  | 0 => .tip false
  | h+1 => .both (empty h) (empty h)

theorem empty_zero (h) : size (empty h) = 0 := by
  induction h with
  | zero => rfl
  | succ h ih => simp [empty, size, ih]

def bill {h} : Tree h → Request h → Bill
  | .word b, .tip s => if b && !s then cache else raw
  | .fork b x y, .both l r =>
    if b = true ∧ size l + size r = 0 then cache
    else combine (bill x l) (bill y r)

theorem request_visit {h} (t : Tree h) (s : Request h) :
    Visit t (size s) (bill t s) := by
  induction t with
  | word b =>
    cases s with
    | tip a =>
      cases b <;> cases a
      · exact .skipped
      · exact .picked false
      · exact .hit
      · exact .picked true
  | fork b x y l r =>
    cases s with
    | both a d =>
      rw [bill, size]
      split
      · next hit =>
        rw [hit.1, hit.2]
        exact .stop x y
      · next miss =>
        refine .descend ?_ (l a) (r d)
        cases b
        · exact .inl rfl
        · exact .inr (Nat.pos_of_ne_zero (fun z => miss ⟨rfl,z⟩))

theorem visit_request {h} {x : Tree h} {i r} (v : Visit x i r) :
    ∃ s : Request h, size s = i ∧ bill x s = r := by
  induction v with
  | picked b => exact ⟨.tip true, rfl, by cases b <;> rfl⟩
  | skipped => exact ⟨.tip false, rfl, rfl⟩
  | hit => exact ⟨.tip false, rfl, rfl⟩
  | stop x y => exact ⟨.both (empty _) (empty _), by simp [size, empty_zero],
      by simp [bill, empty_zero]⟩
  | descend go l d il id =>
    obtain ⟨a,e,f⟩ := il
    obtain ⟨b,i,j⟩ := id
    refine ⟨.both a b, by rw [size,e,i], ?_⟩
    rw [bill,e,i,f,j,if_neg]
    rintro ⟨u,z⟩
    rcases go with g | g
    · simp [g] at u
    · omega

theorem request_limit (q) {h} (t : Tree h) (n : Nat) :
    (stat q t).peak ≤ n ↔
    ∀ s : Request h, 1 ≤ size s → size s ≤ 2 → charge q (bill t s) ≤ n := by
  rw [exact_limit]
  constructor
  · exact fun a s => a _ _ (request_visit t s)
  · intro a i r v lo hi
    obtain ⟨s,rfl,rfl⟩ := visit_request v
    exact a s lo hi

-- Values play no role in the lower bound. These theorems justify the
-- upper bound's use of one pass, including a second value at the cursor.
section Evaluation
variable {W A : Type}

inductive Data (W A : Type) : Nat → Type where
  | tip (word : W) (stored : A) : Data W A 0
  | node {h} (stored : A) (l r : Data W A h) : Data W A (h+1)

variable (hash : W → A) (pair : A → A → A)

def full {h} : Data W A h → A
  | .tip w _ => hash w
  | .node _ l r => pair (full l) (full r)

def readRoot {h} : Tree h → Request h → Data W A h → A
  | .word b, .tip s, .tip w a => if b && !s then a else hash w
  | .fork b x y, .both l r, .node a v w =>
    if b = true ∧ size l + size r = 0 then a
    else pair (readRoot x l v) (readRoot y r w)

-- Only a stored value that is actually fetched has to agree.
def Agrees {h} : Tree h → Request h → Data W A h → Prop
  | .word b, .tip s, .tip w a => if b && !s then a = hash w else True
  | .fork b x y, .both l r, .node a v w =>
    if b = true ∧ size l + size r = 0 then a = pair (full hash pair v) (full hash pair w)
    else Agrees x l v ∧ Agrees y r w

theorem rebuild {h} {t : Tree h} {s : Request h} {d : Data W A h}
    (ok : Agrees hash pair t s d) : readRoot hash pair t s d = full hash pair d := by
  induction t with
  | word b =>
    cases s
    cases d
    simp only [readRoot, full, Agrees] at *
    split at ok <;> simp_all
  | fork b x y l r =>
    cases s
    cases d
    simp only [readRoot, full, Agrees] at *
    split
    · next h => exact (if_pos h).mp ok
    · next h =>
      rw [if_neg h] at ok
      rw [l ok.1, r ok.2]

-- A cursor designates one of the selected leaves.
inductive Cursor : {h : Nat} → Request h → Type where
  | here : Cursor (.tip true)
  | left {h} {l r : Request h} (c : Cursor l) : Cursor (.both l r)
  | right {h} {l r : Request h} (c : Cursor r) : Cursor (.both l r)

theorem selected {h} {s : Request h} (c : Cursor s) : 0 < size s := by
  induction c with
  | here => decide
  | _ => rw [size]; omega

def change (z : W) {h} {s : Request h} : Cursor s → Data W A h → Data W A h
  | .here, .tip _ a => .tip z a
  | .left c, .node a x y => .node a (change z c x) y
  | .right c, .node a x y => .node a x (change z c y)

-- The ordered sibling results from the first fold, starting at the top.
def trail {h} {s : Request h} : Cursor s → Tree h → Data W A h → List (Bool × A)
  | .here, .word _, .tip _ _ => []
  | @Cursor.left _ _ r c, .fork _ x y, .node _ v w =>
    (false, readRoot hash pair y r w) :: trail c x v
  | @Cursor.right _ l _ c, .fork _ x y, .node _ v w =>
    (true, readRoot hash pair x l v) :: trail c y w

def repeatRoot (z : W) : List (Bool × A) → A
  | [] => hash z
  | (false,a) :: p => pair (repeatRoot z p) a
  | (true,a) :: p => pair a (repeatRoot z p)

theorem trail_length {h} {s : Request h} (c : Cursor s) (t : Tree h) (d : Data W A h) :
    (trail hash pair c t d).length = h := by
  induction c <;> cases t <;> cases d <;> simp_all [trail]

theorem reuse {h} {s : Request h} (c : Cursor s) {t : Tree h} {d : Data W A h}
    (ok : Agrees hash pair t s d) (z : W) :
    repeatRoot hash pair z (trail hash pair c t d) = full hash pair (change z c d) := by
  induction c with
  | here => cases t; cases d; rfl
  | @left h l r c ih =>
    cases t with
    | fork b x y =>
      cases d
      have go : ¬ (b = true ∧ size l + size r = 0) := by have := selected c; omega
      rw [Agrees, if_neg go] at ok
      rw [trail, repeatRoot, change, full, ih ok.1, rebuild hash pair ok.2]
  | @right h l r c ih =>
    cases t with
    | fork b x y =>
      cases d
      have go : ¬ (b = true ∧ size l + size r = 0) := by have := selected c; omega
      rw [Agrees, if_neg go] at ok
      rw [trail, repeatRoot, change, full, ih ok.2, rebuild hash pair ok.1]

end Evaluation

-- Lower bounds need not be attainable. Their only job is coverage.
structure Box where
  slots : Nat
  read : Stat
  work : Stat
  deriving DecidableEq

def leaf (b : Bool) : Box := ⟨bit b, base bytes b, base units b⟩

def join (b : Bool) (x y : Box) : Box :=
  ⟨x.slots + y.slots + bit b, step bytes b x.read y.read, step units b x.work y.work⟩

def measure {h} (x : Tree h) : Box := ⟨count x, stat bytes x, stat units x⟩

theorem measure_fork {h} (x y : Tree h) (b) :
    measure (.fork b x y) = join b (measure x) (measure y) := by
  simp only [measure, join, count, stat]

def Under (x y : Stat) : Prop :=
  x.idle ≤ y.idle ∧ x.one ≤ y.one ∧ x.peak ≤ y.peak

def Lower (x y : Box) : Prop :=
  x.slots ≤ y.slots ∧ Under x.read y.read ∧ Under x.work y.work

theorem under_trans {a b c} (h : Under a b) (k : Under b c) : Under a c :=
  ⟨Nat.le_trans h.1 k.1, Nat.le_trans h.2.1 k.2.1, Nat.le_trans h.2.2 k.2.2⟩

theorem lower_trans {a b c} (h : Lower a b) (k : Lower b c) : Lower a c :=
  ⟨Nat.le_trans h.1 k.1, under_trans h.2.1 k.2.1, under_trans h.2.2 k.2.2⟩

theorem max_mono {a b c d : Nat} (x : a ≤ c) (y : b ≤ d) :
    max a b ≤ max c d := Nat.max_le.mpr ⟨from_left x, from_right y⟩

theorem under_step (q b) {x y u v} (l : Under x u) (r : Under y v) :
    Under (step q b x y) (step q b u v) := by
  rcases l with ⟨a, c, e⟩
  rcases r with ⟨d, f, g⟩
  refine ⟨?_, max_mono (Nat.add_le_add c d) (Nat.add_le_add a f),
    max_mono (Nat.add_le_add c f) (max_mono (Nat.add_le_add e d) (Nat.add_le_add a g))⟩
  cases b
  · exact Nat.add_le_add a d
  · exact Nat.le_refl _

theorem lower_join (b) {x y u v} (l : Lower x u) (r : Lower y v) :
    Lower (join b x y) (join b u v) :=
  ⟨Nat.add_le_add_right (Nat.add_le_add l.1 r.1) _,
   under_step bytes b l.2.1 r.2.1, under_step units b l.2.2 r.2.2⟩

structure Cap where
  read : Nat
  work : Option Nat

def Fits (k : Cap) (x : Box) : Prop :=
  x.read.peak ≤ k.read ∧ (∀ w, k.work = some w → x.work.peak ≤ w)

theorem fits_smaller {k x y} (f : Fits k y) (l : Lower x y) : Fits k x :=
  ⟨Nat.le_trans l.2.1.2.2 f.1, fun w e => Nat.le_trans l.2.2.2.2 (f.2 w e)⟩

theorem children_peak (q b) (x y : Stat) :
    x.peak ≤ (step q b x y).peak ∧ y.peak ≤ (step q b x y).peak :=
  ⟨from_right (from_left (Nat.le_add_right _ _)),
   from_right (from_right (Nat.le_add_left _ _))⟩

theorem children_fit {k b x y} (h : Fits k (join b x y)) : Fits k x ∧ Fits k y := by
  have m := children_peak bytes b x.read y.read
  have n := children_peak units b x.work y.work
  exact ⟨⟨Nat.le_trans m.1 h.1, fun w e => Nat.le_trans n.1 (h.2 w e)⟩,
         ⟨Nat.le_trans m.2 h.1, fun w e => Nat.le_trans n.2 (h.2 w e)⟩⟩

def underB (x y : Stat) : Bool := x.idle ≤ y.idle && x.one ≤ y.one && x.peak ≤ y.peak

def lowerB (x y : Box) : Bool :=
  x.slots ≤ y.slots && underB x.read y.read && underB x.work y.work

def fitsB (k : Cap) (x : Box) : Bool :=
  x.read.peak ≤ k.read && match k.work with
    | none => true
    | some w => decide (x.work.peak ≤ w)

theorem lowerB_iff (x y) : lowerB x y = true ↔ Lower x y := by
  simp [lowerB, underB, Lower, Under, and_assoc]

theorem fitsB_iff (k x) : fitsB k x = true ↔ Fits k x := by
  rcases k with ⟨a, _|w⟩ <;> simp [fitsB, Fits]

abbrev Row := List Box

def covered (k : Cap) (dst : Row) (z : Box) : Bool :=
  !fitsB k z || dst.any (fun w => lowerB w z)

def link (k : Cap) (src dst : Row) : Bool :=
  src.all fun x => src.all fun y =>
    covered k dst (join false x y) && covered k dst (join true x y)

def Valid (k : Cap) (h : Nat) (row : Row) :=
  ∀ t : Tree h, Fits k (measure t) → ∃ x ∈ row, Lower x (measure t)

def start := [leaf false, leaf true]

theorem valid_zero (k) : Valid k 0 start := by
  intro t _
  cases t with
  | word b =>
    refine ⟨leaf b, ?_, ?_⟩
    · cases b <;> simp [start]
    · simp [Lower, Under, measure, leaf, count, stat]

theorem link_ok {k src dst} (hc : link k src dst = true)
    {x y} (hx : x ∈ src) (hy : y ∈ src) (b)
    (hf : Fits k (join b x y)) : ∃ w ∈ dst, Lower w (join b x y) := by
  have h := List.all_eq_true.mp (List.all_eq_true.mp hc x hx) y hy
  have d : covered k dst (join b x y) = true := by
    cases b
    · exact (Bool.and_eq_true _ _ |>.mp h).1
    · exact (Bool.and_eq_true _ _ |>.mp h).2
  simpa [covered, (fitsB_iff _ _).mpr hf, List.any_eq_true, lowerB_iff] using d

theorem valid_next {k h src dst} (hs : Valid k h src)
    (hc : link k src dst = true) : Valid k (h + 1) dst := by
  intro t ht
  cases t with
  | fork b l r =>
    rw [measure_fork] at ht ⊢
    obtain ⟨fl,fr⟩ := children_fit ht
    obtain ⟨x,hx,lx⟩ := hs l fl
    obtain ⟨y,hy,ly⟩ := hs r fr
    have xy := lower_join b lx ly
    obtain ⟨w,hw,lw⟩ := link_ok hc hx hy b (fits_smaller ht xy)
    exact ⟨w,hw,lower_trans lw xy⟩

def chain (k : Cap) (goal : Row) (s : Row) : List Row → Bool
  | [] => link k s goal
  | t :: rest => link k s t && chain k goal t rest

theorem chain_sound {k h src dst} (hs : Valid k h src) {middle : List Row}
    (ok : chain k dst src middle = true) : Valid k (h + middle.length + 1) dst := by
  induction middle generalizing h src with
  | nil => exact valid_next hs ok
  | cons t rest ih =>
    simp only [chain, Bool.and_eq_true] at ok
    rw [List.length_cons, show h + (rest.length + 1) = h + 1 + rest.length by omega]
    exact ih (valid_next hs ok.1) ok.2

def readCap : Cap := ⟨66496, none⟩

def readGoal : Row :=
  [⟨263172, ⟨0, 0, 66496⟩, ⟨0, 0, 3070⟩⟩,
    ⟨263175, ⟨0, 0, 62496⟩, ⟨0, 0, 2945⟩⟩,
    ⟨263176, ⟨0, 0, 58432⟩, ⟨0, 0, 2818⟩⟩,
    ⟨263179, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩]

def readRows : List Row :=
  [[⟨0, ⟨66, 66, 66⟩, ⟨4, 4, 4⟩⟩,
    ⟨1, ⟨32, 66, 66⟩, ⟨1, 4, 4⟩⟩,
    ⟨2, ⟨64, 65, 66⟩, ⟨2, 3, 4⟩⟩,
    ⟨3, ⟨32, 65, 66⟩, ⟨1, 3, 4⟩⟩,
    ⟨7, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨132, 132, 132⟩, ⟨8, 8, 8⟩⟩,
    ⟨1, ⟨32, 132, 132⟩, ⟨1, 8, 8⟩⟩,
    ⟨2, ⟨64, 98, 132⟩, ⟨2, 5, 8⟩⟩,
    ⟨3, ⟨32, 98, 130⟩, ⟨1, 5, 6⟩⟩,
    ⟨6, ⟨64, 97, 130⟩, ⟨2, 4, 6⟩⟩,
    ⟨7, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨264, 264, 264⟩, ⟨16, 16, 16⟩⟩,
    ⟨1, ⟨32, 264, 264⟩, ⟨1, 16, 16⟩⟩,
    ⟨2, ⟨64, 164, 264⟩, ⟨2, 9, 16⟩⟩,
    ⟨3, ⟨32, 164, 230⟩, ⟨1, 9, 13⟩⟩,
    ⟨4, ⟨64, 130, 196⟩, ⟨2, 6, 10⟩⟩,
    ⟨5, ⟨32, 162, 196⟩, ⟨1, 7, 10⟩⟩,
    ⟨7, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨528, 528, 528⟩, ⟨32, 32, 32⟩⟩,
    ⟨1, ⟨32, 528, 528⟩, ⟨1, 32, 32⟩⟩,
    ⟨2, ⟨64, 296, 528⟩, ⟨2, 17, 32⟩⟩,
    ⟨3, ⟨32, 296, 428⟩, ⟨1, 17, 25⟩⟩,
    ⟨4, ⟨64, 196, 328⟩, ⟨2, 10, 18⟩⟩,
    ⟨5, ⟨32, 228, 328⟩, ⟨1, 11, 18⟩⟩,
    ⟨7, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨1056, 1056, 1056⟩, ⟨64, 64, 64⟩⟩,
    ⟨1, ⟨32, 1056, 1056⟩, ⟨1, 64, 64⟩⟩,
    ⟨2, ⟨64, 560, 1056⟩, ⟨2, 33, 64⟩⟩,
    ⟨3, ⟨32, 560, 824⟩, ⟨1, 33, 49⟩⟩,
    ⟨4, ⟨64, 328, 592⟩, ⟨2, 18, 34⟩⟩,
    ⟨5, ⟨32, 360, 592⟩, ⟨1, 19, 34⟩⟩,
    ⟨7, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨2112, 2112, 2112⟩, ⟨128, 128, 128⟩⟩,
    ⟨1, ⟨32, 2112, 2112⟩, ⟨1, 128, 128⟩⟩,
    ⟨2, ⟨64, 1088, 2112⟩, ⟨2, 65, 128⟩⟩,
    ⟨3, ⟨32, 1088, 1616⟩, ⟨1, 65, 97⟩⟩,
    ⟨4, ⟨64, 592, 1120⟩, ⟨2, 34, 66⟩⟩,
    ⟨5, ⟨32, 624, 1120⟩, ⟨1, 35, 66⟩⟩,
    ⟨7, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨4224, 4224, 4224⟩, ⟨256, 256, 256⟩⟩,
    ⟨1, ⟨32, 4224, 4224⟩, ⟨1, 256, 256⟩⟩,
    ⟨2, ⟨64, 2144, 4224⟩, ⟨2, 129, 256⟩⟩,
    ⟨3, ⟨32, 2144, 3200⟩, ⟨1, 129, 193⟩⟩,
    ⟨4, ⟨64, 1120, 2176⟩, ⟨2, 66, 130⟩⟩,
    ⟨5, ⟨32, 1152, 2176⟩, ⟨1, 67, 130⟩⟩,
    ⟨7, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨8448, 8448, 8448⟩, ⟨512, 512, 512⟩⟩,
    ⟨1, ⟨32, 8448, 8448⟩, ⟨1, 512, 512⟩⟩,
    ⟨2, ⟨64, 4256, 8448⟩, ⟨2, 257, 512⟩⟩,
    ⟨3, ⟨32, 4256, 6368⟩, ⟨1, 257, 385⟩⟩,
    ⟨4, ⟨64, 2176, 4288⟩, ⟨2, 130, 258⟩⟩,
    ⟨5, ⟨32, 2208, 4288⟩, ⟨1, 131, 258⟩⟩,
    ⟨7, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨16896, 16896, 16896⟩, ⟨1024, 1024, 1024⟩⟩,
    ⟨1, ⟨32, 16896, 16896⟩, ⟨1, 1024, 1024⟩⟩,
    ⟨2, ⟨64, 8480, 16896⟩, ⟨2, 513, 1024⟩⟩,
    ⟨3, ⟨32, 8480, 12704⟩, ⟨1, 513, 769⟩⟩,
    ⟨4, ⟨64, 4288, 8512⟩, ⟨2, 258, 514⟩⟩,
    ⟨5, ⟨32, 4320, 8512⟩, ⟨1, 259, 514⟩⟩,
    ⟨7, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨33792, 33792, 33792⟩, ⟨2048, 2048, 2048⟩⟩,
    ⟨1, ⟨32, 33792, 33792⟩, ⟨1, 2048, 2048⟩⟩,
    ⟨2, ⟨64, 16928, 33792⟩, ⟨2, 1025, 2048⟩⟩,
    ⟨3, ⟨32, 16928, 25376⟩, ⟨1, 1025, 1537⟩⟩,
    ⟨4, ⟨128, 8544, 16960⟩, ⟨4, 515, 1026⟩⟩,
    ⟨5, ⟨32, 8544, 16960⟩, ⟨1, 515, 1026⟩⟩,
    ⟨6, ⟨64, 8512, 16960⟩, ⟨2, 514, 1026⟩⟩,
    ⟨7, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨3, ⟨96, 33856, 50720⟩, ⟨3, 2050, 3073⟩⟩,
    ⟨4, ⟨32, 33824, 50720⟩, ⟨1, 2049, 3073⟩⟩,
    ⟨4, ⟨128, 16992, 33856⟩, ⟨4, 1027, 2050⟩⟩,
    ⟨5, ⟨32, 16992, 33856⟩, ⟨1, 1027, 2050⟩⟩,
    ⟨6, ⟨64, 16960, 33856⟩, ⟨2, 1026, 2050⟩⟩,
    ⟨7, ⟨32, 16960, 25504⟩, ⟨1, 1026, 1541⟩⟩,
    ⟨8, ⟨32, 8672, 17088⟩, ⟨1, 519, 1030⟩⟩,
    ⟨10, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨7, ⟨224, 33984, 50848⟩, ⟨7, 2054, 3077⟩⟩,
    ⟨8, ⟨32, 33888, 50848⟩, ⟨1, 2051, 3077⟩⟩,
    ⟨8, ⟨256, 17120, 33984⟩, ⟨8, 1031, 2054⟩⟩,
    ⟨9, ⟨32, 17120, 33984⟩, ⟨1, 1031, 2054⟩⟩,
    ⟨10, ⟨64, 17024, 33984⟩, ⟨2, 1028, 2054⟩⟩,
    ⟨11, ⟨32, 17024, 33888⟩, ⟨1, 1028, 2051⟩⟩,
    ⟨14, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨15, ⟨480, 34240, 51104⟩, ⟨15, 2062, 3085⟩⟩,
    ⟨16, ⟨32, 34016, 51104⟩, ⟨1, 2055, 3085⟩⟩,
    ⟨16, ⟨512, 17376, 34240⟩, ⟨16, 1039, 2062⟩⟩,
    ⟨17, ⟨32, 17376, 34240⟩, ⟨1, 1039, 2062⟩⟩,
    ⟨18, ⟨64, 17152, 34240⟩, ⟨2, 1032, 2062⟩⟩,
    ⟨19, ⟨32, 17152, 34144⟩, ⟨1, 1032, 2059⟩⟩,
    ⟨20, ⟨32, 17088, 34048⟩, ⟨1, 1030, 2056⟩⟩,
    ⟨22, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨31, ⟨992, 34752, 51616⟩, ⟨31, 2078, 3101⟩⟩,
    ⟨32, ⟨32, 34272, 51616⟩, ⟨1, 2063, 3101⟩⟩,
    ⟨32, ⟨1024, 17888, 34752⟩, ⟨32, 1055, 2078⟩⟩,
    ⟨33, ⟨32, 17888, 34752⟩, ⟨1, 1055, 2078⟩⟩,
    ⟨34, ⟨64, 17408, 34752⟩, ⟨2, 1040, 2078⟩⟩,
    ⟨35, ⟨32, 17408, 34528⟩, ⟨1, 1040, 2071⟩⟩,
    ⟨36, ⟨32, 17216, 34304⟩, ⟨1, 1034, 2064⟩⟩,
    ⟨38, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨63, ⟨2016, 35776, 52640⟩, ⟨63, 2110, 3133⟩⟩,
    ⟨64, ⟨32, 34784, 52640⟩, ⟨1, 2079, 3133⟩⟩,
    ⟨64, ⟨2048, 18912, 35776⟩, ⟨64, 1087, 2110⟩⟩,
    ⟨65, ⟨32, 18912, 35776⟩, ⟨1, 1087, 2110⟩⟩,
    ⟨66, ⟨64, 17920, 35776⟩, ⟨2, 1056, 2110⟩⟩,
    ⟨67, ⟨32, 17920, 35296⟩, ⟨1, 1056, 2095⟩⟩,
    ⟨68, ⟨32, 17472, 34816⟩, ⟨1, 1042, 2080⟩⟩,
    ⟨70, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨127, ⟨4064, 37824, 54688⟩, ⟨127, 2174, 3197⟩⟩,
    ⟨128, ⟨32, 35808, 54688⟩, ⟨1, 2111, 3197⟩⟩,
    ⟨128, ⟨4096, 20960, 37824⟩, ⟨128, 1151, 2174⟩⟩,
    ⟨129, ⟨32, 20960, 37824⟩, ⟨1, 1151, 2174⟩⟩,
    ⟨130, ⟨64, 18944, 37824⟩, ⟨2, 1088, 2174⟩⟩,
    ⟨131, ⟨32, 18944, 36832⟩, ⟨1, 1088, 2143⟩⟩,
    ⟨132, ⟨32, 17984, 35840⟩, ⟨1, 1058, 2112⟩⟩,
    ⟨134, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨255, ⟨32, 41920, 58784⟩, ⟨1, 2302, 3325⟩⟩,
    ⟨256, ⟨4096, 37856, 58784⟩, ⟨128, 2175, 3325⟩⟩,
    ⟨256, ⟨8192, 25056, 41920⟩, ⟨256, 1279, 2302⟩⟩,
    ⟨257, ⟨32, 25056, 41920⟩, ⟨1, 1279, 2302⟩⟩,
    ⟨258, ⟨64, 20992, 41920⟩, ⟨2, 1152, 2302⟩⟩,
    ⟨259, ⟨32, 20992, 39904⟩, ⟨1, 1152, 2239⟩⟩,
    ⟨260, ⟨32, 19008, 37888⟩, ⟨1, 1090, 2176⟩⟩,
    ⟨262, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨512, ⟨16384, 33248, 50112⟩, ⟨512, 1535, 2558⟩⟩,
    ⟨513, ⟨32, 33248, 50112⟩, ⟨1, 1535, 2558⟩⟩,
    ⟨514, ⟨64, 25088, 50112⟩, ⟨2, 1280, 2558⟩⟩,
    ⟨515, ⟨32, 25088, 46048⟩, ⟨1, 1280, 2431⟩⟩,
    ⟨516, ⟨64, 21024, 41920⟩, ⟨2, 1153, 2302⟩⟩,
    ⟨517, ⟨32, 21056, 41984⟩, ⟨1, 1154, 2304⟩⟩,
    ⟨519, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨1024, ⟨32768, 49632, 66496⟩, ⟨1024, 2047, 3070⟩⟩,
    ⟨1025, ⟨32, 49632, 66496⟩, ⟨1, 2047, 3070⟩⟩,
    ⟨1026, ⟨32, 33280, 66496⟩, ⟨1, 1536, 3070⟩⟩,
    ⟨1027, ⟨96, 33312, 58336⟩, ⟨3, 1537, 2815⟩⟩,
    ⟨1028, ⟨32, 33280, 58336⟩, ⟨1, 1536, 2815⟩⟩,
    ⟨1028, ⟨128, 25152, 50176⟩, ⟨4, 1282, 2560⟩⟩,
    ⟨1029, ⟨32, 25152, 50176⟩, ⟨1, 1282, 2560⟩⟩,
    ⟨1030, ⟨64, 25120, 50176⟩, ⟨2, 1281, 2560⟩⟩,
    ⟨1031, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨2055, ⟨224, 33440, 58464⟩, ⟨7, 1541, 2819⟩⟩,
    ⟨2056, ⟨32, 33344, 58464⟩, ⟨1, 1538, 2819⟩⟩,
    ⟨2056, ⟨256, 25280, 50304⟩, ⟨8, 1286, 2564⟩⟩,
    ⟨2057, ⟨32, 25280, 50304⟩, ⟨1, 1286, 2564⟩⟩,
    ⟨2058, ⟨64, 25184, 50304⟩, ⟨2, 1283, 2564⟩⟩,
    ⟨2059, ⟨32, 25184, 50304⟩, ⟨1, 1283, 2564⟩⟩,
    ⟨2059, ⟨64, 25120, 50176⟩, ⟨2, 1281, 2560⟩⟩,
    ⟨2060, ⟨32, 25152, 50176⟩, ⟨1, 1282, 2560⟩⟩,
    ⟨2062, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨4111, ⟨480, 33696, 58720⟩, ⟨15, 1549, 2827⟩⟩,
    ⟨4112, ⟨32, 33472, 58720⟩, ⟨1, 1542, 2827⟩⟩,
    ⟨4112, ⟨512, 25536, 50560⟩, ⟨16, 1294, 2572⟩⟩,
    ⟨4113, ⟨32, 25536, 50560⟩, ⟨1, 1294, 2572⟩⟩,
    ⟨4114, ⟨64, 25312, 50560⟩, ⟨2, 1287, 2572⟩⟩,
    ⟨4115, ⟨32, 25312, 50432⟩, ⟨1, 1287, 2568⟩⟩,
    ⟨4116, ⟨32, 25248, 50368⟩, ⟨1, 1285, 2566⟩⟩,
    ⟨4118, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨8223, ⟨992, 34208, 59232⟩, ⟨31, 1565, 2843⟩⟩,
    ⟨8224, ⟨32, 33728, 59232⟩, ⟨1, 1550, 2843⟩⟩,
    ⟨8224, ⟨1024, 26048, 51072⟩, ⟨32, 1310, 2588⟩⟩,
    ⟨8225, ⟨32, 26048, 51072⟩, ⟨1, 1310, 2588⟩⟩,
    ⟨8226, ⟨64, 25568, 51072⟩, ⟨2, 1295, 2588⟩⟩,
    ⟨8227, ⟨32, 25568, 50848⟩, ⟨1, 1295, 2581⟩⟩,
    ⟨8228, ⟨32, 25376, 50624⟩, ⟨1, 1289, 2574⟩⟩,
    ⟨8230, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨16447, ⟨2016, 35232, 60256⟩, ⟨63, 1597, 2875⟩⟩,
    ⟨16448, ⟨32, 34240, 60256⟩, ⟨1, 1566, 2875⟩⟩,
    ⟨16448, ⟨2048, 27072, 52096⟩, ⟨64, 1342, 2620⟩⟩,
    ⟨16449, ⟨32, 27072, 52096⟩, ⟨1, 1342, 2620⟩⟩,
    ⟨16450, ⟨64, 26080, 52096⟩, ⟨2, 1311, 2620⟩⟩,
    ⟨16451, ⟨32, 26080, 51616⟩, ⟨1, 1311, 2605⟩⟩,
    ⟨16452, ⟨32, 25632, 51136⟩, ⟨1, 1297, 2590⟩⟩,
    ⟨16454, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨32895, ⟨4064, 37280, 62304⟩, ⟨127, 1661, 2939⟩⟩,
    ⟨32896, ⟨32, 35264, 62304⟩, ⟨1, 1598, 2939⟩⟩,
    ⟨32896, ⟨4096, 29120, 54144⟩, ⟨128, 1406, 2684⟩⟩,
    ⟨32897, ⟨32, 29120, 54144⟩, ⟨1, 1406, 2684⟩⟩,
    ⟨32898, ⟨64, 27104, 54144⟩, ⟨2, 1343, 2684⟩⟩,
    ⟨32899, ⟨32, 27104, 53152⟩, ⟨1, 1343, 2653⟩⟩,
    ⟨32900, ⟨32, 26144, 52160⟩, ⟨1, 1313, 2622⟩⟩,
    ⟨32902, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨65791, ⟨32, 41376, 66400⟩, ⟨1, 1789, 3067⟩⟩,
    ⟨65792, ⟨4096, 37312, 66400⟩, ⟨128, 1662, 3067⟩⟩,
    ⟨65792, ⟨8192, 33216, 58240⟩, ⟨256, 1534, 2812⟩⟩,
    ⟨65793, ⟨32, 33216, 58240⟩, ⟨1, 1534, 2812⟩⟩,
    ⟨65794, ⟨64, 29152, 58240⟩, ⟨2, 1407, 2812⟩⟩,
    ⟨65795, ⟨32, 29152, 56224⟩, ⟨1, 1407, 2749⟩⟩,
    ⟨65796, ⟨128, 27168, 54208⟩, ⟨4, 1345, 2686⟩⟩,
    ⟨65797, ⟨32, 27168, 54208⟩, ⟨1, 1345, 2686⟩⟩,
    ⟨65798, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨131584, ⟨32, 41408, 66432⟩, ⟨1, 1790, 3068⟩⟩,
    ⟨131586, ⟨64, 33248, 66432⟩, ⟨2, 1535, 3068⟩⟩,
    ⟨131587, ⟨32, 33248, 62368⟩, ⟨1, 1535, 2941⟩⟩,
    ⟨131588, ⟨128, 29216, 58240⟩, ⟨4, 1409, 2812⟩⟩,
    ⟨131589, ⟨32, 29216, 58304⟩, ⟨1, 1409, 2814⟩⟩,
    ⟨131590, ⟨64, 29184, 58304⟩, ⟨2, 1408, 2814⟩⟩,
    ⟨131591, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩]]

set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
theorem read_chain : chain readCap readGoal start readRows = true := by
  decide +kernel

theorem read_valid : Valid readCap 27 readGoal :=
  chain_sound (valid_zero readCap) read_chain

def jointCap : Cap := ⟨71676, some 4069⟩

def jointGoal : Row :=
  [⟨262664, ⟨0, 0, 70720⟩, ⟨0, 0, 3202⟩⟩,
    ⟨262667, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩]

def jointRows : List Row :=
  [[⟨0, ⟨66, 66, 66⟩, ⟨4, 4, 4⟩⟩,
    ⟨1, ⟨32, 66, 66⟩, ⟨1, 4, 4⟩⟩,
    ⟨2, ⟨64, 65, 66⟩, ⟨2, 3, 4⟩⟩,
    ⟨3, ⟨32, 65, 66⟩, ⟨1, 3, 4⟩⟩,
    ⟨5, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨132, 132, 132⟩, ⟨8, 8, 8⟩⟩,
    ⟨1, ⟨32, 132, 132⟩, ⟨1, 8, 8⟩⟩,
    ⟨2, ⟨64, 98, 132⟩, ⟨2, 5, 8⟩⟩,
    ⟨3, ⟨32, 98, 130⟩, ⟨1, 5, 6⟩⟩,
    ⟨5, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨264, 264, 264⟩, ⟨16, 16, 16⟩⟩,
    ⟨1, ⟨32, 264, 264⟩, ⟨1, 16, 16⟩⟩,
    ⟨2, ⟨64, 164, 264⟩, ⟨2, 9, 16⟩⟩,
    ⟨3, ⟨32, 164, 230⟩, ⟨1, 9, 13⟩⟩,
    ⟨4, ⟨128, 162, 196⟩, ⟨4, 7, 10⟩⟩,
    ⟨5, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨528, 528, 528⟩, ⟨32, 32, 32⟩⟩,
    ⟨1, ⟨32, 528, 528⟩, ⟨1, 32, 32⟩⟩,
    ⟨2, ⟨64, 296, 528⟩, ⟨2, 17, 32⟩⟩,
    ⟨3, ⟨32, 296, 428⟩, ⟨1, 17, 25⟩⟩,
    ⟨4, ⟨128, 228, 328⟩, ⟨4, 11, 18⟩⟩,
    ⟨5, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨1056, 1056, 1056⟩, ⟨64, 64, 64⟩⟩,
    ⟨1, ⟨32, 1056, 1056⟩, ⟨1, 64, 64⟩⟩,
    ⟨2, ⟨64, 560, 1056⟩, ⟨2, 33, 64⟩⟩,
    ⟨3, ⟨32, 560, 824⟩, ⟨1, 33, 49⟩⟩,
    ⟨4, ⟨128, 360, 592⟩, ⟨4, 19, 34⟩⟩,
    ⟨5, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨2112, 2112, 2112⟩, ⟨128, 128, 128⟩⟩,
    ⟨1, ⟨32, 2112, 2112⟩, ⟨1, 128, 128⟩⟩,
    ⟨2, ⟨64, 1088, 2112⟩, ⟨2, 65, 128⟩⟩,
    ⟨3, ⟨32, 1088, 1616⟩, ⟨1, 65, 97⟩⟩,
    ⟨4, ⟨128, 624, 1120⟩, ⟨4, 35, 66⟩⟩,
    ⟨5, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨4224, 4224, 4224⟩, ⟨256, 256, 256⟩⟩,
    ⟨1, ⟨32, 4224, 4224⟩, ⟨1, 256, 256⟩⟩,
    ⟨2, ⟨64, 2144, 4224⟩, ⟨2, 129, 256⟩⟩,
    ⟨3, ⟨32, 2144, 3200⟩, ⟨1, 129, 193⟩⟩,
    ⟨4, ⟨128, 1152, 2176⟩, ⟨4, 67, 130⟩⟩,
    ⟨5, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨8448, 8448, 8448⟩, ⟨512, 512, 512⟩⟩,
    ⟨1, ⟨32, 8448, 8448⟩, ⟨1, 512, 512⟩⟩,
    ⟨2, ⟨64, 4256, 8448⟩, ⟨2, 257, 512⟩⟩,
    ⟨3, ⟨32, 4256, 6368⟩, ⟨1, 257, 385⟩⟩,
    ⟨4, ⟨128, 2208, 4288⟩, ⟨4, 131, 258⟩⟩,
    ⟨5, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨16896, 16896, 16896⟩, ⟨1024, 1024, 1024⟩⟩,
    ⟨1, ⟨32, 16896, 16896⟩, ⟨1, 1024, 1024⟩⟩,
    ⟨2, ⟨64, 8480, 16896⟩, ⟨2, 513, 1024⟩⟩,
    ⟨3, ⟨32, 8480, 12704⟩, ⟨1, 513, 769⟩⟩,
    ⟨4, ⟨128, 4320, 8512⟩, ⟨4, 259, 514⟩⟩,
    ⟨5, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨0, ⟨33792, 33792, 33792⟩, ⟨2048, 2048, 2048⟩⟩,
    ⟨1, ⟨32, 33792, 33792⟩, ⟨1, 2048, 2048⟩⟩,
    ⟨2, ⟨64, 16928, 33792⟩, ⟨2, 1025, 2048⟩⟩,
    ⟨3, ⟨32, 16928, 25376⟩, ⟨1, 1025, 1537⟩⟩,
    ⟨4, ⟨128, 8544, 16960⟩, ⟨4, 515, 1026⟩⟩,
    ⟨5, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨3, ⟨96, 33856, 50720⟩, ⟨3, 2050, 3073⟩⟩,
    ⟨4, ⟨32, 33824, 50720⟩, ⟨1, 2049, 3073⟩⟩,
    ⟨4, ⟨128, 16992, 33856⟩, ⟨4, 1027, 2050⟩⟩,
    ⟨5, ⟨32, 16992, 25504⟩, ⟨1, 1027, 1541⟩⟩,
    ⟨6, ⟨32, 16960, 33856⟩, ⟨1, 1026, 2050⟩⟩,
    ⟨7, ⟨64, 16928, 33792⟩, ⟨2, 1025, 2048⟩⟩,
    ⟨8, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨7, ⟨224, 33984, 50848⟩, ⟨7, 2054, 3077⟩⟩,
    ⟨8, ⟨32, 33888, 50848⟩, ⟨1, 2051, 3077⟩⟩,
    ⟨8, ⟨256, 17120, 33984⟩, ⟨8, 1031, 2054⟩⟩,
    ⟨9, ⟨32, 17120, 33984⟩, ⟨1, 1031, 2054⟩⟩,
    ⟨10, ⟨64, 17024, 33984⟩, ⟨2, 1028, 2054⟩⟩,
    ⟨11, ⟨32, 17024, 33920⟩, ⟨1, 1028, 2052⟩⟩,
    ⟨12, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨15, ⟨480, 34240, 51104⟩, ⟨15, 2062, 3085⟩⟩,
    ⟨16, ⟨32, 34016, 51104⟩, ⟨1, 2055, 3085⟩⟩,
    ⟨16, ⟨512, 17376, 34240⟩, ⟨16, 1039, 2062⟩⟩,
    ⟨17, ⟨32, 17376, 34240⟩, ⟨1, 1039, 2062⟩⟩,
    ⟨18, ⟨32, 17152, 34240⟩, ⟨1, 1032, 2062⟩⟩,
    ⟨19, ⟨96, 17184, 34144⟩, ⟨3, 1033, 2059⟩⟩,
    ⟨20, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨31, ⟨992, 34752, 51616⟩, ⟨31, 2078, 3101⟩⟩,
    ⟨32, ⟨32, 34272, 51616⟩, ⟨1, 2063, 3101⟩⟩,
    ⟨32, ⟨1024, 17888, 34752⟩, ⟨32, 1055, 2078⟩⟩,
    ⟨33, ⟨32, 17888, 34752⟩, ⟨1, 1055, 2078⟩⟩,
    ⟨34, ⟨64, 17408, 34752⟩, ⟨2, 1040, 2078⟩⟩,
    ⟨35, ⟨32, 17408, 34528⟩, ⟨1, 1040, 2071⟩⟩,
    ⟨36, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨63, ⟨2016, 35776, 52640⟩, ⟨63, 2110, 3133⟩⟩,
    ⟨64, ⟨32, 34784, 52640⟩, ⟨1, 2079, 3133⟩⟩,
    ⟨64, ⟨2048, 18912, 35776⟩, ⟨64, 1087, 2110⟩⟩,
    ⟨65, ⟨32, 18912, 35776⟩, ⟨1, 1087, 2110⟩⟩,
    ⟨66, ⟨32, 17920, 35776⟩, ⟨1, 1056, 2110⟩⟩,
    ⟨67, ⟨96, 17952, 35296⟩, ⟨3, 1057, 2095⟩⟩,
    ⟨68, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨127, ⟨4064, 37824, 54688⟩, ⟨127, 2174, 3197⟩⟩,
    ⟨128, ⟨32, 35808, 54688⟩, ⟨1, 2111, 3197⟩⟩,
    ⟨128, ⟨4096, 20960, 37824⟩, ⟨128, 1151, 2174⟩⟩,
    ⟨129, ⟨32, 20960, 37824⟩, ⟨1, 1151, 2174⟩⟩,
    ⟨130, ⟨64, 18944, 37824⟩, ⟨2, 1088, 2174⟩⟩,
    ⟨131, ⟨32, 18944, 36832⟩, ⟨1, 1088, 2143⟩⟩,
    ⟨132, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨255, ⟨8160, 41920, 58784⟩, ⟨255, 2302, 3325⟩⟩,
    ⟨256, ⟨32, 37856, 58784⟩, ⟨1, 2175, 3325⟩⟩,
    ⟨256, ⟨8192, 25056, 41920⟩, ⟨256, 1279, 2302⟩⟩,
    ⟨257, ⟨32, 25056, 41920⟩, ⟨1, 1279, 2302⟩⟩,
    ⟨258, ⟨32, 20992, 41920⟩, ⟨1, 1152, 2302⟩⟩,
    ⟨259, ⟨96, 21024, 39904⟩, ⟨3, 1153, 2239⟩⟩,
    ⟨260, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨511, ⟨32, 50112, 66976⟩, ⟨1, 2558, 3581⟩⟩,
    ⟨512, ⟨8192, 41952, 66976⟩, ⟨256, 2303, 3581⟩⟩,
    ⟨512, ⟨16384, 33248, 50112⟩, ⟨512, 1535, 2558⟩⟩,
    ⟨513, ⟨32, 33248, 50112⟩, ⟨1, 1535, 2558⟩⟩,
    ⟨514, ⟨64, 25088, 50112⟩, ⟨2, 1280, 2558⟩⟩,
    ⟨515, ⟨32, 25088, 46048⟩, ⟨1, 1280, 2431⟩⟩,
    ⟨516, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨1024, ⟨32, 49632, 66496⟩, ⟨1, 2047, 3070⟩⟩,
    ⟨1026, ⟨64, 33280, 66496⟩, ⟨2, 1536, 3070⟩⟩,
    ⟨1027, ⟨32, 33280, 58336⟩, ⟨1, 1536, 2815⟩⟩,
    ⟨1028, ⟨128, 25152, 50112⟩, ⟨4, 1282, 2558⟩⟩,
    ⟨1029, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨2052, ⟨128, 33344, 66560⟩, ⟨4, 1538, 3072⟩⟩,
    ⟨2053, ⟨32, 33344, 58464⟩, ⟨1, 1538, 2819⟩⟩,
    ⟨2054, ⟨64, 33312, 66560⟩, ⟨2, 1537, 3072⟩⟩,
    ⟨2055, ⟨32, 33280, 58336⟩, ⟨1, 1536, 2815⟩⟩,
    ⟨2056, ⟨256, 25280, 50304⟩, ⟨8, 1286, 2564⟩⟩,
    ⟨2057, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨4104, ⟨256, 33472, 66688⟩, ⟨8, 1542, 3076⟩⟩,
    ⟨4105, ⟨32, 33472, 66688⟩, ⟨1, 1542, 3076⟩⟩,
    ⟨4106, ⟨64, 33376, 66688⟩, ⟨2, 1539, 3076⟩⟩,
    ⟨4107, ⟨32, 33376, 66624⟩, ⟨1, 1539, 3074⟩⟩,
    ⟨4109, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨8208, ⟨512, 33728, 66944⟩, ⟨16, 1550, 3084⟩⟩,
    ⟨8209, ⟨32, 33728, 66944⟩, ⟨1, 1550, 3084⟩⟩,
    ⟨8210, ⟨64, 33504, 66944⟩, ⟨2, 1543, 3084⟩⟩,
    ⟨8211, ⟨32, 33504, 66848⟩, ⟨1, 1543, 3081⟩⟩,
    ⟨8212, ⟨128, 33440, 66752⟩, ⟨4, 1541, 3078⟩⟩,
    ⟨8213, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨16416, ⟨1024, 34240, 67456⟩, ⟨32, 1566, 3100⟩⟩,
    ⟨16417, ⟨32, 34240, 67456⟩, ⟨1, 1566, 3100⟩⟩,
    ⟨16418, ⟨64, 33760, 67456⟩, ⟨2, 1551, 3100⟩⟩,
    ⟨16419, ⟨32, 33760, 67232⟩, ⟨1, 1551, 3093⟩⟩,
    ⟨16420, ⟨128, 33568, 67008⟩, ⟨4, 1545, 3086⟩⟩,
    ⟨16421, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨32832, ⟨2048, 35264, 68480⟩, ⟨64, 1598, 3132⟩⟩,
    ⟨32833, ⟨32, 35264, 68480⟩, ⟨1, 1598, 3132⟩⟩,
    ⟨32834, ⟨64, 34272, 68480⟩, ⟨2, 1567, 3132⟩⟩,
    ⟨32835, ⟨32, 34272, 68000⟩, ⟨1, 1567, 3117⟩⟩,
    ⟨32836, ⟨128, 33824, 67520⟩, ⟨4, 1553, 3102⟩⟩,
    ⟨32837, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨65664, ⟨32, 37312, 70528⟩, ⟨1, 1662, 3196⟩⟩,
    ⟨65666, ⟨64, 35296, 70528⟩, ⟨2, 1599, 3196⟩⟩,
    ⟨65667, ⟨32, 35296, 69536⟩, ⟨1, 1599, 3165⟩⟩,
    ⟨65668, ⟨128, 34336, 68544⟩, ⟨4, 1569, 3134⟩⟩,
    ⟨65669, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩],
   [⟨131332, ⟨128, 35360, 70592⟩, ⟨4, 1601, 3198⟩⟩,
    ⟨131333, ⟨32, 35360, 70528⟩, ⟨1, 1601, 3196⟩⟩,
    ⟨131334, ⟨64, 35328, 70592⟩, ⟨2, 1600, 3198⟩⟩,
    ⟨131335, ⟨0, 0, 0⟩, ⟨0, 0, 0⟩⟩]]

set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
theorem joint_chain : chain jointCap jointGoal start jointRows = true := by
  decide +kernel

theorem joint_valid : Valid jointCap 27 jointGoal :=
  chain_sound (valid_zero jointCap) joint_chain

-- The host stores 32 bytes per digest and reads the cursor once.
-- Reserve h+1 hashes for another value at one requested leaf. Units
-- already equal the number of hash calls for the first fold plus one.
def space {h} (x : Tree h) := 32 * count x
def traffic {h} (x : Tree h) := (stat bytes x).peak + 4
def calls {h} (x : Tree h) := (stat units x).peak + h

def Meets {h} (x : Tree h) (c r w : Nat) :=
  space x ≤ c ∧ traffic x ≤ r ∧ calls x ≤ w

theorem logical_account {h} (x : Tree h) (c r w : Nat) :
    Meets x c r w ↔ 32 * count x ≤ c ∧
      ∀ i b, Visit x i b → 1 ≤ i → i ≤ 2 →
        33 * b.words + 32 * b.digests + 4 ≤ r ∧ b.hashes + (h + 1) ≤ w := by
  constructor
  · rintro ⟨m,d,j⟩
    refine ⟨m, ?_⟩
    intro i b v lo hi
    have l := (upper bytes v).2.2 lo hi
    have n := (upper units v).2.2 lo hi
    rw [work_account v] at n
    simp only [traffic, calls, charge, bytes] at l d j
    omega
  · rintro ⟨m,a⟩
    refine ⟨m, ?_, ?_⟩
    · obtain ⟨i,lo,hi,b,v,e⟩ := (exact_prices bytes x).2.2
      rw [traffic, ← e]
      exact (a i b v lo hi).1
    · obtain ⟨i,lo,hi,b,v,e⟩ := (exact_prices units x).2.2
      rw [calls, ← e, work_account v]
      have k := (a i b v lo hi).2
      omega

-- A band is a range of budgets. The point lists below describe
-- all feasible triples in each band, with all three resources counted.
theorem read_lower (x : Tree 27) (small : space x < 8421728) (d : traffic x ≤ 66500) :
    (8421504 ≤ space x ∧ 66500 ≤ traffic x ∧ 3097 ≤ calls x) ∨
    (8421600 ≤ space x ∧ 62500 ≤ traffic x ∧ 2972 ≤ calls x) ∨
    (8421632 ≤ space x ∧ 58436 ≤ traffic x ∧ 2845 ≤ calls x) := by
  have h : Fits readCap (measure x) := by
    simp only [traffic] at d
    simp [Fits, readCap, measure]
    omega
  obtain ⟨a,mem,l⟩ := read_valid x h
  simp only [readGoal, List.mem_cons, List.not_mem_nil, or_false] at mem
  simp only [space, traffic, calls] at *
  rcases mem with rfl | rfl | rfl | rfl <;>
    simp only [Lower, Under, measure] at l <;> omega

theorem joint_lower (x : Tree 27) (small : space x < 8405344)
    (d : traffic x ≤ 71680) (j : calls x ≤ 4096) :
    8405248 ≤ space x ∧ 70724 ≤ traffic x ∧ 3229 ≤ calls x := by
  have h : Fits jointCap (measure x) := by
    simp only [traffic, calls] at d j
    simp [Fits, jointCap, measure]
    omega
  obtain ⟨a,mem,l⟩ := joint_valid x h
  simp only [jointGoal, List.mem_cons, List.not_mem_nil, or_false] at mem
  simp only [space, traffic, calls] at *
  rcases mem with rfl | rfl <;> simp only [Lower, Under, measure] at l <;> omega

-- Each uniform part is described by heights above the leaves.
def uniform (levels : List Nat) : (h : Nat) → Tree h
  | 0 => .word (levels.contains 0)
  | h+1 => .fork (levels.contains (h+1)) (uniform levels h) (uniform levels h)

def sameCost (levels : List Nat) : Nat → Box
  | 0 => leaf (levels.contains 0)
  | h+1 => join (levels.contains (h+1)) (sameCost levels h) (sameCost levels h)

theorem uniform_cost (levels : List Nat) (h) :
    measure (uniform levels h) = sameCost levels h := by
  induction h with
  | zero => simp [uniform, sameCost, leaf, measure, count, stat]
  | succ h ih => rw [uniform, sameCost, measure_fork, ih]

def planA := uniform [9, 17, 25] 27
def planC := uniform [9, 17, 24] 27
def planD := uniform [9, 18, 24] 27

-- The first quarter has a stored root instead of its two children.
def planB : Tree 27 :=
  let x := uniform [9, 17, 25] 25
  let y := uniform [9, 17, 24] 25
  .fork false (.fork false x y) (.fork false y y)

def Hits (x : Tree 27) (c r w : Nat) :=
  space x = c ∧ traffic x = r ∧ calls x = w

def value (a : Box) : Nat × Nat × Nat := (32 * a.slots, a.read.peak + 4, a.work.peak + 27)

theorem hit_iff (x : Tree 27) (c r w) :
    Hits x c r w ↔ value (measure x) = (c,r,w) := by
  simp [Hits, space, traffic, calls, value, measure]

theorem hit_A : Hits planA 8421504 66500 3097 := by
  rw [hit_iff, planA, uniform_cost]
  decide +kernel

theorem hit_B : Hits planB 8421600 62500 2972 := by
  rw [hit_iff]
  simp only [planB, measure_fork, uniform_cost]
  decide +kernel

theorem hit_C : Hits planC 8421632 58436 2845 := by
  rw [hit_iff, planC, uniform_cost]
  decide +kernel

theorem hit_D : Hits planD 8405248 70724 3229 := by
  rw [hit_iff, planD, uniform_cost]
  decide +kernel

theorem fits_from_hit {x c r w a b d} (h : Hits x a b d)
    (f : a ≤ c ∧ b ≤ r ∧ d ≤ w) : Meets x c r w := by
  simp only [Meets, h.1, h.2.1, h.2.2]
  exact f

theorem band_exact (c r w : Nat) (small : c < 8421728) (limit : r ≤ 66500) :
    (∃ x : Tree 27, Meets x c r w) ↔
    (8421504 ≤ c ∧ 66500 ≤ r ∧ 3097 ≤ w) ∨
    (8421600 ≤ c ∧ 62500 ≤ r ∧ 2972 ≤ w) ∨
    (8421632 ≤ c ∧ 58436 ≤ r ∧ 2845 ≤ w) := by
  constructor
  · rintro ⟨x,s,d,j⟩
    have h := read_lower x (by omega) (by omega)
    omega
  · rintro (a | b | z)
    · exact ⟨planA, fits_from_hit hit_A a⟩
    · exact ⟨planB, fits_from_hit hit_B b⟩
    · exact ⟨planC, fits_from_hit hit_C z⟩

theorem joint_exact (c r w : Nat) (small : c < 8405344)
    (limit : r ≤ 71680) (bound : w ≤ 4096) :
    (∃ x : Tree 27, Meets x c r w) ↔ (8405248 ≤ c ∧ 70724 ≤ r ∧ 3229 ≤ w) := by
  constructor
  · rintro ⟨x,s,d,j⟩
    have h := joint_lower x (by omega) (by omega) (by omega)
    omega
  · exact fun f => ⟨planD, fits_from_hit hit_D f⟩

-- The storage minima below have no auxiliary restriction on cache size.
theorem read_minimum (c : Nat) :
    (∃ x : Tree 27, space x ≤ c ∧ traffic x ≤ 65536) ↔ 8421600 ≤ c := by
  constructor
  · rintro ⟨x,s,d⟩
    by_cases a : space x < 8421728
    · have h := read_lower x a (by omega)
      omega
    · omega
  · intro h
    exact ⟨planB, by rw [hit_B.1]; exact h, by rw [hit_B.2.1]; decide⟩

theorem joint_minimum (c : Nat) :
    (∃ x : Tree 27, Meets x c 71680 4096) ↔ 8405248 ≤ c := by
  constructor
  · rintro ⟨x,s,d,j⟩
    by_cases a : space x < 8405344
    · exact Nat.le_trans (joint_lower x a d j).1 s
    · omega
  · intro h
    exact ⟨planD, fits_from_hit hit_D ⟨h, by decide, by decide⟩⟩

-- If the host allows 64 KiB, cutting storage by a second digest
-- forces at least 66,500 bytes of reads even without a work limit.
theorem two_fewer (x : Tree 27) (s : space x ≤ 8421568) :
    66500 ≤ traffic x := by
  by_cases d : traffic x ≤ 66500
  · have h := read_lower x (by omega) d
    omega
  · omega

theorem one_fewer (x : Tree 27) (s : space x ≤ 8421600) (d : traffic x ≤ 65536) :
    62500 ≤ traffic x ∧ 2972 ≤ calls x := by
  have h := read_lower x (by omega) (by omega)
  omega

end NodePlacement
