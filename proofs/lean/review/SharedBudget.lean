import ShrincsSecurity.Ideal.Extend.TheoremAll
import ShrincsSecurity.Ideal.Extend.All.Compare
import VCVio.OracleComp.QueryTracking.QueryBound.Basic
import VCVio.OracleComp.Support

/-!
# Adaptive shared budgets in the two-stage classical experiment

Original review proof by bg002h. MIT. Reporting alias Astra 6.3 daybreak blue.
The R1 experiments and imported results are by kevaundray and contributors
at 70b8733c0252f4f1df34dd5baac0a09eeeb37034 (CC BY 4.0).
Start with Faithful.r1_winners and Faithful.r1_cutoff. Their hypotheses
retain R1's collection-game estimate. Faithful.decomposition does not
require that estimate. All log obligations use the same prefix.
-/

/-! ## Request paths and remaining allowances -/
section RunningPathsSection

/-!
A path retains the actual requests. Its existence certifies the replies that led to
a particular output. No probabilities or simulator states enter this definition.
-/
open OracleComp OracleSpec
namespace ShrincsSecurity.Ideal.Shared

variable {ι κ α β ρ : Type} {s : OracleSpec.{0,0} ι} {s' : OracleSpec.{0,0} κ}

inductive Ends : OracleComp s α → α → List ι → Prop where
  | stop (x : α) : Ends (pure x : OracleComp s α) x []
  | step (t : ι) (f : s t → OracleComp s α) (a : s t) {x ts} :
      Ends (f a) x ts → Ends (liftM (s.query t) >>= f) x (t :: ts)

theorem Ends.mem {c : OracleComp s α} {x ts} (e : Ends c x ts) : x ∈ support c := by
  induction e with
  | stop => simp
  | step t f a _ ih => exact (mem_support_bind_iff _ _ _).2 ⟨a, mem_support_query t a, ih⟩

theorem support_iff_path (c : OracleComp s α) (x : α) :
    x ∈ support c ↔ ∃ ts, Ends c x ts := by
  refine ⟨?_, fun ⟨_, e⟩ => e.mem⟩
  induction c using OracleComp.inductionOn with
  | pure y =>
    intro h
    simp only [support_pure, Set.mem_singleton_iff] at h
    exact h.symm ▸ ⟨[], .stop y⟩
  | query_bind t f ih =>
    intro h
    obtain ⟨a, _, ha⟩ := (mem_support_bind_iff _ _ _).1 h
    obtain ⟨ts, ht⟩ := ih a ha
    exact ⟨_, .step t f a ht⟩

def cost (p : ι → Prop) [DecidablePred p] : List ι → ℕ
  | [] => 0
  | t :: ts => if p t then cost p ts + 1 else cost p ts

theorem Ends.le {c : OracleComp s α} {x ts} (e : Ends c x ts)
    {p : ι → Prop} [DecidablePred p] {b : ℕ} (h : c.IsQueryBoundP p b) :
    cost p ts ≤ b := by
  induction e generalizing b with
  | stop => exact Nat.zero_le _
  | step t f a _ ih =>
    rw [isQueryBoundP_query_bind_iff] at h
    have ht := ih (h.2 a)
    rw [cost]
    by_cases hp : p t
    · have := h.1.resolve_left (not_not.mpr hp)
      simp only [hp, ↓reduceIte] at ht ⊢
      omega
    · simp only [hp, ↓reduceIte] at ht ⊢
      exact ht

/-- For unused arguments allow a dummy empty path. At reachable arguments
    every possible path counts, including paths with the same return value. -/
def Admissible (c : OracleComp s α) (x : α) (ts : List ι) : Prop :=
  Ends c x ts ∨ (x ∉ support c ∧ ts = [])

theorem admissible_exists (c : OracleComp s α) (x : α) : ∃ ts, Admissible c x ts := by
  by_cases h : x ∈ support c
  · obtain ⟨ts, e⟩ := (support_iff_path c x).mp h
    exact ⟨ts, .inl e⟩
  · exact ⟨[], .inr ⟨h, rfl⟩⟩

/-- Every public key and every possible suffix reply path are covered. -/
structure Limit (c : OracleComp s α) (f : α → ρ → OracleComp s' β)
    (p : ι → Prop) [DecidablePred p] (q : κ → Prop) [DecidablePred q] (b : ℕ) : Prop where
  first : c.IsQueryBoundP p b
  remaining : ∀ x ts, Admissible c x ts → ∀ k, (f x k).IsQueryBoundP q (b - cost p ts)

variable {c : OracleComp s α} {f : α → ρ → OracleComp s' β}
  {p : ι → Prop} [DecidablePred p] {q : κ → Prop} [DecidablePred q] {b : ℕ}

theorem Limit.full (h : Limit c f p q b) (x : α) (k : ρ) : (f x k).IsQueryBoundP q b := by
  obtain ⟨ts, e⟩ := admissible_exists c x
  exact (h.remaining x ts e k).mono (Nat.sub_le _ _)

theorem Limit.sum (h : Limit c f p q b) {x ts k y us} (e : Ends c x ts)
    (d : Ends (f x k) y us) : cost p ts + cost q us ≤ b := by
  have := e.le h.first
  have := d.le (h.remaining x ts (.inl e) k)
  omega

/-- Fixed per-phase splits are instances of the new condition. -/
theorem Limit.ofSplit {a : ℕ} (ha : a ≤ b) (hc : c.IsQueryBoundP p a)
    (hf : ∀ x k, (f x k).IsQueryBoundP q (b - a)) : Limit c f p q b := by
  refine ⟨hc.mono ha, fun x ts e k => (hf x k).mono ?_⟩
  apply Nat.sub_le_sub_left
  rcases e with e | ⟨_, rfl⟩
  · exact e.le hc
  · exact Nat.zero_le _

/-- With nonempty reply types, bounding complete paths suffices even for prefix caps. -/
theorem bound_of_paths [∀ t, Nonempty (s t)] (r : OracleComp s α)
    (h : ∀ x ts, Ends r x ts → cost p ts ≤ b) : r.IsQueryBoundP p b := by
  induction r using OracleComp.inductionOn generalizing b with
  | pure x => exact isQueryBoundP_pure _ _ _
  | query_bind t g ih =>
    rw [isQueryBoundP_query_bind_iff]
    constructor
    · by_cases ht : p t
      · right
        obtain ⟨a⟩ := (inferInstance : Nonempty (s t))
        obtain ⟨x, hx⟩ := OracleComp.support_nonempty (g a)
        obtain ⟨ts, e⟩ := (support_iff_path _ _).mp hx
        have hh := h _ _ (.step t g a e)
        simp only [cost, ht, ↓reduceIte] at hh
        omega
      · exact .inl ht
    · intro a
      refine ih a ?_
      intro x ts e
      have hh := h _ _ (.step t g a e)
      by_cases ht : p t <;> simp only [cost, ht, ↓reduceIte] at hh ⊢ <;> omega

/-- Exact pathwise criterion. The final clause completes the program on dead inputs. -/
theorem limit_iff [∀ t, Nonempty (s t)] [∀ t, Nonempty (s' t)] :
    Limit c f p q b ↔
      (∀ x ts, Ends c x ts → ∀ k y us, Ends (f x k) y us → cost p ts + cost q us ≤ b) ∧
      (∀ x, x ∉ support c → ∀ k, (f x k).IsQueryBoundP q b) ∧
      (∀ x ts, Ends c x ts → cost p ts ≤ b) := by
  constructor
  · intro h
    exact ⟨fun _ _ e _ _ _ d => h.sum e d, fun x _ => h.full x,
      fun _ _ e => e.le h.first⟩
  · rintro ⟨h, hd, hp⟩
    refine ⟨bound_of_paths c hp, ?_⟩
    intro x ts e k
    rcases e with e | ⟨dead, rfl⟩
    · apply bound_of_paths
      intro y us d
      have := h x ts e k y us d
      omega
    · simpa only [cost, Nat.sub_zero] using hd x dead k

end ShrincsSecurity.Ideal.Shared

end RunningPathsSection

/-! ## Five joint budgets and the fixed-split embedding -/
section SharedForgerSection

/-!
The shared class has no stage-one allocation parameters. We use an existing
IdealForgerA as a container for the same programs with loose typing bounds.
All probability statements below use the original experiments on those programs.
-/
open OracleComp OracleSpec ENNReal
open scoped Classical
namespace ShrincsSecurity.Ideal
open Scheme Shrincs Complexity Shared
open SLHDSA (Bytes)

variable {vp : ValidatedParams} {K Yt Dg : Type} {MB : ℕ}
  [Inhabited Yt] [Inhabited Dg] {yb : Yt → Bytes vp.params.slParams.n}
  {Msg : Type} {qs qsl qh L ξ : ℕ}

local notation "I" => idealPr vp.params K Yt Dg MB yb

variable (K Yt Dg MB yb Msg) in
structure SharedForger (qs qsl qh L ξ : ℕ) where
  State : Type
  chooseShape : OracleComp (A1Spec K Yt Dg MB yb Msg) (Structure × State)
  forge : State → Structure → K × Yt × Yt →
    OracleComp (A2Spec K Yt Dg MB yb Msg) (Msg × Shrincs.Sig I)
  th : Limit chooseShape (fun x => forge x.2 x.1)
    (IsA1Th K Yt Dg MB yb Msg) (IsA2Th K Yt Dg MB yb Msg) ξ
  hsl : Limit chooseShape (fun x => forge x.2 x.1)
    (IsA1Hsl K Yt Dg MB yb Msg) (IsA2Hsl K Yt Dg MB yb Msg) ξ
  sro : Limit chooseShape (fun x => forge x.2 x.1)
    (IsA1Sro K Yt Dg MB yb Msg) (IsA2Sro K Yt Dg MB yb Msg) qh
  prf : Limit chooseShape (fun x => forge x.2 x.1)
    (IsA1Prf K Yt Dg MB yb Msg) (IsA2Prf K Yt Dg MB yb Msg) ξ
  prfMsg : Limit chooseShape (fun x => forge x.2 x.1)
    (IsA1PrfMsg K Yt Dg MB yb Msg) (IsA2PrfMsg K Yt Dg MB yb Msg) ξ
  sign : ∀ st S pk, (forge st S pk).IsQueryBoundP (IsA2Sign K Yt Dg MB yb Msg) qs
  sl : ∀ st S pk, (forge st S pk).IsQueryBoundP (IsA2SlSign K Yt Dg MB yb Msg) qsl
  anchors : ∀ z ∈ support chooseShape, z.1.TreeValid vp.params.hsf → z.1.anchors.card ≤ L
  tag : ∀ z ∈ support chooseShape, z.1.tag < 2 ^ 32

namespace SharedForger

/-- An old fixed split gives a shared budget without changing either program. -/
def ofFixed (F : IdealForgerA K Yt Dg MB yb Msg qs qsl qh L ξ) :
    SharedForger K Yt Dg MB yb Msg qs qsl qh L ξ where
  State := F.State
  chooseShape := F.chooseShape
  forge := F.forge
  th := .ofSplit F.th₁_le F.th₁Bound (fun x => F.thBound x.2 x.1)
  hsl := .ofSplit F.hsl₁_le F.hsl₁Bound (fun x => F.hslBound x.2 x.1)
  sro := .ofSplit F.sro₁_le F.sro₁Bound (fun x => F.sroBound x.2 x.1)
  prf := .ofSplit F.prf₁_le F.prf₁Bound (fun x => F.prfBound x.2 x.1)
  prfMsg := .ofSplit F.prfMsg₁_le F.prfMsg₁Bound (fun x => F.prfMsgBound x.2 x.1)
  sign := F.signBound
  sl := F.slSignBound
  anchors := F.anchors_le
  tag := F.tag_lt

variable (A : SharedForger K Yt Dg MB yb Msg qs qsl qh L ξ)

/-- Both programs fit their full individual caps. The sums here are only
    indices for the pinned representation, never the final security parameters. -/
def pack : IdealForgerA K Yt Dg MB yb Msg qs qsl (qh + qh) L (ξ + ξ) where
  State := A.State
  chooseShape := A.chooseShape
  forge := A.forge
  th₁ := ξ
  hsl₁ := ξ
  sro₁ := qh
  prf₁ := ξ
  prfMsg₁ := ξ
  th₁Bound := A.th.first
  hsl₁Bound := A.hsl.first
  sro₁Bound := A.sro.first
  prf₁Bound := A.prf.first
  prfMsg₁Bound := A.prfMsg.first
  th₁_le := Nat.le_add_right _ _
  hsl₁_le := Nat.le_add_right _ _
  sro₁_le := Nat.le_add_right _ _
  prf₁_le := Nat.le_add_right _ _
  prfMsg₁_le := Nat.le_add_right _ _
  signBound := A.sign
  slSignBound := A.sl
  thBound st S pk := by simpa using A.th.full (S, st) pk
  hslBound st S pk := by simpa using A.hsl.full (S, st) pk
  sroBound st S pk := by simpa using A.sro.full (S, st) pk
  prfBound st S pk := by simpa using A.prf.full (S, st) pk
  prfMsgBound st S pk := by simpa using A.prfMsg.full (S, st) pk
  anchors_le := A.anchors
  tag_lt := A.tag

def relaxSl {q : ℕ} (h : qsl ≤ q) : SharedForger K Yt Dg MB yb Msg qs q qh L ξ :=
  { A with sl := fun st S pk => (A.sl st S pk).mono h }

variable (K Yt Dg MB yb Msg) in
def seedCost (ts : List (A1Spec K Yt Dg MB yb Msg).Domain) : ℕ :=
  cost (IsA1Th K Yt Dg MB yb Msg) ts + cost (IsA1Hsl K Yt Dg MB yb Msg) ts +
  cost (IsA1Sro K Yt Dg MB yb Msg) ts

/-- An optional tighter certificate must be structural, not just true on
    paths of a single choice of oracle implementation. -/
def SeedCap (Q : ℕ) : Prop :=
  ∀ x ts, Ends A.chooseShape x ts → seedCost K Yt Dg MB yb Msg ts ≤ Q

theorem seedCap : A.SeedCap (2 * ξ + qh) := by
  intro x ts e
  unfold seedCost
  have := e.le A.th.first
  have := e.le A.hsl.first
  have := e.le A.sro.first
  omega

theorem ofFixed_seedCap (F : IdealForgerA K Yt Dg MB yb Msg qs qsl qh L ξ) :
    (ofFixed F).SeedCap F.q₁ := by
  intro x ts e
  change Ends F.chooseShape x ts at e
  exact Nat.add_le_add (Nat.add_le_add (e.le F.th₁Bound) (e.le F.hsl₁Bound)) (e.le F.sro₁Bound)

variable [Fintype K] [DecidableEq K] [SampleableType K]
  [Fintype Yt] [DecidableEq Yt] [SampleableType Yt]
  [Fintype Dg] [DecidableEq Dg] [SampleableType Dg]
  [DecidableEq Msg] (enc : MsgEnc Msg)

theorem ofFixed_game (F : IdealForgerA K Yt Dg MB yb Msg qs qsl qh L ξ) :
    gameA enc (ofFixed F).pack = gameA enc F := rfl

theorem relaxSl_game {q : ℕ} (h : qsl ≤ q) :
    trueSuccA enc (A.relaxSl h).pack = trueSuccA enc A.pack := rfl

end SharedForger
end ShrincsSecurity.Ideal

end SharedForgerSection

/-! ## Stopping before a disallowed query -/
section GuardCoreSection

open OracleComp OracleSpec ENNReal
open scoped Classical
namespace ShrincsSecurity.Ideal.Shared
variable {ι α β γ δ σ : Type} {s : OracleSpec.{0,0} ι}

/-- A structural fold gives an inversion rule without identifying continuations
    by their output. -/
def route (c : OracleComp s α) : α → List ι → Prop :=
  OracleComp.construct (C := fun _ => α → List ι → Prop)
    (fun x y ts => x = y ∧ ts = [])
    (fun t _ ih y ts => ∃ (a : s t), ∃ us, ts = t :: us ∧ ih a y us) c

theorem Ends.route_of {c : OracleComp s α} {x ts} (e : Ends c x ts) : route c x ts := by
  induction e with
  | stop => exact ⟨rfl,rfl⟩
  | step _ _ a _ ih => exact ⟨a,_,rfl,ih⟩

/-- Guard the next query before dispatch. A fallback sees only issued requests.
    The internal list stores the most recent request first. -/
noncomputable def cut (ok : List ι → Prop) (finish : α → List ι → β) (halt : List ι → β)
    (c : OracleComp s α) : List ι → OracleComp s β :=
  OracleComp.construct (C := fun _ => List ι → OracleComp s β)
    (fun x ts => pure (finish x ts))
    (fun t _ ih ts => if ok (t :: ts) then
      liftM (s.query t) >>= fun a => ih a (t :: ts) else pure (halt ts)) c

variable (ok : List ι → Prop) (finish : α → List ι → β) (halt : List ι → β)

theorem cut_pure (x : α) (ts : List ι) :
    cut (s := s) ok finish halt (pure x) ts = pure (finish x ts) := rfl

theorem cut_step (t : ι) (f : s t → OracleComp s α) (ts : List ι) :
    cut ok finish halt (liftM (s.query t) >>= f) ts =
      if ok (t :: ts) then liftM (s.query t) >>= fun a => cut ok finish halt (f a) (t :: ts)
      else pure (halt ts) := rfl

/-- Structural invariant. Each returned state contains exactly the issued path,
    and the local budget holds for that path, even on a halted branch. -/
theorem cut_route (c : OracleComp s α) (acc : List ι) (ha : ok acc) (y : β) (ts : List ι)
    (h : route (cut ok finish halt c acc) y ts) :
    ok (ts.reverse ++ acc) ∧
      ((∃ x, y = finish x (ts.reverse ++ acc)) ∨ y = halt (ts.reverse ++ acc)) := by
  induction c using OracleComp.inductionOn generalizing acc ts with
  | pure x =>
    rw [cut_pure] at h
    change finish x acc = y ∧ ts = [] at h
    obtain ⟨rfl, rfl⟩ := h
    exact ⟨ha, .inl ⟨x, rfl⟩⟩
  | query_bind t f ih =>
    rw [cut_step] at h
    split at h
    next ht =>
      change ∃ (a : s t), ∃ us, ts = t :: us ∧
        route (cut ok finish halt (f a) (t :: acc)) y us at h
      obtain ⟨a,us,rfl,h'⟩ := h
      simpa only [List.reverse_cons, List.append_assoc, List.cons_append, List.nil_append]
        using ih a (t :: acc) ht us h'
    next =>
      change halt acc = y ∧ ts = [] at h
      obtain ⟨rfl, rfl⟩ := h
      exact ⟨ha, .inr rfl⟩

theorem cost_reverse (p : ι → Prop) [DecidablePred p] (ts : List ι) :
    cost p ts.reverse = cost p ts := by
  have add : ∀ (u v : List ι), cost p (u ++ v) = cost p u + cost p v := by
    intro u v
    induction u with
    | nil => simp [cost]
    | cons t u ih => by_cases ht : p t <;> simp [cost, ht, ih]; omega
  induction ts with
  | nil => rfl
  | cons t ts ih => by_cases ht : p t <;> simp [cost, ht, add, ih]

theorem cut_bound [∀ t, Nonempty (s t)] (c : OracleComp s α)
    (h0 : ok []) (p : ι → Prop) [DecidablePred p] (b : ℕ)
    (lim : ∀ ts, ok ts → cost p ts ≤ b) :
    (cut ok finish halt c []).IsQueryBoundP p b := by
  refine bound_of_paths _ fun x ts e => ?_
  have l := (cut_route ok finish halt c [] h0 x ts e.route_of).1
  simpa only [List.append_nil, cost_reverse] using lim _ l
end ShrincsSecurity.Ideal.Shared

end GuardCoreSection

/-! ## Erasure and event preservation -/
section GuardLawSection

open OracleComp OracleSpec ENNReal
open scoped Classical
namespace ShrincsSecurity.Ideal.Shared
variable {ι α β γ δ σ : Type} {s : OracleSpec.{0,0} ι}

/-- The observer records every direct request, including repeats and coins.
    It does not block or change any request. -/
def record (c : OracleComp s α) : List ι → OracleComp s (α × List ι) :=
  OracleComp.construct (C := fun _ => List ι → OracleComp s (α × List ι))
    (fun x ts => pure (x,ts))
    (fun t _ ih ts => liftM (s.query t) >>= fun a => ih a (t :: ts)) c

theorem record_pure (x : α) (ts : List ι) :
    record (s := s) (pure x) ts = pure (x,ts) := rfl

theorem record_step (t : ι) (f : s t → OracleComp s α) (ts : List ι) :
    record (liftM (s.query t) >>= f) ts =
      liftM (s.query t) >>= fun a => record (f a) (t :: ts) := rfl

variable (impl : QueryImpl s (StateT σ ProbComp))

/-- Exact erasure in the same oracle state, including the continuation. -/
theorem erase_record (c : OracleComp s α) (ts : List ι) (st : σ)
    (next : α × σ → ProbComp β) :
    ((simulateQ impl (record c ts)).run st >>= fun z => next (z.1.1,z.2)) =
    ((simulateQ impl c).run st >>= next) := by
  induction c using OracleComp.inductionOn generalizing ts st with
  | pure x => simp only [record_pure, simulateQ_pure, StateT.run_pure, pure_bind]
  | query_bind t f ih =>
    simp only [record_step, simulateQ_bind, simulateQ_spec_query, StateT.run_bind, bind_assoc]
    exact congrArg (fun k => (impl t).run st >>= k) (funext fun z => ih z.1 (t::ts) z.2)

theorem mix_eq (mx : ProbComp α) (f : α → ProbComp β) (g : α → ProbComp γ)
    (p : β → Prop) (q : γ → Prop)
    (h : ∀ a, Pr{let x ← f a}[p x] = Pr{let y ← g a}[q y]) :
    Pr{let x ← mx >>= f}[p x] = Pr{let y ← mx >>= g}[q y] :=
  le_antisymm (prEvent_bind_mono_of_forall_le mx f g p q fun a => (h a).le)
    (prEvent_bind_mono_of_forall_le mx g f q p fun a => (h a).ge)

theorem mix_zero (mx : ProbComp α) (f : α → ProbComp β) (p : β → Prop)
    (h : ∀ a, Pr{let x ← f a}[p x] = 0) :
    Pr{let x ← mx >>= f}[p x] = 0 :=
  le_antisymm (prEvent_bind_le_of_forall_le mx f p fun a => (h a).le) bot_le

variable (ok : List ι → Prop) (down : ∀ t ts, ok (t :: ts) → ok ts)
    (f : (α × List ι) × σ → ProbComp γ) (P : γ → Prop)
    (blocked : ∀ x ts st, ¬ok ts → Pr{let r ← f ((x,ts),st)}[P r] = 0)

include down blocked in
theorem exceeded (c : OracleComp s α) (ts : List ι) (st : σ) (bad : ¬ok ts) :
    Pr{let r ← (simulateQ impl (record c ts)).run st >>= f}[P r] = 0 := by
  induction c using OracleComp.inductionOn generalizing ts st with
  | pure x =>
    rw [record_pure, simulateQ_pure, StateT.run_pure, pure_bind]
    exact blocked x ts st bad
  | query_bind t k ih =>
    rw [record_step, simulateQ_bind, simulateQ_spec_query, StateT.run_bind, bind_assoc]
    exact mix_zero _ _ P fun z => ih z.1 (t :: ts) z.2 (fun h => bad (down _ _ h))

include down blocked in
/-- Exact agreement for any accepted event counted only on allowable paths.
    The halted continuation must have zero probability of that event. -/
theorem cut_exact (finish : α → List ι → β) (halt : List ι → β)
    (g : β × σ → ProbComp δ) (Q : δ → Prop)
    (abort : ∀ ts st, Pr{let r ← g (halt ts,st)}[Q r] = 0)
    (agree : ∀ x ts st, ok ts →
      Pr{let r ← f ((x,ts),st)}[P r] = Pr{let r ← g (finish x ts,st)}[Q r])
    (c : OracleComp s α) (ts : List ι) (st : σ) (ha : ok ts) :
    Pr{let r ← (simulateQ impl (record c ts)).run st >>= f}[P r] =
    Pr{let r ← (simulateQ impl (cut ok finish halt c ts)).run st >>= g}[Q r] := by
  induction c using OracleComp.inductionOn generalizing ts st with
  | pure x =>
    simp only [record_pure, cut_pure, simulateQ_pure, StateT.run_pure, pure_bind]
    exact agree x ts st ha
  | query_bind t k ih =>
    rw [record_step, cut_step, simulateQ_bind, simulateQ_spec_query, StateT.run_bind, bind_assoc]
    split
    next h =>
      rw [simulateQ_bind, simulateQ_spec_query, StateT.run_bind, bind_assoc]
      exact mix_eq _ _ _ P Q fun z => ih z.1 (t :: ts) z.2 h
    next h =>
      rw [simulateQ_pure, StateT.run_pure, pure_bind, abort]
      exact mix_zero _ _ P fun z =>
        exceeded impl ok down f P blocked (k z.1) (t :: ts) z.2 h

end ShrincsSecurity.Ideal.Shared

end GuardLawSection

/-! ## Constructing a bounded program -/
section GuardBudgetSection

open OracleComp OracleSpec ENNReal
open scoped Classical
namespace ShrincsSecurity.Ideal
open Scheme Shrincs Complexity Shared
open SLHDSA (Bytes)
set_option linter.constructorNameAsVariable false
set_option maxRecDepth 8192
set_option maxHeartbeats 1200000

variable {vp : ValidatedParams} {K Yt Dg : Type} {MB : ℕ}
  [Inhabited Yt] [Inhabited Dg] {yb : Yt → Bytes vp.params.slParams.n} {Msg : Type}

local notation "I" => idealPr vp.params K Yt Dg MB yb
local notation "D₁" => A1Spec K Yt Dg MB yb Msg
local notation "D₂" => A2Spec K Yt Dg MB yb Msg
local notation "OutA" => Msg × Shrincs.Sig I
local notation "T₁" => List (OracleSpec.Domain D₁)
local notation "T₂" => List (OracleSpec.Domain D₂)

namespace Faithful

variable (K Yt Dg MB yb Msg) in
/-- An unbounded two-stage classical program. No cap even on signing or
    the shape. All constraints will be read from the actual experiment. -/
structure Raw where
  State : Type
  first : OracleComp D₁ (Structure × State)
  second : State → Structure → K × Yt × Yt → OracleComp D₂ (OutA)

structure Caps where
  qs : ℕ
  qsl : ℕ
  qh : ℕ
  L : ℕ
  ξ : ℕ
  Q : ℕ

def shapeOK (b : Caps) (sh : Structure) : Prop :=
  sh.anchors.card ≤ b.L ∧ sh.tag < 2 ^ 32

def prefixOK (b : Caps) (ts : T₁) : Prop :=
  cost (IsA1Th K Yt Dg MB yb Msg) ts ≤ b.ξ ∧
  cost (IsA1Hsl K Yt Dg MB yb Msg) ts ≤ b.ξ ∧
  cost (IsA1Sro K Yt Dg MB yb Msg) ts ≤ b.qh ∧
  cost (IsA1Prf K Yt Dg MB yb Msg) ts ≤ b.ξ ∧
  cost (IsA1PrfMsg K Yt Dg MB yb Msg) ts ≤ b.ξ ∧
  SharedForger.seedCost K Yt Dg MB yb Msg ts ≤ b.Q

def suffixOK (b : Caps) (ts : T₁) (us : T₂) : Prop :=
  cost (IsA2Th K Yt Dg MB yb Msg) us ≤ b.ξ - cost (IsA1Th K Yt Dg MB yb Msg) ts ∧
  cost (IsA2Hsl K Yt Dg MB yb Msg) us ≤ b.ξ - cost (IsA1Hsl K Yt Dg MB yb Msg) ts ∧
  cost (IsA2Sro K Yt Dg MB yb Msg) us ≤ b.qh - cost (IsA1Sro K Yt Dg MB yb Msg) ts ∧
  cost (IsA2Prf K Yt Dg MB yb Msg) us ≤ b.ξ - cost (IsA1Prf K Yt Dg MB yb Msg) ts ∧
  cost (IsA2PrfMsg K Yt Dg MB yb Msg) us ≤ b.ξ - cost (IsA1PrfMsg K Yt Dg MB yb Msg) ts ∧
  cost (IsA2Sign K Yt Dg MB yb Msg) us ≤ b.qs ∧
  cost (IsA2SlSign K Yt Dg MB yb Msg) us ≤ b.qsl

theorem cheaper {ι : Type} (p : ι → Prop) [DecidablePred p] (t : ι) (ts : List ι) :
    cost p ts ≤ cost p (t :: ts) := by rw [cost]; split <;> omega

variable (b : Caps)

theorem prefix_nil : prefixOK (K := K) (Yt := Yt) (Dg := Dg) (MB := MB) (yb := yb)
    (Msg := Msg) b [] := by simp [prefixOK, SharedForger.seedCost, cost]

theorem suffix_nil (ts : T₁) : suffixOK b ts [] := by simp [suffixOK, cost]

theorem prefix_down (t : (D₁).Domain) (ts : T₁) (a : prefixOK b (t::ts)) :
    prefixOK b ts := by
  obtain ⟨h,i,j,k,l,r⟩ := a
  exact ⟨(cheaper _ _ _).trans h, (cheaper _ _ _).trans i,
    (cheaper _ _ _).trans j, (cheaper _ _ _).trans k, (cheaper _ _ _).trans l,
    (Nat.add_le_add (Nat.add_le_add (cheaper _ _ _) (cheaper _ _ _))
      (cheaper _ _ _)).trans r⟩

theorem suffix_down (ts : T₁) (t : (D₂).Domain) (us : T₂) (a : suffixOK b ts (t::us)) :
    suffixOK b ts us := by
  obtain ⟨h,i,j,k,l,m,n⟩ := a
  exact ⟨(cheaper _ _ _).trans h, (cheaper _ _ _).trans i,
    (cheaper _ _ _).trans j, (cheaper _ _ _).trans k, (cheaper _ _ _).trans l,
    (cheaper _ _ _).trans m, (cheaper _ _ _).trans n⟩

def emptyShape : Structure := ⟨∅, ∅, fun _ => none, 0⟩

theorem empty_invalid (h : ℕ) : ¬emptyShape.Valid h := by
  intro bad
  simpa [emptyShape] using bad.root_mem

noncomputable def select (sh : Structure) : Structure :=
  if shapeOK b sh then sh else emptyShape

theorem select_ok (sh : Structure) : shapeOK b (select b sh) := by
  unfold select
  split
  · assumption
  · simp [shapeOK,emptyShape]

variable (A : Raw K Yt Dg MB yb Msg)

noncomputable def saved : A.State :=
  (Classical.choose (OracleComp.support_nonempty A.first)).2

noncomputable def stage : OracleComp D₁ (Structure × A.State × T₁) :=
  cut (prefixOK b) (fun x ts => (select b x.1,x.2,ts))
    (fun ts => (emptyShape,saved A,ts)) A.first []

theorem first_spec {z : Structure × A.State × T₁} {ts : T₁} (e : Ends (stage b A) z ts) :
    prefixOK b ts.reverse ∧ shapeOK b z.1 ∧ z.2.2 = ts.reverse := by
  have h := cut_route (prefixOK b) (fun (x : Structure × A.State) us => (select b x.1,x.2,us))
    (fun us => (emptyShape,saved A,us)) A.first [] (prefix_nil b) z ts e.route_of
  rw [List.append_nil] at h
  refine ⟨h.1, ?_⟩
  rcases h.2 with ⟨x,rfl⟩ | rfl
  · exact ⟨select_ok b _,rfl⟩
  · exact ⟨by simp [shapeOK,emptyShape],rfl⟩

variable [Nonempty Msg]

/-- A typed rejecting answer. The model's recovery check requires height < hsf. -/
noncomputable def reject (yb : Yt → Bytes vp.params.slParams.n) (K Dg : Type) [Inhabited Dg]
    (MB : ℕ) (Msg : Type) [Nonempty Msg] : Msg × Shrincs.Sig (idealPr vp.params K Yt Dg MB yb) :=
  (Classical.choice ‹Nonempty Msg›, .stateful vp.params.hsf 0 (default : Yt)
    ⟨⟨⟨0, Nat.two_pow_pos _⟩, Vector.replicate _ (default : Yt)⟩, []⟩)

noncomputable def signStage (u : A.State × T₁) (sh : Structure) (pk : K × Yt × Yt) :
    OracleComp D₂ (OutA) :=
  cut (suffixOK b u.2) (fun x _ => x) (fun _ => reject yb K Dg MB Msg)
    (A.second u.1 sh pk) []

theorem limit (p : (D₁).Domain → Prop) (q : (D₂).Domain → Prop)
    [DecidablePred p] [DecidablePred q] (n : ℕ)
    (h : ∀ ts : T₁, prefixOK b ts → cost p ts ≤ n)
    (g : ∀ (ts : T₁) (us : T₂), suffixOK b ts us → cost q us ≤ n - cost p ts) :
    Limit (stage b A) (fun x => signStage b A x.2 x.1) p q n := by
  refine ⟨cut_bound _ _ _ A.first (prefix_nil b) p n h, ?_⟩
  intro z ts e pk
  have bd : (signStage b A z.2 z.1 pk).IsQueryBoundP q (n - cost p z.2.2) :=
    cut_bound (suffixOK b z.2.2) (fun x _ => x) (fun _ => reject yb K Dg MB Msg)
      (A.second z.2.1 z.1 pk) (suffix_nil b z.2.2) q _ (g z.2.2)
  rcases e with e | ⟨_,rfl⟩
  · rw [(first_spec b A e).2.2, cost_reverse] at bd
    exact bd
  · exact bd.mono (Nat.sub_le _ _)

noncomputable def normalize : SharedForger K Yt Dg MB yb Msg b.qs b.qsl b.qh b.L b.ξ where
  State := A.State × T₁
  chooseShape := stage b A
  forge := signStage b A
  th := limit b A _ _ _ (fun _ h => h.1) (fun _ _ h => h.1)
  hsl := limit b A _ _ _ (fun _ h => h.2.1) (fun _ _ h => h.2.1)
  sro := limit b A _ _ _ (fun _ h => h.2.2.1) (fun _ _ h => h.2.2.1)
  prf := limit b A _ _ _ (fun _ h => h.2.2.2.1) (fun _ _ h => h.2.2.2.1)
  prfMsg := limit b A _ _ _ (fun _ h => h.2.2.2.2.1) (fun _ _ h => h.2.2.2.2.1)
  sign u sh pk := cut_bound (suffixOK b u.2) (fun x _ => x)
    (fun _ => reject yb K Dg MB Msg) (A.second u.1 sh pk) (suffix_nil b u.2)
    _ _ (fun _ h => h.2.2.2.2.2.1)
  sl u sh pk := cut_bound (suffixOK b u.2) (fun x _ => x)
    (fun _ => reject yb K Dg MB Msg) (A.second u.1 sh pk) (suffix_nil b u.2)
    _ _ (fun _ h => h.2.2.2.2.2.2)
  anchors z hz _ := by
    obtain ⟨_,e⟩ := (support_iff_path (stage b A) z).mp hz
    exact (first_spec b A e).2.1.1
  tag z hz := by
    obtain ⟨_,e⟩ := (support_iff_path (stage b A) z).mp hz
    exact (first_spec b A e).2.1.2

theorem normalize_seed : (normalize b A).SeedCap b.Q := by
  intro x ts e
  have h := (first_spec b A e).1.2.2.2.2.2
  simpa only [SharedForger.seedCost, cost_reverse] using h

end Faithful
end ShrincsSecurity.Ideal

end GuardBudgetSection

/-! ## Observing a faithful run -/
section FaithfulGameSection

/-!
Use tickets to expose the public draw and retain the actual handler state.
The specialization theorem compares directly with gameA. Upstream game and
flattening lemma by kevaundray and contributors, CC BY 4.0.
-/
open OracleComp OracleSpec ENNReal
open scoped Classical
namespace ShrincsSecurity.Ideal
open Scheme Shrincs Complexity Shared
open SLHDSA (Bytes)
set_option linter.constructorNameAsVariable false
set_option maxRecDepth 8192
set_option maxHeartbeats 1200000

variable {vp : ValidatedParams} {K Yt Dg : Type} {MB : ℕ}
  [Inhabited Yt] [Inhabited Dg] {yb : Yt → Bytes vp.params.slParams.n} {Msg : Type}

local notation "I" => idealPr vp.params K Yt Dg MB yb
local notation "D₁" => A1Spec K Yt Dg MB yb Msg
local notation "D₂" => A2Spec K Yt Dg MB yb Msg
local notation "OutA" => Msg × Shrincs.Sig I
local notation "T₁" => List (OracleSpec.Domain D₁)
local notation "T₂" => List (OracleSpec.Domain D₂)

namespace Faithful
local notation "St₁" => ASt (vp := vp) K Yt Dg MB Msg
local notation "St₂" => BigStA K Yt Dg MB yb Msg
local notation "Key" => Shrincs.PK I × Shrincs.SK I × ℕ
local notation "View" => K × Yt × Yt
local notation "Hand" => QueryImpl D₂ (StateT (St₁) (OracleComp (ISpec K Yt Dg MB yb Msg)))
local notation "RecA" => Bool × Structure × T₁ × T₂

variable (K Yt Dg MB yb Msg) in
structure Ticket where
  key : Key
  handler : K → Hand
  tables : St₁
  cache : RCache K Yt Dg MB yb Msg

local notation "Tk" => Ticket K Yt Dg MB yb Msg

def Ticket.view (d : Tk) : View :=
  (d.key.1.1.k,d.key.1.2.1,d.key.1.2.2)

def Ticket.init (d : Tk) : St₂ :=
  (d.tables,((d.key.2.2,[]),d.cache))

variable {qs qsl qh L ξ : ℕ}
def forget (F : IdealForgerA K Yt Dg MB yb Msg qs qsl qh L ξ) :
    Raw K Yt Dg MB yb Msg := ⟨F.State,F.chooseShape,F.forge⟩

variable [Fintype K] [DecidableEq K] [SampleableType K]
  [Fintype Yt] [DecidableEq Yt] [SampleableType Yt]
  [Fintype Dg] [DecidableEq Dg] [SampleableType Dg] [DecidableEq Msg] (enc : MsgEnc Msg)

noncomputable local instance (priority := high) instDecEqRoInObserved :
    DecidableEq (Fxmss.Rom.RoIn I (BMsg I Msg)) :=
  Shrincs.instDecidableEqRoIn I Msg

/-- The honest key draw. Both versions see exactly the same patched rows. -/
noncomputable def draw (sh : Structure) (st : St₁) : ProbComp (Tk) := do
  let p ← $ᵗ (K × PrfTab K Yt)
  let m ← $ᵗ (K × PrfMsgTab K Yt MB)
  let k ← $ᵗ K
  let t ← sliceAt st.1.C k
  let r := patchP st.2 p.1 p.2
  let u := patchM st.2 m.1 m.2
  let seed := mkSeed k t
  return ⟨keyOf sh (p.1,r) (m.1,u) seed,
    fun a => a2Impl K Yt Dg MB yb Msg a (kAnsH K Yt Dg MB p.1 m.1 r u),
    st,progC st.1.T seed⟩

noncomputable def handler (d : Tk) : QueryImpl D₂ (StateT (St₂) ProbComp) :=
  bigA enc d.key.2.1 d.key.1.1 (d.handler d.key.1.1.k)

noncomputable def judge (d : Tk) (z : (OutA) × St₂) : ProbComp Bool := do
  let r ← (simulateQ (Fxmss.Rom.roSpec I (BMsg I Msg)).romImpl
    (do
      let ok ← (scheme I Msg enc).verify d.key.1 z.1.1 z.1.2
      return (ok && !(decide (z.1.1 ∈ z.2.2.1.2))))).run z.2.2.2
  return r.1

noncomputable def play (d : Tk) (p : (View) → OracleComp D₂ (OutA)) : ProbComp Bool :=
  (simulateQ (handler enc d) (p d.view)).run d.init >>= judge enc d

omit [DecidableEq Dg] in
theorem play_eq (d : Tk) (p : (View) → OracleComp D₂ (OutA)) :
    play enc d p =
      ((simulateQ (Fxmss.Rom.roSpec I (BMsg I Msg)).romImpl
        (tailA enc (fun pk => (simulateQ (d.handler pk.1) (p pk)).run' d.tables)
        d.key)).run d.cache >>= fun y => pure y.1) := by
  rw [run_tailA enc d.key d.handler p d.tables d.cache, bind_assoc]
  rfl

variable (A : Raw K Yt Dg MB yb Msg)
noncomputable def after (z : (Structure × A.State) × St₁) : ProbComp Bool :=
  if ¬z.1.1.Valid vp.params.hsf then pure false else
    draw z.1.1 z.2 >>= fun d => play enc d (A.second z.1.2 z.1.1)

/-- The faithful game on a plain pair of programs with no budget fields. -/
noncomputable def game : ProbComp Bool :=
  (simulateQ (a1Impl K Yt Dg MB yb Msg) A.first).run
    (GSt.init K Yt Dg MB Msg, KSt.init K Yt MB) >>= after enc A

theorem game_eq (F : IdealForgerA K Yt Dg MB yb Msg qs qsl qh L ξ) :
    game enc (forget F) = gameA enc F := by
  unfold game gameA
  change (F.stage1 K Yt Dg MB yb Msg >>= _) = _
  apply congrArg (fun k => F.stage1 K Yt Dg MB yb Msg >>= k)
  funext z
  have := (scheme I Msg enc).decValidShape
  by_cases hs : z.1.1.Valid vp.params.hsf
  · have hv : (scheme I Msg enc).ValidShape z.1.1 := hs
    simp only [after,hs,hv,not_true_eq_false,↓reduceIte,play_eq,draw,bind_assoc,pure_bind]
    rfl
  · have hv : ¬ (scheme I Msg enc).ValidShape z.1.1 := hs
    simp only [after,hs,hv,not_false_eq_true,↓reduceIte]

noncomputable def inspectTail (sh : Structure) (ts : T₁) (d : Tk)
    (z : ((OutA) × T₂) × St₂) : ProbComp (RecA) := do
  let win ← judge enc d (z.1.1,z.2)
  return (win,sh,ts,z.1.2)

noncomputable def inspectPlay (sh : Structure) (ts : T₁) (d : Tk)
    (p : (View) → OracleComp D₂ (OutA)) : ProbComp (RecA) :=
  (simulateQ (handler enc d) (record (p d.view) [])).run d.init >>= inspectTail enc sh ts d

noncomputable def inspectAfter (z : ((Structure × A.State) × T₁) × St₁) :
    ProbComp (RecA) :=
  if ¬z.1.1.1.Valid vp.params.hsf then pure (false,z.1.1.1,z.1.2,[]) else
    draw z.1.1.1 z.2 >>= fun d => inspectPlay enc z.1.1.1 z.1.2 d (A.second z.1.1.2 z.1.1.1)

/-- Unrestricted experiment with the shape and both histories observed.
    All failed structure choices are retained as false with an empty suffix. -/
noncomputable def inspect : ProbComp (RecA) :=
  (simulateQ (a1Impl K Yt Dg MB yb Msg) (record A.first [])).run
    (GSt.init K Yt Dg MB Msg, KSt.init K Yt MB) >>= inspectAfter enc A

omit [DecidableEq Dg] in
theorem erase_play (sh : Structure) (ts : T₁) (d : Tk)
    (p : (View) → OracleComp D₂ (OutA)) :
    Prod.fst <$> inspectPlay enc sh ts d p = play enc d p := by
  simp only [inspectPlay, inspectTail, map_bind, map_pure, bind_pure, play]
  exact erase_record (handler enc d) (p d.view) [] d.init (judge enc d)

theorem erase_after (z : ((Structure × A.State) × T₁) × St₁) :
    Prod.fst <$> inspectAfter enc A z = after enc A (z.1.1,z.2) := by
  unfold inspectAfter after
  dsimp only
  split
  · exact map_pure _ _
  · simp only [map_bind, erase_play]

theorem erase_inspect : Prod.fst <$> inspect enc A = game enc A := by
  simp only [inspect, game, map_bind, erase_after]
  exact erase_record (a1Impl K Yt Dg MB yb Msg) A.first [] _ (after enc A)

end Faithful
end ShrincsSecurity.Ideal

end FaithfulGameSection

/-! ## No credit for a forced failure -/
section FaithfulExactSection

open OracleComp OracleSpec ENNReal
open scoped Classical
namespace ShrincsSecurity.Ideal
open Scheme Shrincs Complexity Shared
open SLHDSA (Bytes)
set_option linter.constructorNameAsVariable false
set_option maxRecDepth 8192
set_option maxHeartbeats 1200000

variable {vp : ValidatedParams} {K Yt Dg : Type} {MB : ℕ}
  [Inhabited Yt] [Inhabited Dg] {yb : Yt → Bytes vp.params.slParams.n} {Msg : Type}

local notation "I" => idealPr vp.params K Yt Dg MB yb
local notation "D₁" => A1Spec K Yt Dg MB yb Msg
local notation "D₂" => A2Spec K Yt Dg MB yb Msg
local notation "OutA" => Msg × Shrincs.Sig I
local notation "T₁" => List (OracleSpec.Domain D₁)
local notation "T₂" => List (OracleSpec.Domain D₂)

namespace Faithful
local notation "St₁" => ASt (vp := vp) K Yt Dg MB Msg
local notation "St₂" => BigStA K Yt Dg MB yb Msg
local notation "Key" => Shrincs.PK I × Shrincs.SK I × ℕ
local notation "View" => K × Yt × Yt
local notation "Hand" => QueryImpl D₂ (StateT (St₁) (OracleComp (ISpec K Yt Dg MB yb Msg)))
local notation "RecA" => Bool × Structure × T₁ × T₂

local notation "Tk" => Ticket K Yt Dg MB yb Msg

def within (b : Caps) (z : RecA) : Prop :=
  shapeOK b z.2.1 ∧ prefixOK b z.2.2.1 ∧ suffixOK b z.2.2.1 z.2.2.2

def paid (b : Caps) (z : RecA) : Prop := z.1 = true ∧ within b z

variable [Fintype K] [DecidableEq K] [SampleableType K]
  [Fintype Yt] [DecidableEq Yt] [SampleableType Yt]
  [Fintype Dg] [DecidableEq Dg] [SampleableType Dg] [DecidableEq Msg] (enc : MsgEnc Msg)

variable (b : Caps) (A : Raw K Yt Dg MB yb Msg)

omit [DecidableEq Dg] in
theorem no_credit (sh : Structure) (ts : T₁) (d : Tk)
    (p : (View) → OracleComp D₂ (OutA)) (h : ¬(shapeOK b sh ∧ prefixOK b ts)) :
    Pr{let z ← inspectPlay enc sh ts d p}[paid b z] = 0 := by
  refine mix_zero _ _ _ fun x => ?_
  rw [inspectTail, prEvent_bind_pure_eq]
  exact prEvent_eq_zero_of_forall_mem_support _ _ fun _ _ h' => h ⟨h'.2.1,h'.2.2.1⟩

theorem no_credit_after (x : Structure × A.State) (ts : T₁) (s : St₁)
    (h : ¬(shapeOK b x.1 ∧ prefixOK b ts)) :
    Pr{let z ← inspectAfter enc A ((x,ts),s)}[paid b z] = 0 := by
  unfold inspectAfter
  split
  · simp [paid]
  · exact mix_zero _ _ _ fun d => no_credit enc b _ _ d _ h

variable [Nonempty Msg]

omit [DecidableEq Dg] in
theorem reject_loses (d : Tk) (s : St₂) :
    Pr{let r ← judge enc d (reject yb K Dg MB Msg,s)}[r = true] = 0 := by
  rw [judge, prEvent_bind_pure_eq]
  apply prEvent_eq_zero_of_forall_mem_support
  intro z hz
  have h := mem_support_of_mem_support_simulateQ_run _ _ _ hz
  simp [Shrincs.scheme, Shrincs.verify, reject, Fxmss.Rom.verifyWith,
    Scheme.Fxmss.pkFromSig] at h
  simp_all

omit [DecidableEq Dg] in
theorem second_exact (sh : Structure) (u : A.State) (ts : T₁) (d : Tk)
    (hs : shapeOK b sh) (ht : prefixOK b ts) :
    Pr{let z ← inspectPlay enc sh ts d (A.second u sh)}[paid b z] =
    Pr{let r ← play enc d (signStage b A (u,ts) sh)}[r = true] := by
  refine cut_exact (handler enc d) (suffixOK b ts) (suffix_down b ts)
    (inspectTail enc sh ts d) (paid b) ?_ (fun v _ => v)
    (fun _ => reject yb K Dg MB Msg) (judge enc d) (· = true)
    (fun _ s => reject_loses enc d s) ?_ (A.second u sh d.view) [] d.init (suffix_nil b ts)
  · intro v us s bad
    rw [inspectTail, prEvent_bind_pure_eq]
    exact prEvent_eq_zero_of_forall_mem_support _ _ fun _ _ h => bad h.2.2.2
  · intro v us s hu
    rw [inspectTail, prEvent_bind_pure_eq]
    simp only [paid, within, hs, ht, hu, and_true]

theorem first_exact (x : Structure × A.State) (ts : T₁) (s : St₁) (ht : prefixOK b ts) :
    Pr{let z ← inspectAfter enc A ((x,ts),s)}[paid b z] =
    Pr{let r ← after enc (forget (normalize b A).pack) ((select b x.1,x.2,ts),s)}[r = true] := by
  by_cases h : shapeOK b x.1
  · simp only [inspectAfter, after, select, h, ↓reduceIte]
    split
    · simp [paid]
    · exact mix_eq _ _ _ _ _ fun d => second_exact enc b A x.1 x.2 ts d h ht
  · rw [no_credit_after enc b A x ts s (fun k => h k.1)]
    simp [after, select, h, empty_invalid]

/-- Exactly the mass of accepted faithful transcripts that meet all limits.
    The first stage may reject without a signing phase. -/
theorem paid_eq_normalized :
    Pr{let z ← inspect enc A}[paid b z] = trueSuccA enc (normalize b A).pack := by
  rw [trueSuccA, ← game_eq]
  refine cut_exact (a1Impl K Yt Dg MB yb Msg) (prefixOK b) (prefix_down b)
    (inspectAfter enc A) (paid b) ?_
    (fun (x : Structure × A.State) ts => (select b x.1,x.2,ts))
    (fun ts => (emptyShape,saved A,ts))
    (after enc (forget (normalize b A).pack)) (· = true) ?_
    (first_exact enc b A) A.first [] (GSt.init K Yt Dg MB Msg, KSt.init K Yt MB) (prefix_nil b)
  · intro x ts s bad
    exact no_credit_after enc b A x ts s fun h => bad h.2
  · intro ts s
    simp [after, empty_invalid]

end Faithful
end ShrincsSecurity.Ideal

end FaithfulExactSection

/-! ## Exact loss in success probability -/
section FaithfulLawSection

open OracleComp OracleSpec ENNReal
open scoped Classical
namespace ShrincsSecurity.Ideal
open Scheme Shrincs Complexity Shared
open SLHDSA (Bytes)
set_option linter.constructorNameAsVariable false
set_option maxRecDepth 8192
set_option maxHeartbeats 1200000

variable {vp : ValidatedParams} {K Yt Dg : Type} {MB : ℕ}
  [Inhabited Yt] [Inhabited Dg] {yb : Yt → Bytes vp.params.slParams.n} {Msg : Type}

local notation "I" => idealPr vp.params K Yt Dg MB yb
local notation "D₁" => A1Spec K Yt Dg MB yb Msg
local notation "D₂" => A2Spec K Yt Dg MB yb Msg
local notation "OutA" => Msg × Shrincs.Sig I
local notation "T₁" => List (OracleSpec.Domain D₁)
local notation "T₂" => List (OracleSpec.Domain D₂)

namespace Faithful
local notation "St₁" => ASt (vp := vp) K Yt Dg MB Msg
local notation "St₂" => BigStA K Yt Dg MB yb Msg
local notation "Key" => Shrincs.PK I × Shrincs.SK I × ℕ
local notation "View" => K × Yt × Yt
local notation "Hand" => QueryImpl D₂ (StateT (St₁) (OracleComp (ISpec K Yt Dg MB yb Msg)))
local notation "RecA" => Bool × Structure × T₁ × T₂

variable [Fintype K] [DecidableEq K] [SampleableType K]
  [Fintype Yt] [DecidableEq Yt] [SampleableType Yt]
  [Fintype Dg] [DecidableEq Dg] [SampleableType Dg] [DecidableEq Msg] (enc : MsgEnc Msg)

variable (b : Caps) (A : Raw K Yt Dg MB yb Msg)

/-- A direct condition in terms of totals, without subtraction or a guard. -/
def totals (z : RecA) : Prop :=
  let ts := z.2.2.1
  let us := z.2.2.2
  shapeOK b z.2.1 ∧
  SharedForger.seedCost K Yt Dg MB yb Msg ts ≤ b.Q ∧
  cost (IsA1Th K Yt Dg MB yb Msg) ts + cost (IsA2Th K Yt Dg MB yb Msg) us ≤ b.ξ ∧
  cost (IsA1Hsl K Yt Dg MB yb Msg) ts + cost (IsA2Hsl K Yt Dg MB yb Msg) us ≤ b.ξ ∧
  cost (IsA1Sro K Yt Dg MB yb Msg) ts + cost (IsA2Sro K Yt Dg MB yb Msg) us ≤ b.qh ∧
  cost (IsA1Prf K Yt Dg MB yb Msg) ts + cost (IsA2Prf K Yt Dg MB yb Msg) us ≤ b.ξ ∧
  cost (IsA1PrfMsg K Yt Dg MB yb Msg) ts + cost (IsA2PrfMsg K Yt Dg MB yb Msg) us ≤ b.ξ ∧
  cost (IsA2Sign K Yt Dg MB yb Msg) us ≤ b.qs ∧
  cost (IsA2SlSign K Yt Dg MB yb Msg) us ≤ b.qsl

omit [Fintype K] [DecidableEq K] [SampleableType K]
  [Fintype Yt] [DecidableEq Yt] [SampleableType Yt]
  [Fintype Dg] [DecidableEq Dg] [SampleableType Dg] [DecidableEq Msg] in
theorem within_iff_totals (z : RecA) : within b z ↔ totals b z := by
  simp only [within, prefixOK, suffixOK, totals, shapeOK]
  omega

noncomputable def success := Pr{let win ← game enc A}[win = true]

/-- Joint probability. A failing run never contributes, even if it goes over. -/
noncomputable def excess :=
  Pr{let z ← inspect enc A}[z.1 = true ∧ ¬totals b z]

def winsFit : Prop := ∀ z ∈ support (inspect enc A), z.1 = true → totals b z

theorem excess_zero_iff : excess enc b A = 0 ↔ winsFit enc b A := by
  rw [excess, prEvent_eq_zero_iff]
  exact ⟨fun h z hz hw => by_contra fun hn => h z hz ⟨hw,hn⟩,
    fun h z hz bad => bad.2 (h z hz bad.1)⟩

theorem excess_le :
    excess enc b A ≤ Pr{let z ← inspect enc A}[¬totals b z] :=
  prEvent_mono _ _ _ fun _ h => h.2

variable [Nonempty Msg]

/-- Exact decomposition, for an arbitrary program and any fixed caps.
    Every probability on the right is taken before any conditioning. -/
theorem decomposition :
    success enc A = trueSuccA enc (normalize b A).pack + excess enc b A := by
  rw [success, ← erase_inspect, prEvent_map,
    prEvent_eq_prEvent_and_add_prEvent_and_not _ _ (totals b), ← paid_eq_normalized]
  have he : (paid b : (RecA) → Prop) = fun z => z.1 = true ∧ totals b z := by
    funext z
    exact propext (and_congr_right fun _ => within_iff_totals b z)
  rw [he]
  rfl

theorem lossless_iff :
    success enc A = trueSuccA enc (normalize b A).pack ↔ winsFit enc b A := by
  rw [decomposition enc b A, ← excess_zero_iff]
  have h : trueSuccA enc (normalize b A).pack ≠ ⊤ := prEvent_ne_top _
  constructor
  · intro he
    exact (ENNReal.add_left_inj h).mp (by rw [add_comm, he, zero_add])
  · intro he
    rw [he, add_zero]

theorem transfer {r : ℝ≥0∞} (h : ∀ F : SharedForger K Yt Dg MB yb Msg b.qs b.qsl b.qh b.L b.ξ,
    F.SeedCap b.Q → trueSuccA enc F.pack ≤ r) :
    success enc A ≤ r + excess enc b A := by
  rw [decomposition enc b A]
  exact add_le_add (h _ (normalize_seed b A)) le_rfl

end Faithful
end ShrincsSecurity.Ideal

end FaithfulLawSection

/-! ## Joint resampling of the two labels -/
section PostponeSection

open OracleComp OracleSpec ENNReal
open scoped Classical
namespace ShrincsSecurity.Ideal.Shared

/-- A transcript may depend on both tables and the public draw. If it
    ignores both row labels, the two labels can be drawn together at the
    end. The test on the transcript need not split into two events. -/
theorem postpone {K T U P X : Type}
    [SampleableType K] [SampleableType T] [SampleableType U] [SampleableType P]
    (run : K × T → K × U → P → ProbComp X)
    (blind : ∀ i j (a : K × T) (b : K × U) p, run (i,a.2) (j,b.2) p = run a b p)
    (test : K × K × X → Prop) {ε : ℝ≥0∞}
    (late : ∀ a b p, ∀ x ∈ support (run a b p),
      Pr{let v ← (do let i ← ($ᵗ K : ProbComp K)
                     let j ← ($ᵗ K : ProbComp K)
                     pure (i,j,x))}[test v] ≤ ε) :
    Pr{let v ← (do let a ← ($ᵗ (K × T))
                   let b ← ($ᵗ (K × U))
                   let p ← ($ᵗ P)
                   let x ← run a b p
                   pure (a.1,b.1,x))}[test v] ≤ ε := by
  let Xs : ProbComp X := do
    let a ← $ᵗ (K × T)
    let b ← $ᵗ (K × U)
    let p ← $ᵗ P
    run a b p
  let label := fun (x : X) => do
    let i ← ($ᵗ K : ProbComp K)
    let j ← ($ᵗ K : ProbComp K)
    pure (i,j,x)
  have bound : Pr{let v ← Xs >>= label}[test v] ≤ ε := by
    apply prEvent_bind_le_of_forall_le_of_support
    intro x hx
    simp only [Xs,support_bind,Set.mem_iUnion] at hx
    obtain ⟨a,_,b,_,p,_,hx⟩ := hx
    exact late a b p x hx
  let tag := fun (i j : K) (x : X) => (pure (i,j,x) : ProbComp _)
  have move : (do
      let i ← ($ᵗ K : ProbComp K)
      let j ← ($ᵗ K : ProbComp K)
      Xs >>= tag i j) =ᵈ (Xs >>= label) :=
    (EvalDistEq.bind_right _ fun i =>
      EvalDistEq.bind_bind_swap _ Xs (tag i)).trans
        (EvalDistEq.bind_bind_swap _ Xs fun i x => ($ᵗ K) >>= fun j => tag i j x)
  have mix := index_mix (fun (a : K × T) (b : K × U) (p : P) => run a b p >>= tag a.1 b.1)
  simp only [blind] at mix
  simp only [Xs, bind_assoc] at move bound
  exact ((mix.trans move).prEvent_eq test).le.trans bound

end ShrincsSecurity.Ideal.Shared

end PostponeSection

/-! ## Bounding the three log charges -/
section ChargeSection

open OracleComp OracleSpec ENNReal
open scoped Classical
namespace ShrincsSecurity.Ideal
open Scheme Shrincs Complexity Shared
open SLHDSA (Bytes)
set_option linter.constructorNameAsVariable false
set_option maxRecDepth 8192
set_option maxHeartbeats 1200000

variable {vp : ValidatedParams} {K Yt Dg : Type} {MB : ℕ}
  [Inhabited Yt] [Inhabited Dg] {yb : Yt → Bytes vp.params.slParams.n} {Msg : Type}

local notation "I" => idealPr vp.params K Yt Dg MB yb
local notation "D₁" => A1Spec K Yt Dg MB yb Msg
local notation "D₂" => A2Spec K Yt Dg MB yb Msg
local notation "OutA" => Msg × Shrincs.Sig I
local notation "T₁" => List (OracleSpec.Domain D₁)
local notation "T₂" => List (OracleSpec.Domain D₂)

namespace Faithful
local notation "St₁" => ASt (vp := vp) K Yt Dg MB Msg
local notation "St₂" => BigStA K Yt Dg MB yb Msg
local notation "Key" => Shrincs.PK I × Shrincs.SK I × ℕ
local notation "View" => K × Yt × Yt
local notation "Hand" => QueryImpl D₂ (StateT (St₁) (OracleComp (ISpec K Yt Dg MB yb Msg)))
local notation "RecA" => Bool × Structure × T₁ × T₂

variable [Fintype K] [DecidableEq K] [SampleableType K]
  [Fintype Yt] [DecidableEq Yt] [SampleableType Yt]
  [Fintype Dg] [DecidableEq Dg] [SampleableType Dg] [DecidableEq Msg] (enc : MsgEnc Msg)

variable {qs qsl qh L ξ : ℕ}
noncomputable local instance (priority := high) bridgeDecEq :
    DecidableEq (Fxmss.Rom.RoIn I (BMsg I Msg)) :=
  Shrincs.instDecidableEqRoIn I Msg
variable (F : IdealForgerA K Yt Dg MB yb Msg qs qsl qh L ξ)
local notation "PK" => Seed vp.params K Yt Dg MB
local notation "Ptab" => K × PrfTab K Yt
local notation "Mtab" => K × PrfMsgTab K Yt MB
local notation "Res" => (OutA) × St₂
local notation "Tk" => Ticket K Yt Dg MB yb Msg

local notation "Log" => K × KSt K Yt MB
local notation "Sample" => K × K × (Log)
variable (z : (Structure × F.State) × ASt (vp := vp) K Yt Dg MB Msg)

noncomputable def observation (a : Ptab) (b : Mtab) (pk : PK) : ProbComp (Log) :=
  (fun r => (pk.k,r.2.1.2)) <$> runB enc F z (keyOf z.1.1 a b pk)

/-- Project only the data needed to charge for disagreement. -/
noncomputable def ledger : ProbComp (Sample) := do
  let a ← $ᵗ (Ptab)
  let b ← $ᵗ (Mtab)
  let pk ← $ᵗ (PK)
  let x ← observation enc F z a b pk
  pure (a.1,b.1,x)

def rowHit (w : Sample) : Prop := BadK w.1 w.2.1 w.2.2.2

def hit (w : Sample) : Prop := w.2.2.1 ∈ z.2.1.log ∨ rowHit w

theorem visible {Q : ℕ} (h : z.2.1.log.length ≤ Q) :
    Pr{let w ← ledger enc F z}[w.2.2.1 ∈ z.2.1.log] ≤ (Q : ℝ≥0∞) / Fintype.card K := by
  unfold ledger
  apply prEvent_bind_le_of_forall_le
  intro a
  apply prEvent_bind_le_of_forall_le
  intro b
  rw [uniformSample_mkSeed, bind_assoc]
  refine (prEvent_bind_le_prEvent_of_support _ _ (fun k => k ∈ z.2.1.log) _ ?_).trans
    (prob_mem_list_le _ h)
  intro k _ hk
  apply (prEvent_eq_zero_iff _ _).mpr
  intro x hx
  simp only [observation, support_bind, Set.mem_iUnion, support_pure, Set.mem_singleton_iff,
    support_map, Set.mem_image] at hx
  obtain ⟨_,⟨s,_,rfl⟩,_,⟨r,_,rfl⟩,rfl⟩ := hx
  exact hk

theorem hidden {R : ℕ} (bounds : ∀ key, ∀ r ∈ support (runB enc F z key),
    r.2.1.2.logP.length ≤ R ∧ r.2.1.2.logM.length ≤ R) :
    Pr{let w ← ledger enc F z}[rowHit w] ≤
      (R : ℝ≥0∞) / Fintype.card K + (R : ℝ≥0∞) / Fintype.card K := by
  refine postpone (observation enc F z) ?_ rowHit ?_
  · intro i j a b pk
    unfold observation
    rw [runB_index enc F z z.1.1 i a.1 j b.1]
  · intro a b pk x hx
    rw [observation, support_map] at hx
    obtain ⟨r,hr,rfl⟩ := hx
    obtain ⟨hp,hm⟩ := bounds _ r hr
    exact prob_mem_or_mem_le _ _ _ hp hm rowHit (fun _ _ w => w)

end Faithful
end ShrincsSecurity.Ideal

end ChargeSection

/-! ## Comparison for one draw -/
section MatchDrawSection

open OracleComp OracleSpec ENNReal
open scoped Classical
namespace ShrincsSecurity.Ideal
open Scheme Shrincs Complexity Shared
open SLHDSA (Bytes)
set_option linter.constructorNameAsVariable false
set_option maxRecDepth 8192
set_option maxHeartbeats 1200000

variable {vp : ValidatedParams} {K Yt Dg : Type} {MB : ℕ}
  [Inhabited Yt] [Inhabited Dg] {yb : Yt → Bytes vp.params.slParams.n} {Msg : Type}

local notation "I" => idealPr vp.params K Yt Dg MB yb
local notation "D₁" => A1Spec K Yt Dg MB yb Msg
local notation "D₂" => A2Spec K Yt Dg MB yb Msg
local notation "OutA" => Msg × Shrincs.Sig I
local notation "T₁" => List (OracleSpec.Domain D₁)
local notation "T₂" => List (OracleSpec.Domain D₂)

namespace Faithful
local notation "St₁" => ASt (vp := vp) K Yt Dg MB Msg
local notation "St₂" => BigStA K Yt Dg MB yb Msg
local notation "Key" => Shrincs.PK I × Shrincs.SK I × ℕ
local notation "View" => K × Yt × Yt
local notation "Hand" => QueryImpl D₂ (StateT (St₁) (OracleComp (ISpec K Yt Dg MB yb Msg)))
local notation "RecA" => Bool × Structure × T₁ × T₂

variable [Fintype K] [DecidableEq K] [SampleableType K]
  [Fintype Yt] [DecidableEq Yt] [SampleableType Yt]
  [Fintype Dg] [DecidableEq Dg] [SampleableType Dg] [DecidableEq Msg] (enc : MsgEnc Msg)

variable {qs qsl qh L ξ : ℕ}
noncomputable local instance (priority := high) matchDecEq :
    DecidableEq (Fxmss.Rom.RoIn I (BMsg I Msg)) :=
  Shrincs.instDecidableEqRoIn I Msg
variable (F : IdealForgerA K Yt Dg MB yb Msg qs qsl qh L ξ)
local notation "PK" => Seed vp.params K Yt Dg MB
local notation "Ptab" => K × PrfTab K Yt
local notation "Mtab" => K × PrfMsgTab K Yt MB
local notation "Res" => (OutA) × St₂
local notation "Tk" => Ticket K Yt Dg MB yb Msg

local notation "Log" => K × KSt K Yt MB
local notation "Sample" => K × K × (Log)
variable (z : (Structure × F.State) × ASt (vp := vp) K Yt Dg MB Msg)

noncomputable def sessionTicket (key : Key) : Tk :=
  ⟨key, fun a => a2Impl K Yt Dg MB yb Msg a (kAns K Yt Dg MB), z.2, ∅⟩

noncomputable def originalTicket (a : Ptab) (b : Mtab) (pk : PK) : Tk :=
  let r := patchP z.2.2 a.1 a.2
  let u := patchM z.2.2 b.1 b.2
  ⟨keyOf z.1.1 (a.1,r) (b.1,u) pk,
    fun i => a2Impl K Yt Dg MB yb Msg i (kAnsH K Yt Dg MB a.1 b.1 r u),
    z.2,progC z.2.1.T pk⟩

noncomputable def finish (d : Tk) := play enc d (F.forge z.1.2 z.1.1)

omit [Fintype K] [DecidableEq K] [SampleableType K] [Fintype Yt] [DecidableEq Yt]
  [SampleableType Yt] [Fintype Dg] [DecidableEq Dg] [SampleableType Dg] [DecidableEq Msg] in
theorem row_clean (a : Ptab) (b : Mtab) (h : z.2.2.Fresh) (n : ¬BadK a.1 b.1 z.2.2) :
    patchP z.2.2 a.1 a.2 = a.2 ∧ patchM z.2.2 b.1 b.2 = b.2 := by
  constructor
  · funext m
    have u := not_ne_iff.mp (fun hn => n (.inl (h.1 a.1 m hn)))
    simp [patchP,u]
  · funext m
    have u := not_ne_iff.mp (fun hn => n (.inr (h.2 b.1 m hn)))
    simp [patchM,u]

omit [Fintype K] [SampleableType K] [SampleableType Yt] [DecidableEq Dg]
  [SampleableType Dg] [DecidableEq Msg] in
theorem table_clean (pk : PK) (h : z.2.1.Fresh) (n : pk.k ∉ z.2.1.log) :
    progC z.2.1.T pk = (∅ : RCache K Yt Dg MB yb Msg) := by
  apply QueryCache.ext
  intro x
  simp [progC,(h pk.k n).2]

/-- One draw. The existence of a single uncharged output certifies that
    both starting tables were untouched at the sampled rows. -/
theorem one_draw (a : Ptab) (b : Mtab) (pk : PK) (h : z.2.1.Fresh) (g : z.2.2.Fresh) :
    Pr{let t ← finish enc F z (originalTicket F z a b pk)}[t = true] ≤
    Pr{let t ← finish enc F z (sessionTicket F z (keyOf z.1.1 a b pk))}[t = true] +
    Pr{let r ← runB enc F z (keyOf z.1.1 a b pk)}[pk.k ∈ z.2.1.log ∨ BadK a.1 b.1 r.2.1.2] := by
  let d := sessionTicket F z (keyOf z.1.1 a b pk)
  have lazyInv := preservesInv_bigA enc d.key.2.1 d.key.1.1 d.key.1.1.k a.1 b.1
    (kAns K Yt Dg MB) (fun t s _ hz => kAns_ext t s hz)
  by_cases ok : ∃ r ∈ support (runB enc F z (keyOf z.1.1 a b pk)),
      ¬(pk.k ∈ z.2.1.log ∨ BadK a.1 b.1 r.2.1.2)
  · obtain ⟨r,hr,clean⟩ := ok
    have start : ¬BadK a.1 b.1 z.2.2 := by
      intro bad
      exact clean (.inr (simulateQ_run_preservesInv _ _ lazyInv
        (F.forge z.1.2 z.1.1 d.view) d.init bad r hr))
    obtain ⟨p,m⟩ := row_clean F z a b g start
    have c := table_clean F z pk h (fun hn => clean (.inl hn))
    let honest := kAnsH (vp := vp) K Yt Dg MB a.1 b.1 a.2 b.2
    have realInv := preservesInv_bigA enc d.key.2.1 d.key.1.1 d.key.1.1.k a.1 b.1
      honest (fun t s _ hz => kAnsH_ext _ _ _ _ t s hz)
    have same := agreeUntilBad_bigA enc d.key.2.1 d.key.1.1 d.key.1.1.k a.1 b.1 a.2 b.2
    simp only [originalTicket,p,m,c]
    refine (UntilBad.prEvent_bind_le_add_bad same realInv lazyInv
      (F.forge z.1.2 z.1.1 d.view) d.init (judge enc d) (· = true)).trans ?_
    exact add_le_add le_rfl (prEvent_mono _ _ _ fun _ hx => Or.inr hx)
  · push Not at ok
    exact (prEvent_le_one _).trans ((prEvent_eq_one_iff _ _).mpr ok |>.symm.le.trans
      (le_add_self))

end Faithful
end ShrincsSecurity.Ideal

end MatchDrawSection

/-! ## Transport through the outer draws -/
section TransportSection

open OracleComp OracleSpec ENNReal
open scoped Classical
namespace ShrincsSecurity.Ideal
open Scheme Shrincs Complexity Shared
open SLHDSA (Bytes)
set_option linter.constructorNameAsVariable false
set_option maxRecDepth 8192
set_option maxHeartbeats 1200000

variable {vp : ValidatedParams} {K Yt Dg : Type} {MB : ℕ}
  [Inhabited Yt] [Inhabited Dg] {yb : Yt → Bytes vp.params.slParams.n} {Msg : Type}

local notation "I" => idealPr vp.params K Yt Dg MB yb
local notation "D₁" => A1Spec K Yt Dg MB yb Msg
local notation "D₂" => A2Spec K Yt Dg MB yb Msg
local notation "OutA" => Msg × Shrincs.Sig I
local notation "T₁" => List (OracleSpec.Domain D₁)
local notation "T₂" => List (OracleSpec.Domain D₂)

namespace Faithful
local notation "St₁" => ASt (vp := vp) K Yt Dg MB Msg
local notation "St₂" => BigStA K Yt Dg MB yb Msg
local notation "Key" => Shrincs.PK I × Shrincs.SK I × ℕ
local notation "View" => K × Yt × Yt
local notation "Hand" => QueryImpl D₂ (StateT (St₁) (OracleComp (ISpec K Yt Dg MB yb Msg)))
local notation "RecA" => Bool × Structure × T₁ × T₂

variable [Fintype K] [DecidableEq K] [SampleableType K]
  [Fintype Yt] [DecidableEq Yt] [SampleableType Yt]
  [Fintype Dg] [DecidableEq Dg] [SampleableType Dg] [DecidableEq Msg] (enc : MsgEnc Msg)

variable {qs qsl qh L ξ : ℕ}
noncomputable local instance (priority := high) transportDecEq :
    DecidableEq (Fxmss.Rom.RoIn I (BMsg I Msg)) :=
  Shrincs.instDecidableEqRoIn I Msg
variable (F : IdealForgerA K Yt Dg MB yb Msg qs qsl qh L ξ)
local notation "PK" => Seed vp.params K Yt Dg MB
local notation "Ptab" => K × PrfTab K Yt
local notation "Mtab" => K × PrfMsgTab K Yt MB
local notation "Res" => (OutA) × St₂
local notation "Tk" => Ticket K Yt Dg MB yb Msg

local notation "Log" => K × KSt K Yt MB
local notation "Sample" => K × K × (Log)
variable (z : (Structure × F.State) × ASt (vp := vp) K Yt Dg MB Msg)

/-- A lifted session in the same ticket language as the faithful run. -/
noncomputable def sessionAfter : ProbComp Bool :=
  if ¬z.1.1.Valid vp.params.hsf then pure false else do
    let a ← $ᵗ (Ptab)
    let b ← $ᵗ (Mtab)
    let pk ← $ᵗ (PK)
    finish enc F z (sessionTicket F z (keyOf z.1.1 a b pk))

/-- Fresh seeds can share the same sampled slice. If a seed has already
    been used, the visible part of the charge is certain. -/
theorem after_le (hz : z ∈ support (F.stage1 K Yt Dg MB yb Msg)) :
    Pr{let t ← after enc (forget F) z}[t = true] ≤
    Pr{let t ← sessionAfter enc F z}[t = true] +
    Pr{let w ← ledger enc F z}[hit F z w] := by
  have info := F.stage1_inv hz
  unfold after sessionAfter
  split
  · exact self_le_add_right _ _
  simp only [draw,ledger,uniformSample_mkSeed,bind_assoc,pure_bind]
  refine UntilBad.prEvent_bind_le_add _ _ _ (fun a => ?_)
  refine UntilBad.prEvent_bind_le_add _ _ _ (fun b => ?_)
  refine UntilBad.prEvent_bind_le_add _ _ _ (fun k => ?_)
  by_cases hk : k ∈ z.2.1.log
  · refine (prEvent_le_one _).trans (le_trans ?_ le_add_self)
    apply ge_of_eq
    apply (prEvent_eq_one_iff _ _).mpr
    intro x hx
    simp only [observation,support_bind,Set.mem_iUnion,support_map,Set.mem_image,support_pure,
      Set.mem_singleton_iff] at hx
    obtain ⟨s,_,_,⟨r,_,rfl⟩,rfl⟩ := hx
    exact .inl hk
  · simp only [sliceAt,(info.2.1 k hk).1]
    refine UntilBad.prEvent_bind_le_add _ _ _ (fun s => ?_)
    rw [observation,bind_map_left,prEvent_bind_pure_eq]
    exact one_draw enc F z a b (mkSeed k s) info.2.1 info.2.2.2.2

private theorem strip_result {X Y : Type} (p : ProbComp X)
    (f : X → ProbComp (Bool × Y)) (g : X → ProbComp Bool)
    (e : ∀ x, (f x >>= fun y => pure y.1) = g x) :
    Pr{let z ← (p >>= f)}[z.1 = true] = Pr{let z ← (p >>= g)}[z = true] := by
  have eq : ((p >>= f) >>= fun y => pure y.1) = p >>= g := by
    rw [bind_assoc]
    exact congrArg (p >>= ·) (funext e)
  rw [← eq,prEvent_bind_pure_eq]

theorem session_eq [Fintype Msg] [Nontrivial Msg] :
    Shrincs.succ I Msg enc (lift enc (F.toIdeal K Yt Dg MB yb Msg)).toShrincsAdversary =
    Pr{let y ← (F.stage1 K Yt Dg MB yb Msg >>= sessionAfter enc F)}[y = true] := by
  rw [Shrincs.succ,Notions.ShrincsScheme.succ,runtime_evalDist_true,experiment_lift_eq]
  simp only [simulateQ_bind,StateT.run_bind,OracleComp.liftComp_eq_liftM,
    OracleSpec.simulateQ_romImpl_liftM_run,bind_map_left]
  simp only [IdealForgerA.toIdeal,bind_map_left]
  apply strip_result
  intro x
  have := (scheme I Msg enc).decValidShape
  by_cases h : x.1.1.Valid vp.params.hsf
  · have good : (scheme I Msg enc).ValidShape x.1.1 := h
    simp only [sessionAfter,h,good,not_true_eq_false,↓reduceIte,keygen_eq_keyOf,bind_assoc,
      pure_bind,simulateQ_bind,StateT.run_bind,OracleSpec.simulateQ_romImpl_liftM_run,
      bind_map_left]
    simp only [finish,play_eq]
    rfl
  · have bad : ¬(scheme I Msg enc).ValidShape x.1.1 := h
    simp [sessionAfter,h,bad]

/-- Evaluate the comparison from the log certificate of each individual
    prefix. The prefix remains in scope when the Boolean charge is made. -/
theorem compare_from_logs [Fintype Msg] [Nontrivial Msg] {Q R : ℕ}
    (h : ∀ w ∈ support (F.stage1 K Yt Dg MB yb Msg), w.2.1.log.length ≤ Q ∧
      ∀ key, ∀ r ∈ support (runB enc F w key),
        r.2.1.2.logP.length ≤ R ∧ r.2.1.2.logM.length ≤ R) :
    trueSuccA enc F ≤
    Shrincs.succ I Msg enc (lift enc (F.toIdeal K Yt Dg MB yb Msg)).toShrincsAdversary +
    ((Q : ℝ≥0∞) / Fintype.card K +
       ((R : ℝ≥0∞) / Fintype.card K + (R : ℝ≥0∞) / Fintype.card K)) := by
  let bill := fun w => (hit F w) <$> ledger enc F w
  rw [trueSuccA,← game_eq,session_eq]
  refine (prEvent_bind_le_add_supp (F.stage1 K Yt Dg MB yb Msg)
    (g₁ := after enc (forget F)) (g₂ := sessionAfter enc F) (e := bill)
    (· = true) (· = true) id ?_).trans (add_le_add le_rfl ?_)
  · intro w hw
    unfold bill
    rw [prEvent_map]
    exact after_le enc F w hw
  · apply prEvent_bind_le_of_forall_le_of_support
    intro w hw
    unfold bill
    rw [prEvent_map]
    obtain ⟨vis,hid⟩ := h w hw
    exact (prEvent_or_le (ledger enc F w) (fun s => s.2.2.1 ∈ w.2.1.log) rowHit).trans
      (add_le_add (visible enc F w vis) (hidden enc F w hid))

end Faithful
end ShrincsSecurity.Ideal

end TransportSection

/-! ## Recovering a common path from the simulator -/
section SharedLogsSection

open OracleComp OracleSpec ENNReal
open scoped Classical
namespace ShrincsSecurity.Ideal
open Scheme Shrincs Complexity Shared
open SLHDSA (Bytes)

variable {vp : ValidatedParams} {K Yt Dg : Type} {MB : ℕ}
  [Fintype K] [DecidableEq K] [SampleableType K]
  [Fintype Yt] [DecidableEq Yt] [SampleableType Yt] [Inhabited Yt]
  [Fintype Dg] [DecidableEq Dg] [SampleableType Dg] [Inhabited Dg]
  {yb : Yt → Bytes vp.params.slParams.n}
  {Msg : Type} [DecidableEq Msg] (enc : MsgEnc Msg)
  {qs qsl qh L ξ : ℕ}

local notation "I" => idealPr vp.params K Yt Dg MB yb
set_option linter.constructorNameAsVariable false
namespace SharedForger

omit [Fintype K] [SampleableType K] in
/-- One witness for all three lengths, including repeated queries. Freshness
    is already supplied by the pinned stage1_inv on the packed program. -/
theorem path_of_simulation {α : Type} (c : OracleComp (A1Spec K Yt Dg MB yb Msg) α) :
    ∀ σ : ASt (vp := vp) K Yt Dg MB Msg,
    ∀ z ∈ support ((simulateQ (a1Impl K Yt Dg MB yb Msg) c).run σ),
    ∃ ts, Ends c z.1 ts ∧
      z.2.1.log.length = σ.1.log.length + seedCost K Yt Dg MB yb Msg ts ∧
      z.2.2.logP.length = σ.2.logP.length + cost (IsA1Prf K Yt Dg MB yb Msg) ts ∧
      z.2.2.logM.length = σ.2.logM.length + cost (IsA1PrfMsg K Yt Dg MB yb Msg) ts := by
  induction c using OracleComp.inductionOn with
  | pure x =>
    intro σ z hz
    simp only [simulateQ_pure, StateT.run_pure, support_pure, Set.mem_singleton_iff] at hz
    subst z
    exact ⟨[], .stop x, rfl, rfl, rfl⟩
  | query_bind t f ih =>
    intro σ z hz
    simp only [simulateQ_bind, simulateQ_spec_query, StateT.run_bind, support_bind,
      Set.mem_iUnion] at hz
    obtain ⟨⟨a, τ⟩, ha, hz⟩ := hz
    obtain ⟨ts, e, hs, hp, hm⟩ := ih a τ z hz
    refine ⟨_, .step t f a e, ?_⟩
    change z.2.1.log.length = τ.1.log.length + _ at hs
    change z.2.2.logP.length = τ.2.logP.length + _ at hp
    change z.2.2.logM.length = τ.2.logM.length + _ at hm
    rw [hs, hp, hm]
    rcases t with n | g | k
    · simp only [a1Impl, StateT.run_lift, support_bind, support_pure,
        Set.mem_iUnion, Set.mem_singleton_iff, Prod.mk.injEq] at ha
      obtain ⟨_, _, _, rfl⟩ := ha
      simp [seedCost, cost, IsA1Th, IsA1Hsl, IsA1Sro, IsA1Prf, IsA1PrfMsg]
    · simp only [a1Impl, StateT.run_mk, support_map, Set.mem_image, Prod.mk.injEq] at ha
      obtain ⟨w, hw, _, rfl⟩ := ha
      have step := stepAt_of_mem_support_gAns g hw
      have len : w.2.log.length = σ.1.log.length + 1 := by simp [step.1]
      rcases g with x | x | x <;>
        simp [seedCost, cost, IsA1Th, IsA1Hsl, IsA1Sro, IsA1Prf, IsA1PrfMsg, len] <;> omega
    · simp only [a1Impl, StateT.run_mk, support_map, Set.mem_image, Prod.mk.injEq] at ha
      obtain ⟨w, hw, _, rfl⟩ := ha
      rcases k with x | x
      · obtain ⟨p, m, _⟩ := kAns_inl_step x σ.2 hw
        simp [seedCost, cost, IsA1Th, IsA1Hsl, IsA1Sro, IsA1Prf, IsA1PrfMsg, p, m] ; omega
      · obtain ⟨p, m, _⟩ := kAns_inr_step x σ.2 hw
        simp [seedCost, cost, IsA1Th, IsA1Hsl, IsA1Sro, IsA1Prf, IsA1PrfMsg, p, m] ; omega

variable (A : SharedForger K Yt Dg MB yb Msg qs qsl qh L ξ)

/-- Fix the path before either hidden index, then apply both remaining caps
    to the very same continuation, uniformly in the key. -/
theorem logs {Q : ℕ} (cert : A.SeedCap Q)
    {z : (Structure × A.State) × ASt (vp := vp) K Yt Dg MB Msg}
    (hz : z ∈ support (A.pack.stage1 K Yt Dg MB yb Msg)) :
    z.2.1.log.length ≤ Q ∧ ∀ key, ∀ r ∈ support (runB enc A.pack z key),
      r.2.1.2.logP.length ≤ ξ ∧ r.2.1.2.logM.length ≤ ξ := by
  obtain ⟨ts, e, hs, hp, hm⟩ := path_of_simulation A.chooseShape
    (GSt.init K Yt Dg MB Msg, KSt.init K Yt MB) z hz
  simp only [GSt.init, KSt.init, List.length_nil, zero_add] at hs hp hm
  refine ⟨hs.trans_le (cert _ _ e), ?_⟩
  intro key r hr
  have restP := A.prf.remaining _ _ (.inl e) (key.1.1.k, key.1.2.1, key.1.2.2)
  have restM := A.prfMsg.remaining _ _ (.inl e) (key.1.1.k, key.1.2.1, key.1.2.2)
  have h := bigA_logs_le enc key.2.1 key.1.1 key.1.1.k _ restP restM _ r hr
  have bp := e.le A.prf.first
  have bm := e.le A.prfMsg.first
  simp only at h
  omega

theorem comparison [Fintype Msg] [Nontrivial Msg] {Q : ℕ} (cert : A.SeedCap Q) :
    trueSuccA enc A.pack ≤
      Shrincs.succ I Msg enc (lift enc (A.pack.toIdeal K Yt Dg MB yb Msg)).toShrincsAdversary +
      ((Q : ℝ≥0∞) / Fintype.card K +
        ((ξ : ℝ≥0∞) / Fintype.card K + (ξ : ℝ≥0∞) / Fintype.card K)) := by
  exact Faithful.compare_from_logs enc A.pack (fun _ hw => A.logs enc cert hw)

end SharedForger
end ShrincsSecurity.Ideal

end SharedLogsSection

/-! ## A zero-prefix witness for the session reduction -/
section SharedBoundsSection

open TweakableHash

open OracleComp OracleSpec ENNReal
open scoped Classical
namespace ShrincsSecurity.Ideal
open Scheme Shrincs Complexity Shared
open SLHDSA (Bytes)

variable {vp : ValidatedParams} {K Yt Dg : Type} {MB : ℕ}
  [Fintype K] [DecidableEq K] [SampleableType K]
  [Fintype Yt] [DecidableEq Yt] [SampleableType Yt] [Inhabited Yt]
  [Fintype Dg] [DecidableEq Dg] [SampleableType Dg] [Inhabited Dg]
  {yb : Yt → Bytes vp.params.slParams.n}
  {Msg : Type} [DecidableEq Msg] (enc : MsgEnc Msg)
  {qs qsl qh L ξ : ℕ}

local notation "I" => idealPr vp.params K Yt Dg MB yb
set_option linter.constructorNameAsVariable false
set_option maxRecDepth 8192
namespace SharedForger

variable (A : SharedForger K Yt Dg MB yb Msg qs qsl qh L ξ)

/-- An auxiliary fixed-budget program used solely for the second-stage
    typing obligations. Its prefix costs zero and carries a given state. -/
def onlySecond (x : A.State) : IdealForgerA K Yt Dg MB yb Msg qs qsl qh L ξ where
  State := A.State
  chooseShape := pure (Faithful.emptyShape,x)
  forge := A.forge
  th₁ := 0
  hsl₁ := 0
  sro₁ := 0
  prf₁ := 0
  prfMsg₁ := 0
  th₁_le := Nat.zero_le _
  hsl₁_le := Nat.zero_le _
  sro₁_le := Nat.zero_le _
  prf₁_le := Nat.zero_le _
  prfMsg₁_le := Nat.zero_le _
  th₁Bound := isQueryBoundP_pure _ _ _
  hsl₁Bound := isQueryBoundP_pure _ _ _
  sro₁Bound := isQueryBoundP_pure _ _ _
  prf₁Bound := isQueryBoundP_pure _ _ _
  prfMsg₁Bound := isQueryBoundP_pure _ _ _
  signBound := A.sign
  slSignBound := A.sl
  sroBound u s := A.sro.full (s,u)
  thBound u s := A.th.full (s,u)
  hslBound u s := A.hsl.full (s,u)
  prfBound u s := A.prf.full (s,u)
  prfMsgBound u s := A.prfMsg.full (s,u)
  anchors_le := by simp [Faithful.emptyShape]
  tag_lt := by simp [Faithful.emptyShape]

/-- Same session game as the packed reduction, with the three forwarded
    query bounds proved directly at the original parameters. -/
noncomputable def session : IdealForger K Yt Dg MB yb Msg qs qh L ξ where
  State := A.State × ASt (vp := vp) K Yt Dg MB Msg
  chooseShape := (A.pack.toIdeal K Yt Dg MB yb Msg).chooseShape
  forge st S pk := A.pack.forgeR K Yt Dg MB yb Msg st.1 S st.2 pk
  signBound := (A.pack.toIdeal K Yt Dg MB yb Msg).signBound
  sroBound st := ((A.onlySecond st.1).toIdeal K Yt Dg MB yb Msg).sroBound st
  thBound st := ((A.onlySecond st.1).toIdeal K Yt Dg MB yb Msg).thBound st
  hslBound st := ((A.onlySecond st.1).toIdeal K Yt Dg MB yb Msg).hslBound st
  anchors_le := (A.pack.toIdeal K Yt Dg MB yb Msg).anchors_le
  tag_lt := (A.pack.toIdeal K Yt Dg MB yb Msg).tag_lt

theorem same_session :
    (lift enc A.session).toShrincsAdversary =
      (lift enc (A.pack.toIdeal K Yt Dg MB yb Msg)).toShrincsAdversary := rfl

omit [Fintype K] [SampleableType K] in
theorem session_sl :
    ∀ st S pk, (A.session.forge st S pk).IsQueryBoundP (IsSlSignQ K Yt Dg MB yb Msg) qsl :=
  A.pack.toIdeal_slSignBound

end SharedForger

variable [Fintype Msg] [Nontrivial Msg]

/-- Package the target expression without fixing a split. The lookup terms
    depend on the two final keyed lengths and the initial seed length. -/
noncomputable def sharedEstimate (v : ValidatedParams)
    (keys words digests signing hash budget seedBudget : ℕ) (collection : ℝ≥0∞) : ℝ≥0∞ :=
  let p := v.params
  let s := v.sl.params
  let lookup := fun n : ℕ => (n : ℝ≥0∞) / keys
  let search := Concrete.itsrBound s.h s.k (2 ^ s.a) signing words budget
  let base := idealBound words digests p.w (Vsf p) (Slhdsa.Vsl p) hash budget
    (ENNReal.ofReal search) collection (ENNReal.ofReal (Grinding.epsGc p))
  base + lookup budget + lookup budget + lookup seedBudget

/-- Running-budget form of Theorem 4.1. Q may be any certified prefix cap.
    SharedForger.seedCap supplies 2*ξ + qh with no extra hypothesis. -/
theorem theorem_4_1_ideal_all_shared (hinj : Function.Injective yb)
    (hcard : Fintype.card Yt = 2 ^ vp.params.n)
    (hdig : Fintype.card Dg ≤ 2 ^ (2 * vp.params.n)) (hp : 0 < Grinding.pSum vp.params)
    (henc : enc.Injective) (hfit : MsgFits K Yt Dg MB yb Msg enc) (hWsf : SfWordsFit vp.params)
    (hWsl : SlWordsFit vp.params.slParams) (hlsf : vp.params.lsf ≤ 2 ^ 32)
    (hab : SLHDSA.Security.ApprovedAddressBounds vp.params.slParams) (hlsf2 : vp.params.lsf ≠ 2)
    {dspr : ℕ → ℝ≥0∞} (hconj : Games.DsprConj K Yt Dg MB yb dspr)
    (A : SharedForger K Yt Dg MB yb Msg qs qsl qh L ξ) {Q : ℕ} (cert : A.SeedCap Q) :
    trueSuccA enc A.pack ≤
      sharedEstimate vp (Fintype.card K) (Fintype.card Yt) (Fintype.card Dg) qsl qh ξ Q
        (dspr (ξ + Slhdsa.Vsl vp.params)) := by
  unfold sharedEstimate
  dsimp only
  have h := A.comparison enc cert
  rw [← A.same_session enc] at h
  have red := succ_lift_le_idealBound_slcap enc hinj hcard hdig hp henc hfit
    hWsf hWsl hlsf hab hlsf2 hconj A.session A.session_sl
  exact h.trans ((add_le_add red le_rfl).trans (le_of_eq (by ring)))

/-- Same concrete parameter hypotheses and bound as the pinned boundG corollary.
    No numerical loss from the temporary indices on the packed programs. -/
theorem theorem_4_1_ideal_all_shared_le_boundG (hinj : Function.Injective yb)
    (hn : vp.params.n = 128) (hw : vp.params.w = 16) (hV1 : Complexity.Vsf vp.params = 497)
    (hV2 : Slhdsa.Vsl vp.params = 2741) (hp : 0 < Grinding.pSum vp.params)
    (heps : Grinding.epsGc vp.params < 1 / 2 ^ 994)
    (hWsf : SfWordsFit vp.params) (hWsl : SlWordsFit vp.params.slParams)
    (hlsf : vp.params.lsf ≤ 2 ^ 32)
    (hab : SLHDSA.Security.ApprovedAddressBounds vp.params.slParams) (hlsf2 : vp.params.lsf ≠ 2)
    (hK : Fintype.card K = 2 ^ 128) (hcard : Fintype.card Yt = 2 ^ 128)
    (hdig : Fintype.card Dg = 2 ^ 256) (henc : enc.Injective) (hfit : MsgFits K Yt Dg MB yb Msg enc)
    {dspr : ℕ → ℝ≥0∞} (hconj : Games.DsprConj K Yt Dg MB yb dspr)
    (hdspr : ∀ q : ℕ, dspr q ≤ ENNReal.ofReal (Concrete.dsprRow q))
    (hh : vp.sl.params.h = 45) (hk : vp.sl.params.k = 10) (ha : vp.sl.params.a = 13)
    (hqsl : qsl ≤ 2 ^ 40) (hqh : qh ≤ ξ)
    (A : SharedForger K Yt Dg MB yb Msg qs qsl qh L ξ) :
    trueSuccA enc A.pack ≤ ENNReal.ofReal (Extend.boundG ξ) := by
  have hc : Fintype.card Yt = 2 ^ vp.params.n := by rw [hn, hcard]
  have hd : Fintype.card Dg ≤ 2 ^ (2 * vp.params.n) := by rw [hn, hdig]
  rw [← A.relaxSl_game enc hqsl]
  refine (theorem_4_1_ideal_all_shared enc hinj hc hd hp henc hfit hWsf hWsl hlsf hab hlsf2
    hconj (A.relaxSl hqsl) (A.relaxSl hqsl).seedCap).trans ?_
  unfold sharedEstimate
  dsimp only
  rw [hh,hk,ha]
  simp only [hK,hcard,hdig,hw,hV1,hV2,Nat.cast_pow,Nat.cast_ofNat]
  apply Extend.idealBound_add_le_boundG hqh (by omega) _ _ (ENNReal.ofReal_le_ofReal heps.le)
  · exact ENNReal.ofReal_le_ofReal (Concrete.itsrSl_mono (show ξ ≤ ξ + 1 by omega))
  · simpa only [Nat.cast_add,Nat.cast_ofNat] using hdspr (ξ + 2741)

end ShrincsSecurity.Ideal

end SharedBoundsSection

/-! ## The R1 cutoff and winning-run results -/
section R1TransferSection

open OracleComp OracleSpec ENNReal
open scoped Classical
namespace ShrincsSecurity.Ideal
open Scheme Shrincs Complexity Shared
open SLHDSA (Bytes)
set_option linter.constructorNameAsVariable false
set_option maxRecDepth 8192
set_option maxHeartbeats 1200000

variable {vp : ValidatedParams} {K Yt Dg : Type} {MB : ℕ}
  [Inhabited Yt] [Inhabited Dg] {yb : Yt → Bytes vp.params.slParams.n} {Msg : Type}

local notation "I" => idealPr vp.params K Yt Dg MB yb
local notation "D₁" => A1Spec K Yt Dg MB yb Msg
local notation "D₂" => A2Spec K Yt Dg MB yb Msg
local notation "OutA" => Msg × Shrincs.Sig I
local notation "T₁" => List (OracleSpec.Domain D₁)
local notation "T₂" => List (OracleSpec.Domain D₂)

namespace Faithful
local notation "St₁" => ASt (vp := vp) K Yt Dg MB Msg
local notation "St₂" => BigStA K Yt Dg MB yb Msg
local notation "Key" => Shrincs.PK I × Shrincs.SK I × ℕ
local notation "View" => K × Yt × Yt
local notation "Hand" => QueryImpl D₂ (StateT (St₁) (OracleComp (ISpec K Yt Dg MB yb Msg)))
local notation "RecA" => Bool × Structure × T₁ × T₂

open TweakableHash

/-- The largest of the five per-function totals over both phases.
    Fees for distinct functions are not summed into a global budget. -/
def work (z : RecA) : ℕ :=
  let ts := z.2.2.1
  let us := z.2.2.2
  max (cost (IsA1Th K Yt Dg MB yb Msg) ts + cost (IsA2Th K Yt Dg MB yb Msg) us)
  (max (cost (IsA1Hsl K Yt Dg MB yb Msg) ts + cost (IsA2Hsl K Yt Dg MB yb Msg) us)
  (max (cost (IsA1Sro K Yt Dg MB yb Msg) ts + cost (IsA2Sro K Yt Dg MB yb Msg) us)
  (max (cost (IsA1Prf K Yt Dg MB yb Msg) ts + cost (IsA2Prf K Yt Dg MB yb Msg) us)
       (cost (IsA1PrfMsg K Yt Dg MB yb Msg) ts + cost (IsA2PrfMsg K Yt Dg MB yb Msg) us))))

def regular (z : RecA) : Prop :=
  z.2.1.tag < 2 ^ 32 ∧ cost (IsA2SlSign K Yt Dg MB yb Msg) z.2.2.2 ≤ 2 ^ 40

def affordable (ξ : ℕ) (z : RecA) : Prop := regular z ∧ work z ≤ ξ

def standardCaps (ξ m : ℕ) : Caps := ⟨m,2^40,ξ,m,ξ,3*ξ⟩

def auxiliary (z : RecA) : ℕ :=
  max z.2.1.anchors.card (cost (IsA2Sign K Yt Dg MB yb Msg) z.2.2.2)

theorem standard_iff (ξ m : ℕ) (z : RecA) (h : auxiliary z ≤ m) :
    totals (standardCaps ξ m) z ↔ affordable ξ z := by
  simp only [auxiliary, totals, shapeOK, standardCaps, affordable, regular, work,
    SharedForger.seedCost, max_le_iff] at h ⊢
  omega

variable [Fintype K] [DecidableEq K] [SampleableType K]
  [Fintype Yt] [DecidableEq Yt] [SampleableType Yt]
  [Fintype Dg] [DecidableEq Dg] [SampleableType Dg] [DecidableEq Msg] (enc : MsgEnc Msg)

variable (A : Raw K Yt Dg MB yb Msg) (ξ : ℕ)

/-- All programs are terminating oracle trees. After the actual oracle
    interpretations, the remaining uniform draws have finite reply sets. -/
theorem aux_bound :
    ∃ m : ℕ, ∀ z ∈ support (inspect enc A), auxiliary z ≤ m := by
  obtain ⟨m,hm⟩ := ((support_finite (inspect enc A)).image auxiliary).bddAbove
  exact ⟨m,fun z hz => hm ⟨z,hz,rfl⟩⟩

/-- Only the joint probability of winning outside the specified class. -/
noncomputable def outside :=
  Pr{let z ← inspect enc A}[z.1 = true ∧ ¬affordable ξ z]

def winners : Prop := ∀ z ∈ support (inspect enc A), z.1 = true → affordable ξ z

theorem outside_eq_zero_iff : outside enc A ξ = 0 ↔ winners enc A ξ := by
  rw [outside, prEvent_eq_zero_iff]
  exact ⟨fun h z hz hw => by_contra fun hn => h z hz ⟨hw,hn⟩,
    fun h z hz bad => bad.2 (h z hz bad.1)⟩

theorem outside_eq (m : ℕ) (h : ∀ z ∈ support (inspect enc A), auxiliary z ≤ m) :
    outside enc A ξ = excess enc (standardCaps ξ m) A := by
  apply prEvent_congr_of_support
  intro z hz
  exact and_congr_right fun _ => not_congr (standard_iff ξ m z (h z hz)).symm

variable [Fintype Msg] [Nontrivial Msg]
variable (hinj : Function.Injective yb)
    (hn : vp.params.n = 128) (hw : vp.params.w = 16) (hv : Complexity.Vsf vp.params = 497)
    (hu : Slhdsa.Vsl vp.params = 2741) (hp : 0 < Grinding.pSum vp.params)
    (hgc : Grinding.epsGc vp.params < 1 / 2 ^ 994)
    (hs : SfWordsFit vp.params) (ht : SlWordsFit vp.params.slParams)
    (hl : vp.params.lsf ≤ 2 ^ 32)
    (ha : SLHDSA.Security.ApprovedAddressBounds vp.params.slParams) (hn2 : vp.params.lsf ≠ 2)
    (hK : Fintype.card K = 2 ^ 128) (hY : Fintype.card Yt = 2 ^ 128)
    (hD : Fintype.card Dg = 2 ^ 256) (he : enc.Injective) (hf : MsgFits K Yt Dg MB yb Msg enc)
    (hh : vp.sl.params.h = 45) (hk : vp.sl.params.k = 10) (hwid : vp.sl.params.a = 13)

include hinj hn hw hv hu hp hgc hs ht hl ha hn2 hK hY hD he hf hh hk hwid

/-- The R1-only cutoff result. Its collection-game premise can be
    discharged separately. A losing run costs no part of the correction. -/
theorem r1_cutoff {δ : ℕ → ℝ≥0∞}
    (collection : Games.DsprConj K Yt Dg MB yb δ)
    (rate : ∀ n : ℕ, δ n ≤ ENNReal.ofReal (Concrete.dsprRow n)) :
    success enc A ≤ ENNReal.ofReal (Extend.boundG ξ) + outside enc A ξ := by
  obtain ⟨m,hm⟩ := aux_bound enc A
  rw [outside_eq enc A ξ m hm]
  apply transfer enc (standardCaps ξ m) A
  intro guarded _
  exact theorem_4_1_ideal_all_shared_le_boundG enc hinj hn hw hv hu hp hgc hs ht hl ha hn2
    hK hY hD he hf collection rate hh hk hwid le_rfl le_rfl guarded

theorem r1_winners {δ : ℕ → ℝ≥0∞}
    (collection : Games.DsprConj K Yt Dg MB yb δ)
    (rate : ∀ n : ℕ, δ n ≤ ENNReal.ofReal (Concrete.dsprRow n))
    (fits : winners enc A ξ) :
    success enc A ≤ ENNReal.ofReal (Extend.boundG ξ) := by
  have h := r1_cutoff enc A ξ hinj hn hw hv hu hp hgc hs ht hl ha hn2 hK hY hD he hf hh hk hwid collection rate
  rwa [(outside_eq_zero_iff enc A ξ).mpr fits,add_zero] at h

end Faithful
end ShrincsSecurity.Ideal

end R1TransferSection

/-! ## Audit -/
open ShrincsSecurity.Ideal
#print axioms Shared.support_iff_path
#print axioms Shared.limit_iff
#print axioms Shared.Limit.sum
#print axioms SharedForger.ofFixed_game
#print axioms SharedForger.path_of_simulation
#print axioms SharedForger.logs
#print axioms SharedForger.comparison
#print axioms SharedForger.same_session
#print axioms theorem_4_1_ideal_all_shared
#print axioms theorem_4_1_ideal_all_shared_le_boundG
#print axioms Shared.cut_route
#print axioms Shared.cut_bound
#print axioms Shared.erase_record
#print axioms Shared.cut_exact
#print axioms Faithful.normalize
#print axioms Faithful.normalize_seed
#print axioms Faithful.game_eq
#print axioms Faithful.erase_inspect
#print axioms Faithful.reject_loses
#print axioms Faithful.paid_eq_normalized
#print axioms Faithful.within_iff_totals
#print axioms Faithful.excess_zero_iff
#print axioms Faithful.decomposition
#print axioms Faithful.lossless_iff
#print axioms Faithful.transfer
#print axioms Faithful.aux_bound
#print axioms Shared.postpone
#print axioms Faithful.visible
#print axioms Faithful.hidden
#print axioms Faithful.one_draw
#print axioms Faithful.after_le
#print axioms Faithful.session_eq
#print axioms Faithful.compare_from_logs
#print axioms SharedForger.onlySecond
#print axioms Faithful.r1_cutoff
#print axioms Faithful.r1_winners
