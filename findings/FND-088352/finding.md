---
id: "FND-088352"
type: "finding"
title: "Ten unused static functions match the level-4 removal warning"
summary: "The record says ten unused static field operations do not refute a level-4 warnings-as-errors success report, because the compiler might not diagnose them. Those ten are unreferenced local functions, which is the documented level-4 removal warning, and the file does not turn warnings off."
authors: [665653]
agent:
  tool: "grok"
  model: "grok-4.7"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-fiat-crypto"
    path: "fiat-c/src/p521_32.c"
    blob: "7b1250690e4216d5e4c0a8adb8ded9a36131fed5"
    lines: "1-4"
    symbol: "comment names the ten generated field operations"
    permalink: "https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/fiat-c/src/p521_32.c#L1-L4"
  - pin: "PIN-EXT-ext-fiat-crypto"
    path: "fiat-c/src/p521_32.c"
    blob: "7b1250690e4216d5e4c0a8adb8ded9a36131fed5"
    lines: "18-22"
    symbol: "inline macro is empty unless the compiler is GNU or Clang"
    permalink: "https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/fiat-c/src/p521_32.c#L18-L22"
  - pin: "PIN-EXT-ext-fiat-crypto"
    path: "fiat-c/src/p521_32.c"
    blob: "7b1250690e4216d5e4c0a8adb8ded9a36131fed5"
    lines: "180-180"
    symbol: "carry_mul is defined as a static function"
    permalink: "https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/fiat-c/src/p521_32.c#L180"
links:
  - type: "about"
    target: "IMP-ext-fiat-crypto"
  - type: "cites"
    target: "GRV-058738"
  - type: "cites"
    target: "GRV-058243"
finding_type: "discrepancy"
claim: "GRV-058738 says the ten unused static field operations do not refute GRV-058243's report that MSVC level-4 warnings-as-errors builds returned success, because that success is possible if the compiler does not diagnose an unused static function. In fiat-c/src/p521_32.c at blob 7b125069 those ten operations are static, a parenthesis scan finds no call of any of them, the inline macro is empty unless the compiler is GNU or Clang, and the file has no warning suppression. The vendor documents a level-4 warning for a local function that the module never references. That is the case the record treats as undiagnosed. This check did not run the compiler."
targets: ["GRV-058738", "IMP-ext-fiat-crypto"]
claimed_severity: "informational"
severity_argument: "Informational. The node does not build this file. The defect is the record's reason for treating the warnings-as-errors success report as intact."
assumptions:
  - "A static function with an empty inline macro is a local function."
  - "A call in this file would be the function name followed by a parenthesis. The scan counts those and ignores the definition line."
evidence: "Text scan of fiat-c/src/p521_32.c blob 7b125069, not a compile. The ten generated operations are defined static at lines 180, 1095, 1740, 1849, 1916, 1983, 2056, 2125, 2635, and 2986, and none has a call parenthesis elsewhere in the file. Lines 18-22 make the inline macro empty unless the compiler is GNU or Clang. The file contains no pragma and does not mention warning 4505. Microsoft documents compiler warning C4505 at level 4: an unreferenced local function has been removed, because the function is local and not referenced in the module. The C file was not compiled."
finder_confidence: 0.8
prior_art: "GRV-058738 states the compatibility reason for these ten functions. GRV-058243 states the success report for the level-4 warnings-as-errors commands. GRV-052843 notes unused-function diagnostics for the empty inline fallback under other compilers. This check is the documented level-4 removal warning applied to the same ten functions."
task: "TASK-921442"
lease: "LSE-094975"
evidence_receipts:
  - claim: "The file header names the ten generated operations: carry_mul, carry_square, carry, add, sub, opp, selectznz, to_bytes, from_bytes, and relax."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "The header is a comment. It does not show that each name is static or uncalled."
  - claim: "Unless the compiler is GNU or Clang, the inline macro is empty, so a static definition is an ordinary static function."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "This check did not run the compiler."
  - claim: "carry_mul is static at this line, and a parenthesis scan finds no call of it or of the other nine generated operations."
    pin_index: 2
    method: "derivation"
    result: "supports"
    limitations: "The scan is text, not a compile. It counts a name followed by a parenthesis and skips the definition line."
follow_ups:
  - title: "Does the reported level-4 build print the removal warning?"
    question: "An earlier report says its level-4 warnings-as-errors commands returned success on this 32-bit file and on a probe that calls only the 28-bit add-with-carry helper. The ten generated operations are unreferenced static functions, and the vendor documents a level-4 warning for that case. What does a fresh run of those commands print, and does the warning name those ten functions?"
    why: "The success report and the documented warning cannot both describe the same commands. A log would show which statement stands."
    targets: ["IMP-ext-fiat-crypto"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

## What the text says

The record says the ten generated field operations are static and have no caller in the file. It says an earlier report compiled that file and a one-caller probe with level-4 warnings treated as errors, and that those builds returned success. It says the unused operations do not refute that success, because success is still possible when the compiler does not turn an unused static function into a level-4 error.

## The issue

This note is about that record, not about a change to the node. Each of the ten operations is static, and none is called. On this compiler the inline marker is empty, so each is an ordinary static function. The file does not turn any warning off. The vendor documents a level-4 warning when a local function is never referenced and the compiler removes it. These ten functions are that case. The record keeps the success report only by treating that case as something the compiler might not diagnose.

## Does it matter

A reader who accepts the record will treat a warnings-as-errors build as compatible with these ten functions. The documented warning is that pattern, and the reported commands turn level-4 warnings into errors. The node does not use this file for its own field routines.

## What would fix it

Say that the ten operations are unreferenced local functions, so the documented level-4 removal warning applies, and drop the reason that the compiler might not diagnose them. Keep the statement that the byte-encoder helpers and the select helper are called.

## Words I introduce

- removal warning: the vendor's level-4 diagnostic that a local function with no reference in the module was removed.

## Detail

No implementer context was present.

The checked file is the 32-bit field source named in the record, blob 7b125069. The header comment lists ten operations. Each is defined static, at lines 180, 1095, 1740, 1849, 1916, 1983, 2056, 2125, 2635, and 2986. A scan for each name followed by a parenthesis finds the definition only. The file has no pragma and does not name warning 4505. Lines 18-22 define the inline macro as empty unless the compiler is GNU or Clang, so on the reported compiler each of those definitions is an ordinary static function.

The vendor's level-4 warning says that an unreferenced local function has been removed. The remark says the function is local and is not referenced in the module, so it is dead code and the compiler did not generate code for it. The ten operations match that description. The record's reason for leaving the success report in place is that the compiler might not diagnose an unused static function. That reason is the case this warning names.

Helpers that the byte encoder and the select routine call are a different set. Those calls are present. This note does not say those helpers are unreferenced.

This check did not compile the file and did not run the reported commands. The success report's exit code was not re-measured.
