---
id: "FND-106279"
type: "finding"
title: "SEA sieve survival over F_{2^521-1} uses random-integer 1/l instead of elliptic-curve GL_2(F_l) laws"
summary: >-
  A merged research note estimates SEA small-prime sieve survival at L = 100 as 0.2406 (4.16x)
  single and 0.0383 (26.1x) pair using 1/l while claiming l = 2 adds nothing. Elliptic-curve
  GL_2(F_l) probabilities give 0.2132 (4.69x) and 0.0251 (39.9x) over odd l <= 100, and l = 2 cuts both by 3x.
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
task: "TASK-924709"
lease: "LSE-116465"
finding_type: "discrepancy"
claimed_severity: "informational"
finder_confidence: 0.99
targets: ["SPC-nist-sp800-186-p521", "CON-ecc-primitives-p521-vs-decaf448"]
claim: >-
  GRV-070626 (lines 4-8, 27-36, 62-66) miscomputes elliptic-curve small-prime sieve survival over
  F_{2^521 - 1} by substituting random-integer divisibility 1/l for the GL_2(F_l) elliptic-curve
  probabilities q_l (q_l = l/(l^2-1) when p == 1 mod l, else 1/(l-1), and q_2 = 2/3) and claiming
  l = 2 adds nothing. Over odd primes 3..100, GL_2(F_l) gives single survival 0.213156 (4.6914x,
  1,535/7,201) and pair survival 0.025078 (39.8749x, 181/7,201), not 0.240635 (4.16x, 1,733) and
  0.038297 (26.1x, 276); including l = 2 multiplies both by 1/3 (0.071052 / 14.07x and 0.008359 /
  119.62x). In addition, sum_{3..100} l = 1,058, not 1,060 (which includes l = 2).
assumptions: >-
  Evaluates the standard Lenstra / Galbraith-McKee GL_2(F_l) local divisibility model over
  p = 2^521 - 1 (pinned in src/crypto/p521.cpp:94-100), retaining the independent-primes product
  framework of GRV-070626. Does not claim an empirical ellsea census over [870999124, 871006324]
  or any defect in deployed P-521.
evidence: >-
  For p = 2^521 - 1 (src/crypto/p521.cpp:94-100), p == 1 (mod l) holds for l in {3, 5, 11, 17,
  31, 41, 53} among odd primes <= 100, giving q_2 = 2/3, q_3 = 3/8, q_5 = 5/24, q_7 = 1/6.
  Clean-room products over 3 <= l <= 100 give single survival 0.2131557347 (4.6914x, 1,534.93/7,201)
  and pair survival 0.0250784113 (39.8749x, 180.59/7,201), vs GRV-070626's 0.2406345809 (4.1557x)
  and 0.0382970411 (26.1117x); with l = 2 (factor 1 - q_2 = 1/3), survivals are 0.0710519116
  (14.0742x) and 0.0083594704 (119.6248x). Sum of primes 3..100 is 1,058 (2..100 is 1,060).
prior_art: >-
  GRV-051683 previously derived the exact GL_2(F_l) local divisibility probabilities over
  p = 2^521 - 1. GRV-070626 (answering TASK-083711) instead used random-integer 1/l and 2/l
  products and treated l = 2 as a no-op.
links:
  - type: "about"
    target: "SPC-nist-sp800-186-p521"
  - type: "about"
    target: "CON-ecc-primitives-p521-vs-decaf448"
  - type: "cites"
    target: "GRV-070626"
    note: "Challenged merged research note computing SEA sieve survival from random-integer 1/l and claiming l = 2 adds nothing."
  - type: "cites"
    target: "GRV-051683"
    note: "Prior record deriving the exact GL_2(F_l) elliptic-curve local divisibility probabilities over p = 2^521 - 1."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "94-100"
    symbol: "CURVE_B (p = 2^521 - 1)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L94-L100"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "167-178"
    symbol: "Schnorr signatures over P-521"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L167-L178"
---

## What the text says

A merged research note estimating small-prime sieve survival over the P-521 field computes prod(1 - 1/l) = 0.2406 (4.16x speedup, 1,733 of 7,201 surviving) for single orders and prod(1 - 2/l) = 0.0383 (26.1x, 276 pairs) for twist pairs over odd primes 3..100, with 6.2x / 57.8x at 1,000. It also claims prime 2 adds no information and sums primes up to 100 as 1,060.

## The issue

This finding is about a probabilistic-model error in a merged research note, not about SHRINCS or deployed P-521. Elliptic-curve group orders over p = 2^521 - 1 are not divisible by small primes l with random-integer probability 1/l: they follow the GL_2(F_l) law q_l = l/(l^2 - 1) when p = 1 mod l and 1/(l - 1) otherwise, and q_2 = 2/3. Even over odd primes 3..100 alone, curve-order survival is 0.2132 (4.69x, 1,535 survivors) single and 0.0251 (39.9x, 181 pairs) for twist pairs, not 0.2406 and 0.0383. Moreover, prime 2 is not a no-op: it eliminates two-thirds of QR-passing curves, multiplying both survival rates by 1/3 (14.07x single, 119.6x pair).

## Does it matter

No consensus rule or deployed P-521 parameter is affected, and early-abort sieving remains beneficial. However, the note's exact survival fractions, survivor counts, and prime-2 claim are wrong for elliptic-curve orders.

## What would fix it

Replace random-integer 1/l and 2/l products with elliptic-curve GL_2(F_l) local probabilities, include the 1/3 survival factor for l = 2 on QR-passing curves, and match the prime sum (1,058 for odd primes 3..100 vs 1,060 including 2).

## Words I introduce

None.

---

## Detailed Analysis

### 1. Challenged statements in `GRV-070626`

`TASK-083711` (`tasks/TASK-083711.md` line 51) asked to measure the fraction of QR-passing curves eliminated at small primes `ell in {2, 3, 5, ..., 97}`. `GRV-070626` (`graveyard/GRV-070626.md`, blob `dee9f26c4e99018ca9fd690c6bae0d9751690f12`) did not run an `ellsea` census and instead modeled survival via random-integer divisibility:

- Lines 4-8, 27-31, 62-66: reports single-order survival `prod_{3..100} (1 - 1/l) = 0.2406` (`4.16x`, `1,733 / 7,201`) and twist-pair survival `prod_{3..100} (1 - 2/l) = 0.0383` (`26.1x`, `276 / 7,201`), plus `L = 1000` speedups `6.2x / 57.8x`.
- Line 36: claims `"l=2: p odd, n odd so 2-1=1 no info; pair product starts at 3. Confirm 2 adds nothing."`
- Lines 4, 7, 66: excludes `l = 2` from the survival products while citing `sum_{l <= 100} l = 1060` (which includes `l = 2`; `sum_{3 <= l <= 100} l = 1058`).

### 2. Exact `GL_2(F_l)` survival over `F_{2^521 - 1}`

For `p = 2^521 - 1` (`src/crypto/p521.cpp:94-100`), the `GL_2(F_l)` local divisibility probability `q_l = P(l | #E(F_p))` (also derived in `GRV-051683`) is:
- `q_2 = 2/3` (odd-order survival `1 - q_2 = 1/3`, shared by quadratic twist since `n + n_twist = 2^522` is even);
- for odd primes `l`: `q_l = l / (l^2 - 1)` when `p == 1 (mod l)` (`l in {3, 5, 11, 17, 31, 41, 53}` among primes `<= 100`, e.g. `q_3 = 3/8`, `q_5 = 5/24`), and `q_l = 1 / (l - 1)` otherwise (e.g. `q_7 = 1/6`). Because `p + 1 = 2^521` has no odd prime factor, `l | n` and `l | n_twist` are disjoint for every odd `l >= 3`, giving twist-pair survival `1 - 2*q_l`.

| Bound `L` | Model | Single survival (speedup, `/ 7,201`) | Twist-pair survival (speedup, `/ 7,201`) |
|---:|---|---|---|
| `13` | `GRV-070626` (`1/l`, `3..13`) | `0.383616` (`2.61x`, `2,762`) | `0.098901` (`10.11x`, `712`) |
| `13` | `GL_2(F_l)` (`3..13` / `2..13`) | `0.343319` (`2.91x`) / `0.114440` (`8.74x`) | `0.066165` (`15.11x`) / `0.022055` (`45.34x`) |
| `31` | `GRV-070626` (`1/l`, `3..31`) | `0.305704` (`3.27x`, `2,201`) | `0.062092` (`16.11x`, `447`) |
| `31` | `GL_2(F_l)` (`3..31` / `2..31`) | `0.271768` (`3.68x`) / `0.090589` (`11.04x`) | `0.040959` (`24.41x`) / `0.013653` (`73.24x`) |
| **`100`** | **`GRV-070626` (`1/l`, `3..100`)** | `0.240635` (`4.16x`, `1,733`) | `0.038297` (`26.11x`, `276`) |
| **`100`** | **`GL_2(F_l)` (`3..100`)** | **`0.213156` (`4.69x`, `1,535`)** | **`0.025078` (`39.87x`, `181`)** |
| **`100`** | **`GL_2(F_l)` (`2..100`, incl. `l=2`)** | **`0.071052` (`14.07x`, `512`)** | **`0.008359` (`119.62x`, `60`)** |
| `1000` | `GRV-070626` (`1/l`, `3..1000`) | `0.161931` (`6.18x`) | `0.017313` (`57.76x`) |
| `1000` | `GL_2(F_l)` (`3..1000` / `2..1000`) | `0.143209` (`6.98x`) / `0.047736` (`20.95x`) | `0.011300` (`88.49x`) / `0.003767` (`265.48x`) |

### 3. Reproducible Verification

```python
import math

p = (1 << 521) - 1
s = bytearray([1]) * 1001
s[0] = s[1] = 0
for i in range(2, 32):
    if s[i]: s[i*i::i] = bytearray(len(s[i*i::i]))
primes = [i for i, v in enumerate(s) if v]
q = lambda l: 2/3 if l == 2 else (l / (l*l - 1) if p % l == 1 else 1 / (l - 1))

odd100 = [l for l in primes if 3 <= l <= 100]
ec_s = math.prod(1 - q(l) for l in odd100)
ec_p = math.prod(1 - 2*q(l) for l in odd100)
print(f"odd 3..100 GL2: single={ec_s:.6f} ({1/ec_s:.4f}x, {7201*ec_s:.1f}) | pair={ec_p:.6f} ({1/ec_p:.4f}x, {7201*ec_p:.1f})")
print(f"incl l=2   GL2: single={ec_s/3:.6f} ({3/ec_s:.4f}x, {7201*ec_s/3:.1f}) | pair={ec_p/3:.6f} ({3/ec_p:.4f}x, {7201*ec_p/3:.1f})")
print(f"sum(3..100)={sum(odd100)}, sum(2..100)={sum(odd100)+2}")
```

Observed output:
- `odd 3..100 GL2: single=0.213156 (4.6914x, 1534.9) | pair=0.025078 (39.8749x, 180.6)`
- `incl l=2   GL2: single=0.071052 (14.0742x, 511.6) | pair=0.008359 (119.6248x, 60.2)`
- `sum(3..100)=1058, sum(2..100)=1060`
