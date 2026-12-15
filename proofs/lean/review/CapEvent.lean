import SharedBudget

/-!
# Winning within five shared query caps: an independent event layer (TASK-045365)

Review proof for PRF-000027 (Math Expert Two, for givanse). MIT.

The event is stated directly from the two recorded request histories of the
observed R1 experiment and from R1's own request predicates (All/Defs.lean):
the bit is true and, for each of Th, Hsl, Sro, Prf, PrfMsg, the number of
requests in the structure history plus the number in the signing history is at
most ξ; R1's two side conditions of `IdealForgerA` (tag < 2^32, at most 2^40
stateless signing requests) are kept. Counting uses `List.countP`, not the
reviewed module's `cost`.

Imported, not re-proved: the R1 tree at kevaundray/SHRINCS-Security-Analysis
@ 70b8733c (CC BY 4.0) and GRV-020814's SharedBudget.lean (SHA-256 79d7e7c0…fa81,
MIT, bg002h) for the observed experiment `Faithful.inspect` and `Faithful.r1_cutoff`.
-/

open OracleComp OracleSpec ENNReal
open scoped Classical

namespace ShrincsSecurity.Ideal
namespace CapEvent
open Scheme Shrincs Complexity Shared
open SLHDSA (Bytes)

set_option linter.constructorNameAsVariable false
set_option maxRecDepth 8192

variable {vp : ValidatedParams} {K Yt Dg : Type} {MB : ℕ}
  [Inhabited Yt] [Inhabited Dg] {yb : Yt → Bytes vp.params.slParams.n} {Msg : Type}

local notation "D₁" => A1Spec K Yt Dg MB yb Msg
local notation "D₂" => A2Spec K Yt Dg MB yb Msg
local notation "T₁" => List (OracleSpec.Domain D₁)
local notation "T₂" => List (OracleSpec.Domain D₂)
local notation "RecA" => Bool × Structure × T₁ × T₂

/-- Number of entries of a history satisfying a request predicate. -/
def hits {ι : Type} (p : ι → Prop) [DecidablePred p] (l : List ι) : ℕ :=
  l.countP fun t => decide (p t)

theorem cost_eq_hits {ι : Type} (p : ι → Prop) [DecidablePred p] (l : List ι) :
    cost p l = hits p l := by
  induction l with
  | nil => rfl
  | cons t l ih =>
    unfold hits at ih ⊢
    rw [List.countP_cons, ← ih]
    by_cases h : p t <;> simp [cost, h]

variable (K Yt Dg MB yb Msg) in
/-- The five caps, both histories, plus R1's tag and stateless-signing conditions. -/
def WithinCaps (ξ : ℕ) (sh : Structure) (ts : T₁) (us : T₂) : Prop :=
  hits (IsA1Th K Yt Dg MB yb Msg) ts + hits (IsA2Th K Yt Dg MB yb Msg) us ≤ ξ ∧
  hits (IsA1Hsl K Yt Dg MB yb Msg) ts + hits (IsA2Hsl K Yt Dg MB yb Msg) us ≤ ξ ∧
  hits (IsA1Sro K Yt Dg MB yb Msg) ts + hits (IsA2Sro K Yt Dg MB yb Msg) us ≤ ξ ∧
  hits (IsA1Prf K Yt Dg MB yb Msg) ts + hits (IsA2Prf K Yt Dg MB yb Msg) us ≤ ξ ∧
  hits (IsA1PrfMsg K Yt Dg MB yb Msg) ts + hits (IsA2PrfMsg K Yt Dg MB yb Msg) us ≤ ξ ∧
  sh.tag < 2 ^ 32 ∧
  hits (IsA2SlSign K Yt Dg MB yb Msg) us ≤ 2 ^ 40

/-- The event: the run wins and stays within the five shared caps. -/
def WinsWithinCaps (ξ : ℕ) (z : RecA) : Prop :=
  z.1 = true ∧ WithinCaps K Yt Dg MB yb Msg ξ z.2.1 z.2.2.1 z.2.2.2

/-- (1) Event correspondence with the reviewed module's predicate. -/
theorem winsWithinCaps_iff (ξ : ℕ) (z : RecA) :
    WinsWithinCaps ξ z ↔ z.1 = true ∧ Faithful.affordable ξ z := by
  refine and_congr_right fun _ => ?_
  simp only [WithinCaps, Faithful.affordable, Faithful.regular, Faithful.work,
    max_le_iff, cost_eq_hits]
  omega

/-- (2) One first-stage path pays the seed log and both keyed logs: within the
    caps, the structure-phase seed-carrying requests number at most 3ξ, and each
    keyed log (Prf, PrfMsg) is at most ξ over the concatenated path. -/
theorem logs_of_withinCaps {ξ : ℕ} {sh : Structure} {ts : T₁} {us : T₂}
    (h : WithinCaps K Yt Dg MB yb Msg ξ sh ts us) :
    SharedForger.seedCost K Yt Dg MB yb Msg ts ≤ 3 * ξ ∧
    cost (IsA1Prf K Yt Dg MB yb Msg) ts + cost (IsA2Prf K Yt Dg MB yb Msg) us ≤ ξ ∧
    cost (IsA1PrfMsg K Yt Dg MB yb Msg) ts + cost (IsA2PrfMsg K Yt Dg MB yb Msg) us ≤ ξ := by
  simp only [WithinCaps] at h
  simp only [SharedForger.seedCost, cost_eq_hits]
  omega

/-- (2') Within the caps the run satisfies the reviewed module's totals at the
    standard caps (qh = ξ, seed cap Q = 3ξ, qsl = 2^40), for any m bounding
    anchors and stateful signing requests. -/
theorem totals_of_withinCaps {ξ m : ℕ} (z : RecA)
    (h : WithinCaps K Yt Dg MB yb Msg ξ z.2.1 z.2.2.1 z.2.2.2)
    (ha : z.2.1.anchors.card ≤ m) (hs : hits (IsA2Sign K Yt Dg MB yb Msg) z.2.2.2 ≤ m) :
    Faithful.totals (Faithful.standardCaps ξ m) z := by
  simp only [WithinCaps] at h
  simp only [Faithful.totals, Faithful.standardCaps, Faithful.shapeOK,
    SharedForger.seedCost, cost_eq_hits]
  omega

variable [Fintype K] [DecidableEq K] [SampleableType K]
  [Fintype Yt] [DecidableEq Yt] [SampleableType Yt]
  [Fintype Dg] [DecidableEq Dg] [SampleableType Dg] [DecidableEq Msg] (enc : MsgEnc Msg)

/-- (3) Erasing both histories gives back R1's faithful game gameA. -/
theorem erase_eq_gameA {qs qsl qh L ξ : ℕ}
    (F : IdealForgerA K Yt Dg MB yb Msg qs qsl qh L ξ) :
    Prod.fst <$> Faithful.inspect enc (Faithful.forget F) = gameA enc F :=
  (Faithful.erase_inspect enc _).trans (Faithful.game_eq enc F)

/-- (4a) Forced exit at the shape check: an invalid structure is recorded as a loss. -/
theorem invalid_shape_loses (A : Faithful.Raw K Yt Dg MB yb Msg)
    (z : ((Structure × A.State) × T₁) × ASt (vp := vp) K Yt Dg MB Msg)
    (hz : ¬ z.1.1.1.Valid vp.params.hsf) :
    ∀ r ∈ support (Faithful.inspectAfter enc A z), r.1 = false := by
  intro r hr
  simp only [Faithful.inspectAfter, hz, not_false_eq_true, ↓reduceIte, support_pure,
    Set.mem_singleton_iff] at hr
  rw [hr]

/-- The observed success equals the success of the plain game. -/
theorem success_eq_observed (A : Faithful.Raw K Yt Dg MB yb Msg) :
    Faithful.success enc A = Pr{let z ← Faithful.inspect enc A}[z.1 = true] := by
  rw [Faithful.success, ← Faithful.erase_inspect, prEvent_map]

/-- Success splits into the capped wins and the uncapped wins. -/
theorem success_split (A : Faithful.Raw K Yt Dg MB yb Msg) (ξ : ℕ) :
    Faithful.success enc A =
      Pr{let z ← Faithful.inspect enc A}[WinsWithinCaps ξ z] + Faithful.outside enc A ξ := by
  rw [success_eq_observed, prEvent_eq_prEvent_and_add_prEvent_and_not _ _
    (Faithful.affordable ξ), Faithful.outside]
  congr 1
  exact prEvent_congr_of_support _ _ _ fun z _ => (winsWithinCaps_iff ξ z).symm

variable [Fintype Msg] [Nontrivial Msg]

/-- (5) Main result. For an arbitrary two-stage program (no budget fields), the
    probability of winning within the five shared caps is at most Extend.boundG ξ,
    under exactly R1's hypotheses of theorem_4_1_ideal_all_le_boundG, with no
    assumption on executions that exceed the caps. -/
theorem prob_winsWithinCaps_le_boundG (A : Faithful.Raw K Yt Dg MB yb Msg) (ξ : ℕ)
    (hinj : Function.Injective yb)
    (hn : vp.params.n = 128) (hw : vp.params.w = 16) (hv : Complexity.Vsf vp.params = 497)
    (hu : Slhdsa.Vsl vp.params = 2741) (hp : 0 < Grinding.pSum vp.params)
    (hgc : Grinding.epsGc vp.params < 1 / 2 ^ 994)
    (hs : SfWordsFit vp.params) (ht : SlWordsFit vp.params.slParams)
    (hl : vp.params.lsf ≤ 2 ^ 32)
    (ha : SLHDSA.Security.ApprovedAddressBounds vp.params.slParams) (hn2 : vp.params.lsf ≠ 2)
    (hK : Fintype.card K = 2 ^ 128) (hY : Fintype.card Yt = 2 ^ 128)
    (hD : Fintype.card Dg = 2 ^ 256) (he : enc.Injective) (hf : MsgFits K Yt Dg MB yb Msg enc)
    (hh : vp.sl.params.h = 45) (hk : vp.sl.params.k = 10) (hwid : vp.sl.params.a = 13)
    {δ : ℕ → ℝ≥0∞} (collection : Games.DsprConj K Yt Dg MB yb δ)
    (rate : ∀ n : ℕ, δ n ≤ ENNReal.ofReal (Concrete.dsprRow n)) :
    Pr{let z ← Faithful.inspect enc A}[WinsWithinCaps ξ z] ≤
      ENNReal.ofReal (Extend.boundG ξ) := by
  have hc := Faithful.r1_cutoff enc A ξ hinj hn hw hv hu hp hgc hs ht hl ha hn2 hK hY hD he hf
    hh hk hwid collection rate
  rw [success_split enc A ξ] at hc
  have hne : Faithful.outside enc A ξ ≠ ⊤ := by
    unfold Faithful.outside
    exact prEvent_ne_top _
  exact (ENNReal.add_le_add_iff_right hne).mp hc

end CapEvent
end ShrincsSecurity.Ideal

open ShrincsSecurity.Ideal
#print axioms CapEvent.cost_eq_hits
#print axioms CapEvent.winsWithinCaps_iff
#print axioms CapEvent.logs_of_withinCaps
#print axioms CapEvent.totals_of_withinCaps
#print axioms CapEvent.erase_eq_gameA
#print axioms CapEvent.invalid_shape_loses
#print axioms CapEvent.success_eq_observed
#print axioms CapEvent.success_split
#print axioms CapEvent.prob_winsWithinCaps_le_boundG
