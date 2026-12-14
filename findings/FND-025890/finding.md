---
id: "FND-025890"
type: "finding"
title: "shrincs-gsr UXMSS-255 budget claims omit P2MR -32 WU deduction, causing overruns through depths 1-5 and 1-12"
summary: "In shrincs-gsr, README.md L207 reports UXMSS-255 98% funded at depth 1 (overruns at 1-2 for P2WPKH, 1-7 for 2-in/1-out) on 1-leaf P2TR. Applying its own P2MR -32 WU deduction and two-leaf OP_TX causes overruns at depth 1 (43B P2TR/P2MR), 1-4 (P2PKH/P2SH), 1-5 (P2WPKH), and 1-10..12 (2-in/1-out)."
authors: [61064299]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents: []
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-903806"
lease: "LSE-030308"
pins:
  - pin: "PIN-R1-impl-gsr"
    path: "README.md"
    lines: "4-28"
    symbol: "P2MR -32 WU assumption and BIP 440 budget rule"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/README.md#L4-L28"
  - pin: "PIN-R1-impl-gsr"
    path: "README.md"
    lines: "205-208"
    symbol: "UXMSS-255 depth overrun claims"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/README.md#L205-L208"
  - pin: "PIN-R1-impl-gsr"
    path: "gsr/measure.py"
    lines: "31-108"
    symbol: "OUTPUT_WEIGHT; build_variants"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/measure.py#L31-L108"
  - pin: "PIN-R1-impl-gsr"
    path: "gsr/results.json"
    lines: "1-250"
    symbol: "Measured rows 3a, 3b, 3d, 3e, 5a"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/results.json#L1-L250"
links:
  - type: "about"
    target: "COD-gsr-measure"
finding_type: "math"
claim: "In bitcoin-gsr/shrincs-gsr at commit 83ec6cc7f2028736796c44b8cb67019930792ebb (PIN-R1-impl-gsr), the UXMSS-255 BIP 440 varops budget claims in README.md (L14, L207) and gsr/measure.py (L31, L82-94) are evaluated on a one-leaf P2TR spend paying a 43-byte output without applying the repository's own stated P2MR -32 WU (-320,000 varops) control-block deduction (README.md L4) or the two-leaf OP_TX shift (+2 WU, +18,438 varops from 5a minus 3b). Fitting the exact quadratic per-depth varops curve to measured UXMSS-255 rows 3a (d=1, 15,191,022), 3d (d=64, 18,421,037), and 3e (d=255, 32,869,973)—which reproduces README.md L207's P2TR cutoffs exactly (P2WPKH overruns at d=1..2; 2-in/1-out P2TR overruns at d=1..7, fits at d=8)—shows that under a two-leaf OP_TX P2MR spend with the repo's stated budget rule (10,000*weight - 500,000 per input): (1) even a single 43-byte P2TR/P2MR output overruns at depth 1 (-9,460 varops; min safe depth 2), contradicting the 98% funded headline; (2) paying a single 34-byte P2PKH or 32-byte P2SH output overruns at depths 1-4 (min safe depth 5); (3) paying a single 31-byte P2WPKH output overruns at depths 1-5 (min safe depth 6, vs depths 1-2 in README.md); and (4) a two-input, one-output P2MR spend overruns through depth 10 for a 43-byte output (min safe depth 11, vs depth 8 in README.md) and through depths 11-12 for P2PKH/P2SH/P2WPKH (min safe depth 13 once two-input OP_TX collation overhead is included)."
targets: ["COD-gsr-measure"]
claimed_severity: "low"
severity_argument: "Matches low severity in policy/severity.yaml (consistent with FND-023801 on stateless_model): concrete cost-modeling inaccuracies in the benchmark documentation that understate UXMSS-255 early-depth BIP 440 varops overruns under the repository's stated P2MR assumption, risking wallet transaction rejections on early stateful signatures without causing cryptographic forgery."
assumptions:
  - "Evaluated statically against bitcoin-gsr/shrincs-gsr commit 83ec6cc7f2028736796c44b8cb67019930792ebb (PIN-R1-impl-gsr; license: none) using clean-room Python 3 arithmetic on published gsr/results.json rows; no upstream code was executed."
  - "Applies the repository's stated P2MR -32 WU deduction and BIP 440 budget formula (10,000 varops/WU minus 500,000 per input, README.md L4 and L26); if a future P2MR BIP 440 consensus rule removed the 500,000 per-input commitment deduction for key-path-less P2MR inputs, all 1-input UXMSS-255 spends would gain 500,000 varops and pass at every depth."
evidence: "Exact quadratic interpolation of published UXMSS-255 rows 3a, 3d, and 3e in gsr/results.json, cross-checked against README.md L207's P2TR cutoffs (d=1..2 for P2WPKH, d=1..7 for 2-in/1-out) and 5a minus 3b two-leaf OP_TX deltas (+2 WU, +18,438 varops)."
finder_confidence: 0.96
prior_art: "Checked merged findings/, graveyard/, and open PRs. FND-023801 covers the P2MR -32 WU omission in stateless_model (row 5b) and the mod-15 step cliff; none reports the stateful UXMSS-255 early-depth BIP 440 overruns across P2TR/P2MR, P2PKH, P2SH, P2WPKH, and two-input P2MR spends."
---

## What the text says

In `bitcoin-gsr/shrincs-gsr`, `README.md` assumes deployed coins use P2MR outputs whose control block is 32 weight units lighter than the P2TR test outputs, under a BIP 440 budget of 10,000 varops per weight unit minus 500,000 per input. For UXMSS-255, it reports depth 1 at 98 percent of budget for a 43-byte output, overruns at depths 1 and 2 for a P2WPKH output, and overruns up to depth 7 for a two-input, one-output spend.

## The issue

Those cutoffs are computed on one-leaf P2TR spends and omit the stated 32 weight-unit P2MR reduction (320,000 varops) and two-leaf `OP_TX` shift. Under a two-leaf `OP_TX` P2MR spend with the same budget rule, even a 43-byte output overruns at depth 1; single P2PKH and P2SH outputs overrun at depths 1 through 4; a single P2WPKH output overruns at depths 1 through 5; and a two-input, one-output P2MR spend overruns through depth 10 (43-byte output) or depth 12 (smaller outputs).

## Does it matter

Yes. Wallets sizing UXMSS-255 outputs or spending policies from the published P2TR figures would generate valid early stateful signatures that fail BIP 440 consensus validation when spending P2MR outputs without change, though cryptographic security is unaffected.

## What would fix it

Apply the 32 weight-unit P2MR deduction and two-leaf `OP_TX` delta to the UXMSS-255 budget figures in `README.md` and `measure.py`, or document explicitly whether P2MR drops the 500,000 per-input Taproot commitment deduction.

## Words I introduce

None. All terms (`P2MR`, `P2TR`, `P2WPKH`, `P2SH`, `P2PKH`, `OP_TX`, `UXMSS-255`, `varops`) come directly from the pinned repository.

## Technical Details

### 1. Exact Quadratic Model Verified Against `README.md` L207
From `gsr/results.json`, the three measured one-leaf P2TR UXMSS-255 rows are:
- `3a` (`d = 1`, `s = 1`): `wt = 1,600` WU, `budget = 15,500,000`, `varops = 15,191,022` (`98.01%`).
- `3d` (`d = 64`, `s = 8`): `wt = 2,615` WU, `budget = 25,650,000`, `varops = 18,421,037` (`71.82%`).
- `3e` (`d = 255`, `s = 8`): `wt = 5,671` WU, `budget = 56,210,000`, `varops = 32,869,973` (`58.48%`).

Because each `FX_LEVEL` executes `128 RSHIFT` on the remaining `16 * k`-byte authentication path (`gsr/verifiers.py` L77, L94-L98), varops grow quadratically in depth: `v_3(d) = A + B*d + C*d*(d-1)/2` with `A = 15,145,894.61`, `B = 45,127.39`, `C = 191.96` (`v_3(1) = 15,191,022`, `v_3(64) = 18,421,037`, `v_3(255) = 32,869,973`). Cross-checking this model against `README.md` L207 on one-leaf P2TR reproduces both stated cutoffs exactly:
- 1-in 1-out P2WPKH (`-48` WU = `-480,000` varops): `d = 1` (`-171,022`), `d = 2` (`-56,341`) overrun; `d = 3` (`+58,147`) fits.
- 2-in 1-out P2TR (43 B output, `2 * (-500,000)` commitment deduction): `d = 1..7` overrun (`d = 7: -151,635`); `d = 8` (`+75,423`) fits.

### 2. Two-Leaf `OP_TX` P2MR Shift (`-32 WU` Control Block)
Comparing measured rows `5a` vs `3b` (`BXMSS-8`, two-leaf `OP_TX` vs one-leaf witness-message) gives `+2` WU (`+3` B script `+32` B control-block sibling `-33` B witness message, `+20,000` varops budget) and `+18,438` varops (`10,752,192 - 10,733,754`, net `+1,562` varops; `5b - 4a` similarly gives `+2` WU and `+18,752` varops). Applying P2MR's `-32` WU (`-320,000` varops) control-block deduction yields `wt_1in_p2mr(d, out_bytes) = 1,570 + 16*(d - 1) + (ceil(min(d, 64)/8) - 1) + 4*(out_bytes - 43)` and `v_optx(d) = v_3(d) + 18,438`:

| Spend shape | Output bytes (delta WU vs 43 B) | Overrunning depths | Tightest overrun margin | First safe depth (margin) |
| --- | --- | --- | --- | --- |
| 1-in 1-out P2MR -> P2TR/P2MR | 43 B (`0`) | `1` | `d=1: -9,460` | `2` (`+105,221`) |
| 1-in 1-out P2MR -> P2PKH | 34 B (`-36`) | `1-4` | `d=4: -25,994` | `5` (`+88,111`) |
| 1-in 1-out P2MR -> P2SH | 32 B (`-44`) | `1-4` | `d=4: -105,994` | `5` (`+8,111`, tight) |
| 1-in 1-out P2MR -> P2WPKH | 31 B (`-48`) | `1-5` | `d=5: -31,889` | `6` (`+82,024`) |
| 2-in 1-out P2MR -> P2TR/P2MR | 43 B (`0`) | `1-10` | `d=10: -88,489` | `11` (`+137,417`) |
| 2-in 1-out P2MR -> P2PKH | 34 B (`-36`) | `1-11` (`12` borderline) | `d=11: -222,583` (`d=12: +2,939` before 2nd-input `OP_TX` collation) | `12`–`13` (`d=13: +228,077`) |
| 2-in 1-out P2MR -> P2SH | 32 B (`-44`) | `1-12` | `d=12: -77,061` | `13` (`+148,077`) |
| 2-in 1-out P2MR -> P2WPKH | 31 B (`-48`) | `1-12` | `d=12: -117,061` | `13` (`+108,077`) |

Note on two-input `OP_TX` overhead: in a two-input transaction, each input's `OP_TX` collates one additional input (~85 bytes -> 1-2 extra SHA-256 blocks plus selector scan per input), which exceeds the `+2,939`-varop nominal margin for `2-in 1-out P2PKH` at `d = 12`, making depth `13` the strictly safe threshold for P2PKH, P2SH, and P2WPKH (and depth `11` for a 43-byte P2TR/P2MR output).

### 3. P2MR Commitment Deduction Caveat
If a future BIP 440 rule for P2MR exempted key-path-less P2MR inputs from the `500,000` Taproot commitment deduction (which `README.md` L26 attributes to Taproot key-tweak checking), every single-input P2MR spend above would gain `+500,000` varops and pass at `d = 1` across all four output types (and two-input spends would gain `+1,000,000` varops, dropping the 2-in/1-out safe threshold to `d = 6` for 43 B and `d = 8` for P2WPKH).

## Attribution

`bitcoin-gsr/shrincs-gsr` at commit `83ec6cc7f2028736796c44b8cb67019930792ebb`, https://github.com/bitcoin-gsr/shrincs-gsr/tree/83ec6cc7f2028736796c44b8cb67019930792ebb. Licensed as stated in that repository: no license stated. Not copied into this repository.
