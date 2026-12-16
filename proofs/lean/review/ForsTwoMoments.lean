import Mathlib.Topology.Instances.Real.Lemmas
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Topology.Algebra.Ring.Real
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.IntervalCases
import Mathlib.Tactic.Ring
import Mathlib.Data.List.Sort
import Mathlib.Algebra.Order.BigOperators.Group.List
import Mathlib.Tactic.LinearCombination

/-!
# FORS coverage with two fixed load moments

Independent Bernoulli trials are folded by conditioning. The main theorem
is `sharp`. See `support` for the ceiling and integer boundary, `count` for
the conditional sample space and `short`, `three`, `reversal` for examples.
-/
noncomputable section
namespace TwoMoments
set_option maxHeartbeats 2000000

abbrev Row := List ℝ
def M (p : Row) := p.sum
def S (p : Row) := (p.map (· ^ 2)).sum
def C (p : Row) := (p.map (· ^ 3)).sum
def NN (p : Row) := ∀ x ∈ p, 0 ≤ x
def Fits (n : ℕ) (m s : ℝ) (p : Row) :=
  p.length = n ∧ NN p ∧ M p = m ∧ S p = s

/-- Condition on the first independent trial, with j successes already counted. -/
def E (f : ℕ → ℝ) : Row → ℕ → ℝ
  | [], j => f j
  | x :: p, j => (1-x)*E f p j + x*E f p (j+1)

def g (j : ℕ) : ℝ := (8192 * (1 - (8191/8192:ℝ)^j))^10
def H (p : Row) := E g p 0
def D (j : ℕ) := g (j+3) - 3*g (j+2) + 3*g (j+1) - g j

@[simp] lemma mc (x : ℝ) (p : Row) : M (x::p) = x + M p := by simp [M]
@[simp] lemma sc (x : ℝ) (p : Row) : S (x::p) = x^2 + S p := by simp [S]
@[simp] lemma cc (x : ℝ) (p : Row) : C (x::p) = x^3 + C p := by simp [C]
@[simp] lemma nc (x : ℝ) (p : Row) : NN (x::p) ↔ 0 ≤ x ∧ NN p := by simp [NN]
lemma mn {p : Row} (h : NN p) : 0 ≤ M p := List.sum_nonneg h

lemma ep {p q : Row} (h : p.Perm q) (f : ℕ → ℝ) (j : ℕ) : E f p j = E f q j := by
  induction h generalizing j with
  | nil => rfl
  | cons x h ih => simp only [E, ih]
  | swap x y l => simp only [E]; ring
  | trans _ _ i k => exact (i j).trans (k j)

lemma fp {p q : Row} {n m s} (h : p.Perm q) (hp : Fits n m s p) : Fits n m s q :=
  ⟨h.length_eq.symm.trans hp.1, fun x hx => hp.2.1 x (h.mem_iff.mpr hx),
   h.sum_eq.symm.trans hp.2.2.1, (h.map (· ^ 2)).sum_eq.symm.trans hp.2.2.2⟩

lemma linear (p : Row) (j : ℕ) (a b : ℝ) (f k : ℕ → ℝ) :
    E (fun i => a*f i + b*k i) p j = a*E f p j + b*E k p j := by
  induction p generalizing j with
  | nil => rfl
  | cons x p ih => simp only [E, ih]; ring

lemma affine (p : Row) (j : ℕ) (a b : ℝ) :
    E (fun i => a+b*i) p j = a + b*(j + M p) := by
  induction p generalizing j with
  | nil => simp [E,M]
  | cons x p ih => simp only [E, ih, mc, Nat.cast_add, Nat.cast_one]; ring

lemma variance (p : Row) :
    E (fun i => (i - M p : ℝ)^2) p 0 = M p - S p := by
  suffices ∀ j : ℕ, ∀ a : ℝ, E (fun i => (i - a : ℝ)^2) p j =
      (j + M p - a)^2 + M p - S p by simpa using this 0 (M p)
  induction p with
  | nil => simp [E,M,S]
  | cons x p ih => intro j a; simp only [E, ih, mc, sc, Nat.cast_add, Nat.cast_one]; ring


/-- A column misses the distinguished leaf 0 iff every draw avoids it. -/
abbrev Column (j : ℕ) := Fin j → Fin 8192
def Miss {j : ℕ} (x : Column j) := ∀ i, x i ≠ 0
open scoped Classical in
theorem count (j : ℕ) :
    g j = 8192^10 * ((Fintype.card (Fin 10 → {x : Column j // ¬Miss x}) : ℝ) /
      Fintype.card (Fin 10 → Column j)) := by
  have e : {x : Column j // Miss x} ≃ (Fin j → {a : Fin 8192 // a ≠ 0}) :=
    Equiv.subtypePiEquivPi (p := fun _ (a : Fin 8192) => a ≠ 0)
  have h : Fintype.card {a : Fin 8192 // a ≠ 0} = 8191 := by
    rw [Fintype.card_subtype_compl (fun a : Fin 8192 => a = 0)]
    simp
  have hd : Fintype.card (Column j) = 8192^j := by simp [Column]
  have he : Fintype.card {x : Column j // Miss x} = 8191^j := by
    rw [Fintype.card_congr e,Fintype.card_fun,h,Fintype.card_fin]
  rw [Fintype.card_fun,Fintype.card_fun,Fintype.card_fin,
    Fintype.card_subtype_compl (@Miss j),he,hd]
  rw [Nat.cast_pow,Nat.cast_sub (Nat.pow_le_pow_left (by decide : 8191 ≤ 8192) j)]
  push_cast
  unfold g
  rw [mul_pow,← div_pow,sub_div,div_self (by positivity),div_pow]

lemma probabilities {p : Row} (hn : NN p) (hm : M p ≤ 1/32) :
    (∀ x ∈ p, x ∈ Set.Icc (0:ℝ) 1) ∧ E (fun _ => 1) p 0 = 1 ∧
    E (fun i => (i:ℝ)) p 0 = M p := by
  refine ⟨?_,by simpa using affine p 0 1 0,by simpa using affine p 0 0 1⟩
  intro x hx
  have he := List.perm_cons_erase hx
  have h : NN (x :: p.erase x) := fun y hy => hn y (he.mem_iff.mpr hy)
  have e : M p = x + M (p.erase x) := he.sum_eq.trans (List.sum_cons)
  exact ⟨hn x hx,by linarith [mn ((nc _ _).mp h).2]⟩


lemma gb (j : ℕ) : 0 ≤ g j ∧ g j ≤ (j:ℝ)^10 := by
  have hb : 0 ≤ 8192 * (1 - (8191/8192:ℝ)^j) ∧
      8192 * (1 - (8191/8192:ℝ)^j) ≤ j := by
    induction j with
    | zero => norm_num
    | succ j ih => rw [pow_succ, Nat.cast_succ]; constructor <;> linarith [ih.1,ih.2]
  exact ⟨pow_nonneg hb.1 _, pow_le_pow_left₀ hb.1 hb.2 _⟩

lemma envelope (j : ℕ) :
    55900 - 55900*(j:ℝ) - 23*24^j ≤ D j ∧
    D j ≤ -70000 + 126000*8^j := by
  by_cases h : j ≤ 5
  · interval_cases j <;> norm_num [D,g]
  have hj : 6 ≤ j := by omega
  clear h
  have tail : 4*((j:ℝ)+2)^10 ≤ 23*24^j ∧ 4*((j:ℝ)+3)^10 ≤ 125000*8^j := by
    induction j, hj using Nat.le_induction with
    | base => norm_num
    | succ j hj ih =>
      have hj' : (6:ℝ) ≤ j := by exact_mod_cast hj
      rw [Nat.cast_succ, pow_succ (24:ℝ), pow_succ (8:ℝ)]
      constructor
      · have e := pow_le_pow_left₀ (by positivity : (0:ℝ) ≤ j+1+2)
          (show (j:ℝ)+1+2 ≤ 9/8*(j+2) by linarith) 10
        rw [mul_pow] at e
        linarith [ih.1, show (0:ℝ) ≤ 24^j by positivity]
      · have e := pow_le_pow_left₀ (by positivity : (0:ℝ) ≤ j+1+3)
          (show (j:ℝ)+1+3 ≤ 9/8*(j+3) by linarith) 10
        rw [mul_pow] at e
        linarith [ih.2, show (0:ℝ) ≤ 8^j by positivity]
  have hj' : (6:ℝ) ≤ j := by exact_mod_cast hj
  have u := (gb (j+3)).2
  have v := (gb (j+2)).2
  have w := (gb (j+1)).2
  push_cast at u v w
  have z := pow_le_pow_left₀ (by positivity : 0 ≤ (j:ℝ))
    (show (j:ℝ) ≤ j+2 by linarith) 10
  have t := pow_le_pow_left₀ (by positivity : (0:ℝ) ≤ j+1)
    (show (j:ℝ)+1 ≤ j+3 by linarith) 10
  have r : (8:ℝ)^6 ≤ 8^j := pow_le_pow_right₀ (by norm_num) hj
  unfold D
  constructor
  · linarith [(gb j).2, (gb (j+1)).1, (gb (j+3)).1,tail.1]
  · linarith [(gb j).1,(gb (j+2)).1,tail.2]

lemma monoE {p : Row} (hn : NN p) (hm : M p ≤ 1/32)
    {f k : ℕ → ℝ} (h : ∀ i, f i ≤ k i) (j : ℕ) : E f p j ≤ E k p j := by
  induction p generalizing j with
  | nil => exact h j
  | cons x p ih =>
    rw [nc] at hn
    rw [mc] at hm
    specialize ih hn.2 (by linarith [hn.1])
    exact add_le_add (mul_le_mul_of_nonneg_left (ih j) (by linarith [mn hn.2]))
      (mul_le_mul_of_nonneg_left (ih (j+1)) hn.1)

lemma geom {p : Row} (hn : NN p) (hm : M p ≤ 1/32)
    (r : ℝ) (hr : 1 ≤ r) (hr' : r ≤ 24) (j : ℕ) :
    E (fun i => r^i) p j ≤ r^j / (1-(r-1)*M p) := by
  induction p generalizing j with
  | nil => simp [E,M]
  | cons x p ih =>
    rw [nc] at hn
    rw [mc] at hm
    specialize ih hn.2 (by linarith [hn.1])
    rw [E, mc]
    refine (add_le_add (mul_le_mul_of_nonneg_left (ih j) (by linarith [mn hn.2] : 0 ≤ 1-x))
      (mul_le_mul_of_nonneg_left (ih (j+1)) hn.1)).trans ?_
    have d : 0 < 1-(r-1)*(x+M p) := by nlinarith [mn hn.2,hn.1]
    have e : 0 < 1-(r-1)*M p := by nlinarith [hn.1]
    have rr : 0 ≤ r := by linarith
    rw [pow_succ]
    field_simp
    have := mul_nonneg (mul_nonneg (sq_nonneg (r-1)) hn.1)
      (add_nonneg hn.1 (mn hn.2))
    linarith

theorem bounds {p : Row} (hn : NN p) (hm : M p ≤ 1/32) :
    54000 < E D p 0 ∧ E D p 0 < 95000 := by
  have lo := monoE hn hm (f := fun i => 1*(55900 + (-55900)*(i:ℝ)) + (-23)*24^i)
    (k := D) (fun i => by linarith [(envelope i).1]) 0
  have hi := monoE hn hm (f := D) (k := fun i => 1*(-70000 + 0*(i:ℝ)) + 126000*8^i)
    (fun i => by linarith [(envelope i).2]) 0
  rw [linear, affine] at lo hi
  have a := geom hn hm 24 (by norm_num) (by norm_num) 0
  have b := geom hn hm 8 (by norm_num) (by norm_num) 0
  rw [le_div_iff₀ (by linarith)] at a b
  norm_num at lo hi a b
  constructor
  · have : E (fun i => (24:ℝ)^i) p 0 ≤ 4 := by
      by_contra! h
      nlinarith
    linarith
  · have : E (fun i => (8:ℝ)^i) p 0 ≤ 32/25 := by
      by_contra! h
      nlinarith
    linarith


/-- A reflection in the moment circle. The increase in the largest
entry can be made smaller than any prescribed positive budget. -/
lemma reflectUp {a b c budget : ℝ} (ab : a < b) (bc : b ≤ c) (hb : 0 < budget) :
    ∃ x y z : ℝ, a < x ∧ a < y ∧ x < b ∧ y < b ∧ c < z ∧ z < c + budget ∧
    x+y+z = a+b+c ∧ x^2+y^2+z^2 = a^2+b^2+c^2 ∧ a*b*c < x*y*z := by
  let t := min ((b-a)/(2*(1+c-b))) (budget/(2*(b-a)))
  have ba : 0 < b-a := by linarith
  have cb : 0 < 1+c-b := by linarith
  have ht : 0 < t := lt_min (by positivity) (by positivity)
  have ht₁ : t*(2*(1+c-b)) ≤ b-a := (le_div_iff₀ (by positivity)).mp (min_le_left _ _)
  have ht₂ : t*(2*(b-a)) ≤ budget := (le_div_iff₀ (by positivity)).mp (min_le_right _ _)
  let d := (b-a-t*(c-b))/(1+t+t^2)
  have hd : 0 < d := div_pos (by linarith) (by positivity)
  have eq : d*(1+t+t^2) = b-a-t*(c-b) := div_mul_cancel₀ _ (by positivity)
  have small : (1+t)*d < b-a := by
    nlinarith only [eq, mul_pos hd (pow_pos ht 2), mul_nonneg ht.le (sub_nonneg.mpr bc)]
  have h : a+d < b := by nlinarith
  have hz : t*d < budget := by nlinarith
  refine ⟨a+d,b-(1+t)*d,c+t*d, by linarith, by linarith, h, by nlinarith,
    by nlinarith, by linarith, by ring, ?_, ?_⟩
  · linear_combination 2*d*eq
  · have pos := mul_pos (mul_pos hd (sub_pos.mpr h)) (sub_pos.mpr (h.trans_le bc))
    have id : (a+d)*(b-(1+t)*d)*(c+t*d) - a*b*c = d*(b-(a+d))*(c-(a+d)) := by
      linear_combination -(a+d)*d*eq
    linarith

lemma up {a b c : ℝ} (ha : 0 ≤ a) (ab : a < b) (bc : b ≤ c) :
    ∃ x y z : ℝ, 0 ≤ x ∧ 0 ≤ y ∧ 0 ≤ z ∧ x+y+z = a+b+c ∧
      x^2+y^2+z^2 = a^2+b^2+c^2 ∧ a*b*c < x*y*z := by
  obtain ⟨x,y,z,hx,hy,hxb,hyb,hz,_,h,k,l⟩ := reflectUp ab bc (by norm_num : (0:ℝ) < 1)
  exact ⟨x,y,z,by linarith,by linarith,by linarith,h,k,l⟩

lemma down {a b c : ℝ} (ha : 0 < a) (ab : a ≤ b) (bc : b < c) :
    ∃ x y z : ℝ, 0 ≤ x ∧ 0 ≤ y ∧ 0 ≤ z ∧ x+y+z = a+b+c ∧
      x^2+y^2+z^2 = a^2+b^2+c^2 ∧ x*y*z < a*b*c := by
  obtain ⟨x,y,z,hx,hy,hxb,hyb,hz,hz',h,k,l⟩ := reflectUp (neg_lt_neg bc) (neg_le_neg ab) ha
  refine ⟨-z,-y,-x,by linarith, ?_, ?_,by linarith,by linarith,by linarith⟩ <;>
    linarith


def F (a b : ℝ) (p : Row) := a*H p + b*C p
def Good (a b : ℝ) := ∀ t : ℝ, 54000 < t → t < 95000 → 0 < a*t+3*b

lemma permF {p q : Row} (h : p.Perm q) (a b : ℝ) : F a b p = F a b q := by
  unfold F H C
  rw [ep h, (h.map (· ^ 3)).sum_eq]

lemma delta (p : Row) (j : ℕ) :
    E D p j = E g p (j+3) - 3*E g p (j+2) + 3*E g p (j+1) - E g p j := by
  induction p generalizing j with
  | nil => rfl
  | cons x p ih => simp only [E, ih]; ring

lemma triple (x y z : ℝ) (p : Row) :
    H (x::y::z::p) = H p + (x+y+z)*(E g p 1 - H p) +
      (x*y+x*z+y*z)*(E g p 2 - 2*E g p 1 + H p) + x*y*z*E D p 0 := by
  rw [delta]
  norm_num [H,E]
  ring

lemma change {a b x y z u v w : ℝ} (p : Row)
    (hs : x+y+z = u+v+w) (ht : x^2+y^2+z^2 = u^2+v^2+w^2) :
    F a b (x::y::z::p) - F a b (u::v::w::p) =
      (a*E D p 0 + 3*b)*(x*y*z-u*v*w) := by
  have h : x*y+x*z+y*z = u*v+u*w+v*w := by
    linarith [congrArg (fun t : ℝ => t^2) hs]
  have cube (i j k : ℝ) : i^3+j^3+k^3 =
      (i+j+k)^3 - 3*(i+j+k)*(i*j+i*k+j*k) + 3*i*j*k := by ring
  have he : x^3+y^3+z^3 - (u^3+v^3+w^3) = 3*(x*y*z-u*v*w) := by
    rw [cube, cube u, hs,h]; ring
  simp only [F,triple,cc,hs,h]
  linear_combination b*he

def LowerRule (p : Row) := ∀ (x y z : ℝ) (r : Row), p.Perm (x::y::z::r) →
  0 < x → x ≤ y → y < z → False
def UpperRule (p : Row) := ∀ (x y z : ℝ) (r : Row), p.Perm (x::y::z::r) →
  x < y → y ≤ z → False

lemma replaceFit {n m s p x y z u v w} (h : Fits n m s (x::y::z::p))
    (hu : 0 ≤ u) (hv : 0 ≤ v) (hw : 0 ≤ w) (hs : u+v+w = x+y+z)
    (ht : u^2+v^2+w^2 = x^2+y^2+z^2) : Fits n m s (u::v::w::p) := by
  simp only [Fits,List.length_cons,nc,mc,sc] at *
  exact ⟨h.1, ⟨hu,hv,hw,h.2.1.2.2.2⟩,by linarith [h.2.2.1],by linarith [h.2.2.2]⟩

lemma slope {n m s p x y z a b} (hg : Good a b) (hm : m ≤ 1/32)
    (h : Fits n m s (x::y::z::p)) : 0 < a*E D p 0 + 3*b := by
  simp only [Fits,nc,mc] at h
  obtain ⟨_,⟨hx,hy,hz,hp⟩,he,_⟩ := h
  obtain ⟨l,u⟩ := bounds hp (by linarith)
  exact hg _ l u

lemma rules {n m s p a b} (hg : Good a b) (hm : m ≤ 1/32) (hp : Fits n m s p) :
    ((∀ q, Fits n m s q → F a b p ≤ F a b q) → LowerRule p) ∧
    ((∀ q, Fits n m s q → F a b q ≤ F a b p) → UpperRule p) := by
  constructor
  · intro opt x y z r h hx hxy hyz
    obtain ⟨u,v,w,hu,hv,hw,hs,ht,hl⟩ := down hx hxy hyz
    have fit := fp h hp
    have le := opt _ (replaceFit fit hu hv hw hs ht)
    rw [permF h] at le
    exact (not_lt_of_ge le) (sub_neg.mp ((change (a:=a) (b:=b) r hs ht).trans_lt
      (mul_neg_of_pos_of_neg (slope hg hm fit) (sub_neg.mpr hl))))
  · intro opt x y z r h hxy hyz
    have fit := fp h hp
    obtain ⟨u,v,w,hu,hv,hw,hs,ht,hl⟩ := up (nc _ _ |>.mp fit.2.1).1 hxy hyz
    have le := opt _ (replaceFit fit hu hv hw hs ht)
    rw [permF h] at le
    exact (not_lt_of_ge le) (sub_pos.mp ((change (a:=a) (b:=b) r hs ht).symm ▸
      mul_pos (slope hg hm fit) (sub_pos.mpr hl)))


open List
private lemma perm_of_eq {p q : Row} (h : p = q) : p.Perm q := by rw [h]

/-- Expose two unequal entries in sorted order, if available. -/
lemma flat {p : Row} (h : ∀ y z r, p.Perm (y::z::r) → y < z → False)
    (a : ℝ) : ∃ b, (b = a ∨ b ∈ p) ∧ p = replicate p.length b := by
  cases p with
  | nil => exact ⟨a,.inl rfl,rfl⟩
  | cons y p =>
    refine ⟨y,.inr (by simp),eq_replicate_of_mem ?_⟩
    intro z hz
    rcases mem_cons.mp hz with e|e
    · exact e
    have t := (perm_cons_erase e).cons y
    exact le_antisymm (le_of_not_gt (h _ _ _ t))
      (le_of_not_gt (h _ _ _ (t.trans (Perm.swap _ _ _))))

def Low (p : Row) := ∃ (r t : ℕ) (a b : ℝ), 0 < a ∧ a ≤ b ∧
  p.Perm (a :: (replicate r b ++ replicate t 0))
def High (p : Row) := ∃ (r : ℕ) (a b : ℝ), 0 ≤ b ∧ b ≤ a ∧ p.Perm (a :: replicate r b)

lemma low {p : Row} (hn : NN p) (hm : 0 < M p) (h : LowerRule p) : Low p := by
  let f := fun x : ℝ => decide (0 < x)
  let u := p.filter f
  let v := p.filter fun x => !f x
  have e : p.Perm (u ++ v) := (filter_append_perm f p).symm
  have ev : v = replicate v.length 0 := by
    apply eq_replicate_of_mem
    intro x hx
    obtain ⟨hx,hx'⟩ := mem_filter.mp hx
    exact le_antisymm (by simpa [f] using hx') (hn x hx)
  have ne : u.toFinset.Nonempty := by
    by_contra hem
    have eu : u = [] := by
      by_contra he
      obtain ⟨x,l,hx⟩ := exists_cons_of_ne_nil he
      exact hem ⟨x,by simp [hx]⟩
    have es := e.sum_eq
    rw [eu,ev] at es
    simp at es
    exact (ne_of_gt hm) es
  obtain ⟨a,ha,ha'⟩ := Finset.exists_min_image _ id ne
  have ha₀ := mem_toFinset.mp ha
  have ap : 0 < a := by simpa [f] using (mem_filter.mp ha₀).2
  let l := u.erase a
  have el : u.Perm (a::l) := perm_cons_erase ha₀
  have al (x : ℝ) (hx : x ∈ l) : a ≤ x :=
    ha' x (mem_toFinset.mpr (el.mem_iff.mpr (mem_cons_of_mem _ hx)))
  have ep := e.trans (el.append_right v)
  obtain ⟨b,hb,he⟩ := flat (p:=l) (by
    intro y z r hyz lt
    exact h a y z (r++v) (ep.trans ((hyz.append_right v).cons a))
      ap (al y (hyz.mem_iff.mpr (by simp))) lt) a
  refine ⟨l.length,v.length,a,b,ap,hb.elim (fun e => e.ge) (al b),?_⟩
  exact ep.trans ((Perm.append (perm_of_eq he) (perm_of_eq ev)).cons a)

lemma high {p : Row} (hn : NN p) (hm : 0 < M p) (h : UpperRule p) : High p := by
  have ne : p.toFinset.Nonempty := by
    cases p with
    | nil => simp [M] at hm
    | cons a p => exact ⟨a,by simp⟩
  obtain ⟨a,ha,ha'⟩ := Finset.exists_max_image _ id ne
  have ha₀ := mem_toFinset.mp ha
  let l := p.erase a
  have el : p.Perm (a::l) := perm_cons_erase ha₀
  have mem (x : ℝ) (hx : x ∈ l) := el.mem_iff.mpr (mem_cons_of_mem a hx)
  obtain ⟨b,hb,he⟩ := flat (p:=l) (by
    intro y z r hyz lt
    have t := (el.trans (hyz.cons a)).trans (Perm.swap _ _ _)
    exact h y z a r (t.trans ((Perm.swap _ _ _).cons y))
      lt (ha' z (mem_toFinset.mpr (mem z (hyz.mem_iff.mpr (by simp)))))) a
  have bp : b ∈ p := hb.elim (fun e => e.symm ▸ ha₀) (mem b)
  exact ⟨l.length,a,b,hn b bp,ha' b (mem_toFinset.mpr bp),el.trans ((perm_of_eq he).cons a)⟩

lemma values {p : Row} {n m s r t a b} (hp : Fits n m s p)
    (he : p.Perm (a :: (replicate r b ++ replicate t 0))) :
    r+t+1 = n ∧ a+r*b = m ∧ a^2+r*b^2 = s := by
  obtain ⟨hl,_,hm,hs⟩ := fp he hp
  simpa [M,S,sum_replicate,nsmul_eq_mul] using And.intro hl (And.intro hm hs)

lemma support {p : Row} {n m s r t a b} (hp : Fits n m s p)
    (he : p.Perm (a :: (replicate r b ++ replicate t 0))) (ha : 0 < a) (hab : a ≤ b) :
    ⌈m^2/s⌉₊ = r+1 ∧ (m^2/s = (↑(r+1 : ℕ) : ℝ) ↔ r = 0 ∨ a = b) := by
  obtain ⟨_,hm,hs⟩ := values hp he
  have pos : 0 < s := by rw [← hs]; positivity
  have id : (↑(r+1 : ℕ) : ℝ)*s - m^2 = r*(b-a)^2 := by
    rw [← hm,← hs,Nat.cast_succ]; ring
  constructor
  · rw [Nat.ceil_eq_iff (by omega), Nat.add_sub_cancel, lt_div_iff₀ pos, div_le_iff₀ pos]
    constructor
    · rw [← hm,← hs]
      have : 0 < a^2 + r*a*(2*b-a) := by
        have : 0 < 2*b-a := by linarith
        positivity
      linarith
    · linarith [mul_nonneg (Nat.cast_nonneg (α:=ℝ) r) (sq_nonneg (b-a))]
  · rw [div_eq_iff pos.ne', eq_comm, ← sub_eq_zero, id]
    simp [sub_eq_zero,eq_comm]

lemma uniqueValues {a b x y : ℝ} {r : ℕ} (hm : a+r*b = x+r*y)
    (hs : a^2+r*b^2 = x^2+r*y^2) (ord : (a ≤ b ∧ x ≤ y) ∨ (b ≤ a ∧ y ≤ x)) :
    a = x ∧ replicate r b = replicate r y := by
  by_cases hr : r = 0
  · subst r; simp_all
  have pos : (0:ℝ) < r := by exact_mod_cast Nat.pos_of_ne_zero hr
  have e : (a-b)^2 = (x-y)^2 := by
    apply mul_left_cancel₀ pos.ne'
    linear_combination (r+1)*hs - (a+r*b+x+r*y)*hm
  have d : a-b = x-y := by
    rcases ord with ⟨h,k⟩|⟨h,k⟩ <;> nlinarith
  have by' : b = y := by
    apply mul_left_cancel₀ (by linarith : (r:ℝ)+1 ≠ 0)
    linarith
  exact ⟨by linarith, by rw [by']⟩

theorem lowUnique {n m s p q} (hp : Fits n m s p) (hq : Fits n m s q)
    (hl : Low p) (hk : Low q) : p.Perm q := by
  obtain ⟨r,t,a,b,ha,hab,h⟩ := hl
  obtain ⟨u,v,x,y,hx,hxy,k⟩ := hk
  obtain ⟨hn,hm,hs⟩ := values hp h
  obtain ⟨hn',hm',hs'⟩ := values hq k
  have e := (support hp h ha hab).1
  have f := (support hq k hx hxy).1
  have : r = u := by omega
  subst u
  have : t = v := by omega
  subst v
  obtain ⟨rfl,g⟩ := uniqueValues (hm.trans hm'.symm) (hs.trans hs'.symm) (.inl ⟨hab,hxy⟩)
  rw [g] at h
  exact h.trans k.symm

theorem highUnique {n m s p q} (hp : Fits n m s p) (hq : Fits n m s q)
    (hl : High p) (hk : High q) : p.Perm q := by
  obtain ⟨r,a,b,_,hab,h⟩ := hl
  obtain ⟨u,x,y,_,hxy,k⟩ := hk
  obtain ⟨hn,hm,hs⟩ := values (t:=0) (a:=a) (r:=r) (b:=b) hp (by simpa using h)
  obtain ⟨hn',hm',hs'⟩ := values (t:=0) (a:=x) (r:=u) (b:=y) hq (by simpa using k)
  have : r = u := by omega
  subst u
  obtain ⟨rfl,g⟩ := uniqueValues (hm.trans hm'.symm) (hs.trans hs'.symm) (.inr ⟨hab,hxy⟩)
  rw [g] at h
  exact h.trans k.symm


open List Set

lemma feasible {n : ℕ} {m s : ℝ} (hn : 2 ≤ n) (hm : 0 < m)
    (lo : m^2/n ≤ s) (hi : s ≤ m^2) : ∃ p, Fits n m s p := by
  cases n with
  | zero => omega
  | succ r =>
    let f := fun y : ℝ => (m-r*y)^2 + r*y^2
    have cf : Continuous f := by unfold f; fun_prop
    have hr : (0:ℝ) < (r:ℝ)+1 := by positivity
    rw [Nat.cast_succ] at lo
    have endpt : f (m/(r+1)) = m^2/(r+1) := by
      unfold f
      field_simp
      ring
    obtain ⟨y,⟨hy,h⟩,he⟩ := intermediate_value_Icc' (show (0:ℝ) ≤ m/(r+1) by positivity)
      cf.continuousOn (show s ∈ Icc (f (m/(r+1))) (f 0) from
        ⟨endpt.trans_le lo, by simpa [f] using hi⟩)
    have ha : 0 ≤ m-r*y := by linarith [(le_div_iff₀ hr).mp h]
    refine ⟨(m-r*y)::replicate r y,by simp,?_,?_,?_⟩
    · rw [nc]
      exact ⟨ha,fun b hb => (mem_replicate.mp hb).2.symm ▸ hy⟩
    · simp [M,sum_replicate,nsmul_eq_mul]
    · simpa [S,sum_replicate,nsmul_eq_mul] using he

lemma cont (n : ℕ) :
    Continuous (fun v : Fin n → ℝ => M (ofFn v)) ∧
    Continuous (fun v : Fin n → ℝ => S (ofFn v)) ∧
    Continuous (fun v : Fin n → ℝ => C (ofFn v)) ∧
    ∀ j, Continuous (fun v : Fin n → ℝ => E g (ofFn v) j) := by
  induction n with
  | zero => simp only [ofFn_zero]; exact ⟨continuous_const,continuous_const,continuous_const,fun _ => continuous_const⟩
  | succ n ih =>
    have c : Continuous (fun v : Fin (n+1) → ℝ => fun i : Fin n => v i.succ) :=
      continuous_pi (fun i => continuous_apply _)
    have d := continuous_apply (A := fun _ : Fin (n+1) => ℝ) 0
    simp only [ofFn_succ,mc,sc,cc,E]
    exact ⟨d.add (ih.1.comp c), (d.pow 2).add (ih.2.1.comp c),
      (d.pow 3).add (ih.2.2.1.comp c), fun j =>
        ((continuous_const.sub d).mul ((ih.2.2.2 j).comp c)).add
          (d.mul ((ih.2.2.2 (j+1)).comp c))⟩

lemma box {n m s} {p : Row} (hp : Fits n m s p) :
    ∃ v : Fin n → ℝ, ofFn v = p ∧ v ∈ Icc 0 (fun _ => m) := by
  rcases hp with ⟨rfl,hn,rfl,_⟩
  refine ⟨p.get,ofFn_get p,fun i => hn _ (get_mem p i),fun i => ?_⟩
  have he := perm_cons_erase (get_mem p i)
  have h : NN (p.get i :: p.erase (p.get i)) := fun x hx => hn x (he.mem_iff.mpr hx)
  change p.get i ≤ p.sum
  rw [he.sum_eq,sum_cons]
  exact le_add_of_nonneg_right (mn ((nc _ _).mp h).2)

lemma optima {n m s} (ne : ∃ p, Fits n m s p) (a b : ℝ) :
    (∃ p, Fits n m s p ∧ ∀ q, Fits n m s q → F a b p ≤ F a b q) ∧
    (∃ p, Fits n m s p ∧ ∀ q, Fits n m s q → F a b q ≤ F a b p) := by
  let A : Set (Fin n → ℝ) := Icc 0 (fun _ => m) ∩
    ({v | M (ofFn v) = m} ∩ {v | S (ofFn v) = s})
  obtain ⟨cm,cs,ccu,ce⟩ := cont n
  have ca : IsCompact A := isCompact_Icc.inter_right
    ((isClosed_eq cm continuous_const).inter (isClosed_eq cs continuous_const))
  have mem {p} (hp : Fits n m s p) : ∃ v ∈ A, ofFn v = p := by
    obtain ⟨v,hv,hb⟩ := box hp
    exact ⟨v,⟨hb,by change M (ofFn v) = m; rw [hv,hp.2.2.1],
      by change S (ofFn v) = s; rw [hv,hp.2.2.2]⟩,hv⟩
  have fit {v} (hv : v ∈ A) : Fits n m s (ofFn v) := by
    refine ⟨length_ofFn,?_,hv.2.1,hv.2.2⟩
    intro x hx
    obtain ⟨i,rfl⟩ := mem_ofFn.mp hx
    exact hv.1.1 i
  obtain ⟨p,hp⟩ := ne
  obtain ⟨v,hv,_⟩ := mem hp
  have cf : Continuous (fun v : Fin n → ℝ => F a b (ofFn v)) :=
    (continuous_const.mul (ce 0)).add (continuous_const.mul ccu)
  obtain ⟨l,hl,ol⟩ := ca.exists_isMinOn ⟨v,hv⟩ cf.continuousOn
  obtain ⟨u,hu,ou⟩ := ca.exists_isMaxOn ⟨v,hv⟩ cf.continuousOn
  refine ⟨⟨_,fit hl,?_⟩,⟨_,fit hu,?_⟩⟩ <;> intro q hq <;>
    obtain ⟨w,hw,rfl⟩ := mem hq
  · exact ol hw
  · exact ou hw


/-- All increasing linear objectives in this cone have the same strict
extrema on the quotient by permutations. -/
lemma strict {n m s l u p a b} (hm : m ≤ 1/32) (pos : 0 < m)
    (hl : Fits n m s l) (hu : Fits n m s u) (hp : Fits n m s p)
    (ll : Low l) (uu : High u) (hg : Good a b) :
    (¬p.Perm l → F a b l < F a b p) ∧ (¬u.Perm p → F a b p < F a b u) := by
  obtain ⟨⟨x,hx,ox⟩,⟨y,hy,oy⟩⟩ := optima ⟨p,hp⟩ a b
  have minL {z} (hz : Fits n m s z) (o : ∀ q, Fits n m s q → F a b z ≤ F a b q) :=
    lowUnique hz hl (low hz.2.1 (hz.2.2.1.symm ▸ pos) ((rules hg hm hz).1 o)) ll
  have maxU {z} (hz : Fits n m s z) (o : ∀ q, Fits n m s q → F a b q ≤ F a b z) :=
    highUnique hu hz uu (high hz.2.1 (hz.2.2.1.symm ▸ pos) ((rules hg hm hz).2 o))
  constructor
  · intro h
    by_contra! e
    exact h (minL hp fun q hq => e.trans ((permF (minL hx ox) a b).symm.trans_le (ox q hq)))
  · intro h
    by_contra! e
    exact h (maxU hp fun q hq => (oy q hq).trans ((permF (maxU hy oy) a b).symm.trans_le e))

def Comparison (v w : Row) :=
  (54000*(C v-C w) ≤ 3*(H v-H w) ∧ 3*(H v-H w) ≤ 95000*(C v-C w)) ∧
  (H v = H w ↔ v.Perm w) ∧ (C v = C w ↔ v.Perm w) ∧
  (¬v.Perm w → C w < C v ∧ H w < H v ∧
    54000*(C v-C w) < 3*(H v-H w) ∧ 3*(H v-H w) < 95000*(C v-C w))

lemma comparePair {v w : Row} (h : ∀ a b, Good a b → ¬v.Perm w → F a b w < F a b v) :
    Comparison v w := by
  by_cases e : v.Perm w
  · have hh : H v = H w := ep e g 0
    have hc : C v = C w := (e.map (· ^ 3)).sum_eq
    simp [Comparison,e,hh,hc]
  have lo := h 3 (-54000) (by intro t hl hu; linarith) e
  have hi := h (-3) 95000 (by intro t hl hu; linarith) e
  unfold F at lo hi
  have hc : C w < C v := by linarith
  have hh : H w < H v := by linarith
  exact ⟨⟨by linarith,by linarith⟩,iff_of_false hh.ne' e,iff_of_false hc.ne' e,
    fun _ => ⟨hc,hh,by linarith,by linarith⟩⟩

theorem sharp {n : ℕ} {m s : ℝ} (hn : 2 ≤ n) (pos : 0 < m) (hm : m ≤ 1/32)
    (lo : m^2/n ≤ s) (hi : s ≤ m^2) :
    ∃ l u, Fits n m s l ∧ Low l ∧ Fits n m s u ∧ High u ∧
      ∀ p, Fits n m s p → Comparison p l ∧ Comparison u p := by
  obtain ⟨⟨l,hl,ol⟩,⟨u,hu,ou⟩⟩ := optima (feasible hn pos lo hi) 0 1
  have hg : Good 0 1 := by intro t _ _; norm_num
  have ll := low hl.2.1 (hl.2.2.1.symm ▸ pos) ((rules hg hm hl).1 ol)
  have uu := high hu.2.1 (hu.2.2.1.symm ▸ pos) ((rules hg hm hu).2 ou)
  refine ⟨l,u,hl,ll,hu,uu,fun p hp => ?_⟩
  exact ⟨comparePair fun _ _ h => (strict hm pos hl hu hp ll uu h).1,
         comparePair fun _ _ h => (strict hm pos hl hu hp ll uu h).2⟩


lemma pad (p : Row) (h : p.length ≤ 3) :
    ∃ x y z : ℝ, M p = x+y+z ∧ S p = x^2+y^2+z^2 ∧ C p = x^3+y^3+z^3 ∧
      H p = H [x,y,z] := by
  rcases p with _|⟨x,_|⟨y,_|⟨z,_|⟨w,p⟩⟩⟩⟩
  · exact ⟨0,0,0,by simp [M,S,C,H,E]⟩
  · exact ⟨x,0,0,by simp [M,S,C,H,E]⟩
  · exact ⟨x,y,0,by simp [M,S,C,H,E]⟩
  · exact ⟨x,y,z,by simp [M,S,C,add_assoc]⟩
  · simp at h; omega

theorem short {p q : Row} (hp : p.length ≤ 3) (hq : q.length ≤ 3)
    (hm : M p = M q) (hs : S p = S q) :
    3*(H p - H q) = D 0*(C p - C q) ∧ (C q < C p → H q < H p) := by
  obtain ⟨x,y,z,h₁,h₂,h₃,h₄⟩ := pad p hp
  obtain ⟨u,v,w,k₁,k₂,k₃,k₄⟩ := pad q hq
  have ch := change (a:=3) (b:= -(D 0)) [] (h₁.symm.trans (hm.trans k₁))
    (h₂.symm.trans (hs.trans k₂))
  have e : 3*(H p - H q) = D 0*(C p - C q) := by
    rw [h₄,k₄,h₃,k₃]
    simp only [F,cc,show C [] = 0 by rfl,E] at ch
    linarith
  exact ⟨e,fun h => by linarith [mul_pos (by norm_num [D,g] : 0 < D 0) (sub_pos.mpr h)]⟩



def L₃ : Row := [0,3/192,3/192]
def U₃ : Row := [1/192,1/192,4/192]

theorem three :
    Fits 3 (1/32) (1/2048) L₃ ∧ Low L₃ ∧ Fits 3 (1/32) (1/2048) U₃ ∧ High U₃ ∧
    0 < H L₃ ∧ 1125/10000 * H L₃ < H U₃ - H L₃ ∧
    H U₃ - H L₃ < 1127/10000 * H L₃ := by
  refine ⟨?_,⟨1,1,3/192,3/192,by norm_num,le_rfl,?_⟩,?_,
    ⟨2,4/192,1/192,by norm_num,by norm_num,?_⟩,?_⟩
  · norm_num [Fits,L₃,NN,M,S]
  · exact (List.perm_append_comm (l₁ := [0]) (l₂ := [3/192,3/192]))
  · norm_num [Fits,U₃,NN,M,S]
  · exact (List.perm_append_comm (l₁ := [1/192,1/192]) (l₂ := [4/192]))
  · norm_num [H,L₃,U₃,E,g]

def P (d : ℝ) : Row := [0,6/d,8/d,15/d]
def Q (d : ℝ) : Row := [2/d,2/d,11/d,14/d]
def central (p : Row) := E (fun i => (i - M p : ℝ)^3) p 0

lemma third (p : Row) : central p = M p - 3*S p + 2*C p := by
  suffices ∀ j : ℕ, ∀ a : ℝ, E (fun i => (i - a : ℝ)^3) p j =
      (j + M p - a)^3 + 3*(j + M p - a)*(M p - S p) +
      M p - 3*S p + 2*C p by simpa [central] using this 0 (M p)
  induction p with
  | nil => simp [E,M,S,C]
  | cons x p ih => intro j a; simp only [E, ih, mc, sc, cc, Nat.cast_add, Nat.cast_one]; ring

lemma diff (d : ℝ) (hd : 0 < d) :
    H (P d) - H (Q d) = 4/d^4 * (d*D 0 - 154*(D 1-D 0)) := by
  simp only [P,Q,H,E,D,Nat.reduceAdd]
  field_simp
  ring

theorem threshold :
    225005/100 * D 0 < 154*(D 1-D 0) ∧ 154*(D 1-D 0) < 225006/100 * D 0 := by
  norm_num [D,g]

theorem reversal (n : ℕ) (hn : 928 ≤ n) :
    0 < 29/(n:ℝ) ∧ 29/(n:ℝ) ≤ 1/32 ∧
    Fits 4 (29/n) (325/(n:ℝ)^2) (P n) ∧ Fits 4 (29/n) (325/(n:ℝ)^2) (Q n) ∧
    C (Q n) < C (P n) ∧ central (Q n) < central (P n) ∧
    (n ≤ 2250 → H (P n) < H (Q n)) ∧ (2251 ≤ n → H (Q n) < H (P n)) := by
  have hd : (928:ℝ) ≤ n := by exact_mod_cast hn
  have pos : (0:ℝ) < n := by linarith
  have hp : Fits 4 (29/n) (325/(n:ℝ)^2) (P n) := by
    norm_num [Fits,P,NN,M,S]
    repeat' first | apply And.intro | positivity | ring1
  have hq : Fits 4 (29/n) (325/(n:ℝ)^2) (Q n) := by
    norm_num [Fits,Q,NN,M,S]
    repeat' first | apply And.intro | positivity | ring1
  have hc : C (Q n) < C (P n) := by
    have he : C (P n) - C (Q n) = 12/(n:ℝ)^3 := by simp [C,P,Q]; ring
    exact sub_pos.mp (he.symm ▸ (by positivity : (0:ℝ) < 12/(n:ℝ)^3))
  refine ⟨by positivity,(div_le_iff₀ pos).mpr (by linarith),hp,hq,hc,?_,?_,?_⟩
  · rw [third,third,hp.2.2.1,hq.2.2.1,hp.2.2.2,hq.2.2.2]; linarith
  · intro h
    apply sub_neg.mp
    rw [diff _ pos]
    have le : (n:ℝ) ≤ 2250 := by exact_mod_cast h
    exact mul_neg_of_pos_of_neg (by positivity) (sub_neg.mpr (lt_trans
      (mul_lt_mul_of_pos_right (by linarith : (n:ℝ) < 225005/100)
        (by norm_num [D,g] : 0 < D 0)) threshold.1))
  · intro h
    apply sub_pos.mp
    rw [diff _ pos]
    have le : (2251:ℝ) ≤ n := by exact_mod_cast h
    exact mul_pos (by positivity) (sub_pos.mpr (threshold.2.trans
      (mul_lt_mul_of_pos_right (by linarith : (225006:ℝ)/100 < n)
        (by norm_num [D,g] : 0 < D 0))))

#print axioms count
#print axioms probabilities
#print axioms variance
#print axioms bounds
#print axioms support
#print axioms lowUnique
#print axioms highUnique
#print axioms sharp
#print axioms short
#print axioms three
#print axioms third
#print axioms threshold
#print axioms reversal

end TwoMoments
