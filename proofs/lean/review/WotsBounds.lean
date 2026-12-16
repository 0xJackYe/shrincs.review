import WotsScores
open Finset Module
open scoped Classical
namespace Frontier
variable {k : ℕ}
set_option maxHeartbeats 3000000
theorem checked (a b c d : ℕ) (ha : a ≤ 32) (hb : b ≤ 32) (hc : c ≤ 32) (hd : d ≤ 32) :
    check a b c d = true := by
  have h : row d = true := by
    interval_cases d
    · exact row0
    · exact row1
    · exact row2
    · exact row3
    · exact row4
    · exact row5
    · exact row6
    · exact row7
    · exact row8
    · exact row9
    · exact row10
    · exact row11
    · exact row12
    · exact row13
    · exact row14
    · exact row15
    · exact row16
    · exact row17
    · exact row18
    · exact row19
    · exact row20
    · exact row21
    · exact row22
    · exact row23
    · exact row24
    · exact row25
    · exact row26
    · exact row27
    · exact row28
    · exact row29
    · exact row30
    · exact row31
    · exact row32
  simp only [row,List.all_eq_true,List.mem_range] at h
  exact h c (by omega) b (by omega) a (by omega)

def Good (z : ℤ) (c d : ℕ) :=
  E ≤ |z| ∨
    (((4 ≤ c ∧ c ≤ 5) ∨ (d%2 = 1 ∧ 3 ≤ c ∧ c ≤ 6)) ∧
     ((z = -A ∧ (d = 2 ∨ d = 3)) ∨ (z = B ∧ d%4 < 2) ∨ z = -C ∨
       z = 283728368 ∨ z = -456432592))

theorem good_coeff (a b c d : ℕ) (ha : a ≤ 32) (hb : b ≤ 32) (hc : c ≤ 32)
    (hd : d ≤ 32) (he : (a+b+c+d)%2 = 0) : Good (coeff a b c d) c d := by
  have h := checked a b c d ha hb hc hd
  have bd : base = 2722258935367507707706996859454145691648 := by decide +kernel
  simp [check,he,bd] at h
  unfold Good coeff center
  rw [bd]
  unfold A B C E
  rw [le_abs]
  split <;> omega

def form (L : Labels k) (i : Fin 4) : V k →ₗ[F] F := ∑ j : Fin 32, dot (L (i,j))
theorem parity (L : Labels k) (i : Fin 4) (x : V k) :
    (col L x i)%2 = (form L i x).val := by
  have h : (col L x i : F) = form L i x := by rw [col, wt_cast, form, LinearMap.sum_apply]
  rw [← h,ZMod.val_natCast]
theorem evenSpace (L : Labels (k+1)) :
    ∃ H : V k →ₗ[F] V (k+1), Function.Injective H ∧ ∀ x : V k, x ≠ 0 →
      Good ((spec L ∘ H) x) (col L (H x) 2) (col L (H x) 3) := by
  obtain ⟨H,hi,he⟩ := restrictKer (r:=k) (form L 0 + form L 1 + form L 2 + form L 3)
    (by rw [finrank_self])
  refine ⟨H,hi,fun x hx => ?_⟩
  have hn : H x ≠ 0 := fun h => hx (hi (h.trans (map_zero _).symm))
  simp only [Function.comp_apply,spec,ite_eq_right hn,W_eq]
  apply good_coeff _ _ _ _ (wt_le _) (wt_le _) (wt_le _) (wt_le _)
  rw [← ZMod.val_natCast, Nat.cast_add,Nat.cast_add,Nat.cast_add]
  have h (i) : (col L (H x) i : F) = form L i (H x) := by
    rw [col,wt_cast,form,LinearMap.sum_apply]
  change ((↑(col L (H x) 0) + ↑(col L (H x) 1) + ↑(col L (H x) 2) + ↑(col L (H x) 3) : F)).val = 0
  rw [h,h,h,h]
  exact congrArg (fun z : F => z.val) (he x)

def bit (a : F) : ℤ := if a = 0 then 0 else 1
def load (g : Fin 32 → V k →ₗ[F] F) (x : V k) := ∑ j, bit (g j x)
theorem load_col {r : ℕ} (L : Labels k) (H : V r →ₗ[F] V k) (i) (x) :
    (col L (H x) i : ℤ) = load (fun j => (dot (L (i,j))).comp H) x := wt_int _
theorem bit_sum (l : V 3 →ₗ[F] F) : 4 ∣ ∑ x, bit (l x) := by
  have e : 2 * (∑ x, bit (l x)) = ∑ x, (1 - sg (l x)) := by
    rw [mul_sum]; exact sum_congr rfl fun x _ => by unfold bit sg; split <;> decide
  rw [sum_sub_distrib,ortho,sum_const,card_univ,cardV] at e
  split at e <;> norm_num at e <;> omega

theorem pairs (g : Fin 32 → V 3 →ₗ[F] F) :
    4 ∣ ∑ x, (load g x ^ 2 - load g x) := by
  suffices ∀ s : Finset (Fin 32),
      4 ∣ ∑ x, ((∑ i ∈ s, bit (g i x)) ^ 2 - ∑ i ∈ s, bit (g i x)) from this univ
  intro s
  induction s using Finset.induction_on with
  | empty => simp
  | @insert a s ha ih =>
    have id (x) : (∑ i ∈ insert a s, bit (g i x)) ^ 2 - ∑ i ∈ insert a s, bit (g i x) =
        ((∑ i ∈ s, bit (g i x)) ^ 2 - ∑ i ∈ s, bit (g i x)) +
        ∑ i ∈ s, (bit (g a x) + bit (g i x) - bit ((g a + g i) x)) := by
      have aux : ∀ u v : F, bit u + bit v - bit (u+v) = 2 * bit u * bit v := by decide +kernel
      simp only [sum_insert ha, LinearMap.add_apply,aux,← mul_sum]
      generalize (∑ i ∈ s, bit (g i x)) = y
      unfold bit; split <;> ring
    simp_rw [id]
    rw [sum_add_distrib,sum_comm (s := (univ : Finset (V 3))) (t := s)]
    apply dvd_add ih
    refine dvd_sum fun i _ => ?_
    rw [sum_sub_distrib,sum_add_distrib]
    exact dvd_sub (dvd_add (bit_sum _) (bit_sum _)) (bit_sum _)
end Frontier
