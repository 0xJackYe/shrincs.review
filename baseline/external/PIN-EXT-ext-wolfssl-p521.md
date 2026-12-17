---
id: "PIN-EXT-ext-wolfssl-p521"
type: "baseline-pin"
title: "ECC Primitives (P-521): wolfSSL/wolfssl embedded & FIPS C/ASM P-521"
summary: "wolfSSL wolfCrypt embedded/FIPS C and SP-math (C64/C32/x86_64/ARM64/Cortex-M) NIST P-521 ECC and ECDSA implementation."
key: "ext-wolfssl-p521"
baseline: "EXT"
role: "Embedded and FIPS C/ASM NIST P-521 implementation (wolfCrypt ecc.c + SP math backends)"
lane: "as-deployed"
repo: "wolfSSL/wolfssl"
branch: "master"
commit: "f1bb58b3c66576dd626e5f1537071ca8dddcefec"
object_format: "sha1"
paths:
  "COPYING": "94a9ed024d3859793618152ea559a168bbcbb5e2"
  "wolfssl/wolfcrypt/ecc.h": "977b0d9f2fd927d572598c8b82daf527daea574a"
  "wolfssl/wolfcrypt/sp.h": "8174c283e054022d6ed558d9873c87f5dc4d5dfe"
  "wolfssl/wolfcrypt/sp_int.h": "9e5e1c2647ddd664d042df86e5dc7f55ea4d4c6c"
  "wolfcrypt/src/ecc.c": "ae953ca896b37bd901d143aa7ea89dac7ff0478a"
  "wolfcrypt/src/sp_c64.c": "012c105c992fe6ddce15b29aa905d74139546f68"
  "wolfcrypt/src/sp_c32.c": "e2ef5b14387c8f0be84d1a46594bcc872e0b7170"
  "wolfcrypt/src/sp_int.c": "e275dce512a4be1c5ecb6e430b79a03256a55a59"
  "wolfcrypt/src/sp_x86_64.c": "2eaf4852657d91eb2efdb0877e894cb27c2d5c7f"
  "wolfcrypt/src/sp_arm64.c": "4cde5497e1cfe274745bbcd563bd686ca4b9c418"
  "wolfcrypt/src/sp_cortexm.c": "90f7e7cac60e4c849478c9aba075aabf1e0283a1"
license: "GPL-3.0-or-later"
family: "-"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: true
date_pinned: "2026-12-17"
changed_since_previous: "Initial external pin for P-521 multi-library comparative review wave under campaign ecc-primitives."
---

# PIN-EXT-ext-wolfssl-p521: ECC Primitives (P-521): wolfSSL/wolfssl embedded & FIPS C/ASM P-521

wolfSSL wolfCrypt embedded/FIPS C and SP-math (C64/C32/x86_64/ARM64/Cortex-M) NIST P-521 ECC and ECDSA implementation. Pinned read-only for campaign `ecc-primitives` to evaluate NIST P-521 (`secp521r1`) cross-library conformance, field/scalar arithmetic, constant-time discipline, and serialization edge cases alongside Bitcoin Core (`shrincsnet/bitcoin-dev` `src/crypto/p521.cpp`).

**Zero upstream interaction (protocol F4 & F5).** Read-only at commit-pinned blob URLs; zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `wolfSSL/wolfssl` (branch `master`)
- Commit: `f1bb58b3c66576dd626e5f1537071ca8dddcefec` (SHA-1)
- Role: Embedded and FIPS C/ASM NIST P-521 implementation (wolfCrypt ecc.c + SP math backends)
- Lane: `as-deployed`
- License: `GPL-3.0-or-later`
- Verified file blobs: 11
