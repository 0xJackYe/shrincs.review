---
id: "COD-ext-mbedtls-p521-ecp-p521"
type: "code-location"
title: "Mbed TLS TF-PSA-Crypto C SECP521R1 ECP, ECDSA, and bignum_mod arithmetic"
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
  - type: "part-of"
    target: "IMP-ext-mbedtls-p521"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# Mbed TLS TF-PSA-Crypto C SECP521R1 ECP, ECDSA, and bignum_mod arithmetic

Primary P-521 code location for `Mbed-TLS/TF-PSA-Crypto` (`drivers/builtin/src/ecp_curves.c` plus 14 companion pinned files under `PIN-EXT-ext-mbedtls-p521`).

Submodule note: Official tf-psa-crypto submodule of Mbed-TLS/mbedtls@597f3930559b.

Pinned read-only via `PIN-EXT-ext-mbedtls-p521`. Structural summary in our own words; correctness is not judged here.
