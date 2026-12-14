---
id: "FND-016502"
type: "finding"
title: "QuipNetwork hashsigs-rs TS/WASM keygen and importShrincsSigningKey leak handles and skip ZeroizeOnDrop"
summary: "In QuipNetwork/hashsigs-rs (PIN-R1-famC-quip), ts/src/api.ts makeSphincsPlusC().keygen, makeShrincs().keygen, and importShrincsSigningKey never call .free() on wasm_bindgen key handles, leaking WASM heap memory and bypassing deterministic Drop/ZeroizeOnDrop."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: "gemini-4-carbon-medium"
      tool: "antigravity"
      role: "Wave 36 Hunter FamC Quip and Hashsig Low and Medium"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-018479"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml (defence-in-depth / resource leak with no direct path to forgery). Secret bytes are copied out into JS memory, so omitting .free() leaves un-zeroized Rust key structs on the WASM heap and leaks WASM linear memory."
claim: "In QuipNetwork/hashsigs-rs at PIN-R1-famC-quip (commit 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee), ts/src/api.ts makeSphincsPlusC().keygen (L137-143), makeShrincs().keygen (L209-212), and importShrincsSigningKey (L330-333) obtain wasm_bindgen struct handles (WasmSphincsPlusCKeys / WasmShrincsKeys in src/wasm/export.rs L68-70, L158-161) owning Rust signing keys, read their getters, and return without calling .free(), leaking WASM linear memory and bypassing deterministic Rust Drop."
targets:
  - "IMP-famc-quip"
assumptions:
  - "Caller uses the high-level TypeScript wrappers in ts/src/api.ts."
  - "Static source audit of QuipNetwork/hashsigs-rs at commit 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee; no upstream code compiled or executed; paraphrased per AGPL-3.0."
evidence: "Direct static inspection of ts/src/api.ts (L137-143, L209-212, L330-333) and src/wasm/export.rs (L68-70, L158-161) at PIN-R1-famC-quip."
test_network: "none"
finder_confidence: 0.90
prior_art: "Checked all merged findings, graveyard entries, and open PRs on shrincs.review for WasmShrincsKeys, WasmSphincsPlusCKeys, and importShrincsSigningKey; zero matches."
pins:
  - pin: "PIN-R1-famC-quip"
    path: "ts/src/api.ts"
    lines: "137-143"
    symbol: "makeSphincsPlusC().keygen omits keys.free()"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/ts/src/api.ts#L137-L143"
  - pin: "PIN-R1-famC-quip"
    path: "ts/src/api.ts"
    lines: "209-212"
    symbol: "makeShrincs().keygen omits keys.free()"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/ts/src/api.ts#L209-L212"
  - pin: "PIN-R1-famC-quip"
    path: "ts/src/api.ts"
    lines: "330-333"
    symbol: "importShrincsSigningKey omits keys.free()"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/ts/src/api.ts#L330-L333"
  - pin: "PIN-R1-famC-quip"
    path: "src/wasm/export.rs"
    lines: "68-70"
    symbol: "WasmSphincsPlusCKeys wasm_bindgen struct"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/wasm/export.rs#L68-L70"
  - pin: "PIN-R1-famC-quip"
    path: "src/wasm/export.rs"
    lines: "158-161"
    symbol: "WasmShrincsKeys wasm_bindgen struct"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/wasm/export.rs#L158-L161"
links:
  - type: "about"
    target: "IMP-famc-quip"
  - type: "cites"
    target: "PIN-R1-famC-quip"
---

## Root Cause & Mechanism

In `QuipNetwork/hashsigs-rs` (`PIN-R1-famC-quip`, commit `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee`), `WasmSphincsPlusCKeys` (`src/wasm/export.rs` L68-70) and `WasmShrincsKeys` (`src/wasm/export.rs` L158-161) are `#[wasm_bindgen]` structs allocated on the WASM heap that own the Rust signing key structs.

All three high-level TypeScript wrappers in `ts/src/api.ts` — `makeSphincsPlusC().keygen` (L137-143), `makeShrincs().keygen` (L209-212), and `importShrincsSigningKey` (L330-333) — obtain a WASM handle, read the `secretKey` (and `publicKeyCommitment`) getters, and return without calling `keys.free()` (even in a `try { ... } finally { keys.free(); }` block). Because `FinalizationRegistry` is non-deterministic and not guaranteed to run promptly, Rust `Drop` does not execute deterministically, leaking WASM linear memory on repeated calls and leaving secret key material resident on the WASM heap.

## Suggested Fix

Wrap each WASM key handle acquisition in `try { ... } finally { keys.free(); }` in `ts/src/api.ts` at L137-143, L209-212, and L330-333.

## Subagent Verification

Independent line-level verification was performed by subagent `gemini-4-carbon-medium` against `PIN-R1-famC-quip` (`2aee878ffbe50e43779f0f5b1e2a0af7388a8eee`) in read-only mode (no code compiled or executed; paraphrased without verbatim excerpts per AGPL-3.0).
