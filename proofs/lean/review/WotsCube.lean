import WotsScores
open Finset
namespace Frontier
def cons {k} (a : F) (x : V k) : V (k+1) := Fin.cons a x
def total : (k : ℕ) → (V k → ℤ) → ℤ
  | 0,f => f 0
  | k+1,f => total k (fun x => f (cons 0 x)) + total k (fun x => f (cons 1 x))
theorem sum_total {k} (f : V k → ℤ) : ∑ x, f x = total k f := by
  induction k with
  | zero => rw [Fintype.sum_unique,total]; exact congrArg f (Subsingleton.elim _ _)
  | succ k ih =>
    rw [← Equiv.sum_comp (Fin.consEquiv (fun _ : Fin (k+1) => F)) f,
      Fintype.sum_prod_type, show ∀ g : F → ℤ, (∑ i, g i) = g 0 + g 1 from fun g => Fin.sum_univ_two g, ih, ih]
    rfl

def checkAll : (k : ℕ) → (V k → Bool) → Bool
  | 0,f => f 0
  | k+1,f => checkAll k (fun x => f (cons 0 x)) && checkAll k (fun x => f (cons 1 x))
theorem all_ok {k} (f : V k → Bool) (h : checkAll k f = true) : ∀ x, f x = true := by
  induction k with
  | zero => intro x; rw [Subsingleton.elim x 0]; exact h
  | succ k ih =>
    rw [checkAll,Bool.and_eq_true] at h
    intro x
    obtain ⟨⟨a,y⟩,rfl⟩ := (Fin.consEquiv (fun _ : Fin (k+1) => F)).surjective x
    rcases (show ∀ z : F, z = 0 ∨ z = 1 by decide +kernel) a with rfl|rfl
    · exact ih _ h.1 y
    · exact ih _ h.2 y

def energy {k} (f : V k → ℤ) := total k (fun x => (f x)^2)
def variation {k} (f : V k → ℤ) :=
  total k (fun y => |total k (fun x => f x * sg (dot y x))|)
theorem scores {k} (f : V k → ℤ) : J f = energy f ∧ mass f = variation f := by
  simp only [J, mass,tr, sum_total,energy,variation,and_self]
end Frontier
