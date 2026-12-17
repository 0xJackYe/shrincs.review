---
id: "PIN-EXT-ext-boringssl-p521"
type: "baseline-pin"
title: "ECC Primitives (P-521): google/boringssl C++ P-521 & Lean 4 spec"
summary: "BoringSSL C++ Montgomery NIST P-521 implementation, ECDSA/scalar/point ops, and Lean 4 formal spec (verify/specs/ec/P521.lean)."
key: "ext-boringssl-p521"
baseline: "EXT"
role: "Production C++ NIST P-521 implementation and Lean 4 formal spec for Bitcoin Core comparison"
lane: "as-deployed"
repo: "google/boringssl"
branch: "main"
commit: "7ed38a89a1a489d77f5d1de84c68b0e14d427f4b"
object_format: "sha1"
paths:
  "LICENSE": "37a5b7439bf6d245179326da069fa561e20067ef"
  "verify/specs/ec/P521.lean": "ef6e44910b465c94378cfee8b89f3c293b247975"
  "crypto/fipsmodule/ec/builtin_curves.h": "bc5cbb473d37f33df55287d5d44f50a15525f37e"
  "crypto/fipsmodule/ec/ec.cc.inc": "e17200e9327e613b1114a0478ab9f89063c053a7"
  "crypto/fipsmodule/ec/ec_key.cc.inc": "078e541ab335efd4382a0b8585e0d1edebd21a08"
  "crypto/fipsmodule/ec/ec_montgomery.cc.inc": "bb7696e8da02cbe2e378f3b15fc4fac77dbe9536"
  "crypto/fipsmodule/ec/felem.cc.inc": "388f7fe2da130b4d263c2d5ea86f113190d4367f"
  "crypto/fipsmodule/ec/internal.h": "96eaea72cad257eb78b2662f189d93ead66a0238"
  "crypto/fipsmodule/ec/oct.cc.inc": "01207082008091bea01f09743f1c6ab0e8072942"
  "crypto/fipsmodule/ec/scalar.cc.inc": "f8b064294165da94e6ccfa4f12272656220bcee6"
  "crypto/fipsmodule/ec/simple.cc.inc": "7fdb5e4ddee404baac1d1b767d19779e0a6e4f90"
  "crypto/fipsmodule/ec/simple_mul.cc.inc": "baff127afdefab53d062b35561964ae3f419261e"
  "crypto/fipsmodule/ec/util.cc.inc": "5b03befa9f223cb178af34a435e585f1398572a6"
  "crypto/fipsmodule/ec/wnaf.cc.inc": "2592e7985e7988096010d1e90c9873c84b50d45d"
  "crypto/fipsmodule/ecdsa/ecdsa.cc.inc": "ce0dae2b0892d706debee4a8c4a3cc21fea76877"
  "crypto/fipsmodule/ecdsa/internal.h": "90cf9c504d9e91758b8db356c6aedc5906762b68"
  "include/openssl/ec.h": "3d8d4e9623e10641a835e920c64aa0c8cfc54e50"
  "include/openssl/ecdsa.h": "5eee8090f0ff22819e68c3a2a2743c0ffc061195"
  "crypto/fipsmodule/ec/ec_test.cc": "273521cd3c9e6973158d7e9468952c36e4426f32"
  "crypto/fipsmodule/ecdsa/ecdsa_test.cc": "683d9fd541e0df4142388c5dd4e8553e219b3fc6"
license: "Apache-2.0"
family: "-"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: true
date_pinned: "2026-12-17"
changed_since_previous: "Initial external pin for P-521 multi-library comparative review wave under campaign ecc-primitives."
---

# PIN-EXT-ext-boringssl-p521: ECC Primitives (P-521): google/boringssl C++ P-521 & Lean 4 spec

BoringSSL C++ Montgomery NIST P-521 implementation, ECDSA/scalar/point ops, and Lean 4 formal spec (verify/specs/ec/P521.lean). Pinned read-only for campaign `ecc-primitives` to evaluate NIST P-521 (`secp521r1`) cross-library conformance, field/scalar arithmetic, constant-time discipline, and serialization edge cases alongside Bitcoin Core (`shrincsnet/bitcoin-dev` `src/crypto/p521.cpp`).

**Zero upstream interaction (protocol F4 & F5).** Read-only at commit-pinned blob URLs; zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `google/boringssl` (branch `main`)
- Commit: `7ed38a89a1a489d77f5d1de84c68b0e14d427f4b` (SHA-1)
- Role: Production C++ NIST P-521 implementation and Lean 4 formal spec for Bitcoin Core comparison
- Lane: `as-deployed`
- License: `Apache-2.0`
- Verified file blobs: 20
