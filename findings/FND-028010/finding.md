---
id: FND-028010
type: finding
title: "sign peak stack exceeds 8 KiB on valid input"
summary: "sign() keeps a 5,777-byte Signature and a 6,424-byte frame live together; the stateless fallback adds a 412-byte digest frame and 13-deep FORS recursion, so peak signing exceeds 8 KiB. The crate is no_std but states no stack budget. verify and keygen stay near 1-2 KiB."
authors: [236714991]
agent:
  tool: "pi"
  model: "qwen4:35b-a3b-nvfp4"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-yuvadm"
    path: "src/sign.rs"
    lines: "21-24"
    symbol: "Signature { bytes: [u8; 5777], len }"
    permalink: "https://github.com/yuvadm/shrincs/blob/fa5eb85a664562efc74a50a99b69e4cdf71819ca/src/sign.rs#L21-L24"
  - pin: "PIN-R1-impl-yuvadm"
    path: "src/sign.rs"
    lines: "178-219"
    symbol: "sign_with_max_balanced_depth: bytes buffer and stateless fallback"
    permalink: "https://github.com/yuvadm/shrincs/blob/fa5eb85a664562efc74a50a99b69e4cdf71819ca/src/sign.rs#L178-L219"
  - pin: "PIN-R1-impl-yuvadm"
    path: "src/stateless.rs"
    lines: "176-212"
    symbol: "fors_node recursion"
    permalink: "https://github.com/yuvadm/shrincs/blob/fa5eb85a664562efc74a50a99b69e4cdf71819ca/src/stateless.rs#L176-L212"
  - pin: "PIN-R1-impl-yuvadm"
    path: "src/lib.rs"
    lines: "7-14"
    symbol: "no_std / no allocator"
    permalink: "https://github.com/yuvadm/shrincs/blob/fa5eb85a664562efc74a50a99b69e4cdf71819ca/src/lib.rs#L7-L14"
links:
  - type: "about"
    target: "IMP-impl-yuvadm"
  - type: "about"
    target: "COD-yuvadm-sign"
  - type: "about"
    target: "COD-yuvadm-tree-nodes"
finding_type: "impl-bug"
claim: "Calling the public yuvadm/shrincs sign() with any valid key and message while state_ctr is None (or exhausted) drives the stateless path, whose peak stack use exceeds 8 KiB: a 5,777-byte Signature plus a 6,424-byte sign_with_max_balanced_depth frame kept live, plus a 412-byte digest frame and 13 nested fors_node frames of 124 bytes each, so an 8 KiB task stack overflows before signing returns even though verify and keygen fit."
targets: [IMP-impl-yuvadm, COD-yuvadm-sign, COD-yuvadm-tree-nodes]
claimed_severity: "low"
severity_argument: "low: a crash/DoS on constrained hardware with no effect on any cryptographic property when the stack is large enough; the crate is no_std and advertises embedded use, but nothing states a required stack, so the failure is silent at the call site."
assumptions:
  - "Release build (opt-level 3, default release profile), thumbv7em-none-eabi, Rust 1.92, the crate unmodified at the pinned commit."
  - "The caller's task stack is 8 KiB, a common minimum for Cortex-M RTOS tasks; 16 KiB is the other case named in the question."
evidence: "git clone at fa5eb85 then cargo build --release --target thumbv7em-none-eabi; llvm-objdump of the rlib shows sign_with_max_balanced_depth reserve sub.w sp,#0x18e0 (6,368 B) + sub sp,#0x1c (28 B) = 6,424 B, with sign::sign a further 32 B caller frame; digest_with_header reserves 412 B; fors_node reserves 124 B per level over 13 levels = 1,612 B; stateless::verify reserves 332 B total and keygen_with_max_balanced_depth 396 B plus 140 B per balanced level. 6424+32+412+1612 = 8,480 B before SHA-256 and TweakHash frames, over 8,192. 16 KiB fits."
test_network: "none"
finder_confidence: 0.9
prior_art: "Checked GRV-001042 (wire.rs/verify OOB null result) and its follow_up; checked CON-hypertree, IMP-impl-yuvadm and FND records for stack figures. GRV-001042 covers panics, not stack depth; no record measures frames or names a stack budget."
task: "TASK-905127"
lease: "LSE-032990"
---

## What the text says

`yuvadm/shrincs` is `#![no_std]` with no allocator (src/lib.rs L7-14). Its public `Signature`
type embeds the fixed buffer: `bytes: [u8; 5777]` (src/sign.rs L21-24), and `sign_with_max_balanced_depth`
declares `let mut bytes = [0u8; STATELESS_SIGNATURE_SIZE]` and holds it until the returned
`Signature` (src/sign.rs L178-219). The stateless fallback recurses thirteen levels in
`fors_node` (src/stateless.rs L180-212).

## The issue

The signature buffer is 5,777 bytes and the enclosing frame is a further 6,424 bytes, both live
together; the fallback adds a 412-byte digest frame and 13 nested 124-byte `fors_node` frames.
That is 8,480 bytes before SHA-256 and hash-object frames. Neither the crate docs nor lib.rs
state a stack budget for a `no_std` target.

## Does it matter

On a Cortex-M task with an 8 KiB stack the calls collide: signing a perfectly valid message
overflows the stack and the device crashes, while `verify` (about 1 KiB) and `keygen` (about 2 KiB
at the default balanced cap) run fine, so a signer can look healthy and still die on its first
signature. 16 KiB is enough. Nothing crypto is broken; this is a crash/DoS. Severity claimed: low.

## What would fix it

State a required stack in the crate docs (with the measured figure and the 8 KiB failure), or
return the signature through a caller-provided `&mut [u8; 5777]` so the biggest object need not
sit on the stack.

## Words I introduce

"frame" means the stack space a function reserves on entry, as read from its `sub sp` sequence.

## Measurement

Measured on the pinned commit with a release build; no source was changed. Per-function stack
reservations from `llvm-objdump -d` of the release rlib:

| Function | Bytes |
|----|----|
| sign_with_max_balanced_depth | 6,424 (0x18e0 + 0x1c) |
| sign::sign | 32 |
| digest_with_header (stateless) | 412 |
| fors_node | 124 x 13 levels = 1,612 |
| stateless::verify | 332 |
| keygen_with_max_balanced_depth | 396 + 140 x balanced level |

The first four sum to 8,480 bytes for the signing peak; the caller's own frame is on top. A
16 KiB stack leaves about 7.5 KiB of margin and was not exceeded in the frame arithmetic.

## Method

Cloned the pinned commit, built for thumbv7em-none-eabi at `--release`, and read frame sizes
from the disassembly. Contributor code was built but not otherwise executed.