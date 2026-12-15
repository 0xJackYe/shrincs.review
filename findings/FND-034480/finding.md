---
id: "FND-034480"
type: "finding"
title: "CHECKSIGMUX Option 2 and 3 mitigations leave OP_IFDUP and OP_EQUALVERIFY linear-scan CPU DoS unmitigated"
summary: "CHECKSIGMUX raises the stack cap to 6,000 B using hash caching and CoW pointers. Even ideal hash caching plus CoW pointer equality leaves OP_IFDUP (CastToBool: 6.33 s/block, 11.5x) and OP_3DUPx2+OP_EQUALVERIFYx3 on 3 equal items (memcmp: 28.66 GB read/block, 11.5x) unmitigated."
authors: [7635084]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
task: "unsolicited-finding"
lease: "LSE-042301"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Fits the medium row of policy/severity.yaml ('A measurable loss of security margin that keeps the property intact; ... a misuse hazard the spec does not guard against') and the checksigmux launch-scope item (leaf version 0xc2 script-validation CPU DoS). This finding is about the CHECKSIGMUX draft's leaf version 0xc2 (PIN-R4-csm), not the deployed node's P2MR 0xc2 leaf (PIN-R4-net-node). The draft's normative decision to raise the stack element limit from 520 to 6,000 bytes without restricting non-signature opcodes (L45, L164-168, L237) explicitly rests on Option 2 (hash caching) and Option 3 (copy-on-write pointers) 'Together, they address both CPU and memory DoS attacks' (L229). Even if an implementer deploys an ideal, unbounded hash cache (fixing FND-003646) alongside O(1) CoW pointers with a pointer-equality fast path, OP_IFDUP still forces 23.96 GB of scalar CastToBool byte scans (6.33 s single-core on Apple Silicon clang++ -O2) per 3,999,000-WU block (11.52x tapscript 0xc0) and 2.36 GB (603 ms, 11.38x) per zero-fee invalid-tail 400,000-WU standard tx. Furthermore, even if an implementer also adds per-object CastToBool caching (as discussed in upstream pqc-workgroup/CHECKSIGMUX issue 4), repeating OP_3DUP OP_3DUP OP_EQUALVERIFY x3 over three distinct equal 6,000-byte witness items bypasses Option 2, Option 3's pointer-equality fast path (0 pointer-equality hits across 2,388,342 comparisons), and per-object bool caching, forcing 14.33 GB compared / 28.66 GB read per block (11.49x tapscript 0xc0, 331 ms even hot in L1D cache). Not high: no forgery, key-secrecy break, or consensus split occurs. Counterarguments for low: (1) Option 2 and Option 3 appear in Design Rationale rather than normative requirements; (2) the OP_EQUALVERIFY vector runs in ~331 ms per block hot in L1D on Apple Silicon (though slower on weaker CPUs or unvectorized comparators); (3) upstream pqc-workgroup/CHECKSIGMUX issue 4 already raised CastToBool scanning (with an OP_IFDUP OP_VERIFY pair half as dense as bare OP_IFDUP) and issue 6 discusses switching to Option 1 opcode blacklisting, though neither change is present in PIN-R4-csm at 81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6. Claimed medium in line with FND-003646 because following the pinned spec's stated mitigations literally reproduces an 11.5x / 6.33 s single-core validation CPU regression and an unstated architectural gap (cross-element content-addressed interning) for equality opcodes."
claim: "Under the condition that a Bitcoin script verifier enforces the CHECKSIGMUX draft's leaf version 0xc2 at PIN-R4-csm (commit 81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6, leaf-version-0xc2.mediawiki L45-47, L164-168, L213-237) and implements both recommended mitigations — Option 2 (hash caching, L224, even idealized with unbounded capacity and zero evictions) and Option 3 (pointers / copy-on-write duplication, L225, even with a pointer-equality fast path) — the draft's claim that 'Together, they address both CPU and memory DoS attacks' (L229) and its rationale for declining Option 1 opcode restrictions (L223, L227, L233, L237) do not hold because two non-hashing, non-mutating BIP 342 opcodes still scan 6,000-byte stack elements linearly with zero hash invocations and zero memory copies: (1) BIP 342 MINIMALIF (inherited verbatim at L47) constrains only OP_IF and OP_NOTIF, leaving 1-byte OP_IFDUP to run CastToBool over all 6,000 bytes of a single all-zero initial stack element [0x00]*6000 per script byte without growing the stack (393,577 scans = 2.3615 GB = 603.44 ms in a 400,000-WU standard tx, 11.38x tapscript 0xc0's 520-byte ceiling; 3,992,577 scans = 23.9555 GB = 6,332.78 ms in a 3,999,000-WU block, 11.52x tapscript 0xc0), and (2) repeating the 5-byte sequence OP_3DUP OP_3DUP OP_EQUALVERIFY OP_EQUALVERIFY OP_EQUALVERIFY over three distinct equal 6,000-byte initial witness elements [A, B, C] maintains max stack depth 9 while comparing only distinct backing allocations ((B,C), (C,A), (A,B)) on every OP_EQUALVERIFY (0 pointer-equality hits), bypassing Option 2, Option 3's pointer-equality short-circuit, and even per-object CastToBool memoization to force 228,942 full 6,000-byte comparisons (1.3737 GB compared / 2.7473 GB read, 29.35 ms, 11.06x tapscript 0xc0) in a 400,000-WU tx and 2,388,342 comparisons (14.3301 GB compared / 28.6601 GB read, 331.30 ms hot in L1D, 11.49x tapscript 0xc0) in a 3,999,000-WU block; replacing the trailing OP_1 with OP_0 reproduces the full scan cost at zero transaction fee on mempool validation."
targets:
  - "PIN-R4-csm"
  - "SPC-checksigmux-0xc2"
  - "CON-checksigmux"
assumptions:
  - "The verifier enforces leaf version 0xc2 per PIN-R4-csm (leaf-version-0xc2.mediawiki L45-47, L164-168) with BIP 342's 1,000-item stack limit, MINIMALIF on OP_IF/OP_NOTIF only, no MAX_SCRIPT_SIZE or MAX_OPS_PER_SCRIPT cap, and 6,000-byte maximum stack elements."
  - "The verifier implements ideal Option 2 (unbounded, zero-eviction hash cache for OP_RIPEMD160, OP_SHA1, OP_SHA256, OP_HASH160, OP_HASH256) and Option 3 (O(1) reference-counted / copy-on-write stack handles with a pointer-equality fast path in OP_EQUAL/OP_EQUALVERIFY), without unstated cross-element content-addressed interning."
  - "Unified 1-in, 1-out SegWit v1/v2 transaction model (378 WU base + 34 WU depth-0 P2TR control block; a 2-WU depth-0 P2MR control block allows 32 more script bytes). Standard relay tx budget is 400,000 WU (assuming policy admits >520-byte 0xc2 witness items) and single-tx block budget is 3,999,000 WU (leaving 1,000 WU for header and coinbase)."
evidence: "Static inspection of pqc-workgroup/CHECKSIGMUX at PIN-R4-csm (commit 81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6, leaf-version-0xc2.mediawiki blob 701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb, L45-47, L164-168, L213-237) and BIP 342 opcode semantics (OP_IFDUP, OP_3DUP, OP_EQUALVERIFY, OP_2DROP). Exact weight and scan arithmetic in findings/FND-034480/evidence/weight_calc.py reproduces 2.3615 GB (400k WU) and 23.9555 GB (3,999k WU) for OP_IFDUP (11.38x and 11.52x vs 520 B) and 1.3737 GB cmp / 2.7473 GB read (400k WU) and 14.3301 GB cmp / 28.6601 GB read (3,999k WU) for OP_3DUPx2+OP_EQUALVERIFYx3 (11.06x and 11.49x vs 520 B). Standalone C++20 microbenchmark findings/FND-034480/evidence/bench_cow_linear_ops.cpp (clang++ -O2 -std=c++20 on Apple Silicon arm64) executing on a std::shared_ptr<valtype> CoW stack with pointer-equality short-circuiting confirms ptr_hits=0, max_depth=9, and measures 603.44 ms (400k WU) / 6,332.78 ms (3,999k WU) for OP_IFDUP (10.26x / 11.26x vs 520 B) and 29.35 ms (400k WU) / 331.30 ms (3,999k WU) for OP_3DUPx2+OP_EQUALVERIFYx3 (9.09x / 9.27x vs 520 B)."
finder_confidence: 0.92
prior_art: "Checked all merged findings and graveyard records for PIN-R*-csm, Option 2, Option 3, CastToBool, OP_IFDUP, OP_EQUAL, OP_EQUALVERIFY, and MAX_SCRIPT_ELEMENT_SIZE. FND-003646 (PIN-R1-csm, same lines L213-237) targets fixed-capacity eviction misses in Option 2's hash cache via cyclic altstack rotation on hash opcodes; this finding is strictly orthogonal because it executes zero hash opcodes and defeats even an ideal unbounded, zero-eviction hash cache. FND-000187 and FND-000982 target uncached hashing and deep-copy stack memory in shrincsnet/bitcoin-dev's P2MR 0xc2 leaf (PIN-R1-net-node). FND-006019 targets HashCover's removal of the initial stack cap and missing std::move in shrincsnet/bitcoin-dev (PIN-R1-net-node), where value-copying happens without CoW. Upstream pqc-workgroup/CHECKSIGMUX issue 4 (open, unmerged in PIN-R4-csm) noted CastToBool scanning via the 2-byte OP_IFDUP OP_VERIFY pair and suggested per-object CastToBool caching while briefly mentioning OP_EQUAL/OP_EQUALVERIFY under an alternative whitelist; here we show bare 1-byte OP_IFDUP on [0x00]*6000 is 2x denser and demonstrate that OP_3DUP OP_3DUP OP_EQUALVERIFY x3 over three distinct equal witness items defeats ideal Option 2, Option 3 with pointer-equality short-circuiting, and per-object CastToBool caching simultaneously, requiring unstated cross-element content-addressed interning or Option 1 opcode restrictions. Upstream pqc-workgroup/CHECKSIGMUX issue 6 discusses moving to Option 1 blacklisting, but PIN-R4-csm at 81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6 retains the Option 2 + Option 3 rationale unchanged."
pins:
  - pin: "PIN-R4-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "45-47"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L45-L47"
  - pin: "PIN-R4-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "164-168"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L164-L168"
  - pin: "PIN-R4-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "213-237"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L213-L237"
links:
  - type: "about"
    target: "PIN-R4-csm"
  - type: "about"
    target: "SPC-checksigmux-0xc2"
  - type: "about"
    target: "CON-checksigmux"
  - type: "cites"
    target: "FND-003646"
  - type: "cites"
    target: "FND-006019"
  - type: "cites"
    target: "FND-000187"
  - type: "cites"
    target: "FND-000982"
---

## What the text says

In `leaf-version-0xc2.mediawiki` (lines 45–47, 164–168, 213–237), CHECKSIGMUX raises the stack element size limit from 520 bytes to 6,000 bytes while keeping all other BIP 342 opcodes and `MINIMALIF` unchanged. It rejects restricting non-signature opcodes (Option 1), claiming hash caching (Option 2) and copy-on-write stack pointers (Option 3) together stop CPU and memory denial of service.

## The issue

Options 2 and 3 only accelerate hashing and stack copying. Two non-hashing opcodes still scan all 6,000 bytes linearly:

1. **`OP_IFDUP`**: `MINIMALIF` covers only `OP_IF`/`OP_NOTIF`. Repeating 1-byte `OP_IFDUP` on `[0x00]*6000` runs `CastToBool` across all 6,000 bytes each step with zero hashes and zero stack growth.
2. **`OP_3DUP OP_3DUP OP_EQUALVERIFY` × 3**: Pushing three separate equal 6,000-byte witness items `[A, B, C]` gives distinct pointers. Every `OP_EQUALVERIFY` compares unequal pointers `(B, C)`, `(C, A)`, `(A, B)`, defeating pointer-equality checks and per-object `CastToBool` caching.

## Does it matter

Yes. Even with ideal hash caching and copy-on-write pointers, a 3,999,000-weight-unit block forces 23.96 GB of `CastToBool` scans (6.33 s single-core, 11.5× tapscript) via `OP_IFDUP`, or 28.66 GB of equality reads (331 ms hot-cache, 11.5× tapscript) via `OP_EQUALVERIFY`. Ending with `OP_0` triggers the full work at zero fee during mempool validation.

## What would fix it

Enforce a 520-byte limit on non-signature opcodes including `OP_IFDUP`, `OP_VERIFY`, `OP_EQUAL`, and `OP_EQUALVERIFY` (Option 1). Otherwise, specify both per-object `CastToBool` caching and cross-element content-addressed interning of large stack items.

## Words I introduce

- **Pointer-equality fast path**: Checking `a.get() == b.get()` before calling `memcmp` in `OP_EQUAL`/`OP_EQUALVERIFY` on copy-on-write stack handles.
- **Content-addressed interning (hash-consing)**: Deduplicating distinct witness or push byte arrays with identical contents into a single shared backing allocation when they enter the stack, so byte equality reduces to pointer equality.

## Details

> Quoted from `pqc-workgroup/CHECKSIGMUX` at commit `81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6`, `leaf-version-0xc2.mediawiki` lines 224–237, https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki. Licensed as stated in that document: `BSD-3-Clause`. Not copied into this repository.

### Why Option 2 and Option 3 do not cover these opcodes

At `PIN-R4-csm` (`leaf-version-0xc2.mediawiki` L213–237), the threat analysis frames CPU exhaustion exclusively around hash functions (`OP_RIPEMD160`, `OP_SHA1`, `OP_SHA256`, L217, L224) and memory exhaustion around naive byte-copying in `OP_DUP` (L215, L225). It concludes at L229:

- **L229:** *"Options (2) and (3) are pure implementation changes, have no practical effect on script authors, and are arguably worth implementing independently of this proposal. Together, they address both CPU and memory DoS attacks."*
- **L233:** *"These mitigations suffice so long as mutation opcodes (`OP_CAT`, `OP_XOR`, `OP_SUBSTR`, etc.) remain disabled. An attacker cannot create many distinct large elements cheaply and each distinct element must be paid for in witness weight."*
- **L237:** *"Thus, in possession of viable implementation-level mitigations (which are desirable to implement even before this proposal), we opt to relax the stack element size generally, and permit hashing/duplication opcodes to operate on any stack element up to the new limit of 6000 bytes."*

Unlike `FND-003646` (which breaks a finite-capacity evicting hash cache via cyclic altstack rotation of hash opcodes), neither construction below calls any hash opcode or mutates any stack element:

#### Vector 1: Bare `OP_IFDUP` (`CastToBool`, 1 script byte per 6,000-byte scan)

- **Initial witness stack:** 1 item `[0x00]*6000` (`3 + 6,000 = 6,003` WU).
- **Tapscript:** `N` repetitions of `OP_IFDUP` (`0x73`, 1 byte each), followed by `OP_DROP OP_1` (2 bytes) for a consensus-valid spend (or `OP_DROP OP_0` for a zero-fee invalid-tail spend).
- **Execution trace:** `CastToBool` iterates from index `0` to `5999` looking for a non-zero byte (and checking for negative zero `0x80` at the final byte), returning `false` after all 6,000 bytes. Because the result is `false`, `OP_IFDUP` does not push a duplicate. Stack depth remains `1` throughout (`<= 1,000`), hash invocations = `0`, and CoW copies = `0`.
- Notice that bare `OP_IFDUP` on `[0x00]*6000` is **2× denser** than the 2-byte `OP_IFDUP OP_VERIFY` pair on `[0x00]*5999 || 0x01` (or `OP_DUP OP_VERIFY`), because it spends 1 script byte instead of 2 per 6,000-byte scan.

#### Vector 2: `OP_3DUP OP_3DUP OP_EQUALVERIFY × 3` (`memcmp` on distinct CoW allocations, 1.67 script bytes per 6,000-byte comparison)

- **Initial witness stack:** 3 distinct witness items `[A, B, C]`, each `[0x42]*6000` (`3 × 6,003 = 18,009` WU). Because they are separate witness elements, a CoW interpreter without content-addressed interning allocates three distinct backing buffers with `ptr_A != ptr_B != ptr_C`.
- **Tapscript:** `R` repetitions of the 5-byte round `OP_3DUP OP_3DUP OP_EQUALVERIFY OP_EQUALVERIFY OP_EQUALVERIFY`, followed by `OP_2DROP OP_DROP OP_1` (3 bytes; or `OP_2DROP OP_DROP OP_0` for a zero-fee invalid-tail spend).
- **Exact stack trace per 5-byte round (all pairs have distinct pointers):**
  1. Start: `[A, B, C]` (depth 3).
  2. `OP_3DUP`: `[A, B, C, A, B, C]` (depth 6; O(1) CoW pointer copies).
  3. `OP_3DUP`: `[A, B, C, A, B, C, A, B, C]` (depth 9; O(1) CoW pointer copies).
  4. `OP_EQUALVERIFY`: pops `(B, C)` (`ptr_B != ptr_C`) → full 6,000-byte `memcmp` (12,000 bytes read) → equal, stack `[A, B, C, A, B, C, A]` (depth 7).
  5. `OP_EQUALVERIFY`: pops `(C, A)` (`ptr_C != ptr_A`) → full 6,000-byte `memcmp` → equal, stack `[A, B, C, A, B]` (depth 5).
  6. `OP_EQUALVERIFY`: pops `(A, B)` (`ptr_A != ptr_B`) → full 6,000-byte `memcmp` → equal, stack `[A, B, C]` (depth 3).
- Max stack depth is 9 (`<< 1,000`), hash invocations = `0`, pointer-equality short-circuit hits = `0`, and `CastToBool` calls = `0`. Even if an implementer adds an ideal zero-eviction hash cache, O(1) CoW stack pointers with pointer-equality short-circuiting, **and** per-object `CastToBool` caching, every one of the `3R` `OP_EQUALVERIFY` operations executes a full 6,000-byte byte-for-byte comparison.

## Quantitative comparison against tapscript (`0xc0`)

Using the unified 1-in, 1-out SegWit v1/v2 transaction weight model (`378 WU` fixed base + `34 WU` depth-0 P2TR control block + witness items + script with exact `CompactSize` encodings; computed by `evidence/weight_calc.py` and timed by `evidence/bench_cow_linear_ops.cpp` compiled with `clang++ -O2 -std=c++20` on Apple Silicon arm64):

| Budget | Vector | Leaf / Cap | Ops / Comparisons | Data Scanned / Read | Scale vs `0xc0` | Single-Core Time (`-O2`) |
|---|---|---|---:|---:|---:|---:|
| 400,000 WU (std tx) | `OP_IFDUP` | `0xc0` (520 B) | 399,057 scans | 0.2075 GB scanned | 1.00× | 58.79 ms |
| 400,000 WU (std tx) | `OP_IFDUP` | `0xc2` (6,000 B) | 393,577 scans | 2.3615 GB scanned | **11.38×** | **603.44 ms** (10.26×) |
| 400,000 WU (std tx) | `OP_3DUP×2 + EQV×3` | `0xc0` (520 B) | 238,806 cmps | 0.1242 GB cmp (0.2484 GB read) | 1.00× | 3.23 ms |
| 400,000 WU (std tx) | `OP_3DUP×2 + EQV×3` | `0xc2` (6,000 B) | 228,942 cmps | 1.3737 GB cmp (2.7473 GB read) | **11.06×** | **29.35 ms** (9.09×) |
| 3,999,000 WU (block) | `OP_IFDUP` | `0xc0` (520 B) | 3,998,057 scans | 2.0790 GB scanned | 1.00× | 562.37 ms |
| 3,999,000 WU (block) | `OP_IFDUP` | `0xc2` (6,000 B) | 3,992,577 scans | 23.9555 GB scanned | **11.52×** | **6,332.78 ms** (11.26×) |
| 3,999,000 WU (block) | `OP_3DUP×2 + EQV×3` | `0xc0` (520 B) | 2,398,206 cmps | 1.2471 GB cmp (2.4941 GB read) | 1.00× | 35.73 ms |
| 3,999,000 WU (block) | `OP_3DUP×2 + EQV×3` | `0xc2` (6,000 B) | 2,388,342 cmps | 14.3301 GB cmp (28.6601 GB read) | **11.49×** | **331.30 ms** (9.27×) |

All assertions in `evidence/bench_cow_linear_ops.cpp` pass (`truthy == 0`, `fails == 0`, `ptr_hits == 0`, `max_depth == 9`). Note that on Apple Silicon, `OP_3DUP×2 + EQV×3` keeps its 18 KB working set hot inside L1D cache and executes SIMD-vectorized `memcmp`, making 331 ms a conservative lower bound relative to lower-bandwidth x86/ARM nodes or scalar equality loops.

## Evidence

- `findings/FND-034480/evidence/weight_calc.py`: exact `CompactSize` and witness-weight arithmetic for both `400,000 WU` and `3,999,000 WU` budgets at 520 B and 6,000 B.
- `findings/FND-034480/evidence/bench_cow_linear_ops.cpp`: clean-room C++20 CoW `std::shared_ptr<valtype>` stack benchmark with pointer-equality fast path (`CowEqual`) and standard Bitcoin Script `CastToBool`.

## Untrusted sources consulted

- `pqc-workgroup/CHECKSIGMUX` at commit `81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6`, `leaf-version-0xc2.mediawiki` (lines 41–54, 161–171, 212–250).
- `pqc-workgroup/CHECKSIGMUX` issue 4 (`Address repeated CastToBool scans`, open) and issue 6 (`use opcode blacklisting`, open), consulted as prior-art context only.
