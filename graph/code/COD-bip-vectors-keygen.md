---
id: "COD-bip-vectors-keygen"
type: "code-location"
title: "Official keygen vectors: six structures from fixed seeds"
summary: "The generator derives a 48-byte seed from a label (SHA-256 of label+'1' then label+'2', truncated), runs shrincs_keygen for six structures (BXMSS 5 and 8, UXMSS 5, 6, 8 and 255) and writes seed, structure, secret key and public key to vectors/keygen.csv."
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
    lines: "19-53"
    symbol: "KeygenVectorInput, KEYGEN_TEST_VEC_INPUTS, generate_keygen_vectors"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/tools/gen_test_vectors.py#L19-L53"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-shrincs-keys"
  - type: "depends-on"
    target: "COD-bip-vectors-fingerprints"
license: "MIT"
---

# Official keygen vectors: six structures from fixed seeds

- **Inputs (L26-33).** Six labelled cases: `bxmss-5`, `bxmss-8`, `uxmss-5`, `uxmss-6`, `uxmss-8`, `uxmss-255`. Each
  gives a shape and a depth.
- **Seed (L39-40).** The SHA-256 of the label followed by `1`, then of the label followed by `2`, concatenated and
  cut to 48 bytes. The vectors are reproducible from the labels alone.
- **Generation (L41-45).** `shrincs_keygen` from the reference implementation, with an error if the structure is
  rejected.
- **Output (L48-53).** `vectors/keygen.csv` with columns `seed`, `structure`, `seckey`, `pubkey`, in hex, then a
  fingerprint file (`COD-bip-vectors-fingerprints`).

**Coverage.** Depths 5, 6, 8 and 255 only. No case covers depth 1, an invalid shape or the BXMSS cap of 64; the
generator raises instead of recording rejections.
