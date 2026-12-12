---
id: "IMP-famb-ledger"
type: "implementation"
title: "ledger_shrincs (Ledger app, family B, inventory only)"
summary: "A prototype Ledger hardware-wallet app that runs family-B SHRINCS-B on the secure element: C code driven from Rust over FFI, with key generation and chunked signing over APDU. The key is hardcoded, review screens are bypassed and the state counter is not persisted. Not for funds."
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
  - pin: "PIN-R1-famB-ledger"
    path: "."
    permalink: "https://github.com/DmitriiKJ/ledger_shrincs/tree/197c36ef63aa069c190b3345f74308d382dd31cd/"
links:
  - type: "cites"
    target: "PIN-R1-famB-ledger"
    note: "the pin of this implementation"
  - type: "implements"
    target: "SPC-famb-spec-overview"
license: "MIT"
---

# ledger_shrincs (Ledger app, family B, inventory only)

- **Repository:** `DmitriiKJ/ledger_shrincs` at `197c36ef63aa069c190b3345f74308d382dd31cd`. No license recorded.
  The review lists it as inventory only.
- **Design:** built on LedgerHQ's Rust app boilerplate. A C SHRINCS implementation in `shrincs/` is cross-compiled for
  the secure element and called over FFI.
- **Commands:** `GEN_KEY` hashes a 32-byte input with SHA-512 and seeds `shrincs_restore` with 48 bytes, returning a
  96-byte secret key. `SIGN` takes a BIP32 path and a chunked message of at most 510 bytes, and returns a signature of
  324 bytes at q = 1.
- **Status, as its README says:** the signing key is hardcoded, the confirmation screen is bypassed for benchmarking,
  and the state counter is not persisted between calls. A stateful scheme without persisted state reuses one-time keys,
  so this is a performance prototype, not a wallet.
