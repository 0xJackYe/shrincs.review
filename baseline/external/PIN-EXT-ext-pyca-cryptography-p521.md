---
id: "PIN-EXT-ext-pyca-cryptography-p521"
type: "baseline-pin"
title: "ECC Primitives (P-521): pyca/cryptography Rust/Python SECP521R1 bindings"
summary: "Python/Rust pyca/cryptography SECP521R1 key parsing, ASN.1/SEC1 serialization, ECDSA/ECDH backend bindings, and Wycheproof tests."
key: "ext-pyca-cryptography-p521"
baseline: "EXT"
role: "Primary Python/Rust FFI binding layer exposing OpenSSL/AWS-LC SECP521R1 key parsing and ECDSA"
lane: "as-deployed"
repo: "pyca/cryptography"
branch: "main"
commit: "5d57b57252d6d6e49410b0b794c1b2cfa4565d53"
object_format: "sha1"
paths:
  "LICENSE": "b11f379efe1504d235b4d2d42685ba5dc6af6e9f"
  "src/rust/src/backend/ec.rs": "6002a3901454e8fb9b749d1f3d2034e626a0925b"
  "src/rust/src/backend/keys.rs": "37b8dd7c4a7e6505ba7e5ea1a77563c63c09a01c"
  "src/rust/cryptography-key-parsing/src/ec.rs": "4a1abf6d11533fa914f07d789c0fc7106475a5c7"
  "src/rust/cryptography-x509/src/ec_constants.rs": "d96945dd23635f388469fc48d25058890387331a"
  "src/rust/src/asn1.rs": "83b877e420cf178910229a59b68524df6e90c4ab"
  "src/cryptography/hazmat/primitives/asymmetric/ec.py": "a953494c8db224ed564d8d93e3163ddaf3cbe0d2"
  "src/cryptography/hazmat/bindings/_rust/openssl/ec.pyi": "5c3b7bf6e4a9bafac1423bd3936ebc347885a950"
  "docs/hazmat/primitives/asymmetric/ec.rst": "acb291b348bfe31dde160d06ef79b7ed574451c4"
  "tests/hazmat/primitives/test_ec.py": "22e8538b7d8f826d2256fe24895e24921b7a65aa"
  "tests/wycheproof/test_ecdsa.py": "7ee1f61caaf23d563d31037f6fe934b0930bd0dc"
license: "Apache-2.0 OR BSD-3-Clause"
family: "-"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: true
date_pinned: "2026-12-17"
changed_since_previous: "Initial external pin for P-521 multi-library comparative review wave under campaign ecc-primitives."
---

# PIN-EXT-ext-pyca-cryptography-p521: ECC Primitives (P-521): pyca/cryptography Rust/Python SECP521R1 bindings

Python/Rust pyca/cryptography SECP521R1 key parsing, ASN.1/SEC1 serialization, ECDSA/ECDH backend bindings, and Wycheproof tests. Pinned read-only for campaign `ecc-primitives` to evaluate NIST P-521 (`secp521r1`) cross-library conformance, field/scalar arithmetic, constant-time discipline, and serialization edge cases alongside Bitcoin Core (`shrincsnet/bitcoin-dev` `src/crypto/p521.cpp`).

**Zero upstream interaction (protocol F4 & F5).** Read-only at commit-pinned blob URLs; zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `pyca/cryptography` (branch `main`)
- Commit: `5d57b57252d6d6e49410b0b794c1b2cfa4565d53` (SHA-1)
- Role: Primary Python/Rust FFI binding layer exposing OpenSSL/AWS-LC SECP521R1 key parsing and ECDSA
- Lane: `as-deployed`
- License: `Apache-2.0 OR BSD-3-Clause`
- Verified file blobs: 11
