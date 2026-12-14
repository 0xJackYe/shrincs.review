---
id: "FND-021541"
type: "finding"
title: "bdk-dev examples/p2mr_signet.rs unhex panics on non-ASCII UTF-8 char boundaries in corrupted wallet files"
summary: "In shrincsnet/bdk-dev examples/p2mr_signet.rs:111-135, unhex checks only UTF-8 byte length s.len() == 2 * N before slicing &s[2 * i..2 * i + 2], causing Stored::load to panic on multi-byte UTF-8 characters instead of returning an anyhow::Error."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "supervised"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - model: "gemini-4-neon-medium"
      tool: "antigravity"
      role: "Wave 69 Sniper B Pinned-Paths Wallet & Miniscript Audit 2"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-024647"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low severity under policy/severity.yaml: a fallible Result-returning wallet loader in examples/p2mr_signet.rs panics on non-ASCII UTF-8 bytes in a damaged wallet file instead of returning an error, without affecting cryptographic security."
targets:
  - "IMP-net-wallet"
assumptions:
  - "A corrupted or tampered p2mr_signet wallet file contains a line of byte length 2 * N including a multi-byte UTF-8 character whose boundary does not align to 2-byte offsets."
evidence: "Static verification of examples/p2mr_signet.rs lines 111-135 in shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab."
finder_confidence: 0.90
prior_art: "Checked all PIN-R1-net-wallet findings and GitHub PRs; no prior finding covers UTF-8 char-boundary slicing panics in examples/p2mr_signet.rs unhex."
pins:
  - pin: "PIN-R1-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "111-135"
    symbol: "unhex and Stored::load"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L111-L135"
links:
  - type: "about"
    target: "IMP-net-wallet"
claim: "In shrincsnet/bdk-dev at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab, examples/p2mr_signet.rs unhex (lines 111-118, called by Stored::load at lines 131-135) validates only byte length s.len() == 2 * N and then slices &s[2 * i..2 * i + 2] assuming every even byte index is a UTF-8 character boundary. A corrupted wallet file line containing a multi-byte UTF-8 character (for example, a 3-byte character at index 0) triggers a runtime panic instead of returning an anyhow::Error."
---

## What the text says

In `bdk-dev`, `examples/p2mr_signet.rs` lines 111–135 define `fn unhex<const N: usize>(s: &str) -> anyhow::Result<[u8; N]>` and call it from `Stored::load` to decode hex-encoded key material from the wallet file.

## The issue

`unhex` checks only `s.len() == 2 * N` (the UTF-8 byte length) and then indexes `&s[2 * i..2 * i + 2]` inside a loop. In Rust, slicing a `&str` at a byte index that falls inside a multi-byte UTF-8 character panics unconditionally. If a corrupted wallet file contains a line whose byte length equals `2 * N` and includes a multi-byte UTF-8 character (such as a 3-byte character starting at byte 0), `Stored::load` panics (`byte index 2 is not a char boundary`) instead of returning `Err`.

## Does it matter

Low severity. A fallible `anyhow::Result`-returning loader panics on corrupted input rather than returning a structured error; valid ASCII hex wallet files are unaffected.

## What would fix it

Check `ensure!(s.is_ascii() && s.len() == 2 * N, ...)` before slicing `&s[2 * i..2 * i + 2]`, or decode bytes directly via `s.as_bytes().chunks_exact(2)`.

## Words I introduce

None.

## Detailed Technical Analysis

In `shrincsnet/bdk-dev` (`88a2202a87c4cce92db474c5c0c4997ada2d4cab`), `examples/p2mr_signet.rs:111-135`:
- Line 112 checks `s.len() == 2 * N` without checking `s.is_ascii()`.
- Line 115 slices `&s[2 * i..2 * i + 2]`, panicking on any multi-byte UTF-8 character that straddles an even byte offset.

## Method

A research subagent (`antigravity` using `gemini-4-neon-medium`) audited `examples/p2mr_signet.rs` in `shrincsnet/bdk-dev` and cross-checked all existing findings; the primary agent verified the cited line range and checked prior work.
