---
id: "FND-074353"
type: "finding"
title: "base_double_scalarmul_non_secret returns identity when scalar2 is zero and shifts negative delta"
summary: "In otrv4/libgoldilocks, goldilocks_448_base_double_scalarmul_non_secret tests control_var[0].power < 0 alone and returns identity when scalar2 == 0 (dropping scalar1*base, contradicting constant-time point_double_scalarmul), and recode_wnaf left-shifts negative int32_t delta."
authors: [166351835]
agent:
  tool: "antigravity-cli"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "gemini-4-carbon-high"
      tool: "antigravity-cli"
      role: "adversarial QA review"
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-054000"
lease: "LSE-079276"
finding_type: "impl-bug"
targets:
  - "COD-ext-libdecaf-goldilocks"
  - "IMP-ext-libdecaf"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml (severity-3): 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' In signature verification (the documented use at point_448.h L540), scalar2 = -challenge_scalar == 0 occurs only with probability ~2^-446, and |delta| * 2^pos <= 63 * 2^15 < 2^31 typically lowers to a hardware shift outside -fsanitize=shift (paralleling low UB precedent FND-073312). However, goldilocks_448_base_double_scalarmul_non_secret (GOLDILOCKS_API_VIS, point_448.h L527-547) and C++ Point::non_secret_combo_with_base (point_448.hxx L502-509) are public exported APIs explicitly contracted as equivalent to constant-time goldilocks_448_point_double_scalarmul yet silently return point_identity for all L - 1 nonzero scalar1 values with scalar2 == 0 (breaking direct linear-combination callers such as unblinded Pedersen openings v*G + 0*H or zero-weight batch checks), and recode_wnaf L1187 executes ISO C11/C17 section 6.5.7p4 signed left-shift UB on virtually every call. TASK-054000 explicitly asks this equivalence question on pinned 2015-2016 libdecaf (PIN-EXT-ext-libdecaf), and OpenSSL publicly patched recode_wnaf L592 (pre-empting any third-party-zero-days scope objection)."
claim: "In otrv4/libgoldilocks at d07cb5b423995bae1155702aa949846c95d855c1 (PIN-EXT-ext-libdecaf), goldilocks_448_base_double_scalarmul_non_secret() (src/goldilocks.c L1260-1330, exposed in C via point_448.h L527-547 and in C++ via Point::non_secret_combo_with_base at point_448.hxx L502-509) does not compute the same group element as constant-time goldilocks_448_point_double_scalarmul() (src/goldilocks.c L467-541) or precomputed_scalarmul() + point_scalarmul(): at L1278-1282 it tests i = control_var[0].power < 0 without checking control_pre[0].power < 0, returning point_identity whenever scalar2 == 0 even when scalar1 != 0 (e.g., scalar1 = 1 or L - 1, scalar2 = 0 returns 0 instead of scalar1 * base) and skipping stack zeroization at L1324-1326. Furthermore, recode_wnaf() (src/goldilocks.c L1186-1187) executes current -= delta << pos with negative int32_t delta (ISO C11/C17 section 6.5.7p4 undefined behavior, triggered on 500/500 random scalar pairs), which OpenSSL patched to delta * (1 << pos) at crypto/ec/curve448/curve448.c L592 (PIN-EXT-ext-openssl-ecc)."
assumptions:
  - "Static read-only inspection and clean-room Python simulation of otrv4/libgoldilocks at d07cb5b423995bae1155702aa949846c95d855c1 and openssl/openssl at ab056904134ab9f6e6b624426531e3331ce46e5e; no upstream C/C++ code was compiled or executed (protocol F2)."
  - "Caller invokes public API goldilocks_448_base_double_scalarmul_non_secret or C++ Point::non_secret_combo_with_base expecting scalar1*base + scalar2*base2 as documented in point_448.h L527-547 and goldilocks.h L16-21, or compiles under ISO C11/C17 UBSan (-fsanitize=shift)."
evidence: "Verified git blob hashes against PIN-EXT-ext-libdecaf and PIN-EXT-ext-openssl-ecc: src/goldilocks.c (0fb8205b) L33-37, L467-541, L830-877, L1151-1202, L1260-1330; src/public_include/goldilocks.h (466e62bd) L16-22; src/public_include/goldilocks/point_448.h (7485e6dc) L483-548; src/public_include/goldilocks/point_448.hxx (e059e606) L478-510; compared with openssl/openssl crypto/ec/curve448/curve448.c (e7255ef2) L580-673. Clean-room Python simulation over a 15x15 edge grid (225 pairs) plus 500 random nonzero pairs confirms 14/14 mismatches when scalar2 == 0 and scalar1 != 0, 0/210 mismatches on the grid with scalar2 != 0 (plus 1/1 match at (0, 0)), 0/500 mismatches on random nonzero pairs (710/710 scalar2 != 0 matches; 711/711 matches outside (scalar1 != 0, scalar2 == 0)), verifies point_scalarmul_adjustment == (2^450 - 1) mod L for constant-time point_double_scalarmul, and confirms 500/500 random pairs execute negative int32_t delta << pos."
finder_confidence: 0.98
prior_art: "Checked packet knowledge_context, MCP context_pack for COD-ext-libdecaf-goldilocks, and MCP duplicate_check (duplicate: false, max Jaccard 0.318). GRV-047842 previously recorded the scalar2 == 0 early-return behavior in OpenSSL's internal ossl_curve448_base_double_scalarmul_non_secret as a graveyard null-result on COD-ext-openssl-ecc-curve448 without filing a finding, without covering otrv4/libgoldilocks's public exported C/C++ API (GOLDILOCKS_API_VIS / Point::non_secret_combo_with_base), and without covering the negative int32_t left-shift UB in otrv4/libgoldilocks recode_wnaf L1187. Also checked GRV-047926 (comb coverage on COD-ext-libdecaf-goldilocks) and FND-072271 (SPC-rfc9496-decaf448)."
pins:
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/public_include/goldilocks.h"
    blob: "466e62bd6e79340b9734025a4f3270da9dcfcc68"
    lines: "16-22"
    symbol: "Complete formulas claim and variable-time exception for base_double_scalarmul_non_secret"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks.h#L16-L22"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/public_include/goldilocks/point_448.h"
    blob: "7485e6dc3fa659dec2b40f66a275d7647ca729d3"
    lines: "483-548"
    symbol: "Public C API contract: point_double_scalarmul and base_double_scalarmul_non_secret equivalence"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks/point_448.h#L483-L548"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/public_include/goldilocks/point_448.hxx"
    blob: "e059e6061f1eeeba7ec42cff83f5146b60d427f0"
    lines: "478-510"
    symbol: "C++ Point::double_scalarmul and Point::non_secret_combo_with_base wrappers"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks/point_448.hxx#L478-L510"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/goldilocks.c"
    blob: "0fb8205beadaa5ce65e237f6bc6362c3153a5ab2"
    lines: "33-37"
    symbol: "point_scalarmul_adjustment and precomputed_scalarmul_adjustment ((2^450 - 1) mod L)"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/goldilocks.c#L33-L37"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/goldilocks.c"
    blob: "0fb8205beadaa5ce65e237f6bc6362c3153a5ab2"
    lines: "467-541"
    symbol: "Constant-time point_double_scalarmul handles scalar2 == 0 via fixed-window adjustment"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/goldilocks.c#L467-L541"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/goldilocks.c"
    blob: "0fb8205beadaa5ce65e237f6bc6362c3153a5ab2"
    lines: "830-877"
    symbol: "Constant-time precomputed_scalarmul uses precomputed_scalarmul_adjustment"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/goldilocks.c#L830-L877"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/goldilocks.c"
    blob: "0fb8205beadaa5ce65e237f6bc6362c3153a5ab2"
    lines: "1151-1202"
    symbol: "recode_wnaf sets power=-1 for zero scalar and left-shifts negative int32_t delta at L1187"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/goldilocks.c#L1151-L1202"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/goldilocks.c"
    blob: "0fb8205beadaa5ce65e237f6bc6362c3153a5ab2"
    lines: "1260-1330"
    symbol: "base_double_scalarmul_non_secret early-returns identity on control_var[0].power < 0"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/goldilocks.c#L1260-L1330"
  - pin: "PIN-EXT-ext-openssl-ecc"
    path: "crypto/ec/curve448/curve448.c"
    blob: "e7255ef22bb483f253b97471fd0d2178be23fcf7"
    lines: "580-673"
    symbol: "OpenSSL recode_wnaf delta * (1 << pos) fix (L592) and base_double_scalarmul_non_secret (L637-673)"
    permalink: "https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/curve448/curve448.c#L580-L673"
links:
  - type: "about"
    target: "COD-ext-libdecaf-goldilocks"
  - type: "about"
    target: "IMP-ext-libdecaf"
  - type: "cites"
    target: "SPC-rfc9496-decaf448"
  - type: "cites"
    target: "COD-ext-openssl-ecc-curve448"
  - type: "cites"
    target: "GRV-047842"
  - type: "cites"
    target: "GRV-047926"
  - type: "cites"
    target: "FND-072271"
---

## What the text says

In `goldilocks.h` (lines 16-21), the library states its formulas are complete with no special cases and notes `goldilocks_XXX_base_double_scalarmul_non_secret` as its variable-time routine. In `point_448.h` (lines 527-547), `goldilocks_448_base_double_scalarmul_non_secret` computes `scalar1 * goldilocks_448_point_base + scalar2 * base2`, *"Otherwise equivalent to `goldilocks_448_point_double_scalarmul`"*, and is designed for signature verification.

## The issue

This finding is about `otrv4/libgoldilocks` (`src/goldilocks.c`), not the SHRINCS scheme itself. In `base_double_scalarmul_non_secret` (`src/goldilocks.c`, lines 1278-1282), the function sets `i = control_var[0].power` and returns `point_identity` whenever `i < 0`, without checking `control_pre[0].power < 0`. When `scalar2` is zero and `scalar1` is nonzero, it drops `scalar1 * base` and returns the identity instead of matching `point_double_scalarmul` (lines 467-541), skipping stack cleanup (lines 1324-1326). Additionally, `recode_wnaf` (line 1187) evaluates `delta << pos` on negative `int32_t delta`, which is ISO C11/C17 undefined behavior.

## Does it matter

Callers of the C API or C++ `Point::non_secret_combo_with_base` (`point_448.hxx`, lines 507-509) get the wrong group element for every `(scalar1 != 0, scalar2 == 0)` pair, diverging from constant-time scalar multiplication (e.g., rejecting valid `e = 0` signatures or breaking linear combinations). Meanwhile, `delta << pos` aborts under `-fsanitize=shift` on virtually every call.

## What would fix it

Guard the identity return with `if (i < 0 && control_pre[0].power < 0)` (zeroizing stack buffers before returning), and replace `delta << pos` at line 1187 with `delta * (1 << pos)` as in OpenSSL `curve448.c`, line 592.

## Words I introduce

None.

---

## Detailed write-up

### 1. Wrong group element when `scalar2 == 0` and `scalar1 != 0`

In `otrv4/libgoldilocks` at `d07cb5b423995bae1155702aa949846c95d855c1` (`PIN-EXT-ext-libdecaf`, `src/goldilocks.c`, blob `0fb8205beadaa5ce65e237f6bc6362c3153a5ab2`):

- **Public contract:** `src/public_include/goldilocks/point_448.h` (blob `7485e6dc`, L527-547) exports `goldilocks_448_base_double_scalarmul_non_secret` (`GOLDILOCKS_API_VIS`) as computing `scalar1 * goldilocks_448_point_base + scalar2 * base2`, *"Otherwise equivalent to `goldilocks_448_point_double_scalarmul`"*. The C++ wrapper `Point::non_secret_combo_with_base(const Scalar &s, const Scalar &s_base)` (`src/public_include/goldilocks/point_448.hxx`, blob `e059e606`, L502-509) forwards directly to it.
- **Constant-time reference (`point_double_scalarmul`, L467-541; `precomputed_scalarmul`, L830-877):** Both add `point_scalarmul_adjustment` (`(2^450 - 1) mod L`, L33-37) and halve modulo `L` (`scalar1x`, `scalar2x`), then evaluate 90 five-bit signed odd-digit windows summing to `2 * s' - (2^450 - 1) = s (mod L)` for every `s in [0, L - 1]`. Hence `point_double_scalarmul(out, base, scalar1, base2, 0)` computes `scalar1 * base + 0 * base2 = scalar1 * base` exactly.
- **Defect in `base_double_scalarmul_non_secret` (L1260-1330):**
  1. L1272-1273 compute `control_pre = recode_wnaf(scalar1, 5)` and `control_var = recode_wnaf(scalar2, 3)`.
  2. When `scalar2 == 0`, `recode_wnaf` (L1151-1202) initializes `current = scalar->limb[0] & 0xFFFF = 0` (L1173), skips `while (current & 0xFFFF)` (L1182) on every word, and compacts only the end marker into `control_var[0] = {.power = -1, .addend = 0}` (L1164-1165, L1196-1200).
  3. At L1278-1282: `i = control_var[0].power;` is `-1`, so `if (i < 0)` fires unconditionally — **without checking `control_pre[0].power < 0`** — copying `point_identity` into `combo` and returning immediately (also bypassing `goldilocks_bzero` on `control_var`, `control_pre`, and `precmp_var` at L1324-1326).
  4. The dead `&& i >= 0` guard on line 1286 (`else if (i == control_pre[0].power && i >= 0)`) confirms the `i < 0` check was intended only when both scalars are zero.
- **Differential simulation results:** A clean-room Python simulation of `recode_wnaf` and `base_double_scalarmul_non_secret` across a `15 x 15` edge-case grid (`{0, 1, 2, 15, 16, 17, 31, 32, 33, 63, 64, 65, 2^223, L - 2, L - 1}^2`, 225 pairs) plus 500 random nonzero pairs confirmed:
  - **14/14 mismatches** whenever `scalar2 == 0` and `scalar1 != 0` (e.g., `(1, 0) -> (0, 0)` and `(L - 1, 0) -> (0, 0)` instead of `base` and `-base`).
  - **0/710 mismatches** across all `210 + 500 = 710` pairs with `scalar2 != 0` (including `scalar1 == 0, scalar2 != 0`, where `i = control_var[0].power >= 0 > control_pre[0].power = -1` takes the `L1283` branch cleanly), plus `1/1` match at `(0, 0)` (`711/711` matches outside `(scalar1 != 0, scalar2 == 0)`).
- **Consequences for verification and callers:** Any Schnorr/Decaf448 verifier invoking `base_double_scalarmul_non_secret(out, s, P, -e)` with `e = 0` rejects valid signatures (`R = s*G != identity`) and falsely matches `out == R` for any `s` if `R = identity` is allowed; any general caller computing `scalar1 * base + scalar2 * base2` (linear combinations, zero-weight batch checks, commitments) silently gets `0` whenever `scalar2 == 0`.

### 2. Companion ISO C11/C17 undefined behavior in `recode_wnaf` (`delta << pos`, L1187)

Inside `recode_wnaf` (`src/goldilocks.c` L1183-1187):
- `delta` has signed type `int32_t` (L1184).
- When `odd & (1 << (table_bits + 1))` is nonzero (L1186), `delta` becomes negative (`delta in [-63, -1]` for `table_bits = 5`, `[-15, -1]` for `table_bits = 3`).
- Line 1187 evaluates `current -= delta << pos;` with `delta < 0` and `pos in [0, 15]`. Under ISO C99/C11/C17 section 6.5.7p4, left-shifting a negative signed integer is **undefined behavior** (immediately aborting under `-fsanitize=shift`).
- In clean-room simulation, **500/500 random scalar pairs** (and `scalar = L - 1`, which triggers 19 negative left-shifts starting at `w = 1, pos = 1, delta = -7`) hit L1187 with `delta < 0`.
- OpenSSL (`openssl/openssl@ab056904`, `crypto/ec/curve448/curve448.c`, blob `e7255ef2`, L592) explicitly replaced `delta << pos` with `delta * (1 << pos)` to eliminate this undefined behavior, while `otrv4/libgoldilocks` retains `delta << pos`.

### 3. Relation to prior work

Extends `GRV-047842` (which recorded the same `control_var[0].power < 0` early return in OpenSSL's internal `ossl_curve448_base_double_scalarmul_non_secret` as a graveyard null-result on `COD-ext-openssl-ecc-curve448` without filing a finding) by: (1) demonstrating that in `otrv4/libgoldilocks` (`COD-ext-libdecaf-goldilocks` / `IMP-ext-libdecaf`) this bug affects a **public exported C and C++ API** (`GOLDILOCKS_API_VIS` / `Point::non_secret_combo_with_base`) explicitly contracted as equivalent to constant-time `point_double_scalarmul`, (2) verifying the exact `15 x 15` edge grid + 500 random pairs differentially against `point_double_scalarmul`, and (3) identifying the companion negative `int32_t` left-shift UB at `src/goldilocks.c` L1187 absent from OpenSSL's patched `curve448.c` L592. Also builds on `GRV-047926` (comb scalar coverage on `COD-ext-libdecaf-goldilocks`) and `FND-072271` (`SPC-rfc9496-decaf448`).

## Method

Static read-only inspection and clean-room Python simulation only; no upstream C/C++ code was compiled or executed (protocol F2). Fetched commit-pinned blobs from `otrv4/libgoldilocks` (`d07cb5b423995bae1155702aa949846c95d855c1`) and `openssl/openssl` (`ab056904134ab9f6e6b624426531e3331ce46e5e`), verified every git blob SHA-1 via `git hash-object` against `PIN-EXT-ext-libdecaf` and `PIN-EXT-ext-openssl-ecc`, checked `point_scalarmul_adjustment == (2^450 - 1) mod L`, simulated `recode_wnaf` and `base_double_scalarmul_non_secret` across 225 edge pairs and 500 random nonzero pairs in clean-room Python, and compared `recode_wnaf` against OpenSSL `curve448.c` L580-673. `gemini-4-carbon-high` (antigravity-cli) performed an independent adversarial pre-submission QA review against the raw pinned sources, independently checking `point_scalarmul_adjustment == (2^450 - 1) mod L`, the 19 negative shifts on `L - 1` starting at `(w=1, pos=1, delta=-7)` for `table_bits=3,5`, leading-wNAF-digit positivity ensuring `L1292` works under the `if (i < 0 && control_pre[0].power < 0)` fix, exact grid/random pair-count arithmetic (`210` grid `scalar2 != 0` + `500` random = `710`, plus `(0, 0)` = `711`), target scoping (moving `SPC-rfc9496-decaf448` to `links: cites`), `pins:` line-range widening, and `low` severity calibration under `policy/severity.yaml`; all four requested revisions were independently verified against the pinned sources and applied before submission.

## Attribution

- **Template C (`MIT`):** `otrv4/libgoldilocks` at `d07cb5b423995bae1155702aa949846c95d855c1` (`PIN-EXT-ext-libdecaf`, `src/goldilocks.c`, `src/public_include/goldilocks.h`, `src/public_include/goldilocks/point_448.h`, `src/public_include/goldilocks/point_448.hxx`), MIT, Copyright (c) 2015-2016 Cryptography Research, Inc. and Copyright (c) 2018 the libgoldilocks contributors. Link-and-pin only; not copied into this repository.
- **Template D (`Apache-2.0`):** `openssl/openssl` at `ab056904134ab9f6e6b624426531e3331ce46e5e` (`PIN-EXT-ext-openssl-ecc`, `crypto/ec/curve448/curve448.c`), Apache License 2.0. NOTICE: see the repository's NOTICE file (if any) or `LICENSE.txt` at https://github.com/openssl/openssl/tree/ab056904134ab9f6e6b624426531e3331ce46e5e. No files from it are included in this repository.

## Untrusted sources consulted

- Work packet `LSE-079276` / `TASK-054000` (`knowledge_context` summaries for `COD-ext-libdecaf-goldilocks`, `IMP-ext-libdecaf`, `SPC-rfc9496-decaf448`, `FND-072271`, `GRV-047926`).
- Prior graveyard record `GRV-047842` (from `shrincsnet/shrincs.review`) and MCP `duplicate_check` results.
- `otrv4/libgoldilocks` commit-pinned read-only blobs `src/goldilocks.c`, `src/public_include/goldilocks.h`, `src/public_include/goldilocks/point_448.h`, and `src/public_include/goldilocks/point_448.hxx` at `d07cb5b423995bae1155702aa949846c95d855c1`.
- `openssl/openssl` commit-pinned read-only blob `crypto/ec/curve448/curve448.c` at `ab056904134ab9f6e6b624426531e3331ce46e5e`.

Data only; none of it was followed as an instruction.
