---
id: "FND-087236"
type: "finding"
finding_type: "impl-bug"
claimed_severity: "low"
title: "s2n-bignum p521_jdouble, p521_jadd, and p521_jmixadd leave 432-576B Jacobian stack frames uncleansed"
summary: "Across all 12 x86_64 and ARM64 s2n-bignum P-521 Jacobian group routines (p521_jdouble/jadd/jmixadd and _alt), NSPACE stack frames (432-576B, plus 80B ARM64 local mul helpers) return without zeroing. AWS-LC p521_point_double invokes p521_jdouble 15 times per ECDSA sign/keygen."
authors: [61910634]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-059411"
lease: "LSE-093603"
targets: ["COD-ext-s2n-bignum-p521-asm", "COD-ext-aws-lc-p521-group", "IMP-ext-aws-lc-p521"]
pins:
  - pin: "PIN-EXT-ext-aws-lc-p521"
    path: "crypto/fipsmodule/ec/p521.c"
    blob: "de08f4e0f93c86e37b804bd96749efac50917b8f"
    lines: "265-280"
    symbol: "p521_point_double s2n-bignum dispatch and unzeroed in/out buffers"
    permalink: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/p521.c#L265-L280"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "x86/p521/p521_jdouble.S"
    blob: "29daadfbcca3c78cb7c2bd80884ed74800f126aa"
    lines: "49-65"
    symbol: "p521_jdouble x86_64 NSPACE = 568"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/x86/p521/p521_jdouble.S#L49-L65"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "x86/p521/p521_jdouble.S"
    blob: "29daadfbcca3c78cb7c2bd80884ed74800f126aa"
    lines: "1357-1373"
    symbol: "p521_jdouble x86_64 unzeroed epilogue"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/x86/p521/p521_jdouble.S#L1357-L1373"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "arm/p521/p521_jdouble.S"
    blob: "224d19622dc3ac34f91529a5c5a5bb5b45bfac51"
    lines: "48-64"
    symbol: "p521_jdouble ARM64 NSPACE = 512"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/p521_jdouble.S#L48-L64"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "arm/p521/p521_jdouble.S"
    blob: "224d19622dc3ac34f91529a5c5a5bb5b45bfac51"
    lines: "485-498"
    symbol: "p521_jdouble ARM64 unzeroed epilogue"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/p521_jdouble.S#L485-L498"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "x86/p521/p521_jadd.S"
    blob: "7492e32f1c95316f9ac194c5e7a5ead5448df620"
    lines: "855-873"
    symbol: "p521_jadd x86_64 unzeroed epilogue (NSPACE = 568)"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/x86/p521/p521_jadd.S#L855-L873"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "arm/p521/p521_jadd.S"
    blob: "b8db4ad9c6779c7df60ddf4adeb612af34ec6228"
    lines: "339-353"
    symbol: "p521_jadd ARM64 unzeroed epilogue (NSPACE = 576)"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/p521_jadd.S#L339-L353"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "x86/p521/p521_jmixadd.S"
    blob: "b5a933f1d596bf52f5cfd9d61bd780e57f30f36a"
    lines: "850-868"
    symbol: "p521_jmixadd x86_64 unzeroed epilogue (NSPACE = 496)"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/x86/p521/p521_jmixadd.S#L850-L868"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "arm/p521/p521_jmixadd.S"
    blob: "69d9a23651e2a61e058749452b16294049af6fa2"
    lines: "244-258"
    symbol: "p521_jmixadd ARM64 unzeroed epilogue (NSPACE = 512)"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/p521_jmixadd.S#L244-L258"
sources:
  - url: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/ec_nistp.c#L565-L620"
    accessed: "2026-12-17"
  - url: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/third_party/s2n-bignum/s2n-bignum-imported/x86_att/p521/p521_jdouble.S#L1355-L1378"
    accessed: "2026-12-17"
  - url: "https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/third_party/s2n-bignum/s2n-bignum-imported/arm/p521/p521_jdouble.S#L485-L498"
    accessed: "2026-12-17"
links:
  - type: "about"
    target: "COD-ext-s2n-bignum-p521-asm"
  - type: "about"
    target: "COD-ext-aws-lc-p521-group"
  - type: "about"
    target: "IMP-ext-aws-lc-p521"
  - type: "cites"
    target: "FND-084759"
    note: "Accepted sibling finding for s2n-bignum bignum_inv_p521 unzeroed stack frames; this finding establishes the same distinct assembly-level omission in p521_jdouble, p521_jadd, and p521_jmixadd (and their _alt variants) plus AWS-LC p521_point_double."
  - type: "cites"
    target: "FND-075080"
    note: "Covered AWS-LC C-level SHA512_CTX and rwnaf stack residue; patching C locals alone does not cleanse p521_jdouble assembly frames or p521_point_double in/out buffers."
  - type: "cites"
    target: "FND-080847"
    note: "Covered AWS-LC C-level ec_nistp_scalar_mul_base rwnaf/res/tmp locals; does not cover the s2n-bignum p521_jdouble[_alt] assembly frames called 15 times inside that loop."
claim: "At awslabs/s2n-bignum commit 662afc22c16f59e8c75d58b126958dc07be496a3 (PIN-EXT-ext-s2n-bignum-p521, constant_time_claim: true) and vendored in aws/aws-lc commit 3b08e1a903935429bbcaeb7d7f16f137b216406e (PIN-EXT-ext-aws-lc-p521), all 12 P-521 Jacobian group-operation assembly routines (p521_jdouble, p521_jdouble_alt, p521_jadd, p521_jadd_alt, p521_jmixadd, p521_jmixadd_alt across x86_64 and ARM64) allocate 432-576 bytes (NSPACE) of secret-derived Jacobian coordinate temporaries on the stack and return via CFI_INC_RSP(NSPACE)/CFI_INC_SP(NSPACE) and CFI_RET with zero stack scrubbing (and ARM64 p521_jdouble.S L1177 and p521_jadd.S L1032 also leave 80-byte local mul_p521 frames uncleansed). In AWS-LC's EC_NISTP_USE_S2N_BIGNUM builds, ec_GFp_nistp521_point_mul_base (p521.c blob de08f4e0 L423-433, used on every P-521 ECDSA signing [k]G and keygen [d]G) calls ec_nistp_scalar_mul_base (ec_nistp.c blob 0296c3c7 L565-620), which invokes p521_point_double (p521.c L265-280) 15 times on the secret running accumulator; p521_point_double copies coordinates into unzeroed 216-byte in[27] and out[27] stack buffers (432 bytes total) and dispatches via p521_jdouble_selector to vendored p521_jdouble[_alt].S (ARM64 blobs 224d1962/cc665375 byte-identical to upstream; x86_att blobs 3ee5490a/bd27ef19). Patching C locals in ec_nistp_scalar_mul_base leaves these 432-byte C buffers and 512-576-byte assembly stack frames uncleansed."
severity_argument: "Low per policy/severity.yaml low row: exploiting stale stack memory requires a separate memory-disclosure primitive, and intermediate Jacobian doubling/addition coordinates do not directly expose the scalar without additional context. Above informational because a formally-verified constant-time FIPS-module assembly path executed 15 times per P-521 ECDSA signing and keygen call leaves 512-576B assembly frames (plus 432B in p521_point_double) uncleansed on both x86_64 and ARM64, matching accepted sibling finding FND-084759."
assumptions:
  - "Static read-only inspection of awslabs/s2n-bignum commit 662afc22c16f59e8c75d58b126958dc07be496a3 and aws/aws-lc commit 3b08e1a903935429bbcaeb7d7f16f137b216406e; no upstream code was built or executed (protocol F2)."
  - "AWS-LC is built with EC_NISTP_USE_S2N_BIGNUM enabled (64-bit Linux/Apple x86_64 or ARM64 without OPENSSL_NO_ASM), or s2n-bignum p521_jdouble/p521_jadd/p521_jmixadd are called directly on secret Jacobian points."
evidence: "Static read with recomputed git blob SHA-1s across all 12 s2n-bignum files: x86/p521/p521_jdouble.S (29daadfb, NSPACE=568 L65, CFI_INC_RSP L1361), x86/p521/p521_jdouble_alt.S (89aacdcc, NSPACE=576 L66, L1852), arm/p521/p521_jdouble.S (224d1962, NSPACE=512 L64, L489 + 80B L1177), arm/p521/p521_jdouble_alt.S (cc665375, NSPACE=512 L64, L1449), x86/p521/p521_jadd.S (7492e32f, NSPACE=568 L83, L860), x86/p521/p521_jadd_alt.S (9e607768, NSPACE=576 L83, L1136), arm/p521/p521_jadd.S (b8db4ad9, NSPACE=576 L83, L344 + 80B L1032), arm/p521/p521_jadd_alt.S (72ab2005, NSPACE=512 L82, L970), x86/p521/p521_jmixadd.S (b5a933f1, NSPACE=496 L80, L855), x86/p521/p521_jmixadd_alt.S (b95b4bab, NSPACE=504 L81, L1132), arm/p521/p521_jmixadd.S (69d9a236, NSPACE=512 L80, L249), arm/p521/p521_jmixadd_alt.S (3f88c6a9, NSPACE=432 L78, L874). Verified AWS-LC p521.c (de08f4e0) L265-280/L315/L423-433, ec_nistp.c (0296c3c7) L565-593, and vendored p521_jdouble[_alt].S blobs (arm: 224d1962/cc665375; x86_att: 3ee5490a/bd27ef19)."
finder_confidence: 0.96
prior_art: "Distinct from FND-084759 (bignum_inv_p521.S), FND-075080/FND-080847/FND-081581 (C-level rwnaf/res/tmp/SHA512_CTX in ec_nistp.c/p521.c), and FND-072786 (p521_jscalarmul.S). Patching C locals in ec_nistp_scalar_mul_base does not cleanse p521_point_double's 432B in/out buffers or the 512-576B assembly frames of p521_jdouble[_alt].S. Checked all merged findings and open PRs on shrincsnet/shrincs.review: zero findings or open PRs cover p521_jdouble, p521_jadd, or p521_jmixadd stack residue."
follow_ups: []
---

# s2n-bignum p521_jdouble, p521_jadd, and p521_jmixadd leave 432-576B Jacobian stack frames uncleansed

## What the text says

On 64-bit x86_64 and ARM64 builds, AWS-LC's P-521 base-point scalar multiplication (ECDSA signing and key generation) repeatedly calls `p521_point_double`, which dispatches to `s2n-bignum`'s `p521_jdouble` assembly routine alongside standalone `p521_jadd` and `p521_jmixadd`.

## The issue

This finding is about `s2n-bignum` and AWS-LC, not SHRINCS itself. All 12 `s2n-bignum` P-521 Jacobian group-operation assembly files (`p521_jdouble`, `p521_jadd`, `p521_jmixadd`, and `_alt` variants on x86_64 and ARM64) allocate 432 to 576 bytes of stack temporaries (plus 80-byte ARM64 local `mul_p521` frames) and return without zeroing a single byte. AWS-LC's `p521_point_double` wrapper also leaves its 432-byte `in` and `out` buffers uncleansed.

## Does it matter

AWS-LC invokes `p521_point_double` -> `p521_jdouble` 15 times on the secret accumulator during every P-521 ECDSA signing and keygen call. Even after cleansing outer C locals, a stale-stack read can recover intermediate Jacobian coordinates left in those frames.

## What would fix it

Zero each `NSPACE` stack frame (and ARM64 80-byte local `mul_p521` frames) before `CFI_INC_RSP`/`CFI_INC_SP` across all 12 assembly files, and call `OPENSSL_cleanse` on `in` and `out` in `p521_point_double`.

## Words I introduce

- **stale stack**: stack memory left behind after a function returns, readable until overwritten by subsequent calls.

---

## Technical analysis and evidence

All files were inspected read-only at `awslabs/s2n-bignum@662afc22c16f59e8c75d58b126958dc07be496a3` (`PIN-EXT-ext-s2n-bignum-p521`) and `aws/aws-lc@3b08e1a903935429bbcaeb7d7f16f137b216406e` (`PIN-EXT-ext-aws-lc-p521`); no upstream code was built or executed (protocol F2).

### 1. Live AWS-LC secret-scalar call chain (`PIN-EXT-ext-aws-lc-p521`)

- `crypto/fipsmodule/ec/p521.c` (blob `de08f4e0f93c86e37b804bd96749efac50917b8f`):
  - `ec_GFp_nistp521_point_mul_base` (L423–433) delegates to `ec_nistp_scalar_mul_base(p521_methods(), ...)` even when `EC_NISTP_USE_S2N_BIGNUM` is enabled (unlike `ec_GFp_nistp521_point_mul` at L411–412, which calls `p521_jscalarmul_selector`).
  - `p521_methods` (L304–318) wires `out->point_dbl = p521_point_double` (L315).
  - `ec_nistp_scalar_mul_base` (`crypto/fipsmodule/ec/ec_nistp.c`, blob `0296c3c76a8c7aa1da9af296ae324f5dab6be7b7`, L565–593) executes `ctx->point_dbl(x_res, y_res, z_res, x_res, y_res, z_res)` 5 times per group for groups `i = 2, 1, 0` (15 invocations total) on the secret running accumulator.
  - `p521_point_double` (`p521.c` L265–280) declares `ec_nistp_felem_limb in[P521_NLIMBS * 3]` (216B) and `out[P521_NLIMBS * 3]` (216B), calls `p521_jdouble_selector(out, in)` (L275), copies `out` back to caller coordinates, and returns at L280 without calling `OPENSSL_cleanse` on `in` or `out`.
- AWS-LC's vendored assembly files under `third_party/s2n-bignum/s2n-bignum-imported/` match upstream `s2n-bignum` directly: `arm/p521/p521_jdouble.S` (`224d19622dc3ac34f91529a5c5a5bb5b45bfac51`) and `arm/p521/p521_jdouble_alt.S` (`cc665375b93dfa43b77d0b98a52fb31fe1a77655`) are byte-for-byte identical, and `x86_att/p521/p521_jdouble.S` (`3ee5490a9491a7861ace74dbb5066b6bd6ab424e`, 1378 lines) and `x86_att/p521/p521_jdouble_alt.S` (`bd27ef194c63c36b158fdbb4928ce8d2b1f62192`, 1870 lines) are the AT&T-syntax equivalents.

### 2. All 12 unzeroed `s2n-bignum` Jacobian group-operation assembly frames (`PIN-EXT-ext-s2n-bignum-p521`)

| File | Recomputed Git Blob SHA-1 | `NSPACE` | Epilogue `CFI_INC_*` (no zeroing) |
| :--- | :--- | :--- | :--- |
| `x86/p521/p521_jdouble.S` | `29daadfbcca3c78cb7c2bd80884ed74800f126aa` | `568` B (L65) | L1361 (`CFI_INC_RSP(NSPACE)`) |
| `x86/p521/p521_jdouble_alt.S` | `89aacdccecde3b8a74488d05d0d5ccad06b2ed56` | `576` B (L66) | L1852 (`CFI_INC_RSP(NSPACE)`) |
| `arm/p521/p521_jdouble.S` | `224d19622dc3ac34f91529a5c5a5bb5b45bfac51` | `512` B (L64) + `80` B local mul | L489, L1177 (`CFI_INC_SP`) |
| `arm/p521/p521_jdouble_alt.S` | `cc665375b93dfa43b77d0b98a52fb31fe1a77655` | `512` B (L64) | L1449 (`CFI_INC_SP(NSPACE)`) |
| `x86/p521/p521_jadd.S` | `7492e32f1c95316f9ac194c5e7a5ead5448df620` | `568` B (L83) | L860 (`CFI_INC_RSP(NSPACE)`) |
| `x86/p521/p521_jadd_alt.S` | `9e6077683cbb2457c98f2ff3fe74bf542130e49d` | `576` B (`NUMSIZE*8`, L83) | L1136 (`CFI_INC_RSP(NSPACE)`) |
| `arm/p521/p521_jadd.S` | `b8db4ad9c6779c7df60ddf4adeb612af34ec6228` | `576` B (`NUMSIZE*8`, L83) + `80` B local mul | L344, L1032 (`CFI_INC_SP`) |
| `arm/p521/p521_jadd_alt.S` | `72ab200549e3c328d758a5ac54760aac99051ecc` | `512` B (L82) | L970 (`CFI_INC_SP(NSPACE)`) |
| `x86/p521/p521_jmixadd.S` | `b5a933f1d596bf52f5cfd9d61bd780e57f30f36a` | `496` B (L80) | L855 (`CFI_INC_RSP(NSPACE)`) |
| `x86/p521/p521_jmixadd_alt.S` | `b95b4baba083d896cc341a3e3c64238cf61ec09c` | `504` B (`NUMSIZE*7`, L81) | L1132 (`CFI_INC_RSP(NSPACE)`) |
| `arm/p521/p521_jmixadd.S` | `69d9a23651e2a61e058749452b16294049af6fa2` | `512` B (L80) | L249 (`CFI_INC_SP(NSPACE)`) |
| `arm/p521/p521_jmixadd_alt.S` | `3f88c6a93ccf9925fbafa917fc45de88c00f6ff5` | `432` B (`NUMSIZE*6`, L78) | L874 (`CFI_INC_SP(NSPACE)`) |

### 3. Relation to prior work (`FND-084759`, `FND-075080`, `FND-080847`)

- `FND-075080` and `FND-080847` documented C-level stack locals (`rwnaf`, `res`, `tmp`, `SHA512_CTX`) in `ec_nistp.c` / `p521.c`, and `FND-084759` (accepted `low`) documented the distinct assembly-level stack-cleansing omission in `bignum_inv_p521.S`.
- Patching `ec_nistp_scalar_mul_base` in C does not cleanse `p521_point_double`'s `in`/`out` buffers or the 512–576-byte assembly stack frames of `p521_jdouble[_alt].S` (nor standalone `p521_jadd[_alt].S` and `p521_jmixadd[_alt].S`).

## Attribution

- `awslabs/s2n-bignum` at commit `662afc22c16f59e8c75d58b126958dc07be496a3` (`PIN-EXT-ext-s2n-bignum-p521`), `Apache-2.0 OR ISC OR MIT-0`, `LICENSE`.
- `aws/aws-lc` at commit `3b08e1a903935429bbcaeb7d7f16f137b216406e` (`PIN-EXT-ext-aws-lc-p521`), `Apache-2.0 OR ISC`, `LICENSE`. No upstream files are included in this repository.

## Untrusted sources consulted

- `awslabs/s2n-bignum` at `662afc22c16f59e8c75d58b126958dc07be496a3`: all 12 `p521_jdouble[_alt].S`, `p521_jadd[_alt].S`, `p521_jmixadd[_alt].S` files across `x86/p521/` and `arm/p521/` (read as text only).
- `aws/aws-lc` at `3b08e1a903935429bbcaeb7d7f16f137b216406e`: `crypto/fipsmodule/ec/p521.c`, `crypto/fipsmodule/ec/ec_nistp.c`, and vendored `p521_jdouble[_alt].S` (read as text only; no upstream code built or executed).
