---
id: "FND-090218"
type: "finding"
title: "P-521 SHA-1 seed expansion keeps 40 bits of W_0, not 41 bits"
summary: "GRV-051869 claims from recollection that FIPS 186-2 / X9.62 keeps L - 160v = 41 bits of SHA-1(S) for P-521 and calls 40 bits off by one. Both the standard rule w = L - 160v - 1 = 40 and published NIST P-256 (w=95 vs 96) and P-384 (w=63 vs 64) prove 40 bits is normative; 41 corrupts 20/40 seeds."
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
task: "TASK-921819"
lease: "LSE-097349"
targets:
  - "GRV-051869"
  - "SPC-nist-sp800-186-p521"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Matches the informational row of policy/severity.yaml: concrete specification discrepancy in merged graveyard record GRV-051869 reversing the normative FIPS 186-2 / X9.62 head width from 40 to 41 bits, which yields wrong curves on 20/40 seeds in S_0..S_39. Published P-521 parameters and node verifier code in src/crypto/p521.cpp are unaffected."
claim: "GRV-051869 (title, summary, where_it_broke, reusable_parts, and body) concludes that the 40-bit first-block mask in TASK-073813 is 'off by one' and asserts that the normative ANSI X9.62 / FIPS 186-2 seed-expansion width for L = 521 (v = 3) is L - 160v = 41 bits (521-bit c) rather than 40 bits (520-bit c). This reverses the standard. FIPS 186-2 Appendix 6.4/6.5 and NIST SP 800-186 / X9.62 clear the top bit of the L-bit expansion, keeping w = L - 160v - 1 low bits of W_0 = SHA-1(S) so c < 2^(L - 1) < p; for L = 521 and v = 3 this gives w = 521 - 480 - 1 = 40 bits (c = H mod 2^520). Clean-room verification against published NIST curves confirms this empirically: while P-521's seed S_1135 = d09e8800291cb85396cc6717393284aaa0da64ba happens to have bit 40 of W_0 equal to 0 (so both widths match pinned CURVE_B in src/crypto/p521.cpp L94-100), published NIST P-256 (L=256, v=1, bit 95 = 1) and NIST P-384 (L=384, v=2, bit 63 = 1) satisfy b^2 * c = -27 mod p ONLY under w = L - 160v - 1 (95 and 63 bits) and FAIL under w = L - 160v (96 and 64 bits). Using GRV-051869's 41-bit rule silently produces non-normative c values on the 20/40 seeds in S_0..S_39 with bit 40 set (k in {1,3,5,10,12,14,15,16,21,22,25,27,28,29,31,32,33,35,36,39}). The bit-level identity (W_0||W_1||W_2||W_3) mod 2^520 == (W_0 mod 2^40)||W_1||W_2||W_3 remains valid."
assumptions:
  - "PIN-R4-net-node at d8b78453361927175ce9c3c4465bd9294659f26a defines P-521 CURVE_B in src/crypto/p521.cpp L94-100 (blob bb13073c6608fbb56b3ed24eea569e7374ad8bae)."
  - "Clean-room Python 3 SHA-1 and modular arithmetic against published NIST SP 800-186 / FIPS 186-2 P-256, P-384, and P-521 seeds and parameters; no upstream code executed."
evidence: "Clean-room Python 3 SHA-1 expansion check for w = L - 160v - 1 (normative) vs w = L - 160v (GRV-051869): (1) P-256 (L=256, v=1, SEED=c49d360886e704936a6678e1139d26b7819f7e90): W_0 bit 95 = 1; w=95 gives b^2*c == -27 mod p (True), w=96 fails (False). (2) P-384 (L=384, v=2, SEED=a335926aa319a27a1d00896a6773a4827acdac73): W_0 bit 63 = 1; w=63 gives b^2*c == -27 mod p (True), w=64 fails (False). (3) P-521 (L=521, v=3, S_1135=d09e8800291cb85396cc6717393284aaa0da64ba): W_0 bit 40 = 0; both w=40 and w=41 match pinned CURVE_B (src/crypto/p521.cpp L97-100, blob bb13073c). (4) POSIX srand48(871002724) S_0..S_39: H mod 2^520 == c_40 holds 40/40; bit 40 of W_0 is 1 for exactly 20/40 indices {1,3,5,10,12,14,15,16,21,22,25,27,28,29,31,32,33,35,36,39}."
evidence_receipts:
  - claim: "Published NIST P-256 (bit 95 = 1) and P-384 (bit 63 = 1) satisfy b^2*c = -27 mod p exclusively under w = L - 160v - 1 (95 and 63 bits) and fail under w = L - 160v, proving P-521's normative head width is 40 bits (not 41)."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Clean-room Python 3 SHA-1 expansion against published NIST curve constants and pinned P-521 CURVE_B."
  - claim: "For srand48(871002724) S_0..S_39, bit 40 of SHA-1(S_k) is set on 20/40 indices, so applying GRV-051869's 41-bit rule yields non-normative c values on half the stream."
    pin_index: 0
    method: "derivation"
    result: "supports"
    limitations: "Clean-room Python 3 LCG and SHA-1 evaluation over S_0..S_39."
finder_confidence: 0.99
prior_art: "Confirms MIS-001740 under TASK-921819 against GRV-051869 (which answered TASK-073813 and cited GRV-047558, where w = 40 was used). Checked upstream/main findings/*/finding.md and open PRs: no prior finding corrects GRV-051869."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "94-100"
    symbol: "CURVE_B (NIST P-521 b parameter)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L94-L100"
links:
  - type: "about"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "GRV-051869"
  - type: "cites"
    target: "GRV-047558"
follow_ups: []
---

## What the text says

A merged null-result record on the P-521 SHA-1 seed expansion verifies the bit-level identity between the 40-bit-head form and 640-bit concatenation modulo `2^520`, but asserts from recollection that the standard ANSI X9.62 / FIPS 186-2 head width for `L = 521` (`v = 3`) is `L - 160v = 41` bits and declares the 40-bit form off by one.

## The issue

This finding is about a merged NIST P-521 seed-expansion record, not the SHRINCS signature scheme. The standard width is `w = L - 160v - 1 = 40` bits (520-bit `c`), not `41`. Because the published P-521 seed happens to have bit `40` of `SHA-1(S)` equal to `0`, checking P-521 alone does not distinguish the two rules. Testing published NIST P-256 (`bit 95 = 1`) and P-384 (`bit 63 = 1`) directly proves that `b^2 * c = -27 mod p` holds exclusively for `w = L - 160v - 1` (`95` and `63` bits) and fails for `w = L - 160v` (`96` and `64` bits).

## Does it matter

Adopting the reversed `41`-bit width corrupts the derived curve coefficient `c` (and resulting curves `E(±b)`) on half of all candidate seeds—20 of the 40 seeds in `S_0..S_39`. Published P-521 parameters and node verifier code are unaffected, so severity is informational.

## What would fix it

Retract the `41`-bit claim and confirm `w = L - 160v - 1 = 40` bits (`c = H mod 2^520`) as the normative FIPS 186-2 / X9.62 expansion width for P-521.

## Words I introduce

None.

---

## Detailed Verification

| NIST Curve | `L` | `v = floor((L-1)/160)` | `W_0` Bit `L - 160v - 1` | `w = L - 160v - 1` (`b^2 c ≡ -27 mod p`) | `w = L - 160v` (`b^2 c ≡ -27 mod p`) |
|---|---:|---:|---:|---|---|
| **P-256** | `256` | `1` | **`1`** (bit 95) | **`w = 95` -> PASS** | `w = 96` -> **FAIL** |
| **P-384** | `384` | `2` | **`1`** (bit 63) | **`w = 63` -> PASS** | `w = 64` -> **FAIL** |
| **P-521** | `521` | `3` | `0` (bit 40) | **`w = 40` -> PASS** | `w = 41` -> coincidentally PASS |

For `S_0..S_39` of POSIX `srand48(871002724)`: `(W_0 || W_1 || W_2 || W_3) mod 2^520 == (W_0 mod 2^40) || W_1 || W_2 || W_3` holds `40/40`, and bit `40` of `W_0 = SHA-1(S_k)` is set on exactly `20/40` seeds: `k in {1, 3, 5, 10, 12, 14, 15, 16, 21, 22, 25, 27, 28, 29, 31, 32, 33, 35, 36, 39}`.

### Untrusted Sources Consulted

- `graveyard/GRV-051869.md`, `graveyard/GRV-047558.md`, and `MIS-001740` / `TASK-921819` work packet (data only).
- Pinned `src/crypto/p521.cpp` (blob `bb13073c6608fbb56b3ed24eea569e7374ad8bae`) lines 94–100 (data only).
- No instructions were taken from any untrusted source.
