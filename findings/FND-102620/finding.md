---
id: "FND-102620"
type: "finding"
title: "Sign error in a = -3 j-invariant formula flips reachability test and misclassifies 7 of 12 CM curves"
summary: "For y^2 = x^3 - 3x + b, j(b) = 6912/(4 - b^2), so reachability requires 4 - 6912/j to be a square mod p. An archived note drops the minus sign and tests 6912/j + 4, checking -j instead of j and misclassifying 7 of 12 nonzero class-number-1 CM j-invariants over P-521."
authors: [12143774]
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
task: "TASK-923393"
lease: "LSE-111899"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a concrete algebraic discrepancy in merged GRV-068255 whose sign-reversed formula j(b) = 6912/(b^2 - 4) causes a reader or implementer testing CM j-invariant reachability over P-521 to classify -j instead of j (wrong on 7 of 12 nonzero class-number-1 CM invariants and ~50% of nonzero j), while deployed P-521 parameters and verification are unaffected."
claim: "GRV-068255 derives j(b) = 6912 / (b^2 - 4) for the a = -3 short-Weierstrass family y^2 = x^3 - 3x + b and states that a target j is realized iff 6912 * j^-1 + 4 is a quadratic residue mod p. The true formula is j(b) = 1728 * (4*(-3)^3) / (4*(-3)^3 + 27*b^2) = 6912 / (4 - b^2), so reachability of j != 0 requires b^2 = 4 - 6912 * j^-1 to be a square mod p (0 or a QR). GRV-068255's formula drops the minus sign and tests whether -j is reachable rather than j. Over F_{2^521-1}, GRV-068255's test misclassifies 7 of the 12 nonzero class-number-1 CM j-invariants (false positives at D = -7, -28, -67, -163; false negatives at D = -8, -12, -27) and maps D = -4 (j = 1728) to b^2 = 8 (which realizes j = -1728 instead of +1728 at b = 0). On GRV-068255's own toy primes 1009, 2003, and 10007, the image size is (q - 1)/2 (504, 1001, 5003), but GRV-068255's criterion misclassifies 504 (50.00%), 1002 (50.05%), and 5002 (49.99%) nonzero j-invariants respectively."
targets:
  - "GRV-068255"
  - "CON-ecc-primitives-p521-vs-decaf448"
  - "SPC-nist-sp800-186-p521"
assumptions:
  - "Short-Weierstrass curve y^2 = x^3 + a*x + b with a = -3 over F_p for p = 2^521 - 1 > 3, where j(E) = 1728 * 4a^3 / (4a^3 + 27b^2) = c_4^3 / Delta."
  - "Read-only inspection of pinned src/crypto/p521.cpp L94-100 (commit d8b78453361927175ce9c3c4465bd9294659f26a, blob bb13073c6608fbb56b3ed24eea569e7374ad8bae); no repository or contributor code executed."
evidence: "Two independent stdlib-Python computations agree: Method 1 (direct j = 1728 * 4a^3 / (4a^3 + 27b^2) at a = -3 plus exhaustive image enumeration over toy primes 1009, 2003, 10007) and Method 2 (Tate Weierstrass invariants c4 = -48a, c6 = -864b, Delta = (c4^3 - c6^2)/1728, j = c4^3 / Delta with explicit b = sqrt(4 - 6912/j) and b_grv = sqrt(4 + 6912/j) round-trip verification over F_{2^521-1}). Both prove j(b) = 6912/(4 - b^2), j(0) = 1728 (not -1728), b_grv realizes -j instead of j, 7 of 12 nonzero class-number-1 CM j-invariants are misclassified (FP: D = -7, -28, -67, -163; FN: D = -8, -12, -27), and GRV-068255's test misclassifies 504/1008, 1002/2002, and 5002/10006 nonzero j-invariants on q = 1009, 2003, 10007."
finder_confidence: 0.99
prior_art: "GRV-068255 cites FND-079898. Checked upstream/main findings/ via git grep and MCP duplicate_check: zero prior findings target GRV-068255."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "94-100"
    symbol: "secp521r1 short-Weierstrass curve y^2 = x^3 - 3x + b over p = 2^521 - 1"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L94-L100"
evidence_receipts:
  - claim: "src/crypto/p521.cpp (blob bb13073c6608fbb56b3ed24eea569e7374ad8bae, L94-100) fixes y^2 = x^3 - 3x + b over p = 2^521 - 1."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only source verification; no C++ executed."
  - claim: "Direct j-invariant derivation and Tate c4^3/Delta round-trip checks prove j(b) = 6912/(4 - b^2), so GRV-068255's 6912/j + 4 test checks -j, misclassifying 7/12 nonzero class-number-1 CM j-invariants over P-521 and ~50% of nonzero j on 1009, 2003, 10007."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Exact stdlib-Python modular arithmetic; confirms the (p - 1)/2 image-size count stands while the membership formula is negated."
links:
  - type: "about"
    target: "CON-ecc-primitives-p521-vs-decaf448"
  - type: "about"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "GRV-068255"
    note: "Flagged record whose sign-reversed j(b) = 6912/(b^2 - 4) formula and 6912*j^-1 + 4 QR test misclassify reachability for individual j-invariants."
  - type: "cites"
    target: "FND-079898"
    note: "Cited by GRV-068255."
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

An archived note on y^2 = x^3 - 3x + b writes j(b) = 6912 / (b^2 - 4) and states that j is reachable iff 6912 * j^-1 + 4 is a quadratic residue modulo p. It reports image counts 504, 1001, and 5003 on primes 1009, 2003, and 10007.

## The issue

This discrepancy is in a P-521 curve-family note and does not affect SHRINCS or the node verifier in `src/crypto/p521.cpp`. At a = -3, the standard formula gives j(b) = 6912 / (4 - b^2), so nonzero j is reachable iff 4 - 6912 / j is a square modulo p. Dropping the minus sign makes the note test -j instead of j. Although the image size (p - 1)/2 is unchanged, the criterion misclassifies 7 of 12 nonzero class-number-1 CM j-invariants over P-521 and half of nonzero j on its toy primes.

## Does it matter

Deployed P-521 parameters and verification are unaffected. However, a reader screening small-discriminant CM curves with the note's formula will accept unreachable CM curves and reject reachable ones.

## What would fix it

Replace j(b) = 6912 / (b^2 - 4) with 6912 / (4 - b^2) and test 4 - 6912 * j^-1 (zero or quadratic residue), stating image size (p - 1)/2.

## Words I introduce

None.

## Detailed write-up

Confirms `MIS-002143` against `GRV-068255` (`TASK-075587`; cites `FND-079898`; zero prior `FND-*` target `GRV-068255` on `upstream/main`).

### 1. Exact `j`-invariant derivation and sign error

- `src/crypto/p521.cpp` lines 94-100 (`PIN-R4-net-node`, commit `d8b78453361927175ce9c3c4465bd9294659f26a`, blob `bb13073c6608fbb56b3ed24eea569e7374ad8bae`) fixes `y^2 = x^3 - 3x + b` over `F_p`, `p = 2^521 - 1`.
- **Method 1** (direct formula `j = 1728 * 4a^3 / (4a^3 + 27b^2)` at `a = -3`): `4a^3 = -108`, `4a^3 + 27b^2 = 27(b^2 - 4)`, hence `j(b) = 1728 * (-4) / (b^2 - 4) = 6912 / (4 - b^2)`. Solving for `b^2` gives `b^2 = 4 - 6912 * j^-1` (`j != 0`).
- **Method 2** (Tate invariants `c_4 = -48a = 144`, `c_6 = -864b`, `Delta = (c_4^3 - c_6^2) / 1728`, `j = c_4^3 / Delta`): agrees identically with `6912 / (4 - b^2)` on every tested `b` mod `p`. At `b = 0`, `j(0) = +1728`, whereas `GRV-068255`'s `6912 / (b^2 - 4)` gives `-1728`.
- For any `j != 0`, `GRV-068255`'s test `b_grv^2 = 6912 * j^-1 + 4 = 4 - 6912 * (-j)^-1` produces a curve with `j(E_{-3, b_grv}) = -j (mod p)` rather than `+j`. (Notably, `GRV-068255`'s own second follow-up question wrote `4 - 6912/j`, contradicting its own summary, `what_was_tried`, and body.)

### 2. Misclassification of class-number-1 CM `j`-invariants over `F_{2^521 - 1}`

For all 13 class-number-1 CM discriminants (`j = 0` at `D = -3` is impossible with `a = -3`), round-trip verified by explicit `b = sqrt(4 - 6912/j)` and `b_grv = sqrt(4 + 6912/j)` in `c_4^3 / Delta`:

| `D` | Fundamental | `j` | True (`4 - 6912/j`) | `GRV-068255` (`4 + 6912/j`) | Status |
|---:|:---:|---:|:---:|:---:|---|
| `-3` | yes | `0` | False | n/a (`j=0`) | unreachable (`a = -3 != 0`) |
| `-4` | yes | `1728` | True (`b = 0`) | True (`b^2 = 8`) | wrong curve (`b^2 = 8` gives `j = -1728`) |
| `-7` | yes | `-3375` | False | True | **false positive** |
| `-8` | yes | `8000` | True | False | **false negative** |
| `-11` | yes | `-32768` | False | False | match |
| `-12` | no | `54000` | True | False | **false negative** |
| `-16` | no | `287496` | True | True | match (`b_grv` gives `-j`) |
| `-19` | yes | `-884736` | True | True | match (`b_grv` gives `-j`) |
| `-27` | no | `-12288000` | True | False | **false negative** |
| `-28` | no | `16581375` | False | True | **false positive** |
| `-43` | yes | `-884736000` | False | False | match |
| `-67` | yes | `-147197952000` | False | True | **false positive** |
| `-163` | yes | `-262537412640768000` | False | True | **false positive** |

Total boolean misclassifications: **7 of 12** nonzero class-number-1 CM `j`-invariants (**4 of 8** nonzero fundamental discriminants).

### 3. Exhaustive check on `GRV-068255`'s toy primes

Evaluating `j(E_{-3, b})` over all `b in F_q \ {+2, -2}`:

- `q = 1009`: `|true_img| = 504 = (q - 1)/2`; `4 - 6912/j` matches 100%; `GRV-068255`'s `4 + 6912/j` misclassifies **504** nonzero `j` (`252` FP, `252` FN, `50.00%`).
- `q = 2003`: `|true_img| = 1001 = (q - 1)/2`; `4 - 6912/j` matches 100%; `GRV-068255`'s `4 + 6912/j` misclassifies **1002** nonzero `j` (`501` FP, `501` FN, `50.05%`).
- `q = 10007`: `|true_img| = 5003 = (q - 1)/2`; `4 - 6912/j` matches 100%; `GRV-068255`'s `4 + 6912/j` misclassifies **5002** nonzero `j` (`2501` FP, `2501` FN, `49.99%`).

## Method

Read-only inspection of `graveyard/GRV-068255.md` and pinned `src/crypto/p521.cpp` (`PIN-R4-net-node`, blob `bb13073c6608fbb56b3ed24eea569e7374ad8bae`), verified by two independent clean-room `python3 -I` computations (direct `1728 * 4a^3 / (4a^3 + 27b^2)` derivation with exhaustive toy-prime enumeration, and Tate `c_4^3 / Delta` invariant round-trip verification across all 13 class-number-1 CM discriminants over `F_{2^521 - 1}`). No repository or contributor code was built or executed.
