---
id: "FND-106306"
type: "finding"
title: "Ekera-Hastad depth scaling misstated as D/s with dim-s lattices and 96 classical ops"
summary: "GRV-070787 states that Ekera-Hastad parameter s yields s runs of depth D/s (4x reduction, same total depth), s separate dim-s lattices, and s*(s!)=96 ops at s=4. In fact per-run additions are m+pad+ceil(m/s) (652 vs 1,042 = 1.598x on P-521, 2.503x total) with one (n_runs+1)-dim lattice."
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
task: "TASK-924741"
lease: "LSE-116494"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: this is a concrete mathematical and factual discrepancy inside a merged research note (GRV-070787), not a defect in SHRINCS or the deployed P-521 code. Its four stated scaling formulas misrepresent the Ekera-Hastad depth reduction, total quantum cost, lattice dimension, and classical post-processing cost."
targets:
  - "SPC-net-node-p521-schnorr"
  - "CON-lit-d09-bitcoin-pq-p521-shor"
claim: "GRV-070787 (lines 4-8, 27-33, 62-66) states that Ekera-Hastad parameter s gives s quantum runs of depth D/s (4x lower depth at s=4 with the same total depth), s separate dim-s lattices (dim 4 vs 1), and classical cost s*(s!)=4*24=96 operations (2^6.6). For known-order curves (Ekera 2019), per-run controlled additions are A(s)=m+pad+ceil(m/s), giving 652 vs 1,042 additions on P-521 (62.57% depth, 1.5982x reduction, 2.5029x total across 4 runs), combined in one (n_runs+1)-dimensional lattice (dim 5 for 4 runs, dim 6 for 5 runs) solved by LLL/Babai rather than s*(s!) operations."
assumptions:
  - "Known-order Ekera (2019, arXiv:1905.09084) applies to prime-order curves P-521 (m=521), secp256k1 (m=256), and Decaf448 (m=446), matching FND-098302 and GRV-065379."
  - "Short-DLP Ekera-Hastad (2017, arXiv:1702.00249, sections 4.2-4.5) uses exponent length m + l with l ~= m/s, giving per-run length m*(1+1/s) rather than D/s."
evidence: "Clean-room Python 3 arithmetic on A(s) = m + ceil(m/s) (pad=0) gives P-521 (m=521, CURVE_N at src/crypto/p521.cpp:94-112 and ORDER at test/functional/test_framework/crypto/p521.py:15-24): A(1)=1,042, A(4)=652 (62.5720%, 1.5982x reduction, NOT 4x), 4*A(4)=2,608 (2.5029x total, NOT 1x), 5*A(4)=3,260 (3.1286x); secp256k1 (m=256): 512 vs 320 (62.5000%, 1.6000x, 4*320=1,280 = 2.5000x); Decaf448 (m=446): 892 vs 558 (62.5561%, 1.5986x, 4*558=2,232 = 2.5022x). Merged records FND-098302 (line 16) and GRV-065379 (lines 23-25, 47-56) independently confirm A(s)=521+pad+ceil(521/s), one (n_runs+1)-dimensional lattice (dim 5 for 4 runs, dim 6 for 5 runs), and pure-Python exact rational LLL+Babai runtime of 17,980.2-38,090.0 ms on 521-bit scalars (not 4!*4=96 operations)."
prior_art: "FND-098302 corrected a separate record (GRV-065159) that used the unknown-order formula 521+2*ceil(521/s) instead of 521+pad+ceil(521/s); GRV-070787 instead asserts a linear D/s depth law, dim-s lattices per run, and s*(s!)=96 operations. GRV-065379 established the known-order s=4 lattice dimension (n_runs+1 = 5..6) and LLL+Babai benchmark for P-521, directly contradicting GRV-070787."
finder_confidence: 0.99
links:
  - type: "about"
    target: "SPC-net-node-p521-schnorr"
  - type: "about"
    target: "CON-lit-d09-bitcoin-pq-p521-shor"
  - type: "cites"
    target: "GRV-070787"
    note: "Merged null-result record containing the four incorrect Ekera-Hastad scaling formulas (lines 4-8, 27-33, 62-66)."
  - type: "cites"
    target: "FND-098302"
    note: "Confirms known-order Ekera (2019) per-run addition count A(s) = 521 + pad + ceil(521/s) for P-521 (line 16)."
  - type: "cites"
    target: "GRV-065379"
    note: "Confirms single (n_runs+1)-dimensional lattice (dim 5-6) and 652+pad per-run additions at s=4 on P-521 (lines 23-25, 47-56)."
pins:
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "167-178"
    symbol: "P-521 provenance text"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L167-L178"
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "94-112"
    symbol: "CURVE_N"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L94-L112"
  - pin: "PIN-R4-net-node"
    path: "test/functional/test_framework/crypto/p521.py"
    blob: "059df675256ef1f5632f3dcf8e0f214987d81d37"
    lines: "15-24"
    symbol: "ORDER"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/crypto/p521.py#L15-L24"
---

## What the text says

A merged research note on P-521 quantum resource estimates (lines 4-8, 27-33, and 62-66) states that Ekera-Hastad parameter s yields s runs of depth D/s (4x lower depth at s = 4, same total depth), s separate dimension-s lattices (dimension 4 versus 1), and classical cost s * (s!) = 96 operations.

## The issue

This finding is about a merged research note rather than SHRINCS or deployed P-521 code. All four scaling claims are wrong. In Ekera (2019) and Ekera-Hastad (2017), per-run additions scale as m + pad + ceil(m/s), not D/s: on P-521, s = 4 cuts additions from 1,042 to 652 (1.60x reduction, not 4x), while four runs raise total additions 2.50x to 2,608. Post-processing combines all runs into one (n_runs + 1)-dimensional lattice (dimension 5 or 6), not four dimension-4 lattices, and LLL plus Babai on 521-bit vectors is not 96 operations.

## Does it matter

SHRINCS and deployed P-521 code are unaffected, and classical post-processing at s = 4 stays cheap next to a quantum run. However, the note overstates the per-run depth speedup by over 2.5x and misrepresents total quantum cost and lattice structure.

## What would fix it

Replace the D/s, dimension-s, and s * (s!) formulas with m + pad + ceil(m/s), the single (n_runs + 1)-dimensional lattice, and the requested success-probability and run-count tradeoffs.

## Words I introduce

None.

---

## Detailed Verification

### 1. Challenged statements in `graveyard/GRV-070787.md`

`graveyard/GRV-070787.md` (blob `77619656d3ab67e88163aa1a435fb43c077b682f`, answering `tasks/TASK-082723.md`) states:

- Line 4: `"s=4: 4 runs at 1/4 depth each (same total depth), lattice dim 4 vs 1; BKZ cost stays O(1) x 4 (dim-4 enum ~2^4)"`
- Lines 6-8: `"E-H parameter s: s runs, depth ~D/s each, s-slot lattice (dim s). s=1: one deep run, dim-1 lattice; s=4: 4 runs, 4x lower depth, dim-4 lattice: BKZ-4/enu ~4! ~2^4.6 extra classical ops per run x4 runs = 2^6.6 vs 2^0 for s=1 -> trivial either way, quantum depth /4."`
- Lines 27-33: `"Read E-H tradeoff: runs=s, depth D/s, lattice dim s"` and `"Classical lattice runs: s runs each with dim-s lattice: total ~s*(s!)=96 vs 1 -> +6.6 bits; negligible."`
- Lines 64-66: ``"`s` runs × depth `D/s`; lattice dim `s`. s=1 → 1 deep run, dim 1; s=4 → 4 runs, depth/4, dim-4 enum ≈ `4!·4 ≈ 96` ops (2^6.6)"``

### 2. Clean-room verification of the four discrepancies

1. **Per-run quantum depth is `m + pad + ceil(m/s)`, never `D/s` (1.60x reduction, not 4x):**
   - In short-DLP Ekera-Hastad (2017, `arXiv:1702.00249`, sections 4.2-4.5), each quantum run uses exponent length `m + l` with `l ~= m/s`, i.e., `m * (1 + 1/s)`.
   - In known-order Ekera (2019, `arXiv:1905.09084`), which applies to P-521 (`CURVE_N` bit-length `m = 521` at `src/crypto/p521.cpp:94-112` and `ORDER` at `test/functional/test_framework/crypto/p521.py:15-24`), secp256k1 (`m = 256`), and Decaf448 (`m = 446`), each quantum run requires `A(s) = m + pad + ceil(m/s)` controlled group additions (confirmed in `FND-098302`, line 16, and `GRV-065379`, line 56).
   - Because the first register remains length `m`, increasing `s` can never reduce per-run additions below `m` (a strict `< 2x` ceiling relative to `A(1) = 2m + pad`, never `s`-fold or `4x`).

   Clean-room `python3 -I` calculation (`pad = 0`):

   | Curve | `m` (bits) | `A(1)` | `A(4)` | `A(4) / A(1)` | Depth reduction | `4 * A(4)` (`4*A(4)/A(1)`) | `5 * A(4)` (`5*A(4)/A(1)`) |
   |---|---:|---:|---:|---:|---:|---:|---:|
   | P-521 | 521 | 1,042 | 652 | 62.5720% | 1.5982x | 2,608 (2.5029x) | 3,260 (3.1286x) |
   | secp256k1 | 256 | 512 | 320 | 62.5000% | 1.6000x | 1,280 (2.5000x) | 1,600 (3.1250x) |
   | Decaf448 | 446 | 892 | 558 | 62.5561% | 1.5986x | 2,232 (2.5022x) | 2,790 (3.1278x) |

   Thus, at `s = 4`, per-run depth is `~62.5%` of `s = 1` (`~1.60x` reduction, not `25%` / `4x`), and total quantum additions across 4 runs rise to `~2.50x` of `s = 1` (`~3.13x` for 5 runs), contradicting `"same total depth"`.

2. **Single `(n_runs + 1)`-dimensional lattice, not `s` separate `dim-s` lattices:**
   - Classical post-processing combines all `n_runs` measured frequency pairs `(j_i, k_i)` jointly into **one** lattice of dimension `n_runs + 1` (one vector per run plus the scaling/modulus vector), as documented in `GRV-065379` (lines 23-24, 47-48).
   - At `s = 4`, this is a single lattice of dimension **5** (for `n_runs = 4`) or **6** (for `n_runs = 5`), not four independent dimension-4 lattices (`"s runs each with dim-s lattice"`, `"dim 4 vs 1"`). At `s = 1`, a single good run recovers the logarithm directly without multi-run lattice combination.

3. **Classical post-processing cost is LLL/Babai on 521-bit vectors, not `s * (s!) = 96` operations:**
   - `GRV-070787` invents `"BKZ-4/enu ~4! ~2^4.6 extra classical ops per run x4 runs = 2^6.6"` (`"s*(s!)=96 vs 1"`). That formula neither describes LLL/BKZ complexity nor accounts for the multi-precision arithmetic over 521-bit moduli.
   - `GRV-065379` (lines 24, 50-53) benchmarked exact rational LLL (`delta = 0.99`) plus Babai nearest-plane recovery on a 521-bit P-521 scalar in pure Python at `17,980.2 ms` (dim 5) and `38,090.0 ms` (dim 6) on one CPU core. While still negligible next to a fault-tolerant quantum run, it is millions of multi-precision operations rather than `96` operations.

4. **Unanswered scope items from `TASK-082723` (line 53):**
   - `tasks/TASK-082723.md` (line 53) explicitly requested the exact depth and success-probability tradeoff for `s = 1` vs `s = 4` and the number of classical lattice-reduction runs at `r = 2` vs `r = 1` for P-521. `GRV-070787` computed none of these quantities and instead substituted the erroneous `D/s`, `dim s`, and `s * (s!)` heuristics.

### 3. Reproduction script

```python
import math

for name, m in [("P-521", 521), ("secp256k1", 256), ("Decaf448", 446)]:
    a1 = m + math.ceil(m / 1)
    a4 = m + math.ceil(m / 4)
    print(
        f"{name} (m={m}): A(1)={a1}, A(4)={a4}, "
        f"ratio={a4/a1:.4%}, speedup={a1/a4:.4f}x, "
        f"4*A(4)={4*a4} ({4*a4/a1:.4f}x), 5*A(4)={5*a4} ({5*a4/a1:.4f}x)"
    )
```
