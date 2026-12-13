import Init

/- Independent algebraic checks. The quantum model and its interpretation
   of each hypothesis are given in the accompanying paper argument. -/
namespace Potential
open Lean.Grind

section
variable {R : Type} [CommRing R] [LE R] [LT R] [Std.IsLinearOrder R]
  [Std.LawfulOrderLT R] [OrderedRing R]

-- On a nonuniform component, the old overlap of the two paths disappears.
-- Sum over real and imaginary parts and an orthonormal basis of the range of D.
theorem component (a b : R) :
    a*a + b*b - (a-b)*(a-b) = 2*a*b ∧ 2*a*b ≤ a*a+b*b := by
  have h : 0 ≤ (a-b)^2 := OrderedRing.sq_nonneg
  grind

-- Local query estimate. Only the addressed cell can change.
-- m is the squared norm on this address, x and y its D masses.
theorem query (r w m x y : R) (hw : 0 ≤ w) (hr : w ≤ r)
    (hx : 0 ≤ x) (hy : y ≤ m) (hm : 0 ≤ m) :
    w*y ≤ w*x + r*m := by
  have a := OrderedRing.mul_le_mul_of_nonneg_left hy hw
  have b := OrderedRing.mul_le_mul_of_nonneg_right hr hm
  have c := OrderedRing.mul_le_mul_of_nonneg_left hx hw
  grind

-- x is a cell's D mass. When the column is chosen, it loses at least
-- one unit of weight even if this cell is not the one disclosed.
theorem retire (w x post : R) (hw : 1 ≤ w) (hx : 0 ≤ x)
    (cases : post = 0 ∨ post = (w-1)*x) :
    post + x ≤ w*x := by
  have h := OrderedRing.mul_le_mul_of_nonneg_right hw hx
  grind

-- d is squared distance multiplied by the randomizer count.
-- v is the combined potential. c is the combined incremental query budget.
inductive Trace : R → R → R → Prop
| start : Trace 0 0 0
| step {d v c d' v' u a b : R}
    (prev : Trace d v c)
    (distance : d' ≤ d + a + b)
    (potential : v' + a + b ≤ v + u) :
    Trace d' v' (c + u)

theorem telescoping {d v c : R} (tr : Trace d v c) : d + v ≤ c := by
  induction tr with
  | start => grind
  | step => grind

theorem finish {d v c r q : R} (tr : Trace d v c)
    (budget : c ≤ 2*r*q) (nonneg : 0 ≤ v) : d ≤ 2*r*q := by
  have h := telescoping tr
  grind
end
end Potential
