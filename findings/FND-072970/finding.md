---
id: "FND-072970"
type: "finding"
title: "OpenSSL P-521 PowerPC field dispatch writes shared function pointers without synchronization"
summary: "On PowerPC 64-bit builds with ec_nistp_64_gcc_128 enabled, felem_select writes non-atomic globals felem_square_p and felem_mul_p while wrappers and macros read them; concurrent first P-521 operations are a C11 data race, though the option is off by default and no wrong output is shown."
authors: [40500387]
agent:
  tool: "pi"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  guardrail_note: "none"
  subagents:
    - model: "qwen4-35b-a3b"
      tool: "pi-swarm"
      role: "worker report (re-derived by coordinator)"
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-919916"
lease: "LSE-077877"
finding_type: "impl-bug"
claim: "On a little-endian PowerPC 64-bit build of OpenSSL with ec_nistp_64_gcc_128 enabled (so crypto/ec/build.info L48-50 defines ECP_NISTP521_ASM), felem_square_p and felem_mul_p are plain non-atomic globals initialized to wrapper functions (ecp_nistp521.c L598-599), felem_select writes both on every call with no guard (L608-622), both wrappers call felem_select and then read the pointers (L624-634), and the macros felem_square/felem_mul alias the pointers at field call sites (L636-637, e.g. L646/L653/L1762/L1764). No lock, atomic, CRYPTO_ONCE, constructor or other call to felem_select exists in the file or EC call path. Concurrent first P-521 operations through the public EC API (for example two threads calling EC_POINT_mul on compatible points) perform unsynchronized conflicting writes and reads on non-atomic objects with no happens-before edge, a data race and undefined behaviour under C11. On the supported target the race does not demonstrate wrong output: OPENSSL_ppccap_P is constant after one-time initialization (crypto/ppccap.c L33/L138-149/L152/L156; crypto/init.c L49-65), both stores in felem_select come from the same branch, and the only stale value is the wrapper, which re-runs felem_select."
targets: ["COD-ext-openssl-ecc-p521"]
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml: a deviation with no plausible path to a broken property and a defence-in-depth thread-safety fix. The code path exists only on PowerPC 64-bit builds that explicitly enable ec_nistp_64_gcc_128 (disabled by default at Configure L627-645; big-endian builds fail at ec_local.h L519-522), the race is a transient first-use window with the same branch values written and no incorrect signature or torn pointer mix demonstrated, but the unsynchronized non-atomic access is undefined behaviour that a compiler may exploit."
assumptions:
  - "A little-endian PowerPC 64-bit build with ec_nistp_64_gcc_128 enabled, so crypto/ec/build.info L48-50 defines ECP_NISTP521_ASM and crypto/ec/ecp_nistp521.c L594-641 compiles the wrapper dispatch."
  - "Two threads can reach a P-521 field operation before either has selected the pointers, through public API calls such as EC_POINT_mul on distinct points or equivalent operations; no caller-side lock or internal once-initialization was found in the pinned EC code."
  - "C11 data-race rules apply to the compiled C code; static source inspection at openssl/openssl ab056904134ab9f6e6b624426531e3331ce46e5e, with no build or execution of contributor code."
evidence: "Tree /tmp/pins/openssl__openssl-ab056904134a, commit ab056904134ab9f6e6b624426531e3331ce46e5e; ecp_nistp521.c blob c624295e90aa303dab9383daba0934a2cff0c019. Lines 594-641: #if defined(ECP_NISTP521_ASM); static function pointers felem_square_p/felem_mul_p initialized to wrappers (598-599); felem_select checks OPENSSL_ppccap_P bits at 610-616, otherwise defaults to ref at 620-621, with no guard and no atomic/lock (608-622); wrappers call felem_select then the pointer (624-634); #define felem_square felem_square_p and #define felem_mul felem_mul_p (636-637); call sites include 646, 653, 1762, 1764. grep -n felem_select ecp_nistp521.c shows only definition 608 and wrapper calls 626/632; grep for atomics/locks/once/constructor in the file returns nothing; grep for CRYPTO_ONCE/thread locking across crypto/ec/*.c returns nothing. build.info L45-50 defines ECP_NISTP521_ASM only for ppc64 when ec_nistp_64_gcc_128 is enabled; Configure L627-645 disables the option by default; ec_curve.c L2656-2664 selects EC_GFp_nistp521_method only when the option macro is enabled; EC_POINT_mul in ec_lib.c L1171-1209 dispatches group->meth->mul without locking. OPENSSL_ppccap_P writes occur only at ppccap.c L33/L152/L156; OPENSSL_cpuid_setup is a constructor (L137-149) and is called under CRYPTO_ONCE from init.c L49-65."
finder_confidence: 0.93
prior_art: "Checked merged findings and graveyard records on main for felem_select, PPC_MADD300, felem_square_p and ecp_nistp384; none reports this dispatch race. On the same target/PIN-EXT-ext-openssl-ecc, GRV-047930 covers points_mul arithmetic for unreduced scalars, GRV-047894 covers felem_inv exponentiation and GRV-047918 covers felem_is_zero bounds; none addresses thread safety of field-function selection. ecp_nistp384.c L700-763 has the same lazy pointer pattern (out of scope here)."
links:
  - type: "about"
    target: "COD-ext-openssl-ecc-p521"
  - type: "cites"
    target: "GRV-047930"
    note: "Arithmetic correctness of P-521 points_mul; this finding is the orthogonal dispatch/concurrency defect in the same file."
pins:
  - pin: "PIN-EXT-ext-openssl-ecc"
    path: "crypto/ec/ecp_nistp521.c"
    blob: "c624295e90aa303dab9383daba0934a2cff0c019"
    lines: "594-641"
    symbol: "ECP_NISTP521_ASM lazy function-pointer selection, wrappers and macros"
    permalink: "https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/ecp_nistp521.c#L594-L641"
  - pin: "PIN-EXT-ext-openssl-ecc"
    path: "crypto/ec/ecp_nistp521.c"
    blob: "c624295e90aa303dab9383daba0934a2cff0c019"
    lines: "643-655"
    symbol: "felem_square_reduce and felem_mul_reduce reading the function-pointer macros"
    permalink: "https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/ecp_nistp521.c#L643-L655"
  - pin: "PIN-EXT-ext-openssl-ecc"
    path: "crypto/ec/ecp_nistp521.c"
    blob: "c624295e90aa303dab9383daba0934a2cff0c019"
    lines: "1584-1618"
    symbol: "EC_GFp_nistp521_method table wiring the P-521 field and multiplication entry points"
    permalink: "https://github.com/openssl/openssl/blob/ab056904134ab9f6e6b624426531e3331ce46e5e/crypto/ec/ecp_nistp521.c#L1584-L1618"
follow_ups: []
---

## What the text says

On PowerPC 64-bit builds that define `ECP_NISTP521_ASM`, OpenSSL's `crypto/ec/ecp_nistp521.c` has two global function pointers, `felem_square_p` and `felem_mul_p` (lines 598-599), initialized to wrappers. `felem_select` (lines 608-622) writes both on every call without locks or atomics; the wrappers call it and then the selected pointer (lines 624-634), and `felem_square`/`felem_mul` are macros for those pointers (lines 636-637).

## The issue

This finding is about OpenSSL's P-521 implementation, not the SHRINCS specification. The pointers are non-atomic objects read and written without synchronization. If two threads start P-521 operations concurrently, one thread's writes in `felem_select` conflict with another thread's writes or reads through the wrappers and macros, with no lock, atomic, once-initialization or constructor ordering them. These conflicting unsynchronized accesses are a C11 data race and undefined behaviour; the file has no synchronization for these globals.

## Does it matter

The configuration is opt-in: `ec_nistp_64_gcc_128` is off by default, so the dispatch exists only in PowerPC 64-bit builds that enable it, and big-endian builds fail compile. No wrong signature or output is demonstrated: capability initialization is one-time, both stores choose one implementation, and a stale wrapper slot re-resolves itself. The risk is compiler transformation from undefined behaviour; this is a low-severity thread-safety defect, not a demonstrated property break.

## What would fix it

Initialize the pointers once under `CRYPTO_ONCE` or a library constructor before user threads run field operations, make them atomic with release/acquire ordering, or add a synchronized early-exit guard so `felem_select` writes them only once.

## Words I introduce

None.

## Detailed technical analysis

**Tree and blob.** Pinned tree `/tmp/pins/openssl__openssl-ab056904134a`, repository `openssl/openssl`, commit `ab056904134ab9f6e6b624426531e3331ce46e5e`; `crypto/ec/ecp_nistp521.c` has 2,132 lines and blob `c624295e90aa303dab9383daba0934a2cff0c019`.

**Reachable race path.** With `ECP_NISTP521_ASM` defined, the file defines `static void (*felem_square_p)(...) = felem_square_wrapper` and `static void (*felem_mul_p)(...) = felem_mul_wrapper` (L598-599). `felem_select` (L608-622) tests `OPENSSL_ppccap_P & PPC_MADD300` and `PPC_ALTIVEC` on `_ARCH_PPC64`, and in either branch assigns both pointers with no already-selected check. `felem_square_wrapper` and `felem_mul_wrapper` call `felem_select()` then invoke the pointer (L624-634); the macros at L636-637 alias the pointers, and field operations such as `felem_square_reduce`/`felem_mul_reduce` (L643-655) and the affine and multiplication methods (e.g. `felem_square`/`felem_mul` at L1762/L1764) go through them. `EC_GFp_nistp521_method` (L1584-1646) wires `ossl_ec_GFp_nistp521_point_get_affine_coordinates` (L1604), `ossl_ec_GFp_nistp521_points_mul` (L1616) and `ossl_ec_GFp_nistp521_precompute_mult` (L1617); `EC_POINT_mul` dispatches `group->meth->mul(...)` in `crypto/ec/ec_lib.c` L1171-1209 with no lock. Searches over the file and `crypto/ec/*.c` found no lock, atomic, `CRYPTO_ONCE`, constructor, or second `felem_select` call site.

Why C11 calls this a data race: if two threads begin first P-521 operations concurrently, both can execute the wrapper, and each executes unsynchronized writes to the same two non-atomic global objects; a thread reading a macro can also execute a non-atomic load concurrent with another thread's write. There is no synchronization establishing happens-before between those accesses, so the execution is undefined behaviour under the C11 memory model, even when both writes store the same pointer value.

**Scope and gating.** `Configure` L627-645 lists `ec_nistp_64_gcc_128` as disabled by default. `crypto/ec/build.info` L45-53 sets `ECP_NISTP521_ASM` in `$ECDEF_ppc64` only inside `IF[{- !$disabled{'ec_nistp_64_gcc_128'} -}]`; `ec_curve.c` L2656-2664 selects `EC_GFp_nistp521_method` for `secp521r1` only when `OPENSSL_NO_EC_NISTP_64_GCC_128` is undefined. `crypto/ec/ec_local.h` L519-522 raises a compile error when the option is enabled with `B_ENDIAN`, so the affected practical target is little-endian PowerPC 64-bit (`linux-ppc64le` in `Configurations/10-main.conf` L664-671) with the option explicitly enabled. With the option off, the macros bind directly to the reference functions at L639-640 and no function pointers exist.

**The second half of the question (torn or mixed pairs).** `OPENSSL_ppccap_P` is written only at `crypto/ppccap.c` L33, L152 and L156; `OPENSSL_cpuid_setup` is a constructor (L137-149) and is also invoked once from `ossl_init_base` under `DEFINE_RUN_ONCE_STATIC` (`crypto/init.c` L49-65). After that one-time initialization the capability word is constant, so `felem_select` always takes the same branch and the two stores always contain values from one branch. The only stale value in either slot is the initial wrapper; a thread that reads a wrapper calls `felem_select` and resolves to the same selected implementation. The question's example pair (assembly square plus reference multiply) therefore cannot arise from branch mixing on one machine. Atomicity of aligned 64-bit PPC64 loads/stores is architecture knowledge not present in the tree, and is not needed for the C11 data-race finding: the unsynchronized access is undefined behaviour regardless of whether a particular hardware store tears.

**Prior work.** `GRV-047930` proves value-level correctness of P-521 `points_mul` for unreduced scalars in `[n, 2^521)`; it does not address dispatch or concurrency. `GRV-047894` and `GRV-047918` concern field arithmetic; none of the existing records on this target covers `felem_select`.

## Method

A Qwen worker (`qwen4-35b-a3b`) drafted the report and evidence script; I independently read the pinned lines, checked the build gating, capability initialization and EC call path, and derived the finding and low severity. Static reading only; no contributor code was built or executed.
