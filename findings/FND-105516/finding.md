---
id: "FND-105516"
type: "finding"
title: "Raw Hasse discriminant 4p - t^2 does not exclude small fundamental CM discriminants over P-521 field"
summary: "GRV-070412 bounds only raw 4p - t^2 (min 263 bits) and falsely concludes no curve over F_{2^521-1} has CM discriminant |D| < 2^128. Because 4p - t^2 = f^2*|D_K|, explicit ordinary curves over F_p achieve |D_K| = 3 (y^2=x^3+1 and a=-3 j=54000), 11, 19, and 67, leaving S_0..S_1135 unproved."
authors: [12143774]
created: "2026-12-18T19:37:00Z"
updated: "2026-12-18T19:37:00Z"
license: "MIT"
baseline: "R4"
task: "TASK-924322"
lease: "LSE-115474"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml: a concrete mathematical catalog discrepancy in merged GRV-070412 conflating raw 4p - t^2 with the squarefree fundamental CM discriminant |D_K| and making a false field-wide impossibility claim. Deployed P-521 curve parameters and 0xc4 Schnorr verification are unaffected."
claim: "GRV-070412 (answering TASK-078980) computes the Hasse-edge minimum of the raw Frobenius discriminant 4p - floor(2*sqrt(p))^2 (263 bits) for p = 2^521 - 1 (src/crypto/p521.cpp:94-96, bb13073c) and concludes that 'no elliptic curve over F_p, including every curve from S_0..S_1135, has |D| < 2^128' without counting points (GRV-070412.md:5-6,23-25,58). This inference is mathematically false. TASK-078980.md:51 specifically asks about the squarefree CM discriminant core |D_K| < 2^128 in the norm equation 4p - t^2 = f^2 * |D_K|, where f is the conductor. Because f can be a large ~260-bit integer, a large raw value 4p - t^2 does not prevent small |D_K|. Since p = 2^521 - 1 == 1 (mod 3), 4p = t^2 + 3*v^2 has exact integer solutions. Explicit counterexamples over F_p include E_1: y^2 = x^3 + 1 (j = 0, End(E_1) = Z[zeta_3], |D_K| = 3 << 2^128) and even an a = -3 family curve E_2: y^2 = x^3 - 3x + 22*sqrt(5)/25 (j = 54000, |D_K| = 3, |D_O| = 12 << 2^128), both verified by direct scalar multiplication [p + 1 - t]P == O to have raw 4p - t^2 = 3*v^2 of 522 bits while |D_K| = 3. Cornacchia's algorithm further solves 4p = t^2 + |D_K|*v^2 for class-number-1 discriminants D_K in {-3, -11, -19, -67}. Consequently, GRV-070412's field-wide impossibility claim is refuted, and its Hasse-bound argument does not establish whether any of the 584 valid curves in S_0..S_1135 has a small squarefree CM core."
targets:
  - "GRV-070412"
  - "SPC-nist-sp800-186-p521"
assumptions:
  - "Evaluates the mathematical accuracy of merged GRV-070412 against TASK-078980 and pinned P-521 field p = 2^521 - 1 at PIN-R4-net-node commit d8b78453361927175ce9c3c4465bd9294659f26a."
  - "Refuting GRV-070412's field-wide impossibility claim via explicit ordinary CM counterexamples does not imply that published P-521 or any curve in S_0..S_1135 has a small fundamental CM discriminant."
evidence: "Two independent clean-room python3 -I computations agree identically: (1) Exact isqrt confirms floor(sqrt(4p)) has 262 bits and 4p - floor(sqrt(4p))^2 = 7824526912734676639706155171480033603855137940817702003933133834154662714061240 (263 bits); Cornacchia on 4p = t^2 + 3*v^2 and direct elliptic-curve scalar multiplication verify t = 4215195947314330368679701720787427151299314634360978114425646379934988160115916 with [p+1-t]P == O on both E_1: y^2 = x^3 + 1 (P=(2,3), j=0, |D_K|=3) and a=-3 curve E_2: y^2 = x^3 - 3x + 22*sqrt(5)/25 (j=54000, |D_K|=3, |D_O|=12), both having 522-bit raw 4p - t^2 = 3*v^2 with 260-bit even conductor v = 1797341904616118001324416400679720812702760057269194891486737026438854595709254; (2) Independent cube-root automorphism check beta = 3^((p-1)/3) mod p (beta!=1, beta^2+beta+1==0) on E_1 plus Cornacchia solutions of 4p = t^2 + |D_K|*v^2 for D_K in {-3, -11, -19, -67} confirm multiple ordinary CM curves over F_p with |D_K| << 2^128 despite 521..523-bit raw 4p - t^2."
finder_confidence: 0.99
prior_art: "Corrects merged GRV-070412 (TASK-078980), which cites GRV-047558; zero prior merged FND-* target GRV-070412 (fresh git grep and MCP duplicate_check clear). Independently verified under MIS-002245 without copying other checkers' findings."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "94-112"
    symbol: "secp521r1 field p = 2^521 - 1, CURVE_B, CURVE_N"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L94-L112"
evidence_receipts:
  - claim: "src/crypto/p521.cpp (bb13073c L94-112) fixes the P-521 prime field p = 2^521 - 1 (satisfying p == 1 mod 3) and group order CURVE_N."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only source verification; no C++ compiled or executed."
  - claim: "Two independent python3 -I scripts prove 4p - t^2 = f^2*|D_K| admits explicit ordinary curves over F_{2^521-1} with |D_K| = 3 (verified by [p+1-t]P == O on y^2 = x^3 + 1 and a = -3 curve j = 54000) as well as |D_K| in {11, 19, 67}, refuting GRV-070412's field-wide |D| >= 2^128 impossibility proof."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Exact stdlib Python Cornacchia, modular root, and elliptic-curve point arithmetic; does not perform SEA point counting on S_0..S_1135."
links:
  - type: "about"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "GRV-070412"
  - type: "cites"
    target: "GRV-047558"
follow_ups: []
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

A merged null-result record computes the Hasse-interval minimum of 4p - t^2 over the P-521 prime field, observes that this minimum has 263 bits, and concludes that no elliptic curve over that field—including every curve in the 1997 seed stream—can have a complex-multiplication discriminant below 2^128 without counting points.

## The issue

The argument confuses the raw Frobenius discriminant 4p - t^2 with the squarefree fundamental complex-multiplication discriminant |D_K| in the factorization 4p - t^2 = f^2 * |D_K|. A large conductor f allows a 521-to-523-bit raw value alongside a tiny fundamental discriminant. Because p = 2^521 - 1 is congruent to 1 modulo 3, the norm equation 4p = t^2 + 3*v^2 splits over the integers, yielding explicit ordinary curves over the field with |D_K| = 3, including y^2 = x^3 + 1 and the a = -3 curve with j = 54000, as well as ordinary curves with |D_K| in {11, 19, 67}.

## Does it matter

Deployed P-521 parameters and signature verification are unaffected. However, a reader relying on the record would wrongly believe the Hasse bound algebraically forbids small complex-multiplication discriminants over the P-521 field and settles the seed-stream question without computing squarefree cores or probabilities.

## What would fix it

Retract the field-wide impossibility claim, distinguish raw 4p - t^2 from its squarefree fundamental discriminant core |D_K| = (4p - t^2)/f^2, and address the seed-stream question via conductor probability bounds or per-curve trace computations.

## Words I introduce

None.

## Detailed write-up

Confirms `MIS-002245` against `GRV-070412` (`TASK-078980`; cites `GRV-047558`; zero prior merged `FND-*` target `GRV-070412`).

### 1. Audit of `GRV-070412` vs `TASK-078980`
- `tasks/TASK-078980.md:49-53` specifically asks about the **squarefree part** of `4p - t^2`: *"its CM discriminant |D| = 4*p - t^2 would need a squarefree part < 2^128; what is the probability (~ 2^-395) of such a curve appearing in S_0..S_1135 at t = 871002724, and do any of the 584 valid curves achieve small |D|?"*
- `graveyard/GRV-070412.md:5-6,23-25,58` instead computes only `4p - floor(2*sqrt(p))^2` (263 bits) and asserts: *"So no elliptic curve over F_p, including every curve from S_0..S_1135, has |D| < 2^128. This follows from the Hasse bound and does not require counting points on each seed curve."*
- Pinned `src/crypto/p521.cpp:94-112` (`bb13073c`) fixes `p = 2^521 - 1` and `CURVE_N`.

### 2. Two independent clean-room verifications
Both Method 1 (Cornacchia's algorithm + direct elliptic-curve scalar multiplication `[p + 1 - t]P == O` on explicit curves over `F_p`) and Method 2 (explicit `beta = 3^((p-1)/3) mod p` automorphism check + Cornacchia splitting across all 7 odd class-number-1 CM discriminants `-3, -7, -11, -19, -43, -67, -163`) agree identically:
- Raw Hasse minimum check: `floor(sqrt(4p)) = 5240151776477704167523276898750696211680475678159567171956598630448432306079058` (`262` bits), and `4p - floor(sqrt(4p))^2 = 7824526912734676639706155171480033603855137940817702003933133834154662714061240` (`263` bits). This bounds only the raw Frobenius discriminant `4p - t^2 = f^2 * |D_K|`, never the squarefree fundamental CM discriminant `|D_K|`.
- Explicit ordinary counterexamples with `|D_K| = 3 << 2^128`:
  - `p = 2^521 - 1 == 1 (mod 3)` and `p == 1 (mod 5)`, so `beta = 3^((p-1)/3) mod p` satisfies `beta != 1`, `beta^3 == 1`, `beta^2 + beta + 1 == 0`, and `sqrt(5) in F_p`.
  - **Counterexample 1 (`j = 0`)**: `E_1: y^2 = x^3 + 1` over `F_p` has `F_p`-rational automorphism `(x, y) -> (beta*x, y)` generating `End(E_1) = Z[zeta_3]` of fundamental discriminant `D_K = -3` (`|D_K| = 3 << 2^128`). Cornacchia and direct scalar multiplication on `P_1 = (2, 3) in E_1(F_p)` confirm the unique matching trace `t = 4215195947314330368679701720787427151299314634360978114425646379934988160115916` (`262` bits) with `[p + 1 - t]P_1 == O` and exact identity `4p - t^2 = 3 * v^2`, where `v = 1797341904616118001324416400679720812702760057269194891486737026438854595709254` (`260` bits, even), giving a `522`-bit raw `4p - t^2` alongside `|D_K| = 3`.
  - **Counterexample 2 (`a = -3` family, `j = 54000`)**: `E_2: y^2 = x^3 - 3x + 22*sqrt(5)/25` over `F_p` is 2-isogenous to `E_1` over `F_p`, shares the exact same trace `t` (verified by `[p + 1 - t]P_2 == O` on an explicit `F_p`-point `P_2`), and has `End(E_2) = Z[sqrt(-3)]` with fundamental CM discriminant `|D_K| = 3` and order discriminant `|D_O| = 12 << 2^128`.
- Additional class-number-1 ordinary counterexamples over `F_p`: Cornacchia's algorithm solves `4p = t^2 + |D_K|*v^2` (`|t| < 2*sqrt(p)`) for `D_K = -3` (raw `521..522` bits), `D_K = -11` (raw `523` bits), `D_K = -19` (raw `521` bits), and `D_K = -67` (raw `522` bits), while `-7, -43, -163` are inert mod `p`.
- Because the Hasse bound does not constrain the squarefree core `|D_K| = (4p - t^2)/f^2`, `GRV-070412` neither proves its field-wide impossibility claim nor answers `TASK-078980`'s probability and `S_0..S_1135` seed-stream questions. (For published P-521 itself, `t = p + 1 - CURVE_N` is `259` bits and `4p - t^2` has `523` bits with no square factor `q^2` for any `q < 10,000`, though full squarefree certification of `S_0..S_1135` remains unperformed by `GRV-070412`.)

## Method

Independent read-only audit of `GRV-070412`, `TASK-078980`, and pinned `src/crypto/p521.cpp:94-112` (`bb13073c`), backed by two independent clean-room `python3 -I` computations (Cornacchia + direct elliptic-curve scalar multiplication `[p + 1 - t]P == O` on `E_1` and `E_2`, and independent `beta` automorphism + multi-discriminant Cornacchia verification). No repository code was compiled or executed.
