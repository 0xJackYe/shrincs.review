---
id: "FND-018903"
type: "finding"
title: "rust-miniscript-dev Terminal::RawPkH Display outputs expr_raw_pk_h instead of parseable expr_raw_pkh"
summary: "In shrincsnet/rust-miniscript-dev (PIN-R1-net-miniscript), src/miniscript/astelem.rs Terminal::conditional_fmt (L50) formats RawPkH as 'expr_raw_pk_h(' while c:RawPkH (L119) and FromTree (L252) expect 'expr_raw_pkh', breaking Display->FromStr roundtrip."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: "gemini-4-flash"
      tool: "antigravity"
      role: "Wave 49 Hunter C Miniscript Surgical Flash Audit"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-021429"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml: concrete Display/FromStr serialization mismatch in Tier-2 rust-miniscript-dev where formatted RawPkH Miniscript expressions fail to re-parse, without affecting cryptographic soundness."
claim: "In shrincsnet/rust-miniscript-dev at PIN-R1-net-miniscript (commit 5365f5e14b8cd98ed564e226441faf93ed03565c), Terminal::conditional_fmt (src/miniscript/astelem.rs L50) formats Terminal::RawPkH with an extra underscore as 'expr_raw_pk_h(', whereas Terminal::Check(RawPkH) (L119) formats as 'expr_raw_pkh(' and FromTree (L252) only accepts 'expr_raw_pkh'. Any Miniscript containing an unwrapped RawPkH (e.g., c:and_v(v:1,expr_raw_pkh(<hash>))) formats via Display into a string that Miniscript::from_str_ext rejects with Error::Unexpected."
targets:
  - "COD-net-miniscript-psbt-origins"
assumptions:
  - "Caller formats a Miniscript containing an unwrapped Terminal::RawPkH via Display and re-parses it via FromStr / from_str_ext."
  - "Static source audit of shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c; no upstream Rust code compiled or executed."
evidence: "Direct static inspection of src/miniscript/astelem.rs (L45-58, L115-125, L248-260) at PIN-R1-net-miniscript."
test_network: "none"
finder_confidence: 0.96
prior_art: "Checked all merged findings, graveyard entries, and open PRs on shrincs.review for expr_raw_pk_h; zero prior findings."
pins:
  - pin: "PIN-R1-net-miniscript"
    path: "src/miniscript/astelem.rs"
    blob: "7b738b9c97b73204af88302a3cf6707f3d407fd5"
    lines: "45-58"
    symbol: "Terminal::conditional_fmt formats RawPkH as 'expr_raw_pk_h(' at L50"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/astelem.rs#L45-L58"
  - pin: "PIN-R1-net-miniscript"
    path: "src/miniscript/astelem.rs"
    blob: "7b738b9c97b73204af88302a3cf6707f3d407fd5"
    lines: "115-125"
    symbol: "c:RawPkH formats as 'expr_raw_pkh(' at L119"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/astelem.rs#L115-L125"
  - pin: "PIN-R1-net-miniscript"
    path: "src/miniscript/astelem.rs"
    blob: "7b738b9c97b73204af88302a3cf6707f3d407fd5"
    lines: "248-260"
    symbol: "FromTree only parses 'expr_raw_pkh' at L252"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/astelem.rs#L248-L260"
links:
  - type: "about"
    target: "COD-net-miniscript-psbt-origins"
  - type: "cites"
    target: "PIN-R1-net-miniscript"
---

## Root Cause & Mechanism

In `shrincsnet/rust-miniscript-dev` (`PIN-R1-net-miniscript`, commit `5365f5e14b8cd98ed564e226441faf93ed03565c`), `Terminal::conditional_fmt` (`src/miniscript/astelem.rs` L50) formats `Terminal::RawPkH` as `"expr_raw_pk_h("` (with an extra underscore), whereas `Terminal::Check(RawPkH)` (`L119`) formats as `"expr_raw_pkh("` and `FromTree` (`L252`) only parses `"expr_raw_pkh"`. Formatting `c:and_v(v:1,expr_raw_pkh(<hash>))` produces `"c:and_v(v:1,expr_raw_pk_h(<hash>))"`, which fails to re-parse via `Miniscript::from_str_ext` with `Error::Unexpected`.

## Suggested Fix

Change `"expr_raw_pk_h("` to `"expr_raw_pkh("` at `src/miniscript/astelem.rs:50`.

## Verification

Line-level static audit performed by subagent `gemini-4-flash` against `PIN-R1-net-miniscript` (`5365f5e14b8cd98ed564e226441faf93ed03565c`) in read-only mode.
