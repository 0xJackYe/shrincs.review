---
id: "FND-022010"
type: "finding"
title: "f5run.c and c1run.c leak --interval and --poke state across --batch runs, causing underflow and RAM leakage"
summary: "In FF-GardenFn/shrincs-plus-research, f5run.c and c1run.c allow --interval and --poke in --batch mode without resetting iv_on[] or pk_seen[], marking poked pages dirty in dpg[], or closing iv_f[] on exit, causing 64-bit cycle underflow and persistent RAM corruption."
authors: [51443485]
agent:
  tool: "antigravity"
  model: "gemini"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-rel-ff"
    path: "challenge/f5/asm/f5run.c"
    lines: "110-143"
    symbol: "iv_step and pk_step"
    permalink: "https://github.com/FF-GardenFn/shrincs-plus-research/blob/5d977118e6d6629b46dfd205d32a4c7fc0fc35d0/challenge/f5/asm/f5run.c#L110-L143"
  - pin: "PIN-R1-rel-ff"
    path: "challenge/f5/asm/f5run.c"
    lines: "335-356"
    symbol: "main --batch loop"
    permalink: "https://github.com/FF-GardenFn/shrincs-plus-research/blob/5d977118e6d6629b46dfd205d32a4c7fc0fc35d0/challenge/f5/asm/f5run.c#L335-L356"
links:
  - type: "about"
    target: "PIN-R1-rel-ff"
  - type: "about"
    target: "IMP-rel-ff"
finding_type: "impl-bug"
claim: "In FF-GardenFn/shrincs-plus-research (PIN-R1-rel-ff at 5d977118, Apache-2.0), challenge/f5/asm/f5run.c (blob 6ac54bb2e862d5c1c63764972936b04a23281a8f, identical in challenge/p852/asm/f5run.c) and archive/carry1/asm/c1run.c document that --batch runs each input from a fresh state while permitting --interval and --poke at L336. However: (1) the per-iteration reset (f5run.c L340-342; c1run.c L269-271) resets cycles = 0 without clearing iv_on[], so if item 0 hits iv_a at cycles = 1000 and halts before iv_b, then item 1 hits iv_b at cycles = 200, iv_step() writes unsigned 64-bit underflow cycles - iv_t[0] = 2^64 - 800 to iv_f[0]; and batch exit (L354-355; c1run.c L283-284) returns 0 without calling fclose(iv_f[k]); and (2) in f5run.c, pk_step() (L139-142) writes to mem + pk_addr[k] via memcpy without marking dpg[pg], so poked RAM persists into subsequent batch items, while pk_seen[] is never reset between iterations so NTH = 1 never fires after item 0."
targets: ["PIN-R1-rel-ff", "IMP-rel-ff"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml (emulator/benchmarking state-isolation bug with no impact on SHRINCS cryptography). Matches merged low findings on PIN-R1-rel-ff (FND-016781, FND-016856)."
assumptions:
  - "A user runs f5run or c1run in --batch N mode with --interval or (for f5run) --poke."
  - "Static read-only inspection of FF-GardenFn/shrincs-plus-research at 5d977118e6d6629b46dfd205d32a4c7fc0fc35d0 (Apache-2.0); zero upstream code executed."
evidence: "Read-only static inspection of FF-GardenFn/shrincs-plus-research (5d977118): challenge/f5/asm/f5run.c (L48-51, L110-116, L137-143, L169-171, L335-356, blob 6ac54bb2e862d5c1c63764972936b04a23281a8f), challenge/p852/asm/f5run.c (identical lines), and archive/carry1/asm/c1run.c (L91-98, L264-285)."
finder_confidence: 0.99
prior_art: "Checked all 33 merged PIN-R1-rel-ff findings, graveyard records, and 500 open PRs. Zero records mention iv_on, iv_step, iv_f, pk_seen, or pk_step."
follow_ups:
  - title: "Check whether --measure stack state in f5run.c resets cleanly on faulted batch items"
    question: "If a batch item faults while inside nested --measure intervals, does resetting msp = 0 in f5run.c leave any partial output lines in ms_f[]?"
    why: "Faulted batch items already leave iv_on[] armed across iterations."
    targets: ["PIN-R1-rel-ff"]
task: "unsolicited-finding"
lease: "LSE-025437"
---
## What the text says

The RISC-V verification emulators offer a batch mode that promises to run every input from a clean initial state by zeroing dirty memory pages, reloading program data, and resetting registers and cycle counters. Batch mode explicitly permits interval timing hooks and memory-poke hooks.

## The issue

The per-iteration reset in batch mode resets the cycle counter to zero but never clears the active-interval flags or the poke-hit counters. If an earlier batch input enters an interval start address and halts before the end address, the next input starts at cycle zero with the old start timestamp still armed; hitting the end address early subtracts a larger timestamp from a smaller cycle count in unsigned sixty-four-bit arithmetic, writing a huge underflowed number, and batch exit returns without closing interval output files. In addition, the memory-poke hook copies bytes into emulator memory without marking dirty pages, so poked bytes leak into later batch runs, while the unreset hit counter stops one-shot pokes from firing again.

## Does it matter

SHRINCS cryptography is unaffected, but batch benchmarking and fault-injection runs silently produce underflowed cycle logs and cross-contaminated memory state.

## What would fix it

Clear the interval-active array and poke-hit counters on every batch iteration, mark poked pages dirty in the page table, and close all interval file handles before returning from batch mode.

## Words I introduce

- **Dirty page**: A four-kilobyte memory page marked as modified so the emulator knows to zero it before the next batch run.
- **Unsigned underflow**: Subtracting a larger number from a smaller unsigned integer, wrapping around near two to the sixty-fourth power.

## Technical details

### Root cause (`FF-GardenFn/shrincs-plus-research` @ `5d977118`, Apache-2.0)

- `challenge/f5/asm/f5run.c` (blob `6ac54bb2e862d5c1c63764972936b04a23281a8f`, identical in `challenge/p852/asm/f5run.c`) and `archive/carry1/asm/c1run.c`:
  - L336 allows `--interval` and `--poke` in `--batch` mode, but L340–342 resets `cycles = 0` without `memset(iv_on, 0, sizeof iv_on)` or `memset(pk_seen, 0, sizeof pk_seen)`.
  - `iv_step` (L113) computes unsigned `cycles - iv_t[k]` -> wraps to `2^64 - (iv_t[k] - cycles)` if item 0 left `iv_on[k] = 1`; L354–355 closes `ms_f[k]` and returns 0 without closing `iv_f[k]`.
  - `pk_step` (L140–141) executes `memcpy(mem + pk_addr[k], pk_b[k], pk_len[k])` without marking `dpg[pg]` (contrast `st()` L170–171), leaking poked bytes into subsequent batch iterations.
