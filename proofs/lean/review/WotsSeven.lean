import WotsBounds
import WotsCube
open Finset
namespace Frontier
def J₁ : ℤ := 171863377147180800
def J₂ : ℤ := 178729901288236800
def T₁ : ℤ := 178518870
def T₂ : ℤ := 139739490
def frontier (j m : ℤ) := (J₁ ≤ j ∧ 32*T₁ ≤ m) ∨ (J₂ ≤ j ∧ 32*T₂ ≤ m)
def mark (z : ℤ) : ℤ := if z = -A then 2 else 0
def levels := [-A,B,-C]
def triple (x y z : F) : V 3 := cons x (cons y (cons z 0))
def grid (a b c d e f g : ℤ) (x : V 3) : ℤ :=
  if x 0 = 0 then
    if x 1 = 0 then (if x 2 = 0 then 0 else a) else (if x 2 = 0 then b else c)
  else
    if x 1 = 0 then (if x 2 = 0 then d else e) else (if x 2 = 0 then f else g)
def valid (f : V 3 → ℤ) : Bool :=
  (checkAll 3 (fun x => decide (f x ≠ -C)) && !(decide (4 ∣ total 3 (fun x => mark (f x))))) ||
  ((!checkAll 3 (fun x => decide (|f x| < B))) &&
    ((decide (J₁ ≤ energy f) && decide (16*T₁ ≤ variation f)) ||
     (decide (J₂ ≤ energy f) && decide (16*T₂ ≤ variation f))))
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
theorem seven : (levels.all fun a => levels.all fun b => levels.all fun c =>
    levels.all fun d => levels.all fun e => levels.all fun f => levels.all fun g =>
      valid (grid a b c d e f g)) = true := by decide +kernel
end Frontier
