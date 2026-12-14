import Init

/-! Self-contained openings for a batch of 32-counter packets.
See BatchLower.any_competitor for the one-byte comparison,
BatchOpening.roots, labels, mixed and dense for the four encodings,
BatchIdentify.residue for count recovery, BatchTree for both
placement extrema and BatchCertificate.accept for the byte minimum. These are statements about arithmetic and
abstract field streams. There is no refinement claim for Python,
C, Merkle authentication or a particular signing implementation. -/

/-! Size and recovery for a bounded stream of packet openings.
The elementary Pascal identities are adapted from my earlier FND-024487.
All arithmetic uses natural numbers. -/
namespace BatchCount

def fact : Nat → Nat
  | 0 => 1
  | n+1 => (n+1)*fact n

def falling (u : Nat) : Nat → Nat
  | 0 => 1
  | n+1 => (u-n)*falling u n

theorem fact_pos (k : Nat) : 0 < fact k := by
  induction k with
  | zero => decide
  | succ k ih => exact Nat.mul_pos (Nat.succ_pos k) ih

def choose : Nat → Nat → Nat
  | _, 0 => 1
  | 0, _+1 => 0
  | n+1, k+1 => choose n k + choose n (k+1)

theorem outside {n k : Nat} (h : n < k) : choose n k = 0 := by
  induction n generalizing k with
  | zero =>
    cases k with
    | zero => omega
    | succ k => rfl
  | succ n ih =>
    cases k with
    | zero => omega
    | succ k =>
      rw [choose, ih (show n < k by omega), ih (show n < k+1 by omega)]

theorem positive {n k : Nat} (h : k ≤ n) : 0 < choose n k := by
  induction n generalizing k with
  | zero =>
    have : k = 0 := by omega
    subst k
    decide
  | succ n ih =>
    cases k with
    | zero => simp [choose]
    | succ k =>
      rw [choose]
      have := ih (show k ≤ n by omega)
      omega

theorem diagonal (n : Nat) : choose n n = 1 := by
  induction n with
  | zero => rfl
  | succ n ih => rw [choose, ih, outside (show n < n+1 by omega)]

theorem fall_step {n k : Nat} (h : k ≤ n) :
    falling (n+1) (k+1) = (n+1)*falling n k := by
  induction k with
  | zero => simp [falling]
  | succ k ih =>
    rw [falling, ih (by omega), falling.eq_2 n k, show n+1-(k+1) = n-k by omega]
    ac_rfl

theorem factorial (n k : Nat) :
    choose n k * fact k = falling n k := by
  induction n generalizing k with
  | zero =>
    cases k with
    | zero => simp [falling,choose,fact]
    | succ k => simp [falling,choose]
  | succ n ih =>
    cases k with
    | zero => simp [falling,choose,fact]
    | succ k =>
      by_cases le : k ≤ n
      · rw [choose, Nat.add_mul, ih (k+1), falling.eq_2 n k, fact,
            Nat.mul_left_comm (choose n k), ih k, ← Nat.add_mul,
            show k+1+(n-k) = n+1 by omega, fall_step le]
      · rw [outside (by omega : n+1 < k+1), Nat.zero_mul,falling,
            Nat.sub_eq_zero_of_le (by omega : n+1 ≤ k), Nat.zero_mul]

theorem adjacent (n k : Nat) :
    choose n (k+1) * (k+1) = (n-k) * choose n k := by
  apply Nat.eq_of_mul_eq_mul_right (fact_pos k)
  rw [Nat.mul_assoc, ← fact.eq_2 k, factorial, falling.eq_2 n k,
      Nat.mul_assoc, factorial]

theorem complement {n k : Nat} (h : k ≤ n) :
    choose n (n-k) = choose n k := by
  induction n generalizing k with
  | zero =>
    have : k = 0 := by omega
    subst k
    rfl
  | succ n ih =>
    cases k with
    | zero => rw [Nat.sub_zero,diagonal,choose]
    | succ k =>
      by_cases eq : k = n
      · subst k
        rw [Nat.sub_self, diagonal,choose]
      · have hk : k < n := by omega
        rw [show n+1-(k+1) = n-(k+1)+1 by omega, choose, choose, ih (k:=k+1) hk,
            show n-(k+1)+1 = n-k by omega, ih (k:=k) (Nat.le_of_lt hk), Nat.add_comm]

def sum (f : Nat → Nat) : Nat → Nat
  | 0 => 0
  | n+1 => sum f n + f n

theorem same {f g : Nat → Nat} {n : Nat} (h : ∀ i, i < n → f i = g i) :
    sum f n = sum g n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [sum.eq_2 f, sum.eq_2 g, h n (by omega), ih (by intro i hi; exact h i (by omega))]

theorem head (f : Nat → Nat) (n : Nat) :
    sum f (n+1) = f 0 + sum (fun i => f (i+1)) n := by
  induction n with
  | zero => simp [sum]
  | succ n ih =>
    rw [sum.eq_2 f (n+1), ih, sum.eq_2 (fun i => f (i+1)) n, Nat.add_assoc]

theorem add (f g : Nat → Nat) (n : Nat) :
    sum (fun i => f i + g i) n = sum f n + sum g n := by
  induction n with
  | zero => rfl
  | succ n ih => rw [sum, ih, sum.eq_2 f n,sum.eq_2 g n]; ac_rfl

theorem twice (f : Nat → Nat) (n : Nat) :
    sum (fun i => 2*f i) n = 2*sum f n := by
  induction n with
  | zero => simp [sum]
  | succ n ih => rw [sum, ih, sum.eq_2 f n, Nat.mul_add]


theorem pointwise {f g : Nat → Nat} {n : Nat} (h : ∀ i, i < n → f i ≤ g i) :
    sum f n ≤ sum g n := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ n ih =>
    rw [sum.eq_2 f,sum.eq_2 g]
    exact Nat.add_le_add (ih (by intro i hi; exact h i (by omega))) (h n (by omega))

theorem monotone (f : Nat → Nat) {n m : Nat} (le : n ≤ m) :
    sum f n ≤ sum f m := by
  induction m with
  | zero => simp [Nat.eq_zero_of_le_zero le]
  | succ m ih =>
    by_cases h : n = m+1
    · rw [h]
      exact Nat.le_refl _
    · exact Nat.le_trans (ih (by omega)) (by rw [sum.eq_2 f m]; omega)

theorem at_least (f : Nat → Nat) {i n : Nat} (h : i < n) :
    f i ≤ sum f n :=
  Nat.le_trans (show f i ≤ sum f (i+1) by rw [sum.eq_2]; omega) (monotone _ h)

theorem mul (a : Nat) (f : Nat → Nat) (n : Nat) :
    sum (fun i => f i*a) n = sum f n*a := by
  induction n with
  | zero => simp [sum]
  | succ n ih => rw [sum, ih, sum.eq_2 f n, Nat.add_mul]

theorem split (f : Nat → Nat) (i n : Nat) :
    sum f (i+n) = sum f i + sum (fun x => f (i+x)) n := by
  induction n with
  | zero => simp [sum]
  | succ n ih => rw [← Nat.add_assoc, sum.eq_2, ih,sum.eq_2 (fun x => _),Nat.add_assoc]

theorem flip (f : Nat → Nat) (n : Nat) :
    sum (fun i => f (n-1-i)) n = sum f n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [head, sum.eq_2 f n, Nat.add_comm (sum f n)]
    simp only [Nat.add_sub_cancel, Nat.sub_zero]
    congr 1
    rw [← ih]
    apply same
    intro i _
    rw [show n-(i+1) = n-1-i by omega]

def wt (n b i : Nat) := choose n i*b^i

theorem wt_pos {n b i : Nat} (hi : i ≤ n) (hb : 0 < b) : 0 < wt n b i :=
  Nat.mul_pos (positive hi) (Nat.pow_pos hb)

theorem step (n b i : Nat) :
    wt n b (i+1)*(i+1) = wt n b i*((n-i)*b) := by
  unfold wt
  rw [Nat.pow_succ, Nat.mul_right_comm, adjacent]
  ac_rfl

theorem total (n b : Nat) : sum (wt n b) (n+1) = (b+1)^n := by
  induction n with
  | zero => simp [sum,wt,choose]
  | succ n ih =>
    have a : sum (fun i => wt (n+1) b (i+1)) (n+1) =
        sum (fun i => wt n b i*b + wt n b (i+1)) (n+1) := by
      apply same
      intro i _
      unfold wt
      rw [choose.eq_3, Nat.add_mul, Nat.pow_succ, Nat.mul_assoc]
    have t := head (wt n b) (n+1)
    rw [sum.eq_2 (wt n b) (n+1), show wt n b (n+1) = 0 by
      simp [wt,outside (show n < n+1 by omega)], Nat.add_zero] at t
    rw [head (wt (n+1) b), a, add, mul,
        show wt (n+1) b 0 = wt n b 0 by simp [wt,choose],Nat.pow_succ,← ih,
        Nat.mul_add,Nat.mul_one]
    omega

end BatchCount

/-! The dense branch is cheap because the allowed counts already contain
at least half of the 257^n packets. Pair terms across the cutoff. -/
namespace BatchTail
open BatchCount
set_option maxRecDepth 4096

theorem square (a b : Nat) (h : b ≤ a) :
    (a-b)*(a+b)+b*b = a*a := by
  rw [Nat.mul_add,Nat.sub_mul,
      Nat.add_assoc (a*a-b*a), Nat.sub_mul a b b,
      Nat.sub_add_cancel (Nat.mul_le_mul_right b h),Nat.mul_comm a b]
  exact Nat.sub_add_cancel (Nat.mul_le_mul_right a h)

theorem pair (n i t : Nat) (small : i+t ≤ n) (cut : 256*n ≤ 257*i) :
    (n-(i+t))*256 * ((n-(i-t))*256) ≤ (i+t+1)*(i-t+1) := by
  have h : (n-i)*256 ≤ i := by omega
  have t1 : t*256 ≤ (n-i)*256 := by omega
  have eq₁ : (n-(i+t))*256 = (n-i)*256 - t*256 := by omega
  have eq₂ : (n-(i-t))*256 = (n-i)*256 + t*256 := by omega
  rw [eq₁,eq₂,Nat.mul_comm (i+t+1)]
  have p := square ((n-i)*256) (t*256) t1
  have q := square (i+1) t (by omega)
  have a : (n-i)*256 * ((n-i)*256) ≤ (i+1)*(i+1) := Nat.mul_le_mul (Nat.le_succ_of_le h) (Nat.le_succ_of_le h)
  have b := Nat.mul_le_mul (show t ≤ t*256 by omega) (show t ≤ t*256 by omega)
  rw [show i+1-t = i-t+1 by omega,show i+1+t = i+t+1 by omega] at q
  omega

theorem symmetric {n i : Nat} (cut : 256*n ≤ 257*i) (a : Nat)
    (ha : i+1+a ≤ n) : wt n 256 (i+1+a) ≤ wt n 256 (i-a) := by
  induction a with
  | zero =>
    simp only [Nat.add_zero,Nat.sub_zero]
    apply Nat.le_of_mul_le_mul_right _ (Nat.succ_pos i)
    rw [step]
    exact Nat.mul_le_mul_left _ (by omega)
  | succ a ih =>
    let t := a+1
    have short : i+t ≤ n := by unfold t; omega
    have h := ih (by omega)
    have p := pair n i t short cut
    have eq₁ : i+1+a = i+t := by unfold t; omega
    have eq₂ : i-a = i-t+1 := by unfold t; omega
    rw [eq₁,eq₂] at h
    have pos : 0 < (n-(i-t))*256 := by unfold t; omega
    rw [show i+1+(a+1) = i+t+1 by unfold t; omega]
    apply Nat.le_of_mul_le_mul_right _ pos
    apply Nat.le_of_mul_le_mul_right _ (Nat.succ_pos (i+t))
    rw [Nat.mul_right_comm,step, Nat.mul_assoc]
    apply Nat.le_trans (Nat.mul_le_mul h p)
    rw [← Nat.mul_assoc, Nat.mul_right_comm, step]
    exact Nat.le_refl _

theorem half {n i : Nat} (hi : i ≤ n) (cut : 256*n ≤ 257*i) :
    257^n ≤ 2 * sum (wt n 256) (i+1) := by
  have t := total n 256
  rw [show n+1 = i+1+(n-i) by omega, split] at t
  have aux : sum (fun a => wt n 256 (i+1+a)) (n-i) ≤ sum (wt n 256) (i+1) := by
    let g (a : Nat) := wt n 256 (i+1-1-a)
    calc
      _ ≤ sum g (n-i) := by
        apply pointwise
        intro a ha
        dsimp [g]
        exact symmetric cut a (by omega)
      _ ≤ sum g (i+1) := monotone _ (by omega)
      _ = _ := flip (wt n 256) (i+1)
  change _ = 257^n at t
  omega

end BatchTail

namespace BatchMass
open BatchCount

def alphabet := 2^256-1

def volume (n f k : Nat) :=
  sum (fun j => wt f alphabet j * sum (wt n 256) (min n (k-j)+1))
    (min f k+1)

def cell (n f i j : Nat) := wt f alphabet j * wt n 256 i

variable {n f i j k : Nat}

theorem row (hi : i ≤ n) (hj : j ≤ f) (hk : i+j ≤ k) :
    wt f alphabet j * sum (wt n 256) (i+1) ≤ volume n f k := by
  refine Nat.le_trans ?_ (at_least
    (fun j => wt f alphabet j * sum (wt n 256) (min n (k-j)+1))
    (show j < min f k + 1 by omega))
  exact Nat.mul_le_mul_left _ (monotone _ (by omega))

theorem included (hi : i ≤ n) (hj : j ≤ f) (hk : i+j ≤ k) :
    cell n f i j ≤ volume n f k := by
  apply Nat.le_trans _ (row hi hj hk)
  exact Nat.mul_le_mul_left _ (at_least _ (Nat.lt_succ_self i))

theorem dense (hi : i ≤ n) (hk : i+f ≤ k) (cut : 256*n ≤ 257*i) :
    alphabet^f * 257^n ≤ 2*volume n f k := by
  have t := row hi (Nat.le_refl f) hk
  rw [wt,diagonal,Nat.one_mul] at t
  refine Nat.le_trans (Nat.mul_le_mul_left _ (BatchTail.half hi cut)) ?_
  rw [Nat.mul_left_comm]
  exact Nat.mul_le_mul_left _ t

theorem jump (n b i : Nat) (h : i < n) :
    wt n b i*b ≤ wt n b (i+1)*n := by
  calc
    _ ≤ wt n b i*((n-i)*b) :=
      Nat.mul_le_mul_left _ (Nat.le_mul_of_pos_left _ (by omega))
    _ = _ := (step _ _ _).symm
    _ ≤ _ := Nat.mul_le_mul_left _ h

theorem drop (n b i : Nat) :
    wt n b (i+1) ≤ wt n b i * (n*b) := by
  have h := Nat.le_mul_of_pos_right (wt n b (i+1)) (Nat.succ_pos i)
  rw [step] at h
  exact Nat.le_trans h (Nat.mul_le_mul_left _ (Nat.mul_le_mul_right _ (by omega)))

theorem trade (hj : j < f) (hi : i+1 ≤ n) (hk : i+1+j ≤ k)
    (hn : n ≤ 32768) (hf : f ≤ 17408) :
    cell n f (i+1) j * 2^217 ≤ volume n f k := by
  have p := Nat.mul_le_mul (jump f alphabet j hj) (drop n 256 i)
  have a : cell n f (i+1) j * alphabet ≤ cell n f i (j+1) * (f*(n*256)) := by
    unfold cell
    calc
      _ = _ := Nat.mul_right_comm _ _ _
      _ ≤ _ := p
      _ = _ := by ac_rfl
  have u : f*(n*256) ≤ 2^38 := Nat.le_trans
      (Nat.mul_le_mul hf (Nat.mul_le_mul_right 256 hn)) (by decide)
  have v : 2^217*2^38 ≤ alphabet := by decide
  apply Nat.le_of_mul_le_mul_right _ (show 0 < 2^38 by decide)
  rw [Nat.mul_assoc]
  exact Nat.le_trans (Nat.mul_le_mul_left _ v)
    (Nat.le_trans a (Nat.mul_le_mul (included (by omega) hj (by omega)) u))

end BatchMass

/-! Enough relative precision to identify a count from the frame length.
An estimate is stored as a mantissa times a power of two, divided by base. -/
namespace BatchEstimate
open BatchCount

def base : Nat := 2^30

def Cost (x g : Nat) := x ≤ 2^g ∧ 2^g ≤ 3*x

structure Mantissa where
  m : Nat
  e : Nat
  lo : base ≤ m
  hi : m < 2*base

def Mantissa.raw (p : Mantissa) := p.m * 2^p.e
def Mantissa.bits (p : Mantissa) := if p.m = base then p.e else p.e+1

structure Approx (t x : Nat) (p : Mantissa) : Prop where
  lower : base*x ≤ p.raw
  upper : (base-t)*p.raw ≤ base*base*x

def start : Mantissa := ⟨base,0,Nat.le_refl _, by decide⟩

theorem initial : Approx 0 1 start := by
  constructor <;> simp [Mantissa.raw,start]

theorem output (p : Mantissa) :
    p.raw ≤ base*2^p.bits ∧ base*2^p.bits ≤ 2*p.raw := by
  unfold Mantissa.raw Mantissa.bits
  by_cases h : p.m = base
  · rw [if_pos h,h]
    constructor <;> omega
  rw [if_neg h,Nat.pow_succ,show base*(2^p.e*2)=2*(base*2^p.e) by ac_rfl]
  constructor
  · rw [← Nat.mul_assoc]
    exact Nat.mul_le_mul_right _ (by have := p.hi; omega)
  · exact Nat.mul_le_mul_left _ (Nat.mul_le_mul_right _ p.lo)

theorem result {p : Mantissa} {t x : Nat} (a : Approx t x p) (h : t ≤ 32768) :
    Cost x p.bits := by
  have b : 0 < base := by decide
  have ⟨l,u⟩ := output p
  have q : 2*base ≤ 3*(base-t) := by unfold base; omega
  constructor
  · exact Nat.le_of_mul_le_mul_left (Nat.le_trans a.lower l) b
  · apply Nat.le_of_mul_le_mul_left _ b
    apply Nat.le_of_mul_le_mul_left _ b
    calc
      _ ≤ base*(2*p.raw) := Nat.mul_le_mul_left _ u
      _ = (2*base)*p.raw := by ac_rfl
      _ ≤ _ := Nat.mul_le_mul_right p.raw q
      _ = 3*((base-t)*p.raw) := by ac_rfl
      _ ≤ 3*(base*base*x) := Nat.mul_le_mul_left _ a.upper
      _ = _ := by ac_rfl

structure Step (p q : Mantissa) (a b : Nat) : Prop where
  denominator : 0 < b
  lower : p.raw*a ≤ q.raw*b
  upper : base*(q.raw*b) ≤ (base+1)*(p.raw*a)

theorem factor {t : Nat} (h : t < base) :
    (base-(t+1))*(base+1) ≤ base*(base-t) := by
  have a : base - t = base-(t+1)+1 := by omega
  rw [Nat.mul_add, Nat.mul_one,a,Nat.mul_add,Nat.mul_one,Nat.mul_comm (base-(t+1))]
  omega

theorem next {t x y a b : Nat} {p q : Mantissa} (h : t < base)
    (old : Approx t x p) (s : Step p q a b) (eq : x*a = y*b) :
    Approx (t+1) y q := by
  constructor
  · apply Nat.le_of_mul_le_mul_right _ s.denominator
    rw [Nat.mul_assoc, ← eq, ← Nat.mul_assoc]
    exact Nat.le_trans (Nat.mul_le_mul_right a old.lower) s.lower
  · apply Nat.le_of_mul_le_mul_right _ s.denominator
    apply Nat.le_of_mul_le_mul_left _ (show 0 < base by decide)
    calc
      _ = (base-(t+1))*(base*(q.raw*b)) := by ac_rfl
      _ ≤ _ := Nat.mul_le_mul_left _ s.upper
      _ = ((base-(t+1))*(base+1))*(p.raw*a) := by ac_rfl
      _ ≤ _ := Nat.mul_le_mul_right _ (factor h)
      _ = base*((base-t)*p.raw*a) := by ac_rfl
      _ ≤ _ := Nat.mul_le_mul_left base (Nat.mul_le_mul_right a old.upper)
      _ = base*(base*base*(x*a)) := by ac_rfl
      _ = _ := by rw [eq];ac_rfl

def ceil (x y : Nat) := (x+y-1)/y

theorem round {x y : Nat} (h : 0 < y) :
    x ≤ ceil x y*y ∧ ceil x y*y ≤ x+y := by
  unfold ceil
  have a := Nat.div_add_mod (x+y-1) y
  have b := Nat.mod_lt (x+y-1) h
  rw [Nat.mul_comm y] at a
  omega

theorem normalize {a b s : Nat} {p q : Mantissa} (db : 0 < b)
    (low : base*(b*2^s) ≤ p.m*a)
    (v : q.raw = ceil (p.m*a) (b*2^s) * 2^(p.e+s)) :
    Step p q a b := by
  let x := p.m*a
  let y := b*2^s
  let t := ceil x y
  have ⟨l,u⟩ := round (x:=x) (y:=y) (Nat.mul_pos db (Nat.pow_pos (by decide)))
  have e : q.raw*b = (t*y)*2^p.e := by
    rw [v,Nat.pow_add]
    unfold t x y
    ac_rfl
  have d : p.raw*a = x*2^p.e := by unfold Mantissa.raw x; ac_rfl
  refine ⟨db,?_,?_⟩
  · rw [e,d]
    exact Nat.mul_le_mul_right _ l
  · rw [e,d,← Nat.mul_assoc base (t*y),← Nat.mul_assoc (base+1)]
    apply Nat.mul_le_mul_right
    have lo : base*y ≤ x := low
    refine Nat.le_trans (Nat.mul_le_mul_left base u) ?_
    rw [Nat.mul_add,Nat.add_mul,Nat.one_mul]
    exact Nat.add_le_add_left lo _

/-- A trace of advancing once for each ratio of the lower half-row. -/
inductive Row (n : Nat) : Nat → Mantissa → Prop where
  | first : Row n 0 start
  | more {k : Nat} {p q : Mantissa}
      (before : Row n k p)
      (after : Step p q (n-k) (k+1)) : Row n (k+1) q

variable {n k : Nat} {p : Mantissa}

theorem estimate_row (r : Row n k p) (h : k ≤ 32768) :
    Approx k (choose n k) p := by
  induction r with
  | first => rw [choose];exact initial
  | @more k p q _ tr ih =>
    apply next (by unfold base; omega) (ih (by omega)) tr
    rw [Nat.mul_comm,adjacent]

theorem binom (h : k ≤ n) (hn : n ≤ 32768)
    (r : Row n (min k (n-k)) p) : Cost (choose n k) p.bits := by
  have a := result (estimate_row r (by omega)) (by omega)
  by_cases le : k ≤ n-k
  · rw [Nat.min_eq_left le] at a
    exact a
  · rw [Nat.min_eq_right (by omega),complement h] at a
    exact a

inductive Dense : Nat → Mantissa → Prop where
  | first : Dense 0 start
  | more {k : Nat} {p q : Mantissa} (before : Dense k p)
      (after : Step p q 257 1) : Dense (k+1) q

theorem estimate_dense (r : Dense n p) (h : n ≤ 32768) :
    Approx n (257^n) p := by
  induction r with
  | first => exact initial
  | more _ tr ih =>
    apply next (by unfold base; omega) (ih (by omega)) tr
    rw [Nat.pow_succ, Nat.mul_one]

theorem dense (r : Dense n p) (h : n ≤ 32768) : Cost (257^n) p.bits :=
  result (estimate_dense r h) h

end BatchEstimate

/-! Equal lengths cannot identify two candidates with the same residue.
For selected labels the last 47 adjacent increases suffice. -/
namespace BatchIdentify
open BatchCount BatchEstimate

set_option maxRecDepth 4096

def bytes (b : Nat) := (b+7)/8

variable {n f i j u v : Nat}

theorem stretch (n b t : Nat) {g : Nat} (c : Cost (choose n t) g) :
    Cost (wt n (2^b) t) (g+b*t) := by
  unfold Cost wt
  rw [Nat.pow_add,Nat.pow_mul,← Nat.mul_assoc 3]
  exact ⟨Nat.mul_le_mul_right _ c.1,Nat.mul_le_mul_right _ c.2⟩

theorem same_width {a b k : Nat} (x : Cost a u) (y : Cost b v)
    (h : bytes (k+u) = bytes (k+v)) : b ≤ a*384 := by
  unfold bytes at h
  have t : v ≤ u+7 := by omega
  calc
    b ≤ 2^v := y.1
    _ ≤ 2^(u+7) := Nat.pow_le_pow_right (by decide) t
    _ = 2^u*128 := by rw [Nat.pow_add]
    _ ≤ (3*a)*128 := Nat.mul_le_mul_right _ x.2
    _ = _ := by omega

theorem increment (small : i ≤ n) (cut : 257*i ≤ 256*n) (hn : n ≤ 32768)
    {a k : Nat} (e : a+(k+1) = i) :
    wt n 256 a*(129+k) ≤ wt n 256 (a+1)*128 := by
  have t : (a+1)*(129+k) ≤ (n-a)*256*128 := by
    have z := Nat.mul_le_mul_right (k+1) (show a+1 ≤ 32768 by omega)
    rw [show 129+k = 128+(k+1) by omega,Nat.mul_add]
    omega
  apply Nat.le_of_mul_le_mul_right _ (Nat.succ_pos a)
  rw [Nat.mul_right_comm (wt n 256 (a+1)),step,Nat.mul_assoc,Nat.mul_assoc]
  exact Nat.mul_le_mul_left _ (by rw [Nat.mul_comm];exact t)

def gain : Nat → Nat
  | 0 => 1
  | k+1 => gain k * (129+k)

theorem last (small : i ≤ n) (cut : 257*i ≤ 256*n) (hn : n ≤ 32768)
    (k : Nat) (h : k ≤ i) :
    wt n 256 (i-k)*gain k ≤ wt n 256 i*128^k := by
  induction k with
  | zero => simp [gain]
  | succ k ih =>
    have p := increment small cut hn (a:=i-(k+1)) (k:=k) (by omega)
    rw [show i-(k+1)+1 = i-k by omega] at p
    rw [gain,Nat.pow_succ]
    calc
      _ = wt n 256 (i-(k+1))*(129+k)*gain k := by ac_rfl
      _ ≤ _ := Nat.mul_le_mul_right (gain k) p
      _ = wt n 256 (i-k)*gain k*128 := by ac_rfl
      _ ≤ _ := Nat.mul_le_mul_right 128 (ih (by omega))
      _ = _ := by ac_rfl

theorem rising {a : Nat} (h : a ≤ i) (cut : 257*i ≤ 256*n) :
    wt n 256 a ≤ wt n 256 i := by
  induction i with
  | zero => rw [show a = 0 by omega]; exact Nat.le_refl _
  | succ i ih =>
    by_cases eq : a = i+1
    · rw [eq];exact Nat.le_refl _
    apply Nat.le_trans (ih (by omega) (by omega))
    apply Nat.le_of_mul_le_mul_right _ (Nat.succ_pos i)
    rw [step]
    exact Nat.mul_le_mul_left _ (by omega)

theorem separated (hn : n ≤ 32768) (cut : 257*i ≤ 256*n)
    (gap : j+47 ≤ i) :
    wt n 256 j*2048 ≤ wt n 256 i := by
  have p := last (i:=i) (n:=n) (by omega) cut hn 47 (by omega)
  have r := rising (a:=j) (i:=i-47) (n:=n) (by omega) (by omega)
  apply Nat.le_of_mul_le_mul_right _ (show 0 < 128^47 by decide)
  rw [Nat.mul_assoc]
  exact Nat.le_trans (Nat.mul_le_mul r (show 2048*128^47 ≤ gain 47 by decide)) p

theorem residue (hn : n ≤ 32768) (ci : 257*i ≤ 256*n) (cj : 257*j ≤ 256*n)
    (s : i%47 = j%47) (a : Cost (choose n i) u) (b : Cost (choose n j) v)
    (h : bytes (7+(u+8*i)) = bytes (7+(v+8*j))) : i = j := by
  have x := stretch _ 8 _ a
  have y := stretch _ 8 _ b
  by_cases p : i+47 ≤ j
  · have d := separated hn cj p
    have l : wt n 256 j ≤ wt n 256 i*384 := same_width x y h
    have z := wt_pos (b:=256) (i:=i) (n:=n) (by omega) (by decide)
    omega
  by_cases q : j+47 ≤ i
  · have d := separated hn ci q
    have l : wt n 256 i ≤ wt n 256 j*384 := same_width y x h.symm
    have z := wt_pos (b:=256) (i:=j) (n:=n) (by omega) (by decide)
    omega
  omega

theorem jump_root (hf : f ≤ 17408) (h : j < f) :
    wt f (2^256) j*131072 ≤ wt f (2^256) (j+1) := by
  apply Nat.le_of_mul_le_mul_right _ (show 0 < f by omega)
  rw [Nat.mul_assoc]
  refine Nat.le_trans (Nat.mul_le_mul_left _ ?_) (BatchMass.jump _ _ _ h)
  exact Nat.le_trans (Nat.mul_le_mul_left _ hf) (by decide)

theorem roots (hf : f ≤ 17408) (h : j < i) (hi : i ≤ f) :
    wt f (2^256) j*131072 ≤ wt f (2^256) i := by
  induction i with
  | zero => omega
  | succ i ih =>
    have r := jump_root (f:=f) (j:=i) hf hi
    by_cases e : j = i
    · rw [e];exact r
    have p := ih (by omega) (by omega)
    exact Nat.le_trans p (Nat.le_trans (Nat.le_mul_of_pos_right _ (by decide)) r)

theorem root_unique (hf : f ≤ 17408) (hi : i ≤ f) (hj : j ≤ f)
    (a : Cost (choose f i) u) (b : Cost (choose f j) v)
    (h : bytes (7+(u+256*i)) = bytes (7+(v+256*j))) : i = j := by
  have x := stretch _ 256 _ a
  have y := stretch _ 256 _ b
  by_cases p : i < j
  · have d := roots hf p hj
    have l := same_width x y h
    have z := wt_pos hi (show 0 < 2^256 by decide)
    omega
  by_cases q : j < i
  · have d := roots hf q hi
    have l := same_width y x h.symm
    have z := wt_pos hj (show 0 < 2^256 by decide)
    omega
  omega

theorem root_short (hf : f ≤ 17408) (hj : j < f)
    (a : Cost (choose f j) u) : bytes (7+(u+256*j)) < 32*f := by
  have x := stretch _ 256 _ a
  have h := roots hf hj (Nat.le_refl f)
  have l : 2^(u+256*j+15) ≤ 2^(256*f) := by
    rw [Nat.pow_add, Nat.pow_mul 2 256, ← Nat.one_mul ((2^256)^f),← diagonal]
    change _ ≤ wt f (2^256) f
    refine Nat.le_trans ?_ h
    refine Nat.le_trans (Nat.mul_le_mul_right _ x.2) ?_
    rw [Nat.mul_comm 3, Nat.mul_assoc]
    exact Nat.mul_le_mul_left _ (by decide)
  have b := (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp l
  unfold bytes
  omega

end BatchIdentify

/-! The bound compares with all byte strings of length at most b.
Explicit roots use all literal bits, even though one relative value
is reserved. This difference is included in the estimate. -/
namespace BatchSize
open BatchCount BatchMass BatchEstimate BatchIdentify
set_option maxRecDepth 4096

def ball : Nat → Nat
  | 0 => 1
  | b+1 => 256*ball b+1

theorem byte_ball (b : Nat) : 255*ball b+1 = 256*2^(8*b) := by
  induction b with
  | zero => rfl
  | succ b ih =>
    rw [ball,Nat.mul_add 8, Nat.mul_one,Nat.pow_add,
        ← Nat.mul_assoc 256]
    omega

theorem ticket {b bits v : Nat} (fit : v ≤ ball b)
    (mass : 2^bits ≤ 432*v) : bytes bits ≤ b+1 := by
  have h : 2^bits < 2^(8*b+9) := by
    rw [Nat.pow_add]
    have e := byte_ball b
    omega
  have bound : bits < 8*b+9 := Nat.lt_of_not_le (by
    intro t
    exact Nat.not_le_of_lt h (Nat.pow_le_pow_right (by decide) t))
  unfold bytes
  omega

theorem power_loss (a r : Nat) :
    (a+1-r)*(a+1)^r ≤ (a+1)*a^r := by
  induction r with
  | zero => simp
  | succ r ih =>
    by_cases z : a+1 ≤ r
    · simp [Nat.sub_eq_zero_of_le (show a+1 ≤ r+1 by omega)]
    have aux : (a+1-(r+1))*(a+1) ≤ (a+1-r)*a := by
      rw [Nat.mul_add,Nat.mul_one,show a+1-r = a+1-(r+1)+1 by omega,
          Nat.add_mul,Nat.one_mul]
      omega
    rw [Nat.pow_succ,Nat.pow_succ]
    calc
      _ = (a+1-(r+1))*(a+1)*(a+1)^r := by ac_rfl
      _ ≤ _ := Nat.mul_le_mul_right _ aux
      _ = (a+1-r)*(a+1)^r*a := by ac_rfl
      _ ≤ _ := Nat.mul_le_mul_right a ih
      _ = _ := by ac_rfl

variable {n f i j k u v : Nat}

theorem raw_bound (hj : j ≤ 17408) :
    8*2^(256*j) ≤ 9*alphabet^j := by
  have e : alphabet+1 = 2^256 := by decide
  have h := power_loss alphabet j
  rw [e] at h
  have t : 8*2^256 ≤ 9*(2^256-j) := by omega
  apply Nat.le_of_mul_le_mul_left _ (show 0 < 2^256 by decide)
  rw [Nat.pow_mul]
  calc
    _ = (8*2^256)*(2^256)^j := by ac_rfl
    _ ≤ _ := Nat.mul_le_mul_right _ t
    _ = 9*((2^256-j)*(2^256)^j) := by ac_rfl
    _ ≤ _ := Nat.mul_le_mul_left 9 h
    _ = _ := by ac_rfl

theorem roots_cost (hj : j ≤ 17408) (g : Cost (choose f j) u) :
    8*2^(u+256*j) ≤ 27*wt f alphabet j := by
  rw [Nat.pow_add, Nat.mul_left_comm]
  refine Nat.le_trans (Nat.mul_le_mul g.2 (raw_bound hj)) ?_
  unfold wt
  rw [Nat.mul_mul_mul_comm]
  exact Nat.le_refl _

theorem label_cost (g : Cost (choose n i) u) :
    2^(u+8*i) ≤ 3*wt n 256 i := (stretch n 8 i g).2

inductive Format (n f : Nat) : Nat → Nat → Nat → Prop where
  | empty : Format n f 0 0 0
  | roots (j u : Nat) (less : j < f) (g : Cost (choose f j) u) :
      Format n f 0 j (7+(u+256*j))
  | labels (i u : Nat) (cut : 257*i ≤ 256*n) (g : Cost (choose n i) u) :
      Format n f i f (7+(u+8*i)+256*f)
  | all (i u : Nat) (cut : 256*n < 257*i) (g : Cost (257^n) u) :
      Format n f i f (3+u+256*f)
  | mixed (i j u v : Nat) (less : j < f) (a : Cost (choose n (i+1)) u)
      (b : Cost (choose f j) v) : Format n f (i+1) j (37+(v+256*j)+(u+8*(i+1)))

theorem mass {bits : Nat} (fmt : Format n f i j bits)
    (hn : n ≤ 32768) (hf : f ≤ 17408) (hi : i ≤ n) (hj : j ≤ f)
    (hk : i+j ≤ k) : 2^bits ≤ 432*volume n f k := by
  cases fmt with
  | empty =>
    have p := included hi hj hk
    simp [cell,wt,choose] at p
    omega
  | roots j u _ g =>
    have p := included hi hj hk
    simp [cell,wt,choose] at p
    have q := roots_cost (Nat.le_trans hj hf) g
    unfold wt at q
    rw [Nat.pow_add 2 7]
    omega
  | labels i u _ g =>
    have t := Nat.mul_le_mul (raw_bound hf) (label_cost g)
    rw [Nat.mul_assoc 8, Nat.mul_mul_mul_comm 9] at t
    have h : alphabet^f * wt n 256 i ≤ volume n f k := by
      have p := included hi hj hk
      unfold cell at p
      simpa only [wt,diagonal,Nat.one_mul] using p
    rw [show 7+(u+8*i)+256*f=7+(256*f+(u+8*i)) by omega,
        Nat.pow_add 2 7,Nat.pow_add 2 (256*f)]
    omega
  | all i u cut g =>
    have t := Nat.mul_le_mul (raw_bound hf) g.2
    rw [Nat.mul_assoc 8, Nat.mul_mul_mul_comm 9] at t
    have h := BatchMass.dense hi hk (Nat.le_of_lt cut)
    rw [show 3+u+256*f=3+(256*f+u) by omega,
        Nat.pow_add 2 3,Nat.pow_add 2 (256*f)]
    omega
  | mixed i j u v less a b =>
    have t := Nat.mul_le_mul (roots_cost (Nat.le_trans hj hf) b) (label_cost a)
    rw [Nat.mul_mul_mul_comm 27, Nat.mul_assoc 8] at t
    have h := trade less hi hk hn hf
    unfold cell at h
    rw [show 37+(v+256*j)+(u+8*(i+1))=37+((v+256*j)+(u+8*(i+1))) by omega,
        Nat.pow_add 2 37,Nat.pow_add 2 (v+256*j)]
    rw [Nat.mul_comm _ (2^217)] at h
    omega

theorem near {bits b : Nat} (fmt : Format n f i j bits)
    (hn : n ≤ 32768) (hf : f ≤ 17408) (hi : i ≤ n) (hj : j ≤ f)
    (hk : i+j ≤ k) (room : volume n f k ≤ ball b) :
    bytes bits ≤ b+1 :=
  ticket room (mass fmt hn hf hi hj hk)

theorem upper (n f k : Nat) : volume n f k ≤ 2^(256*f)*257^n := by
  unfold volume
  have t : sum (fun j => wt f alphabet j * 257^n) (f+1) = 2^(256*f)*257^n := by
    rw [mul,total,Nat.pow_mul,show alphabet+1=2^256 by decide]
  rw [← t]
  refine Nat.le_trans ?_ (monotone _ (Nat.succ_le_succ (Nat.min_le_left f k)))
  apply pointwise
  intro j _
  apply Nat.mul_le_mul_left
  exact Nat.le_trans (monotone _ (Nat.succ_le_succ (Nat.min_le_left n (k-j))))
    (Nat.le_of_eq (total n 256))

set_option exponentiation.threshold 1024 in
theorem spare (r : Nat) :
    432*257^(32*(r+1)) < 2^(264*(r+1)+1) := by
  induction r with
  | zero => decide
  | succ r ih =>
    rw [Nat.mul_add 32 (r+1) 1,Nat.mul_one,Nat.pow_add,← Nat.mul_assoc,
        show 264*(r+1+1)+1=264*(r+1)+1+264 by omega,Nat.pow_add 2]
    exact Nat.mul_lt_mul_of_lt_of_lt ih (by decide)

theorem cap {r bits : Nat} (fmt : Format (32*r) f i j bits) (hr : 1 ≤ r)
    (lim : r ≤ 1024) (hf : f ≤ 17408) (hi : i ≤ 32*r) (hj : j ≤ f) :
    bytes bits ≤ 33*r+32*f := by
  have h := Nat.le_trans (mass fmt (by omega) hf hi hj (Nat.le_refl _))
    (Nat.mul_le_mul_left _ (upper _ _ _))
  have x : 2^bits < 2^(8*(33*r+32*f)+1) := by
    refine Nat.lt_of_le_of_lt h ?_
    rw [Nat.mul_left_comm,show 8*(33*r+32*f)+1=256*f+(264*r+1) by omega,Nat.pow_add]
    obtain ⟨t,e⟩ : ∃ t, r = t+1 := ⟨r-1,by omega⟩
    rw [e]
    exact Nat.mul_lt_mul_of_pos_left (spare _) (Nat.pow_pos (by decide))
  have y : bits < 8*(33*r+32*f)+1 :=
    Nat.lt_of_not_le (by intro t;exact Nat.not_le_of_lt x (Nat.pow_le_pow_right (by decide) t))
  unfold bytes
  omega

end BatchSize

/-! One interval step. The offset and the destination width describe a
contiguous block after the next bits are read. Both branches and literal
octets have this form. -/
namespace BatchInterval

def half := 2^31
def whole := 2^32

def Normal (w : Nat) := half ≤ w ∧ w ≤ whole

structure Move where
  bits : Nat
  offset : Nat
  width : Nat

def Legal (w : Nat) (p : Move) := p.offset+p.width ≤ w*2^p.bits

def bucket (w a b n s : Nat) : Move :=
  ⟨s,(w*a/n)*2^s,(w*b/n-w*a/n)*2^s⟩

def literal (w v k : Nat) : Move := ⟨k,v*w,w⟩

variable {w n s a b x y d k v : Nat} {p : Move}

theorem order (ab : a ≤ b) (w n : Nat) : w*a/n ≤ w*b/n :=
  Nat.div_le_div_right (Nat.mul_le_mul_left _ ab)

theorem bucket_legal (ab : a ≤ b) (bn : b ≤ n) (w s : Nat) :
    Legal w (bucket w a b n s) := by
  unfold Legal bucket
  simp only
  rw [← Nat.add_mul,Nat.add_sub_of_le (order ab w n)]
  apply Nat.mul_le_mul_right
  refine Nat.le_trans (order bn w n) ?_
  by_cases h : n = 0
  · simp [h]
  · rw [Nat.mul_div_cancel _ (Nat.pos_of_ne_zero h)]
    exact Nat.le_refl _

theorem literal_legal (h : v < 2^k) (w : Nat) :
    Legal w (literal w v k) := by
  change v*w+w ≤ w*2^k
  rw [← Nat.succ_mul,Nat.mul_comm w]
  exact Nat.mul_le_mul_right _ h

theorem inverse (good : Legal w p) (h : y < p.width) :
    ∃ x d, x < w ∧ d < 2^p.bits ∧ x*2^p.bits+d = p.offset+y := by
  have a : 0 < 2^p.bits := Nat.pow_pos (by decide)
  refine ⟨(p.offset+y)/2^p.bits,(p.offset+y)%2^p.bits,?_,Nat.mod_lt _ a,?_⟩
  · exact (Nat.div_lt_iff_lt_mul a).mpr
      (Nat.lt_of_lt_of_le (Nat.add_lt_add_left h _) good)
  · rw [Nat.mul_comm]
    exact Nat.div_add_mod _ _

theorem span (m l t : Nat) (dt : d < 2^t)
    (inc : l*2^t ≤ x*2^t+d) (out : x*2^t+d < m*2^t) :
    l ≤ x ∧ x < m := by
  constructor
  · apply Nat.le_of_not_lt
    intro h
    have u := Nat.mul_le_mul_right (2^t) h
    rw [Nat.succ_mul] at u
    omega
  · exact Nat.lt_of_mul_lt_mul_right (Nat.lt_of_le_of_lt (Nat.le_add_right _ d) out)

theorem identify (ab : a ≤ b) (dt : d < 2^s)
    (h : y < (bucket w a b n s).width)
    (eq : x*2^s+d = (bucket w a b n s).offset+y) :
    w*a/n ≤ x ∧ x < w*b/n := by
  change y < (w*b/n-w*a/n)*2^s at h
  change x*2^s+d = w*a/n*2^s+y at eq
  apply span (w*b/n) (w*a/n) s dt
  · omega
  · have e : w*a/n*2^s+(w*b/n-w*a/n)*2^s = w*b/n*2^s := by
      rw [← Nat.add_mul,Nat.add_sub_of_le (order ab w n)]
    omega

theorem decide_binary {r : Nat} (hr : r ≤ n) (dt : d < 2^s)
    (item : (y < (bucket w 0 r n s).width ∧ x*2^s+d = (bucket w 0 r n s).offset+y)
          ∨ (y < (bucket w r n n s).width ∧ x*2^s+d = (bucket w r n n s).offset+y)) :
    x < w*r/n ↔ y < (bucket w 0 r n s).width ∧
      x*2^s+d = (bucket w 0 r n s).offset+y := by
  constructor
  · intro h
    rcases item with t|⟨u,v⟩
    · exact t
    · have a := identify hr dt u v
      omega
  · rintro ⟨u,v⟩
    exact (identify (Nat.zero_le _) dt u v).2

theorem identify_literal (h : y < w) (eq : x*2^k+d = v*w+y) :
    (x*2^k+d)/w = v ∧ (x*2^k+d)%w = y := by
  rw [eq, Nat.mul_comm v, Nat.mul_add_mod, Nat.mod_eq_of_lt h]
  have pos : 0 < w := by omega
  rw [Nat.mul_add_div pos,Nat.div_eq_of_lt h]
  simp

theorem identify_dense (hw : 0 < w) (dt : d < 2^s)
    (h : y < (bucket w v (v+1) 257 s).width)
    (eq : x*2^s+d = (bucket w v (v+1) 257 s).offset+y) :
    (257*(x+1)-1)/w = v := by
  have ⟨l,u⟩ := identify (Nat.le_succ v) dt h eq
  have xlo : w*v < (x+1)*257 :=
    (Nat.div_lt_iff_lt_mul (by decide : 0 < 257)).mp (Nat.lt_succ_of_le l)
  have xhi : (x+1)*257 ≤ w*(v+1) :=
    (Nat.le_div_iff_mul_le (by decide : 0 < 257)).mp u
  apply Nat.le_antisymm
  · have aux : (257*(x+1)-1)/w < v+1 := by
      apply (Nat.div_lt_iff_lt_mul hw).mpr
      rw [Nat.mul_comm (v+1)]
      omega
    omega
  · apply (Nat.le_div_iff_mul_le hw).mpr
    rw [Nat.mul_comm]
    omega

theorem room (hw : Normal w) (hn : 0 < n) (sn : n < half)
    (ab : a < b) (bn : b ≤ n) :
    0 < w*b/n-w*a/n ∧ w*b/n-w*a/n ≤ whole := by
  have lo := Nat.div_add_mod (w*b) n
  have hi := Nat.mod_lt (w*b) hn
  have p := Nat.mul_div_le (w*a) n
  have d := Nat.mul_le_mul_left w ab
  rw [Nat.mul_succ] at d
  have v : w*b/n ≤ w := by
    refine Nat.le_trans (order bn w n) ?_
    rw [Nat.mul_div_cancel _ hn]
    exact Nat.le_refl _
  constructor
  · by_cases z : w*b/n ≤ w*a/n
    · have q := Nat.mul_le_mul_left n z
      unfold Normal at hw
      omega
    · omega
  · exact Nat.le_trans (Nat.sub_le _ _) (Nat.le_trans v hw.2)

theorem shifts {p : Nat} (lo : 0 < p) (hi : p ≤ whole) :
    ∃ s, Normal (p*2^s) := by
  by_cases h : p ≤ half
  · have c : p.log2 ≤ 31 := by
      have e := Nat.le_trans (Nat.log2_self_le (Nat.ne_of_gt lo)) h
      exact (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp e
    refine ⟨31-p.log2,?_,?_⟩
    · have a := Nat.mul_le_mul_right (2^(31-p.log2)) (Nat.log2_self_le (Nat.ne_of_gt lo))
      rw [← Nat.pow_add, Nat.add_sub_of_le c] at a
      exact a
    · have b := Nat.mul_le_mul_right (2^(31-p.log2)) (Nat.le_of_lt (Nat.lt_log2_self (n:=p)))
      rw [← Nat.pow_add, show p.log2+1+(31-p.log2)=32 by omega] at b
      exact b
  · exact ⟨0,by simpa only [Normal,Nat.pow_zero,Nat.mul_one] using
      (show half ≤ p ∧ p ≤ whole from ⟨by omega,hi⟩)⟩

end BatchInterval

/-! A sequence of interval operations can be read as one integer, with
the first 32 bits used for the initial value. The terminal alignment
makes the last 31 bits zero, so the sender can omit exactly those bits. -/
namespace BatchInterval

def shiftsUsed : List Move → Nat
  | [] => 0
  | p::ps => p.bits+shiftsUsed ps

def leftEdge : List Move → Nat
  | [] => 0
  | p::ps => p.offset*2^(shiftsUsed ps)+leftEdge ps

inductive Path : Nat → List Move → Nat → Prop where
  | stop (w : Nat) : Path w [] w
  | more {w v : Nat} {p : Move} {ps : List Move}
      (ok : Legal w p) (rest : Path p.width ps v) : Path w (p::ps) v

/-- First argument is the current register, third is the unread suffix
of exactly shiftsUsed bits, last is the final register. -/
inductive Replay : Nat → List Move → Nat → Nat → Prop where
  | stop (x : Nat) : Replay x [] 0 x
  | more {x y z chunk suffix : Nat} {p : Move} {ps : List Move}
      (small : chunk < 2^p.bits) (part : suffix < 2^(shiftsUsed ps))
      (h : y < p.width) (eq : x*2^p.bits+chunk = p.offset+y)
      (rest : Replay y ps suffix z) :
      Replay x (p::ps) (chunk*2^(shiftsUsed ps)+suffix) z

variable {w v x y r z : Nat} {ps : List Move}

theorem fits (h : Path w ps v) :
    leftEdge ps + v ≤ w * 2^(shiftsUsed ps) := by
  induction h with
  | stop w => simp [leftEdge,shiftsUsed]
  | @more w v p ps step _ ih =>
    rw [leftEdge,shiftsUsed,Nat.pow_add,Nat.add_assoc,← Nat.mul_assoc]
    have b := Nat.mul_le_mul_right (2^(shiftsUsed ps)) step
    rw [Nat.add_mul] at b
    exact Nat.le_trans (Nat.add_le_add_left ih _) b

theorem emit (h : Path w ps v) (inside : z < v) :
    ∃ x r, x < w ∧ r < 2^(shiftsUsed ps) ∧
      x*2^(shiftsUsed ps)+r = leftEdge ps+z ∧ Replay x ps r z := by
  induction h with
  | stop w => exact ⟨z,0,inside,by simp [shiftsUsed],by simp [shiftsUsed,leftEdge],.stop _⟩
  | @more w v p ps step _ ih =>
    obtain ⟨y,s,hy,hs,et,rr⟩ := ih inside
    obtain ⟨x,d,hx,hd,eq⟩ := inverse step hy
    refine ⟨x,d*2^(shiftsUsed ps)+s,hx,?_,?_,.more hd hs hy eq rr⟩
    · rw [shiftsUsed,Nat.pow_add]
      have t := Nat.mul_le_mul_right (2^(shiftsUsed ps)) hd
      rw [Nat.succ_mul] at t
      omega
    · rw [shiftsUsed,leftEdge,Nat.pow_add,← Nat.mul_assoc,← Nat.add_assoc,← Nat.add_mul,
          eq,Nat.add_mul]
      omega

theorem readback (rdy : Replay x ps r z) :
    x*2^(shiftsUsed ps)+r = leftEdge ps+z := by
  induction rdy with
  | stop _ => simp [shiftsUsed,leftEdge]
  | more _ _ _ eq _ ih =>
    rw [shiftsUsed,leftEdge,Nat.pow_add,← Nat.mul_assoc,← Nat.add_assoc,← Nat.add_mul,
        eq,Nat.add_mul]
    omega

theorem snap (a : Nat) :
    ∃ q z, q*half = a+z ∧ z < half := by
  have pos : 0 < half := by decide
  have e := Nat.div_add_mod a half
  have h := Nat.mod_lt a pos
  by_cases t : a % half = 0
  · refine ⟨a/half,0,?_,pos⟩
    rw [Nat.mul_comm]
    omega
  · refine ⟨a/half+1,half-a%half,?_,by omega⟩
    rw [Nat.succ_mul, Nat.mul_comm (a/half)]
    omega

theorem unique {a q t : Nat} (e : q*half = a+x)
    (d : t*half = a+y) (hx : x < half) (hy : y < half) :
    q = t ∧ x = y := by
  have h : q ≤ t := by
    apply Nat.le_of_not_lt
    intro z
    have b := Nat.mul_le_mul_right half z
    rw [Nat.succ_mul] at b
    omega
  have p : t ≤ q := by
    apply Nat.le_of_not_lt
    intro z
    have b := Nat.mul_le_mul_right half z
    rw [Nat.succ_mul] at b
    omega
  have f := Nat.le_antisymm h p
  rw [f] at e
  omega

theorem terminal (h : Path whole ps v) (lo : half ≤ v) :
    ∃ q z x r, q < 2^(shiftsUsed ps+1) ∧ z < half ∧
      x < whole ∧ r < 2^(shiftsUsed ps) ∧
      q*half = x*2^(shiftsUsed ps)+r ∧ Replay x ps r z := by
  obtain ⟨q,z,e,t⟩ := snap (leftEdge ps)
  obtain ⟨x,r,hx,hr,m,run⟩ := emit h (Nat.lt_of_lt_of_le t lo)
  refine ⟨q,z,x,r,?_,t,hx,hr,e.trans m.symm,run⟩
  apply Nat.lt_of_mul_lt_mul_right (a:=half)
  rw [e,Nat.pow_succ,Nat.mul_assoc,show 2*half = whole by decide,Nat.mul_comm _ whole]
  exact Nat.lt_of_lt_of_le (Nat.add_lt_add_left (Nat.lt_of_lt_of_le t lo) _) (fits h)

end BatchInterval

/-! Local rounding loss with an integer charge for each step.
The population u is the number of continuations before selecting a
symbol, v afterwards. A raw octet costs no rounding loss. -/
namespace BatchCharge
open BatchInterval
set_option maxRecDepth 4096

def Fee (w : Nat) (p : Move) (u v d : Nat) :=
  (half-d)*w*v*2^p.bits ≤ half*p.width*u

variable {w s a b n u v d f r k : Nat}

theorem error_bound (ab : a < b) (hw : half ≤ w) (hn : 0 < n) :
    (half-n)*w*(b-a) ≤ half*(w*b/n-w*a/n)*n := by
  let span := w*b/n-w*a/n
  have c : w*(b-a) ≤ span*n+n := by
    have i := Nat.div_add_mod (w*b) n
    have j := Nat.mod_lt (w*b) hn
    have g := Nat.mul_div_le (w*a) n
    rw [Nat.mul_comm n] at i g
    unfold span
    rw [Nat.mul_sub,Nat.sub_mul]
    omega
  have l : half ≤ w*(b-a) :=
    Nat.le_trans hw (Nat.le_mul_of_pos_right _ (by omega))
  have t := Nat.mul_le_mul_left half c
  have q := Nat.mul_le_mul_left n l
  rw [Nat.mul_add,← Nat.mul_assoc half span] at t
  rw [Nat.mul_assoc (half-n),Nat.sub_mul]
  rw [Nat.mul_comm n half] at q
  change _ ≤ half*span*n
  omega

theorem charge (ab : a < b) (hw : half ≤ w) (hn : 0 < n)
    (eq : (b-a)*u = v*n) :
    Fee w (bucket w a b n s) u v n := by
  unfold Fee bucket
  simp only
  apply Nat.le_of_mul_le_mul_right _ hn
  calc
    _ = (half-n)*w*(v*n)*2^s := by ac_rfl
    _ = (half-n)*w*((b-a)*u)*2^s := by rw [eq]
    _ = (half-n)*w*(b-a)*u*2^s := by ac_rfl
    _ ≤ _ := Nat.mul_le_mul_right _ (Nat.mul_le_mul_right _ (error_bound ab hw hn))
    _ = _ := by ac_rfl

theorem symbol (w v s d : Nat) : Fee w (literal w d s) (2^s*v) v 0 := by
  unfold Fee literal
  simp only [Nat.sub_zero]
  exact Nat.le_of_eq (by ac_rfl)

theorem combine {x : Nat} {p : Move} (hn : d+f ≤ half) (pos : 0 < v)
    (a : Fee w p u v d)
    (b : (half-f)*p.width*2^s ≤ half*x*v) :
    (half-(d+f))*w*2^(p.bits+s) ≤ half*x*u := by
  have h : (half-(d+f))*half ≤ (half-d)*(half-f) := by
    rw [Nat.sub_mul, Nat.sub_mul, Nat.mul_sub,Nat.add_mul,
        Nat.mul_comm half f]
    have l := Nat.mul_le_mul_left d (show half-f ≤ half by omega)
    omega
  apply Nat.le_of_mul_le_mul_right _ pos
  apply Nat.le_of_mul_le_mul_right _ (show 0 < half by decide)
  rw [Nat.pow_add]
  calc
    _ = (half-(d+f))*half*(w*v*2^p.bits)*2^s := by ac_rfl
    _ ≤ _ := Nat.mul_le_mul_right _ (Nat.mul_le_mul_right _ h)
    _ = (half-d)*w*v*2^p.bits*((half-f)*2^s) := by ac_rfl
    _ ≤ _ := Nat.mul_le_mul_right _ a
    _ = (half-f)*p.width*2^s*(half*u) := by ac_rfl
    _ ≤ _ := Nat.mul_le_mul_right _ b
    _ = _ := by ac_rfl

inductive Bill : Nat → List Move → Nat → Nat → Nat → Prop where
  | stop (w : Nat) (normal : Normal w) : Bill w [] w 1 0
  | more {w u v x d f : Nat} {p : Move} {ps : List Move}
      (ok : Legal w p) (positive : 0 < v) (fee : Fee w p u v d)
      (rest : Bill p.width ps x v f) : Bill w (p::ps) x u (d+f)

variable {ps : List Move} {x : Nat}

theorem path (h : Bill w ps x u d) : Path w ps x ∧ Normal x := by
  induction h with
  | stop _ a => exact ⟨.stop _,a⟩
  | more ok _ _ _ ih => exact ⟨.more ok ih.1, ih.2⟩

theorem balance (h : Bill w ps x u d) (budget : d ≤ half) :
    (half-d)*w*2^(shiftsUsed ps) ≤ half*x*u := by
  induction h with
  | stop _ _ => simp [shiftsUsed]
  | more _ pos fee _ ih =>
    rw [shiftsUsed]
    exact combine budget pos fee (ih (by omega))

theorem shifts_fit (h : Bill whole ps x u d) (small : 2*d < half)
    (fit : u ≤ 2^k) : shiftsUsed ps ≤ k := by
  have b := balance h (by omega)
  have h₁ := (path h).2.2
  by_cases le : shiftsUsed ps ≤ k
  · exact le
  have l : 2^(k+1) ≤ 2^(shiftsUsed ps) := Nat.pow_le_pow_right (by decide) (by omega)
  have p : half*whole*2^k < (half-d)*whole*2^(k+1) := by
    rw [Nat.pow_succ,← Nat.mul_assoc, Nat.mul_comm _ 2,← Nat.mul_assoc, ← Nat.mul_assoc]
    exact Nat.mul_lt_mul_of_pos_right
      (Nat.mul_lt_mul_of_pos_right (by omega) (by decide)) (Nat.pow_pos (by decide))
  have r := Nat.le_trans b (Nat.mul_le_mul (Nat.mul_le_mul_left half h₁) fit)
  exact False.elim (Nat.not_le_of_lt p
    (Nat.le_trans (Nat.mul_le_mul_left _ l) r))

theorem encode (h : Bill whole ps x u d) (small : 2*d < half)
    (fit : u ≤ 2^k) :
    ∃ q z start rest, q < 2^(k+1) ∧ z < half ∧
      start < whole ∧ rest < 2^(shiftsUsed ps) ∧
      q*half = start*2^(shiftsUsed ps)+rest ∧ Replay start ps rest z := by
  obtain ⟨t,l,_⟩ := path h
  obtain ⟨q,z,a,b,lim,m⟩ := terminal t l
  exact ⟨q,z,a,b,Nat.lt_of_lt_of_le lim (Nat.pow_le_pow_right (by decide)
     (Nat.succ_le_succ (shifts_fit h small fit))),m⟩

def triangle : Nat → Nat
  | 0 => 0
  | n+1 => n+1+triangle n

theorem sum_steps (n : Nat) : 2*triangle n = n*(n+1) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [triangle,Nat.mul_add 2,Nat.mul_add 2,ih,Nat.mul_add (n+1),
      Nat.add_mul n 1 (n+1),Nat.one_mul,Nat.mul_one]
    omega

theorem small_masks (hn : n ≤ 32768) (hf : f ≤ 17408) :
    2*(triangle n+triangle f) < half := by
  rw [Nat.mul_add,sum_steps,sum_steps]
  exact Nat.lt_of_le_of_lt
    (Nat.add_le_add (Nat.mul_le_mul hn (Nat.succ_le_succ hn))
                    (Nat.mul_le_mul hf (Nat.succ_le_succ hf))) (by decide)

theorem small_equal (hn : n ≤ 32768) :
    2*(n*257) < half :=
  Nat.lt_of_le_of_lt (Nat.mul_le_mul_left 2 (Nat.mul_le_mul_right 257 hn)) (by decide)

end BatchCharge

/-! The cost of interleaving any number of independent sources is the
product of their sizes. The type order is pre-shared between both sides. -/
namespace BatchQueue
open BatchCount BatchInterval BatchCharge

inductive Item where
  | slice (lo hi total : Nat)
  | octet (v : Nat)

inductive Permit : List Item → Nat → Nat → Prop where
  | done : Permit [] 1 0
  | part {a b n u v d : Nat} {rest : List Item}
      (ab : a < b) (bn : b ≤ n) (hn : n < half)
      (eq : (b-a)*u = v*n) (ok : Permit rest v d) :
      Permit (.slice a b n :: rest) u (n+d)
  | byte {u d c : Nat} {rest : List Item} (hc : c < 256) (ok : Permit rest u d) :
      Permit (.octet c :: rest) (256*u) d

variable {u v d f w n i : Nat} {xs ys zs : List Item}

theorem positive (ok : Permit xs v d) : 0 < v := by
  induction ok with
  | done => decide
  | @part a b n u v d _ ab bn _ eq _ ih =>
    by_cases h : u = 0
    · have q := Nat.mul_pos ih (show 0 < n by omega)
      rw [h,Nat.mul_zero] at eq
      omega
    omega
  | byte _ _ ih => exact Nat.mul_pos (by decide) ih

inductive Weave : List Item → List Item → List Item → Prop where
  | nil : Weave [] [] []
  | left {t : Item} {xs ys zs : List Item} (r : Weave xs ys zs) :
      Weave (t::xs) ys (t::zs)
  | right {t : Item} {xs ys zs : List Item} (r : Weave xs ys zs) :
      Weave xs (t::ys) (t::zs)

theorem combine (mix : Weave xs ys zs) (a : Permit xs u d) (b : Permit ys v f) :
    Permit zs (u*v) (d+f) := by
  induction mix generalizing u v d f with
  | nil =>
    cases a
    cases b
    exact .done
  | left _ ih =>
    cases a with
    | part ab bn hn eq tail =>
      rw [Nat.add_assoc]
      apply Permit.part ab bn hn _ (ih tail b)
      rw [← Nat.mul_assoc,eq,Nat.mul_right_comm]
    | byte t tail =>
      rw [Nat.mul_assoc]
      exact .byte t (ih tail b)
  | right _ ih =>
    cases b with
    | part ab bn hn eq tail =>
      rw [Nat.add_left_comm]
      apply Permit.part ab bn hn _ (ih a tail)
      rw [Nat.mul_left_comm,eq,Nat.mul_assoc]
    | byte t tail =>
      rw [Nat.mul_left_comm]
      exact .byte t (ih a tail)

inductive Trace : Nat → List Item → List Move → Prop where
  | stop (w : Nat) : Trace w [] []
  | cut {w a b n s : Nat} {ts : List Item} {ps : List Move}
      (normal : Normal (bucket w a b n s).width)
      (rest : Trace (bucket w a b n s).width ts ps) :
      Trace w (.slice a b n :: ts) (bucket w a b n s :: ps)
  | raw {w c : Nat} {ts : List Item} {ps : List Move} (rest : Trace w ts ps) :
      Trace w (.octet c :: ts) (literal w c 8 :: ps)

theorem realize (ok : Permit xs u d) (hw : Normal w) :
    ∃ ps y, Trace w xs ps ∧ Bill w ps y u d := by
  induction ok generalizing w with
  | done => exact ⟨[],w,.stop _,.stop _ hw⟩
  | @part a b n u v d _ ab bn hn eq tail ih =>
    have hn0 : 0 < n := by omega
    obtain ⟨lo,hi⟩ := room hw hn0 hn ab bn
    obtain ⟨s,hs⟩ := shifts lo hi
    obtain ⟨ps,y,t,h⟩ := ih (w:=(bucket w a b n s).width) hs
    exact ⟨_,y,.cut hs t,.more (bucket_legal (Nat.le_of_lt ab) bn _ _)
      (positive tail) (charge ab hw.1 hn0 eq) h⟩
  | @byte u d c _ hc tail ih =>
    obtain ⟨ps,y,t,h⟩ := ih hw
    have hh := Bill.more (literal_legal (k:=8) hc w) (positive tail) (symbol w u 8 c) h
    rw [Nat.zero_add] at hh
    exact ⟨_,y,.raw t,hh⟩

theorem yes {n i : Nat} (h : i ≤ n) :
    (i+1)*choose (n+1) (i+1) = choose n i*(n+1) := by
  rw [choose.eq_3,Nat.mul_add,Nat.mul_comm (i+1),Nat.mul_comm (i+1),
    adjacent,Nat.mul_comm _ (choose n i),← Nat.mul_add,
    show i+1+(n-i)=n+1 by omega]

theorem no {n i : Nat} (h : i ≤ n) :
    (n+1-i)*choose (n+1) i = choose n i*(n+1) := by
  have e := yes (n:=n) (i:=n-i) (by omega)
  rw [← complement (show i ≤ n+1 by omega),show n+1-i = n-i+1 by omega,
      ← complement h]
  exact e

inductive Mask : Nat → Nat → List Item → Prop where
  | done : Mask 0 0 []
  | hit {n i : Nat} {xs : List Item} (tail : Mask n i xs) :
      Mask (n+1) (i+1) (.slice 0 (i+1) (n+1) :: xs)
  | skip {n i : Nat} {xs : List Item} (tail : Mask n i xs) :
      Mask (n+1) i (.slice i (n+1) (n+1) :: xs)

theorem allowed (h : Mask n i xs) : i ≤ n := by
  induction h <;> omega

theorem mask (h : Mask n i xs) (hn : n < half) :
    Permit xs (choose n i) (triangle n) := by
  induction h with
  | done => exact .done
  | hit tail ih =>
    have a := allowed tail
    rw [triangle]
    exact .part (by omega) (by omega) hn (by rw [Nat.sub_zero];exact yes a) (ih (by omega))
  | skip tail ih =>
    have a := allowed tail
    rw [triangle]
    exact .part (by omega) (Nat.le_refl _) hn (no a) (ih (by omega))

inductive Digits : Nat → List Item → Prop where
  | done : Digits 0 []
  | more {c n : Nat} {xs : List Item} (h : c < 257) (tail : Digits n xs) :
      Digits (n+1) (.slice c (c+1) 257 :: xs)

theorem digits (h : Digits n xs) : Permit xs (257^n) (n*257) := by
  induction h with
  | done => exact .done
  | @more c n _ ht _ ih =>
    rw [Nat.pow_succ,Nat.succ_mul,Nat.add_comm (n*257)]
    refine Permit.part (Nat.lt_succ_self c) ht (by decide) ?_ ih
    rw [show c.succ-c = 1 by omega,Nat.one_mul]

inductive Octets : Nat → List Item → Prop where
  | done : Octets 0 []
  | more {c n : Nat} {xs : List Item} (h : c < 256) (tail : Octets n xs) :
      Octets (n+1) (.octet c :: xs)

theorem octets (h : Octets n xs) : Permit xs (2^(8*n)) 0 := by
  induction h with
  | done => exact .done
  | more ht _ ih =>
    rw [Nat.mul_succ,Nat.add_comm,Nat.pow_add]
    exact .byte ht ih

end BatchQueue

/-! Frame the four nonempty cases. The finite model records field order
as two quota masks interleaved with payload octets, or as full 257-way
labels interleaved with root octets. No order-specific gain is assumed. -/
namespace BatchOpening
open BatchCount BatchInterval BatchCharge BatchQueue BatchMass BatchEstimate BatchSize
open BatchIdentify

def Fits (xs : List Item) (headBits bits : Nat) : Prop :=
  ∃ ps q z x r, Trace whole xs ps ∧ headBits+1+shiftsUsed ps ≤ bits ∧
    q < 2^(shiftsUsed ps+1) ∧ z < half ∧ x < whole ∧
    r < 2^(shiftsUsed ps) ∧ q*half = x*2^(shiftsUsed ps)+r ∧ Replay x ps r z

structure Frame (n f i j headBits bits : Nat) (xs : List Item) : Prop where
  size : Format n f i j bits
  read : Fits xs headBits bits

variable {n f i j d u v m h b g k : Nat}
variable {xs ys zs cs ts : List Item}

theorem supply (t : Permit xs m d) (small : 2*d < half)
    (room : m ≤ 2^g) (head : h+1+g ≤ b) : Fits xs h b := by
  obtain ⟨ps,w,tr,bill⟩ := realize t (w:=whole) (by unfold Normal; decide)
  obtain ⟨p,hw⟩ := path bill
  have c := shifts_fit bill small room
  obtain ⟨q,z,a,r,ok⟩ := terminal p hw.1
  exact ⟨ps,q,z,a,r,tr,by omega,ok⟩

def count (n f i j : Nat) :=
  choose n i * choose f j * 2^(8*i+256*j)

inductive Interleaved (n f i j : Nat) : List Item → Prop where
  | make {xs ys zs cs ts : List Item} (labels : Mask n i xs) (roots : Mask f j ys)
      (literals : Octets (i+32*j) zs) (shapes : Weave xs ys cs)
      (all : Weave cs zs ts) : Interleaved n f i j ts

theorem price (packet : Interleaved n f i j ts)
    (hn : n ≤ 32768) (hf : f ≤ 17408) :
    Permit ts (count n f i j) (triangle n+triangle f) := by
  cases packet with
  | make x y z w t =>
    have a := mask x (by unfold half;omega)
    have b := mask y (by unfold half;omega)
    have q := BatchQueue.combine t (BatchQueue.combine w a b) (octets z)
    rw [Nat.add_zero,show 8*(i+32*j) = 8*i+256*j by omega] at q
    exact q

theorem roots (packet : Interleaved n f 0 j ts)
    (hn : n ≤ 32768) (hf : f ≤ 17408) (hj : j < f) (g : Cost (choose f j) u) :
    Frame n f 0 j 6 (7+(u+256*j)) ts := by
  refine ⟨.roots j u hj g, supply (price packet hn hf) (small_masks hn hf)
    (g:=u+256*j) ?_ (Nat.le_refl _)⟩
  simp only [count,choose,Nat.one_mul,Nat.mul_zero,Nat.zero_add]
  rw [Nat.pow_add 2 u]
  exact Nat.mul_le_mul_right _ g.1

theorem labels (packet : Interleaved n f i f ts)
    (hn : n ≤ 32768) (hf : f ≤ 17408) (cut : 257*i ≤ 256*n)
    (g : Cost (choose n i) u) :
    Frame n f i f 6 (7+(u+8*i)+256*f) ts := by
  refine ⟨.labels i u cut g, supply (price packet hn hf) (small_masks hn hf)
    (g:=u+(8*i+256*f)) ?_ (by omega)⟩
  unfold count
  rw [diagonal,Nat.mul_one,Nat.pow_add 2 u]
  exact Nat.mul_le_mul_right _ g.1

theorem mixed (packet : Interleaved n f (i+1) j ts)
    (hn : n ≤ 32768) (hf : f ≤ 17408) (hj : j < f)
    (a : Cost (choose n (i+1)) u) (c : Cost (choose f j) v) :
    Frame n f (i+1) j 36 (37+(v+256*j)+(u+8*(i+1))) ts := by
  refine ⟨.mixed i j u v hj a c, supply (price packet hn hf) (small_masks hn hf)
    (g:=u+v+(8*(i+1)+256*j)) ?_ (by omega)⟩
  unfold count
  rw [Nat.pow_add 2 (u+v),Nat.pow_add 2 u]
  exact Nat.mul_le_mul_right _ (Nat.mul_le_mul a.1 c.1)

theorem dense (l : Digits n xs) (r : Octets (32*f) ys) (w : Weave xs ys ts)
    (hn : n ≤ 32768) (cut : 256*n < 257*i) (a : Cost (257^n) u) :
    Frame n f i f 2 (3+u+256*f) ts := by
  have t := BatchQueue.combine w (digits l) (octets r)
  rw [Nat.add_zero,show 8*(32*f) = 256*f by omega] at t
  refine ⟨.all i u cut a,supply t (small_equal hn) (g:=u+256*f) ?_ (by omega)⟩
  rw [Nat.pow_add]
  exact Nat.mul_le_mul_right _ a.1

/-- Every nonempty case has both guarantees, relative to the complete
byte ball for the count budget and to the full shared proof. -/
theorem within_one {r len : Nat} (model : Frame (32*r) f i j h b xs)
    (hr : 1 ≤ r) (lim : r ≤ 1024) (hf : f ≤ 17408) (hi : i ≤ 32*r) (hj : j ≤ f)
    (hk : i+j ≤ k) (room : volume (32*r) f k ≤ ball len) :
    Fits xs h b ∧ bytes b ≤ len+1 ∧ bytes b ≤ 33*r+32*f :=
  ⟨model.read, near model.size (by omega) hf hi hj hk room, cap model.size hr lim hf hi hj⟩

theorem empty {r f len : Nat} : bytes 0 ≤ len+1 ∧ bytes 0 ≤ 33*r+32*f := by
  unfold bytes
  omega

theorem mixed_header {i j : Nat} (hi : i < 32768) (hj : j < 17408) :
    let t := 47*2^30 + i*2^15 + j
    t < 2^36 ∧ t/2^30 = 47 ∧ t/2^15%2^15=i ∧ t%2^15=j ∧ t/2^34 < 3 := by
  dsimp
  omega

theorem pure_header {c : Nat} :
    c%47 < 47 ∧ c%47/16 < 3 := by omega

end BatchOpening

/-! A shape is the union of the requested paths with one terminal for
each missing child. For a subtree of height d, record the number of
requested packets r, omitted sibling roots f, and the sum of the first
divergence heights of consecutive requests in increasing order. -/
namespace BatchTree
open BatchCount

inductive Shape : Nat → Nat → Nat → Nat → Prop where
  | skip (d : Nat) : Shape d 0 1 0
  | take : Shape 0 1 0 0
  | fork {d a b x y p q : Nat} (live : 0 < a+b)
      (l : Shape d a x p) (r : Shape d b y q) :
      Shape (d+1) (a+b) (x+y) (p+q+if a=0 ∨ b=0 then 0 else d+1)

def inner (d r : Nat) := sum (fun l => min (2^l) r) d

variable {d a b r f g t : Nat}

theorem split_cap (d r : Nat) :
    inner (d+1) r = min 1 r + sum (fun l => min (2^l*2) r) d := by
  rw [inner,head]
  simp only [Nat.pow_zero,Nat.pow_succ]

theorem empty (d : Nat) : inner d 0 = 0 := by
  induction d with
  | zero => rfl
  | succ d ih =>
    unfold inner at *
    rw [sum.eq_2,ih]
    simp

theorem fork_le (d a b : Nat) (h : 0 < a+b) :
    1+inner d a+inner d b ≤ inner (d+1) (a+b) := by
  rw [split_cap,Nat.min_eq_left h,Nat.add_assoc,inner,inner,← add]
  apply Nat.add_le_add_left
  apply pointwise
  intro i _
  omega

theorem fork_eq (d a b : Nat) (h : 0 < a+b) (near : a ≤ b) (far : b ≤ a+1) :
    1+inner d a+inner d b = inner (d+1) (a+b) := by
  rw [split_cap,Nat.min_eq_left h,Nat.add_assoc,inner,inner,← add]
  congr 1
  apply same
  intro i _
  omega

theorem limit (s : Shape d r f t) : r+f ≤ inner d r+1 := by
  induction s with
  | skip d => rw [empty]; exact Nat.le_refl _
  | take => exact Nat.le_refl _
  | @fork d a b x y p q h _ _ il ir =>
    have z := fork_le d a b h
    omega

theorem sharp (d r : Nat) (h : r ≤ 2^d) :
    ∃ f t, Shape d r f t ∧ r+f = inner d r+1 := by
  induction d generalizing r with
  | zero =>
    have z : r = 0 ∨ r = 1 := by simp at h;omega
    rcases z with rfl|rfl
    · exact ⟨_,_,.skip _,rfl⟩
    · exact ⟨_,_,.take,rfl⟩
  | succ d ih =>
    by_cases z : r = 0
    · subst r
      exact ⟨_,_,.skip _,by rw [empty]⟩
    rw [Nat.pow_succ] at h
    let a := r/2
    let b := r-a
    have e : a+b = r := by unfold b a;omega
    obtain ⟨x,p,l,il⟩ := ih a (by unfold a;omega)
    obtain ⟨y,q,u,ir⟩ := ih b (by unfold b a;omega)
    have live : 0 < a+b := by omega
    have cap := fork_eq d a b live (by unfold b a;omega) (by unfold b a;omega)
    rw [← e]
    exact ⟨_,_,.fork live l u,by omega⟩

theorem adjacent_sum (s : Shape d r f t) :
    (r = 0 ∧ f = 1 ∧ t = 0) ∨ (0 < r ∧ f+2*r = d+t+2) := by
  induction s with
  | skip _ => left; omega
  | take => right;omega
  | fork _ _ _ ih jh => right;split <;> omega

theorem cap (s : Shape 27 r f t) (hr : r ≤ 1024) : f ≤ 17408 := by
  have h := limit s
  have c : inner 27 r ≤ 2047+16*r := by
    unfold inner
    have u : 27 = 11+16 := by decide
    rw [u,split]
    apply Nat.add_le_add
    · have eq : sum (fun j => 2^j) 11 = 2047 := by decide
      rw [← eq]
      exact pointwise (by intro j _;exact Nat.min_le_left _ _)
    · have flat (i : Nat) : sum (fun _ => r) i = i*r := by
        induction i with
        | zero => simp [sum]
        | succ i ih => rw [sum,ih,Nat.succ_mul]
      rw [← flat]
      exact pointwise (by intro j _;exact Nat.min_le_right _ _)
  omega

theorem last : ∃ t, Shape 27 1024 17408 t := by
  obtain ⟨f,t,h,eq⟩ := sharp 27 1024 (by decide)
  have e : inner 27 1024 = 18431 := by decide
  have y : f = 17408 := by omega
  exact ⟨t,y ▸ h⟩

theorem xor_height {p q d : Nat} (same : p/2^(d+1) = q/2^(d+1))
    (different : p/2^d ≠ q/2^d) :
    (p ^^^ q).log2+1 = d+1 := by
  have high : (p ^^^ q) >>> (d+1) = 0 := by
    rw [Nat.shiftRight_xor_distrib,Nat.shiftRight_eq_div_pow,
        Nat.shiftRight_eq_div_pow,same,Nat.xor_self]
  have low : (p ^^^ q) >>> d ≠ 0 := by
    rw [Nat.shiftRight_xor_distrib,Nat.shiftRight_eq_div_pow,Nat.shiftRight_eq_div_pow]
    intro h
    apply different
    have eq := congrArg (fun x => x ^^^ (q/2^d)) h
    simpa [Nat.xor_assoc] using eq
  rw [Nat.shiftRight_eq_div_pow] at high low
  have z : p ^^^ q ≠ 0 := by intro e;apply low;rw [e,Nat.zero_div]
  have a : p ^^^ q < 2^(d+1) := by
    have f := (Nat.div_lt_iff_lt_mul (by exact Nat.pow_pos (by decide) : 0 < 2^(d+1))).mp
      (show (p ^^^ q)/2^(d+1) < 1 by omega)
    simpa using f
  have b : 2^d ≤ p ^^^ q := Nat.le_of_not_lt (by intro t;exact low (Nat.div_eq_of_lt t))
  have m := (Nat.le_log2 z).mpr b
  have n : ¬ d+1 ≤ (p ^^^ q).log2 := by
    intro t
    exact Nat.not_le_of_lt a ((Nat.le_log2 z).mp t)
  omega

end BatchTree

/-! The smallest shape is attained by an initial segment of packets.
The complement is tiled by one power of two per set bit. -/
namespace BatchTree

def ones (n : Nat) : Nat :=
  if n = 0 then 0 else n%2+ones (n/2)
termination_by n
decreasing_by omega

theorem oz : ones 0 = 0 := by rw [ones];simp

theorem low (n : Nat) : ones n = n%2+ones (n/2) := by
  by_cases h : n = 0
  · subst n; simp
  · rw [ones,if_neg h]

theorem carry (x y c : Nat) (h : c ≤ 1) :
    ones (x+y+c) ≤ ones x + ones y + c := by
  by_cases z : x+y = 0
  · have p : c = 0 ∨ c = 1 := by omega
    rw [show x = 0 by omega,show y = 0 by omega]
    rcases p with rfl|rfl <;> simp [oz,show ones 1 = 1 by rw [low];simp [oz]]
  let b := (x%2+y%2+c)/2
  have a := carry (x/2) (y/2) b (by unfold b;omega)
  have eq : (x+y+c)/2 = x/2+y/2+b := by unfold b;omega
  rw [low (x+y+c),low x,low y,eq]
  unfold b at *
  omega
termination_by x+y
decreasing_by omega

theorem offset (d n : Nat) (h : n < 2^d) :
    ones (2^d+n) = 1+ones n := by
  induction d generalizing n with
  | zero =>
    rw [show n = 0 by simp at h;omega]
    simp [oz,show ones 1 = 1 by rw [low];simp [oz]]
  | succ d ih =>
    rw [Nat.pow_succ] at h ⊢
    rw [low (2^d*2+n),low n, show (2^d*2+n)/2 = 2^d+n/2 by omega, ih _ (by omega)]
    omega

theorem power (d : Nat) : ones (2^d) = 1 := by
  simpa [oz] using offset d 0 (Nat.pow_pos (by decide))

variable {d r f t : Nat}

theorem smallest (h : Shape d r f t) : r ≤ 2^d ∧ ones (2^d-r) ≤ f := by
  induction h with
  | skip d => simp [power]
  | take => simp [oz]
  | @fork d a b f g p q _ _ _ ih jh =>
    have z := carry (2^d-a) (2^d-b) 0 (by decide)
    simp only [Nat.add_zero] at z
    rw [Nat.pow_succ,show 2^d*2-(a+b)=2^d-a+(2^d-b) by omega]
    omega

theorem consecutive (d r : Nat) (h : r ≤ 2^d) :
    ∃ t, Shape d r (ones (2^d-r)) t := by
  induction d generalizing r with
  | zero =>
    have p : r = 0 ∨ r = 1 := by simp at h;omega
    rcases p with rfl|rfl
    · rw [Nat.sub_zero,power];exact ⟨_,.skip 0⟩
    · rw [show 2^0-1=0 by decide,oz];exact ⟨_,.take⟩
  | succ d ih =>
    by_cases empty : r = 0
    · rw [empty,Nat.sub_zero,power]
      exact ⟨_,.skip _⟩
    rw [Nat.pow_succ] at h ⊢
    by_cases le : r ≤ 2^d
    · obtain ⟨t,l⟩ := ih r le
      have w := Shape.fork (by omega : 0 < r+0) l (.skip d)
      rw [show 2^d*2-r=2^d+(2^d-r) by omega,offset _ _ (by omega),Nat.add_comm 1]
      exact ⟨_,w⟩
    · obtain ⟨p,l⟩ := ih (2^d) (Nat.le_refl _)
      obtain ⟨q,y⟩ := ih (r-2^d) (by omega)
      have w := Shape.fork (by omega : 0 < 2^d+(r-2^d)) l y
      rw [Nat.sub_self,oz,Nat.zero_add,show 2^d+(r-2^d)=r by omega,
        show 2^d-(r-2^d)=2^d*2-r by omega] at w
      exact ⟨_,w⟩

end BatchTree

/-! A counting converse for arbitrary lossless encoders. Lists here are
finite mathematical enumerations only, never implementation tables. -/
namespace BatchList
open BatchCount BatchMass BatchSize

variable {α β γ : Type}

def product (f : α → β → γ) (a : List α) (b : List β) : List γ :=
  a.flatMap (fun x => b.map (f x))

theorem length (f : α → β → γ) (a : List α) (b : List β) :
    (product f a b).length = a.length*b.length := by
  induction a with
  | nil => simp [product]
  | cons x xs ih =>
    unfold product at *
    rw [List.flatMap_cons,List.length_append, List.length_map,ih,
      List.length_cons,Nat.succ_mul,Nat.add_comm]

theorem member {f : α → β → γ} {a : List α} {b : List β} {z : γ} :
    z ∈ product f a b ↔ ∃ x ∈ a, ∃ y ∈ b, f x y = z := by
  simp only [product,List.mem_flatMap,List.mem_map]

theorem distinct_map {a : List α} {f : α → β} (ha : a.Nodup)
    (h : ∀ x ∈ a, ∀ y ∈ a, f x = f y → x = y) : (a.map f).Nodup := by
  unfold List.Nodup at *
  apply List.pairwise_map.mpr
  exact List.Pairwise.imp_of_mem (fun hx hy e eq => e (h _ hx _ hy eq)) ha

theorem distinct {f : α → β → γ} {a : List α} {b : List β} (ha : a.Nodup) (hb : b.Nodup)
    (h : ∀ x y u v, f x y = f u v → x=u ∧ y=v) : (product f a b).Nodup := by
  induction a with
  | nil => simp [product]
  | cons x xs ih =>
    rw [List.nodup_cons] at ha
    change ((b.map (f x)) ++ product f xs b).Nodup
    rw [List.nodup_append]
    refine ⟨distinct_map hb (fun _ _ _ _ e => (h _ _ _ _ e).2),ih ha.2,?_⟩
    intro u hu v hv eq
    obtain ⟨y,_,rfl⟩ := List.mem_map.mp hu
    obtain ⟨w,hw,z,_,rfl⟩ := member.mp hv
    have e := (h _ _ _ _ eq).1
    exact ha.1 (e.symm ▸ hw)

def concat (n : Nat) (f : Nat → List α) := (List.range n).flatMap f

theorem pieces {n : Nat} {f : Nat → List α} {x : α} :
    x ∈ concat n f ↔ ∃ i, i < n ∧ x ∈ f i := by
  simp only [concat,List.mem_flatMap,List.mem_range]

theorem append_group (n : Nat) (f : Nat → List α) :
    concat (n+1) f = concat n f ++ f n := by
  simp [concat,List.range_succ]

theorem size (n : Nat) (f : Nat → List α) :
    (concat n f).length = sum (fun i => (f i).length) n := by
  induction n with
  | zero => simp [concat,sum]
  | succ n ih => rw [append_group,List.length_append, ih, sum.eq_2]

theorem disjoint (n : Nat) (f : Nat → List α) (g : α → Nat)
    (hd : ∀ i, (f i).Nodup) (tag : ∀ i, ∀ x ∈ f i, g x = i) :
    (concat n f).Nodup := by
  induction n with
  | zero => simp [concat]
  | succ n ih =>
    rw [append_group,List.nodup_append]
    refine ⟨ih,hd n,?_⟩
    intro x hx y hy e
    obtain ⟨i,hi,m⟩ := pieces.mp hx
    have a := tag i x m
    have b := tag n y hy
    rw [e,b] at a
    omega

abbrev Word := List Nat

def nz : Word → Nat
  | [] => 0
  | 0::ys => nz ys
  | (_+1)::ys => nz ys+1

def words (b : Nat) : Nat → Nat → List Word
  | 0,0 => [[]]
  | 0,_+1 => []
  | n+1,0 => (words b n 0).map (List.cons 0)
  | n+1,k+1 => (words b n (k+1)).map (List.cons 0) ++
      product (fun x ys => (x+1)::ys) (List.range b) (words b n k)

theorem tally (n b i : Nat) : (words b n i).length = wt n b i := by
  induction n generalizing i with
  | zero => cases i <;> simp [words,wt,choose]
  | succ n ih =>
    cases i with
    | zero => rw [words,List.length_map,ih]; simp [wt,choose]
    | succ i =>
      rw [words,List.length_append,List.length_map,length,List.length_range,ih,ih]
      unfold wt
      rw [choose.eq_3,Nat.add_mul,Nat.pow_succ,Nat.add_comm]
      ac_rfl

theorem separate (n b i : Nat) : (words b n i).Nodup := by
  induction n generalizing i with
  | zero => cases i <;> simp [words]
  | succ n ih =>
    cases i with
    | zero =>
      rw [words]
      exact distinct_map (ih _) (by intro x _ y _ e;exact (List.cons.inj e).2)
    | succ i =>
      rw [words,List.nodup_append]
      refine ⟨distinct_map (ih _) (by intro x _ y _ e;exact (List.cons.inj e).2),
        distinct List.nodup_range (ih _) (by simp),?_⟩
      intro x hx y hy
      obtain ⟨_,_,rfl⟩ := List.mem_map.mp hx
      obtain ⟨_,_,_,_,rfl⟩ := member.mp hy
      simp

theorem word_mem (n b i : Nat) (xs : Word) :
    xs ∈ words b n i ↔ xs.length = n ∧ nz xs = i ∧ ∀ t ∈ xs, t ≤ b := by
  induction n generalizing i xs with
  | zero => cases i <;> cases xs <;> simp [words,nz]
  | succ n ih =>
    cases xs with
    | nil => cases i <;> simp [words,member]
    | cons x xs =>
      cases x <;> cases i <;>
        simp [words,member,nz,List.mem_range,ih,Nat.succ_le_iff] <;>
        grind

def sparse (b n k : Nat) := concat (min n k+1) (words b n)

theorem sparse_size (b n k : Nat) :
    (sparse b n k).length = sum (wt n b) (min n k+1) := by
  rw [sparse,size]
  exact same (by intro i _;exact tally _ _ _)

theorem sparse_distinct (b n k : Nat) : (sparse b n k).Nodup :=
  disjoint _ _ nz (separate n b) (fun i x hx => ((word_mem n b i x).mp hx).2.1)

end BatchList

/-! Compare with any byte representation that identifies the original
tuple on an occupancy class. No equal-length or prefix assumption. -/
namespace BatchLower
open BatchCount BatchSize BatchMass BatchList BatchOpening BatchIdentify

abbrev Data := Word × Word

def group (n f k j : Nat) :=
  product Prod.mk (words alphabet f j) (sparse 256 n (k-j))

def domain (n f k : Nat) := concat (min f k+1) (group n f k)

def Valid (n f k : Nat) (x : Data) :=
  x.1.length = f ∧ x.2.length = n ∧
  (∀ v ∈ x.1, v ≤ alphabet) ∧ (∀ v ∈ x.2, v ≤ 256) ∧
  nz x.1 + nz x.2 ≤ k

def ByteString (b : Nat) (x : Word) := x.length ≤ b ∧ ∀ v ∈ x, v < 256

theorem card (n f k : Nat) : (domain n f k).length = volume n f k := by
  rw [domain,size,volume]
  apply same
  intro j _
  exact (BatchList.length Prod.mk _ _).trans (by rw [tally,sparse_size])

theorem distinct_data (n f k : Nat) : (domain n f k).Nodup := by
  apply disjoint _ _ (fun x => nz x.1)
  · intro j
    exact distinct (separate _ _ _) (sparse_distinct _ _ _) (by simp)
  · intro j x hx
    obtain ⟨a,ha,c,_,rfl⟩ := member.mp hx
    exact ((word_mem _ _ _ _).mp ha).2.1

theorem bounded {n f k : Nat} {x : Data} (h : x ∈ domain n f k) :
    Valid n f k x := by
  obtain ⟨j,hj,t⟩ := pieces.mp h
  obtain ⟨a,ha,c,hc,rfl⟩ := member.mp t
  obtain ⟨i,hi,q⟩ := pieces.mp hc
  obtain ⟨l,e,u⟩ := (word_mem _ _ _ _).mp ha
  obtain ⟨m,w,r⟩ := (word_mem _ _ _ _).mp q
  exact ⟨l,m,u,r,by dsimp;omega⟩

theorem nz_le (x : Word) : nz x ≤ x.length := by
  induction x with
  | nil => exact Nat.le_refl _
  | cons v x ih =>
    cases v <;> simp [nz] <;> omega

theorem all_data {n f k : Nat} {x : Data} (h : Valid n f k x) :
    x ∈ domain n f k := by
  obtain ⟨l,m,u,r,a⟩ := h
  have l1 := nz_le x.1
  have l2 := nz_le x.2
  apply pieces.mpr
  refine ⟨nz x.1,by omega,?_⟩
  apply member.mpr
  refine ⟨x.1,(word_mem _ _ _ _).mpr ⟨l,rfl,u⟩,x.2,?_,rfl⟩
  apply pieces.mpr
  exact ⟨nz x.2,by omega,(word_mem _ _ _ _).mpr ⟨m,rfl,r⟩⟩

def wires : Nat → List Word
  | 0 => [[]]
  | b+1 => [] :: product List.cons (List.range 256) (wires b)

theorem wire_count (b : Nat) : (wires b).length = ball b := by
  induction b with
  | zero => rfl
  | succ b ih =>
    rw [wires,List.length_cons,BatchList.length,List.length_range,ih,ball]

theorem wire_mem {b : Nat} {x : Word} (h : ByteString b x) : x ∈ wires b := by
  induction b generalizing x with
  | zero =>
    have e := h.1
    cases x <;> simp_all [wires]
  | succ b ih =>
    rw [wires]
    cases x with
    | nil => exact List.mem_cons_self
    | cons a x =>
      obtain ⟨l,f⟩ := h
      apply List.mem_cons_of_mem
      apply member.mpr
      exact ⟨a,List.mem_range.mpr (f _ List.mem_cons_self),x,ih
        ⟨Nat.le_of_succ_le_succ l,fun v hv => f v (List.mem_cons_of_mem _ hv)⟩,rfl⟩

variable {n f k b m i j r h : Nat}

theorem lower (put : Data → Word) (get : Word → Data)
    (other : ∀ x, Valid n f k x → ByteString b (put x) ∧ get (put x) = x) :
    volume n f k ≤ ball b := by
  have one : ((domain n f k).map put).Nodup := by
    apply distinct_map (distinct_data _ _ _)
    intro a ha c hc eq
    have x := (other _ (bounded ha)).2
    have y := (other _ (bounded hc)).2
    exact x.symm.trans ((congrArg get eq).trans y)
  have sub : ((domain n f k).map put) ⊆ wires b := by
    intro x hx
    obtain ⟨z,hz,rfl⟩ := List.mem_map.mp hx
    exact wire_mem (other _ (bounded hz)).1
  have t := one.length_le_of_subset sub
  rw [List.length_map,card,wire_count] at t
  exact t

/-- A single encoder need not know the occupancy budget k.
The competing byte encoder is free to use that budget. -/
theorem any_competitor {xs : List BatchQueue.Item} {t : Nat}
    (shape : BatchTree.Shape 27 r f t) (hr : 0 < r) (lim : r ≤ 1024)
    (fmt : Frame (32*r) f i j h m xs) (hi : i ≤ 32*r) (hj : j ≤ f) (hk : i+j ≤ k)
    (put : Data → Word) (get : Word → Data)
    (other : ∀ x, Valid (32*r) f k x → ByteString b (put x) ∧ get (put x) = x) :
    Fits xs h m ∧ bytes m ≤ b+1 ∧ bytes m ≤ 33*r+32*f :=
  within_one fmt hr lim (BatchTree.cap shape lim) hi hj hk (lower put get other)

end BatchLower

/-! Certify large optimal sizes with a single row of the exact sum.
The certificate is optional. If either comparison is inconclusive,
the evaluator reports no size. -/
namespace BatchCertificate
open BatchCount BatchMass BatchSize BatchEstimate BatchIdentify
set_option maxRecDepth 4096

def R := 2^160
def W := 2^217

def line (n f k j : Nat) :=
  wt f alphabet j * sum (wt n 256) (min n (k-j)+1)

def main (n f k : Nat) :=
  let j := min f k
  choose f j * sum (wt n 256) (min n (k-j)+1)

def estimate (n f k : Nat) := 2^(256*min f k) * main n f k

variable {n f k i j u v : Nat}

theorem zero_step (hj : j < f) (hf : f ≤ 17408) :
    wt f alphabet j * W ≤ wt f alphabet (j+1) := by
  apply Nat.le_of_mul_le_mul_right _ (show 0 < f by omega)
  rw [Nat.mul_assoc]
  refine Nat.le_trans (Nat.mul_le_mul_left _ ?_) (jump _ _ _ hj)
  exact Nat.le_trans (Nat.mul_le_mul_left _ hf) (by decide)

theorem small_cell (hj : j < min f k) (hi : i ≤ min n (k-j))
    (hn : n ≤ 32768) (hf : f ≤ 17408) :
    cell n f i j * W ≤ volume n f k := by
  cases i with
  | zero =>
    have t := included (Nat.zero_le n) (show j+1 ≤ f by omega)
      (show 0+(j+1) ≤ k by omega)
    unfold cell at t ⊢
    rw [show wt n 256 0 = 1 by simp [wt,choose],Nat.mul_one] at t ⊢
    exact Nat.le_trans (zero_step (by omega) hf) t
  | succ i => exact trade (by omega) (by omega) (by omega) hn hf

theorem sum_bound {g : Nat → Nat} (h : ∀ i, i < k → g i*W ≤ v) :
    sum g k*W ≤ k*v := by
  induction k with
  | zero => simp [sum]
  | succ k ih =>
    rw [sum,Nat.add_mul,Nat.succ_mul]
    exact Nat.add_le_add (ih (by intro i t;exact h i (by omega))) (h _ (by omega))

theorem small_row (hj : j < min f k) (hn : n ≤ 32768) (hf : f ≤ 17408) :
    line n f k j*W ≤ (n+1)*volume n f k := by
  have p := sum_bound (g:=fun i => cell n f i j) (v:=volume n f k)
    (k:=min n (k-j)+1)
    (by intro i h;exact small_cell hj (by omega) hn hf)
  have e : sum (fun i => cell n f i j) (min n (k-j)+1) = line n f k j := by
    unfold line
    rw [Nat.mul_comm, ← mul]
    exact same (by intro i _;unfold cell;rw [Nat.mul_comm])
  rw [e] at p
  exact Nat.le_trans p (Nat.mul_le_mul_right _ (by omega))

theorem cutoff (hn : n ≤ 32768) (hf : f ≤ 17408) (k : Nat) :
    sum (line n f k) (min f k) * R ≤ volume n f k := by
  have e := sum_bound (g:=line n f k) (k:=min f k)
    (fun _ h => small_row h hn hf)
  have c : min f k * (n+1) * R ≤ W := by
    exact Nat.le_trans (Nat.mul_le_mul_right _
      (Nat.mul_le_mul (Nat.le_trans (Nat.min_le_left f k) hf) (Nat.succ_le_succ hn))) (by decide)
  apply Nat.le_of_mul_le_mul_right _ (show 0 < W by decide)
  calc
    _ = sum (line n f k) (min f k) * W * R := by ac_rfl
    _ ≤ _ := Nat.mul_le_mul_right R e
    _ = volume n f k * (min f k * (n+1) * R) := by ac_rfl
    _ ≤ _ := Nat.mul_le_mul_left _ c

theorem decompose (n f k : Nat) :
    volume n f k = sum (line n f k) (min f k) + line n f k (min f k) := by
  change sum (line n f k) (min f k+1) = _
  rw [sum]

theorem reserve (h : j ≤ 17408) : (R-1) * 2^(256*j) ≤ R * alphabet^j := by
  have t := power_loss alphabet j
  rw [show alphabet+1 = 2^256 by decide] at t
  have m : R*j ≤ 2^256 := Nat.le_trans (Nat.mul_le_mul_left R h) (by decide)
  have a : (R-1)*2^256 ≤ R*(2^256-j) := by
    rw [Nat.sub_mul,Nat.one_mul,Nat.mul_sub]
    exact Nat.sub_le_sub_left m _
  apply Nat.le_of_mul_le_mul_right _ (show 0 < 2^256 by decide)
  rw [Nat.pow_mul]
  calc
    _ = (R-1)*2^256*(2^256)^j := by ac_rfl
    _ ≤ _ := Nat.mul_le_mul_right _ a
    _ = R*((2^256-j)*(2^256)^j) := by ac_rfl
    _ ≤ _ := Nat.mul_le_mul_left _ t
    _ = _ := by ac_rfl

theorem main_row (n f k : Nat) :
    line n f k (min f k) = alphabet^(min f k) * main n f k := by
  unfold line main wt
  dsimp only
  ac_rfl

theorem bounds (hn : n ≤ 32768) (hf : f ≤ 17408) (k : Nat) :
    (R-1)*estimate n f k ≤ R*volume n f k ∧
    (R-1)*volume n f k ≤ R*estimate n f k := by
  have r := reserve (Nat.le_trans (Nat.min_le_left f k) hf)
  have a := cutoff hn hf k
  have b := decompose n f k
  have p : line n f k (min f k) ≤ estimate n f k := by
    rw [main_row, estimate,Nat.pow_mul]
    exact Nat.mul_le_mul_right _ (Nat.pow_le_pow_left (by unfold alphabet;omega) _)
  constructor
  · rw [estimate, ← Nat.mul_assoc]
    refine Nat.le_trans (Nat.mul_le_mul_right _ r) ?_
    rw [Nat.mul_assoc,← main_row]
    exact Nat.mul_le_mul_left _ (by omega)
  · rw [Nat.sub_mul,Nat.one_mul]
    have z : R * volume n f k = sum (line n f k) (min f k) * R +
         R * line n f k (min f k) := by rw [b,Nat.mul_add,Nat.mul_comm R (sum _ _)]
    have d := Nat.mul_le_mul_left R p
    omega

def Minimum (v b : Nat) := v ≤ ball b ∧ ∀ a, a < b → ball a < v

theorem edge {b : Nat} (low : 2^(8*b) ≤ v*255) (up : v*255 < 256*2^(8*b)) :
    Minimum v b := by
  have h := byte_ball b
  constructor
  · omega
  · intro a ht
    have p := byte_ball a
    have w := Nat.pow_le_pow_right (by decide : 0 < 2) (show 8*a+8 ≤ 8*b by omega)
    rw [Nat.pow_add] at w
    omega

theorem accept {b : Nat} (hn : n ≤ 32768) (hf : f ≤ 17408)
    (lo : R*2^(8*b) ≤ 255*(R-1)*main n f k)
    (up : 255*R*main n f k < 256*(R-1)*2^(8*b)) :
    Minimum (volume n f k) (32*min f k+b) := by
  have ⟨l,u⟩ := bounds hn hf k
  let p := 2^(256*min f k)
  have hp : 0 < p := Nat.pow_pos (by decide)
  have e : 2^(8*(32*min f k+b)) = p*2^(8*b) := by
    rw [show 8*(32*min f k+b) = 256*min f k+8*b by omega,Nat.pow_add]
  apply edge
  · apply Nat.le_of_mul_le_mul_left _ (show 0 < R by decide)
    rw [e]
    calc
      _ = p*(R*2^(8*b)) := by ac_rfl
      _ ≤ _ := Nat.mul_le_mul_left p lo
      _ = 255*((R-1)*estimate n f k) := by unfold estimate p;ac_rfl
      _ ≤ _ := Nat.mul_le_mul_left 255 l
      _ = _ := by ac_rfl
  · apply Nat.lt_of_mul_lt_mul_left (a:=R-1)
    rw [e]
    calc
      _ = 255*((R-1)*volume n f k) := by ac_rfl
      _ ≤ _ := Nat.mul_le_mul_left 255 u
      _ = p*(255*R*main n f k) := by unfold estimate p;ac_rfl
      _ < _ := Nat.mul_lt_mul_of_pos_left up hp
      _ = _ := by ac_rfl

/-- Mixed cases can be omitted when maximizing if the other cases
reach the minimum. The evaluator checks that last condition explicitly. -/
theorem mixed_below {b : Nat} (hn : n ≤ 32768) (hf : f ≤ 17408)
    (hj : j < f) (hi : i+1 ≤ n) (hk : i+1+j ≤ k) (fit : volume n f k ≤ ball b)
    (a : Cost (choose n (i+1)) u) (c : Cost (choose f j) v) :
    bytes (37+(v+256*j)+(u+8*(i+1))) ≤ b := by
  have p := Nat.mul_le_mul (roots_cost (Nat.le_trans (Nat.le_of_lt hj) hf) c) (label_cost a)
  rw [Nat.mul_mul_mul_comm 27,Nat.mul_assoc 8] at p
  have h := trade hj hi hk hn hf
  unfold cell at h
  rw [Nat.mul_comm _ (2^217)] at h
  have l := byte_ball b
  have s : 2^(37+(v+256*j)+(u+8*(i+1))) ≤ 2^(8*b) := by
    rw [Nat.add_assoc 37, Nat.pow_add 2 37,Nat.pow_add 2 (v+256*j)]
    omega
  have q := (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp s
  unfold bytes
  omega

end BatchCertificate
