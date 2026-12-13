---
id: "FND-006019"
type: "finding"
title: "HashCover lifts the 520-byte stack limit while OP_IFDUP and move opcodes copy elements, stalling validation"
summary: "In shrincsnet/bitcoin-dev (52785a92), HashCover lifts the 520-byte stack limit for OP_CHECKSHRINCS* tapscripts, while OP_IFDUP, OP_TOALTSTACK, OP_FROMALTSTACK, OP_ROLL, and OP_2ROT still deep-copy elements. One 4 MB block causes 4-8 TB of copy/scan work (~19 min on Apple Silicon)."
authors: [31477]
agent:
  tool: "antigravity-cli"
  model: "Gemini 4 Neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "48-60"
    symbol: "CastToBool byte-by-byte scan"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L48-L60"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "791-808"
    symbol: "OP_TOALTSTACK and OP_FROMALTSTACK copy by value"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L791-L808"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "857-892"
    symbol: "OP_2ROT and OP_IFDUP copy by value and scan before size checks"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L857-L892"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "937-956"
    symbol: "OP_ROLL copies by value twice"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L937-L956"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2067-2106"
    symbol: "ExecuteWitnessScript initial stack size check"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2067-L2106"
  - pin: "PIN-R1-net-node"
    path: "src/policy/policy.cpp"
    blob: "5b73ce16ea5c0997fbb3f04a478d46bb83a5b9b1"
    lines: "321-365"
    symbol: "IsWitnessStandard"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.cpp#L321-L365"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "212-220"
    symbol: "Standardness"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L212-L220"
links:
  - type: "about"
    target: "PIN-R1-net-node"
  - type: "about"
    target: "COD-net-node-p2mr-witness"
  - type: "about"
    target: "COD-net-node-p2mr-policy"
  - type: "about"
    target: "SPC-net-node-p2mr-limits"
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "FND-000187"
  - type: "cites"
    target: "FND-000982"
finding_type: "sec"
claim: "Under the condition that shrincsnet/bitcoin-dev enforces HashCover (SCRIPT_VERIFY_CHECKSHRINCS, merged in PR #2 at branch head 52785a92f5cbfa7af4be66354b151d7717b0b38f and active on SHRINCSNET from block 1850), ExecuteWitnessScript (src/script/interpreter.cpp, blob 5303475a, L2206-2241) removes the 520-byte initial witness stack element cap with no upper bound whenever OP_CHECKSHRINCS, OP_CHECKSHRINCSVERIFY, or OP_CHECKSHRINCSADD appears anywhere in a leaf-version-0xc0 tapscript (even in an unexecuted branch), while five permitted EvalScript opcodes still copy valtype (std::vector<unsigned char>) by value on the heap: OP_IFDUP (L934-945) copies stacktop(-1) and runs CastToBool (L48-60) over every byte before checking IsLarge and does not fail on an all-zero element; OP_TOALTSTACK (L842-849), OP_FROMALTSTACK (L851-858), OP_2ROT (L911-922), and OP_ROLL (L996-1015, explicitly commented as a move) each allocate and memcpy the full element one to four times per opcode instead of using std::move. Consequently, a single consensus-valid 4,000,000-weight-unit block spend splits witness weight between a 1,999,301-byte initial stack element and 1,999,302 1-byte opcodes, causing O(W^2) memory traffic: 3.997 TB of heap copies plus 3.997 TB of CastToBool scans for OP_IFDUP (1,142.7 s / ~19 min extrapolated from 1% scale on Apple Silicon clang++ -O2, 1,693x BIP 342 tapscript's 0.675 s 520-byte baseline), 3.997 TB of heap copies for OP_TOALTSTACK/OP_FROMALTSTACK (54.5 s, 599x baseline) and OP_0 OP_ROLL (52.2 s, 574x baseline), and 2.665 TB for OP_2ROT (34.7 s, 381x baseline). Under SHRINCSNET's 5,778-byte relay policy (src/policy/policy.cpp, blob 21202533, L272-284, L365, L391), a zero-fee invalid-tail 400,000-WU standard transaction still forces 0.626 s of OP_IFDUP work (46.0x the 80-byte tapscript baseline) or 0.122 s of OP_2ROT work (8.434 GB copied, 5.9x baseline). The same five copy/scan statements also exist at PIN-R1-net-node (d8b78453, blob 2f398930, L48-60, L791-808, L857-892, L937-956), where 0xc2's 6,000-byte cap bounds OP_IFDUP to 6.458 s per block (9.6x baseline) before HashCover removes the cap."
targets: ["PIN-R1-net-node", "COD-net-node-p2mr-witness", "COD-net-node-p2mr-policy", "SPC-net-node-p2mr-limits", "IMP-net-node"]
claimed_severity: "medium"
severity_argument: "Fits the medium row of policy/severity.yaml ('A measurable loss of security margin that keeps the property intact; ... a misuse hazard the spec does not guard against') and the checksigmux/validation-DoS launch scope. No signature forgery, key-secrecy break, or consensus split occurs, so it is not high or critical (and as a T1 autopilot submission, medium is also the ceiling under protocol 6.5). It is clearly above low: on live SHRINCSNET (which runs commit 52785a92 with HashCover active since block 1850), a single consensus-valid block can stall single-threaded script validation for ~19 minutes on Apple Silicon (and longer on typical x86/ARM nodes) via OP_IFDUP, or 35-55 seconds via OP_TOALTSTACK/OP_FROMALTSTACK/OP_ROLL/OP_2ROT — an O(W^2) quadratic regression of 381x-1,693x over BIP 342 tapscript — and a zero-fee invalid standard mempool transaction costs 626 ms (46x standard tapscript). Counterarguments for lower severity: (1) block-level attacks require a block producer (signet signer or miner) to include a non-standard >5,778-byte witness item; (2) the fix is straightforward in C++ (check IsLarge before copying/scanning in OP_IFDUP, use std::move in the four move opcodes, and optionally cap initial large elements to 5,778 bytes). Even with the mempool policy cap, the consensus-level O(W^2) validation stall is a classic Bitcoin block-validation DoS regression."
assumptions:
  - "SHRINCSNET runs shrincsnet/bitcoin-dev branch 26-12-08-p2mr-shrincs-p521 at commit 52785a92f5cbfa7af4be66354b151d7717b0b38f (with HashCover active from height 1850), as documented in doc/p2mr-pqc.md and confirmed by protocol 2.3 first-party reading."
  - "Bitcoin Core serialization limits (src/serialize.h MAX_SIZE = 32 MiB, MAX_VECTOR_ALLOCATE = 5,000,000) permit a single witness stack item of 1,999,301 bytes inside a 4,000,000-WU block, and tapscript enforces neither MAX_SCRIPT_SIZE (10,000 bytes) nor MAX_OPS_PER_SCRIPT (201)."
  - "Block-level attacks assume a miner/signet signer (or a peer sending an invalid-tail block during header-first / block validation before rejecting it, or a valid block) supplies a witness element up to ~2 MB; mempool-level attacks work over normal P2P relay under MAX_STANDARD_CHECKSHRINCS_STACK_ITEM_SIZE = 5,778 bytes and MAX_STANDARD_TX_WEIGHT = 400,000 WU."
evidence: "Static inspection of shrincsnet/bitcoin-dev at PIN-R1-net-node (d8b78453361927175ce9c3c4465bd9294659f26a, src/script/interpreter.cpp blob 2f398930) and live deployed HEAD (52785a92f5cbfa7af4be66354b151d7717b0b38f, src/script/interpreter.cpp blob 5303475a, src/policy/policy.cpp blob 21202533, doc/p2mr-pqc.md blob bc62bd9e), plus bitcoin-hashcover/bitcoin reference at 81b42da2ec52a6f0a7514cc5867e3a6d68ec232b (src/script/interpreter.cpp blob 05f14630, which shares the identical code). Exact witness-weight arithmetic in evidence/weight_calc.py confirms 3,999,000-WU single-tx valid spends achieving 3.9972 TB copy + 3.9972 TB scan (OP_IFDUP), 3.9972 TB copy (OP_TOALTSTACK/OP_FROMALTSTACK and OP_0 OP_ROLL), and 2.6648 TB copy (OP_2ROT), plus 400,000-WU standard zero-fee invalid spends achieving 4.551 GB (OP_IFDUP) and 8.434 GB (OP_2ROT). Standalone C++ microbenchmark (evidence/bench_evalscript_ops.cpp, clang++ -O2 -std=c++20 on Apple Silicon arm64, output in evidence/results.txt) directly executing the verbatim EvalScript statements measures: 11.431 s at 1% block scale (1,142.7 s full block) for OP_IFDUP vs 0.675 s at 520 B (1,693x); 0.545 s at 1% (54.5 s full block) for altstack copy vs 0.000059 s with std::move (9,237x speedup); 0.523 s at 1% (52.2 s full) for OP_0 OP_ROLL vs 0.000048 s with std::move (10,875x speedup); 0.347 s at 1% (34.7 s full) for OP_2ROT vs 0.000191 s with std::move (1,817x speedup); and 0.626 s (OP_IFDUP, 46.0x 80 B baseline) / 0.122 s (OP_2ROT, 5.9x) for a full 400k-WU standard zero-fee mempool tx."
finder_confidence: 0.95
prior_art: "Checked all merged findings (findings/), graveyard records (graveyard/), tasks, and GitHub search across shrincsnet/shrincs.review and shrincsnet/bitcoin-dev issues/PRs for HashCover, OP_CHECKSHRINCS, large_elements, OP_IFDUP, OP_2ROT, OP_TOALTSTACK, and OP_ROLL. No finding, graveyard record, or open PR covers HashCover's unbounded initial stack element interaction with OP_IFDUP or value-copying move opcodes. Distinct neighbours: FND-000187 covers repeated hashing of 6,000-byte elements in P2MR 0xc2; FND-000982 and GRV-000514 cover peak live heap memory (6 MB/input via 1,000 copies) in P2MR 0xc2; GRV-002213's follow-up asks about 5,778-byte data carrier policy via dead OP_CHECKSHRINCS* opcodes, not EvalScript quadratic CPU/memory DoS; upstream `pqc-workgroup/CHECKSIGMUX` issue 4 noted OP_IFDUP CastToBool scanning on 6,000-byte 0xc2 items, whereas here HashCover removes the element cap altogether (escalating linear 6 KB work to O(W^2) 2 MB terabyte-scale stalls) and fails to use std::move in all four move opcodes."
task: "unsolicited-finding"
lease: "LSE-007405"
follow_ups:
  - title: "Should HashCover cap initial witness stack elements at consensus (e.g. 5,778 bytes) beyond fixing OP_IFDUP and moves?"
    question: "At shrincsnet/bitcoin-dev 52785a92, ExecuteWitnessScript removes the initial stack element cap completely when a 0xc0 tapscript contains OP_CHECKSHRINCS*. Even after fixing OP_IFDUP to check IsLarge first and switching OP_TOALTSTACK, OP_FROMALTSTACK, OP_ROLL, and OP_2ROT to std::move, an unbounded multi-megabyte stack item can still be passed to OP_EQUAL, hash opcodes, OP_CHECKSIG* unknown keys, or future soft-fork opcodes. Should consensus cap large witness elements in HashCover tapscripts at 5,778 bytes (the largest valid SHRINCS signature plus hash type)?"
    why: "Leaving initial stack items completely unbounded at consensus makes every future script opcode or allocator change a potential quadratic validation hazard, whereas SHRINCS never needs elements above 5,778 bytes."
    targets: ["COD-net-node-p2mr-witness", "SPC-net-node-p2mr-limits"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

In `shrincsnet/bitcoin-dev` (commit `52785a92f5cbfa7af4be66354b151d7717b0b38f`), `doc/p2mr-pqc.md` lines 96-100 and `src/script/interpreter.cpp` lines 2206-2241 allow any tapscript containing `OP_CHECKSHRINCS`, `OP_CHECKSHRINCSVERIFY`, or `OP_CHECKSHRINCSADD` to start with witness stack elements larger than 520 bytes. The interpreter blocks copy opcodes on large elements while permitting move opcodes.

## The issue

This finding is about the SHRINCSNET node (`shrincsnet/bitcoin-dev`), not the SHRINCS signature scheme. `ExecuteWitnessScript` removes the 520-byte initial witness element limit with no upper bound, while five permitted opcodes in `EvalScript` still copy elements by value on the heap. `OP_IFDUP` copies the top stack element and scans every byte in `CastToBool` before checking `IsLarge`, so an all-zero 2-megabyte element never triggers an error and is copied and scanned on every 1-byte opcode. `OP_TOALTSTACK`, `OP_FROMALTSTACK`, `OP_ROLL`, and `OP_2ROT` also copy whole vectors by value instead of moving them.

## Does it matter

A single consensus-valid 4-megabyte block can force 4.0 terabytes of heap copies plus 4.0 terabytes of byte scans through `OP_IFDUP` (roughly 19 minutes on one Apple Silicon core), or 2.7 to 4.0 terabytes of heap copies through move opcodes (35 to 55 seconds). Under SHRINCSNET relay policy (5,778-byte limit), a zero-fee invalid standard transaction still forces 626 milliseconds of `OP_IFDUP` work. Claimed severity: medium.

## What would fix it

Reject large elements in `OP_IFDUP` before copying or calling `CastToBool`, use `std::move` in `OP_TOALTSTACK`, `OP_FROMALTSTACK`, `OP_ROLL`, and `OP_2ROT`, and cap initial witness stack elements in `ExecuteWitnessScript` to 5,778 bytes.

## Words I introduce

None.

# Details

## 1. Root cause in `shrincsnet/bitcoin-dev`

Under Protocol 2.3 (first-party reads of `shrincsnet/bitcoin-dev`), the live SHRINCSNET node runs branch `26-12-08-p2mr-shrincs-p521` at commit `52785a92f5cbfa7af4be66354b151d7717b0b38f` (which merged HashCover in PR #2, active on SHRINCSNET from block 1850). All five vulnerable `EvalScript` handlers are also present in the `PIN-R1-net-node` commit `d8b78453361927175ce9c3c4465bd9294659f26a` (where `0xc2` caps elements at 6,000 bytes), and the exact same bug is present in the HashCover reference implementation (`bitcoin-hashcover/bitcoin` commit `81b42da2ec52a6f0a7514cc5867e3a6d68ec232b`, `src/script/interpreter.cpp` blob `05f14630`).

Two mechanisms combine to produce quadratic `O(W^2)` validation cost in `src/script/interpreter.cpp` (commit `52785a92`, blob `5303475abe0feeaa9464abf82a906b44483135a5`):

1. **Unbounded initial witness stack elements (`L2206-2241`):** Whenever `OP_CHECKSHRINCS`, `OP_CHECKSHRINCSVERIFY`, or `OP_CHECKSHRINCSADD` appears anywhere in a `SigVersion::TAPSCRIPT` (`0xc0`) leaf script (Taproot witness v1 or P2MR witness v2, even inside an unexecuted `OP_0 OP_IF OP_CHECKSHRINCS OP_ENDIF` branch), `ExecuteWitnessScript` sets `large_elements = true` and skips the initial element-size check entirely (`if (!large_elements)`). Tapscript also lifts `MAX_SCRIPT_SIZE` (`L592`) and `MAX_OPS_PER_SCRIPT` (`L615`), while serialization (`src/serialize.h`, `MAX_SIZE = 32 MiB`, `MAX_VECTOR_ALLOCATE = 5,000,000`) accepts single stack items up to the full block weight (`4,000,000` WU).
2. **Five permitted opcodes deep-copy (and/or linearly scan) `valtype` (`std::vector<unsigned char>`) by value:**
   - **`OP_IFDUP` (`L934-945`, pin `L880-891`):**
     ```cpp
     valtype vch = stacktop(-1);
     if (CastToBool(vch)) {
         if (IsLarge(sigversion, vch)) return set_error(serror, SCRIPT_ERR_LARGE_ELEMENT);
         stack.push_back(vch);
     }
     ```
     `stacktop(-1)` is copied into a fresh heap buffer `vch`, then `CastToBool(vch)` (`L48-60`) scans every byte linearly. When `vch` is all zeros (`0x00 * S`), `CastToBool` returns `false` after scanning all `S` bytes, skips `IsLarge`, frees `vch`, and leaves the original `S`-byte zero element on top of the stack for the next `OP_IFDUP`.
   - **`OP_TOALTSTACK` (`L842-849`, pin `L791-798`) and `OP_FROMALTSTACK` (`L851-858`, pin `L800-807`):** `altstack.push_back(stacktop(-1)); popstack(stack);` and `stack.push_back(altstacktop(-1)); popstack(altstack);` both bind to `const valtype&`, performing a full heap allocation and `memcpy` of `S` bytes per 1-byte opcode instead of `std::move`.
   - **`OP_ROLL` (`L996-1015`, pin `L938-956`):** Despite the comment at `L1008` (`// A move, not a copy: it may move a large element.`), `valtype vch = stacktop(-n-1); stack.erase(...); stack.push_back(vch);` performs **two** full `S`-byte heap copies per 2-byte `OP_0 OP_ROLL` pair (1 copy per script byte).
   - **`OP_2ROT` (`L911-922`, pin `L857-868`):** `valtype vch1 = stacktop(-6); valtype vch2 = stacktop(-5); stack.erase(...); stack.push_back(vch1); stack.push_back(vch2);` performs **four** full deep copies (two of `vch1`, two of `vch2`) per 1-byte opcode.

By contrast, `OP_SWAP`, `OP_ROT`, and `OP_2SWAP` use `swap(...)` (`O(1)` pointer swap), `OP_IF`/`OP_NOTIF` enforce `MINIMALIF` before `CastToBool` (`L779-785`), and `OP_VERIFY` pops its operand (`O(W)` linear).

## 2. Exact witness weight and benchmark results

Using a 1-in/1-out spend of a P2MR `0xc0` depth-0 leaf (1-byte control block `0xc1`, 381 WU base + witness wrapper) inside a 3,999,000-WU block transaction (leaving 1,000 WU for block header and coinbase) and a 400,000-WU standard mempool transaction (under `TapscriptStackItemLimit` in `src/policy/policy.cpp` blob `21202533` `L272-284`, `L365`, `L391`, which grants 5,778-byte items whenever `OP_CHECKSHRINCS*` appears anywhere in the script):

- **Valid block script (`OP_IFDUP`):** initial stack `[0x00 * 1,999,301]`; script `1,999,302 × OP_IFDUP`, then `OP_DROP OP_0 OP_IF OP_CHECKSHRINCS OP_ENDIF OP_1` (`tx_wu = 3,999,000`). Valid with no SHRINCS signature needed.
- **Zero-fee standard mempool script (`OP_IFDUP`):** initial stack `[0x00 * 5,778]`; script `393,700 × OP_IFDUP`, then `OP_DROP OP_0 OP_IF OP_CHECKSHRINCS OP_ENDIF OP_0` (fails `SCRIPT_ERR_EVAL_FALSE` at the final opcode after doing all work, paying zero fee).

Exact byte traffic (`evidence/weight_calc.py`) and measured wall-clock time (`evidence/bench_evalscript_ops.cpp`, `clang++ -O2 -std=c++20` on Apple Silicon `arm64`, full output in `evidence/results.txt`):

| Workload | Element size | Opcode count | Memory traffic | Measured time (`-O2`) | vs. tapscript baseline |
|---|---:|---:|---:|---:|---:|
| Block: `OP_IFDUP` (all-zero, HashCover `0xc0`) | 1,999,301 B | 1,999,302 | 3.997 TB copy + 3.997 TB scan | **1,142.7 s** *(11.431 s at 1%)* | **1,693x** (520 B: 0.675 s) |
| Block: `OP_TOALTSTACK`/`OP_FROMALTSTACK` (`0xc0`) | 1,999,301 B | 1,999,302 | 3.997 TB copy | **54.5 s** *(0.545 s at 1%)* | **599x** (520 B: 0.091 s) |
| Block: `OP_0 OP_ROLL` (`0xc0`) | 1,999,301 B | 999,651 pairs | 3.997 TB copy | **52.2 s** *(0.523 s at 1%)* | **574x** (520 B: 0.091 s) |
| Block: `OP_2ROT` (6 items, `0xc0`) | 6 × 333,214 B | 1,999,289 | 2.665 TB copy | **34.7 s** *(0.347 s at 1%)* | **381x** (520 B: 0.091 s) |
| Block: `OP_IFDUP` (P2MR `0xc2` at pin `d8b78453`) | 6,000 B | 3,992,000 | 23.95 GB copy + 23.95 GB scan | **6.458 s** | **9.6x** (520 B: 0.675 s) |
| Standard mempool (400k WU, zero-fee `OP_0`): `OP_IFDUP` | 5,778 B | 393,700 | 2.275 GB copy + 2.275 GB scan | **0.626 s** | **46.0x** (80 B: 0.0136 s) |
| Standard mempool (400k WU, zero-fee `OP_0`): `OP_2ROT` | 6 × 5,778 B | 364,800 | 8.434 GB copy | **0.122 s** | **5.9x** (80 B: 0.0206 s) |

Replacing the copy operations with `std::move` in the same benchmark drops full-block runtime from **54.5 s -> 5.9 ms** (9,237x faster) for `OP_TOALTSTACK`/`OP_FROMALTSTACK`, **52.2 s -> 4.8 ms** (10,875x faster) for `OP_0 OP_ROLL`, and **34.7 s -> 19.1 ms** (1,817x faster) for `OP_2ROT`.

## 3. Recommended fix

1. **`OP_IFDUP` (`src/script/interpreter.cpp` L934-945):** Check `const valtype& vch = stacktop(-1); if (IsLarge(sigversion, vch)) return set_error(serror, SCRIPT_ERR_LARGE_ELEMENT);` **before** copying or calling `CastToBool` (note: making `OP_IFDUP` fail unconditionally on `IsLarge` even for all-zero items is a soft-fork-tighter consensus rule under HashCover; alternatively, keeping consensus semantics for non-zero while forbidding all-zero `IsLarge` eliminates the scan, or if consensus must preserve `OP_IFDUP` on large zero items, cap initial stack elements as in item 3).
2. **Use `std::move` in all four move opcodes** (pure implementation optimization, zero consensus change):
   - `OP_TOALTSTACK`: `altstack.push_back(std::move(stacktop(-1))); popstack(stack);`
   - `OP_FROMALTSTACK`: `stack.push_back(std::move(altstacktop(-1))); popstack(altstack);`
   - `OP_ROLL`: `valtype vch = std::move(stacktop(-n-1)); stack.erase(stack.end()-n-1); stack.push_back(std::move(vch));`
   - `OP_2ROT`: `valtype vch1 = std::move(stacktop(-6)); valtype vch2 = std::move(stacktop(-5)); stack.erase(stack.end()-6, stack.end()-4); stack.push_back(std::move(vch1)); stack.push_back(std::move(vch2));`
3. **Consensus cap on initial large elements:** In `ExecuteWitnessScript` (`L2237-2241`), cap large elements at `shrincs::SIGNATURE_SIZE_MAX + 1` (5,778 bytes) rather than leaving them unbounded.
