---
id: "COD-ext-wolfssl-p521-sp-p521"
type: "code-location"
title: "wolfSSL wolfCrypt P-521 ECC/ECDSA and SP-math (C64/C32/x86_64/ARM64/Cortex-M)"
summary: "wolfSSL wolfCrypt embedded/FIPS C and SP-math (C64/C32/x86_64/ARM64/Cortex-M) NIST P-521 ECC and ECDSA implementation."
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
  - pin: "PIN-EXT-ext-wolfssl-p521"
    path: "wolfcrypt/src/ecc.c"
    blob: "ae953ca896b37bd901d143aa7ea89dac7ff0478a"
    lines: "1-400"
    symbol: "ECC_SECP521R1, sp_521_* SP-math backends, wc_ecc_sign/verify"
    permalink: "https://github.com/wolfSSL/wolfssl/blob/f1bb58b3c66576dd626e5f1537071ca8dddcefec/wolfcrypt/src/ecc.c#L1-L400"
links:
  - type: "part-of"
    target: "IMP-ext-wolfssl-p521"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# wolfSSL wolfCrypt P-521 ECC/ECDSA and SP-math (C64/C32/x86_64/ARM64/Cortex-M)

Primary P-521 code location for `wolfSSL/wolfssl` (`wolfcrypt/src/ecc.c` plus 10 companion pinned files under `PIN-EXT-ext-wolfssl-p521`).

Pinned read-only via `PIN-EXT-ext-wolfssl-p521`. Structural summary in our own words; correctness is not judged here.
