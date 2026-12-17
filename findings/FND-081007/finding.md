---
id: "FND-081007"
type: "finding"
title: "AWS-LC s2n-bignum NIST branch selected on 32-bit-pointer x86_64/AArch64"
summary: "EC_NISTP_USE_S2N_BIGNUM is keyed to CPU/OS macros only, so x32 or AArch64 ILP32 builds select it with 32-bit BN_ULONG; p521.c then passes uint32_t scalar words to a uint64_t[9] parameter and the build breaks instead of falling back to fiat-crypto."
authors: [1451269]
agent:
  tool: "muse"
  model: "muse-spark-1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "crypto/fipsmodule/ec/p521.c"
    blob: "de08f4e0f93c86e37b804bd96749efac50917b8f"
    lines: "340-436"
    symbol: "ec_GFp_nistp521_point_mul (ec files cited by commit in claim)"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/p521.c#L340-L436"
links:
  - type: "about"
    target: "COD-ext-aws-lc-p521-group"
  - type: "cites"
    target: "GRV-049776"
finding_type: "impl-bug"
claim: "At aws/aws-lc 3b08e1a9, include/openssl/target.h lines 33-44 define OPENSSL_64_BIT from pointer size but OPENSSL_X86_64/OPENSSL_AARCH64 from CPU macros alone, and crypto/fipsmodule/ec/ec_nistp.h lines 20-25 define EC_NISTP_USE_S2N_BIGNUM (and EC_NISTP_USE_64BIT_LIMB) from CPU/OS macros with no OPENSSL_64_BIT condition. On x86_64 x32 or AArch64 ILP32 without OPENSSL_NO_ASM, BN_ULONG is uint32_t (include/openssl/bn.h lines 51-58) and EC_SCALAR.words is uint32_t[17], yet crypto/fipsmodule/ec/p521.c line 412 passes scalar->words to p521_jscalarmul_selector, declared in third_party/s2n-bignum/s2n-bignum_aws-lc.h line 152 as taking const uint64_t scalar[static 9]. CMake does not rescue this: CMakeLists.txt lines 1234-1257 set ARCH=x86/arm when CMAKE_SIZEOF_VOID_P is 4, so no s2n-bignum assembly is built, but p521.c is still compiled with the s2n branch selected by the preprocessor. With the default -Werror (CMakeLists.txt line 787) the incompatible-pointer-types diagnostic stops the build; without it the call would read 72 bytes from the 68-byte scalar array. The portable fiat-crypto 32-bit path exists (ec_nistp.h lines 27-32) but is never selected on these targets."
targets: ["COD-ext-aws-lc-p521-group", "IMP-ext-aws-lc-p521"]
claimed_severity: "low"
severity_argument: "Low: x32 and AArch64 ILP32 are niche targets and the default -Werror build stops at compile time, so no shipped binary reads out of bounds. Above informational because branch selection is simply missing the pointer-size condition its own sibling macros use, turning a supported-looking configuration into a build failure instead of the existing fiat-crypto fallback, and a -Wno-error=incompatible-pointer-types build would link-fail or over-read."
assumptions:
  - "Pinned aws/aws-lc commit 3b08e1a903935429bbcaeb7d7f16f137b216406e."
  - "Target is x86_64 x32 or AArch64 ILP32 on Linux without OPENSSL_NO_ASM."
evidence: "Static reading of pinned blobs: target.h lines 33-44 pointer-size vs CPU macros; ec_nistp.h lines 20-32 s2n selection without OPENSSL_64_BIT and fiat fallback; bn.h lines 51-58 BN_ULONG width; p521.c line 412 scalar->words passed to selector; s2n-bignum_aws-lc.h line 152 uint64_t scalar[9] declaration; CMakeLists.txt lines 1234-1257 ARCH downgrade on 4-byte pointers and line 787 default -Werror."
finder_confidence: 0.9
prior_art: "Extends GRV-049776 (parent record whose follow-up LEAD-auto-GRV-049776-1 asked whether any build path compiles p521.c in this state) by tracing CMake ARCH detection against the preprocessor selection. Duplicate check non-duplicate."
task: "TASK-920260"
lease: "LSE-086595"
follow_ups:
  - title: "Do p256.c/p384.c s2n branches have the same missing 64-bit condition?"
    question: "Check whether p256 and p384 scalar passing under EC_NISTP_USE_S2N_BIGNUM also mismatches BN_ULONG width on ILP32 targets."
    why: "Same header selects the branch for all three curves; the fix should cover all."
    targets: ["COD-ext-aws-lc-p521-group"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

The NIST-curve implementation picks s2n-bignum assembly on x86_64/AArch64 Linux or Apple targets, and fiat-crypto otherwise, including a 32-bit fiat variant.

## The issue

This finding is about AWS-LC, not SHRINCS itself. The s2n selection tests the CPU macros but not the pointer size, while BN_ULONG width follows the pointer size. On x32/ILP32 the two disagree: the s2n branch compiles against 32-bit scalar words, and CMake meanwhile downgrades ARCH so no s2n assembly is even built.

## Does it matter

Those targets cannot build the library at all instead of using the portable fiat path, and the type mismatch is exactly the kind that becomes an over-read if diagnostics are relaxed.

## What would fix it

Add defined(OPENSSL_64_BIT) to the EC_NISTP_USE_S2N_BIGNUM condition in ec_nistp.h.

## Words I introduce

- x32/ILP32: 64-bit CPU instruction set with 32-bit pointers.
- branch selection: preprocessor choice of implementation.
