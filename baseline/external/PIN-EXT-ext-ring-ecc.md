---
id: "PIN-EXT-ext-ring-ecc"
type: "baseline-pin"
title: "ECC Primitives (P-521 gap & Suite B): briansmith/ring NIST EC/ECDSA architecture"
summary: "briansmith/ring Rust+C Suite B EC/ECDSA core (P-256/P-384 only; P-521 absent at runtime with curve params in mk/generate_curves.py and digest_scalar.rs P-521 caveat)."
key: "ext-ring-ecc"
baseline: "EXT"
role: "Rust+C Suite B NIST EC/ECDSA architecture and P-521 absence/porting-gap audit reference"
lane: "as-deployed"
repo: "briansmith/ring"
branch: "main"
commit: "2fe4f13d6e5139b946982759e9fe29644f0b67ef"
object_format: "sha1"
paths:
  "LICENSE": "2dac4d9d3f09e40afe434bcf24734a821fe5a70a"
  "mk/generate_curves.py": "c2f670054acb629c522100a5314208eac571defe"
  "src/ec/suite_b/curve.rs": "25a2bf443249e91aa116d1264d790d6da581a248"
  "src/ec/suite_b/mod.rs": "41adcfdf0b10a5d2fc7c1785658d380fb10a0455"
  "src/ec/suite_b/private_key.rs": "70807192d4fe21618a17692ff6867f91ced6d1cd"
  "src/ec/suite_b/public_key.rs": "328bb371a41f62e13367c7a8128d2c04bfa1dac7"
  "src/ec/suite_b/ecdh.rs": "59b4374b8f2515008f38d9c428ce32d5087067ca"
  "src/ec/suite_b/ecdsa/signing.rs": "b2fef5c4ae447586533fc10d1e48d192ea5e4b29"
  "src/ec/suite_b/ecdsa/verification.rs": "b7508b13e8b57ef13748e415cf2282d6880dde5b"
  "src/ec/suite_b/ecdsa/digest_scalar.rs": "5900fce3f882e2710dc72c3302d196ed5c827d07"
  "src/ec/suite_b/ops/mod.rs": "2f0c2306d45215acafd6eb55cfe04294c6cc0c2a"
  "src/ec/suite_b/ops/elem.rs": "22c60161eadc0fc88a729f13e94030593fb8c2f0"
  "src/ec/suite_b/ops/p384.rs": "1186206a84eec917f2f0906f20c56dcd7f83c27b"
  "src/ec/suite_b/ops/p256.rs": "7cc4ddb4d561d1e995d3d6d748f00882589e1fba"
  "crypto/fipsmodule/ec/ecp_nistz.h": "3c04c475c6964dd254a7ed7028a4c98b5c8402bb"
  "crypto/fipsmodule/ec/ecp_nistz.c": "1811e2837402d5e1376f79059a4b9e6126dbbcbd"
  "crypto/fipsmodule/ec/ecp_nistz384.inl": "ae28f97ae5ed11b2eac9c550850cb29692ebd042"
  "crypto/fipsmodule/ec/gfp_p384.c": "67f8931b89a7b4e839ac4e65362ad369ea8a0cdd"
  "crypto/fipsmodule/ec/util.h": "1fef3da61405310cf45001d02e047a5a768062c4"
license: "ISC AND MIT AND OpenSSL"
family: "-"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: true
date_pinned: "2026-12-17"
changed_since_previous: "Initial external pin for P-521 multi-library comparative review wave under campaign ecc-primitives."
---

# PIN-EXT-ext-ring-ecc: ECC Primitives (P-521 gap & Suite B): briansmith/ring NIST EC/ECDSA architecture

briansmith/ring Rust+C Suite B EC/ECDSA core (P-256/P-384 only; P-521 absent at runtime with curve params in mk/generate_curves.py and digest_scalar.rs P-521 caveat). Pinned read-only for campaign `ecc-primitives` to evaluate NIST P-521 (`secp521r1`) cross-library conformance, field/scalar arithmetic, constant-time discipline, and serialization edge cases alongside Bitcoin Core (`shrincsnet/bitcoin-dev` `src/crypto/p521.cpp`).

**Zero upstream interaction (protocol F4 & F5).** Read-only at commit-pinned blob URLs; zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `briansmith/ring` (branch `main`)
- Commit: `2fe4f13d6e5139b946982759e9fe29644f0b67ef` (SHA-1)
- Role: Rust+C Suite B NIST EC/ECDSA architecture and P-521 absence/porting-gap audit reference
- Lane: `as-deployed`
- License: `ISC AND MIT AND OpenSSL`
- Verified file blobs: 19
