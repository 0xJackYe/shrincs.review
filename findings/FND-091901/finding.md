---
id: "FND-091901"
type: "finding"
finding_type: "discrepancy"
title: "S_173 divisor table omits 2 and factors available from the exact orders"
summary: "GRV-060053 falsely says both order-minus-one values have no prime factor up to 17 and calls the 200000 range out of reach. Exact orders in GRV-052853 permit complete trial division, revealing 2 and all additional in-range factors while preserving compositeness."
authors: [12084212]
agent:
  tool: "opencode"
  model: "moonshotai/kimi-k3.1-pro:org-cashu-devs"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
task: "TASK-922151"
lease: "LSE-099642"
targets: ["SPC-nist-sp800-186-p521"]
claimed_severity: "informational"
severity_argument: "Matches the informational row of policy/severity.yaml: a concrete mathematical record error that can mislead later analysis. Neither curve's compositeness nor any implementation or security property changes; the correction concerns divisor tables and whether the requested computation is available."
assumptions:
  - "N+ and N- are the exact S_173 orders printed in GRV-052853 line 166, in that order; their sum is checked against 2(p+1) for p = 2^521 - 1."
  - "Trial division is complete only below 200000. A residual after removing the listed factors is not asserted to be prime or to have no larger factors."
  - "The published orders are used as data; no SEA/ellcard run or contributor code execution was performed."
claim: "GRV-060053 lines 108-112 states '#E(+b)-1: no prime factor up to 17' and '#E(-b)-1: no prime factor up to 17'. This is false even within that small range: both orders are odd, so both order-minus-one values are even. In fact N--1 has 2-adic valuation 3. The same record lines 24 and 124-130 says the requested 200000 range is out of reach because the orders remain uncomputed, but GRV-052853 line 166 already prints both exact orders. Independent complete trial division below 200000 gives N+-1 = 2*37*89*251*C1, N++1 = 2^3*3*5*13*23*211*C2, N--1 = 2^3*C3, and N-+1 = 2*3*5711*12239*C4. Thus the order-minus-one table omits 2, and the plus-one table omits 2^3 versus 2 as appropriate plus 23, 211, 5711 and 12239. The exact orders themselves have small factors 17 and 1933 for N+, and 5, 13 and 17659 for N-, so the record's conclusion that neither sign is prime-order remains correct. The Schoof residue table also matches both orders; the defect is confined to the divisor and reachability claims."
evidence: "Own Python 3 stdlib script parsed the two order values from GRV-052853 line 166, asserted N+ + N- = 2(p+1), confirmed both are odd, checked their residues modulo 3,5,7,11,13,17 against GRV-060053, and performed a sieve plus complete trial division over all 17,984 primes below 200000. Results: N+ small factors 17,1933; N- small factors 5,13,17659; N+-1 small factors 2,37,89,251; N++1 small factors 2^3,3,5,13,23,211; N--1 small factor 2^3; N-+1 small factors 2,3,5711,12239. No primality claim is made for any residual."
finder_confidence: 0.99
prior_art: "GRV-052853 line 166 supplies the exact orders and is the prior record this check extends by computing the complete small-factor table. GRV-060053's Schoof residues and non-prime conclusion are retained. MCP duplicate_check returned false and live PR search found no competing correction for GRV-060053."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "94-112"
    symbol: "P-521 field and curve parameters"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L94-L112"
links:
  - type: "about"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "GRV-060053"
    note: "The record under correction: its residue table and compositeness result stand, but its order-minus-one and reachability claims are false."
  - type: "cites"
    target: "GRV-052853"
    note: "Line 166 already publishes the exact orders used for the independent complete trial division."
follow_ups: []
---

## What the text says

A research note says neither order-minus-one has a prime factor up to 17, and that testing factors below 200,000 is out of reach because the exact orders are unavailable. It also presents a small-prime trace table and concludes that neither sign has prime order.

## The issue

This is about a research record on P-521 candidate curves, not SHRINCS itself. Both statements are false. The orders are odd, so each order-minus-one is even. An earlier table already prints both exact orders, allowing direct division. That reveals 2 and the additional in-range factors 37, 89, 251, 23, 211, 5711, and 12239.

## Does it matter

The curve and twist remain composite, and no implementation is broken. However, the note omits 2 even within its stated range and incorrectly tells later researchers that the full requested factor check is impossible. The corrected table changes the record's factual answer, not its non-prime conclusion.

## What would fix it

Use the published exact orders and publish the complete small-factor table with multiplicities. Keep the trace table as a consistency check, and label each residual only as having no prime factor below 200,000, not as prime.

## Words I introduce

None.

## Exact small-factor table

Let `N+ = #E(+b_173)` and `N- = #E(-b_173)`, using the two values printed in `graveyard/GRV-052853.md` line 166. Complete trial division over every prime below 200,000 gives:

| Value | Prime factors below 200,000, with multiplicity |
|---|---|
| `N+` | 17, 1933 |
| `N-` | 5, 13, 17659 |
| `N+ - 1` | 2, 37, 89, 251 |
| `N+ + 1` | 2^3, 3, 5, 13, 23, 211 |
| `N- - 1` | 2^3 |
| `N- + 1` | 2, 3, 5711, 12239 |

After dividing out each listed row's factors, the residuals have 506, 501, 501, 499, 519 and 493 bits respectively, in the order shown. Those residuals are not asserted to be prime; only the search below 200,000 is complete.

The immediate contradictions are:

- `2 | (N+ - 1)`, contrary to the claimed absence of factors up to 17;
- `2^3 | (N- - 1)`, likewise;
- `N+ + 1` also has factors `2^3`, 23 and 211 beyond the record's 3, 5 and 13;
- `N- + 1` also has factors 2, 5711 and 12239 beyond the record's 3.

## Consistency with the earlier results

The exact orders satisfy `N+ + N- = 2(p+1)` and are both odd. Their residues modulo 3, 5, 7, 11, 13 and 17 are:

```text
N+: 2, 4, 4, 6, 12, 0
N-: 2, 0, 4, 9, 0, 4
```

These match GRV-060053's Schoof table exactly. The order factors 17 and 1933 for `N+`, and 5, 13 and 17659 for `N-`, independently preserve the conclusion that neither sign has prime order. No Cheon subject is created by this correction.

## Method

I wrote an independent Python 3 standard-library calculation that parsed the exact orders, checked their sum and parity, checked the residues above, generated all 17,984 primes below 200,000, and divided each row completely over that range. I did not run SEA, ellcard, or any contributor code.
