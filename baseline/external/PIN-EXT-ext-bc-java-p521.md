---
id: "PIN-EXT-ext-bc-java-p521"
type: "baseline-pin"
title: "ECC Primitives (P-521): bcgit/bc-java Bouncy Castle Java SecP521R1"
summary: "Bouncy Castle Java custom SecP521R1 field/curve/point arithmetic, Nat512/Nat576 raw limbs, comb/wNAF multipliers, and RFC 6979 ECDSA."
key: "ext-bc-java-p521"
baseline: "EXT"
role: "Widely deployed JVM/Android NIST P-521 reference implementation (Bouncy Castle SecP521R1)"
lane: "as-deployed"
repo: "bcgit/bc-java"
branch: "main"
commit: "bf18de6ecbe984779609e940abcda8617a58854f"
object_format: "sha1"
paths:
  "LICENSE.html": "a2253d7c69443c24ad6c5af81dfa2678cae72cd9"
  "core/src/main/java/org/bouncycastle/math/ec/custom/sec/SecP521R1Curve.java": "d22ebee0a25a7de34106c6921e2193c2fca3d985"
  "core/src/main/java/org/bouncycastle/math/ec/custom/sec/SecP521R1Field.java": "45cc5cc39b06691330a0df403f64252767c9a3b9"
  "core/src/main/java/org/bouncycastle/math/ec/custom/sec/SecP521R1FieldElement.java": "3b1fa535f56b9aaa0359624b4066706a5f12e22b"
  "core/src/main/java/org/bouncycastle/math/ec/custom/sec/SecP521R1Point.java": "025e1371bc223e12c5272782e757e476f3aee37d"
  "core/src/main/java/org/bouncycastle/math/ec/ECCurve.java": "ef7332d0c3487cab39a6fa6c54a1f35637da8f10"
  "core/src/main/java/org/bouncycastle/math/ec/ECPoint.java": "9b1a03caa35031444e82c931206d2403df228bcb"
  "core/src/main/java/org/bouncycastle/math/ec/ECFieldElement.java": "b2874635bec6d221841445f015fd087785dccef9"
  "core/src/main/java/org/bouncycastle/math/ec/ECAlgorithms.java": "0f751dc52ab82904c02b8bb6ccd230b597932ee4"
  "core/src/main/java/org/bouncycastle/math/ec/FixedPointCombMultiplier.java": "f3dad92996fd51dc540c8dd245cadd67a20899a1"
  "core/src/main/java/org/bouncycastle/math/ec/WNafL2RMultiplier.java": "d9d2f04ad4a7a67533814a055d44934bb28071b6"
  "core/src/main/java/org/bouncycastle/math/ec/WNafUtil.java": "97647c74a81c6bc8795cba51633c9f614eb08739"
  "core/src/main/java/org/bouncycastle/math/raw/Nat.java": "faebd5eaccad951d7f1adb4e702cb221932f9e79"
  "core/src/main/java/org/bouncycastle/math/raw/Nat512.java": "594e8f5078a605b3bff59d9116c556b8c329ac15"
  "core/src/main/java/org/bouncycastle/math/raw/Nat576.java": "19281c38d1ff41592c12d33479187e7b118cd1c2"
  "core/src/main/java/org/bouncycastle/crypto/signers/ECDSASigner.java": "28bdd009deaa13e8cacd56d516118275b6a345c2"
  "core/src/main/java/org/bouncycastle/crypto/signers/HMacDSAKCalculator.java": "c8a5e4e99f7e491ba2530349982929cd47c640b1"
  "core/src/main/java/org/bouncycastle/crypto/signers/StandardDSAEncoding.java": "d6a7a56943f6dd3645bc1c1c5f06ab80c4c2ffd9"
  "core/src/main/java/org/bouncycastle/crypto/signers/PlainDSAEncoding.java": "9bb30dde0e77e58edb4704d1191c9244819b154d"
  "core/src/main/java/org/bouncycastle/asn1/x9/X9ECPoint.java": "3cba907cd8d28fde6077689c382a61ea9a9572fe"
license: "MIT"
family: "-"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: false
date_pinned: "2026-12-17"
changed_since_previous: "Initial external pin for P-521 multi-library comparative review wave under campaign ecc-primitives."
---

# PIN-EXT-ext-bc-java-p521: ECC Primitives (P-521): bcgit/bc-java Bouncy Castle Java SecP521R1

Bouncy Castle Java custom SecP521R1 field/curve/point arithmetic, Nat512/Nat576 raw limbs, comb/wNAF multipliers, and RFC 6979 ECDSA. Pinned read-only for campaign `ecc-primitives` to evaluate NIST P-521 (`secp521r1`) cross-library conformance, field/scalar arithmetic, constant-time discipline, and serialization edge cases alongside Bitcoin Core (`shrincsnet/bitcoin-dev` `src/crypto/p521.cpp`).

**Zero upstream interaction (protocol F4 & F5).** Read-only at commit-pinned blob URLs; zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `bcgit/bc-java` (branch `main`)
- Commit: `bf18de6ecbe984779609e940abcda8617a58854f` (SHA-1)
- Role: Widely deployed JVM/Android NIST P-521 reference implementation (Bouncy Castle SecP521R1)
- Lane: `as-deployed`
- License: `MIT`
- Verified file blobs: 20
