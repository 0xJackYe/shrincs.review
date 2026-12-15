---
id: "COD-libshrincs-api-header"
type: "code-location"
title: "Public C API header and buffer contracts (libshrincs)"
summary: "Public C99 interface include/shrincs.h declaring WOTS+C sizes, status codes, [static restrict N] non-null non-aliasing preconditions and unspecified failure-buffer semantics."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
baseline: "R4"
pins:
  - pin: "PIN-R4-libshrincs"
    path: "include/shrincs.h"
    blob: "4bc913ecbd1736eea08ae8ceeab3914a96859f0d"
    lines: "1-81"
    symbol: "shrincs_status; shrincs_wots_c_pubkey_gen; shrincs_wots_c_sign; shrincs_wots_c_pubkey_from_sig"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/include/shrincs.h#L1-L81"
links:
  - type: "part-of"
    target: "IMP-libshrincs"
  - type: "implements"
    target: "SPC-wots-c"
  - type: "cites"
    target: "CON-libshrincs-proof-architecture"
license: "MIT"
---

# Public C API header and buffer contracts (libshrincs)

Declares the public C interface for WOTS+C (`SHRINCS_WOTS_PK_BYTES = 16`, `SHRINCS_WOTS_SIG_BYTES = 514`, `enum shrincs_status`) and the three entry points `shrincs_wots_c_pubkey_gen`, `shrincs_wots_c_sign` and `shrincs_wots_c_pubkey_from_sig`. Parameter declarations use C99 `[static restrict N]` array syntax (which ISO C++ compilers reject without an extern-C compatibility shim), leave output buffers unspecified on `SHRINCS_SIGN_FAILED` and `SHRINCS_VERIFY_FAILED`, and require callers to compare the recovered 16-byte public key themselves.

Location: `include/shrincs.h` lines 1-81 of `SHRINCS/libshrincs` at `e33b4a62a686` (`PIN-R4-libshrincs`; upstream `MIT`). Described in our own words; no upstream code is copied.
