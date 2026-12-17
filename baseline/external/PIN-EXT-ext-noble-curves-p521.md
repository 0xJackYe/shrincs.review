---
id: "PIN-EXT-ext-noble-curves-p521"
type: "baseline-pin"
title: "ECC Primitives (P-521): paulmillr/noble-curves TypeScript NIST P-521"
summary: "Audited zero-dependency TypeScript/BigInt NIST P-521 implementation (src/nist.ts + abstract weierstrass/modular/DER/hash-to-curve)."
key: "ext-noble-curves-p521"
baseline: "EXT"
role: "Widely deployed JS/TS wallet and browser NIST P-521 implementation (BigInt arithmetic & RFC 6979 ECDSA)"
lane: "as-deployed"
repo: "paulmillr/noble-curves"
branch: "main"
commit: "17d2df98518594c9c88ebe018f6da8f936d03ec8"
object_format: "sha1"
paths:
  "LICENSE": "9297a046d01cf521f93679535be51a8e5b736c0d"
  "src/nist.ts": "158c353b65c49c7f383b9c34be713116aa63cb57"
  "src/abstract/weierstrass.ts": "95da6ee2294e61c013aa2e1899747b68a9320fb5"
  "src/abstract/modular.ts": "eb989cb5def70d3b87cf6166f13f89058d9db142"
  "src/abstract/curve.ts": "df7b55fc68e75b2a2b1a88631d41ee6f4eedb2b1"
  "src/abstract/der.ts": "c64256c19ba11034bd3dd86a51b79908bea0ea2f"
  "src/abstract/hash-to-curve.ts": "0443713000d000bc38efe79d5d8c4b19aaa2ac3b"
  "src/utils.ts": "732561a5d328bafef528aeb4537410db2224e725"
  "src/webcrypto.ts": "8cf1c197c9f67aa66f78d4929c993e810b98632d"
license: "MIT"
family: "-"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: false
date_pinned: "2026-12-17"
changed_since_previous: "Initial external pin for P-521 multi-library comparative review wave under campaign ecc-primitives."
---

# PIN-EXT-ext-noble-curves-p521: ECC Primitives (P-521): paulmillr/noble-curves TypeScript NIST P-521

Audited zero-dependency TypeScript/BigInt NIST P-521 implementation (src/nist.ts + abstract weierstrass/modular/DER/hash-to-curve). Pinned read-only for campaign `ecc-primitives` to evaluate NIST P-521 (`secp521r1`) cross-library conformance, field/scalar arithmetic, constant-time discipline, and serialization edge cases alongside Bitcoin Core (`shrincsnet/bitcoin-dev` `src/crypto/p521.cpp`).

**Zero upstream interaction (protocol F4 & F5).** Read-only at commit-pinned blob URLs; zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `paulmillr/noble-curves` (branch `main`)
- Commit: `17d2df98518594c9c88ebe018f6da8f936d03ec8` (SHA-1)
- Role: Widely deployed JS/TS wallet and browser NIST P-521 implementation (BigInt arithmetic & RFC 6979 ECDSA)
- Lane: `as-deployed`
- License: `MIT`
- Verified file blobs: 9
