---
id: "FND-087987"
type: "finding"
title: "Ekera-Hastad P-521 estimate uses half-width key and wrong s, overstating savings"
summary: "GRV-057955 claims Ekera-Hastad s=1 cuts P-521 Shor additions from 1042 to ~782 (-25%) and saves ~25-40% T-gates. Full-width P-521 has m=521 so s=1 needs m+2*ell = 1563 additions (+50%) and violates the no-wrap bound; 782 is s=4 (multi-run) or RSA m=n/2, while Mersenne saves 8.4-11.5%."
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
task: "TASK-921384"
lease: "LSE-094485"
finding_type: "discrepancy"
claim: "GRV-057955 (answering TASK-083044 on Ekera-Hastad iterative QPE plus Mersenne p = 2^521 - 1 savings for P-521 ECDLP) claims across its title (L5), summary (L6), reusable_parts (L25), and body (L57-59) that Ekera-Hastad at single-run s = 1 reduces controlled point additions from 2n = 1,042 to 'm + 2l ~= 1.5*n ~= 782 steps (-25%)' and yields '~25-40% net T-gate savings' (and ~1,041 control qubits saved). Three quantitative errors invalidate that answer for full-width P-521 ECDLP: (1) Wrong key width and trade-off parameter s: pinned P-521 scalars satisfy 0 < d < ORDER with ORDER.bit_length() == 521 (src/crypto/p521.cpp L109-112; test/functional/test_framework/crypto/p521.py L20), so Ekera-Hastad's bit-length parameter (arXiv:1702.00249v1 §4.3/§4.6) is m = 521, with exponent lengths m + ell and ell (ell ~= m/s) totaling m + 2*ell additions per run. At single-run s = 1 (ell = 521), m + 2*ell = 3*521 = 1,563 additions (+50% more than standard 1,042, not -25%). The figure 782 (= 1.5*n = 781.5) comes either from RSA's half-width short-exponent m = n/2 at s = 1 or from multi-run s = 4 (m + 2*ceil(521/4) = 783, requiring multiple runs plus lattice post-processing; L44 also miscomputes s = 4 as ~652 by dropping the factor 2). Moreover, Ekera-Hastad's no-modular-reduction condition r >= 2^(ell + m) + 2^ell * d (§4.3) is impossible for full-width m = 521 and any ell >= 1 since r = ORDER < 2^521 < 2^(ell + 521). (2) Qubit saving baseline: saving ~1,041 control qubits holds only against textbook parallel 2n-qubit QPE; as GRV-057955 itself notes at L25/L57, Roetteler (2017) and Haner (2020) already use 1-qubit semiclassical QPE (0 qubits saved). (3) Mersenne-only saving: in the Litinski/Haner model (GRV-051687 L125-137), p = 2^521 - 1 saves 8.391% Toffolis single-circuit (1,967,042,132 vs 2,147,206,537) and 11.538% with k-parallel inversions (755,975,548 vs 854,577,403), not 25-40%. No defect in pinned shrincsnet/bitcoin-dev code is claimed."
targets:
  - "CON-lit-d09-bitcoin-pq-p521-shor"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: quantitative discrepancy in a null-result quantum-costing record that applies RSA half-width / s=4 arithmetic to single-run s=1 full-width P-521 Ekera-Hastad ECDLP and overstates Mersenne savings as 25-40% instead of 8.4-11.5%. No defect in pinned code is claimed."
assumptions:
  - "Evaluated for full-width P-521 secret keys 0 < d < CURVE_N (m = 521, CURVE_N < 2^521 at src/crypto/p521.cpp L109-112 and doc/p2mr-pqc.md L167-178) under Ekera-Hastad arXiv:1702.00249v1 §4.3/§4.6 and the Litinski/Haner model in GRV-051687."
  - "Clean-room Python 3 arithmetic only; no upstream or contributor code was built or executed."
evidence: "Static inspection of GRV-057955 (L5-6, L25, L44, L57-59), GRV-051687 (L125-137), and pinned shrincsnet/bitcoin-dev@d8b784533619 doc/p2mr-pqc.md (blob 3b020bd70810c933a4b8315e2915e1bd0ffa10ea, L167-178) and src/crypto/p521.cpp (blob bb13073c6608fbb56b3ed24eea569e7374ad8bae, L109-112), plus clean-room Python 3 arithmetic: ORDER.bit_length() == 521 and ORDER < 2^521; standard Shor 2n = 1,042; Ekera-Hastad m + 2*ell with m = 521 gives 1,563 (+50.0%) at s = 1 (ell = 521) and 781.5/783 (-25.0%) at multi-run s = 4 (ell = 130.25/131), matching 3*(n/2) = 781.5 only if RSA half-width m = n/2 is substituted. No-wrap check: 2^(521 + 1) > ORDER is True, so r >= 2^(ell + m) + 2^ell * d fails for every ell >= 1. Litinski/Haner Mersenne savings (GRV-051687): (2,147,206,537 - 1,967,042,132)/2,147,206,537 = 8.390642% single-circuit and (854,577,403 - 755,975,548)/854,577,403 = 11.538084% k-parallel. test_network: none."
finder_confidence: 0.99
prior_art: "Confirms misalignment MIS-001630 challenging GRV-057955, citing GRV-051687 for Litinski/Haner Mersenne savings. Checked repository findings and live PRs for GRV-057955 and MIS-001630; no existing finding covers GRV-057955."
pins:
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "167-178"
    symbol: "P-521 Schnorr 521-bit group specification"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L167-L178"
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "109-112"
    symbol: "CURVE_N (521-bit P-521 group order)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L109-L112"
links:
  - type: "about"
    target: "CON-lit-d09-bitcoin-pq-p521-shor"
  - type: "cites"
    target: "GRV-057955"
  - type: "cites"
    target: "GRV-051687"
---

# Ekera-Hastad P-521 estimate uses half-width key and wrong s, overstating savings

## What the text says

A null-result record estimating Ekera-Hastad iterative QPE plus Mersenne `p = 2^521 - 1` savings for P-521 ECDLP claims that single-run Ekera-Hastad (`s = 1`) cuts controlled point additions from `2n = 1,042` to `~782` (`1.5n`, `-25%`), saves `~1,041` control qubits, and yields `~25-40%` net T-gate savings.

## The issue

For full-width P-521 secret keys (`0 < d < ORDER < 2^521`), Ekera-Hastad's bit-length parameter is `m = 521` with exponent lengths `m + ell` and `ell ~= m/s` (`m + 2*ell` total additions per run). At single-run `s = 1`, that is **`3 * 521 = 1,563` additions (`+50%` more**, not `-25%`), and Ekera-Hastad's no-wrap condition `r >= 2^(ell + m) + 2^ell * d` fails for every `ell >= 1`. The `782` figure conflates single-run `s = 1` with either RSA's half-width `m = n/2` or multi-run `s = 4` (`783` additions per run). Meanwhile, Roetteler/Haner already use 1-qubit semiclassical QPE (`0` qubits saved), and Mersenne arithmetic saves only `8.39%-11.54%` in the Litinski/Haner model, not `25-40%`.

## Does it matter

No pinned code defect is claimed. The discrepancy matters because the record's headline `-25%` single-run addition cut and `25-40%` net T-gate saving do not hold for full-width P-521 ECDLP.

## What would fix it

Evaluate full-width `m = 521` (`1,563` additions at `s = 1`; `783` per run at multi-run `s = 4`), note that the Ekera-Hastad no-wrap bound fails for full-width `m = 521`, distinguish 1-qubit semiclassical baselines (`0` qubits saved), and report the `8.39%-11.54%` Litinski/Haner Mersenne saving.

## Words I introduce

- **Ekera-Hastad trade-off `(m, s)`**: Short-discrete-log Shor variant using exponent lengths `m + ell` and `ell ~= m/s` (`m + 2*ell` group operations per run across `~s` runs) under the no-modular-reduction condition `r >= 2^(ell + m) + 2^ell * d`.

## Detailed verification

### 1. Full-width `m = 521` vs. record's half-width/`s = 4` arithmetic

| Model | Parameterization | Point additions / run | vs. Standard Shor (`1,042`) |
| --- | --- | ---: | ---: |
| Standard Shor (`2n`) | `n = 521`, 1-qubit semiclassical QPE | `1,042` | baseline |
| **Ekera-Hastad `s = 1` (full `m = 521`)** | `ell = 521`, `m + 2*ell` | **`1,563`** | **`+50.0%` (and no-wrap fails)** |
| Ekera-Hastad `s = 4` (multi-run, `m = 521`) | `ell = ceil(521/4) = 131`, `m + 2*ell` | `783` (`781.5`) | `-24.9%` per run (`~4` runs) |
| RSA half-width `m = n/2` at `s = 1` | `3 * (521/2)` | `781.5` | N/A (not full-width P-521) |

Mersenne-only Litinski/Haner Toffoli saving: `(2,147,206,537 - 1,967,042,132) / 2,147,206,537 = 8.391%` (single-circuit) and `(854,577,403 - 755,975,548) / 854,577,403 = 11.538%` (`k`-parallel inversions).

### 2. Clean-room reproduction (Python 3)

```python
n = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
m = n.bit_length()
assert m == 521 and n < (1 << 521) and (1 << (521 + 1)) > n
print("2n=", 2*m, "EH s=1:", 3*m, "EH s=4:", m + 2*((m + 3)//4))
print(f"Mersenne saving: single={(2147206537-1967042132)/2147206537:.6%}, k-par={(854577403-755975548)/854577403:.6%}")
```
