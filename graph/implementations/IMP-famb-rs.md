---
id: "IMP-famb-rs"
type: "implementation"
title: "shrincs-rs (Rust, family B)"
summary: "A Rust port of shrincs-cpp supporting B, L and B32: no_std verification; native threaded grinding; serial Node.js WASM and Rayon/Web Worker browser grinding; a fast stateless prepare step, vectors and CKB benchmark. Used by shrincs-lock."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: true
  protocol_version: "0.3.2"
  guardrail_encountered: false
created: "2026-12-12"
updated: "2026-12-15"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-rs"
    path: "."
    permalink: "https://github.com/XuJiandong/shrincs-rs/tree/f597f7990635e626f0d550fd2ef45decfc6fb2c6/"
links:
  - type: "cites"
    target: "PIN-R1-famB-rs"
    note: "the pin of this implementation"
  - type: "implements"
    target: "SPC-famb-spec-overview"
  - type: "implements"
    target: "SPC-famb-spec-params"
license: "MIT"
---

# shrincs-rs (Rust, family B)

- **Repository:** `XuJiandong/shrincs-rs` at `f597f7990635e626f0d550fd2ef45decfc6fb2c6` (CC0-1.0). It is ported from
  `IMP-famb-cpp`, which it carries as the submodule `deps/shrincs-cpp`.
- **Parameter sets:** SHRINCS-B (the recommended default, smallest signatures), SHRINCS-L and SHRINCS-B32, as
  distinct `Params` types.
- **Build split:** verification (`verify`, `verify_stateful`, `verify_stateless`) runs under `no_std` with `alloc`.
  Key generation, signing and `restore` from a 48-byte seed need `std`. The native `std` definitions split counter
  candidates across OS threads; `wasm-nodejs` selects serial ascending loops; `wasm-web` selects Rayon parallel
  iterators intended for Web Workers. `COD-famb-rs-wots-grind` and `COD-famb-rs-pors-grind` map the three definitions.
- **Extras:** wasm bindings for Node and browsers, pass/fail `.rsp` vectors, and a CKB-VM contract benchmark.
- **Downstream:** the CKB lock script `IMP-famb-lock` depends on it (`shrincs-rs` 1.1.0, without default features).
