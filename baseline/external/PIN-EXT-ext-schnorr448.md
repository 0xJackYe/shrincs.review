---
id: "PIN-EXT-ext-schnorr448"
type: "baseline-pin"
title: "ECC Primitives (Decaf448 Schnorr): BP-WG/schnorr448 constant-time Decaf448 Schnorr + C ABI"
summary: "Apache-2.0 constant-time RFC 9496 Decaf448 Schnorr, MuSig2, and BIP32 implementation exporting a freestanding C library (include/schnorr448.h) at 96710ea251ec."
key: "ext-schnorr448"
baseline: "EXT"
role: "Exploratory Bitcoin-targeted Decaf448 Schnorr/MuSig2 reference with freestanding C ABI (include/schnorr448.h)"
lane: "as-deployed"
repo: "BP-WG/schnorr448"
branch: "master"
commit: "96710ea251eceb396934b4457f611421f7b0b9f8"
object_format: "sha1"
paths:
  "LICENSE": "d9a10c0d8e868ebf8da0b3dc95bb0be634c34bfe"
  "README.md": "f2dbc42172cb42bdf9b40dd12523da6d4e4929a1"
  "include/schnorr448.h": "56882da8c8b8f608b5ac078170f5919a707eefa6"
  "src/bip32.zig": "bfcd69fb196ceb55f14233c88dd82f4f694b7b3f"
  "src/c_api.zig": "a0243f05045593318e11b63919b7326aa06f97f0"
  "src/hash.zig": "0e6a7d0454b500b443bbc4e86eda1baf7bafd5e0"
  "src/musig2.zig": "1969a40bf1f0720fbd18d5e12cb7206264332dbc"
  "src/root.zig": "ca0328b53799459c8e55f4d2a947720dde5861a3"
  "src/schnorr.zig": "23fa60ecdb375b0c8efcee25f505cf06657b0232"
  "tests/conformance.zig": "87ae2936c27f3617c8f6b8a00c9e739213357a00"
  "tests/field.zig": "f1aa1e3a2c220945b7195ac3819cc1f680ad9e2b"
  "tests/profile.txt": "4377fe99b4b5b1c69f8e61acac9040edcd8695b9"
  "tests/reference.py": "5da445062a0b6b1293c2a7b3d8084ff9cd588691"
license: "Apache-2.0"
family: "-"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: true
date_pinned: "2026-12-16"
changed_since_previous: "Initial external pin for campaign ecc-primitives (P-521 & Decaf448 cryptographic primitive review lane)."
---

# PIN-EXT-ext-schnorr448: ECC Primitives (Decaf448 Schnorr): BP-WG/schnorr448 constant-time Decaf448 Schnorr + C ABI

Greenfield Apache-2.0 constant-time RFC 9496 Decaf448 Schnorr, MuSig2, and BIP32 implementation (`BP-WG/schnorr448`) written in Zig and exporting a freestanding C ABI (`include/schnorr448.h`, `src/c_api.zig`, `src/schnorr.zig`, `src/musig2.zig`, `src/bip32.zig`) with RFC 9496 conformance tests. **Non-normative exploratory target:** pinned read-only to evaluate concrete Decaf448 Schnorr Bitcoin integration semantics, C ABI boundary safety, and differential parity against RFC 9496.

**Zero upstream interaction (protocol F4 & F5).** Read-only at commit-pinned blob URLs; zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `BP-WG/schnorr448` (branch `master`)
- Commit: `96710ea251eceb396934b4457f611421f7b0b9f8` (SHA-1)
- Role: Exploratory Bitcoin-targeted Decaf448 Schnorr/MuSig2 reference with freestanding C ABI (include/schnorr448.h)
- Lane: `as-deployed`
- License: `Apache-2.0`
- Verified file blobs: 13
- Constant-time claim: yes (timing side-channel claims are in scope where supported by concrete evidence, 01 §3.5)

## Permalinks

- Repository at pinned commit: https://github.com/BP-WG/schnorr448/tree/96710ea251eceb396934b4457f611421f7b0b9f8
- `LICENSE`: https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/LICENSE
- `README.md`: https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/README.md
- `include/schnorr448.h`: https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/include/schnorr448.h
- `src/bip32.zig`: https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/bip32.zig
- `src/c_api.zig`: https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/c_api.zig
- `src/hash.zig`: https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/hash.zig
- `src/musig2.zig`: https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/musig2.zig
- `src/root.zig`: https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/root.zig
- `src/schnorr.zig`: https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/schnorr.zig
- `tests/conformance.zig`: https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/tests/conformance.zig
- `tests/field.zig`: https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/tests/field.zig
- `tests/profile.txt`: https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/tests/profile.txt
