---
id: "FND-106330"
type: "finding"
title: "P-521 n-1 is already fully factored via q2 and P391, refuting the 210.47-bit Pocklington deficit"
summary: "GRV-070735 claims the best repository factorization of P-521 n-1 stops at 790,328*1,458,105,463 leaving an unfactored 142-digit composite R and a 210.47-bit Pocklington deficit. Two Python checks confirm R = q2*P391 (already in GRV-053083), giving 0-bit n-1 deficit and Pocklington witness a=2."
authors: [12143774]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
task: "TASK-924749"
lease: "LSE-116566"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational per policy/severity.yaml: concrete factual and quantitative discrepancy in merged null-result record GRV-070735 (answering TASK-077965). While its baseline threshold from 790,328 alone (240.91 bits) and 790,328*q1 product reproduce, its headline claims that R is an unfactored 142-digit composite requiring 210.47 more factored bits for classical Pocklington (123.63 for BLS n^(1/3), 80.22 for BLS n^(1/4)) omit the complete prime factorization R = q2 * P_391 already published in GRV-053083 and FND-082279. A reader relying on the record would wrongly conclude that factoring a 142-digit composite is still needed to obtain a Pocklington factorization of n - 1. Deployed P-521 parameters and Bitcoin consensus are unaffected."
claim: "GRV-070735 (L4-5, L45-47, L63, L74-75, L86-88, L95-105) claims that the best factorization of NIST P-521's order predecessor n - 1 in this repository is 790,328 * 1,458,105,463 = 1,152,381,574,361,864 (2^50.0335), that the remaining 471-bit / 142-digit cofactor R is an unfactored composite ('R that nobody has factored'), and that classical Pocklington still faces a 210.4665-bit deficit (123.6331 bits for BLS n^(1/3), 80.2165 bits for BLS n^(1/4)) requiring a 142-digit factorization. Two independent stdlib python3 -I verifications against pinned PIN-R4-net-node src/crypto/p521.cpp (L109-112, blob bb13073c6608fbb56b3ed24eea569e7374ad8bae) confirm that R is already completely factored into two primes — already published in GRV-053083 and verified in FND-082279 — namely q2 = 1,647,781,915,921,980,690,468,599 (81 bits, 25 digits, log2 = 80.446800) and P_391 = 0x5bc065010a97a162f78b610a077bb97b53886bb266481d591d2d02fd6aa2bf7392c391499b2d8f744518c799a7c35911a7 (391 bits, 118 digits, log2 = 390.519660), with n - 1 = 2^3 * 7 * 11 * 1283 * q1 * q2 * P_391 exactly. Both q2 and P_391 pass 64-base Miller-Rabin (Method 1) and Baillie-PSW strong Lucas tests (Method 2), and Method 1 recovers q2 directly from R via Montgomery ECM stage 1 (sigma = 2595676433593783819, B1 = 50,000). Consequently, against the known repository factorization, the factoring deficit on n - 1 is 0 bits for all three criteria: P_391^2 > n (surplus +130.019660 bits over sqrt(n)), a = 2 is a verified classical Pocklington witness for n using F = P_391 (a = 3 is a full Lucas/Pratt primitive-root witness across all 7 prime factors), and even without P_391, (790,328 * q1 * q2)^4 > n (+0.230340 bits above n^(1/4)). Certifying P_391 itself still requires a sub-certificate (ECPP or recursive Pratt), and GRV-070735's abstract 240.9079-bit threshold measured from 790,328 alone stands; deployed P-521 parameters and Bitcoin consensus are unaffected."
targets:
  - "GRV-070735"
  - "SPC-nist-sp800-186-p521"
assumptions:
  - "PIN-R4-net-node src/crypto/p521.cpp (L109-112, blob bb13073c6608fbb56b3ed24eea569e7374ad8bae) pins NIST P-521 group order CURVE_N."
  - "No upstream or contributor code was built or executed; both independent verifications ran in stdlib python3 -I."
  - "Primality of q2 (81-bit) and P_391 (391-bit) is checked by 64-base Miller-Rabin and Baillie-PSW (strong base-2 MR + Selfridge Parameter A strong Lucas test); certifying P_391 itself in a formal proof still requires a primality certificate for that 391-bit prime."
evidence: "Two independent stdlib python3 -I verifications (verify_mis_002273.py) on pinned CURVE_N (blob bb13073c): Method 1 recovers q1 = 1,458,105,463 via Pollard's rho (trial-division proved prime) and q2 = 1,647,781,915,921,980,690,468,599 directly from R via Montgomery ECM stage 1 (sigma = 2595676433593783819, B1 = 50,000), verifies n - 1 == 2^3*7*11*1283*q1*q2*P_391, passes 64-base Miller-Rabin on n, q2, P_391, and verifies Pocklington witness a = 2 (F = P_391) and full primitive-root witness a = 3; Method 2 independently verifies with 80-digit Decimal, exact integer inequalities (P_391^2 > n, (790328*q1*q2)^4 > n), and Baillie-PSW strong Lucas tests."
finder_confidence: 0.99
prior_art: "Corrects merged null-result GRV-070735 (answering TASK-077965) by applying the complete n - 1 factorization already recorded in GRV-053083 and verified in FND-082279; checked upstream/main and duplicate_check: zero prior findings target GRV-070735."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "109-112"
    symbol: "CURVE_N (NIST P-521 group order n)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L109-L112"
evidence_receipts:
  - claim: "From src/crypto/p521.cpp:109-112, Pollard's rho and Montgomery ECM stage 1 independently recover q1 and q2 from CURVE_N - 1, confirming n - 1 = 2^3*7*11*1283*q1*q2*P_391 with P_391^2 > n and Pocklington witness a = 2."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Clean-room stdlib Python verification; q2 and P_391 verified by 64-base Miller-Rabin; no C++ executed."
  - claim: "80-digit Decimal arithmetic, exact integer power comparisons, and Baillie-PSW strong Lucas tests independently confirm log2(P_391) = 390.519660 (+130.019660 bits over sqrt(n)) and (790328*q1*q2)^4 > n."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Establishes 0-bit factoring deficit on n - 1; a standalone recursive Pratt proof still requires certifying the 391-bit prime P_391."
links:
  - type: "about"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "GRV-070735"
  - type: "cites"
    target: "GRV-053083"
  - type: "cites"
    target: "FND-082279"
follow_ups: []
---

## What the text says

An archived primality-certificate note on NIST P-521 claims the best repository factorization of the group order minus one stops at 790,328 times 1,458,105,463 (50.03 bits), leaving an unfactored 471-bit, 142-digit composite remainder and a 210.47-bit Pocklington deficit (123.63 bits cube-root, 80.22 bits quartic).

## The issue

This discrepancy is in that archived note, not in SHRINCS, NIST P-521, or Bitcoin consensus. Earlier repository records already completely factored that 471-bit remainder into an 81-bit prime (1,647,781,915,921,980,690,468,599) and a 391-bit prime. Because the 391-bit prime alone exceeds the square root of the group order by 130.02 bits, the remaining factoring deficit on the order minus one is zero bits, and base 2 already passes the classical Pocklington witness test.

## Does it matter

Deployed P-521 parameters and Bitcoin consensus are unaffected, and a purely recursive Pratt proof would still need to certify the 391-bit prime itself. However, a reader relying on the note would wrongly conclude that a 142-digit composite factorization is still required before applying Pocklington's test to the group order.

## What would fix it

Replace the unfactored-remainder and 210.47-bit remaining-deficit claims with the known complete factorization (zero remaining deficit on the order minus one, witness base 2), while keeping the abstract 240.91-bit baseline from 790,328 alone.

## Words I introduce

None.

---

## Detailed verification (`MIS-002273` / `TASK-924749` / `LSE-116566`)

### 1. Exact discrepancy in `GRV-070735`
- `graveyard/GRV-070735.md` (`L4-5, L45-47, L63, L74-75, L86-88, L95-105`) asserts:
  - *"The best factorisation anyone in this repository has of n - 1 is 790,328 times 1,458,105,463, that is 1,152,381,574,361,864 or 2^50.0335."* (`L46`)
  - *"The deficit is therefore 210.4665 bits."* (`L46`, headline at `L4, L5, L63, L86`)
  - *"What remains after the two known factors is R, a 471-bit composite of 142 decimal digits... a prover has to split R, a 142-digit composite."* (`L46, L95-100`)
- However, `graveyard/GRV-053083.md` (already merged on `upstream/main` and verified in `findings/FND-082279/finding.md`) already recorded the complete prime factorization of `n - 1`, splitting `R = q2 * P_391`.

### 2. Independent verification by two distinct stdlib `python3 -I` methods (`verify_mis_002273.py`)
From `PIN-R4-net-node` `src/crypto/p521.cpp:109-112` (`blob bb13073c6608fbb56b3ed24eea569e7374ad8bae`):
- **Method 1 (Pollard's rho + Montgomery ECM stage 1 + 64-base Miller-Rabin + `math.log2` + Pocklington/Pratt witnesses)**:
  - Verified `790,328 = 2^3 * 7 * 11 * 1283` (`log2 = 19.592092`) divides `n - 1`.
  - Pollard's rho on `C_502 = (n - 1) / 790,328` recovers `q1 = 1,458,105,463` (`31` bits, `log2 = 30.441448`), proved prime by deterministic trial division up to `38,185`, leaving `R = C_502 / q1` (`471` bits, `142` digits).
  - Independent Montgomery ECM stage 1 (`sigma = 2595676433593783819`, `B1 = 50,000`) directly recovers `q2 = 1,647,781,915,921,980,690,468,599` (`81` bits, `25` digits, `log2 = 80.446800`) from `R`.
  - Exact quotient `P_391 = R / q2 = 0x5bc065010a97a162f78b610a077bb97b53886bb266481d591d2d02fd6aa2bf7392c391499b2d8f744518c799a7c35911a7` (`391` bits, `118` decimal digits, `log2 = 390.519660`).
  - Exact identity: `n - 1 == 2^3 * 7 * 11 * 1283 * q1 * q2 * P_391`. All three of `n`, `q2`, and `P_391` pass 64-base Miller-Rabin.
  - Classical Pocklington witness for `n` with `F = P_391`: `P_391^2 > n` holds, and `a = 2` satisfies `2^(n - 1) == 1 (mod n)` and `gcd(2^((n - 1) / P_391) - 1, n) == 1`. Full Lucas/Pratt primitive-root witness across all 7 distinct prime factors `{2, 7, 11, 1283, q1, q2, P_391}`: `a = 3`.
- **Method 2 (80-digit `decimal.Decimal` + exact integer power checks + Baillie-PSW strong Lucas tests)**:
  - Baillie-PSW (strong base-2 Miller-Rabin + Selfridge Parameter A strong Lucas test) confirms `n`, `q2`, and `P_391` are all probable primes.
  - Exact 80-digit `Decimal` accounting matches Method 1 within `< 1e-12`:
    - `0.5 * log2(n) = 260.500000`, `1/3 * log2(n) = 173.666667`, `0.25 * log2(n) = 130.250000`
    - `log2(790,328) = 19.592092` (abstract deficit from `790,328` alone: `240.907908` bits — reproduces `GRV-070735`'s `240.9079`, though its Table 1 `L72-73` rounded individual terms slightly to `19.5918` and `30.4417`)
    - `log2(790,328 * q1 * q2) = 130.480340` (`(790,328 * q1 * q2)^4 > n`: clears the quartic threshold by `+0.230340` bits even without `P_391`)
    - `log2(P_391) = 390.519660` (`P_391^2 > n` and `P_391 > isqrt(n)`: exceeds `sqrt(n)` by `+130.019660` bits)
    - Remaining factoring deficit on `n - 1`: **0 bits** for classical Pocklington, cube-root BLS, and quartic BLS (only certifying `P_391` itself remains for a fully recursive certificate; `P_391 - 1` has small factors `2 * 3^2 * 11 * 31` leaving a `378`-bit cofactor).
- Both independent methods confirm `MIS-002273`.
