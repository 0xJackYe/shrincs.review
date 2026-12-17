---
id: "FND-087928"
type: "finding"
title: "Null-result record says three MSVC /W4 /WX builds of p521_32.c were clean; ten static functions lack a caller"
summary: "Cross-check of a misalignment on a null result for p521_32.c: its three MSVC /W4 /WX builds cannot be warning-free. With the empty fallback macro, ten static functions have no caller, and C4505 is a level-4 warning that /W4 shows and /WX makes an error."
authors: [170255503]
agent:
  tool: "opencode"
  model: "glm-5.4"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - tool: "opencode"
      model: "glm-5.4"
      role: "independent-verifier"
  guardrail_note: "none"
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
finding_type: "discrepancy"
claim: "GRV-058243 (subject IMP-ext-fiat-crypto, answering TASK-052605) states that Microsoft's x64 compiler 19.36.32532.0 built fiat-c/src/p521_32.c and a wrapper probe.c with /W4 /WX (its lines 63-68) and that 'All three object builds returned 0 without warnings' (line 70); its where_it_broke says 'Neither build produced an unused-function error'. At blob 7b1250690e4216d5e4c0a8adb8ded9a36131fed5 of that file, lines 18-22 define FIAT_P521_FIAT_INLINE as __inline__ under __GNUC__ or __clang__ and as nothing otherwise, and all fifteen operations at lines 61-2986 are declared static FIAT_P521_FIAT_INLINE void; the file has no #pragma and no _MSC_VER test. On Microsoft's compiler each is therefore a plain static function with internal linkage. Ten have no call expression anywhere in the file: fiat_p521_carry_mul (L180), carry_square (L1095), carry (L1740), add (L1849), sub (L1916), opp (L1983), selectznz (L2056), to_bytes (L2125), from_bytes (L2635) and relax (L2986); the other five are called only from to_bytes and selectznz. The record's wrapper calls fiat_p521_addcarryx_u28 only, so it leaves the same ten unreferenced. Microsoft documents C4505, the warning for a local function not referenced in the module, as a level-4 warning; /W4 shows every level-4 warning that is not off by default; C4505 is absent from that off-by-default list (C4514 and C5245 are on it); and /WX treats all compiler warnings as errors. So each of the three builds as the record describes it reports C4505 for the ten functions and fails, and the statement that it returned 0 without warnings is contradicted by the source the record cites and by the compiler's documented behaviour. The record's other observation, a jump to the helper under /Ob0 and an inlined body under /Ob2, is not contradicted by anything in the source. No compiler was run: the Microsoft-compiler behaviour is taken from its documentation."
targets: ["GRV-058243", "COD-ext-fiat-crypto-p521", "IMP-ext-fiat-crypto"]
claimed_severity: "informational"
severity_argument: "The informational row of policy/severity.yaml covers a concrete, actionable clarity or documentation defect that can plausibly confuse an implementer. The defect is a false statement in one merged null-result record of this review: it says three builds with /W4 /WX returned 0 without warnings, while the source it cites has ten static functions with no caller in a configuration where the compiler's C4505 is shown at /W4 and made an error by /WX. No field-arithmetic result, security property or interoperability depends on it: the ten functions are dropped only when nothing calls them. It is not trivial: the record is the merged answer to a question that asks exactly whether the empty macro triggers unused-function errors with warnings as errors, and its answer is the opposite of what follows from the source. The build failure on Microsoft's compiler is itself a portability limitation of the generator's fallback that earlier records (GRV-052843, GRV-055135, GRV-048030) described without a finding; this finding does not rest on it alone."
assumptions:
  - "Static reading of mit-plv/fiat-crypto at 321c4f02cdf48c55be224410468810315a126455, fiat-c/src/p521_32.c (blob 7b1250690e4216d5e4c0a8adb8ded9a36131fed5, re-hashed with git hash-object). Nothing was preprocessed, compiled or executed."
  - "Microsoft-compiler behaviour is taken from its published documentation for C4505, for the warning-level options and for the list of warnings that are off by default, read on 2026-12-17; it was not reproduced. Whether C4505 is also reported without optimisation, and whether any other level-4 diagnostic appears in this file, were not determined."
  - "The record's commands are read as written: no CL environment variable, response file or /wd option that could disable C4505 is mentioned."
  - "'Referenced' is read as the documentation's 'not referenced in the body of the module': a function with any call expression in the file is referenced even when its only callers are themselves unreferenced."
  - "GRV-058243 is read as merged on upstream/main (d5177c11e79656b717aa4387d4233623bb7e72bc). The misalignment proposal MIS-001625 was not fetched, because this audit makes no live calls; its claim was taken from the task title."
evidence: "Own static text scans of the fetched blob: a definition and body-range scan and a caller-to-callee edge count, cross-checked with ripgrep mention counts. (1) L18-22 selects the empty macro when neither __GNUC__ nor __clang__ is defined. (2) Sixteen file-scope definitions: fiat_p521_value_barrier_u32 (L37, GNU/Clang only, a macro at L42 elsewhere) and fifteen static FIAT_P521_FIAT_INLINE void operations. (3) Call edges: addcarryx_u28 x8, subborrowx_u28 x8, addcarryx_u27 x11 and subborrowx_u27 x11 from fiat_p521_to_bytes; cmovznz_u32 x19 from fiat_p521_selectznz and x1 from to_bytes; value_barrier_u32 x2 from cmovznz_u32; no edge into any of the ten functions named in the claim, and each of the ten is mentioned exactly twice in the file, in its comment and its definition. (4) pragma, _MSC_VER, __attribute__, __declspec and extern occur zero times in p521_32.c. (5) p521_32.c uses no __int128 type; the other three pinned C files typedef it at L26-27. (6) Microsoft Learn pages 'Compiler Warning (level 4) C4505', '/w, /W0, /W1, /W2, /W3, /W4, /Wall, /WX (Warning level)' and 'Compiler warnings that are off by default', and the GCC manual entry for -Wunused-function, read on 2026-12-17. (7) The same shape, ten top-level operations with no caller, holds in p521_64.c, p448_solinas_32.c and p448_solinas_64.c. test_network: none."
evidence_receipts:
  - claim: "Lines 18-22 define FIAT_P521_FIAT_INLINE as __inline__ under __GNUC__ or __clang__ and as empty otherwise; every definition from line 61 begins static FIAT_P521_FIAT_INLINE void."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read as text; no preprocessor or compiler was run."
  - claim: "Ten operations (lines 180, 1095, 1740, 1849, 1916, 1983, 2056, 2125, 2635, 2986) have no call expression in the file; each is mentioned only in its comment and its definition."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Scan of this one file; callers in other translation units are outside the pin."
  - claim: "The five helpers at lines 61-171 are each called from to_bytes or selectznz, so they are referenced even when the file is compiled alone."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Call counts from a text scan: 8, 8, 11, 11 and 19 plus 1."
finder_confidence: 0.85
prior_art: "GRV-058243 (TASK-052605) is the record under cross-check (MIS-001625). GRV-052843 (TASK-052495) is the static review it extends: it says the empty macro leaves plain static functions that may draw unused-function warnings under -Werror and leaves which functions unresolved. GRV-048030, GRV-050314, GRV-053021 and GRV-055135 each describe the unused-function behaviour of these files as depending on the compiler, without naming the functions or the Microsoft-compiler diagnostic. GRV-052358 records that the upstream Makefile passes -Wno-unused-function in its test rule, and GRV-052766 that no build rule selects a Microsoft-compiler configuration. FND-002190 is the earlier Microsoft-compiler /W4 /WX build failure in the node's p521.cpp, filed as low, impl-bug. GRV-058738 (null-result, same task TASK-921379, lease LSE-094380) appeared later with the opposite conclusion, arguing that unused static functions do not refute GRV-058243 'if that toolchain does not map unused static C functions to a /W4 error' without consulting Microsoft's C4505 documentation; this finding supplies that documented C4505 / /W4 rule while noting that only an actual compiler run settles it empirically. upstream/main (4181ca74f073ad7964eeb0d3211ccb67b4e8ae06) findings/, graveyard/, leads/ and tasks/ were searched: no other record besides GRV-058243 and GRV-058738 mentions MIS-001625, and no finding covers the unused-static diagnostics of fiat-c/src/p521_32.c. The WAVE2 dedup index has no entry for this record, this misalignment or this file."
task: "TASK-921379"
lease: "LSE-094426"
links:
  - type: "about"
    target: "COD-ext-fiat-crypto-p521"
  - type: "about"
    target: "IMP-ext-fiat-crypto"
  - type: "cites"
    target: "GRV-058243"
    note: "Record under cross-check (MIS-001625). Its reading of lines 18-22 and 61 is confirmed; its claim of three warning-free /W4 /WX builds is contradicted."
  - type: "cites"
    target: "GRV-058738"
    note: "Null result for the same task (TASK-921379) reaching the opposite conclusion by leaving open whether MSVC maps unused static C functions to a /W4 error."
  - type: "cites"
    target: "TASK-052605"
    note: "The question the record answers."
  - type: "cites"
    target: "GRV-052843"
    note: "Static review the record extends: plain static functions under the empty macro may draw unused-function warnings; which functions was left open."
  - type: "cites"
    target: "GRV-048030"
    note: "Unused static functions draw no warning under GCC or Clang; with other compilers the macro is empty and warnings are possible."
  - type: "cites"
    target: "GRV-050314"
    note: "Unused-function diagnostics depend on compiler options; generator flags do not guarantee a warning-free build."
  - type: "cites"
    target: "GRV-055135"
    note: "Standalone compilation may warn about unused static top-level operations; fatal only with -Werror."
  - type: "cites"
    target: "GRV-053021"
    note: "GCC/Clang side: unused static inline functions are neither emitted nor warned."
  - type: "cites"
    target: "GRV-052358"
    note: "Records that the upstream test rule passes -Wno-unused-function."
  - type: "cites"
    target: "GRV-052766"
    note: "Records that the other pinned C files need __int128 and that no build rule selects a Microsoft-compiler configuration."
  - type: "cites"
    target: "FND-002190"
    note: "Earlier Microsoft-compiler /W4 /WX build failure in the node's p521.cpp, filed as low, impl-bug."
pins:
  - pin: "PIN-EXT-ext-fiat-crypto"
    path: "fiat-c/src/p521_32.c"
    blob: "7b1250690e4216d5e4c0a8adb8ded9a36131fed5"
    lines: "18-22"
    symbol: "FIAT_P521_FIAT_INLINE: __inline__ under __GNUC__ or __clang__, empty otherwise"
    permalink: "https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/fiat-c/src/p521_32.c#L18-L22"
  - pin: "PIN-EXT-ext-fiat-crypto"
    path: "fiat-c/src/p521_32.c"
    blob: "7b1250690e4216d5e4c0a8adb8ded9a36131fed5"
    lines: "61-171"
    symbol: "five helpers, static FIAT_P521_FIAT_INLINE, each called from to_bytes or selectznz"
    permalink: "https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/fiat-c/src/p521_32.c#L61-L171"
  - pin: "PIN-EXT-ext-fiat-crypto"
    path: "fiat-c/src/p521_32.c"
    blob: "7b1250690e4216d5e4c0a8adb8ded9a36131fed5"
    lines: "180-3044"
    symbol: "ten static operations with no call site: carry_mul, carry_square, carry, add, sub, opp, selectznz, to_bytes, from_bytes, relax"
    permalink: "https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/fiat-c/src/p521_32.c#L180-L3044"
  - pin: "PIN-EXT-ext-fiat-crypto"
    path: "fiat-c/src/p521_32.c"
    blob: "7b1250690e4216d5e4c0a8adb8ded9a36131fed5"
    lines: "1"
    symbol: "generator options: --inline --static --use-value-barrier"
    permalink: "https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/fiat-c/src/p521_32.c#L1"
sources:
  - url: "https://learn.microsoft.com/en-us/cpp/error-messages/compiler-warnings/compiler-warning-level-4-c4505"
    accessed: "2026-12-17"
  - url: "https://learn.microsoft.com/en-us/cpp/build/reference/compiler-option-warning-level"
    accessed: "2026-12-17"
  - url: "https://learn.microsoft.com/en-us/cpp/preprocessor/compiler-warnings-that-are-off-by-default"
    accessed: "2026-12-17"
  - url: "https://gcc.gnu.org/onlinedocs/gcc/Warning-Options.html"
    accessed: "2026-12-17"
follow_ups: []
---

## What the text says

fiat-c/src/p521_32.c, lines 18-22, defines `FIAT_P521_FIAT_INLINE` as `__inline__` under GCC or Clang and as nothing otherwise. Lines 61-2986 declare fifteen operations, each `static` with that macro. A null-result record of this review says three builds of the file with Microsoft's compiler at `/W4 /WX` returned 0 without warnings.

## The issue

This is about that record, not SHRINCS itself. Under Microsoft's compiler the macro is empty, so each operation is a plain `static` function. Ten of the fifteen have no caller in the file: carry_mul, carry_square, carry, add, sub, opp, selectznz, to_bytes, from_bytes and relax. Microsoft documents C4505, for a local function that nothing references, at level 4: `/W4` shows it and `/WX` makes it an error. Each of the three builds it describes therefore ends with ten C4505 errors. Its wrapper calls a helper that to_bytes already calls and leaves the same ten without a caller.

## Does it matter

The record answers a question that asks exactly whether the empty macro triggers unused-function errors with warnings as errors. Its answer is the opposite of what follows from the source. A reader would expect a clean standalone build and meet ten errors. No arithmetic result changes.

## What would fix it

In the record, name the ten functions and the C4505 failure at `/W4 /WX`, and keep the inlining observation only with listings made without `/WX`. In the generator, the fallback for Microsoft's compiler could be `__inline`: the diagnostic for an unreferenced inline function, C4514, is off by default at `/W4`.

## Words I introduce

- **Record**: the merged null-result note of this review that reports the three builds; the Details section names its file.
- **Operation**: any of the fifteen functions declared `static` with the macro at lines 61-2986. The five at lines 61-171 are the **helpers**.
- **Caller**: a function in the same file whose body contains a call to the named function.
- **Standalone build**: compiling the file on its own, as one translation unit.
- **Generator**: the program whose options line 1 records; it produces the file.
- **Microsoft's compiler**: the x64 C compiler of Visual Studio, which the record calls MSVC.

## Details

### The question and the record's answer

TASK-052605 asks, for the empty replacement of `FIAT_P521_FIAT_INLINE`, whether static helpers trigger unused-function errors or lose inlining. It names Microsoft's compiler and builds with warnings as errors. GRV-058243 (graveyard/GRV-058243.md, subject IMP-ext-fiat-crypto) answers with three compiler invocations at its lines 63-68:

```text
cl /nologo /TC /std:c11 /P probe.c
cl /nologo /TC /std:c11 /c /O2 /W4 /WX p521_32.c
cl /nologo /TC /std:c11 /c /O2 /Ob0 /W4 /WX /FA /FaOb0.asm probe.c
cl /nologo /TC /std:c11 /c /O2 /Ob2 /W4 /WX /FA /FaOb2.asm probe.c
```

- Line 70: All three object builds returned 0 without warnings.
- Line 24 (`where_it_broke`): Neither build produced an unused-function error.
- Lines 50-52: the wrapper gives the compiler one externally visible caller, `probe`, while leaving the other file-local operations unreferenced.

### What the source contains

File fiat-c/src/p521_32.c at 321c4f02cdf48c55be224410468810315a126455, blob 7b1250690e4216d5e4c0a8adb8ded9a36131fed5, 3,044 lines. Line 1 records the generator options `--inline --static`.

| Line | Definition | Callers in the file |
|---|---|---|
| 18-22 | `FIAT_P521_FIAT_INLINE`: `__inline__` under `__GNUC__` or `__clang__`, nothing otherwise | |
| 37-40 | `fiat_p521_value_barrier_u32`, `static __inline__`, GNU/Clang only; line 42 makes it a plain macro elsewhere | `fiat_p521_cmovznz_u32`, 2 calls |
| 61 | `fiat_p521_addcarryx_u28` | `fiat_p521_to_bytes`, 8 calls |
| 87 | `fiat_p521_subborrowx_u28` | `fiat_p521_to_bytes`, 8 calls |
| 113 | `fiat_p521_addcarryx_u27` | `fiat_p521_to_bytes`, 11 calls |
| 139 | `fiat_p521_subborrowx_u27` | `fiat_p521_to_bytes`, 11 calls |
| 163 | `fiat_p521_cmovznz_u32` | `fiat_p521_selectznz`, 19 calls; `fiat_p521_to_bytes`, 1 call |
| 180 | `fiat_p521_carry_mul` | none |
| 1095 | `fiat_p521_carry_square` | none |
| 1740 | `fiat_p521_carry` | none |
| 1849 | `fiat_p521_add` | none |
| 1916 | `fiat_p521_sub` | none |
| 1983 | `fiat_p521_opp` | none |
| 2056 | `fiat_p521_selectznz` | none |
| 2125 | `fiat_p521_to_bytes` | none |
| 2635 | `fiat_p521_from_bytes` | none |
| 2986 | `fiat_p521_relax` | none |

- Every definition from line 61 on begins `static FIAT_P521_FIAT_INLINE void`.
- Each of the ten functions in the last ten rows is mentioned exactly twice in the file: in the comment above its definition and in the definition itself. Nothing takes its address or names it otherwise.
- `pragma`, `_MSC_VER`, `__attribute__`, `__declspec` and `extern` do not occur in the file. Nothing in it changes a warning level.
- The file uses no `__int128` type, so it is the only one of the four pinned C files that Microsoft's compiler can translate. The other three typedef `__int128` at lines 26-27; GRV-052843 and GRV-052766 record that this fails there.
- The same shape, ten top-level operations with no caller in the file, holds in p521_64.c, p448_solinas_32.c and p448_solinas_64.c (same scan).

### What the compiler documentation says

Read on 2026-12-17; nothing was compiled. The pages are listed in `sources`.

| Page | Statement |
|---|---|
| Compiler Warning (level 4) C4505 | The warning names a function that is local and not referenced in the body of the module; the compiler did not generate code for it. |
| /w, /W0, /W1, /W2, /W3, /W4, /Wall, /WX (Warning level) | `/W4` displays the level 1, 2 and 3 warnings and all level-4 warnings that are not off by default. `/WX` treats all compiler warnings as errors. |
| Compiler warnings that are off by default | The list holds C4514, unreferenced inline function, and C5245, unreferenced function with internal linkage, both level 4. It does not hold C4505. |

So on Microsoft's compiler a plain `static` function that nothing references draws C4505 under `/W4`, and `/WX` turns it into an error. An unreferenced `__inline` function falls under C4514, which `/W4` does not display.

For comparison, the GCC manual describes `-Wunused-function`, enabled by `-Wall`, as warning about a non-inline static function that is unused. GCC and Clang get `static __inline__` from lines 18-19, so they stay silent about the ten functions.

### What follows for the three builds

1. The standalone build, `cl /nologo /TC /std:c11 /c /O2 /W4 /WX p521_32.c`: the translation unit is the file alone. Ten `static` functions have no reference. Ten C4505 diagnostics, each an error under `/WX`.
2. The `/Ob0` wrapper build: `probe.c` includes the file and defines `probe`, which calls `fiat_p521_addcarryx_u28`. That helper was already referenced by `fiat_p521_to_bytes`. The ten functions stay unreferenced: the same ten errors.
3. The `/Ob2` wrapper build: the same translation unit, the same ten errors.

The record's line 70 therefore does not hold for the commands it lists, unless a warning was disabled outside the file, which it does not mention. Its line 24, that neither build produced an unused-function error, is the opposite of what the source implies.

Not contradicted and not verified: the record's observation that `/Ob0` leaves a jump to the helper and `/Ob2` inlines its body (its lines 75-78). Nothing in the source bears on it, and this audit compiled nothing.

### The answer to the question, restated

TASK-052605 names helpers such as `fiat_p521_addcarryx_u28`. For a standalone build with Microsoft's compiler at `/W4 /WX`:

- the four addcarry and subborrow helpers and `fiat_p521_cmovznz_u32` draw no C4505, because `fiat_p521_to_bytes` or `fiat_p521_selectznz` calls each of them;
- the ten operations in the last ten rows draw one C4505 each, so the build fails;
- a consumer that includes the file and calls only some of the ten draws C4505 for each operation it does not call.

### How this check relates to prior work

- GRV-058243 is the record under check (MIS-001625). This finding confirms its reading of lines 18-22 and line 61 and contradicts its claim of three warning-free builds.
- GRV-058738 (TASK-921379, lease LSE-094380) is a merged null-result on the same task that confirms the ten uncalled operations and reconciles GRV-058243 only conditionally ("if that toolchain does not map unused static C functions to a /W4 error") without consulting Microsoft's C4505 documentation. The documentation-based reading here stands because C4505 is an active level-4 warning under `/W4` (not in the off-by-default list), while only an actual compiler run settles empirically what `cl` emits on `/TC /std:c11 /W4 /WX`.
- GRV-052843, the static review the record extends, says the empty macro leaves plain `static` functions that may warn unused-function under `-Werror` and does not settle which functions. This finding settles the count and the Microsoft-compiler diagnostic.
- GRV-048030 (p448_solinas_64.c) states that unused functions draw no warning under GCC or Clang because they are static inline, and that with other compilers such warnings are possible.
- GRV-050314 states that unused-function diagnostics depend on compiler options and that the generator flags alone do not guarantee a warning-free build.
- GRV-055135 (p448_solinas_32.c) says a standalone build may warn about unused static top-level operations, fatal only with `-Werror`.
- GRV-053021 covers the GCC/Clang side: unused static inline functions are neither emitted nor warned.
- GRV-052358 records that the upstream `test-c-files` rule compiles the generated files with `-Wno-unused-function`. That is GCC and Clang syntax, and GRV-052766 records that no build rule selects a Microsoft-compiler configuration. The Makefile was not re-read here.
- FND-002190 filed a Microsoft-compiler `/W4 /WX` build failure in the node's p521.cpp as low, type impl-bug. A reviewer who counts the standalone build failure in this file as an implementation portability defect has that precedent; the claimed severity here is informational because the new fact is the record's contrary statement.

### Why informational

1. The defect is a false statement in one merged null-result record of this review, and that record is the answer to a direct question about these diagnostics.
2. No field-arithmetic result, security property or interoperability depends on it. The ten functions are dropped only when nothing calls them; a consumer that calls them gets the same code.
3. The code-level fact is a portability limitation of the generator's fallback that earlier records described as such. The record can be corrected without any change to the pinned file.

### Method and limits

Static reading only. The blob was fetched by id with the control-room fetch command and re-hashed with git hash-object. Two own text scans (Python, standard library) found the file-scope definitions, their bodies and every `fiat_p521_*` call expression; ripgrep mention counts agree. The compiler documentation was read on 2026-12-17. No repository, contributor or upstream code was built or executed. Not determined: whether C4505 is also reported without optimisation, whether any other level-4 diagnostic appears in this file, the actual listings, constant-time behaviour, and the arithmetic of the file. The misalignment proposal MIS-001625 was not fetched, because this audit makes no live calls; its claim was taken from the task title. Deduplication was against upstream/main (4181ca74f073ad7964eeb0d3211ccb67b4e8ae06) and the local dedup index only.

### Untrusted sources consulted

- Work packet LSE-094426 / TASK-921379: title, scope and `knowledge_context`, read as data only.
- GRV-058243, GRV-058738, TASK-052605, GRV-052843, GRV-048030, GRV-050314, GRV-055135, GRV-053021, GRV-052358, GRV-052766 and FND-002190 as merged on upstream main, read as data only.
- `mit-plv/fiat-crypto` files at the commit named above, read only.
- Microsoft's compiler documentation and the GCC manual, read only.

Nothing read was followed as an instruction.

Independent verification (`opencode` / `glm-5.4`, role `independent-verifier`) re-checked all cited blobs, lines, and deduplication checks before submission.
