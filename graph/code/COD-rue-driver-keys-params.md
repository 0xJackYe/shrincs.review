---
id: "COD-rue-driver-keys-params"
type: "code-location"
title: "Keys, tree configuration and parameters (rue-shrincs)"
summary: "Key types and the tree configuration (balanced or unbalanced shape, depth, capacity, leaf for a counter), and the parameters and derived sizes of the pinned revision; 21 of its 30 named constants share a name with a constant in the bundled reference/shrincs.py."
authors: [3104223, 66475772]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.7"
  guardrail_encountered: false
created: "2026-12-10"
updated: "2026-12-15"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/keys.rs"
    lines: "1-256"
    symbol: "TreeShape; TreeConfig; capacity; leaf_for_counter; PublicKey; SecretKey"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/keys.rs#L1-L256"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/params.rs"
    lines: "1-87"
    symbol: "parameters"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/params.rs#L1-L87"
  - pin: "PIN-R1-impl-rue"
    path: "reference/shrincs.py"
    lines: "65-96"
    symbol: "Parameters; Derived constants"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/reference/shrincs.py#L65-L96"
links:
  - type: "part-of"
    target: "IMP-impl-rue"
  - type: "implements"
    target: "SPC-shrincs-keys"
  - type: "implements"
    target: "SPC-leaf-select"
  - type: "implements"
    target: "SPC-stateless-parameters"
license: "MIT"
---

# Keys, tree configuration and parameters (rue-shrincs)

Key types and the tree configuration (balanced or unbalanced shape, depth, capacity, leaf for a counter), and the parameters and derived sizes of the pinned revision; 21 of its 30 named constants share a name with a constant in the bundled reference/shrincs.py.

Location: `driver/src/keys.rs` lines 1-256; `driver/src/params.rs` lines 1-87 of `Rigidity/rue-shrincs` at `fd732341` (PIN-R1-impl-rue, the same commit as PIN-R0-impl-rue; BIP window `a5891ec5`; upstream Apache-2.0). Structural description in our own words from module comments and declarations; correctness is not reviewed and no code is copied.

The reference meant here is the Python file bundled in the same repository, `reference/shrincs.py` (parameters and derived constants at lines 65-96). The module comment of `params.rs` says every value matches the constant of the same name there. Compared by name only: 21 of the 30 named Rust constants (compile-time assertions excluded) have a constant of the same name at lines 66-93. Three sizes appear under other names: `STATELESS_SIGNATURE_SIZE` (Rust line 47) beside `SHRINCS_SL_SIGNATURE_SIZE` (Python line 93), and `STATEFUL_SIGNATURE_SIZE_MIN` and `_MAX` (lines 49 and 51) beside `SHRINCS_SF_SIGNATURE_SIZE_MIN` and `_MAX` (lines 87-88). `CHAIN_MAX`, `SECRET_KEY_SIZE`, `PUBLIC_KEY_SIZE`, `SEED_SIZE`, `MAX_CONTEXT_LEN` and `MAX_BALANCED_DEPTH` have no constant of that name in the file. A difference in names says nothing about whether the values are equal; values are not compared here.

Git blobs recomputed from the files at the commit: `driver/src/keys.rs` `53a5c86572de194c7cfbab49a488714ec11373d0`, `driver/src/params.rs` `66151fc5d58fe307f43e66feee1180f73dd4fd3f`, `reference/shrincs.py` `a4ae67fdd3044b33cb8662f5fcb0030482e152cd`. The pin record lists no paths, so the blobs are not in the pins.
