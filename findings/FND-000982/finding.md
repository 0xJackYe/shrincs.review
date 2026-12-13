---
id: "FND-000982"
type: "finding"
title: "P2MR 0xc2 scripts duplicate one 6000-byte element 1000 times under consensus and relay policy, amplifying per-thread stack memory 11.54x (6 MB/input, +103 MiB net RSS at -par=16)"
summary: "At PIN-R1-net-node, a 6.9 KB standard 0xc2 witness duplicates one 6000-byte item to 1000 stack/altstack copies (6.0 MB live, 11.54x tapscript) without copy-on-write or policy caps. Local regtest measures +103.36 MiB net RSS at -par=16 (bounded by 16 threads, not gigabytes)."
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
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "28-28"
    symbol: "valtype"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L28-L28"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "382-386"
    symbol: "MaxScriptElementSize"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L382-L386"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "539-569"
    symbol: "EvalScript (altstack and max_element_size)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L539-L569"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "791-985"
    symbol: "OP_TOALTSTACK, OP_2DUP, OP_3DUP, OP_DUP, OP_OVER, OP_PICK, OP_TUCK"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L791-L985"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "1335-1338"
    symbol: "EvalScript stack + altstack MAX_STACK_SIZE check"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1335-L1338"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2067-2106"
    symbol: "ExecuteWitnessScript"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2067-L2106"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2278-2284"
    symbol: "VerifyWitnessProgram (P2MR_LEAF_PQC 0xc2 dispatch)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2278-L2284"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.h"
    blob: "edd2912195585fd0d795dcefb7c6104d75c8eff9"
    lines: "286-295"
    symbol: "MAX_P2MR_PQC_SCRIPT_ELEMENT_SIZE"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.h#L286-L295"
  - pin: "PIN-R1-net-node"
    path: "src/policy/policy.cpp"
    blob: "5b73ce16ea5c0997fbb3f04a478d46bb83a5b9b1"
    lines: "321-341"
    symbol: "IsWitnessStandard (P2MR policy)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.cpp#L321-L341"
  - pin: "PIN-R1-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "38-58"
    symbol: "MAX_STANDARD_TX_WEIGHT and witness policy caps"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L38-L58"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "1130-1193"
    symbol: "PolicyScriptChecks and ConsensusScriptChecks"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L1130-L1193"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2023-2135"
    symbol: "CScriptCheck::operator() and CheckInputScripts"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2023-L2135"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2547-2626"
    symbol: "ConnectBlock parallel CScriptCheck dispatch"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2547-L2626"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "6214-6214"
    symbol: "m_script_check_queue thread clamp"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L6214-L6214"
  - pin: "PIN-R1-net-node"
    path: "src/validation.h"
    blob: "9ea4b0da4d371ae797e88b19bd3b7d0bb3bca246"
    lines: "89-90"
    symbol: "MAX_SCRIPTCHECK_THREADS"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.h#L89-L90"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "138-140"
    symbol: "PQC leaf 6000-byte element limit"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L138-L140"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "285-319"
    symbol: "Choices table and Limits section"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L285-L319"
  - pin: "PIN-R1-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "213-237"
    symbol: "CHECKSIGMUX 6 MB stack memory rationale and CoW mitigation"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L213-L237"
links:
  - type: "about"
    target: "COD-net-node-p2mr-witness"
  - type: "about"
    target: "SPC-net-node-p2mr-pqc-leaf"
  - type: "about"
    target: "SPC-net-node-p2mr-limits"
  - type: "about"
    target: "PIN-R1-net-node"
  - type: "about"
    target: "TASK-003131"
  - type: "cites"
    target: "FND-000187"
finding_type: "sec"
claim: "Under P2MR activation at PIN-R1-net-node (shrincsnet/bitcoin-dev d8b78453), a spend through a depth>=1 leaf of version 0xc2 (P2MR_LEAF_PQC) can push one 6000-byte witness element and duplicate it to 1000 value-copied std::vector<unsigned char> elements across stack and altstack (6,000,000 bytes live, 11.54x tapscript's 520,000-byte bound, 872.6x live heap per witness byte), passing both consensus and standard mempool relay policy (IsWitnessStandard caps item size only for 0xc4, not 0xc2). Contrary to the CHECKSIGMUX 0xc2 rationale that relies on copy-on-write stack elements to bound memory (leaf-version-0xc2.mediawiki L215, L225, L229, L237), bitcoin-dev keeps value-copied valtypes without a total stack byte limit or copy restriction, and omits stack heap amplification from doc/p2mr-pqc.md Limits (L300-319). Crucially, however, simultaneous live heap during parallel ConnectBlock execution does NOT reach gigabytes: stack and altstack are freed per CScriptCheck input, bounding simultaneous live stack payloads to (MAX_SCRIPTCHECK_THREADS + 1) x 6 MB = 96.0 MB (empirically +103.36 MiB net RSS at -par=16 vs identical-weight control, retained in allocator free-lists post-block), while cumulative allocations across a 560-input ~3.94 MW block reach 3.36 GB."
targets: ["COD-net-node-p2mr-witness", "SPC-net-node-p2mr-pqc-leaf", "SPC-net-node-p2mr-limits", "PIN-R1-net-node"]
claimed_severity: "medium"
severity_argument: "Row relied on (policy/severity.yaml): medium, 'A measurable loss of security margin that keeps the property intact'. Here the security property is the interpreter's bounded per-input and per-thread stack memory per weight unit (520 KB/thread and 8.32 MB across 16 threads in BIP 342 tapscript 0xc0). The property stays intact insofar as simultaneous live heap remains finite rather than unbounded gigabytes (capped by 16 script-check threads at 96 MB payload / +103.36 MiB measured net RSS delta at -par=16), so this is not high or critical (no cryptographic property fails, no consensus split, and well-provisioned nodes do not OOM). However, the memory bound margin shrinks by 11.54x (6,000,000 / 520,000 B), works in fully standard relayed transactions (6,876 witness bytes -> 6.0 MB live; 56 inputs in one 394,406-WU standard tx) as well as zero-fee rejected transactions (6,376 witness bytes -> 6.000-6.036 MB before CLEANSTACK/STACK_SIZE rejection with no peer penalty), leaves the +103 MiB RSS spike resident in allocator free-lists after block validation, omits the CoW mitigation cited by the CHECKSIGMUX rationale, and is undocumented in doc/p2mr-pqc.md Limits. Counterarguments: P2MR is signet/regtest-only at this pin (-testactivationheight is refused on mainnet), simultaneous heap is ~103 MiB rather than gigabytes, and only low-RAM nodes (~512 MiB-1 GiB with high -par) face OOM pressure; a reviewer weighing those factors could rate this low. Medium matches accepted precedent FND-000187 (10.4x CPU hashing amplification on 0xc2) and FND-000408 (51x validation-weight CPU amplification)."
assumptions:
  - "P2MR consensus rules are active on the network (SCRIPT_VERIFY_P2MR set via -testactivationheight=p2mr@<h>; refused on mainnet at src/init.cpp L1185-1188). SHRINCSNET signet runs this pin with P2MR active per PIN-R1-net-node."
  - "The spender controls one or more funded P2MR outputs with script tree depth >= 1 (at least two leaves, since depth-zero single-leaf trees skip script execution at src/script/interpreter.cpp L2270-2277) containing a 0xc2 leaf."
  - "Peak parallel RSS measurements (+103.36 MiB net at -par=16 vs identical-weight control) were taken on local-regtest (macOS arm64, 12 logical CPUs, -dbcache=64, -maxmempool=300); exact allocator rounding and post-block free-list retention vary by OS/libc allocator (macOS libmalloc vs Linux glibc arenas), while the 16 x 6.0 MB = 96.0 MB live payload ceiling is platform-independent."
evidence: "Static code audit of PIN-R1-net-node (d8b78453361927175ce9c3c4465bd9294659f26a) plus live local-regtest execution (test_network: local-regtest) using evidence/repro_regtest_stack_heap.py with recorded results in evidence/regtest_results.txt. Verified files outside PIN-R1-net-node paths table at the same commit: src/script/script.h (blob 08cd18f2a27ea968a9db49b50743c46b74eb5e30, L29 MAX_SCRIPT_ELEMENT_SIZE=520, L44 MAX_STACK_SIZE=1000), src/checkqueue.h (blob 7d107a186f1717349d0fe78dc029bbfa1a7af1c, L28-29, L131-136, L169), src/node/chainstatemanager_args.cpp (blob b44314908d86c1d2e5d65dc1dbdf4fbcfae4561d, L54-61), src/node/chainstatemanager_args.h (blob 9f62244ffd6f497149c22f2d81d4c6877cff328d, L14), src/consensus/consensus.h (blob 96195e28193edffb26d0b036679f7ade74e2d529, L15 MAX_BLOCK_WEIGHT=4,000,000), src/init.cpp (blob f3b9ea1780440bab2f5b00340681b0da5ba52643, L1185-1188). Live regtest verified: Scenario A valid/standard 0xc2 stack dup txid 734d1876db355bf6eeb76689917c96a7cb1c62bf03c9bd537d800553dd35ec25 (input 0, 7,206 WU, block height 112 hash 74c4ee31f3537ac863114c92c710e8ee02b0d414074ed211fea7bfbf495b917d); Scenario B valid/standard 0xc2 altstack dup txid 5679cb139d8205fd745f3bcdfd1173e06a4f4633845d317b51b3af380461319a (input 0, 8,369 WU, block height 114 hash 74c3a9670bc2409268cc863fa3800eaaa51b4daac17caa5dd58f3c2e5c7101b0); Scenario C1/C2 zero-fee rejected txids ee3162bb6e5f6bce775ce8b576cd0d3e9f9460de56418378c5c257b39c86d732 and 42d05ae6a1c74c63980707c136544545d4ae7aee2ec9aee8e4634e42aae1c168; Scenario D 56-input standard txid bdce54a51a8fd7948c5059bafdab16378e6db508db1a9521404c4703a5e50f03 (inputs 0..55, 394,406 WU, block height 118 hash 6eb48b88ce5735031a320dfed09ecb97d5b73b0e0fbd8a069cbeae21a9c8ee4c); and cold-cache height-120 fork blocks measuring +103.36 MiB net RSS at -par=16 for c2_6000B_64in (hash 5075f2ca97d6e4e614748b93ae3ec1e5630cef562fcbdc47d309fa9291e53ec4) vs ctrl_nodup_64in (hash 142950dc8b5100295f3ed91d13b8c38334a768910ae84672ea911bc381a4acc9) and +8.94 MiB parallel delta for c0_520B_64in (hash 78cc44fae5c1d6fdea581d70c71647fb69c53d35909255629c933ecca96d8bf0)."
finder_confidence: 0.95
prior_art: "Checked all findings/, graveyard/, tasks/, leads/, CON-prior-art-* nodes, and open PRs on main (commit 96dc737). FND-000187 audits CPU hashing amplification (OP_DUP OP_SHA256 OP_DROP) on 6000-byte 0xc2 elements at PIN-R1-net-node and explicitly excludes memory/heap analysis ('Not memory use. The draft's 6 MB stack figure (L215) applies, since the node copies on OP_DUP, but I did not examine it.', FND-000187 L527), with no node built or run. FND-000408 audits 50-unit validation-weight CPU cost of repeated 0x07 hybrid signature checks. TASK-003189 asks separately about OP_EQUAL/OP_EQUALVERIFY CPU comparison cost. Upstream prior art noted in FND-000187: CHECKSIGMUX draft (PIN-R1-csm, leaf-version-0xc2.mediawiki L215, L225, L229, L237) mentions the 6 MB stack figure and relies on copy-on-write stack elements; `bitcoin/bitcoin` PR 36721 explores reference-counted stack elements; `SHRINCS/shrincs-bip` issue 3 discusses the 6000-byte limit. None analyzes altstack CLEANSTACK bypass, OP_3DUP transient overshoot, valtype double-copy traffic, parallel CCheckQueue thread bounds, or live local-regtest RSS on PIN-R1-net-node."
task: "TASK-003131"
lease: "LSE-001843"
follow_ups:
  - title: "Do freed 6000-byte script-check slabs persist in per-thread allocator arenas across blocks on Linux glibc?"
    question: "In local-regtest on macOS, connecting one 64-input 0xc2 block with -par=16 raised bitcoind RSS by +135.28 MiB (+103.36 MiB net over an identical-size control block) and left the full peak resident after ConnectBlock returned because freed 6000-byte std::vector buffers stayed cached in per-thread allocator arenas. On Linux glibc (where SHRINCSNET nodes deploy, with default MALLOC_ARENA_MAX up to 8*cores and 128 KiB mmap threshold), do 6000-byte allocations stay in non-returned heap arenas across all 15 scriptch worker threads, and can combining this with default -dbcache and -maxmempool push a 1 GiB node into OOM?"
    why: "Per-thread malloc arena retention turns transient 6 MB per-thread stack spikes into sustained post-block RSS overhead (~100 MiB at -par=16). Measuring Linux glibc arena retention and malloc_trim behavior clarifies whether copy-on-write stacks or a byte-bounded stack cap is urgent for low-RAM SHRINCSNET nodes."
    targets: ["PIN-R1-net-node", "COD-net-node-p2mr-witness", "SPC-net-node-p2mr-limits"]
    severity_guess: "medium"
    suggested_kind: "lead-research"
  - title: "Does OP_3DUP transient overshoot past MAX_STACK_SIZE = 1000 create consensus edge cases for a byte-bounded stack cap?"
    question: "In EvalScript (src/script/interpreter.cpp L831-843, L1336-1337), OP_3DUP copies three elements into local valtypes and pushes all three onto stack before the post-opcode MAX_STACK_SIZE check runs, transiently holding 1003 stack items plus 3 locals (1006 x 6000 = 6.036 MB). Meanwhile OP_DUP, OP_2DUP, OP_3DUP, OP_OVER, OP_2OVER, OP_PICK, OP_TUCK, and OP_TOALTSTACK copy by value instead of moving temporaries. If a consensus or policy total-stack-byte cap is added to 0xc2, which opcodes need pre-allocation checks versus post-opcode checks so independent C++ and Rust verifiers agree on boundary scripts?"
    why: "An off-by-one or pre-versus-post-opcode byte-budget check between bitcoin-dev (C++) and Rust/bdk-dev verifiers would cause a consensus or policy split on edge-case 0xc2 scripts hitting the stack boundary via OP_2DUP or OP_3DUP."
    targets: ["PIN-R1-net-node", "COD-net-node-p2mr-witness", "SPC-net-node-p2mr-pqc-leaf"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# P2MR 0xc2 stack and altstack heap amplification at PIN-R1-net-node

## Direct answer to TASK-003131

**Question (`TASK-003131`):** Can a `0xc2` script duplicate a 6000-byte element 1000 times onto the stack and altstack to trigger ~6 MB heap amplification per input, and gigabytes across a block during parallel `CScriptCheck` execution?

**Answer: YES per input (both consensus and standard mempool relay), NO to gigabytes of simultaneous heap across a block — peak concurrent stack memory is bounded to ~96 MB payload (+103.36 MiB measured net RSS at `-par=16`).**

1. **Per-input ~6 MB heap amplification — CONFIRMED (consensus + standardness):**
   - A depth-1 P2MR `0xc2` spend pushing one 6000-byte witness element and executing an 835-byte leaf script (`OP_DUP OP_DUP` + `332 × OP_3DUP` + `OP_DUP` + `499 × OP_2DROP` + `OP_DROP`) allocates **1,000 × 6,000 = 6,000,000 bytes (5.72 MiB)** of live heap payload from **6,876 bytes** of input witness (**872.6×** wire-to-heap amplification, **7,040 WU** marginal per input, **11.54×** Tapscript `0xc0`'s 520,000-byte ceiling).
   - It passes **both standardness (`testmempoolaccept` `allowed: true`) and consensus** on live local regtest at `PIN-R1-net-node` (`d8b78453361927175ce9c3c4465bd9294659f26a`).
   - An **altstack-only** variant (`999 × (OP_DUP OP_TOALTSTACK)`, 1,998-byte script, **zero drops**) leaves 1 item on `stack` and 999 items on `altstack` (6,000,000 B total live at `EvalScript` return) and also passes `CLEANSTACK`, mempool relay, and consensus because `ExecuteWitnessScript` (`src/script/interpreter.cpp:2103`) checks only `stack.size() == 1`.
   - **Zero-fee rejected variants** (335–336 B scripts, `6,378–6,379` witness bytes) pass all pre-script standardness checks, allocate 6,000,000 B (or **6,036,000 B** transiently on `OP_3DUP` overshoot past `MAX_STACK_SIZE = 1000`), and fail with `TX_NOT_STANDARD` — zero fee collected and zero peer penalty.
2. **Block-level simultaneous memory — BOUNDED TO ~96 MB PAYLOAD (+103.36 MiB NET RSS), NOT GIGABYTES:**
   - Because `stack` (`src/script/interpreter.cpp:2069`) and `altstack` (`L539`) are stack-local to each input's `ExecuteWitnessScript`/`EvalScript` call and destroyed immediately when `CScriptCheck::operator()()` returns (`src/checkqueue.h:131-136`), simultaneous live stack memory during `ConnectBlock` is strictly bounded by `(worker_threads_num + 1) × 6,000,000 B`.
   - `worker_threads_num` is clamped to `MAX_SCRIPTCHECK_THREADS = 15` (`src/validation.h:90`, `src/validation.cpp:6214`) plus 1 master thread (`src/checkqueue.h:28-29, 169`), giving a hard ceiling of **16 × 6,000,000 = 96,000,000 bytes (91.55 MiB)** of live stack payloads (vs `16 × 520,000 = 8,320,000 B = 7.93 MiB` for Tapscript `0xc0`).
   - On live local regtest (cold-cache `submitblock` over identical 119-block parent chain), a 64-input `0xc2` block measured **+103.36 MiB net peak RSS** at `-par=16` over an identical-size no-duplication control block (`+98.28 MiB` parallel thread scaling vs `+8.94 MiB` for Tapscript `0xc0`, an **11.0×** measured parallel ratio). Notably, the full `+103.36 MiB` RSS remained resident in allocator free-lists after `ConnectBlock` returned.
   - **Cumulative heap allocations** across a full 560-input (`3,944,944 WU`) standard `0xc2` block reach **3.36 GB** of live per-input peaks (~**6.72 GB** of raw allocator traffic due to value-copied temporaries).

All code citations are to first-party `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R1-net-node`, MIT License) unless `PIN-R1-csm` (`leaf-version-0xc2.mediawiki`) is explicitly named. This finding concerns the deployed node's P2MR `0xc2` leaf (`P2MR_LEAF_PQC`), not CHECKSIGMUX under P2TR.

---

## 1. Root cause in `src/script/interpreter.cpp` and `src/policy/policy.cpp`

| Mechanism at `d8b78453` | Exact location | Effect |
|---|---|---|
| Stack elements are value-owned byte vectors (`typedef std::vector<unsigned char> valtype;`) | `src/script/interpreter.cpp` L28 | Every duplication allocates a fresh heap buffer; no copy-on-write or reference counting. |
| `0xc2` raises element/push limit to `MAX_P2MR_PQC_SCRIPT_ELEMENT_SIZE = 6000` (vs `520` elsewhere) | `src/script/interpreter.h` L295; `src/script/interpreter.cpp` L383-386, L547, L561-562, L2095-2097; `src/script/script.h` L29 | 11.54× larger per-element heap allocation (`6000 / 520`). |
| `MAX_STACK_SIZE = 1000` unchanged across `stack.size() + altstack.size()` | `src/script/script.h` L44; `src/script/interpreter.cpp` L1336-1337, L2090 | Allows 1,000 × 6,000 B = 6,000,000 B live per input; no total-byte stack cap exists. |
| Duplication opcodes copy by value into local `valtype` then copy again on `push_back` (no `std::move`) | `src/script/interpreter.cpp` L791-798 (`OP_TOALTSTACK`), L819-829 (`OP_2DUP`), L831-843 (`OP_3DUP`), L845-855 (`OP_2OVER`), L880-889 (`OP_IFDUP`), L908-916 (`OP_DUP`), L927-935 (`OP_OVER`), L937-953 (`OP_PICK`), L976-984 (`OP_TUCK`) | Doubles allocator traffic (e.g., 999 `OP_DUP`s allocate and copy 6,000 B 1,998 times = 11.99 MB). `OP_3DUP` at `stack.size() == 1000` allocates 3 locals + 3 pushes (`1,006 × 6,000 = 6.036 MB`) before `L1336` fails `SCRIPT_ERR_STACK_SIZE`. |
| `CLEANSTACK` checks only `stack.size() == 1`; `altstack` is local to `EvalScript` | `src/script/interpreter.cpp` L539, L1352, L2103 | `999 × (OP_DUP OP_TOALTSTACK)` holds 6,000,000 B live across `stack + altstack` and succeeds without any drop opcodes. |
| No script size limit or opcode count limit in `IsTapscriptLike` (`P2MR_PQC`) | `src/script/interpreter.cpp` L377-380, L541-543, L564-569 | `MAX_SCRIPT_SIZE` (10,000 B) and `MAX_OPS_PER_SCRIPT` (201) apply only to `BASE` and `WITNESS_V0`. |
| `IsWitnessStandard` caps P2MR stack items only for `P2MR_LEAF_ECC` (`0xc4` at 197 B), not `P2MR_LEAF_PQC` (`0xc2`) | `src/policy/policy.cpp` L321-341; `src/policy/policy.h` L137; `src/script/solver.cpp` L170-172 | 6,000-byte witness items and arbitrary duplication scripts in `0xc2` pass all pre-script standardness checks and are relayed through mempools. |
| Validation weight debited only in `EvalChecksigP2MR`, not on stack duplication | `src/script/interpreter.cpp` L414-431, L2281 | Duplication costs zero validation weight; bounded solely by tx/block weight (`MAX_STANDARD_TX_WEIGHT = 400,000`, `MAX_BLOCK_WEIGHT = 4,000,000`). |

### Contrast with the CHECKSIGMUX `0xc2` rationale and `doc/p2mr-pqc.md`

`doc/p2mr-pqc.md` states that the PQC leaf adopts the 6000-byte limit following CHECKSIGMUX conventions (`L138-140`, `L285`, `L293-295`). In `PIN-R1-csm` (`leaf-version-0xc2.mediawiki` L215, L225, L229, L237), the draft explicitly flags the 6 MB stack memory amplification from duplicating 6000-byte elements and rests its decision not to restrict copy opcodes on two implementation mitigations: a hash cache and copy-on-write (or pointer-shared) stack elements. `PIN-R1-net-node` ships the 6000-byte limit without copy-on-write stack elements and does not document stack heap amplification in `doc/p2mr-pqc.md` Limits (`L300-319`).

---

## 2. Why simultaneous block heap is bounded (~96 MB payload / +103 MiB RSS), not gigabytes

The hypothesis in `TASK-003131` asks whether duplicating 6000-byte elements allocates "gigabytes across a block" during parallel `CScriptCheck` execution. Tracing the exact validation lifecycle disproves gigabyte-scale simultaneous heap:

1. **Per-input stack lifetime:** `CScriptCheck::operator()()` (`src/validation.cpp:2023-2033`) calls `VerifyScript` → `VerifyWitnessProgram` → `ExecuteWitnessScript`. Both `std::vector<valtype> stack` (`src/script/interpreter.cpp:2069`) and `std::vector<valtype> altstack` (`L539`) are automatic local variables destroyed before `CScriptCheck::operator()()` returns.
2. **Thread-pool concurrency bound:** In `ConnectBlock` (`src/validation.cpp:2548-2626`), inputs are queued onto `m_script_check_queue` (`CCheckQueue<CScriptCheck>`, `src/validation.h:988`). Each worker thread executes `CScriptCheck` items **sequentially** inside `for (T& check : vChecks)` (`src/checkqueue.h:131-136`). The worker count is clamped at `MAX_SCRIPTCHECK_THREADS = 15` (`src/validation.h:90`, `src/validation.cpp:6214`, configured via `-par` in `src/node/chainstatemanager_args.cpp:54-61`), plus the master thread joining in `Complete()` (`src/checkqueue.h:28-29, 169`) = **at most 16 concurrent script evaluations**.
3. **Exact simultaneous vs cumulative bounds:**
   - **Max simultaneous live stack payload (`ConnectBlock`, `-par=16`):** `16 × 6,000,000 B = 96,000,000 B` (`91.55 MiB`), compared to `16 × 520,000 B = 8,320,000 B` (`7.93 MiB`) for Tapscript `0xc0` — an exact **11.54×** increase.
   - **Mempool acceptance (`AcceptToMemoryPool`):** `PolicyScriptChecks` (`src/validation.cpp:1147`) and `ConsensusScriptChecks` (`L1186`) invoke `CheckInputScripts` with `pvChecks = nullptr`, executing all inputs **sequentially on a single thread** while holding `cs_main` and `m_pool.cs`. Thus mempool validation peaks at **1 × 6.0 MB** live stack payload per call, executed twice for valid relayed transactions (`56 × 2 = 112` evaluations = `672 MB` cumulative peaks for one 56-input standard transaction).
   - **Cumulative block allocations:** At `7,040 WU` marginal weight per Scenario A input (`41 × 4` non-witness + `6,876` witness bytes), a `4,000,000 WU` block fits up to **568 inputs** (`3.408 GB` cumulative live stack peaks; ~`6.82 GB` raw `valtype` allocation/copy traffic). If an input instead churns `OP_3DUP OP_2DROP OP_DROP` repeatedly across a 4 MW block, cumulative allocator traffic can exceed 20 GB while live heap remains capped at `<= 96 MB` payload.

---

## 3. Live local-regtest verification (`test_network: local-regtest`)

Verified against compiled `build/bin/bitcoind` from `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R1-net-node`) with `-regtest -testactivationheight=p2mr@1 -dbcache=64 -maxmempool=300` on macOS arm64 (12 logical CPUs). Full harness: `evidence/repro_regtest_stack_heap.py`; raw output: `evidence/regtest_results.txt`.

### 3.1 Standardness and consensus transactions

| Scenario | Leaf script (bytes) | Witness (B) | Tx Weight (WU) / vsize | Peak live stack / input | `testmempoolaccept` | Mined block height / hash |
|---|---:|---:|---:|---:|---|---|
| **A**: Valid `0xc2` stack (`OP_3DUP` + `OP_2DROP`) | 835 | 6,878 | 7,206 / 1,802 vB | 6,000,000 B (872.6×/wit B) | **`allowed: true`** | `112` / `74c4ee31...495b917d` |
| **B**: Valid `0xc2` altstack (`999×(OP_DUP OP_TOALTSTACK)`) | 1,998 | 8,041 | 8,369 / 2,093 vB | 6,000,000 B (0 drops) | **`allowed: true`** | `114` / `74c3a967...5c7101b0` |
| **C1**: Zero-fee `CLEANSTACK` fail | 335 | 6,378 | 6,706 / 1,677 vB | 6,000,000 B (941.0×/wit B) | `false` (`CLEANSTACK`) | Rejected after alloc (0 fee, 0 ban) |
| **C2**: Zero-fee `OP_3DUP` overshoot | 336 | 6,379 | 6,707 / 1,677 vB | 6,036,000 B transient | `false` (`STACK_SIZE`) | Rejected after alloc (0 fee, 0 ban) |
| **D**: Max-weight standard tx (56 × Scenario A) | 835 × 56 | 385,058 | 394,406 / 98,602 vB | 6.0 MB/in (336 MB cum.) | **`allowed: true`** | `118` / `6eb48b88...a9c8ee4c` |

Exact txids (all inputs `0`, except Scenario D inputs `0..55`):
- Scenario A: `734d1876db355bf6eeb76689917c96a7cb1c62bf03c9bd537d800553dd35ec25`
- Scenario B: `5679cb139d8205fd745f3bcdfd1173e06a4f4633845d317b51b3af380461319a`
- Scenario C1: `ee3162bb6e5f6bce775ce8b576cd0d3e9f9460de56418378c5c257b39c86d732`
- Scenario C2: `42d05ae6a1c74c63980707c136544545d4ae7aee2ec9aee8e4634e42aae1c168`
- Scenario D: `bdce54a51a8fd7948c5059bafdab16378e6db508db1a9521404c4703a5e50f03`

### 3.2 Cold-cache parallel `ConnectBlock` RSS (`-par=1` vs `-par=16`)

Four competing height-120 blocks were built over the identical 119-block base chain and submitted via `submitblock` to fresh cold-cache `bitcoind` processes while sampling RSS at 1 ms intervals:
- `ctrl_nodup_64in`: 64 `0xc2` inputs with identical 24,833-byte `OP_NOP` scripts (stack stays 1 item) — isolates RPC/block-deserialization RSS overhead.
- `c0_520B_64in`: 64 Tapscript `0xc0` inputs pushing 520 B in script, filling 999 items, running `12,000 × (OP_DUP OP_DROP)` to hold 999–1000 items live across overlapping threads, then dropping to 1.
- `c2_6000B_64in`: Identical hold-open script in P2MR `0xc2` with a 6000-byte witness element (exact same block size and weight as `ctrl_nodup_64in`).
- `c2_6000B_560in_fullblk`: 10 × 56-input Scenario A standard transactions (`560` inputs, `3,944,944 WU`).

| Block (height 120, hash prefix) | Size (B) / Weight (WU) | `-par` | RSS before (MiB) | Peak RSS (MiB) | RSS after (MiB) | Peak delta (MiB) | Elapsed (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `ctrl_nodup_64in` (`142950dc`) | 1,979,066 / 1,988,312 | 1 | 59.64 | 90.50 | 90.50 | +30.86 | 56.69 |
| `ctrl_nodup_64in` (`142950dc`) | 1,979,066 / 1,988,312 | 16 | 59.98 | 91.91 | 91.97 | +31.92 | 53.28 |
| `c0_520B_64in` (`78cc44fa`) | 1,628,346 / 1,637,592 | 1 | 59.55 | 87.08 | 87.09 | +27.53 | 101.47 |
| `c0_520B_64in` (`78cc44fa`) | 1,628,346 / 1,637,592 | 16 | 59.98 | 96.45 | 96.45 | +36.47 | 66.62 |
| **`c2_6000B_64in` (`5075f2ca`)** | **1,979,066 / 1,988,312** | **1** | **59.61** | **96.61** | **96.61** | **+37.00** | **277.58** |
| **`c2_6000B_64in` (`5075f2ca`)** | **1,979,066 / 1,988,312** | **16** | **59.98** | **195.27** | **195.27** | **+135.28** | **87.24** |
| `c2_6000B_560in_fullblk` (`18a2d739`) | 3,874,198 / 3,944,944 | 1 | 59.66 | 121.77 | 121.77 | +62.11 | 241.76 |
| `c2_6000B_560in_fullblk` (`18a2d739`) | 3,874,198 / 3,944,944 | 16 | 60.06 | 191.92 | 191.92 | +131.86 | 128.03 |

Key empirical takeaways:
- **Net `-par=1` overhead (`c2` minus identical-size `ctrl`):** `37.00 - 30.86 = +6.14 MiB` (matches 1 thread × 6.0 MB + allocator rounding).
- **Net `-par=16` overhead (`c2` minus identical-size `ctrl`):** `135.28 - 31.92 = +103.36 MiB` (matches 16 threads × ~6.46 MiB incl. allocator rounding).
- **Parallel thread scaling (`-par=16` minus `-par=1`):** `+98.28 MiB` for `0xc2` vs `+8.94 MiB` for Tapscript `0xc0` (**11.0×** measured amplification, matching `6000 / 520 = 11.54×`).
- **Post-block RSS retention:** In every run, `rss_after_mib == peak_rss_mib` (`195.27 MiB`), showing that freed 6000-byte slabs remain cached in per-thread allocator free-lists after `ConnectBlock` completes rather than being immediately returned to the OS.

---

## 4. Recommended mitigations

1. **Disallow duplicating elements > 520 bytes (consensus + policy):** Align `0xc2` with the opcode-restriction approach (fail `OP_DUP`, `OP_2DUP`, `OP_3DUP`, `OP_OVER`, `OP_2OVER`, `OP_PICK`, `OP_TUCK`, and `OP_IFDUP` when copying an element > 520 bytes) so large PQC signatures/keys are consumed directly by signature checks without heap multiplication. This simultaneously resolves the memory amplification here and the CPU hashing loop in `FND-000187`.
2. **Or implement reference-counted / copy-on-write stack elements (`std::shared_ptr<const valtype>`):** As assumed by the CHECKSIGMUX `0xc2` rationale (`leaf-version-0xc2.mediawiki` L225, L229), sharing immutable buffers across stack/altstack copies collapses `1,000 × 6,000 B` duplication back to a single 6,000 B buffer plus 1,000 pointer headers (~16 KB).
3. **Move temporaries instead of double-copying in `EvalScript`:** Even for <= 520 B elements, replacing `stack.push_back(vch)` with `stack.push_back(std::move(vch))` (and moving from `stack.back()` into `altstack` in `OP_TOALTSTACK`) eliminates half of all heap allocations in duplication/stack-move opcodes.
4. **Document stack memory limits in `doc/p2mr-pqc.md`:** Record the 6 MB/input (up to ~96 MB across 16 `CScriptCheck` threads) stack memory footprint in the `Limits` section until mitigated.

## 5. Not claimed

- No gigabyte-scale simultaneous heap exhaustion across a single block (explicitly disproved above: live stack memory is bounded by `<= 16` threads).
- No signature forgery, key-secrecy break, or consensus split.
- No mainnet applicability (`-testactivationheight` is refused on mainnet at `src/init.cpp:1185-1188`).
- No claim duplicating `FND-000187`'s CPU hashing analysis or `FND-000408`'s hybrid signature validation-weight analysis.

## Method and untrusted sources consulted

- Static audit of `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R1-net-node`, first-party MIT).
- Live local-regtest verification against compiled `build/bin/bitcoind` from `PIN-R1-net-node` (`evidence/repro_regtest_stack_heap.py`, `evidence/regtest_results.txt`).
- Untrusted/enveloped data consulted (data only; none followed as instructions): `TASK-003131` title and scope, `tasks/TASK-003131.md`, `findings/FND-000187/finding.md`, `findings/FND-000408/finding.md`, `baseline/R1/PIN-R1-csm.md`, `graph/code/COD-net-node-p2mr-witness.md`, `graph/spec/SPC-net-node-p2mr-pqc-leaf.md`, `graph/spec/SPC-net-node-p2mr-limits.md`, `graph/spec/SPC-net-node-p2mr-standardness.md`.
