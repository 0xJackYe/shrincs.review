-- SPDX-License-Identifier: MIT
-- PRF-000033 / TASK-045368
import BatchLower

/-!
# The three consecutive runs attain the bound

A prefix of the construction has depths 7, 8 and 9 in that order.
Charge it against the comparator at reference depths 6, 7 and 8.
At full length Kraft equality gives the last endpoint directly.
-/

noncomputable section
namespace RoundedTree

theorem design_compact (t : ℕ) : Compact (design t) := by
  intro d hd
  simp only [design, List.mem_append, List.mem_replicate] at hd
  omega

theorem design_saving (t : ℕ) : short (design t) = t := by
  simp only [short, design, append_tally, replicate_tally]
  omega

theorem runs (t n : ℕ) :
    (design t).take n = List.replicate (min n t) 7 ++
      (List.replicate (min (n-t) (256-3*t)) 8 ++
       List.replicate (min (n-t-(256-3*t)) (2*t)) 9) := by
  simp only [design, List.take_append, List.take_replicate, List.length_replicate]

theorem profile {x xs : List ℕ} {t : ℕ} (h : x++xs = design t) :
    x.sum = 7 * min x.length t + 8 * min (x.length-t) (256-3*t) +
        9 * min (x.length-t-(256-3*t)) (2*t) ∧
    extra x = min (x.length-t-(256-3*t)) (2*t) := by
  have hx : (design t).take x.length = x := by rw [← h, List.take_left]
  have eq := (hx.symm.trans (runs t x.length))
  constructor
  · conv => lhs; rw [eq]
    simp only [List.sum_append, replicate_sum]
    omega
  · conv => lhs; rw [eq]
    simp only [extra, append_tally, replicate_tally]
    norm_num [flag]

theorem comparator_bounds {y ys : List ℕ} (h : Shape (y ++ ys)) :
    7*y.length ≤ y.sum + 63 ∧ 8*y.length ≤ y.sum + 127 ∧
    9*y.length ≤ y.sum + 256 := by
  have hl := h.1
  rw [List.length_append] at hl
  by_cases hp : y.length < 256
  · have e₁ := strict_prefix h hp 6
    have e₂ := strict_prefix h hp 7
    have e₃ := strict_prefix h hp 8
    omega
  · have h₀ : ys = [] := List.length_eq_zero_iff.mp (by omega)
    rw [h₀, List.append_nil] at h
    have m := full_depth h
    omega

theorem three_runs {n t s B : ℕ} (ht : t ≤ 64) (hn : n ≤ 256)
    (h₁ : 7*n ≤ s+63) (h₂ : 8*n ≤ s+127) (h₃ : 9*n ≤ s+256) :
    4 * (7*min n t + 8*min (n-t) (256-3*t) + 9*min (n-t-(256-3*t)) (2*t)) +
       H (min (n-t-(256-3*t)) (2*t)) B ≤ 4*s + R t B := by
  by_cases f : n ≤ t
  · unfold R H
    omega
  by_cases g : n ≤ 256 - 2*t
  · unfold R H
    omega
  have mh : H (min (n-t-(256-3*t)) (2*t)) B ≤ H (2*t) B :=
    H_mono (min_le_right _ _) le_rfl
  unfold R
  omega

theorem design_bound (t B : ℕ) (ht : t ≤ 64) : W (design t) B ≤ R t B := by
  apply W_le
  intro x xs y ys k a b he hs hk p
  have hx : Compact x := by
    intro d hd
    apply design_compact t d
    rw [← he]
    exact List.mem_append.mpr (.inl hd)
  have hy : Positive y := fun d hd => hs.pos d (List.mem_append.mpr (.inl hd))
  have hu := p.bound hx hy
  have m := H_mono (m := extra x) le_rfl hk
  have l := hs.1
  rw [List.length_append] at l
  have hlen := p.length_eq
  obtain ⟨ha, hb, hc⟩ := comparator_bounds hs
  obtain ⟨hx₁, hx₂⟩ := profile he
  rw [hlen] at hx₁ hx₂
  have z := three_runs (B := B) ht (by omega) ha hb hc
  rw [← hx₁, ← hx₂] at z
  unfold base at hu
  omega

theorem design_exact (t B : ℕ) (ht : t ≤ 64) (hb : 1 ≤ B) :
    W (design t) B = R t B := by
  apply le_antisymm (design_bound t B ht)
  have lo := lower (design_shape t ht) hb
  rwa [design_saving t] at lo

end RoundedTree
