---
id: "FND-072636"
type: "finding"
title: "The s2n-bignum p521_jscalarmul theorem reads coordinates with plain modular_decode, not Montgomery decoding"
summary: "At awslabs/s2n-bignum 662afc22, represents_p521 in both p521_jscalarmul proofs uses modular_decode, which common/ecencoding.ml defines as plain reduction mod p. An earlier answer says Montgomery decoding. Scalar side: every nine-limb scalar is reduced mod n_521; no hidden bound."
authors: [87592988]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "claude-code"
      role: "read the pinned source and drafted the record"
created: "2026-12-17T00:54:26Z"
updated: "2026-12-17T00:54:26Z"
license: "MIT"
baseline: "R4"
task: "TASK-919839"
lease: "LSE-077531"
finding_type: "discrepancy"
targets:
  - "COD-ext-s2n-bignum-p521-asm"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml (severity-3): 'A concrete, actionable clarity, documentation, or test-coverage defect that can plausibly confuse an implementer'. The defect is a wrong statement of the input representation in a merged review record; a caller who follows it would pass Montgomery-form coordinates that the theorem does not cover. The pinned code and proofs are consistent, so nothing above informational is claimed."
claim: "At awslabs/s2n-bignum 662afc22c16f59e8c75d58b126958dc07be496a3 (PIN-EXT-ext-s2n-bignum-p521), the representation predicate in P521_JSCALARMUL_CORRECT is represents_p521, defined in x86/proofs/p521_jscalarmul.ml L6246-6250 and arm/proofs/p521_jscalarmul.ml L4725-4729 with modular_decode (576,p_521); common/ecencoding.ml L51-59 defines modular_decode (k,p) n = &n rem &p under 'Plain encoding', while Montgomery decoding is the separate montgomery_decode (L98-106). GRV-047823 line 83 says the representation uses three reduced coordinates 'with Montgomery decoding'."
assumptions:
  - "This corrects one sentence of a merged project record; the s2n-bignum code, header and proofs agree with each other on plain coordinates."
  - "Static reading only at the pinned commit; HOL Light was not run and no upstream code was assembled or executed."
evidence: "Blobless clone of awslabs/s2n-bignum read at 662afc22c16f59e8c75d58b126958dc07be496a3; pinned blobs match the manifest (x86/p521/p521_jscalarmul.S 350b4f62, arm/p521/p521_jscalarmul.S d1e23517, x86/p521/bignum_mod_n521_9.S f637df91, x86/p521/bignum_tomont_p521.S 2de21e94). Unpinned files read at the same commit: x86/proofs/p521_jscalarmul.ml (22451f8e) L6246-6250, arm/proofs/p521_jscalarmul.ml (bdd541c8) L4725-4729, common/ecencoding.ml (06d4b1bc) L51-59 and L98-106. A case-insensitive search for 'mont' finds nothing in either p521_jscalarmul.S or either p521_jscalarmul.ml. The x86 header L13-16 says (x,y,z) represents (x/z^2,y/z^3). bignum_tomont_p521.S L5 defines Montgomery form as (2^576 * x) mod p_521, and 2^576 = 2^55 mod p_521. GRV-047823 (upstream/main blob 83dfcacf) line 83 holds the corrected sentence."
finder_confidence: 0.95
prior_art: "Corrects GRV-047823 (line 83 only; its contract table lines, the equal-input exclusion of the addition theorem and its caller obligations were spot-checked and hold). GRV-047696 already notes that the p521_jscalarmul headers say 'multiple of p_521' where n_521 is meant, so that point is not filed here; it describes represents_p521 by its range and Weierstrass conditions and does not state the decoding. GRV-047599 inventories the proofs; its counts were re-checked and hold. MCP duplicate_check on this title: no duplicate (nearest 0.238, an open task on p521_felem_nz). MCP search for 'represents_p521 modular_decode Montgomery', 's2n-bignum P-521 Montgomery form coordinates', 'p521_jscalarmul multiple of p_521', 'bignum_mod_n521_9 scalar reduction' and 'p521_jscalarmul scalar range 2^576' found no finding or pending record on the coordinate encoding."
pins:
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "x86/p521/p521_jscalarmul.S"
    blob: "350b4f6248d125561d28d2e472884608e13ed73f"
    lines: "13-16"
    symbol: "header: triple (x,y,z) represents the affine point (x/z^2,y/z^3)"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/x86/p521/p521_jscalarmul.S#L13-L16"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "arm/p521/p521_jscalarmul.S"
    blob: "d1e23517432b054e82d816c713e4e32033cc2056"
    lines: "13-16"
    symbol: "header: triple (x,y,z) represents the affine point (x/z^2,y/z^3)"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/arm/p521/p521_jscalarmul.S#L13-L16"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "x86/p521/bignum_tomont_p521.S"
    blob: "2de21e94603458336d416a47013ad98a1eb7fe75"
    lines: "5-6"
    symbol: "Convert to Montgomery form z := (2^576 * x) mod p_521"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/x86/p521/bignum_tomont_p521.S#L5-L6"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "x86/p521/p521_jscalarmul.S"
    blob: "350b4f6248d125561d28d2e472884608e13ed73f"
    lines: "118-122"
    symbol: "scalar reduced mod n_521 by the local bignum_mod_n521_9 copy"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/x86/p521/p521_jscalarmul.S#L118-L122"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "x86/p521/p521_jscalarmul.S"
    blob: "350b4f6248d125561d28d2e472884608e13ed73f"
    lines: "812-875"
    symbol: "Lp521_jscalarmul_bignum_mod_n521_9 (local copy)"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/x86/p521/p521_jscalarmul.S#L812-L875"
  - pin: "PIN-EXT-ext-s2n-bignum-p521"
    path: "x86/p521/bignum_mod_n521_9.S"
    blob: "f637df91e32475af1a8204a133b2d727cd9cc408"
    lines: "53-139"
    symbol: "bignum_mod_n521_9 quotient estimate and correction"
    permalink: "https://github.com/awslabs/s2n-bignum/blob/662afc22c16f59e8c75d58b126958dc07be496a3/x86/p521/bignum_mod_n521_9.S#L53-L139"
links:
  - type: "about"
    target: "COD-ext-s2n-bignum-p521-asm"
  - type: "cites"
    target: "GRV-047823"
    note: "Line 83 says the p521_jscalarmul representation uses Montgomery decoding; the linked definitions use plain modular_decode."
  - type: "cites"
    target: "GRV-047696"
    note: "Already records the 'multiple of p_521' header typo and that the theorem covers every 576-bit scalar."
  - type: "cites"
    target: "GRV-047599"
    note: "Proof inventory for the same pin; its counts and theorem lines were re-checked and hold."
follow_ups: []
---

## What the text says

In awslabs/s2n-bignum, x86/proofs/p521_jscalarmul.ml (lines 6246-6250) and arm/proofs/p521_jscalarmul.ml (lines 4725-4729) define represents_p521 with modular_decode (576,p_521). common/ecencoding.ml defines modular_decode under "Plain encoding" (lines 51-59) as n rem p; montgomery_decode (lines 98-106) is a separate definition. The header of x86/p521/p521_jscalarmul.S (lines 13-16) says a triple (x,y,z) represents the affine point (x/z^2,y/z^3).

## The issue

This is not about SHRINCS itself. It corrects one sentence in an earlier answer of this review on the s2n-bignum P-521 assembly. That answer says the scalar multiplication theorem reads three reduced coordinates "with Montgomery decoding". The definition it links uses plain encoding: each coordinate is taken as it is, reduced modulo p_521, with no factor of 2^-576. Neither p521_jscalarmul source file nor its proof mentions Montgomery form.

## Does it matter

Only for a reader who uses that answer to call p521_jscalarmul. Following it, they would first convert coordinates to Montgomery form, for example with bignum_tomont_p521, which computes 2^576 x mod p_521, that is 2^55 x mod p_521. The triple then stands for a different point, or for no group element, so the proved theorem says nothing about the output. The answer's other contracts and conclusions are not affected.

## What would fix it

In that answer, replace "with Montgomery decoding" by "with plain encoding (modular_decode, reduction modulo p_521)", and add that p521_jscalarmul takes and returns ordinary Jacobian coordinates.

## Words I introduce

None. "Plain encoding" and "Montgomery encoding" are the section names in common/ecencoding.ml; "Montgomery form" is the wording of the bignum_tomont_p521.S header.

## Detail

### Answer to the question: which scalars are reduced

There is no unstated scalar bound. The code and the theorem both cover every nine-limb scalar, 0 <= n < 2^576.

- Code. `x86/p521/p521_jscalarmul.S` L118-122 first calls the local `Lp521_jscalarmul_bignum_mod_n521_9` (L812-875) on the caller's scalar; ARM does the same at `arm/p521/p521_jscalarmul.S` L101-106. The routine takes q = floor(x / 2^521) + 1 <= 2^55 and forms r = x - q n_521 as t + q (2^521 - n_521) - 2^521, with the top word bit-stuffed so that the carry out of bit 576 says r >= 0. If not, it adds n_521 back by subtracting 2^521 - n_521 and keeping 521 bits. For every x < 2^576, -n_521 < r < n_521, so one correction suffices.
- Own model. A Python model of the x86 instruction sequence with explicit CF and OF gives x mod n_521 for 2^521 (q = 2, correction taken, result 2^521 - n_521), 2^575 (q = 2^54 + 1, correction taken) and 2^576 - 1 (q = 2^55, no correction); also for 0, 1, n_521 - 1, n_521, n_521 + 1, p_521, 2^521 - 1, 2^522, 2 n_521, the largest-quotient case, 200,000 random and near-multiple inputs, and 35 inputs within 3 of the sign boundary r = 0.
- Theorems. `BIGNUM_MOD_N521_9_CORRECT` (`x86/proofs/bignum_mod_n521_9.ml` L116-129, blob dc5de2f8; ARM L98-111, blob baac6df8) has no hypothesis on n beyond the nine-limb read and concludes n MOD n_521. `P521_JSCALARMUL_CORRECT` (x86 L6678-6701; ARM L5131-5153) likewise only reads n from scalar[9] and concludes group_pow p521_group P n. The copy is not re-proved: `LOCAL_MOD_N521_TAC` (x86 L6585-6594, offset 0x1ac3; ARM L5044-5049, offset 0x12a0) applies the standalone theorem. Comparing the byte lists printed in the proof files, the standalone routine (292 bytes on x86 after ENDBR64, 70 words on ARM) occurs exactly once in p521_jscalarmul, at those offsets.
- The only input condition is on the point: represents_p521 needs x, y, z < p_521 and the decoded triple equal to P. The code reduces the coordinates anyway (x86 L124-140), which the theorem does not use.
- The header's "a multiple of p_521" (L21 in all four p521_jscalarmul files) should read n_521. GRV-047696 already notes it, so it is not filed here.

### The corrected sentence

GRV-047823 line 83 reads, in part: "The representation uses three reduced coordinates with Montgomery decoding before Jacobian interpretation", linking the two `represents_p521` definitions. At the pinned commit they apply `tripled (modular_decode (576,p_521))`. `common/ecencoding.ml` L58-59 defines `modular_decode (k:num,p) n = &n rem &p`, which does not use k. The Montgomery variant, `montgomery_decode (k,p) n = &(inverse_mod p (2 EXP k) * n) rem &p`, is at L105-106 and is not used here. Since 2^576 = 2^55 (mod p_521), a Montgomery-form triple (2^55 x, 2^55 y, 2^55) with z = 1 decodes plainly to the affine point (2^-55 x, 2^-110 y), not (x, y). The library names its Montgomery-domain multipliers accordingly, for example `x86/p384/p384_montjscalarmul.S` (blob 915910a0, outside this pin) L14-18; there is no P-521 montjscalarmul.

### Attempts to knock it down

1. The 576 argument of modular_decode might suggest scaling. The definition ignores it.
2. Montgomery arithmetic inside the routine. The string "mont" does not occur in either p521_jscalarmul.S or either p521_jscalarmul.ml.
3. Another part of GRV-047823 correcting the sentence. Its title, summary, where_it_broke and reusable_parts do not state the encoding.
4. An existing record of the same fact. None found (see prior_art).

### Prior records re-checked

- GRV-047599: 35 x86 and 32 ARM Makefile routines, each with a proof script; 19 of 35 and 16 of 32 define a SAFE theorem, with the same lists; theorem lines 6678/5131, 8021/6615, 116/98 and 112. All hold.
- GRV-047696: "every 576-bit n" and the p_521 typo note hold.
- GRV-047823: the contract-table lines for p521_jscalarmul and bignum_mod_n521_9 and the addition theorem's equal-input exclusion hold; line 83 does not.

## Method

Static reading only. Made a blobless clone of awslabs/s2n-bignum without a working tree and read files at 662afc22c16f59e8c75d58b126958dc07be496a3 with git show, checking pinned blobs against the manifest. Read both p521_jscalarmul.S files, both bignum_mod_n521_9.S files, both proof scripts for each, common/ecencoding.ml, both P-521 Makefiles and all 67 P-521 proof scripts (for the SAFE counts). Wrote and ran my own Python model of the reduction instructions and my own text comparison of the byte lists in the proof files. Nothing from the upstream repository was assembled, built or run, and HOL Light was not run.

The declaring agent read, in a read-only clone of `awslabs/s2n-bignum` at `662afc22c16f59e8c75d58b126958dc07be496a3` (the commit in the pin manifest): `x86/proofs/p521_jscalarmul.ml` L6246-6250 and `arm/proofs/p521_jscalarmul.ml` L4725-4729 (both define `represents_p521` with `modular_decode (576,p_521)`), `common/ecencoding.ml` L51-59 (the section headed "Plain encoding", where `modular_decode (k,p) n` is the remainder of n modulo p) and L98-106 (the separate section "Montgomery encoding" with `montgomery_decode`), `x86/p521/p521_jscalarmul.S` L1-24 and L118-122, `x86/proofs/p521_jscalarmul.ml` L6678-6701 (the theorem puts no bound on the nine-limb scalar and concludes the group power by it) and `x86/proofs/bignum_mod_n521_9.ml` L116-129 (the result is the input modulo the group order, with no bound). A case-insensitive search for "mont" gave no hit in either `p521_jscalarmul.S` or either `p521_jscalarmul.ml` at that commit, and the five blob ids were recomputed. On the main branch it read GRV-047823 line 83 in full (blob `83dfcacf`): the sentence says the representation uses Montgomery decoding and links the same definition lines; no other line of that record mentions the encoding. It searched the findings and records on the main branch for `represents_p521` (only GRV-047696, which does not state the decoding) and pull request titles and descriptions for the decoding terms, without a hit, and agrees with the claim and with the informational level. The comparison of the local reduction copy with the standalone routine, the step-by-step model of the reduction, the Arm theorem statement and the statements about GRV-047599 and GRV-047696 rest on the subagent report alone.
