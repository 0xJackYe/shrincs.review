---
id: "FND-092124"
type: "finding"
title: "S_1040..S_1079 screen wrongly eliminates S_1056 negative twist: 4 survivors, not 3"
summary: "GRV-061021 claims 2/3-torsion eliminates 19/22 negative twists in S_1040..S_1079, ruling out S_1056 via deg-4 psi_3 and leaving 3 survivors. Since p=2^521-1=1 (mod 3), #E(+b)+#E(-b)=1 (mod 3): S_1056's 3-torsion lies solely on E(+b), leaving 4 -b survivors."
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
task: "TASK-922192"
lease: "LSE-099902"
finding_type: "discrepancy"
claim: >-
  GRV-061021 (title L5, summary L6, where_it_broke L34-36, body L70 and L74)
  claims that across the 22 Euler-valid P-521 candidates in S_1040..S_1079 over
  p = 2^521 - 1 (pinned curve family y^2 = x^3 - 3x + b at PIN-R4-net-node
  src/crypto/p521.cpp L94-112 and doc/p2mr-pqc.md L167-178), rational 2- and
  3-torsion eliminates 19/22 negative-root twists E(-b_k) — specifically
  claiming 3-torsion eliminates k = 1042, 1056, 1073, and 1078 because 1042 and
  1056 have degree-4 gcd(psi_3, x^p - x) ("full 3-torsion splitting across
  twists") — leaving only 3 surviving -b_k twists (1062, 1070, 1076). That
  elimination of k = 1056 on E(-b) is algebraically impossible and numerically
  false. Because p = 2^521 - 1 = 1 (mod 3), the twist sum satisfies
  #E(+b) + #E(-b) = 2p + 2 = 1 (mod 3), so 3 cannot divide both twists; all 4
  rational x-roots of psi_3 cannot split between E(+b) and E(-b). Clean-room
  Cantor-Zassenhaus root finding on S_1056 confirms no rational 2-torsion on
  either sign, all 4 F_p-roots of psi_3 give quadratic-residue y^2 on E(+b)
  (verified explicit order-3 point P on E(+b_1056) with 3P = O, proving
  3 | #E(+b_1056)), and 0 of the 4 roots give a square y^2 on E(-b_1056)
  (#E(-b_1056) = 1 mod 3). Therefore only 18/22 negative twists are eliminated
  by 2/3-torsion (15 by 2-torsion + 3 by 3-torsion: 1042, 1073, 1078), leaving
  4 survivors (1056, 1062, 1070, 1076). No defect in pinned secp521r1 code is
  claimed.
targets:
  - "SPC-nist-sp800-186-p521"
  - "CON-ecc-primitives-p521-vs-decaf448"
claimed_severity: "informational"
severity_argument: >-
  Matches the informational row of policy/severity.yaml: algebraic and census
  error in a null-result graveyard record (misclassifying S_1056's deg-4 psi_3
  as eliminating both twists despite #E(+b)+#E(-b)=1 mod 3), with no defect in
  pinned secp521r1 node code.
assumptions:
  - "Pinned curve family y^2 = x^3 - 3x + b over p = 2^521 - 1 (p = 1 mod 3, p = 3 mod 4) at PIN-R4-net-node src/crypto/p521.cpp L94-112 (blob bb13073c6608fbb56b3ed24eea569e7374ad8bae) and doc/p2mr-pqc.md L167-178 (blob 3b020bd70810c933a4b8315e2915e1bd0ffa10ea)."
  - "POSIX srand48(871002724) advance-first top-byte stream and FIPS 186-2 App. 6.4 / SP 800-186 App. C.3.1 40-bit SHA-1 expansion anchored at S_1135 -> CURVE_B."
  - "Clean-room Python 3 stdlib polynomial arithmetic and Cantor-Zassenhaus root finding; no contributor or upstream code executed."
evidence: >-
  Clean-room Python 3 replay over S_1040..S_1079 (anchored at S_1135 -> CURVE_B)
  reproduces the 22 Euler-valid seeds, 15 with rational 2-torsion on both signs,
  and 7 odd-order seeds [1042, 1056, 1062, 1070, 1073, 1076, 1078]. Factoring
  gcd(psi_3, x^p - x) and checking Legendre(r^3 - 3r +/- b, p) on all roots
  gives: k=1042 (0 roots square on +b, 4 on -b -> +b survives, -b eliminated);
  k=1056 (4 roots square on +b, 0 on -b -> +b eliminated, -b survives);
  k=1062, 1076 (1 on +b, 0 on -b -> -b survives); k=1073, 1078 (0 on +b, 1 on
  -b -> +b survives); k=1070 (0 on both -> both survive). Concrete witness at
  k=1056: S_1056 = ae1d292970db27a1be1f9fe97aa20a6f1ab15e68, b_1056 =
  0x1052201ad9bca6fe7038bfef88a96117b87a14dc77e3b8545b19c5c0277a0520ea644a72a622e90f5b78d9b44e2ae306b5937c45a9213eb1f3580dd41cad0cc58a2;
  P = (0x6a8f6f0d0133fafa4b6e7cb499ee726bba0eda1d4d02564cdacc75fcd811857b8056b6bc8d5e8b783dde77dc5a2e788a2b850e4259f79e6e316a93acd7c8b69849,
  0x1837c9fce1bd4491949183f5197267e28f2bcee557fcd019869ec72e19a830d3c6ff86f7a8b706a4f86c1922754b74f8c384bd4d8df8d7d1180826a68f255ede61f)
  lies on E(+b_1056) and satisfies 2P = (x, -y) and 3P = O directly, proving
  3 | #E(+b_1056) and therefore #E(-b_1056) = 2p + 2 - #E(+b_1056) = 1 (mod 3).
  Thus 18/22 -b_k candidates are eliminated and 4 survive: [1056, 1062, 1070, 1076].
evidence_receipts:
  - claim: "Pinned secp521r1 uses p = 2^521 - 1 = 1 (mod 3) and a = -3, so #E(+b) + #E(-b) = 2p + 2 = 1 (mod 3) cannot be divisible by 3 on both twists."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Confirms curve prime and equation at commit d8b78453361927175ce9c3c4465bd9294659f26a."
  - claim: "Across S_1040..S_1079, S_1056 has all 4 psi_3 rational points on E(+b) and 0 on E(-b), leaving 4 -b_k survivors ([1056, 1062, 1070, 1076]) rather than 3."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Determines rational 2- and 3-torsion exactly; does not claim E(-b_1056) has prime order (which requires SEA point counting)."
finder_confidence: 0.99
prior_art: >-
  Confirms MIS-001834 under TASK-922192 against GRV-061021. Checked git grep on
  upstream/main merged findings and open GitHub PRs for GRV-061021, MIS-001834,
  and TASK-922192: zero prior findings.
pins:
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "94-112"
    symbol: "secp521r1 p = 2^521 - 1, a = -3, CURVE_B, CURVE_N"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L94-L112"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "167-178"
    symbol: "P-521 Schnorr parameters"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L167-L178"
links:
  - type: "about"
    target: "SPC-nist-sp800-186-p521"
  - type: "about"
    target: "CON-ecc-primitives-p521-vs-decaf448"
  - type: "cites"
    target: "GRV-061021"
    note: "Subject null-result record that wrongly eliminates E(-b_1056) via degree-4 psi_3 and reports 19/22 eliminated and 3 survivors."
---

## What the text says

The S_1040..S_1079 torsion record (lines 5-6, 34-36, 70, 74) screens the 22
valid P-521 candidates over `p = 2^521 - 1` (`src/crypto/p521.cpp` L94-112,
`doc/p2mr-pqc.md` L167-178). After 15 seeds fall to 2-torsion, it claims
3-torsion rules out four negative twists (`1042, 1056, 1073, 1078`), leaving
19/22 eliminated and 3 survivors (`1062, 1070, 1076`).

## The issue

Candidate `S_1056` is wrongly eliminated on `E(-b)`. Because `p = 2^521 - 1 = 1
(mod 3)`, `#E(+b) + #E(-b) = 2p + 2 = 1 (mod 3)`, so 3 cannot divide both
twists. All four `psi_3` roots for `S_1056` yield rational order-3 points on
`E(+b)` and zero on `E(-b)`. Thus `E(-b_1056)` survives both filters, leaving
18/22 eliminated and 4 survivors (`1056, 1062, 1070, 1076`).

## Does it matter

No defect in pinned `secp521r1` code is involved, and this does not claim
`E(-b_1056)` is prime. However, the record's 19/22 elimination count, 3-seed
survivor set, and follow-up list omit an uneliminated candidate.

## What would fix it

Check `Legendre(r^3 - 3r - b, p)` on each `psi_3` root instead of treating
degree-4 gcds as eliminating both twists, updating the count to 18/22 and the
survivors to `{1056, 1062, 1070, 1076}`.

## Words I introduce

- **Twist sum mod 3**: since `p = 2^521 - 1 = 1 (mod 3)` and `p = 3 (mod 4)`,
  `E(-b)` is the quadratic twist of `E(+b)` with `#E(+b) + #E(-b) = 2p + 2 = 1
  (mod 3)`. Thus at most one of `#E(+b)` and `#E(-b)` can be divisible by 3.

## Detailed verification over S_1040..S_1079

Clean-room Python 3 replay of POSIX `srand48(871002724)` (anchored at `S_1135
-> CURVE_B`) over `k in [1040, 1079]` reproduces all 22 Euler-valid seeds, 15
with rational 2-torsion on both signs, and 7 odd-order seeds:

| Seed `k` | `deg(gcd_2)` | `deg(gcd_3)` | Rational 3-torsion `x` on `E(+b)` | Rational 3-torsion `x` on `E(-b)` | `-b` status after 2/3-torsion |
| --- | ---: | ---: | ---: | ---: | --- |
| `1042` | 0 | 4 | 0 | 4 | Eliminated (`3 | #E(-b)`) |
| `1056` | 0 | 4 | **4** | **0** | **Survives** (`#E(-b) = 1 mod 3`) |
| `1062` | 0 | 1 | 1 | 0 | Survives |
| `1070` | 0 | 0 | 0 | 0 | Survives |
| `1073` | 0 | 1 | 0 | 1 | Eliminated (`3 | #E(-b)`) |
| `1076` | 0 | 1 | 1 | 0 | Survives |
| `1078` | 0 | 1 | 0 | 1 | Eliminated (`3 | #E(-b)`) |

Summary for `GRV-061021`:
- Claimed `-b_k` eliminated by 2/3-torsion: `19/22` (`3` survivors: `1062, 1070, 1076`).
- Verified `-b_k` eliminated by 2/3-torsion: **`18/22`** (`15` by 2-torsion + `3` by 3-torsion: `1042, 1073, 1078`), leaving **`4` survivors**: `[1056, 1062, 1070, 1076]`.

### Concrete witness (`S_1056`, `+b`)

- `S_1056 = ae1d292970db27a1be1f9fe97aa20a6f1ab15e68`
- `b_1056 = 0x1052201ad9bca6fe7038bfef88a96117b87a14dc77e3b8545b19c5c0277a0520ea644a72a622e90f5b78d9b44e2ae306b5937c45a9213eb1f3580dd41cad0cc58a2`
- `x_0 = 0x6a8f6f0d0133fafa4b6e7cb499ee726bba0eda1d4d02564cdacc75fcd811857b8056b6bc8d5e8b783dde77dc5a2e788a2b850e4259f79e6e316a93acd7c8b69849`
- `y_0 = 0x1837c9fce1bd4491949183f5197267e28f2bcee557fcd019869ec72e19a830d3c6ff86f7a8b706a4f86c1922754b74f8c384bd4d8df8d7d1180826a68f255ede61f`

Direct group-law arithmetic on `E(+b_1056)` confirms `y_0^2 = x_0^3 - 3x_0 +
b_1056 (mod p)`, `2P = (x_0, -y_0)`, and `3P = O`. Hence `3 | #E(+b_1056)` and
`#E(-b_1056) = 2p + 2 - #E(+b_1056) = 1 (mod 3)`, so `E(-b_1056)` has no
rational 3-torsion.
