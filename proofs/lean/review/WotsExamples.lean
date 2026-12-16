import WotsCube
namespace Frontier
def simplex (n : ℕ) := (List.range n).map (·+1)
def repeatList (n : ℕ) (l : List ℕ) := (List.replicate n l).flatten
def Z : List ℕ := [1,2,4,8,15]
def first : Fin 4 → List ℕ :=
  ![repeatList 4 (simplex 7),repeatList 2 (simplex 7),simplex 7 ++ [4],[1,2,3,4,8]]
def second : Fin 4 → List ℕ :=
  ![repeatList 4 (simplex 7),repeatList 2 (simplex 7),simplex 7,[1,1,8]]
def fifth : Fin 4 → List ℕ :=
  ![repeatList 2 (simplex 15),simplex 15,Z,Z ++ Z ++ [16]]
def labels (k : ℕ) (m : Fin 4 → List ℕ) (idx : ℕ → ℕ := id) : Labels k :=
  fun j i => (((m j.1).getD j.2.val 0 / 2^(idx i.val) % 2 : ℕ) : F)
def small (k : ℕ) := labels k first (fun i => if i = 0 then 3 else i-1)
def value {k} (L : Labels k) (x : V k) :=
  if x = 0 then (0:ℤ) else coeff (col L x 0) (col L x 1) (col L x 2) (col L x 3)
theorem eval_spec {k} (L : Labels k) : spec L = value L := by
  funext x; simp only [spec,value,W_eq]
def capTest {k} (L : Labels k) (p : ℤ) := checkAll k fun x => decide (|value L x| ≤ p)
theorem cap_of {k} (L : Labels k) (p : ℤ) (h : capTest L p = true) : cap (spec L) p := by
  rw [eval_spec]; intro x; exact of_decide_eq_true (all_ok _ h x)
set_option maxHeartbeats 0
set_option maxRecDepth 10000
theorem test1 : capTest (small 1) 0 = true := by decide +kernel
theorem test2 : capTest (small 2) A = true := by decide +kernel
theorem test3 : capTest (small 3) A = true := by decide +kernel
theorem test4 : capTest (labels 4 first) B = true := by decide +kernel
theorem test4b : capTest (labels 4 second) B = true := by decide +kernel
theorem test5 : capTest (labels 5 fifth) E = true := by decide +kernel
end Frontier
