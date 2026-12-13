/- Arithmetic for the skipped-slot problem. Variables are integers to keep
   differences signed. The tree and exchange arguments are in finding.md. -/
import Init

namespace Gaps

def surcharge (r : Int) : Int := max 0 (32*r-16)
def early (r t : Int) : Int := 2032 - 16*(t-r)
def late (r t : Int) : Int := 18*t + surcharge r
def bound (r t : Int) : Int := max (early r t) (late r t)
def choose (r : Int) : Int := (2032 + 16*r - surcharge r + 16) / 34

theorem range (r : Int) (hr : 0 ≤ r) (hr' : r ≤ 40) :
    r < choose r ∧ choose r ≤ 60 ∧
    1008 ≤ bound r (choose r) ∧ bound r (choose r) < 2032 := by
  unfold bound early late choose surcharge
  omega

-- One of the two lines wins at the rounded crossing. Moving by even
-- one integer toward the other line cannot improve the maximum.
theorem rounding (r t : Int) : bound r (choose r) ≤ bound r t := by
  unfold bound early late choose
  omega

theorem cutoff (t : Int) : 2032 ≤ bound 41 t := by
  unfold bound early late surcharge
  omega

-- If there are enough short positions to omit r of them, let x and y
-- stand for the two observed excesses, left for the remaining short
-- depth sum at the first trace and total for the unsuppressed full cost
-- over balanced. The assumptions isolate the tree-counting argument.
theorem lower (r t x y left total : Int) (hr : 0 ≤ r)
    (hleft : left ≤ t-r)
    (hx : 2032 - 16*left ≤ x) (htotal : 18*t ≤ total)
    (hy : total + 16*r + 16*max 0 (r-1) ≤ y) :
    bound r t ≤ max x y ∧
    (r ≤ 40 → bound r (choose r) ≤ max x y) ∧
    (r = 41 → 2032 ≤ max x y) := by
  have h : bound r t ≤ max x y := by
    unfold bound early late surcharge
    omega
  refine ⟨h, fun _ => Int.le_trans (rounding r t) h, ?_⟩
  intro h41
  subst r
  exact Int.le_trans (cutoff t) h

-- Sum of costs minus the cost at depth eight for the latest m
-- positions of the consumed prefix. g ≤ t for the layouts in range.
def difference (m g t : Int) : Int :=
  -16 * min m (t-g) + 17 * max 0 (m+g-(256-2*t))

-- d is the benchmark saving. The hypotheses are its three Kraft
-- bounds for a proper subset and its value for the complete set.
def savings (m d : Int) : Prop :=
  (m < 256 ∧ d ≤ 16*(m+63) ∧ d ≤ 2032 ∧ d ≤ 16*(255-m)) ∨
  (m = 256 ∧ d = 0)

theorem upper (m g r t d : Int)
    (hm : 0 ≤ m) (hg : 0 ≤ g) (hn : m+g ≤ 256) (hgr : g ≤ r)
    (hrt : r ≤ t) (ht : t ≤ 60) (hd : savings m d)
    (hfloor : 1008 ≤ bound r t) :
    d + difference m g t ≤ bound r t := by
  unfold difference bound early late surcharge at *
  unfold savings at hd
  omega

-- Two actual traces achieve the two terms for the proposed layout.
theorem witnesses (r t : Int) (hr : 0 ≤ r) (hrt : r ≤ t) (ht : t ≤ 60) :
    2032 + difference 64 r t = early r t ∧
    16 * max 0 (r-1) + difference (256-r) r t = late r t := by
  unfold difference early late surcharge
  omega

theorem original_layout (r : Int) (hr : 0 ≤ r) :
    (r ≤ 30 → bound r 60 < 2032) ∧
    (31 ≤ r → 2032 < bound r 60) := by
  unfold bound early late surcharge
  omega

theorem balanced (m d : Int) (hd : savings m d) : d ≤ 2032 := by
  unfold savings at hd
  omega

#print axioms range
#print axioms rounding
#print axioms cutoff
#print axioms lower
#print axioms upper
#print axioms witnesses
#print axioms original_layout
#print axioms balanced

end Gaps
