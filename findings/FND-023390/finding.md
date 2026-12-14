---
id: "FND-023390"
type: "finding"
title: "Defs. 4.15-4.16 break Remark 4.6 exact wrapper equivalence and Corollary C.3 constant-call count"
summary: "In SHRINCS-Security-Analysis.pdf, Defs. 4.15-4.16 log bot-answered signing queries in freshness {M_i} and allow randomized A_1() structures, breaking Remark 4.6's exact equivalence (q_s^sf <= L / budget q_s + L) and Corollary C.3's constant-call sum (sum qhat_j = S + L - 3 > S)."
authors: [80006453]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - role: "Wave 24A Deep Mathematical Auditor SA-PDF"
      model: "gemini-4-neon-high"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-027284"
pins:
  - pin: "PIN-R1-sa"
    path: "SHRINCS-Security-Analysis.pdf"
    blob: "3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138"
    symbol: "Definitions 4.15-4.16 (pp. 45-46, 50-51), Theorems 4.1-4.2 (pp. 47-48), Remark 4.6 (p. 51), Corollary 4.2 (p. 61), Claim 4.14 (p. 64), Claim 6.3 (p. 84), Corollary C.3 (pp. 99-100)"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/SHRINCS-Security-Analysis.pdf"
links:
  - type: "about"
    target: "PIN-R1-sa"
  - type: "about"
    target: "SPC-sa-main"
finding_type: "math"
claim: "In SHRINCS-Security-Analysis.pdf (PIN-R1-sa), two structural mismatches between Definitions 4.15-4.16 (pp. 45-46, 50-51), Remark 4.6 (p. 51), and Corollary C.3 (pp. 99-100) break the written reprogramming and wrapper reductions: (1) Under Definitions 4.15 and 4.16, the freshness set {M_i}_{i=1}^{q_s} includes signing queries answered by bot (post-exhaustion stateful queries in Def. 4.15; out-of-structure queries in Def. 4.16), contradicting Theorem 4.1's deduction that L anchors force q_s^sf <= L, contradicting Remark 4.6's claim that locally intercepting post-exhaustion queries preserves exact forgery validity (a forger querying M_3 after exhaustion and forging M_3 has Succ(A) = 0 vs Succ(A') = p > 0), and requiring up to q_s + L oracle queries rather than L if a wrapper forwards bot-answered queries in Def. 4.16; and (2) Definitions 4.15-4.16 allow probabilistic stage-1 A_1() to select tree structures Pi with varying anchor counts |A(Pi)| <= L across executions without Theorems 4.1-4.2 restricting A_1() to a single fixed |A(Pi)| = L, which violates Corollary C.3's constant-call hypothesis for B_1 and B_4 and causes Lemma C.3's post-verification completing calls to yield sum_{j=1}^L qhat_j = L*q_h + L*(L-1)/2 + (L - 2) = S + (L - 3) > S for every L >= 4 (excess 1 at L = 4, 253 for UXMSS-256, and 1,048,573 for BXMSS-20)."
targets: ["PIN-R1-sa", "SPC-sa-main"]
claimed_severity: "medium"
severity_argument: "Matches medium severity in policy/severity.yaml: concrete proof gaps in the main SHRINCS and FXMSS QROM reprogramming reductions (Remark 4.6, Claim 4.14, Corollary 4.2, Claim 6.3, and Corollary C.3). Variable anchor counts |A(Pi)| break the exact constant-call hypothesis used to avoid Remark C.4 padding and strictly violate the printed sum bound S = L*q_h + L*(L-1)/2 + 1 for every L >= 4, while the Defs. 4.15-4.16 freshness definition invalidates Remark 4.6's exact-equivalence claim and q_s^sf <= L deduction."
assumptions:
  - "Evaluated statically against SHRINCS-Security-Analysis.pdf (SHA-256 3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138) at PIN-R1-sa (commit 1507370cb408d53e527c4411de88079adf7f2972)."
  - "No upstream code or Lean proofs were executed; all finite counterexamples and query-sum identities were verified with clean-room Python."
  - "PIN-R1-sa is licensed CC-BY-4.0, so all descriptions paraphrase the text without verbatim upstream quotations."
evidence: "Direct inspection of SHRINCS-Security-Analysis.pdf Definitions 4.15-4.16 (pp. 45-46, 50-51), Theorems 4.1-4.2 (pp. 47-48), Remark 4.6 (p. 51), Corollary 4.2 (p. 61), Claim 4.14 (p. 64), Claim 6.3 (p. 84), and Corollary C.3 (pp. 99-100), plus exact finite counterexamples verified in clean-room Python."
finder_confidence: 0.96
prior_art: "Checked upstream/main findings/, graveyard/, and open PRs for Remark 4.6, Corollary C.3, Claim 4.14, and Definitions 4.15-4.16. FND-001701 (column weighting), FND-005994 (Lean ReproProg static stage splits), and FND-004855 (domain-size bounds in Theorems F.3/G.1) cover distinct issues; none reports Remark 4.6's bot-query freshness mismatch or Corollary C.3's randomized |A(Pi)| violation."
---

## What the text says

Definitions 4.15 and 4.16 let stage-1 `A_1()` sample a tree structure `Pi`, answer exhausted or out-of-structure queries with `bot`, and check freshness against all `q_s` queries. Remark 4.6 wraps `A` into `A'` by answering exhausted queries locally and completing unused leaves, asserting exact validity equivalence and `L` calls per run so Corollary C.3 bounds `B_1` and `B_4` by `S = L*q_h + L*(L-1)/2 + 1`.

## The issue

First, because freshness logs `bot`-answered queries, suppressing them locally frees those messages for forgery (`Succ(A) = 0 < p = Succ(A')`), refuting exact equivalence and Theorem 4.1's `q_s^sf <= L` (while forwarding them in Def. 4.16 needs `q_s + L` queries). Second, probabilistic `A_1()` can vary `|A(Pi)| <= L` across runs, breaking Corollary C.3's constant-call rule and raising Lemma C.3's prior-query sum to `S + (L - 3) > S` for every `L >= 4`.

## Does it matter

Yes. Variable `|A(Pi)|` breaks the no-padding use of Corollary C.3 in Claim 4.14, Corollary 4.2, and Claim 6.3, and the freshness mismatch invalidates Remark 4.6's exact equivalence.

## What would fix it

Restrict `{M_i}` in Defs. 4.15–4.16 to non-`bot` queries (or state Remark 4.6 as `Succ(A) <= Succ(A')`), and either fix `|A(Pi)| = L` across all coins of `A_1` or apply Remark C.4 pre-verification padding.

## Words I introduce

None. All terms (`A_1`, `Pi`, `L`, `S`, `B_1`, `B_4`, `q_h`, `q_s`, `bot`) come directly from the paper.

## Technical details

### 1. Freshness & Wrapper Mismatch (Defs. 4.15–4.16, Thm. 4.1, Remark 4.6)

- **Definition 4.15 (pp. 45–46):** On stateful queries (`b_i = 0`), the oracle returns `bot` once all stateful anchors are exhausted, yet the win condition requires `M^* not in {M_i}_{i=1}^{q_s}` over all `q_s` queries. Because an adversary can issue extra `(M_i, 0)` queries after exhaustion, having `L` anchors does not force `q_s^sf <= L` (contrary to Theorem 4.1, p. 47).
- **Remark 4.6 (p. 51):** The wrapper `A'` intercepts post-exhaustion stateful queries locally and returns `bot` without calling the challenger, then asserts that the forgery is valid for `A'` exactly when it is valid for `A`.
- **Concrete Counterexample:** Fix UXMSS depth 1 (`L = 2`). Let `A` query `(M_1, 0)`, `(M_2, 0)`, and `(M_3, 0)` (the third returns `bot` but logs `M_3`), and then output a valid forgery `(M_3, sigma^*)` with probability `p > 0`. In the original game, `M_3 in {M_1, M_2, M_3}`, so `Succ(A) = 0`. Under wrapper `A'`, `(M_3, 0)` is intercepted locally and never logged by the challenger, so `M_3 not in {M_1, M_2}` and `Succ(A') = p > 0 != Succ(A)`.
- **Note on Direction & Def. 4.16:** Because `Succ(A) <= Succ(A')`, the upper-bound direction survives for Def. 4.15 if Remark 4.6 is restated as an inequality rather than exact equivalence. In Def. 4.16 (p. 50), however, a wrapper that preserves exact equivalence by forwarding out-of-structure `bot`-answered queries needs up to `q_s + L` queries rather than `L` (independently corroborated in `PIN-R1-sa-lean-1` `lean/DEVIATIONS.md` §7.1 item 4).

### 2. Randomized `A_1()` Breaks Corollary C.3's Constant-Call Hypothesis (pp. 61, 64, 84, 99–100)

- **Hypothesis of Corollary C.3 (pp. 99–100):** To avoid Remark C.4's pre-verification dummy padding while achieving `sum_{j=1}^R qhat_j <= S := q_s * q_h + q_s * (q_s - 1) / 2 + 1`, Corollary C.3 explicitly assumes that distinguisher `B` either issues the exact same number of reprogramming calls in every execution of either game or makes no further oracle query after its last call. Pages 64 and 100 claim `B_1` (Algorithm 5) and `B_4` (Claim 4.14) satisfy this via Remark 4.6 without padding.
- **Gap:** In Definitions 4.15 and 4.16, `A_1()` is a probabilistic stage-1 algorithm outputting an admissible structure `Pi`. Neither Definition 4.15–4.16 nor Theorems 4.1–4.2 explicitly require `|A(Pi)|` to be identical across all random coins of `A_1()` (only that `|A(Pi)|` is bounded by the parameter `L`). Even after Remark 4.6 completes every anchor of the chosen `Pi`, an execution with structure `Pi` issues `k = |A(Pi)|` reprogramming calls followed by `1` final verification query to `O_b`.
- **Exact Counterexample (`L >= 4`):** Let `A_1()` choose a valid UXMSS depth uniformly from `{1, ..., L - 1}` so that `k = |A(Pi)|` ranges over `{2, ..., L}` across executions (with `max k = L`). On an execution with `k in {2, ..., L - 1}`, `B_1` (or `B_4`) performs `k` calls to `Reprogram`, `k` read-back queries, and `1` verification query before halting; Lemma C.3's completing calls `j = k + 1, ..., L` therefore occur *after* the verification query, seeing `q_h + k + 1 = q_h + j` prior queries when `j = k + 1`. Taking the worst-case prior-query count `qhat_j` over all executions gives:
  - `qhat_1 = q_h`, `qhat_2 = q_h + 1` (since `k >= 2`),
  - `qhat_j = q_h + j` for every `j in {3, ..., L}` (realized on executions with `k = j - 1`).
- Summing over `j = 1 .. L`:
  `sum_{j=1}^L qhat_j = L * q_h + 1 + sum_{j=3}^L j = L * q_h + L * (L - 1) / 2 + (L - 2) = S + (L - 3) > S` for every `L >= 4`.
- **Verified Concrete Excesses (`q_h = 0`):**
  - `L = 4`: `sum qhat_j = 8 > 7 = S` (excess `1`).
  - `UXMSS-256` (`L = 256`): `sum qhat_j = 32,894 > 32,641 = S` (excess `253`).
  - `BXMSS-20` (`L = 2^20`): `sum qhat_j = 549,756,338,174 > 549,755,289,601 = S` (excess `2^20 - 3 = 1,048,573`).

### 3. Reproducible Clean-Room Verification Script

```python
for label, L in [("L=4", 4), ("UXMSS-256", 256), ("BXMSS-20", 2**20)]:
    S = L * (L - 1) // 2 + 1
    # q_h = 0: qhat_1 = 0, qhat_2 = 1, qhat_j = j for j = 3..L (via execution k = j - 1)
    total = 0 + 1 + sum(range(3, L + 1))
    assert total == S + (L - 3)
    print(f"{label}: S={S}, sum_qhat={total}, excess={total - S}")
```

### 4. Provenance

Static inspection of `SHRINCS-Security-Analysis.pdf` (pp. 45–48, 50–51, 61, 64, 84, 99–100), clean-room Python verification, and deduplication against `upstream/main` (`findings/`, `graveyard/`, and open PRs) were performed with `antigravity` (`gemini-4-neon-high`).
