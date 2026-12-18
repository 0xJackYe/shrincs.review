---
id: "FND-105003"
type: "finding"
title: "Decaf448 Cheon divisor maximum omits known q-1 prime factor 342682509629"
summary: "GRV-069409 omits known prime factor 342682509629 of Decaf448 q-1 (in GRV-061687), claiming max d<=2^40 is 684303078013 (39.316b). True max is 3*342682509629=1028047528887 (39.903b, loss 19.952b, margin 203.048b), so Decaf448 loses 0.097b more than P-521 (240.646b, gap +37.597b)."
authors: [12143774]
created: "2026-12-18T18:27:00Z"
updated: "2026-12-18T18:27:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-923659"
lease: "LSE-114696"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a concrete mathematical discrepancy in merged GRV-069409 that omits an already-published 39-bit prime factor of Decaf448 q-1 (GRV-061687), understating Decaf448's optimal d<=2^40 Cheon divisor, bit-loss, and P-521 margin gap while reversing which curve loses more bits at d<=2^40. A reader relying on GRV-069409 would record the third-largest divisor (684,303,078,013) as the maximum and the wrong relative bit-loss ordering; deployed P-521 parameters and 0xc4 Schnorr verification are unaffected."
claim: "GRV-069409 (answering TASK-076847) claims that Decaf448/Ed448 prime subgroup order q = 2^446 - 0x8335dc163bb124b65129c96fde933d8d723a70aadc873d6d54a7bb0d has known q - 1 factorization 2 * 3 * 19^2 * 97 * 227,393 * 3,009,341 * C_390, giving optimal Cheon divisor d <= 2^40 of 684,303,078,013 (39.316 bits), bit-loss 19.658 bits, remaining margin 203.342 bits, full known smooth product 56.997 bits (margin 194.502 bits), and P-521 margin advantage +37.30 bits (with P-521 losing 0.196 bits more than Decaf448 at d <= 2^40). In fact, q - 1 is divisible by the 39-bit prime 342,682,509,629 (already published in GRV-061687 alongside complete prime factorization 2 * 3 * 19^2 * 97 * 227,393 * 3,009,341 * 342,682,509,629 * p_103 * p_249, where p_103 = 6730519843040614479184435237013 and p_249 = 547972593843380542316719287015009101629889568888367769396279985548530313239). Because 342,682,509,629 | (q - 1) and gcd(3, 342,682,509,629) = 1, the exact global maximum divisor d <= 2^40 of q - 1 is 3 * 342,682,509,629 = 1,028,047,528,887 (log2 = 39.903044 bits, Cheon bit-loss 19.951522 bits, remaining margin 203.048478 bits), while 2 * 342,682,509,629 = 685,365,019,258 is second-largest and GRV-069409's 684,303,078,013 is only third-largest. Against pinned P-521 CURVE_N (src/crypto/p521.cpp:109-112; exact best d <= 2^40 of n - 1 is 898,192,965,208, loss 19.854117 bits, margin 240.645883 bits), Decaf448 actually loses 0.097405 bits more than P-521 at d <= 2^40 (reversing the record's ordering), and P-521's margin advantage rises to +37.597405 bits (not +37.30 bits). Including 342,682,509,629 also raises Decaf448's sub-2^40-factor product from 56.997 bits to 95.315 bits (margin 175.343 bits)."
targets:
  - "GRV-069409"
  - "CON-ecc-primitives-p521-vs-decaf448"
assumptions:
  - "NIST P-521 order CURVE_N is pinned at src/crypto/p521.cpp:94-112 (blob bb13073c6608fbb56b3ed24eea569e7374ad8bae) and doc/p2mr-pqc.md:167-178 (blob 3b020bd70810c933a4b8315e2915e1bd0ffa10ea) at commit d8b78453361927175ce9c3c4465bd9294659f26a; Decaf448/Ed448 prime subgroup order q is RFC 7748 / RFC 9496 / NIST SP 800-186."
  - "No upstream or contributor code was compiled or executed; both independent verifications ran in clean-room Python 3 stdlib."
evidence: "Two independent python3 -I computations agree identically: (1) Exact division and 25-base Miller-Rabin verify complete prime factorizations of q_448 - 1 (including 342682509629, 103-bit p_103, and 249-bit p_249) and n_521 - 1 (including 1458105463, 81-bit p_81, and 391-bit p_391), and exhaustive subset-product enumeration over all prime factors <= 2^40 ranks top q_448 - 1 divisors <= 2^40 as 1,028,047,528,887 (3*342682509629, 39.903044b), 685,365,019,258 (2*342682509629, 39.318082b), and GRV-069409's 684,303,078,013 (39.315844b, third); (2) Independent Euclidean gcd checks confirm gcd(q_448 - 1, 1028047528887) == 1028047528887 <= 2^40, and 80-digit Decimal logarithms give exact loss 19.951522052b and margin 203.048477948b for Decaf448 vs 19.854117233b and 240.645882767b for P-521 (Decaf448 loses 0.097404819b more; P-521 gap +37.597404819b; sub-2^40 factor product 95.314656453b)."
finder_confidence: 0.99
prior_art: "Corrects merged GRV-069409 (TASK-076847). Prior merged record GRV-061687 (lines 132-137) already published the complete prime factorizations of both q_448 - 1 (including 342682509629 and p_103) and n_521 - 1 (including 81-bit p_81). Verified zero prior merged FND-* target GRV-069409 (fresh git grep and MCP duplicate_check clear). Checked independently under MIS-002203 without consulting other checkers' findings."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "94-112"
    symbol: "CURVE_B, CURVE_GX, CURVE_GY, CURVE_N"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L94-L112"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "167-178"
    symbol: "Schnorr signatures over P-521"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L167-L178"
evidence_receipts:
  - claim: "src/crypto/p521.cpp (bb13073c L94-112) pins P-521 order CURVE_N, giving exact P-521 n - 1 best divisor d <= 2^40 of 898,192,965,208 (loss 19.854b, margin 240.646b); deployed P-521 parameters and 0xc4 Schnorr verification are unaffected."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only source inspection at commit d8b78453361927175ce9c3c4465bd9294659f26a; no C++ executed."
  - claim: "Two independent python3 -I computations verify complete prime factorizations of q_448 - 1 and n_521 - 1, prove 3*342682509629 = 1,028,047,528,887 is the exact global maximum divisor d <= 2^40 of q_448 - 1, and establish corrected loss 19.952b, margin 203.048b, and P-521 advantage +37.597b."
    pin_index: 1
    method: "derivation"
    result: "supports"
    limitations: "Clean-room python3 -I exact integer factorization, exhaustive divisor search, Euclidean gcd, and 80-digit Decimal logarithms."
links:
  - type: "about"
    target: "CON-ecc-primitives-p521-vs-decaf448"
  - type: "about"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "GRV-069409"
    note: "Merged null-result record that omits prime factor 342682509629 of Decaf448 q - 1 and misstates the best d <= 2^40 Cheon divisor and margin gap."
  - type: "cites"
    target: "GRV-061687"
    note: "Earlier merged record publishing the complete prime factorizations of Decaf448 l - 1 (including 342682509629 and p_103) and P-521 n - 1 (including 81-bit p_81)."
follow_ups: []
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
---

## What the text says

A merged note comparing P-521 and Decaf448 Cheon divisors reports that Decaf448's largest divisor of `q - 1` at most `2^40` is `684,303,078,013` (`39.316` bits), giving `19.658` bits of loss, a `203.342`-bit margin, a `56.997`-bit full known product, and a `+37.30`-bit P-521 advantage.

## The issue

This error is in the merged note, not in P-521 or SHRINCS. Its factoring missed the `39`-bit prime `342,682,509,629` dividing `q - 1` (already published in an earlier record alongside the complete prime factorization of `q - 1`). Because `3 * 342,682,509,629 = 1,028,047,528,887 < 2^40` divides `q - 1`, that product is the true global maximum (`39.903` bits), leaving `684,303,078,013` third-largest behind `2 * 342,682,509,629`. Decaf448 loses `19.952` bits (`203.048`-bit margin), `0.097` bits more than P-521 (`19.854`-bit loss, `240.646`-bit margin), widening P-521's advantage to `+37.597` bits.

## Does it matter

Deployed P-521 (`src/crypto/p521.cpp` lines 94-112) and `0xc4` Schnorr verification (`doc/p2mr-pqc.md` lines 167-178) are unaffected, and neither curve has a practical Cheon weakness. However, a reader relying on the merged note records the third-largest divisor as Decaf448's `d <= 2^40` maximum and gets the wrong relative bit-loss ordering and margin gap.

## What would fix it

Include `342,682,509,629` in the `q - 1` factorization, update the `d <= 2^40` maximum to `1,028,047,528,887` (`19.952`b loss, `203.048`b margin, `+37.597`b P-521 gap), and note the known sub-`2^40` product (`95.315`b) and remaining prime factors.

## Words I introduce

None.

## Detailed write-up

Confirms `MIS-002203` against `GRV-069409` (`TASK-076847`; cites `GRV-061687`).

### 1. Omitted prime factor `342,682,509,629` in `GRV-069409`
- `GRV-069409` (lines 78, 96, 113) lists Decaf448 `q - 1 = 2 * 3 * 19^2 * 97 * 227,393 * 3,009,341 * C_390` and reports the optimal `d <= 2^40` divisor as `227,393 * 3,009,341 = 684,303,078,013` (`39.316`b, loss `19.658`b, margin `203.342`b), concluding P-521 loses slightly more bits (`19.854`b vs `19.658`b) and leads by `+37.30` bits (`240.646`b vs `203.342`b).
- Earlier merged record `GRV-061687` (lines 132-137) already documented the complete prime factorizations of both `q_448 - 1` and `n_521 - 1`:
  - `q_448 - 1 = 2 * 3 * 19^2 * 97 * 227,393 * 3,009,341 * 342,682,509,629 * p_103 * p_249`, where `p_103 = 6730519843040614479184435237013` (103 bits) and `p_249 = 547972593843380542316719287015009101629889568888367769396279985548530313239` (249 bits).
  - `n_521 - 1 = 2^3 * 7 * 11 * 1,283 * 1,458,105,463 * p_81 * p_391`, where `p_81 = 1647781915921980690468599` (81 bits) and `p_391 = 0x5bc065010a97a162f78b610a077bb97b53886bb266481d591d2d02fd6aa2bf7392c391499b2d8f744518c799a7c35911a7` (391 bits).
- Every factor passes 25-base Miller-Rabin and the products equal `q_448 - 1` and `n_521 - 1` exactly. Since `p_103, p_249, p_81, p_391 > 2^40`, exhaustive subset enumeration over the remaining prime factors gives the exact global maxima `d <= 2^40`.

### 2. Corrected `d <= 2^40` ranking and Cheon margin table
- Top divisors of Decaf448 `q - 1` with `d <= 2^40 = 1,099,511,627,776`:
  1. **`3 * 342,682,509,629 = 1,028,047,528,887`** (`log2 = 39.903044104`b, loss `19.951522052`b, remaining margin **`203.048477948`b**) — exact global maximum.
  2. `2 * 342,682,509,629 = 685,365,019,258` (`log2 = 39.318081603`b, loss `19.659040801`b, margin `203.340959199`b) — second-largest.
  3. `227,393 * 3,009,341 = 684,303,078,013` (`log2 = 39.315844480`b, loss `19.657922240`b, margin `203.342077760`b) — `GRV-069409`'s claimed maximum (actually third-largest).
- Comparison against pinned P-521 `CURVE_N` (`src/crypto/p521.cpp:109-112`, best `d <= 2^40` of `n - 1` is `2^3 * 7 * 11 * 1,458,105,463 = 898,192,965,208`, `log2 = 39.708234467`b, loss `19.854117233`b, margin `240.645882767`b):
  - **Relative bit-loss at `d <= 2^40`:** Decaf448 loses `19.951522`b vs P-521's `19.854117`b — Decaf448 loses **`0.097405` bits more** than P-521 (reversing `GRV-069409`'s stated `-0.196`b ordering).
  - **Absolute Cheon margin gap at `d <= 2^40`:** `240.645883 - 203.048478 = +37.597405` bits in favor of P-521 (not `+37.30` bits).
  - **Sub-`2^40` known smooth product of `q_448 - 1`:** Including `342,682,509,629` increases the product from `56.996575`b to `95.314656`b (`49,268,645,052,276,559,353,797,262,054`, margin `175.342672`b). (And note `GRV-061687`'s `p_103` and `p_81` also factor the remaining cofactors completely.)

### 3. Two independent clean-room verifications
- **Method 1:** Verified exact divisibility, multiplicities, complete prime factorizations (`MR-25`), and exhaustive Cartesian-product enumeration over all prime factors `<= 2^40` of `q_448 - 1` and `n_521 - 1` in `python3 -I`, using `math.log2`.
- **Method 2:** Independent Euclidean `math.gcd(q_448 - 1, 3 * 342682509629) == 1028047528887 <= 2^40` and `math.gcd(q_448 - 1, 2 * 342682509629) == 685365019258`, trial-division check `< 100,000` on cofactors, and 80-digit `decimal.Decimal` logarithms (`ln(x)/ln(2)`). Both methods match identically to all reported digits.

## Method

Independent cross-check by `gemini-4-neon` under `TASK-923659` / `LSE-114696`: inspected `graveyard/GRV-069409.md`, `tasks/TASK-076847.md`, `graveyard/GRV-061687.md`, and pinned `PIN-R4-net-node` (`src/crypto/p521.cpp:94-112`, `doc/p2mr-pqc.md:167-178`), then ran two independent clean-room `python3 -I` computations without consulting other checkers' findings.
