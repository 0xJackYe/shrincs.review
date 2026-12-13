---
id: "FND-001739"
type: "finding"
title: "Recursive fxmss_node overflows 64-128 KiB stacks on UXMSS-255 due to LLVM inlining"
summary: "At PIN-R1-net-wallet, recursive fxmss_node descends 256 frames on UXMSS-255; LLVM inlines Hasher::h2 in release (101 KiB native / 74 KiB WASM) and wots_c_pubkey_gen's 512 B tips array under opt-level=s/z+LTO (177 KiB native / 146 KiB WASM), overflowing 64-128 KiB threads and custom WASM stacks."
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
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/fxmss.rs"
    blob: "70de6a3649260fe929f92c6db19471be0de6dc6c"
    lines: "16-56"
    symbol: "fxmss_node"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/fxmss.rs#L16-L56"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/fxmss.rs"
    blob: "70de6a3649260fe929f92c6db19471be0de6dc6c"
    lines: "61-101"
    symbol: "fxmss_sign"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/fxmss.rs#L61-L101"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/wots.rs"
    blob: "3b0d213eefd015cb38d0e433f6d4969aacf0a25b"
    lines: "161-185"
    symbol: "wots_c_pubkey_gen"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/wots.rs#L161-L185"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/hash.rs"
    blob: "12023b83558dad81d2de04f46b3ab829cfb35bd2"
    lines: "138-144"
    symbol: "Hasher::h2"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/hash.rs#L138-L144"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/hash.rs"
    blob: "12023b83558dad81d2de04f46b3ab829cfb35bd2"
    lines: "300-321"
    symbol: "merkle_root_and_path"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/hash.rs#L300-L321"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "148-154"
    symbol: "Structure::unbalanced"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L148-L154"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "505-524"
    symbol: "keygen_with_limit"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L505-L524"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "242-269"
    symbol: "ShrincsSigner::sign_message"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L242-L269"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2326-2382"
    symbol: "fxmss_node"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2326-L2382"
links:
  - type: "about"
    target: "COD-net-wallet-fxmss-node"
  - type: "about"
    target: "IMP-net-wallet"
  - type: "about"
    target: "SPC-fxmss"
  - type: "about"
    target: "COD-net-wallet-signer"
finding_type: "impl-bug"
claim: "Under the condition that a caller compiles bdk_shrincs at PIN-R1-net-wallet (shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab) in release mode (opt-level=2/3) or size-optimized LTO mode (opt-level=s/z with lto=true) and invokes keygen or stateful sign (early counters such as state_ctr=Some(0)) on a valid UXMSS depth-255 key (Structure::unbalanced(255), 256 leaves <= DEFAULT_MAX_LEAVES), recursive fxmss_node (crates/shrincs/src/fxmss.rs L17-56) descends 255-256 live stack frames whose per-frame size is inflated by LLVM inlining Hasher::h2 (400 B native / 288 B wasm32) or single-caller wots_c_pubkey_gen with its 512-byte tips array (688-704 B native / 576 B wasm32). Peak stack usage reaches 101.33 KiB native / 73.52 KiB wasm32 in default release and 177.11 KiB native / 146.22 KiB wasm32 in opt-level=s/z+LTO, causing fatal stack-overflow process aborts on constrained native threads (64-128 KiB, including musl Linux's 128 KiB default pthread stack) and RuntimeError: memory access out of bounds traps on custom 64-128 KiB WASM shadow stacks (while succeeding on Rust's default 1 MiB wasm32 shadow stack and 2 MiB std::thread stacks), contrary to bdk_shrincs's #![no_std] contract that every unbalanced depth up to 255 is valid and safe to compute."
targets: ["COD-net-wallet-fxmss-node", "IMP-net-wallet", "SPC-fxmss"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' No cryptographic security property (unforgeability, key secrecy, or one-time counter uniqueness) fails: ShrincsSigner::sign_message reserves the counter durably before calling sign_with_limit, so a crash burns a counter rather than reusing one. On default 1 MiB rust-lld wasm32 shadow stacks, 512 KiB macOS pthreads, 2 MiB Rust std::thread stacks, and 8 MiB main threads, UXMSS-255 succeeds without overflow. Severity is low rather than informational because this is a concrete, reproducible fatal runtime crash (SIGABRT stack overflow / WASM out-of-bounds trap) on spec-valid UXMSS-255 keys in realistic constrained deployments (musl 128 KiB pthreads under opt-level=s/z+LTO, 64-92 KiB worker/embedded threads under default cargo build --release, and 64-128 KiB custom WASM stacks), creating cross-environment interoperability failure and durable counter burn after FileStateStore::reserve when signing an imported UXMSS-255 key."
assumptions:
  - "Evaluated against PIN-R1-net-wallet (shrincsnet/bdk-dev 88a2202a87c4cce92db474c5c0c4997ada2d4cab) compiled with rustc 1.89.0 on aarch64-apple-darwin and wasm32-unknown-unknown (executed in Node.js v26.14.0 / V8)."
  - "Caller uses a valid high-depth unbalanced FXMSS key (e.g., Structure::unbalanced(255), accepted by DEFAULT_MAX_LEAVES = 65536 and tested in crates/shrincs/tests/upstream_vectors.rs L47). Shipped wallet examples use depth 8 or 16."
  - "Runtime executes on a constrained native thread stack (<= 92 KiB for default --release; <= 172 KiB such as musl Linux's 128 KiB default pthread stack for opt-level=s/z + lto=true) or a wasm32 build with a reduced -z stack-size (64-128 KiB). Default 1 MiB wasm32-unknown-unknown and 2 MiB Rust std::thread stacks do not overflow."
evidence: "Compiled unmodified bdk_shrincs (PIN-R1-net-wallet, verified blob SHAs) across 8 native aarch64-apple-darwin profiles and 7 wasm32-unknown-unknown profiles; inspected exact disassembly prologues (objdump -d and WASM bytecode Global/Code sections), measured exact 0xA5 stack-painted high-water marks for keygen(255), sign(255, 0), and sign(255, 255), and reproduced live SIGABRT stack overflows via std::thread::Builder::stack_size (calibrated via pthread_get_stacksize_np) and live V8 WebAssembly RuntimeError: memory access out of bounds traps via -C link-arg=-zstack-size=65536 and 131072. Full measurements are recorded in findings/FND-001739/evidence/stack_measurements.txt."
finder_confidence: 0.99
prior_art: "Checked CON-prior-art-optimised-implementation-todo (which scopes out performance/timing remarks on the Python reference, not compiled Rust stack-overflow crashes in deployed bdk_shrincs), all merged findings, coverage notes, graveyard records, and open PRs. COV-LSE-001200 and COV-LSE-001323 verified functional parity of wallet fxmss_node without measuring compiled stack frames; GRV-000327 raised a follow-up on debug_assert bounds in pub mod internals; open PR 2239 (TASK-003049) counts spec UXMSS recursion depth and sibling work. No finding or PR measures compiled frame sizes, LLVM inlining blowup of Hasher::h2 and wots_c_pubkey_gen, or native/WASM stack overflow thresholds on PIN-R1-net-wallet."
task: "TASK-003321"
lease: "LSE-002595"
follow_ups:
  - title: "Do AppliedPQC and yuvadm Rust crates suffer LTO inlining stack overflow in recursive fxmss_node on UXMSS-255?"
    question: "Like bdk_shrincs, both AppliedPQC/shrincs-rs (COD-apqc-fxmss) and yuvadm/shrincs (COD-yuvadm-tree-nodes, #![no_std]) implement SHRINCS stateful tree construction in Rust. Do either transcribe fxmss_node recursively, and under cargo build --release or opt-level=s/z with lto=true, does LLVM inline wots_c_pubkey_gen (512-byte tips buffer) or SHA-256 hash engines into 256 active frames and overflow 64-128 KiB native or WASM stacks?"
    why: "If other Tier-1/Tier-2 Rust signers share the same recursive transcription of SHRINCS.md fxmss_node, size-optimized LTO builds targeting WASM or embedded/musl environments will hit the same 7x-9x stack-frame blowup unless fxmss_node is made iterative."
    targets: ["COD-apqc-fxmss", "COD-yuvadm-tree-nodes", "IMP-impl-appliedpqc", "IMP-impl-yuvadm"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does ShrincsSigner enforce any FXMSS depth or recursion cap before FileStateStore::reserve burns counters on crash?"
    question: "In src/shrincs/signer.rs L242-269, ShrincsSigner::sign_message checks only leaf_count() <= max_leaves (which UXMSS-255 passes with 256 <= 65536) before calling FileStateStore::reserve and then bdk_shrincs::sign_with_limit. If an imported UXMSS-255 SecretKey is signed in a constrained thread or custom WASM build where early counters abort mid-sign, how many counters are durably burned before recursion depth shrinks below the stack limit, and can a signer recover without losing compact signatures?"
    why: "Store-then-sign prevents catastrophic counter reuse, but an unguarded crash loop after durable counter reservation silently destroys up to ~75-95 compact one-time leaves of an imported high-depth UXMSS key on constrained hosts."
    targets: ["COD-net-wallet-signer", "COD-net-wallet-file-state", "IMP-net-wallet"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# Recursive `fxmss_node` overflows 64–128 KiB stacks on UXMSS-255 due to LLVM inlining

## Direct answer to `TASK-003321`

- **On Rust's default `wasm32-unknown-unknown` build (1 MiB linear shadow stack, `--stack-first`) and standard desktop threads (2 MiB `std::thread`, 512 KiB macOS pthread, 8 MiB main thread): No.** Peak `wasm32` shadow-stack usage on `Structure::unbalanced(255)` is **32.35 KiB** (`dev`), **73.52 KiB** (`release`), **50.97 KiB** (`release` + LTO), and **145.86–146.22 KiB** (`opt-level = "s"/"z"` + LTO) — at most **14.3%** of the default 1 MiB shadow stack, and 256 nested Wasm calls execute cleanly in V8 without hitting the VM call-stack ceiling.
- **On small native threads (64–128 KiB, including `musl` Linux's 128 KiB default `pthread` stack) and reduced-stack WASM builds (`-z stack-size=65536` / `131072`): Yes — deterministic fatal stack overflow / WASM memory-out-of-bounds trap.** Crucially, **compiler optimization makes the overflow dramatically worse than debug builds**, because LLVM inlines `Hasher::h2` in standard `--release` and inlines `wots_c_pubkey_gen` (along with its 512-byte `tips` array) into every single recursive frame under size-optimized LTO (`opt-level = "s"` / `"z"`, `lto = true`, `codegen-units = 1`).

## Mechanism in `PIN-R1-net-wallet`

1. **Direct 256-deep recursion on UXMSS-255.** `crates/shrincs/src/lib.rs` declares `#![no_std]` (L30), documents `Structure::unbalanced(depth)` as valid for every `u8` depth (L148–154), and sets `DEFAULT_MAX_LEAVES = 65536` (L82), which `Structure::unbalanced(255)` (`leaf_count() == Some(256)`) passes by default. Both `keygen_with_limit` (L516–523) and `fxmss_sign` (`crates/shrincs/src/fxmss.rs` L87–99) call `fxmss_node` (`crates/shrincs/src/fxmss.rs` L17–56), which directly transcribes the recursive Python reference (`SHRINCS.md` L2326–2382). Unlike `crates/shrincs/src/stateless.rs`, which replaced recursive Merkle evaluation with iterative `merkle_root_and_path` (`crates/shrincs/src/hash.rs` L300–321), `fxmss_node` recurses down the unbalanced left spine `(0, 255) -> (0, 254) -> ... -> (0, 0)`, keeping **256 simultaneous stack frames** live in `keygen` and **255 simultaneous frames** live in `sign(..., Some(0))`.
2. **Release-mode frame inflation via `Hasher::h2` inlining (`opt-level = 2` / `3`).** Neither `Hasher::h2` (`crates/shrincs/src/hash.rs` L138–144) nor `wots::wots_c_pubkey_gen` (`crates/shrincs/src/wots.rs` L161–185) carries `#[inline(never)]`. Under standard `cargo build --release` (`opt-level = 3`) and `opt-level = 2`, LLVM inlines `Hasher::h2` directly into `fxmss_node`. Although `h2` runs only *after* both recursive calls return, its stack slots (`sha256::HashEngine` midstate/buffer state, by-value `HashEngine` move into `Hash::from_engine`, `Adrs`, and `sha256::Hash`) are allocated in `fxmss_node`'s prologue and held across all 255–256 nested frames. This doubles the native `aarch64` frame from **208 B** (`dev`) to **400 B** (`release`) and triples the `wasm32` shadow frame from **96 B** (`dev`) to **288 B** (`release`, 304 B in standalone rlib).
3. **Size-optimized LTO frame explosion via `wots_c_pubkey_gen` inlining (`opt-level = "s"` / `"z"` + `lto = true`).** `wots_c_pubkey_gen` allocates `let mut tips = [0u8; WOTS_C_CHAINS_SIZE]` (**512 bytes**, `crates/shrincs/src/wots.rs` L169) and is called from only one site in the entire crate (`fxmss.rs` L28). Without LTO, `pub mod internals` (`lib.rs` L49–54) keeps `wots_c_pubkey_gen` external, so `opt-level = "s"/"z"` leaves it out-of-line (**144 B** native / **64 B** `wasm32` per `fxmss_node` frame). When `lto = true` is enabled — the standard Rust/WASM size-optimization profile — `wots_c_pubkey_gen` becomes internal with a single call site, so LLVM unconditionally inlines it into `fxmss_node`. Every one of the 256 active recursive frames now reserves the 512-byte `tips` buffer on the stack even though only leaf frames ever touch it, exploding the frame size to **704 B / 688 B** on `aarch64` (**177.11 KiB / 173.48 KiB** total) and **576 B** on `wasm32` (**145.86 KiB / 146.22 KiB** total — an **8.4x** jump over non-LTO `opt-level = "s"`).

## Attribution

> `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `crates/shrincs/src/fxmss.rs` lines 16–101, `crates/shrincs/src/wots.rs` lines 161–185, `crates/shrincs/src/hash.rs` lines 138–144 and 300–321, `crates/shrincs/src/lib.rs` lines 148–154 and 505–524, and `src/shrincs/signer.rs` lines 242–269, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab. Licence not asserted by GitHub (`Cargo.toml` declares `MIT OR Apache-2.0`). Not copied into this repository.

> Quoted/referenced from `SHRINCS/shrincs-bip` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, `SHRINCS.md` lines 2326–2382, https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md. Licensed as stated in that document: `CC0-1.0 OR MIT`. Not copied into this repository.

## Empirical measurements

All runs used unmodified `bdk_shrincs` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab` (`rustc 1.89.0`, `seed = [0x42; 48]`, `Structure::unbalanced(255)`, `msg = b"hello"`, `ctx = b""`), with byte-exact `0xA5` stack-painting high-water marks (HWM) and disassembly prologues recorded in `findings/FND-001739/evidence/stack_measurements.txt`. For contrast, `sign(255, 255)` (whose siblings are all right-spine leaves, so `fxmss_node` has recursion depth 0) uses only **1.75–2.74 KiB** in all native release profiles.

### Native (`aarch64-apple-darwin`)

| Profile | `fxmss_node` frame | Inlined callee | `keygen(255)` HWM | `sign(255, 0)` HWM | Live thread overflow (actual OS stack via `pthread_get_stacksize_np`) |
|---|---:|---|---:|---:|---|
| `dev` (`opt-level=0`) | 208 B | none | 65,008 B (63.48 KiB) | 64,736 B (63.22 KiB) | **SIGABRT** at req 48 KiB (act 60 KiB); passes at req 49 KiB (act 76 KiB) |
| `release` (`opt-level=3`) | 400 B | `Hasher::h2` | 103,760 B (101.33 KiB) | 103,376 B (100.95 KiB) | **SIGABRT** at req 64–80 KiB (act 76–92 KiB); passes at req 81 KiB (act 108 KiB) |
| `release-2` (`opt-level=2`) | 400 B | `Hasher::h2` | 103,840 B (101.41 KiB) | 103,456 B (101.03 KiB) | **SIGABRT** at req 64 KiB (act 76 KiB) |
| `release-s` (`opt-level="s"`, no LTO) | 144 B | none | 38,560 B (37.66 KiB) | 38,592 B (37.69 KiB) | Passes at req 64 KiB (act 76 KiB) |
| `release-z` (`opt-level="z"`, no LTO) | 144 B | none | 39,128 B (38.21 KiB) | 38,840 B (37.93 KiB) | Passes at req 64 KiB (act 76 KiB) |
| `release-lto` (`opt-level=3`, LTO) | 304 B | `Hasher::h2` | 79,728 B (77.86 KiB) | 79,936 B (78.06 KiB) | **SIGABRT** at req 64 KiB (act 76 KiB); passes at req 65 KiB (act 92 KiB) |
| `release-s-lto` (`opt-level="s"`, LTO) | **704 B** | **`wots_c_pubkey_gen`** | **181,360 B (177.11 KiB)** | **181,088 B (176.84 KiB)** | **SIGABRT** at req 128–160 KiB (act 140–172 KiB); passes at req 161 KiB (act 188 KiB) |
| `release-z-lto` (`opt-level="z"`, LTO) | **688 B** | **`wots_c_pubkey_gen`** | **177,640 B (173.48 KiB)** | **177,080 B (172.93 KiB)** | **SIGABRT** at req 128–160 KiB (act 140–172 KiB); passes at req 161 KiB (act 188 KiB) |

### WebAssembly (`wasm32-unknown-unknown`, Node.js v26.14.0 / V8)

| Profile | `fxmss_node` shadow frame | `wots_c_pubkey_gen` | `keygen(255)` HWM | `keygen+sign(0)` HWM | Default 1 MiB stack | Custom `-zstack-size` |
|---|---:|---|---:|---:|---|---|
| `dev` | 96 B | 704 B (separate) | 33,124 B (32.35 KiB) | 33,092 B (32.32 KiB) | PASS | — |
| `release` | 288 B | 800 B (separate) | 75,232 B (73.47 KiB) | 75,280 B (73.52 KiB) | PASS | **TRAP** (`memory access out of bounds`) at 64 KiB |
| `release-lto` | 192 B | 928 B (separate) | 50,784 B (49.59 KiB) | 52,192 B (50.97 KiB) | PASS | — |
| `release-s-nolto` | 64 B | 576 B (separate) | 17,824 B (17.41 KiB) | — | PASS | — |
| `release-z-nolto` | 64 B | 576 B (separate) | 18,084 B (17.66 KiB) | — | PASS | — |
| `release-s` (`s` + LTO) | **576 B** | **INLINED** | **148,192 B (144.72 KiB)** | **149,360 B (145.86 KiB)** | PASS | **TRAP** (`memory access out of bounds`) at 64 KiB & 128 KiB |
| `release-z` (`z` + LTO) | **576 B** | **INLINED** | **148,560 B (145.08 KiB)** | **149,728 B (146.22 KiB)** | PASS | **TRAP** (`memory access out of bounds`) at 64 KiB & 128 KiB |

## Interaction with `ShrincsSigner` state persistence

In `src/shrincs/signer.rs` L242–269, `ShrincsSigner::sign_message` checks only `leaf_count() <= self.max_leaves` (which UXMSS-255 satisfies), then calls `store.reserve(&self.public_key, structure)` (durably incrementing and persisting the counter on disk in `FileStateStore`) *before* calling `bdk_shrincs::sign_with_limit`. If an imported UXMSS-255 key is signed on a constrained thread (e.g., a 128 KiB `musl` worker thread in a size-optimized LTO build, or a 64–92 KiB thread in default `--release`) or a reduced-stack WASM build, `fxmss_node` aborts/traps after the counter is persisted, burning one stateful leaf per failed attempt without producing a signature (preserving one-time key safety at the cost of DoS and leaf loss).

## Suggested resolution

Replace recursion in `fxmss_node` (`crates/shrincs/src/fxmss.rs` L17–56) with an iterative algorithm matching the crate's own iterative `merkle_root_and_path`:

1. **Unbalanced (`!tree_balanced`):** Any internal node `(0, node_height)` has right child leaf `(1, h - 1)` at every height `h` from `FXMSS_HEIGHT - tree_depth + 1` up to `node_height`, and a single bottom-left leaf `(0, FXMSS_HEIGHT - tree_depth)`. Computing the bottom-left leaf first and folding upward in a simple `for` loop uses **O(1) stack space (~2 KiB)** regardless of compiler flags or depth up to 255.
2. **Balanced (`tree_balanced`):** Use an explicit fixed-capacity iterative TreeHash stack of at most `BXMSS_MAX_DEPTH + 1 = 65` `(u8, Node)` entries (`~1.1 KiB`), eliminating recursion completely.
3. As a minimal interim mitigation if recursion is kept temporarily, mark `wots_c_pubkey_gen` and `Hasher::h2` with `#[inline(never)]`.
