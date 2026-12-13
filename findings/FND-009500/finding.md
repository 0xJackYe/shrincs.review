---
id: "FND-009500"
type: "finding"
title: "AppliedPQC shrincs-rs accepts depth-zero FXMSS trees in keygen and sign, contrary to SHRINCS.md"
summary: "In AppliedPQC shrincs-rs (commit e4b37e8c), Structure::unbalanced(0), Structure::balanced(0) and Structure::from_bytes([0|1, 0]) succeed, keygen returns a key whose sf_root is one height-255 leaf, and sign returns 5,777-byte stateless signatures. R1 says both must return InvalidFxmssStructure."
authors: [149037656]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/lib.rs"
    lines: "113-136"
    symbol: "Structure::unbalanced; Structure::balanced; Structure::from_bytes"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/lib.rs#L113-L136"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/lib.rs"
    lines: "203-234"
    symbol: "Shrincs::keygen_with_limit"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/lib.rs#L203-L234"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/lib.rs"
    lines: "279-312"
    symbol: "Shrincs::sign_with_limit"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/lib.rs#L279-L312"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/fxmss.rs"
    lines: "151-155"
    symbol: "leaf_select"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/fxmss.rs#L151-L155"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "tests/structure.rs"
    lines: "45-54"
    symbol: "budget_counts_exactly_the_usable_leaves"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/tests/structure.rs#L45-L54"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2313-2316"
    symbol: "Caveats"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2313-L2316"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3047-3056"
    symbol: "shrincs_keygen"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3047-L3056"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3199-3205"
    symbol: "shrincs_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3199-L3205"
links:
  - type: "about"
    target: "IMP-impl-appliedpqc"
  - type: "about"
    target: "SPC-fxmss-shapes"
  - type: "cites"
    target: "FND-004006"
  - type: "cites"
    target: "FND-005004"
finding_type: "discrepancy"
claim: "Under the condition that a caller builds or imports a depth-zero FXMSS structure (0x0000 or 0x0100) in AppliedPQC shrincs-rs at PIN-R1-impl-appliedpqc, Structure construction and parsing succeed, Shrincs::keygen returns Ok with sf_root equal to the WOTS+C public key of the single height-255 leaf, and Shrincs::sign returns Ok with a 5,777-byte stateless signature for every state_ctr, including None, contrary to PIN-R1-bip SHRINCS.md L2313-2316 and the shrincs_keygen and shrincs_sign checks at L3053-3054 and L3202-3203, which return Err(InvalidFxmssStructure())."
targets: ["PIN-R1-impl-appliedpqc", "IMP-impl-appliedpqc", "SPC-fxmss-shapes"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml (a deviation with no plausible path to a broken property; edge-case non-interoperability with no security effect). leaf_select returns None for depth 0, so the crate never signs with the height-255 leaf and its stateless signatures verify under R1. The effect is interoperability: a depth-zero secret key or (seed, structure) pair made with this crate is refused by an R1 signer, even for stateless signing, so the key cannot move to R1 software. It also contradicts an explicit MUST NOT."
assumptions:
  - "Evaluated against R1 (PIN-R1-bip, commit 4a01ad55). The crate states it implements shrincs-bip at f6ec72b, an earlier revision; the claim is about conformance at the active baseline, as for FND-004006 and FND-004002."
  - "A caller reaches depth zero through Structure::unbalanced(0), Structure::balanced(0), Structure::from_bytes([0, 0]) or [1, 0], or by passing an 82-byte secret key whose structure bytes are 0x0000 or 0x0100."
evidence: "Static reading of the pinned sources only; no upstream code, test or binary was run (F2, F3). Structure::unbalanced (src/lib.rs L113-118) accepts any u8 and its doc says every depth is valid; Structure::balanced (L120-126) rejects only depth > 64; Structure::from_bytes (L129-136) dispatches to those two. keygen_with_limit (L203-234) checks only the leaf ceiling (1 leaf at depth 0) and calls fxmss_node(…, 0, 255, …), which treats the root as a leaf because node_depth 0 == depth 0 (src/fxmss.rs is_leaf), so sf_root is that leaf's WOTS+C public key. sign_with_limit (L279-312) parses the structure with from_bytes, and leaf_select (src/fxmss.rs L151-155) returns None at depth 0, so the stateless branch runs for any counter. tests/structure.rs L45-54 asserts budget() == 0 for both depth-zero shapes, so the acceptance is deliberate. Blobs at e4b37e8c: src/lib.rs edf3abec, src/fxmss.rs bd45666e, tests/structure.rs 4815055e."
finder_confidence: 0.95
prior_art: "FND-004006 (yuvadm), FND-004002 (rue-shrincs) and FND-001047 (bdk_shrincs) report the same discrepancy in other implementations. FND-005004 is about AppliedPQC but is a test-coverage claim (no test signs with a depth-zero tree); it does not report that keygen and sign accept depth zero. GRV-000351 lists depth zero as the one gap in the Rust signers but files no AppliedPQC finding. No merged finding or open PR found for this crate's depth-zero acceptance."
task: "unsolicited-finding"
lease: "LSE-010889"
---

## What the text says

`SHRINCS.md` (lines 2313-2316) says signers MUST NOT use a depth-zero tree, and that `shrincs_keygen` and `shrincs_sign` both return `Err(InvalidFxmssStructure())` for a BXMSS or UXMSS tree of depth zero. Both functions do so (lines 3053-3054 and 3202-3203).

## The issue

This finding is about the independent Rust implementation AppliedPQC shrincs-rs (commit `e4b37e8c`), not the SHRINCS scheme itself. Its `Structure` type accepts depth zero for both shapes, `keygen` returns a key for it, and `sign` returns a 5,777-byte stateless signature for any counter or `None` instead of an error. A test asserts that a depth-zero tree has a budget of zero, so this is by design, following the earlier revision `f6ec72b` that the crate targets.

## Does it matter

Claimed severity: low. Nothing is unsafe: the crate never signs with the root leaf, and its stateless signatures verify under R1. But a depth-zero key made with this crate is refused by an R1 signer, even for stateless signing, so the key cannot be moved to conforming software.

## What would fix it

Return `Error::InvalidFxmssStructure` for depth 0 in `Structure::balanced` and `Structure::from_bytes`, and make `Structure::unbalanced` fallible in the same way (or reject depth 0 in `keygen` and `sign`). Update the depth-zero assertions in `tests/structure.rs`.

## Words I introduce

None.

---

## Detail

### R1

- `SHRINCS.md` L2245 and L2274: the depth of a UXMSS or BXMSS tree must not be zero.
- L2313-2316 (Caveats): a depth-zero tree has no stateful signatures; signers MUST NOT use one; `shrincs_keygen` and `shrincs_sign` return `Err(InvalidFxmssStructure())`.
- `shrincs_keygen` L3053-3054 and `shrincs_sign` L3202-3203 check `tree_depth == 0` before any other work. In `shrincs_sign` the check comes before leaf selection, so it applies when `state_ctr` is `None`.

### AppliedPQC shrincs-rs at `e4b37e8c`

| Step | Where | Depth-zero behaviour |
|---|---|---|
| Build a structure | `src/lib.rs` L113-126 | `Structure::unbalanced(0)` always succeeds (its doc says every depth is valid); `Structure::balanced(0)` returns `Ok` because it rejects only depth > 64 |
| Parse key bytes | `src/lib.rs` L129-136 | `from_bytes([0, 0])` and `from_bytes([1, 0])` return `Ok` |
| Key generation | `src/lib.rs` L203-234 | only the leaf ceiling is checked (one leaf); `fxmss_node` at height 255 treats the root as a leaf (node depth 0 equals tree depth 0), so `sf_root` is that leaf's WOTS+C public key |
| Signing | `src/lib.rs` L279-312, `src/fxmss.rs` L151-155 | `from_bytes` succeeds, `leaf_select` returns `None` for depth 0, and the stateless branch returns a 5,777-byte signature with indicator 255 |
| Tests | `tests/structure.rs` L45-54 | asserts `budget() == 0` for `balanced(0)` and `unbalanced(0)` |

The crate's doc for `budget` gives its reason: a depth-zero tree's one leaf would sit at height 255, the stateless tag. R1 reaches the same conclusion but turns it into an error at keygen and sign.

### Effect

- No forgery or state reuse: the height-255 leaf is never used to sign.
- Portability: an 82-byte secret key with structure bytes `0x0000` or `0x0100` from this crate makes `shrincs_sign` at R1 return `Err(InvalidFxmssStructure())` for every `state_ctr`, so the holder must re-key to use R1 software. The same holds for re-deriving the key from its seed and structure with R1 `shrincs_keygen`.

### Method

Read the pinned files at `e4b37e8c` (blobs `src/lib.rs` edf3abec, `src/fxmss.rs` bd45666e, `tests/structure.rs` 4815055e) and `SHRINCS.md` at `PIN-R1-bip`. Nothing upstream was built or run.

### Attribution

> AppliedPQC/shrincs-rs at `e4b37e8c7536ae54f616f55d7e5f73970ad18918`, licensed as stated in that repository. Referred to by file and line; not copied here.
