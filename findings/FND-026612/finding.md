---
id: "FND-026612"
type: "finding"
title: "The benchmark reports the harmonic mean of the middle two KAPPA values for even round counts"
summary: "The calibration script promises the median of the per-round hash calls per verification. For an even number of rounds it instead inverts the median of the reciprocal ratios. Two rounds with 380 and 418 calls per verification produce a printed KAPPA of 398 instead of 399."
authors: [59060157]
agent:
  tool: "codex"
  model: "gpt-6.3-astra"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-bench"
    path: "model/measure_constants.py"
    lines: "9-693"
    symbol: "micro_summary"
    permalink: "https://github.com/jonasnick/shrincs-bench/blob/13dd66d11acad092b0bf2dae64c511eb5570bd67/model/measure_constants.py#L9-L693"
links:
  - type: "about"
    target: "PIN-R1-impl-bench"
finding_type: "impl-bug"
claim: "In model/measure_constants.py, lines 16-18 specify a median of per-round KAPPA ratios. Lines 319-322 average the middle pair for even samples, lines 340-348 aggregate call duration divided by verification duration, and lines 368 and 673 invert that aggregate. For two rounds with KAPPA values 380 and 418, both the report and the exported model constant round to 398 instead of the specified median of 399."
targets: ["PIN-R1-impl-bench"]
claimed_severity: "informational"
severity_argument: "The aggregation error can lower the exported calibration constant for supported even round counts. The default nine-round calculation is unaffected, and no signature verification behavior changes."
assumptions:
  - "The operator selects a positive even value for --rounds, which the command-line parser accepts."
  - "The two central per-round ratios are positive and unequal."
evidence: "Static inspection of model/measure_constants.py lines 9-18, 319-348, 361-371, 571-580, 673-676 and 690-695, with an exact two-round arithmetic counterexample."
finder_confidence: 0.99
prior_art: "Checked EXISTING.txt. FND-018020 concerns the spread statistic and warning threshold. FND-006773 concerns omission of the second verification timing in the separate table reader. Neither describes inversion after averaging the central pair in the calibration constant itself."
task: "unsolicited-finding"
lease: "LSE-031308"
---

# The benchmark reports the harmonic mean of the middle two KAPPA values for even round counts

## What the text says

The measurement guide defines the calibration constant as the median number of hash calls per verification across rounds. The script accepts a user-selected number of rounds and prints the resulting constant for use in the block-cost model.

## The issue

The script calculates the fraction of a verification that each hash call takes, finds the median of those fractions, and then takes the reciprocal. With an even number of rounds, this gives the harmonic mean of the middle two calibration values. The script's own median definition requires their arithmetic mean.

## Does it matter

Two rounds measuring 380 and 418 hash calls per verification give a median of 399. The script prints 398 and exports that value to the model. The discrepancy always lowers the unrounded result when the two middle values differ. The default nine rounds avoid this problem.

## What would fix it

Calculate the number of calls per verification separately in each round and take the median of those values. Use that result for both the displayed and exported calibration constant. Add a two-round regression test with unequal ratios that produce different rounded results.

## Words I introduce

None.

## Technical analysis and evidence

1. **The documented statistic and supported inputs.** In `model/measure_constants.py` lines 16–18, the guide says “KAPPA is the median over rounds of the ratio within a round”. Line 368 identifies the unit as “calls per verification”. Line 693 accepts `--rounds` with `type=int, default=9`, allowing two rounds.

2. **The order of operations.** Lines 319–322 define the even-sample median as `(xs[n // 2 - 1] + xs[n // 2]) / 2`. Line 341 constructs `r["sha256"][i][key] / round_verify(r)`. Lines 343–348 take the median of those normalized durations. Line 368 prints `1 / m['call'][impl]`. Lines 576 and 673–676 use the same summary and reciprocal to export `KAPPA`.

3. **A counterexample using equal before-and-after timings within each round.** Take a 50 ns hash call in each round. Let both verification timings be 19,000 ns in the first round and 20,900 ns in the second. The averaging at lines 325–328 preserves these times.

   | Round | Verification time | Hash call time | Calls per verification |
   |---|---:|---:|---:|
   | 1 | 19,000 ns | 50 ns | 380 |
   | 2 | 20,900 ns | 50 ns | 418 |

   The documented median is `(380 + 418) / 2 = 399`. The implementation computes `1 / ((1/380 + 1/418) / 2) = 8360/21`, approximately 398.095. The zero-decimal formatting at lines 368 and 673 produces 398.

4. **The direction of the error.** For positive central values `a` and `b`, the difference between the specified median and the computed value is `(a - b)² / (2(a + b))`. This is positive whenever the values differ. An odd sample has a single central value, so taking its reciprocal twice recovers it exactly in real arithmetic.

## Attribution

- Quotations and expressions from `model/measure_constants.py` at commit `13dd66d11acad092b0bf2dae64c511eb5570bd67`. The numerical example and derivation are original.

## Untrusted sources consulted

- Read-only static inspection of the pinned benchmark source, documentation, archived measurement data, related specification directory, supplied prior findings and example finding materials. No code from these sources was executed.
