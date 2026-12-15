/-
SPDX-License-Identifier: MIT
Original work for shrincs.review, TASK-038015 (proof-new), record PRF-000014.
Depends only on Mathlib (Apache-2.0); references PIN-R4-sa-lean-1 strictly by
module and declaration identifier, copying no CC-BY-4.0 source text.
-/
import Mathlib.Data.Finset.Card
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Fintype.Pi
import Mathlib.Analysis.Real.Sqrt
import Mathlib.LinearAlgebra.UnitaryGroup
import Mathlib.Probability.ProbabilityMassFunction.Constructions
import Mathlib.Probability.ProbabilityMassFunction.Monad
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

set_option autoImplicit false
set_option relaxedAutoImplicit false

/-!
# Verification of Track 1 §4.1 Formalization Repairs for `PIN-R4-sa-lean-1`

This original MIT-licensed Lean 4 review module machine-checks the five formalization repairs
proposed for `PIN-R4-sa-lean-1` (`kevaundray/SHRINCS-Security-Analysis` at commit
`70b8733c0252f4f1df34dd5baac0a09eeeb37034`) in `TASK-038015`:

1. **`Part1_OptRand`**: `StatelessRandMode.deterministic` (`opt_rand = pk_seed`) through
   cached `PRF_msg` (`Shrincs.Claim412`, `Shrincs.CachedPRF`) and `B_itsr` memoization
   (`Slhdsa.PostPrf.slToItsrImpl`, `Shrincs.Claim416`), together with the explicit
   simulation-failure witness when `B_itsr` is unmemoized on repeated `(ctx, M)` queries.
2. **`Part2_TreeValid64AndBudgets`**: `TreeValid64`-guarded Stage-1 FXMSS precomputation
   (`Slhdsa.Bridge.sfPrecompM`, `Shrincs.Model.Forger`), Stage-1 `O_coll` routing of
   `slKeygen`'s `269,823` tweakable-hash queries (`Complexity.SfTable`,
   `Evidence.CollectionBudgets.qkg_shrincs`), and `StateT` query-bound lifting with tight
   `(w - 1)` chain accounting for `Complexity.Slhdsa.buildHybTreeM`.
3. **`Part3_Adrs22Injectivity`**: Concrete 22-byte big-endian compressed `ADRS^c` injectivity
   `adrs22_injective_on_treeValid64` across arbitrary prefix-free `TreeValid64` structures
   (including the `hsf = 255 / depth = 255 / height = 0` boundary and sharpness at `hsf = 257`),
   anchor/internal 9-byte prefix disjointness, and 10-byte `WotsCGrind` prefix disjointness.
4. **`Part4_DynDIReproProg`**: Dynamic remaining-budget `DynDIReproProg (R rem : ℕ)` replacing
   static `Fin (R + 1) → ℕ` schedules in `Undetectability.Quantum.ReproQrom.DIReproProg`,
   eliminating duplicate `doRepro = false` fidelity penalties, separating adaptive vs. static
   schedules (`FND-005994`), and deriving the Bernoulli fidelity-to-probability bound.
5. **`Part5_GameARawEpsGc`**: Unbounded `List UInt8` byte-table framing injectivity (eliminating
   `Ideal.Primitives.encL` truncation collisions) and the unpatched `gameA_raw → gameA`
   statistical coupling bound `≤ epsGc` (`Ideal.Extend.All.Game.gameA`, `FND-004661`),
   including sub-probability (`Option Bool`) coupling.
-/

namespace ShrincsReview.Track1Repairs

/-! ## Part 1: Deterministic `opt_rand = pk_seed`, `cacheM`, and `B_itsr` memoization -/

namespace Part1_OptRand

/-- Uniform `PMF` over a nonempty finite type `Y`. -/
noncomputable def unifPMF (Y : Type) [Fintype Y] [Nonempty Y] : PMF Y :=
  PMF.ofFintype (fun _ => (Fintype.card Y : ENNReal)⁻¹) (by
    rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
    exact ENNReal.mul_inv_cancel (Nat.cast_ne_zero.mpr Fintype.card_ne_zero)
      (ENNReal.natCast_ne_top _))

theorem unifPMF_apply {Y : Type} [Fintype Y] [Nonempty Y] (y : Y) :
    unifPMF Y y = (Fintype.card Y : ENNReal)⁻¹ := rfl

/-- Hedged (`opt_rand ←$ Y`) vs. deterministic (`opt_rand = pk_seed`) stateless signing mode. -/
inductive StatelessRandMode (Y : Type) where
  | hedged
  | deterministic (pkSeed : Y)
deriving DecidableEq, Repr

/-- Key-value lookup cache for lazy randomizer sampling and `B_itsr` memoization. -/
abbrev Cache (K V : Type) := K → Option V

/-- Empty cache. -/
def Cache.empty {K V : Type} : Cache K V := fun _ => none

/-- Pointwise cache update. -/
def Cache.put {K V : Type} [DecidableEq K] (c : Cache K V) (k : K) (v : V) : Cache K V :=
  fun k' => if k' = k then some v else c k'

theorem Cache.put_self {K V : Type} [DecidableEq K] (c : Cache K V) (k : K) (v : V) :
    c.put k v k = some v := by
  simp [Cache.put]

theorem Cache.put_ne {K V : Type} [DecidableEq K] (c : Cache K V) {k k' : K} (v : V)
    (h : k' ≠ k) : c.put k v k' = c k' := by
  simp [Cache.put, h]

/-- An adaptive stateless signing-oracle adversary issuing signing queries on encoded messages `M`. -/
inductive SignProg (M Sig Out : Type) where
  | ret (out : Out) : SignProg M Sig Out
  | sign (m : M) (cont : Sig → SignProg M Sig Out) : SignProg M Sig Out

/-- Worst-case signing-query count bound predicate on `SignProg`. -/
def SignProg.HasQueryBound {M Sig Out : Type} : SignProg M Sig Out → ℕ → Prop
  | .ret _, _ => True
  | .sign _ _, 0 => False
  | .sign _ cont, q + 1 => ∀ s, (cont s).HasQueryBound q

/-- Distribution of `opt_rand` under `StatelessRandMode`. -/
noncomputable def optRandDist {Y : Type} [Fintype Y] [Nonempty Y] :
    StatelessRandMode Y → PMF Y
  | .hedged => unifPMF Y
  | .deterministic pkSeed => PMF.pure pkSeed

/-- Direct evaluation in the real world against a deterministic `PRF_msg` function `F`. -/
noncomputable def evalDirectPRF {M Y Sig Out : Type} [Fintype Y] [Nonempty Y]
    (F : Y × M → Y) (mode : StatelessRandMode Y) (signDet : M → Y → Sig) :
    SignProg M Sig Out → PMF Out
  | .ret out => PMF.pure out
  | .sign m cont =>
      (optRandDist mode).bind fun optRand =>
        evalDirectPRF F mode signDet (cont (signDet m (F (optRand, m))))

/-- Cached evaluation in the real world (`cacheM` wrapper around `F`). -/
noncomputable def evalCachedPRF {M Y Sig Out : Type} [Fintype Y] [Nonempty Y]
    [DecidableEq Y] [DecidableEq M]
    (F : Y × M → Y) (mode : StatelessRandMode Y) (signDet : M → Y → Sig) :
    SignProg M Sig Out → Cache (Y × M) Y → PMF Out
  | .ret out, _ => PMF.pure out
  | .sign m cont, c =>
      (optRandDist mode).bind fun optRand =>
        match c (optRand, m) with
        | some R => evalCachedPRF F mode signDet (cont (signDet m R)) c
        | none =>
            let R := F (optRand, m)
            evalCachedPRF F mode signDet (cont (signDet m R)) (c.put (optRand, m) R)

/-- **Repair 1a (`Claim 4.12` / `CachedPRF`)**: wrapping a deterministic `PRF_msg` oracle `F` in
a lazy cache leaves the adversary's output distribution identical for both `hedged` and
`deterministic pkSeed` modes, for every consistent initial cache `c`. -/
theorem cached_prf_real_eq {M Y Sig Out : Type} [Fintype Y] [Nonempty Y]
    [DecidableEq Y] [DecidableEq M]
    (F : Y × M → Y) (mode : StatelessRandMode Y) (signDet : M → Y → Sig) :
    ∀ (p : SignProg M Sig Out) (c : Cache (Y × M) Y),
      (∀ k v, c k = some v → v = F k) →
      evalCachedPRF F mode signDet p c = evalDirectPRF F mode signDet p := by
  intro p
  induction p with
  | ret out =>
      intro c _
      rfl
  | sign m cont ih =>
      intro c hc
      simp only [evalCachedPRF, evalDirectPRF]
      congr 1
      funext optRand
      cases h : c (optRand, m) with
      | some R =>
          have hR : R = F (optRand, m) := hc (optRand, m) R h
          rw [hR]
          exact ih (signDet m (F (optRand, m))) c hc
      | none =>
          refine ih (signDet m (F (optRand, m))) (c.put (optRand, m) (F (optRand, m))) ?_
          intro k v hv
          by_cases hk : k = (optRand, m)
          · subst hk
            simp only [Cache.put_self, Option.some.injEq] at hv
            exact hv.symm
          · rw [Cache.put_ne c _ hk] at hv
            exact hc k v hv

/-- `GAME.2` ideal lazy-randomizer evaluation (after replacing `PRF_msg` by a lazy random
function). -/
noncomputable def evalGame2 {M Y Sig Out : Type} [Fintype Y] [Nonempty Y]
    [DecidableEq Y] [DecidableEq M]
    (mode : StatelessRandMode Y) (signDet : M → Y → Sig) :
    SignProg M Sig Out → Cache (Y × M) Y → PMF Out
  | .ret out, _ => PMF.pure out
  | .sign m cont, c =>
      (optRandDist mode).bind fun optRand =>
        match c (optRand, m) with
        | some R => evalGame2 mode signDet (cont (signDet m R)) c
        | none =>
            (unifPMF Y).bind fun R =>
              evalGame2 mode signDet (cont (signDet m R)) (c.put (optRand, m) R)

/-- Memoized `B_itsr` simulator (`Slhdsa.PostPrf.slToItsrImpl` generalized by `StatelessRandMode`):
caches `(optRand, m) ↦ R` locally and only calls the `ITSR` challenge oracle (logging `(R, m)`
and incrementing the challenge query counter) on cache misses. -/
noncomputable def evalMemoItsr {M Y Sig Out : Type} [Fintype Y] [Nonempty Y]
    [DecidableEq Y] [DecidableEq M]
    (mode : StatelessRandMode Y) (signDet : M → Y → Sig) :
    SignProg M Sig Out → Cache (Y × M) Y → List (Y × M) → PMF (Out × List (Y × M))
  | .ret out, _, log => PMF.pure (out, log)
  | .sign m cont, rc, log =>
      (optRandDist mode).bind fun optRand =>
        match rc (optRand, m) with
        | some R => evalMemoItsr mode signDet (cont (signDet m R)) rc log
        | none =>
            (unifPMF Y).bind fun R =>
              evalMemoItsr mode signDet (cont (signDet m R)) (rc.put (optRand, m) R) ((R, m) :: log)

/-- Unmemoized `B_itsr` simulator: calls the `ITSR` challenge oracle fresh on every signing query
without caching `(optRand, m)`. -/
noncomputable def evalUnmemoItsr {M Y Sig Out : Type} [Fintype Y] [Nonempty Y]
    (signDet : M → Y → Sig) :
    SignProg M Sig Out → List (Y × M) → PMF (Out × List (Y × M))
  | .ret out, log => PMF.pure (out, log)
  | .sign m cont, log =>
      (unifPMF Y).bind fun R =>
        evalUnmemoItsr signDet (cont (signDet m R)) ((R, m) :: log)

/-- **Repair 1b (Exact zero-loss `GAME.2 ↔ B_itsr` simulation coupling)**: for both `hedged`
and `deterministic pkSeed` modes, the memoized `B_itsr` reduction produces the exact same output
distribution as `GAME.2`, with zero statistical or birthday loss. -/
theorem memoized_B_itsr_dist_eq_game2 {M Y Sig Out : Type} [Fintype Y] [Nonempty Y]
    [DecidableEq Y] [DecidableEq M]
    (mode : StatelessRandMode Y) (signDet : M → Y → Sig) :
    ∀ (p : SignProg M Sig Out) (rc : Cache (Y × M) Y) (log : List (Y × M)),
      (evalMemoItsr mode signDet p rc log).map Prod.fst = evalGame2 mode signDet p rc := by
  intro p
  induction p with
  | ret out =>
      intro rc log
      exact PMF.pure_map Prod.fst (out, log)
  | sign m cont ih =>
      intro rc log
      simp only [evalMemoItsr, evalGame2, PMF.map_bind]
      congr 1
      funext optRand
      cases h : rc (optRand, m) with
      | some R =>
          exact ih (signDet m R) rc log
      | none =>
          simp only [PMF.map_bind]
          congr 1
          funext R
          exact ih (signDet m R) (rc.put (optRand, m) R) ((R, m) :: log)

/-- **Repair 1c (ITSR challenge-slot conservation)**: if `p` makes at most `q` signing queries,
every execution in the support of `evalMemoItsr` adds at most `q` entries to the ITSR challenge
log. -/
theorem memoized_B_itsr_query_bound {M Y Sig Out : Type} [Fintype Y] [Nonempty Y]
    [DecidableEq Y] [DecidableEq M]
    (mode : StatelessRandMode Y) (signDet : M → Y → Sig) :
    ∀ (p : SignProg M Sig Out) (q : ℕ) (rc : Cache (Y × M) Y) (log : List (Y × M)),
      p.HasQueryBound q →
      ∀ x ∈ (evalMemoItsr mode signDet p rc log).support,
        x.2.length ≤ log.length + q := by
  intro p
  induction p with
  | ret out =>
      intro q rc log _ x hx
      simp only [evalMemoItsr, PMF.support_pure, Set.mem_singleton_iff] at hx
      subst hx
      simp
  | sign m cont ih =>
      intro q rc log hq x hx
      cases q with
      | zero => exact False.elim hq
      | succ q' =>
          simp only [evalMemoItsr, PMF.support_bind, Set.mem_iUnion] at hx
          obtain ⟨optRand, _, hx⟩ := hx
          cases h : rc (optRand, m) with
          | some R =>
              rw [h] at hx
              have hlen := ih (signDet m R) q' rc log (hq (signDet m R)) x hx
              omega
          | none =>
              rw [h] at hx
              simp only [PMF.support_bind, Set.mem_iUnion] at hx
              obtain ⟨R, _, hx⟩ := hx
              have hlen := ih (signDet m R) q' (rc.put (optRand, m) R) ((R, m) :: log)
                (hq (signDet m R)) x hx
              simp only [List.length_cons] at hlen
              omega

/-- **Repair 1d (Log coverage invariant)**: if an entry `e` is already in `log`, every execution
in the support of `evalMemoItsr` preserves `e ∈ x.2`. -/
theorem memoized_B_itsr_log_monotone {M Y Sig Out : Type} [Fintype Y] [Nonempty Y]
    [DecidableEq Y] [DecidableEq M]
    (mode : StatelessRandMode Y) (signDet : M → Y → Sig) :
    ∀ (p : SignProg M Sig Out) (rc : Cache (Y × M) Y) (log : List (Y × M))
      (e : Y × M), e ∈ log →
      ∀ x ∈ (evalMemoItsr mode signDet p rc log).support, e ∈ x.2 := by
  intro p
  induction p with
  | ret out =>
      intro rc log e he x hx
      simp only [evalMemoItsr, PMF.support_pure, Set.mem_singleton_iff] at hx
      subst hx
      exact he
  | sign m cont ih =>
      intro rc log e he x hx
      simp only [evalMemoItsr, PMF.support_bind, Set.mem_iUnion] at hx
      obtain ⟨optRand, _, hx⟩ := hx
      cases h : rc (optRand, m) with
      | some R =>
          rw [h] at hx
          exact ih (signDet m R) rc log e he x hx
      | none =>
          rw [h] at hx
          simp only [PMF.support_bind, Set.mem_iUnion] at hx
          obtain ⟨R, _, hx⟩ := hx
          exact ih (signDet m R) (rc.put (optRand, m) R) ((R, m) :: log) e
            (List.mem_cons_of_mem _ he) x hx

/-- Concrete two-query distinguishing adversary repeating the same encoded message `m₀` twice
and testing whether both returned signatures match. -/
def repeatQueryAdv {M Sig : Type} [DecidableEq Sig] (m₀ : M) : SignProg M Sig Bool :=
  .sign m₀ fun σ₁ => .sign m₀ fun σ₂ => .ret (decide (σ₁ = σ₂))

/-- **Repair 1e (Repeated deterministic query uses exactly 1 ITSR slot and matches with prob 1)**:
Under `StatelessRandMode.deterministic pkSeed`, running `repeatQueryAdv m₀` under memoized
`B_itsr` returns `(true, [(R, m₀)])` on every path (so 2 signing queries consume only 1 ITSR
challenge slot and output identical signatures with probability `1`). -/
theorem det_repeat_reuses_cached_R {M Y Sig : Type} [Fintype Y] [Nonempty Y]
    [DecidableEq Y] [DecidableEq M] [DecidableEq Sig]
    (pkSeed : Y) (signDet : M → Y → Sig) (m₀ : M) :
    ((evalMemoItsr (.deterministic pkSeed) signDet (repeatQueryAdv m₀) Cache.empty []).map
      Prod.fst) true = 1 ∧
    ∀ x ∈ (evalMemoItsr (.deterministic pkSeed) signDet (repeatQueryAdv m₀) Cache.empty []).support,
      x.1 = true ∧ x.2.length = 1 := by
  have hrun :
      evalMemoItsr (.deterministic pkSeed) signDet (repeatQueryAdv m₀) Cache.empty [] =
        (unifPMF Y).map (fun R => (true, [(R, m₀)])) := by
    simp only [repeatQueryAdv, evalMemoItsr, optRandDist, Cache.empty, PMF.pure_bind,
      Cache.put_self, decide_true, PMF.map]
    rfl
  constructor
  · rw [hrun, PMF.map_comp]
    have hconst : (Prod.fst ∘ fun R : Y => (true, [(R, m₀)])) = fun _ => true := rfl
    rw [hconst, PMF.map_apply]
    simp only [ite_true]
    exact (unifPMF Y).tsum_coe
  · intro x hx
    rw [hrun, PMF.support_map] at hx
    obtain ⟨R, _, rfl⟩ := hx
    exact ⟨rfl, rfl⟩

/-- **Necessity of `B_itsr` memoization (Obstruction for unmemoized `B_itsr`)**:
Without caching `(pkSeed, m) ↦ R`, repeating `m₀` twice in `evalUnmemoItsr` draws two independent
uniform randomizers `R₁, R₂ ←$ Y`. Whenever `signDet m₀` is injective in `R` and `|Y| ≥ 2`, the
output probability of `true` drops from `1` (in `GAME.2` and memoized `B_itsr`) to `1 / |Y|`,
giving a distinguishing gap `1 - 1 / |Y| ≥ 1 / 2`. -/
theorem unmemoized_B_itsr_breaks_det_simulation {M Y Sig : Type} [Fintype Y] [Nonempty Y]
    [DecidableEq Y] [DecidableEq M] [DecidableEq Sig]
    (pkSeed : Y) (signDet : M → Y → Sig) (m₀ : M)
    (hinj : Function.Injective (signDet m₀)) (hcard : 2 ≤ Fintype.card Y) :
    (evalGame2 (.deterministic pkSeed) signDet (repeatQueryAdv m₀) Cache.empty) true = 1 ∧
    ((evalUnmemoItsr signDet (repeatQueryAdv m₀) []).map Prod.fst) true =
      (Fintype.card Y : ENNReal)⁻¹ ∧
    (1 : ℝ) / 2 ≤ (1 : ℝ) - ((Fintype.card Y : ℝ))⁻¹ := by
  have hgame2 :
      (evalGame2 (.deterministic pkSeed) signDet (repeatQueryAdv m₀) Cache.empty) true = 1 := by
    rw [← memoized_B_itsr_dist_eq_game2 (.deterministic pkSeed) signDet (repeatQueryAdv m₀)
      Cache.empty []]
    exact (det_repeat_reuses_cached_R pkSeed signDet m₀).1
  have hunmemo :
      ((evalUnmemoItsr signDet (repeatQueryAdv m₀) []).map Prod.fst) true =
        (Fintype.card Y : ENNReal)⁻¹ := by
    simp only [repeatQueryAdv, evalUnmemoItsr, PMF.map_bind, PMF.pure_map, PMF.bind_apply,
      unifPMF_apply]
    have hinner : ∀ R₁ : Y,
        ∑' R₂ : Y, (Fintype.card Y : ENNReal)⁻¹ *
          (PMF.pure (decide (signDet m₀ R₁ = signDet m₀ R₂))) true =
          (Fintype.card Y : ENNReal)⁻¹ := by
      intro R₁
      have heq : ∀ R₂ : Y,
          (PMF.pure (decide (signDet m₀ R₁ = signDet m₀ R₂))) true =
            if R₂ = R₁ then 1 else 0 := by
        intro R₂
        rw [PMF.pure_apply]
        by_cases hR : R₂ = R₁
        · subst hR; simp
        · have hne : signDet m₀ R₁ ≠ signDet m₀ R₂ := fun h => hR (hinj h).symm
          simp [hR, hne]
      simp_rw [heq, mul_ite, mul_one, mul_zero, tsum_ite_eq]
    simp_rw [hinner]
    rw [tsum_fintype, Finset.sum_const, Finset.card_univ, nsmul_eq_mul, ← mul_assoc]
    have hne0 : (Fintype.card Y : ENNReal) ≠ 0 := Nat.cast_ne_zero.mpr (by omega)
    have hnetop : (Fintype.card Y : ENNReal) ≠ ⊤ := ENNReal.natCast_ne_top _
    rw [ENNReal.mul_inv_cancel hne0 hnetop, one_mul]
  refine ⟨hgame2, hunmemo, ?_⟩
  have hY : (2 : ℝ) ≤ (Fintype.card Y : ℝ) := by exact_mod_cast hcard
  have hinv : ((Fintype.card Y : ℝ))⁻¹ ≤ (1 : ℝ) / 2 := by
    rw [one_div]
    exact inv_anti₀ (by norm_num) hY
  linarith

end Part1_OptRand

/-! ## Part 2: `TreeValid64`, Stage-1 `O_coll` routing of `slKeygen`, and `StateT` lifting -/

namespace Part2_TreeValid64AndBudgets

/-- Position `(depth, idx)` in the imaginary complete binary tree (`δ = hsf - z`). -/
@[ext] structure Node where
  depth : ℕ
  idx : ℕ
deriving DecidableEq, Repr

namespace Node

def root : Node := ⟨0, 0⟩
def parent (v : Node) : Node := ⟨v.depth - 1, v.idx / 2⟩
def child (v : Node) (b : Bool) : Node := ⟨v.depth + 1, 2 * v.idx + b.toNat⟩

theorem parent_child (v : Node) (b : Bool) : (v.child b).parent = v := by
  ext
  · simp [child, parent]
  · cases b <;> simp [child, parent]
    omega

theorem child_parent {v : Node} (hd : 0 < v.depth) : v.parent.child (v.idx % 2 == 1) = v := by
  ext
  · simp only [child, parent]; omega
  · rcases Nat.mod_two_eq_zero_or_one v.idx with h | h <;> simp [child, parent, h] <;> omega

theorem child_injective {v w : Node} {b c : Bool} (h : v.child b = w.child c) :
    v = w ∧ b = c := by
  simp only [child, Node.mk.injEq] at h
  cases b <;> cases c <;> simp only [Bool.toNat_false, Bool.toNat_true] at h <;>
    first
    | exact ⟨Node.ext (by omega) (by omega), rfl⟩
    | omega

end Node

/-- An FXMSS tree structure (anchors `A` and internal nodes `I`). -/
structure FxStruct where
  anchors : Finset Node
  internal : Finset Node
deriving DecidableEq

def FxStruct.nodes (S : FxStruct) : Finset Node := S.anchors ∪ S.internal

/-- **`TreeValid64`**: full binary FXMSS structure embedded in the imaginary tree of height
`hsf ≤ 255` with all anchor indices fitting in 64 bits (`< 2^64`). -/
structure TreeValid64 (hsf : ℕ) (S : FxStruct) : Prop where
  hsf_le : hsf ≤ 255
  disjoint : Disjoint S.anchors S.internal
  root_mem : Node.root ∈ S.internal
  parent_mem : ∀ v ∈ S.nodes, v ≠ Node.root → 0 < v.depth ∧ v.parent ∈ S.internal
  child_mem : ∀ v ∈ S.internal, ∀ b : Bool, v.child b ∈ S.nodes
  anchor_depth_le : ∀ v ∈ S.anchors, v.depth ≤ hsf
  anchor_idx_lt : ∀ v ∈ S.anchors, v.idx < 2 ^ 64

/-- **Repair 2a (`|I| + 1 = |A|`)**: every `TreeValid64` structure is a full binary tree, so
`S.internal.card + 1 = S.anchors.card`. -/
theorem treeValid64_card_internal_succ {hsf : ℕ} {S : FxStruct} (hS : TreeValid64 hsf S) :
    S.internal.card + 1 = S.anchors.card := by
  have hbij : Finset.card (S.internal ×ˢ (Finset.univ : Finset Bool)) =
      Finset.card (S.nodes.erase Node.root) := by
    refine Finset.card_bij (fun p _ => p.1.child p.2) ?_ ?_ ?_
    · intro p hp
      rw [Finset.mem_product] at hp
      rw [Finset.mem_erase]
      refine ⟨?_, hS.child_mem p.1 hp.1 p.2⟩
      intro heq
      have h0 := congrArg Node.depth heq
      simp [Node.child, Node.root] at h0
    · intro p₁ _ p₂ _ heq
      obtain ⟨hv, hb⟩ := Node.child_injective heq
      exact Prod.ext hv hb
    · intro w hw
      rw [Finset.mem_erase] at hw
      obtain ⟨hd, hp⟩ := hS.parent_mem w hw.2 hw.1
      refine ⟨(w.parent, w.idx % 2 == 1), Finset.mem_product.mpr ⟨hp, Finset.mem_univ _⟩, ?_⟩
      exact Node.child_parent hd
  have hroot_nodes : Node.root ∈ S.nodes := Finset.mem_union_right _ hS.root_mem
  have herase : (S.nodes.erase Node.root).card + 1 = S.nodes.card :=
    Finset.card_erase_add_one hroot_nodes
  have hunion : S.nodes.card = S.anchors.card + S.internal.card :=
    Finset.card_union_of_disjoint hS.disjoint
  have hprod : (S.internal ×ˢ (Finset.univ : Finset Bool)).card = S.internal.card * 2 := by
    rw [Finset.card_product]
    rfl
  omega

/-- Every node in `S.nodes` has `v.idx < 2 ^ v.depth`. -/
theorem treeValid64_idx_lt_two_pow {hsf : ℕ} {S : FxStruct} (hS : TreeValid64 hsf S) :
    ∀ v ∈ S.nodes, v.idx < 2 ^ v.depth := by
  intro v hv
  induction hd : v.depth generalizing v with
  | zero =>
      by_cases hroot : v = Node.root
      · subst hroot; simp [Node.root]
      · have ⟨hpos, _⟩ := hS.parent_mem v hv hroot
        omega
  | succ d ih =>
      have hne : v ≠ Node.root := by
        intro hr; rw [hr] at hd; simp [Node.root] at hd
      obtain ⟨_, hp⟩ := hS.parent_mem v hv hne
      have hpar := ih v.parent (Finset.mem_union_right _ hp) (by simp [Node.parent, hd])
      simp only [Node.parent] at hpar
      rw [pow_succ']
      omega

/-- Every node of a `TreeValid64` structure has bounded depth (`v.depth < hsf` if internal,
`v.depth ≤ hsf` if anchor) and 64-bit index (`v.idx < 2 ^ 64`). -/
theorem treeValid64_node_bounds {hsf : ℕ} {S : FxStruct} (hS : TreeValid64 hsf S) :
    (∀ v ∈ S.internal, v.depth < hsf ∧ v.idx < 2 ^ 64) ∧
    (∀ v ∈ S.nodes, v.depth ≤ hsf ∧ v.idx < 2 ^ 64) := by
  have hmain : ∀ k (v : Node),
      (S.nodes.filter (fun u => v.depth < u.depth)).card = k →
      v ∈ S.nodes →
      (v ∈ S.internal → v.depth < hsf) ∧ v.depth ≤ hsf ∧ v.idx < 2 ^ 64 := by
    intro k
    induction k using Nat.strong_induction_on with
    | ind k ih =>
        intro v hk hv
        by_cases hint : v ∈ S.internal
        · have hc : v.child false ∈ S.nodes := hS.child_mem v hint false
          have hsub :
              S.nodes.filter (fun u => (v.child false).depth < u.depth) ⊂
                S.nodes.filter (fun u => v.depth < u.depth) := by
            rw [Finset.ssubset_iff_of_subset]
            · refine ⟨v.child false, Finset.mem_filter.mpr ⟨hc, by simp [Node.child]⟩, ?_⟩
              simp [Node.child]
            · intro u hu
              rw [Finset.mem_filter] at hu ⊢
              exact ⟨hu.1, by simp only [Node.child] at hu; omega⟩
          have hcard_lt : (S.nodes.filter (fun u => (v.child false).depth < u.depth)).card < k := by
            rw [← hk]
            exact Finset.card_lt_card hsub
          have ⟨_, hc_depth, hc_idx⟩ := ih _ hcard_lt (v.child false) rfl hc
          simp only [Node.child, Bool.toNat_false, add_zero] at hc_depth hc_idx
          exact ⟨fun _ => by omega, by omega, by omega⟩
        · have hanc : v ∈ S.anchors := by
            rcases Finset.mem_union.mp hv with ha | hi
            · exact ha
            · exact absurd hi hint
          exact ⟨fun hi => absurd hi hint, hS.anchor_depth_le v hanc, hS.anchor_idx_lt v hanc⟩
  refine ⟨?_, ?_⟩
  · intro v hv
    have ⟨h1, _, h3⟩ := hmain _ v rfl (Finset.mem_union_right _ hv)
    exact ⟨h1 hv, h3⟩
  · intro v hv
    have ⟨_, h2, h3⟩ := hmain _ v rfl hv
    exact ⟨h2, h3⟩

/-- Lightweight free monad of oracle queries for exact query-bound and `StateT` lifting proofs. -/
inductive QComp (ι : Type) (R : ι → Type) : Type → Type where
  | pure {α : Type} (a : α) : QComp ι R α
  | query {α : Type} (i : ι) (k : R i → QComp ι R α) : QComp ι R α

def QComp.bind {ι : Type} {R : ι → Type} {α β : Type} :
    QComp ι R α → (α → QComp ι R β) → QComp ι R β
  | .pure a, f => f a
  | .query i k, f => .query i fun r => QComp.bind (k r) f

instance {ι : Type} {R : ι → Type} : Monad (QComp ι R) where
  pure := QComp.pure
  bind := QComp.bind

/-- Single oracle call in `QComp`. -/
def QComp.call {ι : Type} {R : ι → Type} (i : ι) : QComp ι R (R i) :=
  .query i QComp.pure

/-- Worst-case total query bound on `QComp`. -/
def IsQBound {ι : Type} {R : ι → Type} {α : Type} : QComp ι R α → ℕ → Prop
  | .pure _, _ => True
  | .query _ _, 0 => False
  | .query _ k, n + 1 => ∀ r, IsQBound (k r) n

theorem isQBound_pure {ι : Type} {R : ι → Type} {α : Type} (a : α) (n : ℕ) :
    IsQBound (pure a : QComp ι R α) n := trivial

theorem isQBound_call {ι : Type} {R : ι → Type} (i : ι) :
    IsQBound (QComp.call (R := R) i) 1 := fun _ => trivial

theorem isQBound_mono {ι : Type} {R : ι → Type} {α : Type} :
    ∀ (c : QComp ι R α) {m n : ℕ}, IsQBound c m → m ≤ n → IsQBound c n
  | .pure _, _, _, _, _ => trivial
  | .query _ _, 0, _, h, _ => False.elim h
  | .query _ k, m + 1, 0, _, hle => by omega
  | .query _ k, m + 1, n + 1, h, hle => fun r => isQBound_mono (k r) (h r) (by omega)

theorem isQBound_bind {ι : Type} {R : ι → Type} {α β : Type} :
    ∀ (c : QComp ι R α) (f : α → QComp ι R β) {m n : ℕ},
      IsQBound c m → (∀ a, IsQBound (f a) n) → IsQBound (c >>= f) (m + n)
  | .pure a, f, m, n, _, hf => isQBound_mono (f a) (hf a) (Nat.le_add_left n m)
  | .query _ _, _, 0, _, hc, _ => False.elim hc
  | .query i k, f, m + 1, n, hc, hf => by
      rw [Nat.add_right_comm]
      intro r
      exact isQBound_bind (k r) f (hc r) hf

/-- **Repair 2b (`StateT` query-bound lifting)**: a query bound on `StateT σ (QComp ι R) α`
lifts seamlessly across `pure`, `bind`, `get`, `set`, `modify`, `lift`, and `List.foldlM`. -/
def StateTQBound {ι : Type} {R : ι → Type} {σ α : Type}
    (c : StateT σ (QComp ι R) α) (n : ℕ) : Prop :=
  ∀ s : σ, IsQBound (c.run s) n

theorem stateTQBound_pure {ι : Type} {R : ι → Type} {σ α : Type} (a : α) :
    StateTQBound (pure a : StateT σ (QComp ι R) α) 0 := fun _ => trivial

theorem stateTQBound_get {ι : Type} {R : ι → Type} {σ : Type} :
    StateTQBound (get : StateT σ (QComp ι R) σ) 0 := fun _ => trivial

theorem stateTQBound_set {ι : Type} {R : ι → Type} {σ : Type} (s' : σ) :
    StateTQBound (set s' : StateT σ (QComp ι R) PUnit) 0 := fun _ => trivial

theorem stateTQBound_lift {ι : Type} {R : ι → Type} {σ α : Type}
    {c : QComp ι R α} {n : ℕ} (hc : IsQBound c n) :
    StateTQBound (StateT.lift c : StateT σ (QComp ι R) α) n := by
  intro s
  have h : (StateT.lift c : StateT σ (QComp ι R) α).run s = c >>= fun a => pure (a, s) := rfl
  rw [h]
  exact isQBound_mono _ (isQBound_bind c (fun a => pure (a, s)) hc (fun a => isQBound_pure (a, s) 0))
    (by omega)

theorem stateTQBound_bind {ι : Type} {R : ι → Type} {σ α β : Type}
    {c : StateT σ (QComp ι R) α} {f : α → StateT σ (QComp ι R) β} {m n : ℕ}
    (hc : StateTQBound c m) (hf : ∀ a, StateTQBound (f a) n) :
    StateTQBound (c >>= f) (m + n) := by
  intro s
  have h : (c >>= f).run s = c.run s >>= fun p => (f p.1).run p.2 := rfl
  rw [h]
  exact isQBound_bind (c.run s) (fun p => (f p.1).run p.2) (hc s) (fun p => hf p.1 p.2)

theorem stateTQBound_mono {ι : Type} {R : ι → Type} {σ α : Type}
    {c : StateT σ (QComp ι R) α} {m n : ℕ} (hc : StateTQBound c m) (hle : m ≤ n) :
    StateTQBound c n :=
  fun s => isQBound_mono (c.run s) (hc s) hle

theorem stateTQBound_foldlM {ι : Type} {R : ι → Type} {σ α β : Type}
    (step : α → β → StateT σ (QComp ι R) α) (cost : ℕ)
    (hstep : ∀ a b, StateTQBound (step a b) cost) :
    ∀ (xs : List β) (init : α),
      StateTQBound (xs.foldlM step init) (xs.length * cost)
  | [], init => by
      simpa using stateTQBound_pure init
  | x :: xs, init => by
      simp only [List.foldlM_cons, List.length_cons]
      have h := stateTQBound_bind (hstep init x) (fun a' => stateTQBound_foldlM step cost hstep xs a')
      exact stateTQBound_mono h (by ring_nf; omega)

/-- **Repair 2c (`TreeValid64`-guarded Stage-1 FXMSS precomputation)**:
When Stage-1 precomputation checks `TreeValid64 hsf S ∧ S.anchors.card ≤ L`, invalid structures
consume `0` `O_coll` queries, while valid structures consume at most `L * anchorCost + (L - 1)`
queries (`|I| = |A| - 1 ≤ L - 1`). -/
noncomputable def guardedSfPrecompM {ι : Type} {R : ι → Type} {σ : Type}
    (hsf L : ℕ) (S : FxStruct)
    (anchorStep : Node → StateT σ (QComp ι R) PUnit)
    (internalStep : Node → StateT σ (QComp ι R) PUnit) :
    StateT σ (QComp ι R) Bool :=
  open Classical in
  if _h : TreeValid64 hsf S ∧ S.anchors.card ≤ L then do
    let _ ← S.anchors.toList.foldlM (fun _ v => anchorStep v) ()
    let _ ← S.internal.toList.foldlM (fun _ v => internalStep v) ()
    pure true
  else
    pure false

theorem guarded_sfPrecomp_queryBound {ι : Type} {R : ι → Type} {σ : Type}
    (hsf L anchorCost : ℕ) (S : FxStruct)
    (anchorStep : Node → StateT σ (QComp ι R) PUnit)
    (internalStep : Node → StateT σ (QComp ι R) PUnit)
    (hanc : ∀ v, StateTQBound (anchorStep v) anchorCost)
    (hint : ∀ v, StateTQBound (internalStep v) 1) :
    StateTQBound (guardedSfPrecompM hsf L S anchorStep internalStep)
      (L * anchorCost + (L - 1)) := by
  unfold guardedSfPrecompM
  split_ifs with h
  · obtain ⟨hValid, hCard⟩ := h
    have hI : S.internal.card + 1 = S.anchors.card := treeValid64_card_internal_succ hValid
    have h1 := stateTQBound_foldlM (fun _ v => anchorStep v) anchorCost
      (fun _ v => hanc v) S.anchors.toList ()
    have h2 := stateTQBound_foldlM (fun _ v => internalStep v) 1
      (fun _ v => hint v) S.internal.toList ()
    have h12 := stateTQBound_bind h1 (fun _ =>
      stateTQBound_bind h2 (fun _ => stateTQBound_pure true))
    refine stateTQBound_mono h12 ?_
    rw [Finset.length_toList, Finset.length_toList]
    have hmul : S.anchors.card * anchorCost ≤ L * anchorCost := Nat.mul_le_mul_right _ hCard
    omega
  · exact stateTQBound_mono (stateTQBound_pure false) (Nat.zero_le _)

/-- **Repair 2d (Stage-1 `O_coll` routing of `slKeygen`'s `269,823` tweakable-hash queries,
`FND-018244` & `Evidence.CollectionBudgets.qkg_shrincs`)**: exact SHRINCS top-layer XMSS
parameters (`hp = 9`, `lsl = 35`, `w = 16`). -/
def slKeygenTweakCount (hp lsl w : ℕ) : ℕ :=
  2 ^ hp * (lsl * (w - 1) + 1) + (2 ^ hp - 1)

theorem slKeygen_tweak_count_shrincs :
    slKeygenTweakCount 9 35 16 = 269823 ∧
    slKeygenTweakCount 9 35 16 + 2 ^ 9 * 35 = 287743 ∧
    287743 ≤ 2 ^ 19 := by
  unfold slKeygenTweakCount
  refine ⟨by norm_num, by norm_num, by norm_num⟩

/-- Stage-1 composition routing both guarded FXMSS precomputation and `slKeygen` through `O_coll`,
leaving Stage 2 with zero uncharged `liftProb` `Th_λ` queries. -/
theorem stage1_routed_slKeygen_budget {ι : Type} {R : ι → Type} {σ α β : Type}
    {sfPrecomp : StateT σ (QComp ι R) α}
    {slKeygenM : StateT σ (QComp ι R) β}
    {qSf : ℕ}
    (hsf : StateTQBound sfPrecomp qSf)
    (hsl : StateTQBound slKeygenM (slKeygenTweakCount 9 35 16)) :
    StateTQBound (do let a ← sfPrecomp; let b ← slKeygenM; pure (a, b)) (qSf + 269823) := by
  have h := stateTQBound_bind hsf (fun a =>
    stateTQBound_bind hsl (fun b => stateTQBound_pure (a, b)))
  refine stateTQBound_mono h ?_
  rw [slKeygen_tweak_count_shrincs.1]

/-- **Repair 2e (Tight `StateT` query bound for `buildHybTreeM` without `2 * (w - 1)`
double-counting, `FND-030066` / `Complexity.Slhdsa.buildHybTreeM_totalQueryBound`)**:
When each WOTS chain step index satisfies `b ≤ w - 1`, executing `b` prefix queries (`chainStart`)
followed by `(w - 1 - b)` suffix queries (`slChainM`) costs tightly `w - 1` queries per chain. -/
def chainSuffixM {ι : Type} {R : ι → Type} {σ : Type}
    (stepCall : StateT σ (QComp ι R) PUnit) : ℕ → StateT σ (QComp ι R) PUnit
  | 0 => pure ()
  | k + 1 => do stepCall; chainSuffixM stepCall k

theorem chainSuffixM_bound {ι : Type} {R : ι → Type} {σ : Type}
    (stepCall : StateT σ (QComp ι R) PUnit) (hstep : StateTQBound stepCall 1) :
    ∀ k : ℕ, StateTQBound (chainSuffixM stepCall k) k
  | 0 => stateTQBound_pure ()
  | k + 1 => by
      simp only [chainSuffixM]
      exact stateTQBound_mono (stateTQBound_bind hstep (fun _ => chainSuffixM_bound stepCall hstep k))
        (by omega)

/-- Tight per-chain query bound: `b + (w - 1 - b) = w - 1` whenever `b ≤ w - 1`. -/
theorem buildHybChain_tight_bound {ι : Type} {R : ι → Type} {σ : Type}
    (w b : ℕ) (hb : b ≤ w - 1)
    (chainStart : StateT σ (QComp ι R) PUnit)
    (stepCall : StateT σ (QComp ι R) PUnit)
    (hstart : StateTQBound chainStart b)
    (hstep : StateTQBound stepCall 1) :
    StateTQBound (do chainStart; chainSuffixM stepCall (w - 1 - b)) (w - 1) := by
  have h := stateTQBound_bind hstart (fun _ => chainSuffixM_bound stepCall hstep (w - 1 - b))
  exact stateTQBound_mono h (by omega)

/-- Tight per-tree `StateT` query bound for `buildHybTreeM`: `2 ^ hp` leaves each costing
`len * (w - 1) + 1`, plus `internalCount` internal nodes each costing `1`. -/
theorem buildHybTreeM_tight_stateT_bound {ι : Type} {R : ι → Type} {σ : Type}
    (hp len w internalCount : ℕ)
    (leafStep : Fin (2 ^ hp) → StateT σ (QComp ι R) PUnit)
    (internalStep : Fin internalCount → StateT σ (QComp ι R) PUnit)
    (hleaf : ∀ lf, StateTQBound (leafStep lf) (len * (w - 1) + 1))
    (hint : ∀ nd, StateTQBound (internalStep nd) 1) :
    StateTQBound
      (do
        let _ ← (List.finRange (2 ^ hp)).foldlM (fun _ lf => leafStep lf) ()
        let _ ← (List.finRange internalCount).foldlM (fun _ nd => internalStep nd) ()
        pure ())
      (2 ^ hp * (len * (w - 1) + 1) + internalCount) := by
  have h1 := stateTQBound_foldlM (fun _ lf => leafStep lf) (len * (w - 1) + 1)
    (fun _ lf => hleaf lf) (List.finRange (2 ^ hp)) ()
  have h2 := stateTQBound_foldlM (fun _ nd => internalStep nd) 1
    (fun _ nd => hint nd) (List.finRange internalCount) ()
  have h12 := stateTQBound_bind h1 (fun _ =>
    stateTQBound_bind h2 (fun _ => stateTQBound_pure ()))
  refine stateTQBound_mono h12 ?_
  rw [List.length_finRange, List.length_finRange]
  omega

end Part2_TreeValid64AndBudgets

/-! ## Part 3: Concrete 22-byte `ADRS^c` injectivity & 10-byte `WotsCGrind` disjointness -/

namespace Part3_Adrs22Injectivity

open Part2_TreeValid64AndBudgets

/-- Big-endian 4-byte encoding of a 32-bit natural number. -/
def be32 (n : ℕ) : List UInt8 :=
  [ UInt8.ofNat (n / 2 ^ 24),
    UInt8.ofNat (n / 2 ^ 16),
    UInt8.ofNat (n / 2 ^ 8),
    UInt8.ofNat n ]

/-- Big-endian 8-byte encoding of a 64-bit natural number. -/
def be64 (n : ℕ) : List UInt8 :=
  be32 (n / 2 ^ 32) ++ be32 (n % 2 ^ 32)

theorem be32_length (n : ℕ) : (be32 n).length = 4 := rfl
theorem be64_length (n : ℕ) : (be64 n).length = 8 := rfl

private theorem uint8_ofNat_eq_iff {a b : ℕ} (ha : a < 256) (hb : b < 256) :
    UInt8.ofNat a = UInt8.ofNat b ↔ a = b := by
  constructor
  · intro h
    have hval := congrArg UInt8.toNat h
    simp only [UInt8.toNat_ofNat'] at hval
    rw [Nat.mod_eq_of_lt ha, Nat.mod_eq_of_lt hb] at hval
    exact hval
  · intro h; subst h; rfl

theorem be32_injective {a b : ℕ} (ha : a < 2 ^ 32) (hb : b < 2 ^ 32)
    (h : be32 a = be32 b) : a = b := by
  simp only [be32, List.cons.injEq, and_true] at h
  obtain ⟨h3, h2, h1, h0⟩ := h
  have h3' := congrArg UInt8.toNat h3
  have h2' := congrArg UInt8.toNat h2
  have h1' := congrArg UInt8.toNat h1
  have h0' := congrArg UInt8.toNat h0
  simp only [UInt8.toNat_ofNat'] at h3' h2' h1' h0'
  omega

theorem be64_injective {a b : ℕ} (ha : a < 2 ^ 64) (hb : b < 2 ^ 64)
    (h : be64 a = be64 b) : a = b := by
  unfold be64 at h
  have hsplit := List.append_inj h (by simp [be32_length])
  have hhi : a / 2 ^ 32 = b / 2 ^ 32 :=
    be32_injective (by omega) (by omega) hsplit.1
  have hlo : a % 2 ^ 32 = b % 2 ^ 32 :=
    be32_injective (Nat.mod_lt _ (by norm_num)) (Nat.mod_lt _ (by norm_num)) hsplit.2
  omega

/-- Concrete 22-byte compressed SHRINCS `ADRS^c` record. -/
@[ext] structure Adrs22 where
  layer : ℕ
  tree : ℕ
  type : ℕ
  w1 : ℕ
  w2 : ℕ
  w3 : ℕ
deriving DecidableEq, Repr

/-- Exact field bounds for 22-byte `ADRS^c` serialization. -/
structure Adrs22.InBounds (a : Adrs22) : Prop where
  layer_lt : a.layer < 256
  tree_lt : a.tree < 2 ^ 64
  type_lt : a.type < 256
  w1_lt : a.w1 < 2 ^ 32
  w2_lt : a.w2 < 2 ^ 32
  w3_lt : a.w3 < 2 ^ 32

/-- 9-byte prefix: `toByte(layer/height, 1) ‖ toByte(tree/index, 8)`. -/
def serializePrefix9 (layer tree : ℕ) : List UInt8 :=
  [UInt8.ofNat layer] ++ be64 tree

/-- 10-byte prefix (`H_grind` input): `prefix9 ‖ toByte(type, 1)`. -/
def serialize10 (a : Adrs22) : List UInt8 :=
  serializePrefix9 a.layer a.tree ++ [UInt8.ofNat a.type]

/-- Full 22-byte compressed `ADRS^c`: `serialize10 ‖ be32 w1 ‖ be32 w2 ‖ be32 w3`. -/
def serialize22 (a : Adrs22) : List UInt8 :=
  serialize10 a ++ be32 a.w1 ++ be32 a.w2 ++ be32 a.w3

theorem serializePrefix9_length (layer tree : ℕ) : (serializePrefix9 layer tree).length = 9 := rfl
theorem serialize10_length (a : Adrs22) : (serialize10 a).length = 10 := rfl
theorem serialize22_length (a : Adrs22) : (serialize22 a).length = 22 := rfl

theorem serialize10_eq_take (a : Adrs22) : serialize10 a = (serialize22 a).take 10 := by
  unfold serialize22
  rw [List.append_assoc, List.append_assoc, List.take_left' (serialize10_length a)]

theorem serializePrefix9_injective {l₁ l₂ t₁ t₂ : ℕ}
    (hl₁ : l₁ < 256) (hl₂ : l₂ < 256) (ht₁ : t₁ < 2 ^ 64) (ht₂ : t₂ < 2 ^ 64)
    (h : serializePrefix9 l₁ t₁ = serializePrefix9 l₂ t₂) : l₁ = l₂ ∧ t₁ = t₂ := by
  unfold serializePrefix9 at h
  have hs := List.append_inj h rfl
  simp only [List.cons.injEq, and_true] at hs
  exact ⟨(uint8_ofNat_eq_iff hl₁ hl₂).mp hs.1, be64_injective ht₁ ht₂ hs.2⟩

theorem serialize10_injective {a b : Adrs22}
    (haL : a.layer < 256) (haT : a.tree < 2 ^ 64) (haTy : a.type < 256)
    (hbL : b.layer < 256) (hbT : b.tree < 2 ^ 64) (hbTy : b.type < 256)
    (h : serialize10 a = serialize10 b) :
    a.layer = b.layer ∧ a.tree = b.tree ∧ a.type = b.type := by
  unfold serialize10 at h
  have hs := List.append_inj h (by simp [serializePrefix9_length])
  have ⟨hL, hT⟩ := serializePrefix9_injective haL hbL haT hbT hs.1
  simp only [List.cons.injEq, and_true] at hs
  exact ⟨hL, hT, (uint8_ofNat_eq_iff haTy hbTy).mp hs.2⟩

/-- **Injectivity of 22-byte `ADRS^c` serialization on bounded records**. -/
theorem serialize22_injective_on_bounds {a b : Adrs22}
    (ha : a.InBounds) (hb : b.InBounds) (h : serialize22 a = serialize22 b) : a = b := by
  unfold serialize22 at h
  have h1 := List.append_inj h (by simp [serialize10_length, be32_length])
  have h2 := List.append_inj h1.1 (by simp [serialize10_length, be32_length])
  have h3 := List.append_inj h2.1 (by simp [serialize10_length])
  have ⟨hL, hT, hTy⟩ := serialize10_injective ha.layer_lt ha.tree_lt ha.type_lt
    hb.layer_lt hb.tree_lt hb.type_lt h3.1
  have hw1 := be32_injective ha.w1_lt hb.w1_lt h3.2
  have hw2 := be32_injective ha.w2_lt hb.w2_lt h2.2
  have hw3 := be32_injective ha.w3_lt hb.w3_lt h1.2
  exact Adrs22.ext hL hT hTy hw1 hw2 hw3

/-- Stateful address roles (SHRINCS Table 2 / Table 3). -/
inductive SfRole where
  | wotsCHash (v : Node) (chain hash : ℕ)
  | wotsCPk (v : Node)
  | fxmssTree (v : Node)
  | wotsCPrf (v : Node) (tag chain : ℕ)
  | wotsCGrind (v : Node)
deriving DecidableEq, Repr

/-- Convert a stateful role on structure `S` at imaginary height `hsf` into a 22-byte `Adrs22`. -/
def SfRole.toAdrs22 (hsf : ℕ) : SfRole → Adrs22
  | .wotsCHash v ch h => ⟨hsf - v.depth, v.idx, 16, 0, ch, h⟩
  | .wotsCPk v => ⟨hsf - v.depth, v.idx, 17, 0, 0, 0⟩
  | .fxmssTree v => ⟨hsf - v.depth, v.idx, 18, 0, 0, 0⟩
  | .wotsCPrf v tag ch => ⟨hsf - v.depth, v.idx, 21, tag, ch, 0⟩
  | .wotsCGrind v => ⟨hsf - v.depth, v.idx, 22, 0, 0, 0⟩

/-- Admissibility of a stateful role on a `TreeValid64 hsf S` structure (anchors carry WOTS+C
roles; internal nodes carry `SF_FXMSS_TREE`; 32-bit payload words). -/
def SfRole.ValidOn (S : FxStruct) : SfRole → Prop
  | .wotsCHash v ch h => v ∈ S.anchors ∧ ch < 2 ^ 32 ∧ h < 2 ^ 32
  | .wotsCPk v => v ∈ S.anchors
  | .fxmssTree v => v ∈ S.internal
  | .wotsCPrf v tag ch => v ∈ S.anchors ∧ tag < 2 ^ 32 ∧ ch < 2 ^ 32
  | .wotsCGrind v => v ∈ S.anchors

theorem SfRole.toAdrs22_inBounds {hsf : ℕ} {S : FxStruct} (hS : TreeValid64 hsf S)
    {r : SfRole} (hr : r.ValidOn S) : (r.toAdrs22 hsf).InBounds := by
  have hhsf := hS.hsf_le
  have ⟨_, hnodes⟩ := treeValid64_node_bounds hS
  cases r with
  | wotsCHash v ch h =>
      obtain ⟨hv, hch, hh⟩ := hr
      have ⟨_, hidx⟩ := hnodes v (Finset.mem_union_left _ hv)
      refine ⟨?_, hidx, ?_, ?_, hch, hh⟩ <;> dsimp [SfRole.toAdrs22] <;> omega
  | wotsCPk v =>
      have ⟨_, hidx⟩ := hnodes v (Finset.mem_union_left _ hr)
      refine ⟨?_, hidx, ?_, ?_, ?_, ?_⟩ <;> dsimp [SfRole.toAdrs22] <;> omega
  | fxmssTree v =>
      have ⟨_, hidx⟩ := hnodes v (Finset.mem_union_right _ hr)
      refine ⟨?_, hidx, ?_, ?_, ?_, ?_⟩ <;> dsimp [SfRole.toAdrs22] <;> omega
  | wotsCPrf v tag ch =>
      obtain ⟨hv, htag, hch⟩ := hr
      have ⟨_, hidx⟩ := hnodes v (Finset.mem_union_left _ hv)
      refine ⟨?_, hidx, ?_, htag, hch, ?_⟩ <;> dsimp [SfRole.toAdrs22] <;> omega
  | wotsCGrind v =>
      have ⟨_, hidx⟩ := hnodes v (Finset.mem_union_left _ hr)
      refine ⟨?_, hidx, ?_, ?_, ?_, ?_⟩ <;> dsimp [SfRole.toAdrs22] <;> omega

/-- **Repair 3a (`adrs22_injective_on_treeValid64`)**: for any `hsf ≤ 255` and `TreeValid64 hsf S`,
22-byte `ADRS^c` serialization is injective across all valid stateful roles on `S` AND disjoint
from every stateless FIPS 205 address (`type ≤ 6`). -/
theorem adrs22_injective_on_treeValid64 {hsf : ℕ} {S : FxStruct} (hS : TreeValid64 hsf S)
    {r₁ r₂ : SfRole} (hr₁ : r₁.ValidOn S) (hr₂ : r₂.ValidOn S)
    (hser : serialize22 (r₁.toAdrs22 hsf) = serialize22 (r₂.toAdrs22 hsf)) :
    r₁ = r₂ := by
  have heq := serialize22_injective_on_bounds
    (SfRole.toAdrs22_inBounds hS hr₁) (SfRole.toAdrs22_inBounds hS hr₂) hser
  have ⟨_, hnodes⟩ := treeValid64_node_bounds hS
  have hdepth_inj : ∀ {v₁ v₂ : Node}, v₁ ∈ S.nodes → v₂ ∈ S.nodes →
      hsf - v₁.depth = hsf - v₂.depth → v₁.idx = v₂.idx → v₁ = v₂ := by
    intro v₁ v₂ hv₁ hv₂ hd hi
    have h1 := (hnodes v₁ hv₁).1
    have h2 := (hnodes v₂ hv₂).1
    exact Node.ext (by omega) hi
  cases r₁ <;> cases r₂ <;> simp only [SfRole.toAdrs22, Adrs22.mk.injEq] at heq
  all_goals first
    | omega
    | (obtain ⟨hd, hi, -, -, hch, hh⟩ := heq
       have hv := hdepth_inj (Finset.mem_union_left _ hr₁.1) (Finset.mem_union_left _ hr₂.1) hd hi
       subst hv; subst hch; subst hh; rfl)
    | (obtain ⟨hd, hi, -, -, -, -⟩ := heq
       have hv := hdepth_inj (Finset.mem_union_left _ hr₁) (Finset.mem_union_left _ hr₂) hd hi
       subst hv; rfl)
    | (obtain ⟨hd, hi, -, -, -, -⟩ := heq
       have hv := hdepth_inj (Finset.mem_union_right _ hr₁) (Finset.mem_union_right _ hr₂) hd hi
       subst hv; rfl)
    | (obtain ⟨hd, hi, -, htag, hch, -⟩ := heq
       have hv := hdepth_inj (Finset.mem_union_left _ hr₁.1) (Finset.mem_union_left _ hr₂.1) hd hi
       subst hv; subst htag; subst hch; rfl)

/-- **Path separation on 22-byte bytes**: no stateful address on a `TreeValid64` structure shares
its 22-byte serialization (or even its 10-byte prefix) with any stateless FIPS 205 address
(`type ≤ 6`). -/
theorem adrs22_stateful_disjoint_stateless {hsf : ℕ} {S : FxStruct} (hS : TreeValid64 hsf S)
    {r : SfRole} (hr : r.ValidOn S) {sl : Adrs22} (hsl : sl.InBounds) (hslType : sl.type ≤ 6) :
    serialize10 (r.toAdrs22 hsf) ≠ serialize10 sl ∧
    serialize22 (r.toAdrs22 hsf) ≠ serialize22 sl := by
  have hb := SfRole.toAdrs22_inBounds hS hr
  have h10 : serialize10 (r.toAdrs22 hsf) ≠ serialize10 sl := by
    intro h
    have ⟨_, _, hty⟩ := serialize10_injective hb.layer_lt hb.tree_lt hb.type_lt
      hsl.layer_lt hsl.tree_lt hsl.type_lt h
    cases r <;> simp [SfRole.toAdrs22] at hty <;> omega
  refine ⟨h10, fun h22 => h10 ?_⟩
  rw [serialize10_eq_take, serialize10_eq_take, h22]

/-- **Repair 3b (Anchor vs. internal 9-byte prefix disjointness)**: because `S.anchors` and
`S.internal` are disjoint and every node has `depth ≤ hsf ≤ 255` and `idx < 2^64`, the 9-byte
`(height, index)` prefix already separates anchors from internal nodes even without the type byte. -/
theorem prefix9_disjoint_anchors_internal {hsf : ℕ} {S : FxStruct} (hS : TreeValid64 hsf S)
    {a u : Node} (ha : a ∈ S.anchors) (hu : u ∈ S.internal) :
    serializePrefix9 (hsf - a.depth) a.idx ≠ serializePrefix9 (hsf - u.depth) u.idx := by
  intro h
  have hhsf := hS.hsf_le
  have ⟨_, hnodes⟩ := treeValid64_node_bounds hS
  have ⟨haD, haI⟩ := hnodes a (Finset.mem_union_left _ ha)
  have ⟨huD, huI⟩ := hnodes u (Finset.mem_union_right _ hu)
  have ⟨hH, hI⟩ := serializePrefix9_injective (by omega) (by omega) haI huI h
  have heq : a = u := Node.ext (by omega) hI
  exact Finset.disjoint_left.mp hS.disjoint ha (heq ▸ hu)

/-- **Repair 3c (10-byte `WotsCGrind` prefix injectivity and disjointness)**:
`serialize10` of `wotsCGrind` is injective on `S.anchors` and disjoint from the 10-byte prefix
of every non-grind address (`type ≠ 22`, including all stateless and other stateful roles). -/
theorem grind10_injective_and_disjoint {hsf : ℕ} {S : FxStruct} (hS : TreeValid64 hsf S) :
    (∀ v₁ ∈ S.anchors, ∀ v₂ ∈ S.anchors,
      serialize10 ((SfRole.wotsCGrind v₁).toAdrs22 hsf) =
        serialize10 ((SfRole.wotsCGrind v₂).toAdrs22 hsf) → v₁ = v₂) ∧
    (∀ v ∈ S.anchors, ∀ a : Adrs22, a.InBounds → a.type ≠ 22 →
      serialize10 ((SfRole.wotsCGrind v).toAdrs22 hsf) ≠ (serialize22 a).take 10) := by
  constructor
  · intro v₁ hv₁ v₂ hv₂ h
    have hb₁ := SfRole.toAdrs22_inBounds hS (r := .wotsCGrind v₁) hv₁
    have hb₂ := SfRole.toAdrs22_inBounds hS (r := .wotsCGrind v₂) hv₂
    have ⟨hH, hI, _⟩ := serialize10_injective hb₁.layer_lt hb₁.tree_lt hb₁.type_lt
      hb₂.layer_lt hb₂.tree_lt hb₂.type_lt h
    simp only [SfRole.toAdrs22] at hH hI
    have ⟨_, hnodes⟩ := treeValid64_node_bounds hS
    have hd₁ := (hnodes v₁ (Finset.mem_union_left _ hv₁)).1
    have hd₂ := (hnodes v₂ (Finset.mem_union_left _ hv₂)).1
    exact Node.ext (by omega) hI
  · intro v hv a ha hty h
    rw [← serialize10_eq_take] at h
    have hb := SfRole.toAdrs22_inBounds hS (r := .wotsCGrind v) hv
    have ⟨_, _, hteq⟩ := serialize10_injective hb.layer_lt hb.tree_lt hb.type_lt
      ha.layer_lt ha.tree_lt ha.type_lt h
    simp only [SfRole.toAdrs22] at hteq
    exact hty hteq.symm

/-- **Boundary check at `hsf = 255, depth = 255` (`height = 0`)**: an anchor at depth `255` in a
`TreeValid64 255 S` tree has `height = 0`, yet never collides with any internal node (whose
height is always `≥ 1`), any other anchor, or any stateless address at `layer = 0`. -/
theorem boundary_hsf255_depth255_height0_safe {S : FxStruct} (hS : TreeValid64 255 S)
    {v : Node} (hv : v ∈ S.anchors) (hd : v.depth = 255) :
    (SfRole.wotsCGrind v).toAdrs22 255 = ⟨0, v.idx, 22, 0, 0, 0⟩ ∧
    (∀ u ∈ S.internal, 1 ≤ 255 - u.depth) ∧
    (∀ sl : Adrs22, sl.InBounds → sl.layer = 0 → sl.type ≤ 6 →
      serialize22 ((SfRole.wotsCGrind v).toAdrs22 255) ≠ serialize22 sl) := by
  refine ⟨by simp [SfRole.toAdrs22, hd], ?_, ?_⟩
  · intro u hu
    have hlt := (treeValid64_node_bounds hS).1 u hu |>.1
    omega
  · intro sl hsl _ hty
    exact (adrs22_stateful_disjoint_stateless hS (r := .wotsCGrind v) hv hsl hty).2

/-- **Sharpness of `hsf ≤ 255`**: at `hsf = 257`, two distinct internal nodes `(0, 0)` and
`(256, 0)` wrap mod 256 to the exact same 1-byte height `1` and collide in `serialize22`. -/
theorem hsf257_serialize22_collision :
    let v₁ : Node := ⟨0, 0⟩
    let v₂ : Node := ⟨256, 0⟩
    v₁ ≠ v₂ ∧
    serialize22 ((SfRole.fxmssTree v₁).toAdrs22 257) =
      serialize22 ((SfRole.fxmssTree v₂).toAdrs22 257) := by
  refine ⟨by decide, ?_⟩
  simp [SfRole.toAdrs22, serialize22, serialize10, serializePrefix9, be64, be32]

end Part3_Adrs22Injectivity

/-! ## Part 4: Dynamic remaining-budget `DIReproProg (R rem : ℕ)` (`FND-005994`) -/

namespace Part4_DynDIReproProg

/-- Finite quantum register `(X₁ × X₂ × Y) × E`. -/
abbrev Reg (X₁ X₂ Y E : Type) := (X₁ × X₂ × Y) × E

/-- One standard quantum oracle query `|x, y⟩|e⟩ ↦ |x, y + H x⟩|e⟩` on amplitudes `Reg → ℂ`. -/
def queryVec {X₁ X₂ Y E : Type} [AddGroup Y]
    (H : X₁ × X₂ → Y) (ψ : Reg X₁ X₂ Y E → ℂ) : Reg X₁ X₂ Y E → ℂ :=
  fun r => ψ ((r.1.1, r.1.2.1, r.1.2.2 - H (r.1.1, r.1.2.1)), r.2)

/-- Execute one unitary query stage of `m` oracle queries interleaved with `m + 1` unitaries. -/
noncomputable def applyStage {X₁ X₂ Y E : Type}
    [Fintype X₁] [Fintype X₂] [Fintype Y] [Fintype E]
    [DecidableEq X₁] [DecidableEq X₂] [DecidableEq Y] [DecidableEq E]
    [AddGroup Y] (H : X₁ × X₂ → Y) :
    (m : ℕ) → (Fin (m + 1) → Matrix.unitaryGroup (Reg X₁ X₂ Y E) ℂ) →
    (Reg X₁ X₂ Y E → ℂ) → (Reg X₁ X₂ Y E → ℂ)
  | 0, U, ψ => (U 0).1.mulVec ψ
  | m + 1, U, ψ =>
      (U (Fin.last (m + 1))).1.mulVec
        (queryVec H (applyStage H m (fun i => U i.castSucc) ψ))

/-- **Repair 4a (`DynDIReproProg (R rem : ℕ)`)**: a `DI-Repro` quantum program indexed by the
remaining reprogramming call count `R` and the single adaptive remaining query budget `rem`,
replacing static `Fin (R + 1) → ℕ` schedules (`FND-005994`). Every continuation `cont x₂ optX₁`
may adaptively allocate its stage query count `m' ≤ rem - m` based on classical outcomes. -/
inductive DynDIReproProg (X₁ X₂ Y E : Type)
    [Fintype X₁] [Fintype X₂] [Fintype Y] [Fintype E]
    [DecidableEq X₁] [DecidableEq X₂] [DecidableEq Y] [DecidableEq E] :
    (R rem : ℕ) → Type where
  | done {rem : ℕ} (m : ℕ) (hm : m ≤ rem)
      (stage : Fin (m + 1) → Matrix.unitaryGroup (Reg X₁ X₂ Y E) ℂ)
      (accept : Reg X₁ X₂ Y E → Bool) :
      DynDIReproProg X₁ X₂ Y E 0 rem
  | call {R rem : ℕ} (m : ℕ) (hm : m ≤ rem)
      (stage : Fin (m + 1) → Matrix.unitaryGroup (Reg X₁ X₂ Y E) ℂ)
      (callX2 : Reg X₁ X₂ Y E → X₂)
      (cont : X₂ → Option X₁ → DynDIReproProg X₁ X₂ Y E R (rem - m)) :
      DynDIReproProg X₁ X₂ Y E (R + 1) rem

/-- Exact worst-case cumulative query penalty numerator along reachable branches of a
`DynDIReproProg`, charging `0` on duplicate (`x₂ ∈ seen`, i.e., `doRepro = false` / `none`)
branches and `used + m` only on fresh (`x₂ ∉ seen`, `some x₁`) reprogramming calls. -/
noncomputable def maxPenalty {X₁ X₂ Y E : Type}
    [Fintype X₁] [Fintype X₂] [Fintype Y] [Fintype E]
    [DecidableEq X₁] [DecidableEq X₂] [DecidableEq Y] [DecidableEq E] :
    {R rem : ℕ} → (used : ℕ) → (seen : Finset X₂) →
    DynDIReproProg X₁ X₂ Y E R rem → ℕ
  | 0, _, _, _, .done _ _ _ _ => 0
  | _ + 1, _, used, seen, .call m _ _ callX2 cont =>
      Finset.univ.sup fun r : Reg X₁ X₂ Y E =>
        let x₂ := callX2 r
        if x₂ ∈ seen then
          maxPenalty (used + m) seen (cont x₂ none)
        else
          (used + m) + Finset.univ.sup fun x₁ : X₁ =>
            maxPenalty (used + m) (insert x₂ seen) (cont x₂ (some x₁))

/-- **Repair 4b (Exact adaptive total-budget bound)**: along every reachable branch of any
`prog : DynDIReproProg X₁ X₂ Y E R rem`, the cumulative reprogramming penalty numerator is at
most `R * (used + rem)`. Starting from `used = 0, rem = Q` gives `maxPenalty 0 ∅ prog ≤ R * Q`. -/
theorem dyn_maxPenalty_le {X₁ X₂ Y E : Type}
    [Fintype X₁] [Fintype X₂] [Fintype Y] [Fintype E]
    [DecidableEq X₁] [DecidableEq X₂] [DecidableEq Y] [DecidableEq E] :
    ∀ {R rem : ℕ} (used : ℕ) (seen : Finset X₂)
      (prog : DynDIReproProg X₁ X₂ Y E R rem),
      maxPenalty used seen prog ≤ R * (used + rem)
  | 0, rem, used, seen, .done _ _ _ _ => by
      simp [maxPenalty]
  | R + 1, rem, used, seen, .call m hm _ callX2 cont => by
      simp only [maxPenalty]
      refine Finset.sup_le fun r _ => ?_
      have htot : used + m + (rem - m) = used + rem := by omega
      split_ifs with hseen
      · have ih := dyn_maxPenalty_le (used + m) seen (cont (callX2 r) none)
        rw [htot] at ih
        calc
          maxPenalty (used + m) seen (cont (callX2 r) none) ≤ R * (used + rem) := ih
          _ ≤ (R + 1) * (used + rem) := by
              rw [Nat.succ_mul]
              exact Nat.le_add_right _ _
      · have hsup :
            (Finset.univ.sup fun x₁ : X₁ =>
              maxPenalty (used + m) (insert (callX2 r) seen) (cont (callX2 r) (some x₁))) ≤
              R * (used + rem) := by
          refine Finset.sup_le fun x₁ _ => ?_
          have ih := dyn_maxPenalty_le (used + m) (insert (callX2 r) seen)
            (cont (callX2 r) (some x₁))
          rw [htot] at ih
          exact ih
        have hstep : used + m ≤ used + rem := by omega
        calc
          (used + m) + Finset.univ.sup (fun x₁ : X₁ =>
              maxPenalty (used + m) (insert (callX2 r) seen) (cont (callX2 r) (some x₁)))
            ≤ (used + rem) + R * (used + rem) := Nat.add_le_add hstep hsup
          _ = (R + 1) * (used + rem) := by ring

/-- Predicate asserting that every reprogramming call of `prog` only submits `x₂` already in
`seen` (so every call hits the `doRepro = false` / `none` branch). -/
def AllDuplicateCalls {X₁ X₂ Y E : Type}
    [Fintype X₁] [Fintype X₂] [Fintype Y] [Fintype E]
    [DecidableEq X₁] [DecidableEq X₂] [DecidableEq Y] [DecidableEq E] :
    {R rem : ℕ} → (seen : Finset X₂) → DynDIReproProg X₁ X₂ Y E R rem → Prop
  | 0, _, _, .done _ _ _ _ => True
  | _ + 1, _, seen, .call _ _ _ callX2 cont =>
      (∀ r, callX2 r ∈ seen) ∧ ∀ x₂ ∈ seen, AllDuplicateCalls seen (cont x₂ none)

/-- **Repair 4c (Zero penalty on duplicate `doRepro = false` branches)**: when every call is a
duplicate (`x₂ ∈ seen`), `maxPenalty` is identically `0` (eliminating `hF_pad`'s spurious
`(k + m) / |X₁|` overcharge from `FND-005994`). -/
theorem dyn_duplicate_calls_zero_penalty {X₁ X₂ Y E : Type}
    [Fintype X₁] [Fintype X₂] [Fintype Y] [Fintype E]
    [DecidableEq X₁] [DecidableEq X₂] [DecidableEq Y] [DecidableEq E] :
    ∀ {R rem : ℕ} (used : ℕ) (seen : Finset X₂)
      (prog : DynDIReproProg X₁ X₂ Y E R rem),
      AllDuplicateCalls seen prog →
      maxPenalty used seen prog = 0
  | 0, _, _, _, .done _ _ _ _, _ => rfl
  | _ + 1, _, used, seen, .call m _ _ callX2 cont, h => by
      obtain ⟨hall, hcont⟩ := h
      simp only [maxPenalty]
      apply Nat.eq_zero_of_le_zero
      refine Finset.sup_le fun r _ => ?_
      have hr : callX2 r ∈ seen := hall r
      simp only [hr, ↓reduceIte]
      exact Nat.le_of_eq (dyn_duplicate_calls_zero_penalty (used + m) seen
        (cont (callX2 r) none) (hcont (callX2 r) hr))

/-- **Repair 4d (Adaptive single-stage witness vs. static schedule obstruction, `FND-005994`)**:
1. An adaptive adversary that decides after call 0 whether to spend its entire budget `Q` in
   stage 1 (`x₂ = false`) or stage 2 (`x₂ = true`) is directly representable as a
   `DynDIReproProg Unit Bool Unit Unit 2 Q` with `maxPenalty 0 ∅ ≤ 2 * Q`.
2. In contrast, any static per-stage schedule `q : Fin (R + 1) → ℕ` covering both single-stage
   allocations (`q 0 ≥ Q` and `q 1 ≥ Q`) violates `q 0 + q 1 ≤ Q + 1` whenever `Q ≥ 2` and `R ≥ 2`. -/
noncomputable def adaptiveTwoBranchProg (Q : ℕ) : DynDIReproProg Unit Bool Unit Unit 2 Q :=
  let idU : Matrix.unitaryGroup (Reg Unit Bool Unit Unit) ℂ := 1
  .call 0 (Nat.zero_le Q) (fun _ => idU) (fun r => r.1.2.1) fun b _ =>
    if b then
      .call Q (by simp) (fun _ => idU) (fun _ => true) fun _ _ =>
        .done 0 (by simp) (fun _ => idU) (fun _ => true)
    else
      .call 0 (by simp) (fun _ => idU) (fun _ => false) fun _ _ =>
        .done Q (by simp) (fun _ => idU) (fun _ => true)

theorem adaptive_fits_dyn_and_fails_static {R Q : ℕ} (hR : 2 ≤ R) (hQ : 2 ≤ Q) :
    maxPenalty 0 ∅ (adaptiveTwoBranchProg Q) ≤ 2 * Q ∧
    ∀ (q : Fin (R + 1) → ℕ),
      Q ≤ q ⟨0, by omega⟩ → Q ≤ q ⟨1, by omega⟩ →
      ¬ (q ⟨0, by omega⟩ + q ⟨1, by omega⟩ ≤ Q + 1) := by
  refine ⟨?_, ?_⟩
  · simpa using dyn_maxPenalty_le 0 ∅ (adaptiveTwoBranchProg Q)
  · intro q h0 h1
    omega

/-- **Repair 4e (Bernoulli fidelity-to-probability bound)**: if `p₀, p₁ ∈ [0, 1]`, `0 ≤ ε`, and
`1 - ε ≤ √p₀ √p₁ + √(1 - p₀) √(1 - p₁)`, then BOTH `|√p₀ - √p₁| ≤ √(2ε)` AND `|p₀ - p₁| ≤ √(2ε)`. -/
theorem bernoulli_fidelity_to_prob_bound {p₀ p₁ ε : ℝ}
    (hp₀ : p₀ ∈ Set.Icc (0 : ℝ) 1) (hp₁ : p₁ ∈ Set.Icc (0 : ℝ) 1) (_hε : 0 ≤ ε)
    (hfid : 1 - ε ≤ Real.sqrt p₀ * Real.sqrt p₁ + Real.sqrt (1 - p₀) * Real.sqrt (1 - p₁)) :
    |Real.sqrt p₀ - Real.sqrt p₁| ≤ Real.sqrt (2 * ε) ∧
    |p₀ - p₁| ≤ Real.sqrt (2 * ε) := by
  have hs0 : Real.sqrt p₀ ^ 2 = p₀ := Real.sq_sqrt hp₀.1
  have hs1 : Real.sqrt p₁ ^ 2 = p₁ := Real.sq_sqrt hp₁.1
  have hq0 : Real.sqrt (1 - p₀) ^ 2 = 1 - p₀ := Real.sq_sqrt (by linarith [hp₀.2])
  have hq1 : Real.sqrt (1 - p₁) ^ 2 = 1 - p₁ := Real.sq_sqrt (by linarith [hp₁.2])
  have hsq : (Real.sqrt p₀ - Real.sqrt p₁) ^ 2 ≤ 2 * ε := by
    have hnn : 0 ≤ (Real.sqrt (1 - p₀) - Real.sqrt (1 - p₁)) ^ 2 := sq_nonneg _
    nlinarith [hs0, hs1, hq0, hq1, hfid, hnn]
  have hsqrt_bnd : |Real.sqrt p₀ - Real.sqrt p₁| ≤ Real.sqrt (2 * ε) := by
    rw [← Real.sqrt_sq_eq_abs]
    exact Real.sqrt_le_sqrt hsq
  refine ⟨hsqrt_bnd, ?_⟩
  by_cases hε1 : (1 : ℝ) ≤ 2 * ε
  · have habs : |p₀ - p₁| ≤ 1 := by
      rw [abs_le]
      constructor <;> linarith [hp₀.1, hp₀.2, hp₁.1, hp₁.2]
    have h1le : (1 : ℝ) ≤ Real.sqrt (2 * ε) := by
      rw [← Real.sqrt_one]
      exact Real.sqrt_le_sqrt hε1
    exact habs.trans h1le
  · have hsum_sq : (Real.sqrt p₀ - Real.sqrt p₁) ^ 2 + (Real.sqrt (1 - p₀) - Real.sqrt (1 - p₁)) ^ 2 ≤ 2 * ε := by
      nlinarith [hs0, hs1, hq0, hq1, hfid]
    have hdiff_sq : (p₀ - p₁) ^ 2 ≤
        ((Real.sqrt p₀ - Real.sqrt p₁) ^ 2 + (Real.sqrt (1 - p₀) - Real.sqrt (1 - p₁)) ^ 2) *
        ((Real.sqrt p₀ + Real.sqrt p₁) ^ 2 / 4 + (Real.sqrt (1 - p₀) + Real.sqrt (1 - p₁)) ^ 2 / 4) := by
      have hid1 : p₀ - p₁ = (Real.sqrt p₀ - Real.sqrt p₁) * (Real.sqrt p₀ + Real.sqrt p₁) := by
        nlinarith [hs0, hs1]
      have hid2 : -(p₀ - p₁) = (Real.sqrt (1 - p₀) - Real.sqrt (1 - p₁)) *
          (Real.sqrt (1 - p₀) + Real.sqrt (1 - p₁)) := by
        nlinarith [hq0, hq1]
      have hcs : ((Real.sqrt p₀ - Real.sqrt p₁) * ((Real.sqrt p₀ + Real.sqrt p₁) / 2) +
          (-(Real.sqrt (1 - p₀) - Real.sqrt (1 - p₁))) * ((Real.sqrt (1 - p₀) + Real.sqrt (1 - p₁)) / 2)) ^ 2 ≤
          ((Real.sqrt p₀ - Real.sqrt p₁) ^ 2 + (Real.sqrt (1 - p₀) - Real.sqrt (1 - p₁)) ^ 2) *
          ((Real.sqrt p₀ + Real.sqrt p₁) ^ 2 / 4 + (Real.sqrt (1 - p₀) + Real.sqrt (1 - p₁)) ^ 2 / 4) := by
        nlinarith [sq_nonneg ((Real.sqrt p₀ - Real.sqrt p₁) * ((Real.sqrt (1 - p₀) + Real.sqrt (1 - p₁)) / 2) +
          (Real.sqrt (1 - p₀) - Real.sqrt (1 - p₁)) * ((Real.sqrt p₀ + Real.sqrt p₁) / 2))]
      have hmid : (Real.sqrt p₀ - Real.sqrt p₁) * ((Real.sqrt p₀ + Real.sqrt p₁) / 2) +
          (-(Real.sqrt (1 - p₀) - Real.sqrt (1 - p₁))) * ((Real.sqrt (1 - p₀) + Real.sqrt (1 - p₁)) / 2) =
          p₀ - p₁ := by
        linarith
      rwa [hmid] at hcs
    have hfactor : (Real.sqrt p₀ + Real.sqrt p₁) ^ 2 / 4 +
        (Real.sqrt (1 - p₀) + Real.sqrt (1 - p₁)) ^ 2 / 4 ≤ 1 := by
      have h1 : (Real.sqrt p₀ + Real.sqrt p₁) ^ 2 ≤ 2 * (p₀ + p₁) := by
        nlinarith [hs0, hs1, sq_nonneg (Real.sqrt p₀ - Real.sqrt p₁)]
      have h2 : (Real.sqrt (1 - p₀) + Real.sqrt (1 - p₁)) ^ 2 ≤ 2 * ((1 - p₀) + (1 - p₁)) := by
        nlinarith [hq0, hq1, sq_nonneg (Real.sqrt (1 - p₀) - Real.sqrt (1 - p₁))]
      linarith
    have hpsq : (p₀ - p₁) ^ 2 ≤ 2 * ε := by
      have hnn : 0 ≤ (Real.sqrt p₀ - Real.sqrt p₁) ^ 2 +
          (Real.sqrt (1 - p₀) - Real.sqrt (1 - p₁)) ^ 2 := by positivity
      calc
        (p₀ - p₁) ^ 2
          ≤ ((Real.sqrt p₀ - Real.sqrt p₁) ^ 2 + (Real.sqrt (1 - p₀) - Real.sqrt (1 - p₁)) ^ 2) *
            ((Real.sqrt p₀ + Real.sqrt p₁) ^ 2 / 4 + (Real.sqrt (1 - p₀) + Real.sqrt (1 - p₁)) ^ 2 / 4) := hdiff_sq
        _ ≤ ((Real.sqrt p₀ - Real.sqrt p₁) ^ 2 + (Real.sqrt (1 - p₀) - Real.sqrt (1 - p₁)) ^ 2) * 1 :=
            mul_le_mul_of_nonneg_left hfactor hnn
        _ ≤ 2 * ε := by linarith
    rw [← Real.sqrt_sq_eq_abs]
    exact Real.sqrt_le_sqrt hpsq

/-- **Repair 4f (Dynamic `DIReproProg` distinguishing bound)**: combining `dyn_maxPenalty_le` with
`bernoulli_fidelity_to_prob_bound` yields `|p₀ - p₁| ≤ √(2 R Q / |X₁|)` for any `Q`-query
adaptive `DynDIReproProg`, and `p₀ = p₁` when all calls are duplicates. -/
theorem dyn_diRepro_distinguishing_bound {X₁ X₂ Y E : Type}
    [Fintype X₁] [Fintype X₂] [Fintype Y] [Fintype E]
    [DecidableEq X₁] [DecidableEq X₂] [DecidableEq Y] [DecidableEq E]
    {R Q : ℕ} (prog : DynDIReproProg X₁ X₂ Y E R Q)
    {p₀ p₁ : ℝ} (hp₀ : p₀ ∈ Set.Icc (0 : ℝ) 1) (hp₁ : p₁ ∈ Set.Icc (0 : ℝ) 1)
    (hX₁ : 0 < Fintype.card X₁)
    (hfid : 1 - (maxPenalty 0 ∅ prog : ℝ) / (Fintype.card X₁ : ℝ) ≤
      Real.sqrt p₀ * Real.sqrt p₁ + Real.sqrt (1 - p₀) * Real.sqrt (1 - p₁)) :
    |Real.sqrt p₀ - Real.sqrt p₁| ≤ Real.sqrt (2 * ((R * Q : ℕ) : ℝ) / (Fintype.card X₁ : ℝ)) ∧
    |p₀ - p₁| ≤ Real.sqrt (2 * ((R * Q : ℕ) : ℝ) / (Fintype.card X₁ : ℝ)) := by
  have hN : (0 : ℝ) < (Fintype.card X₁ : ℝ) := Nat.cast_pos.mpr hX₁
  have hpen : (maxPenalty 0 ∅ prog : ℝ) ≤ ((R * Q : ℕ) : ℝ) := by
    exact_mod_cast (by simpa using dyn_maxPenalty_le 0 ∅ prog)
  have hε : 0 ≤ ((R * Q : ℕ) : ℝ) / (Fintype.card X₁ : ℝ) := by positivity
  have hfid' : 1 - ((R * Q : ℕ) : ℝ) / (Fintype.card X₁ : ℝ) ≤
      Real.sqrt p₀ * Real.sqrt p₁ + Real.sqrt (1 - p₀) * Real.sqrt (1 - p₁) := by
    have hdiv : (maxPenalty 0 ∅ prog : ℝ) / (Fintype.card X₁ : ℝ) ≤
        ((R * Q : ℕ) : ℝ) / (Fintype.card X₁ : ℝ) := div_le_div_of_nonneg_right hpen (le_of_lt hN)
    linarith
  have hres := bernoulli_fidelity_to_prob_bound hp₀ hp₁ hε hfid'
  simpa [mul_div_assoc] using hres

end Part4_DynDIReproProg

/-! ## Part 5: Unbounded `List UInt8` byte framing and `gameA_raw → gameA` `≤ epsGc` coupling -/

namespace Part5_GameARawEpsGc

/-- Unbounded length-prefixed bound-message byte framing
`M̃ = 0x00 ‖ toByte(|ctx|, 1) ‖ ctx ‖ PK_other ‖ M` (no `MB` truncation cap, `FND-004661`). -/
def encodeFramedMsgBytes (ctx pkOther M : List UInt8) : List UInt8 :=
  [0, UInt8.ofNat ctx.length] ++ ctx ++ pkOther ++ M

/-- **Repair 5a (Unbounded `List UInt8` byte-table framing injectivity)**: for any fixed public-key
root byte length `n` (e.g. `n = 16`) and any contexts of at most 255 bytes, `encodeFramedMsgBytes`
is injective over **arbitrary unbounded** messages `M : List UInt8` (eliminating `encL MB`
truncation collisions from `FND-004661`). -/
theorem encodeFramedMsgBytes_injective {n : ℕ}
    {ctx₁ ctx₂ pk₁ pk₂ M₁ M₂ : List UInt8}
    (hc₁ : ctx₁.length ≤ 255) (hc₂ : ctx₂.length ≤ 255)
    (hpk₁ : pk₁.length = n) (hpk₂ : pk₂.length = n)
    (h : encodeFramedMsgBytes ctx₁ pk₁ M₁ = encodeFramedMsgBytes ctx₂ pk₂ M₂) :
    ctx₁ = ctx₂ ∧ pk₁ = pk₂ ∧ M₁ = M₂ := by
  unfold encodeFramedMsgBytes at h
  simp only [List.cons_append, List.nil_append, List.cons.injEq, true_and] at h
  obtain ⟨hlenByte, hrest⟩ := h
  have hlenVal := congrArg UInt8.toNat hlenByte
  simp only [UInt8.toNat_ofNat'] at hlenVal
  rw [Nat.mod_eq_of_lt (by omega), Nat.mod_eq_of_lt (by omega)] at hlenVal
  rw [List.append_assoc, List.append_assoc] at hrest
  have hctxSplit := List.append_inj hrest hlenVal
  have hpkSplit := List.append_inj hctxSplit.2 (hpk₁.trans hpk₂.symm)
  exact ⟨hctxSplit.1, hpkSplit.1, hpkSplit.2⟩

/-- Uniform probability of a decidable event on a nonempty finite type `Ω`, in `ℝ`. -/
noncomputable def unifProb {Ω : Type} [Fintype Ω] (P : Ω → Prop) [DecidablePred P] : ℝ :=
  ((Finset.univ.filter P).card : ℝ) / (Fintype.card Ω : ℝ)

theorem unifProb_nonneg {Ω : Type} [Fintype Ω] (P : Ω → Prop) [DecidablePred P] :
    0 ≤ unifProb P := by
  unfold unifProb
  positivity

theorem unifProb_mono {Ω : Type} [Fintype Ω] {P Q : Ω → Prop} [DecidablePred P] [DecidablePred Q]
    (h : ∀ ω, P ω → Q ω) : unifProb P ≤ unifProb Q := by
  unfold unifProb
  apply div_le_div_of_nonneg_right _ (Nat.cast_nonneg _)
  have hsub : Finset.univ.filter P ⊆ Finset.univ.filter Q := by
    intro ω hω
    simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hω ⊢
    exact h ω hω
  exact_mod_cast Finset.card_le_card hsub

/-- **Fundamental lemma of game-playing (finite uniform space)**: if `f, g : Ω → Bool` agree
outside `Bad`, then `|Pr[f = true] - Pr[g = true]| ≤ Pr[Bad]`. -/
theorem fundamental_coupling_bool {Ω : Type} [Fintype Ω] [DecidableEq Ω]
    (f g : Ω → Bool) (Bad : Ω → Prop) [DecidablePred Bad]
    (hagree : ∀ ω, ¬ Bad ω → f ω = g ω) :
    |unifProb (fun ω => f ω = true) - unifProb (fun ω => g ω = true)| ≤ unifProb Bad := by
  have hdir : ∀ (u v : Ω → Bool), (∀ ω, ¬ Bad ω → u ω = v ω) →
      unifProb (fun ω => u ω = true) - unifProb (fun ω => v ω = true) ≤ unifProb Bad := by
    intro u v huv
    unfold unifProb
    rw [← sub_div]
    apply div_le_div_of_nonneg_right _ (Nat.cast_nonneg _)
    have hsub :
        Finset.univ.filter (fun ω => u ω = true) ⊆
          Finset.univ.filter (fun ω => v ω = true) ∪ Finset.univ.filter Bad := by
      intro ω hω
      simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_union] at hω ⊢
      by_cases hb : Bad ω
      · exact Or.inr hb
      · exact Or.inl (by rw [← huv ω hb, hω])
    have hcard :
        (Finset.univ.filter (fun ω => u ω = true)).card ≤
          (Finset.univ.filter (fun ω => v ω = true)).card + (Finset.univ.filter Bad).card :=
      (Finset.card_le_card hsub).trans (Finset.card_union_le _ _)
    have hcast :
        ((Finset.univ.filter (fun ω => u ω = true)).card : ℝ) ≤
          ((Finset.univ.filter (fun ω => v ω = true)).card : ℝ) +
            ((Finset.univ.filter Bad).card : ℝ) := by exact_mod_cast hcard
    linarith
  rw [abs_le]
  refine ⟨?_, hdir f g hagree⟩
  have hrev := hdir g f (fun ω hb => (hagree ω hb).symm)
  linarith

/-- **Sub-probability (`Option Bool`) coupling**: the identical `≤ Pr[Bad]` inequality holds for
aborting / `SPMF`-style `Option Bool` games (verifying no `none`-mass inequality obstruction). -/
theorem subprob_coupling_option_bool {Ω : Type} [Fintype Ω] [DecidableEq Ω]
    (f g : Ω → Option Bool) (Bad : Ω → Prop) [DecidablePred Bad]
    (hagree : ∀ ω, ¬ Bad ω → f ω = g ω) :
    |unifProb (fun ω => f ω = some true) - unifProb (fun ω => g ω = some true)| ≤ unifProb Bad := by
  have hres := fundamental_coupling_bool (fun ω => f ω == some true) (fun ω => g ω == some true)
    Bad (fun ω hb => by rw [hagree ω hb])
  simpa only [beq_iff_eq] using hres

section GrindingPatch

variable {GrKey Yt : Type} {C : ℕ}
  [Fintype GrKey] [DecidableEq GrKey]
  [Fintype Yt] [Nonempty Yt]
  (TargetSum : Yt → Prop) [DecidablePred TargetSum]

/-- A grinding row `row : Fin C → Yt` is good if at least one counter meets `TargetSum`. -/
def GoodRow (row : Fin C → Yt) : Prop := ∃ c : Fin C, TargetSum (row c)

instance (row : Fin C → Yt) : Decidable (GoodRow TargetSum row) :=
  Fintype.decidableExistsFintype

/-- The patched grinding table `patchG` replacing every failed row with the constant valid row
`fun _ => y₀` (`Ideal.Primitives.patchG`). -/
def patchG (y₀ : Yt) (G : GrKey → Fin C → Yt) : GrKey → Fin C → Yt :=
  fun k => if GoodRow TargetSum (G k) then G k else fun _ => y₀

omit [Fintype GrKey] [DecidableEq GrKey] [Fintype Yt] [Nonempty Yt] in
theorem patchG_grindComplete (y₀ : Yt) (hy₀ : TargetSum y₀) (hC : 0 < C)
    (G : GrKey → Fin C → Yt) (k : GrKey) : GoodRow TargetSum (patchG TargetSum y₀ G k) := by
  unfold patchG
  split_ifs with h
  · exact h
  · exact ⟨⟨0, hC⟩, hy₀⟩

omit [Fintype GrKey] [DecidableEq GrKey] [Fintype Yt] [Nonempty Yt] in
theorem patchG_eq_on_good (y₀ : Yt) (G : GrKey → Fin C → Yt) (S : Finset GrKey)
    (hgood : ∀ k ∈ S, GoodRow TargetSum (G k)) :
    ∀ k ∈ S, patchG TargetSum y₀ G k = G k := by
  intro k hk
  simp [patchG, hgood k hk]

/-- Exact probability that a single uniform grinding row fails to hit `TargetSum`:
`Pr[¬ GoodRow row] = (1 - p_target) ^ C`. -/
theorem prob_not_goodRow_eq :
    unifProb (fun row : Fin C → Yt => ¬ GoodRow TargetSum row) =
      (1 - unifProb TargetSum) ^ C := by
  have hYpos : (0 : ℝ) < (Fintype.card Yt : ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  have hfilter :
      Finset.univ.filter (fun row : Fin C → Yt => ¬ GoodRow TargetSum row) =
        Fintype.piFinset (fun _ : Fin C => Finset.univ.filter (fun y : Yt => ¬ TargetSum y)) := by
    ext row
    simp [GoodRow, Fintype.mem_piFinset]
  have hcard :
      (Finset.univ.filter (fun row : Fin C → Yt => ¬ GoodRow TargetSum row)).card =
        ((Finset.univ.filter (fun y : Yt => ¬ TargetSum y)).card) ^ C := by
    rw [hfilter, Fintype.card_piFinset_const]
  have hcomp :
      ((Finset.univ.filter (fun y : Yt => ¬ TargetSum y)).card : ℝ) =
        (Fintype.card Yt : ℝ) - ((Finset.univ.filter TargetSum).card : ℝ) := by
    have hadd := Finset.card_filter_add_card_filter_not (s := (Finset.univ : Finset Yt))
      (p := TargetSum)
    have hcast :
        ((Finset.univ.filter TargetSum).card : ℝ) +
          ((Finset.univ.filter (fun y : Yt => ¬ TargetSum y)).card : ℝ) =
          (Fintype.card Yt : ℝ) := by
      exact_mod_cast hadd
    linarith
  unfold unifProb
  rw [hcard, Fintype.card_fun, Fintype.card_fin, Nat.cast_pow, Nat.cast_pow, ← div_pow, hcomp]
  congr 1
  field_simp [ne_of_gt hYpos]

/-- Exact single-coordinate marginal probability for a uniform grinding table `G : GrKey → Fin C → Yt`. -/
theorem prob_table_not_goodRow_at (k : GrKey) :
    unifProb (fun G : GrKey → Fin C → Yt => ¬ GoodRow TargetSum (G k)) =
      (1 - unifProb TargetSum) ^ C := by
  let BadR : Finset (Fin C → Yt) :=
    Finset.univ.filter (fun row : Fin C → Yt => ¬ GoodRow TargetSum row)
  have hfilter :
      Finset.univ.filter (fun G : GrKey → Fin C → Yt => ¬ GoodRow TargetSum (G k)) =
        Fintype.piFinset (fun k' : GrKey => if k' = k then BadR else Finset.univ) := by
    ext G
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Fintype.mem_piFinset, BadR]
    constructor
    · intro h k'
      split_ifs with hk
      · subst hk; exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, h⟩
      · exact Finset.mem_univ _
    · intro h
      have hk := h k
      simp only [↓reduceIte, Finset.mem_filter, Finset.mem_univ, true_and] at hk
      exact hk
  have hcard :
      ((Finset.univ.filter (fun G : GrKey → Fin C → Yt => ¬ GoodRow TargetSum (G k))).card : ℝ) =
        (BadR.card : ℝ) * ((Fintype.card (Fin C → Yt) : ℝ)) ^ (Fintype.card GrKey - 1) := by
    rw [hfilter, Fintype.card_piFinset]
    have hsplit := Finset.mul_prod_erase (Finset.univ : Finset GrKey)
      (fun k' => (if k' = k then BadR else Finset.univ).card) (Finset.mem_univ k)
    rw [← hsplit]
    have hrest :
        ∏ k' ∈ Finset.univ.erase k, (if k' = k then BadR else Finset.univ).card =
          (Fintype.card (Fin C → Yt)) ^ (Fintype.card GrKey - 1) := by
      have hcongr :
          ∏ k' ∈ Finset.univ.erase k, (if k' = k then BadR else Finset.univ).card =
            ∏ _k' ∈ Finset.univ.erase k, Fintype.card (Fin C → Yt) := by
        refine Finset.prod_congr rfl fun k' hk' => ?_
        have hne : k' ≠ k := (Finset.mem_erase.mp hk').1
        simp [hne]
      rw [hcongr, Finset.prod_const, Finset.card_erase_of_mem (Finset.mem_univ k), Finset.card_univ]
    simp only [↓reduceIte, hrest, Nat.cast_mul, Nat.cast_pow]
  have htot :
      (Fintype.card (GrKey → Fin C → Yt) : ℝ) =
        (Fintype.card (Fin C → Yt) : ℝ) *
          ((Fintype.card (Fin C → Yt) : ℝ)) ^ (Fintype.card GrKey - 1) := by
    rw [Fintype.card_fun, Nat.cast_pow]
    have hpos : 1 ≤ Fintype.card GrKey := Finset.card_pos.mpr ⟨k, Finset.mem_univ k⟩
    rw [← pow_succ', Nat.sub_add_cancel hpos]
  have hne : ((Fintype.card (Fin C → Yt) : ℝ)) ^ (Fintype.card GrKey - 1) ≠ 0 := by
    have : 0 < Fintype.card (Fin C → Yt) := Fintype.card_pos
    positivity
  calc
    unifProb (fun G : GrKey → Fin C → Yt => ¬ GoodRow TargetSum (G k))
      = (BadR.card : ℝ) * ((Fintype.card (Fin C → Yt) : ℝ)) ^ (Fintype.card GrKey - 1) /
          ((Fintype.card (Fin C → Yt) : ℝ) *
            ((Fintype.card (Fin C → Yt) : ℝ)) ^ (Fintype.card GrKey - 1)) := by
          unfold unifProb; rw [hcard, htot]
    _ = (BadR.card : ℝ) / (Fintype.card (Fin C → Yt) : ℝ) := mul_div_mul_right _ _ hne
    _ = (1 - unifProb TargetSum) ^ C := prob_not_goodRow_eq TargetSum

/-- Union bound over any active set `S : Finset GrKey` of grinding rows. -/
theorem prob_bad_on_subset_le [DecidableEq Yt] (S : Finset GrKey) :
    unifProb (fun G : GrKey → Fin C → Yt => ∃ k ∈ S, ¬ GoodRow TargetSum (G k)) ≤
      (S.card : ℝ) * (1 - unifProb TargetSum) ^ C := by
  have hsub :
      Finset.univ.filter (fun G : GrKey → Fin C → Yt => ∃ k ∈ S, ¬ GoodRow TargetSum (G k)) ⊆
        S.biUnion (fun k => Finset.univ.filter (fun G : GrKey → Fin C → Yt => ¬ GoodRow TargetSum (G k))) := by
    intro G hG
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_biUnion] at hG ⊢
    exact hG
  have hcard :
      (Finset.univ.filter (fun G : GrKey → Fin C → Yt => ∃ k ∈ S, ¬ GoodRow TargetSum (G k))).card ≤
        ∑ k ∈ S, (Finset.univ.filter (fun G : GrKey → Fin C → Yt => ¬ GoodRow TargetSum (G k))).card :=
    (Finset.card_le_card hsub).trans Finset.card_biUnion_le
  have hdiv :
      unifProb (fun G : GrKey → Fin C → Yt => ∃ k ∈ S, ¬ GoodRow TargetSum (G k)) ≤
        ∑ k ∈ S, unifProb (fun G : GrKey → Fin C → Yt => ¬ GoodRow TargetSum (G k)) := by
    unfold unifProb
    rw [← Finset.sum_div]
    apply div_le_div_of_nonneg_right _ (Nat.cast_nonneg _)
    exact_mod_cast hcard
  refine hdiv.trans ?_
  have hsum :
      ∑ k ∈ S, unifProb (fun G : GrKey → Fin C → Yt => ¬ GoodRow TargetSum (G k)) =
        (S.card : ℝ) * (1 - unifProb TargetSum) ^ C := by
    simp_rw [prob_table_not_goodRow_at TargetSum]
    rw [Finset.sum_const, nsmul_eq_mul]
  exact le_of_eq hsum

/-- **Repair 5b (Unpatched `gameA_raw → gameA` statistical hop `≤ epsGc`, `FND-004661`)**:
For any global-ROM experiment `exp` depending on the grinding table `G` only on an active subset
`S : Finset GrKey` of serialized byte keys with `S.card ≤ Qg`, the total-variation distance
between unpatched `gameA_raw` (`exp G`) and patched `gameA` (`exp (patchG G)`) is bounded by
`epsGc = Qg * (1 - p_target) ^ C`. -/
theorem gameA_raw_to_gameA_le_epsGc [DecidableEq Yt] (y₀ : Yt) (S : Finset GrKey) (Qg : ℕ)
    (hScard : S.card ≤ Qg)
    (exp : (GrKey → Fin C → Yt) → Bool)
    (hlocal : ∀ G₁ G₂, (∀ k ∈ S, G₁ k = G₂ k) → exp G₁ = exp G₂) :
    |unifProb (fun G => exp G = true) - unifProb (fun G => exp (patchG TargetSum y₀ G) = true)| ≤
      (Qg : ℝ) * (1 - unifProb TargetSum) ^ C := by
  let Bad : (GrKey → Fin C → Yt) → Prop := fun G => ∃ k ∈ S, ¬ GoodRow TargetSum (G k)
  have hagree : ∀ G, ¬ Bad G → exp G = exp (patchG TargetSum y₀ G) := by
    intro G hnb
    apply hlocal
    intro k hk
    have hgood : GoodRow TargetSum (G k) := by
      by_contra hng
      exact hnb ⟨k, hk, hng⟩
    simp [patchG, hgood]
  have hcoup := fundamental_coupling_bool exp (fun G => exp (patchG TargetSum y₀ G)) Bad hagree
  have hunion := prob_bad_on_subset_le (C := C) TargetSum S
  have hrate_nonneg : 0 ≤ (1 - unifProb TargetSum) ^ C := by
    have hle1 : unifProb TargetSum ≤ 1 := by
      unfold unifProb
      have hYpos : (0 : ℝ) < (Fintype.card Yt : ℝ) := Nat.cast_pos.mpr Fintype.card_pos
      rw [div_le_one hYpos]
      exact_mod_cast Finset.card_le_univ (Finset.univ.filter TargetSum)
    exact pow_nonneg (by linarith) C
  have hQg : (S.card : ℝ) * (1 - unifProb TargetSum) ^ C ≤ (Qg : ℝ) * (1 - unifProb TargetSum) ^ C :=
    mul_le_mul_of_nonneg_right (by exact_mod_cast hScard) hrate_nonneg
  exact hcoup.trans (hunion.trans hQg)

end GrindingPatch

end Part5_GameARawEpsGc

end ShrincsReview.Track1Repairs
