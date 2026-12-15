# TVS-000054: Differential ADRS, `thash`, SHA-256 & WOTS+C Vectors (`libshrincs` C99 vs `bdk_shrincs` Rust)

MIT-licensed `shrincs-vector/1` differential test-vector suite for `TASK-038036` (`LSE-043485`, baseline `R4`).

## Files

- `vectors.jsonl` — 84 deterministic `shrincs-vector/1` JSON Lines vectors (`sha256: 338116ebe2707087d2ce7f4016c1d897ab4c094316402d82bc3e8c2061336a88`):
  - `adrs` (26 vectors): 22-byte compressed `ADRS` field boundaries (`WotsCPrf`, `WotsCHash`, `WotsCPk`, `WotsCGrind`, `FxmssTree`, `WotsTwHash`) plus `Structure::from_bytes([shape, depth])` rejections and C99 `_Bool` shape coercion boundaries.
  - `sha256` (22 vectors): FIPS 180-4 length-padding & multi-block boundaries (`0, 1, 54..57, 63..65, 112, 116, 119, 120, 127..129, 598, 631, 632, 640, 646, 662` bytes) with high-bit (`0x80..0xff`) and alternating nibble (`0x0f/0xf0`) payloads.
  - `thash` (18 vectors): cached 64-byte `pk_seed` midstate (`bdk_shrincs::internals::Hasher::th` / `h2`) vs one-shot `shrincs_thash` across `msglen` `0, 16, 32, 33, 34, 41, 42, 43, 481, 482, 490, 512` (hitting `55/56/63/0/1 mod 64` after the 86-byte prefix) plus over-cap `560`-byte (`T_sl`) and `576`-byte (`64+22+576 = 662`-byte) payloads.
  - `h_grind` & `wots_c` (18 vectors): 6 direct `H_grind` counter/nibble boundary vectors (`0, 1, 0xff, 0x100, 0x8000, 0xffff`), 7 full WOTS+C keygen/sign/verify roundtrips, and 5 negative verification/tamper/cross-pad rejection vectors.
- `generate.py` — Clean-room MIT Python generator (standard library only) and live 3-lane differential verifier (`--verify-lanes`).
- `harness_libshrincs.c` — MIT C99 stdin/stdout harness compiled against unmodified read-only `SHRINCS/libshrincs` checkouts (`PIN-R4-libshrincs` `e33b4a62` and `PIN-R4-libshrincs-hgrind` `db679c57`).
- `harness_bdk_shrincs.rs` — MIT Rust stdin/stdout harness compiled against unmodified `shrincsnet/bdk-dev` (`PIN-R4-net-wallet` `88a2202a`, `crates/shrincs`).

## Reproducing

1. Pure clean-room regeneration (deterministic, byte-for-byte identical):
   ```sh
   python3 crosstest/vectors/TVS-000054/generate.py --out /tmp/vectors.jsonl
   cmp crosstest/vectors/TVS-000054/vectors.jsonl /tmp/vectors.jsonl
   ```
2. Live 3-lane differential verification against compiled pinned binaries (run the Rust binary in a `--network none` container per protocol F2):
   ```sh
   cc -std=c99 -O2 -Wall -Wextra -I"$LIB_MAIN/include" -I"$LIB_MAIN/src" \
     crosstest/vectors/TVS-000054/harness_libshrincs.c \
     "$LIB_MAIN/src/sha256.c" "$LIB_MAIN/src/thash.c" "$LIB_MAIN/src/util.c" \
     -o "$WORK/harness_libshrincs_main"

   cc -std=c99 -O2 -Wall -Wextra -I"$LIB_HG/include" -I"$LIB_HG/src" \
     crosstest/vectors/TVS-000054/harness_libshrincs.c \
     "$LIB_HG/src/sha256.c" "$LIB_HG/src/thash.c" "$LIB_HG/src/util.c" \
     -o "$WORK/harness_libshrincs_hgrind"

   # Build harness_bdk_shrincs.rs with bdk_shrincs = { path = "<bdk-dev>/crates/shrincs" }
   # and hashes = { package = "bitcoin_hashes", version = "0.14" }, then execute:
   python3 crosstest/vectors/TVS-000054/generate.py --verify-lanes \
     --c-main "$WORK/harness_libshrincs_main" \
     --c-hgrind "$WORK/harness_libshrincs_hgrind" \
     --rust-cmd "docker run --rm --network none -i -v $WORK:/work rust:1-slim /work/rust_harness/target/release/tvs000053-bdk-harness"
   ```
