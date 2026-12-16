/-! Exact radix computation for the 32 by 4 binary matrix.
The digit at position 240 is rounded to nearest and read as a balanced residue.
Each selected bit uses X^w - 1, so odd profiles have their signs reversed.
They have zero middle coefficient. -/
namespace Frontier
def base : Nat := 2^131
def factor (w a : Nat) := (base^w - 1)^a * (base^w + 1)^(32-a)
def packed (a b c d : Nat) := (factor 1 a * factor 2 b) * (factor 4 c * factor 8 d)
def readMid (z : Nat) := (z + base^240 / 2) / base^240 % base
def center (v : Nat) : Int := if v < base/2 then v else (v : Int) - base
def coeff (a b c d : Nat) := center (readMid (packed a b c d))
def A : Int := 155117520
def B : Int := 165815280
def C : Int := 202663120
def E : Int := 476050320
def M : Int := 5181241160064611531897369560287267312
def check (a b c d : Nat) : Bool :=
 let v := readMid (packed a b c d)
 if (a+b+c+d)%2 == 1 then v == 0 else
 (v > 476050320 && v < base - 476050320) ||
 v == base - 476050320 ||
 (((4 ≤ c && c ≤ 5) || (d%2 == 1 && 3 ≤ c && c ≤ 6)) &&
 ((v == base - 155117520 && (d == 2 || d == 3)) ||
 (v == 165815280 && d%4 < 2) ||
 v == base - 202663120 || v == 283728368 || v == base - 456432592))
def row (d : Nat) := (List.range 33).all fun c => (List.range 33).all fun b =>
 (List.range 33).all fun a => check a b c d
set_option maxHeartbeats 0
set_option maxRecDepth 10000
theorem row0 : row 0 = true := by decide +kernel
theorem row1 : row 1 = true := by decide +kernel
theorem row2 : row 2 = true := by decide +kernel
theorem row3 : row 3 = true := by decide +kernel
theorem row4 : row 4 = true := by decide +kernel
theorem row5 : row 5 = true := by decide +kernel
theorem row6 : row 6 = true := by decide +kernel
theorem row7 : row 7 = true := by decide +kernel
theorem row8 : row 8 = true := by decide +kernel
theorem row9 : row 9 = true := by decide +kernel
theorem row10 : row 10 = true := by decide +kernel
theorem row11 : row 11 = true := by decide +kernel
theorem row12 : row 12 = true := by decide +kernel
theorem row13 : row 13 = true := by decide +kernel
theorem row14 : row 14 = true := by decide +kernel
theorem row15 : row 15 = true := by decide +kernel
theorem row16 : row 16 = true := by decide +kernel
theorem row17 : row 17 = true := by decide +kernel
theorem row18 : row 18 = true := by decide +kernel
theorem row19 : row 19 = true := by decide +kernel
theorem row20 : row 20 = true := by decide +kernel
theorem row21 : row 21 = true := by decide +kernel
theorem row22 : row 22 = true := by decide +kernel
theorem row23 : row 23 = true := by decide +kernel
theorem row24 : row 24 = true := by decide +kernel
theorem row25 : row 25 = true := by decide +kernel
theorem row26 : row 26 = true := by decide +kernel
theorem row27 : row 27 = true := by decide +kernel
theorem row28 : row 28 = true := by decide +kernel
theorem row29 : row 29 = true := by decide +kernel
theorem row30 : row 30 = true := by decide +kernel
theorem row31 : row 31 = true := by decide +kernel
theorem row32 : row 32 = true := by decide +kernel
end Frontier
