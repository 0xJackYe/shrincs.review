---
id: "IMP-ext-mbedtls-p521"
type: "implementation"
title: "ECC Primitives (P-521): Mbed-TLS/TF-PSA-Crypto embedded C P-521"
summary: "Mbed TLS embedded C NIST P-521 (SECP521R1) ECP/ECDSA/PSA driver and constant-time bignum core (tf-psa-crypto submodule of Mbed-TLS/mbedtls)."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-mbedtls-p521"
    path: "drivers/builtin/src/ecp_curves.c"
    blob: "ecf64b98fc3d18ea65ed08137bcf1ee28584f2a9"
    lines: "1-400"
    symbol: "ecp_mod_p521, mbedtls_ecp_mul_restartable, mbedtls_ecdsa_sign/verify"
    permalink: "https://github.com/Mbed-TLS/TF-PSA-Crypto/blob/146811368f4f4bc754964def303b5775ab5eed42/drivers/builtin/src/ecp_curves.c#L1-L400"
links:
  - type: "cites"
    target: "PIN-EXT-ext-mbedtls-p521"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# ECC Primitives (P-521): Mbed-TLS/TF-PSA-Crypto embedded C P-521

Mbed TLS embedded C NIST P-521 (SECP521R1) ECP/ECDSA/PSA driver and constant-time bignum core (tf-psa-crypto submodule of Mbed-TLS/mbedtls).

Submodule note: Official tf-psa-crypto submodule of Mbed-TLS/mbedtls@597f3930559b.

Pinned read-only via `PIN-EXT-ext-mbedtls-p521` for campaign `ecc-primitives` (`constant_time_claim: true`, upstream license `Apache-2.0 OR GPL-2.0-or-later`, 15 verified files). Nothing from this repository is copied into `shrincs.review` (link-and-pin, protocol F4).
