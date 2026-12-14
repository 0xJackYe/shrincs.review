---
id: "FND-025714"
type: "finding"
title: "sa-lean-2 FreshCmp over-quantifies k >= R and unreachable prev lists, breaking reachability in ExecMore"
summary: "CompleteReads.FreshCmp requires cmp prev k not in prev for every list of length < R and every natural number k, dropping execution reachability in ExecMore.kBoundOn_toRAdv_of_fresh and blocking valid fresh completions even when |X2| < R."
authors: [80006453]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - role: "Wave 30B Deep SA-Lean-2 Formalization Auditor"
      model: "gemini-4-neon-high"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-030104"
pins:
  - pin: "PIN-R1-sa-lean-2"
    path: "lean-reprogramming/ShrincsSecurity/ReproNote/CompleteReads.lean"
    lines: "102-120"
    symbol: "cmpTail, LRAdv.toRAdvFrom, LRAdv.toRAdv"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/3c915682f2332b92809ea1cadaa1004485d59e38/lean-reprogramming/ShrincsSecurity/ReproNote/CompleteReads.lean#L102-L120"
  - pin: "PIN-R1-sa-lean-2"
    path: "lean-reprogramming/ShrincsSecurity/ReproNote/CompleteReads.lean"
    lines: "235-270"
    symbol: "FreshCmp, kBound_cmpTail, kBound_toRAdvFrom, kBound_toRAdv_of_fresh"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/3c915682f2332b92809ea1cadaa1004485d59e38/lean-reprogramming/ShrincsSecurity/ReproNote/CompleteReads.lean#L235-L270"
  - pin: "PIN-R1-sa-lean-2"
    path: "lean-reprogramming/ShrincsSecurity/ReproNote/CompleteReads.lean"
    lines: "350-357"
    symbol: "exists_not_kBound_toRAdv"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/3c915682f2332b92809ea1cadaa1004485d59e38/lean-reprogramming/ShrincsSecurity/ReproNote/CompleteReads.lean#L350-L357"
  - pin: "PIN-R1-sa-lean-2"
    path: "lean-reprogramming/ShrincsSecurity/ReproNote/ExecMore.lean"
    lines: "911-949"
    symbol: "kBoundOn_cmpTail, kBoundOn_toRAdvFrom, kBoundOn_toRAdv_of_fresh"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/3c915682f2332b92809ea1cadaa1004485d59e38/lean-reprogramming/ShrincsSecurity/ReproNote/ExecMore.lean#L911-L949"
  - pin: "PIN-R1-sa-lean-2"
    path: "lean-reprogramming/DEVIATIONS.md"
    lines: "331-337"
    symbol: "Section 8.5 completion freshness and exists_not_kBound_toRAdv summary"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/3c915682f2332b92809ea1cadaa1004485d59e38/lean-reprogramming/DEVIATIONS.md#L331-L337"
links:
  - type: "about"
    target: "PIN-R1-sa-lean-2"
  - type: "about"
    target: "IMP-sa-lean-2"
finding_type: "discrepancy"
claim: "In SHRINCS/Security-Analysis at commit 3c915682f2332b92809ea1cadaa1004485d59e38 (PIN-R1-sa-lean-2, CC-BY-4.0, paraphrased), CompleteReads.FreshCmp R cmp (CompleteReads.lean L235-236) requires cmp prev k not in prev for every list prev : List X2 with prev.length < R and every natural number k : Nat, and both CompleteReads.kBound_toRAdv_of_fresh (L267-270) and the execution-level theorem ExecMore.kBoundOn_toRAdv_of_fresh (ExecMore.lean L945-949) take FreshCmp R cmp unchanged. In reality, cmpTail (CompleteReads.lean L102-116) only invokes cmp prev i at actually reached .done leaves (with non-zero state in KBoundOn) and only for completing-call indices i <= prev.length < R. Consequently: (1) valid completion rules whose fallback returns a default value for unreachable k >= R are rejected even when R <= |X2|; (2) ExecMore.kBoundOn_toRAdv_of_fresh drops execution reachability for the completion rule; and (3) algorithms whose reachable .done leaves repeat earlier inputs so |prev.toFinset| + r_rem <= |X2| admit strictly fresh completions even when |X2| < R, yet FreshCmp R cmp is unsatisfiable for every cmp (refuting DEVIATIONS.md L334-335's blanket claim that for |X2| < R no rule works)."
targets:
  - "PIN-R1-sa-lean-2"
  - "IMP-sa-lean-2"
claimed_severity: "low"
severity_argument: "Fits low severity in policy/severity.yaml: formalization hypothesis over-quantification that unnecessarily rejects valid completion rules and drops execution reachability in ExecMore.kBoundOn_toRAdv_of_fresh without breaking any proved bound."
assumptions:
  - "Static read-only inspection of SHRINCS/Security-Analysis at commit 3c915682f2332b92809ea1cadaa1004485d59e38 (CC-BY-4.0, zero verbatim quotes; no Lean compiled or executed) and clean-room Python 3 counterexample verification."
evidence: "Static inspection of CompleteReads.lean L102-120, L235-270, and L350-357, ExecMore.lean L911-949, and DEVIATIONS.md L331-337, with two concrete counterexamples at (R=2, |X2|=2) and (R=3, |X2|=2)."
finder_confidence: 0.99
prior_art: "Checked upstream/main findings/, graveyard/, and open PRs on PIN-R1-sa-lean-2. Zero prior records mention kBoundOn_toRAdv_of_fresh or kBoundOn_cmpTail. Distinct from FND-020416 (1 <= R and .done post-call charging in lem_repro_reads_atMost), FND-022036 (hpad in Padding/Complete order theorems), and FND-024965 (hpad in ReadsPadding)."
---

## What the text says

In `CompleteReads.lean` and `ExecMore.lean`, `kBound_toRAdv_of_fresh` and `kBoundOn_toRAdv_of_fresh` require `FreshCmp R cmp`, demanding `cmp prev k ∉ prev` for every list `prev` of length below `R` and every natural number `k`. `DEVIATIONS.md` states via `exists_not_kBound_toRAdv` that when `|X2| < R`, no completion rule works.

## The issue

`LRAdv.toRAdv` calls `cmp prev i` inside `cmpTail` only at actually reached `.done` leaves (with non-zero state in `KBoundOn`) and only with `i <= prev.length < R`. Quantifying `FreshCmp` over all `k` and all length-`< R` lists rejects valid rules with fallback outputs at unreachable `k >= R`, drops execution reachability in `ExecMore.kBoundOn_toRAdv_of_fresh`, and makes `FreshCmp` unsatisfiable whenever `|X2| < R`, even for algorithms whose reachable early outputs repeat inputs and retain unused elements of `X2`.

## Does it matter

Yes. Callers cannot apply `kBound_toRAdv_of_fresh` or `ExecMore.kBoundOn_toRAdv_of_fresh` to valid rules defined only on `k < R` or to algorithms admitting fresh completions when `|X2| < R`.

## What would fix it

Restrict freshness to `i <= prev.length < R` along lists `prev` reachable at `.done` leaves (with non-zero state in `KBoundOn`), and clarify `DEVIATIONS.md` that `exists_not_kBound_toRAdv` exhibits one worst-case witness rather than ruling out every algorithm when `|X2| < R`.

## Words I introduce

None. All identifiers (`FreshCmp`, `cmpTail`, `LRAdv.toRAdv`, `LRAdv.toRAdvFrom`, `kBound_toRAdv_of_fresh`, `kBoundOn_toRAdv_of_fresh`, `kBound_cmpTail`, `kBoundOn_cmpTail`, `exists_not_kBound_toRAdv`, `KBound`, `KBoundOn`) come directly from the pinned Lean files.

## Technical details

*Attribution and license note:* Target `SHRINCS/Security-Analysis` at commit `3c915682f2332b92809ea1cadaa1004485d59e38` (`PIN-R1-sa-lean-2`, `CC-BY-4.0`). Paraphrased strictly with zero verbatim quotes or blockquotes.

*Subagent verification note:* A research subagent (`gemini-4-neon-high`) identified the over-quantification of `CompleteReads.FreshCmp` across `k >= R` and non-occurring `prev` lists and its propagation into `ExecMore.kBoundOn_toRAdv_of_fresh`. We independently inspected `CompleteReads.lean` lines 98–120, 232–275, and 346–362, `ExecMore.lean` lines 908–952, and `DEVIATIONS.md` lines 328–340, checked both counterexamples, and verified zero overlap against `upstream/main` and live open PRs.

### Exact analysis and counterexamples

In `CompleteReads.lean` (lines 102–116), `LRAdv.toRAdvFrom` enters `cmpTail cmp accept prev 0 r` at each `.done accept` leaf (starting with `i = 0`, `prev.length + r = R`), and each recursive step of `cmpTail` prepends `cmp prev i` to `prev` and increments `i` by `1` while decrementing `r` by `1`. Thus every actual call to `cmp prev i` satisfies `0 <= i <= prev.length < R` and occurs only for histories `prev` actually produced by `A` along a path reaching `.done` (and only with non-zero state `ψ ≠ 0` under `KBoundOn`).

1. **Counterexample 1 — Unreachable index `k >= R` (even when `R <= |X2|`):**
   - Take `R = 2` and `X2 = Fin 2` (`|X2| = 2 >= R`).
   - Define `cmp prev k` to return `1` if `0 ∈ prev` else `0` for `k < 2`, and `0` for `k >= 2`.
   - Inside `cmpTail`, `i` takes only values `0` or `1` and `prev.length < 2`, so every completing call satisfies `cmp prev i ∉ prev`, and both `(A.toRAdv cmp).KBound` and `(A.toRAdv cmp).KBoundOn` hold for every `A` satisfying `A.KBound` / `A.KBoundOn`.
   - Yet `FreshCmp 2 cmp` fails at unreachable `(prev = [0], k = 2)` where `cmp [0] 2 = 0 ∈ [0]`, blocking both `kBound_toRAdv_of_fresh` and `ExecMore.kBoundOn_toRAdv_of_fresh`.
2. **Counterexample 2 — Valid fresh completion with `|X2| < R` and non-occurring `prev`:**
   - Take `R = 3`, `X2 = Fin 2` (`|X2| = 2 < 3 = R`), `X1 = Unit`, `Y = ZMod 2`, `E = Unit`.
   - Let `A : LRAdv Unit (Fin 2) (ZMod 2) Unit 3` issue zero hash queries, make two `.call`s on constant input `0 : Fin 2`, and output `.done (fun _ => true)` with `r = 1` completing call left.
   - With `qh = ![0, 1, 0]`: call 0 sees `prev = []` (`0 + 0 <= 0`), call 1 sees `prev = [0]` (`0 + 1 <= 1`), and `.done` sees `prev = [0, 0]` (`k = 0 <= 0`), so both `A.KBound 0 [] ![0, 1, 0]` and `A.KBoundOn b H init 0 [] ![0, 1, 0]` hold.
   - Taking `cmp _ _ := (1 : Fin 2)`, the sole completing call runs with `prev = [0, 0]` and chooses `1 ∉ [0, 0]`, so both `(A.toRAdv cmp).KBound 0 [] ![0, 1, 0]` and `(A.toRAdv cmp).KBoundOn b H init 0 [] ![0, 1, 0]` hold.
   - Yet `FreshCmp 3 cmp` is **unsatisfiable for every `cmp`**, because at unreachable `prev = [0, 1]` (length `2 < 3`) no element of `Fin 2` avoids `[0, 1]`. This also shows `DEVIATIONS.md` lines 334–335 overstates `exists_not_kBound_toRAdv` (lines 350–357): that theorem only exhibits one algorithm (`.done` at `qh = 0`) that lacks a fresh completion when `|X2| < R`, rather than proving no completion rule works for any algorithm when `|X2| < R`.
