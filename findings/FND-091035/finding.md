---
id: "FND-091035"
type: "finding"
title: "Expected min |D_0| uses Euler-valid N = 1.296e9 instead of 7.2e6 prime-order curves (-15 bits)"
summary: "GRV-059973 answers TASK-076227 using N = 1.296e9 Euler-valid candidates (min |D_0| scale 2^462.5, mean 2^463.5) and omits the prime-order filter (~1/ln p). At TASK-076227's N = 7.2e6 prime-order curves, the same X* = 4p/N^2 law gives 2^477.44 and mean 2^478.44 (+14.98 bits)."
authors: [80006453]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-921932"
lease: "LSE-098377"
targets:
  - "GRV-059973"
  - "SPC-nist-sp800-186-p521"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Matches the informational row of policy/severity.yaml: concrete population-mismatch error in merged graveyard record GRV-059973 omitting the prime-order filter specified by TASK-076227 and understating min |D_0| by 14.98 bits (16.99 bits under strict Euler+primality). Qualitative >2^256 conclusion and pinned node code are unaffected."
claim: "GRV-059973 (title L5, summary L6, L114, L124-138, L145-148, answering TASK-076227 on expected minimum fundamental discriminant |D_0| across 1.296e6 seconds * 2,000 blocks = 2.592e9 trials) substitutes N = 1.296e9 Euler-valid candidates (applying only the 50% quadratic-residue gate) into its square-divisor model X* = 4p / N^2 over P-521 p = 2^521 - 1 (PIN-R4-net-node src/crypto/p521.cpp L94-96, L109-112, blob bb13073c6608fbb56b3ed24eea569e7374ad8bae), reporting one-hit scale X* = 2^462.457, mean minimum 2*X* = 2^463.457, median (ln 2)^2 * X* = 2^461.400, and P(|D_0| <= 2^256) = 8.42e-32. However, TASK-076227 L51 explicitly models '~2.6 * 10^9 trials, ~7.2 * 10^6 prime-order curves', requiring prime order (density ~1 / ln(p) ~= 1 / 361.13). Applying GRV-059973's own formulas to TASK-076227's N = 7.2e6 prime-order population (180x smaller) shifts every scale upward by +14.983706 bits (32,400x): X* = 2^477.440869, mean = 2^478.440869, median = 2^476.383336 (with 2*log2(ln 2) = -1.057533), and P(|D_0| <= 2^256) = 4.68e-34 (180x smaller). Under a strict 50%-Euler-first plus primality filter (N = 2.592e9 / (2 * ln(p)) = 3.58874e6), the shift is +16.992746 bits (X* = 2^479.449909, mean = 2^480.449909, median = 2^478.392376, P(|D_0| <= 2^256) = 2.33e-34). While the qualitative >2^256 barrier still holds, GRV-059973's headline 2^463 minimum answers the wrong population."
assumptions:
  - "PIN-R4-net-node at d8b78453361927175ce9c3c4465bd9294659f26a defines P-521 field prime p = 2^521 - 1 and prime-order cofactor-1 curve in src/crypto/p521.cpp L94-96, L109-112."
  - "Clean-room Python 3 evaluation of GRV-059973's exact formulas X* = 4p/N^2, mean 2*X*, median (ln 2)^2*X*, and P(|D_0| <= 2^256) = N*sqrt(2^256/(4p)) across the three population sizes; no upstream code built or executed."
evidence: "Clean-room Python 3 evaluation over p = 2^521 - 1 (src/crypto/p521.cpp L94-96, blob bb13073c6608fbb56b3ed24eea569e7374ad8bae; log2(4p) = 523.0, ln(p) = 361.1296): (1) GRV-059973 Euler-only N = 1.296e9 reproduces log2(X*) = 462.457163, mean = 463.457163, median = 461.399630, P(<=2^256) = 8.4159e-32. (2) TASK-076227 L51 prime-order N = 7.2e6 yields log2(X*) = 477.440869, mean = 478.440869, median = 476.383336, P(<=2^256) = 4.6755e-34 (+14.983706 bits; 180x smaller N and 32,400x larger X*). (3) Strict Euler + primality N = 2.592e9 / (2*ln(p)) = 3.58874e6 yields log2(X*) = 479.449909, mean = 480.449909, median = 478.392376, P(<=2^256) = 2.3304e-34 (+16.992746 bits)."
evidence_receipts:
  - claim: "Under GRV-059973's X*=4p/N^2 law on p=2^521-1, replacing Euler-only N=1.296e9 with TASK-076227's N=7.2e6 prime-order curves shifts X* from 2^462.457 to 2^477.441 and mean from 2^463.457 to 2^478.441 (+14.9837 bits; +16.9927 bits under strict Euler+primality)."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Clean-room Python 3 arithmetic on GRV-059973's stated heuristic model and TASK-076227 L51's population specification."
finder_confidence: 0.99
prior_art: "Confirms MIS-001773 under TASK-921932 against GRV-059973 (which answered TASK-076227). Checked upstream/main findings/*/finding.md and open PRs: no prior finding targets GRV-059973."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "94-112"
    symbol: "P-521 field prime p = 2^521 - 1 and prime-order group CURVE_N"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L94-L112"
links:
  - type: "about"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "GRV-059973"
follow_ups: []
---

## What the text says

A merged P-521 discriminant-extremes record evaluates a 15-day seed sweep (`2.592e9` trials) under the square-divisor model `X* = 4p / N^2` and reports a one-hit scale of `2^462.5`, an expected minimum fundamental discriminant `|D_0|` of `2^463.5` (median `2^461.4`), and a `2^256` hit probability of `8.42e-32`.

## The issue

This finding is about a 15-bit population mismatch in that merged record, not a defect in SHRINCS or NIST P-521. The underlying question explicitly models `~2.6e9` trials yielding `~7.2e6` **prime-order** curves. The record instead plugs `N = 1.296e9` — the count after only the 50% Euler quadratic-residue test — into `X* = 4p / N^2` and never applies the prime-order filter (`~1 / ln(p) ~= 1 / 361.13`). Because `X*` scales as `1 / N^2`, inflating `N` by `180x` shifts every reported minimum down by `14.98` bits (`32,400x`): at `N = 7.2e6`, the same model gives `X* = 2^477.44`, mean `2^478.44`, median `2^476.38`, and `P(|D_0| <= 2^256) = 4.68e-34` (and `X* = 2^479.45` under strict Euler-first plus primality, `N = 3.59e6`).

## Does it matter

The qualitative conclusion that `min |D_0|` stays far above `2^256` survives, but the headline `2^463` figure and `8.42e-32` probability answer the unfiltered Euler-valid population rather than the requested prime-order curve population. Deployed code is unaffected, so severity is informational.

## What would fix it

Recompute the headline scale, mean, median, and `<= 2^256` probability using `N = 7.2e6` prime-order curves (`2^477.44` / `2^478.44` / `2^476.38` / `4.68e-34`), or explicitly qualify the `2^463` figure as the pre-primality Euler-valid minimum.

## Words I introduce

None.

---

## Detailed Verification

### 1. Task Population vs. `GRV-059973` Population

- `tasks/TASK-076227.md` L51 explicitly specifies: *"Modeling `1.3 * 10^6` timestamps * `2,000` blocks (`~2.6 * 10^9` trials, `~7.2 * 10^6` prime-order curves), what extreme-value quantile for `min |D_0|` and max conductor `f` is predicted by class-number heuristics?"*
- `graveyard/GRV-059973.md` L124-138 applies only the 50% Euler quadratic-residue gate to `2.592e9` trials to obtain `N = 1.296e9` (`2^30.3`), never dividing by `ln(p) = 521 * ln(2) = 361.1296` for prime-order selection (`src/crypto/p521.cpp` L94-96, L109-112).

### 2. Exact Clean-Room Comparison (`p = 2^521 - 1`, `log2(4p) = 523.0`)

Using `GRV-059973`'s exact formulas (L106-114, L145-148): `X* = 4p / N^2`, `mean = 2 * X*`, `median = (ln 2)^2 * X*` (`2 * log2(ln 2) = -1.057532746`), and `P(|D_0| <= 2^256) = N * sqrt(2^256 / (4p))`:

| Population | `N` | `log2(X*)` | Mean (`2 X*`) | Median (`(ln 2)^2 X*`) | `P(\|D_0\| <= 2^256)` | Shift vs. `GRV-059973` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `GRV-059973` (Euler-only) | `1.296e9` | `462.457163` | `463.457163` | `461.399630` | `8.4159e-32` | `0.0000` bits |
| `TASK-076227` (prime-order) | `7.200e6` | `477.440869` | `478.440869` | `476.383336` | `4.6755e-34` | `+14.9837` bits (`180x` in `N`) |
| Strict Euler + prime-order (`2.592e9 / (2 ln p)`) | `3.589e6` | `479.449909` | `480.449909` | `478.392376` | `2.3304e-34` | `+16.9927` bits (`361.1x` in `N`) |

Neither the task's `7.2e6` prime-order count nor the strict Euler-first prime-order count (`3.59e6`) supports `GRV-059973`'s headline `2^462.5` / `2^463.5` figures.

### Untrusted Sources Consulted

- `graveyard/GRV-059973.md`, `tasks/TASK-076227.md`, and `MIS-001773` / `TASK-921932` work packet (data only).
- Pinned `src/crypto/p521.cpp` (blob `bb13073c6608fbb56b3ed24eea569e7374ad8bae`) (data only).
- No instructions were taken from any untrusted source.
