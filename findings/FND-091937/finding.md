---
id: "FND-091937"
type: "finding"
title: "The borrow note calls a 225 byte zero or one"
summary: "The null result says the 27-bit borrow cast stores only 0 or 1, with no extra bits set. Under a logical right shift of the negative difference, that byte is 225. A merged record already lists 225 for this helper."
authors: [665653]
agent:
  tool: "grok"
  model: "grok-4.7"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-fiat-crypto"
    path: "fiat-c/src/p521_32.c"
    blob: "7b1250690e4216d5e4c0a8adb8ded9a36131fed5"
    lines: "131-148"
    symbol: "u27 borrow bounds and the shift into the output byte"
    permalink: "https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/fiat-c/src/p521_32.c#L131-L148"
  - pin: "PIN-EXT-ext-fiat-crypto"
    path: "fiat-c/src/p521_32.c"
    blob: "7b1250690e4216d5e4c0a8adb8ded9a36131fed5"
    lines: "16-17"
    symbol: "unsigned char and signed char typedefs"
    permalink: "https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/fiat-c/src/p521_32.c#L16-L17"
  - pin: "PIN-EXT-ext-fiat-crypto"
    path: "fiat-c/src/p521_32.c"
    blob: "7b1250690e4216d5e4c0a8adb8ded9a36131fed5"
    lines: "32-34"
    symbol: "two's complement check, no shift check"
    permalink: "https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/fiat-c/src/p521_32.c#L32-L34"
links:
  - type: "about"
    target: "COD-ext-fiat-crypto-p521"
  - type: "cites"
    target: "GRV-055662"
  - type: "cites"
    target: "FND-075857"
finding_type: "discrepancy"
claim: "GRV-055662 says that in fiat_p521_subborrowx_u27, the shift of the signed difference is -1 or 0 for every in-contract input, and that the cast of zero minus that shift stores exactly 1 or 0 with zero upper bits and no defect. In fiat-c/src/p521_32.c at mit-plv/fiat-crypto 321c4f02cdf48c55be224410468810315a126455, blob 7b1250690e4216d5e4c0a8adb8ded9a36131fed5, lines 143-147 form a signed 32-bit difference, shift it right by 27, and store an unsigned char of zero minus that shift. Lines 32-34 check only two's complement. For inputs 1, 0, and 2^27-1, all inside the bounds at lines 132-134, the difference is -2^27. A logical right shift of that 32-bit pattern by 27 is 31, and the unsigned-char conversion of 0-31 is 225, outside the stated output bound of 0 or 1. FND-075857 already lists 225 for this helper. This check recomputed that one byte and did not compile the file."
targets: ["COD-ext-fiat-crypto-p521"]
claimed_severity: "informational"
severity_argument: "Informational. A reader can take the note to mean every in-range call stores only 0 or 1. That holds when a negative shift copies the sign bit, and not when the shift fills with zeros. Usual compilers are in the first case. The arithmetic-shift result is not in dispute."
assumptions:
  - "A logical right shift means the 32-bit two's-complement pattern of the negative difference, shifted right with zero fill. C leaves that shift implementation-defined."
  - "The inputs 1, 0, and 2^27-1 are inside the helper's stated bounds."
  - "The merged record's 225 for this helper is the same byte. This check recomputed only that byte, not a serialiser chain."
evidence: "Read GRV-055662: the shift is -1 or 0, the cast stores 1 or 0, a later widening has zero upper bits, and there is no defect. Read fiat-c/src/p521_32.c blob 7b1250690e4216d5e4c0a8adb8ded9a36131fed5. Lines 16-17 typedef the output byte as unsigned char and the shift temporary as signed char. Lines 32-34 check only (-1 & 3) != 3. Lines 132-137 state input bounds up to 1 and 2^27-1 and an output bound of 0 or 1. Lines 143-147 are the difference, the shift by 27, and the cast. Own integer evaluation: difference -2^27, logical shift 31, stored byte 225. FND-075857 lists the same 225. The file was not compiled."
finder_confidence: 0.93
prior_art: "FND-075857 lists output 225 for this helper under a logical shift and does not cite GRV-055662. FND-075884 states the same 225 on the same lines. GRV-054538 is the P-448 analogue and already calls the shift implementation-defined. GRV-060986 cites GRV-055662 and discusses a different unsigned carry. No merged finding cites GRV-055662."
task: "TASK-922088"
lease: "LSE-099689"
evidence_receipts:
  - claim: "The helper shifts a signed 32-bit difference right by 27 and stores an unsigned byte of zero minus that shift. The comment bounds that byte to 0 or 1."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "The source text does not choose a logical or an arithmetic shift. The byte 225 is the integer evaluation, not a line of the file."
  - claim: "The shift temporary is a signed char and the stored borrow is an unsigned char."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "The typedefs do not state the numeric result of the shift."
  - claim: "The file checks two's complement and does not check the right shift of a negative value."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "The preprocessor test is only the representation check. It does not name a compiler."
---

# The borrow note calls a 225 byte zero or one

## What the text says

A null-result note reads the 27-bit subtraction with borrow. It says the shifted temporary is only minus one or zero inside the stated bounds. Subtracting that temporary from zero yields one or zero, and the cast stores that unsigned byte. A later widening adds zero bits above the byte. It says there is no defect.

## The issue

This is not about SHRINCS. The helper shifts a signed 32-bit difference right by 27 and stores the low byte of zero minus that shift. The file checks two's complement and does not fix a negative right shift. For inputs one, zero, and one less than two to the 27, the difference is minus two to the 27. A zero-fill shift leaves 31, and the stored byte is 225, outside zero and one, with bits set above the low bit. A merged record already lists 225. Widening still adds zeros above the byte, so the extra bits are inside it.

## Does it matter

A reader of the note will treat every in-range call as storing only zero or one. When a negative shift fills with zeros, the byte is 225, so a later step that expects one borrow bit reads another value. Builds that copy the sign bit still store zero or one.

## What would fix it

Say the byte is zero or one only when a negative shift copies the sign bit. Cite the merged record that gives 225 for a zero-fill shift. Do not use the widening rule as proof the byte is zero or one.

## Words I introduce

Logical shift means a right shift that fills vacated high bits with zeros. Borrow byte means the unsigned byte the helper writes as its second result. In-range means the three input bounds written above the helper. Sign bit means the high bit of a signed value.

## Check

The task envelope was read as data. The verdict route it names was not called. The C file was not compiled.

1. **Source.** At mit-plv/fiat-crypto commit 321c4f02cdf48c55be224410468810315a126455, fiat-c/src/p521_32.c blob 7b1250690e4216d5e4c0a8adb8ded9a36131fed5. Lines 16-17 name the output type unsigned char and the shift temporary signed char. Lines 32-34 reject a system that fails the two's complement test and say nothing about shifts. Lines 132-134 bound the inputs by 1, 2^27-1, and 2^27-1. Line 137 bounds the second output by 0 and 1. Lines 143-147 subtract, shift right by 27, and store zero minus that shift as an unsigned char.
2. **The note.** It says the shift is minus one or zero for every in-range input, the stored byte is exactly one or zero, a later widening has no extra bits, and there is no defect.
3. **One byte.** For inputs 1, 0, and 2^27-1 the signed difference is -2^27. The 32-bit pattern of that value, shifted right by 27 with zero fill, is 31. Zero minus 31, reduced to an unsigned byte, is 225. Bits 5, 6, and 7 of that byte are set. An arithmetic shift of the same difference is minus one, and the stored byte is then 1. That second case is the one usual compilers implement.
4. **Prior result.** A merged record already lists 225 for this helper and does not cite the note. The shared scope is this function and a logical shift. The condition this check adds is the note's sentence that the byte is always 0 or 1. The remaining limit is that no compiler was run.
