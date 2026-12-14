---
id: "FND-031228"
type: "finding"
title: "Safe flock_core deg-4 shift-reduce skips table dimension checks and OOB-reads heap memory on aarch64"
summary: "In starius/flockroot's locked flock-core dependency, safe pub fn round1_shift_reduce_extract_z_packed_deg4 omits table.k_in and table.k_out validation before calling its unsafe aarch64 NEON kernel, letting unmodified InvNttTableSToV8Gf8 instances trigger up to 63,488-byte heap OOB reads."
authors: [7635084]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R2"
task: "unsolicited-finding"
lease: "LSE-036950"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml: a concrete safe-Rust memory-safety bug (heap out-of-bounds read and Undefined Behavior) in starius/flockroot's locked flock-core dependency (starius/flock-secp at a8b35564c407cd6149b29b81df273b01f0e96110), with no remote wire trigger against Flockroot's own verifier because Flockroot uses the degree-2 zerocheck path rather than the degree-4 module. Any safe Rust caller linking flock-core on aarch64 can construct a completely valid, unmodified InvNttTableSToV8Gf8 with k_out < 8 via InvNttTableSToV8Gf8::new and pass it to the safe public function round1_shift_reduce_extract_z_packed_deg4, immediately causing raw-pointer NEON loads up to 63,488 bytes past the table's heap allocation."
claim: "In starius/flockroot (246f2559e7447f2471f5b0cddfb625232b7ce00d), Cargo.toml (L13) and Cargo.lock (L365-376) lock direct dependency flock-core to starius/flock-secp at commit a8b35564c407cd6149b29b81df273b01f0e96110. In flock-core, pub mod zerocheck (crates/flock-core/src/lib.rs L38) exports pub mod univariate_skip_deg4_optimized (crates/flock-core/src/zerocheck.rs L26), which exposes safe pub fn round1_shift_reduce_extract_z_packed_deg4 (univariate_skip_deg4_optimized.rs L651-783). Unlike its sibling pub fn ntt_extend_f128_vec_ghash_deg4 (L214-217), which asserts table.k_in == K_SKIP and table.k_out == K_V8 up front, round1_shift_reduce_extract_z_packed_deg4 validates only m, slice lengths, and r.len() (L662-669) and omits all checks on table before running its main loop (L696-721). On aarch64, shift_reduce_inner_abcd (L525-552) dispatches to shift_reduce_inner_abcd_fused_neon (L491-521), which passes table.data_ptr() into unsafe process_tile_deg4::<4>, ::<8>, and ::<12> -> build_factor_row_4chunks_deg4 (L315-395) -> xor_apply_byte_into_4_regs_deg4 (L273-308). Those kernels hardcode V8_SIZE = 256 bytes per row and read up to byte offset 255 * 256 + 15 * 16 + 15 = 65,535. Because InvNttTableSToV8Gf8::new (crates/flock-core/src/ntt/inv_table_deg4.rs L61-74) permits any 3 <= k_in <= k_out <= 8 and allocates only 256 * (1 << k_out) bytes (2,048 bytes for k_in = k_out = 3), calling round1_shift_reduce_extract_z_packed_deg4 with an unmodified smaller table triggers up to 63,488 bytes of heap out-of-bounds reads in 100% safe Rust before line 781 ever reaches ntt_extend_f128_vec_ghash_deg4."
targets:
  - "COD-flockroot-proof"
  - "IMP-impl-flockroot"
assumptions:
  - "A Rust caller links flock-core on aarch64 and calls safe pub fn flock_core::zerocheck::univariate_skip_deg4_optimized::round1_shift_reduce_extract_z_packed_deg4 with a valid InvNttTableSToV8Gf8 built with k_out < 8 (for example k_in = k_out = 3)."
  - "Static read-only inspection of starius/flockroot (246f2559e7447f2471f5b0cddfb625232b7ce00d) and locked starius/flock-secp (a8b35564c407cd6149b29b81df273b01f0e96110); no upstream code compiled or executed (protocol F2)."
evidence: "Static inspection of starius/flockroot Cargo.toml (blob 3540f81a9d8f4f70e9bd19349c0d8a0e955fa37b, L13-14) and Cargo.lock (blob 1cf7746e73e954d0911ae634404aefaa88b25cd4, L365-376), together with locked starius/flock-secp crates/flock-core/src/lib.rs (blob acbac261a8ce617704d350ef3fe24eda3a9bc0e8, L38), crates/flock-core/src/zerocheck.rs (blob a4a07f7fcbd9b115363427120887b548b1acd6a6, L26), crates/flock-core/src/ntt/inv_table_deg4.rs (blob af0623f8bea3f57b1c173f730188ff2a1f5d0d24, L61-74, L132-134), and crates/flock-core/src/zerocheck/univariate_skip_deg4_optimized.rs (blob 6fa328fe04c8ddef075a88ab1994b7c5ab39ede3, L214-217, L273-355, L399-435, L491-552, L651-783)."
finder_confidence: 0.99
prior_art: "Checked all 1,628 merged findings, 992 open PRs, 17,294 graveyard entries, and upstream main via preflight_035.py pre-claim (max_score 0.0) and open PR search. FND-030761 covers mutating public shape fields on InvNttTableByteSingleGf8 and InvNttTableSToV8Gf8 before calling table.apply(); this finding requires zero field mutation and persists even if all table fields are made private, because round1_shift_reduce_extract_z_packed_deg4 itself omits the table dimension check before invoking its raw-pointer NEON kernel."
pins:
  - pin: "PIN-R2-impl-flockroot"
    path: "Cargo.toml"
    lines: "13-14"
    symbol: "flock-core git dependency locked to a8b35564c407cd6149b29b81df273b01f0e96110"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/Cargo.toml#L13-L14"
  - pin: "PIN-R2-impl-flockroot"
    path: "Cargo.lock"
    lines: "365-376"
    symbol: "flock-core locked package entry"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/Cargo.lock#L365-L376"
links:
  - type: "about"
    target: "COD-flockroot-proof"
---

## What the text says

Flockroot depends directly on `flock-core` from `starius/flock-secp` (`Cargo.toml` lines 13–14). In `flock-core`, `round1_shift_reduce_extract_z_packed_deg4` is a safe public function that computes the degree-4 univariate-skip round-1 message using an `InvNttTableSToV8Gf8` lookup table. Its constructor accepts any input/output sizes with `3 <= k_in <= k_out <= 8`.

## The issue

`round1_shift_reduce_extract_z_packed_deg4` checks `m`, the five packed slice lengths, and `r.len()`, but never checks `table.k_in` or `table.k_out` before entering its inner loop. On `aarch64`, the loop calls `shift_reduce_inner_abcd_fused_neon`, which hands `table.data_ptr()` to `unsafe` NEON intrinsics that hardcode a 65,536-byte (`k_in = 6`, `k_out = 8`) layout. Passing an unmodified table built with `k_out < 8` (for instance 2,048 bytes at `k_in = k_out = 3`) reads up to 63,488 bytes past the end of the heap buffer.

## Does it matter

Yes. Safe Rust must not permit out-of-bounds memory reads on valid inputs. Unlike mutating public table fields, this bug triggers with completely untouched tables and can crash or disclose adjacent heap memory on ARM64 hosts.

## What would fix it

Assert `table.k_in == K_SKIP`, `table.k_out == K_V8`, and `table.data_len() == 256 * V8_SIZE` at the top of `round1_shift_reduce_extract_z_packed_deg4` (matching `ntt_extend_f128_vec_ghash_deg4`), or pass a checked slice instead of a raw pointer to the NEON kernel.

## Words I introduce

- **Out-of-bounds (OOB) read**: reading memory past the end of an allocated heap buffer, which is Undefined Behavior in Rust.
- **NEON kernel**: an ARM64 (`aarch64`) vector routine that uses raw-pointer SIMD load instructions such as `vld1q_u8`.
- **Unmodified table**: an `InvNttTableSToV8Gf8` returned directly by `InvNttTableSToV8Gf8::new` with no struct fields altered.

## Technical details

### Dependency Pin Chain
- `starius/flockroot@246f2559e7447f2471f5b0cddfb625232b7ce00d`:
  - `Cargo.toml` L13: `flock-core = { git = "https://github.com/starius/flock-secp", rev = "a8b35564c407cd6149b29b81df273b01f0e96110", features = ["prover"] }`
  - `Cargo.lock` L365–376: locks `flock-core` to `git+https://github.com/starius/flock-secp?rev=a8b35564c407cd6149b29b81df273b01f0e96110#a8b35564c407cd6149b29b81df273b01f0e96110`.
- `starius/flock-secp@a8b35564c407cd6149b29b81df273b01f0e96110`:
  - `crates/flock-core/src/lib.rs` L38: `pub mod zerocheck;`
  - `crates/flock-core/src/zerocheck.rs` L26: `pub mod univariate_skip_deg4_optimized;`

### Exact Vulnerable Control Flow
1. `InvNttTableSToV8Gf8::new` (`crates/flock-core/src/ntt/inv_table_deg4.rs` L61–74) enforces only `k_in <= k_out`, `k_in >= 3`, and `n_chunks <= 16`, allocating:
   ```rust
   let ell_out = 1usize << k_out;
   let mut data = vec![F8::ZERO; 256 * ell_out];
   ```
   For `k_in = k_out = 3`, `data` is a valid 2,048-byte (`256 * 8`) heap allocation.
2. Safe `pub fn round1_shift_reduce_extract_z_packed_deg4` (`crates/flock-core/src/zerocheck/univariate_skip_deg4_optimized.rs` L651–670) validates:
   - `assert!(m >= K_SKIP + N_INNER)` (L662),
   - `assert_eq!(a_packed.len(), total_bytes)` .. `assert_eq!(z_packed.len(), total_bytes)` (L664–668),
   - `assert_eq!(r.len(), m)` (L669),
   and performs **no validation on `table`**. By contrast, `pub fn ntt_extend_f128_vec_ghash_deg4` (L214–217) explicitly checks `assert_eq!(table.k_in, K_SKIP); assert_eq!(table.k_out, K_V8);`, but `round1_shift_reduce_extract_z_packed_deg4` only calls it at L781 after the entire `x_outer` loop completes.
3. Inside the loop (L696–715), `shift_reduce_inner_abcd` (L525–552) calls `shift_reduce_inner_abcd_fused_neon` (L491–521) on `#[cfg(target_arch = "aarch64")]`:
   ```rust
   let table_base = table.data_ptr();
   ...
   unsafe {
       process_tile_deg4::<4>(a_p, b_p, c_p, d_p, table_base, byte_base_b, out_ptr);
       process_tile_deg4::<8>(a_p, b_p, c_p, d_p, table_base, byte_base_b, out_ptr.add(64));
       process_tile_deg4::<12>(a_p, b_p, c_p, d_p, table_base, byte_base_b, out_ptr.add(128));
   }
   ```
4. `process_tile_deg4` (L399–435) calls `build_factor_row_4chunks_deg4::<TILE_BASE>` (L315–395), which calls `xor_apply_byte_into_4_regs_deg4` (L273–308):
   ```rust
   let row = table_base.add(byte as usize * V8_SIZE); // V8_SIZE = 256
   let v0 = vld1q_u8(row.add(((TILE_BASE + 0) ^ BH) * 16));
   ...
   let v3 = vld1q_u8(row.add(((TILE_BASE + 3) ^ BH) * 16));
   ```
   When `byte == 0xFF` and `TILE_BASE == 12` (`BH == 0`), the load reads bytes `65,520..65,535` (`255 * 256 + 15 * 16`), which is **63,488 bytes past the end** of a 2,048-byte `k_in = k_out = 3` table. Even for any witness byte `>= 8`, `byte * 256 >= 2048`, so every load in `row` is completely outside the heap allocation.
5. On non-`aarch64` targets, `shift_reduce_inner_abcd_scalar` (L573–598) calls `table.apply(&a_packed[..8], a_col)`, which panics on `assert_eq!(bytes.len(), self.n_chunks)` / `assert_eq!(out.len(), self.ell_out)` instead of silently reading out of bounds.

### Minimal Safe-Rust Trigger (Static Analysis, Not Executed)
```rust
use flock_core::field::{F8, F128};
use flock_core::ntt::{AdditiveNttGf8, InvNttTableSToV8Gf8};
use flock_core::zerocheck::univariate_skip_deg4_optimized::{
    NttPairDeg4, round1_shift_reduce_extract_z_packed_deg4,
};

let small_ntt = AdditiveNttGf8::new(3, F8::ZERO);
// Valid, unmodified table: 256 * 2^3 = 2,048 bytes backing allocation.
let small_table = InvNttTableSToV8Gf8::new(&small_ntt, &small_ntt);
let witness = vec![0xFFu8; (1usize << 13) / 8]; // 1,024 bytes for m = 13
let r = vec![F128::ONE; 13];
let ntts = NttPairDeg4::new();

// On aarch64: immediate 63,488-byte heap OOB read in unsafe NEON vld1q_u8.
let _ = round1_shift_reduce_extract_z_packed_deg4(
    &witness, &witness, &witness, &witness, &witness, 13, &r, &ntts, &small_table,
);
```

### Distinctness From FND-030761
`FND-030761` reports that `InvNttTableByteSingleGf8` and `InvNttTableSToV8Gf8` expose `pub` shape fields (`ell`, `ell_out`, `n_chunks`), allowing callers to mutate those fields out of sync with private `data` before calling `table.apply()`. This finding requires **zero field mutation**: `small_table` is constructed solely through `InvNttTableSToV8Gf8::new` with consistent internal invariants, and the OOB read occurs in `round1_shift_reduce_extract_z_packed_deg4`'s own `aarch64` kernel because the function never checks `table.k_in == K_SKIP && table.k_out == K_V8` before dereferencing `table.data_ptr()`.
