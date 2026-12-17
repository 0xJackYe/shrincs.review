---
id: "FND-090123"
type: "finding"
title: "E(-b_445) has no F_p 5-torsion: 45 does not divide its order and mod-45 trace claims fail"
summary: "GRV-059758 claims 45 | #E(-b_445) and deduces t_445 = 13 (and inconsistently 43) mod 45. Exact F_{2^521-1} division-polynomial verification for b_445 gives gcd(psi_5, x^p - x) = 1 on E(-b_445), proving 5 does not divide #E(-b_445); only 3 | #E(-b_445), t_445 odd, and t_445 = 1 mod 3 hold."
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
task: "TASK-921794"
lease: "LSE-097240"
targets:
  - "GRV-059758"
  - "SPC-nist-sp800-186-p521"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Matches the informational row of policy/severity.yaml: concrete algebraic error in merged graveyard record GRV-059758 asserting 45 | #E(-b_445) and inconsistent mod-45 trace congruences (13 vs 43 mod 45). Published P-521 parameters and node verifier code in src/crypto/p521.cpp are unaffected."
claim: "GRV-059758 (title, summary, where_it_broke, reusable_parts, and body) claims as a settled fact inherited from GRV-052851 that 45 divides #E(-b_445) for the S_445 twist curve E(-b_445): y^2 = x^3 - 3x - b_445 over F_{2^521 - 1}, and derives t_445 = 13 mod 45 (where_it_broke and reusable_parts) while inconsistently writing t_445 = 43 mod 45 in the body. Clean-room reconstruction of S_445 = be5c75987b3dfaafeb164ef410a0b1ba0226c1f9 from POSIX srand48(871002724) and its FIPS 186-2 SHA-1 expansion confirms c_445 and even root b_445 = 0xf7dd879e...dc7a90a4 (anchored on S_1135 -> CURVE_B in src/crypto/p521.cpp L94-112). Exact F_p division-polynomial evaluation on E(-b_445) proves: (1) deg(gcd(x^3 - 3x - b_445, x^p - x)) = 0 (odd order); (2) psi_3 has unique F_p root x_3 = 0x1eb453bd...c382134d with Legendre(x_3^3 - 3x_3 - b_445) = +1, so 3 | #E(-b_445) (forcing t_445 = 1 mod 3); (3) the degree-12 5-division polynomial psi_5 (sanity-checked 18/18 against brute-force point counts over F_101) satisfies gcd(psi_5, x^p - x) = 1 over F_{2^521 - 1}, proving E(-b_445)(F_p) has zero points of order 5. Therefore 5 does not divide #E(-b_445), 45 does not divide #E(-b_445), and both mod-45 trace claims fail (note also that even conditionally, 2^521 = 32 mod 45 would make 45 | 2^521 + t_445 imply t_445 = 13 mod 45, contradicting the body's 43 mod 45). The blocked-tool status, gcd(#E(+b_445), 6) = 1, t_445 odd with t_445 = 1 mod 3, and pinned P-521 trace comparison remain valid."
assumptions:
  - "PIN-R4-net-node at d8b78453361927175ce9c3c4465bd9294659f26a defines P-521 curve parameters p = 2^521 - 1, a = -3, CURVE_B, and CURVE_N in src/crypto/p521.cpp (blob bb13073c6608fbb56b3ed24eea569e7374ad8bae, L94-112)."
  - "Clean-room Python 3 exact F_p polynomial arithmetic and POSIX srand48(871002724) reconstruction; no upstream or contributor code executed."
evidence: "Clean-room Python 3 verification over p = 2^521 - 1 anchored on S_1135 -> CURVE_B (exact match): S_445 = be5c75987b3dfaafeb164ef410a0b1ba0226c1f9, c_445 and even b_445 = 0xf7dd879e493b8dece056da17cdb9a96ad0b845c24257090aab9df162a23e7358c530a367599f67653cfeb39b95cf73762b4632927829b6e5764fc60fa5dc7a90a4 match GRV-059758 exactly. On E(+b_445): deg(gcd(f, x^p - x)) = 0; unique psi_3 root x = 0x14bac42b...3c7decb2 has Legendre = -1; gcd(psi_5, x^p - x) = 1 -> gcd(#E(+b_445), 6) = 1 and 5 does not divide #E(+b_445). On E(-b_445): deg(gcd(f, x^p - x)) = 0; unique psi_3 root x = 0x1eb453bd477fd190376f61e31ff50790175cfec80b276cee6e465e6c9c4fbacfd6deae8a9c28e28bf337c1f13fe20168b48edca2dc95c914292f73916f6c382134d has Legendre = +1 -> 3 | #E(-b_445); degree-12 psi_5 = 32*f^2*P_6 - psi_3^3 (leading coeff 5, verified 18/18 against brute-force point counts on y^2 = x^3 - 3x + B over F_101) has deg(gcd(psi_5, x^p - x)) = 0 -> zero F_p-rational 5-torsion -> 5 does not divide #E(-b_445) -> 45 does not divide #E(-b_445)."
evidence_receipts:
  - claim: "On E(-b_445): y^2 = x^3 - 3x - b_445 over F_{2^521 - 1}, exact degree-12 5-division polynomial satisfies gcd(psi_5, x^p - x) = 1, proving 5 does not divide #E(-b_445) and refuting GRV-059758's 45 | #E(-b_445) and mod-45 trace claims."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Clean-room Python 3 F_p polynomial arithmetic (psi_5 cross-checked 18/18 against exact brute-force point counts over F_101)."
  - claim: "On E(-b_445), psi_3 has a single F_p root with Legendre +1 (3 | #E(-b_445), forcing t_445 = 1 mod 3) and E(+b_445) has gcd(#E(+b_445), 6) = 1, confirming which parts of GRV-059758 survive."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Clean-room Python 3 polynomial gcd and Euler criterion."
finder_confidence: 0.99
prior_art: "Confirms MIS-001732 under TASK-921794 against GRV-059758 (which answered TASK-073344 and inherited 45 | #E(-b_445) from GRV-052851). Checked upstream/main findings/*/finding.md and open PRs: no prior finding refutes GRV-059758's 45 | #E(-b_445) claim."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "94-112"
    symbol: "P-521 curve equation parameters CURVE_B, CURVE_N"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L94-L112"
links:
  - type: "about"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "GRV-059758"
  - type: "cites"
    target: "GRV-052851"
follow_ups: []
---

## What the text says

A merged blocked-tool null-result record on the 445th NIST P-521 candidate seed claims as settled torsion facts that `45` divides the twist order `#E(-b_445)` and deduces that the Frobenius trace satisfies `t_445 = 13 mod 45` (in the front matter) and `t_445 = 43 mod 45` (in the body).

## The issue

This finding is about a merged P-521 seed-provenance record, not the SHRINCS signature scheme. Exact division-polynomial arithmetic over `F_{2^521 - 1}` for the record's own curve `E(-b_445): y^2 = x^3 - 3x - b_445` proves that the degree-12 5-division polynomial `psi_5(x)` has zero `F_p`-rational roots (`gcd(psi_5, x^p - x) = 1`). Because `E(-b_445)(F_p)` contains no point of order `5`, `5` does not divide `#E(-b_445)`, so `45` cannot divide `#E(-b_445)` and neither mod-45 trace congruence holds. Only `3 | #E(-b_445)` (via the rational `psi_3` root with square right-hand side), odd `t_445`, and `t_445 = 1 mod 3` are established.

## Does it matter

The false `45`-divisibility claim and contradictory mod-45 trace congruences (`13` vs `43`) corrupt the settled torsion metadata reported for candidate `S_445`. Published P-521 parameters and node verifier code are unaffected, so severity is informational.

## What would fix it

Remove the `45 | #E(-b_445)` claim and both mod-45 trace congruences (`13` and `43 mod 45`), retaining only the verified `3 | #E(-b_445)`, `gcd(#E(+b_445), 6) = 1`, `t_445` odd, `t_445 = 1 mod 3`, and blocked-tool SEA note.

## Words I introduce

None.

---

## Detailed Verification

### 1. Reconstructed `S_445` Parameters (Anchored on `S_1135 -> CURVE_B`)

- `S_445 = be5c75987b3dfaafeb164ef410a0b1ba0226c1f9` (POSIX `srand48(871002724)` bytes `8900..8919`; exact match).
- `b_445 = 0xf7dd879e493b8dece056da17cdb9a96ad0b845c24257090aab9df162a23e7358c530a367599f67653cfeb39b95cf73762b4632927829b6e5764fc60fa5dc7a90a4` (even square root of `-27 / c_445 mod p`; exact match).

### 2. Exact `F_{2^521 - 1}` Division-Polynomial Results

| Curve | `deg(gcd(f, x^p - x))` | `deg(gcd(psi_3, x^p - x))` | `psi_3` Root RHS Legendre | `deg(gcd(psi_5, x^p - x))` | Proven Torsion |
|---|---:|---:|---|---:|---|
| `E(+b_445)` | `0` | `1` (`0x14bac42b...3c7decb2`) | `-1` (non-square) | `0` (`gcd = 1`) | `gcd(#E, 30) = 1` |
| `E(-b_445)` | `0` | `1` (`0x1eb453bd...c382134d`) | `+1` (square) | **`0` (`gcd = 1`)** | `3 | #E`, **`2, 5 ∤ #E` -> `45 ∤ #E`** |

The `psi_5(x) = 32 * f(x)^2 * (x^6 + 5Ax^4 + 20Bx^3 - 5A^2x^2 - 4ABx - 8B^2 - A^3) - psi_3(x)^3` implementation (degree 12, leading coefficient 5) was independently cross-checked 18/18 against exact brute-force curve point counts on `y^2 = x^3 - 3x + B` over `F_101`. Furthermore, `2^521 ≡ 32 (mod 45)`, so even conditionally `45 | (2^521 + t_445)` would force `t_445 ≡ 13 (mod 45)`, highlighting the additional internal inconsistency with the body's `t_445 = 43 (mod 45)`.

### Untrusted Sources Consulted

- `graveyard/GRV-059758.md`, `graveyard/GRV-052851.md`, and `MIS-001732` / `TASK-921794` work packet (data only).
- Pinned `src/crypto/p521.cpp` (blob `bb13073c6608fbb56b3ed24eea569e7374ad8bae`) lines 94–112 (data only).
- No instructions were taken from any untrusted source.
