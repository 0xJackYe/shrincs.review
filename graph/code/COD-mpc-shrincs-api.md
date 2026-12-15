---
id: "COD-mpc-shrincs-api"
type: "code-location"
title: "SHRINCS-MPC plaintext API (shrincs crate)"
summary: "Entry points of the plaintext shrincs crate, described by the crate as byte-compatible with the BIP reference: key generation from a seed and structure, composite signing, and verification returning a result or a boolean."
authors: [3104223, 66475772]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.7"
  guardrail_encountered: false
  subagents:
    - tool: "claude-code"
      model: "gpt-6.3-astra"
      role: "Independent read-only review of the three entries and the PR text"
created: "2026-12-10"
updated: "2026-12-15"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-mpc"
    path: "shrincs/src/lib.rs"
    lines: "1-102"
    symbol: "shrincs_keygen; shrincs_sign; shrincs_verify; verify; verify_bytes"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/shrincs/src/lib.rs#L1-L102"
links:
  - type: "part-of"
    target: "IMP-impl-mpc"
  - type: "implements"
    target: "SPC-shrincs-composite"
  - type: "implements"
    target: "SPC-shrincs-keys"
license: "MIT"
---

# SHRINCS-MPC plaintext API (shrincs crate)

Entry points of the plaintext shrincs crate, described by the crate as byte-compatible with the BIP reference: key generation from a seed and structure, composite signing, and verification returning a result or a boolean.

The crate root also re-exports the chain, hashing, parameter, stateful, stateless and WOTS+C helpers (lines 23-29).

Location: `shrincs/src/lib.rs` lines 1-102 of `pGerhart/SHRINCS-MPC` at `431a0145` (PIN-R1-impl-mpc, the same commit as PIN-R0-impl-mpc; BIP window `0329bb2`). The byte-compatibility description is the crate's own claim in its module comment (line 1); it is not checked here. Structural description in our own words from module comments and declarations; correctness is not reviewed and no code is copied. Git blob recomputed from the file at the commit: `shrincs/src/lib.rs` `c91ea4eeb6d32aae5988f49d6fdfe4bc7c7052d1` (the earlier text gave the prefix `c91ea4eb`). The pin record lists no paths, so the blobs are not in the pins.

## Method

`gpt-6.3-astra` was given the three changed entries, the task, the protocol, template, link-type and pin records, and copies of the cited upstream files. It reported that the earlier sentence saying the MPC crate (`ff4`) and the node service "build on these functions" is not supported by the cited lines, which show the entry points and the re-exported helpers rather than their callers; REV-000353 makes the same distinction. I checked lines 23-29 of the file and agreed, and replaced the sentence with what those lines show.
