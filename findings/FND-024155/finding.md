---
id: "FND-024155"
type: "finding"
title: "Undetectability.pdf Lemma 11 asserts false unsigned equality Succ_pre - Succ_ow = Adv_ud"
summary: "Undetectability.pdf Lemma 11 (p. 13) asserts unsigned Succ^{sm-pre}(A) - Succ^{sm-ow}(A) = Adv^{sm-ud}(C) despite Definition 4 (p. 8) defining Adv^{sm-ud} >= 0 via |...|; strict total-output counterexamples give LHS < 0 < RHS, while sa-lean-1 silently adds |...|."
authors: [80006453]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - role: "Wave 25A Security Analysis and Lean Auditor"
      model: "gemini-4-neon-high"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-028176"
pins:
  - pin: "PIN-R1-sa"
    path: "Undetectability.pdf"
    blob: "ef86e199f441dd98d6d2364e138ca6a3bab0a1962eb487e8fdb1f46813714afc"
    symbol: "Section 2.3 Definition 4 (p. 8) and Section 3.3 Lemma 11 (p. 13)"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/Undetectability.pdf"
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/ShrincsSecurity/Undetectability/Theorems/SmPre.lean"
    lines: "77-88"
    symbol: "TwoStageAdversary.lemma11"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Undetectability/Theorems/SmPre.lean#L77-L88"
  - pin: "PIN-R1-sa-lean-1"
    path: "lean/DEVIATIONS.md"
    lines: "618-627"
    symbol: "Section 5.1 Lemma 11 deviation note"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/DEVIATIONS.md#L618-L627"
links:
  - type: "about"
    target: "PIN-R1-sa"
  - type: "about"
    target: "PIN-R1-sa-lean-1"
  - type: "about"
    target: "SPC-sa-undetectability"
finding_type: "math"
claim: "In Undetectability.pdf (PIN-R1-sa, SHA-256 ef86e199f441dd98d6d2364e138ca6a3bab0a1962eb487e8fdb1f46813714afc), Section 2.3 Definition 4 (p. 8) defines SM-UD advantage with absolute value, Adv^{sm-ud}_{Th,p}(C) = |Pr[b=1] - Pr[b=0]| >= 0, whereas Section 3.3 Lemma 11 (p. 13) asserts the unsigned equality Succ^{sm-pre}_{Th,p}(A) - Succ^{sm-ow}_{Th,p}(A) = Adv^{sm-ud}_{Th,p}(C). This equality is false whenever Succ^{sm-pre} < Succ^{sm-ow}: even requiring strictly valid outputs (j, x*) in {1, 2} x M without aborting, an explicit adversary gives Succ^{sm-pre} = 5/81 < 1/9 = Succ^{sm-ow} (LHS = -4/81 != +4/81 = RHS) at |M| = |N| = 3, p = 2, q = 3 (exhaustively verified over all 6,561 tuples), Succ^{sm-pre} = 3/25 < 17/125 = Succ^{sm-ow} at |M| = 2, |N| = 5, p = 2, q = 2, and LHS < 0 < RHS for every |M| = |N| = m >= 3. In PIN-R1-sa-lean-1, TwoStageAdversary.lemma11 (Undetectability/Theorems/SmPre.lean:84-88) silently adds absolute-value bars to prove |A.succPre - A.succOw| = smUdAdv A.hopAccept, while lean/DEVIATIONS.md section 5.1 (L618-627) omits documenting this forced correction to the printed lemma."
targets: ["PIN-R1-sa", "PIN-R1-sa-lean-1", "IMP-sa-lean-1", "SPC-sa-undetectability"]
claimed_severity: "low"
severity_argument: "Matches low severity in policy/severity.yaml: Lemma 11 as printed in Undetectability.pdf (p. 13) is literally false with exhaustively verified strict-output counterexamples, and the Lean formalization silently alters the lemma statement without documenting the paper defect in DEVIATIONS.md; downstream Corollary 12 remains sound because Succ^{sm-pre} - Succ^{sm-ow} <= |Succ^{sm-pre} - Succ^{sm-ow}| = Adv^{sm-ud}."
assumptions:
  - "Evaluated statically against Undetectability.pdf (SHA-256 ef86e199f441dd98d6d2364e138ca6a3bab0a1962eb487e8fdb1f46813714afc) at PIN-R1-sa and SmPre.lean / DEVIATIONS.md at PIN-R1-sa-lean-1 (commit 70b8733c0252f4f1df34dd5baac0a09eeeb37034)."
  - "No upstream code was compiled or executed; finite-domain counterexamples were exhaustively enumerated in clean-room Python."
  - "Because both targets are licensed CC-BY-4.0, all references are paraphrased without verbatim quotations."
evidence: "Direct inspection of Undetectability.pdf Definition 4 (p. 8) and Lemma 11 (p. 13), lean/ShrincsSecurity/Undetectability/Theorems/SmPre.lean (L77-88), and lean/DEVIATIONS.md (L618-627), plus exhaustive clean-room Python verification over all 6,561 tuples for |M| = |N| = 3, p = 2, q = 3 and all 625 functions for |M| = 2, |N| = 5, p = 2, q = 2."
finder_confidence: 0.99
prior_art: "Checked upstream/main findings/, graveyard/, and open PRs for Lemma 11, lemma11, and Undetectability.pdf. FND-005118 covers static (q_1, q_2) splits, [AddGroup M], and dropped cap p in SmPre.lean, and does not mention Lemma 11's unsigned equality error or the undocumented abs modification."
---

## What the text says

In `Undetectability.pdf`, Definition 4 (page 8) defines `SM-UD` distinguishing advantage as the absolute difference between acceptance probabilities in the real and random worlds, `|Pr[b = 1] - Pr[b = 0]|`. Lemma 11 (page 13) then states the exact unsigned equality `Succ^{sm-pre}_{Th,p}(A) - Succ^{sm-ow}_{Th,p}(A) = Adv^{sm-ud}_{Th,p}(C)`.

## The issue

Because `Adv^{sm-ud}` is non-negative by Definition 4, Lemma 11 fails whenever an adversary succeeds strictly less often in `SM-PRE` than in `SM-OW`. Even requiring strictly valid outputs `(j, x*) in {1, 2} x M` without aborting, an explicit adversary on `|M| = |N| = 3` (`p = 2`, `q = 3`) achieves `Succ^{sm-pre} = 5/81` and `Succ^{sm-ow} = 1/9`, making the left-hand side `-4/81` while the right-hand side is `+4/81`. The same sign failure holds for `|M| = 2, |N| = 5` (`q = 2`) and every `|M| = |N| >= 3`. Meanwhile, `SmPre.lean:84-88` silently adds absolute-value bars to the left-hand side without disclosing this forced statement change in `DEVIATIONS.md` section 5.1.

## Does it matter

Yes, as a literal mathematical error in a stated lemma and an undocumented Lean-versus-paper correction. Downstream Corollary 12 still holds because the signed difference is bounded above by its absolute value.

## What would fix it

Add absolute-value bars around the left-hand side of Lemma 11 in `Undetectability.pdf` (or replace `=` with `<=`), and record the forced statement correction in `lean/DEVIATIONS.md` section 5.1.

## Words I introduce

None. All symbols (`Succ^{sm-pre}`, `Succ^{sm-ow}`, `Adv^{sm-ud}`, `Th`, `M`, `N`, `p`, `q`, `A`, `C`) come directly from `Undetectability.pdf`.

## Technical details

*Attribution (CC BY 4.0):* All references to `Undetectability.pdf` (`SHRINCS/Security-Analysis` at `1507370cb408d53e527c4411de88079adf7f2972`, SHA-256 `ef86e199f441dd98d6d2364e138ca6a3bab0a1962eb487e8fdb1f46813714afc`) and `kevaundray/SHRINCS-Security-Analysis` (`70b8733c0252f4f1df34dd5baac0a09eeeb37034`) are paraphrased without verbatim upstream quotations.

*Subagent verification note:* A research subagent (`gemini-4-neon-high`) flagged Lemma 11's unsigned equality and the silent absolute-value fix in `SmPre.lean`. We independently inspected `Undetectability.pdf` pages 8 and 13, `SmPre.lean` lines 75–96, and `DEVIATIONS.md` lines 605–640. During clean-room Python verification we overruled the subagent's initial `|M| = |N| = 2, q = 1` sketch (which implicitly relied on an abort/forfeit output) and constructed strictly total-output counterexamples (always returning a valid `(j, x*) in {1, 2} x M`), exhaustively verified below.

### 1. Contradiction between Definition 4 and Lemma 11

- **Definition 4 (`Undetectability.pdf`, p. 8):** defines `Adv^{sm-ud}_{Th,p}(C) = |Pr[C^{Th,O} => 1 | b = 1] - Pr[C^{Th,O} => 1 | b = 0]| >= 0`.
- **Lemma 11 (`Undetectability.pdf`, p. 13):** constructs distinguisher `C` by running `A` and returning `1` iff `A`'s output `(j, x*)` satisfies `Th(P, T_j, x*) = y_j`, so `Pr[C => 1 | b = 0] = Succ^{sm-pre}(A)` and `Pr[C => 1 | b = 1] = Succ^{sm-ow}(A)`. Lemma 11 asserts the unsigned equality `Succ^{sm-pre}_{Th,p}(A) - Succ^{sm-ow}_{Th,p}(A) = Adv^{sm-ud}_{Th,p}(C)`, whereas Definition 4 gives `Adv^{sm-ud}_{Th,p}(C) = |Succ^{sm-ow}(A) - Succ^{sm-pre}(A)|`. Whenever `Succ^{sm-pre}(A) < Succ^{sm-ow}(A)`, the LHS is strictly negative while the RHS is strictly positive.

### 2. Strict total-output counterexamples (zero abort/forfeit required)

Consider the following deterministic adversary `A` with `p = 2` distinct tweaks `(T_1, T_2)` and `q = |M|` queries (always outputting a valid `(j, x*) in {1, 2} x M`, matching both `Undetectability.pdf` Definitions 5–6 and `SmPre.lean`'s total output type `T x M`):
1. Stage 1 challenges `T_1, T_2` and receives `(y_1, y_2)`.
2. Stage 2 evaluates `Th(P, T_1, x)` for all `x in M` (`q = |M|` queries).
3. Output rule:
   - If `y_1` is absent from `{Th(P, T_1, x) : x in M}` (impossible in `SM-PRE`, probability `(1 - 1/|N|)^{|M|}` in `SM-OW`), output `(2, x_0)`.
   - Else if there exists `x_bad in M` with `Th(P, T_1, x_bad) != y_1`, output `(1, x_bad)` (guaranteed loss in both worlds).
   - Else (`Th(P, T_1, x) = y_1` for every `x in M`), output `(2, x_0)`.

Exact closed-form probabilities for arbitrary `|M| >= 1, |N| >= 2`:
- `Succ^{sm-pre}(A) = (|N| + |M| - 1) / (|M| * |N|^{|M|})` (only Case 3 can win, with probability `1 / |N|^{|M| - 1}` times the independent `T_2` hit probability `1/|M| + (1 - 1/|M|)/|N|`).
- `Succ^{sm-ow}(A) = ((|N| - 1)^{|M|} + 1) / |N|^{|M| + 1}` (Cases 1 and 3 together win with probability `1/|N|` on `T_2`).

Concrete exhaustively verified instances:
- **`|M| = |N| = 3`, `p = 2`, `q = 3` (`3^6 * 3^2 = 6,561` exact tuples each):** `Succ^{sm-pre}(A) = 405 / 6,561 = 5/81 ≈ 0.06173`, `Succ^{sm-ow}(A) = 729 / 6,561 = 1/9 ≈ 0.11111`, so **LHS = `-4/81` != `+4/81` = RHS**.
- **`|M| = 2`, `|N| = 5`, `p = 2`, `q = 2` (all `5^4 = 625` functions):** `Succ^{sm-pre}(A) = 3/25 = 15/125`, `Succ^{sm-ow}(A) = 17/125`, so **LHS = `-2/125` != `+2/125` = RHS**.
- **All `|M| = |N| = m >= 3` (including SHRINCS `m = 2^{128}`):** `Succ^{sm-pre}(A) = (2m - 1) / m^{m+1} < ((m - 1)^m + 1) / m^{m+1} = Succ^{sm-ow}(A)` strictly for every `m >= 3`.

### 3. Silent absolute-value fix in `SmPre.lean` and omission in `DEVIATIONS.md`

- In `lean/ShrincsSecurity/Undetectability/Theorems/SmPre.lean` (`L77-88`), `smUdReal_hopAccept` (`L77`) and `smUdRand_hopAccept` (`L81`) identify `smUdReal = A.succPre` and `smUdRand = A.succOw`, and `theorem lemma11` (`L84-88`) proves `|A.succPre - A.succOw| = smUdAdv A.hopAccept` via `abs_sub_comm`—quietly wrapping the paper's unsigned LHS in `|...|`.
- In `lean/DEVIATIONS.md` section 5.1 (`L618-627`), the note describes `lemma11` as applying `abs_sub_comm` on `rfl` identities without disclosing that `Undetectability.pdf` Lemma 11 omitted the absolute value and is false as printed.

### 4. Clean-room exhaustive verification script

```python
import itertools
from fractions import Fraction

pre_w = ow_w = tot = 0
for f in itertools.product((0, 1, 2), repeat=6):
    Th1, Th2 = f[:3], f[3:]
    for a, b in itertools.product((0, 1, 2), repeat=2):
        tot += 1
        for mode in (0, 1):
            y1, y2 = (Th1[a], Th2[b]) if mode == 0 else (a, b)
            if y1 not in Th1:
                j, x = 2, 0
            else:
                bad = [u for u in (0, 1, 2) if Th1[u] != y1]
                j, x = (1, bad[0]) if bad else (2, 0)
            won = (Th1[x] == y1) if j == 1 else (Th2[x] == y2)
            if won:
                if mode == 0: pre_w += 1
                else: ow_w += 1

assert (pre_w, ow_w, tot) == (405, 729, 6561)
p_pre, p_ow = Fraction(pre_w, tot), Fraction(ow_w, tot)
assert p_pre - p_ow == Fraction(-4, 81) and abs(p_ow - p_pre) == Fraction(4, 81)
print(f"PASS: SM-PRE={p_pre}, SM-OW={p_ow}, LHS={p_pre-p_ow} != RHS={abs(p_ow-p_pre)}")
```
