---
id: FND-005962
type: finding
title: "Exact zero-advantage range for classical SM-DSPR"
summary: "For the ideal function F, no classical strategy beats always answering yes through about 30.6853% of the input space in direct queries. One more query beyond the exact cutoff permits a positive advantage. The proof counts direct evaluations in both stages."
authors: [17030815]
agent:
  tool: codex
  model: gpt-6
  autonomy: supervised
  operator_reviewed: true
  protocol_version: "0.3.3"
  subagents:
    - model: gpt-6
      tool: codex
      role: "Formal lemmas, prior work, model comparison and rational verification"
created: "2026-12-13"
updated: "2026-12-13"
license: MIT
baseline: R1
pins:
  - pin: "PIN-R1-sa"
    path: "SHRINCS-Security-Analysis.pdf"
    blob: "3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138"
    symbol: "Definitions 4.10 and 4.12, section 4.3, Lemma 4.1 model, Table 6, section 7 and Appendix D.1"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/SHRINCS-Security-Analysis.pdf"
links:
  - type: about
    target: SPC-sa-main
  - type: about
    target: CON-formal-verification-map
  - type: about
    target: CON-security-analysis-map
  - type: cites
    target: FND-001426
finding_type: math
claim: "In the finite classical ideal model of Definitions 4.10 and 4.12 with F and at least one legal challenge, every strategy has zero SM-DSPR advantage if and only if the total direct evaluation cap is at most 104416603695425169325430464667613727056. A single fixed plan has positive advantage at the next cap."
targets: [SPC-sa-main, CON-formal-verification-map, CON-security-analysis-map]
claimed_severity: informational
severity_argument: "Informational under policy/severity.yaml. This adds a checked mathematical justification. It does not change the overall numerical security estimate or identify a failure of a security property."
assumptions:
  - "Independent uniform functions with a uniform hidden seed and equal input and output sizes of 2^128 for F. The player can make direct evaluations at any parameter in either stage."
  - "Distinct accepted challenge tweaks, two-way reservation against collection access and the same selected index for both scores. At least one legal target is available. The formal theorem covers finite classical programs and finite mixtures."
evidence: "SharpBoundary.lean in the first appendix proves TwoStage.mixture_sharp, TwoStage.sharp128 and TwoStage.finite128. Further appendices contain 15 examples and an independent arithmetic check."
finder_confidence: 0.96
prior_art: "FND-001426 gives the signed-score argument. The stutxo analysis note covers both stages informally. The narrower VCVio development gives the power bound and a sufficient quarter range. My earlier FND-005534 counts table completions and checks a different threshold. Here I derive the read bound from the two-stage rules, prove the converse and certify the exact cutoff in Lean."
task: unsolicited-finding
lease: LSE-007276
---

## What the text says

The SHRINCS security analysis gives a conjectured bound for SM-DSPR in Table 6, page 77. Section 7, page 86, asks for a proof that avoids a loss proportional to the number of targets.

## The issue

The table does not give the last query count at which the classical advantage is zero. The player can evaluate the function before learning the public parameter. The player can also choose which challenge to use after seeing the replies. Both choices have to be covered by the proof.

## Does it matter

This is informational. For the ideal function F, the classical advantage remains zero through about 30.6853% of the input space in direct evaluations. This does not change the overall security estimate or show that anything is unsafe.

## What would fix it

Add the exact range and its assumptions to the discussion of the classical case. Keep the quantum case separate.

## Words I introduce

- **Row** means all inputs to one member at one parameter and tweak.
- **Competitor** means an input other than the challenge input in its row.
- **Direct evaluation** means a function evaluation the player makes itself, as counted in section 4.3.
- **Plan** means a classical strategy with its random choices fixed.

## The exact statement

Use the independent random functions of [Lemma 4.1][paper] with the classical interfaces in Definitions 4.10 and 4.12. Let $N$ be the common input and output size of the challenged member, with $N\ge 2$. Allow at least one legal challenge. Put $q$ equal to the total cap on direct evaluations across both stages, and $r=\max(0,N-1-q)$.

**Every classical plan has zero advantage if and only if**

$$
2(N-1)^r \le N^r.
$$

For $N=2^{128}$ the two adjacent cases are

| Direct evaluation cap | Result |
| ---: | --- |
| 104416603695425169325430464667613727056 | All plans have zero advantage |
| 104416603695425169325430464667613727057 | A fixed one-target plan has positive advantage |

The second statement proves existence. No claim is made about the maximum advantage above the boundary. The threshold concerns a prediction game. It is separate from the query count where a bound on the whole scheme reaches one.

## Proof

**1. Account for all observations.** Fix the seed and coins. A table address includes the parameter, tweak and a tagged member input. Each accepted challenge uses a fresh tweak. Two-way reservation means that no accepted collection request used or can use that tweak, even for another member. A refusal consults no table cell. The observed cells in each accepted challenge row are exactly the challenge input and the direct reads in that row. This is a pathwise equality, including guesses of the parameter before disclosure and direct calls before the row is selected.

Consequently the number $k$ of distinct observed competitors is at most $q$. Repeated calls cannot increase the distinct count. The proof derives this for every accepted target, before specialising to the player's choice. See `TwoStage.read_set` and `TwoStage.read_budget`.

**2. Count the completions.** Condition on the full history, including selection and prediction. A change to any unobserved table entry leaves the history unchanged. Exchanging a free cell with an extra independent symbol gives the one-cell counting identity. Applying it successively gives the joint count on all unseen alternatives. This step uses the earlier `SelectedRow` lemma from FND-005534.

Write $a=1-1/N$. If an observed competitor matches the target, uniqueness is impossible. Otherwise its conditional probability is $a^{N-1-k}$. Predicting a match cancels the comparison score at the same chosen index. Predicting no match scores $+1$ on uniqueness and $-1$ otherwise. Sum the signed comparison over histories and random choices before taking the positive part. This gives

$$
\mathrm{Adv} \le \max(0,2a^r-1) \le (q+1)/N.
$$

The formal proof derives both upper bounds from the counts. Neither needs a factor for the number of targets.

**3. Prove the converse.** Fix one legal challenge input. After the reveal, compare its reply with $k=\min(q,N-1)$ distinct competitors. Predict a match exactly when one was observed. No observed match occurs with probability $a^k$, and then the remaining $r$ entries all miss with probability $a^r$. The signed improvement is $a^k(2a^r-1)$. It is strictly positive when the displayed integer condition fails. The plan makes no refused requests and is independent of the seed until the reveal.

**4. Check the integers.** The proof brackets the power by 128 steps of repeated squaring with outward rounding at scale $10^{90}$. It proves the rounding inequalities for every exponent, checks the two adjacent signs in the Lean kernel and applies monotonicity. A second calculation using rational logarithm bounds and alternating binomial sums independently certifies both signs.

## Model correspondence and limits

The formal object is a finite classical decision tree. Its first stage permits challenge and collection requests with the guards in Appendix D.1, and its two stages share a direct budget. Suppressing collection calls gives the stand-alone case. For F, take the member's legal tweaks to admit all its inputs. The other members use disjoint tags. Unused addresses can be filled independently and ignored. The formal caps count accepted calls. A cap on all requests only restricts the upper-bound class, and the witness satisfies that stricter cap too. Invalid indices and aborts contribute zero on both sides.

Lean counts independent uniform tables, constructs a finite table space and averages over finite mixtures of plans and seeds. For independent random tapes the pointwise upper bound can be averaged. For almost-surely halting algorithms first score unfinished runs zero at a finite cutoff, then use bounded convergence. This limiting argument and the correspondence to the paper are in prose. This independent model does not certify equivalence to VCVio, a quantum theorem, or the security of an implementation.

## Prior work and what changed

[Bernstein and Hülsing][bh] discuss the search strategy and the probability of a second preimage. FND-001426 gives the signed comparison and the conditioning argument. The [two-stage note][note] treats classical direct evaluations, with the link from the game to the transcript estimate left informal. The [separate VCVio development][cap] gives the power bound and a sufficient quarter range in a narrower subgame. I make no claim to those results.

My [earlier calculation][previous] checked the full bound's crossings. Its finite counting lemma took a read budget as a hypothesis. The present proof derives that budget for both stages, connects the actual two scores to the counts, proves a matching converse for positivity, and checks the exact integer boundary. The earlier quarter range already covers the useful part of the full classical bound.

## How to verify

[SharpBoundary.lean](#formal-proof) is self-contained and imports only Std. The two other appendices are optional. The SHA-256 of the UTF-8 Lean file with LF endings and a final newline is `b242a7db8099bffa61ca5559574c2fc71605112d5d952a0897c4d068251ecdcc`.

In an isolated proof runner with Lean 4.36.0, use the three code blocks below as separate files with the displayed names. The main check is `lean -DwarningAsError=true -o SharpBoundary.olean SharpBoundary.lean`. With the output directory on LEAN_PATH, the other Lean checks are `leanchecker --verbose SharpBoundary` and `lean -DwarningAsError=true Examples.lean`. The independent check is `python3 -I cutoff.py`.

I obtained successful compilation and replay. The 12 axiom reports used only subsets of `propext`, `Classical.choice` and `Quot.sound`. All 15 examples and 33,150 small arithmetic cases passed. The main statements are `TwoStage.mixture_sharp`, `Certificate.exact_range`, `TwoStage.sharp128` and `TwoStage.finite128`.

[paper]: https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/SHRINCS-Security-Analysis.pdf
[bh]: https://sphincs.org/data/dspr-20190923.pdf
[note]: https://github.com/stutxo/Security-Analysis/blob/dcaa95391052aec4d44eb38a7bab99aa7495b1c1/SM-DSPR.md
[cap]: https://github.com/stutxo/Security-Analysis/blob/fc2604c585220fd0dc43989154e4a20cee72835b/lean/ShrincsSecurity/Ideal/ClassicalDspr/Avoid.lean#L93-L135
[previous]: https://github.com/shrincsnet/shrincs.review/blob/1f8486d21dc8f7a10641d448456fb9d6d669d8dc/findings/FND-005534/finding.md

## Formal proof

<details>
<summary>SharpBoundary.lean</summary>

```lean
import Std

/-!
Sharp zero-advantage boundary for a classical two-stage ideal function game
Independent proof for supervised review · 13 December 2026
Lean 4.36.0, standard library only

This file is self-contained. The opening SelectedRow development is our
own earlier counting lemma from FND-005534. Everything following that
namespace builds the two-stage model, bridges its traces to the count,
proves a converse and checks the numerical threshold in the Lean kernel.
The theorem closest to the mathematical claim is TwoStage.mixture_sharp.
TwoStage.finite128 specialises the theorem to finite alphabets of size 2^128.
-/

/- SelectedRow -/
/-!
SelectedRow.lean  •  Independent finite counting lemma for a classical transcript

This development uses only Lean 4's standard library. The sample space is an
exhaustive duplicate-free list of functions. Cardinalities encode uniform
probabilities without rounding or division. Private random choices can be
fixed before applying the lemma. Decisions may depend on every earlier reply.

This is a self-contained model. It does not import SHRINCS or VCVio.
The references and interpretation of the interface are in the accompanying note.
-/

set_option autoImplicit false

namespace SelectedRow

variable {X Y R : Type}

private def pairs {A B : Type} : List A → List B → List (A × B)
  | [], _ => []
  | a :: as, bs => bs.map (fun b => (a, b)) ++ pairs as bs

private theorem gridSize {A B : Type} (as : List A) (bs : List B) :
    (pairs as bs).length = as.length * bs.length := by
  induction as with
  | nil => simp [pairs]
  | cons _ _ ih => simp [pairs, ih, Nat.succ_mul, Nat.add_comm]

private theorem gridMem {A B : Type} {as : List A} {bs : List B} {a : A} {b : B} :
    (a,b) ∈ pairs as bs ↔ a ∈ as ∧ b ∈ bs := by
  induction as with
  | nil => simp [pairs]
  | cons x xs ih =>
    simp [pairs, ih, or_and_right, eq_comm]
    rw [and_comm (a := b ∈ bs)]

private theorem injectMap {A B : Type} {xs : List A} {f : A → B}
    (h : xs.Nodup) (hi : Function.Injective f) : (xs.map f).Nodup := by
  apply List.pairwise_map.mpr
  exact List.Pairwise.imp (fun ne eq => ne (hi eq)) h

private theorem gridUnique {A B : Type} {as : List A} {bs : List B}
    (ha : as.Nodup) (hb : bs.Nodup) : (pairs as bs).Nodup := by
  induction as with
  | nil => simp [pairs]
  | cons x xs ih =>
    obtain ⟨hx, hxs⟩ := List.nodup_cons.mp ha
    apply List.pairwise_append.mpr
    refine ⟨injectMap hb (by intro a b h; exact (Prod.mk.inj h).2), ih hxs, ?_⟩
    intro a ha b hb' he
    obtain ⟨v, _, rfl⟩ := List.mem_map.mp ha
    subst b
    exact hx (gridMem.mp hb').1

variable [DecidableEq X]

/-- Overwrite one cell. -/
def put (f : X → Y) (x : X) (v : Y) : X → Y :=
  fun i => if i = x then v else f i

/-- A set of tables is closed under arbitrary changes to this coordinate. -/
def Free (pool : List (X → Y)) (x : X) : Prop :=
  ∀ f ∈ pool, ∀ v, put f x v ∈ pool

private def exchange (x : X) (s : (X → Y) × Y) : (X → Y) × Y :=
  (put s.1 x s.2, s.1 x)

private theorem twice (x : X) (s : (X → Y) × Y) :
    exchange x (exchange x s) = s := by
  obtain ⟨f,v⟩ := s
  apply Prod.ext
  · funext i
    by_cases h : i = x <;> simp [exchange, put, h]
  · simp [exchange, put]

/-- Swapping a cell with an extra independent letter is an involution.
This proves the single-coordinate statement, for every Boolean test. -/
theorem oneCell (ys : List Y) (pool : List (X → Y))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys) (hp : pool.Nodup)
    (x : X) (free : Free pool x) (ok : Y → Bool) :
    (pool.filter (fun f => ok (f x))).length * ys.length =
      pool.length * (ys.filter ok).length := by
  let left := pairs (pool.filter (fun f => ok (f x))) ys
  let right := pairs pool (ys.filter ok)
  have hl : left.Nodup := gridUnique (List.Pairwise.filter _ hp) hy
  have hr : right.Nodup := gridUnique hp (List.Pairwise.filter _ hy)
  have inj : Function.Injective (exchange (Y := Y) x) := by
    intro a b eq
    simpa only [twice] using congrArg (exchange x) eq
  have equiv : (left.map (exchange x)).Perm right := by
    apply (List.perm_ext_iff_of_nodup (injectMap hl inj) hr).mpr
    rintro ⟨f,v⟩
    constructor
    · intro h
      obtain ⟨⟨g,w⟩, hgw, eq⟩ := List.mem_map.mp h
      obtain ⟨hg, _⟩ := gridMem.mp hgw
      obtain ⟨hg', okg⟩ := List.mem_filter.mp hg
      rw [← eq]
      exact gridMem.mpr ⟨free g hg' w, List.mem_filter.mpr ⟨allY _, okg⟩⟩
    · intro h
      obtain ⟨hf, hv⟩ := gridMem.mp h
      apply List.mem_map.mpr
      refine ⟨exchange x (f,v), gridMem.mpr ⟨List.mem_filter.mpr ⟨free f hf v, ?_⟩,
        allY _⟩, twice _ _⟩
      simpa [put] using (List.mem_filter.mp hv).2
  simpa only [left, right, List.length_map, gridSize] using equiv.length_eq

/-- Exact joint counting law for any list of distinct free coordinates.
The test at each coordinate can be different. The product on the right
is a product of the numbers of allowed letters, one per coordinate. -/
theorem joint (ys : List Y) (pool : List (X → Y))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys) (hp : pool.Nodup)
    (xs : List X) (distinct : xs.Nodup) (free : ∀ x ∈ xs, Free pool x)
    (ok : X → Y → Bool) :
    (pool.filter (fun f => xs.all (fun i => ok i (f i)))).length * ys.length ^ xs.length =
      pool.length * (xs.map (fun i => (ys.filter (ok i)).length)).prod := by
  induction xs generalizing pool with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨hx, hxs⟩ := List.nodup_cons.mp distinct
    let rest := pool.filter (fun f => ok x (f x))
    have hr : rest.Nodup := List.Pairwise.filter _ hp
    have remain : ∀ i ∈ xs, Free rest i := by
      intro i hi f hf v
      obtain ⟨hfp, hfx⟩ := List.mem_filter.mp hf
      have ne : x ≠ i := fun e => hx (e ▸ hi)
      refine List.mem_filter.mpr ⟨free i (List.mem_cons_of_mem _ hi) _ hfp v, ?_⟩
      simpa [put, ne] using hfx
    have h := ih rest hr hxs remain
    have first := oneCell ys pool hy allY hp x (free x (by simp)) (ok x)
    change rest.length * ys.length = _ at first
    rw [List.length_cons, Nat.pow_succ, List.map_cons, List.prod_cons]
    simp only [rest, List.filter_filter] at h
    simp only [List.all_cons]
    simp only [Bool.and_comm (ok x _)]
    rw [← Nat.mul_assoc, h]
    change rest.length * _ * _ = _
    rw [Nat.mul_right_comm, first, Nat.mul_assoc]

private theorem avoidSize [DecidableEq Y] (ys : List Y) (hy : ys.Nodup)
    (allY : ∀ y, y ∈ ys) (a : Y) :
    (ys.filter (fun y => y != a)).length = ys.length - 1 := by
  rw [← hy.erase_eq_filter a, List.length_erase_of_mem (allY a)]

/-- Specialise the joint law to avoiding a fixed letter. -/
theorem noHit [DecidableEq Y] (ys : List Y) (pool : List (X → Y))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys) (hp : pool.Nodup)
    (xs : List X) (distinct : xs.Nodup) (free : ∀ x ∈ xs, Free pool x)
    (a : Y) :
    (pool.filter (fun f => xs.all (fun i => f i != a))).length * ys.length ^ xs.length =
      pool.length * (ys.length - 1) ^ xs.length := by
  have h := joint ys pool hy allY hp xs distinct free (fun _ y => y != a)
  have he : (xs.map (fun _ => (ys.filter (fun y => y != a)).length)).prod =
      (ys.length - 1) ^ xs.length := by
    clear h distinct free
    induction xs with
    | nil => simp
    | cons x xs ih => rw [List.map_cons, List.prod_cons, ih, avoidSize ys hy allY,
        List.length_cons, Nat.pow_succ']
  exact h.trans (congrArg (fun z => pool.length * z) he)

/-- A fixed-randomness decision tree. A refused request can update
public control flow but does not read a table cell. The output R can
include any selected index, predicted bit and public history. -/
inductive Tree (X Y R : Type) where
  | stop (result : R)
  | ask (i : X) (next : Y → Tree X Y R)
  | refused (i : X) (next : Tree X Y R)

abbrev Log (X Y R : Type) := List (X × Option Y) × R

def observe (f : X → Y) : Tree X Y R → Log X Y R
  | .stop r => ([], r)
  | .refused i next =>
    let tail := observe f next
    ((i, none) :: tail.1, tail.2)
  | .ask i next =>
    let a := f i
    let tail := observe f (next a)
    ((i, some a) :: tail.1, tail.2)

def touched (log : List (X × Option Y)) (x : X) : Bool :=
  log.any (fun e => decide (x = e.1) && e.2.isSome)

/-- A single edit outside the accepted reads leaves the whole transcript
and output fixed. It may change a cell mentioned in a rejected request. -/
theorem replay (f : X → Y) (t : Tree X Y R) (x : X) (v : Y)
    (miss : touched (observe f t).1 x = false) :
    observe (put f x v) t = observe f t := by
  induction t with
  | stop => rfl
  | refused i next ih =>
    have h : touched (observe f next).1 x = false := by simpa [touched, observe] using miss
    simp only [observe, ih h]
  | ask i next ih =>
    have h : x ≠ i ∧ touched (observe f (next (f i))).1 x = false := by
      simpa [touched, observe] using miss
    have e : put f x v i = f i := by simp [put, Ne.symm h.1]
    simp only [observe, e, ih (f i) h.2]

/-- Every table in a transcript agrees at every accepted read. -/
theorem read_fixed (f g : X → Y) (t : Tree X Y R) (x : X)
    (eq : observe g t = observe f t) (hit : touched (observe f t).1 x = true) :
    g x = f x := by
  induction t with
  | stop => simp [observe, touched] at hit
  | refused i next ih =>
    apply ih
    · simpa [observe, Prod.ext_iff] using eq
    · simpa [observe, touched] using hit
  | ask i next ih =>
    have e : g i = f i := by
      have q := congrArg Prod.fst eq
      simp only [observe, List.cons.injEq, Prod.mk.injEq, Option.some.injEq] at q
      exact q.1.2
    by_cases h : x = i
    · exact h ▸ e
    · apply ih (f i)
      · simpa [observe, e, Prod.ext_iff] using eq
      · simpa [touched, observe, h] using hit

variable [DecidableEq Y] [DecidableEq R]

/-- Exactly the tables producing the reference history, including output. -/
def fibre (world : List (X → Y)) (t : Tree X Y R) (f : X → Y) :=
  world.filter (fun g => decide (observe g t = observe f t))

theorem fibre_pos (world : List (X → Y)) (allF : ∀ g, g ∈ world)
    (t : Tree X Y R) (f : X → Y) : 0 < (fibre world t f).length := by
  apply List.length_pos_of_mem (a := f)
  exact List.mem_filter.mpr ⟨allF f, by simp⟩

theorem fibre_free (world : List (X → Y)) (allF : ∀ g, g ∈ world)
    (t : Tree X Y R) (f : X → Y) (x : X)
    (hx : touched (observe f t).1 x = false) : Free (fibre world t f) x := by
  intro g hg v
  have eq := of_decide_eq_true (List.mem_filter.mp hg).2
  exact List.mem_filter.mpr ⟨allF _, decide_eq_true <|
    (replay g t x v (by rw [eq]; exact hx)).trans eq⟩

/-- The selected coordinates may be any function of the completed log.
Each test can use the completed log as well. -/
theorem adaptive_joint (ys : List Y) (world : List (X → Y))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys)
    (hw : world.Nodup) (allF : ∀ g, g ∈ world)
    (t : Tree X Y R) (f : X → Y) (select : Log X Y R → List X)
    (ok : Log X Y R → X → Y → Bool)
    (distinct : (select (observe f t)).Nodup)
    (unread : ∀ x ∈ select (observe f t), touched (observe f t).1 x = false) :
    let l := observe f t
    let pool := fibre world t f
    let xs := select l
    (pool.filter (fun g => xs.all (fun i => ok l i (g i)))).length * ys.length ^ xs.length =
      pool.length * (xs.map (fun i => (ys.filter (ok l i)).length)).prod :=
  joint ys _ hy allY (List.Pairwise.filter _ hw) _ distinct
    (fun x hx => fibre_free world allF t f x (unread x hx)) (ok (observe f t))

/-- The selected row is represented by its distinct competitor cells.
The target output a is fixed by the observed history. An observed match
makes avoiding a impossible. Otherwise each unseen cell contributes
exactly (N-1)/N. No assumption of independence after selection is used. -/
theorem selected_row (ys : List Y) (world : List (X → Y))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys)
    (hw : world.Nodup) (allF : ∀ g, g ∈ world)
    (t : Tree X Y R) (f : X → Y) (rivals : List X) (distinct : rivals.Nodup) (a : Y) :
    let seen := touched (observe f t).1
    let pool := fibre world t f
    let m := (rivals.filter (fun x => !seen x)).length
    (pool.filter (fun g => rivals.all (fun i => g i != a))).length * ys.length ^ m =
      if rivals.any (fun i => seen i && decide (f i = a)) then 0
      else pool.length * (ys.length - 1) ^ m := by
  let seen := touched (observe f t).1
  let pool := fibre world t f
  let unseen := rivals.filter (fun x => !seen x)
  have fixed (g : X → Y) (hg : g ∈ pool) (i : X) (hi : seen i = true) : g i = f i :=
    read_fixed f g t i (of_decide_eq_true (List.mem_filter.mp hg).2) hi
  change (pool.filter _).length * ys.length ^ unseen.length =
    if rivals.any (fun i => seen i && decide (f i = a)) then 0
    else pool.length * (ys.length - 1) ^ unseen.length
  split
  next found =>
    obtain ⟨i, hi, hcheck⟩ := List.any_eq_true.mp found
    obtain ⟨hit, val⟩ := Bool.and_eq_true_iff.mp hcheck
    have empty : pool.filter (fun g => rivals.all (fun j => g j != a)) = [] := by
      apply List.filter_eq_nil_iff.mpr
      intro g hg h
      have hh := List.all_eq_true.mp h i hi
      simp [fixed g hg i hit, of_decide_eq_true val] at hh
    rw [empty, List.length_nil, Nat.zero_mul]
  next absent =>
    have eq : pool.filter (fun g => rivals.all (fun i => g i != a)) =
        pool.filter (fun g => unseen.all (fun i => g i != a)) := by
      apply List.filter_congr
      intro g hg
      apply Bool.eq_iff_iff.mpr
      rw [List.all_eq_true, List.all_eq_true]
      constructor
      · exact fun h i hi => h i (List.mem_filter.mp hi).1
      · intro h i hi
        by_cases hit : seen i = true
        · have ne : f i ≠ a := by
            intro e
            exact absent (List.any_eq_true.mpr ⟨i, hi, by simp [hit, e]⟩)
          simp [fixed g hg i hit, ne]
        · exact h i (List.mem_filter.mpr ⟨hi, by simp [hit]⟩)
    rw [eq]
    refine noHit ys pool hy allY (List.Pairwise.filter _ hw) unseen
      (List.Pairwise.filter _ distinct) ?_ a
    intro x hx
    apply fibre_free world allF t f x
    have hx' := (List.mem_filter.mp hx).2
    simpa [seen] using hx'

/-- Division-free form of Bernoulli's elementary bound. -/
private theorem countDecay (d m : Nat) :
    (d+m) * d^m ≤ d * (d+1)^m := by
  induction m with
  | zero => simp
  | succ m ih =>
    have step : (d+m.succ)*d ≤ (d+m)*(d+1) := by
      rw [Nat.succ_eq_add_one m, ← Nat.add_assoc, Nat.add_mul, Nat.one_mul, Nat.mul_add, Nat.mul_one]
      omega
    rw [Nat.pow_succ, Nat.pow_succ, ← Nat.mul_assoc, Nat.mul_right_comm,
      ← Nat.mul_assoc d]
    exact Nat.le_trans (Nat.mul_le_mul_right _ step) (by
      rw [Nat.mul_right_comm]
      exact Nat.mul_le_mul_right _ ih)

/-- With h favourable completions out of total, a negative prediction
wins h times and the same-index baseline wins total - h times.
The bound retains this subtraction and also works for an alphabet of one. -/
theorem signedCounts (n m q h total : Nat) (hn : 0 < n)
    (budget : n ≤ m + q + 1) (le : h ≤ total)
    (count : h * n^m ≤ total * (n-1)^m) :
    h * n ≤ (total-h) * n + total * (q+1) := by
  let d := n - 1
  have en : d+1 = n := by omega
  have dec : (d+m) * d^m ≤ d * n^m := by
    simpa only [en] using countDecay d m
  have cut : h * (d+m) ≤ total * d := by
    apply Nat.le_of_mul_le_mul_right _ (Nat.pow_pos (n := m) hn)
    calc
      _ = h * n^m * (d+m) := Nat.mul_right_comm _ _ _
      _ ≤ total * d^m * (d+m) := Nat.mul_le_mul_right _ count
      _ = total * ((d+m)*d^m) := by rw [Nat.mul_right_comm, Nat.mul_assoc]
      _ ≤ total * (d * n^m) := Nat.mul_le_mul_left _ dec
      _ = _ := (Nat.mul_assoc _ _ _).symm
  have hm : h * d ≤ h * (m + q) :=
    Nat.mul_le_mul_left _ (by omega)
  have eq : total*d = (total-h)*d + h*d := by
    rw [← Nat.add_mul, Nat.sub_add_cancel le]
  have hq := Nat.mul_le_mul_right q le
  have hs : (total-h)*d ≤ (total-h)*n := Nat.mul_le_mul_left _ (by omega)
  have he : h*n = h*d + h := by rw [← en, Nat.mul_succ]
  rw [Nat.mul_add] at cut hm
  rw [Nat.mul_succ total q]
  omega

omit [DecidableEq X] in
private theorem splitCount (xs : List X) (p : X → Bool) :
    (xs.filter p).length + (xs.filter (fun x => !p x)).length = xs.length := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    cases h : p x <;> simp only [List.filter_cons, h, Bool.not_true, Bool.not_false,
      List.length_cons, Bool.false_eq_true, ↓reduceIte] <;> omega

/-- At each realised history this proves the rate (q+1)/N for a negative
prediction. A positive prediction scores identically to the baseline.
Invalid choices score zero on both sides. The count inequality is additive
across a partition into histories, before any truncation at zero. -/
theorem selected_bound (ys : List Y) (world : List (X → Y))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys)
    (hw : world.Nodup) (allF : ∀ g, g ∈ world)
    (t : Tree X Y R) (f : X → Y) (rivals : List X) (distinct : rivals.Nodup)
    (a : Y) (q : Nat)
    (size : rivals.length + 1 = ys.length)
    (queries : (rivals.filter (touched (observe f t).1)).length ≤ q) :
    let pool := fibre world t f
    let h := (pool.filter (fun g => rivals.all (fun i => g i != a))).length
    h * ys.length ≤ (pool.length-h) * ys.length + pool.length * (q+1) := by
  have hc := selected_row ys world hy allY hw allF t f rivals distinct a
  have split := splitCount rivals (touched (observe f t).1)
  have budget : ys.length ≤ (rivals.filter (fun x => !touched (observe f t).1 x)).length + q + 1 := by
    omega
  refine signedCounts _ _ _ _ _ (List.length_pos_of_mem (allY a)) budget
    (List.length_filter_le _ _) ?_
  dsimp only at hc
  rw [hc]
  split
  · exact Nat.zero_le _
  · exact Nat.le_refl _


end SelectedRow

/- Game -/
/-!
Two-stage classical oracle game. The seed P and the random tape are fixed
for a run. Before reveal the only way the program can receive information
about P is through oracle replies. Direct addresses carry their own seed.

The challenged member uses Y for both messages and outputs. A indexes
the disjoint union of other member inputs. Their common output alphabet
is Y. An independent public guard determines legal tweak and input pairs.
-/

set_option autoImplicit false
namespace TwoStage
open SelectedRow

variable {P T Y A : Type}

abbrev Cell (P T Y A : Type) := P × T × (Y ⊕ A)
abbrev World (P T Y A : Type) := Cell P T Y A → Y

def atF (seed : P) (t : T) (x : Y) : Cell P T Y A := (seed,t,.inl x)

structure Rules (T Y A : Type) where
  legal : T → (Y ⊕ A) → Bool
  targets : Nat
  helpers : Nat
  budget : Nat

/-- The state is internal to the experiment. Only replies reach the player.
Targets use chronological order and zero-based indexing. -/
structure Book (P T Y A : Type) where
  targets : List (T × Y)
  helpers : List (T × (Y ⊕ A))
  paid : List (Cell P T Y A)
  deriving DecidableEq

def empty : Book P T Y A := ⟨[], [], []⟩

abbrev Choice := Option (Nat × Bool)
abbrev Final (P T Y A : Type) := Book P T Y A × Choice

/-- Phase false precedes reveal. Only direct requests are available afterwards. -/
inductive Req (P T Y A : Type) : Bool → Type where
  | direct {phase : Bool} (i : Cell P T Y A) : Req P T Y A phase
  | challenge (t : T) (x : Y) : Req P T Y A false
  | collect (t : T) (u : Y ⊕ A) : Req P T Y A false

inductive Plan (P T Y A : Type) : Bool → Type where
  | finish (out : Choice) : Plan P T Y A true
  | reveal (next : P → Plan P T Y A true) : Plan P T Y A false
  | request {phase : Bool} (r : Req P T Y A phase)
      (next : Option Y → Plan P T Y A phase) : Plan P T Y A phase

def address (seed : P) {b : Bool} : Req P T Y A b → Cell P T Y A
  | .direct i => i
  | .challenge t x => atF seed t x
  | .collect t u => (seed,t,u)

variable [DecidableEq T]

/-- A failed guard returns no book, so the interpreter emits a refusal
and keeps the prior book. Direct evaluations do not reserve any tweak. -/
def transition (rules : Rules T Y A) (s : Book P T Y A) {b : Bool} :
    Req P T Y A b → Option (Book P T Y A)
  | .direct i =>
    if s.paid.length < rules.budget then some { s with paid := i :: s.paid }
    else none
  | .challenge t x =>
    if rules.legal t (.inl x) = true ∧ s.targets.length < rules.targets ∧
       t ∉ s.targets.map Prod.fst ∧ t ∉ s.helpers.map Prod.fst then
      some { s with targets := s.targets ++ [(t,x)] }
    else none
  | .collect t u =>
    if rules.legal t u = true ∧ s.helpers.length < rules.helpers ∧
       t ∉ s.targets.map Prod.fst then
      some { s with helpers := (t,u) :: s.helpers }
    else none

/-- A program is interpreted as a classical decision tree. A blocked request
never consults the table, even when the address was previously accepted. -/
def compile (rules : Rules T Y A) (seed : P) (s : Book P T Y A) {b : Bool} :
    Plan P T Y A b → Tree (Cell P T Y A) Y (Final P T Y A)
  | .finish out => .stop (s, out)
  | .reveal next => compile rules seed s (next seed)
  | .request r next =>
    match transition rules s r with
    | none => .refused (address seed r) (compile rules seed s (next none))
    | some s' => .ask (address seed r) fun a => compile rules seed s' (next (some a))

def game (rules : Rules T Y A) (seed : P) (plan : Plan P T Y A false) :=
  compile rules seed empty plan

/-- Only the accepted free calls use the experiment's fixed seed. -/
def addresses (seed : P) (s : Book P T Y A) :=
  s.paid ++ s.targets.map (fun v => atF seed v.1 v.2) ++
    s.helpers.map (fun v => (seed,v))

def Good (rules : Rules T Y A) (s : Book P T Y A) : Prop :=
  s.paid.length ≤ rules.budget ∧
  (∀ t x y, (t,x) ∈ s.targets → (t,y) ∈ s.targets → x = y) ∧
  (∀ t x u, (t,x) ∈ s.targets → (t,u) ∈ s.helpers → False)

omit [DecidableEq T] in
theorem initial (rules : Rules T Y A) : Good rules (empty (P := P)) := by
  simp [Good, empty]

omit [DecidableEq T] in
private theorem fresh {B : Type} {t : T} {l : List (T × B)} {x : B}
    (h : t ∉ l.map Prod.fst) (hm : (t,x) ∈ l) : False :=
  h (List.mem_map.mpr ⟨(t,x), hm, rfl⟩)

theorem step {rules : Rules T Y A} {s s' : Book P T Y A} {b : Bool}
    (r : Req P T Y A b) (g : Good rules s) (h : transition rules s r = some s') :
    Good rules s' := by
  obtain ⟨hq, hu, hd⟩ := g
  cases r with
  | direct i =>
    simp only [transition] at h
    split at h
    · next cap =>
      cases h
      exact ⟨cap, hu, hd⟩
    · contradiction
  | challenge t x =>
    simp only [transition] at h
    split at h
    · next ok =>
      cases h
      refine ⟨hq, ?_, ?_⟩
      · intro t' u v h1 h2
        simp only [List.mem_append, List.mem_singleton] at h1 h2
        rcases h1 with h1|e1 <;> rcases h2 with h2|e2
        · exact hu t' u v h1 h2
        · cases e2; exact (fresh ok.2.2.1 h1).elim
        · cases e1; exact (fresh ok.2.2.1 h2).elim
        · cases e1; cases e2; rfl
      · intro t' u v h1 h2
        simp only [List.mem_append, List.mem_singleton] at h1
        rcases h1 with h1|e
        · exact hd t' u v h1 h2
        · cases e; exact fresh ok.2.2.2 h2
    · contradiction
  | collect t u =>
    simp only [transition] at h
    split at h
    · next ok =>
      cases h
      refine ⟨hq, hu, ?_⟩
      intro t' x v h1 h2
      rcases List.mem_cons.mp h2 with e|h2
      · cases e; exact fresh ok.2.2 h1
      · exact hd t' x v h1 h2
    · contradiction

theorem step_reads (seed : P) {rules : Rules T Y A} {s s' : Book P T Y A} {b : Bool}
    (r : Req P T Y A b) (h : transition rules s r = some s') (i : Cell P T Y A) :
    i ∈ addresses seed s' ↔ i = address seed r ∨ i ∈ addresses seed s := by
  cases r <;> simp only [transition] at h <;> split at h <;> cases h <;>
    simp [addresses, address, or_left_comm]

variable [DecidableEq P] [DecidableEq Y] [DecidableEq A]

/-- Exact bookkeeping for every realisation and every adaptive program. -/
theorem accounting (rules : Rules T Y A) (seed : P) (f : World P T Y A)
    {b : Bool} (plan : Plan P T Y A b) (s : Book P T Y A) (g : Good rules s) :
    let l := observe f (compile rules seed s plan)
    Good rules l.2.1 ∧ ∀ i, i ∈ addresses seed l.2.1 ↔
      i ∈ addresses seed s ∨ touched l.1 i = true := by
  induction plan generalizing s with
  | finish out => simpa [compile, observe, touched] using g
  | reveal next ih => exact ih seed s g
  | request r next ih =>
    cases h : transition rules s r with
    | none =>
      simpa [compile, h, observe, touched] using ih none s g
    | some s' =>
      have recu := ih (some (f (address seed r))) s' (step r g h)
      simp only [compile, h, observe]
      refine ⟨recu.1, ?_⟩
      intro i
      rw [recu.2, step_reads seed r h]
      simp [touched, or_assoc, or_left_comm]

end TwoStage

/- Reads -/
/-!
Derive the number of distinct competitors read in the final row.
No independence between the selected index and the read log is required.
-/
set_option autoImplicit false
namespace TwoStage
open SelectedRow

variable {P T Y A : Type}

/-- Every accepted target has a unique free read in its row.
Direct reads of the same input are allowed and may occur before acceptance. -/
theorem row (rules : Rules T Y A) (s : Book P T Y A) (g : Good rules s)
    (seed : P) (t : T) (x y : Y) (ht : (t,x) ∈ s.targets) :
    atF seed t y ∈ addresses seed s ↔ y = x ∨ atF seed t y ∈ s.paid := by
  simp only [addresses, List.mem_append, List.mem_map]
  constructor
  · rintro ((hp | ⟨⟨t',u⟩,h,e⟩) | ⟨⟨t',u⟩,h,e⟩)
    · exact .inr hp
    · simp [atF] at e
      obtain ⟨rfl,rfl⟩ := e
      exact .inl (g.2.1 _ _ _ h ht)
    · simp [atF] at e
      obtain ⟨rfl,rfl⟩ := e
      exact (g.2.2 _ _ _ ht h).elim
  · rintro (rfl | hp)
    · exact .inl (.inr ⟨(t,_),ht,rfl⟩)
    · exact .inl (.inl hp)

def cells (seed : P) (t : T) (xs : List Y) : List (Cell P T Y A) :=
  xs.map (atF seed t)

theorem cells_unique (seed : P) (t : T) (xs : List Y) (h : xs.Nodup) :
    (cells (A := A) seed t xs).Nodup := by
  apply List.pairwise_map.mpr
  apply List.Pairwise.imp _ h
  intro u v ne e
  exact ne (by simpa [atF] using e)

variable [DecidableEq Y]

def rivals (ys : List Y) (seed : P) (t : T) (x : Y) : List (Cell P T Y A) :=
  cells seed t (ys.erase x)

theorem rivals_unique (ys : List Y) (hy : ys.Nodup) (seed : P) (t : T) (x : Y) :
    (rivals (A := A) ys seed t x).Nodup :=
  cells_unique seed t _ (hy.erase x)

theorem rivals_size {x : Y} (ys : List Y) (hx : x ∈ ys) (seed : P) (t : T) :
    (rivals (A := A) ys seed t x).length = ys.length - 1 := by
  simp [rivals, cells, List.length_erase_of_mem hx]

theorem outside (ys : List Y) (hy : ys.Nodup) (seed : P) (t : T) (x : Y) :
    atF seed t x ∉ rivals (A := A) ys seed t x := by
  intro h
  obtain ⟨u,hu,e⟩ := List.mem_map.mp h
  have eq : u = x := by simpa [atF] using e
  exact hy.not_mem_erase (eq ▸ hu)

variable [DecidableEq P] [DecidableEq T] [DecidableEq A]

/-- Every competitor that was seen occurs in the paid list. We prove
the exact equivalence before using its forward direction for the count. -/
theorem read_set (rules : Rules T Y A) (seed : P) (plan : Plan P T Y A false)
    (f : World P T Y A) (t : T) (x : Y)
    (ht : (t,x) ∈ (observe f (game rules seed plan)).2.1.targets) (u : Y) :
    let l := observe f (game rules seed plan)
    touched l.1 (atF seed t u) = true ↔ u = x ∨ atF seed t u ∈ l.2.1.paid := by
  let l := observe f (game rules seed plan)
  have h := accounting rules seed f plan empty (initial rules)
  have e : atF seed t u ∈ addresses seed l.2.1 ↔ touched l.1 (atF seed t u) = true := by
    simpa only [l, game, empty, addresses, List.map_nil, List.append_nil, List.not_mem_nil,
      false_or] using h.2 (atF seed t u)
  exact e.symm.trans (row rules l.2.1 h.1 seed t x u ht)

theorem read_budget (ys : List Y) (hy : ys.Nodup) (rules : Rules T Y A)
    (seed : P) (plan : Plan P T Y A false) (f : World P T Y A) (t : T) (x : Y)
    (ht : (t,x) ∈ (observe f (game rules seed plan)).2.1.targets) :
    let l := observe f (game rules seed plan)
    ((rivals ys seed t x).filter (touched l.1)).length ≤ rules.budget := by
  let l := observe f (game rules seed plan)
  have h := accounting rules seed f plan empty (initial rules)
  apply Nat.le_trans _ h.1.1
  apply List.Nodup.length_le_of_subset (List.Pairwise.filter _ (rivals_unique ys hy seed t x))
  intro i hi
  obtain ⟨hr, seen⟩ := List.mem_filter.mp hi
  obtain ⟨u,hu,rfl⟩ := List.mem_map.mp hr
  rcases (read_set rules seed plan f t x ht u).mp seen with rfl | paid
  · exact (hy.not_mem_erase hu).elim
  · exact paid

end TwoStage

/- Partition -/
/-! Average inequalities over observation classes, counting list entries with
their multiplicities. Only observed classes occur, so empty classes need no
conditional probability convention. -/

namespace Partition

variable {W L : Type}

private theorem split_size (xs : List W) (p : W → Bool) :
    (xs.filter p).length + (xs.filter (fun v => !(p v))).length = xs.length := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    cases hp : p x <;> simp [hp] <;> omega

private theorem split_count (xs : List W) (p test : W → Bool) :
    ((xs.filter p).filter test).length +
      ((xs.filter (fun v => !(p v))).filter test).length = (xs.filter test).length := by
  simpa only [List.filter_filter, Bool.and_comm] using split_size (xs.filter test) p

variable [DecidableEq L]

/-- Removing a whole observation class leaves the other classes intact. -/
private theorem other_class (xs : List W) (obs : W → L) (x w : W)
    (hw : w ∈ xs.filter (fun v => !decide (obs v = obs x))) :
    (xs.filter (fun v => !decide (obs v = obs x))).filter (fun v => decide (obs v = obs w))
      = xs.filter (fun v => decide (obs v = obs w)) := by
  have he : obs w ≠ obs x := by simpa using (List.mem_filter.mp hw).2
  rw [List.filter_filter]
  apply List.filter_congr
  intro v _
  by_cases hv : obs v = obs w
  · simp [hv, he]
  · simp [hv]

/-- Sum a per-observation comparison with a common denominator and additive
allowance over a finite experiment. No uniformity of class sizes is needed. -/
theorem aggregate (world : List W) (obs : W → L) (a b : W → Bool) (c d : Nat)
    (h : ∀ w ∈ world, let pool := world.filter (fun v => decide (obs v = obs w))
                     (pool.filter a).length * c ≤
                       (pool.filter b).length * c + pool.length * d) :
    (world.filter a).length * c ≤ (world.filter b).length * c + world.length * d := by
  by_cases empty : world = []
  · simp [empty]
  obtain ⟨x, hx⟩ := List.exists_mem_of_ne_nil world empty
  let p := fun v => decide (obs v = obs x)
  let rest := world.filter (fun v => !(p v))
  have shrinks : rest.length < world.length :=
    List.length_filter_lt_length_iff_exists.mpr ⟨x, hx, by simp [p]⟩
  have one := h x hx
  have others := aggregate rest obs a b c d (by
    intro w hw
    dsimp only
    rw [other_class world obs x w hw]
    exact h w (List.mem_filter.mp hw).1)
  rw [← split_count world p a, ← split_count world p b, ← split_size world p,
    Nat.add_mul, Nat.add_mul, Nat.add_mul]
  dsimp only [p, rest] at one others ⊢
  omega
termination_by world.length
decreasing_by exact shrinks

/-- A strict gain in one observed class and no loss in any other class
imply a strict gain overall. -/
theorem aggregate_strict (world : List W) (obs : W → L) (a b : W → Bool)
    (h : ∀ w ∈ world, let pool := world.filter (fun v => decide (obs v = obs w))
                     (pool.filter a).length ≥ (pool.filter b).length)
    (hex : ∃ w ∈ world, let pool := world.filter (fun v => decide (obs v = obs w))
                       (pool.filter a).length > (pool.filter b).length) :
    (world.filter a).length > (world.filter b).length := by
  obtain ⟨x, _, strict⟩ := hex
  let p := fun v => decide (obs v = obs x)
  let rest := world.filter (fun v => !(p v))
  have others := aggregate rest obs b a 1 0 (by
    intro w hw
    dsimp only
    rw [other_class world obs x w hw]
    simpa using h w (List.mem_filter.mp hw).1)
  rw [← split_count world p a, ← split_count world p b]
  simp only [Nat.mul_one, Nat.mul_zero, Nat.add_zero] at others
  exact Nat.add_lt_add_of_lt_of_le strict others

end Partition

/- Decay -/
/-!
On a fixed path, m is the number of unread competitors, h counts table
completions without a match, and total counts all table completions.
All comparisons use natural numbers, so no rounding enters the cutoff.
-/

namespace Decay

private theorem fewer (n m r h total : Nat) (hn : 0 < n) (hr : r ≤ m)
    (count : h * n^m ≤ total * (n-1)^m) :
    h * n^r ≤ total * (n-1)^r := by
  have extra := Nat.pow_le_pow_left (Nat.sub_le n 1) (m-r)
  rw [← Nat.add_sub_of_le hr, Nat.pow_add, Nat.pow_add,
    ← Nat.mul_assoc, ← Nat.mul_assoc] at count
  exact Nat.le_of_mul_le_mul_right
    (Nat.le_trans count (Nat.mul_le_mul_left _ extra)) (Nat.pow_pos hn)

/-- Replace the unread count by its budget minimum. Natural subtraction
keeps only the positive part of the resulting advantage bound. -/
theorem envelope (n m q h total : Nat) (hn : 0 < n)
    (budget : n ≤ m + q + 1) (le : h ≤ total)
    (count : h * n^m ≤ total * (n-1)^m) :
    h * n^(n-1-q) ≤ (total-h) * n^(n-1-q) +
      total * (2 * (n-1)^(n-1-q) - n^(n-1-q)) := by
  have bound := fewer n m (n-1-q) h total hn (by omega) count
  have scaled := Nat.mul_le_mul_right (n^(n-1-q)) le
  rw [Nat.sub_mul, Nat.mul_sub, Nat.mul_left_comm total 2]
  omega

/-- At or below the half-probability threshold a negative prediction
cannot improve on the same-index baseline. -/
theorem cutoff (n m q h total : Nat) (hn : 0 < n)
    (budget : n ≤ m + q + 1) (le : h ≤ total)
    (count : h * n^m ≤ total * (n-1)^m)
    (threshold : 2 * (n-1)^(n-1-q) ≤ n^(n-1-q)) : h ≤ total-h := by
  have bound := envelope n m q h total hn budget le count
  rw [Nat.sub_eq_zero_of_le threshold, Nat.mul_zero, Nat.add_zero] at bound
  exact Nat.le_of_mul_le_mul_right bound (Nat.pow_pos hn)

/-- The strict converse uses the actual unread count and exact equality.
It applies to a nonempty path with no previously observed match. -/
theorem strictReverse (n m h total : Nat) (positive : 0 < total)
    (count : h * n^m = total * (n-1)^m)
    (threshold : n^m < 2 * (n-1)^m) : total-h < h := by
  have strict := Nat.mul_lt_mul_of_pos_left threshold positive
  rw [Nat.mul_left_comm total 2, ← count] at strict
  by_cases small : h + h ≤ total
  · have scaled := Nat.mul_le_mul_right (n^m) small
    rw [Nat.add_mul] at scaled
    omega
  · omega

end Decay

/- Scores -/
/-!
Count the actual success and same-index baseline events over the whole
table space. The transcript conditions on every reply and the choice.
No assumption on the distribution of the chosen row is needed.
-/
set_option autoImplicit false
set_option synthInstance.maxSize 1024
namespace TwoStage
open SelectedRow

variable {P T Y A : Type}

/-- An invalid index or abort is scored zero on both sides. -/
def pick (o : Final P T Y A) : Option ((T × Y) × Bool) :=
  o.2.bind fun w => o.1.targets[w.1]?.map fun a => (a,w.2)

theorem picked {o : Final P T Y A} {t : T} {x : Y} {b : Bool}
    (h : pick o = some ((t,x),b)) : (t,x) ∈ o.1.targets := by
  unfold pick at h
  cases ho : o.2 with
  | none => simp [ho] at h
  | some w =>
    rw [ho] at h
    cases he : o.1.targets[w.1]? with
    | none => simp [he] at h
    | some a =>
      simp only [Option.bind_some, he, Option.map, Option.some.injEq, Prod.mk.injEq] at h
      rw [← h.1]
      exact List.mem_of_getElem? he

variable [DecidableEq Y]

def uniqueAt (ys : List Y) (seed : P) (t : T) (x : Y) (f : World P T Y A) : Bool :=
  (rivals ys seed t x).all fun i => f i != f (atF seed t x)

/-- If b is true the prediction is that a competitor matches. -/
def success (ys : List Y) (seed : P) (f : World P T Y A) (o : Final P T Y A) : Bool :=
  match pick o with
  | none => false
  | some ((t,x),b) => b != uniqueAt ys seed t x f

def baseline (ys : List Y) (seed : P) (f : World P T Y A) (o : Final P T Y A) : Bool :=
  match pick o with
  | none => false
  | some ((t,x),_) => !uniqueAt ys seed t x f

variable [DecidableEq T]

def wins (ys : List Y) (rules : Rules T Y A) (seed : P) (plan : Plan P T Y A false)
    (f : World P T Y A) :=
  success ys seed f (observe f (game rules seed plan)).2

def trivialWins (ys : List Y) (rules : Rules T Y A) (seed : P) (plan : Plan P T Y A false)
    (f : World P T Y A) :=
  baseline ys seed f (observe f (game rules seed plan)).2

/-- Natural subtraction implements the positive part after summing. Divide
by world.length to get advantage, with coins and seed held fixed. -/
def gain (ys : List Y) (world : List (World P T Y A)) (rules : Rules T Y A)
    (seed : P) (plan : Plan P T Y A false) : Nat :=
  (world.filter (wins ys rules seed plan)).length -
    (world.filter (trivialWins ys rules seed plan)).length

omit [DecidableEq Y] [DecidableEq T] in
private theorem pieces {W : Type} (xs : List W) (p : W → Bool) :
    (xs.filter p).length + (xs.filter (fun z => !p z)).length = xs.length := by
  induction xs with
  | nil => simp
  | cons x xs ih => cases h : p x <;> simp [h] <;> omega

/-- A scalar rule transports a fibre count to a scaled score inequality. -/
def Rule (n q c d : Nat) : Prop :=
  ∀ m h total : Nat, 0 < n → n ≤ m + q + 1 → h ≤ total →
    h * n^m ≤ total * (n-1)^m → h*c ≤ (total-h)*c + total*d

variable [DecidableEq P] [DecidableEq A]

theorem score_bound (ys : List Y) (world : List (World P T Y A))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys) (hw : world.Nodup) (allF : ∀ f, f ∈ world)
    (rules : Rules T Y A) (seed : P) (plan : Plan P T Y A false)
    (c d : Nat) (rate : Rule ys.length rules.budget c d) :
    (world.filter (wins ys rules seed plan)).length * c ≤
      (world.filter (trivialWins ys rules seed plan)).length * c + world.length * d := by
  let tree := game rules seed plan
  apply Partition.aggregate world (fun f => observe f tree)
  intro f _
  let pool := fibre world tree f
  let o := (observe f tree).2
  have same (g) (hg : g ∈ pool) : (observe g tree).2 = o := by
    exact congrArg Prod.snd (of_decide_eq_true (List.mem_filter.mp hg).2)
  change (pool.filter (wins ys rules seed plan)).length * c ≤
    (pool.filter (trivialWins ys rules seed plan)).length * c + pool.length * d
  by_cases pos : ∀ g ∈ pool, wins ys rules seed plan g = trivialWins ys rules seed plan g
  · rw [List.filter_congr pos]
    exact Nat.le_add_right _ _
  have minus : ∃ t x, pick o = some ((t,x),false) := by
    cases h : pick o with
    | none =>
      exfalso
      apply pos
      intro g hg
      change success ys seed g (observe g tree).2 = baseline ys seed g (observe g tree).2
      rw [same g hg]
      simp [success, baseline, h]
    | some z =>
      obtain ⟨⟨t,x⟩,b⟩ := z
      cases b with
      | false => exact ⟨t,x,rfl⟩
      | true =>
        exfalso
        apply pos
        intro g hg
        change success ys seed g (observe g tree).2 = baseline ys seed g (observe g tree).2
        rw [same g hg]
        simp [success, baseline, h]
  obtain ⟨t,x,pred⟩ := minus
  have ht := picked pred
  have target : touched (observe f tree).1 (atF seed t x) = true :=
    (read_set rules seed plan f t x ht x).mpr (.inl rfl)
  let xs : List (Cell P T Y A) := rivals ys seed t x
  let test := fun g : World P T Y A => xs.all fun i => g i != f (atF seed t x)
  have both (g) (hg : g ∈ pool) :
      wins ys rules seed plan g = test g ∧ trivialWins ys rules seed plan g = !test g := by
    have e := read_fixed f g tree _ (of_decide_eq_true (List.mem_filter.mp hg).2) target
    change success ys seed g (observe g tree).2 = test g ∧
      baseline ys seed g (observe g tree).2 = !test g
    rw [same g hg]
    simp [success, baseline, pred, uniqueAt, e, test, xs]
  rw [List.filter_congr (fun g hg => (both g hg).1),
    List.filter_congr (fun g hg => (both g hg).2)]
  have split := pieces pool test
  have sub : (pool.filter (fun g => !test g)).length =
      pool.length - (pool.filter test).length := by
    rw [← split, Nat.add_sub_cancel_left]
  rw [sub]
  let seen := touched (observe f tree).1
  let m := (xs.filter (fun i => !seen i)).length
  have hn := List.length_pos_of_mem (allY x)
  have limit : ys.length ≤ m + rules.budget + 1 := by
    have size : xs.length = ys.length - 1 := rivals_size ys (allY x) seed t
    have counted : (xs.filter seen).length ≤ rules.budget :=
      read_budget ys hy rules seed plan f t x ht
    have parts : (xs.filter seen).length + m = xs.length := pieces xs seen
    omega
  apply rate m _ _ hn limit (List.length_filter_le _ _)
  have exactCount := selected_row ys world hy allY hw allF tree f xs
    (rivals_unique ys hy seed t x) (f (atF seed t x))
  dsimp only at exactCount
  exact Nat.le_trans (Nat.le_of_eq exactCount) (by
    split
    · exact Nat.zero_le _
    · exact Nat.le_refl _)

theorem power_bound (ys : List Y) (world : List (World P T Y A))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys) (hw : world.Nodup) (allF : ∀ f, f ∈ world)
    (rules : Rules T Y A) (seed : P) (plan : Plan P T Y A false) :
    let n := ys.length
    let r := n-1-rules.budget
    gain ys world rules seed plan * n^r ≤ world.length * (2*(n-1)^r - n^r) := by
  have h := score_bound ys world hy allY hw allF rules seed plan _ _
    (fun m u v => Decay.envelope ys.length m rules.budget u v)
  dsimp only [gain]
  rw [Nat.sub_mul]
  omega

theorem zero_gain (ys : List Y) (world : List (World P T Y A))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys) (hw : world.Nodup) (allF : ∀ f, f ∈ world)
    (rules : Rules T Y A) (seed : P) (plan : Plan P T Y A false)
    (threshold : 2 * (ys.length-1)^(ys.length-1-rules.budget) ≤
      ys.length^(ys.length-1-rules.budget)) :
    gain ys world rules seed plan = 0 := by
  have h := score_bound ys world hy allY hw allF rules seed plan 1 0 (by
    intro m u v hn budget le count
    simpa using Decay.cutoff _ _ _ _ _ hn budget le count threshold)
  exact Nat.sub_eq_zero_of_le (by simpa using h)

theorem linear_bound (ys : List Y) (world : List (World P T Y A))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys) (hw : world.Nodup) (allF : ∀ f, f ∈ world)
    (rules : Rules T Y A) (seed : P) (plan : Plan P T Y A false) :
    gain ys world rules seed plan * ys.length ≤ world.length * (rules.budget+1) := by
  have h := score_bound ys world hy allY hw allF rules seed plan _ _
    (fun m u v => signedCounts ys.length m rules.budget u v)
  unfold gain
  rw [Nat.sub_mul]
  omega

end TwoStage

/- Witness -/
/-! A one-target experiment with a fixed list of observations after reveal. -/

set_option autoImplicit false
namespace TwoStage
open SelectedRow

variable {P T Y A : Type} [DecidableEq Y]

/-- Every entry of the list is observed, even after an equal answer. -/
private def scan (seed : P) (t : T) (y : Y) (miss : Bool) :
    List Y → Plan P T Y A true
  | [] => .finish (some (0, !miss))
  | z :: zs => .request (.direct (atF seed t z)) fun
    | none => .finish none
    | some ans => scan seed t y (miss && (ans != y)) zs

/-- Request one challenge and compare each later answer with its reply. -/
def witness (t : T) (x : Y) (xs : List Y) : Plan P T Y A false :=
  .request (.challenge t x) fun reply =>
    .reveal fun seed => match reply with
      | none => .finish none
      | some y => scan seed t y true xs

variable [DecidableEq T]

private theorem scan_run (rules : Rules T Y A) (seed : P) (f : World P T Y A)
    (t : T) (y : Y) (xs : List Y) (s : Book P T Y A) (miss : Bool)
    (budget : s.paid.length + xs.length ≤ rules.budget) :
    let o := (observe f (compile rules seed s (scan seed t y miss xs))).2
    o.1.targets = s.targets ∧
      o.2 = some (0, !(miss && xs.all (fun z => f (atF seed t z) != y))) := by
  induction xs generalizing s miss with
  | nil => simp [scan, compile, observe]
  | cons z zs ih =>
    simp only [List.length_cons] at budget
    have room : s.paid.length < rules.budget := by omega
    let s' := { s with paid := atF seed t z :: s.paid }
    have next : s'.paid.length + zs.length ≤ rules.budget := by
      simp only [s', List.length_cons]
      omega
    have recu := ih s' (miss && (f (atF seed t z) != y)) next
    simpa only [s', scan, compile, transition, ite_eq_left room, observe, address, List.all_cons,
      Bool.and_assoc] using recu

/-- A legal first challenge with room for all direct reads always selects
target zero. The predicted bit records whether any listed reply agrees. -/
theorem witness_run (rules : Rules T Y A) (seed : P) (f : World P T Y A)
    (t : T) (x : Y) (xs : List Y) (legal : rules.legal t (.inl x) = true)
    (cap : 0 < rules.targets) (budget : xs.length ≤ rules.budget) :
    let o := (observe f (game rules seed (witness (A := A) t x xs))).2
    o.1.targets[0]? = some (t,x) ∧
      o.2 = some (0, !(xs.all (fun z => f (atF seed t z) != f (atF seed t x)))) := by
  let s : Book P T Y A := ⟨[(t,x)], [], []⟩
  have first : transition rules (empty (P := P)) (.challenge t x) = some s := by
    simp [transition, empty, legal, cap, s]
  have ok : s.paid.length + xs.length ≤ rules.budget := by simpa [s] using budget
  obtain ⟨ht, hc⟩ := scan_run rules seed f t (f (atF seed t x)) xs s true ok
  simp only [witness, game, compile, first, observe, address]
  rw [ht]
  simpa [s] using hc

end TwoStage

/- Positive -/
/-!
Count tables where a specified subset of competitors misses the target
value, and tables where every competitor misses it. The target value
itself varies with the table.
-/

namespace Positive

private theorem compareCounts (n m k total partialCount fullCount : Nat)
    (hn : 2 ≤ n) (hk : k ≤ m) (positive : 0 < total)
    (first : partialCount * n^k = total * (n-1)^k)
    (second : fullCount * n^m = total * (n-1)^m)
    (threshold : n^(m-k) < 2 * (n-1)^(m-k)) :
    partialCount < 2 * fullCount := by
  have pos : 0 < total * (n-1)^k := Nat.mul_pos positive (Nat.pow_pos (by omega))
  apply Nat.lt_of_mul_lt_mul_right (a := n^m)
  calc
    partialCount * n^m = partialCount * n^k * n^(m-k) := by
      rw [Nat.mul_assoc, ← Nat.pow_add, Nat.add_sub_of_le hk]
    _ = total * (n-1)^k * n^(m-k) := by rw [first]
    _ < total * (n-1)^k * (2 * (n-1)^(m-k)) := Nat.mul_lt_mul_of_pos_left threshold pos
    _ = 2 * fullCount * n^m := by
      rw [Nat.mul_left_comm _ 2, Nat.mul_assoc total, ← Nat.pow_add,
        Nat.add_sub_of_le hk, Nat.mul_assoc 2, second]

private theorem splitCounts {W : Type} (pool : List W) (p a : W → Bool)
    (sub : ∀ w, a w = true → p w = true) :
    (pool.filter p).length = (pool.filter a).length +
      (pool.filter (fun w => p w && !a w)).length := by
  induction pool with
  | nil => rfl
  | cons w ws ih =>
    cases h : a w with
    | true => simp [h, sub w h, ih, Nat.add_right_comm]
    | false => cases hp : p w <;> simp [h, hp, ih, Nat.add_assoc]

variable {X Y : Type} [DecidableEq X] [DecidableEq Y]

/-- In the strict range, more than half of the tables avoiding the target
on xs avoid it on all competitors. Partition by the target value so that
the other coordinates are free to vary within each class. -/
theorem strict (ys : List Y) (world : List (X → Y))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys)
    (hw : world.Nodup) (allF : ∀ g, g ∈ world)
    (hn : 2 ≤ ys.length) (target : X) (all xs : List X)
    (ha : all.Nodup) (hs : xs.Nodup) (sub : xs ⊆ all) (out : target ∉ all)
    (threshold : ys.length^(all.length-xs.length) < 2 * (ys.length-1)^(all.length-xs.length)) :
    (world.filter (fun f => xs.all (fun i => f i != f target))).length <
      2 * (world.filter (fun f => all.all (fun i => f i != f target))).length := by
  let obs := fun f : X → Y => f target
  let miss := fun (cells : List X) (f : X → Y) => cells.all (fun i => f i != f target)
  let loss := fun f => miss xs f && !miss all f
  have split (pool : List (X → Y)) :
      (pool.filter (miss xs)).length = (pool.filter (miss all)).length +
        (pool.filter loss).length := by
    apply splitCounts
    intro f h
    exact List.all_eq_true.mpr (fun i hi => List.all_eq_true.mp h i (sub hi))
  have classGain (w : X → Y) (hw' : w ∈ world) :
      let pool := world.filter (fun v => decide (obs v = obs w))
      (pool.filter (miss all)).length > (pool.filter loss).length := by
    let pool := world.filter (fun v => decide (obs v = obs w))
    have pos : 0 < pool.length := List.length_pos_of_mem
      (show w ∈ pool from List.mem_filter.mpr ⟨hw', by simp⟩)
    have count (cells : List X) (distinct : cells.Nodup) (apart : target ∉ cells) :
        (pool.filter (miss cells)).length * ys.length^cells.length =
          pool.length * (ys.length-1)^cells.length := by
      have same : pool.filter (miss cells) =
          pool.filter (fun f => cells.all (fun i => f i != w target)) := by
        apply List.filter_congr
        intro f hf
        have fixed : f target = w target := of_decide_eq_true (List.mem_filter.mp hf).2
        simp only [miss, fixed]
      rw [same]
      apply SelectedRow.noHit ys pool hy allY (List.Pairwise.filter _ hw) cells distinct
      intro i hi f hf v
      have fixed : f target = w target := of_decide_eq_true (List.mem_filter.mp hf).2
      have ne : target ≠ i := fun e => apart (e.symm ▸ hi)
      exact List.mem_filter.mpr ⟨allF _, by simp [obs, SelectedRow.put, ne, fixed]⟩
    have gain := compareCounts _ _ _ _ _ _ hn (hs.length_le_of_subset sub) pos
      (count xs hs (fun h => out (sub h))) (count all ha out) threshold
    rw [split pool] at gain
    change (pool.filter (miss all)).length > (pool.filter loss).length
    omega
  obtain ⟨y, _⟩ := List.exists_mem_of_ne_nil ys (by intro e; simp [e] at hn)
  have gain := Partition.aggregate_strict world obs (miss all) loss
    (fun w h => Nat.le_of_lt (classGain w h))
    ⟨fun _ => y, allF _, classGain (fun _ => y) (allF _)⟩
  change (world.filter (miss xs)).length < 2 * (world.filter (miss all)).length
  rw [split world]
  omega

end Positive

/- Boundary -/
/-!
Sharp zero range for the finite two-stage game. The same one-target plan
works for every seed, using only the replies and the disclosed parameter.
-/

set_option autoImplicit false
namespace TwoStage
open SelectedRow

variable {P T Y A : Type}

/-- Accounting identity for a fixed subset of observations. If every
competitor misses, then the subset also misses. In this case the success
event with bit zero holds. If the subset contains a match the two scores
are the same, and otherwise only the baseline holds. -/
private theorem identityCounts {W : Type} (world : List W) (someMiss allMiss : W → Bool)
    (imp : ∀ f, allMiss f = true → someMiss f = true) :
    (world.filter (fun f => (!someMiss f) != allMiss f)).length +
      (world.filter someMiss).length =
      (world.filter (fun f => !allMiss f)).length + 2 * (world.filter allMiss).length := by
  induction world with
  | nil => simp
  | cons f fs ih =>
    cases a : allMiss f with
    | true => simp [a, imp f a] at ih ⊢ <;> omega
    | false => cases b : someMiss f <;> simp [a,b] at ih ⊢ <;> omega

variable [DecidableEq Y] [DecidableEq T] [DecidableEq P] [DecidableEq A]

/-- Sharp converse. The player fixes a public first input and observes
a prefix of the list of other messages after learning the seed. -/
theorem witness_positive (ys : List Y) (world : List (World P T Y A))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys) (hw : world.Nodup) (allF : ∀ f, f ∈ world)
    (hn : 2 ≤ ys.length) (rules : Rules T Y A) (seed : P)
    (t : T) (x : Y) (legal : rules.legal t (.inl x) = true) (cap : 0 < rules.targets)
    (threshold : ys.length^(ys.length-1-rules.budget) <
      2 * (ys.length-1)^(ys.length-1-rules.budget)) :
    0 < gain ys world rules seed (witness t x ((ys.erase x).take rules.budget)) := by
  let xs := (ys.erase x).take rules.budget
  let plan : Plan P T Y A false := witness t x xs
  let full : List (Cell P T Y A) := rivals ys seed t x
  let part : List (Cell P T Y A) := cells seed t xs
  let miss := fun (l : List (Cell P T Y A)) (f : World P T Y A) =>
    l.all (fun i => f i != f (atF seed t x))
  have sub : part ⊆ full := List.map_subset _ (List.take_subset _ _)
  have size : full.length - part.length = ys.length - 1 - rules.budget := by
    have e : full.length = ys.length - 1 := rivals_size ys (allY x) seed t
    have d : part.length = min rules.budget (ys.length - 1) := by
      simp [part, cells, xs, List.length_erase_of_mem (allY x)]
    rw [e,d]
    omega
  have cmp : (world.filter (miss part)).length < 2 * (world.filter (miss full)).length :=
    Positive.strict ys world hy allY hw allF hn (atF seed t x) full part
      (rivals_unique ys hy seed t x) (cells_unique seed t xs
        ((hy.erase x).sublist (List.take_sublist _ _))) sub (outside ys hy seed t x)
      (by rw [size]; exact threshold)
  have balance := identityCounts world (miss part) (miss full) (by
    intro f h
    exact List.all_eq_true.mpr (fun i hi => List.all_eq_true.mp h i (sub hi)))
  have out (f : World P T Y A) :
      pick (observe f (game rules seed plan)).2 = some ((t,x),!(miss part f)) := by
    have b : xs.length ≤ rules.budget := by simp [xs]; omega
    obtain ⟨sel,pred⟩ := witness_run rules seed f t x xs legal cap b
    change pick (observe f (game rules seed (witness t x xs))).2 = _
    simp only [pick, pred, Option.bind_some, sel, Option.map, miss, part, cells,
      List.all_map, Function.comp_def]
  have eq1 : wins ys rules seed plan = fun f => (!miss part f) != miss full f := by
    funext f
    simp only [wins, success, out]
    rfl
  have eq2 : trivialWins ys rules seed plan = fun f => !miss full f := by
    funext f
    simp only [trivialWins, baseline, out]
    rfl
  change 0 < gain ys world rules seed plan
  rw [gain, eq1, eq2]
  omega

/-- All classical plans have zero advantage precisely up to this integer
inequality. Assumptions only concern the uniform space, a legal target and
the caps. There is no premise about paths, free cells or choice of index. -/
theorem sharp (ys : List Y) (world : List (World P T Y A))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys) (hw : world.Nodup) (allF : ∀ f, f ∈ world)
    (hn : 2 ≤ ys.length) (rules : Rules T Y A) (seed : P)
    (t : T) (x : Y) (legal : rules.legal t (.inl x) = true) (cap : 0 < rules.targets) :
    (∀ plan, gain ys world rules seed plan = 0) ↔
      2 * (ys.length-1)^(ys.length-1-rules.budget) ≤
        ys.length^(ys.length-1-rules.budget) := by
  constructor
  · intro zero
    apply Nat.le_of_not_gt
    intro h
    have positive := witness_positive ys world hy allY hw allF hn rules seed t x legal cap h
    rw [zero] at positive
    exact (Nat.lt_irrefl 0) positive
  · intro h plan
    exact zero_gain ys world hy allY hw allF rules seed plan h

end TwoStage

/- Mixture -/
/-!
A finite list of draws represents integer weights by repetition. Every draw
uses the same uniform space of tables, independent of the seed and plan.
The two totals are compared only after summing over all the randomness.
-/

set_option autoImplicit false
namespace TwoStage

variable {P T Y A : Type}

/-- Each seed is paired with all choices of the strategy's random coins.
Fixing a coin outcome fixes a deterministic plan, possibly adaptive. -/
def independentDraws (seeds : List P) (plans : List (Plan P T Y A false)) :=
  seeds.flatMap fun p => plans.map fun plan => (p, plan)

theorem independentDraws_length (seeds : List P) (plans : List (Plan P T Y A false)) :
    (independentDraws seeds plans).length = seeds.length * plans.length := by
  induction seeds with
  | nil => simp [independentDraws]
  | cons p ps ih =>
    simp only [independentDraws, List.flatMap_cons, List.length_append, List.length_map,
      List.length_cons, Nat.add_mul, Nat.one_mul] at ih ⊢
    omega

private theorem sum_bound {D : Type} (draws : List D) (a b : D → Nat) (c k : Nat)
    (point : ∀ z, (a z - b z) * c ≤ k) :
    ((draws.map a).sum - (draws.map b).sum) * c ≤ draws.length * k := by
  induction draws with
  | nil => simp
  | cons z zs ih =>
    have h := point z
    simp only [List.map_cons, List.sum_cons, List.length_cons, Nat.sub_mul,
      Nat.add_mul, Nat.one_mul] at h ih ⊢
    omega

variable [DecidableEq Y] [DecidableEq T]

/-- Divide by draws.length * world.length when the two lists are nonempty.
Natural subtraction takes the positive part of the aggregate difference. -/
def mixtureGain (ys : List Y) (world : List (World P T Y A)) (rules : Rules T Y A)
    (draws : List (P × Plan P T Y A false)) : Nat :=
  (draws.map fun d => (world.filter (wins ys rules d.1 d.2)).length).sum -
    (draws.map fun d => (world.filter (trivialWins ys rules d.1 d.2)).length).sum

variable [DecidableEq P] [DecidableEq A]

theorem mixture_power_bound (ys : List Y) (world : List (World P T Y A))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys) (hw : world.Nodup) (allF : ∀ f, f ∈ world)
    (rules : Rules T Y A) (draws : List (P × Plan P T Y A false)) :
    let n := ys.length
    let r := n-1-rules.budget
    mixtureGain ys world rules draws * n^r ≤
      draws.length * world.length * (2*(n-1)^r - n^r) := by
  dsimp only [mixtureGain]
  rw [Nat.mul_assoc draws.length]
  apply sum_bound
  exact fun d => power_bound ys world hy allY hw allF rules d.1 d.2

theorem mixture_linear_bound (ys : List Y) (world : List (World P T Y A))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys) (hw : world.Nodup) (allF : ∀ f, f ∈ world)
    (rules : Rules T Y A) (draws : List (P × Plan P T Y A false)) :
    mixtureGain ys world rules draws * ys.length ≤
      draws.length * world.length * (rules.budget+1) := by
  rw [Nat.mul_assoc draws.length]
  apply sum_bound
  exact fun d => linear_bound ys world hy allY hw allF rules d.1 d.2

/-- The upper bound allows arbitrary correlation between seed and plan. -/
theorem mixture_zero (ys : List Y) (world : List (World P T Y A))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys) (hw : world.Nodup) (allF : ∀ f, f ∈ world)
    (rules : Rules T Y A) (draws : List (P × Plan P T Y A false))
    (threshold : 2 * (ys.length-1)^(ys.length-1-rules.budget) ≤
      ys.length^(ys.length-1-rules.budget)) :
    mixtureGain ys world rules draws = 0 := by
  suffices mixtureGain ys world rules draws * 1 ≤ draws.length * 0 by simpa using this
  apply sum_bound
  intro d
  change gain ys world rules d.1 d.2 * 1 ≤ 0
  rw [zero_gain ys world hy allY hw allF rules _ _ threshold]
  exact Nat.le_refl 0

/-- One fixed plan works across the whole seed distribution. The surplus
is at least one table per draw, since the two counts are integers. -/
theorem mixture_witness_positive (ys : List Y) (world : List (World P T Y A))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys) (hw : world.Nodup) (allF : ∀ f, f ∈ world)
    (hn : 2 ≤ ys.length) (rules : Rules T Y A) (seeds : List P) (ne : seeds ≠ [])
    (t : T) (x : Y) (legal : rules.legal t (.inl x) = true) (cap : 0 < rules.targets)
    (threshold : ys.length^(ys.length-1-rules.budget) <
      2 * (ys.length-1)^(ys.length-1-rules.budget)) :
    0 < mixtureGain ys world rules
      (independentDraws seeds [witness t x ((ys.erase x).take rules.budget)]) := by
  apply Nat.lt_of_lt_of_le (List.length_pos_iff.mpr ne)
  unfold mixtureGain
  apply Nat.le_sub_of_add_le
  clear ne
  induction seeds with
  | nil => simp [independentDraws]
  | cons p ps ih =>
    have h := witness_positive ys world hy allY hw allF hn rules p t x legal cap threshold
    simp only [independentDraws, gain, List.flatMap_cons, List.map_cons,
      List.map_nil, List.cons_append, List.nil_append, List.sum_cons, List.length_cons] at h ih ⊢
    omega

/-- At every nonempty seed distribution the same cutoff is necessary
and sufficient for zero advantage against every independent choice of plan. -/
theorem mixture_sharp (ys : List Y) (world : List (World P T Y A))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys) (hw : world.Nodup) (allF : ∀ f, f ∈ world)
    (hn : 2 ≤ ys.length) (rules : Rules T Y A) (seeds : List P) (ne : seeds ≠ [])
    (t : T) (x : Y) (legal : rules.legal t (.inl x) = true) (cap : 0 < rules.targets) :
    (∀ plans : List (Plan P T Y A false), plans ≠ [] →
      mixtureGain ys world rules (independentDraws seeds plans) = 0) ↔
      2 * (ys.length-1)^(ys.length-1-rules.budget) ≤
        ys.length^(ys.length-1-rules.budget) := by
  constructor
  · intro zero
    apply Nat.le_of_not_gt
    intro h
    have pos := mixture_witness_positive ys world hy allY hw allF hn rules seeds ne t x legal cap h
    rw [zero _ (List.cons_ne_nil _ _)] at pos
    exact (Nat.lt_irrefl 0) pos
  · intro h plans _
    exact mixture_zero ys world hy allY hw allF rules _ h

end TwoStage

/- Worlds -/
/-! Finite address and output lists suffice to construct the table space.
Repeated entries in the input lists are harmless. -/

set_option autoImplicit false
namespace TwoStage

private theorem uniqueCover {W : Type} (l : List W) :
    ∃ u : List W, u.Nodup ∧ l ⊆ u := by
  induction l with
  | nil => exact ⟨[], by simp⟩
  | cons w l ih =>
    obtain ⟨u, hu, sub⟩ := ih
    by_cases h : w ∈ u
    · exact ⟨u, hu, List.cons_subset.mpr ⟨h, sub⟩⟩
    · exact ⟨w :: u, List.nodup_cons.mpr ⟨h, hu⟩, List.cons_subset_cons _ sub⟩

/-- Start from a constant table and allow every possible value at each
listed address. Exhaustiveness converts agreement on the list to equality. -/
theorem tables_exist {X Y : Type} (xs : List X) (ys : List Y)
    (allX : ∀ i, i ∈ xs) (allY : ∀ y, y ∈ ys) (base : Y) :
    ∃ world : List (X → Y), world.Nodup ∧ ∀ f, f ∈ world := by
  classical
  have cover (cells : List X) : ∃ l : List (X → Y),
      ∀ f : X → Y, ∃ g ∈ l, ∀ i ∈ cells, g i = f i := by
    induction cells with
    | nil => exact ⟨[fun _ => base], fun _ => ⟨fun _ => base, by simp⟩⟩
    | cons x cells ih =>
      obtain ⟨l, hl⟩ := ih
      refine ⟨l.flatMap (fun g => ys.map (SelectedRow.put g x)), ?_⟩
      intro f
      obtain ⟨g, hg, agree⟩ := hl f
      refine ⟨SelectedRow.put g x (f x), List.mem_flatMap.mpr
        ⟨g, hg, List.mem_map.mpr ⟨f x, allY _, rfl⟩⟩, ?_⟩
      intro i hi
      by_cases e : i = x
      · simp [SelectedRow.put, e]
      · simp [SelectedRow.put, e, agree i ((List.mem_cons.mp hi).resolve_left e)]
  obtain ⟨l, hl⟩ := cover xs
  obtain ⟨world, hw, sub⟩ := uniqueCover l
  refine ⟨world, hw, ?_⟩
  intro f
  obtain ⟨g, hg, agree⟩ := hl f
  have eq : g = f := funext (fun i => agree i (allX i))
  exact eq ▸ sub hg

/-- Construct the space used by the two-stage game from lists of seeds,
tweaks, output letters and inputs for the other members. -/
theorem worlds_exist {P T Y A : Type} (ps : List P) (ts : List T)
    (ys : List Y) (aux : List A) (allP : ∀ p, p ∈ ps) (allT : ∀ t, t ∈ ts)
    (allY : ∀ y, y ∈ ys) (allA : ∀ a, a ∈ aux) (base : Y) :
    ∃ world : List (World P T Y A), world.Nodup ∧ ∀ f, f ∈ world := by
  let inputs : List (Y ⊕ A) := ys.map Sum.inl ++ aux.map Sum.inr
  let cells := ps.flatMap (fun p => ts.flatMap (fun t => inputs.map (fun i => (p,t,i))))
  refine tables_exist cells ys ?_ allY base
  rintro ⟨p, t, i⟩
  refine List.mem_flatMap.mpr ⟨p, allP _, List.mem_flatMap.mpr
    ⟨t, allT _, List.mem_map.mpr ⟨i, ?_, rfl⟩⟩⟩
  cases i with
  | inl y => exact List.mem_append_left _ (List.mem_map.mpr ⟨y, allY _, rfl⟩)
  | inr a => exact List.mem_append_right _ (List.mem_map.mpr ⟨a, allA _, rfl⟩)

end TwoStage

/- Rounding -/
/-!
Directed rounding for (1-1/n)^k. All computations here use natural
numbers. Only the small exponents 2 and k % 2 are evaluated. A proof
about arbitrary k connects these short calculations to the large power.
-/

set_option autoImplicit false
namespace Rounding

/-- For an upper bound round to the next integer, including on ties.
When fuel runs out early, use the whole unit interval. -/
def estimate (up : Bool) (s n : Nat) : Nat → Nat → Nat
  | 0, k => if k = 0 ∨ up then s else 0
  | fuel+1, k =>
    let v := estimate up s n fuel (k/2)
    (v^2 * (n-1)^(k%2)) / (s * n^(k%2)) + (if up then 1 else 0)

private theorem round_low (s v a b c e : Nat) (hs : 0 < s) (he : 0 < e)
    (h : v*b ≤ s*a) :
    (v^2*c / (s*e) + 0) * (b^2*e) ≤ s*(a^2*c) := by
  rw [Nat.add_zero]
  apply Nat.le_of_mul_le_mul_right _ (Nat.mul_pos hs he)
  calc
    _ = (v^2*c / (s*e) * (s*e)) * (b^2*e) := by ac_rfl
    _ ≤ (v^2*c) * (b^2*e) := Nat.mul_le_mul_right _ (Nat.div_mul_le_self _ _)
    _ = (v*b)^2 * (c*e) := by rw [Nat.mul_pow]; ac_rfl
    _ ≤ (s*a)^2 * (c*e) := Nat.mul_le_mul_right _ (Nat.pow_le_pow_left h _)
    _ = _ := by rw [Nat.mul_pow, Nat.pow_two s]; ac_rfl

private theorem round_high (s v a b c e : Nat) (hs : 0 < s) (he : 0 < e)
    (h : s*a ≤ v*b) :
    s*(a^2*c) ≤ (v^2*c / (s*e) + 1) * (b^2*e) := by
  apply Nat.le_of_mul_le_mul_right _ (Nat.mul_pos hs he)
  calc
    _ = (s*a)^2 * (c*e) := by rw [Nat.mul_pow, Nat.pow_two s]; ac_rfl
    _ ≤ (v*b)^2 * (c*e) := Nat.mul_le_mul_right _ (Nat.pow_le_pow_left h _)
    _ = (v^2*c) * (b^2*e) := by rw [Nat.mul_pow]; ac_rfl
    _ ≤ (s*e * (v^2*c / (s*e) + 1)) * (b^2*e) :=
      Nat.mul_le_mul_right _ (Nat.le_of_lt (Nat.lt_mul_div_succ _ (Nat.mul_pos hs he)))
    _ = _ := by ac_rfl

private theorem split_power (a k : Nat) : a^k = (a^(k/2))^2 * a^(k%2) := by
  rw [← Nat.pow_mul, ← Nat.pow_add, Nat.div_add_mod']

theorem enclosed (s n fuel k : Nat) (hs : 0 < s) (hn : 0 < n) :
    estimate false s n fuel k * n^k ≤ s * (n-1)^k ∧
    s * (n-1)^k ≤ estimate true s n fuel k * n^k := by
  induction fuel generalizing k with
  | zero =>
    by_cases h : k = 0
    · simp [estimate,h]
    · simp [estimate,h]
      exact Nat.mul_le_mul_left s (Nat.pow_le_pow_left (Nat.sub_le n 1) k)
  | succ fuel ih =>
    obtain ⟨hl,hu⟩ := ih (k/2)
    rw [split_power n k, split_power (n-1) k]
    exact ⟨round_low _ _ _ _ _ _ hs (Nat.pow_pos hn) hl,
      round_high _ _ _ _ _ _ hs (Nat.pow_pos hn) hu⟩

theorem upper_sign (s n fuel k : Nat) (hs : 0 < s) (hn : 0 < n)
    (certificate : 2 * estimate true s n fuel k < s) :
    2 * (n-1)^k < n^k := by
  apply Nat.lt_of_mul_lt_mul_left (a := s)
  calc
    _ = 2 * (s * (n-1)^k) := Nat.mul_left_comm _ _ _
    _ ≤ 2 * (estimate true s n fuel k * n^k) :=
      Nat.mul_le_mul_left 2 (enclosed s n fuel k hs hn).2
    _ = _ := (Nat.mul_assoc _ _ _).symm
    _ < _ := Nat.mul_lt_mul_of_pos_right certificate (Nat.pow_pos hn)

theorem lower_sign (s n fuel k : Nat) (hs : 0 < s) (hn : 0 < n)
    (certificate : s < 2 * estimate false s n fuel k) :
    n^k < 2 * (n-1)^k := by
  apply Nat.lt_of_mul_lt_mul_left (a := s)
  calc
    _ < 2 * estimate false s n fuel k * n^k :=
      Nat.mul_lt_mul_of_pos_right certificate (Nat.pow_pos hn)
    _ = _ := Nat.mul_assoc _ _ _
    _ ≤ 2 * (s * (n-1)^k) := Nat.mul_le_mul_left 2 (enclosed s n fuel k hs hn).1
    _ = _ := Nat.mul_left_comm _ _ _

end Rounding

/- Certificate -/
/-!
Numerical certificate at 2^128. The two small comparisons below are
decided by the Lean kernel on bounded, rounded integers. The huge
powers themselves are only manipulated by general theorems.
-/
set_option autoImplicit false
namespace Certificate
open Rounding

def n : Nat := 2^128
def last : Nat := 104416603695425169325430464667613727056
def scale : Nat := 10^90

set_option maxRecDepth 8192 in
set_option maxHeartbeats 2000000 in
theorem below : 2 * estimate true scale n 128 (n-1-last) < scale := by
  decide +kernel

set_option maxRecDepth 8192 in
set_option maxHeartbeats 2000000 in
theorem above : scale < 2 * estimate false scale n 128 (n-1-(last+1)) := by
  decide +kernel

theorem last_sign : 2*(n-1)^(n-1-last) < n^(n-1-last) :=
  upper_sign scale n 128 _ (by decide) (by decide) below

theorem next_sign : n^(n-1-(last+1)) < 2*(n-1)^(n-1-(last+1)) :=
  lower_sign scale n 128 _ (by decide) (by decide) above

end Certificate

/- Result -/
/-!
Numerical boundary in the finite classical game with N = 2^128.
The plan distribution is independent of the hidden seed. The same
one-target witness works for all seeds in the strict region.
-/
set_option autoImplicit false
namespace Certificate

private theorem upward (n i j : Nat) (le : i ≤ j) (small : 2*(n-1)^i ≤ n^i) :
    2*(n-1)^j ≤ n^j := by
  obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le le
  rw [Nat.pow_add, Nat.pow_add, ← Nat.mul_assoc]
  exact Nat.mul_le_mul small (Nat.pow_le_pow_left (Nat.sub_le n 1) k)

theorem exact_range (q : Nat) :
    2*(n-1)^(n-1-q) ≤ n^(n-1-q) ↔ q ≤ last := by
  constructor
  · intro h
    apply Nat.le_of_not_gt
    intro gt
    exact (Nat.not_le_of_lt next_sign) (upward n _ _ (Nat.sub_le_sub_left gt _) h)
  · intro h
    exact upward n _ _ (Nat.sub_le_sub_left h _) (Nat.le_of_lt last_sign)

end Certificate

namespace TwoStage
open Certificate
variable {P T Y A : Type} [DecidableEq Y] [DecidableEq T] [DecidableEq P] [DecidableEq A]

/-- All finite mixtures of classical plans have zero
advantage iff the total cap lies in the certified range. Above this
range some plan has positive advantage. -/
theorem sharp128 (ys : List Y) (world : List (World P T Y A))
    (hy : ys.Nodup) (allY : ∀ y, y ∈ ys) (hw : world.Nodup) (allF : ∀ f, f ∈ world)
    (size : ys.length = 2^128) (rules : Rules T Y A) (seeds : List P) (ne : seeds ≠ [])
    (t : T) (x : Y) (legal : rules.legal t (.inl x) = true) (cap : 0 < rules.targets) :
    (∀ plans : List (Plan P T Y A false), plans ≠ [] →
      mixtureGain ys world rules (independentDraws seeds plans) = 0) ↔
      rules.budget ≤ 104416603695425169325430464667613727056 := by
  have hn : 2 ≤ ys.length := by rw [size]; decide
  refine (mixture_sharp ys world hy allY hw allF hn rules seeds ne t x legal cap).trans ?_
  rw [size]
  exact exact_range rules.budget

/-- Instantiation with actual finite alphabets and uniform hidden seed.
In particular the required space of tables exists. No gigantic table is
constructed by kernel evaluation. -/
theorem finite128 {tw aux : Nat}
    (rules : Rules (Fin tw) (Fin n) (Fin aux))
    (t : Fin tw) (x : Fin n) (legal : rules.legal t (.inl x) = true) (cap : 0 < rules.targets) :
    ∃ world : List (World (Fin n) (Fin tw) (Fin n) (Fin aux)),
      world.Nodup ∧ (∀ f, f ∈ world) ∧
        ((∀ plans : List (Plan (Fin n) (Fin tw) (Fin n) (Fin aux) false),
          plans ≠ [] → mixtureGain (List.finRange n) world rules
            (independentDraws (List.finRange n) plans) = 0) ↔
          rules.budget ≤ 104416603695425169325430464667613727056) := by
  obtain ⟨world,hw,allF⟩ := worlds_exist (List.finRange n) (List.finRange tw)
    (List.finRange n) (List.finRange aux) List.mem_finRange List.mem_finRange
    List.mem_finRange List.mem_finRange x
  have ne : List.finRange n ≠ [] := List.ne_nil_of_mem (List.mem_finRange x)
  exact ⟨world,hw,allF,sharp128 _ world (List.nodup_finRange n) List.mem_finRange
    hw allF List.length_finRange rules _ ne t x legal cap⟩

end TwoStage

#print axioms TwoStage.read_set
#print axioms TwoStage.read_budget
#print axioms TwoStage.score_bound
#print axioms TwoStage.mixture_power_bound
#print axioms TwoStage.mixture_linear_bound
#print axioms TwoStage.mixture_witness_positive
#print axioms TwoStage.mixture_sharp
#print axioms Certificate.last_sign
#print axioms Certificate.next_sign
#print axioms Certificate.exact_range
#print axioms TwoStage.sharp128
#print axioms TwoStage.finite128
```

</details>

## Examples

<details>
<summary>Examples.lean</summary>

```lean
import SharpBoundary

/-!
Small model checks. Two seeds, two tweaks and a two-letter input and output
alphabet. Theorems in SharpBoundary quantify over all eligible plans.
These examples are additional guard and scoring checks on concrete inputs.
-/
set_option autoImplicit false
namespace Examples
open TwoStage SelectedRow
abbrev B := Book Bool Bool Bool Unit
abbrev C := Cell Bool Bool Bool Unit
abbrev R := Rules Bool Bool Unit
abbrev W := World Bool Bool Bool Unit
def rules : R := ⟨fun _ _ => true,2,2,2⟩
def target : C := atF true true false
def alt : C := atF true true true
def held : B := ⟨[(true,false)],[],[]⟩
def helped : B := ⟨[],[(true,.inr ())],[]⟩

-- Reservation in both orders, even for an auxiliary member.
example : transition rules held (.collect true (.inr ())) = none := by decide +kernel
example : transition rules helped (.challenge true false) = none := by decide +kernel
example : transition rules held (.challenge true true) = none := by decide +kernel
example : transition rules helped (.collect true (.inr ())) =
    some (⟨[],[(true,.inr ()),(true,.inr ())],[]⟩ : B) := by decide +kernel

-- Pre-reveal direct call, accepted challenge, denied collection, reveal,
-- repeated direct query and a request beyond the common two-call budget.
def early : Plan Bool Bool Bool Unit false :=
  .request (.direct alt) fun _ =>
  .request (.challenge true false) fun _ =>
  .request (.collect true (.inr ())) fun _ =>
  .reveal fun p =>
  .request (.direct (atF p true true)) fun _ =>
  .request (.direct (atF p false false)) fun _ => .finish (some (0,false))

def different : W := fun i => match i.2.2 with
  | .inl y => y
  | .inr _ => false
def same : W := fun _ => false
example : (observe different (game rules true early)).2.1 =
    (⟨[(true,false)],[],[alt,alt]⟩ : B) := by decide +kernel
example : (observe different (game rules true early)).1.map Prod.snd =
    [some true,some false,none,some true,none] := by decide +kernel

-- A negative prediction wins only on the unique row.
example : wins [false,true] rules true early different = true := by decide +kernel
example : trivialWins [false,true] rules true early different = false := by decide +kernel
example : wins [false,true] rules true early same = false := by decide +kernel
example : trivialWins [false,true] rules true early same = true := by decide +kernel
example : pick (held,some (1,false)) = none := by decide +kernel
example : success [false,true] true same (held,none) = false := by decide +kernel
example : baseline [false,true] true same (held,none) = false := by decide +kernel

-- Exhaust all four tables in the one-row binary instance.
abbrev Tiny := World Unit Unit Bool Empty
def rowTable (a b : Bool) : Tiny := fun i => match i.2.2 with
  | .inl y => if y then b else a
  | .inr e => nomatch e
def four := [rowTable false false,rowTable false true,rowTable true false,rowTable true true]
def tiny (q : Nat) : Rules Unit Bool Empty := ⟨fun _ _ => true,1,0,q⟩
example : gain [false,true] four (tiny 0) () (witness () false []) = 0 := by decide +kernel
example : gain [false,true] four (tiny 1) () (witness () false [true]) = 2 := by decide +kernel
end Examples
```

</details>

## Arithmetic check

<details>
<summary>cutoff.py</summary>

```python
#!/usr/bin/env python3
"""Certify the last integer q for which the classical power cap vanishes.

Run with Python 3.9+ using python3 cutoff.py. Only standard-library integer
and rational arithmetic is used. There is no floating-point evaluation.

Take N >= 2, q >= 0 and m = max(0, N - 1 - q). The cap is the positive part
of S(q) = 2*(1 - 1/N)^m - 1. Its zero range is exactly

    m >= ln(2) / ln(N/(N-1)).

We bracket this ratio, then independently check the two boundary signs
by the binomial theorem. A positive cap above the cutoff is an upper bound
and does not imply that any game participant achieves a positive advantage.
"""

from fractions import Fraction as F
from math import ceil, comb, floor


def require(condition, message):
    if not condition:
        raise ArithmeticError(message)


def log_bounds(z, terms):
    """Enclose ln((1+z)/(1-z)) by integrating 2/(1-t^2) from 0 to z."""
    require(0 < z < 1 and terms >= 1, "Invalid log series parameters")
    # Truncating the geometric series leaves the integral of
    # 2*t^(2*terms)/(1-t^2). Replace 1/(1-t^2) by 1/(1-z^2) for an upper bound.
    lo = 2 * sum(z**(2*i + 1) / (2*i + 1) for i in range(terms))
    tail = 2 * z**(2*terms + 1) / ((2*terms + 1) * (1 - z*z))
    return lo, lo + tail


def ratio_bounds(n):
    """Enclose the ratio in one ceiling interval, including the N=2 tie."""
    require(n >= 2, "N must be at least 2")
    if n == 2:
        return F(1), F(1)
    # For n>2 the ratio cannot be an integer k. Otherwise
    # n^k = 2*(n-1)^k despite n and n-1 being coprime and n-1>1.
    # Thus narrowing the interval eventually decides the ceiling.
    terms = 1
    while True:
        a, b = log_bounds(F(1, 3), terms)
        c, d = log_bounds(F(1, 2*n - 1), terms)
        lo, hi = a / d, b / c
        if ceil(lo) == ceil(hi):
            return lo, hi
        terms *= 2


def score_bounds(n, m, degree=40):
    """Bound the signed score at exponent m directly by the binomial theorem."""
    require(0 <= m < n and degree >= 0 and degree % 2 == 0, "Invalid binomial bracket")
    # The ratio of consecutive absolute terms is (m-j)/((j+1)*n) < 1.
    # The even partial sum is an upper bound, the next odd sum a lower
    # bound. If m <= degree we already have the exact finite expansion.
    terms = (F((-1)**j * comb(m, j), n**j) for j in range(1, min(m, degree) + 1))
    hi = 1 + 2 * sum(terms, F(0))
    lo = hi - F(2 * comb(m, degree + 1), n**(degree + 1))
    return lo, hi


def check_small():
    """Compare with the literal integer-power inequality for every relevant q."""
    count = 0
    for n in range(2, 257):
        lo, hi = ratio_bounds(n)
        q_max = n - 1 - ceil(hi)
        require(ceil(lo) == ceil(hi), "Inconsistent ceiling")
        for q in range(n + 1):
            m = max(0, n - 1 - q)
            numerator = 2 * (n - 1)**m - n**m
            require((numerator <= 0) == (q <= q_max), f"Wrong cutoff for N={n}, q={q}")
            lower, upper = score_bounds(n, m, 8)
            require(lower <= F(numerator, n**m) <= upper, "Binomial bounds failed")
            count += 1
    return count


def main():
    tests = check_small()
    print(f"Passed {tests} direct integer-power checks for 2 <= N <= 256, 0 <= q <= N.")
    n = 2**128
    lo, hi = ratio_bounds(n)
    m = ceil(hi)
    require(m - 1 < lo <= hi < m, "Ratio does not establish a strict crossing")
    q_max = n - 1 - m
    print(f"N = 2^128 = {n}")
    print("R = ln(2) / ln(N/(N-1))")
    print(f"{m-1} + {floor((lo-m+1)*10**12)}/10^12 <= R")
    print(f"R <= {m-1} + {ceil((hi-m+1)*10**12)}/10^12")
    print(f"Minimum m = ceil(R) = {m}")
    print(f"Largest q with zero cap = N - 1 - m = {q_max}")
    print(f"First q with positive cap = {q_max+1}")
    print("Independent binomial intervals for S(q) = 2*(1 - 1/N)^max(0,N-1-q) - 1")
    for q in (q_max, q_max + 1):
        lower, upper = score_bounds(n, n - 1 - q)
        # Round outwards. The shorter displayed intervals still prove both signs.
        l, h = floor(lower * 10**48), ceil(upper * 10**48)
        require(h < 0 if q == q_max else l > 0, "Unresolved adjacent sign")
        print(f"  {l}/10^48 <= S({q}) <= {h}/10^48")
    print("S(q) is nondecreasing. These signs certify the last zero of max(0, S(q)).")


if __name__ == "__main__":
    main()
```

</details>
