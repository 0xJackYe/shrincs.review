---
id: "PIN-EXT-ext-mbedtls-p521"
type: "baseline-pin"
title: "ECC Primitives (P-521): Mbed-TLS/TF-PSA-Crypto embedded C P-521"
summary: "Mbed TLS embedded C NIST P-521 (SECP521R1) ECP/ECDSA/PSA driver and constant-time bignum core (tf-psa-crypto submodule of Mbed-TLS/mbedtls)."
key: "ext-mbedtls-p521"
baseline: "EXT"
role: "Embedded/hardware-wallet C NIST P-521 implementation (Mbed TLS 4.x TF-PSA-Crypto core)"
lane: "as-deployed"
repo: "Mbed-TLS/TF-PSA-Crypto"
branch: "development"
commit: "146811368f4f4bc754964def303b5775ab5eed42"
object_format: "sha1"
paths:
  "LICENSE": "4c47cb2a5a526a482b939705c41b8610c4e59205"
  "drivers/builtin/include/mbedtls/private/ecp.h": "def23afef026625a812f14d91b352ff139c3ba1d"
  "drivers/builtin/include/mbedtls/private/ecdsa.h": "5fd2f1549a55e18be212cccdafef7bdc20fb11c6"
  "drivers/builtin/src/ecp.c": "929f04798d6079634e4496f946321ac4ac94de7c"
  "drivers/builtin/src/ecp_curves.c": "ecf64b98fc3d18ea65ed08137bcf1ee28584f2a9"
  "drivers/builtin/src/ecdsa.c": "5dca906958c426059996f53525851136c7f92cad"
  "drivers/builtin/src/psa_crypto_ecp.c": "f34b6e1ce82d81eff2818040933c729e86e1ed13"
  "drivers/builtin/src/psa_crypto_ecp.h": "b6b1bc1074d5cb104b72942f5746b40b01c50f76"
  "drivers/builtin/src/ecp_invasive.h": "155976ca0c44cd41cdcdd02726a7c32427740d2e"
  "drivers/builtin/src/bignum_core.c": "43b29e0afe052c12fba159ed78e9e0b3c7dd7d1d"
  "drivers/builtin/src/bignum_core.h": "dcad2eb3d613fd49e93555a3ff59bd5532b4a67c"
  "drivers/builtin/src/bignum_mod.c": "63d0c483d9eac4199af13e4c8e56e510a4600779"
  "drivers/builtin/src/bignum_mod.h": "e016f462c9e640126cdb2b384e8a142a68eaf90f"
  "drivers/builtin/src/bignum_mod_raw.c": "559408f76862ed5a4d19965a7f2fa274696c675a"
  "drivers/builtin/src/bignum_mod_raw.h": "5cbee11aec9937a80222027b055a99a1293d6ffe"
license: "Apache-2.0 OR GPL-2.0-or-later"
family: "-"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: true
date_pinned: "2026-12-17"
changed_since_previous: "Initial external pin for P-521 multi-library comparative review wave under campaign ecc-primitives."
---

# PIN-EXT-ext-mbedtls-p521: ECC Primitives (P-521): Mbed-TLS/TF-PSA-Crypto embedded C P-521

Mbed TLS embedded C NIST P-521 (SECP521R1) ECP/ECDSA/PSA driver and constant-time bignum core (tf-psa-crypto submodule of Mbed-TLS/mbedtls). Pinned read-only for campaign `ecc-primitives` to evaluate NIST P-521 (`secp521r1`) cross-library conformance, field/scalar arithmetic, constant-time discipline, and serialization edge cases alongside Bitcoin Core (`shrincsnet/bitcoin-dev` `src/crypto/p521.cpp`).

Submodule note: Official tf-psa-crypto submodule of Mbed-TLS/mbedtls@597f3930559b.

**Zero upstream interaction (protocol F4 & F5).** Read-only at commit-pinned blob URLs; zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `Mbed-TLS/TF-PSA-Crypto` (branch `development`)
- Commit: `146811368f4f4bc754964def303b5775ab5eed42` (SHA-1)
- Role: Embedded/hardware-wallet C NIST P-521 implementation (Mbed TLS 4.x TF-PSA-Crypto core)
- Lane: `as-deployed`
- License: `Apache-2.0 OR GPL-2.0-or-later`
- Verified file blobs: 15
