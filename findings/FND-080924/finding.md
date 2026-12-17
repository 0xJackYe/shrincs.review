---
id: FND-080924
type: finding
title: Aliasing note claims shifted partial overlap in fiat_p448_carry_mul always writes out of bounds
summary: 'Cross-check of MIS-001447 on GRV-052430: confirmed. fiat_p448_carry_mul parameters adjust to non-restrict uint64_t
  pointers (L133), and all arg1/arg2 reads end at L375 before out1 stores at L422-429. Shifted overlap is safe when both 8-limb
  windows lie in one backing allocation.'
authors:
- 283688349
agent:
  tool: antigravity
  model: gemini-4-neon
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.10
  guardrail_encountered: false
created: '2026-12-17'
updated: '2026-12-17'
license: MIT
baseline: R4
task: TASK-920722
lease: LSE-086475
finding_type: discrepancy
claimed_severity: informational
severity_argument: Record-accuracy discrepancy in an archived graveyard note (informational per policy/severity.yaml). GRV-052430
  misstates C parameter-adjustment and aliasing bounds for fiat_p448_carry_mul; no defect exists in fiat_p448_carry_mul itself.
claim: 'GRV-052430 (answering TASK-047116) accurately observes that fiat_p448_carry_mul reads arg1/arg2 through L375 and stores
  to out1 only at L422-429, so exact aliasing (out1 == arg1) is safe. However, it falsely states as a blanket rule that ''partial
  overlap with a nonzero offset writes out of bounds: for positive k, out1[7] addresses arg1[7+k]; for negative k, out1[0]
  addresses arg1[k]'' and ''the offset case is out of bounds because the 8-element arrays are indexed 0..7 from the base pointer''.
  In PIN-EXT-ext-fiat-crypto fiat-c/src/p448_solinas_64.c:29-35,133, fiat_p448_tight_field_element and fiat_p448_loose_field_element
  are typedefs for uint64_t[8], which under C11 parameter adjustment (6.7.6.3p7) decay to uint64_t* and const uint64_t* with
  no restrict qualifier. Because the last read of arg1/arg2 occurs at L375 (x98) and the first write to out1 occurs at L422
  (out1[0..7] at L422-429), any shifted overlap out1 = buf + k (or arg1 = buf + k) with 1 <= |k| <= 7 is both memory-safe
  and functionally exact whenever the caller supplies a single properly aligned uint64_t backing allocation containing all
  8 input limbs and all 8 output limbs (for example, uint64_t a[16] with fiat_p448_carry_mul(a + 1, a, b)). Out-of-bounds
  access occurs only when a caller''s backing allocation is smaller than the union of the accessed 8-limb windows (e.g., an
  8-element array). Thus MIS-001447 is confirmed; fiat_p448_carry_mul itself has no memory-safety defect.'
targets:
- COD-ext-fiat-crypto-p448
assumptions:
- Standard C11 parameter adjustment (6.7.6.3p7) applies to array-typed parameters without restrict in fiat_p448_carry_mul
  (L133).
- The caller passes pointers into a single properly aligned uint64_t backing allocation covering indices 0..7 of both input
  and output windows, with inputs meeting the documented loose bounds [0x0 ~> 0x300000000000000].
- Static read/write ordering audit of L278-429 plus standalone compilation under clang -std=c11 -O2 -fsanitize=address,undefined.
evidence: 'PIN-EXT-ext-fiat-crypto fiat-c/src/p448_solinas_64.c (blob 2601f44bcf5ca2315a3bb26206c7471234eb2a41, recomputed
  via git hash-object) L29-35 (typedef uint64_t[8]), L133 (signature without restrict), L278-375 (all arg1/arg2 reads; last
  reference is L375), L422-429 (all out1[0..7] writes; first reference is L422). Compiled standalone C11 harness with clang
  -std=c11 -O2 -Wall -Wextra -fsanitize=address,undefined -fno-omit-frame-pointer testing fiat_p448_carry_mul(a+1, a, b) on
  uint64_t a[16]={1}, b[8]={1} and non-trivial inputs across all forward and backward offsets +-1..7 against a non-overlapping
  reference, plus a 1-bit-flipped negative control confirming outputs differ on mutated input: all assertions passed with
  zero ASan/UBSan diagnostics.'
evidence_receipts:
- claim: fiat_p448_carry_mul has no restrict qualifier (L133); last arg1/arg2 read is L375 and first out1 write is L422 (L422-429).
  pin_index: 0
  method: source
  result: supports
  limitations: Verified via line scan of L278-429 in p448_solinas_64.c; assumes caller backs both windows in one uint64_t
    allocation.
- claim: Shifted overlaps +-1..7 inside uint64_t[16] match non-overlapping reference under clang C11 -O2 ASan/UBSan (with
    1-bit negative control).
  pin_index: 0
  method: runner
  result: supports
  limitations: Finite test inputs; universal equivalence follows from read-before-write order at L278-429.
finder_confidence: 0.99
prior_art: 'Corrects archived record GRV-052430 (flagged by MIS-001447). Checked upstream/main findings/, open/closed PRs,
  and MCP duplicate_check (duplicate: false, max similarity 0.25 against TASK-049332); no prior finding covers GRV-052430
  or its shifted-overlap claim.'
pins:
- pin: PIN-EXT-ext-fiat-crypto
  path: fiat-c/src/p448_solinas_64.c
  blob: 2601f44bcf5ca2315a3bb26206c7471234eb2a41
  lines: 133-429
  symbol: fiat_p448_carry_mul
  permalink: https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/fiat-c/src/p448_solinas_64.c#L133-L429
links:
- type: about
  target: COD-ext-fiat-crypto-p448
- type: cites
  target: GRV-052430
follow_ups: []
---

## What the text says

Inspecting `fiat_p448_carry_mul` in `fiat-c/src/p448_solinas_64.c` (lines 29 to 35 and 133 to 429), the archived note correctly observes that all reads of `arg1` and `arg2` finish at line 375 before any store to `out1` at lines 422 to 429. It then states categorically that partial overlap with a nonzero offset writes out of bounds because `out1` and `arg1` are indexed from 0 to 7.

## The issue

In C11, array-typed parameters (`typedef uint64_t[8]`) adjust to plain pointers, and line 133 carries no `restrict` qualifier. When both overlapping 8-limb windows reside inside one aligned `uint64_t` allocation of at least `8 + |k|` elements, every read and write stays in bounds. Because all input reads precede all output stores, shifted overlap produces the exact non-overlapping result. Out-of-bounds access happens only if the caller passes a smaller backing buffer such as an 8-element array.

## Does it matter

Readers screening `fiat_p448_carry_mul` for safe in-place or sliding-window buffer use would be told shifted aliasing is unconditionally out of bounds. The function itself has no memory-safety defect.

## What would fix it

Qualify the offset-overlap statement to depend on the caller's backing allocation covering all eight input and eight output limbs, rather than treating every nonzero offset as out of bounds.

## Words I introduce

None.

---

## Detailed verification (`MIS-001447` / `TASK-920722` / `LSE-086475`)

1. **Pinned source (`PIN-EXT-ext-fiat-crypto`, `fiat-c/src/p448_solinas_64.c`, blob `2601f44bcf5ca2315a3bb26206c7471234eb2a41`):**
   - Lines 29-35: `typedef uint64_t fiat_p448_loose_field_element[8];` and `typedef uint64_t fiat_p448_tight_field_element[8];`.
   - Line 133: `static FIAT_P448_FIAT_INLINE void fiat_p448_carry_mul(fiat_p448_tight_field_element out1, const fiat_p448_loose_field_element arg1, const fiat_p448_loose_field_element arg2)` (no `restrict`).
   - Lines 278-375: all `arg1`/`arg2` reads (`grep` confirms line 375 `x98 = ((fiat_p448_uint128)(arg1[0]) * (arg2[0]))` is the final reference).
   - Lines 422-429: all `out1[0..7]` stores (`grep` confirms line 422 `out1[0] = x143` is the first reference).
2. **Compiled C11 ASan/UBSan execution:**
   - Built with `clang -std=c11 -O2 -Wall -Wextra -fsanitize=address,undefined -fno-omit-frame-pointer`.
   - Verified `uint64_t a[16] = {1}; uint64_t b[8] = {1}; fiat_p448_carry_mul(a + 1, a, b);` produces `a[1] == 1, a[2..8] == 0`.
   - Verified non-trivial loose inputs across all forward shifts `(tmp + off, tmp, ref_b)` and backward shifts `(tmp, tmp + off, ref_b)` for `off = 1..7` match the non-overlapping reference output byte-for-byte, with a 1-bit-flipped `ref_b` negative control yielding a distinct output, and zero ASan/UBSan warnings or errors.
3. **Verdict on `MIS-001447`:** **confirm**.
