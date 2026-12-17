---
id: "PIN-EXT-ext-rustcrypto-p521"
type: "baseline-pin"
title: "ECC Primitives (P-521): RustCrypto/elliptic-curves p521 pure-Rust crate"
summary: "RustCrypto pure-Rust constant-time p521 crate using Fiat-Crypto 64/32-bit field backends, hash-to-curve, ECDSA, and ECDH."
key: "ext-rustcrypto-p521"
baseline: "EXT"
role: "Pure-Rust constant-time NIST P-521 reference crate (Fiat-Crypto field + primeorder group)"
lane: "as-deployed"
repo: "RustCrypto/elliptic-curves"
branch: "master"
commit: "42d76c29f2663c334b344ed75310259d09223a96"
object_format: "sha1"
paths:
  "p521/LICENSE-APACHE": "78173fa2e753d614bb0aa5ad125ddbbe70b282c4"
  "p521/LICENSE-MIT": "ede6f74f204c4687aac4d2e4f02e16e93183e210"
  "p521/Cargo.toml": "dbf053c78a011d30b3b5810f20627d71635dcc9a"
  "p521/src/lib.rs": "36ac1bcbca4dc75ace46ce09dcc7d17d9212ee51"
  "p521/src/arithmetic.rs": "7e3161174e5d9db8d755a4f0f427966786cb57ef"
  "p521/src/arithmetic/field.rs": "3957c08b34589607f5d2f1231e7c0e9a5d326db4"
  "p521/src/arithmetic/field/loose.rs": "32536756c2b40b2bccb9f1112ec118bac9c03463"
  "p521/src/arithmetic/field/p521_64.rs": "2d2a736f8c73ba17bdda9025ea9704f951bf6e04"
  "p521/src/arithmetic/field/p521_32.rs": "39f96fc33d9b8e23957fe713286b59f23f3a8912"
  "p521/src/arithmetic/scalar.rs": "2b13e29df533a6708ffc5467bfc96cc422d217a7"
  "p521/src/arithmetic/tables.rs": "41905235a53751c9b16a80bc6dd81cf081826d68"
  "p521/src/arithmetic/hash2curve.rs": "e792b8029fa53e7c075ff790970be4b3c59353ff"
  "p521/src/ecdh.rs": "a290a9e7aa3bf3a0b5d5faf2bcef4b53b7268783"
  "p521/src/ecdsa.rs": "73747aef6fbb96b9c3e98f140ff3399576be0be2"
  "p521/src/test_vectors/ecdsa.rs": "ca35e53cd92377d33c1837413192793cf779b219"
  "p521/src/test_vectors/group.rs": "7be7e7765777a9969813fc423a4442b325075b7d"
  "p521/tests/projective.rs": "1ce77ec31f0a2f60355b29b789e88c0fc279d097"
license: "Apache-2.0 OR MIT"
family: "-"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: true
date_pinned: "2026-12-17"
changed_since_previous: "Initial external pin for P-521 multi-library comparative review wave under campaign ecc-primitives."
---

# PIN-EXT-ext-rustcrypto-p521: ECC Primitives (P-521): RustCrypto/elliptic-curves p521 pure-Rust crate

RustCrypto pure-Rust constant-time p521 crate using Fiat-Crypto 64/32-bit field backends, hash-to-curve, ECDSA, and ECDH. Pinned read-only for campaign `ecc-primitives` to evaluate NIST P-521 (`secp521r1`) cross-library conformance, field/scalar arithmetic, constant-time discipline, and serialization edge cases alongside Bitcoin Core (`shrincsnet/bitcoin-dev` `src/crypto/p521.cpp`).

**Zero upstream interaction (protocol F4 & F5).** Read-only at commit-pinned blob URLs; zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `RustCrypto/elliptic-curves` (branch `master`)
- Commit: `42d76c29f2663c334b344ed75310259d09223a96` (SHA-1)
- Role: Pure-Rust constant-time NIST P-521 reference crate (Fiat-Crypto field + primeorder group)
- Lane: `as-deployed`
- License: `Apache-2.0 OR MIT`
- Verified file blobs: 17
