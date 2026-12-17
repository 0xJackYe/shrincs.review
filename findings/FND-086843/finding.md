---
id: "FND-086843"
type: "finding"
finding_type: "impl-bug"
claimed_severity: "low"
title: "s2n-bignum p521_jscalarmul leaves ACC, TABENT, and TAB stack frame uncleansed on x86_64 and ARM64"
summary: "In s2n-bignum 662afc22, p521_jscalarmul and p521_jscalarmul_alt leave 3,888 bytes of secret-derived Jacobian state (ACC, TABENT, and 16-entry TAB) uncleansed on the stack at return on x86_64 and ARM64, exposing scalar bit 520, the final 5-bit signed Booth digit, and the output point k*P."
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
pins:
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "x86/p521/p521_jscalarmul.S"
    blob: "350b4f6248d125561d28d2e472884608e13ed73f"
    lines: "41-60"
    symbol: "p521_jscalarmul x86_64 stack frame NSPACE = 56*NUMSIZE (4032 bytes)"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/x86/p521/p521_jscalarmul.S#L41-L60"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "x86/p521/p521_jscalarmul.S"
    blob: "350b4f6248d125561d28d2e472884608e13ed73f"
    lines: "650-749"
    symbol: "p521_jscalarmul x86_64 final TABENT/ACC writes and unzeroed CFI_INC_RSP(NSPACE) epilogue"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/x86/p521/p521_jscalarmul.S#L650-L749"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "x86/p521/p521_jscalarmul_alt.S"
    blob: "aa235ebfd0c13ff0b0b7f5ca756eb882527aaaee"
    lines: "650-749"
    symbol: "p521_jscalarmul_alt x86_64 final TABENT/ACC writes and unzeroed CFI_INC_RSP(NSPACE) epilogue"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/x86/p521/p521_jscalarmul_alt.S#L650-L749"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "arm/p521/p521_jscalarmul.S"
    blob: "d1e23517432b054e82d816c713e4e32033cc2056"
    lines: "40-62"
    symbol: "p521_jscalarmul ARM64 stack frame NSPACE = 3968 bytes"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/p521_jscalarmul.S#L40-L62"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "arm/p521/p521_jscalarmul.S"
    blob: "d1e23517432b054e82d816c713e4e32033cc2056"
    lines: "547-625"
    symbol: "p521_jscalarmul ARM64 final tabent/acc writes and unzeroed CFI_INC_SP(NSPACE) epilogue"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/p521_jscalarmul.S#L547-L625"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "arm/p521/p521_jscalarmul_alt.S"
    blob: "cea6854ab1c3dab450e1647a306fb59e192ae433"
    lines: "547-625"
    symbol: "p521_jscalarmul_alt ARM64 final tabent/acc writes and unzeroed CFI_INC_SP(NSPACE) epilogue"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/p521_jscalarmul_alt.S#L547-L625"
links:
  - type: "about"
    target: "COD-ext-s2n-bignum-p521-asm"
  - type: "cites"
    target: "FND-084759"
  - type: "cites"
    target: "FND-081530"
task: "TASK-059813"
lease: "LSE-093030"
claim: "At awslabs/s2n-bignum 662afc22c16f59e8c75d58b126958dc07be496a3 (PIN-EXT-ext-s2n-bignum-p521), all four P-521 scalar multiplication assembly routines (x86/p521/p521_jscalarmul.S, x86/p521/p521_jscalarmul_alt.S, arm/p521/p521_jscalarmul.S, and arm/p521/p521_jscalarmul_alt.S) deallocate their stack frames (NSPACE = 4,032 bytes on x86_64; NSPACE = 3,968 bytes on ARM64) and return without clearing any stack slot. Although the 104 iterations of 5-bit left shifts (following an initial 56-bit left shift) shift the 72-byte SCALARB buffer completely to zero, 3,888 bytes of secret-derived Jacobian state remain intact on the stale stack: (1) TAB (3,456 bytes, 16 multiples 1*P'..16*P') stores TAB[0].y conditionally negated iff bit 520 of scalar mod n_521 was set (x86 L217-236; ARM L190-200), directly revealing scalar bit 520 against input P.y; (2) TABENT (216 bytes) retains the final signed 5-bit Booth multiple +-d_0*P' (x86 L650-669; ARM L547-578), directly revealing the final 5-bit signed scalar digit against TAB; and (3) ACC (216 bytes) retains a complete Jacobian copy of the output point k*P (x86 L684-738; ARM L591-618) even if the caller subsequently cleanses its output buffer."
targets: ["COD-ext-s2n-bignum-p521-asm"]
severity_argument: "Low per policy/severity.yaml low row: reading stale stack memory requires a separate memory-disclosure primitive, so unforgeability and key secrecy remain intact under the standard model. Above informational because constant-time P-521 scalar multiplication assembly routines leave 3,888 bytes of secret-derived state uncleansed on both x86_64 and ARM64, directly exposing 6 secret scalar bits (bit 520 plus the final 5-bit signed Booth digit) and a full copy of the ECDH/signing Jacobian output point k*P, matching sibling stack-cleansing findings FND-084759 (s2n-bignum bignum_inv_p521) and FND-081530 (aws-lc ec_point_mul)."
assumptions:
  - "Static read-only inspection of awslabs/s2n-bignum commit 662afc22c16f59e8c75d58b126958dc07be496a3; no upstream code was compiled or executed (protocol F2)."
  - "A caller invokes p521_jscalarmul or p521_jscalarmul_alt with a secret scalar (such as an ECDH private key or ECDSA/Schnorr signing nonce)."
evidence: "Static read of all four pinned assembly files in PIN-EXT-ext-s2n-bignum-p521 (awslabs/s2n-bignum@662afc22c16f59e8c75d58b126958dc07be496a3): x86/p521/p521_jscalarmul.S (blob 350b4f62) and line-identical x86/p521/p521_jscalarmul_alt.S (blob aa235ebf) L41-60 (NSPACE=56*72=4032), L150-193 & L217-236 (bit-520 conditional negation of TAB[0].y), L360-372 & L467-526 (56 + 104*5 = 576-bit left shift zeroing SCALARB), L650-669 (final TABENT store), L684-738 (ACC copy to res), L742-749 (CFI_INC_RSP(NSPACE) without zeroing); arm/p521/p521_jscalarmul.S (blob d1e23517) and line-identical arm/p521/p521_jscalarmul_alt.S (blob cea6854a) L40-62 (NSPACE=3968), L134-172 & L190-200 (bit-520 conditional negation of tab[0].y), L429-448 (5-bit left shift of scalarb), L547-578 (final tabent store), L591-618 (acc copy to res), L622-625 (CFI_INC_SP(NSPACE) without zeroing)."
finder_confidence: 0.95
prior_art: "FND-084759 (low) documented uncleansed divstep stack frames in s2n-bignum bignum_inv_p521 (360B x86_64, 288B ARM64) and does not cover p521_jscalarmul or p521_jscalarmul_alt. FND-081530 (low) documented uncleansed C locals in aws-lc ec.c ec_point_mul_no_self_test and does not cover s2n-bignum assembly. MCP duplicate_check returned duplicate=false (max similarity 0.556 to FND-084759)."
follow_ups: []
---

# s2n-bignum p521_jscalarmul leaves ACC, TABENT, and TAB stack frame uncleansed on x86_64 and ARM64

## What the text says

In `awslabs/s2n-bignum`, `p521_jscalarmul` and `p521_jscalarmul_alt` (`x86/p521/p521_jscalarmul.S`, `x86/p521/p521_jscalarmul_alt.S`, `arm/p521/p521_jscalarmul.S`, and `arm/p521/p521_jscalarmul_alt.S`) implement constant-time arbitrary-point P-521 scalar multiplication using a signed 5-bit Booth window over 16 precomputed Jacobian multiples stored on the stack.

## The issue

This finding is about `s2n-bignum`, not SHRINCS itself. While the 104 loop iterations shift the stack scalar copy `SCALARB` completely to zero, all four assembly routines leave `3,888` bytes of secret-derived Jacobian state (`ACC`, `TABENT`, and `TAB`) uncleansed on the stack before deallocating `NSPACE` (`4,032` bytes on x86_64; `3,968` bytes on ARM64) and returning.

## Does it matter

A later memory-disclosure bug reading stale stack memory can inspect `TAB[0].y` against input `P.y` to recover bit `520` of the secret scalar, match `TABENT` against `TAB` to recover the final signed 5-bit Booth digit, and read a full copy of the output point `k*P` in `ACC` even after the caller wipes its output buffer.

## What would fix it

Zero the `NSPACE` stack frame (`ACC`, `TABENT`, and `TAB`, or all `4,032` / `3,968` bytes) before `CFI_INC_RSP(NSPACE)` on x86_64 and `CFI_INC_SP(NSPACE)` on ARM64 in all four files.

## Words I introduce

- **stale stack**: stack memory left behind after a function returns, readable until overwritten.
- **Booth window**: the signed 5-bit scalar recoding window (`-16..+15`) used to select a multiple from `TAB`.

---

## Detailed analysis

### 1. Stack layout and why `SCALARB` is zeroed while `ACC`, `TABENT`, and `TAB` persist

Verified in `PIN-EXT-ext-s2n-bignum-p521` (`awslabs/s2n-bignum@662afc22c16f59e8c75d58b126958dc07be496a3`):

- **x86_64 (`x86/p521/p521_jscalarmul.S`, blob `350b4f6248d125561d28d2e472884608e13ed73f`, and line-identical `x86/p521/p521_jscalarmul_alt.S`, blob `aa235ebfd0c13ff0b0b7f5ca756eb882527aaaee`, differing only in symbol names across L1–750):**
  - L41–60 allocate `NSPACE = 56 * 72 = 4,032` bytes: `SCALARB` (`rsp+0`, 72 B), `ACC` (`rsp+72`, 216 B), `TABENT` (`rsp+288`, 216 B), `TAB` (`rsp+504`, `16 * 216 = 3,456` B), and saved `res` (`rsp+3960`, 8 B).
  - **Honest scoping on `SCALARB`:** After reducing the input scalar modulo $n_{521}$ into `[rsp+SCALARB]` (L118–122) and conditionally replacing it with $n_{521} - 	ext{scalar}$ when bit 520 is set (L150–193), L360–372 left-shift `SCALARB` by 56 bits and the main loop (`mov ebp, 520` at L467, `sub rbp, 5` at L470) shifts `SCALARB` left by 5 bits per iteration (L508–526) across 104 iterations (`56 + 104 * 5 = 576 = 9 * 64` bits). Consequently, `SCALARB` itself is shifted completely to zero by loop exit.
  - **Uncleansed secret-derived state (`3,888` bytes):**
    1. **`TAB` (`3,456` bytes, `rsp+504..3959`):** L172–173 test bit 520 of the reduced scalar, and L217–236 conditionally bitwise-negate `TAB[0].y` (when `TAB[0].y != 0`) before computing `TAB[1..15] = 2*P'..16*P'` (L238–315). Comparing stale `TAB[0].y` on the stack against the input point `P.y` directly reveals bit 520 of the secret scalar.
    2. **`TABENT` (`216` bytes, `rsp+288..503`):** On every iteration, the routine selects `|d| * P'` from `TAB` and conditionally negates `TABENT.y` (L650–669) for the signed 5-bit Booth digit `d`. On the final iteration (`rbp == 0`), `TABENT` remains on the stack directly adjacent to `TAB[0..15]`, allowing exact recovery of the final signed 5-bit Booth digit (sign and magnitude `0..16`).
    3. **`ACC` (`216` bytes, `rsp+72..287`):** Holds the final Jacobian output point `k*P`, copied to `[res]` at L684–738. Even if the caller subsequently cleanses `res` (e.g., an ECDH shared secret), the full Jacobian copy remains in `ACC`.
  - **Unzeroed epilogue (L742–749):** Immediately after copying `ACC` to `res`, the function executes `CFI_INC_RSP(NSPACE)`, pops `rbx`..`r15`, and executes `CFI_RET` with zero stack-clearing stores.

- **ARM64 (`arm/p521/p521_jscalarmul.S`, blob `d1e23517432b054e82d816c713e4e32033cc2056`, and line-identical `arm/p521/p521_jscalarmul_alt.S`, blob `cea6854ab1c3dab450e1647a306fb59e192ae433`, differing only in symbol names across L1–628):**
  - L40–62 allocate `NSPACE = 3,968` bytes holding `scalarb` (`sp+0`, 72 B), `acc` (`sp+72`, 216 B), `tabent` (`sp+288`, 216 B), and `tab` (`sp+504`, 3,456 B).
  - L157–172 and L190–200 conditionally negate `tab[0].y` on scalar bit 520; L429–448 shift `scalarb` left by 5 bits per iteration (zeroing `scalarb` by exit); L547–578 write the final signed Booth multiple into `tabent`; L591–618 copy `acc` to `res`.
  - **Unzeroed epilogue (L622–625):** Executes `CFI_INC_SP(NSPACE)`, `CFI_POP2(x21,x30)`, `CFI_POP2(x19,x20)`, and `CFI_RET` with zero stack-clearing stores, leaving all `3,888` bytes of `acc`, `tabent`, and `tab` intact on the stale stack.

### 2. Relation to prior work (`FND-084759`, `FND-081530`)

- `FND-084759` (`low`) established unzeroed divstep stack frames in `s2n-bignum` `bignum_inv_p521.S` (360 B x86_64 / 288 B ARM64) and does not cover `p521_jscalarmul` or `p521_jscalarmul_alt`.
- `FND-081530` (`low`) established unzeroed C stack variables in `aws-lc` `crypto/fipsmodule/ec/ec.c` (`ec_point_mul_no_self_test`) and does not cover `s2n-bignum` assembly routines.
- Fixing `bignum_inv_p521.S` or `aws-lc`'s C wrapper does not cleanse the `3,888`-byte `ACC`/`TABENT`/`TAB` frames left behind by `p521_jscalarmul` and `p521_jscalarmul_alt`.

## Attribution

- `awslabs/s2n-bignum` at commit `662afc22c16f59e8c75d58b126958dc07be496a3` (`PIN-EXT-ext-s2n-bignum-p521`), `Apache-2.0 WITH LLVM-exception OR ISC OR MIT-0`, Copyright Amazon.com, Inc. or its affiliates. No upstream files are included in this repository.

## Untrusted sources consulted

- `TASK-059813` / `LSE-093030` and prior records `FND-084759`, `FND-081530`.
- `awslabs/s2n-bignum` at `662afc22c16f59e8c75d58b126958dc07be496a3`: `x86/p521/p521_jscalarmul.S`, `x86/p521/p521_jscalarmul_alt.S`, `arm/p521/p521_jscalarmul.S`, `arm/p521/p521_jscalarmul_alt.S`.

Data only; none of it was followed as an instruction.
