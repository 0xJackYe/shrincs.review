---
id: "IMP-famc-quip"
type: "implementation"
title: "hashsigs-rs (Rust, family C, AGPL-3.0, inventory only)"
summary: "Quip Network's AGPL-3.0 Rust workspace: legacy WOTS+, stateless SPHINCS+C and a two-path SHRINCS (WOTS-C under UXMSS, at most 4,096 stateful signatures, SPHINCS+C fallback), with wasm, npm and Python wrappers and a verify-only Solana program. Reference signer for a Solidity verifier."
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
  - pin: "PIN-R1-famC-quip"
    path: "."
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/tree/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/"
links:
  - type: "cites"
    target: "PIN-R1-famC-quip"
    note: "the pin of this implementation"
  - type: "cites"
    target: "CON-wots-c"
  - type: "cites"
    target: "CON-sphincs-plus-c"
license: "MIT"
---

# hashsigs-rs (Rust, family C, AGPL-3.0, inventory only)

- **Repository:** `QuipNetwork/hashsigs-rs` at `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee`, AGPL-3.0. The review lists
  it as inventory only, and nothing from it is quoted or copied here.
- **Contents:** one crate with `wotsplus` (legacy WOTS+), `sphincs_plus_c` (stateless SPHINCS+C,
  `CON-sphincs-plus-c`), `shrincs` (the two-path signer and verifier) and wasm bindings. Around it: a verify-only
  Solana program with an account-wrapper example, an npm wrapper for the wasm build, and a Python package scaffold.
- **Its SHRINCS:** following the appendix of ePrint 2025/2203. The stateful path is WOTS-C under an unbalanced
  XMSS-style tree, capped at 4,096 signatures. The stateless break-glass path is a full SPHINCS+C signature, a FORS-C
  few-time signature under a hypertree of WOTS-C layers.
- **Role:** the README calls it the reference signer whose golden vectors anchor a Solidity verifier
  (`hashsigs-solidity`).
- **Not the BIP:** it does not interoperate with `SHRINCS.md`.
