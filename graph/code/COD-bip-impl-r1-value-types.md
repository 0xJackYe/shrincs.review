---
id: "COD-bip-impl-r1-value-types"
type: "code-location"
title: "Reference value-type annotations and typed errors at R1"
summary: "New at R1: Bytes, Array and UInt annotations recorded as typing metadata, a note that entry assertions are preconditions and output ranges postconditions, and a Result type whose failures are the Err-wrapped InvalidFxmssStructure, WotsCGrindExhausted and ContextTooLong."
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
    lines: "171-250"
    symbol: "LEN, UINT, Bytes, Array, UInt8-UInt64, Err, Result, ShrincsError and subclasses"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L171-L250"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-value-types"
  - type: "implements"
    target: "SPC-signing-fallibility"
license: "MIT"
---

# Reference value-type annotations and typed errors at R1

- **Semantics (L171-181).** A comment block says every quantity is an exact integer and an annotation states a range,
  not a storage type. Entry assertions are caller preconditions; a stated output range is a postcondition. It also
  claims no entry assertion can fail when the inputs of keygen, sign and verify meet their annotations.
- **Annotations (L183-222).** `Bytes[n]`, `Bytes[a:b]` and `Array[T, n]` build `typing.Annotated` types carrying a
  length record; `UInt8` to `UInt64` carry a bit width. Python does not enforce `Annotated` metadata at run time, and
  the mypy plugin checks only the base types (`COD-bip-tools-mypy-plugin`). So the ranges are documentation, and
  only the `assert` statements execute.
- **Errors (L225-250).** `Result` is either the success value or `Err(error)`. Three error values derive from
  `ShrincsError`:
  - `InvalidFxmssStructure`: unknown shape, or balanced depth above the cap.
  - `WotsCGrindExhausted`: no grinding counter gave the constant sum.
  - `ContextTooLong`: context over 255 bytes.
- **Consequence.** A port that relies on the annotations instead of the asserts for input checking checks nothing.
  Wire-format checks have to be written out, as `shrincs_verify` does for lengths.

Described in our own words from `impl/shrincs.py` at R1 (`PIN-R1-bip-impl`, commit `4a01ad5`); no code is copied (the file is treated as unlicensed, `baseline/THIRD_PARTY.md`).
