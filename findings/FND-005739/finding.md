---
id: "FND-005739"
type: "finding"
title: "hashsigs-rs Python API splices key fields and leaks OverflowError"
summary: "In QuipNetwork/hashsigs-rs (py/python/hashsigs/_api.py L42, L166-180, L210-227; py/common/src/lib.rs L180-183), Python key serializers omit 32-byte per-field checks (accepting 64 malformed pk_seed/root splits) and leak raw OverflowError instead of HashSigsError on out-of-u32 integers."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-famC-quip"
    path: "py/python/hashsigs/_api.py"
    lines: "40-43"
    symbol: "_SEED_LEN (unused)"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/py/python/hashsigs/_api.py#L40-L43"
  - pin: "PIN-R1-famC-quip"
    path: "py/python/hashsigs/_api.py"
    lines: "166-180"
    symbol: "_sphincs_keys_to_secret_bytes / _public_key_to_bytes"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/py/python/hashsigs/_api.py#L166-L180"
  - pin: "PIN-R1-famC-quip"
    path: "py/python/hashsigs/_api.py"
    lines: "210-227"
    symbol: "shrincs_keys_to_secret_bytes"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/py/python/hashsigs/_api.py#L210-L227"
  - pin: "PIN-R1-famC-quip"
    path: "py/python/hashsigs/_api.py"
    lines: "343-358"
    symbol: "Shrincs.reset"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/py/python/hashsigs/_api.py#L343-L358"
  - pin: "PIN-R1-famC-quip"
    path: "py/common/src/lib.rs"
    lines: "180-197"
    symbol: "shrincs_keygen (PyO3 u32)"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/py/common/src/lib.rs#L180-L197"
links:
  - type: "about"
    target: "IMP-famc-quip"
    note: "Python bindings omit 32-byte per-field length checks in key serializers, leak raw OverflowError instead of HashSigsError on out-of-u32 inputs, and recompute the full hypertree three times inside Shrincs.reset"
  - type: "cites"
    target: "PIN-R1-famC-quip"
finding_type: "impl-bug"
claim: "In QuipNetwork/hashsigs-rs at commit 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee, py/python/hashsigs/_api.py defines _SEED_LEN = 32 (L42) but never uses it in _public_key_to_bytes (L178-180), _sphincs_keys_to_secret_bytes (L166-175), or shrincs_keys_to_secret_bytes (L210-227). Because Rust bindings validate only the flat concatenated length (64, 128, or 264 bytes), SphincsPlusC.verify and Shrincs.verify_stateless return True for all 64 malformed (pk_seed, root) boundary splits summing to 64 bytes (including 64-byte pk_seed with empty root), and signing/serialization helpers silently accept malformed key objects whose seeds are spliced across field boundaries. Additionally, py/common/src/lib.rs (L180-183) types max_signatures as u32 in PyO3 and _api.py (L223-224) calls int.to_bytes(4, 'big'), leaking raw Python OverflowError instead of the documented HashSigsError on negative or >= 2**32 integers; and Shrincs.reset (L351-353) triggers three separate full hypertree root recomputations per call."
targets: ["IMP-famc-quip"]
claimed_severity: "medium"
severity_argument: "Matches policy/severity.yaml medium: malformed SphincsPlusCPublicKey objects with empty or truncated pk_seed/root verify as True across 64 distinct invalid splits, malformed secret key objects pass serialization and signing across spliced boundaries, and out-of-range integer inputs crash callers catching the documented HashSigsError contract with unhandled OverflowError."
assumptions:
  - "A Python caller constructs or deserializes SphincsPlusCPublicKey, SphincsPlusCKeys, or ShrincsKeys from external data, or passes user-supplied integer budgets to shrincs.keygen while handling HashSigsError as documented in py/README.md."
  - "Static source inspection at 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee plus standalone clean-room Python 3 verification; no untrusted AGPL-3.0 code was compiled or executed."
evidence: "Read-only static audit of QuipNetwork/hashsigs-rs at 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee: py/python/hashsigs/_api.py (L40-43, L166-180, L210-227, L343-358, blob 1881c98129467a3fc07197a76499dcc33d1c99c2), py/common/src/lib.rs (L180-197, blob c1ef10f54f1efd5f57053839c6941f61968e153b), and py/README.md (L85, L150-168, blob 8f90f73e7c8be7989c3d9a9a2bcf9b4729ca384d); verified with a clean-room stdlib-only Python 3 script confirming all 64 malformed public-key splits and spliced 64-byte sk_seed / 0-byte prf_seed keys pass flat parsing and that negative or >= 2**32 integers raise raw OverflowError."
finder_confidence: 0.99
prior_art: "Checked findings/ on upstream/main and all open and closed PRs on shrincsnet/shrincs.review. Distinct from FND-005405 (TypeScript/WASM ToUint32 leaf-index wrap and ts/src/api.ts concatBytes); no existing finding covers the Python PyO3 / _api.py binding defects."
task: "unsolicited-finding"
lease: "LSE-006753"
---

## What the text says

In `QuipNetwork/hashsigs-rs`, `py/python/hashsigs/_api.py` lines 42, 166-180, and 210-227 declare `_SEED_LEN = 32` and flatten Python key dataclasses into 64-byte, 128-byte, and 264-byte buffers using raw concatenation and `to_bytes(4, "big")`. In `py/common/src/lib.rs` line 182, `shrincs_keygen` accepts `max_signatures: u32`. `py/README.md` lines 152-160 document that every failure raises `HashSigsError` with a stable `code`.

## The issue

This finding is about the `QuipNetwork/hashsigs-rs` Python bindings, not the SHRINCS specification. `_SEED_LEN` is never checked in `_api.py`. Because Rust validates only total flat lengths, `SphincsPlusC.verify` and `Shrincs.verify_stateless` accept all 64 malformed `(pk_seed, root)` splits summing to 64 bytes (including 64-byte `pk_seed` with empty `root`), and signing accepts spliced secret keys. Additionally, PyO3 `u32` parsing and `int.to_bytes(4, "big")` raise raw `OverflowError` instead of `HashSigsError` for negative or `>= 2**32` values, and `Shrincs.reset` recomputes the hypertree three times.

## Does it matter

Yes; claimed severity is medium. Callers pinning `SphincsPlusCPublicKey` fields can disagree with verification on malformed keys, malformed secret keys silently splice across field boundaries, and callers catching `HashSigsError` crash on unhandled `OverflowError`.

## What would fix it

Enforce `len(field) == _SEED_LEN` on every 32-byte field in `_api.py`, map out-of-range integers to `HashSigsError` (`ERR_INVALID_INPUT` / `ERR_IMPORT_INVALID`), and remove the two redundant `import_secret_key` calls from `Shrincs.reset`.

## Words I introduce

None.

## Detailed Technical Analysis

### 1. Unused `_SEED_LEN` Enables Field-Boundary Splicing in Verify, Sign, and Persistence

At commit `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee`, `py/python/hashsigs/_api.py` (blob `1881c98129467a3fc07197a76499dcc33d1c99c2`) declares `_SEED_LEN = 32` at L42, yet never references `_SEED_LEN` anywhere in the module:
- `_public_key_to_bytes` (L178-180) returns `public_key.pk_seed + public_key.root` without verifying `len(pk_seed) == 32` or `len(root) == 32`. Rust `bindings::sphincs_plus_c_verify` (`src/bindings.rs` L243-247) checks only `public_key.len() == 64` and slices `[..32]` and `[32..64]`. Therefore, given any valid `SphincsPlusCPublicKey(pk_seed=A, root=B)`, every one of the 64 malformed splits `(A||B)[:k], (A||B)[k:]` with `k != 32` (including `pk_seed = A + B, root = b""` and `pk_seed = b"", root = A + B`) passes both `SphincsPlusC.verify` and `Shrincs.verify_stateless` as `True`.
- `_sphincs_keys_to_secret_bytes` (L166-175) and `shrincs_keys_to_secret_bytes` (L210-227) similarly join 4 or 8 byte fields with `b"".join(...)` without checking each field's length. Because Rust checks only the 128-byte or 264-byte total length before re-slicing at fixed 32-byte offsets, a malformed `SphincsPlusCKeys` with 64-byte `sk_seed = SK || PRF` and empty `prf_seed = b""` produces a byte-identical 128-byte buffer and silently signs valid signatures through `SphincsPlusC.sign`; the same applies to `ShrincsKeys` in `shrincs.sign`, `shrincs.sign_stateless`, `shrincs.reset`, and `shrincs_keys_to_secret_bytes`.

### 2. Uncaught `OverflowError` Violates the Documented `HashSigsError` Contract

`py/README.md` (L152-160, blob `8f90f73e7c8be7989c3d9a9a2bcf9b4729ca384d`) states that every failure raises `HashSigsError` with a stable `code`, listing `ERR_INVALID_INPUT` for `max_signatures` outside `1..=4096`. However:
- `py/common/src/lib.rs` (L180-183, blob `c1ef10f54f1efd5f57053839c6941f61968e153b`) defines `shrincs_keygen(seed: &[u8], max_signatures: u32)`. PyO3 rejects negative integers (such as `-1`) and integers `>= 2**32` at the FFI boundary with a raw Python `OverflowError` before `bindings::shrincs_keygen` can emit `ERR_INVALID_INPUT`.
- `shrincs_keys_to_secret_bytes` (`py/python/hashsigs/_api.py` L223-224) calls `keys.stateful.public_key.max_signatures.to_bytes(4, "big")` and `keys.stateful.next_leaf_index.to_bytes(4, "big")`. If either integer is negative or `>= 2**32`, `shrincs_keys_to_secret_bytes`, `shrincs.sign`, `shrincs.sign_stateless`, `shrincs.reset`, and `shrincs.compute_public_key_commitment` all raise raw `OverflowError` rather than `HashSigsError`.

### 3. Redundant 3x Hypertree Recomputation in `Shrincs.reset`

In `py/python/hashsigs/_api.py` (L351-353), `Shrincs.reset` performs three back-to-back FFI calls on the same key:
1. `self._ext.shrincs_reset(...)`, which runs `import_secret_key` (recomputing both the stateful tree and full stateless hypertree root) and then rebuilds the stateful tree.
2. `self._ext.shrincs_compute_public_key_commitment(updated)`, which runs `import_secret_key` a second time.
3. `self._ext.shrincs_import_signing_key(updated)`, which runs `import_secret_key` a third time and computes both `public_key` and `commitment` -- only for L353 to discard the returned `commitment` with `_`.

Under the 128s profiles (`p128s_q18`, `p128s_q20`, and their sha2 twins), where a single `2^18`-leaf hypertree root computation takes tens of seconds (`py/README.md` L85), `Shrincs.reset` triples the wall-clock cost of resetting a key despite `shrincs_reset` already holding the validated `Keys` struct in Rust.

## Reproducible Verification Script

The standalone Python 3 (stdlib-only) script below models `_public_key_to_bytes`, `_sphincs_keys_to_secret_bytes`, `bindings::sphincs_plus_c_verify`'s 64-byte slice parse, and `int.to_bytes(4, "big")` without executing any upstream AGPL-3.0 code:

```python
#!/usr/bin/env python3
"""Clean-room stdlib-only verification of Bug 3:
py/python/hashsigs/_api.py lacks per-field 32-byte length checks in key serializers,
allowing 64 malformed (pk_seed, root) splits to verify as True and malformed
secret keys to splice across field boundaries, while PyO3 u32 / int.to_bytes(4)
leak raw OverflowError instead of HashSigsError.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class SphincsPlusCPublicKey:
    pk_seed: bytes
    root: bytes

@dataclass(frozen=True)
class SphincsPlusCSecret:
    sk_seed: bytes
    prf_seed: bytes

@dataclass(frozen=True)
class SphincsPlusCKeys:
    secret: SphincsPlusCSecret
    public_key: SphincsPlusCPublicKey

def _public_key_to_bytes(pk: SphincsPlusCPublicKey) -> bytes:
    return pk.pk_seed + pk.root

def _sphincs_keys_to_secret_bytes(keys: SphincsPlusCKeys) -> bytes:
    return b"".join((
        keys.secret.sk_seed,
        keys.secret.prf_seed,
        keys.public_key.pk_seed,
        keys.public_key.root,
    ))

def rust_verify_key_parse(flat_pk: bytes):
    if len(flat_pk) != 64:
        return None
    return (flat_pk[:32], flat_pk[32:64])

real_pk_seed = bytes(range(0x00, 0x20))
real_root = bytes(range(0x20, 0x40))
real_flat = real_pk_seed + real_root

accepted_malformed_splits = 0
for k in range(0, 65):
    cand = SphincsPlusCPublicKey(pk_seed=real_flat[:k], root=real_flat[k:])
    parsed = rust_verify_key_parse(_public_key_to_bytes(cand))
    if parsed == (real_pk_seed, real_root) and (len(cand.pk_seed) != 32 or len(cand.root) != 32):
        accepted_malformed_splits += 1

print(f"Malformed (pk_seed, root) splits accepted identically to real key: {accepted_malformed_splits} / 64")
assert accepted_malformed_splits == 64

real_sk = b"\xAA" * 32
real_prf = b"\xBB" * 32
valid_keys = SphincsPlusCKeys(
    secret=SphincsPlusCSecret(sk_seed=real_sk, prf_seed=real_prf),
    public_key=SphincsPlusCPublicKey(pk_seed=real_pk_seed, root=real_root),
)
spliced_keys = SphincsPlusCKeys(
    secret=SphincsPlusCSecret(sk_seed=real_sk + real_prf, prf_seed=b""),
    public_key=SphincsPlusCPublicKey(pk_seed=real_pk_seed, root=real_root),
)
spliced_identical = _sphincs_keys_to_secret_bytes(spliced_keys) == _sphincs_keys_to_secret_bytes(valid_keys)
print(f"Spliced 64B sk_seed + 0B prf_seed yields byte-identical 128B secret: {spliced_identical}")
assert spliced_identical

for label, val in [("negative (-1)", -1), ("u32 overflow (2**32)", 1 << 32)]:
    try:
        val.to_bytes(4, "big")
    except OverflowError as exc:
        print(f"int.to_bytes(4, 'big') on {label:21s} -> {type(exc).__name__}: {exc} (NOT HashSigsError)")
```

Observed output:

```text
Malformed (pk_seed, root) splits accepted identically to real key: 64 / 64
Spliced 64B sk_seed + 0B prf_seed yields byte-identical 128B secret: True
int.to_bytes(4, 'big') on negative (-1)         -> OverflowError: can't convert negative int to unsigned (NOT HashSigsError)
int.to_bytes(4, 'big') on u32 overflow (2**32)  -> OverflowError: int too big to convert (NOT HashSigsError)
```

## Recommended Fix

1. Enforce `len(field) == _SEED_LEN` for every 32-byte field in `_public_key_to_bytes`, `_sphincs_keys_to_secret_bytes`, and `shrincs_keys_to_secret_bytes` (returning `False` on wrong-length `pk_seed`/`root` in `verify` and `verify_stateless`, and raising `HashSigsError` with `ERR_BAD_LENGTH` on signing and serialization paths).
2. Validate integer bounds in `Shrincs.keygen` and `shrincs_keys_to_secret_bytes` (or accept `i64`/`&Bound<PyInt>` in `py/common/src/lib.rs`) so out-of-range integers raise `HashSigsError` (`ERR_INVALID_INPUT` / `ERR_IMPORT_INVALID`) rather than raw `OverflowError`.
3. Have `py/common/src/lib.rs::shrincs_reset` return `(updated_secret, public_key, commitment)` directly from the already-validated `Keys`, eliminating the two redundant `import_secret_key` calls in `Shrincs.reset`.

## Attribution (Template D)

> `QuipNetwork/hashsigs-rs` at `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee`, GNU Affero General Public License 3.0. Courtesy credit only. No files from it are included in this repository.
