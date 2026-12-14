---
id: "FND-024376"
type: "finding"
title: "Theorems 4.2-4.3, Corollary 4.2, and GAME.6 leave q_h, (L,I), and path split unbound after max_A"
summary: "In SHRINCS-Security-Analysis.pdf, Theorems 4.2-4.3 (pp. 48-49), Corollary 4.2 (p. 61), and GAME.6 (p. 68) write InSec^{EU-CMA}(Scheme; xi, q_s) on the LHS while RHS depends on A-specific q_h, (L,I), and (q_s^{sf}, q_s^{sl}), falsifying all four bounds by 16-111+ bits."
authors: [80006453]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - role: "Wave 26B SHRINCS-Security-Analysis Deep Proof Auditor"
      model: "gemini-4-neon-high"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-028440"
pins:
  - pin: "PIN-R1-sa"
    path: "SHRINCS-Security-Analysis.pdf"
    blob: "3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138"
    symbol: "Section 4.3 InSec (p. 40), Theorem 4.1 (p. 47), Theorem 4.2 (p. 48), Theorem 4.3 (p. 49), Corollary 4.2 (p. 61), Section 4.8 GAME.6 (p. 68)"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/SHRINCS-Security-Analysis.pdf"
links:
  - type: "about"
    target: "PIN-R1-sa"
  - type: "about"
    target: "SPC-sa-main"
finding_type: "math"
claim: "In SHRINCS-Security-Analysis.pdf (PIN-R1-sa), Theorems 4.2 (p. 48) and 4.3 (p. 49), Corollary 4.2 (p. 61), and Section 4.8 GAME.6 (p. 68) each quantify over an arbitrary adversary A with time xi, at most q_s signing queries, at most q_h message-hash queries, and (for FXMSS/SHRINCS) chosen structure (L, I) and path split q_s^{sf} + q_s^{sl} = q_s, yet write the adversary-independent maximum InSec^{EU-CMA}(Scheme; xi, q_s) = max_{A'} Succ(A') on the LHS (contrast Theorem 4.1 p. 47, which places Succ(A) on the LHS) while the RHS retains A-specific parameters (q~_h <= q_h + 1, S = q_s*q_h + q_s(q_s-1)/2 + 1, L, I, q_s^{sf}, q_s^{sl}). Instantiating the universal statement at a weak adversary A_0 (e.g., q_h = 0, UXMSS-1 with L = 2, I = 1, or q_s^{sl} = 0) yields literal counterexamples falsifying all four statements by 16 to 111+ bits at exact Table 1 parameters: >111.4 bits on Theorem 4.3 in the standard model at q_s = 1, xi = 2; >40.25 bits on Theorem 4.3 in the pure classical ROM at q_s = 2^{50}, xi = 2^{82} (no q_s <= 2^{40} cap appears in Theorem 4.3's statement); 17.00 classical bits and 16.00 quantum bits on Theorem 4.2 and Corollary 4.2 via BXMSS-20 vs UXMSS-1; and >111.2 bits on GAME.6 (p. 68)."
targets: ["PIN-R1-sa", "SPC-sa-main"]
claimed_severity: "medium"
severity_argument: "Fits medium severity in policy/severity.yaml and matches prior accepted precedent on the same PDF: a quantifier-scope defect falsifying three top-level scheme security theorems/corollaries and the concluding full-scheme bound by 16 to 111+ bits via concrete counterexamples at exact Table 1 parameters, repaired locally by replacing InSec^{EU-CMA} on the LHS with Succ(A) (matching Theorem 4.1) or binding the extra resource parameters in InSec."
assumptions:
  - "Visually verified on rendered pages 47, 48, 49, 61, and 68 of SHRINCS-Security-Analysis.pdf (SHA-256 3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138) at PIN-R1-sa (commit 1507370cb408d53e527c4411de88079adf7f2972)."
  - "No upstream code was executed; all counterexample probabilities and Gamma_{45,10,2^13}(2^50) calculations were verified in clean-room Python."
  - "Because PIN-R1-sa is licensed CC-BY-4.0, all references paraphrase the text without verbatim quotations."
evidence: "Visual inspection of rendered SHRINCS-Security-Analysis.pdf pages 47, 48, 49, 61, and 68, paired with four explicit clean-room counterexamples verifying LHS vs RHS across Theorems 4.2-4.3, Corollary 4.2, and Section 4.8 GAME.6."
finder_confidence: 0.98
prior_art: "Checked upstream/main findings/, graveyard/, and open PRs. FND-017735 covers only Lemma 4.1(ii) (unbound xi_1 in the collection lemma); FND-017742 covers t_sim/PRF simulation time; FND-004859 covers strict < on q_5, q_8; FND-023390 covers Remark 4.6 randomized A_1. Zero prior findings or graveyard notes cover unbound q_h, (L, I), or (q_s^{sf}, q_s^{sl}) after max_A in Theorems 4.2-4.3, Corollary 4.2, or p. 68 GAME.6."
---

## What the text says

Section 4.3 (page 40) defines `InSec` as the maximum success probability over all admissible adversaries within the listed resource parameters. Theorem 4.1 (page 47) correctly puts `Succ(A)` on the left-hand side, whereas Theorem 4.2 (page 48), Theorem 4.3 (page 49), Corollary 4.2 (page 61), and `GAME.6` (page 68) quantify over `A` yet put `InSec^{EU-CMA}(Scheme; xi, q_s)` on the left-hand side.

## The issue

All four right-hand sides retain adversary-specific parameters absent from `InSec^{EU-CMA}(Scheme; xi, q_s)`: message-hash queries `q_h` (via `q~_h <= q_h + 1` and `S`), tree counts `(L, I)`, and path split `(q_s^{sf}, q_s^{sl})`. Because the left-hand side maximizes over every `(xi, q_s)` adversary, instantiating the statement at a weak `A_0` (`q_h = 0`, `L = 2, I = 1`, or `q_s^{sl} = 0`) bounds an optimal `A*` by `A_0`'s tiny right-hand side.

## Does it matter

Yes. All four headline statements are literally false: concrete counterexamples at Table 1 parameters falsify Theorem 4.3 by over `111.4` bits (standard model) and `40.25` bits (pure classical random-oracle model), Theorem 4.2 and Corollary 4.2 by `17.00` classical and `16.00` quantum bits, and `GAME.6` by over `111.2` bits.

## What would fix it

Replace `InSec^{EU-CMA}(...; xi, q_s)` on the left-hand side of Theorems 4.2–4.3, Corollary 4.2, and `GAME.6` with `Succ(A)` (matching Theorem 4.1), or bind `(q_h, L, I, q_s^{sf}, q_s^{sl})` inside `InSec^{EU-CMA}` and include `q_s <= 2^{40}` in Theorem 4.3.

## Words I introduce

`A_0` and `A*` denote our instantiating weak adversary and optimal counterexample adversary. All other symbols come directly from `SHRINCS-Security-Analysis.pdf`.

## Technical details

*Attribution (CC BY 4.0):* All references to `SHRINCS-Security-Analysis.pdf` (`SHRINCS/Security-Analysis` at commit `1507370cb408d53e527c4411de88079adf7f2972`, SHA-256 `3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138`) are paraphrased without verbatim upstream quotations.

*Subagent verification note:* A research subagent (`gemini-4-neon-high`) identified the quantifier-scope errors across Theorems 4.2–4.3, Corollary 4.2, and `GAME.6` and constructed the counterexamples. We independently rendered pages 47, 48, 49, 61, 68, 76, and 79 of `SHRINCS-Security-Analysis.pdf` as PNG images to verify every printed symbol visually, checked `upstream/main` and open PRs for non-overlap, and independently recomputed every numerical bound and `Gamma_{45,10,2^{13}}(2^{50})` in clean-room Python.

### 1. Exact printed LHS vs unbound RHS parameters

| Statement | Page | Printed LHS (`max_A`) | Unbound `A`-specific RHS parameters |
| --- | --- | --- | --- |
| Theorem 4.2 | p. 48 | `InSec^{EU-CMA}(FXMSS; xi, q_s)` | `q_h` (`q~_h <= q_h + 1`, `q_s + q_h + 1`), `(L, I)` |
| Theorem 4.3 | p. 49 | `InSec^{EU-CMA}(SLH-DSA; xi, q_s)` | `q_h` (`q~_h^{sl} <= q_h + 1`); also omits `q_s <= 2^{40}` in statement |
| Corollary 4.2 | p. 61 | `InSec^{EU-CMA}(FXMSS; xi, q_s)` | `q_h` (`q~_h <= q_h + 1`, `S = q_s q_h + q_s(q_s - 1)/2 + 1`), `(L, I)` |
| Section 4.8 `GAME.6` | p. 68 | `InSec^{EU-CMA}(SHRINCS; xi, q_s)` | `q_h`, `(L, I)`, `(q_s^{sf}, q_s^{sl})` (contradicts Theorem 4.1 p. 47's `Succ(A)`) |

### 2. Four verified counterexamples at exact Table 1 parameters

1. **Theorem 4.3 (p. 49), standard model (`q_s = 1 <= 2^{40}`, `xi = 2`):** Model `Th_lambda`, `PRF`, `PRF_msg^{sl}` as ideal 128-bit random oracles, and define keyed `H_msg^{sl}` with uniform hidden secrets `s_1, s_2 <-$ {0,1}^{128}` acting as an ideal RO except on three inputs: `(0^{128}, PK.seed, PK.sl, M_trig) -> s_1 || 0^{128}`, `(s_1, PK.seed, PK.sl, M_trig) -> s_2 || 0^{128}`, and `(s_2, PK.seed, PK.sl, 0x00 || 0x00 || R_prev || M_rest) -> H_msg^{sl}(R_prev, PK.seed, PK.sl, 0x00 || 0x00 || eps)` for `R_prev != s_2` and nonempty `M_rest`.
   - Adversary `A*` (`xi = 2, q_s = 1, q_h = 2`) signs `M_0 = eps` to get `(R_0, sigma_FORS, sigma_HT)`, recovers `s_1 -> s_2` in 2 `H_msg^{sl}` queries, and outputs forgery `M* = R_0 || "forge"` with `(s_2, sigma_FORS, sigma_HT)`, winning whenever `R_0 not in {0^{128}, s_1, s_2}`: **LHS `>= 1 - 2^{-127}`**.
   - Any ITSR adversary `B` making `<= 1` challenge query and `q~_h^{sl} <= 1` query to `H_msg^{sl}` hits `{0^{128}, s_1, s_2}` or guesses `s_2` with probability `<= 6/2^{128}`, and otherwise faces a pure RO (`<= 2 * Gamma_{45,10,2^{13}}(1) < 2^{-173}`). Instantiating Theorem 4.3 at `A_0` (`xi = 2, q_s = 1, q_h = 0 -> q~_h^{sl} = 1`) gives **RHS `<= (54*2 + 98687 + 6)/2^{128} + 2^{-174} = 2.9035e-34 = 2^{-111.4078}`** (`> 111.4`-bit falsification inside `q_s <= 2^{40}`).
2. **Theorem 4.3 (p. 49), pure classical ROM (`q_s = 2^{50}, xi = 2^{82}`):** Theorem 4.3's formal statement places no cap `q_s <= 2^{40}` (that restriction appears only in prose below the theorem). Exact evaluation gives `Gamma_{45,10,2^{13}}(2^{50}) = 2.697226e-24 = 2^{-78.2948}`. Adversary `A*` (`q_h = xi = 2^{82}`) queries `H_msg^{sl}` `2^{82}` times after `2^{50}` signatures and wins with probability `>= 0.9999975`, whereas instantiating Theorem 4.3 at `A_0` (`q_h = 0 -> q~_h^{sl} = 1`) bounds **RHS `<= (54 * 2^{82} + 98687)/2^{128} + 2 * Gamma_{45,10,2^{13}}(2^{50}) = 7.6739e-13 = 2^{-40.2451}`** (`> 40.25`-bit pure-ROM falsification).
3. **Theorem 4.2 (p. 48) & Corollary 4.2 (p. 61), unbound `(L, I)` (`BXMSS-20` vs `UXMSS-1`, `q_s = 1, xi = 2^{16} + 1 = 65537`):** Model `H_msg^{sf}, F, Th_{32}` as ideal ROs and `H_grind` as a grind-complete RO (Conjecture 3.1). Let `H(P, T, x)` equal an ideal RO except on the single depth-19 `BXMSS-20` internal-node tweak `t_P = (z = 236, i = P[0:19 bits])`, where `H(P, t_P, x) := RO(P, t_P, 0^{256})` for all `x`.
   - Adversary `A*` (`xi = 65537, q_s = 1`) chooses `BXMSS-20` (`L* = 2^{20}, I* = 2^{20} - 1`), reads `i* = P[0:19 bits]`, signs leaf `(235, 2*i*)` to obtain the 19 upper siblings above `t_P`, evaluates `H_msg^{sf}` once + honest grinding (`<= 2^{16}` calls), and outputs a valid forgery at `(235, 2*i*)` with probability **LHS `= 1`**.
   - Instantiating Theorem 4.2 and Corollary 4.2 at `A_0` choosing `UXMSS-1` (`L_0 = 2, I_0 = 1, q_h = 0`, so `q_3 = 1, q_5 = 3`, `q_3 + q_5 = 4`): conditioning on `P[0:19]` leaves 109 uniform bits independent of `t_P`, and by Definition 4.12's reservation rule every collection-tested tweak is unchallengeable, so `Pr[t_P in Q] = p / 2^{19}` regardless of `q_lambda`. Thus **Theorem 4.2 classical RHS `<= 4/2^{19} + (38*65537 + 13427)/2^{128} = 7.6294e-6 = 2^{-17.0000}`** (17.00-bit falsification) and **Corollary 4.2 quantum RHS `<= 2*(4/2^{19}) + 2^{-36.5} = 1.5259e-5 = 2^{-16.0000}`** (16.00-bit falsification).
4. **Section 4.8 `GAME.6` (p. 68), unbound `(q_h, L, I, q_s^{sf}, q_s^{sl})`:** Using Counterexample 1's `H_msg^{sl}` with `A*` (`q_s^{sl} = 1, q_s^{sf} = 0, q_h = 2, xi = 2`) against `A_0` (`q_s^{sl} = 0, q_s^{sf} = 1, L = 2, I = 1, q_h = 0`) yields **LHS `>= 1 - 2^{-127}`** vs **RHS `<= (92*2 + 112115)/2^{128} = 3.3002e-34 = 2^{-111.2230}`** (`> 111.2`-bit falsification).

### 3. Clean-room verification script

```python
import math
lam, t, k = 32.0, 8192, 10
gamma, lp = 0.0, -lam
for r in range(1, 150):
    lp += math.log(lam) - math.log(r)
    gamma += math.exp(lp) * (1.0 - (1.0 - 1.0 / t) ** r) ** k
rhs1 = (54 * 2 + 98687 + 6) / 2**128 + 2**-174
rhs2 = (54 * 2**82 + 98687) / 2**128 + 2 * gamma
rhs3_cl = 4 / 2**19 + (38 * 65537 + 13427) / 2**128
rhs3_q = 2 * (4 / 2**19) + 2**-36.5
rhs4 = (92 * 2 + 112115) / 2**128
print(f"CE1=2^{math.log2(rhs1):.4f}, CE2=2^{math.log2(rhs2):.4f}, CE3_cl=2^{math.log2(rhs3_cl):.4f}, CE3_q=2^{math.log2(rhs3_q):.4f}, CE4=2^{math.log2(rhs4):.4f}")
```
