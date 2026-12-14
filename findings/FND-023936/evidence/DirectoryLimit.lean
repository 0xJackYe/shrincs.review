/- A page limit for a hierarchy over 2,048 aligned lower pages.
   The cursor occupies slot 0, representing the virtual root. For
   example, 13 additional pages allow 1,792 slots including the root.
   Each slot is assigned the count of lower pages for which it represents
   the nearest stored ancestor. The hierarchy may be irregular. -/
import Init

namespace DirectoryLimit

def total (f : Nat → Nat) (s : List Nat) := (s.map f).sum

theorem total_cons (f : Nat → Nat) (x) (s) :
    total f (x :: s) = f x + total f s := by simp [total]

theorem erase_account (f : Nat → Nat) {x s} (m : x ∈ s) :
    total f s = f x + total f (s.erase x) := by
  induction s with
  | nil => simp at m
  | cons a l ih =>
    by_cases h : a = x
    · subst a; rw [List.erase_cons_head, total_cons]
    · rw [List.erase_cons_tail (by simpa using h), total_cons, total_cons]
      have h1 := ih ((List.mem_cons.mp m).resolve_left (Ne.symm h))
      omega

theorem total_part (f : Nat → Nat) {s r : List Nat}
    (n : s.Nodup) (sub : s ⊆ r) : total f s ≤ total f r := by
  induction s generalizing r with
  | nil => exact Nat.zero_le _
  | cons x s ih =>
    obtain ⟨hx,ns⟩ := List.nodup_cons.mp n
    have m : x ∈ r := sub (by simp)
    have sr : s ⊆ r.erase x := by
      intro y hy
      have yx : y ≠ x := by rintro rfl; exact hx hy
      exact (List.mem_erase_of_ne yx).mpr (sub (List.mem_cons_of_mem _ hy))
    rw [total_cons, erase_account f m]
    exact Nat.add_le_add_left (ih ns sr) _

theorem outside {s r : List Nat} (n : s.Nodup) (lt : r.length < s.length) :
    ∃ x ∈ s, x ∉ r := by
  apply Classical.byContradiction
  intro h
  have sub : s ⊆ r := by
    intro x m
    exact Classical.byContradiction (fun nm => h ⟨x,m,nm⟩)
  exact Nat.not_lt_of_ge (n.length_le_of_subset sub) lt

theorem image_distinct (f : Nat → Nat) {s : List Nat} (nd : s.Nodup)
    (inj : ∀ x ∈ s, ∀ y ∈ s, f x = f y → x = y) : (s.map f).Nodup := by
  induction s with
  | nil => simp
  | cons a s ih =>
    obtain ⟨ha,n⟩ := List.nodup_cons.mp nd
    rw [List.map_cons, List.nodup_cons]
    constructor
    · intro e
      obtain ⟨b,m,g⟩ := List.mem_map.mp e
      have h := inj b (List.mem_cons_of_mem _ m) a (by simp) g
      exact ha (h ▸ m)
    · exact ih n fun x hx y hy => inj x (List.mem_cons_of_mem _ hx) y (List.mem_cons_of_mem _ hy)

-- "above r x" includes r = x. "up" goes to the closest strictly
-- higher stored node or the virtual root. Unused slots can be added as
-- children of the root with zero pages and no descendants.
structure Tree where
  capacity : Nat
  holds : Nat → Nat
  above : Nat → Nat → Bool
  up : Nat → Nat
  height : Nat → Nat
  here : ∀ x, above x x = true
  root : ∀ x, above 0 x = true
  antisymm : ∀ {x y}, above x y = true → above y x = true → x = y
  trans : ∀ {x y z}, above x y = true → above y z = true → above x z = true
  chain : ∀ {x y z}, above x z = true → above y z = true →
    above x y = true ∨ above y x = true
  parent : ∀ x, above (up x) x = true
  closest : ∀ {x y}, above x y = true → x ≠ y → above x (up y) = true
  less : ∀ x, x ≠ 0 → height (up x) < height x
  valid : ∀ x, x < capacity → up x < capacity

def slots (t : Tree) := List.range t.capacity
def page (r : Nat) := r / 128

variable (t : Tree)

def active (x y r) := t.above r x || t.above r y

def bottom (x y) := total t.holds ((slots t).filter (active t x y))

-- Ignore even a real hash if it has no descendant with two bare
-- pages. This weakens the charge and in particular excludes padding.
def relevant (r : Nat) := (slots t).any fun i => t.above r i && 2 ≤ t.holds i

def needs (x y r : Nat) : Bool :=
  relevant t r && (0 < page r) && active t x y (t.up r) && !active t x y r

def other (x y) := (((slots t).filter (needs t x y)).map page).eraseDups

def Heavy (x : Nat) : Prop := x < t.capacity ∧ 2 ≤ t.holds x

-- Select one bare page at each of x,y, or two different bare pages
-- when x=y. Other requests are unnecessary for the lower bound.
def Budget (p : Nat) : Prop :=
  ∀ x y, Heavy t x → Heavy t y → bottom t x y + (other t x y).length ≤ p

def Fits := Budget t 5
def Full := t.capacity + 128 ≤ total t.holds (slots t)
def Packed := t.capacity + 256 ≤ total t.holds (slots t)

theorem packed_full (p : Packed t) : Full t := by
  unfold Packed at p
  unfold Full
  omega

def large (l : List Nat) := l.filter (fun x => decide (2 ≤ t.holds x))
def larger (l : List Nat) := l.filter (fun x => decide (3 ≤ t.holds x))
def many := large t (slots t)

theorem large_iff {x} : x ∈ many t ↔ Heavy t x := by
  simp only [many, large, slots, List.mem_filter, List.mem_range, decide_eq_true_eq, Heavy]

theorem large_distinct : (many t).Nodup :=
  List.filter_sublist.nodup List.nodup_range

theorem mem_active {x y r} (hr : r < t.capacity) (a : t.above r x = true ∨ t.above r y = true) :
    r ∈ (slots t).filter (active t x y) := by
  exact List.mem_filter.mpr ⟨List.mem_range.mpr hr, Bool.or_eq_true _ _ |>.mpr a⟩

theorem mem_other {x y r} (hr : r < t.capacity) (live : relevant t r = true) (h : 0 < page r)
    (a : t.above (t.up r) x = true ∨ t.above (t.up r) y = true)
    (u : t.above r x ≠ true) (v : t.above r y ≠ true) : page r ∈ other t x y := by
  simp only [other, List.mem_eraseDups, List.mem_map]
  refine ⟨r, List.mem_filter.mpr ⟨List.mem_range.mpr hr,?_⟩, rfl⟩
  have ax : active t x y (t.up r) = true := (Bool.or_eq_true _ _).mpr a
  have neg : active t x y r = false := by simp [active,u,v]
  simp [needs,h,ax,neg,live]

theorem two_counts {x y} (hx : Heavy t x) (hy : Heavy t y) (ne : x ≠ y) :
    t.holds x + t.holds y ≤ bottom t x y := by
  have h : [x,y] ⊆ (slots t).filter (active t x y) := by
    intro z m
    simp only [List.mem_cons, List.not_mem_nil, or_false] at m
    rcases m with rfl | rfl
    · exact mem_active t hx.1 (.inl (t.here _))
    · exact mem_active t hy.1 (.inr (t.here _))
  simpa [total, bottom] using total_part t.holds (by simp [ne]) h

theorem triple_counts {x y z} (hx : Heavy t x) (hy : Heavy t y) (hz : Heavy t z)
    (ne : x ≠ y) (zx : z ≠ x) (zy : z ≠ y) (anc : t.above z x = true) :
    t.holds x + t.holds y + t.holds z ≤ bottom t x y := by
  have h : [x,y,z] ⊆ (slots t).filter (active t x y) := by
    intro w m
    simp only [List.mem_cons, List.not_mem_nil, or_false] at m
    rcases m with rfl | rfl | rfl
    · exact mem_active t hx.1 (.inl (t.here _))
    · exact mem_active t hy.1 (.inr (t.here _))
    · exact mem_active t hz.1 (.inl anc)
  simpa [total, bottom, Nat.add_assoc] using
    total_part t.holds (by simp [ne,Ne.symm zx,Ne.symm zy]) h

theorem at_most_five (fit : Fits t) {x} (m : x < t.capacity) : t.holds x ≤ 5 := by
  by_cases big : 2 ≤ t.holds x
  · have h : [x] ⊆ (slots t).filter (active t x x) := by
      intro y my
      have : y=x := by simpa using my
      subst y
      exact mem_active t m (.inl (t.here x))
    have v : t.holds x ≤ bottom t x x := by
      simpa [total, bottom] using total_part t.holds (by simp) h
    have f := fit x x ⟨m,big⟩ ⟨m,big⟩
    omega
  · omega

theorem mass_bound (fit : Fits t) (s : List Nat) (m : ∀ x ∈ s, x < t.capacity) :
    total t.holds s ≤ s.length + (large t s).length + 3 * (larger t s).length := by
  induction s with
  | nil => exact Nat.zero_le _
  | cons a s ih =>
    have h := at_most_five t fit (m a (by simp))
    have j := ih fun x mx => m x (List.mem_cons_of_mem _ mx)
    simp only [large,larger] at j
    rw [total_cons, List.length_cons, large, larger, List.filter_cons, List.filter_cons]
    split <;> split <;> simp only [List.length_cons,decide_eq_true_eq] at * <;> omega

theorem only_one (fit : Fits t) : (larger t (slots t)).length ≤ 1 := by
  by_cases zero : (larger t (slots t)).length = 0
  · omega
  obtain ⟨x,hx,_⟩ := outside (s:=larger t (slots t)) (r:=[])
    (List.filter_sublist.nodup List.nodup_range) (by simp; omega)
  simp only [larger,slots,List.mem_filter,List.mem_range,decide_eq_true_eq] at hx
  have sub : larger t (slots t) ⊆ [x] := by
    intro y hy
    simp only [larger,slots,List.mem_filter,List.mem_range,decide_eq_true_eq] at hy
    by_cases e : x=y
    · simp [e]
    have a : Heavy t x := ⟨hx.1,by omega⟩
    have b : Heavy t y := ⟨hy.1,by omega⟩
    have l := fit x y a b
    have k := two_counts t a b e
    omega
  exact List.Nodup.length_le_of_subset (List.filter_sublist.nodup List.nodup_range) sub

theorem enough (fit : Fits t) (big : Full t) : 125 ≤ (many t).length := by
  have h := mass_bound t fit (slots t) fun _ m => List.mem_range.mp m
  have n : (slots t).length = t.capacity := List.length_range
  have a := only_one t fit
  unfold Full at big
  unfold many
  omega

theorem crowded (fit : Fits t) (big : Packed t) : 253 ≤ (many t).length := by
  have h := mass_bound t fit (slots t) fun _ m => List.mem_range.mp m
  have n : (slots t).length = t.capacity := List.length_range
  have a := only_one t fit
  unfold Packed at big
  unfold many
  omega

theorem separate (fit : Fits t) (big : Full t) {x z} (hx : Heavy t x) (hz : Heavy t z)
    (anc : t.above z x = true) : x = z := by
  apply Classical.byContradiction
  intro ne
  obtain ⟨y,hy,out⟩ := outside (large_distinct t) (r:=[x,z])
    (by simpa using show 2 < (many t).length by have := enough t fit big; omega)
  have a := (large_iff t).mp hy
  simp only [List.mem_cons, List.not_mem_nil, or_false, not_or] at out
  have k := triple_counts t hx a hz (Ne.symm out.1) (Ne.symm ne) (Ne.symm out.2) anc
  have f := fit x y hx a
  have := hx.2
  have := hz.2
  have := a.2
  omega

-- Start at x and walk towards the root until the next parent has
-- another heavy descendant. r is the last slot before this happens.
def Lone (x r : Nat) :=
  r < t.capacity ∧ t.above r x = true ∧ (∀ y, Heavy t y → t.above r y = true → y = x)

def Token (x r : Nat) :=
  Lone t x r ∧ r ≠ 0 ∧ ∃ y, Heavy t y ∧ y ≠ x ∧ t.above (t.up r) y = true

theorem ascend (fit : Fits t) (big : Full t) {x r} (l : Lone t x r) :
    ∃ v, Token t x v := by
  have ne : r ≠ 0 := by
    obtain ⟨y,hy,other⟩ := outside (large_distinct t) (r:=[x])
      (by simp; have := enough t fit big; omega)
    intro e
    have k := l.2.2 y ((large_iff t).mp hy) (by rw [e]; exact t.root _)
    exact other (by simp [k])
  by_cases alt : ∃ y, Heavy t y ∧ y ≠ x ∧ t.above (t.up r) y = true
  · exact ⟨r,l,ne,alt⟩
  have next : Lone t x (t.up r) := by
    refine ⟨t.valid _ l.1, t.trans (t.parent r) l.2.1, ?_⟩
    intro z hz az
    exact Classical.byContradiction fun h => alt ⟨z,hz,h,az⟩
  exact ascend fit big next
termination_by t.height r
decreasing_by exact t.less r ne

theorem token_exists (fit : Fits t) (big : Full t) {x} (hx : Heavy t x) :
    ∃ v, Token t x v :=
  ascend t fit big ⟨hx.1, t.here x, fun _ hy a => separate t fit big hy hx a⟩

def Marks (f : Nat → Nat) := ∀ x, Heavy t x → Token t x (f x)

theorem mark_all (fit : Fits t) (big : Full t) : ∃ f, Marks t f := by
  have h : ∀ x, ∃ r, Heavy t x → Token t x r := by
    intro x
    by_cases hx : Heavy t x
    · obtain ⟨r,m⟩ := token_exists t fit big hx
      exact ⟨r,fun _ => m⟩
    · exact ⟨0,fun v => (hx v).elim⟩
  exact ⟨fun x => Classical.choose (h x), fun x => Classical.choose_spec (h x)⟩

variable {f : Nat → Nat}

theorem distinct_tokens (m : Marks t f) : ((many t).map f).Nodup := by
  apply image_distinct f (large_distinct t)
  intro x hx y hy e
  have t1 := m x ((large_iff t).mp hx)
  have t2 := m y ((large_iff t).mp hy)
  exact t2.1.2.2 x ((large_iff t).mp hx) (by rw [← e]; exact t1.1.2.1)

def Alternative (f : Nat → Nat) (x y : Nat) :=
  ∃ z, Heavy t z ∧ z ≠ x ∧ z ≠ y ∧ t.above (t.up (f x)) z = true

-- When the parent of x reaches no third heavy node, its heavy nodes
-- are x and y. The parent of y lies in that same subtree.
theorem no_third (m : Marks t f) {x y} (hx : Heavy t x) (hy : Heavy t y)
    (ne : x ≠ y) (no : ¬ Alternative t f x y) :
    t.above (t.up (f x)) y = true ∧ ¬ Alternative t f y x := by
  have a := m x hx
  have b := m y hy
  obtain ⟨v,hv,vx,av⟩ := a.2.2
  have eq : v = y := Classical.byContradiction fun vy => no ⟨v,hv,vx,vy,av⟩
  subst v
  have neg : t.above (f y) (t.up (f x)) ≠ true := by
    intro h
    exact ne (b.1.2.2 x hx (t.trans h (t.trans (t.parent _) a.1.2.1)))
  have under := (t.chain av b.1.2.1).resolve_right neg
  have diff : t.up (f x) ≠ f y := by intro e; exact neg (by rw [e]; exact t.here _)
  have cover := t.closest under diff
  refine ⟨av, ?_⟩
  rintro ⟨z,hz,zy,zx,h⟩
  exact no ⟨z,hz,zx,zy,t.trans cover h⟩

theorem seen {x a b} (m : Marks t f) (hx : Heavy t x) (ha : Heavy t a)
    (hb : Heavy t b) (ax : a ≠ x) (bx : b ≠ x)
    (front : t.above (t.up (f x)) a = true ∨ t.above (t.up (f x)) b = true)
    (h : 0 < page (f x)) : page (f x) ∈ other t a b := by
  have tok := (m x hx).1
  have live : relevant t (f x) = true := by
    apply List.any_eq_true.mpr
    refine ⟨x,List.mem_range.mpr hx.1,?_⟩
    simp [tok.2.1,hx.2]
  exact mem_other t tok.1 live h front (fun q => ax (tok.2.2 a ha q)) (fun q => bx (tok.2.2 b hb q))

-- Two heavy nodes consume at least four of the five available pages.
theorem same_charge (fit : Fits t) {a b u v} (ha : Heavy t a) (hb : Heavy t b)
    (ab : a ≠ b) (hu : u ∈ other t a b) (hv : v ∈ other t a b) : u = v := by
  apply Classical.byContradiction
  intro ne
  have sub : [u,v] ⊆ other t a b := by
    intro z m
    simp only [List.mem_cons, List.not_mem_nil, or_false] at m
    rcases m with rfl | rfl
    · exact hu
    · exact hv
  have lim : 2 ≤ (other t a b).length :=
    List.Nodup.length_le_of_subset (by simp [ne]) sub
  have h := fit a b ha hb
  have k := two_counts t ha hb ab
  have h1 := ha.2
  have h2 := hb.2
  omega

theorem other_equal (fit : Fits t) (big : Full t) (m : Marks t f)
    {x y} (hx : Heavy t x) (hy : Heavy t y)
    (px : 0 < page (f x)) (py : 0 < page (f y))
    (ax : Alternative t f x y) (ay : Alternative t f y x) :
    page (f x) = page (f y) := by
  obtain ⟨a,ha,u,v,p⟩ := ax
  obtain ⟨b,hb,k,l,q⟩ := ay
  by_cases ab : a = b
  · subst b
    obtain ⟨w,hw,z⟩ := outside (large_distinct t) (r:=[a,x,y])
      (by simp; have := enough t fit big; omega)
    have hw' := (large_iff t).mp hw
    simp only [List.mem_cons, List.not_mem_nil, or_false, not_or] at z
    exact same_charge t fit ha hw' (Ne.symm z.1)
      (seen t m hx ha hw' u z.2.1 (.inl p) px)
      (seen t m hy ha hw' v z.2.2 (.inl q) py)
  exact same_charge t fit ha hb ab
    (seen t m hx ha hb u l (.inl p) px)
    (seen t m hy ha hb v k (.inr q) py)

def firstPage := List.range' 1 127
def onePage (p : Nat) := List.range' (128 * p) 128

theorem first_slots {r} (ne : r ≠ 0) (p : page r = 0) : r ∈ firstPage := by
  unfold page at p
  refine List.mem_range'.mpr ⟨r-1,by omega,?_⟩
  omega

theorem page_slots {r p} (eq : page r = p) : r ∈ onePage p := by
  unfold page at eq
  refine List.mem_range'.mpr ⟨r - 128 * p, by omega,?_⟩
  omega

theorem third_external (fit : Fits t) (big : Packed t) (m : Marks t f) (x y : Nat) :
    ∃ k, Heavy t k ∧ k ≠ x ∧ k ≠ y ∧ 0 < page (f k) := by
  have long := crowded t fit big
  obtain ⟨r,inr,out⟩ := outside (distinct_tokens t m) (r:=f x :: f y :: firstPage)
    (by simp [firstPage]; omega)
  obtain ⟨k,hk,rfl⟩ := List.mem_map.mp inr
  have a := (large_iff t).mp hk
  simp only [List.mem_cons,not_or] at out
  refine ⟨k,a,fun e => out.1 (congrArg f e), fun e => out.2.1 (congrArg f e), ?_⟩
  exact Nat.pos_of_ne_zero (fun eq => out.2.2 (first_slots (m k a).2.1 eq))

-- If the two records cannot be exposed together, a third external
-- record can be exposed together with either one.
theorem one_external (fit : Fits t) (big : Packed t) (m : Marks t f)
    {x y} (hx : Heavy t x) (hy : Heavy t y)
    (px : 0 < page (f x)) (py : 0 < page (f y)) : page (f x) = page (f y) := by
  by_cases e : x = y
  · rw [e]
  by_cases alt : Alternative t f x y
  · have b : Alternative t f y x :=
      Classical.byContradiction fun n => (no_third t m hy hx (Ne.symm e) n).2 alt
    exact other_equal t fit (packed_full t big) m hx hy px py alt b
  obtain ⟨p,q⟩ := no_third t m hx hy e alt
  have s := (no_third t m hy hx (Ne.symm e) q).1
  obtain ⟨k,hk,kx,ky,pk⟩ := third_external t fit big m x y
  have xv : Alternative t f x k := ⟨y,hy,Ne.symm e,Ne.symm ky,p⟩
  have yv : Alternative t f y k := ⟨x,hx,e,Ne.symm kx,s⟩
  have vx : Alternative t f k x :=
    Classical.byContradiction fun n => (no_third t m hk hx kx n).2 xv
  have vy : Alternative t f k y :=
    Classical.byContradiction fun n => (no_third t m hk hy ky n).2 yv
  exact (other_equal t fit (packed_full t big) m hx hk px pk xv vx).trans
    (other_equal t fit (packed_full t big) m hy hk py pk yv vy).symm

theorem header_and_one (fit : Fits t) (big : Packed t) (m : Marks t f) :
    (many t).length ≤ 255 := by
  obtain ⟨k,hk,_,_,pk⟩ := third_external t fit big m 0 0
  have sub : (many t).map f ⊆ firstPage ++ onePage (page (f k)) := by
    intro r inr
    obtain ⟨x,hx,rfl⟩ := List.mem_map.mp inr
    have a := (large_iff t).mp hx
    rw [List.mem_append]
    by_cases e : page (f x) = 0
    · exact .inl (first_slots (m x a).2.1 e)
    · exact .inr (page_slots (one_external t fit big m a hk (Nat.pos_of_ne_zero e) pk))
  have := (distinct_tokens t m).length_le_of_subset sub
  simpa [firstPage,onePage] using this

-- A single node with three or more bare pages leaves no room for
-- an external record when paired with a different heavy node.
theorem no_room (fit : Fits t) {x a r} (hx : Heavy t x) (ha : Heavy t a)
    (xa : x ≠ a) (largeX : 3 ≤ t.holds x) (v : r ∈ other t x a) : False := by
  have nz : (other t x a).length ≠ 0 := by
    intro h
    have eq := List.eq_nil_of_length_eq_zero h
    rw [eq] at v
    exact List.not_mem_nil v
  have k := two_counts t hx ha xa
  have p := fit x a hx ha
  have := ha.2
  omega

theorem two_only (fit : Fits t) (big : Packed t) (m : Marks t f)
    {x} (hx : Heavy t x) : t.holds x ≤ 2 := by
  apply Nat.le_of_not_gt
  intro largeX
  obtain ⟨y,hy,yx,_,py⟩ := third_external t fit big m x x
  obtain ⟨a,ha,ay,q⟩ := (m y hy).2.2
  by_cases e : a=x
  · subst a
    obtain ⟨b,hb,k⟩ := outside (large_distinct t) (r:=[x,y])
      (by simp; have := crowded t fit big; omega)
    have a := (large_iff t).mp hb
    simp only [List.mem_cons,List.not_mem_nil,or_false,not_or] at k
    exact no_room t fit hx a (Ne.symm k.1) largeX (seen t m hy hx a ay k.2 (.inl q) py)
  exact no_room t fit hx ha (Ne.symm e) largeX (seen t m hy hx ha (Ne.symm yx) ay (.inr q) py)

theorem five_pages (tot : Packed t) : ¬ Fits t := by
  intro fit
  obtain ⟨f,m⟩ := mark_all t fit (packed_full t tot)
  have z : larger t (slots t) = [] := by
    rw [larger, List.filter_eq_nil_iff]
    intro x h k
    have a := List.mem_range.mp h
    have b := of_decide_eq_true k
    have := two_only t fit tot m (x:=x) ⟨a,by omega⟩
    omega
  have lim := header_and_one t fit tot m
  have sum := mass_bound t fit (slots t) fun _ h => List.mem_range.mp h
  rw [z, List.length_nil, show (slots t).length = t.capacity from List.length_range] at sum
  unfold many at lim
  unfold Packed at tot
  omega

theorem extra_zero {a b} (fit : Budget t 4) (ha : Heavy t a) (hb : Heavy t b)
    (ab : a ≠ b) : other t a b = [] := by
  have h := fit a b ha hb
  have k := two_counts t ha hb ab
  have p := ha.2
  have q := hb.2
  apply List.eq_nil_of_length_eq_zero
  omega

theorem four_pages (tot : Full t) : ¬ Budget t 4 := by
  intro fit
  have f5 : Fits t := fun x y a b => Nat.le_trans (fit x y a b) (by decide)
  obtain ⟨f,m⟩ := mark_all t f5 tot
  have long := enough t f5 tot
  have sub : (many t).map f ⊆ firstPage := by
    intro r hr
    obtain ⟨x,hx,rfl⟩ := List.mem_map.mp hr
    have h := (large_iff t).mp hx
    apply first_slots (m x h).2.1
    apply Classical.byContradiction
    intro block
    obtain ⟨a,ha,ax,p⟩ := (m x h).2.2
    obtain ⟨b,hb,z⟩ := outside (large_distinct t) (r:=[a,x]) (by simp; omega)
    have b1 := (large_iff t).mp hb
    simp only [List.mem_cons, List.not_mem_nil, or_false, not_or] at z
    have v := seen t m h ha b1 ax z.2 (.inl p) (Nat.pos_of_ne_zero block)
    rw [extra_zero t fit ha b1 (Ne.symm z.1)] at v
    exact List.not_mem_nil v
  have lim : (many t).length ≤ 127 := by
    simpa [firstPage] using (distinct_tokens t m).length_le_of_subset sub
  have z : larger t (slots t) = [] := by
    rw [larger, List.filter_eq_nil_iff]
    intro x h k
    have a := List.mem_range.mp h
    have b := of_decide_eq_true k
    have hx : Heavy t x := ⟨a,by omega⟩
    obtain ⟨y,hy,u⟩ := outside (large_distinct t) (r:=[x]) (by simp; omega)
    have b1 := (large_iff t).mp hy
    have ne : x ≠ y := fun e => u (by simp [e])
    have v := two_counts t hx b1 ne
    have w := fit x y hx b1
    have := b1.2
    omega
  have sum := mass_bound t f5 (slots t) fun _ h => List.mem_range.mp h
  rw [z, List.length_nil, show (slots t).length = t.capacity from List.length_range] at sum
  unfold many at lim
  unfold Full at tot
  omega

theorem need_for_15 (volume : 2048 ≤ total t.holds (slots t)) (ok : Budget t 4)
    (pages : Nat) (size : t.capacity ≤ 128 * (pages + 1)) : 15 ≤ pages := by
  apply Nat.le_of_not_gt
  intro h
  exact four_pages t (by unfold Full; omega) ok

theorem need_for_16 (volume : 2048 ≤ total t.holds (slots t)) (ok : Budget t 5)
    (pages : Nat) (size : t.capacity ≤ 128 * (pages + 1)) : 14 ≤ pages := by
  apply Nat.le_of_not_gt
  intro h
  exact five_pages t (by unfold Packed; omega) ok

-- Six remaining pages. This case uses one fact about the original
-- binary tree. A complete subtree cannot comprise exactly three of
-- the 2,048 pages. If three are bare there is a fourth below a slot.
def Positive (x : Nat) := x < t.capacity ∧ 0 < t.holds x

def DyadicStep := ∀ x, x < t.capacity → t.holds x = 3 →
  ∃ y, Positive t y ∧ y ≠ x ∧ t.above x y = true

def Six := ∀ x y, Positive t x → Positive t y →
  bottom t x y + (other t x y).length ≤ 6

theorem positive {x} (h : Heavy t x) : Positive t x :=
  ⟨h.1,Nat.lt_of_lt_of_le (by decide) h.2⟩

theorem at_most_six (fit : Six t) {x} (h : x < t.capacity) : t.holds x ≤ 6 := by
  by_cases p : 0 < t.holds x
  · have part : [x] ⊆ (slots t).filter (active t x x) := by
      intro y u
      have : y = x := by simpa using u
      subst y
      exact mem_active t h (.inl (t.here x))
    have k : t.holds x ≤ bottom t x x := by
      simpa [total,bottom] using total_part t.holds (by simp) part
    have v := fit x x ⟨h,p⟩ ⟨h,p⟩
    omega
  · omega

-- A positive root consumes at least one of the six pages on every
-- request. Ignoring that weight reduces the problem to five pages.
def clear : Tree := { t with holds := fun i => if i = 0 then 0 else t.holds i }

theorem root_cost {s : List Nat} (nd : s.Nodup) (p : 0 ∈ s) :
    total t.holds s = t.holds 0 + total (clear t).holds s := by
  have eq : total (clear t).holds (s.erase 0) = total t.holds (s.erase 0) := by
    unfold total
    apply congrArg List.sum
    apply List.map_congr_left
    intro i h
    have ne : i ≠ 0 := by
      intro e
      subst i
      exact nd.not_mem_erase h
    simp [clear,ne]
  rw [erase_account _ p, erase_account (clear t).holds p,eq]
  simp [clear]

theorem clear_other {x y} : other (clear t) x y = other t x y := by
  have same : ((slots t).filter (needs (clear t) x y)) = (slots t).filter (needs t x y) := by
    apply List.filter_congr
    intro r _
    by_cases a : t.above r 0 = true
    · have h : active t x y r = true := (Bool.or_eq_true _ _).mpr (.inl (t.trans a (t.root x)))
      have eq : active (clear t) x y r = true := h
      simp [needs,eq,h]
    · have k : relevant (clear t) r = relevant t r := by
        apply List.any_congr (l₁:=slots t) rfl
        intro z
        by_cases e : z = 0
        · simp [e,clear,a]
        · simp [clear,e]
      simp only [needs,k]
      rfl
  unfold other
  change ((((slots t).filter (needs (clear t) x y)).map page).eraseDups) = _
  rw [same]

theorem clear_heavy {x} (h : Heavy (clear t) x) : Positive t x := by
  have k := h.2
  simp only [clear] at k
  split at k
  · omega
  · exact ⟨h.1,by omega⟩

theorem zero_root (fit : Six t) (n : 0 < t.capacity) (small : t.capacity ≤ 1024)
    (tot : 2048 ≤ total t.holds (slots t)) : t.holds 0 = 0 := by
  apply Classical.byContradiction
  intro high
  have c : Packed (clear t) := by
    have m := root_cost t (s:=slots t) List.nodup_range (List.mem_range.mpr n)
    have j := at_most_six t fit n
    change t.capacity + 256 ≤ total (clear t).holds (slots t)
    omega
  apply five_pages (clear t) c
  intro x y hx hy
  have q := fit x y (clear_heavy t hx) (clear_heavy t hy)
  rw [clear_other t]
  have p : 0 ∈ (slots t).filter (active t x y) := mem_active t n (.inl (t.root _))
  have e : bottom t x y = t.holds 0 + bottom (clear t) x y :=
    root_cost t (List.filter_sublist.nodup List.nodup_range) p
  omega

theorem three_positive (fit : Six t) {x y z a b}
    (hx : Positive t x) (hy : Positive t y) (hz : Positive t z)
    (xy : x ≠ y) (zx : z ≠ x) (zy : z ≠ y)
    (aa : Positive t a) (bb : Positive t b)
    (ax : t.above x a = true ∨ t.above x b = true)
    (ay : t.above y a = true ∨ t.above y b = true)
    (az : t.above z a = true ∨ t.above z b = true) :
    t.holds x + t.holds y + t.holds z ≤ 6 := by
  have part : [x,y,z] ⊆ (slots t).filter (active t a b) := by
    intro w mw
    simp only [List.mem_cons, List.not_mem_nil, or_false] at mw
    rcases mw with rfl | rfl | rfl
    · exact mem_active t hx.1 ax
    · exact mem_active t hy.1 ay
    · exact mem_active t hz.1 az
  have lo : t.holds x + t.holds y + t.holds z ≤ bottom t a b := by
    simpa [total,bottom,Nat.add_assoc] using
      total_part t.holds (by simp [xy,Ne.symm zx,Ne.symm zy]) part
  exact Nat.le_trans lo (Nat.le_trans (Nat.le_add_right _ _) (fit _ _ aa bb))

-- Two distinct weights of at least three would both have to be three.
-- Each then has a further positive descendant. Selecting one of these
-- descendants and the other weight would force at least seven pages.
theorem one_exception (fit : Six t) (dy : DyadicStep t)
    {x y} (i : x < t.capacity) (j : y < t.capacity)
    (hx : 3 ≤ t.holds x) (hy : 3 ≤ t.holds y) : x = y := by
  apply Classical.byContradiction
  intro ne
  have a : Heavy t x := ⟨i,by omega⟩
  have b : Heavy t y := ⟨j,by omega⟩
  have u := positive t a
  have v := positive t b
  have lo := two_counts t a b ne
  have up := fit x y u v
  obtain ⟨z,hz,zx,az⟩ := dy x i (by omega)
  by_cases eq : z=y
  · subst z
    obtain ⟨w,hw,wy,aw⟩ := dy y j (by omega)
    by_cases e : w=x
    · subst w
      -- Mutual ancestry must amount to equality.
      exact ne (t.antisymm az aw)
    have lim := three_positive t fit u v hw ne e wy hw hw
      (.inl (t.trans az aw)) (.inl aw) (.inl (t.here w))
    have := hw.2
    omega
  have lim := three_positive t fit u v hz ne zx eq hz v
    (.inl az) (.inr (t.here y)) (.inl (t.here z))
  have := hz.2
  omega

theorem flat_bound {s : List Nat} {k} (h : ∀ x ∈ s, t.holds x ≤ k) :
    total t.holds s ≤ s.length * k := by
  induction s with
  | nil => simp [total]
  | cons a s ih =>
    have x := h a (by simp)
    have y := ih (fun v m => h v (List.mem_cons_of_mem _ m))
    rw [total_cons,List.length_cons,Nat.add_mul,Nat.one_mul]
    omega

theorem full_flat {s : List Nat} (h : ∀ x ∈ s, t.holds x ≤ 2)
    (full : s.length * 2 ≤ total t.holds s) {x} (m : x ∈ s) : t.holds x = 2 := by
  have l : total t.holds (s.erase x) ≤ (s.erase x).length * 2 :=
    flat_bound t fun v a => h v (List.mem_of_mem_erase a)
  have k := h x m
  have p : 0 < s.length := List.length_pos_iff_exists_mem.mpr ⟨x,m⟩
  rw [List.length_erase_of_mem m] at l
  rw [erase_account _ m] at full
  omega

theorem exact_shape (fit : Six t) (dy : DyadicStep t)
    (n : 0 < t.capacity) (small : t.capacity ≤ 1024)
    (tot : 2048 ≤ total t.holds (slots t)) :
    t.capacity = 1024 ∧ ∃ x, 0 < x ∧ x < t.capacity ∧ t.holds x = 4 ∧
      ∀ y, 0 < y → y < t.capacity → y ≠ x → t.holds y = 2 := by
  have zero := zero_root t fit n small tot
  have zr : 0 ∈ slots t := List.mem_range.mpr n
  let s := (slots t).erase 0
  have nd : s.Nodup := List.nodup_range.erase _
  have size : s.length = t.capacity - 1 := by
    rw [List.length_erase_of_mem zr,slots,List.length_range]
  have largeS : 2048 ≤ total t.holds s := by
    rw [erase_account _ zr,zero,Nat.zero_add] at tot
    exact tot
  have ex : ∃ x ∈ s, 3 ≤ t.holds x := by
    apply Classical.byContradiction
    intro h
    have upper : total t.holds s ≤ s.length * 2 :=
      flat_bound t fun x m => Nat.le_of_not_gt fun g => h ⟨x,m,g⟩
    omega
  obtain ⟨x,m,bigX⟩ := ex
  have xpos : 0 < x := Nat.pos_of_ne_zero (by intro e; rw [e,zero] at bigX; omega)
  have xs := List.mem_range.mp (List.mem_of_mem_erase m)
  have each (y) (hy : y ∈ s.erase x) : t.holds y ≤ 2 := by
    have yr := List.mem_range.mp (List.mem_of_mem_erase (List.mem_of_mem_erase hy))
    have ne : y ≠ x := by intro e; subst y; exact nd.not_mem_erase hy
    exact Nat.le_of_not_gt fun g => ne (one_exception t fit dy yr xs g bigX)
  have k := flat_bound t each
  have dim := List.length_erase_of_mem m
  have top := at_most_six t fit xs
  rw [erase_account _ m] at largeS
  have twice : ∃ y ∈ s.erase x, 2 ≤ t.holds y := by
    apply Classical.byContradiction
    intro h
    have u : total t.holds (s.erase x) ≤ (s.erase x).length * 1 :=
      flat_bound t fun y my => Nat.le_of_not_gt fun g => h ⟨y,my,g⟩
    omega
  obtain ⟨y,my,h2⟩ := twice
  have u : Heavy t x := ⟨xs,by omega⟩
  have v : Heavy t y :=
    ⟨List.mem_range.mp (List.mem_of_mem_erase (List.mem_of_mem_erase my)),h2⟩
  have xy : x ≠ y := by intro e; subst y; exact nd.not_mem_erase my
  have h := two_counts t u v xy
  have hh := fit x y (positive t u) (positive t v)
  refine ⟨by omega,x,xpos,xs,by omega,?_⟩
  intro z p r nz
  have ez : z ∈ s := (List.mem_erase_of_ne (Nat.ne_of_gt p)).mpr (List.mem_range.mpr r)
  exact full_flat t each (by omega) ((List.mem_erase_of_ne nz).mpr ez)

theorem need_for_17 (vol : 2048 ≤ total t.holds (slots t))
    (dy : DyadicStep t) (ok : Six t) (pages : Nat)
    (size : t.capacity ≤ 128 * (pages + 1)) : 8 ≤ pages := by
  apply Nat.le_of_not_gt
  intro bad
  have pos : 0 < t.capacity := by
    by_cases z : t.capacity = 0
    · simp [slots,z,total] at vol
    · omega
  obtain ⟨n,x,_,high,h4,all⟩ := exact_shape t ok dy pos (by omega) vol
  -- An off-path external record r and a different ordinary slot b.
  let r := if x = 128 then 129 else 128
  let b := if x = 1 then 2 else 1
  have rp : 128 ≤ r ∧ r ≤ 129 ∧ r ≠ x := by unfold r; split <;> omega
  have bp : 1 ≤ b ∧ b ≤ 2 ∧ b ≠ x := by unfold b; split <;> omega
  have rs : r < t.capacity := by omega
  have bs : b < t.capacity := by omega
  have hr := all r (by omega) rs rp.2.2
  have hb := all b (by omega) bs bp.2.2
  have xx : Heavy t x := ⟨high, by omega⟩
  have rr : Heavy t r := ⟨rs, by omega⟩
  have bb : Heavy t b := ⟨bs, by omega⟩
  have xp := positive t xx
  have bpos := positive t bb
  have rpos := positive t rr
  have no : ¬(t.above r x = true ∨ t.above r b = true) := by
    intro a
    have w := three_positive t ok xp bpos rpos (by omega) (by omega)
      (by omega) xp bpos (.inl (t.here x)) (.inr (t.here b)) a
    omega
  have parent0 : t.up r = 0 := by
    have dif : t.up r ≠ r := by
      have v := t.less r (by omega)
      intro eq
      rw [eq] at v
      omega
    by_cases zero : t.up r = 0
    · exact zero
    by_cases e : t.up r = x
    · have a := t.parent r
      rw [e] at a
      have w := three_positive t ok xp bpos rpos (by omega) (by omega)
        (by omega) rpos bpos (.inl a) (.inr (t.here b)) (.inl (t.here r))
      omega
    have h2 := all _ (Nat.pos_of_ne_zero zero) (t.valid r rs) e
    have pp : Positive t (t.up r) := ⟨t.valid r rs,by omega⟩
    have w := three_positive t ok xp rpos pp (by omega) e dif
      xp rpos (.inl (t.here x)) (.inr (t.here r)) (.inr (t.parent _))
    omega
  have live : relevant t r = true := List.any_eq_true.mpr
    ⟨r,List.mem_range.mpr rs, by simp [t.here,hr]⟩
  have outsidePage := mem_other t (x:=x) (y:=b) rs live (by unfold page; omega)
    (.inl (by rw [parent0]; exact t.root x)) (fun h => no (.inl h)) (fun h => no (.inr h))
  have one : 0 < (other t x b).length := List.length_pos_iff_exists_mem.mpr ⟨_,outsidePage⟩
  have lo := two_counts t xx bb (by omega)
  have hi := ok x b xp bpos
  omega

-- Pair the 2,048 bottom pages by sibling. A query in a left page
-- forces either a hash for its right sibling or that sibling page.
-- Give an uncached sibling a dummy slot on its own bottom page.
-- No two left targets in different pairs may need two distinct
-- additional pages outside the header under a 14-page cap.
theorem fourteen_impossible (w : Nat → Nat)
    (nonzero : ∀ x, x < 1024 → w x ≠ 0)
    (unique : ∀ x, x < 1024 → ∀ y, y < 1024 → w x = w y → x = y)
    (budget : ∀ x, x < 1024 → ∀ y, y < 1024 → x ≠ y →
      0 < page (w x) → 0 < page (w y) → page (w x) = page (w y)) : False := by
  have d : ((List.range 1024).map w).Nodup := by
    apply image_distinct w List.nodup_range
    exact fun x hx y hy => unique x (List.mem_range.mp hx) y (List.mem_range.mp hy)
  obtain ⟨r,mem,out⟩ := outside d (r:=firstPage) (by simp [firstPage])
  obtain ⟨x,hx,rfl⟩ := List.mem_map.mp mem
  have ix := List.mem_range.mp hx
  have px : 0 < page (w x) := Nat.pos_of_ne_zero (fun e => out (first_slots (nonzero x ix) e))
  have sub : (List.range 1024).map w ⊆ firstPage ++ onePage (page (w x)) := by
    intro u hu
    obtain ⟨y,hy,rfl⟩ := List.mem_map.mp hu
    have iy := List.mem_range.mp hy
    rw [List.mem_append]
    by_cases g : page (w y) = 0
    · exact .inl (first_slots (nonzero y iy) g)
    refine .inr (page_slots ?_)
    by_cases e : y = x
    · rw [e]
    · exact budget y iy x ix e (Nat.pos_of_ne_zero g) px
  have k := d.length_le_of_subset sub
  simp [firstPage,onePage] at k

-- Packet pages. Blocks have 512 consecutive 33-byte records. The
-- same lower digest page serves 128 such blocks.
def first (b : Nat) := 33 * 512 * b / 4096
def last (b : Nat) := (33 * 512 * b + 33 * 512 - 1) / 4096

theorem five_each (b : Nat) : last b = first b + 4 := by
  unfold first last
  omega

theorem distant {a b : Nat} (e : a+2 ≤ b) : last a < first b := by
  unfold first last
  omega

theorem anchor (i j : Nat) (hi : i < 2048) (hj : j < 2048) :
    ∃ a b, a < 262144 ∧ b < 262144 ∧ a / 128 = i ∧ b / 128 = j ∧
      (last a < first b ∨ last b < first a) := by
  by_cases e : i=j
  · subst j
    exact ⟨128*i,128*i+2,by omega,by omega,by omega,by omega,.inl (distant (by omega))⟩
  refine ⟨128*i,128*j,by omega,by omega,by omega,by omega,?_⟩
  rcases Nat.lt_or_gt_of_ne e with l|l
  · exact .inl (distant (by omega))
  · exact .inr (distant (by omega))

-- Three constructive directories, plus a regular comparator.
-- All numbers in Region describe intervals of the 2,048 lower pages.
inductive Layout where
  | regular | tight | mixed | small

def middle : Layout → Nat
  | .regular => 16
  | .tight => 15
  | .mixed => 14
  | .small => 8

def peak : Layout → Nat
  | .regular | .tight => 15
  | .mixed => 16
  | .small => 17

structure Region where
  start : Nat
  length : Nat
  header : Nat
  dir : Nat
  width : Nat

-- A zero dir means the header entry covers the interval directly.
-- Otherwise, dir is the one additional page of subsidiary records.
def region : Layout → Nat → Region
  | .regular, i => ⟨128*(i/128),128,1+i/128,1+i/128,1⟩
  | .tight, i =>
    if i < 224 then ⟨2*(i/2),2,1+i/2,0,2⟩
    else if i < 256 then ⟨224,32,113,1,1⟩
    else ⟨128*(i/128),128,112+i/128,i/128,1⟩
  | .mixed, i =>
    if i < 256 then ⟨0,256,1,1,2⟩
    else if i < 480 then ⟨2*(i/2),2,2+(i-256)/2,0,2⟩
    else if i < 512 then ⟨480,32,114,2,1⟩
    else ⟨128*(i/128),128,111+i/128,i/128-1,1⟩
  | .small, i => ⟨256*(i/256),256,1+i/256,1+i/256,2⟩

def Good (n i : Nat) (g : Region) :=
  1 ≤ g.header ∧ g.header ≤ 127 ∧ g.dir ≤ n ∧
  g.start ≤ i ∧ i < g.start + g.length ∧ g.start + g.length ≤ 2048 ∧
  (g.length = 2 ∨ g.length = 32 ∨ g.length = 128 ∨ g.length = 256) ∧
  g.start % g.length = 0 ∧ (g.width = 1 ∨ g.width = 2) ∧ g.length % g.width = 0 ∧
  (if g.dir = 0 then g.width = g.length
   else 3 ≤ g.length / g.width ∧ g.length / g.width ≤ 128)

theorem good_regions (l : Layout) {i} (h : i < 2048) :
    Good (middle l) i (region l i) := by
  cases l <;> simp only [middle,region] <;> repeat' first | split
  all_goals simp [Good] <;> omega

def Compatible (g h : Region) : Prop :=
  (g.start < h.start+h.length ∧ h.start < g.start+g.length) ∨
    g.header = h.header ∨ (g.dir ≠ 0 ∧ g.dir = h.dir) →
    g.start = h.start ∧ g.length = h.length ∧ g.header = h.header ∧
    g.dir = h.dir ∧ g.width = h.width

theorem unique_regions (l : Layout) {i j} (hi : i < 2048) (hj : j < 2048) :
    Compatible (region l i) (region l j) := by
  cases l <;> simp only [region] <;> repeat' first | split
  all_goals simp [Compatible] <;> omega

def dirs (x y : Nat) : Nat :=
  if x = 0 then (if y = 0 then 0 else 1)
  else if y = 0 ∨ x = y then 1 else 2

-- If both requests use the same lower pages, this conservative
-- expression charges those lower pages twice. It charges a directory
-- page just once even when both requests visit it.
def allowance (l : Layout) (i j : Nat) :=
  let x := region l i
  let y := region l j
  11 + x.width + y.width + dirs x.dir y.dir

theorem within (l : Layout) {i j} (hi : i < 2048) (hj : j < 2048) :
    allowance l i j ≤ peak l := by
  cases l <;> simp only [allowance,region,peak] <;> repeat' first | split
  all_goals simp [dirs] <;> repeat' split
  all_goals omega

theorem endpoints (l : Layout) :
    allowance l 0 2047 = peak l ∧
    (region l 0).start + (region l 0).length ≤ (region l 2047).start := by
  cases l <;> decide

theorem space_and_reads :
    (4096 * (2049 + middle .regular), peak .regular) = (8458240,15) ∧
    (4096 * (2049 + middle .tight), peak .tight) = (8454144,15) ∧
    (4096 * (2049 + middle .mixed), peak .mixed) = (8450048,16) ∧
    (4096 * (2049 + middle .small), peak .small) = (8425472,17) := by
  decide

end DirectoryLimit
