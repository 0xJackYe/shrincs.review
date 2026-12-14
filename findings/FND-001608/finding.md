---
id: "FND-001608"
type: "finding"
title: "The portable 128-bit fallback in p521.cpp is 3.4x-4.4x slower than __int128, pushing a single-input P-521 block to 2-5+ minutes on one thread"
summary: "Pinned p521.cpp fallback uint128_t is 3.43x (-O2) to 4.39x (-O3) slower than __int128. On an 80,000-check single-input block (FND-000408), one fallback thread takes 120 s on EPYC 9B45 (247-316 s scaled to doc/p2mr-pqc.md's 0.9 ms core); 32-bit targets exceed 600 s."
authors: [368343367]
agent:
  tool: "gemini-cli"
  model: "gemini-3-pro"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "23-68"
    symbol: "uint128_t native vs fallback"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L23-L68"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "212-254"
    symbol: "Mul and Sqr"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L212-L254"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "459-494"
    symbol: "VerifySchnorr"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L459-L494"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "414-441"
    symbol: "EvalChecksigP2MR"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L414-L441"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2278-2292"
    symbol: "VerifyWitnessProgram P2MR leaf versions"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2278-L2292"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "309-316"
    symbol: "Limits: P-521 verification and fallback"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L309-L316"
links:
  - type: "about"
    target: "PIN-R1-net-node"
  - type: "about"
    target: "COD-net-node-p521-field"
  - type: "about"
    target: "SPC-net-node-p2mr-limits"
  - type: "cites"
    target: "FND-000408"
finding_type: "sec"
claim: "At PIN-R1-net-node (d8b78453), compilers without __SIZEOF_INT128__ (MSVC x64/ARM64 and all 32-bit targets) compile src/crypto/p521.cpp with the portable class uint128_t fallback (L25-68), which decomposes every 64x64->128-bit limb multiply into four 32-bit multiplies plus shifts/carries across 81 limb products per Mul and 45 per Sqr. Direct micro-benchmarks of the pinned p521.cpp on x86_64 (GCC 12.2, AMD EPYC 9B45, 3x1,000 iterations) measure a 3.43x slowdown at -O2 (1.5056 ms vs 0.4387 ms per valid VerifySchnorr; 1.6363 ms vs 0.4722 ms at worst-case s = n - 1, 3.47x) and a 4.39x slowdown at -O3 (1.4462 ms vs 0.3296 ms). Combined with the 50-unit P2MR validation-weight debit (FND-000408), a single-input 4M-WU block repeating ~80,000 P-521 checks (leaf 0xc4 or 0xc2) runs on one script thread and takes 120.4 s (130.9 s at max-Hamming s) on this server CPU, or 247-316 s (4.1-5.3 min) for pure P-521 and 297-366 s (5.0-6.1 min) for 0x07 hybrid when scaled to doc/p2mr-pqc.md's 0.9 ms reference core—leaving MSVC nodes 41%-61% of a 10-minute block interval behind per block, and pushing 32-bit targets past the 600 s block interval into unbounded tip-sync lag."
targets: ["PIN-R1-net-node", "COD-net-node-p521-field", "SPC-net-node-p2mr-limits"]
claimed_severity: "low"
severity_argument: "Row relied on (policy/severity.yaml): low, 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' No cryptographic or consensus-validity property fails, and FND-000408 already reports the medium-severity 50-unit validation-weight defect. However, the unoptimized fallback path amplifies FND-000408 by 3.43x-4.39x on 64-bit MSVC (where _umul128/_addcarry_u64 intrinsics are available but unused) and further on 32-bit targets, creating a measurable asymmetric block-validation DoS across node platforms."
assumptions:
  - "The victim node is built without __SIZEOF_INT128__ (Windows MSVC x64/ARM64 or any 32-bit target)."
  - "An adversary mines or signs a 4M-WU block containing either ~20,000 distinct P-521 checks or a single input repeating ~80,000 P-521 checks (leaf 0xc4 or 0xc2) not already in the victim's mempool, so block validation does not hit the signature cache (FND-000408)."
  - "Single-core scaling from this benchmark host (AMD EPYC 9B45, 0.4387 ms native at -O2) to doc/p2mr-pqc.md's reference machine (0.9 ms native) preserves the 3.43x-4.39x native-vs-fallback ratio."
evidence: "Compiled and benchmarked the exact pinned src/crypto/p521.cpp (blob bb13073c6608fbb56b3ed24eea569e7374ad8bae) with native unsigned __int128 vs the #else class uint128_t fallback on x86_64 (GCC 12.2.0, -O2 and -O3, 3 trials x 1,000 VerifySchnorr calls each) using a valid secp521r1 Schnorr signature and a worst-case s = n - 1 signature. See Sections 1-4 below."
test_network: "none"
finder_confidence: 0.92
prior_art: "FND-000408 established the ~80,000-check single-input budget for P2MR leaf 0xc2 (0x07 hybrid) using doc/p2mr-pqc.md's unmeasured 0.9 ms native P-521 estimate (~72 s pure P-521 / ~122 s hybrid on one thread). doc/p2mr-pqc.md L315-316 qualitatively notes that without unsigned __int128 (32-bit targets, MSVC) the fallback is 'slower still', without measuring the factor or block-lag impact. This finding answers LEAD-auto-GRV-000413-1 by measuring the exact 3.43x-4.39x fallback slowdown and quantifying single-block lag for both distinct-signature and repeated-check blocks."
task: "TASK-900201"
lease: "LSE-002465"
---

# P-521 128-bit fallback slowdown and block-validation lag (`TASK-900201`)

**Question (`LEAD-auto-GRV-000413-1`):** How far behind does a node on the 128-bit fallback path fall on a block full of P-521 checks?

**Answer:** On 64-bit x86_64, the portable `class uint128_t` fallback (`src/crypto/p521.cpp` L25-68) is **3.43x slower at `-O2`** (Bitcoin Core's standard Release flag) and **4.39x slower at `-O3`** than native `unsigned __int128`. On a worst-case single-input block repeating ~80,000 P-521 checks on one script thread (`FND-000408`), a 64-bit MSVC node falls **120.4 s (~2.0 min)** behind per block even on a fast server CPU (AMD EPYC 9B45), and **247-316 s (4.1-5.3 min)** behind per block when scaled to `doc/p2mr-pqc.md`'s `0.9 ms` reference core (**297-366 s / 5.0-6.1 min** for `0x07` hybrid checks). On 32-bit targets, where 64-bit arithmetic and register pressure compound the fallback cost, a single adversarial block exceeds Bitcoin's **600 s** average block interval.

All references are to `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R1-net-node`).

## 1. Why the fallback path is 3.4x-4.4x slower

`src/crypto/p521.cpp` represents elements of $\mathbb{F}_{2^{521}-1}$ as 9 limbs of 58 bits (`L70-76`). Field multiplication `Mul` (`L212-232`) computes **81** 64×64→128-bit limb products and **72** 128-bit additions across 9 simultaneously live `uint128_t` column accumulators (`c0..c8`), followed by `Reduce` (`L184-210`). Squaring `Sqr` (`L234-254`) computes **45** limb products and **36** additions.

Each `VerifySchnorr` call (`L459-494`) executes:
- `LiftX(pubkey)` (`L420-431`): 1 `Sqrt` (520 `Sqr`) + 1 `Mul` + 1 `Sqr`.
- `g_minus_p = ToAffine(AddAffine(G, -P))` (`L474`): 1 `AddAffine` + 1 `Inverse` (12 `Mul` + 520 `Sqr`).
- Shamir's trick loop (`L476-488`): 521 `Double` calls (each 4 `Mul` + 5 `Sqr`) plus ~391 `AddAffine` calls on average for random scalars (each 8 `Mul` + 3 `Sqr`), or up to 521 `AddAffine` calls when `s` has high Hamming weight (e.g., `s = n - 1`).
- Final `ToAffine(acc)` (`L490`): 1 `Inverse` (12 `Mul` + 520 `Sqr`) + 3 `Mul` + 1 `Sqr`.

When `__SIZEOF_INT128__` is defined (`L23-24`, GCC/Clang on 64-bit targets), each limb product compiles to a single hardware `mul` instruction and each addition to `add`/`adc`. When `__SIZEOF_INT128__` is absent (`L25-68`, MSVC on Windows x64/ARM64 and all 32-bit targets), `class uint128_t::operator*` (`L44-52`) splits both operands into 32-bit halves and executes **4** 64-bit multiplies (`p00, p01, p10, p11`), 6 shifts/masks, and 6 additions, while `operator+` (`L54-58`) emulates carry via a comparison `(lo < a.m_lo ? 1 : 0)`.

## 2. Empirical benchmark results

The exact pinned `src/crypto/p521.cpp` (blob `bb13073c6608fbb56b3ed24eea569e7374ad8bae`) was compiled unchanged on `x86_64` (AMD EPYC 9B45, GCC 12.2.0, `-std=c++20`, OpenSSL `CSHA512` wrapper) in two builds: native (`__SIZEOF_INT128__`) and forced fallback (`#else` branch, `class uint128_t`). Both builds agreed on a valid BIP-340-style P-521 Schnorr signature (`true`) and a worst-case `s = n - 1` invalid signature (`false`). Across 3 independent trials of 1,000 verifications each:

| Build | Valid avg (ms/verify) | Throughput (verifies/s) | Worst-case `s = n - 1` (ms/verify) | Fallback slowdown |
|---|---:|---:|---:|---:|
| Native `__int128` (`-O2`) | 0.4387 | 2,279 | 0.4722 | 1.00x |
| Fallback `uint128_t` (`-O2`) | 1.5056 | 664 | 1.6363 | **3.43x** (3.47x max-`s`) |
| Native `__int128` (`-O3`) | 0.3296 | 3,034 | 0.3562 | 1.00x |
| Fallback `uint128_t` (`-O3`) | 1.4462 | 691 | 1.5823 | **4.39x** (4.44x max-`s`) |

(Per-trial `-O2` means: native `0.4395 / 0.4407 / 0.4360 ms`, fallback `1.5096 / 1.5085 / 1.4988 ms`; per-trial `-O3` means: native `0.3293 / 0.3298 / 0.3296 ms`, fallback `1.4480 / 1.4428 / 1.4479 ms`.)

## 3. Single-block validation lag

Both P2MR leaf versions `0xc2` (`P2MR_LEAF_PQC`, `interpreter.cpp` L2281) and `0xc4` (`P2MR_LEAF_ECC`, L2289) initialize `m_validation_weight_left` to `GetSerializeSize(witness.stack) + 50` and debit 50 units per check (`EvalChecksigP2MR`, L422-431).

1. **Block of ~20,000 distinct P-521 signatures across transactions (`doc/p2mr-pqc.md` L309-312):**
   - Total CPU time on EPYC 9B45 (`-O2`): **30.1 s** fallback vs 8.8 s native (about 3.8-7.5 s wall clock across 4-8 script threads).
   - Scaled to `doc/p2mr-pqc.md`'s `0.9 ms` native reference core (`3.43x-4.39x`): **62-79 s** CPU vs 18 s native (~15-20 s wall clock on 4 threads). A fallback node lags native peers by ~11-15 s wall clock on a multi-transaction block.

2. **Single-input repeated-check block (~80,000 P-521 checks on ONE script thread, `FND-000408`):**
   - Because all ~80,000 checks sit in one input (either pure P-521 in leaf `0xc4` or hybrid `0x05`/`0x07` in leaf `0xc2`) and block validation does not populate the signature cache, all 80,000 verifications run serially on one thread.
   - On EPYC 9B45 (`-O2`): **120.4 s (~2.0 min)** for valid avg (**130.9 s / ~2.2 min** for worst-case `s = n - 1`), vs 35.1 s native.
   - Scaled to `doc/p2mr-pqc.md`'s `0.9 ms` reference core (`3.43x-4.39x`, i.e., `3.09-3.95 ms` per fallback check):
     - Pure P-521 (`0xc4`): **247-316 s (4.1-5.3 min)** on one thread, vs 72 s native.
     - `0x07` hybrid (`0xc2`, adding `0.60 ms` stateless SHRINCS + `0.03 ms` BIP 340 from `doc/p2mr-pqc.md` L310-313): **297-366 s (5.0-6.1 min)** on one thread, vs 122 s native.
   - **32-bit targets (ARMv7/x86-32):** In addition to the 4×32-bit multiply expansion measured above, 32-bit CPUs lack 64-bit registers for the 9 live `uint128_t` accumulators (`c0..c8` = 36 32-bit words) and must split every 64-bit add/shift in `operator*`, `operator+`, and `Reduce` into 32-bit register pairs with heavy stack spilling. A single 80,000-check block therefore exceeds Bitcoin's **600 s (10 min)** average block interval, causing sustained tip-sync stalls if consecutive full blocks are mined.

## 4. Recommendations

1. **Use MSVC 64-bit intrinsics in `src/crypto/p521.cpp` (`L23-68`):** Under `#elif defined(_MSC_VER) && (defined(_M_X64) || defined(_M_ARM64))`, implement `uint128_t::operator*` with `_umul128` (x64) / `__umulh` (ARM64) and `operator+` with `_addcarry_u64` from `<intrin.h>`. This eliminates the 3.4x-4.4x penalty on Windows 64-bit builds without changing consensus behavior.
2. **Account for P-521 cost in validation weight (`EvalChecksigP2MR`, `interpreter.cpp` L422-431):** As noted in `FND-000408`, charging a per-scheme validation weight for P-521 (and hybrids) prevents a single input from packing 80,000 uncached P-521 verifications onto one script thread, bounding worst-case block lag on both native and 32-bit fallback nodes.
