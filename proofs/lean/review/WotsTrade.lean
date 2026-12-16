import WotsSeven
open Finset
namespace Frontier
set_option maxHeartbeats 1500000
theorem check_iff {k} (f : V k → Bool) : checkAll k f = true ↔ ∀ x, f x = true := by
  refine ⟨all_ok f, ?_⟩
  induction k with
  | zero => exact fun h => h 0
  | succ k ih =>
    intro h
    rw [checkAll,Bool.and_eq_true]
    exact ⟨ih _ fun x => h _,ih _ fun x => h _⟩

theorem grid_ok (f : V 3 → ℤ) (hz : f 0 = 0) (hl : ∀ x, x ≠ 0 → f x ∈ levels) :
    valid f = true := by
  have h := seven
  simp only [List.all_eq_true] at h
  have ht := h _ (hl (triple 0 0 1) (by decide +kernel)) _ (hl (triple 0 1 0) (by decide +kernel))
    _ (hl (triple 0 1 1) (by decide +kernel)) _ (hl (triple 1 0 0) (by decide +kernel))
    _ (hl (triple 1 0 1) (by decide +kernel)) _ (hl (triple 1 1 0) (by decide +kernel))
    _ (hl (triple 1 1 1) (by decide +kernel))
  have e : f = grid (f (triple 0 0 1)) (f (triple 0 1 0)) (f (triple 0 1 1))
      (f (triple 1 0 0)) (f (triple 1 0 1)) (f (triple 1 1 0)) (f (triple 1 1 1)) := by
    funext x
    have ex : x = triple (x 0) (x 1) (x 2) := by funext i; fin_cases i <;> rfl
    have two : ∀ z : F, z = 0 ∨ z = 1 := by decide +kernel
    unfold grid
    rcases two (x 0) with a|a <;> rcases two (x 1) with b|b <;>
      rcases two (x 2) with c|c <;> rw [a,b,c] at ex ⊢ <;> rw [ex] <;>
      first | rfl | exact (show f (triple 0 0 0) = 0 from (congrArg f (show triple 0 0 0 = 0 by decide +kernel)).trans hz)
  exact (congrArg valid e).trans ht

theorem lowerA {z c d} (h : Good z c d) : A ≤ |z| := by
  unfold Good E A B C at h
  unfold A
  rw [le_abs] at h ⊢
  omega

theorem large (f : V 3 → ℤ) (ha : ∀ x, x ≠ 0 → A ≤ |f x|)
    (hz : f 0 = 0) (x : V 3) (hx : 283728368 ≤ |f x|) :
    J₂ ≤ J f ∧ 16*T₂ ≤ mass f := by
  have ne : x ≠ 0 := by intro e; rw [e,hz,abs_zero] at hx; omega
  let b (u : V 3) : ℤ := A^2 - (if u = 0 then A^2 else 0) +
    (if u = x then 283728368^2 - A^2 else 0)
  have bd : ∀ u, b u ≤ f u ^ 2 := by
    intro u
    by_cases hu : u = 0
    · simp [b,hu,ne.symm,sq_nonneg]
    by_cases he : u = x
    · subst u; simp [b,ne]; nlinarith [sq_abs (f x)]
    simp [b,hu,he]
    have ht := ha u hu
    unfold A at *
    nlinarith [sq_abs (f u)]
  have s := sum_le_sum (s:=univ) (fun u _ => bd u)
  have he : (∑ u, b u) = 6*A^2 + 283728368^2 := by
    simp [b,sum_add_distrib,sum_sub_distrib]; ring
  rw [he] at s
  refine ⟨le_trans (by unfold J₂ A; decide +kernel) s, ?_⟩
  have hp := peak_mass f x
  unfold T₂; omega

theorem four (L : Labels 4) : (∃ x, B ≤ |spec L x|) ∧ frontier (J (spec L)) (mass (spec L)) := by
  obtain ⟨H,hi,hg⟩ := evenSpace (k:=3) L
  let f := spec L ∘ H
  have hz : f 0 = 0 := by simp [f,spec]
  have hj : J f ≤ J (spec L) := restrict_J _ _ hi
  have hm : 2^4 * mass f ≤ 2^3 * mass (spec L) := restrict_mass _ _
  by_cases big : ∃ x, 283728368 ≤ |f x|
  · obtain ⟨x,hx⟩ := big
    obtain ⟨a,b⟩ := large f (fun u hu => lowerA (hg u hu)) hz x hx
    exact ⟨⟨H x,le_trans (by unfold B; decide) hx⟩, Or.inr ⟨a.trans hj,by omega⟩⟩
  push Not at big
  have small (x) (hx : x ≠ 0) :
      (f x = -A ∧ (col L (H x) 3 = 2 ∨ col L (H x) 3 = 3)) ∨
      (f x = B ∧ col L (H x) 3 % 4 < 2) ∨ f x = -C := by
    have h : Good (f x) _ _ := hg x hx
    have hh := big x
    unfold Good E at h
    rw [abs_lt] at hh
    rw [le_abs] at h
    omega
  have v := grid_ok f hz (by
    intro x hx; simp only [levels,List.mem_cons,List.not_mem_nil,or_false]
    exact (small x hx).imp And.left (Or.imp And.left id))
  simp only [valid,Bool.or_eq_true,Bool.and_eq_true,Bool.not_eq_eq_eq_not,
    Bool.not_true,decide_eq_true_eq,decide_eq_false_iff_not] at v
  have ev (hn : ∀ x, f x ≠ -C) : 4 ∣ total 3 (fun x => mark (f x)) := by
    let g := fun j => (dot (L (3,j))).comp H
    have e (x) : 4 ∣ (load g x ^ 2 - load g x) - mark (f x) := by
      have ee : load g x = col L (H x) 3 := (load_col L H 3 x).symm
      rw [ee]
      by_cases hx : x = 0
      · subst x; simp [hz,col,wt,mark,A]
      rcases small x hx with ⟨h,a|a⟩|⟨h,a⟩|h
      · rw [a,h]; decide +kernel
      · rw [a,h]; decide +kernel
      · rw [h,show mark B = 0 by decide +kernel,sub_zero]
        let d : ℤ := col L (H x) 3
        have hd : d%4 < 2 := by unfold d; omega
        have he : d = 4*(d/4) ∨ d = 4*(d/4)+1 := by omega
        change 4 ∣ d^2 - d
        rcases he with e|e
        · exact ⟨4*(d/4)^2 - d/4,by linear_combination (d + 4*(d/4) - 1) * e⟩
        · exact ⟨4*(d/4)^2 + d/4,by linear_combination (d + 4*(d/4)) * e⟩
      · exact (hn x h).elim
    have hs := dvd_sum (s:=univ) (fun x _ => e x)
    rw [sum_sub_distrib] at hs
    rw [← sum_total]
    exact (dvd_sub_right (pairs g)).mp hs
  rcases v with ⟨a,b⟩|⟨a,b⟩
  · have hn : ∀ x, f x ≠ -C := fun x => of_decide_eq_true (all_ok _ a x)
    exact (b (ev hn)).elim
  · constructor
    · by_contra! h
      have hh : checkAll 3 (fun x => decide (|f x| < B)) = true :=
        (check_iff _).mpr fun x => decide_eq_true (h (H x))
      simp [hh] at a
    · rw [← (scores f).1,← (scores f).2] at b
      unfold frontier
      omega
end Frontier
