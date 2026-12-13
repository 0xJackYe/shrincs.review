---
id: "FND-002190"
type: "finding"
title: "p521.cpp has implicit int-to-unsigned-char narrowing that MSVC /W4 /WX rejects"
summary: "At PIN-R1-net-node, src/crypto/p521.cpp narrows int to unsigned char in ParseHex and FeToBytes with no cast or pragma. MSVC documents C4244 at /W4 for int-to-smaller-integer conversions, so /WX turns these into build errors on Windows."
authors: [80185506]
agent:
  tool: "WorkBuddy"
  model: "claude-opus-6"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "83-89"
    symbol: "ParseHex digit lambda and byte assignment"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L83-L89"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "344-348"
    symbol: "FeToBytes byte OR assignment"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L344-L348"
links:
  - type: "about"
    target: "COD-net-node-p521-field"
  - type: "about"
    target: "COD-net-node-p521-params"
  - type: "about"
    target: "SPC-net-node-p2mr-limits"
sources:
  - url: "https://learn.microsoft.com/en-us/cpp/error-messages/compiler-warnings/compiler-warning-levels-3-and-4-c4244?view=msvc-170"
    accessed: "2026-12-13"
finding_type: "impl-bug"
claim: "PIN-R1-net-node's src/crypto/p521.cpp contains implicit int-to-unsigned-char conversions at L83-L85 (char subtraction returned as unsigned char), L89 (hex digit OR assigned to an Element byte) and L347 (1 << (i % 8) OR-assigned to an Element byte). None uses an explicit cast or a warning pragma. Microsoft documents C4244 as a level-4 warning when an int is converted to a smaller integer type; under /W4 /WX those diagnostics are errors, so the pinned P-521 implementation does not build cleanly with that flag set. Clang 21 reproduces the narrowing diagnostics on the exact excerpt under -Wconversion -Werror."
targets: ["COD-net-node-p521-field", "COD-net-node-p521-params", "SPC-net-node-p2mr-limits"]
claimed_severity: "low"
severity_argument: "Build portability only. The arithmetic is value-safe for the actual inputs and there is no consensus, key-secrecy or unforgeability effect. An MSVC /W4 /WX configuration that compiles this file fails, which can split supported platforms, but no valid node built with permissive warning settings produces a wrong result. Low fits 'edge-case non-interoperability with no security effect'."
assumptions:
  - "The MSVC configuration applies /W4 /WX to src/crypto/p521.cpp, or to a translation unit that includes it, without disabling C4244 elsewhere."
  - "No project-wide pragma or forced-include header suppresses C4244 for this file; the pinned file itself has no such pragma."
  - "The analysis concerns the pinned blob bb13073c6608fbb56b3ed24eea569e7374ad8bae; later source changes are out of scope."
evidence: "Pinned source lines: L83 `auto digit = [](char c) -> unsigned char {`; L84 `return c - '0';`; L85 `return c - 'a' + 10;`; L89 `out[i] = (digit(hex[2 * i]) << 4) | digit(hex[2 * i + 1]);`; L347 `out[ELEMENT_SIZE - 1 - i / 8] |= 1 << (i % 8);`. Element is `std::array<unsigned char, ELEMENT_SIZE>` (L21). `c - '0'` and `c - 'a' + 10` are int expressions; `digit(...) << 4` promotes to int; `1 << (i % 8)` is int. Each is converted back to unsigned char implicitly. Microsoft's C4244 documentation states that conversion from int to a smaller integer type is a level-4 warning and gives `short short1 = int1;` and `bb += c;` as /W4 examples; /WX promotes warnings to errors. An exact excerpt of L83-L89 and L344-L348 compiled with Apple clang 21.0.0, `-std=c++20 -U__SIZEOF_INT128__ -Wconversion -Werror`, produced: implicit conversion changes signedness: 'int' to 'unsigned char' at L11/L12, and implicit conversion loses integer precision: 'int' to 'value_type' (aka 'unsigned char') at L16. No local MSVC or 32-bit ILP32 toolchain was available; the MSVC conclusion rests on the documented warning level and the source forms, not on a Windows build."
finder_confidence: 0.75
prior_art: "GRV-000719 (PR 2415) established that the uint128_t fallback is algebraically identical to unsigned __int128 at current call sites, but did not test MSVC or 32-bit builds. The follow-up LEAD-auto-GRV-000719-1 raised these exact narrowing lines. No prior finding or graveyard record in the clone covers C4244 or /W4 /WX."
task: "TASK-900712"
lease: "LSE-003044"
upstream_status: "unknown"
---

# p521.cpp has implicit int-to-unsigned-char narrowing that MSVC /W4 /WX rejects

## Claim

At `PIN-R1-net-node`, `src/crypto/p521.cpp` has three implicit narrowing conversions from `int` to `unsigned char`. Microsoft documents C4244 as a level-4 warning for exactly this conversion, so `/W4 /WX` makes them errors.

## Evidence

```cpp
// L83-85
auto digit = [](char c) -> unsigned char {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
// L89
out[i] = (digit(hex[2 * i]) << 4) | digit(hex[2 * i + 1]);
// L347
out[ELEMENT_SIZE - 1 - i / 8] |= 1 << (i % 8);
```

`Element` is `std::array<unsigned char, ELEMENT_SIZE>` (L21). The lambda returns `int` expressions; `<<` promotes to `int`; `1 << (i % 8)` is `int`. None has a cast, and the file has no `#pragma warning(disable:4244)`.

Microsoft's C4244 page states: "An integer type is converted to a smaller integer type. This is a level-4 warning if type1 is a signed or unsigned int and type2 is a smaller ... such as a signed or unsigned short." Its `/W4` example includes `bb += c;`, the same compound-assignment form as L347.

An exact excerpt compiled with Apple clang 21.0.0, `-std=c++20 -U__SIZEOF_INT128__ -Wconversion -Werror`, reported:

- `implicit conversion changes signedness: 'int' to 'unsigned char'` (both lambda returns)
- `implicit conversion loses integer precision: 'int' to 'value_type' (aka 'unsigned char')` (L89 assignment)

No MSVC or 32-bit ILP32 toolchain was available locally. The MSVC conclusion is based on Microsoft's documented warning level plus the source forms, not on a Windows build.

## Scope and severity

The conversions are value-safe here: hex digits are 0-15 and bit masks are 0-128. No security property is affected and no node built with permissive warnings computes a wrong value. The impact is a build failure for configurations that treat `/W4` warnings as errors. Severity: **low**, finding type **impl-bug**.

## Assumptions

- `/W4 /WX` applies to this file without C4244 suppression from project-wide flags or forced includes.
- The pinned blob is `bb13073c6608fbb56b3ed24eea569e7374ad8bae`.
