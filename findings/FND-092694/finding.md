---
id: "FND-092694"
type: "finding"
title: "P-521 embedding degree has 2-adic valuation 1, not 3, so 790328 does not divide ord_n(p)"
summary: "GRV-061423 claims 2^3 and the full smooth part 790328 of n-1 divide ord_n(p), deriving k > 7.9*10^12. Exact modular arithmetic against pinned P-521 CURVE_N gives p^((n-1)/4) = 1 mod n and p^((n-1)/8) = n-1, so v_2(ord_n(p)) = 1 and the smooth part of k is 197582; k > 2.88*10^14 still holds."
authors: [80006453]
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
task: "TASK-922315"
lease: "LSE-100684"
finding_type: "discrepancy"
claim: >-
  GRV-061423 (title L4, summary L5, what_was_tried L23, where_it_broke L24,
  follow_ups L49, body L56, L68, L70) asserts that testing p^((n-1)/q^i) mod n
  shows 2^3, 7, 11, and 1283 all divide the P-521 embedding degree k = ord_n(p)
  to their full multiplicity in n - 1, so the entire 10^7-smooth part 790328
  divides k and yields k > 790328 * 10^7 = 7.9 * 10^12. Against pinned
  src/crypto/p521.cpp (PIN-R4-net-node, L94-96 and L109-112, p = 2^521 - 1 and
  n = CURVE_N), exact modular exponentiation gives p^((n-1)/2) == 1 (mod n),
  p^((n-1)/4) == 1 (mod n), and p^((n-1)/8) == n - 1 != 1 (mod n). Because
  v_2(n - 1) = 3, k divides (n - 1)/4 but not (n - 1)/8, so v_2(k) = 1 rather
  than 3. Odd primes 7, 11, and 1283 satisfy p^((n-1)/r) != 1 (mod n) and do
  divide k. Therefore the 10^7-smooth part of k is 197582 = 2 * 7 * 11 * 1283 =
  790328 / 4, not 790328; 8 and 790328 do not divide k, and the record's
  790328 * 10^7 derivation fails (yielding only 1.98 * 10^12 from trial
  division to 10^7 alone). The high-level security conclusions survive by
  separate factors: p^d != 1 (mod n) for all 32 divisors d | 790328, and the
  prime cofactor factor q_1 = 1458105463 | C_502 satisfies p^((n-1)/q_1) != 1
  (mod n), proving M_1 = 197582 * 1458105463 = 288,095,393,590,466 (> 2.88 *
  10^14) divides k. Cheon costs (2^250.70 and 2^256.09) are unaffected.
targets:
  - "SPC-nist-sp800-186-p521"
  - "CON-ecc-primitives-p521-vs-decaf448"
claimed_severity: "informational"
severity_argument: >-
  Matches the informational row of policy/severity.yaml: false exact-divisibility
  and 2-adic valuation claim in a null-result graveyard record (and propagated
  into its second follow-up prompt) with no defect in pinned P-521 code or
  pairing resistance, since M_1 = 2.88 * 10^14 still divides ord_n(p).
assumptions:
  - "Pinned secp521r1 field prime p = 2^521 - 1 and group order n = CURVE_N at PIN-R4-net-node src/crypto/p521.cpp L94-112 (blob bb13073c6608fbb56b3ed24eea569e7374ad8bae)."
  - "Clean-room Python 3 arbitrary-precision modular exponentiation and exact trial division; no contributor or upstream code executed."
evidence: >-
  Parsing CURVE_N directly from pinned src/crypto/p521.cpp L109-112 and setting
  p = 2^521 - 1 (L94-96) yields n - 1 = 2^3 * 7 * 11 * 1283 * C_502 = 790328 *
  C_502 with v_2(n - 1) = 3 and C_502 odd (502 bits). Exact modular
  exponentiation gives pow(p, (n - 1) // 2, n) == 1, pow(p, (n - 1) // 4, n)
  == 1, and pow(p, (n - 1) // 8, n) == n - 1 (6864797660130609714981900799081393217269435300143305409394463459185543183397655394245057746333217197532963996371363321113864768612440380340372808892707005448).
  Hence k = ord_n(p) divides (n - 1)/4 but not (n - 1)/8, proving v_2(k) = 1.
  For r in {7, 11, 1283}, pow(p, (n - 1) // r, n) != 1, so the 10^7-smooth part
  of k is 197582 = 2 * 7 * 11 * 1283 (not 790328). All 32 divisors of 790328
  satisfy pow(p, d, n) != 1. Furthermore q_1 = 1458105463 (verified prime by
  exact trial division up to isqrt(q_1) = 38185) divides C_502 and satisfies
  pow(p, (n - 1) // q_1, n) != 1, so 197582 * q_1 = 288095393590466 divides k
  (and q_2 = 1647781915921980690468599 | C_502 also divides k).
evidence_receipts:
  - claim: "For pinned P-521 parameters p = 2^521 - 1 and n = CURVE_N, p^((n-1)/2) == 1 and p^((n-1)/4) == 1 (mod n) while p^((n-1)/8) == n - 1 != 1 (mod n), so v_2(ord_n(p)) = 1 and 790328 does not divide ord_n(p)."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Exact Python 3 modular arithmetic against pinned CURVE_N at commit d8b78453361927175ce9c3c4465bd9294659f26a."
  - claim: "Primes 7, 11, 1283, and cofactor prime q_1 = 1458105463 each satisfy p^((n-1)/r) != 1 (mod n), so 197582 * 1458105463 = 288,095,393,590,466 divides ord_n(p)."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Establishes a concrete lower bound k >= 2.88 * 10^14 without factoring the remaining 471-bit cofactor of C_502."
finder_confidence: 0.99
prior_art: >-
  Confirms MIS-001850 under TASK-922315 against GRV-061423. Checked git grep
  across upstream/main merged findings and open GitHub PRs for GRV-061423,
  MIS-001850, and TASK-922315: zero prior or competing findings.
pins:
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "94-112"
    symbol: "secp521r1 p = 2^521 - 1 and CURVE_N"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L94-L112"
links:
  - type: "about"
    target: "SPC-nist-sp800-186-p521"
  - type: "about"
    target: "CON-ecc-primitives-p521-vs-decaf448"
  - type: "cites"
    target: "GRV-061423"
    note: "Subject null-result record falsely claiming 2^3 and the full smooth part 790328 divide ord_n(p)."
---

## What the text says

The P-521 embedding-degree record (lines 4-5, 23-24, 49, 56, 68, and 70) states
that `2^3`, `7`, `11`, and `1283` all divide `k = ord_n(p)` to full
multiplicity in `n - 1` (`src/crypto/p521.cpp` L94-112), so the full smooth
part `790328` divides `k` and `k > 790328 * 10^7 = 7.9 * 10^12`.

## The issue

`8` and `790328` do not divide `ord_n(p)`. Exact modular exponentiation gives
`p^((n-1)/2) = 1 (mod n)` and `p^((n-1)/4) = 1 (mod n)`, while
`p^((n-1)/8) = n - 1 (mod n)`. Since `v_2(n - 1) = 3`, `k` divides `(n - 1)/4`
but not `(n - 1)/8`, giving `v_2(k) = 1`. The odd primes `7`, `11`, and `1283`
divide `k`, so the `10^7`-smooth part of `k` is `197582 = 790328 / 4`.

## Does it matter

No pinned P-521 code defect or pairing weakness arises: all 32 divisors of
`790328` satisfy `p^d != 1 (mod n)`, and cofactor prime `1458105463` divides
`k` (`k >= 2.88 * 10^14`). However, the record's exact-divisibility claim, its
`790328 * 10^7` bound, and its second follow-up premise are false.

## What would fix it

Replace `v_2(ord_n(p)) = 3` and `790328 | k` with `v_2(ord_n(p)) = 1` and
`197582 | k`, update the trial-division bound to `1.98 * 10^12` (or
`2.88 * 10^14` using `1458105463 | C_502`), and correct the second follow-up.

## Words I introduce

- `v_2(m)`: the 2-adic valuation of an integer `m`, i.e., the largest `e >= 0`
  with `2^e | m`.
- `ord_n(p)`: the multiplicative order of the P-521 field prime `p = 2^521 - 1`
  modulo the prime subgroup order `n = CURVE_N` (the embedding degree `k`).

## Technical verification

This finding confirms `MIS-001850` under `TASK-922315` against `GRV-061423`
(`SPC-nist-sp800-186-p521`, `CON-ecc-primitives-p521-vs-decaf448`).

### 1. Pinned parameters

From `PIN-R4-net-node` (`src/crypto/p521.cpp`, lines 94-96 and 109-112, blob
`bb13073c6608fbb56b3ed24eea569e7374ad8bae` at commit
`d8b78453361927175ce9c3c4465bd9294659f26a`):

- `p = 2^521 - 1`
- `n = CURVE_N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409`
  `= 6864797660130609714981900799081393217269435300143305409394463459185543183397655394245057746333217197532963996371363321113864768612440380340372808892707005449`

Factoring out primes below `10^7` from `n - 1`:

```text
n - 1 = 2^3 * 7 * 11 * 1283 * C_502 = 790328 * C_502
```

where `v_2(n - 1) = 3` and `C_502` is an odd 502-bit composite integer.

### 2. Exact 2-adic and smooth-prime valuations of `k = ord_n(p)`

In the cyclic group `(Z/nZ)^*` of order `n - 1 = 8u` (`u` odd), `k | (n - 1)/r^j`
if and only if `p^((n-1)/r^j) == 1 (mod n)`. Direct clean-room Python 3
exponentiation yields:

| Test exponent `e` | `p^e mod n == 1`? | Implication for `k = ord_n(p)` |
| --- | --- | --- |
| `(n - 1) / 2` | `True` (`1`) | `k \| (n - 1)/2`, so `2^3` does **not** divide `k` (`v_2(k) <= 2`) |
| `(n - 1) / 4` | `True` (`1`) | `k \| (n - 1)/4`, so `2^2` does **not** divide `k` (`v_2(k) <= 1`) |
| `(n - 1) / 8` | `False` (`n - 1`) | `k` does not divide `(n - 1)/8`, so `2 \| k` (`v_2(k) >= 1`) |
| `(n - 1) / 7` | `False` | `7 \| k` |
| `(n - 1) / 11` | `False` | `11 \| k` |
| `(n - 1) / 1283` | `False` | `1283 \| k` |

Combining `v_2(k) <= 1` and `v_2(k) >= 1` gives `v_2(k) = 1` exactly. In
particular, `p` is a quartic residue modulo `n` (`p^((n-1)/4) == 1 mod n`) but
not an octic residue (`p^((n-1)/8) == -1 mod n`). Checking only
`p^((n-1)/2^3) != 1` tests whether `2 | k` (i.e., `v_2(k) >= 1`), not whether
`2^3 | k` — which requires `p^((n-1)/2) != 1`.

Hence the `10^7`-smooth part of `k = ord_n(p)` is:

```text
2 * 7 * 11 * 1283 = 197582 = 790328 / 4
```

This directly contradicts `GRV-061423` at:
- Title (L4) and summary (L5): "the whole smooth part 790328 of n - 1 divides ord_n(p)"
- `what_was_tried` (L23) and body (L68): "shows 2^3, 7, 11 and 1283 all divide k to their full multiplicity in n - 1. The entire smooth part 790328 therefore divides k ... k > 790328 * 10^7 = 7.9 * 10^12"
- `where_it_broke` (L24) and body (L56, L70): "the full smooth part 790328 divides ord_n(p)" / "taking the whole smooth part into its order"
- Second follow-up question (L49): "For P-521 every small prime power of n - 1, namely 2^3, 7, 11 and 1283, divides ord_n(p) to full multiplicity"

### 3. What survives

1. **No low embedding degree:** All 32 divisors `d` of `790328` satisfy
   `p^d != 1 (mod n)`, so `k` cannot be `<= 10^6`. Using trial division to `10^7`
   alone, the corrected lower bound is `k > 197582 * 10^7 = 1.97582 * 10^12`
   (embedding field `> 1.03 * 10^15` bits, 4x smaller than `GRV-061423`'s
   `7.9 * 10^12` / `4 * 10^15` bits). Using explicit cofactor primes `q_1 =
   1458105463` (verified prime by exact trial division up to `38185`) and `q_2 =
   1647781915921980690468599` dividing `C_502`, both satisfy `p^((n-1)/q_i) != 1
   (mod n)`, proving:
   - `M_1 = 197582 * 1458105463 = 288,095,393,590,466` (`~2.88 * 10^14`) divides `k`,
   - `M_2 = M_1 * 1647781915921980690468599 = 474,718,379,618,795,181,125,750,633,442,638,777,134` (`~4.75 * 10^38`) divides `k`.
2. **Cheon auxiliary-input costs:** Against expected Pollard rho
   `sqrt(pi * n / 4) = 2^260.325748`, Cheon costs `sqrt(n/790328) + sqrt(790328)
   = 2^250.703954` (`9.62` bits) and `sqrt(n/450) + 450 = 2^256.093109` (`4.23`
   bits) reproduce cleanly and remain unaffected by `v_2(k)`.
