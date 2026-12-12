---
id: "COD-bip-vectors-fingerprints"
type: "code-location"
title: "Vector fingerprints: SHA-256 of each generated CSV, committed as .fp files"
summary: "write_file_fingerprint stores the SHA-256 of a generated CSV as hex in a .fp file next to it, and generate_test_vectors writes both CSV sets into vectors/. Only the .fp files are committed upstream, so implementations regenerate the CSVs and compare fingerprints."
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
  - pin: "PIN-R1-bip-vectors"
    path: "tools/gen_test_vectors.py"
    blob: "2dfbbec79496aa958a73889410961f10d1c263a5"
    lines: "8-17"
    symbol: "write_file_fingerprint"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/tools/gen_test_vectors.py#L8-L17"
  - pin: "PIN-R1-bip-vectors"
    path: "tools/gen_test_vectors.py"
    blob: "2dfbbec79496aa958a73889410961f10d1c263a5"
    lines: "203-209"
    symbol: "generate_test_vectors, __main__"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/tools/gen_test_vectors.py#L203-L209"
  - pin: "PIN-R1-bip-vectors"
    path: "vectors/keygen.csv.fp"
    blob: "b60cb27aa990692acf250ded00cc9eac8ac2995c"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/vectors/keygen.csv.fp"
  - pin: "PIN-R1-bip-vectors"
    path: "vectors/signatures_valid.csv.fp"
    blob: "c1401ce51e4cd6f9beed1f08954dfecf9602a181"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/vectors/signatures_valid.csv.fp"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
license: "MIT"
---

# Vector fingerprints: SHA-256 of each generated CSV, committed as .fp files

- **Fingerprinting (L8-17).** Reads the whole CSV, hashes it with the reference SHA-256 and writes the hex digest plus
  a newline to `<file>.fp`.
- **Driver (L203-209).** Creates `vectors/` and runs both generators (`COD-bip-vectors-keygen`,
  `COD-bip-vectors-signatures`).
- **Committed fingerprints at R1:**
  - `keygen.csv`: `bb95274a…`. Unchanged at all four spec commits the review uses.
  - `signatures_valid.csv`: `d63891b6…`. Since upstream commit `d3222f3b` (2026-12-07) added the deep-leaf cases. The
    wallet crate's basis `ab78e53` predates it.
- **Consequence.** A fingerprint shows whether a CSV matches the spec commit, not which rows differ. Implementations
  that pin an older commit (`IMP-net-wallet` at `ab78e53`) carry the older signature fingerprint.
