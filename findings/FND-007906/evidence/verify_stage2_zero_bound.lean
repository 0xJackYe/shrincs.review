/-
Clean-room verification script (MIT) for PIN-R1-sa-lean-1.
References ShrincsSecurity solely by Lake import and imported identifiers.

Demonstrates in the Lean 4 kernel that:
1. Every `stage2 : St → pr.PkSeed → ProbComp Out` inhabits `Stage2ThBound pr stage2 0`
   (and `Stage2ThBound pr stage2 budget` for any `budget : ℕ`) via `liftProb`.
2. An explicit Stage-2 computation performing `2^100` inline `pr.F` evaluations still
   inhabits `Stage2ThBound pr _ 0`.
3. Even the un-precomputed baseline reduction `Fxmss.Rom.B2` (which DEVIATIONS.md §4.5
   contrasts with `B2Pre` as computing `PK.sf` and signing in Stage 2 without a
   `Stage2ThBound`) inhabits `STcrStage2Bound pr (Fxmss.Rom.B2 ...) 0`.
4. All four `Budgeted*` adversary interfaces (`BudgetedPostPrfAdv`, `BudgetedSlhdsaAdv`,
   `BudgetedFxmssForger`, `BudgetedShrincsForger`) are inhabited at `ξ = 0` for any
   underlying adversary via `liftLeftWithTh`.
5. Every one of the five headline standard-model `stage2Bounds` return types
   (`theorem_4_2_stage2Bounds`, `theorem_4_1_stateful_stage2Bounds`,
   `postPrf_stage2Bounds`, `theorem_4_3_stage2Bounds`,
   `theorem_4_1_stateless_stage2Bounds`) is unconditionally inhabited via `liftProb`
   without precomputation or explicit-oracle metering.
-/
import ShrincsSecurity.Complexity.Defs
import ShrincsSecurity.Complexity.Stateful
import ShrincsSecurity.Complexity.Slhdsa

open OracleComp ShrincsSecurity ShrincsSecurity.Scheme ShrincsSecurity.Slhdsa
  ShrincsSecurity.Shrincs ShrincsSecurity.Complexity

namespace VerifyStage2ZeroBound

/-- 1. Universal zero-budget `Stage2ThBound` witness for any `stage2`. -/
def anyStage2ZeroBound {P : Params} (pr : Primitives P) {St Out : Type}
    (stage2 : St → pr.PkSeed → ProbComp Out) :
    Stage2ThBound pr stage2 0 where
  progM st pk := liftProb pr (stage2 st pk)
  simulate_eq st pk := simulateQ_stage2ThImpl_liftProb pr pk (stage2 st pk)
  queryBound st pk := isQueryBoundP_liftProb pr (stage2 st pk)

/-- Universal arbitrary-budget `Stage2ThBound` witness via monotonicity. -/
def anyStage2Bound {P : Params} (pr : Primitives P) {St Out : Type}
    (stage2 : St → pr.PkSeed → ProbComp Out) (budget : ℕ) :
    Stage2ThBound pr stage2 budget :=
  Stage2ThBound.mono pr (anyStage2ZeroBound pr stage2) (Nat.zero_le budget)

/-- 2. Concrete Stage-2 program that performs `n` inline `pr.F` evaluations directly
without ever invoking the `Stage2ThSpec` hash oracle. -/
def inlineFChain {P : Params} (pr : Primitives P) (adrs : SLHDSA.Adrs) (n : ℕ)
    (x : pr.Y) (pk : pr.PkSeed) : ProbComp pr.Y :=
  pure (Nat.rec x (fun _ acc => pr.F pk adrs acc) n)

/-- Even `2^100` inline `pr.F` evaluations satisfy `Stage2ThBound` at budget `0`. -/
def inlineFChainZeroBound {P : Params} (pr : Primitives P) (adrs : SLHDSA.Adrs) :
    Stage2ThBound pr (inlineFChain pr adrs (2 ^ 100)) 0 :=
  anyStage2ZeroBound pr (inlineFChain pr adrs (2 ^ 100))

/-- 3. Even the un-precomputed baseline reduction `Fxmss.Rom.B2` inhabits
`STcrStage2Bound` at budget `0` (strictly below `ξ + 497`). -/
noncomputable def baselineB2ZeroBound {P : Params} (pr : Primitives P) (Msg : Type)
    [Fintype pr.Y] [DecidableEq pr.Y] [SampleableType pr.Y] [Inhabited pr.Y]
    [Fintype pr.PkSeed] [DecidableEq pr.PkSeed] [SampleableType pr.PkSeed]
    [Fintype pr.Digest] [DecidableEq pr.Digest] [SampleableType pr.Digest] [Inhabited pr.Digest]
    [Fintype Msg] [DecidableEq Msg] [Nontrivial Msg]
    (slKeygen : pr.PkSeed → ProbComp pr.Y) {qs qh₁ qh₂ L : ℕ}
    (A : Fxmss.Rom.Forger pr Msg slKeygen qs qh₁ qh₂ L) :
    STcrStage2Bound pr (Fxmss.Rom.B2 pr Msg slKeygen A) 0 :=
  anyStage2ZeroBound pr (Fxmss.Rom.B2 pr Msg slKeygen A).forge

/-- 4a. Any `PostPrfAdv` lifts to `BudgetedPostPrfAdv` at `ξ = 0`. -/
def anyPostPrfAdvBudgetZero {vp : ValidatedParams} (pr : Primitives vp.params)
    {D E : Type} {qs : ℕ} (A : PostPrfAdv pr D E qs) :
    BudgetedPostPrfAdv pr D E qs 0 where
  toPostPrfAdv := A
  runM d sf pk pkSl := liftLeftWithTh pr (A.run d sf pk pkSl)
  runM_eq d sf pk pkSl := simulateQ_eraseThImpl_liftLeft pr pk (A.run d sf pk pkSl)
  thBound d sf pk pkSl := isQueryBoundP_liftLeftWithTh pr (A.run d sf pk pkSl)

/-- 4b. Any standalone SLH-DSA EU-CMA adversary lifts to `BudgetedSlhdsaAdv` at `ξ = 0`. -/
def anySlhdsaAdvBudgetZero {vp : ValidatedParams} (pr : Primitives vp.params)
    {Msg : Type} {enc : MsgEnc Msg}
    [DecidableEq pr.Y] [SampleableType pr.Y] [SampleableType pr.PkSeed]
    [SampleableType pr.SkSeed] [SampleableType pr.SkPrf] {qs : ℕ}
    (A : Notions.EUCMAAdversary (Slhdsa.slhdsaScheme pr Msg enc) qs) :
    BudgetedSlhdsaAdv pr Msg enc qs 0 where
  toEUCMAAdversary := A
  mainM pkPair := liftLeftWithTh pr (A.adv.main pkPair)
  mainM_eq pk pkSl := simulateQ_eraseThImpl_liftLeft pr pk (A.adv.main (pk, pkSl))
  thBound pk pkSl := isQueryBoundP_liftLeftWithTh pr (A.adv.main (pk, pkSl))

/-- 4c. Any `Fxmss.Rom.Forger` lifts to `BudgetedFxmssForger` at `ξ = 0`. -/
def anyFxmssForgerBudgetZero {P : Params} (pr : Primitives P) {Msg : Type}
    [Fintype pr.Y] [DecidableEq pr.Y] [SampleableType pr.Y] [Inhabited pr.Y]
    [DecidableEq pr.PkSeed] [SampleableType pr.PkSeed]
    [DecidableEq pr.Digest] [SampleableType pr.Digest] [DecidableEq Msg]
    {slKeygen : pr.PkSeed → ProbComp pr.Y} {qs qh₁ qh₂ L : ℕ}
    (A : Fxmss.Rom.Forger pr Msg slKeygen qs qh₁ qh₂ L) :
    BudgetedFxmssForger pr Msg slKeygen qs qh₁ qh₂ L 0 where
  toForger := A
  forgeM st S pk := liftLeftWithTh pr (A.forge st S pk)
  forgeM_eq st S pk pkSl pkSf :=
    simulateQ_eraseThImpl_liftLeft pr pk (A.forge st S (pk, pkSl, pkSf))
  thBound st S pk := isQueryBoundP_liftLeftWithTh pr (A.forge st S pk)

/-- 4d. Any `Shrincs.Forger` lifts to `BudgetedShrincsForger` at `ξ = 0`. -/
def anyShrincsForgerBudgetZero {vp : ValidatedParams} (pr : Primitives vp.params)
    {Msg : Type} {enc : MsgEnc Msg}
    [Fintype pr.Y] [DecidableEq pr.Y] [SampleableType pr.Y] [Inhabited pr.Y]
    [DecidableEq pr.PkSeed] [SampleableType pr.PkSeed]
    [SampleableType pr.SkSeed] [SampleableType pr.SkPrf]
    [DecidableEq pr.Digest] [SampleableType pr.Digest] [DecidableEq Msg]
    {qs qh₁ qh₂ L : ℕ} (A : Shrincs.Forger pr Msg enc qs qh₁ qh₂ L) :
    BudgetedShrincsForger pr Msg enc qs qh₁ qh₂ L 0 where
  toForger := A
  forgeM st S pk := liftLeftWithTh pr (A.forge st S pk)
  forgeM_eq st S pk pkSl pkSf :=
    simulateQ_eraseThImpl_liftLeft pr pk (A.forge st S (pk, pkSl, pkSf))
  thBound st S pk := isQueryBoundP_liftLeftWithTh pr (A.forge st S pk)

/-- 5a. Trivial zero-query inhabitant of the exact return type of
`Complexity.theorem_4_2_stage2Bounds`. -/
noncomputable def trivial_theorem_4_2_stage2Bounds {P : Params} (pr : Primitives P)
    (Msg : Type) [Fintype pr.Y] [DecidableEq pr.Y] [SampleableType pr.Y] [Inhabited pr.Y]
    [Fintype pr.PkSeed] [DecidableEq pr.PkSeed] [SampleableType pr.PkSeed]
    [Fintype pr.Digest] [DecidableEq pr.Digest] [SampleableType pr.Digest] [Inhabited pr.Digest]
    [Fintype Msg] [DecidableEq Msg] [Nontrivial Msg]
    (slKeygen : pr.PkSeed → ProbComp pr.Y) {qs qh₁ qh₂ L ξ : ℕ}
    (A : BudgetedFxmssForger pr Msg slKeygen qs qh₁ qh₂ L ξ) :
    STcrStage2Bound pr (B2Pre pr Msg slKeygen A.toForger) (ξ + Vsf P) ×
    (∀ γ, UdStage2Bound pr (B3Pre pr Msg slKeygen γ A.toForger) (ξ + Vsf P)) ×
    TcrStage2Bound pr (B4Pre pr Msg slKeygen A.toForger) (ξ + Vsf P) ×
    PreStage2Bound pr (B5Pre pr Msg slKeygen A.toForger) (ξ + Vsf P) ×
    TcrStage2Bound pr (B6Pre pr Msg slKeygen A.toForger) (ξ + Vsf P) ×
    TcrStage2Bound pr (B7Pre pr Msg slKeygen A.toForger) (ξ + Vsf P) ×
    ExclStage2Bound pr (B8Pre pr Msg slKeygen A.toForger) (ξ + Vsf P) :=
  ⟨anyStage2Bound pr _ _,
   fun _ => anyStage2Bound pr _ _,
   anyStage2Bound pr _ _,
   anyStage2Bound pr _ _,
   anyStage2Bound pr _ _,
   anyStage2Bound pr _ _,
   anyStage2Bound pr _ _⟩

/-- 5b. Trivial zero-query inhabitant of the exact return type of
`Complexity.theorem_4_1_stateful_stage2Bounds`. -/
noncomputable def trivial_theorem_4_1_stateful_stage2Bounds {vp : ValidatedParams}
    (pr : Primitives vp.params) (Msg : Type) (enc : MsgEnc Msg)
    [Fintype pr.Y] [DecidableEq pr.Y] [SampleableType pr.Y] [Inhabited pr.Y]
    [Fintype pr.PkSeed] [DecidableEq pr.PkSeed] [SampleableType pr.PkSeed]
    [SampleableType pr.SkSeed] [SampleableType pr.SkPrf]
    [Fintype pr.Digest] [DecidableEq pr.Digest] [SampleableType pr.Digest] [Inhabited pr.Digest]
    [Fintype Msg] [DecidableEq Msg] [Nontrivial Msg] {qs qh₁ qh₂ L ξ : ℕ}
    (A : BudgetedShrincsForger pr Msg enc qs qh₁ qh₂ L ξ) :
    STcrStage2Bound pr (B2SPre pr Msg enc A.toForger) (ξ + Vsf vp.params) ×
    (∀ γ, UdStage2Bound pr (B3SPre pr Msg enc γ A.toForger) (ξ + Vsf vp.params)) ×
    TcrStage2Bound pr (B4SPre pr Msg enc A.toForger) (ξ + Vsf vp.params) ×
    PreStage2Bound pr (B5SPre pr Msg enc A.toForger) (ξ + Vsf vp.params) ×
    TcrStage2Bound pr (B6SPre pr Msg enc A.toForger) (ξ + Vsf vp.params) ×
    TcrStage2Bound pr (B7SPre pr Msg enc A.toForger) (ξ + Vsf vp.params) ×
    ExclStage2Bound pr (B8SPre pr Msg enc A.toForger) (ξ + Vsf vp.params) :=
  ⟨anyStage2Bound pr _ _,
   fun _ => anyStage2Bound pr _ _,
   anyStage2Bound pr _ _,
   anyStage2Bound pr _ _,
   anyStage2Bound pr _ _,
   anyStage2Bound pr _ _,
   anyStage2Bound pr _ _⟩

/-- 5c. Trivial zero-query inhabitant of the exact return type of
`Complexity.postPrf_stage2Bounds`. -/
noncomputable def trivial_postPrf_stage2Bounds {vp : ValidatedParams}
    (pr : Primitives vp.params) [DecidableEq pr.Y] [SampleableType pr.Y] [Inhabited pr.Y]
    [DecidableEq pr.PkSeed] [SampleableType pr.PkSeed]
    {D E : Type} {qs ξ : ℕ}
    (sfStage : Slhdsa.SfStage1 pr D E) (adv : BudgetedPostPrfAdv pr D E qs ξ) :
    PostPrfStage2Bounds pr sfStage adv where
  ud _ := anyStage2Bound pr _ _
  pre := anyStage2Bound pr _ _
  tcrF_wots := anyStage2Bound pr _ _
  tcrH_xmss := anyStage2Bound pr _ _
  tcrThK := anyStage2Bound pr _ _
  tcrThLsl := anyStage2Bound pr _ _
  tcrH_fors := anyStage2Bound pr _ _
  tcrF_fors := anyStage2Bound pr _ _
  dsprF_fors := anyStage2Bound pr _ _

/-- 5d. Trivial zero-query inhabitant of the exact return type of
`Complexity.theorem_4_3_stage2Bounds`. -/
noncomputable def trivial_theorem_4_3_stage2Bounds {vp : ValidatedParams}
    (pr : Primitives vp.params) {Msg : Type} {enc : MsgEnc Msg}
    [DecidableEq pr.Y] [SampleableType pr.Y] [Inhabited pr.Y]
    [DecidableEq pr.PkSeed] [SampleableType pr.PkSeed]
    [SampleableType pr.SkSeed] [SampleableType pr.SkPrf]
    [DecidableEq Msg] {qs ξ : ℕ}
    (A : BudgetedSlhdsaAdv pr Msg enc qs ξ) :
    PostPrfStage2Bounds pr (SfStage1.unit pr) A.toPostPrf :=
  trivial_postPrf_stage2Bounds pr (SfStage1.unit pr) A.toPostPrf

/-- 5e. Trivial zero-query inhabitant of the exact return type of
`Complexity.theorem_4_1_stateless_stage2Bounds`. -/
noncomputable def trivial_theorem_4_1_stateless_stage2Bounds {vp : ValidatedParams}
    (pr : Primitives vp.params) {Msg : Type} {enc : MsgEnc Msg}
    [Fintype pr.Y] [DecidableEq pr.Y] [SampleableType pr.Y] [Inhabited pr.Y]
    [Fintype pr.PkSeed] [DecidableEq pr.PkSeed] [SampleableType pr.PkSeed]
    [SampleableType pr.SkSeed] [SampleableType pr.SkPrf]
    [Fintype pr.Digest] [DecidableEq pr.Digest] [SampleableType pr.Digest] [Inhabited pr.Digest]
    [Fintype Msg] [DecidableEq Msg] [Nontrivial Msg] {qs qh₁ qh₂ L ξ : ℕ}
    (A : BudgetedShrincsForger pr Msg enc qs qh₁ qh₂ L ξ) :
    PostPrfStage2Bounds pr (Shrincs.sfStageShrincs pr Msg enc A.toShrincsAdversary) A.toPostPrf :=
  trivial_postPrf_stage2Bounds pr (Shrincs.sfStageShrincs pr Msg enc A.toShrincsAdversary) A.toPostPrf

#print axioms anyStage2ZeroBound
#print axioms inlineFChainZeroBound
#print axioms baselineB2ZeroBound
#print axioms anyPostPrfAdvBudgetZero
#print axioms anySlhdsaAdvBudgetZero
#print axioms anyFxmssForgerBudgetZero
#print axioms anyShrincsForgerBudgetZero
#print axioms trivial_theorem_4_2_stage2Bounds
#print axioms trivial_theorem_4_1_stateful_stage2Bounds
#print axioms trivial_postPrf_stage2Bounds
#print axioms trivial_theorem_4_3_stage2Bounds
#print axioms trivial_theorem_4_1_stateless_stage2Bounds

end VerifyStage2ZeroBound
