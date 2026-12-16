---
id: "PIN-EXT-ext-openssl-ecc"
type: "baseline-pin"
title: "ECC Primitives (P-521 & Curve448): openssl/openssl C implementations"
summary: "OpenSSL constant-time C implementations of NIST P-521 (crypto/ec/ecp_nistp521.c) and Curve448/Goldilocks (crypto/ec/curve448/*) at ab056904134a."
key: "ext-openssl-ecc"
baseline: "EXT"
role: "Battle-tested C reference for NIST P-521 (ecp_nistp521.c) and Curve448/Goldilocks arithmetic (crypto/ec/curve448/)"
lane: "as-deployed"
repo: "openssl/openssl"
branch: "master"
commit: "ab056904134ab9f6e6b624426531e3331ce46e5e"
object_format: "sha1"
paths:
  "LICENSE.txt": "49cc83d2ee29d13453188217f0e4edd70c7f842f"
  "crypto/ec/curve448/arch_32/arch_intrinsics.inc": "dab7a017659bd34de206cc16477f8bb5ae644873"
  "crypto/ec/curve448/arch_32/f_impl32.c": "783344f7d3e113cbcdb9895af515d3530524dbd8"
  "crypto/ec/curve448/arch_64/arch_intrinsics.inc": "6739ff36cb3581de57d34d72f3eb325774324b6f"
  "crypto/ec/curve448/arch_64/f_impl64.c": "73c481deea09f1480b030c6acc10c7beaf7f0cda"
  "crypto/ec/curve448/curve448.c": "e7255ef22bb483f253b97471fd0d2178be23fcf7"
  "crypto/ec/curve448/curve448_local.h": "96a1ad00e799af9e5bd435295bd27fb1ec9b7b14"
  "crypto/ec/curve448/curve448_tables.c": "f3888378fb683e8443dba621e313c93ef5e6da12"
  "crypto/ec/curve448/curve448utils.h": "c3ca6ba53e7a12f4205ff28b1b89460781ffbb0f"
  "crypto/ec/curve448/ed448.h": "b6f68e608d99bddac84dda38f24fbb452c93932a"
  "crypto/ec/curve448/eddsa.c": "23803e337943b5127432f67e8ed7135b78ce8df3"
  "crypto/ec/curve448/f_generic.c": "ad605b65e8f19190c847b904dca77d0c65e803f9"
  "crypto/ec/curve448/field.h": "9c3b8a3f166d2f6ca707007fe3e66f619ceee8a1"
  "crypto/ec/curve448/point_448.h": "5e98d2f3d955e6ecfd422e058e635d2ab4676b95"
  "crypto/ec/curve448/scalar.c": "cad2a4c465b1577908448f2b4f7888ea964f95e3"
  "crypto/ec/curve448/word.h": "e795b57ac214265b1854a07cf6135294af3dab8e"
  "crypto/ec/ecp_nistp521.c": "c624295e90aa303dab9383daba0934a2cff0c019"
  "crypto/ec/ecp_nistputil.c": "1d7ab55abaa61b9f8c52976f6960ed1254e44e95"
license: "Apache-2.0"
family: "-"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: true
date_pinned: "2026-12-16"
changed_since_previous: "Initial external pin for campaign ecc-primitives (P-521 & Decaf448 cryptographic primitive review lane)."
---

# PIN-EXT-ext-openssl-ecc: ECC Primitives (P-521 & Curve448): openssl/openssl C implementations

OpenSSL's actively maintained Apache-2.0 C implementations of **both** NIST P-521 (`crypto/ec/ecp_nistp521.c`, Käsper/Langley 64-bit Mersenne $2^{521}-1$) and Mike Hamburg's Curve448/Goldilocks arithmetic (`crypto/ec/curve448/*`). Note that `crypto/ec/curve448/` exposes X448/Ed448 rather than public RFC 9496 Decaf448 encode/decode, making it an ideal low-level C arithmetic differential oracle against `ext-libdecaf` and `ext-fiat-crypto`.

**Zero upstream interaction (protocol F4 & F5).** Read-only at commit-pinned blob URLs; zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `openssl/openssl` (branch `master`)
- Commit: `ab056904134ab9f6e6b624426531e3331ce46e5e` (SHA-1)
- Role: Battle-tested C reference for NIST P-521 (ecp_nistp521.c) and Curve448/Goldilocks arithmetic (crypto/ec/curve448/)
- Lane: `as-deployed`
- License: `Apache-2.0`
- Verified file blobs: 18
- Constant-time claim: yes (timing side-channel claims are in scope where supported by concrete evidence, 01 §3.5)

## Permalinks

- Repository at pinned commit: https://github.com/openssl/openssl/tree/ab056904134ab9f6e6b624426531e3331ce46e5e
- `LICENSE.txt`: https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/LICENSE.txt
- `crypto/ec/curve448/arch_32/arch_intrinsics.inc`: https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/curve448/arch_32/arch_intrinsics.inc
- `crypto/ec/curve448/arch_32/f_impl32.c`: https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/curve448/arch_32/f_impl32.c
- `crypto/ec/curve448/arch_64/arch_intrinsics.inc`: https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/curve448/arch_64/arch_intrinsics.inc
- `crypto/ec/curve448/arch_64/f_impl64.c`: https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/curve448/arch_64/f_impl64.c
- `crypto/ec/curve448/curve448.c`: https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/curve448/curve448.c
- `crypto/ec/curve448/curve448_local.h`: https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/curve448/curve448_local.h
- `crypto/ec/curve448/curve448_tables.c`: https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/curve448/curve448_tables.c
- `crypto/ec/curve448/curve448utils.h`: https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/curve448/curve448utils.h
- `crypto/ec/curve448/ed448.h`: https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/curve448/ed448.h
- `crypto/ec/curve448/eddsa.c`: https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/curve448/eddsa.c
- `crypto/ec/curve448/f_generic.c`: https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/curve448/f_generic.c
