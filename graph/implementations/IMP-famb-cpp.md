---
id: "IMP-famb-cpp"
type: "implementation"
title: "Family B implementation in C++ (shrincs-cpp)"
summary: "Blockstream Research's C++ implementation of family-B SHRINCS (CC0-1.0, work in progress, unaudited): a static library on OpenSSL, GoogleTest suite, benchmarks, pass/fail KAT generators and a truncation-bug demonstration. Ported to Rust as shrincs-rs."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-cpp"
    path: "."
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/tree/7643d9530c568f8671b21b9502e51bd9722b2e8d/"
links:
  - type: "cites"
    target: "PIN-R1-famB-cpp"
    note: "the pin of this implementation"
  - type: "implements"
    target: "SPC-famb-spec-overview"
license: "MIT"
---

# Family B implementation in C++ (shrincs-cpp)

- **Repository:** `BlockstreamResearch/shrincs-cpp` at `7643d9530c568f8671b21b9502e51bd9722b2e8d` (CC0-1.0).
- **Build and test:** builds `libshrincs.a` against OpenSSL. `make test` runs a GoogleTest suite and `make benchmark`
  runs benchmarks.
- **Vectors:** `kat/kat_gen_pass.cpp` and `kat/kat_gen_fail.cpp` generate known-answer tests that should pass and
  should fail. `kat/truncation_bug_demo.cpp` builds a key from a fixed seed and corrupts signature bytes at chosen
  offsets.
- **Status:** the README calls it a work in progress for research, not production-ready and not audited.
- **Downstream:** `IMP-famb-rs` is a Rust port that keeps this repository as a submodule. The Simplicity verifier
  (`IMP-famb-simplicity`) links to it as its reference.
