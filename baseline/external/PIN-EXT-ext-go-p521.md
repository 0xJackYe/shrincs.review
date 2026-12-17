---
id: "PIN-EXT-ext-go-p521"
type: "baseline-pin"
title: "ECC Primitives (P-521): golang/go stdlib crypto/ecdsa & fips140/nistec P-521"
summary: "Go standard library FIPS 140-3 constant-time Fiat-Crypto P-521 field/curve implementation, ECDSA/HMAC-DRBG, and ECDH."
key: "ext-go-p521"
baseline: "EXT"
role: "Go standard library constant-time Fiat-Crypto P-521 & FIPS 140-3 ECDSA reference implementation"
lane: "as-deployed"
repo: "golang/go"
branch: "master"
commit: "197c608183d28429934f096f378eb53239472ce7"
object_format: "sha1"
paths:
  "LICENSE": "2a7cf70da6e498df9c11ab6a5eaa2ddd7af34da4"
  "src/crypto/internal/fips140/nistec/p521.go": "429f6379934904eb9b2572c8ba6cb849e3da4e60"
  "src/crypto/internal/fips140/nistec/fiat/p521.go": "d4d576503d4bc5dfad4d395847ace8b2a760b1d9"
  "src/crypto/internal/fips140/nistec/fiat/p521_fiat64.go": "87a359e88ed681733542b68385d22ea99067f715"
  "src/crypto/internal/fips140/nistec/fiat/p521_invert.go": "16c53e186d612e4ecf7c4309c5cb201560ed65cc"
  "src/crypto/internal/fips140/nistec/generate.go": "75b1ac60f0b6ecf9db2c780a96901589e151d2c4"
  "src/crypto/internal/fips140/nistec/fiat/generate.go": "5dda9434d41ecab89f2773cf05eedb37b9f6597d"
  "src/crypto/internal/fips140/ecdsa/ecdsa.go": "9f4ef333728efb3a7ecd655d67d7389aad05b739"
  "src/crypto/internal/fips140/ecdsa/cast.go": "6bc9fd1f46d2d015604b2cf1ca7ffc4792a31e52"
  "src/crypto/internal/fips140/ecdsa/hmacdrbg.go": "9bc40bbc603ae3a4641364a111d9caa8afdf0662"
  "src/crypto/internal/fips140/ecdh/ecdh.go": "2afe227bf095a397a33276b93ba5108c230fa6bb"
  "src/crypto/internal/fips140/ecdh/cast.go": "d63058fdabb2983aea84bc81d49a80dfcf4cc22c"
  "src/crypto/ecdsa/ecdsa.go": "bdb7cd772c46a97e88fffff436902f2f2563df4d"
  "src/crypto/ecdsa/ecdsa_legacy.go": "2fb1b21a6059867e0e275ea80953e17a16712f90"
  "src/crypto/ecdsa/boring.go": "275c60b4de49eb31091cd652829d3ddf56b602fa"
  "src/crypto/elliptic/elliptic.go": "290a8e53908da3ee94cf5abea166796936e7f775"
  "src/crypto/elliptic/nistec.go": "8999c02bc44c8019bf48c8c7847771ea7b1b61d5"
  "src/crypto/elliptic/params.go": "8cf9a6dc400bad972720026b3ef2325b19a08686"
  "src/crypto/ecdh/ecdh.go": "3f85a2833697a9fb0b5b9d2de21a5240cd3e8452"
  "src/crypto/ecdh/nist.go": "596591019b32b7e73147d940898c8b0084c0fbd4"
  "src/crypto/ecdsa/ecdsa_test.go": "072dca8fd2b5226ec6ceca86eb391e0a67256281"
  "src/crypto/ecdh/ecdh_test.go": "bd4e27e6ad12083ee8e19444b3921472fb945b9a"
license: "BSD-3-Clause"
family: "-"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: true
date_pinned: "2026-12-17"
changed_since_previous: "Initial external pin for P-521 multi-library comparative review wave under campaign ecc-primitives."
---

# PIN-EXT-ext-go-p521: ECC Primitives (P-521): golang/go stdlib crypto/ecdsa & fips140/nistec P-521

Go standard library FIPS 140-3 constant-time Fiat-Crypto P-521 field/curve implementation, ECDSA/HMAC-DRBG, and ECDH. Pinned read-only for campaign `ecc-primitives` to evaluate NIST P-521 (`secp521r1`) cross-library conformance, field/scalar arithmetic, constant-time discipline, and serialization edge cases alongside Bitcoin Core (`shrincsnet/bitcoin-dev` `src/crypto/p521.cpp`).

**Zero upstream interaction (protocol F4 & F5).** Read-only at commit-pinned blob URLs; zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `golang/go` (branch `master`)
- Commit: `197c608183d28429934f096f378eb53239472ce7` (SHA-1)
- Role: Go standard library constant-time Fiat-Crypto P-521 & FIPS 140-3 ECDSA reference implementation
- Lane: `as-deployed`
- License: `BSD-3-Clause`
- Verified file blobs: 22
