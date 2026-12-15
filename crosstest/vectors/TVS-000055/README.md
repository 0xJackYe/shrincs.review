# TVS-000055 — Differential Stateful & Stateless SHRINCS Vectors (R4)

Original MIT-licensed `shrincs-vector/1` differential test-vector suite for **`TASK-038052`** across all three R4 Family-A execution engines:

1. **`PIN-R4-net-wallet`** — `shrincsnet/bdk-dev` @ `88a2202a87c4cce92db474c5c0c4997ada2d4cab` (`crates/shrincs`, Rust `bdk_shrincs`, spec target `ab78e53`)
2. **`PIN-R4-bip-impl`** — `SHRINCS/shrincs-bip` @ `aba7b302fbd97059a52f06c3feb2acde9d3f56e0` (`impl/shrincs.py`, Python reference, BIP v0.2.0)
3. **`PIN-R4-net-node`** — `shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a` (`src/crypto/shrincs.cpp`, C++20 verifier, spec target `f6ec72b`)

## Files

- [`vectors.jsonl`](./vectors.jsonl) — Deterministic `shrincs-vector/1` JSON Lines vector set.
- [`generate.py`](./generate.py) — Clean-room MIT generator and 3-way differential verifier (stdlib-only Python 3; no upstream `V-up` rows copied).

## Coverage

- **End-to-end stateful FXMSS keygen + sign + 3-way verify** (`bdk_shrincs` byte-for-byte vs `impl/shrincs.py`, verified by `shrincs.cpp`):
  - `Balanced(1)`, `Balanced(8)`, `Balanced(9)` (`255`/`256` 1→2-byte leaf-index crossing), `Balanced(12)` (template depth cap `<= 12`), including exhausted-counter stateless fallback.
  - `Unbalanced(1)`, `Unbalanced(8)`, `Unbalanced(64)`, `Unbalanced(255)` (max stateful depth `255`, 4619-byte signature).
- **Stateless SLH-DSA sign + 3-way verify** (`bdk_shrincs` byte-for-byte vs `impl/shrincs.py`, verified by `shrincs.cpp`):
  - Deterministic (`opt_rand = None`) and hedged (`opt_rand = 16B`) at `ctx` lengths `0`, `1` (`0x00`), and `255`.
- **Extreme-depth & extreme-index synthetic valid verify vectors** (clean-room spec constructor, verified across all 3 engines):
  - Depths `33`, `63`, `64`, `128`, `255` across leaf indices `0`, `255`, `256`, `2^32 - 1`, `2^32`, `2^63 - 1`, `2^63`, and `2^64 - 1`.
- **Negative (`V-neg`) & spec-delta vectors**:
  - Self-consistent owner-built non-canonical high bits (`leaf_index >= 2^leaf_depth`) at depths `9` (`0x0200`, `0x8000`), `33` (`2^33`, `2^39`), and `63` (`2^63`, `2^64 - 1`).
  - `+/- 16`-byte sibling truncation/append on auth paths at depths `9`, `33`, `64`.
  - Off-by-one signature lengths, empty signature, 47/49-byte public keys, `ctx` length `256` (stateful & stateless), WOTS+C digit sum `!= 240`, auth-path bit flips/swaps, cross-component root binding (`sl_root` / `sf_root`), FORS & hypertree bit flips.
  - Invalid `sf_structure` bytes (`Balanced(65)`, `Balanced(255)`, unknown shapes `0x02`, `0xff`) plus the R4 spec-version delta on `Unbalanced(0)` and `Balanced(0)` (`PIN-R4-bip-impl` `aba7b30` rejects `depth == 0`, while `PIN-R4-net-wallet` `88a2202` at `ab78e53` accepts `depth == 0` as stateless-only).

## Reproducing

```bash
python3 crosstest/vectors/TVS-000055/generate.py \
  --bip-impl-dir /path/to/shrincs-bip/impl \
  --cpp-runner /path/to/cpp_runner \
  --rust-docker-work /path/to/rust_work \
  --out crosstest/vectors/TVS-000055/vectors.jsonl
```
