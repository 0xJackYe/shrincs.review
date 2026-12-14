import Init

/-! Rewriting one packed counter image using its own 65,536 bytes.
Theorems about files use natural numbers in specified ranges. The
main results are RewriteLocal.insertion, RewritePositive.existing,
RewriteActive.from_file and RewriteResume.repeat_cut. Executable Python
and real storage devices are outside the formal model. -/

/-! The factorial, binomial and convolution identities are adapted from
my earlier FND-024487. This file checks the independent support rank
field and the converse at the adjacent cardinality. -/
namespace RewriteCount

def U : Nat := 2^32
def K : Nat := 19268

def fact : Nat → Nat
  | 0 => 1
  | n+1 => (n+1) * fact n

def falling (u : Nat) : Nat → Nat
  | 0 => 1
  | n+1 => (u-n) * falling u n

-- A balanced product avoids a 19,269-deep reduction in the kernel.
def product : Nat → Nat → Nat → Nat
  | 0, start, n => if n = 0 then 1 else start+1
  | d+1, start, n =>
    if n = 0 then 1 else if n = 1 then start+1 else
      product d start (n/2) * product d (start+n/2) (n-n/2)

theorem product_fact (d a n : Nat) (h : n ≤ 2^d) :
    product d a n * fact a = fact (a+n) := by
  induction d generalizing a n with
  | zero =>
    have : n = 0 ∨ n = 1 := by simp at h; omega
    rcases this with rfl | rfl <;> simp [product, fact]
  | succ d ih =>
    by_cases z : n = 0
    · simp [z,product]
    by_cases o : n = 1
    · simp [o,product,fact]
    rw [Nat.pow_succ] at h
    have left := ih a (n/2) (by omega)
    have right := ih (a+n/2) (n-n/2) (by omega)
    rw [product, if_neg z, if_neg o, Nat.mul_comm (product d a _),
        Nat.mul_assoc, left, right]
    congr 1
    omega

theorem fast (n : Nat) (h : n ≤ 32768) : product 15 0 n = fact n := by
  simpa [fact] using product_fact 15 0 n h

theorem fact_pos (k : Nat) : 0 < fact k := by
  induction k with
  | zero => decide
  | succ k ih => exact Nat.mul_pos (Nat.succ_pos k) ih

theorem falling_le (u k : Nat) : falling u k ≤ u^k := by
  induction k with
  | zero => simp [falling]
  | succ n ih =>
    rw [falling, Nat.pow_succ, Nat.mul_comm (u^n)]
    exact Nat.mul_le_mul (Nat.sub_le u n) ih

theorem falling_ge (u k : Nat) : (u-k)^k ≤ falling u k := by
  induction k with
  | zero => simp [falling]
  | succ n ih =>
    rw [falling, Nat.pow_succ, Nat.mul_comm (_^n)]
    have h : u-(n+1) ≤ u-n := by omega
    exact Nat.mul_le_mul h (Nat.le_trans (Nat.pow_le_pow_left h n) ih)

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

theorem zeros {f : Nat → Nat} {n : Nat} (h : ∀ i, i < n → f i = 0) : sum f n = 0 := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [sum, ih (by intro i hi; exact h i (by omega)), h n (by omega)]

def pair (a b t i : Nat) := choose a i * choose b (t-i)

theorem vandermonde (a b t : Nat) :
    sum (pair a b t) (t+1) = choose (a+b) t := by
  induction a generalizing t with
  | zero =>
    rw [head, zeros (by intro i _; simp [pair,choose]), Nat.add_zero]
    simp [pair,choose]
  | succ a ih =>
    cases t with
    | zero => simp [sum,pair,choose]
    | succ t =>
      rw [show a+1+b = a+b+1 by omega, choose.eq_3 (a+b) t, ← ih t, ← ih (t+1)]
      rw [head (pair (a+1) b (t+1)), head (pair a b (t+1))]
      have h : sum (fun i => pair (a+1) b (t+1) (i+1)) (t+1) =
          sum (pair a b t) (t+1) + sum (fun i => pair a b (t+1) (i+1)) (t+1) := by
        rw [← add]
        apply same
        intro i _
        unfold pair
        rw [choose.eq_3 a i,Nat.add_mul,show t+1-(i+1) = t-i by omega]
      rw [h, show pair (a+1) b (t+1) 0 = pair a b (t+1) 0 by simp [pair,choose]]
      ac_rfl


theorem monotone {k m : Nat} (le : k ≤ m) (lim : 2*m ≤ U) :
    choose U k ≤ choose U m := by
  induction m with
  | zero =>
    rw [show k=0 by omega]
    exact Nat.le_refl _
  | succ m ih =>
    by_cases h : k ≤ m
    · apply Nat.le_trans (ih h (by omega))
      apply Nat.le_of_mul_le_mul_right _ (Nat.succ_pos m)
      rw [adjacent,Nat.mul_comm]
      exact Nat.mul_le_mul_right _ (by omega)
    rw [show k=m+1 by omega]
    exact Nat.le_refl _

set_option maxRecDepth 4096 in
set_option maxHeartbeats 10000000 in
theorem enough : U^19268 < 2^370107 * product 15 0 19268 := by
  decide +kernel

set_option exponentiation.threshold 600000 in
theorem width {k : Nat} (h : k ≤ K) : choose U k < 2^370107 := by
  unfold K at h
  apply Nat.lt_of_le_of_lt (monotone h (by decide))
  apply Nat.lt_of_mul_lt_mul_right (a:=fact 19268)
  rw [factorial]
  have t := enough
  rw [fast 19268 (by decide)] at t
  exact Nat.lt_of_le_of_lt (falling_le U 19268) t

set_option maxRecDepth 4096 in
set_option maxHeartbeats 10000000 in
theorem after : 2^524290 * product 15 0 19269 <
    (U-19269)^19269 * 19269 * 255 * 256^19268 := by
  decide +kernel

-- The marked position has 255 positive choices and every other one has 256.
set_option exponentiation.threshold 600000 in
theorem prepared {z : Nat}
    (c : z * fact 19269 = falling U 19269 * 19269 * 255 * 256^19268) :
    2^524290 < z := by
  have v := after
  rw [fast 19269 (by decide)] at v
  have aux := Nat.mul_le_mul_right (256^19268) (Nat.mul_le_mul_right 255
    (Nat.mul_le_mul_right 19269 (falling_ge U 19269)))
  rw [← c] at aux
  exact Nat.lt_of_mul_lt_mul_right (Nat.lt_of_lt_of_le v aux)

-- All byte strings of length at most b, including the empty string.
def strings : Nat → Nat
  | 0 => 1
  | n+1 => strings n + 256^(n+1)

theorem strings_bound (n : Nat) : strings n < 2 * 256^n := by
  induction n with
  | zero => decide
  | succ n ih =>
    rw [strings, Nat.pow_succ]
    omega

theorem string_bits (n : Nat) : 2*256^n = 2^(8*n+1) := by
  change 2*(2^8)^n = _
  rw [Nat.pow_succ 2 (8*n), Nat.pow_mul 2 8 n, Nat.mul_comm]

attribute [irreducible] strings

set_option exponentiation.threshold 600000 in
theorem too_many {z : Nat}
    (c : z * fact 19269 = falling U 19269 * 19269 * 255 * 256^19268) :
    strings 65536 < z := by
  have limit := strings_bound 65536
  rw [string_bits] at limit
  have short := Nat.pow_lt_pow_right (show 1 < 2 by decide) (show 8*65536+1 < 524290 by decide)
  exact Nat.lt_trans limit (Nat.lt_trans short (prepared c))


theorem more_strings :
    strings 65536 < choose U 19269 * 19269 * 255 * 256^19268 := by
  apply too_many
  rw [Nat.mul_right_comm _ _ (fact 19269),Nat.mul_right_comm _ _ (fact 19269),
      Nat.mul_right_comm _ _ (fact 19269),factorial]

end RewriteCount

/-!
Recovering a mixed rank by counting the image below a threshold.
Each pass updates one digit at a time in base B, starting at either end.
-/

namespace RewriteRank

def Increasing (f : Nat → Nat) (n : Nat) : Prop :=
  ∀ ⦃q r : Nat⦄, q < r → r < n → f q < f r

theorem shorter {f n} (hf : Increasing f n) {m} (hm : m ≤ n) :
    Increasing f m := fun _ _ a b => hf a (Nat.lt_of_lt_of_le b hm)

theorem gap {f n} (hf : Increasing f n) {i j} (le : i ≤ j) (hj : j < n) :
    j + f i ≤ i + f j := by
  induction j with
  | zero => have h : i = 0 := by omega
            rw [h]; exact Nat.le_refl _
  | succ j ih =>
    by_cases hi : i ≤ j
    · have := ih hi (by omega)
      have : f j < f (j + 1) := hf (Nat.lt_succ_self j) hj
      omega
    · have h : i = j+1 := by omega
      rw [h]; exact Nat.le_refl _

def first (f : Nat → Nat) (h : Nat) : Nat → Nat
  | 0 => 0
  | n+1 => if f n < h then n+1 else first f h n

theorem first_le (f h n) : first f h n ≤ n := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ n ih => rw [first]; split <;> omega

theorem first_spec {f n} (hf : Increasing f n) {i} (hi : i < n) (h : Nat) :
    first f h n ≤ i ↔ h ≤ f i := by
  induction n with
  | zero => omega
  | succ n ih =>
    rw [first]
    by_cases t : f n < h
    · rw [if_pos t]
      have l : f i ≤ f n := by
        by_cases e : i = n
        · simp [e]
        · exact Nat.le_of_lt (hf (by omega : i < n) (by omega))
      omega
    rw [if_neg t]
    by_cases e : i = n
    · rw [e]
      exact iff_of_true (first_le _ _ _) (Nat.le_of_not_gt t)
    · exact ih (shorter hf (by omega)) (by omega)

def mix (f : Nat → Nat) (d q : Nat) : Nat :=
  d * (f q / d) + q % d

theorem high (f : Nat → Nat) {d} (hd : 0 < d) (q) :
    mix f d q / d = f q / d := by
  rw [mix, Nat.mul_add_div hd, Nat.div_eq_of_lt (Nat.mod_lt _ hd), Nat.add_zero]

theorem low (f : Nat → Nat) (d q) : mix f d q % d = q % d := by
  rw [mix,Nat.mul_add_mod,Nat.mod_mod]

theorem identity (f : Nat → Nat) (q) : mix f 1 q = f q := by simp [mix,Nat.mod_one]

theorem high_cut {f n} (hf : Increasing f n) {q} (hq : q < n) {d} (hd : 0 < d) :
    let lo := first f (d * (f q/d)) n
    lo ≤ q ∧ q - lo < d := by
  intro lo
  have total := Nat.div_add_mod (f q) d
  have r := Nat.mod_lt (f q) hd
  have start : lo ≤ q := (first_spec hf hq _).mpr (by omega)
  have stop : lo < n := by omega
  have l := (first_spec hf stop (d*(f q/d))).mp (Nat.le_refl lo)
  have := gap hf start hq
  omega

theorem offset {lo q d : Nat} (hd : 0 < d) (sl : lo ≤ q) (sm : q-lo < d) :
    (d + q%d - lo%d) % d = q-lo := by
  have a : q%d = (lo%d + (q-lo)) % d := by
    rw [Nat.mod_add_mod, Nat.add_sub_of_le sl]
  have l := Nat.mod_lt lo hd
  by_cases h : lo%d+(q-lo) < d
  · rw [a,Nat.mod_eq_of_lt h,show d + (lo%d + (q-lo)) - lo%d = d+(q-lo) by omega,
        Nat.add_mod_left,Nat.mod_eq_of_lt sm]
  · let t := lo%d+(q-lo)-d
    have ht : t < d := by unfold t; omega
    rw [a,show lo%d+(q-lo) = d+t by unfold t; omega,Nat.add_mod_left,
        Nat.mod_eq_of_lt ht,show d+t-lo%d = q-lo by unfold t; omega,
        Nat.mod_eq_of_lt sm]

def candidate (f : Nat → Nat) (n d z : Nat) : Nat :=
  let lo := first f (d*(z/d)) n
  lo + (d+z%d-lo%d)%d

theorem decode {f n} (hf : Increasing f n) {q} (hq : q < n) {d} (hd : 0 < d) :
    candidate f n d (mix f d q) = q := by
  have h := high_cut hf hq hd
  unfold candidate
  rw [high _ hd, low]
  exact (congrArg (first f (d * (f q / d)) n + ·) (offset hd h.1 h.2)).trans
    (Nat.add_sub_of_le h.1)

theorem unique {f n} (hf : Increasing f n) {q r} (hq : q < n) (hr : r < n)
    {d} (hd : 0 < d) (e : mix f d q = mix f d r) : q = r := by
  have t := congrArg (candidate f n d) e
  rwa [decode hf hq hd, decode hf hr hd] at t

def read (f : Nat → Nat) (n d z : Nat) : Option Nat :=
  let q := candidate f n d z
  if q < n ∧ mix f d q = z then some q else none

theorem read_mix {f n} (hf : Increasing f n) {q} (hq : q < n) {d} (hd : 0 < d) :
    read f n d (mix f d q) = some q := by
  simp [read,decode hf hq hd,hq]

theorem read_ok {f n d z q} (hr : read f n d z = some q) :
    q < n ∧ mix f d q = z := by
  simp only [read] at hr
  split at hr
  · rename_i h
    cases hr
    exact h
  · contradiction

def digit (d b x : Nat) := x / d % b

theorem local_low (f : Nat → Nat) (q d b : Nat) :
    mix f (d*b) q % d = mix f d q % d := by
  rw [← Nat.mod_mul_right_mod (mix f (d*b) q) d b,low,low,Nat.mod_mul_right_mod]

theorem local_high (f : Nat → Nat) {d b} (hd : 0 < d) (hb : 0 < b) (q) :
    mix f (d*b) q / (d*b) = mix f d q / (d*b) := by
  rw [high _ (Nat.mul_pos hd hb),← Nat.div_div_eq_div_mul,← Nat.div_div_eq_div_mul,
      high _ hd]

theorem inner_digit (f : Nat → Nat) (q d b : Nat) :
    digit d b (mix f (d*b) q) = digit d b q := by
  unfold digit
  rw [← Nat.mod_mul_right_div_self,low,Nat.mod_mul_right_div_self]

theorem outer_digit (f : Nat → Nat) {d} (hd : 0 < d) (q b : Nat) :
    digit d b (mix f d q) = digit d b (f q) := by
  rw [digit,high _ hd]; rfl

theorem split_digit (x d b : Nat) :
    d*b*(x/(d*b)) + (d*digit d b x + x%d) = x := by
  rw [digit,← Nat.div_div_eq_div_mul,Nat.mul_assoc,← Nat.add_assoc,
      ← Nat.left_distrib,Nat.div_add_mod,Nat.div_add_mod]

theorem same_page {f : Nat → Nat} {d b} (hd : 0 < d) (hb : 0 < b) (q) :
    mix f (d*b) q = mix f d q ↔ digit d b q = digit d b (f q) := by
  constructor
  · intro h
    rw [← inner_digit f q d b,h,outer_digit _ hd]
  · intro h
    calc
      _ = _ := (split_digit (mix f (d*b) q) d b).symm
      _ = _ := by rw [local_low,local_high f hd hb,inner_digit,h,← outer_digit f hd,
                        split_digit]
end RewriteRank

/-!
Three applications of the differing-bit color reduction. The states at
the two ends of a rewrite need different interpretations. The control
page carries a color of the edge that connects them.
-/

namespace RewriteColor
open RewriteRank

def mark (x y : Nat) : Nat :=
  let i := Nat.log2 (x ^^^ y)
  2*i + if x.testBit i then 1 else 0

theorem xor_ne {x y : Nat} (h : x ≠ y) : x ^^^ y ≠ 0 := by
  intro eq
  have t := congrArg (x ^^^ ·) eq
  rw [← Nat.xor_assoc,Nat.xor_self,Nat.zero_xor,Nat.xor_zero] at t
  exact h t.symm

theorem separates {x y : Nat} (h : x ≠ y) :
    let i := Nat.log2 (x ^^^ y)
    x.testBit i ≠ y.testBit i := by
  intro i eq
  have t := Nat.testBit_log2 (xor_ne h)
  rw [Nat.testBit_xor,eq] at t
  revert t
  generalize y.testBit i = u
  cases u <;> decide

theorem small {x y k : Nat} (hx : x < 2^k) (hy : y < 2^k) (hk : 0 < k) :
    mark x y < 2*k := by
  have h : (x ^^^ y).log2 < k := by
    by_cases c : x = y
    · rw [c,Nat.xor_self]
      exact hk
    exact (Nat.log2_lt (xor_ne c)).2 (Nat.xor_lt_two_pow hx hy)
  unfold mark
  dsimp only
  split <;> omega

theorem distinct {x y : Nat} (h : x ≠ y) (z : Nat) :
    mark x y ≠ mark y z := by
  intro t
  let i := Nat.log2 (x ^^^ y)
  let j := Nat.log2 (y ^^^ z)
  change 2*i+(if x.testBit i then 1 else 0) = 2*j+(if y.testBit j then 1 else 0) at t
  have e : i = j := by split at t <;> split at t <;> omega
  rw [← e] at t
  have ne : x.testBit i ≠ y.testBit i := separates h
  split at t <;> split at t <;> simp_all

def stamp (f : Nat → Nat) (d b q : Nat) := mark (digit d b q) (digit d b (f q))

def Changed (f : Nat → Nat) (d b q : Nat) : Prop :=
  digit d b q ≠ digit d b (f q)

def following (f : Nat → Nat) (n d b q : Nat) : Nat :=
  match read f n (d*b) (mix f d q) with
  | some r => stamp f d b r
  | none => stamp f d b q ^^^ 1

def twice (f : Nat → Nat) (n d b q : Nat) :=
  mark (stamp f d b q) (following f n d b q)

variable {f : Nat → Nat} {n d b q r : Nat}

theorem next_eq (hf : Increasing f n) (hd : 0 < d) (hb : 0 < b)
    (hr : r < n) (e : mix f d q = mix f (d*b) r) :
    following f n d b q = stamp f d b r := by
  rw [following,e,read_mix hf hr (Nat.mul_pos hd hb)]

theorem stamp_diff (hd : 0 < d) (ch : Changed f d b q)
    (e : mix f d q = mix f (d*b) r) :
    stamp f d b q ≠ stamp f d b r := by
  have t : digit d b (f q) = digit d b r := by
    rw [← outer_digit f hd,e,inner_digit]
  unfold stamp
  rw [← t]
  exact distinct ch _

theorem following_diff (hd : 0 < d) (ch : Changed f d b q) (n : Nat) :
    stamp f d b q ≠ following f n d b q := by
  rw [following]
  split
  · rename_i r hr
    exact stamp_diff hd ch (read_ok hr).2.symm
  · intro e
    have t := congrArg (stamp f d b q ^^^ ·) e
    rw [Nat.xor_self,← Nat.xor_assoc,Nat.xor_self,Nat.zero_xor] at t
    contradiction

theorem next_active (hf : Increasing f n) (hd : 0 < d) (hb : 0 < b)
    (hq : q < n) (ch : Changed f d b q)
    (found : read f n (d*b) (mix f d q) = some r) : Changed f d b r := by
  intro h
  obtain ⟨hr,edge⟩ := read_ok found
  have t := (same_page hd hb r).mpr h
  have e := unique hf hq hr hd (edge.symm.trans t)
  exact ch (by rw [e]; exact h)

theorem twice_diff (hf : Increasing f n) (hd : 0 < d) (hb : 0 < b)
    (hr : r < n) (ch : Changed f d b q) (e : mix f d q = mix f (d*b) r) :
    twice f n d b q ≠ twice f n d b r := by
  unfold twice
  rw [next_eq hf hd hb hr e]
  exact distinct (stamp_diff hd ch e) _

theorem stamp_width (f d q) {w : Nat} (hw : 0 < w) :
    stamp f d (2^w) q < 2*w := by
  have hb : 0 < 2^w := Nat.pow_pos (by decide)
  exact small (x:=digit d (2^w) q) (y:=digit d (2^w) (f q))
    (Nat.mod_lt _ hb) (Nat.mod_lt _ hb) hw

theorem two_rounds (f n d q) {w k : Nat} (hw : 0 < w) (hk : 0 < k)
    (bound : 2*w ≤ 2^k) :
    twice f n d (2^w) q < 2*k := by
  have sw : ∀ r, stamp f d (2^w) r < 2^k :=
    fun r => Nat.lt_of_lt_of_le (stamp_width f d r hw) bound
  refine small (sw q) ?_ hk
  unfold following
  split
  · exact sw _
  · exact Nat.xor_lt_two_pow (sw _) (Nat.one_lt_two_pow (by omega))

theorem stamp_size (f d q) :
    stamp f d (2^32768) q < 2^16 :=
  stamp_width f d q (w:=32768) (by decide)

theorem five_bits (f n d q) : twice f n d (2^32768) q < 32 :=
  two_rounds f n d q (w:=32768) (k:=16) (by decide) (by decide) (by decide)


-- One more round saves control space when the atomic unit is small.
def afterTwo (f : Nat → Nat) (n d b q : Nat) : Nat :=
  match read f n (d*b) (mix f d q) with
  | some r => twice f n d b r
  | none => twice f n d b q ^^^ 1

def paint (f : Nat → Nat) (n d b q : Nat) :=
  mark (twice f n d b q) (afterTwo f n d b q)

theorem after_diff (hf : Increasing f n) (hd : 0 < d) (hb : 0 < b)
    (ch : Changed f d b q) :
    twice f n d b q ≠ afterTwo f n d b q := by
  rw [afterTwo]
  split
  · rename_i r hr
    exact twice_diff hf hd hb (read_ok hr).1 ch (read_ok hr).2.symm
  · intro e
    have t := congrArg (twice f n d b q ^^^ ·) e
    rw [Nat.xor_self,← Nat.xor_assoc,Nat.xor_self,Nat.zero_xor] at t
    contradiction

theorem paint_diff (hf : Increasing f n) (hd : 0 < d) (hb : 0 < b)
    (hr : r < n) (ch : Changed f d b q) (e : mix f d q = mix f (d*b) r) :
    paint f n d b q ≠ paint f n d b r := by
  have eq : afterTwo f n d b q = twice f n d b r := by
    rw [afterTwo,e,read_mix hf hr (Nat.mul_pos hd hb)]
  unfold paint
  rw [eq]
  exact distinct (twice_diff hf hd hb hr ch e) _

theorem ten_colors (f n d q) {w : Nat} (small_page : 0 < w) (size : w ≤ 32768) :
    paint f n d (2^w) q < 10 := by
  have sw : ∀ r, twice f n d (2^w) r < 2^5 :=
    fun r => two_rounds f n d r small_page (k:=16) (by decide) (by omega)
  refine small (k:=5) (sw q) ?_ (by decide)
  unfold afterTwo
  split
  · exact sw _
  · exact Nat.xor_lt_two_pow (sw _) (by decide)

-- Try the two possible interpretations of the written page.
def check (f : Nat → Nat) (n d b c z g : Nat) : Option Nat :=
  match read f n g z with
  | none => none
  | some s =>
    if digit d b s ≠ digit d b (f s) ∧ paint f n d b s = c
    then some s else none

theorem check_good (hf : Increasing f n) (hq : q < n)
    (ch : Changed f d b q) {g} (hg : 0 < g) :
    check f n d b (paint f n d b q) (mix f g q) g = some q := by
  unfold Changed at ch
  simp [check,read_mix hf hq hg,ch]

theorem check_valid {c z g} (h : check f n d b c z g = some q) :
    q < n ∧ mix f g q = z ∧ Changed f d b q ∧ paint f n d b q = c := by
  unfold check at h
  split at h
  · contradiction
  · rename_i r hr
    split at h
    · rename_i hq
      cases h
      exact ⟨(read_ok hr).1,(read_ok hr).2,hq⟩
    · contradiction

theorem cannot_both (hf : Increasing f n) (hd : 0 < d) (hb : 0 < b) {c z}
    (a : check f n d b c z d = some q)
    (v : check f n d b c z (d*b) = some r) : False := by
  obtain ⟨_,eq,active,pc⟩ := check_valid a
  obtain ⟨hr,er,_,pc'⟩ := check_valid v
  exact paint_diff hf hd hb hr active (eq.trans er.symm) (pc.trans pc'.symm)

def identify (f : Nat → Nat) (n d b c z : Nat) : Option (Nat × Bool) :=
  match check f n d b c z d, check f n d b c z (d*b) with
  | some s, none => some (s,false)
  | none, some s => some (s,true)
  | _, _ => none

theorem end_read (hf : Increasing f n) (hd : 0 < d) (hb : 0 < b)
    (hq : q < n) (ch : Changed f d b q) :
    identify f n d b (paint f n d b q) (mix f d q) = some (q,false) := by
  have ok := check_good hf hq ch hd
  unfold identify
  rw [ok]
  cases h : check f n d b (paint f n d b q) (mix f d q) (d*b) with
  | none => rfl
  | some s => exact False.elim (cannot_both hf hd hb ok h)

theorem start_read (hf : Increasing f n) (hd : 0 < d) (hb : 0 < b)
    (hq : q < n) (ch : Changed f d b q) :
    identify f n d b (paint f n d b q) (mix f (d*b) q) = some (q,true) := by
  have ok := check_good hf hq ch (Nat.mul_pos hd hb)
  unfold identify
  rw [ok]
  cases h : check f n d b (paint f n d b q) (mix f (d*b) q) d with
  | none => rfl
  | some s => exact False.elim (cannot_both hf hd hb h ok)

theorem edge (hf : Increasing f n) (hd : 0 < d) (hb : 0 < b) (hq : q < n)
    (ch : Changed f d b q) (inner : Bool) :
    identify f n d b (paint f n d b q)
      (if inner then mix f (d*b) q else mix f d q) = some (q,inner) := by
  cases inner
  · exact end_read hf hd hb hq ch
  · exact start_read hf hd hb hq ch

theorem support_recovered (hf : Increasing f n) (hd : 0 < d) (hb : 0 < b)
    (hq : q < n) (ch : Changed f d b q) (inner : Bool) (out : Nat → Nat) :
    (identify f n d b (paint f n d b q)
      (if inner then mix f (d*b) q else mix f d q)).map
        (fun r => out r.1) = some (out q) := by
  rw [edge hf hd hb hq ch]; rfl

end RewriteColor

namespace RewriteTree
open RewriteCount

/-- Each ordinary position is a bit. One omitted position, when present,
has just one possible content and contributes zero to the capacity. -/
inductive Shape
  | hole
  | bit
  | fork (left right : Shape)
open Shape

def width : Shape → Nat
  | hole => 0
  | bit => 1
  | fork a b => width a + width b

def Data : Shape → Type
  | hole => Unit
  | bit => Bool
  | fork a b => Data a × Data b

def count : (a : Shape) → Data a → Nat
  | hole, _ => 0
  | bit, x => Bool.toNat x
  | fork a b, (x,y) => count a x + count b y

def split (a b : Shape) (k : Nat) := pair (width a) (width b) k

def start (a b : Shape) (k i : Nat) := sum (split a b k) i

def index : (a : Shape) → Data a → Nat
  | hole, _ => 0
  | bit, _ => 0
  | fork a b, (x,y) =>
    start a b (count a x+count b y) (count a x)
    + (choose (width b) (count b y)*index a x + index b y)

theorem count_bound (s) (v : Data s) : count s v ≤ width s := by
  induction s with
  | hole => exact Nat.le_refl _
  | bit => cases v <;> decide
  | fork a b ha hb =>
    cases v with
    | mk x y => exact Nat.add_le_add (ha x) (hb y)

theorem grows (w : Nat → Nat) {x y : Nat} (h : x ≤ y) :
    sum w x ≤ sum w y := by
  induction y with
  | zero =>
    rw [show x=0 by omega]
    exact Nat.le_refl _
  | succ z ih =>
    by_cases l : x ≤ z
    · exact Nat.le_trans (ih l) (Nat.le_add_right _ _)
    rw [show x=z+1 by omega]
    exact Nat.le_refl _

theorem product_room {x y a b : Nat} (h : x < a) (t : y < b) :
    b*x+y < a*b := by
  have m := Nat.mul_le_mul_left b h
  rw [Nat.mul_succ,Nat.mul_comm b a] at m
  omega

theorem within (s) (v : Data s) :
    index s v < choose (width s) (count s v) := by
  induction s with
  | hole => cases v; decide
  | bit => cases v <;> decide
  | fork a b ha hb =>
    cases v with
    | mk x y =>
      rw [index,width,count,← vandermonde]
      apply Nat.lt_of_lt_of_le _ (grows _ (show count a x + 1 ≤ count a x + count b y + 1 by omega))
      rw [sum]
      apply Nat.add_lt_add_left
      unfold pair
      rw [Nat.add_sub_cancel_left]
      exact product_room (ha x) (hb y)

def pick (w : Nat → Nat) (z : Nat) : Nat → Nat
  | 0 => 0
  | n+1 => if sum w (n+1) ≤ z then n+1 else pick w z n

theorem picked {w z n} (e : z < sum w (n+1)) :
    let i := pick w z n
    i ≤ n ∧ sum w i ≤ z ∧ z < sum w (i+1) := by
  induction n with
  | zero => exact ⟨Nat.le_refl _,Nat.zero_le _,e⟩
  | succ n ih =>
    rw [pick]
    split
    · rename_i t
      exact ⟨Nat.le_refl _,t,e⟩
    · rename_i t
      have s := ih (Nat.lt_of_not_ge t)
      exact ⟨Nat.le_succ_of_le s.1,s.2⟩

theorem choose_row {w : Nat → Nat} {i z k : Nat} (le : i ≤ k)
    (h0 : sum w i ≤ z) (h1 : z < sum w (i+1)) : pick w z k = i := by
  have t := picked (Nat.lt_of_lt_of_le h1 (grows w (Nat.succ_le_succ le)))
  rcases t with ⟨_,t0,t1⟩
  by_cases lt : pick w z k < i
  · exact False.elim (Nat.not_lt_of_le (Nat.le_trans (grows w lt) h0) t1)
  by_cases gt : i < pick w z k
  · exact False.elim (Nat.not_lt_of_le (Nat.le_trans (grows w gt) t0) h1)
  omega

def unpack : (s : Shape) → Nat → Nat → Data s
  | hole, _, _ => ()
  | bit, k, _ => decide (k=1)
  | fork a b, k, z =>
    let i := pick (split a b k) z k
    let size := choose (width b) (k-i)
    let rest := z - start a b k i
    (unpack a i (rest / size), unpack b (k-i) (rest % size))

theorem unpack_ok (s) (k z) (h : z < choose (width s) k) :
    count s (unpack s k z) = k ∧ index s (unpack s k z) = z := by
  have lim : k ≤ width s := by
    by_cases t : width s < k
    · rw [outside t] at h
      omega
    · omega
  induction s generalizing k z with
  | hole =>
    rw [width] at lim
    obtain rfl : k=0 := by omega
    rw [choose] at h
    obtain rfl : z=0 := by omega
    decide
  | bit =>
    rw [width] at lim
    have l : k = 0 ∨ k = 1 := by omega
    rcases l with rfl | rfl <;> simp [width,choose] at h <;> subst z <;> decide
  | fork a b ha hb =>
    let w := split a b k
    let i := pick w z k
    let p := start a b k i
    let m := choose (width b) (k-i)
    have t : z < sum w (k+1) := by
      unfold w split
      rw [vandermonde]
      exact h
    obtain ⟨le,lo,hi⟩ := picked t
    have endp : z < p + choose (width a) i * m := hi
    have beginp : p ≤ z := lo
    have rem : z-p < choose (width a) i * m := by omega
    have ma : i ≤ width a := by
      by_cases e : width a < i
      · rw [outside e,Nat.zero_mul] at rem
        omega
      omega
    have mb : k-i ≤ width b := by
      by_cases e : width b < k-i
      · unfold m at rem
        rw [outside e,Nat.mul_zero] at rem
        omega
      omega
    have pos : 0 < m := by
      by_cases l : m = 0
      · rw [l,Nat.mul_zero] at rem
        omega
      omega
    obtain ⟨ax,ar⟩ := ha i ((z-p)/m) ((Nat.div_lt_iff_lt_mul pos).2 rem) ma
    obtain ⟨bx,br⟩ := hb (k-i) ((z-p)%m) (Nat.mod_lt _ pos) mb
    change count a (unpack a i ((z-p)/m)) + count b (unpack b (k-i) ((z-p)%m)) = k ∧
      index (fork a b) (unpack a i ((z-p)/m),unpack b (k-i) ((z-p)%m)) = z
    rw [index,ax,bx,ar,br,Nat.add_sub_of_le le]
    exact ⟨rfl,(congrArg (p+·) (Nat.div_add_mod (z-p) m)).trans (Nat.add_sub_of_le beginp)⟩


theorem row_interval (a b) (x : Data a) (y : Data b) :
    let w := split a b (count a x+count b y)
    let z := index (fork a b) (x,y)
    sum w (count a x) ≤ z ∧ z < sum w (count a x+1) := by
  intro w z
  constructor
  · exact Nat.le_add_right _ _
  rw [sum]
  apply Nat.add_lt_add_left
  unfold w split pair
  rw [Nat.add_sub_cancel_left]
  exact product_room (within a x) (within b y)

theorem restore (s) (v : Data s) : unpack s (count s v) (index s v) = v := by
  induction s with
  | hole => cases v; rfl
  | bit => cases v <;> rfl
  | fork a b ha hb =>
    cases v with
    | mk x y =>
      have t := row_interval a b x y
      have i := choose_row (Nat.le_add_right (count a x) (count b y)) t.1 t.2
      have lt := within b y
      have pos := Nat.lt_of_le_of_lt (Nat.zero_le _) lt
      rw [unpack,count]
      rw [i,index,Nat.add_sub_cancel_left,Nat.add_sub_cancel_left,Nat.mul_add_div pos,
          Nat.div_eq_of_lt lt,Nat.add_zero,Nat.mul_add_mod,Nat.mod_eq_of_lt lt,ha,hb]

theorem identifies {a} {x y : Data a}
    (hc : count a x = count a y) (hi : index a x = index a y) : x = y := by
  exact (restore a x).symm.trans (by rw [hc,hi,restore])

theorem row_lt {a b} {x x' : Data a} {y y' : Data b}
    (tot : count a x + count b y = count a x' + count b y')
    (h : count a x < count a x') :
    index (fork a b) (x,y) < index (fork a b) (x',y') := by
  have hi := (row_interval a b x y).2
  have lo := (row_interval a b x' y').1
  rw [tot] at hi
  exact Nat.lt_of_lt_of_le hi (Nat.le_trans (grows _ h) lo)

theorem pair_lt {a b x y m : Nat} (hb : b < m) (hy : y < m) :
    m*a+b < m*x+y ↔ a<x ∨ (a=x ∧ b<y) := by
  constructor
  · intro h
    by_cases h0 : x < a
    · have t := product_room h0 hy
      rw [Nat.mul_comm a m] at t
      omega
    by_cases eq : a = x
    · exact .inr ⟨eq,by rw [eq] at h; omega⟩
    exact .inl (by omega)
  · rintro (lt | ⟨eq,lt⟩)
    · have t := product_room lt hb
      rw [Nat.mul_comm x m] at t
      omega
    · rw [eq]; omega

theorem order {a b} (x x' : Data a) (y y' : Data b)
    (tot : count a x + count b y = count a x' + count b y') :
    index (fork a b) (x,y) < index (fork a b) (x',y') ↔
      count a x < count a x' ∨ (count a x = count a x' ∧
        (index a x < index a x' ∨ (index a x = index a x' ∧ index b y < index b y'))) := by
  by_cases l : count a x < count a x'
  · exact iff_of_true (row_lt tot l) (.inl l)
  by_cases g : count a x' < count a x
  · exact iff_of_false (Nat.not_lt_of_ge (Nat.le_of_lt (row_lt tot.symm g))) (by omega)
  have e : count a x = count a x' := by omega
  have f : count b y = count b y' := by omega
  have m := within b y
  rw [f] at m
  rw [index,index,e,f]
  simp only [Nat.add_lt_add_iff_left,Nat.lt_irrefl,false_or,true_and,
    pair_lt m (within b y')]

end RewriteTree

/-! A path to the selected position. The siblings need not be balanced. -/
namespace RewriteInsert
open RewriteTree RewriteTree.Shape RewriteCount RewriteRank

inductive Path
  | here
  | left (p : Path) (right : Shape)
  | right (left : Shape) (p : Path)
open Path

def put : Path → Shape → Shape
  | here, a => a
  | left p b, a => fork (put p a) b
  | right b p, a => fork b (put p a)

abbrev full (p) := put p bit
abbrev sparse (p) := put p hole

theorem width_add (p : Path) : RewriteTree.width (full p) = RewriteTree.width (sparse p)+1 := by
  unfold full sparse
  induction p with
  | here => rfl
  | left p b ih | right b p ih =>
    rw [put,put,RewriteTree.width,RewriteTree.width,ih]
    omega

def fill : (p : Path) → Bool → Data (sparse p) → Data (full p)
  | here, e, _ => e
  | left p _, e, (x,y) => (fill p e x,y)
  | right _ p, e, (x,y) => (x,fill p e y)

def drop : (p : Path) → Data (full p) → Data (sparse p)
  | here, _ => ()
  | left p _, (x,y) => (drop p x,y)
  | right _ p, (x,y) => (x,drop p y)

def bitAt : (p : Path) → Data (full p) → Bool
  | here, x => x
  | left p _, (x,_) => bitAt p x
  | right _ p, (_,y) => bitAt p y

def offset : (p : Path) → Data (sparse p) → Nat
  | here, _ => 0
  | left p _, (x,_) => offset p x
  | right a p, (x,y) => count a x + offset p y

theorem offset_le (p) (v : Data (sparse p)) : offset p v ≤ count (sparse p) v := by
  induction p with
  | here => cases v; exact Nat.le_refl _
  | left p a ih =>
    cases v with
    | mk x y => exact Nat.le_trans (ih x) (Nat.le_add_right _ _)
  | right a p ih =>
    cases v with
    | mk x y => exact Nat.add_le_add_left (ih y) _

theorem drop_fill (p) (v : Data (sparse p)) (e) : drop p (fill p e v) = v := by
  induction p with
  | here => cases v; rfl
  | left p a ih | right a p ih =>
    cases v
    rw [fill,drop,ih]

theorem fill_drop (p) (v : Data (full p)) : fill p (bitAt p v) (drop p v) = v := by
  induction p with
  | here => rfl
  | left p a ih | right a p ih =>
    cases v
    rw [bitAt,drop,fill,ih]

theorem count_fill (p) (v : Data (sparse p)) (e) :
    count (full p) (fill p e v) = count (sparse p) v + e.toNat := by
  induction p with
  | here => cases v; cases e <;> rfl
  | left p b ih =>
    cases v with
    | mk x y =>
      change count (full p) (fill p e x) + count b y = count (sparse p) x + count b y + _
      rw [ih]; omega
  | right a p ih =>
    cases v with
    | mk x y =>
      change count a x + count (full p) (fill p e y) = count a x + count (sparse p) y + _
      rw [ih,Nat.add_assoc]

theorem rank_eq (p) (x y : Data (sparse p)) (e)
    (t : count (sparse p) x = count (sparse p) y) :
    index (full p) (fill p e x) = index (full p) (fill p e y) ↔
    index (sparse p) x = index (sparse p) y := by
  constructor
  · intro h
    have eq := identifies (by rw [count_fill,count_fill,t]) h
    have d := congrArg (drop p) eq
    rw [drop_fill,drop_fill] at d
    rw [d]
  · intro h
    rw [identifies t h]

theorem rank_lt (p) (x y : Data (sparse p)) (e)
    (t : count (sparse p) x = count (sparse p) y) :
    index (full p) (fill p e x) < index (full p) (fill p e y) ↔
    index (sparse p) x < index (sparse p) y := by
  induction p with
  | here => cases x; cases y; simp
  | left p b ih =>
    cases x with
    | mk x u =>
      cases y with
      | mk y v =>
        change count (sparse p) x + count b u = count (sparse p) y + count b v at t
        have tc : count (full p) (fill p e x) + count b u =
            count (full p) (fill p e y) + count b v := by
          rw [count_fill,count_fill]; omega
        refine (order _ _ _ _ tc).trans (Iff.trans ?_ (order _ _ _ _ t).symm)
        rw [count_fill,count_fill,Nat.add_lt_add_iff_right,Nat.add_right_cancel_iff]
        by_cases h : count (sparse p) x = count (sparse p) y
        · rw [ih x y h,rank_eq p x y e h]
        · simp [h]
  | right a p ih =>
    cases x with
    | mk u x =>
      cases y with
      | mk v y =>
        change count a u + count (sparse p) x = count a v + count (sparse p) y at t
        have tc : count a u + count (full p) (fill p e x) =
            count a v + count (full p) (fill p e y) := by
          rw [count_fill,count_fill]; omega
        refine (order _ _ _ _ tc).trans (Iff.trans ?_ (order _ _ _ _ t).symm)
        by_cases h : count a u = count a v
        · rw [ih x y (by omega)]
        · simp [h]

def number (p : Path) (k : Nat) := choose (RewriteTree.width (sparse p)) k

def image (p : Path) (k : Nat) (e : Bool) (q : Nat) : Nat :=
  index (full p) (fill p e (unpack (sparse p) k q))

theorem increasing (p k e) : Increasing (image p k e) (number p k) := by
  intro q r lt hr
  obtain ⟨a,b⟩ := unpack_ok (sparse p) k q (Nat.lt_trans lt hr)
  obtain ⟨c,d⟩ := unpack_ok (sparse p) k r hr
  apply (rank_lt p _ _ e (a.trans c.symm)).mpr
  rwa [b,d]


theorem index_small (p k e q) (hq : q < number p k) :
    image p k e q < choose (RewriteTree.width (full p)) (k+e.toNat) := by
  have w := within (full p) (fill p e (unpack (sparse p) k q))
  rw [count_fill,(unpack_ok (sparse p) k q hq).1] at w
  exact w

theorem capacity (p k e q) (hq : q < number p k)
    (size : RewriteTree.width (full p) = U) (lim : k+1 ≤ K) :
    image p k e q < 2^370107 := by
  have w := index_small p k e q hq
  rw [size] at w
  exact Nat.lt_trans w (RewriteCount.width (by cases e <;> simp <;> omega))

theorem included (p) (v : Data (full p)) :
    let w := drop p v
    let k := count (sparse p) w
    let q := index (sparse p) w
    q < number p k ∧ image p k (bitAt p v) q = index (full p) v := by
  intro w k q
  refine ⟨within (sparse p) w,?_⟩
  unfold image q k
  rw [restore]
  unfold w
  rw [fill_drop]

def newIndex (p : Path) (k q : Nat) : Nat × Nat :=
  (image p k true q,offset p (unpack (sparse p) k q))

theorem concrete_result (p) (x : Data (sparse p)) :
    newIndex p (count (sparse p) x) (index (sparse p) x) =
      (index (full p) (fill p true x),offset p x) := by
  rw [newIndex,image,restore]

theorem before_after (p : Path) (k q : Nat) (hq : q < number p k)
    (e inner : Bool) {d b} (hd : 0 < d) (hb : 0 < b)
    (diff : RewriteColor.Changed (image p k e) d b q) :
    let f := image p k e
    let n := number p k
    let c := RewriteColor.paint f n d b q
    let z := if inner then mix f (d*b) q else mix f d q
    (RewriteColor.identify f n d b c z).map
      (fun r => (newIndex p k r.1, r.2 == e)) = some (newIndex p k q,inner == e) := by
  intro f n c z
  have h := RewriteColor.edge (increasing p k e) hd hb hq diff inner
  rw [show RewriteColor.identify f n d b c z = some (q,inner) from h]
  rfl

theorem switch_top (p k q l) :
    mix (image p k false) l q % l = mix (image p k true) l q % l := by
  rw [low,low]

theorem unchanged (p k q) (e : Bool) {d b} (hd : 0 < d) (hb : 0 < b)
    (eq : ¬RewriteColor.Changed (image p k e) d b q) :
    mix (image p k e) (d*b) q = mix (image p k e) d q :=
  (same_page hd hb q).mpr (Decidable.byContradiction eq)

end RewriteInsert

/-! The digit with byte 0 represents a new positive value 1.
An insertion is repaired from the low old prefix and high new suffix.
A positive increment stays at its old offset. -/

namespace RewriteValues

abbrev Seq := Nat → Nat

def insert (x : Seq) (t i : Nat) :=
  if i < t then x i else if i = t then 0 else x (i-1)

def erase (y : Seq) (t i : Nat) := if i < t then y i else y (i+1)

theorem erase_insert (x : Seq) (t : Nat) : erase (insert x t) t = x := by
  funext i
  unfold erase insert
  by_cases eq : i < t
  · simp [eq]
  · simp [eq,show ¬i+1 < t by omega,show i+1 ≠ t by omega]

theorem insert_bound (x : Seq) {k t : Nat} (ht : t ≤ k) (h : ∀ i, i < k → x i < 256)
    (i) (hi : i < k+1) : insert x t i < 256 := by
  unfold insert
  split
  · exact h _ (by omega)
  split
  · decide
  · exact h _ (by omega)

def partialImage (x y : Seq) (cut i : Nat) :=
  if i < cut then x i else y i

def finish (z : Seq) (t cut i : Nat) :=
  if i < cut then insert z t i else z i

theorem restore (x : Seq) (t cut) :
    finish (partialImage x (insert x t) cut) t cut = insert x t := by
  funext i
  by_cases lt : i < cut
  · have u : i-1 < cut := by omega
    rw [finish,if_pos lt]
    simp only [insert,partialImage,if_pos lt,if_pos u]
  · rw [finish,if_neg lt,partialImage,if_neg lt]

theorem old_from_partial (x : Seq) (t cut) :
    erase (finish (partialImage x (insert x t) cut) t cut) t = x := by
  rw [restore,erase_insert]

theorem same_outside (x y : Seq) {lo hi i : Nat} (outside : i < lo ∨ hi ≤ i)
    (order : lo ≤ hi) :
    partialImage x y hi i = partialImage x y lo i := by
  unfold partialImage
  split <;> split <;> first | rfl | omega

theorem range_old (x y : Seq) {lo hi i : Nat} (l : lo ≤ i) (h : i < hi) :
    partialImage x y hi i = x i ∧ partialImage x y lo i = y i := by
  rw [partialImage,if_pos h,partialImage,if_neg (by omega)]
  exact ⟨rfl,rfl⟩

theorem identical (x y : Seq) {lo hi : Nat} (ord : lo ≤ hi)
    (h : ∀ i, lo ≤ i → i < hi → x i = y i) :
    partialImage x y hi = partialImage x y lo := by
  funext i
  by_cases e : i < lo ∨ hi ≤ i
  · exact same_outside _ _ e ord
  have low : lo ≤ i := by omega
  have high : i < hi := by omega
  rw [(range_old x y low high).1,(range_old x y low high).2,h _ low high]

def before (tag page : Nat) :=
  decide ((page.testBit (tag/2)).toNat = tag%2)

theorem read_witness {a b : Nat} (ne : a ≠ b) (old : Bool) :
    before (RewriteColor.mark a b) (if old then a else b) = old := by
  let i := Nat.log2 (a ^^^ b)
  have h : a.testBit i ≠ b.testBit i := RewriteColor.separates ne
  have ix : RewriteColor.mark a b/2 = i := by
    unfold RewriteColor.mark i
    dsimp only
    split <;> omega
  have v : RewriteColor.mark a b%2 = (a.testBit i).toNat := by
    change (2*i+(if a.testBit i then 1 else 0))%2 = _
    rw [Nat.mul_add_mod]
    cases a.testBit i <;> rfl
  rw [before,ix,v]
  cases old with
  | true => simp
  | false =>
    simp only [Bool.false_eq_true,if_false]
    revert h
    generalize a.testBit i = w
    generalize b.testBit i = z
    cases w <;> cases z <;> decide

theorem value_recovery (x : Seq) (t lo hi a b : Nat) (ne : a ≠ b) (old : Bool) :
    let tag := RewriteColor.mark a b
    let page := if old then a else b
    let data := partialImage x (insert x t) (if old then hi else lo)
    finish data t (if before tag page then hi else lo) = insert x t := by
  intro tag page data
  have e : before tag page = old := read_witness ne old
  rw [e]
  exact restore _ _ _

def increase (v t i : Nat) := if i = t then v+1 else v

def advance (x : Seq) (t i : Nat) := increase (x i) t i

theorem advance_bound (x : Seq) (t : Nat) (h : x t < 255) :
    advance x t t < 256 := by
  simp [advance,increase]
  omega

theorem parity (x : Nat) (old : Bool) :
    decide ((if old then x else x+1)%2=x%2) = old := by
  cases old <;> simp <;> omega

theorem positive_recovery (x : Seq) (t : Nat) (old : Bool) :
    let z := if old then x else advance x t
    let flag := decide (z t % 2 = x t % 2)
    (if flag then advance z t else z) = advance x t ∧ flag = old := by
  intro z flag
  have h : flag = old := by
    unfold flag z
    rw [show (if old then x else advance x t) t =
        (if old then x t else advance x t t) by cases old <;> rfl]
    rw [show advance x t t = x t + 1 by simp [advance,increase]]
    exact parity _ _
  rw [h]
  cases old <;> simp [z]

end RewriteValues

/-! Space outside a page is not used to communicate a changing label.
All four layouts occupy the same total number of bits. -/
namespace RewriteLayout
open RewriteCount
inductive Format | p512 | p1024 | p2048 | p4096
open Format

def bytes : Format → Nat
  | p512 => 512
  | p1024 => 1024
  | p2048 => 2048
  | p4096 => 4096

def w (p) := 8 * bytes p
def r (p) := 370107 / w p
def v (p) := K / bytes p
def highBits (p) := 370107 % w p
def tail (p k) := k - v p * bytes p
def witnessBits : Format → Nat
  | p512 => 13
  | p1024 => 14
  | p2048 => 15
  | p4096 => 16

theorem geometry (p) :
    4096 ≤ w p ∧ w p ≤ 32768 ∧
    (1+r p+v p)*bytes p = 65536 ∧
    w p*r p+highBits p = 370107 ∧
    highBits p+8*tail p K+37 = w p ∧
    3 ≤ tail p K ∧ 2*w p = 2^witnessBits p ∧
    16+20*r p ≤ 2048 ∧ 4*2^32 + 2^(15+witnessBits p)*v p ≤ 2^36 := by
  cases p <;> decide

def writes (p) := 2*(2*r p+v p)+1

theorem budgets :
    writes p512 = 435 ∧ writes p1024 = 217 ∧
    writes p2048 = 107 ∧ writes p4096 = 53 := by decide

def prefixBits (k : Nat) := if k = K then 1 else if k = K-1 then 2
  else if k = K-2 then 3 else 18
def prefixWord (k : Nat) := if k = K then 0 else if k = K-1 then 2
  else if k = K-2 then 6 else 7*2^15+k
def tagBits (k : Nat) := if k = K then 36 else 43
def room (p k) := w p-(prefixBits k+tagBits k)

theorem prefixSize {k} (hk : k ≤ K) :
    prefixBits k ≤ 18 ∧ prefixWord k < 2^prefixBits k ∧
    tagBits k ≤ 43 ∧ 36 ≤ tagBits k := by
  unfold prefixBits prefixWord tagBits K at *
  repeat' split
  all_goals simp <;> omega

theorem fits {k} (hk : k ≤ K) (p) :
    highBits p + 8*tail p k + prefixBits k + tagBits k ≤ w p := by
  obtain ⟨_,_,_,_,s,m,_⟩ := geometry p
  unfold tail at *
  unfold prefixBits tagBits
  unfold K at *
  repeat' split
  all_goals omega

theorem pair_fits {a m b n : Nat} (h : a < m) (t : b < n) :
    n*a+b < n*m := by
  rw [Nat.mul_comm n m]
  exact RewriteTree.product_room h t

def pack (hi size lo : Nat) := 2^size*hi+lo

theorem unpack {lo size : Nat} (h : lo < 2^size) (hi) :
    pack hi size lo / 2^size = hi ∧ pack hi size lo % 2^size = lo := by
  have pos : 0 < 2^size := Nat.pow_pos (by decide)
  rw [pack,Nat.mul_add_mod,Nat.mul_add_div pos,Nat.div_eq_of_lt h,Nat.mod_eq_of_lt h]
  exact ⟨Nat.add_zero _,rfl⟩

theorem packed {hi u lo size : Nat} (a : hi < 2^u) (b : lo < 2^size) :
    pack hi size lo < 2^(size+u) := by
  rw [Nat.pow_add]
  exact pair_fits a b

theorem spill {p x} (hx : x < 2^370107) :
    x / 2^(w p*r p) < 2^(highBits p) := by
  have e := (geometry p).2.2.2.1
  apply (Nat.div_lt_iff_lt_mul (Nat.pow_pos (by decide))).2
  rw [Nat.mul_comm,← Nat.pow_add,e]
  exact hx

theorem room_ok {p k x y} (hk : k ≤ K)
    (hx : x < 2^370107) (hy : y < 2^(8*tail p k)) :
    pack y (highBits p) (x/2^(w p*r p)) < 2^room p k := by
  have space := fits hk p
  apply Nat.lt_of_lt_of_le (packed hy (spill hx))
  exact Nat.pow_le_pow_right (by decide) (by unfold room; omega)

def code (p k t lo) :=
  pack (pack (prefixWord k) (tagBits k) t) (room p k) lo

theorem header {p k t lo} (hk : k ≤ K) (ht : t < 2^tagBits k)
    (hlo : lo < 2^room p k) :
    let c := code p k t lo
    c < 2^w p ∧ c / 2^(w p-prefixBits k) = prefixWord k ∧
    c / 2^room p k % 2^tagBits k = t ∧ c % 2^room p k = lo := by
  intro c
  have g := fits hk p
  have len : room p k + (tagBits k + prefixBits k) = w p := by unfold room; omega
  have rem : room p k + tagBits k = w p - prefixBits k := by omega
  have bound := packed (packed (prefixSize hk).2.1 ht) hlo
  rw [len] at bound
  unfold c code
  refine ⟨bound,?_,?_,(unpack hlo _).2⟩
  · rw [← rem,Nat.pow_add,← Nat.div_div_eq_div_mul,(unpack hlo _).1,(unpack ht _).1]
  · rw [(unpack hlo _).1,(unpack ht _).2]

def readCount (a : Nat) :=
  if a < 2^17 then K else if a < 6*2^15 then K-1
  else if a < 7*2^15 then K-2 else a-7*2^15

theorem getCount {p k t lo} (hk : k ≤ K) (ht : t < 2^tagBits k)
    (hlo : lo < 2^room p k) :
    readCount (code p k t lo / 2^(w p-18)) = k := by
  have l := (prefixSize hk).1
  have m := (geometry p).1
  have h := (header hk ht hlo).2.1
  rw [show w p-prefixBits k = w p-18+(18-prefixBits k) by omega,
      Nat.pow_add,← Nat.div_div_eq_div_mul] at h
  generalize code p k t lo / 2^(w p-18) = a at *
  unfold readCount
  unfold prefixBits prefixWord at h
  unfold K at *
  repeat' split at h
  all_goals try simp at h
  repeat' split
  all_goals omega


/-- In progress the stored index is either a position number j in the
whole universe or the offset t in a newly installed support. -/
inductive Phase
  | base (mode j : Nat)
  | value (page t check : Nat)
  | support (step color j : Nat)

open Phase

def enc (p : Format) : Phase → Nat
  | base m j => 2^32*m+j
  | value i t z => 4*2^32 + (2^(15+witnessBits p)*i + pack t (witnessBits p) z)
  | support s c j => 2^32*(16+10*s+c)+j

def dec (p : Format) (z : Nat) : Phase :=
  if z < 4*2^32 then base (z/2^32) (z%2^32)
  else if z < 16*2^32 then
    let a := z-4*2^32
    let u := a % 2^(15+witnessBits p)
    value (a / 2^(15+witnessBits p)) (u/2^witnessBits p) (u%2^witnessBits p)
  else
    let group := z/2^32-16
    support (group/10) (group%10) (z%2^32)

def valid (p : Format) (k : Nat) : Phase → Prop
  | base m j => m < 4 ∧ j < U
  | value i t a => i < v p ∧ t < k ∧ a < 2^witnessBits p
  | support s c j => k < K ∧ s < 2*r p ∧ c < 10 ∧ j < U

theorem enc_dec {p k t} (hc : k ≤ K) (ok : valid p k t) :
    enc p t < 2^tagBits k ∧ dec p (enc p t) = t := by
  have lim : 2^36 ≤ 2^tagBits k := Nat.pow_le_pow_right (by decide) (prefixSize hc).2.2.2
  obtain ⟨_,_,_,_,_,_,_,endp,size⟩ := geometry p
  cases t with
  | base m j =>
    obtain ⟨h,hj⟩ := ok
    unfold U at hj
    have e : 2^32*m+j < 4*2^32 := by omega
    rw [enc,dec,if_pos e,Nat.mul_add_mod,Nat.mul_add_div (by decide),
        Nat.mod_eq_of_lt hj,Nat.div_eq_of_lt hj,Nat.add_zero]
    exact ⟨by omega,rfl⟩
  | value i t a =>
    obtain ⟨hi,ht,ha⟩ := ok
    have limt : t < 2^15 := Nat.lt_of_lt_of_le ht (Nat.le_trans hc (by decide))
    have inside := packed limt ha
    rw [Nat.add_comm (witnessBits p) 15] at inside
    have less := pair_fits hi inside
    have sum : 4*2^32 + (2^(15+witnessBits p)*i + pack t (witnessBits p) a)
        < 16*2^32 := by omega
    rw [enc,dec,if_neg (by omega),if_pos sum,Nat.add_sub_cancel_left]
    have pos : 0 < 2^(15+witnessBits p) := Nat.pow_pos (by decide)
    dsimp only
    rw [Nat.mul_add_mod,Nat.mod_eq_of_lt inside,Nat.mul_add_div pos,
        Nat.div_eq_of_lt inside,Nat.add_zero,(unpack ha _).1,(unpack ha _).2]
    exact ⟨by omega,rfl⟩
  | support s c j =>
    obtain ⟨hk,hs,cc,hj⟩ := ok
    unfold U at hj
    have limit : 16+10*s+c < 2048 := by omega
    have l : 2^32*(16+10*s+c)+j ≥ 16*2^32 := by omega
    rw [enc,tagBits,if_neg (Nat.ne_of_lt hk),dec,if_neg (by omega),if_neg (by omega)]
    dsimp only
    rw [Nat.mul_add_mod,Nat.mod_eq_of_lt hj,Nat.mul_add_div (by decide),
        Nat.div_eq_of_lt hj,Nat.add_zero,
        show 16+10*s+c-16=10*s+c by omega,Nat.mul_add_div (by decide),
        Nat.div_eq_of_lt cc,Nat.add_zero,Nat.mul_add_mod,Nat.mod_eq_of_lt cc]
    exact ⟨by omega,rfl⟩

theorem recover_header {p k t lo} (hk : k ≤ K) (ok : valid p k t)
    (hlo : lo < 2^room p k) :
    let z := code p k (enc p t) lo
    let m := readCount (z / 2^(w p-18))
    z < 2^w p ∧ m = k ∧ dec p (z / 2^room p m % 2^tagBits m) = t ∧
      z % 2^room p m = lo := by
  obtain ⟨space,back⟩ := enc_dec hk ok
  obtain ⟨bound,_,tag,body⟩ := header hk space hlo
  dsimp only
  rw [getCount hk space hlo,tag,back]
  exact ⟨bound,rfl,rfl,body⟩

theorem witness_small {p x y} (h : x < 2^w p) (h' : y < 2^w p) :
    RewriteColor.mark x y < 2^witnessBits p := by
  obtain ⟨lo,_,_,_,_,_,e,_⟩ := geometry p
  rw [← e]
  exact RewriteColor.small h h' (by omega)

theorem color_small (p : Format) (f n d q) :
    RewriteColor.paint f n d (2^w p) q < 10 :=
  RewriteColor.ten_colors f n d q (Nat.lt_of_lt_of_le (by decide) (geometry p).1)
    (geometry p).2.1

end RewriteLayout

/-! A valid active step recovers the old data and which write comes
next. The inserted offset and the address label can be interchanged
once the new support has been stored. -/
namespace RewriteJob
open RewriteTree RewriteInsert RewriteValues RewriteRank RewriteColor
open RewriteInsert.Path RewriteTree.Shape

def address : Path → Nat
  | here => 0
  | left p _ => address p
  | right a p => width a + address p

theorem in_range (p) : address p < width (full p) := by
  induction p with
  | here => exact Nat.zero_lt_one
  | left p b ih =>
    exact Nat.lt_of_lt_of_le ih (Nat.le_add_right _ _)
  | right a p ih => exact Nat.add_lt_add_left ih _

def locate : (a : Shape) → Data a → Nat → Nat
  | hole, _, _ => 0
  | bit, _, _ => 0
  | fork a b, (x,y), i =>
    if i < count a x then locate a x i else width a + locate b y (i-count a x)

theorem locate_fill (p) (x : Data (sparse p)) :
    locate (full p) (fill p true x) (offset p x) = address p := by
  induction p with
  | here => rfl
  | left p a ih =>
    cases x with
    | mk y z =>
      change locate (fork (full p) a) (fill p true y,z) (offset p y) = _
      have lt : offset p y < count (full p) (fill p true y) := by
        rw [count_fill]
        exact Nat.lt_succ_of_le (offset_le _ _)
      rw [locate,if_pos lt,ih,address]
  | right a p ih =>
    cases x with
    | mk y z =>
      change locate (fork a (full p)) (y,fill p true z) (count a y+offset p z) = _
      rw [locate,if_neg (by omega),Nat.add_sub_cancel_left,ih,address]

def regular : Nat → Shape
  | 0 => bit
  | h+1 => fork (regular h) (regular h)

def path : Nat → Nat → Path
  | 0,_ => here
  | h+1,j =>
    if j < 2^h then left (path h j) (regular h)
    else right (regular h) (path h (j-2^h))

theorem size (h : Nat) : width (regular h) = 2^h := by
  induction h with
  | zero => rfl
  | succ h ih => rw [regular,width,ih,Nat.pow_succ]; omega

theorem balanced (h j : Nat) : full (path h j) = regular h := by
  unfold full
  induction h generalizing j with
  | zero => rfl
  | succ h ih =>
    rw [regular,path]
    split <;> rw [put,ih]

theorem names (h j : Nat) (ok : j < 2^h) : address (path h j) = j := by
  induction h generalizing j with
  | zero => rw [path,address]; omega
  | succ h ih =>
    rw [path]
    rw [Nat.pow_succ] at ok
    split
    · rename_i e
      rw [address,ih _ e]
    · rw [address,size,ih _ (by omega)]; omega

theorem shaped (j) : width (full (path 32 j)) = RewriteCount.U := by
  rw [balanced,size]; rfl

def Record (p) := Data (sparse p) × Seq

def q (p) (x : Record p) := index (sparse p) x.1
def k (p) (x : Record p) := count (sparse p) x.1
def inserted (p) (x : Record p) := fill p true x.1
def t (p) (x : Record p) := offset p x.1
def target (p) (x : Record p) :=
  (index (full p) (inserted p x),insert x.2 (t p x),address p / 32)

theorem original (p) (x : Record p) :
    image p (k p x) false (q p x) = index (full p) (fill p false x.1) := by
  unfold image q k
  rw [RewriteTree.restore]

theorem successor (p) (x : Record p) :
    image p (k p x) true (q p x) = index (full p) (inserted p x) := by
  unfold image q k inserted
  rw [RewriteTree.restore]

-- The candidate new support is already stored in the value phase.
def readValues (p : Path) (n rank i : Nat) (v : Seq) (lo hi a page : Nat) :
    Record p × Bool :=
  let fresh := unpack (full p) (n+1) rank
  let old := before a page
  let data := finish v i (if old then hi else lo)
  ((drop p fresh,erase data i),old)

def getAddress (s : Shape) (n rank i : Nat) := locate s (unpack s n rank) i

theorem fresh_support (p) (x : Record p) :
    unpack (full p) (k p x+1) (index (full p) (inserted p x)) = inserted p x := by
  have ct : count (full p) (inserted p x) = k p x + 1 := count_fill p x.1 true
  rw [← ct,RewriteTree.restore]

theorem discover (p) (x : Record p) :
    getAddress (full p) (k p x+1) (index (full p) (inserted p x)) (t p x) = address p := by
  rw [getAddress,fresh_support]
  exact locate_fill p x.1

theorem value_ok (p) (x : Record p) (lo hi a b : Nat) (ne : a ≠ b) (old : Bool) :
    let v := partialImage x.2 (insert x.2 (t p x)) (if old then hi else lo)
    readValues p (k p x) (index (full p) (inserted p x)) (t p x) v
      lo hi (mark a b) (if old then a else b) = (x,old) := by
  intro v
  unfold readValues
  dsimp only
  rw [fresh_support,read_witness ne old]
  unfold v inserted
  rw [drop_fill,old_from_partial]
  rfl

def readSupport (p : Path) (n : Nat) (e : Bool) (d b c z : Nat) (v : Seq) :
    Option (Record p × Bool) :=
  (identify (image p n e) (number p n) d b c z).map
    (fun r => ((unpack (sparse p) n r.1,v),r.2 == e))

theorem support_ok (p) (x : Record p) (e inner : Bool) {d b}
    (hd : 0 < d) (hb : 0 < b)
    (active : Changed (image p (k p x) e) d b (q p x)) :
    let f := image p (k p x) e
    let n := number p (k p x)
    let c := paint f n d b (q p x)
    let z := if inner then mix f (d*b) (q p x) else mix f d (q p x)
    readSupport p (k p x) e d b c z x.2 = some (x,inner==e) := by
  intro f n c z
  have hq : q p x < n := within (sparse p) x.1
  have h := edge (increasing p (k p x) e) hd hb hq active inner
  unfold readSupport
  rw [show identify (image p (k p x) e) (number p (k p x)) d b c z =
      some (q p x,inner) from h]
  simp [q,k,RewriteTree.restore]
  rfl

end RewriteJob

/-! Little-endian blocks of bytes and base-B digits of the rank. -/
namespace RewriteDigits
open RewriteRank RewriteValues RewriteLayout

def block (x : Seq) (a : Nat) : Nat → Nat
  | 0 => 0
  | n+1 => 256^n*x (a+n) + block x a n

def Bytes (x : Seq) := ∀ i, x i < 256

theorem fits_block {x} (ok : Bytes x) (a n) :
    block x a n < 2^(8*n) := by
  induction n with
  | zero => exact Nat.zero_lt_one
  | succ n ih =>
    rw [block,Nat.mul_succ,Nat.pow_add,Nat.pow_mul] at *
    exact pair_fits (ok _) ih

theorem reads {x y : Seq} (a n) (ok : ∀ i, a ≤ i → i < a+n → x i = y i) :
    block x a n = block y a n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [block,block,ok (a+n) (by omega) (by omega),ih (by intro i hi he; exact ok i hi (by omega))]

theorem same_bytes {x y} (hx : Bytes x) (hy : Bytes y) (a n)
    (ok : block x a n = block y a n) :
    ∀ i, a ≤ i → i < a+n → x i = y i := by
  induction n with
  | zero => omega
  | succ n ih =>
    have lx := fits_block hx a n
    have ly := fits_block hy a n
    rw [Nat.pow_mul] at lx ly
    change block x a n < 256^n at lx
    change block y a n < 256^n at ly
    rw [block,block] at ok
    intro i l h
    by_cases last : i = a+n
    · have e := congrArg (· / 256^n) ok
      have pos : 0 < 256^n := Nat.pow_pos (by decide)
      rw [Nat.mul_add_div pos,Nat.mul_add_div pos,Nat.div_eq_of_lt lx,
          Nat.div_eq_of_lt ly,Nat.add_zero,Nat.add_zero] at e
      rw [last,e]
    · have e := congrArg (· % 256^n) ok
      rw [Nat.mul_add_mod,Nat.mul_add_mod,Nat.mod_eq_of_lt lx,Nat.mod_eq_of_lt ly] at e
      exact ih e i l (by omega)

def part (g : Format) (i : Nat) (x : Seq) :=
  block x (i*bytes g) (bytes g)

theorem old (g i x y) :
    part g i (partialImage x y (i*bytes g+bytes g)) = part g i x := by
  apply reads
  intro j _ h
  exact if_pos h

theorem fresh (g i x y) :
    part g i (partialImage x y (i*bytes g)) = part g i y := by
  apply reads
  intro j h _
  exact if_neg (Nat.not_lt_of_ge h)

theorem skip (g i) {x y} (hx : Bytes x) (hy : Bytes y) (e : part g i x = part g i y) :
    partialImage x y (i*bytes g+bytes g) = partialImage x y (i*bytes g) :=
  identical _ _ (Nat.le_add_right _ _) (same_bytes hx hy _ _ e)

theorem fits_part (g i) {x} (hx : Bytes x) : part g i x < 2^w g :=
  fits_block hx _ _

def base (g : Format) := 2^w g
def scale (g : Format) (i : Nat) := (base g)^i

theorem bp (g) : 0 < base g := Nat.pow_pos (by decide)

theorem sp (g i) : 0 < scale g i := Nat.pow_pos (bp g)

theorem scale_next (g i) : scale g (i+1) = scale g i * base g :=
  Nat.pow_succ _ _

theorem bound_mix {g i} (hi : i ≤ r g) {f : Nat → Nat} {q}
    (fit : f q < 2^370107) : mix f (scale g i) q < 2^370107 := by
  have count := (geometry g).2.2.2.1
  have le : w g*i ≤ 370107 := Nat.le_trans (Nat.mul_le_mul_left _ hi) (by omega)
  have e : 2^370107 = 2^(370107-w g*i)*scale g i := by
    unfold scale base
    rw [← Nat.pow_mul,← Nat.pow_add,Nat.sub_add_cancel le]
  rw [e] at fit ⊢
  rw [← Nat.div_lt_iff_lt_mul (sp g i),high _ (sp g i)]
  exact (Nat.div_lt_iff_lt_mul (sp g i)).2 fit

def change (d b fromValue written : Nat) :=
  d*b*(fromValue/(d*b)) + (d*digit d b written + fromValue%d)

theorem low_to_high {d b : Nat} (hd : 0 < d) (hb : 0 < b) (f q) :
    change d b (mix f d q) q = mix f (d*b) q := by
  rw [change,← local_high f hd hb,← local_low f q d b,← inner_digit f q d b,split_digit]

theorem high_to_low {d b : Nat} (hd : 0 < d) (hb : 0 < b) (f q) :
    change d b (mix f (d*b) q) (f q) = mix f d q := by
  rw [change,local_high f hd hb,local_low f q d b,← outer_digit f hd,split_digit]

end RewriteDigits

/-! Observations at a write boundary. The phase is derived from the header,
the rank and the digits from the payload. No old copy is a reader argument. -/

namespace RewriteSchedule
open RewriteRank RewriteColor RewriteInsert RewriteValues RewriteJob
open RewriteLayout RewriteDigits

inductive Command
  | support (forward : Bool) (page : Nat)
  | values (page : Nat)
open Command

def limit (g) := 2*r g + v g

def command (g s) :=
  if s < r g then support false s
  else if s < 2*r g then support true (2*r g-1-s)
  else values (limit g-1-s)

def position (g : Format) : Command → Nat
  | support false i => i
  | support true i => 2*r g-1-i
  | values i => limit g-1-i

theorem position_back {g s} (h : s < limit g) :
    position g (command g s) = s := by
  unfold command
  unfold limit at *
  split
  · rfl
  split
  · rw [position]; omega
  rw [position]
  unfold limit
  omega

def needed (g : Format) (p) (x : Record p) : Command → Bool
  | support e i =>
    let d := scale g i
    let f := image p (k p x) e
    decide (digit d (base g) (q p x) ≠ digit d (base g) (f (q p x)))
  | values i => decide (part g i x.2 ≠ part g i (insert x.2 (t p x)))

def useRow (g p) (x : Record p) (s) := needed g p x (command g s)

structure View where
  cmd : Command
  cardinality : Nat
  rank : Nat
  data : Seq
  label : Nat
  check : Nat

def showPage (g : Format) (p) (x : Record p) (old : Bool) : Command → View
  | support e i =>
    let d := scale g i
    let f := image p (k p x) e
    let inner := if old then e else !e
    let z := if inner then mix f (d*base g) (q p x) else mix f d (q p x)
    let c := paint f (number p (k p x)) d (base g) (q p x)
    ⟨support e i,k p x,z,x.2,address p,c⟩
  | values i =>
    let lo := i*bytes g
    let y := insert x.2 (t p x)
    let z := partialImage x.2 y (if old then lo+bytes g else lo)
    let a := mark (part g i x.2) (part g i y)
    ⟨values i,k p x+1,RewriteTree.index (full p) (inserted p x),z,t p x,a⟩

def probe (g : Format) (p) (z : View) : Option (Record p × Bool) :=
  match z.cmd with
  | support e i => readSupport p z.cardinality e (scale g i) (base g) z.check z.rank z.data
  | values i =>
    let lo := i*bytes g
    some (readValues p (z.cardinality-1) z.rank z.label z.data lo
      (lo+bytes g) z.check (part g i z.data))

def addressOf (z : View) :=
  match z.cmd with
  | support _ _ => z.label
  | values _ => getAddress (regular 32) z.cardinality z.rank z.label

theorem path_read {j} (hj : j < RewriteCount.U) (g x b c) :
    addressOf (showPage g (path 32 j) x b c) = j := by
  have h := names 32 j hj
  cases c with
  | support e i => exact h
  | values i =>
    rw [showPage,addressOf]
    dsimp only
    rw [← balanced 32 j,discover,h]

theorem step_read {g p} {x : Record p} {c} (use : needed g p x c = true) (b) :
    probe g p (showPage g p x b c) = some (x,b) := by
  cases c with
  | support e i =>
    let f := image p (k p x) e
    have ch : Changed f (scale g i) (base g) (q p x) := by
      unfold Changed
      exact of_decide_eq_true use
    let inner := if b then e else !e
    have reader := support_ok p x e inner (sp g i) (bp g) ch
    have eq : (inner == e) = b := by unfold inner; cases b <;> cases e <;> rfl
    rw [← show (x,inner == e) = (x,b) by rw [eq]]
    exact reader
  | values i =>
    let a := part g i x.2
    let y := insert x.2 (t p x)
    let z := part g i y
    let lo := i*bytes g
    have ne : a ≠ z := of_decide_eq_true use
    have page : part g i (partialImage x.2 y (if b then lo+bytes g else lo)) =
        if b then a else z := by
      cases b
      · exact fresh _ _ _ _
      · exact RewriteDigits.old _ _ _ _
    change some (readValues p (k p x) (RewriteTree.index (full p) (inserted p x))
      (t p x) (partialImage x.2 y (if b then lo+bytes g else lo)) lo
      (lo+bytes g) (mark a z) (part g i (partialImage x.2 y
      (if b then lo+bytes g else lo)))) = _
    rw [page]
    exact congrArg some (value_ok p x lo (lo+bytes g) a z ne b)

def readStep (g) (z : View) :=
  (probe g (path 32 (addressOf z)) z).map
    (fun r => (target (path 32 (addressOf z)) r.1,position g z.cmd,r.2))

theorem command_read (g) {j} (hj : j < RewriteCount.U) (x : Record (path 32 j))
    {s} (idx : s < limit g) (yes : useRow g (path 32 j) x s = true) (b) :
    readStep g (showPage g (path 32 j) x b (command g s)) =
      some (target (path 32 j) x,s,b) := by
  unfold readStep
  rw [path_read hj,step_read yes]
  have e : (showPage g (path 32 j) x b (command g s)).cmd = command g s := by
    cases command g s <;> rfl
  simp [e,position_back idx]

end RewriteSchedule

/-! One active observation after arming a row, one after its data write.
The last stable control page is represented by the returned target. -/
namespace RewriteResume
open RewriteJob RewriteLayout RewriteSchedule RewriteInsert

def plan (g p) (x : Record p) :=
  (List.range (limit g)).filter (useRow g p x)

def later (s : Nat) (rows : List Nat) := rows.filter (fun i => decide (s < i))

theorem plan_tail {g p} {x : Record p} {pre post : List Nat} {s}
    (dec : plan g p x = pre ++ s::post) :
    s < limit g ∧ useRow g p x s = true ∧ later s (plan g p x) = post := by
  have mem : s ∈ plan g p x := by rw [dec]; simp
  obtain ⟨inRange,on⟩ := List.mem_filter.mp mem
  refine ⟨List.mem_range.mp inRange,on,?_⟩
  have h : List.Pairwise (· < ·) (plan g p x) :=
    List.Pairwise.filter _ List.pairwise_lt_range
  rw [dec,List.pairwise_append,List.pairwise_cons] at h
  have a : later s pre = [] := by
    apply List.filter_eq_nil_iff.mpr
    intro i hi
    have := h.2.2 i hi s (by simp)
    simp; omega
  have b : later s post = post := by
    apply List.filter_eq_self.mpr
    intro i hi
    exact decide_eq_true (h.2.1.1 i hi)
  rw [dec,later,List.filter_append]
  unfold later at a b
  simp [a,b]

def seen (g p) (x : Record p) (s : Nat) (old : Bool) := showPage g p x old (command g s)

def events (g p) (x : Record p) (rows : List Nat) :=
  rows.flatMap (fun i => [seen g p x i true,seen g p x i false])

def active (g p) (x : Record p) := events g p x (plan g p x)

theorem count (g p) (x : Record p) (rows : List Nat) :
    (events g p x rows).length = 2*rows.length := by
  induction rows with
  | nil => rfl
  | cons i rows ih =>
    change (_ :: _ :: events g p x rows).length = _
    simp [ih]; omega

theorem budget (g p) (x : Record p) : (active g p x).length+1 ≤ writes g := by
  rw [active,count,writes]
  have h : (plan g p x).length ≤ limit g := by
    simpa [plan] using List.length_filter_le (useRow g p x) (List.range (limit g))
  exact Nat.add_le_add_right (Nat.mul_le_mul_left _ h) _

theorem find_cut (g p) (x : Record p) (rows : List Nat) {z : View}
    {a b : List View} (h : events g p x rows = a ++ z::b) :
    ∃ (pre : List Nat) (s : Nat) (post : List Nat) (old : Bool),
        rows = pre ++ s::post ∧ z = seen g p x s old ∧
        b = (if old then seen g p x s false :: events g p x post
             else events g p x post) := by
  induction rows generalizing a with
  | nil => simp [events] at h
  | cons i rows ih =>
    change seen g p x i true :: seen g p x i false :: events g p x rows = _ at h
    cases a with
    | nil =>
      simp only [List.nil_append,List.cons.injEq] at h
      exact ⟨[],i,rows,true,rfl,h.1.symm,h.2.symm⟩
    | cons u a =>
      rw [List.cons_append,List.cons.injEq] at h
      have t := h.2
      cases a with
      | nil =>
        simp only [List.nil_append,List.cons.injEq] at t
        exact ⟨[],i,rows,false,rfl,t.1.symm,t.2.symm⟩
      | cons v a =>
        rw [List.cons_append,List.cons.injEq] at t
        obtain ⟨l,s,r,d,h0,h1,h2⟩ := ih t.2
        exact ⟨i::l,s,r,d,by rw [h0]; rfl,h1,h2⟩

def resume (g : Format) (z : View) :=
  let p := path 32 (addressOf z)
  let s := position g z.cmd
  (probe g p z).map (fun r =>
    let rest := events g p r.1 (later s (plan g p r.1))
    (target p r.1,if r.2 then seen g p r.1 s false::rest else rest))

/-- At every active persisted image, the logical result and every future
observation, up to the stable final control page, are determined. -/
theorem exact_suffix (g) {j} (hj : j < RewriteCount.U) (x : Record (path 32 j))
    {a b : List View} {z} (h : active g (path 32 j) x = a ++ z::b) :
    resume g z = some (target (path 32 j) x,b) := by
  obtain ⟨pre,s,post,d,splitRow,view,rest⟩ :=
    find_cut g (path 32 j) x (plan g (path 32 j) x) h
  obtain ⟨hs,yes,later_eq⟩ := plan_tail splitRow
  rw [view,rest,seen,resume]
  have e : (showPage g (path 32 j) x d (command g s)).cmd = command g s := by
    cases command g s <;> rfl
  dsimp only
  rw [path_read hj,e,position_back hs,step_read yes]
  simp only [Option.map_some,later_eq]

/-- Any later cut in the recovered suffix can be decoded again. -/
theorem repeat_cut (g) {j} (hj : j < RewriteCount.U) (x : Record (path 32 j))
    {a b : List View} {z} (h : active g (path 32 j) x = a ++ z::b)
    {u v : List View} {next} (l : b = u ++ next::v) :
    resume g z = some (target (path 32 j) x,b) ∧
    resume g next = some (target (path 32 j) x,v) ∧ v.length < b.length := by
  refine ⟨exact_suffix g hj x h,?_,?_⟩
  · apply exact_suffix g hj x (a:=a ++ z::u)
    rw [h,l,List.append_assoc,List.cons_append]
  · rw [l,List.length_append,List.length_cons]
    omega

end RewriteResume

/-! Every two consecutive views of a changed step require a single
non-control write. Consecutive steps share all their non-control bytes.
This also holds across a run of skipped steps. -/

namespace RewritePhysical
open RewriteTree RewriteInsert RewriteValues RewriteJob RewriteRank
open RewriteLayout RewriteDigits RewriteSchedule RewriteResume

abbrev Outside := Nat × Seq

def prefixValues (g : Format) (x : Seq) (i : Nat) :=
  if i < v g*bytes g then x i else 0

def body (g : Format) (z : Nat) (x : Seq) : Outside :=
  (z % scale g (r g),prefixValues g x)

def outside (g) (z : View) := body g z.rank z.data

def localStep (g : Format) (a b : View) : Prop :=
  a.cmd=b.cmd ∧ a.cardinality=b.cardinality ∧ a.label=b.label ∧ a.check=b.check ∧
    match a.cmd with
      | .support _ i =>
        i < r g ∧ a.data = b.data ∧
        a.rank % scale g i = b.rank % scale g i ∧
        a.rank / scale g (i+1) = b.rank / scale g (i+1)
      | .values i =>
        i < v g ∧ a.rank=b.rank ∧
        ∀ j, j < i*bytes g ∨ i*bytes g+bytes g ≤ j → a.data j = b.data j

def legal (g : Format) : Command → Prop
  | .support _ i => i < r g
  | .values i => i < v g

theorem inside {g s} (h : s < limit g) : legal g (command g s) := by
  unfold command
  unfold limit at *
  split
  · exact ‹s < r g›
  split <;> rw [legal] <;> omega

theorem one_page (g p) (x : Record p) {c} (hc : legal g c) :
    localStep g (showPage g p x true c) (showPage g p x false c) := by
  cases c with
  | support e i =>
    cases e with
    | false =>
      exact ⟨rfl,rfl,rfl,rfl,hc,rfl,(local_low _ _ _ _).symm,
        (local_high _ (sp g i) (bp g) _).symm⟩
    | true =>
      exact ⟨rfl,rfl,rfl,rfl,hc,rfl,local_low _ _ _ _,local_high _ (sp g i) (bp g) _⟩
  | values i =>
    exact ⟨rfl,rfl,rfl,rfl,hc,rfl,fun _ out => same_outside _ _ out (Nat.le_add_right _ _)⟩

theorem inserted_bytes (x : Seq) (t : Nat) (hx : Bytes x) : Bytes (insert x t) := by
  intro i
  unfold RewriteValues.insert
  split
  · exact hx _
  split
  · decide
  exact hx _

theorem identical_body {g p} (x : Record p) (hx : Bytes x.2)
    (c) (same : needed g p x c ≠ true) :
    outside g (showPage g p x true c) = outside g (showPage g p x false c) := by
  cases c with
  | support e i =>
    let f := image p (k p x) e
    have eq : digit (scale g i) (base g) (q p x) =
        digit (scale g i) (base g) (f (q p x)) := by
      apply Decidable.byContradiction
      intro ne
      exact same (decide_eq_true ne)
    have h := (same_page (f:=f) (sp g i) (bp g) (q p x)).mpr eq
    cases e
    · exact congrArg (fun z => body g z x.2) h.symm
    · exact congrArg (fun z => body g z x.2) h
  | values i =>
    have eq : part g i x.2 = part g i (insert x.2 (t p x)) := by
      apply Decidable.byContradiction
      intro ne
      exact same (decide_eq_true ne)
    exact congrArg (body g (index (full p) (inserted p x)))
      (skip g i hx (inserted_bytes x.2 (t p x) hx) eq)

def side (g p) (x : Record p) (e : Bool) (i : Nat) :=
  body g (mix (image p (k p x) e) (scale g i) (q p x)) x.2

def shifted (g p) (x : Record p) (i : Nat) :=
  body g (index (full p) (inserted p x))
    (partialImage x.2 (insert x.2 (t p x)) (i*bytes g))

def boundary (g p) (x : Record p) (s : Nat) :=
  if s < r g then side g p x false s
  else if s < 2*r g then side g p x true (2*r g-s)
  else shifted g p x (limit g-s)

theorem handoff (g p) (x : Record p) :
    side g p x false (r g) = side g p x true (r g) := by
  unfold side body
  rw [switch_top p (k p x) (q p x)]

theorem data_begin (g p) (x : Record p) :
    side g p x true 0 = shifted g p x (v g) := by
  rw [side,shifted,show scale g 0 = 1 by rfl,identity,successor]
  unfold body
  congr 1
  funext i
  unfold prefixValues partialImage
  split <;> rfl

theorem contracted (g p) (x : Record p) {s} (h : s ≤ r g) :
    boundary g p x s = side g p x false s := by
  by_cases eq : s = r g
  · have pos : 0 < r g := by cases g <;> decide
    rw [eq,boundary,if_neg (by omega),if_pos (by omega),
        show 2*r g-r g=r g by omega,handoff]
  rw [boundary,if_pos (by omega)]

theorem expanded (g p) (x : Record p) {s} (lo : r g ≤ s) (hi : s ≤ 2*r g) :
    boundary g p x s = side g p x true (2*r g-s) := by
  rw [boundary,if_neg (by omega)]
  split
  · rfl
  · rw [show s = 2*r g by omega,Nat.sub_self,limit,Nat.add_sub_cancel_left,data_begin]

theorem byte_boundary (g p) (x : Record p) {s} (lo : 2*r g ≤ s) :
    boundary g p x s = shifted g p x (limit g-s) := by
  rw [boundary,if_neg (by omega),if_neg (by omega)]

theorem middle (g p) (x : Record p) {s} (h : s < limit g) :
    outside g (seen g p x s true) = boundary g p x s ∧
    outside g (seen g p x s false) = boundary g p x (s+1) := by
  unfold seen command
  split
  · rw [contracted g p x (s:=s) (by omega),contracted g p x (s:=s+1) (by omega)]
    exact ⟨rfl,rfl⟩
  split
  · rw [expanded g p x (s:=s) (by omega) (by omega),
        expanded g p x (s:=s+1) (by omega) (by omega)]
    rw [show 2*r g-(s+1)=2*r g-1-s by omega, show 2*r g-s = 2*r g-1-s+1 by omega]
    exact ⟨rfl,rfl⟩
  · rw [byte_boundary g p x (s:=s) (by omega),byte_boundary g p x (s:=s+1) (by omega)]
    rw [show limit g-(s+1)=limit g-1-s by omega,
        show limit g-s=limit g-1-s+1 by omega]
    unfold shifted
    rw [Nat.succ_mul]
    exact ⟨rfl,rfl⟩


/-- The two outside images must be identical at a control write.
The header and all but one data page agree at a data write. -/
inductive Built (g : Format) : Outside → List View → Outside → Prop
  | done (a) : Built g a [] a
  | step {a b tail z} : localStep g a b →
      Built g (outside g b) tail z →
      Built g (outside g a) (a :: b :: tail) z

theorem sequence (g p) (x : Record p) (hx : Bytes x.2)
    (a n : Nat) (h : a+n = limit g) :
    Built g (boundary g p x a)
      (events g p x ((List.range' a n).filter (useRow g p x)))
      (boundary g p x (limit g)) := by
  induction n generalizing a with
  | zero =>
    rw [Nat.add_zero] at h
    rw [h]
    exact Built.done _
  | succ n ih =>
    have idx : a < limit g := by omega
    obtain ⟨before,after⟩ := middle g p x idx
    have last := ih (a+1) (by omega)
    rw [List.range'_succ]
    by_cases ch : useRow g p x a = true
    · rw [List.filter_cons_of_pos ch,← before]
      rw [← after] at last
      exact Built.step (one_page g p x (inside idx)) last
    · have same := identical_body x hx (command g a) ch
      change outside g (seen g p x a true) = outside g (seen g p x a false) at same
      rw [before,after] at same
      rw [List.filter_cons_of_neg ch,same]
      exact last

theorem full_plan (g p) (x : Record p) (hx : Bytes x.2) :
    Built g (body g (index (full p) (fill p false x.1)) x.2)
      (active g p x)
      (body g (index (full p) (inserted p x)) (insert x.2 (t p x))) := by
  have s := sequence g p x hx 0 (limit g) (Nat.zero_add _)
  rw [← List.range_eq_range',contracted g p x (Nat.zero_le _),side,
      show scale g 0 = 1 by rfl,identity,original,
      byte_boundary g p x (s:=limit g) (Nat.le_add_right (2*r g) (v g)),Nat.sub_self,shifted,
      Nat.zero_mul] at s
  have z : ∀ a b, partialImage a b 0 = b := by
    intro a b
    funext i
    simp [partialImage]
  rw [z] at s
  exact s

end RewritePhysical

/-! Three packed words. The first occupies one page, the second the
support pages and the third the value pages. All integers are unsigned. -/
namespace RewriteFile
open RewriteJob RewriteRank RewriteLayout RewriteDigits RewritePhysical
open RewriteInsert RewriteValues RewriteSchedule RewriteResume

def byte (z i : Nat) := z / 256^i % 256

theorem block_earlier (x a n : Nat) {i} (h : i < n) :
    byte (256^n*x+a) i = byte a i := by
  have d : 256^i*256 ∣ 256^n := by
    rw [← Nat.pow_succ]
    refine ⟨256^(n-(i+1)),?_⟩
    rw [← Nat.pow_add,Nat.add_sub_of_le h]
  unfold byte
  rw [← Nat.mod_mul_right_div_self,← Nat.mod_mod_of_dvd _ d,Nat.mul_add_mod,
      Nat.mod_mod_of_dvd _ d,Nat.mod_mul_right_div_self]

theorem byte_of {x} (hx : Bytes x) (a n i : Nat) (hi : i < n) :
    byte (block x a n) i = x (a+i) := by
  induction n with
  | zero => omega
  | succ n ih =>
    rw [block]
    by_cases eq : i=n
    · subst i
      have b := fits_block hx a n
      rw [Nat.pow_mul] at b
      change block x a n < 256^n at b
      rw [byte,Nat.mul_add_div (Nat.pow_pos (by decide)), Nat.div_eq_of_lt b,
          Nat.add_zero,Nat.mod_eq_of_lt (hx _)]
    · rw [block_earlier _ _ _ (by omega : i<n),ih (by omega)]

def Padding (x : Seq) (k : Nat) := ∀ i, k ≤ i → x i = 0

def restoreBytes (m k a b : Nat) (i : Nat) :=
  if i < m then byte a i else if i < k then byte b (i-m) else 0

theorem read_bytes {x k} (hx : Bytes x) (pad : Padding x k) (m : Nat) :
    restoreBytes m k (block x 0 m) (block x m (k-m)) = x := by
  funext i
  unfold restoreBytes
  split
  · rename_i h
    rw [byte_of hx _ _ _ h,Nat.zero_add]
  split
  · rw [byte_of hx _ _ _ (by omega),Nat.add_sub_of_le (by omega)]
  · exact (pad _ (by omega)).symm

structure RecordFields where
  n : Nat
  tag : Phase
  z : Nat
  data : Seq

structure Words where
  ctl : Nat
  ranks : Nat
  vals : Nat

def well (g : Format) (x : RecordFields) :=
  x.n ≤ RewriteCount.K ∧ valid g x.n x.tag ∧ x.z < 2^370107 ∧
  Bytes x.data ∧ Padding x.data x.n

def sizeOK (g : Format) (x : Words) :=
  x.ctl < 2^w g ∧ x.ranks < 2^(w g*r g) ∧ x.vals < 2^(w g*v g)

def write (g : Format) (x : RecordFields) : Words :=
  let m := v g*bytes g
  let upper := pack (block x.data m (x.n-m)) (highBits g) (x.z / scale g (r g))
  ⟨code g x.n (enc g x.tag) upper,x.z % scale g (r g),block x.data 0 m⟩

def read (g : Format) (f : Words) : RecordFields :=
  let m := v g*bytes g
  let k := readCount (f.ctl / 2^(w g-18))
  let top := f.ctl % 2^room g k
  let tag := dec g (f.ctl / 2^room g k % 2^tagBits k)
  ⟨k,tag,scale g (r g)*(top%2^highBits g)+f.ranks,
   restoreBytes m k f.vals (top/2^highBits g)⟩

theorem sized {g x} (ok : well g x) : sizeOK g (write g x) := by
  obtain ⟨hk,hv,hx,hb,_⟩ := ok
  let m := v g*bytes g
  have room := room_ok hk hx (p:=g) (fits_block hb m (tail g x.n))
  have top := (recover_header hk hv room).1
  have pw : scale g (r g) = 2^(w g*r g) := (Nat.pow_mul _ _ _).symm
  have hw : w g*v g = 8*m := by unfold m w; ac_rfl
  refine ⟨?_,?_,?_⟩
  · unfold write
    dsimp only
    rw [pw]
    exact top
  · rw [← pw]
    exact Nat.mod_lt _ (sp g _)
  · rw [hw]
    exact fits_block hb _ _

theorem read_write {g x} (ok : well g x) : read g (write g x) = x := by
  obtain ⟨hk,hv,hx,hb,hp⟩ := ok
  let m := v g*bytes g
  have e : scale g (r g) = 2^(w g*r g) := (Nat.pow_mul _ _ _).symm
  have room := room_ok hk hx (p:=g) (fits_block hb m (tail g x.n))
  obtain ⟨_,h0,h1,h2⟩ := recover_header hk hv room
  rw [h0] at h1 h2
  unfold tail at h0 h1 h2
  unfold m at h0 h1 h2
  unfold read write
  dsimp only
  rw [e,h0,h1,h2,(unpack (spill hx) _).1,(unpack (spill hx) _).2,
      Nat.div_add_mod,read_bytes hb hp]

end RewriteFile

namespace RewriteActive
open RewriteJob RewriteRank RewriteLayout RewriteDigits RewritePhysical
open RewriteInsert RewriteValues RewriteSchedule RewriteResume RewriteFile

def phase (g : Format) (z : View) : Phase :=
  match z.cmd with
  | .support e i => .support (if e then r g+i else i) z.check z.label
  | .values i => .value i z.label z.check

def fields (g : Format) (z : View) : RecordFields :=
  ⟨z.cardinality,phase g z,z.rank,z.data⟩

def unpackView (g : Format) (f : RecordFields) : Option View :=
  match f.tag with
  | .base _ _ => none
  | .value i t a => some ⟨.values i,f.n,f.z,f.data,t,a⟩
  | .support s c j =>
    let cmd := if s < r g then Command.support false s else .support true (s-r g)
    some ⟨cmd,f.n,f.z,f.data,j,c⟩

theorem back {g z} (l : legal g z.cmd) :
    unpackView g (fields g z) = some z := by
  cases z with
  | mk c n u x a b =>
    change legal g c at l
    cases c with
    | support e i =>
      change i < r g at l
      cases e
      · simp [unpackView,fields,phase,l]
      · simp [unpackView,fields,phase,show ¬r g+i < r g by omega]
    | values i => rfl

def input (p : Path) (x : Record p) :=
  RewriteTree.width (full p) = RewriteCount.U ∧ k p x < RewriteCount.K ∧
    Bytes x.2 ∧ Padding x.2 (k p x)

theorem result_rank {p x} (ok : input p x) :
    RewriteTree.index (full p) (inserted p x) < 2^370107 := by
  rw [← successor]
  exact capacity p (k p x) true _ (RewriteTree.within (sparse p) x.1) ok.1 ok.2.1

theorem new_pad {p x} (ok : input p x) :
    Padding (insert x.2 (t p x)) (k p x+1) := by
  intro i hi
  have u : t p x ≤ k p x := offset_le _ _
  rw [RewriteValues.insert, if_neg (by omega),if_neg (by omega)]
  exact ok.2.2.2 _ (by omega)

theorem mid_pad {p x} (ok : input p x) (j : Nat) :
    Padding (partialImage x.2 (insert x.2 (t p x)) j) (k p x+1) := by
  intro i hi
  unfold partialImage
  split
  · exact ok.2.2.2 _ (by omega)
  · exact new_pad ok _ hi

theorem mid_bytes {p x} (ok : input p x) (j : Nat) :
    Bytes (partialImage x.2 (insert x.2 (t p x)) j) := by
  intro i
  unfold partialImage
  split
  · exact ok.2.2.1 i
  · exact inserted_bytes _ _ ok.2.2.1 i

theorem slot {g p x c} (ok : input p x) (l : legal g c) (old : Bool) :
    well g (fields g (showPage g p x old c)) := by
  have ptag : address p < RewriteCount.U := by rw [← ok.1]; exact in_range p
  have small := ok.2.1
  cases c with
  | support e i =>
    change i < r g at l
    have idx : (if e then r g+i else i) < 2*r g := by split <;> omega
    let f := image p (k p x) e
    let n := number p (k p x)
    have cs := color_small g f n (scale g i) (q p x)
    have cf := capacity p (k p x) e (q p x) (RewriteTree.within (sparse p) x.1) ok.1 small
    refine ⟨Nat.le_of_lt small,⟨small,idx,cs,ptag⟩,?_,ok.2.2⟩
    change (if (if old then e else !e) then mix f (scale g i*base g) (q p x)
            else mix f (scale g i) (q p x)) < _
    by_cases side : (if old then e else !e) = true
    · rw [if_pos side,← scale_next]
      exact bound_mix (g:=g) (i:=i+1) l cf
    · rw [if_neg side]
      exact bound_mix (g:=g) (i:=i) (Nat.le_of_lt l) cf
  | values i =>
    have t0 : t p x < k p x+1 := Nat.lt_succ_of_le (offset_le _ _)
    have sz := fits_part g i (inserted_bytes x.2 (t p x) ok.2.2.1)
    have tag := witness_small (fits_part g i ok.2.2.1) sz
    let lo := i*bytes g
    let cut := if old then lo+bytes g else lo
    exact ⟨small,⟨l,t0,tag⟩,result_rank ok,mid_bytes ok cut,mid_pad ok cut⟩

def encoded (g) (z : View) := write g (fields g z)
def restart (g : Format) (file : Words) :=
  (unpackView g (RewriteFile.read g file)).bind (resume g)

theorem exists_step {g p x a b z} (h : active g p x = a ++ z::b) :
    ∃ s old, s < limit g ∧ z = seen g p x s old := by
  obtain ⟨pre,s,post,d,splitRow,view,_⟩ :=
    find_cut g p x (plan g p x) h
  exact ⟨s,d,(plan_tail splitRow).1,view⟩

theorem stored {g p x a b z} (ok : input p x) (h : active g p x = a ++ z::b) :
    well g (fields g z) ∧ legal g z.cmd := by
  obtain ⟨s,o,hs,view⟩ := exists_step h
  rw [view]
  have l := inside hs
  refine ⟨slot ok l o,?_⟩
  unfold seen
  cases e : command g s <;> rw [e] at l <;> exact l

theorem from_file (g) {j} (hj : j < RewriteCount.U)
    {x : Record (path 32 j)} (ok : input (path 32 j) x)
    {a b : List View} {z} (h : active g (path 32 j) x = a ++ z::b) :
    let file := encoded g z
    sizeOK g file ∧ restart g file = some (target (path 32 j) x,b) := by
  intro file
  obtain ⟨fit,phase_ok⟩ := stored ok h
  refine ⟨sized fit,?_⟩
  unfold file encoded restart
  rw [read_write fit,back phase_ok]
  exact exact_suffix g hj x h

end RewriteActive

/-! Locality after packing. The control word, low support digits and
low value bytes occupy disjoint ranges of the file. -/
namespace RewriteLocal
open RewriteJob RewriteRank RewriteLayout RewriteDigits RewritePhysical
open RewriteInsert RewriteValues RewriteSchedule RewriteResume RewriteFile RewriteActive

def samePayload (a b : Words) := a.ranks = b.ranks ∧ a.vals = b.vals

def sameElsewhere (g : Format) (a b : Words) :=
  a.ctl = b.ctl ∧
   ((a.vals=b.vals ∧ ∃ i, i < r g ∧
     a.ranks % scale g i = b.ranks % scale g i ∧
     a.ranks / scale g (i+1) = b.ranks / scale g (i+1)) ∨
    (a.ranks=b.ranks ∧ ∃ i, i < v g ∧ ∀ j, j < v g*bytes g →
       (j < i*bytes g ∨ i*bytes g+bytes g ≤ j) → byte a.vals j = byte b.vals j))

def outsideFields (g) (z : RecordFields) := body g z.z z.data

theorem control_write (g a b) (eq : outsideFields g a = outsideFields g b) :
    samePayload (write g a) (write g b) := by
  change (a.z % scale g (r g),prefixValues g a.data) =
    (b.z % scale g (r g),prefixValues g b.data) at eq
  obtain ⟨z,vv⟩ := Prod.mk.inj eq
  refine ⟨z,reads _ _ ?_⟩
  intro i _ h
  rw [Nat.zero_add] at h
  have e := congrFun vv i
  simp only [prefixValues,if_pos h] at e
  exact e

theorem factor {g : Format} {i} (h : i ≤ r g) :
    scale g (r g) = scale g i * scale g (r g-i) := by
  unfold scale
  rw [← Nat.pow_add,Nat.add_sub_of_le h]

theorem upper_equal {g : Format} {a b i} (h : i ≤ r g)
    (e : a / scale g i = b / scale g i) :
    a / scale g (r g) = b / scale g (r g) := by
  rw [factor h,← Nat.div_div_eq_div_mul,← Nat.div_div_eq_div_mul,e]

theorem low_equal {g : Format} {a b i} (h : i ≤ r g)
    (e : a % scale g i = b % scale g i) :
    a % scale g (r g) % scale g i = b % scale g (r g) % scale g i := by
  rw [factor h,Nat.mod_mul_right_mod,Nat.mod_mul_right_mod,e]

theorem mid_equal {g : Format} {a b i} (h : i ≤ r g)
    (e : a / scale g i = b / scale g i) :
    a % scale g (r g) / scale g i = b % scale g (r g) / scale g i := by
  rw [factor h,Nat.mod_mul_right_div_self,Nat.mod_mul_right_div_self,e]

theorem control_part {g a b} (e : localStep g a b) :
    (encoded g a).ctl = (encoded g b).ctl := by
  obtain ⟨cmd,k0,l,c,h⟩ := e
  have same : phase g a = phase g b := by unfold phase; rw [cmd,l,c]
  have top : a.rank / scale g (r g) = b.rank / scale g (r g) ∧
      ∀ j, v g*bytes g ≤ j → a.data j = b.data j := by
    split at h
    · obtain ⟨hi,d,_,eq⟩ := h
      exact ⟨upper_equal hi eq, by rw [d]; intros; rfl⟩
    · rename_i i _
      obtain ⟨hi,d,eq⟩ := h
      have le : i*bytes g+bytes g ≤ v g*bytes g := by
        rw [← Nat.succ_mul]
        exact Nat.mul_le_mul_right _ hi
      exact ⟨by rw [d],fun j hj => eq _ (.inr (Nat.le_trans le hj))⟩
  have t := reads (v g*bytes g) (b.cardinality-v g*bytes g)
    (fun i hi _ => top.2 i hi)
  unfold encoded write fields
  dsimp only
  rw [k0,same,top.1,t]

theorem data_write {g a b} (ha : Bytes a.data) (hb : Bytes b.data) (e : localStep g a b) :
    sameElsewhere g (encoded g a) (encoded g b) := by
  refine ⟨control_part e,?_⟩
  have h := e.2.2.2.2
  split at h
  · rename_i _ i _
    obtain ⟨hi,d,lo,up⟩ := h
    left
    refine ⟨?_,i,hi,low_equal (Nat.le_of_lt hi) lo,mid_equal hi up⟩
    change block a.data 0 (v g*bytes g) = block b.data 0 (v g*bytes g)
    rw [d]
  · rename_i i _
    obtain ⟨hi,d,rest⟩ := h
    right
    refine ⟨congrArg (· % scale g (r g)) d,i,hi,?_⟩
    intro j lt out
    change byte (block a.data 0 (v g*bytes g)) j = byte (block b.data 0 (v g*bytes g)) j
    rw [byte_of ha _ _ _ lt,byte_of hb _ _ _ lt,Nat.zero_add,rest j out]


inductive Chain (g : Format) : Words → List Words → Words → Prop
  | endFile {a b} (e : samePayload a b) : Chain g a [] b
  | add {a b x y tail} (ctl : samePayload a x) (dat : sameElsewhere g x y)
      (rest : Chain g y tail b) : Chain g a (x::y::tail) b

theorem physical {g i j l} (h : Built g i l j)
    (safe : ∀ z ∈ l, Bytes z.data)
    (first last : RecordFields)
    (a : outsideFields g first = i) (b : outsideFields g last = j) :
    Chain g (write g first) (l.map (encoded g)) (write g last) := by
  induction h generalizing first last with
  | done _ => exact Chain.endFile (control_write g _ _ (a.trans b.symm))
  | @step u v tail dest one _ ih =>
    have hu := safe u (by simp)
    have hv := safe v (by simp)
    have hh : ∀ z ∈ tail, Bytes z.data := by
      intro z mem
      exact safe z (by simp [mem])
    exact Chain.add (control_write g first (fields g u) a) (data_write hu hv one)
      (ih hh (fields g v) last rfl b)

def initial (p) (x : Record p) : RecordFields :=
  ⟨k p x,.base 1 (address p),RewriteTree.index (full p) (fill p false x.1),x.2⟩

def finalState (p) (x : Record p) : RecordFields :=
  ⟨k p x+1,.base 0 (address p/32),RewriteTree.index (full p) (inserted p x),
   insert x.2 (t p x)⟩

theorem endpoints {p x} (ok : input p x) (g : Format) :
    well g (initial p x) ∧ well g (finalState p x) := by
  have addr : address p < RewriteCount.U := by rw [← ok.1]; exact in_range p
  have ord : address p/32 < RewriteCount.U := Nat.lt_of_le_of_lt (Nat.div_le_self _ _) addr
  have small := ok.2.1
  have before := capacity p (k p x) false (q p x) (RewriteTree.within _ _) ok.1 small
  rw [original] at before
  exact ⟨⟨Nat.le_of_lt small,⟨by decide,addr⟩,before,ok.2.2⟩,
    ⟨small,⟨by decide,ord⟩,result_rank ok,inserted_bytes _ _ ok.2.2.1,new_pad ok⟩⟩

theorem every {g p x} (ok : input p x) {z} (h : z ∈ active g p x) :
    well g (fields g z) := by
  obtain ⟨a,b,splitList⟩ := List.append_of_mem h
  exact (stored ok splitList).1

theorem packed_chain {g p x} (ok : input p x) :
    Chain g (write g (initial p x)) ((active g p x).map (encoded g))
      (write g (finalState p x)) :=
  physical (full_plan g p x ok.2.2.1) (fun _ e => (every ok e).2.2.2.1)
    (initial p x) (finalState p x) rfl rfl

theorem insertion (g : Format) {j} (hj : j < RewriteCount.U)
    {x : Record (path 32 j)} (ok : input (path 32 j) x) :
    let p := path 32 j
    let a := initial p x
    let b := finalState p x
    let views := active g p x
    let files := views.map (encoded g)
    sizeOK g (write g a) ∧ sizeOK g (write g b) ∧
    RewriteFile.read g (write g a) = a ∧ RewriteFile.read g (write g b) = b ∧
    Chain g (write g a) files (write g b) ∧ files.length+1 ≤ writes g ∧
    (∀ u z v, views = u ++ z::v →
      sizeOK g (encoded g z) ∧ restart g (encoded g z) = some (target p x,v)) := by
  intro p a b views files
  obtain ⟨ha,hb⟩ := endpoints ok g
  refine ⟨sized ha,sized hb,read_write ha,read_write hb,packed_chain ok,?_,
    fun u z v h => from_file g hj ok h⟩
  unfold files
  rw [List.length_map]
  exact budget _ _ _

end RewriteLocal

/-! An existing position. Here x.2 stores all the digits of the old
support, including the selected one. -/
namespace RewritePositive
open RewriteJob RewriteRank RewriteLayout RewriteDigits RewritePhysical
open RewriteInsert RewriteValues RewriteSchedule RewriteResume RewriteFile RewriteActive
open RewriteLocal

def canAdd (p : Path) (x : Record p) :=
  RewriteTree.width (full p) = RewriteCount.U ∧ k p x < RewriteCount.K ∧
    Bytes x.2 ∧ Padding x.2 (k p x+1) ∧ x.2 (t p x) < 255

def oldFile (p) (x : Record p) : RecordFields :=
  ⟨k p x+1,.base 1 (address p),RewriteTree.index (full p) (inserted p x),x.2⟩

def doneFile (p) (x : Record p) : RecordFields :=
  ⟨k p x+1,.base 0 (address p / 32),RewriteTree.index (full p) (inserted p x),
    advance x.2 (t p x)⟩

def during (p) (x : Record p) (old : Bool) : RecordFields :=
  ⟨k p x+1,.base (2+x.2 (t p x)%2) (address p),RewriteTree.index (full p) (inserted p x),
    if old then x.2 else advance x.2 (t p x)⟩

theorem elsewhere (v : Seq) (t i : Nat) (h : i ≠ t) : advance v t i = v i := by
  simp [advance,increase,h]

theorem good_bytes {p x} (ok : canAdd p x) : Bytes (advance x.2 (t p x)) := by
  intro i
  by_cases h : i=t p x
  · rw [h]
    exact advance_bound _ _ ok.2.2.2.2
  · rw [elsewhere _ _ _ h]
    exact ok.2.2.1 _

theorem good_pad {p x} (ok : canAdd p x) : Padding (advance x.2 (t p x)) (k p x+1) := by
  intro i hi
  have u : t p x ≤ k p x := offset_le _ _
  rw [elsewhere _ _ _ (by omega)]
  exact ok.2.2.2.1 _ hi

theorem fits_words {p x} (ok : canAdd p x) (g : Format) :
    well g (oldFile p x) ∧ well g (doneFile p x) ∧ ∀ b, well g (during p x b) := by
  have h := capacity p (k p x) true (q p x) (RewriteTree.within _ _) ok.1 ok.2.1
  rw [successor] at h
  have addr : address p < RewriteCount.U := by rw [← ok.1]; exact in_range p
  have cur := Nat.lt_of_le_of_lt (Nat.div_le_self (address p) 32) addr
  have par : 2+x.2 (t p x)%2 < 4 := by omega
  exact ⟨⟨ok.2.1,⟨by decide,addr⟩,h,ok.2.2.1,ok.2.2.2.1⟩,
    ⟨ok.2.1,⟨by decide,cur⟩,h,good_bytes ok,good_pad ok⟩,
    fun b => ⟨ok.2.1,⟨par,addr⟩,h,by
      cases b
      · exact ⟨good_bytes ok,good_pad ok⟩
      · exact ⟨ok.2.2.1,ok.2.2.2.1⟩⟩⟩

def resumeIncrement (g : Format) (f : Words) : Option (RecordFields × Bool) :=
  let z := RewriteFile.read g f
  match z.tag with
  | .base m j =>
    let p := path 32 j
    let original := drop p (RewriteTree.unpack (full p) z.n z.z)
    let i := offset p original
    let old := decide (z.data i % 2 = m-2)
    let result := if old then advance z.data i else z.data
    some (⟨z.n,.base 0 (j/32),z.z,result⟩,old)
  | _ => none

theorem increment_ok (g) {j} (hj : j < RewriteCount.U)
    {x : Record (path 32 j)} (ok : canAdd (path 32 j) x) (b) :
    resumeIncrement g (write g (during (path 32 j) x b)) =
      some (doneFile (path 32 j) x,b) := by
  rw [resumeIncrement,read_write ((fits_words ok g).2.2 b)]
  have eq := names 32 j hj
  unfold during doneFile
  dsimp only
  rw [eq,fresh_support]
  unfold inserted
  rw [drop_fill]
  have a := positive_recovery x.2 (t (path 32 j) x) b
  have u := a.1
  have v := a.2
  unfold t at u v ⊢
  rw [Nat.add_sub_cancel_left,u,v]

def extra (g p) (x : Record p) :=
  if t p x < v g*bytes g then [write g (during p x true),write g (during p x false)]
  else []

theorem different_word {p x} (ok : canAdd p x) (g) (lt : t p x < v g*bytes g) :
    sameElsewhere g (write g (during p x true)) (write g (during p x false)) := by
  have pos : 0 < bytes g := by cases g <;> decide
  let z := t p x
  let i := z / bytes g
  have inData : i < v g := (Nat.div_lt_iff_lt_mul pos).2 lt
  have l : i*bytes g ≤ z := Nat.div_mul_le_self _ _
  have u : z < i*bytes g + bytes g := by
    have d := Nat.div_add_mod z (bytes g)
    have m := Nat.mod_lt z pos
    rw [Nat.mul_comm (bytes g) (z/bytes g)] at d
    unfold i
    omega
  have same : block x.2 (v g*bytes g) (k p x+1-v g*bytes g) =
      block (advance x.2 (t p x)) (v g*bytes g) (k p x+1-v g*bytes g) := by
    apply reads
    intro j hi _
    exact (elsewhere _ _ _ (by omega)).symm
  constructor
  · unfold write during
    simp only [Bool.false_eq_true,if_false,if_true,same]
  right
  refine ⟨rfl,i,inData,?_⟩
  intro j hj out
  have diff : j ≠ t p x := by change j ≠ z; omega
  change byte (block x.2 0 (v g*bytes g)) j =
    byte (block (advance x.2 (t p x)) 0 (v g*bytes g)) j
  rw [byte_of ok.2.2.1 _ _ _ hj,byte_of (good_bytes ok) _ _ _ hj,Nat.zero_add,elsewhere _ _ _ diff]

theorem chain (g) {p x} (ok : canAdd p x) :
    Chain g (write g (oldFile p x)) (extra g p x) (write g (doneFile p x)) := by
  rw [extra]
  split
  · rename_i lt
    exact Chain.add ⟨rfl,rfl⟩ (different_word ok g lt) (Chain.endFile ⟨rfl,rfl⟩)
  · rename_i ge
    apply Chain.endFile
    refine ⟨rfl,?_⟩
    change block x.2 0 (v g*bytes g) = block (advance x.2 (t p x)) 0 (v g*bytes g)
    apply reads
    intro i _ hi
    exact (elsewhere _ _ _ (by omega)).symm

theorem existing (g) {j} (hj : j < RewriteCount.U)
    {x : Record (path 32 j)} (ok : canAdd (path 32 j) x) :
    let p := path 32 j
    let a := oldFile p x
    let z := doneFile p x
    Chain g (write g a) (extra g p x) (write g z) ∧
    (extra g p x).length+1 = (if t p x < v g*bytes g then 3 else 1) ∧
    sizeOK g (write g a) ∧ sizeOK g (write g z) ∧
    RewriteFile.read g (write g a) = a ∧ RewriteFile.read g (write g z) = z ∧
    ∀ b, sizeOK g (write g (during p x b)) ∧
    resumeIncrement g (write g (during p x b)) = some (z,b) := by
  obtain ⟨a,z,d⟩ := fits_words ok g
  exact ⟨chain g ok,by unfold extra; split <;> rfl,sized a,sized z,
    read_write a,read_write z,fun b => ⟨sized (d b),increment_ok g hj ok b⟩⟩

end RewritePositive
