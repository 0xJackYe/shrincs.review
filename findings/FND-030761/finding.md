---
id: "FND-030761"
type: "finding"
title: "Public mutable shape fields on flock_core::ntt InvNttTable structs let safe Rust trigger heap OOB reads"
summary: "In locked starius/flock-secp, flock_core::ntt::InvNttTableByteSingleGf8 and InvNttTableSToV8Gf8 expose pub ell/ell_out/n_chunks alongside private Vec<F8> buffers, letting safe Rust mutate shape fields and call pub fn apply to trigger heap OOB reads in unsafe SIMD kernels."
authors: [7635084]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-036271"
pins:
  - pin: "PIN-R1-impl-flockroot"
    path: "Cargo.toml"
    lines: "8-15"
    symbol: "flock-core locked revision a8b35564c407cd6149b29b81df273b01f0e96110"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/Cargo.toml#L8-L15"
  - pin: "PIN-R1-impl-flockroot"
    path: "Cargo.lock"
    lines: "445-466"
    symbol: "flock-core and flock-prover git+https://github.com/starius/flock-secp#a8b35564c407cd6149b29b81df273b01f0e96110"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/Cargo.lock#L445-L466"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/proof.rs"
    lines: "635-650"
    symbol: "prove_batch_inner -> prove_fast_ligerito_jagged_union_circuit"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/proof.rs#L635-L650"
links:
  - type: "about"
    target: "COD-flockroot-proof"
  - type: "about"
    target: "IMP-impl-flockroot"
finding_type: "impl-bug"
claim: "Under safe-Rust usage of the public flock_core::ntt API in starius/flockroot's locked proving crate starius/flock-secp (a8b35564c407cd6149b29b81df273b01f0e96110), InvNttTableByteSingleGf8 (crates/flock-core/src/ntt/inv_table.rs:27-37) and InvNttTableSToV8Gf8 (crates/flock-core/src/ntt/inv_table_deg4.rs:39-53) expose public mutable shape fields (pub ell, pub ell_out, pub n_chunks) while keeping their backing Vec<F8> allocations private, and their safe pub fn apply / apply_triple methods (inv_table.rs:128-150, 351-363; inv_table_deg4.rs:163-171) dispatch to unsafe NEON, SSE2, and AVX-512 pointer-arithmetic kernels that assert only bytes.len() == self.n_chunks and out.len() == self.ell (or self.ell_out) without validating self.data.len(), allowing 100% safe Rust code with zero unsafe blocks to trigger heap out-of-bounds reads (Undefined Behavior) and copy out-of-bounds heap memory directly into out."
targets:
  - "COD-flockroot-proof"
  - "IMP-impl-flockroot"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.'). Internally, flockroot and flock-prover construct both tables via ::new and do not mutate their public shape fields during normal proving or verification, so no remote attacker can trigger the OOB read over the wire. Nevertheless, violating Rust's safe-abstraction soundness boundary (allowing safe callers without unsafe to trigger heap OOB read Undefined Behavior and arbitrary heap memory disclosure) is a concrete library soundness bug in the locked proving crate."
assumptions:
  - "A downstream Rust caller of flock_core::ntt mutates one of the public shape fields (ell, ell_out, or n_chunks) on an InvNttTableByteSingleGf8 or InvNttTableSToV8Gf8 value and invokes the safe apply (or apply_triple) method on aarch64 or x86_64."
  - "Static source audit of starius/flockroot (246f2559e7447f2471f5b0cddfb625232b7ce00d) and locked starius/flock-secp (a8b35564c407cd6149b29b81df273b01f0e96110); no upstream code executed (protocol F2)."
evidence: "Exhaustive static audit of all struct definitions and unsafe blocks across starius/flock-secp (a8b35564c407cd6149b29b81df273b01f0e96110) confirmed InvNttTableByteSingleGf8 and InvNttTableSToV8Gf8 are the only structs in the workspace combining pub dimension fields with private buffers consumed by safe-entry unsafe SIMD pointer arithmetic, and verified four concrete safe-Rust heap/slice OOB read paths across aarch64 NEON, x86_64 SSE2, and x86_64 AVX-512."
finder_confidence: 0.99
prior_art: "Checked CON-prior-art-* nodes, all 60 merged and open PIN-R1-impl-flockroot findings (including FND-002860, FND-003949, FND-003951, FND-003953, and FND-030713), all graveyard records, and all open PRs on shrincsnet/shrincs.review. Zero prior findings or graveyard entries touch flock-core/src/ntt/inv_table.rs or flock-core/src/ntt/inv_table_deg4.rs."
follow_ups: []
---

# Public mutable shape fields on `flock_core::ntt` `InvNttTable` structs let safe Rust trigger heap OOB reads

## What the text says

In `starius/flock-secp` (locked by `starius/flockroot`), `crates/flock-core/src/ntt.rs` (lines 14-19) publicly exports `InvNttTableByteSingleGf8` (`ntt/inv_table.rs`, lines 27-37) and `InvNttTableSToV8Gf8` (`ntt/inv_table_deg4.rs`, lines 39-53). Both structs expose safe `pub fn apply(&self, bytes: &[u8], out: &mut [F8])` methods (`inv_table.rs`, lines 128-150; `inv_table_deg4.rs`, lines 163-171) whose `SAFETY` comments state that the methods validate slice lengths before running `unsafe` NEON, SSE2, or AVX-512 pointer loads.

## The issue

This defect is in `starius/flockroot`'s locked `flock-core` crate, not the SHRINCS specification itself. Both structs declare their dimension fields `pub` (`pub k`, `pub ell`, `pub n_chunks`; and `pub k_in`, `pub k_out`, `pub ell_in`, `pub ell_out`, `pub n_chunks`) while keeping `data: Vec<F8>` private. The `unsafe` SIMD kernels dispatched by safe `apply` (`apply_neon_unchecked`, `apply_x86_unchecked`, `apply_x86_avx512_unchecked`) check only `bytes.len() == self.n_chunks` and `out.len() == self.ell` (or `self.ell_out`), never checking `self.data.len()`. Safe Rust code with zero `unsafe` blocks can mutate `ell`, `ell_out`, or `n_chunks` after `new(...)` and trigger heap out-of-bounds reads into `out`.

## Does it matter

Low severity. `flockroot` itself does not mutate these fields during normal proving or verification, so there is no remote exploit path, but the public `flock_core::ntt` API violates Rust's safe-code memory-safety guarantee.

## What would fix it

Make all dimension fields on `InvNttTableByteSingleGf8` and `InvNttTableSToV8Gf8` private (exposing read-only getter methods) and assert backing-buffer bounds (`256 * ell <= data.len() - data_offset` and `n_chunks * 8 <= ell`) inside `apply` before entering `unsafe` kernels.

## Words I introduce

None.

## Attribution and Verified Blobs

Upstream attribution (Template C):
- `starius/flockroot` at `246f2559e7447f2471f5b0cddfb625232b7ce00d` (`PIN-R1-impl-flockroot`, Tier-2, `paths: {}`), MIT, Copyright (c) 2026 Boris Nagaev; and MIT, Copyright (c) 2026 Succinct Labs, Benedikt Bunz and William Wang (also offered under Apache-2.0).
- Paired locked proving library `starius/flock-secp` at `a8b35564c407cd6149b29b81df273b01f0e96110` (pinned directly in `flockroot/Cargo.toml` L13-14, `Cargo.lock` L445-466, and `build.rs` `FLOCKROOT_FLOCK_BASE`), MIT OR Apache-2.0, Copyright (c) 2026 Succinct Labs, Benedikt Bunz, and William Wang.

Verified SHA-1 git blob IDs at the pinned commits (`PIN-R1-impl-flockroot` records `paths: {}`, so blobs are recorded here rather than in front matter):
- `starius/flockroot` (`246f2559e7447f2471f5b0cddfb625232b7ce00d`):
  - `Cargo.toml`: `3540f81a9d8f4f70e9bd19349c0d8a0e955fa37b`
  - `Cargo.lock`: `1cf7746e73e954d0911ae634404aefaa88b25cd4`
  - `build.rs`: `a46222f7e897aad2ba6541ff6662bb9fb85e4e38`
  - `src/proof.rs`: `088fe7919fa987c87084a0961761daf68f31afe3`
- `starius/flock-secp` (`a8b35564c407cd6149b29b81df273b01f0e96110`):
  - `crates/flock-core/src/lib.rs`: `acbac261a8ce617704d350ef3fe24eda3a9bc0e8` ([L28](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-core/src/lib.rs#L28))
  - `crates/flock-core/src/ntt.rs`: `d3662a8938c6c184c6b2d0d4fe07ee97c7a92414` ([L14-L19](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-core/src/ntt.rs#L14-L19))
  - `crates/flock-core/src/ntt/inv_table.rs`: `cef2e775994cad8834e67ea24fd4b39c4f19b56d` ([L27-L364](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-core/src/ntt/inv_table.rs#L27-L364))
  - `crates/flock-core/src/ntt/inv_table_deg4.rs`: `af0623f8bea3f57b1c173f730188ff2a1f5d0d24` ([L39-L220](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-core/src/ntt/inv_table_deg4.rs#L39-L220))

## Detailed Technical Analysis

### 1. Broken Encapsulation of Safety Invariants

Both inverse-NTT lookup table structs in `flock_core::ntt` (`pub mod ntt;` at `crates/flock-core/src/lib.rs:28`) establish strict invariants between their dimension fields and their private `data: Vec<F8>` allocation inside `new(...)`, then immediately leave those dimension fields publicly mutable:

1. **`InvNttTableByteSingleGf8` (`crates/flock-core/src/ntt/inv_table.rs:27-37, 43-104`):**
   - `new(ntt_s, ntt_l)` sets `ell = 1 << k` (`ell >= 8`), `n_chunks = ell / 8` (`1 <= n_chunks <= 16`), allocates `data` of length `256 * ell + 63`, and chooses `data_offset in 0..64` so `data.len() - data_offset >= 256 * ell`.
   - Yet `pub k: usize`, `pub ell: usize`, and `pub n_chunks: usize` (lines 28-30) are `pub`, whereas `data` and `data_offset` (lines 33-36) are private.
   - Safe `pub fn apply(&self, bytes: &[u8], out: &mut [F8])` (lines 128-150, plus `pub fn apply_triple` at lines 351-363) unconditionally dispatches to `unsafe { self.apply_neon_unchecked(bytes, out) }` on `aarch64` whenever `self.ell >= 16`, `unsafe { self.apply_x86_avx512_unchecked(bytes, out) }` on `x86_64` with `avx512f` whenever `self.ell == 64`, and `unsafe { self.apply_x86_unchecked(bytes, out) }` on `x86_64` whenever `self.ell >= 16`.

2. **`InvNttTableSToV8Gf8` (`crates/flock-core/src/ntt/inv_table_deg4.rs:39-53, 61-128`):**
   - `new(ntt_s, ntt_v8)` sets `ell_in = 1 << k_in` (`k_in >= 3`), `ell_out = 1 << k_out` (`k_in <= k_out`), `n_chunks = ell_in / 8` (`1 <= n_chunks <= 16`), and allocates `data` of exact length `256 * ell_out`.
   - Yet `pub k_in`, `pub k_out`, `pub ell_in`, `pub ell_out`, and `pub n_chunks` (lines 41-49) are all `pub`, whereas `data` (line 52) is private.
   - Safe `pub fn apply(&self, bytes: &[u8], out: &mut [F8])` (lines 163-171) unconditionally dispatches to `unsafe { self.apply_neon_unchecked(bytes, out) }` on `aarch64` whenever `self.ell_out >= 16`.

Exhaustive audit of every `struct` definition across all crates in `starius/flock-secp` (`flock-core`, `flock-prover`, `flock-circuits`) confirmed that `InvNttTableByteSingleGf8` and `InvNttTableSToV8Gf8` are the **only** two structs in the workspace with this public-field / unsafe-kernel soundness gap (sibling `AdditiveNttGf8` and `AdditiveNttF128` keep their dimension fields private).

### 2. Four Distinct Safe-Rust Heap / Slice Out-of-Bounds Read Triggers

Because the `unsafe` SIMD kernels only check `assert_eq!(bytes.len(), self.n_chunks)` and `assert_eq!(out.len(), self.ell)` (or `self.ell_out`), safe Rust code with zero `unsafe` blocks triggers immediate Undefined Behavior in four ways:

1. **Row-stride heap OOB read and arbitrary heap disclosure (`aarch64` NEON & `x86_64` SSE2, both structs):**
   - Construct `let mut t = InvNttTableByteSingleGf8::new(&ntt_k3, &ntt_k3);` at `k = 3` (`ell = 8`, logical table `2,048` bytes, `data.len() = 2,111` bytes).
   - In safe Rust, set `t.ell = 65_536;` (leaving `t.n_chunks = 1`) and call `t.apply(&[255u8], &mut out)` with `out = vec![F8::ZERO; 65_536]`.
   - Both `assert_eq!(bytes.len(), self.n_chunks)` (`1 == 1`) and `assert_eq!(out.len(), self.ell)` (`65_536 == 65_536`) succeed.
   - In `apply_neon_unchecked` (`inv_table.rs:193-196`) and `apply_x86_unchecked` (`inv_table.rs:246-250`), `row0 = base.add(255 * 65_536)` points **`16,711,680` bytes (`15.94 MiB`) past `base`** (`16,709,632` bytes past the end of `t.data`), and the `c in 0..4096` loop copies `65,536` bytes of out-of-bounds heap memory (or faults with `SIGSEGV`) directly into the caller's `out` slice. The identical path triggers on `InvNttTableSToV8Gf8::apply` (`inv_table_deg4.rs:191-194`) on `aarch64` after mutating `t.ell_out = 65_536`.

2. **Chunk-XOR `sc = c ^ (b >> 1)` heap OOB read (`aarch64` NEON & `x86_64` SSE2, both structs, even without touching `ell` / `ell_out`):**
   - Construct `InvNttTableByteSingleGf8::new` at `k = 4` (`ell = 16`, `n128 = 1`, `data.len() = 4,159` bytes).
   - Leave `t.ell = 16` untouched, mutate `t.n_chunks = 9`, and call `t.apply(&[255u8; 9], &mut out)` with `out.len() == 16`.
   - Both `assert_eq!` checks pass (`9 == 9` and `16 == 16`). At loop iteration `b = 8` (`inv_table.rs:199-219, 253-275`), `b_high = 4` and `c = 0`, so `sc = 0 ^ 4 = 4`. `row_b` starts at `base + 255 * 16 = base + 4,080`, and `vld1q_u8(row_b.add(4 * 16))` / `_mm_loadu_si128` reads 16 bytes at `base + 4,144 .. base + 4,160` — reading past the end of the logical table (`4,096` bytes) and past the end of the entire `Vec<F8>` allocation (`<= 4,159` bytes when `data_offset >= 1`, or increasing `t.n_chunks` to `17` reads `base + 4,208..4,224` unconditionally past `data.len()` for every `data_offset`). Likewise on `InvNttTableSToV8Gf8` (`inv_table_deg4.rs:197-218`, where `data.len() == 4,096` has zero alignment padding, so `n_chunks = 3` at `k_out = 4` immediately reads `base + 4,096..4,112` past `Vec<F8>`).

3. **Input-slice `bytes` OOB read on `x86_64` + `avx512f` (`inv_table.rs:136-140, 289-346`):**
   - Construct `InvNttTableByteSingleGf8::new` at `k = 6` (`ell = 64`), mutate `t.n_chunks = 1` (keeping `t.ell = 64` untouched), and call `t.apply(&[0u8; 1], &mut out)` in a release build (`debug_assert_eq!(self.n_chunks, 8)` at line 319 compiled out).
   - Both `assert_eq!` checks at lines 290-291 pass (`1 == 1` and `64 == 64`), and `apply_x86_avx512_register_unchecked` executes `for b in 1..8 { *bytes.add(b) ... }` (lines 326-327), reading 7 bytes past the end of the 1-byte `bytes` slice.

4. **Dangling empty-slice dereference on `x86_64` + `avx512f` (`inv_table.rs:297, 324`):**
   - Mutating `t.n_chunks = 0` on an `ell = 64` table and calling `t.apply(&[], &mut out)` in a release build passes both `assert_eq!` checks (`0 == 0` and `64 == 64`), passes `(&[]).as_ptr()` (`NonNull::dangling()`, address `0x1`) into `apply_x86_avx512_register_unchecked`, and dereferences `*bytes` (`0x1`) at line 324.

### 3. Counterarguments and Falsification

- **Why `apply_scalar` does not have UB:** Unlike the SIMD paths, `apply_scalar` (`inv_table.rs:154-167`, `inv_table_deg4.rs:147-159`) indexes safe Rust slices (`&self.data[..]`, `row[i ^ shift]`), which deterministically panic on bounds violation instead of causing Undefined Behavior. The UB arises specifically because safe `pub fn apply` routes callers into the `unsafe` SIMD pointer-arithmetic paths while trusting publicly mutable struct fields.
- **Falsification:** This finding would be falsified if the shape fields on `InvNttTableByteSingleGf8` and `InvNttTableSToV8Gf8` were non-public, or if `apply` validated `self.ell` / `self.ell_out` and `self.n_chunks` against `self.data.len() - self.data_offset` (and `self.n_chunks == 8` for AVX-512) before entering `unsafe` blocks.
