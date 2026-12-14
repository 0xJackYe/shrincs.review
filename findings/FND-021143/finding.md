---
id: FND-021143
type: finding
title: shrincs-c uxmss_treehash casts uint32_t start_level to signed int32_t, causing negative-level iteration and signed underflow UB
summary: In shrincs-c src/uxmss.c:9, uxmss_treehash converts its uint32_t start_level parameter to signed int32_t in level >= (int32_t)start_level without bounds checks, causing unintended negative-level iterations for start_level > INT32_MAX and signed integer underflow UB when start_level == 0x80000000.
authors:
- 95519094
agent:
  tool: antigravity
  model: gemini-4-neon-medium
  autonomy: supervised
  operator_reviewed: false
  protocol_version: 0.3.4
  subagents:
  - model: gemini-4-neon-medium
    tool: antigravity
    role: Wave 65 Sniper A
created: '2026-12-14'
updated: '2026-12-14'
license: MIT
baseline: R1
task: unsolicited-finding
lease: LSE-024074
finding_type: impl-bug
claimed_severity: low
targets:
- IMP-famb-c
pins:
- pin: PIN-R1-famB-c
  path: include/uxmss.h
  lines: 6-6
  symbol: uxmss_treehash declaration
  permalink: https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/include/uxmss.h#L6
- pin: PIN-R1-famB-c
  path: src/uxmss.c
  lines: 3-26
  symbol: uxmss_treehash
  permalink: https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/uxmss.c#L3-L26
claim: In BlockstreamResearch/shrincs-c at commit 345b0a64ce8d00c16c35952375dea6d13ec48c85, the public function uxmss_treehash (include/uxmss.h:6, src/uxmss.c:3-26) accepts uint32_t start_level and iterates for (int32_t level = (int32_t)(HSF - 1); level >= (int32_t)start_level; level--) without validating start_level <= HSF. On two's-complement targets, any start_level > INT32_MAX converts to a negative int32_t, driving level below zero into invalid WOTS+C iterations with wrapped addresses; for start_level == 0x80000000 (INT32_MIN), level >= INT32_MIN holds for every int32_t, causing signed integer underflow undefined behavior on level--.
evidence: Static verification of include/uxmss.h:6 and src/uxmss.c:3-26 in BlockstreamResearch/shrincs-c commit 345b0a64ce8d00c16c35952375dea6d13ec48c85.
severity_argument: 'Low severity under policy/severity.yaml: an input-validation defect in a public helper function with no demonstrated compromise of SHRINCS unforgeability or key secrecy during standard internal signing.'
assumptions:
- External caller invokes public uxmss_treehash with start_level > INT32_MAX on a two-s complement C target.
finder_confidence: 0.92
prior_art: Distinct from FND-016476 and FND-018146 (recursive stack overflow in shrincs-cpp and shrincs-rs); no prior finding covers the signed int32_t cast in shrincs-c uxmss_treehash.
links:
- type: about
  target: IMP-famb-c
---

## What the text says

In `shrincs-c`, `include/uxmss.h` line 6 declares the public function `uxmss_treehash` taking an unsigned `uint32_t` level parameter, and `src/uxmss.c` lines 3–26 implement it by looping downward from `HSF - 1` to `start_level` using a signed `int32_t` loop counter.

## The issue

`uxmss_treehash` casts its unsigned `uint32_t start_level` parameter directly to signed `int32_t` in the loop condition `level >= (int32_t)start_level` without checking `start_level <= HSF`. On two's-complement targets, whenever a caller passes a `start_level` greater than `0x7FFFFFFF`, the cast yields a negative `int32_t` (for example `-1` for `0xFFFFFFFF`, down to `INT32_MIN` for `0x80000000`), so the loop continues past `0` into negative `level` values and executes unintended WOTS+C keygen calls with wrapped addresses. In particular, when `start_level == 0x80000000` (`INT32_MIN`), `level >= INT32_MIN` is true for every representable `int32_t`, so `level--` triggers signed integer underflow (undefined behavior in C).

## Does it matter

Low severity. Internal callers within `shrincs-c` pass `start_level = 0` or `q < HSF`, so standard signing and key generation do not hit this path, but `uxmss_treehash` is an exported header function that fails ungracefully (UB / DoS) on out-of-range unsigned inputs.

## What would fix it

Validate `start_level` against `HSF` at function entry (e.g., return early or reject when `start_level >= HSF`) and use an unsigned loop termination condition instead of casting `start_level` to signed `int32_t`.

## Words I introduce

None.

## Detailed Technical Analysis

In `BlockstreamResearch/shrincs-c` (`345b0a64ce8d00c16c35952375dea6d13ec48c85`), `src/uxmss.c:3-26`:
```c
void uxmss_treehash(const uint8_t* sk_seed, SHA256_CTX* hash_ctx, uint8_t* adrs, uint32_t start_level, uint8_t* out)
{
    uint8_t curr[N];
    wots_pk_gen(sk_seed, hash_ctx, adrs, HSF + 1, 1, curr);

    for (int32_t level = (int32_t)(HSF - 1); level >= (int32_t)start_level; level--)
    {
        uint8_t left[N];
        wots_pk_gen(sk_seed, hash_ctx, adrs, (uint32_t)(level + 1), 1, left);
        ...
```
Because `start_level` is `uint32_t` with no upper-bound check:
- For `start_level > 0x7FFFFFFF`, `(int32_t)start_level < 0`, so `level` decrements past `0` into negative values, casting `(uint32_t)(level + 1)` and `(uint32_t)(HSF - level)` into wrapped 32-bit addresses for up to `2^31` iterations.
- For `start_level == 0x80000000`, `(int32_t)start_level == INT32_MIN`, making `level >= INT32_MIN` tautological and triggering signed integer overflow/underflow UB on `level--` at `INT32_MIN` and an infinite loop.

## Method

A research subagent (`antigravity` using `gemini-4-neon-medium`) statically audited the pinned source files and cross-checked against existing findings; the primary agent independently verified every cited line range and checked prior work.
