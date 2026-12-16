---
id: "PIN-EXT-ext-botan-p521"
type: "baseline-pin"
title: "ECC Primitives (P-521): randombit/botan C++20 constant-time P-521"
summary: "Botan pure C++20 constant-time NIST P-521 (secp521r1) prime-curve implementation (pcurves_secp521r1 & pcurves_impl) at 4d839c138e0b."
key: "ext-botan-p521"
baseline: "EXT"
role: "Pure modern C++20 constant-time P-521 (secp521r1) reference implementation for Bitcoin Core comparison"
lane: "as-deployed"
repo: "randombit/botan"
branch: "master"
commit: "4d839c138e0b0c812c8c90e8ef194753be1f9d8b"
object_format: "sha1"
paths:
  "license.txt": "948d3d10cfdc3adaaec07410a5cb0de56f053467"
  "src/lib/math/pcurves/pcurves_impl/info.txt": "167c842aade5e1fa47bbb28050ac344b144e5bf5"
  "src/lib/math/pcurves/pcurves_impl/pcurves_impl.h": "f41b8999f762118d8e7448d869b07d2d04434595"
  "src/lib/math/pcurves/pcurves_impl/pcurves_solinas.h": "58197e9811267ff7fab8d0491ae5de2f0f3a794c"
  "src/lib/math/pcurves/pcurves_impl/pcurves_util.h": "2e006e06dca56b6b44526557a1592b4fad2af991"
  "src/lib/math/pcurves/pcurves_impl/pcurves_wrap.h": "3428343ac4789336ec5c68d4fe58aea3544065b6"
  "src/lib/math/pcurves/pcurves_secp521r1/info.txt": "96dbc2c81ca1abdae96141804f0237daf66238c2"
  "src/lib/math/pcurves/pcurves_secp521r1/pcurves_secp521r1.cpp": "efac21ee2f3bbb1cc956525064a21568ea452024"
license: "BSD-2-Clause"
family: "-"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: true
date_pinned: "2026-12-16"
changed_since_previous: "Initial external pin for campaign ecc-primitives (P-521 & Decaf448 cryptographic primitive review lane)."
---

# PIN-EXT-ext-botan-p521: ECC Primitives (P-521): randombit/botan C++20 constant-time P-521

Botan's BSD-2-Clause pure C++20 constant-time prime-curve implementation for `secp521r1` (`src/lib/math/pcurves/pcurves_secp521r1/pcurves_secp521r1.cpp` and `pcurves_impl/*`). Pinned read-only for campaign `ecc-primitives` as a clean modern C++ reference directly comparable to Bitcoin Core's C++20 codebase (`shrincsnet/bitcoin-dev` `src/crypto/p521.cpp`).

**Zero upstream interaction (protocol F4 & F5).** Read-only at commit-pinned blob URLs; zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `randombit/botan` (branch `master`)
- Commit: `4d839c138e0b0c812c8c90e8ef194753be1f9d8b` (SHA-1)
- Role: Pure modern C++20 constant-time P-521 (secp521r1) reference implementation for Bitcoin Core comparison
- Lane: `as-deployed`
- License: `BSD-2-Clause`
- Verified file blobs: 8
- Constant-time claim: yes (timing side-channel claims are in scope where supported by concrete evidence, 01 §3.5)

## Permalinks

- Repository at pinned commit: https://github.com/randombit/botan/tree/4d839c138e0b0c812c8c90e8ef194753be1f9d8b
- `license.txt`: https://github.com/randombit/botan/blob/4d839c138e0b0c812c8c90e8ef194753be1f9d8b/license.txt
- `src/lib/math/pcurves/pcurves_impl/info.txt`: https://github.com/randombit/botan/blob/4d839c138e0b0c812c8c90e8ef194753be1f9d8b/src/lib/math/pcurves/pcurves_impl/info.txt
- `src/lib/math/pcurves/pcurves_impl/pcurves_impl.h`: https://github.com/randombit/botan/blob/4d839c138e0b0c812c8c90e8ef194753be1f9d8b/src/lib/math/pcurves/pcurves_impl/pcurves_impl.h
- `src/lib/math/pcurves/pcurves_impl/pcurves_solinas.h`: https://github.com/randombit/botan/blob/4d839c138e0b0c812c8c90e8ef194753be1f9d8b/src/lib/math/pcurves/pcurves_impl/pcurves_solinas.h
- `src/lib/math/pcurves/pcurves_impl/pcurves_util.h`: https://github.com/randombit/botan/blob/4d839c138e0b0c812c8c90e8ef194753be1f9d8b/src/lib/math/pcurves/pcurves_impl/pcurves_util.h
- `src/lib/math/pcurves/pcurves_impl/pcurves_wrap.h`: https://github.com/randombit/botan/blob/4d839c138e0b0c812c8c90e8ef194753be1f9d8b/src/lib/math/pcurves/pcurves_impl/pcurves_wrap.h
- `src/lib/math/pcurves/pcurves_secp521r1/info.txt`: https://github.com/randombit/botan/blob/4d839c138e0b0c812c8c90e8ef194753be1f9d8b/src/lib/math/pcurves/pcurves_secp521r1/info.txt
- `src/lib/math/pcurves/pcurves_secp521r1/pcurves_secp521r1.cpp`: https://github.com/randombit/botan/blob/4d839c138e0b0c812c8c90e8ef194753be1f9d8b/src/lib/math/pcurves/pcurves_secp521r1/pcurves_secp521r1.cpp
