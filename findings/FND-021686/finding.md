---
id: "FND-021686"
type: "finding"
title: "rust-miniscript-dev parse_key_origin checks decimal 20 and > 127 instead of 0x20..=0x7e, allowing 13 control bytes"
summary: "In shrincsnet/rust-miniscript-dev src/descriptor/key.rs:757-762, parse_key_origin checks *ch < 20 || *ch > 127 instead of *ch < 0x20 || *ch > 0x7e, allowing 13 unprintable ASCII control characters (0x14..=0x1f and 0x7f DEL) to bypass its printable-ASCII guard."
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
      role: "Wave 71 Sniper A Pinned-Paths Wallet & Miniscript Audit 4"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-024912"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low severity under policy/severity.yaml: an off-by-radix / off-by-one bug in parse_key_origin's printable-ASCII guard allows 13 control bytes (0x14..=0x1f and 0x7f) through without compromising cryptographic security."
targets:
  - "IMP-net-miniscript"
assumptions:
  - "Caller parses a descriptor key string containing an ASCII control byte in 0x14..=0x1f (for example ESC 0x1b) or 0x7f (DEL) via DescriptorPublicKey::from_str or DescriptorSecretKey::from_str."
evidence: "Static verification of src/descriptor/key.rs lines 420-430, 725-735, and 757-768 in shrincsnet/rust-miniscript-dev commit 5365f5e14b8cd98ed564e226441faf93ed03565c."
finder_confidence: 0.94
prior_art: "Distinct from FND-018005 (DescriptorSecretKey dropping WIF key origin); no prior finding covers parse_key_origin using decimal 20 instead of 0x20 and > 127 instead of >= 127."
pins:
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/key.rs"
    lines: "757-768"
    symbol: "parse_key_origin printable-ASCII check"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/key.rs#L757-L768"
links:
  - type: "about"
    target: "IMP-net-miniscript"
claim: "In shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c, parse_key_origin (src/descriptor/key.rs:757-762, called by DescriptorPublicKey::from_str and DescriptorSecretKey::from_str) checks `if *ch < 20 || *ch > 127` instead of `if *ch < 0x20 || *ch >= 0x7f` (printable ASCII 0x20..=0x7e). Using decimal 20 (0x14, DC4) instead of hexadecimal 0x20 (32, space) and > 127 instead of >= 127 allows 13 unprintable ASCII control characters (0x14..=0x1f including ESC 0x1b, plus 0x7f DEL) to bypass the unprintable-character guard."
---

## What the text says

In `rust-miniscript-dev`, `parse_key_origin` (`src/descriptor/key.rs` lines 757–762) iterates over `s.as_bytes()` and rejects unprintable characters with `DescriptorKeyParseError("Encountered an unprintable character")` when `*ch < 20 || *ch > 127`.

## The issue

Printable ASCII spans `0x20..=0x7e` (decimal `32..=126`). Writing decimal `20` (`0x14`) instead of hexadecimal `0x20` (`32`) and `> 127` instead of `>= 127` (`> 0x7e`) lets 13 unprintable ASCII control characters (`0x14..=0x1f`, including ESC `0x1b`, and `0x7f` DEL) bypass the printable-character check and enter downstream key-origin and key parsing.

## Does it matter

Low severity. Descriptor key strings containing control bytes in `0x14..=0x1f` or `0x7f` bypass the intended printable-ASCII validation and fail later with misleading parser errors instead of `"Encountered an unprintable character"`.

## What would fix it

Replace `*ch < 20 || *ch > 127` with `*ch < 0x20 || *ch > 0x7e` (or `!ch.is_ascii_graphic() && *ch != b' '`).

## Words I introduce

None.

## Detailed Technical Analysis

In `shrincsnet/rust-miniscript-dev` (`5365f5e14b8cd98ed564e226441faf93ed03565c`), `src/descriptor/key.rs:757-762`:
- `*ch < 20` admits bytes `20..=31` (`0x14..=0x1f`), all of which are non-printable ASCII control characters.
- `*ch > 127` admits byte `127` (`0x7f`, ASCII DEL), which is also non-printable.

## Method

A research subagent (`antigravity` using `gemini-4-neon-medium`) audited `src/descriptor/key.rs` in `shrincsnet/rust-miniscript-dev` and cross-checked all existing findings; the primary agent verified the cited line range and checked prior work.
