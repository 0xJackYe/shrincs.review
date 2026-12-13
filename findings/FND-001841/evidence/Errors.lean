import Init

/- Algebra used in the hidden-position and mixed-difference arguments.
   Hilbert-space estimates and correspondence with the games are on paper. -/
namespace Errors
open Lean.Grind
variable {R : Type} [CommRing R] [LE R] [LT R] [Std.IsLinearOrder R]
  [Std.LawfulOrderLT R] [OrderedRing R]

-- Mean error recurrence after multiplying by the position space size.
theorem meanStep (m m' i : R) (h : m ≤ 2*i^2)
    (inc : m' ≤ m+2+4*i) : m' ≤ 2*(i+1)^2 := by
  grind

-- Polarization, per real component in the eigenbasis of a reflection.
omit [LE R] [LT R] [Std.IsLinearOrder R] [Std.LawfulOrderLT R] [OrderedRing R] in
theorem mixed (u v a b : R) :
    (u^2-v^2)-(a^2-b^2) =
    ((u-a)-(v-b))*(u+v)+(a-b)*((u-a)+(v-b)) := by
  grind

-- Adding h to the accumulated squared charge B^2 absorbs the
-- distance change even with a previously accumulated query cost c.
theorem accumulate (d e c b B h : R)
    (cost : 0 ≤ c) (growth : b ≤ B) (root : B^2 = b^2+h)
    (prior : d^2 ≤ (c+b)^2)
    (step : e^2 ≤ d^2+h) :
    e^2 ≤ (c+B)^2 := by
  have hh := OrderedRing.mul_le_mul_of_nonneg_left growth cost
  grind

-- Contributions from slots of sizes q,q-1,...,1 and q-1,...,1,0.
omit [LE R] [LT R] [Std.IsLinearOrder R] [Std.LawfulOrderLT R] [OrderedRing R] in
theorem slotStep (q s : R) (h : s=q^2) :
    s+(q+1)+q=(q+1)^2 := by
  grind

-- All differences scaled by N. z is the Cauchy-Schwarz remainder.
theorem combine (q z base mixedCost drift total : R)
    (hr : base ≤ 4*q^2)
    (hm : mixedCost ≤ 2*q^2+z)
    (hd : drift ≤ 4*q^2)
    (ht : total ≤ base+mixedCost+drift) :
    total ≤ 10*q^2+z := by
  grind

theorem large (q z total : R) (h : total ≤ 10*q^2+z)
    (small : 512*z ≤ q^2) :
    512*total ≤ 5121*q^2 := by
  grind
end Errors
