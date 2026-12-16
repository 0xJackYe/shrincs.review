---
id: "COD-ext-openssl-ecc-p521"
type: "code-location"
title: "OpenSSL 64-bit constant-time NIST P-521 implementation (ecp_nistp521.c)"
summary: "K\u00e4sper/Langley 64-bit constant-time C implementation of NIST P-521 field reduction, complete/branchless point selection, and multi-scalar multiplication in OpenSSL."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-16"
updated: "2026-12-16"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-openssl-ecc"
    path: "crypto/ec/ecp_nistp521.c"
    blob: "c624295e90aa303dab9383daba0934a2cff0c019"
    lines: "1-2132"
    symbol: "felem_reduce; point_double; point_add; ec_GFp_nistp521_points_mul"
    permalink: "https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/ecp_nistp521.c#L1-L2132"
links:
  - type: "part-of"
    target: "IMP-ext-openssl-ecc"
  - type: "implements"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
license: "MIT"
---

# OpenSSL 64-bit constant-time NIST P-521 implementation (ecp_nistp521.c)

Battle-tested 64-bit C implementation of NIST P-521 (`crypto/ec/ecp_nistp521.c`, lines 1–2132). Key review focus: `felem_contract` canonical zero reduction for $2^{521}-1$, point-at-infinity handling, and `__uint128_t` portability.

Pinned read-only via `PIN-EXT-ext-openssl-ecc`. Structural summary in our own words; correctness is not judged here.
