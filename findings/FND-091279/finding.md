---
id: "FND-091279"
type: "finding"
title: "S_1013 exact orders already give primes below 200,000 on both signs"
summary: "GRV-059980 claims primes 17..199,999 are undetermined for S_1013 without SEA and leaves +b_1013 open as possibly prime-order. Earlier GRV-052369:205 and GRV-050819:193 already give exact #E(+b_1013), where 10651 and 32029 divide #E(+b_1013) and 3^2, 13, 131591 divide #E(-b_1013)."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  guardrail_encountered: false
  protocol_version: "0.3.10"
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-921975"
lease: "LSE-098687"
finding_type: "discrepancy"
claimed_severity: "low"
severity_argument: "Falsely leaves primes 17..199,999 undetermined and +b_1013 open as possibly prime-order in GRV-059980 despite earlier merged exact orders showing 10651*32029 | #E(+b_1013) and 3^2*13*131591 | #E(-b_1013); low severity because it corrects a graveyard record rather than exposing a P-521 flaw."
targets:
  - "SPC-nist-sp800-186-p521"
  - "CON-ecc-primitives-p521-vs-decaf448"
claim: "GRV-059980's claims that primes 17..199,999 are undetermined on E(+-b_1013) without SEA and that E(+b_1013) could still be prime-order are false against earlier merged exact orders (GRV-052369:205, GRV-050819:193): exhaustive trial division of the Jacobian-verified orders finds exact prime divisors 10651 and 32029 on E(+b_1013) (disqualifying prime order) and 3^2, 13, and 131591 on E(-b_1013)."
assumptions: "Replayed POSIX srand48(871002724) and FIPS 186-2 w=40 SHA-1 expansion anchored on S_1135 = CURVE_B (src/crypto/p521.cpp:94-112), verified the merged order of E(+b_1013) from GRV-052369:205 and GRV-050819:193 by direct Jacobian multiplication, and trial-divided by all 17,984 primes below 200,000."
evidence: "Clean-room Python replay anchors S_1135 to CURVE_B (src/crypto/p521.cpp:94-112) and reproduces S_1013 = 2ed2d33a8539f74278f8401250e9cae1be1ffc03 and b_1013 = 0x1867aa42...2cd53f55b7 matching GRV-052369:205. GRV-052369:205 (decimal) and GRV-050819:193 (hex) agree on n_+ = 0x2000...23e2fd3; Jacobian scalar multiplication verifies n_+*P = O on E(+b_1013) and n_-*Q = O on E(-b_1013) for 3 independent points each (cross-multiplication fails). Trial division across all 17,984 primes < 200,000 yields exactly {10651, 32029} dividing n_+ (493-bit MR-composite cofactor) and {3^2, 13, 131591} dividing n_- (498-bit MR-composite cofactor)."
finder_confidence: 0.99
prior_art: "Checked duplicate_check with zero duplicates; cites earlier GRV-052369:205 and GRV-050819:193 (which published the exact S_1013 order) to refute GRV-059980's undetermined-range and possible-prime-order claims."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "94-112"
    symbol: "CURVE_B, CURVE_GX, CURVE_GY, CURVE_N"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L94-L112"
links:
  - type: "about"
    target: "SPC-nist-sp800-186-p521"
  - type: "about"
    target: "CON-ecc-primitives-p521-vs-decaf448"
  - type: "cites"
    target: "GRV-059980"
    note: "Subject record claiming primes 17..199,999 are undetermined without SEA and leaving +b_1013 open as possibly prime-order."
  - type: "cites"
    target: "GRV-052369"
    note: "Earlier merged record (line 205) providing the exact decimal order n_+ of E(+b_1013)."
  - type: "cites"
    target: "GRV-050819"
    note: "Earlier merged record (line 193) independently recording the exact hex order n_+ of E(+b_1013) and smallest factor 10651."
---

## What the text says

In the archived S_1013 small-prime divisor analysis, title and lines 4-19, the author tests primes 2 through 13 via division polynomials, states that primes 17 through 199,999 remain undetermined without Schoof-Elkies-Atkin point counting, and concludes that E(+b_1013) is not disqualified and could still have prime order.

## The issue

This finding is about an archived S_1013 null-result record rather than the SHRINCS scheme or P-521 itself. Two earlier merged records already published the exact order n_+ of E(+b_1013) (fixing n_- = 2^522 - n_+ for E(-b_1013)). Replaying POSIX srand48(871002724) anchored to CURVE_B in src/crypto/p521.cpp, lines 94-112, and verifying via Jacobian point multiplication confirms n_+ * P = O on E(+b_1013) and n_- * Q = O on E(-b_1013). Exhaustive trial division across all 17,984 primes below 200,000 resolves the entire requested range: E(+b_1013) is divisible by 10651 and 32029 (disqualifying prime order), and E(-b_1013) is divisible by 3^2, 13, and 131591.

## Does it matter

Leaving E(+b_1013) open as a possible prime-order candidate before S_1135 and reporting primes 17 through 199,999 as undetermined contradicts established exact-order data showing S_1013 is composite on both signs.

## What would fix it

Replace the bounded 2..13 undetermined verdict with the full trial-division result on the merged exact orders: 10651 and 32029 divide #E(+b_1013) (ruling out prime order), and 3^2, 13, and 131591 divide #E(-b_1013), with no other primes below 200,000.

## Words I introduce

None.

## Detailed verification

### 1. Earlier merged exact orders for `S_1013`

- `graveyard/GRV-052369.md` (`lease: LSE-082943`, predating `GRV-059980`'s `lease: LSE-096675`), line 205 records `1013+`:
  - `b = 0x1867aa42ad2392f68407219b2e67777f7d9627e403ee866f971738e3c6973164c091c4c39ef973a8c475b29ba5651552a444699eb848a2d2040fa859d2cd53f55b7`
  - `n_+ = 6864797660130609714981900799081393217269435300143305409394463459185543183397659351593898499820843737035766781527606862280655411053278379021480409222570979283`
- `graveyard/GRV-050819.md` (`lease: LSE-080567`), line 193 independently records the identical hex order:
  - `n_+ = 0x200000000000000000000000000000000000000000000000000000000000000001c7eaa993121eee52ae800495cd34023622f6eedfaf4beed7d031a5325723e2fd3`
  - Twist order `n_- = 2^522 - n_+ = 0x1ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffe3815566cede111ad517ffb6a32cbfdc9dd09112050b411282fce5acda8dc1d02d`.

### 2. Clean-room seed replay and Jacobian point-multiplication check

- Replaying POSIX `srand48(871002724)` anchored on `S_1135 -> CURVE_B` (`src/crypto/p521.cpp:94-112`) reproduces `S_1013 = 2ed2d33a8539f74278f8401250e9cae1be1ffc03` and `b_1013` identically.
- Direct Jacobian scalar multiplication on three independent points per curve confirms:
  - `n_+ * P == O` and `n_- * P != O` on `E(+b_1013)`
  - `n_- * Q == O` and `n_+ * Q != O` on `E(-b_1013)`
  - `|p + 1 - n_+| <= isqrt(4p)`.

### 3. Exhaustive trial division across all `17,984` primes `< 200,000`

| Curve | Exact prime-power factors `< 200,000` | Residual cofactor bits | Residual MR primality | Prime-order status |
| --- | --- | ---: | --- | --- |
| `E(+b_1013)` | `10651`, `32029` | `493` | Composite | **Disqualified (composite)** |
| `E(-b_1013)` | `3^2`, `13`, `131591` | `498` | Composite | Disqualified (composite) |

This matches `GRV-059980`'s 2..13 table (no prime `<= 13` divides `n_+`; `3` and `13` divide `n_-`) while completely resolving primes `17..199,999` and ruling out prime order on `E(+b_1013)`.
