/- Whole levels in a binary tree. A flag at position i - 1 says
   whether to store all 2^i hashes at depth i below the root.
   Each hash is 32 bytes. Packet words are 33 bytes. A host read
   includes four bytes for the cursor. Only logical payload counts. -/
import Init

namespace WholeLevels

abbrev Plan := List Bool

def bit (b : Bool) : Nat := if b then 1 else 0

def weight : Plan → Nat
  | [] => 0
  | b :: p => bit b + 2 * weight p

def slots : Plan → Nat
  | [] => 0
  | b :: p => 2 * bit b + 2 * slots p

def storage (p : Plan) := 32 * slots p

theorem slot_count (p : Plan) : slots p = 2 * weight p := by
  induction p with
  | nil => rfl
  | cons b p ih => rw [slots, weight, ih]; omega

theorem memory (p : Plan) : storage p = 64 * weight p := by
  rw [storage, slot_count]
  omega

theorem weight_bound (p : Plan) : weight p < 2 ^ p.length := by
  induction p with
  | nil => decide
  | cons b p ih =>
    rw [weight, List.length_cons, Nat.pow_succ]
    cases b <;> simp only [bit, Bool.false_eq_true, ↓reduceIte] <;> omega

theorem weight_inj {x y : Plan} (len : x.length = y.length)
    (eq : weight x = weight y) : x = y := by
  induction x generalizing y with
  | nil => simpa using len.symm
  | cons b x ih =>
    match y with
    | [] => simp at len
    | c :: y =>
      have h : x.length = y.length := by simpa using len
      rw [weight, weight] at eq
      cases b <;> cases c <;> simp only [bit, Bool.false_eq_true, ↓reduceIte] at eq
      all_goals first | omega | rw [ih h (by omega)]

def cover : Plan → Plan → Prop
  | [], [] => True
  | a :: x, b :: y => bit a ≤ bit b ∧ cover x y
  | _, _ => False

theorem cover_self (p : Plan) : cover p p := by
  induction p <;> simp_all [cover]

-- For each 1 in the budget, clear it, save the higher flags and
-- take every smaller level. The unchanged budget is also a candidate.
def below : Plan → List Plan
  | [] => []
  | b :: x => (if b then [false :: x] else []) ++
                  (below x).map (true :: ·)

def choices (x : Plan) : List Plan := x :: below x

theorem short_list (x : Plan) : (choices x).length ≤ x.length + 1 := by
  have h : (below x).length ≤ x.length := by
    induction x with
    | nil => decide
    | cons b x ih =>
      rw [below, List.length_append, List.length_map, List.length_cons]
      cases b <;> simp <;> omega
  simpa [choices] using h

theorem below_sound {x y : Plan} (h : y ∈ below x) :
    y.length = x.length ∧ weight y < weight x := by
  induction x generalizing y with
  | nil => simp [below] at h
  | cons b x ih =>
    rw [below, List.mem_append, List.mem_map] at h
    rcases h with head | ⟨z,hz,rfl⟩
    · cases b with
      | false => simp at head
      | true =>
        have : y = false :: x := by simpa using head
        rw [this, weight, weight]
        simp [bit]
    · obtain ⟨le,lt⟩ := ih hz
      rw [List.length_cons, List.length_cons, weight, weight]
      cases b <;> simp only [bit, Bool.false_eq_true, ↓reduceIte] <;> omega

theorem below_complete {x y : Plan} (le : y.length = x.length)
    (lt : weight y < weight x) : ∃ z ∈ below x, cover y z := by
  induction x generalizing y with
  | nil => simp [weight] at lt
  | cons b x ih =>
    match y with
    | [] => simp at le
    | a :: y =>
      rw [weight, weight] at lt
      have len : y.length = x.length := by simpa using le
      by_cases small : weight y < weight x
      · obtain ⟨z,hz,h⟩ := ih len small
        refine ⟨true :: z, ?_, ?_⟩
        · rw [below, List.mem_append, List.mem_map]
          exact Or.inr ⟨z,hz,rfl⟩
        · rw [cover]
          exact ⟨by cases a <;> decide, h⟩
      · have eq : weight y = weight x := by
          cases a <;> cases b <;> simp [bit] at lt <;> omega
        have xy := weight_inj len eq
        have head : a = false ∧ b = true := by
          cases a <;> cases b <;> simp [bit] at * <;> omega
        obtain ⟨rfl,rfl⟩ := head
        rw [xy]
        exact ⟨false :: x, by simp [below], cover_self _⟩

theorem choices_sound {x y : Plan} (h : y ∈ choices x) :
    y.length = x.length ∧ weight y ≤ weight x := by
  rcases List.mem_cons.mp h with rfl | hm
  · exact ⟨rfl,Nat.le_refl _⟩
  · exact ⟨(below_sound hm).1, Nat.le_of_lt (below_sound hm).2⟩

theorem choices_complete {x y : Plan} (len : y.length = x.length)
    (budget : weight y ≤ weight x) : ∃ z ∈ choices x, cover y z := by
  rcases Nat.eq_or_lt_of_le budget with h | h
  · rw [weight_inj len h]
    exact ⟨x, List.mem_cons_self, cover_self _⟩
  · obtain ⟨z,hz,hy⟩ := below_complete len h
    exact ⟨z, List.mem_cons_of_mem _ hz, hy⟩

def flags : Nat → Nat → Plan
  | 0, _ => []
  | d+1, m => (m % 2 == 1) :: flags d (m / 2)

theorem flags_length (d m : Nat) : (flags d m).length = d := by
  induction d generalizing m <;> simp_all [flags]

theorem flags_weight {d m : Nat} (h : m < 2^d) :
    weight (flags d m) = m := by
  induction d generalizing m with
  | zero => simp [flags, weight]; simp at h; omega
  | succ d ih =>
    rw [Nat.pow_succ] at h
    rw [flags, weight, ih (by omega), bit]
    simp only [beq_iff_eq]
    split <;> omega

def mask (d cap : Nat) := flags d (min (cap / 64) (2^d - 1))

theorem mask_len (d cap : Nat) : (mask d cap).length = d := flags_length _ _

theorem mask_value (d cap : Nat) :
    weight (mask d cap) = min (cap / 64) (2^d - 1) := by
  have pos : 0 < 2^d := Nat.pow_pos (by decide)
  exact flags_weight (by omega)

theorem mask_fits {p : Plan} {d : Nat} (len : p.length = d) (cap : Nat) :
    storage p ≤ cap ↔ weight p ≤ weight (mask d cap) := by
  have bw := weight_bound p
  rw [len] at bw
  rw [memory, mask_value]
  omega

/- The same tree walk can be priced in different units. A cached
   terminal must cost at most one packet. For a full binary fold
   with P packet leaves and H cached terminals, computing all P leaf
   hashes and all branch hashes takes 2P+H-1 hash invocations. -/
structure Tariff where
  saved : Nat
  packet : Nat
  base : Nat
  cheaper : saved ≤ packet

def payload : Tariff := ⟨32, 33, 4, by decide⟩
def effort : Tariff := ⟨1, 2, 0, by decide⟩
def packets : Tariff := ⟨0, 1, 0, by decide⟩
def terminals : Tariff := ⟨1, 1, 0, by decide⟩

/- A subtree with no selected packet costs one digest at its first
   retained level. With no such level it costs all raw packet words.
   "raw" is the price when the subtree root itself is unavailable. -/

def price (w : Tariff) (b : Bool) (u : Nat) := if b then w.saved else u

def raw (w : Tariff) : Plan → Nat
  | [] => w.packet
  | b :: p => 2 * price w b (raw w p)

theorem raw_ge (w : Tariff) (p : Plan) : w.saved ≤ raw w p := by
  induction p with
  | nil => exact w.cheaper
  | cons b p ih => rw [raw, price]; split <;> omega

theorem price_le (w : Tariff) (b : Bool) (p : Plan) : price w b (raw w p) ≤ raw w p := by
  have h := raw_ge w p
  rw [price]; split <;> omega

theorem price_mono (w : Tariff) {a b : Bool} {x y : Nat} (le : bit a ≤ bit b)
    (high : w.saved ≤ x) (less : y ≤ x) : price w b y ≤ price w a x := by
  cases a <;> cases b <;> simp_all [bit, price]

theorem raw_mono (w : Tariff) {x y : Plan} (h : cover x y) : raw w y ≤ raw w x := by
  induction x generalizing y with
  | nil => cases y <;> simp_all [cover]
  | cons a x ih =>
    match y with
    | [] => simp [cover] at h
    | b :: y =>
      rw [cover] at h
      rw [raw, raw]
      exact Nat.mul_le_mul_left 2 (price_mono w h.1 (raw_ge w _) (ih h.2))

abbrev Counts := Nat → Nat
def shift (f : Counts) : Counts := fun i => f (i+1)
def valid (f : Counts) := ∀ i, f (i+1) ≤ 2 * f i

theorem tail_valid {f : Counts} (h : valid f) : valid (shift f) := fun i => h (i+1)

-- At each edge 2*a - b children contain no selected leaf.
def traffic (w : Tariff) : Plan → Counts → Nat
  | [], f => f 0 * w.packet
  | b :: p, f => (2 * f 0 - f 1) * price w b (raw w p) + traffic w p (shift f)

theorem adds_help (w : Tariff) {x y : Plan} (h : cover x y) (f : Counts) :
    traffic w y f ≤ traffic w x f := by
  induction x generalizing y f with
  | nil => cases y <;> simp_all [cover]
  | cons a x ih =>
    match y with
    | [] => simp [cover] at h
    | b :: y =>
      rw [cover] at h
      rw [traffic, traffic]
      exact Nat.add_le_add
        (Nat.mul_le_mul_left _ (price_mono w h.1 (raw_ge w _) (raw_mono w h.2)))
        (ih h.2 _)

-- The equivalent expression below has nonnegative coefficients.
def excess (w : Tariff) : Plan → Counts → Nat
  | [], _ => 0
  | b :: p, f => f 1 * (raw w p - price w b (raw w p)) + excess w p (shift f)

private theorem edge_math {m n x y : Nat} (ok : m ≤ 2 * n) (le : x ≤ y) :
    (2 * n - m) * x + m * y = n * (2*x) + m * (y-x) := by
  have a := Nat.mul_le_mul_right x ok
  have b := Nat.mul_le_mul_left m le
  rw [Nat.sub_mul, Nat.mul_sub, ← Nat.mul_assoc n, Nat.mul_comm n 2]
  omega

theorem account (w : Tariff) (p : Plan) {f : Counts} (ok : valid f) :
    traffic w p f = f 0 * raw w p + excess w p f := by
  induction p generalizing f with
  | nil => simp [traffic, raw, excess]
  | cons b p ih =>
    rw [traffic, ih (tail_valid ok), excess, raw, ← Nat.add_assoc, ← Nat.add_assoc]
    exact congrArg (· + excess w p (shift f)) (edge_math (ok 0) (price_le w b p))

theorem excess_mono (w : Tariff) (p : Plan) {f g : Counts} (le : ∀ i, f i ≤ g i) :
    excess w p f ≤ excess w p g := by
  induction p generalizing f g with
  | nil => exact Nat.le_refl _
  | cons b p ih =>
    rw [excess, excess]
    exact Nat.add_le_add (Nat.mul_le_mul_right _ (le 1)) (ih (fun i => le (i+1)))

theorem profile_mono (w : Tariff) (p : Plan) {f g : Counts} (hf : valid f) (hg : valid g)
    (le : ∀ i, f i ≤ g i) : traffic w p f ≤ traffic w p g := by
  rw [account w p hf, account w p hg]
  exact Nat.add_le_add (Nat.mul_le_mul_right _ (le 0)) (excess_mono w p le)

def most (q : Nat) : Counts := fun i => min q (2^i)

theorem most_valid (q : Nat) : valid (most q) := by
  intro i
  simp only [most, Nat.pow_succ]
  omega

def worst (w : Tariff) (p : Plan) (q : Nat) := w.base + traffic w p (most q)

theorem worst_mono (w : Tariff) {x y : Plan} (h : cover x y) (q : Nat) :
    worst w y q ≤ worst w x q := Nat.add_le_add_left (adds_help w h _) w.base

theorem count_mono (w : Tariff) (p : Plan) {q n : Nat} (h : q ≤ n) :
    worst w p q ≤ worst w p n := by
  have le : ∀ i, most q i ≤ most n i := by intro i; simp only [most]; omega
  exact Nat.add_le_add_left (profile_mono w p (most_valid q) (most_valid n) le) w.base

/- Each true leaf is a distinct requested packet. Duplicated requests
   need only one true leaf. The labels contain no packet data. -/
inductive Tree where
  | leaf : Bool → Tree
  | fork : Tree → Tree → Tree

open Tree

def full : Tree → Nat → Prop
  | leaf _, 0 => True
  | fork l r, h+1 => full l h ∧ full r h
  | _, _ => False

def total : Tree → Nat
  | leaf b => bit b
  | fork l r => total l + total r

def cells : Tree → Counts
  | t, 0 => min 1 (total t)
  | leaf _, _+1 => 0
  | fork l r, i+1 => cells l i + cells r i

theorem cells_total (t : Tree) (i : Nat) : cells t i ≤ total t := by
  induction i generalizing t with
  | zero => simp [cells]; omega
  | succ i ih =>
    cases t with
    | leaf => simp [cells]
    | fork l r => rw [cells, total]; exact Nat.add_le_add (ih l) (ih r)

theorem cells_bound (t : Tree) (i : Nat) : cells t i ≤ most (total t) i := by
  have byLevel : cells t i ≤ 2^i := by
    induction i generalizing t with
    | zero => simp [cells]; omega
    | succ i ih =>
      cases t with
      | leaf => simp [cells]
      | fork l r =>
        rw [cells, Nat.pow_succ]
        have := ih l
        have := ih r
        omega
  exact Nat.le_min.mpr ⟨cells_total t i, byLevel⟩

theorem cells_valid (t : Tree) : valid (cells t) := by
  intro i
  induction i generalizing t with
  | zero =>
    cases t with
    | leaf => simp [cells]
    | fork l r => simp only [cells, total]; omega
  | succ i ih =>
    cases t with
    | leaf => simp [cells]
    | fork l r =>
      rw [cells, cells]
      have := ih l
      have := ih r
      omega

-- Split a request count as evenly as possible at every fork.
def spread : Nat → Nat → Tree
  | 0, q => leaf (q != 0)
  | d+1, q => fork (spread d ((q+1)/2)) (spread d (q/2))

theorem spread_full (d q : Nat) : full (spread d q) d := by
  induction d generalizing q with
  | zero => trivial
  | succ d ih => exact ⟨ih _, ih _⟩

theorem spread_total {d q : Nat} (fit : q ≤ 2^d) : total (spread d q) = q := by
  induction d generalizing q with
  | zero =>
    simp only [Nat.pow_zero] at fit
    simp only [spread, total, bit, bne_iff_ne]
    split <;> omega
  | succ d ih =>
    rw [Nat.pow_succ] at fit
    rw [spread, total, ih (by omega), ih (by omega)]
    omega

theorem spread_cells {d q i : Nat} (fit : q ≤ 2^d) (hi : i ≤ d) :
    cells (spread d q) i = most q i := by
  induction i generalizing d q with
  | zero =>
    rw [cells, spread_total fit, most, Nat.pow_zero, Nat.min_comm]
  | succ i ih =>
    match d with
    | 0 => omega
    | k+1 =>
      rw [Nat.pow_succ] at fit
      have hk : i ≤ k := by omega
      rw [spread, cells, ih (by omega) hk, ih (by omega) hk]
      simp only [most, Nat.pow_succ]
      omega

-- Read an entire packet at a leaf. A retained digest replaces
-- precisely a child subtree containing no requested packet.
def fetch (w : Tariff) (b : Bool) (t : Tree) (ordinary : Nat) :=
  if b && total t == 0 then w.saved else ordinary

def readTree (w : Tariff) : Tree → Plan → Nat
  | leaf _, _ => w.packet
  | fork _ _, [] => w.packet  -- unused for a full tree
  | fork l r, b :: p => fetch w b l (readTree w l p) + fetch w b r (readTree w r p)

theorem excess_zero (w : Tariff) (p : Plan) {f : Counts} (hz : ∀ i, f i = 0) : excess w p f = 0 := by
  induction p generalizing f with
  | nil => rfl
  | cons b p ih =>
    rw [excess, hz, ih (f := shift f) (fun i => hz (i+1))]
    simp

theorem excess_linear (w : Tariff) (p : Plan) (f g : Counts) :
    excess w p (fun i => f i + g i) = excess w p f + excess w p g := by
  induction p generalizing f g with
  | nil => rfl
  | cons b p ih =>
    rw [excess, excess, excess, Nat.add_mul, show shift (fun i => f i + g i) =
        fun i => shift f i + shift g i from rfl, ih]
    omega

theorem excess_local (w : Tariff) (p : Plan) {f g : Counts} (h : ∀ i ≤ p.length, f i = g i) :
    excess w p f = excess w p g := by
  induction p generalizing f g with
  | nil => rfl
  | cons b p ih =>
    rw [excess, excess, h 1 (by simp)]
    exact congrArg (_ + ·) (ih (fun i hi => h (i+1) (by simpa using hi)))

theorem child_price (w : Tariff) {t : Tree} {p : Plan} (b : Bool)
    (ih : readTree w t p = raw w p + excess w p (cells t)) :
    fetch w b t (readTree w t p) = price w b (raw w p) +
      cells t 0 * (raw w p - price w b (raw w p)) + excess w p (cells t) := by
  rw [ih, cells, fetch]
  have bound := price_le w b p
  by_cases empty : total t = 0
  · have z : ∀ i, cells t i = 0 := by
      intro i
      have := cells_total t i
      omega
    rw [excess_zero w p z]
    cases b <;> simp [empty, price]
  · rw [Nat.min_eq_left (by omega : 1 ≤ total t), Nat.one_mul]
    have he : (total t == 0) = false := by simpa using empty
    rw [he, Bool.and_false]
    simp only [Bool.false_eq_true, ↓reduceIte]
    omega

theorem tree_account (w : Tariff) {t : Tree} {p : Plan} (h : full t p.length) :
    readTree w t p = raw w p + excess w p (cells t) := by
  induction p generalizing t with
  | nil => cases t <;> simp_all [full, readTree, raw, excess]
  | cons b p ih =>
    match t with
    | leaf _ => simp [full] at h
    | fork l r =>
      rw [List.length_cons, full] at h
      rw [readTree, child_price w b (ih h.1), child_price w b (ih h.2), raw, excess]
      have eq : shift (cells (fork l r)) = fun i => cells l i + cells r i := by
        funext i
        unfold shift; rw [cells]
      rw [eq, excess_linear w, show cells (fork l r) 1 = cells l 0 + cells r 0 from congrFun eq 0, Nat.add_mul]
      omega

theorem read_eq (w : Tariff) {t : Tree} {p : Plan} (h : full t p.length) (pos : 0 < total t) :
    readTree w t p = traffic w p (cells t) := by
  rw [tree_account w h, account w _ (cells_valid t), cells, Nat.min_eq_left pos, Nat.one_mul]

theorem all_reads (w : Tariff) {t : Tree} {p : Plan} {q : Nat} (h : full t p.length)
    (pos : 0 < total t) (limit : total t ≤ q) : w.base + readTree w t p ≤ worst w p q := by
  apply Nat.le_trans _ (count_mono w p limit)
  rw [read_eq w h pos]
  exact Nat.add_le_add_left
    (profile_mono w _ (cells_valid t) (most_valid _) (cells_bound t)) w.base

theorem reached (w : Tariff) (p : Plan) {q : Nat} (pos : 0 < q) (fit : q ≤ 2^p.length) :
    w.base + readTree w (spread p.length q) p = worst w p q := by
  rw [worst, tree_account w (spread_full _ _), account w _ (most_valid _)]
  have e : excess w p (cells (spread p.length q)) = excess w p (most q) :=
    excess_local w _ (fun _ hi => spread_cells fit hi)
  rw [e, most, Nat.pow_zero, Nat.min_eq_right pos, Nat.one_mul]

/- Select a plan by an ordinary minimum over the short list. The
   guarantee below ranges over *all* feasible whole-level plans. -/
def scan (w : Tariff) (q : Nat) (p : Plan) : List Plan → Nat
  | [] => worst w p q
  | y :: ys => min (worst w y q) (scan w q p ys)

theorem scan_le (w : Tariff) (q : Nat) {p y : Plan} {ps : List Plan}
    (h : y ∈ p :: ps) : scan w q p ps ≤ worst w y q := by
  induction ps with
  | nil =>
    have : y = p := by simpa using h
    simp [this, scan]
  | cons z ps ih =>
    rw [scan]
    by_cases he : y = z
    · subst y; exact Nat.min_le_left _ _
    · have mem : y ∈ p :: ps := by simpa [he] using h
      exact Nat.le_trans (Nat.min_le_right _ _) (ih mem)

theorem scan_mem (w : Tariff) (q : Nat) (p : Plan) (ps : List Plan) :
    ∃ z ∈ p :: ps, scan w q p ps = worst w z q := by
  induction ps with
  | nil => exact ⟨p, List.mem_cons_self, rfl⟩
  | cons y ys ih =>
    obtain ⟨z,hz,eq⟩ := ih
    rw [scan, eq]
    rcases Nat.le_total (worst w y q) (worst w z q) with le | le
    · exact ⟨y, by simp, Nat.min_eq_left le⟩
    · refine ⟨z, ?_, Nat.min_eq_right le⟩
      simp only [List.mem_cons] at hz ⊢
      exact hz.imp_right Or.inr

def optimum (w : Tariff) (d cap q : Nat) :=
  let m := mask d cap
  scan w q m (below m)

theorem cheap (d cap : Nat) : (choices (mask d cap)).length ≤ d+1 := by
  simpa [mask_len] using short_list (mask d cap)

theorem lower_bound (w : Tariff) {p : Plan} {d cap : Nat} (len : p.length = d)
    (fit : storage p ≤ cap) (q : Nat) : optimum w d cap q ≤ worst w p q := by
  obtain ⟨z,hz,inc⟩ := choices_complete (len.trans (mask_len d cap).symm)
      ((mask_fits len cap).mp fit)
  exact Nat.le_trans (scan_le w q hz) (worst_mono w inc q)

theorem attainable (w : Tariff) (d cap q : Nat) :
    ∃ p ∈ choices (mask d cap), p.length = d ∧ storage p ≤ cap ∧
      worst w p q = optimum w d cap q := by
  obtain ⟨p,hp,he⟩ := scan_mem w q (mask d cap) (below (mask d cap))
  obtain ⟨hl,hw⟩ := choices_sound (x := mask d cap) hp
  have len := hl.trans (mask_len _ _)
  exact ⟨p,hp,len,(mask_fits len cap).mpr hw, he.symm⟩

def meets (w : Tariff) (d cap q budget : Nat) : Prop :=
  ∃ p : Plan, p.length = d ∧ storage p ≤ cap ∧
    ∀ t : Tree, full t d → 0 < total t → total t ≤ q → w.base + readTree w t p ≤ budget

theorem exact_test (w : Tariff) {d cap q budget : Nat} (pos : 0 < q) (enough : q ≤ 2^d) :
    meets w d cap q budget ↔ optimum w d cap q ≤ budget := by
  constructor
  · rintro ⟨p,len,hs,guarantee⟩
    have amt := spread_total enough
    have ans := guarantee (spread d q) (spread_full d q) (by omega) (by omega)
    have eq := reached w p pos (by rw [len]; exact enough)
    rw [len] at eq
    rw [eq] at ans
    exact Nat.le_trans (lower_bound w len hs q) ans
  · intro best
    obtain ⟨p,_,len,hs,eq⟩ := attainable w d cap q
    refine ⟨p,len,hs,?_⟩
    intro t ht hpos htq
    rw [← len] at ht
    rw [← eq] at best
    exact Nat.le_trans (all_reads w ht hpos htq) best

theorem larger (w : Tariff) {d a b q : Nat} (le : a ≤ b) :
    optimum w d b q ≤ optimum w d a q := by
  obtain ⟨p,_,len,hs,eq⟩ := attainable w d a q
  rw [← eq]
  exact lower_bound w len (Nat.le_trans hs le) q

/- Depth 27, at most two selected packets, 64 KiB of payload. -/
def examplePlan := flags 27 (2^2 + 2^9 + 2^17)

set_option maxRecDepth 8192 in
theorem three_rows :
    examplePlan.length = 27 ∧ storage examplePlan = 8421632 ∧
    worst payload examplePlan 1 = 29348 ∧ worst payload examplePlan 2 = 58436 := by
  decide +kernel

set_option maxRecDepth 8192 in
set_option maxHeartbeats 1000000 in
theorem with_rows : optimum payload 27 8421632 2 = 58436 := by decide +kernel

set_option maxRecDepth 8192 in
set_option maxHeartbeats 2500000 in
theorem one_less : optimum payload 27 8421631 2 = 66500 := by decide +kernel

theorem threshold (cap : Nat) : meets payload 27 cap 2 65536 ↔ 8421632 ≤ cap := by
  rw [exact_test payload (by decide) (by decide)]
  constructor
  · intro fit
    by_cases h : 8421632 ≤ cap
    · exact h
    have low := larger payload (d := 27) (q := 2) (show cap ≤ 8421631 by omega)
    rw [one_less] at low
    omega
  · intro h
    have high := larger payload (d := 27) (q := 2) h
    rw [with_rows] at high
    omega

/- Comparator with the same joint traversal. Keep every row
   through a chosen depth. Depths beyond the tree just keep all. -/
def dense : Nat → Nat → Plan
  | 0, _ => []
  | d+1, t => (t != 0) :: dense d (t-1)

theorem dense_length (d t : Nat) : (dense d t).length = d := by
  induction d generalizing t <;> simp_all [dense]

theorem dense_cover (d : Nat) {s t : Nat} (h : s ≤ t) :
    cover (dense d s) (dense d t) := by
  induction d generalizing s t with
  | zero => exact cover_self _
  | succ d ih =>
    rw [dense, dense, cover]
    refine ⟨?_, ih (by omega)⟩
    simp only [bit, bne_iff_ne]
    split <;> split <;> omega

theorem covered_space {x y : Plan} (h : cover x y) : storage x ≤ storage y := by
  induction x generalizing y with
  | nil => simp [storage, slots]
  | cons b x ih =>
    match y with
    | [] => simp [cover] at h
    | c :: y =>
      rw [cover] at h
      have h₁ := h.1
      have h₂ := ih h.2
      rw [memory, memory] at h₂
      rw [memory, memory, weight, weight]
      omega

set_option maxRecDepth 8192 in
theorem near_dense :
    storage (dense 27 17) = 8388544 ∧ worst payload (dense 27 17) 2 = 68612 ∧
    storage (dense 27 18) = 16777152 ∧ worst payload (dense 27 18) 2 = 34884 :=
  by decide +kernel

theorem dense_threshold (cap : Nat) :
    (∃ t, storage (dense 27 t) ≤ cap ∧ worst payload (dense 27 t) 2 ≤ 65536)
    ↔ 16777152 ≤ cap := by
  obtain ⟨_,slow,large,fast⟩ := near_dense
  constructor
  · rintro ⟨t,h1,h2⟩
    by_cases lo : t ≤ 17
    · have h := worst_mono payload (dense_cover 27 lo) 2
      omega
    · have h := covered_space (dense_cover 27 (show 18 ≤ t by omega))
      omega
  · intro h
    exact ⟨18, by omega, by omega⟩

/- A concrete read trace. A path is stored in reverse order, so
   a descent pushes the new direction onto the front of the path.
   Calls on malformed shapes are excluded by the full premise. -/
abbrev Path := List Bool

inductive Trace where
  | word : Path → Trace
  | cache : Path → Trace
  | merge : Trace → Trace → Trace

def takeChild (b : Bool) (t : Tree) (z : Path) (belowIt : Trace) : Trace :=
  if b && total t == 0 then .cache z else belowIt

def walk : Tree → Plan → Path → Trace
  | leaf _, _, z => .word z
  | fork _ _, [], z => .word z
  | fork l r, b :: p, z =>
    .merge (takeChild b l (false::z) (walk l p (false::z)))
           (takeChild b r (true::z) (walk r p (true::z)))

def charge (w : Tariff) : Trace → Nat
  | .word _ => w.packet
  | .cache _ => w.saved
  | .merge l r => charge w l + charge w r

theorem trace_price (w : Tariff) (t : Tree) (p : Plan) (z : Path) :
    charge w (walk t p z) = readTree w t p := by
  induction p generalizing t z with
  | nil => cases t <;> rfl
  | cons b p ih =>
    cases t with
    | leaf => rfl
    | fork l r =>
      rw [walk, charge, readTree]
      unfold takeChild fetch
      split <;> split <;> simp [charge, ih]

def work : Trace → Nat
  | .word _ => 1
  | .cache _ => 0
  | .merge l r => work l + work r + 1

def nWords : Trace → Nat
  | .word _ => 1
  | .cache _ => 0
  | .merge l r => nWords l + nWords r

def nSaved : Trace → Nat
  | .word _ => 0
  | .cache _ => 1
  | .merge l r => nSaved l + nSaved r

theorem trace_totals (tr : Trace) :
    charge payload tr = 33*nWords tr + 32*nSaved tr ∧
    charge effort tr = 2*nWords tr + nSaved tr ∧
    charge packets tr = nWords tr ∧ charge terminals tr = nWords tr + nSaved tr ∧
    charge effort tr = work tr + 1 := by
  induction tr with
  | word | cache => simp [charge, payload, effort, packets, terminals, work, nWords, nSaved]
  | merge l r il ir =>
    simp only [charge, work, nWords, nSaved]
    omega

theorem work_price (t : Tree) (p : Plan) (z : Path) :
    work (walk t p z) + 1 = readTree effort t p :=
  (trace_totals (walk t p z)).2.2.2.2.symm.trans (trace_price effort t p z)

theorem single_fold (p : Plan) {t : Tree} {q : Nat} (h : full t p.length)
    (pos : 0 < total t) (le : total t ≤ q) :
    work (walk t p []) + 1 ≤ worst effort p q := by
  rw [work_price, ← Nat.zero_add (readTree effort t p)]
  exact all_reads effort h pos le

theorem fold_attained (p : Plan) {q : Nat} (pos : 0 < q) (fit : q ≤ 2^p.length) :
    work (walk (spread p.length q) p []) + 1 = worst effort p q := by
  rw [work_price, ← Nat.zero_add (readTree effort _ _)]
  exact reached effort p pos fit

-- The same witness attains each entry. Work counts one evaluation
-- of the trace, with exactly one candidate value per marked packet.
set_option maxRecDepth 8192 in
theorem work_example :
    worst packets examplePlan 2 = 1024 ∧ worst terminals examplePlan 2 = 1794 ∧
    worst effort examplePlan 2 = 2818 ∧ worst effort (dense 27 18) 2 = 2082 ∧
    worst effort (dense 27 17) 2 = 4128 := by decide +kernel

/- Simultaneous constraints. Separate minima need not come from
   the same plan, even for identical packet requests. -/
def joint (d cap q bytes hashes : Nat) : Prop :=
  ∃ p : Plan, p.length = d ∧ storage p ≤ cap ∧
    ∀ t : Tree, full t d → 0 < total t → total t ≤ q →
      4 + charge payload (walk t p []) ≤ bytes ∧ work (walk t p []) ≤ hashes

def testBoth (d cap q bytes hashes : Nat) : Bool :=
  (choices (mask d cap)).any fun p =>
    decide (worst payload p q ≤ bytes ∧ worst effort p q ≤ hashes + 1)

theorem joint_exact {d cap q bytes hashes : Nat} (hq : 0 < q) (h : q ≤ 2^d) :
    joint d cap q bytes hashes ↔ testBoth d cap q bytes hashes = true := by
  unfold testBoth
  simp only [List.any_eq_true, decide_eq_true_eq]
  constructor
  · rintro ⟨p,len,fit,good⟩
    have ok := spread_total h
    obtain ⟨a,b⟩ := good (spread d q) (spread_full d q) (by omega) (by omega)
    rw [trace_price] at a
    have fit' : q ≤ 2^p.length := by rw [len]; exact h
    have e₁ := reached payload p hq fit'
    have e₂ := fold_attained p hq fit'
    rw [len] at e₁ e₂
    change 4 + readTree payload (spread d q) p = _ at e₁
    obtain ⟨z,hz,inc⟩ := choices_complete (len.trans (mask_len d cap).symm)
      ((mask_fits len cap).mp fit)
    have low₁ := worst_mono payload inc q
    have low₂ := worst_mono effort inc q
    exact ⟨z,hz,by omega,by omega⟩
  · rintro ⟨p,hp,b,hc⟩
    obtain ⟨hl,hw⟩ := choices_sound hp
    have len := hl.trans (mask_len _ _)
    refine ⟨p,len,(mask_fits len _).mpr hw,?_⟩
    intro t ht pos le
    rw [← len] at ht
    have wb := single_fold p ht pos le
    rw [trace_price]
    exact ⟨Nat.le_trans (all_reads payload ht pos le) b, by omega⟩

theorem increase_cap {d a b q r w : Nat} (h : a ≤ b)
    (ha : joint d a q r w) : joint d b q r w := by
  obtain ⟨p,len,fit,guarantee⟩ := ha
  exact ⟨p,len,Nat.le_trans fit h,guarantee⟩

-- 8 MiB plus 16 KiB. With 256 more bytes, row 3 fits alongside 9 and 18.
def twoRows := flags 27 (2^8 + 2^17)
def tradeoff := flags 27 (2^2 + 2^8 + 2^17)

set_option maxRecDepth 8192 in
theorem separate :
    storage twoRows = 8404992 ∧ worst payload twoRows 2 = 82820 ∧
    worst effort twoRows 2 = 3580 ∧
    storage tradeoff = 8405248 ∧ worst payload tradeoff 2 = 70724 ∧
    worst effort tradeoff 2 = 3202 := by decide +kernel

set_option maxRecDepth 8192 in
set_option maxHeartbeats 1500000 in
theorem either_alone :
    meets payload 27 8404992 2 71680 ∧ meets effort 27 8404992 2 4097 := by
  rw [exact_test payload (by decide) (by decide), exact_test effort (by decide) (by decide)]
  decide +kernel

set_option maxRecDepth 8192 in
set_option maxHeartbeats 1500000 in
theorem both_edge :
    testBoth 27 8405247 2 71680 4096 = false ∧
    testBoth 27 8405248 2 71680 4096 = true := by decide +kernel

theorem both_threshold (cap : Nat) :
    joint 27 cap 2 71680 4096 ↔ 8405248 ≤ cap := by
  obtain ⟨no,yes⟩ := both_edge
  have high : joint 27 8405248 2 71680 4096 :=
    (joint_exact (by decide) (by decide)).mpr yes
  constructor
  · intro hc
    by_cases fit : 8405248 ≤ cap
    · exact fit
    have low := increase_cap (show cap ≤ 8405247 by omega) hc
    rw [joint_exact (by decide) (by decide), no] at low
    contradiction
  · intro enough
    exact increase_cap enough high

/- Values. Leaf inputs here are the already hashed packet labels.
   The equality is for any ordered binary operation and for every
   choice of labels at the selected packets. No invertibility,
   injectivity or other property of the operation is used. -/
section Values
variable {A : Type}

def sameOutside (f g : Path → A) : Tree → Path → Prop
  | leaf b, z => b = false → f z = g z
  | fork l r, z => sameOutside f g l (false::z) ∧ sameOutside f g r (true::z)

def completeValue (pair : A → A → A) (f : Path → A) : Tree → Path → A
  | leaf _, z => f z
  | fork l r, z => pair (completeValue pair f l (false::z))
                         (completeValue pair f r (true::z))

def evaluate (pair : A → A → A) (f c : Path → A) : Trace → A
  | .word z => f z
  | .cache z => c z
  | .merge l r => pair (evaluate pair f c l) (evaluate pair f c r)

def need (pair : A → A → A) (f c : Path → A) (b : Bool) (t : Tree)
    (z : Path) (recurse : Prop) : Prop :=
  if b && total t == 0 then c z = completeValue pair f t z else recurse

-- A condition only on the cached terminals actually read. In
-- particular a digest above a marked packet need not be current.
def agrees (pair : A → A → A) (f c : Path → A) : Tree → Plan → Path → Prop
  | leaf _, _, _ => True
  | fork _ _, [], _ => False
  | fork l r, b :: p, z =>
    need pair f c b l (false::z) (agrees pair f c l p (false::z)) ∧
    need pair f c b r (true::z) (agrees pair f c r p (true::z))

theorem unselected (pair : A → A → A) {f g : Path → A} {t : Tree} {z : Path}
    (empty : total t = 0) (eq : sameOutside f g t z) :
    completeValue pair f t z = completeValue pair g t z := by
  induction t generalizing z with
  | leaf b =>
    have h : b = false := by cases b <;> simp_all [total, bit]
    exact eq h
  | fork l r il ir =>
    rw [total] at empty
    rw [sameOutside] at eq
    rw [completeValue, completeValue, il (by omega) eq.1, ir (by omega) eq.2]

theorem use_child (pair : A → A → A) {f g c : Path → A} {p : Plan}
    {b : Bool} {t : Tree} {z : Path} (eq : sameOutside f g t z)
    (rec : agrees pair f c t p z →
      evaluate pair g c (walk t p z) = completeValue pair g t z)
    (ok : need pair f c b t z (agrees pair f c t p z)) :
    evaluate pair g c (takeChild b t z (walk t p z)) = completeValue pair g t z := by
  unfold takeChild
  unfold need at ok
  split
  next h =>
    rw [if_pos h] at ok
    have empty : total t = 0 := by simpa [Bool.and_eq_true] using (Bool.and_eq_true _ _ |>.mp h).2
    rw [evaluate, ok, unselected pair empty eq]
  next h =>
    rw [if_neg h] at ok
    exact rec ok

theorem reconstruct (pair : A → A → A) {f g c : Path → A} {p : Plan}
    {t : Tree} {z : Path} (eq : sameOutside f g t z)
    (ok : agrees pair f c t p z) :
    evaluate pair g c (walk t p z) = completeValue pair g t z := by
  induction p generalizing t z with
  | nil =>
    cases t with
    | leaf => rfl
    | fork => simp [agrees] at ok
  | cons b p ih =>
    cases t with
    | leaf => rfl
    | fork l r =>
      rw [sameOutside] at eq
      rw [agrees] at ok
      rw [walk, evaluate, use_child pair eq.1 (ih eq.1) ok.1,
        use_child pair eq.2 (ih eq.2) ok.2, completeValue]

end Values

/- One changing packet. Keep the sibling results from the
   first fold while they are computed. A second value for the
   selected word can then be evaluated without any file access. -/
section Again

variable {A : Type}

def marked : Tree → List Bool → Prop
  | leaf b, [] => b = true
  | fork l _, false :: s => marked l s
  | fork _ r, true :: s => marked r s
  | _, _ => False

theorem marked_positive {t : Tree} {s : List Bool} (h : marked t s) : 0 < total t := by
  induction t generalizing s with
  | leaf b => cases s <;> simp_all [marked, total, bit]
  | fork l r il ir =>
    match s with
    | [] => simp [marked] at h
    | false :: s => have := il h; rw [total]; omega
    | true :: s => have := ir h; rw [total]; omega

-- Recompute from all packets, changing just the node reached along s.
def edited (pair : A → A → A) (f : Path → A) (a : A) :
    Tree → Path → List Bool → A
  | leaf _, _, [] => a
  | fork l r, z, false :: s =>
    pair (edited pair f a l (false::z) s) (completeValue pair f r (true::z))
  | fork l r, z, true :: s =>
    pair (completeValue pair f l (false::z)) (edited pair f a r (true::z) s)
  | t, z, _ => completeValue pair f t z

inductive Trail (A : Type) where
  | here
  | left : Trail A → A → Trail A
  | right : A → Trail A → Trail A

def again (pair : A → A → A) (a : A) : Trail A → A
  | .here => a
  | .left x b => pair (again pair a x) b
  | .right b x => pair b (again pair a x)

-- Count the leaf hash for the new label as well.
def extraWork : Trail A → Nat
  | .here => 1
  | .left x _ => extraWork x + 1
  | .right _ x => extraWork x + 1

structure Rerun (A : Type) where
  initial : A
  trail : Trail A
  calls : Nat

def record (pair : A → A → A) (f c : Path → A) : Trace → List Bool → Rerun A
  | .merge l r, false :: s =>
    let left := record pair f c l s
    let v := evaluate pair f c r
    ⟨pair left.initial v, .left left.trail v, left.calls + work r + 1⟩
  | .merge l r, true :: s =>
    let right := record pair f c r s
    let v := evaluate pair f c l
    ⟨pair v right.initial, .right v right.trail, work l + right.calls + 1⟩
  | tr, _ => ⟨evaluate pair f c tr, .here, work tr⟩

theorem same_self (f : Path → A) (t : Tree) (z : Path) : sameOutside f f t z := by
  induction t generalizing z <;> simp_all [sameOutside]

theorem side_value (pair : A → A → A) {f c : Path → A} {p : Plan}
    {b : Bool} {t : Tree} {z : Path}
    (ok : need pair f c b t z (agrees pair f c t p z)) :
    evaluate pair f c (takeChild b t z (walk t p z)) = completeValue pair f t z :=
  use_child pair (same_self _ _ _) (reconstruct pair (same_self _ _ _)) ok

theorem on_path {t : Tree} {s : List Bool} (h : marked t s) (b : Bool) :
    (b && total t == 0) = false := by
  have ne := Nat.ne_of_gt (marked_positive h)
  simp [ne]

theorem reuse (pair : A → A → A) {f c : Path → A} {z : Path}
    {p : Plan} {t : Tree} {s : List Bool} (a : A)
    (ht : full t p.length) (sel : marked t s) (ok : agrees pair f c t p z) :
    let tr := walk t p z
    let result := record pair f c tr s
    result.initial = completeValue pair f t z ∧ result.calls = work tr ∧
    again pair a result.trail = edited pair f a t z s ∧
    extraWork result.trail = p.length + 1 := by
  induction p generalizing t s z with
  | nil =>
    cases t with
    | leaf b =>
      cases s with
      | nil => exact ⟨rfl,rfl,rfl,rfl⟩
      | cons => simp [marked] at sel
    | fork => simp [full] at ht
  | cons b p ih =>
    match t, s with
    | leaf _, _ => simp [full] at ht
    | fork _ _, [] => simp [marked] at sel
    | fork l r, false :: s =>
      rw [List.length_cons, full] at ht
      rw [agrees] at ok
      have hit : marked l s := sel
      have skip := on_path hit b
      have okL := ok.1
      simp only [need, skip, Bool.false_eq_true, ↓reduceIte] at okL
      have left := ih ht.1 hit okL
      have side := side_value pair ok.2
      have go : ∀ u, takeChild b l (false::z) u = u := by simp [takeChild, skip]
      simp only [walk, go, record, work, again, extraWork, completeValue, edited, side,
        List.length_cons, left.1, left.2.1, left.2.2.1, left.2.2.2, and_self]
    | fork l r, true :: s =>
      rw [List.length_cons, full] at ht
      rw [agrees] at ok
      have hit : marked r s := sel
      have skip := on_path hit b
      have okR := ok.2
      simp only [need, skip, Bool.false_eq_true, ↓reduceIte] at okR
      have right := ih ht.2 hit okR
      have side := side_value pair ok.1
      have go : ∀ u, takeChild b r (true::z) u = u := by simp [takeChild, skip]
      simp only [walk, go, record, work, again, extraWork, completeValue, edited, side,
        List.length_cons, right.1, right.2.1, right.2.2.1, right.2.2.2, and_self]
end Again

-- Reserve d+1 calls from the shared allowance for the second value.
-- The same cache boundary holds at depth 27 with both evaluations.
set_option maxRecDepth 8192 in
set_option maxHeartbeats 1500000 in
theorem two_fold_edge :
    testBoth 27 8405248 2 71680 (4096-28) = true := by decide +kernel

theorem both_values (cap : Nat) :
    joint 27 cap 2 71680 (4096-28) ↔ 8405248 ≤ cap := by
  constructor
  · rintro ⟨p,len,fit,ok⟩
    apply (both_threshold cap).mp
    refine ⟨p,len,fit,?_⟩
    intro t ht pos lim
    obtain ⟨a,b⟩ := ok t ht pos lim
    exact ⟨a, by omega⟩
  · intro le
    apply increase_cap le
    exact (joint_exact (by decide) (by decide)).mpr two_fold_edge

end WholeLevels
