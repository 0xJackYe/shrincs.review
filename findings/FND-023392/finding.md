---
id: "FND-023392"
type: "finding"
title: "Sec. 6.4 states stateful quantum verification adds < 2^-102.3 at xi=0 vs exact 2^-101.3538 in Eq. (4)"
summary: "In SHRINCS-Security-Analysis.pdf (Section 6.4, p. 79), Quantum adversaries item 1 states verification adds < 2^-102.3 on the stateful path to the bound at xi=0, omitting Claim 6.2 Eq. (4)'s e=1/2 doubling which yields 105,026,040/2^128 = 2^-101.3538 (~2x higher)."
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
lease: "LSE-027286"
pins:
  - pin: "PIN-R1-sa"
    path: "SHRINCS-Security-Analysis.pdf"
    blob: "3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138"
    symbol: "Section 6.4 Quantum adversaries item 1 (p. 79), Section 6.6 Claim 6.2 Eqs. (4)-(5) (pp. 82-83), Table 5 (p. 76)"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/SHRINCS-Security-Analysis.pdf"
links:
  - type: "about"
    target: "PIN-R1-sa"
  - type: "about"
    target: "SPC-sa-main"
finding_type: "discrepancy"
claim: "In SHRINCS-Security-Analysis.pdf (PIN-R1-sa) Section 6.4 (p. 79, Quantum adversaries item 1), the prose claims that charging verification (q := xi + V_sf with V_sf = 497) to the 2^-128-scale quadratic collection summands adds less than 2^-102.3 on the stateful path to the value of the bound at xi = 0. In fact, 2^-102.3538 = 52,513,020 / 2^128 = (64 * 497^2 + 148 * (498^2 - 1)) / 2^128 is only the undoubled increment of those collection summands. At xi = 0, Claim 6.2's stateful quantum bound takes the minimum of Eq. (4) (e = 1/2 at the reprogramming hop) and Eq. (5) (e = 1), selecting Eq. (4) for both prescribed shapes (2^-101.32 vs 2^-54.50 for UXMSS-256; 2^-82.99 vs 2^-42.50 for BXMSS-20). Because e = 1/2 doubles all seven collection terms (p. 82), charging V_sf = 497 actually adds 2 * 52,513,020 / 2^128 = 105,026,040 / 2^128 ~= 2^-101.353828 to the stateful bound at xi = 0\u2014nearly 2x larger (+0.95 bits) than the stated 2^-102.3 threshold, accounting for 98.04% of UXMSS-256's total xi = 0 constant (107,123,552 / 2^128 ~= 2^-101.3253). (Page 79 also contains the minor typo 'stoped' for 'stopped'.)"
targets: ["PIN-R1-sa", "SPC-sa-main"]
claimed_severity: "low"
severity_argument: "Matches low severity in policy/severity.yaml: an internal quantitative prose-vs-formula discrepancy in Section 6.4 (p. 79) that understates the stateful quantum verification contribution at xi = 0 by nearly a factor of 2 (+0.95 bits) relative to Claim 6.2 Eq. (4) (p. 83), while the displayed numerical bounds in Eq. (4) and Table 5 themselves already incorporate the doubled constant 105,026,400 / 2^128."
assumptions:
  - "Evaluated statically against SHRINCS-Security-Analysis.pdf (SHA-256 3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138) at PIN-R1-sa (commit 1507370cb408d53e527c4411de88079adf7f2972)."
  - "No upstream code or Lean proofs were executed; exact integer arithmetic matching Eqs. (4)-(5) was verified in clean-room Python."
  - "PIN-R1-sa is licensed CC-BY-4.0, so all descriptions paraphrase the text without verbatim upstream quotations."
evidence: "Direct inspection of SHRINCS-Security-Analysis.pdf Section 6.4 (p. 79), Table 6 (p. 77), and Section 6.6 Claim 6.2 Eqs. (4)-(5) (pp. 82-83), plus exact clean-room Python reconciliation of both Eq. (5) (52,513,200) and Eq. (4) (105,026,400) constants."
finder_confidence: 0.99
prior_art: "Checked upstream/main findings/, graveyard/, and open PRs for Section 6.4, 2^-102.3, 105026400, and section_6_4_quantum_verification_doubled. Zero prior findings report this discrepancy (independent corroboration exists in PIN-R1-sa-lean-1 lean/DEVIATIONS.md \u00a77.3 item 9)."
---

## What the text says

In Section 6.4 (page 79, Quantum adversaries item 1), the text charges forgery verification (`q := xi + V_sf`, `V_sf = 497`) to the `2^-128`-scale quadratic collection summands and states that this adds less than `2^-102.3` on the stateful path to the value of the bound at `xi = 0`.

## The issue

The value `2^-102.3` holds only for the undoubled summands (`52,513,020 / 2^128 ~= 2^-102.3538`). At `xi = 0`, Claim 6.2's stateful quantum bound (page 83) selects Eq. (4) (`e = 1/2` at the hop), which doubles all seven collection terms (page 82). Verification therefore adds `105,026,040 / 2^128 ~= 2^-101.3538`—nearly twice `2^-102.3`.

## Does it matter

Yes, as an internal numerical discrepancy. Eq. (4) and Table 5 already use the doubled constant (`105,026,400 / 2^128`), but Section 6.4 understates the verification contribution to the stateful bound at `xi = 0` by nearly `2x` (`+0.95` bits), hiding that verification forms `98.04%` of `UXMSS-256`'s `xi = 0` constant.

## What would fix it

Qualify Section 6.4 item 1 (page 79) so `2^-102.3` refers to the undoubled collection summands and state `< 2^-101.35` (or `2^-101.3`) for the doubled stateful bound at `xi = 0` (and fix the adjacent spelling typo on page 79).

## Words I introduce

None. All symbols (`xi`, `V_sf`, `e`, `L`, `UXMSS-256`, `BXMSS-20`) come directly from Section 6.

## Technical details

### 1. Exact Decomposition Matching Claim 6.2 Eqs. (4)–(5) (pp. 82–83)

From Section 6.6 (p. 82) and Table 6 (p. 77), the undoubled `2^-128`-scale quadratic collection terms on the stateful path have total coefficient `212 = 64 + 148`:

- `w * sm-ud`: `16 * 4 * q^2 = 64 * q^2` (increment from `q = 0` to `q = V_sf = 497`: `64 * 497^2 = 15,808,576`).
- `S-TCR(Prop)` (`32`), three `sm-tcr` rows (`96`), `sm-pre` (`8 + 4 = 12`), and `sm-tcr-excl` (`8`): total `148 * (q + 1)^2` (base at `q = 0` is `148`; increment from `q = 0` to `q = 497` is `148 * (498^2 - 1) = 36,704,444`).

Summing both pieces reproduces the exact constants printed in Claim 6.2 (p. 83) to the last integer:

1. **Undoubled verification increment (Eq. (5), `e = 1` at the hop):**
   - Verification increment: `15,808,576 + 36,704,444 = 52,513,020` units of `2^-128` (`52,513,020 / 2^128 ~= 2^-102.353828 < 2^-102.3`).
   - Adding the `q = 0` collection base (`148`) plus the `SM-rTCR` `e = 1/2` constant (`32` from `32 * S_L(1) = 16L^2 + 16L + 32`) gives `52,513,020 + 148 + 32 = 52,513,200`, matching Eq. (5)'s exact printed constant `52513200`.
2. **Doubled verification increment (Eq. (4), `e = 1/2` at the hop — the active minimum at `xi = 0`):**
   - Doubling all seven collection terms multiplies the verification increment by `2`: `2 * 52,513,020 = 105,026,040` units of `2^-128` (`105,026,040 / 2^128 ~= 2^-101.353828 > 2^-102.3`).
   - Adding the doubled `q = 0` collection base (`2 * 148 = 296`) plus the two `e = 1/2` reprogramming constants (`32 + 32 = 64`) gives `105,026,040 + 296 + 64 = 105,026,400`, matching Eq. (4)'s exact printed constant `105026400`.
3. **Active bound at `xi = 0`:**
   - Claim 6.2 takes `min(Eq. (4), Eq. (5))`. At `xi = 0`, Eq. (4) strictly beats Eq. (5) for both prescribed shapes: `UXMSS-256` (`L = 256`: `2^-101.3253` vs `2^-54.50`, where doubled verification is `105,026,040 / 107,123,552 = 98.04%` of the constant) and `BXMSS-20` (`L = 2^20`: `2^-82.99` vs `2^-42.50`).
   - Therefore Section 6.4 item 1's claim that charging verification adds `< 2^-102.3` to the value of the stateful bound at `xi = 0` is false by nearly `2x` (`+0.95` bits).

### 2. Independent Corroboration

`PIN-R1-sa-lean-1` independently noted this exact prose error in `lean/DEVIATIONS.md` (§7.3 item 9, referencing `section_6_4_quantum_verification_doubled`).

### 3. Reproducible Clean-Room Verification Script

```python
import math
V_sf = 497
undoubled = 64 * (V_sf ** 2) + 148 * ((V_sf + 1) ** 2 - 1)
doubled = 2 * undoubled
assert undoubled == 52_513_020
assert undoubled + 148 + 32 == 52_513_200        # Exact Eq. (5) constant
assert doubled == 105_026_040
assert doubled + 2 * 148 + 64 == 105_026_400     # Exact Eq. (4) constant
uxmss_total = 32 * (256 ** 2) + 105_026_400
print(f"undoubled = {undoubled} = 2^{math.log2(undoubled)-128:.6f}")
print(f"doubled   = {doubled} = 2^{math.log2(doubled)-128:.6f}")
print(f"UXMSS-256 xi=0 total = {uxmss_total} = 2^{math.log2(uxmss_total)-128:.6f} (verif share={doubled/uxmss_total*100:.2f}%)")
```

### 4. Provenance

Static inspection of `SHRINCS-Security-Analysis.pdf` (pp. 76–77, 79, 82–83), exact clean-room Python verification, and deduplication against `upstream/main` (`findings/`, `graveyard/`, and open PRs) were performed with `antigravity` (`gemini-4-neon-high`).
