---
id: "FND-006247"
type: "finding"
title: "chialisp-shrincs generate_vectors.py rejects current shrincs.py and encodes illegal balanced depths"
summary: "In bramcohen/chialisp-shrincs, generate_vectors.py rejects current impl/shrincs.py on its SHA-256 check, passes True as tree_shape to synthesize illegal balanced depths 65 and 255 in WotsCPrf, lacks Err result handling, and regenerates 15 stateful vectors rejected by verify.clsp."
authors: [131133531]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-chialisp"
    path: "generate_vectors.py"
    lines: "12-70"
    symbol: "REFERENCE_SHA256, load_reference, make_vector, generate_vectors"
    permalink: "https://github.com/bramcohen/chialisp-shrincs/blob/285fd6f38ae30e5a55eb55da69b470e6db193ba8/generate_vectors.py#L12-L70"
  - pin: "PIN-R1-impl-chialisp"
    path: "verify.clsp"
    lines: "67-68"
    symbol: "stateful H_grind counter padding"
    permalink: "https://github.com/bramcohen/chialisp-shrincs/blob/285fd6f38ae30e5a55eb55da69b470e6db193ba8/verify.clsp#L67-L68"
  - pin: "PIN-R1-impl-chialisp"
    path: "test_shrincs.py"
    lines: "79-135"
    symbol: "test_vectors"
    permalink: "https://github.com/bramcohen/chialisp-shrincs/blob/285fd6f38ae30e5a55eb55da69b470e6db193ba8/test_shrincs.py#L79-L135"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "342-352"
    symbol: "WotsCPrf.serialize"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L342-L352"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1713-1720"
    symbol: "shrincs_keygen"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1713-L1720"
links:
  - type: "about"
    target: "PIN-R1-impl-chialisp"
  - type: "about"
    target: "PIN-R1-bip-impl"
  - type: "about"
    target: "COD-chialisp-vector-gen"
  - type: "about"
    target: "COD-chialisp-stateful"
  - type: "about"
    target: "COD-chialisp-tests"
  - type: "about"
    target: "IMP-impl-chialisp"
  - type: "cites"
    target: "FND-000252"
finding_type: "impl-bug"
claim: "In bramcohen/chialisp-shrincs at commit 285fd6f38ae30e5a55eb55da69b470e6db193ba8, running `generate_vectors.py` against R1 `SHRINCS/shrincs-bip` `impl/shrincs.py` (commit 4a01ad55578d83931ffa4b29f6a8931691725a12, blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b) fails immediately and contains four vector-generation defects: (1) `generate_vectors.py` L12-20 hardcodes pre-R1 `REFERENCE_SHA256 = '16510baf94a06c678c3eea242115ae2278151d5af41669c35a08b3150e2acff5'` (from commit a5891ec5) and aborts with `ValueError` on current R1 `impl/shrincs.py`; (2) in the sparse-tree loop `for depth in (8, 9, 63, 64, 65, 255)` (L51-69), L57 and L65 pass Python boolean `True` (legacy `tree_balanced`) into R1 `wots_c_pubkey_gen` and `wots_c_sign` as `tree_shape`, where `True << 24 == 0x01000000` (`FXMSS_SHAPE_BALANCED = 1`) silently encodes specification-illegal balanced `BXMSS-65` and `BXMSS-255` `WotsCPrf` addresses (`word1 = 0x01410000` and `0x01ff0000`, above `BXMSS_MAX_DEPTH = 64`) at `index = 2**64 - 1` (which is also illegal for unbalanced `UXMSS` where `index in {0, 1}`); (3) L31-32 and L39 unpack `shrincs_keygen` directly and check `assert signature is not None` without handling R1 `Err(...)` results, raising `TypeError` instead of checking error variants; and (4) updating `REFERENCE_SHA256` to R1 `impl/shrincs.py` produces 15/17 positive vectors (all 15 stateful vectors) that fail `verify.clsp` L67-68 (`4`-zero-byte vs R1 `8`-zero-byte `H_grind` padding)."
targets: ["PIN-R1-impl-chialisp", "PIN-R1-bip-impl", "COD-chialisp-vector-gen", "COD-chialisp-stateful", "COD-chialisp-tests", "IMP-impl-chialisp"]
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml ('a deviation with no plausible path to a broken property; defence-in-depth suggestions'): `verify.clsp`'s stateful `H_grind` incompatibility with R1 is already tracked by FND-000252, while `generate_vectors.py` is the repository's vector generator and reference oracle harness, which fails outright against R1 `impl/shrincs.py` and silently synthesizes specification-impossible `BXMSS-65` and `BXMSS-255` `WotsCPrf` keys when pointed at R1."
assumptions:
  - "generate_vectors.py is invoked with `--reference` pointing to R1 SHRINCS/shrincs-bip impl/shrincs.py (commit 4a01ad55578d83931ffa4b29f6a8931691725a12)."
  - "Static source audit of bramcohen/chialisp-shrincs at 285fd6f38ae30e5a55eb55da69b470e6db193ba8 and SHRINCS/shrincs-bip at 4a01ad55578d83931ffa4b29f6a8931691725a12 plus clean-room Python 3 reproduction in findings/FND-006247/evidence/verify_chialisp_generate_vectors.py; no upstream scripts were executed (protocol F2)."
evidence: "Verified in bramcohen/chialisp-shrincs@285fd6f38ae30e5a55eb55da69b470e6db193ba8 generate_vectors.py (blob 2ea665808664bbc0d3d08592398c00c60c0ba1d7, L12-70), verify.clsp (blob 64b6a5222cca0ae41dc6f76895712986c0419a10, L67-68), test_shrincs.py (blob 6e263d4f0e2a97a19e36a9f7f903d42d3edb7633, L79-135), vectors.json (blob ed0fa64d75150f0d154487e83f60f2bb66d1f3e1), and SHRINCS/shrincs-bip@4a01ad55578d83931ffa4b29f6a8931691725a12 impl/shrincs.py (blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b, L342-352, L1713-1720, L1844-1870); reproduced in findings/FND-006247/evidence/verify_chialisp_generate_vectors.py."
finder_confidence: 0.99
prior_art: "Checked all merged findings, graveyard records, and open pull requests touching bramcohen/chialisp-shrincs (including FND-000252 on verify.clsp 4-byte H_grind padding, FND-000399 on context-byte length check, FND-000797 on extra trailing arguments, and FND-005995 on test_shrincs.py truncation/non-canonical context assertions). None audits generate_vectors.py (`COD-chialisp-vector-gen`) or reports its pre-R1 SHA-256 lock, `True` -> `FXMSS_SHAPE_BALANCED` synthesis of illegal `BXMSS-65`/`BXMSS-255` `WotsCPrf` keys, or missing `Err` handling."
task: "unsolicited-finding"
lease: "LSE-007635"
---

# `chialisp-shrincs` `generate_vectors.py` rejects current `shrincs.py` and encodes illegal balanced depths

## What the text says

In `bramcohen/chialisp-shrincs`, `generate_vectors.py` lines 12–70 load `impl/shrincs.py` via `--reference`, verify its SHA-256 digest, and generate 17 positive stateful and stateless test vectors in `vectors.json` covering unbalanced depth 255, balanced depth 3, and sparse depths 8, 9, 63, 64, 65, and 255 at maximum leaf index.

## The issue

This finding is about the `bramcohen/chialisp-shrincs` vector generator, not the SHRINCS specification itself. First, `generate_vectors.py` lines 12–20 hardcode an older `REFERENCE_SHA256` from before the current `SHRINCS/shrincs-bip` specification and immediately abort with `ValueError` on current `impl/shrincs.py`. Second, even after updating that digest, lines 57 and 65 pass Python `True` as the third argument (`tree_shape`) of `wots_c_pubkey_gen` and `wots_c_sign` for depths 65 and 255 at `index = 2^64 - 1`. Because `True` equals integer `1` (`FXMSS_SHAPE_BALANCED`), `WotsCPrf` silently encodes balanced depths 65 and 255, which exceed `BXMSS_MAX_DEPTH` (64) and cannot be produced by `shrincs_keygen` or `shrincs_sign` (while unbalanced trees only use leaf indices 0 and 1). Third, lines 31–32 and 39 lack `Err` handling for `Result` returns, and regenerating `vectors.json` produces 15 stateful vectors rejected by `verify.clsp`.

## Does it matter

No valid signature forgery is introduced; `verify.clsp`'s 4-byte `H_grind` padding mismatch is already known. Claimed severity is low because `generate_vectors.py` cannot run against current `impl/shrincs.py` and silently generates specification-illegal balanced `WotsCPrf` keys at depths 65 and 255.

## What would fix it

Update `generate_vectors.py` and `verify.clsp` to the current 8-zero-byte `H_grind` format, check `isinstance(..., Err)` on `shrincs_keygen` and `shrincs_sign`, and use explicit `tree_shape` constants (`FXMSS_SHAPE_BALANCED` only up to depth 64; custom verifier-only shape IDs or valid `UXMSS` indices `{0, 1}` for depths 65 and 255).

## Words I introduce

None.

---

## Detailed Technical Analysis

**Attribution (Template D & Template A):**
- `bramcohen/chialisp-shrincs` at `285fd6f38ae30e5a55eb55da69b470e6db193ba8`, https://github.com/bramcohen/chialisp-shrincs/tree/285fd6f38ae30e5a55eb55da69b470e6db193ba8, Apache License 2.0. NOTICE: see the repository's NOTICE file (if any) at https://github.com/bramcohen/chialisp-shrincs/tree/285fd6f38ae30e5a55eb55da69b470e6db193ba8. No files from it are included in this repository.
- `SHRINCS/shrincs-bip` at `4a01ad55578d83931ffa4b29f6a8931691725a12`, `impl/shrincs.py` lines 342–352, 1713–1720, 1844–1870, https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py. Licensed as stated in that document: no license stated. Summarized in our own words and not copied into this repository.

### 1. Pinned File Inventory

| Repository (`commit`) | Path | Git blob SHA-1 | Lines |
|---|---|---|---|
| `bramcohen/chialisp-shrincs` (`285fd6f38a`) | `generate_vectors.py` | `2ea665808664bbc0d3d08592398c00c60c0ba1d7` | `12-70` |
| `bramcohen/chialisp-shrincs` (`285fd6f38a`) | `verify.clsp` | `64b6a5222cca0ae41dc6f76895712986c0419a10` | `67-68` |
| `bramcohen/chialisp-shrincs` (`285fd6f38a`) | `test_shrincs.py` | `6e263d4f0e2a97a19e36a9f7f903d42d3edb7633` | `79-135` |
| `bramcohen/chialisp-shrincs` (`285fd6f38a`) | `vectors.json` | `ed0fa64d75150f0d154487e83f60f2bb66d1f3e1` | `1-225` |
| `SHRINCS/shrincs-bip` (`4a01ad5557`) | `impl/shrincs.py` | `414ed01cf03ab909cc4c3e1e248b890a33d9b04b` | `342-352, 1713-1720, 1844-1870` |

### 2. Four Concrete Vector-Generator Defects

1. **Hardcoded pre-R1 `REFERENCE_SHA256` aborts on R1 `impl/shrincs.py` (`generate_vectors.py` `L12–20`)**:
   - `generate_vectors.py` sets `REFERENCE_SHA256 = "16510baf94a06c678c3eea242115ae2278151d5af41669c35a08b3150e2acff5"` (matching pre-R1 `SHRINCS/shrincs-bip` commit `a5891ec5`, `L4`), and `load_reference` (`L16–20`) raises `ValueError("reference does not match the pinned upstream revision")` whenever `hashlib.sha256(path.read_bytes()).hexdigest() != REFERENCE_SHA256`. Running `generate_vectors.py --reference /path/to/shrincs-bip/impl/shrincs.py` against R1 (`4a01ad5557`, blob `414ed01c`) fails immediately before generating a single vector.

2. **Boolean `True` (`tree_balanced`) silently encodes specification-illegal `BXMSS-65` and `BXMSS-255` `WotsCPrf` keys in R1 (`generate_vectors.py` `L51–69` vs `impl/shrincs.py` `L342–352, L1713–1720`)**:
   - To exercise 64-bit `leaf_index` shifting without constructing a `2^64`-leaf tree, `sparse_tree_vector` (`L51–69`) iterates `for depth in (8, 9, 63, 64, 65, 255)` with `height = 255 - depth` and `index = (1 << min(depth, 64)) - 1`, calling `ref.wots_c_pubkey_gen(sk_seed, pk_seed, height, index, True, depth)` (`L57`) and `ref.wots_c_sign(message_digest, sk_seed, pk_seed, height, index, True, depth)` (`L65`).
   - In pre-R1 `a5891ec5`, that parameter was `tree_balanced: bool`. In R1 `impl/shrincs.py`, it became `tree_shape: int` (`0` = `FXMSS_SHAPE_UNBALANCED`, `1` = `FXMSS_SHAPE_BALANCED`), and `BXMSS_MAX_DEPTH = 64` forbids balanced trees with `tree_depth > 64` in `shrincs_keygen` (`L1716–1718`) and `shrincs_sign` (`L1847–1849`).
   - Because Python `bool` subclasses `int` (`int(True) == 1`, `True << 24 == 0x01000000`) and R1 `WotsCPrf.serialize` (`L342–352`) packs `(tree_shape << 24) + (tree_depth << 16)` without validating `(tree_shape, tree_depth)`, `sparse-65-max-index` and `sparse-255-max-index` silently synthesize `WotsCPrf` domain-separation words `0x01410000` (`BXMSS-65`) and `0x01ff0000` (`BXMSS-255`) at `index = 2^64 - 1` (an index that is also unreachable under `UXMSS`, where valid leaf indices are only `0` and `1`, unless a future custom `tree_shape >= 2` were defined).

3. **Missing R1 `Result` (`Err`) handling in `make_vector` and `generate_vectors` (`generate_vectors.py` `L30–48`)**:
   - `L39` writes `secret_key, public_key = ref.shrincs_keygen(seed, bytes([tree_shape, tree_depth]))`, which raises `TypeError: cannot unpack non-iterable Err object` whenever `shrincs_keygen` returns `Err(...)`.
   - `L30–32` writes `signature = ref.shrincs_sign(...)`, `assert signature is not None`, and `assert ref.shrincs_verify(..., signature, ...)`. In R1, `shrincs_sign` returns `Err(...)` (not `None`) on failure (`ContextTooLong`, `InvalidFxmssStructure`, `GrindingFailure`), which passes `is not None` and crashes inside `shrincs_verify` on `len(signature)` with `TypeError: object of type 'Err' has no len()`.

4. **`15/17` positive vectors regenerated with R1 `impl/shrincs.py` fail `verify.clsp` (`verify.clsp` `L67–68`)**:
   - All `15` stateful positive vectors in `generate_vectors.py` (`7` `0-255-*` vectors, `2` `1-3-*` vectors, and `6` `sparse-*-max-index` vectors) use R1's 8-zero-byte `H_grind` padding (`bytes(8) || to_bytes(counter, 2)`), whereas `verify.clsp` `L67–68` hashes `0x00000000` (4 zero bytes, per `FND-000252`), causing `test_shrincs.py` to reject `15/17` regenerated vectors (`100%` of stateful vectors).

### 3. Clean-Room Verification

Running `python findings/FND-006247/evidence/verify_chialisp_generate_vectors.py` (Python 3 standard library only; zero upstream scripts executed) reproduces all four defects deterministically.
