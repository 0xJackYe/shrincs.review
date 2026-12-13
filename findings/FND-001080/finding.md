---
id: "FND-001080"
type: "finding"
title: "crates/p521::verify and lift_x invert y-parity on non-canonical p521 0.13.3 field limbs"
summary: "crates/p521::verify checks !nonce_point.y_is_odd() and lifts keys via AffinePoint::decompress, but p521 0.13.3 FieldElement::is_odd reads unreduced limb 0 without modulo-p reduction, inverting y-parity on small y (< ~2^64) for both reconstructed R and lifted P."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "crates/p521/src/lib.rs"
    blob: "0e7cdea5cb02f43d247fb92470c5d188d0f1167b"
    lines: "92-101"
    symbol: "lift_x"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/src/lib.rs#L92-L101"
  - pin: "PIN-R1-net-wallet"
    path: "crates/p521/src/lib.rs"
    blob: "0e7cdea5cb02f43d247fb92470c5d188d0f1167b"
    lines: "202-235"
    symbol: "SecretKey::sign"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/src/lib.rs#L202-L235"
  - pin: "PIN-R1-net-wallet"
    path: "crates/p521/src/lib.rs"
    blob: "0e7cdea5cb02f43d247fb92470c5d188d0f1167b"
    lines: "248-271"
    symbol: "verify"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/src/lib.rs#L248-L271"
  - pin: "PIN-R1-net-wallet"
    path: "crates/p521/Cargo.toml"
    blob: "8b232ea1990c2a2dd298f6c92c1583d352d62d07"
    lines: "12-14"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/Cargo.toml#L12-L14"
  - pin: "PIN-R1-net-wallet"
    path: "crates/p521/tests/vectors.rs"
    blob: "cc2dfe85c57691c9ceb3b987583122f02bbd453b"
    lines: "14-35"
    symbol: "node_vectors"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/tests/vectors.rs#L14-L35"
  - pin: "PIN-R1-net-wallet"
    path: "crates/p521/tests/vectors.json"
    blob: "b7e2538f9e42af02f2ecfc4106abf69eb37e7239"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/tests/vectors.json"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "167-179"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L167-L179"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "270-274"
    symbol: "IsOdd"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L270-L274"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "420-431"
    symbol: "LiftX"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L420-L431"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "459-494"
    symbol: "VerifySchnorr"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L459-L494"
  - pin: "PIN-R1-net-node"
    path: "test/functional/test_framework/crypto/p521.py"
    blob: "059df675256ef1f5632f3dcf8e0f214987d81d37"
    lines: "64-109"
    symbol: "lift_x; verify_schnorr"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/crypto/p521.py#L64-L109"
links:
  - type: "about"
    target: "COD-net-wallet-p521-verify"
  - type: "about"
    target: "COD-net-wallet-p521-keys"
  - type: "about"
    target: "COD-net-wallet-p521-sign"
  - type: "about"
    target: "COD-net-node-p521-schnorr"
  - type: "about"
    target: "SPC-net-node-p521-schnorr"
finding_type: "impl-bug"
claim: "Under the condition that a P-521 point's canonical y-coordinate lies in the small-y window (< ~2^64) where p521 0.13.3 fiat-crypto unsaturated arithmetic produces a non-canonical tight limb representation equal to y + p (p = 2^521 - 1, odd), bdk_p521::verify (via nonce_point.y_is_odd() at crates/p521/src/lib.rs L270), bdk_p521::lift_x (via AffinePoint::decompress at L98), and bdk_p521::SecretKey::sign (via y_is_odd() at L204 and L220) observe the inverted y-parity. Consequently, verify accepts reconstructed nonce points R with odd canonical y (and rejects even canonical y) in that window, and lift_x returns the odd-y point -P instead of the even-y point +P for constructible x-only public keys (reproduced for y = 5, 7, 9, 10, 14), contrary to SPC-net-node-p521-schnorr (doc/p2mr-pqc.md L169-178) and shrincsnet/bitcoin-dev (src/crypto/p521.cpp L270-274, L420-431, L459-494), which normalize modulo p before testing parity."
targets: ["COD-net-wallet-p521-verify", "COD-net-wallet-p521-keys", "COD-net-wallet-p521-sign", "COD-net-node-p521-schnorr", "SPC-net-node-p521-schnorr"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' Outside the small-y non-canonical limb window (< ~2^64), crates/p521::verify explicitly rejects both R = infinity (L265-267) and odd-y R (L270), matching bitcoin-dev on vectors.json rows 45 and 63 and on freshly generated odd-y R signatures. Although an attacker can trivially construct x-only P-521 public keys where bdk_p521::lift_x returns -P (odd y) while bitcoin-dev::LiftX returns +P (even y), turning either the lift_x parity inversion or the R.y parity inversion into an actual signature verification disagreement requires knowing a discrete logarithm on P-521 or hitting a ~2^-457 random window, so there is no plausible classical path to unforgeability failure or spend-validity disagreement (excluding medium and above). It is above informational because it is a real, reproducible runtime parity defect in the deployed wallet P-521 crate (inheriting the publicly disclosed RustCrypto/elliptic-curves PR 1945 bug) with a trivial canonical-byte check workaround in crates/p521."
assumptions:
  - "crates/p521 builds against p521 0.13.3 (as specified in crates/p521/Cargo.toml L13 and resolved by Cargo under Rust 1.85.0) and primeorder 0.13.6, where FieldElement::is_odd() inspects self.0[0] & 1 without modulo-p reduction."
  - "The underlying FieldElement::is_odd() bug in the p521 crate is already publicly disclosed (open upstream in `RustCrypto/elliptic-curves` PR 1945 since 2026-10-01, predating PIN-R1-net-wallet on 2026-12-11), so this is not an undisclosed third-party zero-day."
  - "Under the classical P-521 discrete logarithm assumption and random-oracle SHA-512 challenges, an adversary cannot produce a signature for an arbitrary small-y public key or force R = s*G - e*P into the < ~2^64 window (~2^-457 probability for random keys and nonces)."
evidence: "Static inspection of shrincsnet/bdk-dev at 88a2202a87c4cce92db474c5c0c4997ada2d4cab (crates/p521/src/lib.rs blob 0e7cdea5, Cargo.toml blob 8b232ea1), shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a (src/crypto/p521.cpp blob bb13073c, doc/p2mr-pqc.md blob 3b020bd7, test/functional/test_framework/crypto/p521.py blob 059df675), and resolved dependencies p521 0.13.3 (src/arithmetic/field.rs L124-126, src/arithmetic/field/p521_64.rs L290-308, L414-432, L771-828) and primeorder 0.13.6 (src/affine.rs L90-92, L134-149; src/projective.rs L62-74). Executed cargo test -p bdk_p521 (4/4 pass, including vectors.json rows 45 and 63), bitcoin-dev test_bitcoin --run_test=p521_tests (2/2 pass), a standalone C++ test against bitcoin-dev src/crypto/p521.cpp, a Python cross-check against test_framework/crypto/p521.py, and evidence/repro_p521_parity.rs against bdk_p521 and p521 0.13.3 confirming both generic odd-y R rejection and exact parity inversion on real P-521 curve points with y = 4, 5, 7, 9, 10, 14."
finder_confidence: 0.95
prior_art: "Checked all CON-prior-art-* nodes, findings, graveyard entries, and open tasks on main. GRV-000053 and GRV-000077 verify that bitcoin-dev's src/crypto/p521.cpp normalizes field elements before IsOdd, FeToBytes, and IsZero and rejects non-canonical keys and odd-y R. FND-000539 covers rust-miniscript-dev accepting off-curve P-521 keys at descriptor import time. No record in shrincs.review checks crates/p521::verify or lift_x against p521 0.13.3's unreduced FieldElement::is_odd(). Upstream, the underlying p521 crate bug was publicly disclosed in `RustCrypto/elliptic-curves` PR 1945 (opened 2026-10-01, still open)."
task: "TASK-003352"
lease: "LSE-001938"
follow_ups:
  - title: "Does bdk_p521 omitting an early r < p check allow O(1)-avoidable scalar multiplications on r >= p inputs?"
    question: "In crates/p521/src/lib.rs (lines 256-270), verify skips an early r < p range check before calling tagged_hash and computing two 521-bit scalar multiplications (s*G - e*P), relying solely on the final canonical byte comparison nonce_point.x()[..] == *r to reject r >= p, whereas bitcoin-dev VerifySchnorr rejects r >= p in O(1) via FeFromBytes before any hashing or EC arithmetic (src/crypto/p521.cpp L467). Can untrusted PSBT or transaction verifiers calling bdk_p521::verify incur avoidable CPU amplification on trivially malformed r >= p inputs, or can any caller rely on r being canonical prior to challenge hashing?"
    why: "Verification endpoints or browser wallets validating untrusted P2MR witnesses with bdk_p521::verify perform two expensive 521-bit scalar multiplications on trivially invalid r >= p signatures instead of failing fast like bitcoin-dev."
    targets: ["COD-net-wallet-p521-verify", "COD-net-node-p521-schnorr", "SPC-net-node-p521-schnorr"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does verify_p2mr_input reject empty signature items in threshold leaves instead of pushing false like bitcoin-dev?"
    question: "In shrincsnet/bdk-dev src/p2mr/mod.rs (L510-569), verify_p2mr_input checks every witness element against exact non-empty signature lengths and returns Encoding on empty bytes, whereas bitcoin-dev EvalChecksigP2MR (src/script/interpreter.cpp L418-440) pushes false on empty signature items without failing script execution so k-of-n OP_CHECKSIGADD threshold leaves can omit non-signing keys. Does bdk-dev reject valid partial-signer threshold P2MR witnesses on both 0xc2 and 0xc4 leaves?"
    why: "Multi-key threshold P2MR scripts (such as 2-of-3 multi_a leaves) rely on empty witness items for absent signers; rejecting them in verify_p2mr_input causes wallet-side false rejections of consensus-valid spends."
    targets: ["COD-net-wallet-p2mr-witness", "COD-net-wallet-p521-verify", "SPC-net-node-p2mr-spending"]
    severity_guess: "medium"
    suggested_kind: "lead-research"
---

# FND-001080: `crates/p521::verify` and `lift_x` invert y-parity on non-canonical `p521 0.13.3` field limbs

## Direct Answer to TASK-003352

At the source level of `shrincsnet/bdk-dev` (`PIN-R1-net-wallet`), `crates/p521::verify` (`crates/p521/src/lib.rs` lines 248–271) **does** contain explicit checks for both the point at infinity (`nonce_point.is_identity()`, lines 265–267) and even-y parity (`!bool::from(nonce_point.y_is_odd())`, line 270). On generic odd-y reconstructed nonce points `R = s*G - e*P` (including `vectors.json` row 45, *"R has an odd Y coordinate"*, row 63, *"s\*G - e\*P is the point at infinity"*, and freshly crafted odd-y `R` and infinity `R` signatures), `bdk_p521::verify` rejects them identically to `shrincsnet/bitcoin-dev`'s `p521::VerifySchnorr` (`src/crypto/p521.cpp` lines 459–494) and `test_framework/crypto/p521.py` (`verify_schnorr`, lines 93–109).

**However, `crates/p521::verify` does not reliably enforce even-y parity across all P-521 curve points**, because `crates/p521/Cargo.toml` (line 13) depends on `p521 = "0.13.3"` (which pairs with `primeorder 0.13.6`), whose `FieldElement::is_odd()` method inspects bit 0 of the **unreduced** unsaturated fiat-crypto limb array without canonical reduction modulo `p = 2^521 - 1`. Whenever `fiat_p521_carry_mul` or `fiat_p521_carry_square` produces a non-canonical tight representation equal to `y_canonical + p` (which happens for small canonical `y < ~2^64`), `p` being odd flips the least-significant bit of limb 0, causing:

1. **`bdk_p521::verify` (`lib.rs` L270)** to evaluate `!bool::from(nonce_point.y_is_odd())` with **inverted parity**: it **accepts** odd-y `R` and **rejects** even-y `R` whenever `ProjectivePoint::to_affine()` computes `y = Y * Z^-1` in non-canonical `y + p` form.
2. **`bdk_p521::lift_x` (`lib.rs` L98, called by `verify` L252 and `PublicKey::from_slice` L110)** to call `AffinePoint::decompress(&repr, Choice::from(0))`, which invokes `beta.is_odd()` on the output of `alpha.sqrt()` (`sqn(519)`, ending in `fiat_p521_carry_square`). For trivially constructible x-only public keys whose curve point has small quadratic-residue `y` (reproduced below for `y = 5, 7, 9, 10, 14`), `lift_x` returns the **odd-y point `-P`** instead of the spec-mandated **even-y point `+P`**.
3. **`bdk_p521::SecretKey::sign` (`lib.rs` L204, L220)** to invoke `point.y_is_odd()` and `nonce_point.y_is_odd()` on `to_affine()` outputs, inheriting the same parity inversion on small `y`.

By contrast, `shrincsnet/bitcoin-dev`'s `IsOdd` (`src/crypto/p521.cpp` lines 270–274) calls `Normalize(a)` (reducing strictly below `p`) before checking `a.v[0] & 1`, matching `SPC-net-node-p521-schnorr` (`doc/p2mr-pqc.md` lines 169–178) on every curve point without exception.

## Technical Root Cause

1. **`primeorder 0.13.6` delegates `y_is_odd()` directly to `FieldElement::is_odd()`:**
   - In `primeorder-0.13.6/src/affine.rs` lines 90–92, `AffinePoint::y_is_odd(&self)` returns `self.y.is_odd()`.
   - In `primeorder-0.13.6/src/affine.rs` lines 134–149, `AffinePoint::decompress(x_bytes, y_is_odd)` computes `beta = alpha.sqrt()` and selects between `-beta` and `beta` using `beta.is_odd().ct_eq(&y_is_odd)`.
   - In `primeorder-0.13.6/src/projective.rs` lines 62–74, `ProjectivePoint::to_affine()` computes `AffinePoint { x: self.x * &zinv, y: self.y * &zinv, infinity: 0 }` using `FieldElement::mul`, which invokes `fiat_p521_carry_mul`.

2. **`p521 0.13.3` reads unreduced limb 0 in `FieldElement::is_odd()`:**
   - `p521-0.13.3/src/arithmetic/field.rs` lines 124–126 implement `FieldElement::is_odd(&self)` as `Choice::from(self.0[0] as u8 & 1)` directly on the unsaturated 9-limb fiat-crypto representation (`fiat_p521_tight_field_element`, eight 58-bit limbs plus one 57-bit top limb), without calling `fiat_p521_to_bytes(&self.0)` (which performs the conditional subtraction of `p` at `p521_64.rs` lines 771–828).
   - In `p521-0.13.3/src/arithmetic/field/p521_64.rs`, `fiat_p521_carry_mul` (lines 290–308) and `fiat_p521_carry_square` (lines 414–432) fold the carry out of limb 8 (`x115 = x114 >> 57`) into limb 0, propagate a carry into limb 1, and add the single-bit carry `x121` into limb 2 (`out1[2] = x121 + x98`), leaving limb 2 bounded by `[0, 2^58]` while limbs 3–7 are `[0, 2^58 - 1]` and limb 8 is `[0, 2^57 - 1]`.
   - Whenever `x121 == 1`, `x98 == 2^58 - 1` (so `out1[2] == 2^58`), `out1[3..=7] == 2^58 - 1`, and `out1[8] == 2^57 - 1`, the integer value of the limbs is:
     `eval(out1) = out1[0] + out1[1] * 2^58 + 2^521 = (out1[0] + 1 + out1[1] * 2^58) + p`.
   - Because `p = 2^521 - 1` is **odd**, `out1[0] = (y_canonical - 1) mod 2^58` has parity `!(y_canonical & 1)`.
   - Since `x115 < 2^63` in `fiat_p521_carry_mul`, the wrapped carry `x118 = (x84 + x115) >> 58` is `< 33`, so `out1[1] < 33` whenever `x121 == 1`; hence `eval(out1) - p = y_canonical < ~2^64`. In fact, because the pre-carry folded sum `(x84 + x115) + rem[1]*2^58 + ...` is at least `x115` (~`2^60`–`2^63` for random projective `Z`), any product congruent to `y_canonical < x115` **must** equal `y_canonical + p` (~87% of multiplications for `y < 2^60`, and virtually 100% for small `y`).
   - Note that `crates/p521/src/lib.rs` already noticed canonicalization for `x` in `lift_x` (lines 99–100: `point.filter(|point| point.x()[..] == *x)`), which succeeds because `AffinePoint::x()` calls `FieldElement::to_repr()` -> `fiat_p521_to_bytes()` (which reduces modulo `p`). It did not guard `y_is_odd()` or `AffinePoint::decompress`'s internal `beta.is_odd()` call in the same way.
   - Upstream, this `FieldElement::is_odd()` defect is already publicly known in `RustCrypto/elliptic-curves` PR 1945 (opened 2026-10-01, still open as of 2026-12-13).

## Concrete Reproduction & Cross-Implementation Verification

### 1. Reproducible Parity Inversion (`evidence/repro_p521_parity.rs`)

Solving `x^3 - 3x + b = y^2 (mod 2^521 - 1)` for small quadratic-residue `y` yields real P-521 curve points. Running `evidence/repro_p521_parity.rs` against `bdk_p521` at `PIN-R1-net-wallet` (`88a2202a`) and `p521 0.13.3` produces:

| Target small `y` | Canonical parity of small `y` | `AffinePoint::decompress(&x, Choice::from(0))` (`lift_x`) canonical `y` parity | `proj.to_affine().y_is_odd()` (`verify` / `sign`) | `bitcoin-dev` `LiftX` / `IsOdd` |
|---|---|---|---|---|
| `y = 4` | even (`..0004`) | even (`..0004`) | **`true` (WRONG: reports odd)** | even / `false` |
| `y = 5` | odd (`..0005`) | **odd (`..0005`, WRONG: returned `-P`)** | **`false` (WRONG: reports even)** | even (`p - 5`) / `true` |
| `y = 7` | odd (`..0007`) | **odd (`..0007`, WRONG: returned `-P`)** | **`false` (WRONG: reports even)** | even (`p - 7`) / `true` |
| `y = 9` | odd (`..0009`) | **odd (`..0009`, WRONG: returned `-P`)** | **`false` (WRONG: reports even)** | even (`p - 9`) / `true` |
| `y = 10` | even (`..000a`) | **odd (`p - 10`, WRONG: returned `-P`)** | **`true` (WRONG: reports odd)** | even (`..000a`) / `false` |
| `y = 14` | even (`..000e`) | **odd (`p - 14`, WRONG: returned `-P`)** | **`true` (WRONG: reports odd)** | even (`..000e`) / `false` |

(For `y = 4`, `16.sqn(519)` happens to stay canonical inside `sqrt`, so `decompress` succeeds, while `proj.to_affine().y_is_odd()` still inverts parity. For `y = 5, 7, 9`, `sqrt` outputs `y + p` with even limb 0, so `decompress` keeps the odd-y root `+y`; for `y = 10, 14`, `sqrt` outputs `y + p` with odd limb 0, so `decompress` negates it to the odd-y root `p - y`.)

Concrete x-only public key for `y = 5` (66 bytes, big-endian):
- `x5` = `01ffd8039dc64fe6497ece809915d331305b319b4c0e3e4082a802fac04a1b7fee5817f10ac2d9aa339f4e38bd7400eadf0732f8849d50046864e77fd8040c523fe5`
- `bitcoin-dev` `test_framework/crypto/p521.py` `lift_x(x5)` returns `(x5, p - 5)` (`y % 2 == 0`, even), matching `src/crypto/p521.cpp` `LiftX`.
- `bdk_p521::lift_x(x5)` (via `AffinePoint::decompress(&repr, Choice::from(0))`) returns `(x5, 5)` (`y % 2 == 1`, **odd**).

### 2. Generic Odd-y `R` and Infinity `R` Cross-Check (All 3 Implementations)

To verify behaviour outside the small-`y` window:
- `cargo test -p bdk_p521` passes all 4 tests (including `vectors.json` row 45 *"R has an odd Y coordinate"* and row 63 *"s\*G - e\*P is the point at infinity"*).
- `bitcoin-dev` `test_bitcoin --run_test=p521_tests` passes both test cases (`reference_vectors` and `pubkey_validity`).
- Freshly generated signatures for `SecretKey::from_seed(&[0u8; 32])` and `msg = [0u8; 32]` (using nonce `k = 100` negated as needed so `k*G` has odd `y`) were tested across Rust `bdk_p521::verify`, C++ `bitcoin-dev/src/crypto/p521.cpp` `p521::VerifySchnorr`, and Python `test_framework/crypto/p521.py` `verify_schnorr`:
  - Valid even-y `R` (`s = -k + e*d`): `true` in all three.
  - Odd-y `R` (`s = k + e*d`, where `R = s*G - e*P = k*G` has `x(R) == r` and odd `y(R)`): `false` in all three.
  - Point-at-infinity `R` (`s = e*d`, where `R = s*G - e*P = O`): `false` in all three.
  - Non-canonical `r + p` (`r >= p`): `false` in all three.

## Impact Assessment

- **Honest severity: `low` (`policy/severity.yaml`).**
- Outside the `< ~2^64` small-`y` window, `crates/p521::verify` enforces `R != O` and even `y(R)` as specified.
- Although an adversary can construct P-521 x-only keys where `bdk_p521::lift_x` disagrees with `bitcoin-dev::LiftX` in milliseconds, converting either the `lift_x` sign flip or the `R.y` parity inversion into a signature where `bdk_p521::verify` and `bitcoin-dev::VerifySchnorr` return opposite booleans requires either solving P-521 DLP (to sign for a chosen small-`y` key `P` or to force `R = s*G - e*P` onto a known small-`y` point) or randomly hitting a `~2^64 / 2^521 = ~2^-457` event. There is therefore no plausible classical path to unforgeability loss or wallet/node consensus disagreement.

## Remediation

In `crates/p521/src/lib.rs`, replace all calls to `p521`'s unreduced `y_is_odd()` (and verify the canonical y-parity of `AffinePoint::decompress` in `lift_x`) using canonical serialized bytes until `p521` ships the fix from `RustCrypto/elliptic-curves` PR 1945:

1. Define a helper `fn canonical_y_is_odd(point: &AffinePoint) -> bool` that checks the LSB of the canonical big-endian y-coordinate (e.g., via `p521::elliptic_curve::sec1::ToEncodedPoint::to_encoded_point(point, false)` -> `(enc.y().unwrap()[ELEMENT_SIZE - 1] & 1) == 1`, which routes through `fiat_p521_to_bytes` and performs the conditional `-p` reduction).
2. In `lift_x` (L98–100), negate the decompressed point if `canonical_y_is_odd(&point)` is true (guaranteeing even canonical `y` regardless of `p521`'s internal `beta.is_odd()`).
3. In `verify` (L270) and `SecretKey::sign` (L204, L220), call `canonical_y_is_odd(&point)` instead of `bool::from(point.y_is_odd())`.
4. Add regression tests in `crates/p521/tests/vectors.rs` covering `lift_x` and `to_affine()` parity on small-`y` points (`y = 4, 5, 7, 9, 10, 14`).

## Attributions

- `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `crates/p521/src/lib.rs` lines `92–101, 202–235, 248–271`, `crates/p521/Cargo.toml` lines `12–14`, `crates/p521/tests/vectors.rs` lines `14–35`, `crates/p521/tests/vectors.json`, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab. Licence not asserted by GitHub. Not copied into this repository.
- `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a, licensed under the MIT License. First party (ADR 0023): excerpts copied with this attribution; files it copied from SHRINCS upstream keep their own notice.
