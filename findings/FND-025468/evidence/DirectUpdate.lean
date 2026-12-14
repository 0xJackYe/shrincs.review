import Init

/-! Direct page transfers for one compressed counter file.
See DirectUpdate.rank for the guarded rank transition, RunShift.resume
for the byte shift, PageLimit.lower for the lower bound and
DirectUpdate.original for the fallback costs. Increasing maps, page
atomicity and the current valid input are assumptions of the model.
No code-level refinement claim is made. -/

/-! A value shift interrupted at an unknown position has one extra
copy of a symbol. Run indices start at zero. The final zero is virtual. -/

namespace RunShift

abbrev Word := Nat → Nat

def duplicate (x : Word) (t i : Nat) :=
  if i ≤ t then x i else x (i-1)

def remove (x : Word) (t i : Nat) :=
  if i < t then x i else x (i+1)

def number (x : Word) : Word
  | 0 => 0
  | i+1 => number x i + if x i = x (i+1) then 0 else 1

def total (x : Word) : Nat → Nat
  | 0 => 0
  | k+1 => total x k + x k

def check (x : Word) (n : Nat) := total (number x) n % n

theorem number_bound (x : Word) (i : Nat) : number x i ≤ i := by
  induction i with
  | zero => simp [number]
  | succ i ih => rw [number]; split <;> omega

theorem ordered (x : Word) {i k : Nat} (le : i ≤ k) :
    number x i ≤ number x k := by
  induction k with
  | zero => have a : i = 0 := by omega
            simp [a]
  | succ k ih =>
    by_cases eq : i = k+1
    · simp [eq]
    · have := ih (by omega)
      rw [number]
      omega

theorem same_symbol (x : Word) {i k : Nat} (le : i ≤ k)
    (eq : number x i = number x k) : x i = x k := by
  induction k with
  | zero => have a : i = 0 := by omega
            simp [a]
  | succ k ih =>
    by_cases e : i = k+1
    · simp [e]
    · have l : i ≤ k := by omega
      have := ordered x l
      rw [number] at eq
      split at eq
      · rename_i h
        exact (ih l (by omega)).trans h
      · omega

theorem duplicate_number (x : Word) (t : Nat) :
    number (duplicate x t) = duplicate (number x) t := by
  funext i
  induction i with
  | zero => simp [duplicate,number]
  | succ i ih =>
    rw [number,ih]
    by_cases h : i < t
    · simp [duplicate,Nat.le_of_lt h,show i+1 ≤ t by omega,number]
    by_cases e : i = t
    · subst i
      simp [duplicate, Nat.not_succ_le_self]
    have g : ¬ i ≤ t := by omega
    have m : ¬ i+1 ≤ t := by omega
    simp only [duplicate,if_neg g,if_neg m,Nat.add_sub_cancel]
    cases i with
    | zero => omega
    | succ _ => simp [number]

theorem duplicate_sum (x : Word) {t n : Nat} (h : t < n) :
    total (duplicate x t) (n+1) = total x n + x t := by
  induction n with
  | zero => omega
  | succ n ih =>
    have e : duplicate x t (n+1) = x n := by
      simp [duplicate,show ¬ n+1 ≤ t by omega]
    rw [total,e]
    conv => rhs; lhs; rw [total]
    by_cases a : t < n
    · rw [ih a]
      omega
    · have : t = n := by omega
      subst t
      have left : ∀ i, i ≤ n+1 → total (duplicate x n) i = total x i := by
        intro i
        induction i with
        | zero => simp [total]
        | succ i step =>
          intro h
          simp [total,step (by omega),duplicate,show i ≤ n by omega]
      rw [left _ (by omega),total]

theorem syndrome {a r n : Nat} (lt : r < n) :
    (a + r + n - a%n) % n = r := by
  have eq : a + r + n - a%n = r + n * (a/n+1) := by
    rw [Nat.mul_add,Nat.mul_one]
    have := Nat.mod_add_div a n
    omega
  rw [eq,Nat.add_mul_mod_self_left,Nat.mod_eq_of_lt lt]

theorem read_number (x : Word) {t n : Nat} (h : t < n) :
    (total (number (duplicate x t)) (n+1) + n - check x n) % n = number x t := by
  rw [duplicate_number,duplicate_sum _ h,check]
  exact syndrome (Nat.lt_of_le_of_lt (number_bound x t) h)

/-- Pick one position having the indicated run number. -/
def seek (x : Word) (r : Nat) : Nat → Nat
  | 0 => 0
  | n+1 => if number x (n+1) = r then n+1 else seek x r n

theorem found (x : Word) {j n : Nat} (h : j ≤ n) :
    number x (seek x (number x j) n) = number x j := by
  induction n with
  | zero => have : j = 0 := by omega
            simp [this,seek]
  | succ n ih =>
    rw [seek]
    split
    · assumption
    · rename_i ne
      apply ih
      have : n+1 ≠ j := fun e => ne (by rw [e])
      omega

theorem slide (x : Word) {a b : Nat} (h : a ≤ b)
    (eq : number x a = number x b) :
    remove x a = remove x b := by
  funext i
  by_cases e : i < a
  · simp [remove,e,show i < b by omega]
  by_cases f : i < b
  · have lo := ordered x (show a ≤ i by omega)
    have mid := ordered x (show i ≤ i+1 by omega)
    have hi := ordered x (show i+1 ≤ b by omega)
    simp only [remove,if_neg e,if_pos f]
    exact (same_symbol x (by omega) (by omega)).symm
  · simp [remove,e,f]

theorem equal_remove (x : Word) {a b : Nat} (eq : number x a = number x b) :
    remove x a = remove x b := by
  rcases Nat.le_total a b with h|h
  · exact slide x h eq
  · exact (slide x h eq.symm).symm

theorem remove_copy (x : Word) (t : Nat) : remove (duplicate x t) t = x := by
  funext i
  by_cases e : i < t
  · simp [remove,e,duplicate,show i ≤ t by omega]
  · simp [remove,e,duplicate,show ¬ i+1 ≤ t by omega]

def dedup (z : Word) (n c : Nat) : Word :=
  remove z (seek z ((total (number z) (n+1) + n - c) % n) n)

theorem undo (x : Word) {t n : Nat} (h : t < n) :
    dedup (duplicate x t) n (check x n) = x := by
  rw [dedup,read_number x h]
  have val : number (duplicate x t) t = number x t := by
    rw [duplicate_number,duplicate,if_pos (Nat.le_refl _)]
  have a := found (duplicate x t) (Nat.le_of_lt h)
  rw [val] at a
  rw [equal_remove _ (a.trans val.symm),remove_copy]

end RunShift

namespace RunShift

def insert (x : Word) (t i : Nat) :=
  if i < t then x i else if i = t then 0 else x (i-1)

def image (x : Word) (t b i : Nat) :=
  if i < b then x i else insert x t i

theorem partial_copy (x : Word) {b t : Nat} (h : t < b) :
    image x t b = duplicate x (b-1) := by
  funext i
  by_cases e : i < b
  · simp [image,duplicate,e,show i ≤ b-1 by omega]
  · simp [image,duplicate,e,insert,show ¬i ≤ b-1 by omega,
          show ¬i < t by omega,show i ≠ t by omega]

theorem complete (x : Word) {b t : Nat} (h : b ≤ t) :
    image x t b = insert x t := by
  funext i
  by_cases e : i < b
  · simp [image,e,insert,show i < t by omega]
  · simp [image,e]

theorem inserted_copy (x : Word) {t : Nat} (h : x t = 0) :
    insert x t = duplicate x t := by
  funext i
  by_cases e : i < t
  · simp [insert,e,duplicate,Nat.le_of_lt e]
  by_cases f : i=t
  · subst i
    simp [insert,h,duplicate]
  · simp [insert,e,f,duplicate,show ¬i ≤ t by omega]

def read (z : Word) (k t c : Nat) (nz : Bool) : Word :=
  if nz = true ∧ z t = 0 then z else insert (dedup z (k+1) c) t

/-- Caller supplies the old checksum and one bit about the old byte.
The cut b is absent from the decoder. -/
theorem recover (x : Word) {k t b : Nat} (position : t ≤ k) (cut : b ≤ k+1) :
    read (image x t b) k t (check x (k+1)) (decide (x t ≠ 0)) = insert x t := by
  by_cases e : t < b
  · have u : image x t b t = x t := by simp [image,e]
    rw [read,if_neg (by simp [u])]
    rw [partial_copy x e,undo x (show b-1 < k+1 by omega)]
  · rw [complete x (by omega)]
    by_cases h : x t = 0
    · rw [read,if_neg (by simp [h]),inserted_copy x h,undo x (show t < k+1 by omega)]
      rw [inserted_copy x h]
    · rw [read,if_pos (by simp [h,insert])]

theorem zero_fill (x : Word) {k t : Nat} (position : t ≤ k)
    (pad : ∀ i, k ≤ i → x i = 0) {i} (atEnd : k+1 ≤ i) :
    insert x t i = 0 := by
  rw [insert,if_neg (by omega),if_neg (by omega)]
  apply pad
  omega

theorem image_tail (x : Word) {k t b : Nat} (position : t ≤ k) (cut : b ≤ k+1)
    (pad : ∀ i, k ≤ i → x i = 0) {i} (atEnd : k+1 ≤ i) :
    image x t b i = 0 := by
  rw [image,if_neg (by omega)]
  exact zero_fill x position pad atEnd

def packed (k t : Nat) (x : Word) :=
  t * 65536 + (if x t = 0 then 0 else 32768) + check x (k+1)

theorem fits {k t : Nat} (small : k < 19268) (position : t ≤ k) (x : Word) :
    packed k t x < 2^31 ∧ packed k t x / 65536 = t ∧
    decide (32768 ≤ packed k t x % 65536) = decide (x t ≠ 0) ∧
    packed k t x % 32768 = check x (k+1) := by
  have l : check x (k+1) < k+1 := Nat.mod_lt _ (by omega)
  unfold packed
  by_cases eq : x t = 0 <;> simp [eq] <;> omega

end RunShift

namespace RunShift

def same (x y : Word) (w j : Nat) :=
  ∀ i, i < (j+1)*w → j*w ≤ i → x i = y i

instance (x y : Word) (w j : Nat) : Decidable (same x y w j) := by
  unfold same
  infer_instance

/-- The order is recomputed from the current and target words.
The numbers are indices in the value region. -/
def jobs (x y : Word) (w : Nat) : Nat → List Nat
  | 0 => []
  | j+1 => if same x y w j then jobs x y w j else j :: jobs x y w j

def put (x y : Word) (w j i : Nat) :=
  if j*w ≤ i ∧ i < (j+1)*w then y i else x i

def applyAll (y : Word) (w : Nat) (x : Word) : List Nat → Word
  | [] => x
  | j::tail => applyAll y w (put x y w j) tail

theorem short (x y w m) : (jobs x y w m).length ≤ m := by
  induction m with
  | zero => simp [jobs]
  | succ m ih => rw [jobs]; split <;> first | omega | simp only [List.length_cons];omega

theorem same_before (x : Word) (t w b m) (le : m*w ≤ b) :
    jobs (image x t b) (insert x t) w m = jobs x (insert x t) w m := by
  induction m with
  | zero => rfl
  | succ m ih =>
    have u : m*w ≤ (m+1)*w := Nat.mul_le_mul_right w (Nat.le_succ m)
    have e : same (image x t b) (insert x t) w m ↔ same x (insert x t) w m := by
      constructor
      · intro s i h l
        have := s i h l
        rwa [image,if_pos (show i < b by omega)] at this
      · intro s i h l
        rw [image,if_pos (show i < b by omega)]
        exact s _ h l
    simp only [jobs,e,ih (by omega)]

theorem remaining (x : Word) (t w j m) (le : j ≤ m) :
    jobs (image x t (j*w)) (insert x t) w m = jobs x (insert x t) w j := by
  induction m with
  | zero => have : j = 0 := by omega
            simp [this,jobs]
  | succ m ih =>
    by_cases eq : j = m+1
    · subst j
      exact same_before _ _ _ _ _ (Nat.le_refl _)
    have l : j ≤ m := by omega
    have u := Nat.mul_le_mul_right w l
    have s : same (image x t (j*w)) (insert x t) w m := by
      intro i _ a
      rw [image,if_neg (by omega)]
    rw [jobs,if_pos s,ih l]

theorem skip (x : Word) {t w j} (s : same x (insert x t) w j) :
    image x t ((j+1)*w) = image x t (j*w) := by
  funext i
  have lim : j*w ≤ (j+1)*w := Nat.mul_le_mul_right w (Nat.le_succ j)
  by_cases hi : i < (j+1)*w
  · by_cases lo : i < j*w
    · simp [image,hi,lo]
    · rw [image,if_pos hi,image,if_neg lo]
      exact s i hi (by omega)
  · simp [image,hi,show ¬i < j*w by omega]

theorem write (x : Word) (t w j) :
    put (image x t ((j+1)*w)) (insert x t) w j = image x t (j*w) := by
  funext i
  have lim : j*w ≤ (j+1)*w := Nat.mul_le_mul_right w (Nat.le_succ j)
  by_cases lo : i < j*w
  · simp [put,image,lo,show i < (j+1)*w by omega,show ¬j*w ≤ i by omega]
  by_cases hi : i < (j+1)*w
  · simp [put,image,lo,hi,show j*w ≤ i by omega]
  · simp [put,image,hi,lo]

theorem finish (x : Word) (t w m) :
    applyAll (insert x t) w (image x t (m*w)) (jobs x (insert x t) w m) =
      insert x t := by
  induction m with
  | zero => simp only [jobs,applyAll,Nat.zero_mul]; exact complete x (Nat.zero_le t)
  | succ m ih =>
    rw [jobs]
    split
    · rename_i h
      rw [skip x h,ih]
    · rw [applyAll,write,ih]

theorem after (x : Word) (t w m n) :
    ∃ j, j ≤ m ∧
      applyAll (insert x t) w (image x t (m*w))
        ((jobs x (insert x t) w m).take n) = image x t (j*w) ∧
      (jobs x (insert x t) w m).drop n = jobs x (insert x t) w j := by
  induction m generalizing n with
  | zero => exact ⟨0,Nat.le_refl _,by simp [jobs,applyAll]⟩
  | succ m ih =>
    cases n with
    | zero => exact ⟨m+1,Nat.le_refl _,by simp [applyAll]⟩
    | succ n =>
      rw [jobs]
      split
      · rename_i e
        obtain ⟨j,l,h⟩ := ih (n+1)
        rw [skip x e]
        exact ⟨j,by omega,h⟩
      · obtain ⟨j,l,h⟩ := ih n
        rw [List.take_succ_cons,List.drop_succ_cons,applyAll,write]
        exact ⟨j,by omega,h⟩

theorem unbounded (x : Word) {k t : Nat} (position : t ≤ k)
    (pad : ∀ i, k ≤ i → x i = 0) (b : Nat) :
    read (image x t b) k t (check x (k+1)) (decide (x t ≠ 0)) = insert x t := by
  by_cases u : b ≤ k+1
  · exact recover x position u
  have eq : image x t b = image x t (k+1) := by
    funext i
    by_cases h : i < k+1
    · simp [image,h,show i < b by omega]
    · have a : x i = 0 := pad _ (by omega)
      have f := zero_fill x position pad (show k+1 ≤ i by omega)
      simp [image,a,f]
  rw [eq]
  exact recover x position (Nat.le_refl _)


def unpack (z : Word) (k record : Nat) :=
  read z k (record / 65536) (record % 32768) (decide (32768 ≤ record%65536))

/-- The same 31-bit record works without modification after any prefix
of outstanding writes, including a second stop during a restart. -/
theorem resume (x : Word) {k t : Nat} (small : k < 19268) (position : t ≤ k)
    (pad : ∀ i, k ≤ i → x i = 0) {w n m : Nat} (le : n ≤ m) (stops : Nat) :
    let y := insert x t
    let tasks := jobs x y w n
    let z := applyAll y w (image x t (n*w)) (tasks.take stops)
    let result := unpack z k (packed k t x)
    packed k t x < 2^31 ∧ result = y ∧ jobs z result w m = tasks.drop stops ∧
      applyAll result w z (jobs z result w m) = result := by
  intro y tasks z result
  obtain ⟨j,l,e,d⟩ := after x t w n stops
  have eq : z = image x t (j*w) := e
  obtain ⟨a,b,c,f⟩ := fits small position x
  have r : result = insert x t := by
    unfold result unpack
    rw [eq,b,c,f]
    exact unbounded x position pad _
  rw [r,eq,remaining x t w j m (by omega),finish]
  exact ⟨a,rfl,d.symm,rfl⟩

end RunShift

/-! A guarded change directly between two increasing rank embeddings.
Indices count base-B digits from the low end. A cut at i leaves i old
digits. The rank part of page zero contains the high quotient. -/

namespace OnePass

abbrev Word := Nat
abbrev Map := Nat → Nat

structure Pair where
  n : Nat
  old : Map
  new : Map
  base : Nat
  pos : 0 < base
  left : ∀ {a b}, a < b → b < n → old a < old b
  right : ∀ {a b}, a < b → b < n → new a < new b

def Strict (f : Map) (n : Nat) := ∀ {a b}, a < b → b < n → f a < f b

theorem distance {f n} (inc : Strict f n) {i j : Nat} (ij : i ≤ j) (hj : j < n) :
    f i + j ≤ f j + i := by
  induction j with
  | zero => have : i = 0 := by omega
            simp [this]
  | succ j ih =>
    by_cases e : i = j+1
    · simp [e]
    have := ih (by omega) (by omega)
    have bound : f j < f (j+1) := inc (Nat.lt_succ_self j) hj
    omega

/-- Count the entries strictly below z. -/
def first (f : Map) (z : Nat) : Nat → Nat
  | 0 => 0
  | n+1 => if f n < z then n+1 else first f z n

theorem le_size (f z n) : first f z n ≤ n := by
  induction n with
  | zero => exact Nat.le_refl 0
  | succ n ih => rw [first]; split <;> omega

theorem first_at {f n} (inc : Strict f n) {i : Nat} (hi : i < n) (z : Nat) :
    first f z n ≤ i ↔ z ≤ f i := by
  induction n with
  | zero => omega
  | succ n ih =>
    rw [first]
    split
    · have := distance inc (show i ≤ n by omega) (show n < n+1 by omega)
      omega
    · by_cases e : i = n
      · subst i
        have := le_size f z n
        omega
      · exact ih (fun a b => inc a (by omega)) (by omega)

theorem first_exact {f n} (inc : Strict f n) {i} (hi : i < n) :
    first f (f i) n = i := by
  have h := (first_at inc hi (f i)).mpr (Nat.le_refl _)
  by_cases gap : first f (f i) n = i
  · exact gap
  have lt : first f (f i) n < i := by omega
  have l := (first_at inc (Nat.lt_trans lt hi) (f i)).mp (Nat.le_refl _)
  have := inc lt hi
  omega

def start (d z : Nat) := d*(z/d)
def join (x y d : Nat) := start d y + x%d

theorem split (d z) : start d z + z%d = z := Nat.div_add_mod z d

theorem high {d} (pos : 0 < d) (x y) : join x y d / d = y/d := by
  rw [join,start,Nat.mul_add_div pos,Nat.div_eq_of_lt (Nat.mod_lt _ pos),Nat.add_zero]

theorem low (x y d) : join x y d % d = x%d := by
  rw [join,start,Nat.mul_add_mod,Nat.mod_mod]

theorem limits {d} (pos : 0 < d) (y) : start d y ≤ y ∧ y < start d y + d := by
  have := split d y
  have := Nat.mod_lt y pos
  omega

def leftEdge (p : Pair) (d z : Nat) := first p.new (start d z) p.n
def rightEdge (p : Pair) (d z : Nat) := first p.new (start d z + d) p.n
def bottom (p : Pair) (d z : Nat) := p.old (leftEdge p d z)
def top (p : Pair) (d z : Nat) := p.old (rightEdge p d z - 1)

def Flat (p : Pair) (d z : Nat) : Prop :=
  rightEdge p d z = leftEdge p d z + d ∧ top p d z + 1 = bottom p d z + d

instance (p : Pair) (d z : Nat) : Decidable (Flat p d z) := by
  unfold Flat
  infer_instance

theorem row (p : Pair) {q d z : Nat} (ok : q < p.n) (pos : 0 < d)
    (same : z/d = p.new q/d) :
    leftEdge p d z ≤ q ∧ q < rightEdge p d z ∧ rightEdge p d z ≤ p.n := by
  have s : start d z = start d (p.new q) := by rw [start,start,same]
  have h := limits pos (p.new q)
  have a : Strict p.new p.n := p.right
  unfold leftEdge rightEdge
  rw [s]
  constructor
  · exact (first_at a ok _).mpr h.1
  constructor
  · exact Nat.lt_of_not_ge (fun f => (Nat.not_le_of_lt h.2) ((first_at a ok _).mp f))
  · exact le_size _ _ _

theorem covers (p : Pair) {q d z} (ok : q < p.n) (pos : 0 < d)
    (same : z/d = p.new q/d) : bottom p d z ≤ p.old q ∧ p.old q ≤ top p d z := by
  obtain ⟨a,b,c⟩ := row p ok pos same
  have l := distance (f:=p.old) (n:=p.n) p.left a ok
  have r := distance (f:=p.old) (n:=p.n) p.left
    (show q ≤ rightEdge p d z - 1 by omega) (by omega)
  unfold bottom top
  omega

/-- A full target row and an old span of the same length force a translation. -/
theorem translate (p : Pair) {q d z} (ok : q < p.n) (pos : 0 < d)
    (same : z/d = p.new q/d) (flat : Flat p d z) :
    p.new q + bottom p d z = p.old q + start d z := by
  let a := leftEdge p d z
  let b := rightEdge p d z
  obtain ⟨l,r,n⟩ := row p ok pos same
  change a ≤ q at l
  change q < b at r
  change b ≤ p.n at n
  have u : q ≤ b-1 := by omega
  have v : b-1 < p.n := by omega
  have w : a < p.n := by omega
  have e : Strict p.new p.n := p.right
  have f : Strict p.old p.n := p.left
  have nl : start d z ≤ p.new a := (first_at e w _).mp (Nat.le_refl _)
  have nu : p.new (b-1) < start d z+d := by
    apply Nat.lt_of_not_ge
    intro wrong
    have : b ≤ b-1 := (first_at e v _).mpr wrong
    omega
  have n1 := distance e l ok
  have n2 := distance e u v
  have o1 := distance f l ok
  have o2 := distance f u v
  change b = a+d ∧ p.old (b-1)+1 = p.old a + d at flat
  change p.new q + p.old a = p.old q + start d z
  omega

/-- Modular subtraction with natural numbers. -/
def minus (d a b : Nat) := (d + a%d - b%d)%d

theorem minus_add {d c : Nat} (pos : 0 < d) (small : c < d) (b) :
    minus d (b+c) b = c := by
  have r := Nat.mod_lt b pos
  have a : (b+c)%d = (b%d+c)%d := (Nat.mod_add_mod _ _ _).symm
  unfold minus
  rw [a]
  by_cases u : b%d+c < d
  · rw [Nat.mod_eq_of_lt u,show d + (b%d+c) - b%d = d+c by omega,
        Nat.add_mod_left,Nat.mod_eq_of_lt small]
  · let t := b%d+c-d
    have lt : t < d := by unfold t; omega
    rw [show b%d+c=d+t by unfold t; omega,Nat.add_mod_left,Nat.mod_eq_of_lt lt,
        show d+t-b%d=c by unfold t; omega,Nat.mod_eq_of_lt small]

theorem align {x y z d a b} (pos : 0 < d) (lowSame : z%d = x%d)
    (highSame : z/d = y/d) (shift : y+a = x+b) :
    start d z + minus d (z+b) a = y := by
  have lo : (z+b)%d = (a+y%d)%d := by
    rw [←Nat.mod_add_mod,lowSame,Nat.mod_add_mod,←shift,Nat.add_comm y a,Nat.add_mod_mod]
  have red : minus d (z+b) a = minus d (a+y%d) a := by
    simp only [minus,lo]
  rw [red,minus_add pos (Nat.mod_lt _ pos),start,highSame]
  exact Nat.div_add_mod _ _

def residue (p : Pair) (d z : Nat) :=
  bottom p d z + minus d z (bottom p d z)

theorem exact_residue (p : Pair) {q d z} (ok : q < p.n) (pos : 0 < d)
    (same : z/d = p.new q/d) (suf : z%d = p.old q%d)
    (span : top p d z < bottom p d z + d) :
    residue p d z = p.old q := by
  have a := covers p ok pos same
  let u := bottom p d z
  have lo : u ≤ p.old q := a.1
  have lt : p.old q-u < d := by unfold u; omega
  have reduced : minus d z u = minus d (p.old q) u := by simp only [minus,suf]
  have arg : u+(p.old q-u) = p.old q := Nat.add_sub_of_le lo
  have correct := minus_add pos lt u
  rw [arg] at correct
  change u + minus d z u = p.old q
  rw [reduced,correct,arg]

end OnePass

namespace OnePass

def scale (p : Pair) (i : Nat) := p.base^i
def word (p : Pair) (q i : Nat) := join (p.old q) (p.new q) (scale p i)
def digit (p : Pair) (i z : Nat) := z / scale p i % p.base

theorem positive (p i) : 0 < scale p i := Nat.pow_pos p.pos

theorem divided (p : Pair) {x y i j} (le : i ≤ j)
    (eq : x / scale p i = y / scale p i) : x / scale p j = y / scale p j := by
  have a : scale p j = scale p i * scale p (j-i) := by
    unfold scale
    rw [← Nat.pow_add,Nat.add_sub_of_le le]
  rw [a,←Nat.div_div_eq_div_mul,eq,Nat.div_div_eq_div_mul]

theorem above (p : Pair) (q) {i j} (le : i ≤ j) :
    word p q i / scale p j = p.new q / scale p j :=
  divided p le (high (positive p i) _ _)

theorem untouched (p : Pair) (q) {i j} (lt : j < i) :
    digit p j (word p q i) = digit p j (p.old q) := by
  have l : j+1 ≤ i := lt
  have s : scale p i = scale p (j+1)*scale p (i-(j+1)) := by
    unfold scale
    rw [←Nat.pow_add,Nat.add_sub_of_le l]
  have a := congrArg (· % scale p (j+1)) (low (p.old q) (p.new q) (scale p i))
  change word p q i % scale p i % scale p (j+1) =
    p.old q % scale p i % scale p (j+1) at a
  rw [s,Nat.mod_mul_right_mod,Nat.mod_mul_right_mod] at a
  have b : scale p (j+1) = scale p j*p.base := Nat.pow_succ _ _
  rw [b] at a
  unfold digit
  rw [←Nat.mod_mul_right_div_self,a,Nat.mod_mul_right_div_self]

theorem changed (p : Pair) (q) {i j} (le : i ≤ j) :
    digit p j (word p q i) = digit p j (p.new q) := by
  rw [digit,above p q le,digit]

theorem prefix_eq (p : Pair) (q) {i j} (le : i ≤ j) :
    start (scale p j) (word p q i) = start (scale p j) (p.new q) := by
  rw [start,above p q le,start]

theorem flat_eq (p : Pair) (q) {i j} (le : i ≤ j) :
    Flat p (scale p j) (word p q i) ↔ Flat p (scale p j) (p.new q) := by
  simp only [Flat,top,bottom,leftEdge,rightEdge,prefix_eq p q le]

theorem bottom_eq (p : Pair) (q) {i j} (le : i ≤ j) :
    bottom p (scale p j) (word p q i) = bottom p (scale p j) (p.new q) := by
  simp only [bottom,leftEdge,prefix_eq p q le]

theorem top_eq (p : Pair) (q) {i j} (le : i ≤ j) :
    top p (scale p j) (word p q i) = top p (scale p j) (p.new q) := by
  simp only [top,rightEdge,prefix_eq p q le]

theorem local_write (p : Pair) (q i) :
    word p q (i+1) / scale p (i+1) = word p q i / scale p (i+1) ∧
    ∀ j, j ≠ i → digit p j (word p q (i+1)) = digit p j (word p q i) := by
  constructor
  · rw [above p q (Nat.le_refl _),above p q (Nat.le_succ _)]
  intro j ne
  by_cases a : j < i
  · rw [untouched p q (Nat.lt_succ_of_lt a),untouched p q a]
  · rw [changed p q (show i+1 ≤ j by omega),changed p q (show i ≤ j by omega)]

theorem finish (p : Pair) (q) : word p q 0 = p.new q := by
  simp [word,join,start,scale,Nat.mod_one]

theorem small_word (p : Pair) (q i r) (le : i ≤ r) {h : Nat}
    (size : p.new q / scale p r < h) : word p q i / scale p r < h := by
  rwa [above p q le]

def possible (p : Pair) (i z : Nat) :=
  let d := scale p (i+1)
  let lo := bottom p d z / scale p i
  let hi := top p d z / scale p i
  lo + minus p.base (digit p i z) lo ≤ hi

instance (p : Pair) (i z : Nat) : Decidable (possible p i z) := by
  unfold possible
  infer_instance

theorem nearest {a x b : Nat} (pos : 0 < b) (le : a ≤ x) :
    a + minus b (x%b) a ≤ x := by
  let u := (x-a)%b
  have v : (a+u)%b=x%b := by
    unfold u
    rw [Nat.add_mod_mod,Nat.add_sub_of_le le]
  have h := minus_add pos (Nat.mod_lt (x-a) pos) a
  change minus b (a+u) a = u at h
  unfold minus at h ⊢
  rw [v] at h
  rw [Nat.mod_mod,h]
  have : u ≤ x-a := Nat.mod_le _ _
  omega

theorem still_old (p : Pair) {q} (ok : q < p.n) (i) :
    possible p i (word p q (i+1)) := by
  have r := covers p ok (positive p (i+1)) (above p q (Nat.le_refl _))
  unfold possible
  dsimp only
  rw [untouched p q (Nat.lt_succ_self i)]
  exact Nat.le_trans (nearest p.pos (Nat.div_le_div_right r.1))
    (Nat.div_le_div_right r.2)

theorem already_new (p : Pair) (q) {i j} (le : i ≤ j) :
    possible p j (word p q i) ↔ possible p j (p.new q) := by
  have h : i ≤ j+1 := by omega
  simp only [possible,bottom_eq p q h,top_eq p q h,changed p q le]

end OnePass

/-! The progress number h separates the two recovery rules. It is available
to the writer only. The reader reconstructs the applicable rule from z. -/

namespace OnePass

structure Answer where
  old : Nat
  new : Nat
  left : Nat
  deriving DecidableEq

/-- The checksum can depend on the inferred shift and the suffix length. -/
abbrev Measure := Nat → Nat → Nat → Nat → Nat

def measured (p : Pair) (f : Measure) (h z : Nat) :=
  f h (bottom p (scale p h) z) (start (scale p h) z) z

def byShift (p : Pair) (f : Measure) (tag z h : Nat) : Answer :=
  let j := tag ^^^ measured p f h z
  let d := scale p j
  let a := bottom p (scale p h) z
  let b := start (scale p h) z
  let y := start d z + minus d (z+b) a
  ⟨y+a-b,y,j⟩

def byResidue (p : Pair) (z i : Nat) : Answer :=
  let x := residue p (scale p i) z
  ⟨x,p.new (first p.old x p.n),i⟩

def read (p : Pair) (f : Measure) (tag z : Nat) : Nat → Answer
  | 0 => byShift p f tag z 0
  | m+1 =>
    if Flat p (scale p (m+1)) z then byShift p f tag z (m+1)
    else if possible p m z then byResidue p z (m+1)
    else read p f tag z m

structure Ready (p : Pair) (f : Measure) (q h tag r : Nat) : Prop where
  valid : q < p.n
  depth : h ≤ r
  interval : Flat p (scale p h) (p.new q)
  upper : ∀ j, h ≤ j → j < r →
    ¬ Flat p (scale p (j+1)) (p.new q) ∧ ¬ possible p j (p.new q) ∧
    top p (scale p (j+1)) (p.new q) < bottom p (scale p (j+1)) (p.new q) + scale p (j+1)
  lower : ∀ i, i ≤ h → tag ^^^ measured p f h (word p q i) = i

variable {p : Pair} {f : Measure} {q h tag r : Nat}

theorem use_shift (ok : Ready p f q h tag r) {i} (hi : i ≤ h) :
    byShift p f tag (word p q i) h = ⟨p.old q,p.new q,i⟩ := by
  let z := word p q i
  have a := (flat_eq p q hi).mpr ok.interval
  have b := translate p ok.valid (positive p h) (above p q hi) a
  have eq := align (positive p i) (low (p.old q) (p.new q) (scale p i))
    (above p q (Nat.le_refl i)) b
  have sub : p.new q + bottom p (scale p h) z - start (scale p h) z = p.old q := by
    rw [b,Nat.add_sub_cancel]
  unfold byShift
  simp only [ok.lower i hi]
  change start (scale p i) z + minus (scale p i)
    (z + start (scale p h) z) (bottom p (scale p h) z) = p.new q at eq
  change Answer.mk _ _ _ = _
  rw [eq,sub]

theorem use_residue (ok : Ready p f q h tag r) {m} (hm : h ≤ m) (hr : m < r) :
    byResidue p (word p q (m+1)) (m+1) = ⟨p.old q,p.new q,m+1⟩ := by
  have span := (ok.upper m hm hr).2.2
  have le := Nat.le_refl (m+1)
  have b : top p (scale p (m+1)) (word p q (m+1)) <
      bottom p (scale p (m+1)) (word p q (m+1)) + scale p (m+1) := by
    rw [top_eq p q le,bottom_eq p q le]
    exact span
  have u : word p q (m+1) % scale p (m+1) = p.old q % scale p (m+1) := low _ _ _
  have eq := exact_residue p ok.valid (positive p (m+1)) (above p q le) u b
  simp only [byResidue,eq,first_exact (f:=p.old) (n:=p.n) p.left ok.valid]

theorem search (ok : Ready p f q h tag r) {i m} (im : i ≤ m) (hm : h ≤ m)
    (mr : m ≤ r) : read p f tag (word p q i) m = ⟨p.old q,p.new q,i⟩ := by
  induction m with
  | zero =>
    have : h = 0 := by omega
    subst h
    rw [read]
    exact use_shift ok im
  | succ m ih =>
    rw [read]
    by_cases atH : h = m+1
    · subst h
      rw [if_pos ((flat_eq p q im).mpr ok.interval)]
      exact use_shift ok im
    have lo : h ≤ m := by omega
    have hi : m < r := by omega
    have topBad := (ok.upper m lo hi).1
    rw [if_neg (fun e => topBad ((flat_eq p q im).mp e))]
    by_cases last : i = m+1
    · subst i
      rw [if_pos (still_old p ok.valid m)]
      exact use_residue ok lo hi
    have le : i ≤ m := by omega
    have skip := (ok.upper m lo hi).2.1
    rw [if_neg (fun e => skip ((already_new p q le).mp e))]
    exact ih le lo (by omega)

/-- One fixed tag and the mixed file rank determine both ranks and which
page comes next. The reader receives no previous file or cut index. -/
theorem direct (ok : Ready p f q h tag r) {i} (hr : i ≤ r) :
    read p f tag (word p q i) r = ⟨p.old q,p.new q,i⟩ :=
  search ok hr ok.depth (Nat.le_refl _)

end OnePass

/-! The chosen bit of a digit need not be linear. A writer can test
the two endpoint bits explicitly. -/

namespace OnePass

abbrev Pick := Nat → Nat → Bool
abbrev Policy := Nat → Nat → Nat → Pick

def weight (i : Nat) (v : Bool) := if v then i ^^^ (i+1) else 0

def sum (p : Pair) (s : Pick) (z : Nat) : Nat → Nat
  | 0 => 0
  | n+1 => sum p s z n ^^^ weight n (s n (digit p n z))

def checksum (p : Pair) (s : Policy) : Measure :=
  fun h a b z => sum p (s h a b) z h

def basis (p : Pair) (s : Policy) (q h : Nat) :=
  s h (bottom p (scale p h) (p.new q)) (start (scale p h) (p.new q))

def token (p : Pair) (s : Policy) (q h : Nat) := sum p (basis p s q h) (p.old q) h ^^^ h

theorem xor_together (a b c d : Nat) :
    (a ^^^ b) ^^^ (c ^^^ d) = (a ^^^ c) ^^^ (b ^^^ d) := by ac_rfl

theorem flip_weight {x y : Bool} (different : x ≠ y) (i : Nat) :
    weight i x ^^^ weight i y = i ^^^ (i+1) := by
  cases x <;> cases y <;> simp_all [weight]

theorem low_sum (p : Pair) (s : Pick) (q i) {n} (l : n ≤ i) :
    sum p s (word p q i) n = sum p s (p.old q) n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [sum,sum,untouched p q (show n < i by omega),ih (by omega)]

theorem stages (p : Pair) (s : Pick) (q i) {n} (l : i ≤ n)
    (flips : ∀ j, j < n → s j (digit p j (p.old q)) ≠ s j (digit p j (p.new q))) :
    sum p s (p.old q) n ^^^ sum p s (word p q i) n = i ^^^ n := by
  induction n with
  | zero => have : i = 0 := by omega
            simp [this,sum]
  | succ n ih =>
    by_cases e : i = n+1
    · rw [e,low_sum p s q (n+1) (Nat.le_refl _),Nat.xor_self,Nat.xor_self]
    have u : i ≤ n := by omega
    rw [sum,sum,xor_together,changed p q u,
        ih u (fun j k => flips j (by omega)),flip_weight (flips n (Nat.lt_succ_self n))]
    rw [Nat.xor_assoc,←Nat.xor_assoc n,Nat.xor_self,Nat.zero_xor]

theorem decode_sum (p : Pair) (s : Policy) (q h : Nat)
    (flips : ∀ j, j < h → basis p s q h j (digit p j (p.old q)) ≠
        basis p s q h j (digit p j (p.new q))) {i} (le : i ≤ h) :
    token p s q h ^^^ measured p (checksum p s) h (word p q i) = i := by
  have eq : measured p (checksum p s) h (word p q i) =
      sum p (basis p s q h) (word p q i) h := by
    simp only [measured,checksum,basis,bottom_eq p q le,prefix_eq p q le]
  rw [eq,token,Nat.xor_assoc,Nat.xor_comm h,←Nat.xor_assoc,
      stages p _ q i le flips,Nat.xor_assoc,Nat.xor_self,Nat.xor_zero]

theorem signal_bound (p : Pair) (s : Pick) (z n : Nat) (l : n < 2^7) :
    sum p s z n < 2^7 := by
  induction n with
  | zero => rw [sum]; decide
  | succ n ih =>
    rw [sum]
    apply Nat.xor_lt_two_pow (ih (by omega))
    unfold weight
    split
    · exact Nat.xor_lt_two_pow (by omega) l
    · decide

theorem seven (p : Pair) (s : Policy) (q h : Nat) (l : h ≤ 90) :
    token p s q h < 128 :=
  Nat.xor_lt_two_pow (n:=7) (signal_bound p _ _ _ (by omega)) (by omega)

theorem all_digits (p : Pair) (s : Policy) (q h r : Nat) (depth : h ≤ r)
    (valid : q < p.n)
    (flat : Flat p (scale p h) (p.new q))
    (up : ∀ j, h ≤ j → j < r →
      ¬ Flat p (scale p (j+1)) (p.new q) ∧ ¬ possible p j (p.new q) ∧
      top p (scale p (j+1)) (p.new q) < bottom p (scale p (j+1)) (p.new q) + scale p (j+1))
    (flips : ∀ j, j < h → basis p s q h j (digit p j (p.old q)) ≠
        basis p s q h j (digit p j (p.new q))) (i) (le : i ≤ r) :
    read p (checksum p s) (token p s q h) (word p q i) r =
      ⟨p.old q,p.new q,i⟩ := by
  have ok : Ready p (checksum p s) q h (token p s q h) r :=
    ⟨valid,depth,flat,up,fun _ a => decode_sum p s q h flips a⟩
  exact direct ok le

end OnePass

namespace OnePass

/-- The guards are evaluated on the two complete ranks before any write. -/
structure Test (p : Pair) (s : Policy) (q h r : Nat) : Prop where
  valid : q < p.n
  depth : h ≤ r
  flat : Flat p (scale p h) (p.new q)
  up : ∀ j, h ≤ j → j < r →
      ¬ Flat p (scale p (j+1)) (p.new q) ∧ ¬ possible p j (p.new q) ∧
      top p (scale p (j+1)) (p.new q) < bottom p (scale p (j+1)) (p.new q) + scale p (j+1)
  flips : ∀ j, j < h → basis p s q h j (digit p j (p.old q)) ≠
        basis p s q h j (digit p j (p.new q))

def volume (p : Pair) (x y : Nat) : Nat → Nat
  | 0 => 0
  | i+1 => volume p x y i + if digit p i x = digit p i y then 0 else 1

theorem volume_max (p : Pair) (x y m) : volume p x y m ≤ m := by
  induction m with
  | zero => simp [volume]
  | succ m ih => rw [volume];split <;> omega

theorem triangle (p : Pair) (x u y m) :
    volume p x y m ≤ volume p x u m + volume p u y m := by
  induction m with
  | zero => simp [volume]
  | succ m ih =>
    rw [volume,volume,volume]
    split <;> split <;> split <;> omega

variable {p : Pair} {s : Policy} {q h r : Nat}

theorem every_digit (ok : Test p s q h r) {j} (lt : j < r) :
    digit p j (p.old q) ≠ digit p j (p.new q) := by
  intro e
  by_cases l : j < h
  · exact ok.flips j l (congrArg _ e)
  have a := still_old p ok.valid j
  have le := Nat.le_refl (j+1)
  have ld : j < j+1 := Nat.lt_succ_self _
  simp only [possible,top_eq p q le,bottom_eq p q le,untouched p q ld,e] at a
  exact (ok.up j (by omega) lt).2.1 a

theorem at_least (ok : Test p s q h r) {m} (le : r ≤ m) :
    r ≤ volume p (p.old q) (p.new q) m := by
  suffices hp : ∀ t, min t r ≤ volume p (p.old q) (p.new q) t by
    simpa [Nat.min_eq_right le] using hp m
  intro t
  induction t with
  | zero => simp
  | succ t ih =>
    rw [volume]
    by_cases a : t < r
    · rw [if_neg (every_digit ok a)]
      omega
    · omega

theorem two_pass (ok : Test p s q h r) {m} (le : r ≤ m) (u) :
    r ≤ volume p (p.old q) u m + volume p u (p.new q) m :=
  Nat.le_trans (at_least ok le) (triangle _ _ _ _ _)

theorem admitted (ok : Test p s q h r) (size : r ≤ 90) :
    token p s q h < 128 ∧
    (∀ i, i ≤ r → read p (checksum p s) (token p s q h) (word p q i) r =
      ⟨p.old q,p.new q,i⟩) ∧
    (∀ i, i < r → digit p i (word p q (i+1)) ≠ digit p i (word p q i) ∧
      word p q (i+1) / scale p r = word p q i / scale p r ∧
      ∀ j, j ≠ i → digit p j (word p q (i+1)) = digit p j (word p q i)) := by
  refine ⟨seven _ _ _ _ (Nat.le_trans ok.depth size),
    all_digits p s q h r ok.depth ok.valid ok.flat ok.up ok.flips,?_⟩
  intro i a
  have d := every_digit ok a
  rw [untouched p q (Nat.lt_succ_self i),changed p q (Nat.le_refl i),
    above p q (show i+1 ≤ r by omega),above p q (show i ≤ r by omega)]
  exact ⟨d,rfl,(local_write p q i).2⟩

end OnePass

namespace TransferCost

/-- a counts changes in the original two support sweeps, v the changed
value pages, r the width chosen by the direct pass. Page zero is separate. -/
def before (a v : Nat) := 2*(a+v)+1
def beforeControl (a v : Nat) := a+v+1
def startValues (v : Nat) := if v = 0 then 0 else 1
def direct (r v : Nat) := r+v+2+startValues v
def directControl (v : Nat) := 2+startValues v
def fallback (a v : Nat) := 2*a+v+1+startValues v
def fallbackControl (a v : Nat) := a+1+startValues v

theorem direct_saves {a v r : Nat} (pos : 0 < r) (bound : r ≤ a) :
    direct r v ≤ before a v ∧ directControl v ≤ beforeControl a v ∧
    direct r v ≤ (1+r+v)+2 ∧ directControl v ≤ 3 := by
  unfold direct before directControl beforeControl startValues
  split <;> omega

theorem fallback_saves (a v : Nat) :
    fallback a v ≤ before a v ∧ fallbackControl a v ≤ beforeControl a v := by
  unfold fallback before fallbackControl beforeControl startValues
  split <;> omega

theorem original_bound {a v R V : Nat} (ha : a ≤ 2*R) (hv : v ≤ V) :
    fallback a v ≤ 4*R+V+2 ∧ fallbackControl a v ≤ 2*R+2 := by
  unfold fallback fallbackControl startValues
  split <;> omega

theorem direct_bound {r v R V : Nat} (hr : r ≤ R) (hv : v ≤ V) :
    direct r v ≤ R+V+3 ∧ directControl v ≤ 3 := by
  unfold direct directControl startValues
  split <;> omega

theorem concrete :
    (direct 90 37, direct 45 18, direct 22 9, direct 11 4) = (130,66,34,18) ∧
    (fallback 180 37, fallback 90 18, fallback 44 9, fallback 22 4) = (399,200,99,50) := by
  decide

end TransferCost

/-! Cost in ordered logical replacements, independent of the contents
or representation of intermediate files. Page contents can be arbitrary
natural numbers, including the packed page word. -/

namespace PageLimit

abbrev File := Nat → Nat

def different (x y : File) : Nat → Nat
  | 0 => 0
  | m+1 => different x y m + if x m = y m then 0 else 1

def atomic (x y : File) : Prop := ∃ i, ∀ j, j ≠ i → x j = y j

inductive Path : File → File → Nat → Prop
 | stay (x : File) : Path x x 0
 | step {x y z n} : atomic x y → Path y z n → Path x z (n+1)

theorem zero (x y : File) {m} (e : ∀ i, i < m → x i = y i) :
    different x y m = 0 := by
  induction m with
  | zero => rfl
  | succ m ih =>
    rw [different,if_pos (e m (by omega)),ih (by intro i h; exact e i (by omega))]

theorem one {x y} (h : atomic x y) (m : Nat) : different x y m ≤ 1 := by
  obtain ⟨i,a⟩ := h
  induction m with
  | zero => simp [different]
  | succ m ih =>
    rw [different]
    by_cases s : i=m
    · subst m
      rw [zero x y (by intro j hj; exact a j (by omega))]
      split <;> omega
    · rw [if_pos (a _ (by omega))]
      omega

theorem triangle (x y z : File) (m : Nat) :
    different x z m ≤ different x y m + different y z m := by
  induction m with
  | zero => simp [different]
  | succ m ih =>
    rw [different,different,different]
    split <;> split <;> split <;> omega

theorem lower {x y n} (path : Path x y n) (m) : different x y m ≤ n := by
  induction path with
  | stay x => exact Nat.le_of_eq (zero x x (by simp))
  | @step x y z n a _ ih =>
    have := one a m
    have := triangle x y z m
    omega

theorem every (x y : File) {m} (h : ∀ i, i < m → x i ≠ y i) :
    different x y m = m := by
  induction m with
  | zero => rfl
  | succ m ih =>
    rw [different,if_neg (h _ (by omega)),ih (by intro i l; exact h i (by omega))]

theorem within_two {x y n r v} (path : Path x y n)
    (changed : ∀ i, i < 1+r+v → x i ≠ y i) :
    TransferCost.direct r v ≤ n+2 := by
  have h := lower path (1+r+v)
  rw [every x y changed] at h
  unfold TransferCost.direct TransferCost.startValues
  split <;> omega

/-- The original file uses 36 tag bits at full occupancy, 43 otherwise.
The new rank field only occurs below capacity. -/
theorem new_codes {j a t : Nat} (hj : j < 2^32) (ha : a < 128) (ht : t < 2^31) :
    7*2^32 ≤ 7*2^32+t ∧ 7*2^32+t < 8*2^32 ∧ 8*2^32 ≤ 2^36 ∧
    1816*2^32 ≤ (1816+a)*2^32+j ∧ (1816+a)*2^32+j < 2^43 ∧
    ((1816+a)*2^32+j)/2^32 = 1816+a ∧ ((1816+a)*2^32+j)%2^32 = j := by
  omega

theorem original_values {g i t w : Nat} (hw : w < 2^g) (ht : t < 2^15)
    (layouts : (g=13 ∧ i<37) ∨ (g=14 ∧ i<18) ∨
      (g=15 ∧ i<9) ∨ (g=16 ∧ i<4)) :
    4*2^32 + (i*2^15+t)*2^g+w < 7*2^32 := by
  rcases layouts with ⟨rfl,_⟩|⟨rfl,_⟩|⟨rfl,_⟩|⟨rfl,_⟩ <;> omega

theorem original_sweep {i j a : Nat} (hi : i < 180) (hj : j < 2^32) (ha : a < 10) :
    16*2^32 ≤ (16+10*i+a)*2^32+j ∧ (16+10*i+a)*2^32+j < 1816*2^32 := by
  omega

end PageLimit

/-! Consequences for a file with R full rank pages and V full value pages.
r is the number of low pages eligible for the direct pass. It is determined
by the two cardinalities and may be smaller than R. -/

namespace DirectUpdate

open OnePass TransferCost

def via (p : Pair) (q u R : Nat) :=
  volume p (p.old q) u R + volume p u (p.new q) R

/-- At the initial control change only the quotient above the physical rank
pages can change. Either r=R or all unused higher digits start at zero. -/
theorem initial_write (p : Pair) (q : Nat) {r R}
    (width : r=R ∨ (p.old q < scale p r ∧ p.new q < scale p r)) :
    word p q r % scale p R = p.old q % scale p R := by
  rcases width with e|⟨l,h⟩
  · subst r
    exact low _ _ _
  · simp [word,join,start,Nat.div_eq_of_lt h,Nat.mod_eq_of_lt l]

theorem rank (p : Pair) (s : Policy) {q h r R : Nat} (guard : Test p s q h r)
    (pos : 0 < r) (bound : r ≤ R) (size : R ≤ 90) (u v : Nat) :
    let a := via p q u R
    let tag := token p s q h
    tag < 128 ∧
    (∀ i, i ≤ r → read p (checksum p s) tag (word p q i) r =
      ⟨p.old q,p.new q,i⟩) ∧
    (∀ i, i < r → digit p i (word p q (i+1)) ≠ digit p i (word p q i) ∧
      word p q (i+1) / scale p R = word p q i / scale p R ∧
      ∀ j, j ≠ i → digit p j (word p q (i+1)) = digit p j (word p q i)) ∧
    TransferCost.direct r v ≤ before a v ∧ directControl v ≤ beforeControl a v ∧
    TransferCost.direct r v ≤ (1+r+v)+2 ∧ directControl v ≤ 3 := by
  intro a tag
  obtain ⟨b,d,c⟩ := admitted guard (Nat.le_trans bound size)
  refine ⟨b,d,?_,direct_saves pos (two_pass guard bound u)⟩
  intro i hi
  obtain ⟨changedPage,_,unchanged⟩ := c i hi
  rw [above p q (show i+1 ≤ R by omega),above p q (show i ≤ R by omega)]
  exact ⟨changedPage,rfl,unchanged⟩

theorem original (p : Pair) (q u R : Nat) {v V} (le : v ≤ V) :
    let a := via p q u R
    fallback a v ≤ before a v ∧ fallbackControl a v ≤ beforeControl a v ∧
    fallback a v ≤ 4*R+V+2 ∧ fallbackControl a v ≤ 2*R+2 := by
  intro a
  have l := volume_max p (p.old q) u R
  have r := volume_max p u (p.new q) R
  have b : a ≤ 2*R := by unfold a via; omega
  exact ⟨(fallback_saves a v).1,(fallback_saves a v).2,original_bound b le⟩

end DirectUpdate
