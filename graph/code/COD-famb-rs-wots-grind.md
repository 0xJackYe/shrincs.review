---
id: "COD-famb-rs-wots-grind"
type: "code-location"
title: "Native, Node.js and browser WOTS+C counter searches (shrincs-rs)"
summary: "Three cfg-selected wots_grind definitions search 32-bit counters: native std uses atomic work allocation across OS threads, Node.js WASM scans serially in ascending order, and browser WASM uses a Rayon parallel iterator for Web Workers."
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
    path: "src/wots_c.rs"
    lines: "125-198"
    symbol: "wots_grind (native std)"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/wots_c.rs#L125-L198"
  - pin: "PIN-R1-famB-rs"
    path: "src/wots_c.rs"
    lines: "205-230"
    symbol: "wots_grind (Node.js WASM)"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/wots_c.rs#L205-L230"
  - pin: "PIN-R1-famB-rs"
    path: "src/wots_c.rs"
    lines: "233-264"
    symbol: "wots_grind (browser WASM)"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/wots_c.rs#L233-L264"
links:
  - type: "part-of"
    target: "IMP-famb-rs"
license: "MIT"
---

# Native, Node.js and browser WOTS+C counter searches (shrincs-rs)

All three definitions append a big-endian `u32` counter to the same address-and-message hash context, convert the
digest to base-w digits, and accept a candidate whose digit sum is `SWN`. Their target selection and search methods
differ:

| Target | Cargo features and cfg | Search method |
|---|---|---|
| Native | default `std`; `feature = "std"` and not `wasm32` | OS threads take counters from a shared atomic allocator and stop after one thread records a match. |
| Node.js WASM | `wasm-nodejs` (which enables `std`); `wasm32`, `std`, `wasm-nodejs` | One ascending `0..=u32::MAX` loop returns the first valid counter. |
| Browser WASM | `wasm-web` (which enables `std` and Rayon); `wasm32`, `std`, `wasm-web` | A Rayon parallel range uses per-worker digest storage and `find_any` to return a valid counter. |

The locations are verified against `XuJiandong/shrincs-rs` at
`f597f7990635e626f0d550fd2ef45decfc6fb2c6`; `src/wots_c.rs` is blob
`e2b1ef29a6ce38093069afb0205d00ed59ba0406`. The pin record does not enumerate paths, so the verified blob is
recorded here rather than asserted as pin metadata. This is source navigation only; it does not assess
counter-selection guarantees, performance or security.
