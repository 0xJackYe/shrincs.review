import Init

/-! Arithmetic bounds for a 65,536-byte sparse snapshot. The code theorem
uses a bound on the shift count. The lower bound counts only prepared
snapshots whose selected position is already nonzero. -/
namespace SnapshotCount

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

-- The next three statements use ordinary kernel reduction on natural numbers.
-- Neither a floating point approximation nor a computed decimal log is used.
set_option maxRecDepth 4096 in
set_option maxHeartbeats 10000000 in
theorem last : 4*2^(40*19268) < 3*2^524251 * product 15 0 19268 := by
  decide +kernel

set_option maxRecDepth 4096 in
set_option maxHeartbeats 10000000 in
theorem before : 4*2^(40*19267) < 3*2^524225 * product 15 0 19267 := by
  decide +kernel

set_option maxRecDepth 4096 in
set_option maxHeartbeats 10000000 in
theorem after : 2^524290 * product 15 0 19269 <
    (U-19269)^19269 * 19269 * 255 * 256^19268 := by
  decide +kernel

-- Given z choices of nonzero positions and values,
-- z = binomial(U,k) * 256^k, expressed without rational numbers.
def Counts (k z : Nat) : Prop := z * fact k = falling U k * 256^k

theorem upper {k z : Nat} (c : Counts k z) : z * fact k ≤ 2^(40*k) := by
  rw [show z * fact k = _ from c]
  refine Nat.le_trans (Nat.mul_le_mul_right _ (falling_le U k)) ?_
  rw [← Nat.mul_pow, Nat.pow_mul]
  exact Nat.le_refl _

theorem raise {k z n : Nat} (c : Counts k z) (lo : k ≤ n) (hi : n ≤ 19268) :
    z * fact n ≤ 2^(40*n) := by
  induction n with
  | zero =>
    have : k = 0 := by omega
    subst k
    exact upper c
  | succ n ih =>
    by_cases h : k = n+1
    · subst k
      exact upper c
    have step := ih (by omega) (by omega)
    rw [fact, Nat.mul_left_comm z, Nat.mul_succ 40, Nat.add_comm (40*n),
        Nat.pow_add]
    exact Nat.mul_le_mul (by omega) step

attribute [irreducible] fact falling

theorem cap {k z : Nat} (c : Counts k z) (hk : k ≤ K) :
    4*z < 3*2^(if k = K then 524251 else 524225) := by
  by_cases h : k = K
  · rw [if_pos h]
    unfold K at hk
    have v := last
    rw [fast 19268 (by decide)] at v
    have sub := Nat.mul_le_mul_left 4 (raise (n:=19268) c hk (by decide))
    rw [← Nat.mul_assoc 4 z] at sub
    exact Nat.lt_of_mul_lt_mul_right (Nat.lt_of_le_of_lt sub v)
  · rw [if_neg h]
    have v := before
    rw [fast 19267 (by decide)] at v
    unfold K at hk h
    have sub := Nat.mul_le_mul_left 4 (raise (n:=19267) c (by omega) (by decide))
    rw [← Nat.mul_assoc 4 z] at sub
    exact Nat.lt_of_mul_lt_mul_right (Nat.lt_of_le_of_lt sub v)

def heading (k : Nat) := if k = K then 34 else 49

theorem code_fits {k z shifts : Nat} (c : Counts k z) (hk : k ≤ K)
    (code : 3*2^shifts ≤ 4*z) :
    heading k + shifts + 2 ≤ 524286 := by
  let limit := if k = K then 524251 else 524225
  have h : 2^shifts < 2^limit :=
    Nat.lt_of_mul_lt_mul_left (Nat.lt_of_le_of_lt code (cap c hk))
  have le : shifts < limit := by
    apply Nat.lt_of_not_ge
    intro hn
    exact Nat.not_le_of_lt h (Nat.pow_le_pow_right (by decide) hn)
  unfold heading
  unfold limit at le
  by_cases e : k = K
  · rw [if_pos e] at le ⊢
    omega
  · rw [if_neg e] at le ⊢
    omega

-- Select one of k positive positions for the pending increment. That
-- position has 255 possible values and each of the others has 256.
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

end SnapshotCount

/-! Exact integer counts for the two halves of a split. -/
namespace SnapshotBinom
open SnapshotCount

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

end SnapshotBinom

/-! Multiplicative losses in integer interval coding. All arithmetic is
over natural numbers. A step has A equally likely possible completions
and B of those completions survive our choice. -/
namespace SnapshotLoss

def Good (Q W V A B d : Nat) := (Q-d) * W * B ≤ Q * V * A

variable {Q W V Z A B C d e : Nat}

theorem add_loss (Q d e : Nat) :
    (Q-(d+e))*Q ≤ (Q-d)*(Q-e) := by
  by_cases h : d+e ≤ Q
  · let r := Q - (d+e)
    have a : Q-d = r+e := by unfold r; omega
    have b : Q-e = r+d := by unfold r; omega
    change r*Q ≤ _
    rw [a,b]
    calc
      r*Q ≤ r*Q + e*d := Nat.le_add_right _ _
      _ = (r+e)*(r+d) := by
        conv => lhs; lhs; rhs; rw [show Q = r+e+d by unfold r; omega]
        simp only [Nat.mul_add,Nat.add_mul]
        ac_rfl
  · rw [Nat.sub_eq_zero_of_le (by omega : Q ≤ d+e), Nat.zero_mul]
    exact Nat.zero_le _

theorem compose (q : 0 < Q) (b : 0 < B)
    (ab : Good Q W V A B d) (bc : Good Q V Z B C e) :
    Good Q W Z A C (d+e) := by
  unfold Good at *
  apply Nat.le_of_mul_le_mul_right _ (Nat.mul_pos q b)
  calc
    (Q-(d+e))*W*C*(Q*B) = (Q-(d+e))*Q*(W*C*B) := by ac_rfl
    _ ≤ (Q-d)*(Q-e)*(W*C*B) := Nat.mul_le_mul_right _ (add_loss _ _ _)
    _ = (Q-d)*W*B*((Q-e)*C) := by ac_rfl
    _ ≤ Q*V*A*((Q-e)*C) := Nat.mul_le_mul_right _ ab
    _ = (Q-e)*V*C*(Q*A) := by ac_rfl
    _ ≤ Q*Z*B*(Q*A) := Nat.mul_le_mul_right _ bc
    _ = Q*Z*A*(Q*B) := by ac_rfl

theorem context (ok : Good Q W V A B d) (n : Nat) :
    Good Q W V (A*n) (B*n) d := by
  unfold Good at *
  rw [← Nat.mul_assoc, ← Nat.mul_assoc (Q*V)]
  exact Nat.mul_le_mul_right _ ok

theorem expand (ok : Good Q W V A B d) (n : Nat) :
    Good Q (W*n) (V*n) A B d := by
  unfold Good at *
  calc
    _ = ((Q-d)*W*B)*n := by ac_rfl
    _ ≤ (Q*V*A)*n := Nat.mul_le_mul_right _ ok
    _ = _ := by ac_rfl

-- Local bounds. If the difference of the two scaled areas is at most
-- d copies of W*B, the selected interval is wide enough for its charge.
theorem area (h : Q*W*B ≤ Q*V*A + d*W*B) : Good Q W V A B d := by
  unfold Good
  rwa [Nat.sub_mul, Nat.sub_mul, Nat.sub_le_iff_le_add]

theorem positive (h : Good Q W V A B d) (w : 0 < W) (b : 0 < B)
    (tax : d < Q) : 0 < V := by
  by_cases v : V = 0
  · have p := Nat.mul_pos (Nat.mul_pos (Nat.sub_pos_of_lt tax) w) b
    unfold Good at h
    rw [v, Nat.mul_zero, Nat.zero_mul] at h
    exact False.elim (Nat.not_le_of_lt p h)
  · omega

-- In a uniform split the width of cell i is the difference of two floors.
def width (W i m : Nat) := W*(i+1)/m - W*i/m

theorem uniform {m : Nat} (i : Nat) (hm : 0 < m) (w : Q ≤ W) :
    Good Q W (width W i m) m 1 m := by
  have base := Nat.div_mul_le_self (W*i) m
  have next := Nat.lt_div_mul_add (a:=W*(i+1)) hm
  rw [Nat.mul_succ] at next
  have he : W ≤ width W i m * m + m := by
    unfold width
    rw [Nat.sub_mul, Nat.mul_succ W i]
    omega
  apply area
  rw [Nat.mul_one, Nat.mul_one]
  calc
    Q*W ≤ Q*(width W i m*m + m) := Nat.mul_le_mul_left _ he
    _ = Q*width W i m*m + m*Q := by rw [Nat.mul_add, Nat.mul_assoc, Nat.mul_comm m Q]
    _ ≤ _ := Nat.add_le_add_left (Nat.mul_le_mul_left m w) _

theorem byte_inverse {i m point : Nat} (hm : 0 < m)
    (low : W*i/m ≤ point) (high : point < W*(i+1)/m) :
    ((point+1)*m-1)/W = i := by
  have lo := (Nat.div_lt_iff_lt_mul hm).mp (show W*i/m < point+1 from Nat.lt_succ_of_le low)
  have hi := (Nat.le_div_iff_mul_le hm).mp (show point+1 ≤ _ from high)
  apply Nat.div_eq_of_lt_le
  · rw [Nat.mul_comm i]
    omega
  · rw [Nat.mul_comm (i+1)]
    omega

-- The current group has weight B. The remaining total, including it, is A.
-- T/Q rounds the ideal tail ratio A/B upwards with additive error at most E/Q.
structure Estimate (Q T A B E M : Nat) : Prop where
  positive : 0 < B
  lower : Q*A ≤ T*B
  upper : T*B ≤ Q*A + E*B
  count : A ≤ M*B

variable {T E M : Nat}

theorem estimate_start (Q : Nat) (p : 0 < B) : Estimate Q Q B B 0 1 :=
  ⟨p, Nat.le_refl _, by simp, by simp⟩

theorem estimate_size (h : Estimate Q T A B E M) : T ≤ M*Q + E := by
  apply Nat.le_of_mul_le_mul_right _ h.positive
  calc
    T*B ≤ Q*A + E*B := h.upper
    _ ≤ Q*(M*B) + E*B := Nat.add_le_add_right (Nat.mul_le_mul_left _ h.count) _
    _ = (M*Q+E)*B := by rw [Nat.add_mul,Nat.mul_comm M Q,Nat.mul_assoc]

theorem yes (h : Estimate Q T A B E M) (q : 0 < Q) (w : Q ≤ W) (t : Q < T) :
    Good Q W (W*Q/T) A B (M+E) := by
  let v := W*Q/T
  have div := Nat.lt_mul_div_succ (W*Q) (by omega : 0 < T)
  have small : v+1 ≤ W := by
    apply (Nat.div_lt_iff_lt_mul (show 0 < T by omega)).mpr
    exact Nat.mul_lt_mul_of_pos_left t (Nat.lt_of_lt_of_le q w)
  apply area
  calc
    Q*W*B = W*Q*B := by rw [Nat.mul_comm Q W]
    _ ≤ T*(v+1)*B := Nat.mul_le_mul_right _ (Nat.le_of_lt div)
    _ = (v+1)*(T*B) := by ac_rfl
    _ ≤ (v+1)*(Q*A+E*B) := Nat.mul_le_mul_left _ h.upper
    _ = Q*v*A + Q*A + (v+1)*(E*B) := by
      rw [Nat.mul_add,Nat.add_mul,Nat.one_mul, Nat.mul_comm Q v, Nat.mul_assoc v]
    _ ≤ Q*v*A + W*(M*B) + W*(E*B) :=
      Nat.add_le_add (Nat.add_le_add_left (Nat.mul_le_mul w h.count) _)
        (Nat.mul_le_mul_right _ small)
    _ = Q*v*A + (M+E)*W*B := by
      simp only [Nat.add_mul]
      ac_rfl

theorem no (h : Estimate Q T A B E M) (q : 0 < Q) (W : Nat) :
    Good Q W (W-W*Q/T) A (A-B) 0 := by
  let v := W*Q/T
  have small : v*A ≤ W*B := by
    apply Nat.le_of_mul_le_mul_left _ q
    calc
      Q*(v*A) = v*(Q*A) := by ac_rfl
      _ ≤ v*(T*B) := Nat.mul_le_mul_left _ h.lower
      _ = v*T*B := by ac_rfl
      _ ≤ W*Q*B := Nat.mul_le_mul_right _ (Nat.div_mul_le_self _ _)
      _ = Q*(W*B) := by ac_rfl
  unfold Good
  rw [Nat.sub_zero, Nat.mul_assoc, Nat.mul_assoc Q (W-_)]
  apply Nat.mul_le_mul_left
  rw [Nat.mul_sub_left_distrib,Nat.sub_mul]
  exact Nat.sub_le_sub_left small _

end SnapshotLoss

/-! Computing the probability of a paired split with two roundings.
Weights can be huge in the proof, but are not inputs to the code. -/
namespace SnapshotRatio
open SnapshotLoss

def up (x b : Nat) := (x+b-1)/b
def part (y r d : Nat) := y - (y*r/d)
def advance (T a b r d : Nat) := part (up (T*a) b) r d

theorem up_bounds {b : Nat} (h : 0 < b) (x : Nat) :
    x ≤ up x b*b ∧ up x b*b ≤ x+b := by
  have a := Nat.lt_div_mul_add (a:= x+b-1) h
  have c := Nat.div_mul_le_self (x+b-1) b
  unfold up
  omega

theorem part_bounds {d r : Nat} (h : 0 < d) (hr : r ≤ d) (y : Nat) :
    y*(d-r) ≤ part y r d*d ∧ part y r d*d ≤ y*(d-r)+d := by
  have low := Nat.div_mul_le_self (y*r) d
  have high := Nat.lt_div_mul_add (a:=y*r) h
  have small := Nat.mul_le_mul_left y hr
  unfold part
  rw [Nat.sub_mul,Nat.mul_sub_left_distrib]
  omega

theorem advance_bounds {b d r : Nat} (hb : 0 < b) (hd : 0 < d)
    (hr : r ≤ d) (T a : Nat) :
    T*a*(d-r) ≤ advance T a b r d*(b*d) ∧
    advance T a b r d*(b*d) ≤ T*a*(d-r) + 2*(b*d) := by
  let y := up (T*a) b
  let v := part y r d
  have f := up_bounds hb (T*a)
  have g := part_bounds hd hr y
  change _ ≤ v*(b*d) ∧ v*(b*d) ≤ _
  constructor
  · calc
      T*a*(d-r) ≤ y*b*(d-r) := Nat.mul_le_mul_right _ f.1
      _ = y*(d-r)*b := by ac_rfl
      _ ≤ v*d*b := Nat.mul_le_mul_right _ g.1
      _ = _ := by ac_rfl
  · calc
      v*(b*d) = v*d*b := by ac_rfl
      _ ≤ (y*(d-r)+d)*b := Nat.mul_le_mul_right _ g.2
      _ = y*b*(d-r)+b*d := by rw [Nat.add_mul]; ac_rfl
      _ ≤ (T*a+b)*(d-r)+b*d := Nat.add_le_add_right (Nat.mul_le_mul_right _ f.2) _
      _ ≤ T*a*(d-r)+b*d+b*d := by
        rw [Nat.add_mul]
        exact Nat.add_le_add_right (Nat.add_le_add_left (Nat.mul_le_mul_left _ (Nat.sub_le _ _)) _) _
      _ = _ := by rw [Nat.two_mul, Nat.add_assoc]

variable {Q T A B C E M a b r d factor : Nat}

-- B/C = a*(d-r)/(b*d) is the ratio of the previous paired weight
-- to the new one. factor is 1, except for a singleton at the centre.
theorem weighted (hb : 0 < b) (hd : 0 < d) (hr : r ≤ d)
    (rel : B*(b*d) = C*(a*(d-r))) (T : Nat) :
    T*B ≤ advance T a b r d*C ∧
    advance T a b r d*C ≤ T*B + 2*C := by
  obtain ⟨lo,hi⟩ := advance_bounds hb hd hr T a
  have p := Nat.mul_pos hb hd
  constructor
  · apply Nat.le_of_mul_le_mul_right _ p
    calc
      T*B*(b*d) = T*(C*(a*(d-r))) := by rw [Nat.mul_assoc T B,rel]
      _ = T*a*(d-r)*C := by ac_rfl
      _ ≤ advance T a b r d*(b*d)*C := Nat.mul_le_mul_right C lo
      _ = _ := by ac_rfl
  · apply Nat.le_of_mul_le_mul_right _ p
    calc
      advance T a b r d*C*(b*d) = advance T a b r d*(b*d)*C := by ac_rfl
      _ ≤ (T*a*(d-r) + 2*(b*d))*C := Nat.mul_le_mul_right C hi
      _ = (T*B + 2*C)*(b*d) := by
        rw [Nat.add_mul,Nat.add_mul, Nat.mul_assoc T B,rel]
        ac_rfl

theorem next_estimate (old : Estimate Q T A B E M)
    (hc : 0 < C) (hb : 0 < b) (hd : 0 < d) (hr : r ≤ d)
    (rel : B*(b*d) = C*(a*(d-r))) (step : B ≤ factor*C) :
    Estimate Q (Q+advance T a b r d) (A+C) C (E*factor+2) (M*factor+1) := by
  obtain ⟨lo,hi⟩ := weighted hb hd hr rel T
  constructor
  · exact hc
  · rw [Nat.mul_add,Nat.add_mul,Nat.add_comm (Q*C)]
    exact Nat.add_le_add_right (Nat.le_trans old.lower lo) _
  · calc
      _ = Q*C+advance T a b r d*C := Nat.add_mul _ _ _
      _ ≤ Q*C+(T*B+2*C) := Nat.add_le_add_left hi _
      _ ≤ Q*C+(Q*A+E*B+2*C) := Nat.add_le_add_left (Nat.add_le_add_right old.upper _) _
      _ ≤ Q*C+(Q*A+E*(factor*C)+2*C) := Nat.add_le_add_left (Nat.add_le_add_right
        (Nat.add_le_add_left (Nat.mul_le_mul_left E step) _) _) _
      _ = _ := by rw [Nat.mul_add, Nat.add_mul]; ac_rfl
  · calc
      A+C ≤ M*B+C := Nat.add_le_add_right old.count _
      _ ≤ M*(factor*C)+C := Nat.add_le_add_right (Nat.mul_le_mul_left _ step) _
      _ = _ := by rw [Nat.add_mul,Nat.one_mul,Nat.mul_assoc]

-- Recover the one-sided estimate needed by a branch and its complement.
theorem choice (h : Estimate Q T A B E M) {W : Nat} (q : 0 < Q)
    (w : Q ≤ W) (more : B < A) (tiny : M+E < Q) :
    0 < W*Q/T ∧ W*Q/T < W ∧
    Good Q W (W*Q/T) A B (M+E) ∧ Good Q W (W-W*Q/T) A (A-B) 0 := by
  have t : Q < T :=
    Nat.lt_of_mul_lt_mul_right (Nat.lt_of_lt_of_le (Nat.mul_lt_mul_of_pos_left more q) h.lower)
  have pos := Nat.lt_of_lt_of_le q w
  have ok := yes h q w t
  refine ⟨positive ok pos h.positive tiny, ?_, ok, no h q W⟩
  exact (Nat.div_lt_iff_lt_mul (Nat.lt_trans q t)).mpr (Nat.mul_lt_mul_of_pos_left t pos)

-- Every bound below is on an integer actually used by the ratio update.
-- The code stores t/2 + 1 tail entries, each one an unsigned 64-bit word.
set_option maxRecDepth 2048 in
theorem machine {T i t h W m : Nat} (ht : t ≤ 19268) (hi : 2*i ≤ t)
    (hf : t ≤ h) (hs : h ≤ 2^31) (hm : m ≤ 2)
    (hx : T ≤ (t+1)*2^30+2*t) (hw : W ≤ 2^32) :
    t/2+1 ≤ 9635 ∧
    W*2^30 < 2^64 ∧
    T*m*i+(t-i+1) < 2^64 ∧
    (t-i+1) > 0 ∧ h-i+1 > 0 ∧ t-2*i+1 ≤ h-i+1 ∧ h+1 < 2^64 ∧
    2^30+up (T*(m*i)) (t-i+1) < 2^64 ∧
    up (T*(m*i)) (t-i+1)*(t-2*i+1) < 2^64 := by
  have tx : T ≤ 19269*2^30 + 2*19268 :=
    Nat.le_trans hx (Nat.add_le_add (Nat.mul_le_mul_right _ (Nat.succ_le_succ ht))
        (Nat.mul_le_mul_left 2 ht))
  have lim : T*m*i ≤ (19269*2^30 + 2*19268)*2*9634 :=
    Nat.mul_le_mul (Nat.mul_le_mul tx hm) (by omega)
  have pw := Nat.mul_le_mul_right (2^30) hw
  have small : up (T*(m*i)) (t-i+1) ≤ T*2+1 := by
    unfold up
    rw [Nat.div_le_iff_le_mul (by omega)]
    have l : m*i ≤ 2*(t-i+1) :=
      Nat.le_trans (Nat.mul_le_mul_right _ hm) (by omega)
    have pr := Nat.mul_le_mul_left T l
    rw [← Nat.mul_assoc T 2] at pr
    rw [Nat.add_mul, Nat.one_mul]
    omega
  have u : up (T*(m*i)) (t-i+1) ≤ (19269*2^30 + 2*19268)*2+1 := by omega
  have v : up (T*(m*i)) (t-i+1)*(t-2*i+1) ≤
      ((19269*2^30 + 2*19268)*2+1)*19269 := Nat.mul_le_mul u (by omega)
  omega

end SnapshotRatio

/-! Pair equal weights in the count split, then visit groups from the centre
to the edge. The outermost group is implicit if all other groups are passed. -/
namespace SnapshotPair
open SnapshotBinom SnapshotRatio SnapshotLoss

theorem split_sum (f : Nat → Nat) (a b : Nat) :
    sum f (a+b) = sum f a + sum (fun i => f (a+i)) b := by
  induction b with
  | zero => simp [sum]
  | succ b ih =>
    rw [Nat.add_succ, sum.eq_2 f, ih, sum.eq_2 (fun i => f (a+i)) b, Nat.add_assoc]

theorem reflect_sum {a b t : Nat} (f : Nat → Nat) (h : a+b=t+1)
    (symm : ∀ i, i ≤ t → f (t-i) = f i) :
    sum (fun i => f (a+i)) b = sum f b := by
  induction b generalizing a with
  | zero => rfl
  | succ b ih =>
    rw [head, sum.eq_2 f b]
    have sa : f a = f b := by
      have := symm b (by omega)
      rw [show t-b = a by omega] at this
      exact this
    have rest : sum (fun i => f (a+(i+1))) b = sum f b := by
      rw [← ih (a:=a+1) (by omega)]
      apply same
      intro i _
      rw [show a+(i+1)=a+1+i by omega]
    rw [rest,Nat.add_zero,sa,Nat.add_comm]

def group (h t i : Nat) :=
  if 2*i=t then pair h h t i else 2*pair h h t i

def mass (h t i : Nat) := sum (group h t) (i+1)

theorem middle (h t : Nat) : mass h t (t/2) = choose (h+h) t := by
  let k := t/2
  let f := pair h h t
  have symm : ∀ i, i ≤ t → f (t-i) = f i := by
    intro i hi
    unfold f pair
    rw [show t-(t-i) = i by omega,Nat.mul_comm]
  have prefix_sum : sum (group h t) k = 2*sum f k := by
    rw [← twice]
    apply same
    intro i hi
    rw [group, if_neg (by unfold k at hi; omega)]
  rw [← vandermonde h h t]
  change sum (group h t) (k+1) = sum f (t+1)
  rw [sum.eq_2 (group h t), prefix_sum, group]
  have pos : 2*k ≤ t ∧ t < 2*k+2 := by unfold k; omega
  by_cases he : 2*k=t
  · rw [if_pos he]
    have s := split_sum f (k+1) k
    rw [reflect_sum f (show k+1+k=t+1 by omega) symm, sum.eq_2 f k,
        show k+1+k=t+1 by omega] at s
    rw [s,Nat.two_mul]
    change sum f k + sum f k + f k = _
    ac_rfl
  · rw [if_neg he]
    have s := split_sum f (k+1) (k+1)
    rw [reflect_sum f (show k+1+(k+1)=t+1 by omega) symm,
        sum.eq_2 f k, show k+1+(k+1)=t+1 by omega] at s
    rw [s, Nat.two_mul, Nat.two_mul]
    change sum f k + sum f k + (f k + f k) = _
    ac_rfl

variable {h t i : Nat}

theorem group_pos (size : t ≤ h) (at_most : 2*i ≤ t) :
    0 < group h t i := by
  have p : 0 < pair h h t i := Nat.mul_pos
    (SnapshotBinom.positive (by omega)) (SnapshotBinom.positive (by omega))
  unfold group
  split <;> omega

theorem more (size : t ≤ h) (at_most : 2*(i+1) ≤ t) :
    group h t (i+1) < mass h t (i+1) := by
  have pos := group_pos size (show 2*i ≤ t by omega)
  rw [mass,sum.eq_2 _ (i+1),sum.eq_2 _ i]
  omega

def mult (t i : Nat) := if 2*i=t then 2 else 1

theorem balance (size : t ≤ h) (at_most : 2*(i+1) ≤ t) :
    group h t i * ((t-i)*(h-i)) =
    group h t (i+1) * ((mult t (i+1)*(i+1))*((h-i)-(t-2*(i+1)+1))) := by
  have l := adjacent h i
  have r := adjacent h (t-(i+1))
  rw [show t-(i+1)+1 = t-i by omega,
      show h-(t-(i+1)) = (h-i)-(t-2*(i+1)+1) by omega] at r
  have base : pair h h t i * ((t-i)*(h-i)) =
      pair h h t (i+1) * ((i+1)*((h-i)-(t-2*(i+1)+1))) := by
    unfold pair
    calc
      _ = ((h-i)*choose h i) * (choose h (t-i)*(t-i)) := by ac_rfl
      _ = _ := by rw [← l,r]; ac_rfl
  have expand : group h t (i+1)*mult t (i+1) = 2*pair h h t (i+1) := by
    unfold mult group
    split <;> simp [Nat.mul_comm]
  rw [group, if_neg (show ¬ 2*i=t by omega)]
  calc
    _ = 2*(pair h h t i*((t-i)*(h-i))) := by ac_rfl
    _ = 2*(pair h h t (i+1)*((i+1)*((h-i)-(t-2*(i+1)+1)))) := by rw [base]
    _ = _ := by rw [← Nat.mul_assoc,← expand]; ac_rfl

theorem step (size : t ≤ h) (at_most : 2*(i+1) ≤ t) :
    group h t i ≤ mult t (i+1)*group h t (i+1) := by
  apply Nat.le_of_mul_le_mul_right _
    (Nat.mul_pos (by omega : 0 < t-i) (by omega : 0 < h-i))
  rw [balance size at_most]
  calc
    _ ≤ group h t (i+1)*((mult t (i+1)*(t-i))*(h-i)) :=
      Nat.mul_le_mul_left _ (Nat.mul_le_mul (Nat.mul_le_mul_left _ (by omega)) (Nat.sub_le _ _))
    _ = _ := by ac_rfl

def scale (q h t : Nat) : Nat → Nat
  | 0 => q
  | i+1 => q + advance (scale q h t i) (mult t (i+1)*(i+1))
      (t-i) (t-2*(i+1)+1) (h-i)

def error (t i : Nat) := if 2*i=t then 4*i else 2*i
def volume (t i : Nat) := if 2*i=t then 2*i+1 else i+1

theorem next_mass (h t i : Nat) :
    mass h t (i+1) = mass h t i + group h t (i+1) := by
  rw [mass, sum.eq_2 _ (i+1), mass]

theorem relax {Q T A B e m f n : Nat} (est : Estimate Q T A B e m)
    (hz : e ≤ f) (hv : m ≤ n) : Estimate Q T A B f n :=
  ⟨est.positive,est.lower,
    Nat.le_trans est.upper (Nat.add_le_add_left (Nat.mul_le_mul_right _ hz) _),
    Nat.le_trans est.count (Nat.mul_le_mul_right _ hv)⟩

theorem rounded (q : Nat) (size : t ≤ h) (hi : 2*i ≤ t) :
    Estimate q (scale q h t i) (mass h t i) (group h t i) (error t i) (volume t i) := by
  induction i with
  | zero =>
    have st := estimate_start q (group_pos size (show 2*0 ≤ t by omega))
    simpa [scale, mass, sum, error, volume] using st
  | succ i ih =>
    have prev := ih (by omega)
    have a := next_estimate prev (group_pos size hi)
      (show 0 < t-i by omega) (show 0 < h-i by omega)
      (show t-2*(i+1)+1 ≤ h-i by omega) (balance size hi) (step size hi)
    rw [scale.eq_2, next_mass]
    apply relax a
    · unfold error mult
      rw [if_neg (show ¬ 2*i=t by omega)]
      split <;> omega
    · unfold volume mult
      rw [if_neg (show ¬ 2*i=t by omega)]
      split <;> omega

theorem estimate (q : Nat) (size : t ≤ h) (hi : 2*i ≤ t) :
    Estimate q (scale q h t i) (mass h t i) (group h t i) (2*t) (t+1) := by
  apply relax (rounded q size hi)
  · unfold error
    split <;> omega
  · unfold volume
    split <;> omega

theorem stored_bound (q : Nat) (size : t ≤ h) (hi : 2*i ≤ t) :
    scale q h t i ≤ (t+1)*q+2*t := estimate_size (estimate q size hi)

theorem decision {W : Nat} (size : t ≤ h) (hi : 2*(i+1) ≤ t) (cap : t ≤ 19268)
    (w : 2^30 ≤ W) :
    let p := W*2^30 / scale (2^30) h t (i+1)
    0 < p ∧ p < W ∧
    Good (2^30) W p (mass h t (i+1)) (group h t (i+1)) (t+1+2*t) ∧
    Good (2^30) W (W-p) (mass h t (i+1)) (mass h t i) 0 := by
  have a := choice (estimate (2^30) size hi) (by decide) w (more size hi) (by omega)
  rw [show mass h t (i+1) - group h t (i+1) = mass h t i by
        rw [next_mass,Nat.add_sub_cancel]] at a
  exact a

end SnapshotPair

/-! A code is a sequence of integer interval decisions. Run abstracts out
the renormalizer. It may choose ANY number of doublings at each step,
provided each new decision starts with width at least Q. -/
namespace SnapshotPlan
open SnapshotLoss SnapshotPair SnapshotBinom

def Q : Nat := 2^30

inductive Op where
  | accept (scale : Nat)
  | decline (scale : Nat)
  | uniform (i m : Nat)

def raw : Op → Nat → Nat
  | .accept s, w => w*Q/s
  | .decline s, w => w - w*Q/s
  | .uniform i m, w => width w i m

inductive Code where
  | empty
  | one (op : Op)
  | both (left right : Code)

def Run : Code → Nat → Nat → Nat → Prop
  | .empty, w, v, n => v=w ∧ n=0
  | .one o, w, v, n => Q ≤ w ∧ v=raw o w * 2^n
  | .both a b, w, v, n => ∃ m i j, Run a w m i ∧ Run b m v j ∧ n=i+j

def Legal : Code → Prop
  | .empty => True
  | .one o => ∀ w, Q ≤ w → 0 < raw o w ∧ raw o w ≤ w
  | .both a b => Legal a ∧ Legal b

structure Bill (p : Code) (a b d : Nat) : Prop where
  live : Legal p
  cost : ∀ w v n, Run p w v n → Good Q (w*2^n) v a b d

variable {p r : Code} {a b c d e : Nat}

theorem relax (h : Bill p a b d) (small : d ≤ e) : Bill p a b e := by
  refine ⟨h.live,?_⟩
  intro w v n run
  apply Nat.le_trans _ (h.cost w v n run)
  exact Nat.mul_le_mul_right _ (Nat.mul_le_mul_right _ (Nat.sub_le_sub_left small _))

theorem empty (a : Nat) : Bill .empty a a 0 := by
  refine ⟨True.intro,?_⟩
  intro w v n run
  obtain ⟨rfl,rfl⟩ := run
  simp [Good]

theorem one (o : Op) (h : ∀ w, Q ≤ w → 0 < raw o w ∧ raw o w ≤ w ∧
    Good Q w (raw o w) a b d) : Bill (.one o) a b d := by
  constructor
  · intro w hw
    exact ⟨(h w hw).1,(h w hw).2.1⟩
  · intro w v n run
    obtain ⟨hw,rfl⟩ := run
    exact expand (h w hw).2.2 (2^n)

theorem join (left : Bill p a b d) (right : Bill r b c e) (pos : 0 < b) :
    Bill (.both p r) a c (d+e) := by
  refine ⟨⟨left.live,right.live⟩,?_⟩
  intro w v n run
  obtain ⟨m,i,j,l,r',rfl⟩ := run
  rw [Nat.pow_add,← Nat.mul_assoc]
  exact compose (by decide) pos (expand (left.cost w m i l) _) (right.cost m v j r')

theorem carry (h : Bill p a b d) (x : Nat) : Bill p (a*x) (b*x) d :=
  ⟨h.live,fun _ _ _ run => context (h.cost _ _ _ run) _⟩

theorem even {i m : Nat} (small : m < Q) (inside : i < m) :
    Bill (.one (.uniform i m)) m 1 m := by
  apply one
  intro w hw
  have pm : 0 < m := by omega
  have ok := uniform i pm hw
  have top : w*(i+1)/m ≤ w := by
    have a := Nat.mul_le_mul_left w (show i+1 ≤ m from inside)
    have b := Nat.div_mul_le_self (w*(i+1)) m
    exact Nat.le_of_mul_le_mul_right (Nat.le_trans b a) pm
  refine ⟨SnapshotLoss.positive ok (by omega) (by decide) small, ?_,ok⟩
  exact Nat.le_trans (Nat.sub_le _ _) top

def tests (h t j : Nat) : Nat → Code
  | 0 => .empty
  | i+1 =>
    let s := scale Q h t (i+1)
    if j=i+1 then .one (.accept s)
    else .both (.one (.decline s)) (tests h t j i)

variable {h t i j : Nat}

theorem trials (size : t ≤ h) (cap : t ≤ 19268) (reach : 2*i ≤ t) (want : j ≤ i) :
    Bill (tests h t j i) (mass h t i) (group h t j) (t+1+2*t) := by
  induction i with
  | zero =>
    have : j=0 := by omega
    subst j
    have eq : mass h t 0 = group h t 0 := by simp [mass,sum]
    rw [eq,tests]
    exact relax (empty _) (Nat.zero_le _)
  | succ i ih =>
    by_cases found : j=i+1
    · subst j
      simp only [tests, if_pos]
      apply one
      intro w hw
      have a := decision size reach cap hw
      exact ⟨a.1, Nat.le_of_lt a.2.1, a.2.2.1⟩
    · simp only [tests, if_neg found]
      have drop : Bill (.one (.decline (scale Q h t (i+1)))) (mass h t (i+1)) (mass h t i) 0 := by
        apply one
        intro w hw
        have a := decision size reach cap hw
        exact ⟨Nat.sub_pos_of_lt a.2.1,Nat.sub_le _ _,a.2.2.2⟩
      have pos : 0 < mass h t i := by
        have pg := group_pos size (show 2*i ≤ t by omega)
        rw [mass,sum.eq_2]
        omega
      simpa only [Nat.zero_add] using join drop (ih (by omega) (by omega)) pos

def takeGroup (h t x : Nat) : Code :=
  let j := min x (t-x)
  .both (tests h t j (t/2))
    (if 2*j=t then .empty else .one (.uniform (if x=j then 0 else 1) 2))

theorem selected {x : Nat} (size : t ≤ h) (cap : t ≤ 19268) (inside : x ≤ t) :
    Bill (takeGroup h t x) (choose (h+h) t) (pair h h t x) (3*t+3) := by
  let j := min x (t-x)
  have high : 2*j ≤ t := by unfold j; omega
  have tw : pair h h t j = pair h h t x := by
    unfold j pair
    by_cases m : x ≤ t-x
    · rw [Nat.min_eq_left m]
    · rw [Nat.min_eq_right (by omega : t-x ≤ x), show t-(t-x)=x by omega,Nat.mul_comm]
  have l := trials size cap (show 2*(t/2) ≤ t by omega) (show j ≤ t/2 by omega)
  rw [middle] at l
  have r : Bill (if 2*j=t then .empty else .one (.uniform (if x=j then 0 else 1) 2))
      (group h t j) (pair h h t x) 2 := by
    rw [group,tw]
    split
    · exact relax (empty _) (by decide)
    · have o : (if x=j then 0 else 1) < 2 := by split <;> decide
      simpa only [Nat.one_mul] using carry (even (by decide : 2 < Q) o) (pair h h t x)
  exact relax (join l r (group_pos size high)) (by omega)

def split (h n left : Nat) :=
  takeGroup h (min n (h+h-n)) (if n ≤ h then left else h-left)

theorem halves {l r : Nat} (left : l ≤ h) (right : r ≤ h) (cap : l+r ≤ 19268)
    (nonempty : 0 < l+r) :
    Bill (split h (l+r) l) (choose (h+h) (l+r)) (choose h l*choose h r) (6*(l+r)) := by
  unfold split
  by_cases small : l+r ≤ h
  · rw [if_pos small, Nat.min_eq_left (show l+r ≤ h+h-(l+r) by omega)]
    have s := selected small cap (show l ≤ l+r by omega)
    rw [pair, show l+r-l=r by omega] at s
    exact relax s (by omega)
  · rw [if_neg small, Nat.min_eq_right (show h+h-(l+r) ≤ l+r by omega)]
    have s := selected (show h+h-(l+r) ≤ h by omega) (by omega)
      (show h-l ≤ h+h-(l+r) by omega)
    rw [complement (show l+r ≤ h+h by omega),pair,
        show h+h-(l+r)-(h-l)=h-r by omega,complement left,complement right] at s
    exact relax s (by omega)

end SnapshotPlan

/-! Combine arbitrary occupied subtrees and account for every nonzero byte.
This proves a size guarantee at the level of the decision sequence. -/
namespace SnapshotLimit
open SnapshotPlan SnapshotBinom SnapshotCount

-- k occupied leaves among 2^h positions, each with 256 positive values.
def population (h k : Nat) := choose (2^h) k * 256^k

theorem mass_pos {h k : Nat} (le : k ≤ 2^h) : 0 < population h k :=
  Nat.mul_pos (positive le) (Nat.pow_pos (by decide))

theorem census (k : Nat) : Counts k (population 32 k) := by
  unfold Counts population U
  rw [Nat.mul_right_comm, factorial]

inductive Tree : Nat → Nat → Code → Prop where
  | vacant (h : Nat) : Tree h 0 .empty
  | item {i : Nat} (ok : i < 256) : Tree 0 1 (.one (.uniform i 256))
  | node {p r : Code} {h l k : Nat}
      (left : Tree h l p) (right : Tree h k r) (occupied : 0 < l+k) :
      Tree (h+1) (l+k) (.both (split (2^h) (l+k) l) (.both p r))

variable {h k w v n : Nat} {p : Code}

theorem positions (tree : Tree h k p) : k ≤ 2^h := by
  induction tree with
  | vacant => exact Nat.zero_le _
  | item => decide
  | node _ _ _ ih jh => rw [Nat.pow_succ]; omega

def tax (h k : Nat) := (6*h+256)*k

theorem charges (tree : Tree h k p) (limit : k ≤ K) :
    Bill p (population h k) 1 (tax h k) := by
  induction tree with
  | vacant h =>
    have eq : population h 0 = 1 := by simp [population,choose]
    rw [eq,tax,Nat.mul_zero]
    exact empty 1
  | item ok => exact even (by decide) ok
  | @node p r h l k left right occupied il ir =>
    have pl := positions left
    have pr := positions right
    have lower := carry (il (by omega)) (population h k)
    rw [Nat.one_mul] at lower
    have suffix := join lower (ir (by omega)) (mass_pos pr)
    have head := carry (halves pl pr limit occupied) (256^(l+k))
    have root_eq : choose (2^h+2^h) (l+k) * 256^(l+k) = population (h+1) (l+k) := by
      unfold population
      rw [Nat.pow_succ 2 h, Nat.mul_two]
    have pair_eq : choose (2^h) l * choose (2^h) k * 256^(l+k) =
        population h l * population h k := by
      unfold population
      rw [Nat.pow_add]
      ac_rfl
    rw [root_eq,pair_eq] at head
    have cost := join head suffix (Nat.mul_pos (mass_pos pl) (mass_pos pr))
    have e : 6*(l+k) + (tax h l + tax h k) = tax (h+1) (l+k) := by
      unfold tax
      rw [← Nat.mul_add,← Nat.add_mul, show 6+(6*h+256) = 6*(h+1)+256 by omega]
    rw [e] at cost
    exact cost

theorem live (tree : Tree h k p) (limit : k ≤ K) : Legal p :=
  (charges tree limit).live

theorem total_loss (hk : k ≤ K) : 4 * tax 32 k ≤ Q := by
  unfold K at hk
  unfold tax Q
  omega

theorem shifts (tree : Tree 32 k p) (limit : k ≤ K)
    (run : Run p w v n) (pw : 0 < w) (final : v ≤ w) :
    3*2^n ≤ 4 * population 32 k := by
  have q : 0 < Q := by decide
  have a := (charges tree limit).cost w v n run
  unfold SnapshotLoss.Good at a
  rw [Nat.mul_one] at a
  have ok := total_loss limit
  have enough : 3*Q ≤ 4*(Q-tax 32 k) := by omega
  apply Nat.le_of_mul_le_mul_left _ (Nat.mul_pos q pw)
  calc
    Q*w*(3*2^n) = 3*Q*(w*2^n) := by ac_rfl
    _ ≤ 4*(Q-tax 32 k)*(w*2^n) := Nat.mul_le_mul_right _ enough
    _ = 4*((Q-tax 32 k)*(w*2^n)) := Nat.mul_assoc _ _ _
    _ ≤ 4*(Q*v*population 32 k) := Nat.mul_le_mul_left _ a
    _ ≤ 4*(Q*w*population 32 k) := Nat.mul_le_mul_left _
      (Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ final))
    _ = Q*w*(4*population 32 k) := by ac_rfl

-- The final two bits account for the point selection after all shifts.
theorem fits (tree : Tree 32 k p) (limit : k ≤ K)
    (run : Run p (2^32) v n) (final : v ≤ 2^32) :
    heading k + n + 2 ≤ 524286 :=
  code_fits (census k) limit (shifts tree limit run (by decide) final)

-- The subset for impossibility has one distinguished positive position
-- with 255 possible values. All other occupied positions have 256 choices.
def preparedStates (k rest : Nat) := choose U k * k * 255 * 256^rest

theorem census_pending (k rest : Nat) :
    preparedStates k rest * fact k = falling U k * k * 255 * 256^rest := by
  unfold preparedStates
  rw [Nat.mul_right_comm _ (256^rest), Nat.mul_right_comm _ 255,
      Nat.mul_right_comm _ k, factorial]

theorem cannot_fit : strings 65536 < preparedStates 19269 19268 :=
  too_many (census_pending 19269 19268)

end SnapshotLimit

/-! The half-open arithmetic interval and its rescaling rules.
Slides 0,1,2 respectively denote the low half, middle half and high half. -/
namespace SnapshotWindow
open SnapshotPlan

structure Window where
  lo : Nat
  hi : Nat

def start : Window := ⟨0,2^32⟩
def width (x : Window) := x.hi-x.lo
def Proper (x : Window) := x.lo < x.hi ∧ x.hi ≤ 4*Q
def Ready (x : Window) :=
  Proper x ∧ x.lo < 2*Q ∧ 2*Q < x.hi ∧ (x.lo < Q ∨ 3*Q < x.hi)

theorem init : Ready start := by unfold Ready Proper start Q; simp

variable {x y z : Window} {j i : Nat}

theorem size (h : Ready x) : Q ≤ width x ∧ width x ≤ 2^32 := by
  unfold Ready Proper Q at h
  unfold width Q
  omega

def beginAt : Op → Nat → Nat
  | .accept _, _ => 0
  | .decline s, w => w*Q/s
  | .uniform i m, w => w*i/m

-- A well-formed radix event has an index in [0,m).
def well : Op → Prop
  | .accept _ => True
  | .decline _ => True
  | .uniform i m => i < m

theorem span (o : Op) (ok : well o) (w : Nat) (nz : 0 < raw o w)
    (fit : raw o w ≤ w) : beginAt o w + raw o w ≤ w := by
  cases o with
  | accept s => simpa [beginAt] using fit
  | decline s =>
    simp only [raw] at nz
    simp only [beginAt, raw]
    omega
  | uniform i m =>
    change i < m at ok
    simp only [beginAt,raw,SnapshotLoss.width]
    have h := Nat.mul_le_mul_left w (show i+1 ≤ m from ok)
    have mpos : 0 < m := by omega
    have lim := Nat.le_of_mul_le_mul_right
      (Nat.le_trans (Nat.div_mul_le_self (w*(i+1)) m) h) mpos
    have ord := Nat.div_le_div_right (c:=m) (Nat.mul_le_mul_left w (Nat.le_succ i))
    rw [Nat.add_sub_of_le ord]
    exact lim

def narrow (o : Op) (x : Window) : Window :=
  let a := x.lo + beginAt o (width x)
  ⟨a, a+raw o (width x)⟩

theorem narrow_width (o : Op) (x : Window) :
    width (narrow o x) = raw o (width x) := by
  simp [narrow, width]

theorem bounds {o : Op} (ok : well o) (live : Legal (.one o)) (h : Ready x) :
    Proper (narrow o x) ∧ x.lo ≤ (narrow o x).lo ∧ (narrow o x).hi ≤ x.hi := by
  obtain ⟨nz,fit⟩ := live _ (size h).1
  have s := span o ok _ nz fit
  have a := h.1
  simp only [Proper, width] at a s nz
  simp only [narrow,Proper,width]
  omega

def shift (x : Window) (j : Nat) : Window :=
  ⟨2*(x.lo-j*Q), 2*(x.hi-j*Q)⟩

-- Both sides choose the outer halves before the middle.
def priority (x : Window) : Nat :=
  if x.hi ≤ 2*Q then 0 else if 2*Q ≤ x.lo then 2 else 1

def Allowed (x : Window) (j : Nat) :=
  Proper x ∧ j ≤ 2 ∧ j*Q ≤ x.lo ∧ x.hi ≤ j*Q+2*Q ∧ j = priority x

theorem shifted (a : Allowed x j) :
    Proper (shift x j) ∧ width (shift x j) = width x * 2 := by
  unfold Allowed Proper at a
  simp only [Proper, shift, width]
  omega

theorem step (h : Proper x) (notDone : ¬ Ready x) :
    Allowed x 0 ∨ Allowed x 2 ∨ Allowed x 1 := by
  unfold Ready Allowed Proper at *
  simp only [Nat.zero_mul, Nat.one_mul, priority]
  split <;> try split
  all_goals omega

inductive Norm : Window → Window → List Nat → Prop where
  | done {x : Window} (h : Ready x) : Norm x x []
  | more {x : Window} {j : Nat} {y : Window} {ds : List Nat} (a : Allowed x j)
      (rest : Norm (shift x j) y ds) : Norm x y (j::ds)

theorem normalized {ds : List Nat} (h : Norm x y ds) :
    Ready y ∧ width y = width x * 2^ds.length := by
  induction h with
  | done r => simp [r]
  | @more x j _ ds a _ ih =>
    refine ⟨ih.1,?_⟩
    rw [ih.2, (shifted a).2, List.length_cons, Nat.pow_succ]
    ac_rfl

theorem normalize (n : Nat) (h : Proper x) (enough : 4*Q ≤ width x * 2^n) :
    ∃ y ds, Norm x y ds ∧ ds.length ≤ n := by
  induction n generalizing x with
  | zero =>
    have r : Ready x := by
      unfold Proper Q at h
      unfold width Q at enough
      simp only [Nat.pow_zero,Nat.mul_one] at enough
      unfold Ready Proper Q
      omega
    exact ⟨x,[],.done r,Nat.le_refl _⟩
  | succ n ih =>
    by_cases ready : Ready x
    · exact ⟨x,[],.done ready,Nat.zero_le _⟩
    have ex : ∃ j, Allowed x j := by
      rcases step h ready with l|m|r
      · exact ⟨0,l⟩
      · exact ⟨2,m⟩
      · exact ⟨1,r⟩
    obtain ⟨k,hk⟩ := ex
    have e : 4*Q ≤ width (shift x k) * 2^n := by
      rw [(shifted hk).2, Nat.mul_assoc,Nat.mul_comm 2 (2^n),← Nat.pow_succ]
      exact enough
    obtain ⟨y,ds,s,small⟩ := ih (shifted hk).1 e
    exact ⟨y,k::ds,.more hk s,Nat.succ_le_succ small⟩

theorem available (h : Proper x) : ∃ y ds, Norm x y ds ∧ ds.length ≤ 32 := by
  apply normalize 32 h
  have p : 0 < width x := Nat.sub_pos_of_lt h.1
  exact Nat.le_mul_of_pos_left _ p

def WellFormed : Code → Prop
  | .empty => True
  | .one o => well o
  | .both a b => WellFormed a ∧ WellFormed b

theorem test_index (h t j n : Nat) : WellFormed (tests h t j n) := by
  induction n with
  | zero => exact True.intro
  | succ n ih =>
    rw [tests]
    split
    · exact True.intro
    · exact ⟨True.intro,ih⟩

theorem group_index (h t x : Nat) : WellFormed (takeGroup h t x) := by
  unfold takeGroup
  dsimp only
  refine ⟨test_index _ _ _ _,?_⟩
  split
  · exact True.intro
  · simp only [WellFormed,well]
    split <;> decide

theorem index {p : Code} {h k : Nat} (tree : SnapshotLimit.Tree h k p) : WellFormed p := by
  induction tree with
  | vacant => exact True.intro
  | item ok => exact ok
  | node left right occupied il ir =>
    refine ⟨?_,il,ir⟩
    exact group_index _ _ _

inductive Encode : Code → Window → Window → List Nat → Prop where
  | empty {x : Window} : Encode .empty x x []
  | one {x y : Window} {ds : List Nat} {o : Op} (norm : Norm (narrow o x) y ds) :
      Encode (.one o) x y ds
  | both {p r : Code} {x y z : Window} {l m : List Nat}
      (a : Encode p x y l) (b : Encode r y z m) : Encode (.both p r) x z (l++m)

variable {p : Code} {ds : List Nat}

theorem exists_run (p : Code) (live : Legal p) (ok : WellFormed p) (h : Ready x) :
    ∃ y ds, Encode p x y ds ∧ Ready y := by
  induction p generalizing x with
  | empty => exact ⟨x,[],.empty,h⟩
  | one o =>
    obtain ⟨y,ds,r,_⟩ := available (bounds (o:=o) ok live h).1
    exact ⟨y,ds,.one r,(normalized r).1⟩
  | both l r il ir =>
    obtain ⟨y,ls,a,hy⟩ := il live.1 ok.1 h
    obtain ⟨z,rs,b,hz⟩ := ir live.2 ok.2 hy
    exact ⟨z,ls++rs,.both a b,hz⟩

theorem to_run (prog : Encode p x y ds) (h : Ready x) :
    Run p (width x) (width y) ds.length ∧ Ready y := by
  induction prog with
  | empty => exact ⟨⟨rfl,rfl⟩,h⟩
  | one r =>
    have a := normalized r
    exact ⟨⟨(size h).1, by rw [a.2,narrow_width]⟩,a.1⟩
  | both a b il ir =>
    have l := il h
    have r := ir l.2
    exact ⟨⟨_,_,_,l.1,r.1,List.length_append⟩,r.2⟩

theorem total {k : Nat} (tree : SnapshotLimit.Tree 32 k p) (limit : k ≤ SnapshotCount.K) :
    ∃ y ds, Encode p start y ds ∧ Ready y :=
  exists_run p (SnapshotLimit.live tree limit) (index tree) init

theorem emitted {k : Nat} (tree : SnapshotLimit.Tree 32 k p) (limit : k ≤ SnapshotCount.K)
    (run : Encode p start y ds) :
    SnapshotCount.heading k + ds.length + 2 ≤ 524286 := by
  have a := to_run run init
  exact SnapshotLimit.fits tree limit a.1 (size a.2).2

end SnapshotWindow

/-! A binary fraction has n+2 places and value v/2^(n+2).
The 32-bit reader sees floor(Q*v/2^n) followed by the remaining digits.
The final two places choose the quarter or half point. -/
namespace SnapshotBits
open SnapshotPlan SnapshotWindow

structure Word where
  n : Nat
  v : Nat

def finish (x : Window) : Word := ⟨0,if x.lo < Q then 1 else 2⟩
def undo (j : Nat) (b : Word) : Word := ⟨b.n+1,b.v+j*2^(b.n+1)⟩
def back (ds : List Nat) (b : Word) := ds.foldr undo b
def point (b : Word) := Q*b.v / 2^b.n
def digit (b : Word) (k : Nat) := (Q*b.v*2^k/2^b.n)%2
def Inside (w : Window) (b : Word) := w.lo ≤ point b ∧ point b < w.hi

variable {x y : Window} {j : Nat} {b u : Word} {ds : List Nat}

theorem final_inside (ready : Ready x) : Inside x (finish x) := by
  unfold Ready Proper Q at ready
  unfold Inside point finish Q
  simp only [Nat.pow_zero, Nat.div_one]
  split <;> omega

theorem undo_point (j : Nat) (b : Word) :
    point (undo j b) = point b/2 + Q*j := by
  unfold point undo
  dsimp only
  rw [Nat.mul_add,← Nat.mul_assoc Q j, Nat.add_mul_div_right _ _
      (Nat.pow_pos (by decide)), Nat.div_div_eq_div_mul,Nat.pow_succ]

theorem undo_inside (a : Allowed x j) (inNext : Inside (shift x j) b) :
    Inside x (undo j b) := by
  simp only [Inside,shift] at inNext
  unfold Allowed Proper at a
  unfold Inside
  rw [undo_point,Nat.mul_comm Q j]
  omega

theorem digit_step (j k : Nat) (b : Word) :
    digit (undo j b) (k+1) = digit b k := by
  unfold digit undo
  dsimp only
  rw [Nat.mul_add, Nat.add_mul]
  have e : Q * (j*2^(b.n+1)) * 2^(k+1) = (Q*j*2^k*2)*2^(b.n+1) := by
    rw [Nat.pow_succ 2 k]
    ac_rfl
  rw [e,Nat.add_mul_div_right _ _ (Nat.pow_pos (by decide)),
      Nat.add_mul_mod_self_right, Nat.pow_succ 2 k,Nat.pow_succ 2 b.n,
      ← Nat.mul_assoc, Nat.mul_div_mul_right _ _ (by decide)]

theorem read_next (j : Nat) (b : Word) :
    2*(point (undo j b)-j*Q)+digit (undo j b) 1 = point b := by
  rw [undo_point,Nat.mul_comm Q j,Nat.add_sub_cancel, digit_step j 0]
  have e : digit b 0 = point b % 2 := by simp [point,digit]
  rw [e, Nat.div_add_mod]

theorem suffix_length (ds : List Nat) (b : Word) :
    (back ds b).n = b.n+ds.length := by
  induction ds with
  | nil => simp [back]
  | cons j ds ih =>
    change (undo j (back ds b)).n = _
    simp only [undo, ih, List.length_cons]
    omega

theorem suffix_digit (ds : List Nat) (k : Nat) (b : Word) :
    digit (back ds b) (k+ds.length) = digit b k := by
  induction ds with
  | nil => simp [back]
  | cons j ds ih =>
    rw [List.length_cons,Nat.add_succ]
    exact (digit_step j (k+ds.length) (back ds b)).trans ih

theorem fits_places (inside : Inside start b) : b.v < 2^(b.n+2) := by
  have ht : Q*b.v < 2^32*2^b.n :=
    (Nat.div_lt_iff_lt_mul (Nat.pow_pos (by decide))).mp inside.2
  apply Nat.lt_of_mul_lt_mul_left (a:=Q)
  rw [Nat.pow_add, Nat.mul_comm (2^b.n), ← Nat.mul_assoc]
  exact ht

def selects (o : Op) (x : Window) (b : Word) : Prop :=
  match o with
  | .accept s => point b < x.lo + width x*Q/s
  | .decline s => x.lo + width x*Q/s ≤ point b
  | .uniform i m => ((point b-x.lo+1)*m-1)/width x=i

theorem inverse {o : Op} (formed : well o) (inside : Inside (narrow o x) b) :
    selects o x b := by
  cases o with
  | accept s =>
    simpa [narrow,beginAt,raw,selects] using inside.2
  | decline s => exact inside.1
  | uniform i m =>
    change i < m at formed
    have hm : 0 < m := by omega
    have order := Nat.div_le_div_right (c:=m)
      (Nat.mul_le_mul_left (width x) (show i ≤ i+1 by omega))
    simp only [Inside,narrow,beginAt,raw,SnapshotLoss.width] at inside
    rw [Nat.add_assoc x.lo,Nat.add_sub_of_le order] at inside
    have start : x.lo ≤ point b := Nat.le_trans (Nat.le_add_right _ _) inside.1
    apply SnapshotLoss.byte_inverse hm
    · omega
    · omega

end SnapshotBits

/-! Connect the delayed output bits to the fraction consumed by the reader. -/
namespace SnapshotOutput
open SnapshotWindow SnapshotPlan SnapshotBits

-- 'written' is the number of bits already emitted. 'wait' is the
-- number of complementary bits to write after the next definite bit.
structure Writer where
  bits : Nat
  written : Nat
  wait : Nat

def initial : Writer := ⟨0,0,0⟩
def due (s : Writer) := (2*s.bits+1)*2^s.wait
def offset (s : Writer) := due s - 1
def length (s : Writer) := s.written+s.wait

-- A low shift writes a zero followed by wait ones. A high shift
-- writes a one followed by wait zeroes. The middle postpones either.
def send (s : Writer) (j : Nat) : Writer :=
  if j=0 then ⟨due s - 1, length s+1, 0⟩
  else if j=2 then ⟨due s, length s+1, 0⟩
  else ⟨s.bits,s.written,s.wait+1⟩

def close (s : Writer) (x : Window) :=
  send {s with wait:=s.wait+1} (if x.lo < Q then 0 else 2)

def stream (s : Writer) (ds : List Nat) := ds.foldl send s
def output (x : Window) (ds : List Nat) := close (stream initial ds) x

theorem due_pos (s : Writer) : 0 < due s :=
  Nat.mul_pos (Nat.succ_pos _) (Nat.pow_pos (by decide))

theorem accumulated (s : Writer) (j : Nat) (valid : j ≤ 2) :
    offset (send s j) = 2*offset s+j := by
  have p := due_pos s
  have r : j=0 ∨ j=1 ∨ j=2 := by omega
  rcases r with rfl|rfl|rfl
  · simp only [offset,send,if_true,due,Nat.pow_zero,Nat.mul_one]
    unfold due at p
    omega
  · simp only [offset,send,if_neg (by decide : (1:Nat) ≠ 0),if_neg (by decide : (1:Nat) ≠ 2),
      due,Nat.pow_succ, ← Nat.mul_assoc]
    unfold due at p
    omega
  · simp only [offset,send,if_neg (by decide : (2:Nat) ≠ 0),if_true,due,Nat.pow_zero,
      Nat.mul_one]
    unfold due at p
    omega

theorem stream_size (ds : List Nat) (s : Writer) :
    length (stream s ds) = length s + ds.length := by
  induction ds generalizing s with
  | nil => simp [stream]
  | cons j ds ih =>
    change length (stream (send s j) ds) = _
    rw [ih,List.length_cons]
    unfold send length
    split
    · simp only; omega
    · split <;> simp only <;> omega

theorem finish_value (s : Writer) (x : Window) :
    (close s x).bits = 2*offset s + (finish x).v ∧
    (close s x).written = length s + 2 ∧ (close s x).wait = 0 := by
  have p := due_pos s
  unfold due at p
  simp only [finish,close,send,offset,due,length,Nat.pow_succ,← Nat.mul_assoc]
  by_cases e : x.lo < Q
  · simp only [if_pos e, if_true, and_true]
    omega
  · simp only [if_neg e, if_neg (by decide : (2:Nat) ≠ 0),if_true,and_true]
    omega

def Valid (ds : List Nat) := ∀ j ∈ ds, j ≤ 2

theorem carry_bits (ds : List Nat) (ok : Valid ds) (s : Writer) :
    2*offset (stream s ds) = (back ds ⟨0,0⟩).v + 2*offset s * 2^ds.length := by
  induction ds generalizing s with
  | nil => simp [stream,back]
  | cons j ds ih =>
    have js : j ≤ 2 := ok j (by simp)
    have tail : Valid ds := by
      intro k h
      exact ok k (by simp [h])
    change 2*offset (stream (send s j) ds) = (undo j (back ds ⟨0,0⟩)).v + _
    rw [ih tail,accumulated _ _ js]
    simp only [undo,suffix_length,Nat.zero_add,List.length_cons,Nat.pow_succ]
    rw [Nat.mul_add,Nat.add_mul]
    ac_rfl

theorem add_value (ds : List Nat) (x : Window) :
    (back ds (finish x)).v = (back ds ⟨0,0⟩).v + (finish x).v := by
  induction ds with
  | nil => simp [back]
  | cons j ds ih =>
    change (undo j (back ds (finish x))).v = (undo j (back ds ⟨0,0⟩)).v + _
    simp only [undo,ih,suffix_length]
    have h : (finish x).n = 0 := rfl
    rw [h]
    ac_rfl

theorem writer (ds : List Nat) (ok : Valid ds) (x : Window) :
    (output x ds).bits = (back ds (finish x)).v ∧
    (output x ds).written = ds.length + 2 ∧ (output x ds).wait = 0 := by
  have h := carry_bits ds ok initial
  have v := finish_value (stream initial ds) x
  have z : offset initial = 0 := by decide +kernel
  have l : length initial = 0 := rfl
  rw [z,Nat.mul_zero,Nat.zero_mul,Nat.add_zero] at h
  rw [h,stream_size,l,Nat.zero_add, ← add_value] at v
  exact v

end SnapshotOutput

/-! The forward writer and reader use only the scaled window and its
specified choice of shift. The reader starts with a 32-bit lookahead.
A Word supplies digits of the emitted binary fraction, extended by zeros. -/
namespace SnapshotReader
open SnapshotPlan SnapshotWindow SnapshotBits SnapshotOutput

-- This is the reader's state after one renormalizing shift. The first bit
-- beyond the window comes in on the right. The tail agrees at every bit.
structure Moves (j : Nat) (b c : Word) : Prop where
  window : 2*(point b-j*Q)+digit b 1 = point c
  rest : ∀ i, digit b (i+1) = digit c i

inductive Follows : Window → Window → Word → Word → Prop where
  | done {x : Window} {w : Word} (ok : Ready x) : Follows x x w w
  | slide {x y : Window} {u v w : Word} {j : Nat}
      (a : Allowed x j) (m : Moves j u v) (next : Follows (shift x j) y v w) :
      Follows x y u w

inductive Reads : Code → Window → Window → Word → Word → Prop where
  | empty {x : Window} {b : Word} : Reads .empty x x b b
  | one {x y : Window} {b c : Word} {o : Op}
      (hit : selects o x b) (norm : Follows (narrow o x) y b c) : Reads (.one o) x y b c
  | both {p r : Code} {x y z : Window} {b c d : Word}
      (l : Reads p x y b c) (r' : Reads r y z c d) : Reads (.both p r) x z b d

variable {x y : Window} {ds : List Nat} {b : Word} {p : Code}

theorem follow (steps : Norm x y ds) (last : Inside y b) :
    Inside x (back ds b) ∧ Follows x y (back ds b) b ∧ Valid ds := by
  induction steps with
  | done h => exact ⟨last,.done h,by intro j z; cases z⟩
  | @more x j y ds a r ih =>
    have suffix := ih last
    have mv : Moves j (back (j::ds) b) (back ds b) :=
      ⟨read_next _ _,fun i => digit_step _ i _⟩
    refine ⟨undo_inside a suffix.1,.slide a mv suffix.2.1,?_⟩
    intro k hk
    rcases List.mem_cons.mp hk with eq|m
    · exact eq.symm ▸ a.2.1
    · exact suffix.2.2 k m

theorem recovers (prog : Encode p x y ds) (live : Legal p) (well : WellFormed p)
    (r : Ready x) (last : Inside y b) :
    Inside x (back ds b) ∧ Reads p x y (back ds b) b ∧ Valid ds := by
  induction prog generalizing b with
  | empty => exact ⟨last,.empty,by intro j z; cases z⟩
  | @one x y ds o norm =>
    obtain ⟨hit,steps,ok⟩ := follow norm last
    obtain ⟨_,lo,hi⟩ := bounds (o:=o) well live r
    have inside : Inside x (back ds b) :=
      ⟨Nat.le_trans lo hit.1,Nat.lt_of_lt_of_le hit.2 hi⟩
    exact ⟨inside,.one (inverse well hit) steps,ok⟩
  | @both left right x y z l m a b' il ir =>
    obtain ⟨middle,sr,vm⟩ := ir live.2 well.2 (to_run a r).2 last
    obtain ⟨first,sl,vl⟩ := il live.1 well.1 r middle
    have eq : back (l++m) b = back l (back m b) := List.foldr_append
    rw [eq]
    refine ⟨first,.both sl sr,?_⟩
    intro j hj
    rcases List.mem_append.mp hj with h|h
    · exact vl j h
    · exact vm j h

def payload (x : Window) (ds : List Nat) : Word := ⟨ds.length,(output x ds).bits⟩

theorem contents (ok : Valid ds) (x : Window) :
    payload x ds = back ds (finish x) := by
  have n : (back ds (finish x)).n = ds.length := by
    rw [suffix_length, show (finish x).n = 0 from rfl,Nat.zero_add]
  have v := (writer ds ok x).1
  unfold payload
  rw [v]
  exact congrArg (fun z => Word.mk z (back ds (finish x)).v) n.symm

-- The trace represents occupied positions and value bytes. Count and label
-- are fixed-width header fields and do not pass through this interval.
theorem roundtrip {k : Nat} (tree : SnapshotLimit.Tree 32 k p)
    (limit : k ≤ SnapshotCount.K) (encoded : Encode p start x ds) :
    SnapshotCount.heading k + (output x ds).written ≤ 524286 ∧
    (output x ds).wait = 0 ∧
    (output x ds).bits < 2^(output x ds).written ∧
    Reads p start x (payload x ds) (finish x) := by
  have hr := (to_run encoded init).2
  have live := SnapshotLimit.live tree limit
  obtain ⟨startIn,read,ok⟩ := recovers encoded live (index tree) init (final_inside hr)
  obtain ⟨val,len,done⟩ := writer ds ok x
  have size := fits_places startIn
  rw [suffix_length, show (finish x).n = 0 from rfl,Nat.zero_add] at size
  rw [contents ok, len, ← Nat.add_assoc, val]
  exact ⟨emitted tree limit encoded,done,size,read⟩

theorem achievable {k : Nat} (tree : SnapshotLimit.Tree 32 k p)
    (limit : k ≤ SnapshotCount.K) :
    ∃ x ds, Encode p start x ds ∧
      SnapshotCount.heading k + (output x ds).written ≤ 524286 ∧
      Reads p start x (payload x ds) (finish x) := by
  obtain ⟨x,ds,h,_⟩ := total tree limit
  have a := roundtrip tree limit h
  exact ⟨x,ds,h,a.1,a.2.2.2⟩

end SnapshotReader
