import CrowdedCompare

/-! TASK-030542. One uniform sample, with the full maximum written as a finite supremum. -/
open Finset
noncomputable section
namespace Crowded
attribute [local irreducible] L p D
set_option maxRecDepth 10000
set_option maxHeartbeats 800000

lemma positiveW (a : Draws) (w : Leaves) : 0 < W a w := by
  let k : Fin p := ⟨0,by norm_num [p]⟩
  have hs (r : Fin 10) : (seen a w (a k) r).Nonempty :=
    ⟨w k r,mem_image.mpr ⟨k,mem_filter.mpr ⟨mem_univ _,rfl⟩,rfl⟩⟩
  refine lt_of_lt_of_le ?_ (single_le_sum (f := weight a w) (fun _ _ =>
    weight_nn _ _ _) (mem_univ (a k)))
  exact div_pos (prod_pos fun r _ => Nat.cast_pos.mpr (card_pos.mpr (hs r))) (by norm_num [D])

def masks := univ.erase trivialTest
lemma mask_exists : masks.Nonempty := by
  apply card_pos.mp
  have h : Fintype.card Test = 2^175 := by norm_num [Test, Mask, Fintype.card_fun]
  rw [masks,card_erase_of_mem (mem_univ _),card_univ,h]
  norm_num

def beta (a : Draws) (w : Leaves) :=
  masks.sup' mask_exists (fun m => |total a w m| / W a w)

theorem beta_event (a : Draws) (w : Leaves) (c : ℝ) : c < beta a w ↔ tail a w c := by
  rw [beta,lt_sup'_iff]
  simp only [masks,mem_erase,mem_univ,and_true,lt_div_iff₀ (positiveW a w),tail]

def B (c : ℝ) : Event := fun a w => c < beta a w

lemma B_eq (c : ℝ) : B c = E c := by
  funext a w
  exact propext (beta_event a w c)

/-- The directions, symmetric difference, cutoff comparison and four checks
all refer to the same uniform law. No auxiliary probabilistic hypotheses. -/
theorem result (c d : ℝ) (hc : 0.0030 ≤ c ∧ c ≤ 0.0038) (hd : 0.0030 ≤ d ∧ d ≤ 0.0038) :
    pr (fun a w => crowded 13 a ∧ ¬B c a w) ≤ missCost ∧
    pr (fun a w => B c a w ∧ ¬crowded 13 a) ≤ extraCost ∧
    pr (fun a w => (crowded 13 a ∧ ¬B c a w) ∨ (B c a w ∧ ¬crowded 13 a)) < probH 13 / 6500 ∧
    1 / 2^53 < pr (B c) ∧ pr (B c) < 1 / 2^52 ∧
    pr (B c) < 6501 / 6500 * pr (B d) ∧
    1 / 2^40 < pr (B 0.00080) ∧ pr (B 0.0016) < 1 / 2^40 ∧
    1 / 2^64 < pr (B 0.00930) ∧ pr (B 0.01065) < 1 / 2^64 := by
  simp only [B_eq]
  obtain ⟨hm,he⟩ := directions hc
  obtain ⟨h,l,u,r⟩ := comparison hc hd
  exact ⟨hm,he,h,l,u,r,outside⟩

end Crowded
#print axioms Crowded.beta_event
#print axioms Crowded.result
