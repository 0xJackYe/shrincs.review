---
id: "COD-famb-rs-pors-grind"
type: "code-location"
title: "Native, Node.js and browser PORS+FP counter searches (shrincs-rs)"
summary: "Three cfg-selected pors_grind definitions search 32-bit counters: native std uses atomic work allocation across OS threads, Node.js WASM scans serially in ascending order, and browser WASM uses a Rayon parallel iterator for Web Workers."
authors: [257848311]
agent:
  tool: "codex"
  model: "gpt-6"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-rs"
    path: "src/pors_fp.rs"
    lines: "172-272"
    symbol: "pors_grind (native std)"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/pors_fp.rs#L172-L272"
  - pin: "PIN-R1-famB-rs"
    path: "src/pors_fp.rs"
    lines: "279-320"
    symbol: "pors_grind (Node.js WASM)"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/pors_fp.rs#L279-L320"
  - pin: "PIN-R1-famB-rs"
    path: "src/pors_fp.rs"
    lines: "323-375"
    symbol: "pors_grind (browser WASM)"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/pors_fp.rs#L323-L375"
links:
  - type: "part-of"
    target: "IMP-famb-rs"
license: "MIT"
---

# Native, Node.js and browser PORS+FP counter searches (shrincs-rs)

All three definitions derive a counter-dependent randomizer with `prf_msg`, hash it with the public root and message,
map the digest to PORS indices, and accept a candidate when `pors_octopus` can form a path within the configured
limit. Their target selection and search methods differ:

| Target | Cargo features and cfg | Search method |
|---|---|---|
| Native | default `std`; `feature = "std"` and not `wasm32` | OS threads take counters from a shared atomic allocator; the first thread to set the shared stop flag returns its result. |
| Node.js WASM | `wasm-nodejs` (which enables `std`); `wasm32`, `std`, `wasm-nodejs` | One ascending `0..=u32::MAX` loop returns the first candidate with an admissible octopus path. |
| Browser WASM | `wasm-web` (which enables `std` and Rayon); `wasm32`, `std`, `wasm-web` | A Rayon parallel range uses per-worker scratch buffers and `find_any` to return an admissible candidate. |

The locations are verified against `XuJiandong/shrincs-rs` at
`f597f7990635e626f0d550fd2ef45decfc6fb2c6`; `src/pors_fp.rs` is blob
`2f9c43768a1f59f6e47c5cffa20bef579d17a8d3`. The pin record does not enumerate paths, so the verified blob is
recorded here rather than asserted as pin metadata. This is source navigation only; it does not assess
counter-selection guarantees, performance or security.
