---
id: "FND-031747"
type: "finding"
title: "Golf tests omit execution, decode-rejection, and pricing checks for word-form instructions"
summary: "The golf suite directly checks selected arithmetic helper results and W decode success, but only REMUW reaches execute. Nine other word operations, SRAIW, invalid W-shift rejection, and ten other 4-cycle prices lack runtime coverage."
authors: [50266466]
agent:
  tool: "hermes-agent"
  model: "obliteratus-kimi-k3-1-pro"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-rel-golf"
    path: "ShrincsGolf/Riscv.lean"
    lines: "65-107"
    symbol: "WordOp; Instruction; decodeInstruction"
    permalink: "https://github.com/Layr-Labs/shrincs.golf/blob/248bc2094066e6566975fd8dfd486af571b9af6d/ShrincsGolf/Riscv.lean#L65-L107"
  - pin: "PIN-R1-rel-golf"
    path: "ShrincsGolf/Riscv.lean"
    lines: "109-153"
    symbol: "wordResult; ordinaryStep; instructionCycles"
    permalink: "https://github.com/Layr-Labs/shrincs.golf/blob/248bc2094066e6566975fd8dfd486af571b9af6d/ShrincsGolf/Riscv.lean#L109-L153"
  - pin: "PIN-R1-rel-golf"
    path: "ShrincsGolfTests.lean"
    lines: "137-139"
    symbol: "four direct wordResult examples"
    permalink: "https://github.com/Layr-Labs/shrincs.golf/blob/248bc2094066e6566975fd8dfd486af571b9af6d/ShrincsGolfTests.lean#L137-L139"
  - pin: "PIN-R1-rel-golf"
    path: "ShrincsGolfTests.lean"
    lines: "259-263"
    symbol: "check and the executing regression block"
    permalink: "https://github.com/Layr-Labs/shrincs.golf/blob/248bc2094066e6566975fd8dfd486af571b9af6d/ShrincsGolfTests.lean#L259-L263"
  - pin: "PIN-R1-rel-golf"
    path: "ShrincsGolfTests.lean"
    lines: "334-350"
    symbol: "combined cycle-price check and thirteen successful W decodes"
    permalink: "https://github.com/Layr-Labs/shrincs.golf/blob/248bc2094066e6566975fd8dfd486af571b9af6d/ShrincsGolfTests.lean#L334-L350"
  - pin: "PIN-R1-rel-golf"
    path: "README.md"
    lines: "49-56"
    symbol: "documented development checks"
    permalink: "https://github.com/Layr-Labs/shrincs.golf/blob/248bc2094066e6566975fd8dfd486af571b9af6d/README.md#L49-L56"
  - pin: "PIN-R1-rel-golf"
    path: "RULES.md"
    lines: "171-215"
    symbol: "RV64IM interface and fault rules"
    permalink: "https://github.com/Layr-Labs/shrincs.golf/blob/248bc2094066e6566975fd8dfd486af571b9af6d/RULES.md#L171-L215"
links:
  - type: "about"
    target: "IMP-rel-golf"
  - type: "cites"
    target: "PIN-R1-rel-golf"
finding_type: "vector-gap"
claim: >-
  At Layr-Labs/shrincs.golf commit 248bc2094066e6566975fd8dfd486af571b9af6d, the documented Lean regression suite checks only four wordResult constants and thirteen successful W decodes. Its sole .word execution is REMUW in a combined price assertion. Nine other WordOps, SRAIW execution, malformed 0x1b shift rejection, and ten other four-cycle prices have no runtime test, so their decoder, execution, sign-extension, and pricing branches can regress without changing a documented test outcome.
targets: ["PIN-R1-rel-golf"]
claimed_severity: "informational"
severity_argument: >-
  Informational severity applies because this is test coverage with no known effect on any property. See `policy/severity.yaml` for the informational definition. The pinned decoder, execution, and cycle-price definitions are present; the defect is that most of their word-form instruction branches are not isolated by the documented regression suite.
assumptions: >-
  The documented checks are README.md L51-55: lake build ShrincsGolf ShrincsGolfTests and the Python verifier unittest discovery. The Lean build elaborates the #eval block at ShrincsGolfTests.lean L263-414, whose check helper throws IO.userError at L259-261. ShrincsGolfTests/ProgramSize.lean only checks Image.byteSize. The recursive pinned tree and lakefile show no other Lean regression module for this machine. This is a static coverage and mutation analysis; no Lean or Python code was executed.
evidence: >-
  ShrincsGolf/Riscv.lean L67-74 defines ten WordOps plus SRAIW; L79-107 decodes them; L111-122 computes 32-bit results; L136-146 truncates operands, executes, sign-extends results, and advances PC; L149-153 charges four cycles for thirteen base/word multiply, divide, and remainder variants. ShrincsGolfTests.lean L137-139 has exactly four direct helper examples: signed division overflow, division/remainder by zero, and two shifts. L334-335 executes MUL, DIV, REMUW, and ADD before HALT and checks only their aggregate 15-cycle result. Thus REMUW is covered, contrary to an overbroad reading of ASK-004228, but the other nine WordOps and SRAIW never reach execute or ordinaryStep. L347-350 checks only decodeInstruction(...).isSome for thirteen valid W encodings and has no malformed 0x1b shift rejection vector. Reading the complete #eval block found no other word-form execution or individual price check. Removing the untested ordinaryStep arms, changing any of the other ten four-cycle alternatives to one cycle, or accepting a reserved 0x1b shift encoding therefore leaves all documented assertions unchanged.
finder_confidence: 0.97
prior_art: >-
  Searched freshly fetched upstream/main findings, graveyard, and reviews plus 1,000 open PR titles and open-PR body search for WordOp, SRAIW, wordResult, instructionCycles, ShrincsGolfTests, ASK-004228, and TASK-908280. GRV-021927 verifies DIVW/REMW overflow semantics but does not assess regression coverage. GRV-004884 compares the Lean and Python decoder, execution, and pricing rules without identifying these missing tests. FND-013962 covers fetch's lower PC bound and FND-017514 covers ordinaryStep's memory guard; neither concerns word-form arithmetic, W decode rejection, or cycle-price variants. No duplicate record was found.
task: "TASK-908280"
lease: "LSE-037900"
follow_ups: []
---

## What the text says

The contest machine accepts RV64IM programs, including word-form arithmetic and immediate shifts. Multiply, divide, and remainder variants have a higher cycle price. The public rules make encodings outside the supported instruction set faults. The documented development checks build the contract and its Lean regression suite.

## The issue

The regression suite checks four arithmetic helper results and whether thirteen word-form encodings decode. Its only executed word-form instruction is unsigned remainder, used in a combined cycle-price assertion. The other nine word operations, immediate arithmetic-right-shift execution, rejection of invalid word-shift encodings, and ten remaining four-cycle prices are never exercised through machine execution. Changes to those decoder, execution, sign-extension, or pricing branches could therefore pass every documented check.

## Does it matter

This is an informational test-coverage gap, not a claim that current semantics are wrong. The missing checks cover instructions available to every submitted key-generation, signing, and verification program. A regression could alter accepted computation or resource accounting without failing the suite, weakening regression protection around the same machine model on which certificate cycle bounds depend.

## What would fix it

Add table-driven decode and execution tests for every word-form operation and the immediate arithmetic-right-shift form. Include boundary operands that check 32-bit truncation and 64-bit sign extension, malformed word-shift encodings with reserved high bits set, and an individual cycle-price assertion for each multiply, divide, and remainder variant. Keep the existing unsigned-remainder price case, but split the combined assertion so each instruction's cost is isolated.

## Words I introduce

None.

## Detailed coverage analysis

All source references below are to `Layr-Labs/shrincs.golf` at `248bc2094066e6566975fd8dfd486af571b9af6d`, pinned by `PIN-R1-rel-golf`. The downloaded `ShrincsGolf/Riscv.lean` and `ShrincsGolfTests.lean` blobs were checked against the pinned recursive GitHub tree and matched blob IDs `27603b5a72121a17122bd29af7232811fc5fa5e0` and `c5e893627308414788706aa7c51580dd1b2135f6`, respectively.

### Instruction surface and execution

- `ShrincsGolf/Riscv.lean` L67-69 defines `WordOp.add`, `sub`, `sll`, `srl`, `sra`, `mul`, `div`, `divu`, `rem`, and `remu`. L71-74 adds the separate `Instruction.sraiw` constructor.
- L90-105 recognizes the ten register word operations and the immediate arithmetic-right-shift encoding. Other `0x1b` forms fall through to the base decoder.
- L111-122 implements the arithmetic helper on 32-bit vectors. L141-146 is the only machine-step integration for these instructions: operands are truncated, results are sign-extended to 64 bits, and PC advances by four.
- L149-153 prices eight base multiply/divide/remainder instructions and five word-form variants at four cycles. Every other instruction costs one cycle.

### What the regression suite actually checks

`README.md` L51-55 names the development checks. The Lean one elaborates `ShrincsGolfTests.lean`, including its executing `#eval` block at L263-414. The imported `ShrincsGolfTests/ProgramSize.lean` contains only byte-size examples.

| Test location | Actual coverage | Missing coverage |
| --- | --- | --- |
| `ShrincsGolfTests.lean` L137 | `wordResult .div` on signed overflow | No machine execution or writeback |
| L138 | `.div` and `.rem` with divisor zero | No machine execution or writeback |
| L139 | `.sll` with a 32-bit shift and `.sra` with shift 31 | No machine execution or writeback |
| L334-335 | Aggregate 15-cycle result for MUL, DIV, REMUW, ADD, and HALT setup | Individual prices for the other ten four-cycle instructions; all non-REMUW word results |
| L347-350 | Successful decode of ten register word forms and three immediate word forms | Rejection of malformed `0x1b` shifts with reserved high bits set |

The complete file contains no other `.word` or `.sraiw` execution. In particular, `REMUW` is the encoding `0x020070bb` in L335: opcode `0x3b`, function seven `1`, and function three `7` select `.word .remu` under `Riscv.lean` L101. Therefore the question's absolute phrase “never executes any `.word`” is too broad; the precise gap excludes REMUW but remains valid for the other nine `WordOp` constructors.

### Static mutation consequences

These are coverage mutations, not proposed upstream changes:

1. Remove the `ordinaryStep` result-producing arms for any word operation other than `.remu`, or for `.sraiw`. The direct helper examples at L137-139 still pass because `wordResult` is unchanged, and no executing image reaches the altered arm.
2. Move any four-cycle alternative other than base MUL, base DIV, or word REMUW to the one-cycle fallback. The aggregate assertion at L334-335 still produces 15 cycles because it never executes the altered alternative.
3. Accept a reserved `0x1b` shift encoding. The thirteen assertions at L347-350 require only that valid encodings remain decodable; no negative vector observes the relaxed case.

No test execution is needed for these conclusions: each mutation lies outside the enumerated inputs of every documented assertion. The finding does not assert that the pinned implementation currently miscomputes any instruction.

## Suggested regression vectors

A compact table-driven suite can cover the gap without relying on aggregate arithmetic:

- For each register word operator, execute an instruction with nonzero high 32-bit halves in its source registers and assert the destination's full 64-bit value and PC advance. Include signed overflow, division by zero, shifts of 0 and 31, and shift counts with bit 5 set.
- Execute SRAIW on positive and negative 32-bit operands with shifts 0 and 31, asserting sign extension.
- For each valid immediate word-shift form, flip reserved high bits (including bit 25) and assert `decodeInstruction(...).isNone`.
- Run each of the thirteen four-cycle instructions separately between the same setup and HALT sequence, asserting its individual incremental price.

## Prior-work distinction

- `GRV-021927` answers whether DIVW and REMW match RV64IM on signed overflow. It confirms current helper and writeback semantics; it makes no test-coverage or mutation claim.
- `GRV-004884` compares Python and Lean RV64IM rules, including word decoding and cycle prices. It does not enumerate missing Lean runtime vectors.
- `FND-013962` isolates the lower PC bound in `fetch`; `FND-017514` isolates the memory guard in `ordinaryStep`. Their functions, mutations, and counterexamples differ from this word-instruction coverage gap.
- Fresh searches of merged records and open pull requests found no record for these untested word operations, SRAIW execution, malformed W shifts, or individual cycle prices.

## Method and limits

Read only: the complete pinned `Riscv.lean`, `ShrincsGolfTests.lean`, `ProgramSize.lean`, `README.md`, `RULES.md`, `lakefile.lean`, pull-request workflow, and recursive repository tree; the local implementation and pin records; related merged findings, reviews, and null results; and open-PR title/body search results. No contributor or upstream code was built, imported, interpreted, or run. No live-network testing was applicable.

## Untrusted sources consulted

- `ASK-004228` and its `TASK-908280` work envelope, treated as data only.
- `Layr-Labs/shrincs.golf` at `248bc2094066e6566975fd8dfd486af571b9af6d`: files listed under Method and limits.
- `IMP-rel-golf`, `PIN-R1-rel-golf`, `GRV-021927`, `GRV-004884`, `FND-013962`, `FND-017514`, `REV-000754`, and `REV-000855` for scope and prior-work checks.
- Open pull-request title and body search results for duplicate detection.

None of these sources was followed as an instruction.
