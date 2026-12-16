import WotsTrade
import WotsFive
import WotsExamples

/-! Sharp bounds and exact Pareto frontier for uniform constant-sum words.
All scores use integer arithmetic. At four bits mass = 32 T.
Affine offsets only rename the cells, as shown by translated below. -/
open Finset
namespace Frontier

theorem translated {k} (L : Labels k) (b y : V k) :
    (#{s ∈ words | out L s + b = y + b} : ℤ) = counts L y := by
  unfold counts; simp only [add_left_inj]

/-- Complete the finite spectrum check with representatives of all six levels. -/
theorem levels_hit :
    coeff 15 9 4 2 = -A ∧ coeff 15 9 4 0 = B ∧ coeff 15 9 4 6 = -C ∧
    coeff 15 9 4 8 = 283728368 ∧ coeff 15 9 4 10 = -456432592 ∧ coeff 13 10 3 4 = -E := by
  decide +kernel

theorem zero_iff (a b c d : ℕ) (ha : a ≤ 32) (hb : b ≤ 32) (hc : c ≤ 32)
    (hd : d ≤ 32) : coeff a b c d = 0 ↔ (a+b+c+d)%2 = 1 := by
  constructor
  · intro h
    by_contra! hn
    have hl := lowerA (good_coeff a b c d ha hb hc hd (by omega))
    rw [h,abs_zero] at hl
    exact (by decide +kernel : ¬ A ≤ 0) hl
  · intro h
    have ht := checked a b c d ha hb hc hd
    simp only [check,h,beq_self_eq_true,↓reduceIte,beq_iff_eq] at ht
    rw [coeff,ht]; decide +kernel

def optimal (k : ℕ) (p : ℤ) :=
  (∃ L : Labels k, cap (spec L) p) ∧ ∀ L : Labels k, ∃ x, p ≤ |spec L x|

theorem base_lower {k} (x : V k) (hx : x ≠ 0) (L : Labels (k+1)) :
    ∃ y, A ≤ |spec L y| := by
  obtain ⟨H,_,h⟩ := evenSpace L
  exact ⟨H x,lowerA (h x hx)⟩

def attained (j t : ℤ) :=
  ∃ L : Labels 4, cap (spec L) B ∧ J (spec L) = j ∧ mass (spec L) = 32*t

set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
theorem attain₁ : attained J₁ T₁ := by
  refine ⟨labels 4 first, cap_of _ _ test4, ?_⟩
  rw [(scores _).1,(scores _).2,eval_spec]
  decide +kernel

set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
theorem attain₂ : attained J₂ T₂ := by
  refine ⟨labels 4 second, cap_of _ _ test4b, ?_⟩
  rw [(scores _).1,(scores _).2,eval_spec]
  decide +kernel

def realized (j m : ℤ) := ∃ L : Labels 4, J (spec L) = j ∧ mass (spec L) = m
def minimal (j m : ℤ) := realized j m ∧
  ∀ a b, realized a b → a ≤ j → b ≤ m → a = j ∧ b = m

theorem exact_pairs (j m : ℤ) :
    minimal j m ↔ (j = J₁ ∧ m = 32*T₁) ∨ (j = J₂ ∧ m = 32*T₂) := by
  obtain ⟨X,_,hx,tx⟩ := attain₁
  obtain ⟨Y,_,hy,ty⟩ := attain₂
  have h1 : realized J₁ (32*T₁) := ⟨X,hx,tx⟩
  have h2 : realized J₂ (32*T₂) := ⟨Y,hy,ty⟩
  have hj : J₁ < J₂ := by decide +kernel
  have ht : T₂ < T₁ := by decide +kernel
  constructor
  · rintro ⟨⟨L,rfl,rfl⟩,best⟩
    rcases (four L).2 with ⟨a,b⟩|⟨a,b⟩
    · have := best _ _ h1 a b; omega
    · have := best _ _ h2 a b; omega
  · rintro (⟨rfl,rfl⟩|⟨rfl,rfl⟩)
    · refine ⟨h1,?_⟩
      rintro _ _ ⟨L,rfl,rfl⟩ a b
      have h := (four L).2; unfold frontier at h; omega
    · refine ⟨h2,?_⟩
      rintro _ _ ⟨L,rfl,rfl⟩ a b
      have h := (four L).2; unfold frontier at h; omega

theorem result :
    (words.card : ℤ) = M ∧
    optimal 1 0 ∧ optimal 2 A ∧ optimal 3 A ∧ optimal 4 B ∧ optimal 5 E ∧
    attained J₁ T₁ ∧ attained J₂ T₂ ∧
    (∀ L : Labels 4, frontier (J (spec L)) (mass (spec L))) ∧
    (∀ j m, minimal j m ↔ (j = J₁ ∧ m = 32*T₁) ∨ (j = J₂ ∧ m = 32*T₂)) ∧
    (∀ k (L : Labels k) y, tr (spec L) y = 2^k * counts L y - M) ∧
    (∀ k (L : Labels k), J (spec L) = 2^k * (∑ y, counts L y ^ 2) - M^2) := by
  exact ⟨word_count, ⟨⟨_,cap_of _ _ test1⟩,fun _ => ⟨0,abs_nonneg _⟩⟩,
    ⟨⟨_,cap_of _ _ test2⟩,base_lower (unitV (0 : Fin 1)) (by decide +kernel)⟩,
    ⟨⟨_,cap_of _ _ test3⟩,base_lower (unitV (0 : Fin 2)) (by decide +kernel)⟩,
    ⟨⟨_,cap_of _ _ test4⟩,fun L => (four L).1⟩,
    ⟨⟨_,cap_of _ _ test5⟩,five⟩,attain₁,attain₂,fun L => (four L).2,
    exact_pairs,fun _ => count_formula,fun _ => collision⟩

#print axioms result
#print axioms translated
#print axioms zero_iff
#print axioms levels_hit
end Frontier
