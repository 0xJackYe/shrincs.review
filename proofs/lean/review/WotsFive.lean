import WotsBounds
open Finset Module
open scoped Classical
namespace Frontier
/-- A shift flips the active bits. Their signed increments are characters,
so cross terms in the squared difference have nonnegative sum. -/
theorem shift_lower (g : Fin 32 → V 4 →ₗ[F] F) (t : V 4) :
    16 * load g t ≤ ∑ x, (load g (x+t) - load g x)^2 := by
  let s := univ.filter fun i => g i t ≠ 0
  have h (x) : load g (x+t) - load g x = ∑ i ∈ s, sg (g i x) := by
    rw [load,load,← sum_sub_distrib,sum_filter]
    exact sum_congr rfl fun i _ => by
      rw [map_add]; exact (show ∀ a b : F, bit (a+b) - bit a =
        if b ≠ 0 then sg a else 0 by decide +kernel) _ _
  have ht : load g t = s.card := by
    unfold load s; rw [← sum_boole]; simp only [bit,ne_eq,ite_not]
  simp only [h,ht,sq,sum_mul,mul_sum]
  rw [sum_comm]
  have eq : 16 * (s.card : ℤ) = ∑ _i ∈ s, (16:ℤ) := by simp [mul_comm]
  rw [eq]
  refine sum_le_sum fun i hi => ?_
  rw [sum_comm]
  simp only [← sg_add,← LinearMap.add_apply,ortho]
  have z : g i + g i = 0 := LinearMap.ext fun x => twice _
  apply le_trans _ (single_le_sum (f := fun j => if g j + g i = 0 then (2:ℤ)^4 else 0)
    (fun j _ => by split <;> decide) hi)
  simp [z]

set_option maxHeartbeats 2000000
theorem impossible (p q : V 4 →ₗ[F] F) (c : V 4 → ℤ)
    (par : ∀ x, c x % 2 = (q x).val) (h0 : c 0 = 0)
    (low : ∀ x, x ≠ 0 → (4 ≤ c x ∧ c x ≤ 5) ∨ ((p x).val = 1 ∧ 3 ≤ c x ∧ c x ≤ 6))
    (lower : ∀ t, 16 * c t ≤ ∑ x, (c (x+t)-c x)^2) : False := by
  have ker (t) (ht : t ≠ 0) (hp : p t = 0) (hq : q t = 0) : c t = 4 := by
    have a := low t ht
    have b := par t
    rw [hq,ZMod.val_zero] at b
    rw [hp,ZMod.val_zero] at a
    omega
  have tot : (∑ x, bit (p x)) = 0 ∨ (∑ x, bit (p x)) = 8 := by
    have e : 2 * (∑ x, bit (p x)) = ∑ x, (1 - sg (p x)) := by
      rw [mul_sum]; exact sum_congr rfl fun x _ => by unfold bit sg; split <;> decide
    rw [sum_sub_distrib,ortho,sum_const,card_univ,cardV] at e
    split at e <;> norm_num at e <;> omega
  have rigid (t) (ht : t ≠ 0) (hp : p t = 0) (hq : q t = 0) :
      (∑ x, bit (p x)) = 8 ∧ ∀ x, p x ≠ 0 → |c (x+t) - c x| = 2 := by
    have h := lower t
    rw [ker t ht hp hq] at h
    let b (x : V 4) : ℤ := (if x = 0 then 16 else 0) + (if x = t then 16 else 0) + 4*bit (p x)
    have bd (x) : (c (x+t)-c x)^2 ≤ b x := by
      by_cases hx : x = 0
      · subst x; simp [b,h0,ker t ht hp hq,ht.symm,bit]
      by_cases he : x = t
      · subst x; simp [b,h0,ker t ht hp hq,ht,double,hp,bit]
      have hn : x+t ≠ 0 := fun e => he (add_right_cancel (e.trans (double t).symm))
      have a := low x hx
      have d := low (x+t) hn
      rw [map_add,hp,add_zero] at d
      have eq : c (x+t)%2 = c x%2 := by
        rw [par,par,map_add,hq,add_zero]
      simp only [b,ite_eq_right hx,ite_eq_right he,zero_add]
      by_cases hz : p x = 0
      · rw [hz,ZMod.val_zero] at a d
        have eq' : c (x+t) = c x := by omega
        simp [eq',bit,hz]
      · have h1 : -2 ≤ c (x+t)-c x := by omega
        have h2 : c (x+t)-c x ≤ 2 := by omega
        simp only [bit,ite_eq_right hz]; nlinarith
    have ub : (∑ x, b x) = 32 + 4 * ∑ x, bit (p x) := by
      simp [b,sum_add_distrib,← mul_sum]
    have he := sum_le_sum (s:=univ) (fun x _ => bd x)
    refine ⟨by omega, fun x hx => ?_⟩
    have e := (sum_eq_sum_iff_of_le (s:=univ) (fun y _ => bd y)).mp (by omega) x (mem_univ _)
    have hn : x ≠ 0 := fun a => hx (by rw [a,map_zero])
    have hn' : x ≠ t := fun a => hx (by rw [a,hp])
    simp [b,hn,hn',bit,hx] at e
    nlinarith [sq_abs (c (x+t)-c x),abs_nonneg (c (x+t)-c x)]
  obtain ⟨U,hu,hk⟩ := restrictKer (r:=2) (p.prod q) (by rw [finrank_prod,finrank_self])
  have h (x : V 2) (hx : x ≠ 0) :=
    rigid (U x) (fun e => hx (hu (e.trans (map_zero _).symm)))
      (congrArg Prod.fst (hk x)) (congrArg Prod.snd (hk x))
  let a : V 2 := unitV 0
  let b : V 2 := unitV 1
  have ha := h a (by decide +kernel)
  have hb := h b (by decide +kernel)
  have hab := h (a+b) (by decide +kernel)
  obtain ⟨x,hx⟩ : ∃ x, p x ≠ 0 := by
    by_contra! hz
    have ht := ha.1
    simp [bit,hz] at ht
  have h1 := ha.2 x hx
  have h2 := hb.2 x hx
  have h3 := hab.2 (x+U a) (by rw [map_add,show p (U a) = 0 from congrArg Prod.fst (hk a),add_zero]; exact hx)
  rw [map_add U,← add_assoc,add_assoc x,double,add_zero] at h3
  rw [abs_eq (by decide)] at h1 h2 h3
  omega

theorem five (L : Labels 5) : ∃ x, E ≤ |spec L x| := by
  by_contra! hh
  obtain ⟨H,_,hg⟩ := evenSpace (k:=4) L
  let p := (form L 3).comp H
  let q := (form L 2).comp H
  let c (x) : ℤ := col L (H x) 2
  have par (x) : col L (H x) 2 % 2 = (q x).val := by simp only [q,LinearMap.comp_apply,parity]
  have h0 : c 0 = 0 := by simp [c,col,wt]
  have low (x) (hx : x ≠ 0) :
      (4 ≤ c x ∧ c x ≤ 5) ∨ ((p x).val = 1 ∧ 3 ≤ c x ∧ c x ≤ 6) := by
    have a := ((hg x hx).resolve_left (not_le.mpr (hh _))).1
    rw [parity] at a
    unfold c p; simp only [LinearMap.comp_apply]; omega
  apply impossible p q c _ h0 low
  · intro t
    have h := shift_lower (fun j => (dot (L (2,j))).comp H) t
    have ec (x) : load (fun j => (dot (L (2,j))).comp H) x = c x := (load_col L H 2 x).symm
    simp only [ec] at h
    exact h
  · intro x
    have e := par x
    unfold c; omega
end Frontier
