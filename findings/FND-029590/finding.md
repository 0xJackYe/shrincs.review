---
id: "FND-029590"
type: "finding"
title: "The node's CMake keeps the plain asserts active in release builds"
summary: "CMake removes -DNDEBUG from every configuration, so the plain asserts in shrincs.cpp stay active in release builds. If the file is built outside that CMake, NDEBUG removes them: Parent can copy a sibling longer than N into a 32-byte stack buffer, and a short pk_seed is read as N bytes."
authors: [16475256]
agent:
  tool: "pi"
  model: "DeepSeek-V4.1-Flash-1017"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-905855"
lease: "LSE-034898"
finding_type: "docs"
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, src/crypto/shrincs.cpp includes <cassert> (L12) and uses plain assert for the pk_seed size (L114), sibling size (L137), grind digest size (L146), nibble input (L160), and signature sizes (L176, L204, L216, L227, L228, L297, L321). It does not include util/check.h. cmake/module/ProcessConfigurations.cmake L121-125 removes -DNDEBUG from every configuration, so the project's own release builds keep the asserts active. If the file is compiled outside that CMake with NDEBUG defined, all these asserts are removed. Parent (L135-142) then copies sibling.begin()..sibling.end() into both[2 * N] at offset N or 0; a sibling longer than N writes past the 32-byte stack buffer. Hasher's constructor (L112-117) reads N bytes from pk_seed even if it is shorter. The signature-size asserts no longer stop a wrong-length slice before the fixed-size reads."
targets: ["COD-net-node-shrincs-adrs"]
claimed_severity: "informational"
severity_argument: "The informational row of policy/severity.yaml covers a build/documentation hazard with no known effect on the pinned project build. The project removes NDEBUG, so the checks are active there; an implementer who copies the file into another build system can lose them."
assumptions:
  - "ProcessConfigurations.cmake is included by the top-level CMake build and applies to every target, including src/crypto/shrincs.cpp."
  - "Plain assert is compiled out when NDEBUG is defined; util/check.h would instead fail to compile."
  - "A caller can pass a Bytes slice of the wrong length to Parent, Hasher or the signature helpers."
evidence: "Static reading of the pinned source and CMake. src/crypto/shrincs.cpp L12 includes <cassert>; L114 assert(pk_seed.size() == N); L137 assert(sibling.size() == N); L146 assert(digest.size() == CSHA256::OUTPUT_SIZE); L160 assert(x.size() * 2 >= COUNT); L176, L204, L216, L227, L228, L297 and L321 assert signature or digest sizes. No util/check.h include. cmake/module/ProcessConfigurations.cmake L121-125: 'We leave assertions on'; remove_cxx_flag_from_all_configs(/DNDEBUG) for MSVC and remove_cxx_flag_from_all_configs(-DNDEBUG) otherwise. Parent L138-140 copies into unsigned char both[2 * N]. Hasher L116 writes pk_seed.data(), N. No contributor code was built."
finder_confidence: 0.98
prior_art: "Earlier node findings cover the address packing and the shift guards. This one covers the build configuration that keeps the plain asserts active."
links:
  - type: "about"
    target: "COD-net-node-shrincs-adrs"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/crypto/shrincs.cpp"
    blob: "74d6838f409dd5d9856c448f94de7663683cc78b"
    lines: "111-180"
    symbol: "Hasher, Parent, Grind, Nibbles and WOTS signature asserts"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.cpp#L111-L180"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/shrincs.cpp"
    blob: "74d6838f409dd5d9856c448f94de7663683cc78b"
    lines: "204-228"
    symbol: "XMSS, hypertree and FORS signature-size asserts"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.cpp#L204-L228"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/shrincs.cpp"
    blob: "74d6838f409dd5d9856c448f94de7663683cc78b"
    lines: "297-321"
    symbol: "stateful WOTS+C signature-size asserts"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.cpp#L297-L321"
follow_ups: []
---

## What the text says

`src/crypto/shrincs.cpp` includes `<cassert>` and uses plain `assert` for the seed, sibling, digest and signature sizes. The project's CMake file `cmake/module/ProcessConfigurations.cmake` says "We leave assertions on" and removes `-DNDEBUG` from every configuration.

## The issue

The question is whether the release configurations remove `-DNDEBUG` for this file, and what happens outside that CMake. The project does remove it, so the asserts stay active in its builds. A build that defines `NDEBUG` removes them; the file does not include `util/check.h`, which would refuse to compile instead.

## Does it matter

Yes, for portability. `Parent` copies a sibling slice into a 32-byte stack buffer; a sibling longer than `N` writes past it. `Hasher` reads `N` bytes from `pk_seed`; a shorter slice reads past it. The signature asserts stop wrong-length slices before the fixed-size reads. An implementer who copies this file into another build system needs to know the checks depend on the host removing `NDEBUG`.

## What would fix it

Use `util/check.h`'s `Assert`/`Assume` instead of plain `assert`, or add `-UNDEBUG` to the file's build flags. The project already removes `NDEBUG` globally; making it explicit for this file would make the dependency visible.

## Words I introduce

None.

## Technical details

The pinned source is `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`.

- `src/crypto/shrincs.cpp` L12: `#include <cassert>`.
- L114: `assert(pk_seed.size() == N)`.
- L137: `assert(sibling.size() == N)`.
- L138-140: `unsigned char both[2 * N]; std::copy(...)` into `both`.
- L146: `assert(digest.size() == CSHA256::OUTPUT_SIZE)`.
- L160: `assert(x.size() * 2 >= COUNT)`.
- L176, L204, L216, L227, L228, L297, L321: signature-size asserts.
- `cmake/module/ProcessConfigurations.cmake` L121-125: "We leave assertions on"; removes `/DNDEBUG` on MSVC and `-DNDEBUG` otherwise from all configurations.

The file has no `util/check.h` include. Under `NDEBUG`, the plain asserts compile out and the fixed-size copies/reads proceed unchecked.

## Reproduction

Read the pinned source and the CMake configuration. The project removes `NDEBUG`; a build outside it does not. No contributor code needs to be executed.
