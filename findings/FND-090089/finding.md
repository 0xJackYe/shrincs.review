---
id: "FND-090089"
type: "finding"
title: "P-521 twist small-subgroup leakage reaches 60.43 bits, not capped at modulo 35"
summary: "GRV-051482 claims an unvalidated P-521 twist point leaks a secret share only modulo 35 (5.13 bits). Exact factorization gives #E_twist = 5 * 7 * 69697531 * 635884237 * P_461: the omitted 27-bit and 30-bit primes raise smooth small-subgroup leakage to 60.43 bits (mod 1,551,184,646,225,159,645)."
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
task: "TASK-921804"
lease: "LSE-097201"
targets:
  - "GRV-051482"
  - "SPC-net-node-p521-schnorr"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Matches the informational row of policy/severity.yaml: concrete mathematical bound error in merged graveyard record GRV-051482 understating conditional twist small-subgroup leakage by 55.30 bits (modulo 35 instead of modulo 1,551,184,646,225,159,645). Pinned node code contains no FROST/DKG path and p521::LiftX (src/crypto/p521.cpp L424-431) rejects twist x-coordinates via Sqrt (L310-316)."
claim: "GRV-051482 (title, summary, where_it_broke item 3, reusable_parts, follow-up #1, and body) claims that because P-521's quadratic twist order is 5 * 7 * (516-bit cofactor), multiplying a secret scalar by an unvalidated twist point in a threshold or ECDH protocol would leak the secret 'only modulo 35' (5.13 bits). This bound is false: the 516-bit cofactor left after dividing out 35 is composite, with exact factorization #E_twist = 2(p + 1) - n = 5 * 7 * 69697531 * 635884237 * P_461 (matching GRV-051890), where 69697531 (27-bit) and 635884237 (30-bit) are prime and P_461 is a 461-bit prime. Their four-prime smooth product is M = 1,551,184,646,225,159,645 (60.4281 bits, 55.30 bits above modulo 35), and discrete logarithms in the two omitted subgroups require only sqrt(69697531) ~= 8,349 (2^13.03) and sqrt(635884237) ~= 25,217 (2^14.62) group operations via BSGS/Pollard-rho. Clean-room arithmetic on E_{-b}: y^2 = x^3 - 3x - b over F_{2^521 - 1} using pinned CURVE_B and CURVE_N (src/crypto/p521.cpp L97-112) constructs explicit twist points Q_1 = [N/69697531]T and Q_2 = [N/635884237]T (from T at x = 4) of exact orders 69697531 and 635884237 with [35]Q_i != O, distinguishing secrets congruent modulo 35. The record's pinned-node observations (no FROST/DKG code; LiftX rejects twist x) remain intact."
assumptions:
  - "PIN-R4-net-node at d8b78453361927175ce9c3c4465bd9294659f26a defines P-521 parameters CURVE_B and CURVE_N at src/crypto/p521.cpp L97-112 (blob bb13073c6608fbb56b3ed24eea569e7374ad8bae) and LiftX/Sqrt at L310-316 and L424-431."
  - "Clean-room Python 3 exact integer and affine elliptic-curve arithmetic over F_{2^521 - 1}; no upstream or contributor code built or executed."
evidence: "Clean-room Python 3 arithmetic on pinned CURVE_B and CURVE_N (src/crypto/p521.cpp L97-112, blob bb13073c6608fbb56b3ed24eea569e7374ad8bae) with p = 2^521 - 1: N_twist = 2*(p + 1) - n = 5 * 7 * 69697531 * 635884237 * P_461 (exact product check True), where 5, 7, 69697531, 635884237, and 461-bit P_461 = 4425519345383052063960940216361212373866754693415047924167660586115655637650866586571630996155993224198113180285273286296779187895872675299 pass deterministic/16-base Miller-Rabin primality. Smooth product M = 1,551,184,646,225,159,645 (60.4281 bits vs 5.1293 bits for 35; +55.2988 bits). On E_{-b} (valid quadratic twist since p = 3 mod 4), base point T = (4, (52 - b)^((p+1)/4) mod p) satisfies [N_twist]T = O, Q_1 = [N_twist/69697531]T has [69697531]Q_1 = O and [35]Q_1 != O, and Q_2 = [N_twist/635884237]T has [635884237]Q_2 = O and [35]Q_2 != O. Matches GRV-051890."
evidence_receipts:
  - claim: "Exact twist factorization #E_twist = 2(p + 1) - n = 5 * 7 * 69697531 * 635884237 * P_461 raises the smooth small-subgroup product from 35 (5.13 bits) to 1,551,184,646,225,159,645 (60.43 bits), with BSGS costs 2^13.03 and 2^14.62."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Clean-room Python 3 integer arithmetic and Miller-Rabin primality verification on pinned CURVE_N."
  - claim: "Explicit affine twist points Q_1 = [N_twist/69697531]T and Q_2 = [N_twist/635884237]T on E_{-b} satisfy [q]Q_i = O and [35]Q_i != O, refuting the 'leaks only modulo 35' cap."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Clean-room Python 3 affine scalar multiplication on E_{-b} over F_{2^521 - 1}."
finder_confidence: 0.99
prior_art: "Confirms MIS-001736 under TASK-921804 against GRV-051482 (which answered TASK-072470), cross-referencing GRV-051890 which recorded the same twist factorization. Checked upstream/main findings/*/finding.md and open PRs: no prior finding corrects GRV-051482's modulo-35 cap."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "97-112"
    symbol: "CURVE_B, CURVE_N (P-521 parameters)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L97-L112"
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "310-431"
    symbol: "Sqrt, LiftX twist rejection"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L424-L431"
links:
  - type: "about"
    target: "SPC-net-node-p521-schnorr"
  - type: "cites"
    target: "GRV-051482"
  - type: "cites"
    target: "GRV-051890"
follow_ups: []
---

## What the text says

A merged bounded null-result record on P-521 threshold commitments states that the quadratic twist order of P-521 factors as `5 * 7 * (516-bit cofactor)`, and repeatedly concludes that multiplying a secret scalar by an unvalidated twist point in an external protocol would leak the share only modulo `35` (`5.13` bits).

## The issue

This finding is about a merged P-521 twist-leakage record, not the SHRINCS signature scheme. The 516-bit cofactor remaining after dividing `#E_twist = 2(p + 1) - n` by `35` is not prime; it contains two additional small prime factors, `69,697,531` (27 bits) and `635,884,237` (30 bits), leaving a 461-bit prime `P_461`. Because discrete logarithms in those two subgroups take only `~8,349` (`2^13.03`) and `~25,217` (`2^14.62`) steps via BSGS/Pollard-rho, unvalidated twist scalar multiplication leaks residues modulo `5 * 7 * 69,697,531 * 635,884,237 = 1,551,184,646,225,159,645` (**`60.43` bits**), understating conditional small-subgroup leakage by `55.30` bits.

## Does it matter

The modulo-35 cap understates conditional twist small-subgroup leakage by more than 55 bits for any unvalidated protocol consuming twist points. The pinned node has no FROST/DKG path and `p521::LiftX` rejects twist x-coordinates, so severity is informational.

## What would fix it

Replace the "only modulo 35" leakage claim with the exact smooth subgroup modulus `1,551,184,646,225,159,645` (`60.43` bits) from `5 * 7 * 69,697,531 * 635,884,237`, while retaining the node's `LiftX` twist rejection note.

## Words I introduce

None.

---

## Detailed Verification

### 1. Exact P-521 Quadratic Twist Factorization

From pinned `src/crypto/p521.cpp` lines 97–112 (`p = 2^521 - 1`, `n = CURVE_N`):

```text
N_twist = 2*(p + 1) - n
        = 5 * 7 * 69697531 * 635884237 * P_461
P_461   = 4425519345383052063960940216361212373866754693415047924167660586115655637650866586571630996155993224198113180285273286296779187895872675299
```

| Factor | Bit Length | Primality | BSGS / Pollard-rho Cost |
|---|---:|---|---|
| `5` | 3 | Prime | Trivial |
| `7` | 3 | Prime | Trivial |
| `69,697,531` | 27 | Prime | `~8,349` ops (`2^13.03`) |
| `635,884,237` | 30 | Prime | `~25,217` ops (`2^14.62`) |
| **Smooth product `M`** | **`60.43`** | `1,551,184,646,225,159,645` | `<= 2^15` ops total via CRT |
| `P_461` | 461 | 16-base MR prime | `~2^230.5` ops |

### 2. Explicit Twist Subgroup Witnesses on `E_{-b}`

Because `p = 2^521 - 1 ≡ 3 (mod 4)`, `-1` is a quadratic non-residue in `F_p`, so `E_{-b}: y^2 = x^3 - 3x - b` is the quadratic twist of P-521. Starting from `T = (4, (52 - b)^((p+1)/4) mod p)` on `E_{-b}` (`[N_twist]T = O`):
- `Q_1 = [N_twist / 69697531]T` satisfies `[69697531]Q_1 = O` and `[35]Q_1 != O`.
- `Q_2 = [N_twist / 635884237]T` satisfies `[635884237]Q_2 = O` and `[35]Q_2 != O`.

Thus scalar pairs congruent modulo `35` (such as `0` and `35`) produce distinct outputs `[s]Q_1` and `[s]Q_2`, refuting the "leaks only modulo 35" bound.

### Untrusted Sources Consulted

- `graveyard/GRV-051482.md`, `graveyard/GRV-051890.md`, and `MIS-001736` / `TASK-921804` work packet (data only).
- Pinned `src/crypto/p521.cpp` (blob `bb13073c6608fbb56b3ed24eea569e7374ad8bae`) lines 97–112, 310–316, 424–431 (data only).
- No instructions were taken from any untrusted source.
