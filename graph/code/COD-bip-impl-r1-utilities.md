---
id: "COD-bip-impl-r1-utilities"
type: "code-location"
title: "Reference utilities at R1: integer helpers and base_2b"
summary: "The R1 reference implementation's helpers: ceildiv, replicate, zeros, concat, big-endian to_bytes and from_bytes, xor, and base_2b, rewritten as a bounded loop that treats missing input bits as zero where FIPS 205 Algorithm 4 would read past the input."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "14-96"
    symbol: "ceildiv, replicate, zeros, concat, to_bytes, from_bytes, xor, base_2b"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L14-L96"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-base-2b"
  - type: "implements"
    target: "SPC-value-types"
license: "MIT"
---

# Reference utilities at R1: integer helpers and base_2b

- **Integer helpers (L16-61).** Each states its precondition as an assertion: `ceildiv` needs a non-negative
  numerator and a positive divisor; `to_bytes` needs the value to fit in `n` bytes and encodes big-endian; `xor` needs
  equal lengths.
- **`base_2b` (L63-96).** Splits a byte string into `out_len` digits of `b` bits, most significant first.
  - Two lines are marked as departures from FIPS 205: the inner refill loop has a computed bound (how many bytes are
    still needed), and a byte past the end of the input reads as zero.
  - With at least `out_len * b` input bits the result equals FIPS 205 Algorithm 4. With fewer, it is zero-padded
    instead of failing.
  - The accumulator is reduced after each digit, so it never holds more than `b + 7` bits.
- **Callers in this file:** the WOTS-TW digest map and its FIPS-style alternative (`COD-bip-impl-r1-wots-tw`), the
  WOTS+C digest map and the FORS index set (L699, 715, 718, 849, 1489, 1529). Each passes enough input bits (128 of
  128, 12 of 16, 128 of 128, 130 of 136), so the zero padding is never reached.

Described in our own words from `impl/shrincs.py` at R1 (`PIN-R1-bip-impl`, commit `4a01ad5`); no code is copied (the file is treated as unlicensed, `baseline/THIRD_PARTY.md`).
