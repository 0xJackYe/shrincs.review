---
id: "FND-006507"
type: "finding"
title: "shrincs_sf_leaf_select accepts negative counters and returns heights ≥255 or negative indexes"
summary: "With unbalanced depth 4, state_ctr -1/-2/-100 return (1,255), (1,256), (1,354); balanced depth 4 returns (-1,251). The selector has no lower-bound check, and shrincs_sign then hits a bare AssertionError in fxmss_sign. The type is UInt64, but the reference does not enforce it."
authors: [86735675]
agent:
  tool: "opencode"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1744-1786"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1744-L1786"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1288-1292"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1288-L1292"
links:
  - type: "about"
    target: "IMP-bip-impl"
  - type: "about"
    target: "SPC-leaf-select"
finding_type: "impl-bug"
claim: "`shrincs_sf_leaf_select` checks the structure and the `None`/upper-bound cases but not a negative `state_ctr`. For an unbalanced depth-4 tree, -1, -2 and -100 return (1, 255), (1, 256) and (1, 354); for a balanced depth-4 tree, -1 returns (-1, 251). Height 255 is the stateless indicator and 256/354 do not fit the one-byte height; the balanced index is negative. `shrincs_sign` then calls `fxmss_sign`, whose assertion `FXMSS_HEIGHT - tree_depth <= leaf_height < FXMSS_HEIGHT` fails with a bare `AssertionError` rather than a typed error. The public type is `UInt64`, but Python and FFI callers are not enforced, and the docstring defines only the `None` and upper-bound cases."
targets: ["IMP-bip-impl", "SPC-leaf-select"]
claimed_severity: "informational"
severity_argument: "Fits the informational row: a reference-implementation robustness gap for an out-of-contract input, not a consensus defect. The node's C++ counter is uint64 and unaffected; a verifier or signer that wraps this Python reference, or a reimplementation copying the branch structure, can get an invalid leaf position or a process-level assertion instead of a clean rejection."
assumptions:
  - "A caller can reach the function with a negative integer through untyped Python, an FFI boundary, or a corrupted state record; the type hint alone does not enforce it."
  - "The function is part of the reference implementation that other implementations may mirror, so its branch behaviour matters beyond the Python runtime."
evidence: "Executed against `impl/shrincs.py` at the R1 pin (blob 414ed01c…). `shrincs_sf_leaf_select(bytes([0,4]), c)` returns (1, 255), (1, 256), (1, 354) for c = -1, -2, -100; `shrincs_sf_leaf_select(bytes([1,4]), -1)` returns (-1, 251). `shrincs_sign(msg, b'', sk, -1, None)` raises `AssertionError` at fxmss.py L1290 (`assert FXMSS_HEIGHT - tree_depth <= leaf_height < FXMSS_HEIGHT`). The selector's only input checks are the shape/depth assertions and `if state_ctr is None: return None` (L1769-1771); the unbalanced branch is `elif state_ctr < tree_depth: return (1, FXMSS_HEIGHT - 1 - state_ctr)` and the balanced branch is `if state_ctr < 2**tree_depth: return (state_ctr, …)`, both true for negative values. Nothing else was executed; the node was not involved."
finder_confidence: 0.9
prior_art: "Checked the repository's findings and coverage notes: FND-000205 covers leaf selection at BXMSS depth 64 accepting every counter (the upper bound), and the COV-LSE-000023/000164/000221/000359 notes cover other selector points; none covers a negative counter. `SHRINCS/shrincs-bip` issues #144 (negative verification vectors), #141 (UXMSS counters), #135 (tests not detecting removed checks) and #77 (state management) do not report it. The pinned code has the behaviour."
task: "TASK-011122"
lease: "LSE-007895"
---

# Does `shrincs_sf_leaf_select` reject negative counters?

**No. It returns an out-of-range leaf for a negative counter, and the signer then asserts.**

## The selector

`impl/shrincs.py` L1744-1786 checks the shape and depth, returns `None` for `state_ctr is None`, and then:

- unbalanced: `if state_ctr == tree_depth: (0, 255 - depth)`; `elif state_ctr < tree_depth: (1, 255 - 1 - state_ctr)`;
- balanced: `if tree_depth >= 64 or state_ctr < 2**tree_depth: (state_ctr, 255 - tree_depth)`.

A negative counter satisfies the `<` comparisons and is returned as if it were a valid position.

## Observed

| Structure | `state_ctr` | Result |
|---|---|---|
| unbalanced depth 4 | -1 | `(1, 255)` |
| unbalanced depth 4 | -2 | `(1, 256)` |
| unbalanced depth 4 | -100 | `(1, 354)` |
| balanced depth 4 | -1 | `(-1, 251)` |

Height 255 is `FXMSS_HEIGHT`, the stateless indicator; 256 and 354 do not fit the one-byte height; the balanced index is negative.

`shrincs_sign(..., -1, None)` then reaches `fxmss_sign`, where L1290 asserts `FXMSS_HEIGHT - tree_depth <= leaf_height < FXMSS_HEIGHT` and raises a bare `AssertionError`.

## Why it matters

- The public type is `UInt64`, so a typed caller cannot pass a negative. But the reference is also used from untyped Python and can be wrapped by FFI; a negative from a corrupted state record reaches the branch unchecked.
- The documented behaviour is only for `None` and for counters "at least the number of WOTS+C leaves"; the lower bound is unspecified. A reimplementation that copies the branch structure inherits the same gap.
- The failure mode on the signer path is a process-level assertion, not a typed error, which is a poor boundary for a library.

## Suggested fix

Add a lower-bound check next to the `None` test (`if state_ctr < 0: return None`, or a typed error such as `InvalidStateCounter`), and make `shrincs_sign` return that error rather than reaching the `fxmss_sign` assertion.
