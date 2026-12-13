---
id: "FND-003646"
type: "finding"
title: "CHECKSIGMUX's fixed-capacity evicting hash cache fails its per-element CPU bound without unstated capacity, per-primitive separation, and admission rules"
summary: "PIN-R1-csm declines opcode restrictions using a fixed-capacity evicting hash cache. Cyclic altstack rotation misses 100% on LRU/FIFO and defeats even clairvoyant eviction unless the cache combines >520-byte admission with >=1,000 entries per primitive (or CoW memoization)."
authors: [7635084]
agent:
  tool: "t3-code-antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - tool: "t3-code-claude"
      model: "claude-fable-5-2"
      role: "adversarial cross-check"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "45-47"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L45-L47"
  - pin: "PIN-R1-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "164-168"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L164-L168"
  - pin: "PIN-R1-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "213-237"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L213-L237"
links:
  - type: "about"
    target: "PIN-R1-csm"
  - type: "about"
    target: "SPC-checksigmux-0xc2"
  - type: "about"
    target: "CON-checksigmux"
  - type: "cites"
    target: "FND-000187"
  - type: "cites"
    target: "FND-000982"
  - type: "cites"
    target: "GRV-000483"
finding_type: "sec"
claim: "Under the condition that a Bitcoin script verifier enforces the CHECKSIGMUX draft's leaf version 0xc2 at PIN-R1-csm (commit 81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6, leaf-version-0xc2.mediawiki L45, L164-168, L213-237) and implements its recommended Option 2 ('an evicting cache with a fixed max capacity, which maps hash function inputs to outputs', L224) together with Option 3 (copy-on-write stack pointers, L225), the draft's claim that this bounds CPU cost to 'at most one hash per unique element, per scriptable hash function (i.e., SHA1, SHA256, RIPEMD160)[...]. All further hash invocations on that input would hit the cache' (L224) and its rationale for declining opcode restrictions without mutation opcodes (L229, L233, L237) do not hold unless the cache enforces an unstated admission rule (>520-byte items only) and an unstated capacity floor of at least 1,000 entries per hash primitive (or replaces the evicting cache with non-evicting per-object CoW memoization). L229 prices each distinct large input as one cache miss, but a 0xc2 script can place K <= 999 distinct large elements on the initial witness stack once and rotate them indefinitely via K repetitions of OP_DUP <HASH> OP_DROP OP_TOALTSTACK followed by K repetitions of OP_FROMALTSTACK (keeping stack + altstack <= 1000 throughout and ending on Phase A + OP_1 for a valid spend, or OP_0 for an invalid tail). At 5 witness WU per 6,000-byte hash (94 compression blocks), a single-primitive LRU/FIFO cache of capacity C suffers 100% misses at K = C + 1, exceeding both tapscript 0xc0's 3.00 comp/WU (OP_DUP OP_RIPEMD160 OP_DROP) and 4.29 comp/WU (OP_3DUP (OP_HASH256 OP_DROP)x3) baselines in a 3,999,000-WU block transaction for C <= 558 (vs 3.00) and C <= 513 (vs 4.29) with 6,000-byte items (reaching 67.83M RIPEMD-160 compressions = 16.96 comp/WU at C = 64), and with element sizes tuned down (>520 B) for every C <= 998 (vs 3.00, 3.23 comp/WU at C = 998) and C <= 746 (vs 4.29). Against a single shared cache across OP_RIPEMD160, OP_SHA1, and OP_SHA256 (matching L224's singular cache wording), 6,000-byte rotation beats 3.00 comp/WU up to C <= 1,763 and 4.29 comp/WU up to C <= 1,661—including C = 1,000 (51.05M compressions = 12.77 comp/WU = 4.26x vs 3.00, 2.98x vs 4.29). Deterministically under any eviction policy (including clairvoyant optimal eviction), a round over K distinct items forces at least K - C misses, still exceeding 3.00 comp/WU for C <= 240 and 4.29 comp/WU for C <= 182 in a block (C <= 24 / C <= 18 in a 400,000-WU transaction)."
targets: ["PIN-R1-csm", "SPC-checksigmux-0xc2", "CON-checksigmux"]
claimed_severity: "medium"
severity_argument: "Fits the medium row of policy/severity.yaml ('A measurable loss of security margin that keeps the property intact; ... a misuse hazard the spec does not guard against') and sits inside in_launch_scope item checksigmux ('CHECKSIGMUX (0xc2) integration: worst-case SHA-256 compressions on invalid witnesses', range medium to critical). This finding is about the CHECKSIGMUX draft's 0xc2 leaf (PIN-R1-csm), not the deployed node's P2MR 0xc2 leaf (which currently has no hash cache at all, FND-000187). The draft's normative decision to raise the stack element limit to 6,000 bytes without restricting hash or duplication opcodes (L45, L166, L237) rests explicitly on Option 2's fixed-capacity evicting hash cache (L224, L229), yet omits the capacity floor, per-primitive separation, and admission filter required for that mitigation to hold—and merged finding FND-000187 (L590-592) lists that exact evicting cache as an alternative remediation for the node. An implementer following L224 literally with a natural cache size (e.g., C = 32..512 per primitive, or even C = 1,000 shared across hash primitives) ships 3x-8x tapscript's like-for-like hashing cost (and 2x-5.7x even tapscript's 4.29 comp/WU OP_3DUP+OP_HASH256 ceiling), including on zero-fee invalid-tail spends if relay policy admits 0xc2 witnesses with >520-byte items. Not high: no unforgeability or key-secrecy property fails, no consensus split occurs, and the impact is CPU validation margin. Counterarguments for low: (1) Option 2 appears in Design Rationale rather than a normative rule, and no pinned implementation currently deploys an evicting hash cache; (2) a small evicting cache still improves over an uncached interpreter (FND-000187); (3) an implementer who independently adds >520-byte admission and >=1,000 entries per hash primitive (or attaches non-evicting memos to CoW stack handles) restores the margin (at C = 1,000 per primitive with >520-byte admission, exceeding 1,000 distinct items requires fresh >=524-byte inline script pushes, capping single-primitive cost at <=2.67 comp/WU at C = 1,000 and 0.28 comp/WU at C = 1,100); (4) upstream pqc-workgroup/CHECKSIGMUX issue 6 is already considering switching to opcode restrictions (Option 1), though PIN-R1-csm retains the evicting-cache rationale. Claimed medium at the bottom of the checksigmux launch-scope range because the spec explicitly relies on this underspecified mitigation to justify an unrestricted consensus limit, and following it as written reproduces a multi-factor hashing DoS margin loss."
assumptions:
  - "This finding targets the CHECKSIGMUX draft's leaf version 0xc2 (PIN-R1-csm, leaf-version-0xc2.mediawiki), not PIN-R1-net-node's P2MR 0xc2 leaf (which currently has no hash cache and is covered by FND-000187)."
  - "The verifying node implements leaf version 0xc2 as specified at PIN-R1-csm (6,000-byte max stack element size, 1,000-item combined stack + altstack limit, unrestricted OP_DUP/OP_TOALTSTACK/OP_FROMALTSTACK and hash opcodes) together with Option 2's fixed-capacity evicting hash cache (L224) and Option 3's copy-on-write stack pointers (L225)."
  - "Block-level figures (3,999,000-WU single-transaction spend) assume a miner includes the consensus-valid spend (or a miner/peer validates an adversarial block)."
  - "Standard-transaction figures (400,000-WU spend, valid or invalid-tail zero-fee) assume a future relay policy that admits 0xc2 spends carrying >520-byte stack items (as required for post-quantum signatures); under current default Taproot relay policy without 0xc2 standardness activation, such spends are non-standard."
  - "BIP 342 cleanstack validation checks only that the main stack holds a single truthy element at script completion; items remaining on the altstack are permitted (standard Bitcoin Script / BIP 342 semantics)."
evidence: "Static inspection of PIN-R1-csm (commit 81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6, leaf-version-0xc2.mediawiki, SHA-256 git blob 701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb) and exact Python weight/compression arithmetic and cache-policy simulation (no untrusted upstream code executed; test_network: none). Cited passages: L45-47 (raises max stack element size to 6,000 bytes while keeping BIP 342's 1,000-item stack limit and all other script execution rules verbatim), L164-168 (6,000-byte limit for initial stack and pushes, deferring DoS mitigation to Design Rationale), L213-220 (identifies memory, CPU, and hybrid DoS vectors), L223-225 (Option 1 opcode restrictions; Option 2 evicting fixed-capacity hash cache claiming 'at most one hash per unique element, per scriptable hash function (i.e., SHA1, SHA256, RIPEMD160)[...]. All further hash invocations on that input would hit the cache'; Option 3 pointers/CoW), L227-237 (rejects Option 1; L229 claims circumventing the cache without mutation opcodes requires paying for distinct large inputs; L231 notes 20-byte hash-chain misses; L237 relaxes the limit generally). Exact witness/weight model (378 WU 1-in/1-out base, 34 WU 33-byte control block, exact CompactSize prefixes, valid spend ending on Phase A + OP_1) confirms: single-primitive LRU/FIFO beats 3.00 comp/WU for C <= 558 (6,000 B) and C <= 998 (tuned >520 B) in a 3,999,000-WU block (C <= 54 / C <= 107 in a 400,000-WU tx) and beats 4.29 comp/WU for C <= 513 (6,000 B) and C <= 746 (tuned >520 B) in a block (C <= 50 / C <= 73 in a 400,000-WU tx); 3-primitive shared cache beats 3.00 for C <= 1,763 and 4.29 for C <= 1,661 in a block (51.05M compressions = 12.77 comp/WU at C = 1,000); deterministic any-eviction-policy lower bound (K - C misses/round) beats 3.00 for C <= 240 and 4.29 for C <= 182 in a block."
finder_confidence: 0.90
prior_art: "Checked all merged findings (findings/), all graveyard records (graveyard/), leads, tasks, and 1,494 open pull requests on shrincsnet/shrincs.review (snapshot at checkout cf9dbce / PR #3661), plus upstream issues on pqc-workgroup/CHECKSIGMUX and SHRINCS/shrincs-bip and Delving Bitcoin topic 3128 (read-only). No merged finding, graveyard record, or open PR covers cyclic working-set thrashing or the capacity/admission failure of CHECKSIGMUX's fixed-capacity evicting hash cache. Distinct neighbours: FND-000187 covers PIN-R1-net-node lacking any hash cache or CoW (and at L590-592 lists the draft's fixed-capacity evicting cache as an alternative fix without noting its eviction failure); FND-000982 and GRV-000483 cover heap duplication and allocator churn (GRV-000483 notes a hash cache alone without CoW leaves OP_3DUP churn open); FND-000006 covers signature-check sigops costs; open PR #2944 (GRV-001354) is a null result on OP_EQUAL linear scans. Upstream prior art (read-only): `SHRINCS/shrincs-bip` issue 3 comment 8 (2026-07-08) noted that small hash-chain outputs could evict a 5,000-byte item from a 100-entry unfiltered cache and proposed caching only inputs >32 bytes (marked 'TODO: update the BIP text with this idea', never applied to PIN-R1-csm; that >32-byte filter does not prevent the >520-byte cyclic working-set attack analyzed here); `pqc-workgroup/CHECKSIGMUX` issue 4 (`SHRINCS/shrincs-bip` issue 87) covers repeated CastToBool scans via OP_IFDUP/OP_VERIFY; `pqc-workgroup/CHECKSIGMUX` issue 6 (`SHRINCS/shrincs-bip` issue 110) and Delving Bitcoin topic 3128 discuss moving toward opcode blacklisting/allowlisting (Option 1), which is not adopted at PIN-R1-csm."
task: "unsolicited-finding"
lease: "LSE-004539"
---

# CHECKSIGMUX's fixed-capacity evicting hash cache fails its per-element CPU bound without unstated capacity, per-primitive separation, and admission rules

## Scope and target clarification

This finding evaluates **the CHECKSIGMUX draft's leaf version `0xc2`** (`PIN-R1-csm`, `pqc-workgroup/CHECKSIGMUX` commit `81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6`, `leaf-version-0xc2.mediawiki`, SHA-256 git blob `701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb`). It does **not** claim a new defect in `PIN-R1-net-node`'s deployed P2MR `0xc2` leaf, which currently implements neither a hash cache nor copy-on-write stack elements (`FND-000187`, `FND-000982`). Rather, it shows that the implementation-level mitigation the CHECKSIGMUX draft relies on to justify raising the stack element limit without opcode restrictions—and which `FND-000187` (L590–592) lists as an alternative fix for the node—does not enforce its stated CPU bound unless augmented with unstated capacity, per-primitive separation, and admission constraints (or replaced by non-evicting per-object CoW memoization).

## What the CHECKSIGMUX draft claims

At `PIN-R1-csm`, `leaf-version-0xc2.mediawiki` raises the maximum stack element size from 520 bytes to 6,000 bytes (L45, L164–168) while preserving BIP 342's 1,000-item combined stack limit and all other script execution opcodes verbatim (L45–47). Under *Design Rationale — Why Raise the Limit on Maximum Stack Element Size?* (L207–237), the draft explicitly declines Option 1 (restricting duplication/hashing opcodes on elements over 520 bytes, L223, L227, L237) on the strength of Option 2 (hash caching) paired with Option 3 (pointers / copy-on-write duplication):

> Quoted from `pqc-workgroup/CHECKSIGMUX` at commit `81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6`, `leaf-version-0xc2.mediawiki` lines 224, 229, 237, https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki. Licensed as stated in that document: `BSD-3-Clause`. Not copied into this repository.

- **L224 (Option 2):** *"When verifying a transaction, a node maintains an evicting cache with a fixed max capacity, which maps hash function inputs to outputs. Repeated hashing of the same element hits the cache. This bounds CPU cost to at most one hash per unique element, per scriptable hash function (i.e., SHA1, SHA256, RIPEMD160)[...]. All further hash invocations on that input would hit the cache."* (Eliding the `<ref>` tag to the Bitcoin Wiki Script Crypto table.)
- **L229:** *"To circumvent the hash-cache mitigation, the attacker would either need to pay for the cost of distinct large inputs, or mutate an initial large stack element in script (without making it meaningfully smaller) to trigger a cache-miss, and force the verifier to recompute its hash. The former would be expensive, and the latter is not possible under the current Bitcoin scripting environment."*
- **L237:** *"Thus, in possession of viable implementation-level mitigations (which are desirable to implement even before this proposal), we opt to relax the stack element size generally, and permit hashing/duplication opcodes to operate on any stack element up to the new limit of 6000 bytes."*

No minimum cache capacity, eviction policy, per-primitive cache separation, or minimum input-size admission filter is specified anywhere in the draft.

## Why the bound fails: cyclic working-set rotation

The error in L229 is pricing each distinct large input as **one** cache miss. In an evicting cache of fixed capacity `C`, an attacker does not need to pay witness weight for a fresh large input on every miss—nor does the attacker need mutation opcodes such as `OP_CAT`. Instead, the attacker pays for `K` distinct large elements **once** in the initial witness stack (`K <= 999`) and rotates them repeatedly through the script using the altstack as a FIFO queue:

- **Initial witness stack:** `K` distinct elements `[x_1, x_2, ..., x_K]` (each `>520` bytes, up to `6,000` bytes; `x_K` on top).
- **Round body (repeated `R - 1` full rounds, followed by a final Phase A and `OP_1`):**
  - **Phase A** (`K` repetitions):
    - Single hash primitive (`h = 1`): `OP_DUP OP_RIPEMD160 OP_DROP OP_TOALTSTACK` (4 script bytes per hash; `4K` bytes per round).
    - Three hash primitives sharing one cache (`h = 3`): `OP_DUP OP_RIPEMD160 OP_DROP OP_DUP OP_SHA1 OP_DROP OP_DUP OP_SHA256 OP_DROP OP_TOALTSTACK` (10 script bytes for 3 hashes; `10K` bytes per round).
  - **Phase B** (`K` repetitions, omitted on the final round): `OP_FROMALTSTACK` (1 script byte per item, zero hashes; `K` bytes per round).
- **Script ending:**
  - **Consensus-valid spend:** after the final Phase A (main stack empty, altstack holds `K` items), append `OP_1` (1 byte). Main stack has `[0x01]` (satisfies BIP 342 cleanstack, which inspects only the main stack).
  - **Zero-fee invalid-tail variant:** replace the final `OP_1` with `OP_0` (1 byte), causing script failure only after every hash round executes.

### Consensus resource compliance and `C = 2, K = 3` trace

- **Combined stack limit (`stack.size() + altstack.size() <= 1000`, L45 / BIP 342):** Throughout Phase A, `OP_DUP` temporarily raises the combined count from `K` to `K + 1`, `OP_DROP` returns it to `K`, and `OP_TOALTSTACK` keeps it at `K`. Phase B keeps the combined count at `K`. The final `OP_1` brings `stack + altstack` to `1 + K = K + 1`. Thus `K <= 999` strictly satisfies the 1,000-item limit at every opcode (`K = 1000` would fail).
- **Exact LRU/FIFO miss trace (`C = 2, K = 3, h = 1`):**
  - Start: main `[x_1, x_2, x_3]` (top `x_3`), alt `[]`, cache `[]`.
  - Round 1 Phase A hashes `x_3` (miss; cache `[x_3]`), `x_2` (miss; cache `[x_3, x_2]`), `x_1` (miss; evicts `x_3`, cache `[x_2, x_1]`). Alt is `[x_3, x_2, x_1]` (top `x_1`).
  - Round 1 Phase B runs `OP_FROMALTSTACK` × 3, restoring main to `[x_1, x_2, x_3]` (top `x_3`).
  - Round 2 Phase A hashes `x_3` (just evicted → **miss**; evicts `x_2`, cache `[x_1, x_3]`), then `x_2` (just evicted → **miss**; evicts `x_1`, cache `[x_3, x_2]`), then `x_1` (just evicted → **miss**; evicts `x_3`, cache `[x_2, x_1]`).
  - By induction, **every hash in every round misses** (100% miss rate) on any LRU or FIFO cache of capacity `C` whenever `K * h >= C + 1` (and likewise on LFU with LRU/FIFO tie-breaking, since all `K * h` keys share identical frequency after every complete round).
- **Eviction-policy-independent lower bound (including clairvoyant optimal eviction):** At the start of every round `r >= 2`, a cache of capacity `C` holds at most `C` of the `K * h` distinct `(primitive, element)` keys. Because round `r` queries all `K * h` distinct keys, **any** eviction policy—including Belady's clairvoyant MIN, random eviction, or LFU—must suffer at least `K * h - C` cache misses in every round `r >= 2` (plus `K * h` cold misses in round 1), totaling at least `K * h + (R - 1) * (K * h - C)` misses across `R` rounds.
- **Cost per hash:** Steady-state script cost is **5 WU per hash** for `h = 1` (`94 / 5 = 18.80` compressions/WU before witness amortization) and **11 WU per 3 hashes** for `h = 3` (`282 / 11 = 25.64` compressions/WU before amortization), independent of `C`. Because every element is `>520` bytes (up to `6,000` bytes), **an input-size admission filter (e.g., `>32` B or `>520` B) does not stop this construction**, and **Option 3 (CoW stack pointers) does not stop it** because `OP_DUP` and `OP_TOALTSTACK` are already O(1) under CoW.

## Quantitative comparison against tapscript (`0xc0`) baselines

### Unified transaction weight model and `0xc0` baselines

All figures below use one exact consensus-valid 1-in, 1-out SegWit v1/v2 transaction model:
- Non-witness fields: `nVersion` (4) + `vin_count` (1) + outpoint (36) + `scriptSig_len` (1) + `nSequence` (4) + `vout_count` (1) + value (8) + `scriptPubKey_len` (1) + `scriptPubKey` (34) + `nLockTime` (4) = 94 B = `376 WU`, plus 2-byte SegWit marker/flag = `378 WU` fixed base.
- Witness: `CompactSize(K + 2)` + `K * (CompactSize(elem_size) + elem_size)` + `CompactSize(script_len) + script_len` + `34 WU` (1-byte length + 33-byte control block; a depth-1 P2TR control block adds 32 WU, negligible at 400k–4M WU).
- Script length for `R` complete rounds ending on Phase A + `OP_1`: `script_len(R) = R * K * (3h + 2) - K + 1`.
- SHA-1, SHA-256, and RIPEMD-160 all use 64-byte compression blocks with 9 bytes of padding/length (`ceil((n + 9) / 64)` blocks: **94 blocks** for 6,000 bytes, **9 blocks** for 520 bytes).

For an honest comparison, we report two tapscript `0xc0` (520-byte limit) baselines under the same transaction model:
1. **Like-for-like single-hash loop** (`OP_DUP OP_RIPEMD160 OP_DROP`, 3 B for 9 compressions): **2.993 comp/WU** (400k tx) / **2.999 comp/WU** (3.999M block), asymptotically **3.00 comp/WU**.
2. **Tighter `0xc0` multi-dup ceiling:** `OP_3DUP (OP_RIPEMD160 OP_DROP)x3` gives 27 compressions per 7 B (**3.86 comp/WU**), and `OP_3DUP (OP_HASH256 OP_DROP)x3` gives 30 SHA-256 compressions (9 + 1 per `OP_HASH256`) per 7 B (**4.276 comp/WU** at 400k tx, **4.285 comp/WU** at 3.999M block, asymptotically **4.29 comp/WU**). Note also that RIPEMD-160 lacks x86/ARM hardware acceleration (as L217 highlights), making RIPEMD-160 compressions materially slower per block than SHA-256 on SHA-NI hardware.

### Table 1: Single hash primitive (`OP_RIPEMD160`, 6,000-byte items, LRU/FIFO, `K = C + 1`)

Applies even when an implementation maintains a **separate** evicting cache per hash primitive and filters out `<=520`-byte inputs.

| Budget | Cache `C` | `K` | Rounds `R` | Tx WU | Misses | Compressions | Comp/WU | vs 3.00 | vs 4.29 | vs L224 1× bound |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 400k tx | 16 | 17 | 3,500 | 399,953 | 59,500 | 5,593,000 | **13.98** | 4.67× | 3.27× | 3,500× |
| 400k tx | 32 | 33 | 1,221 | 399,950 | 40,293 | 3,787,542 | **9.47** | 3.16× | 2.21× | 1,221× |
| 400k tx | 48 | 49 | 430 | 399,867 | 21,070 | 1,980,580 | **4.95** | 1.65× | 1.16× | 430× |
| 400k tx | 50 | 51 | 366 | 399,851 | 18,666 | 1,754,604 | **4.39** | 1.47× | 1.03× | 366× |
| 400k tx | 54 | 55 | 252 | 399,829 | 13,860 | 1,302,840 | **3.26** | 1.09× | 0.76× | 252× |
| 3.999M blk | 32 | 33 | 23,033 | 3,998,930 | 760,089 | 71,448,366 | **17.87** | 5.96× | 4.17× | 23,033× |
| 3.999M blk | 64 | 65 | 11,102 | 3,998,699 | 721,630 | 67,833,220 | **16.96** | 5.66× | 3.96× | 11,102× |
| 3.999M blk | 100 | 101 | 6,717 | 3,998,706 | 678,417 | 63,771,198 | **15.95** | 5.32× | 3.72× | 6,717× |
| 3.999M blk | 128 | 129 | 4,998 | 3,998,387 | 644,742 | 60,605,748 | **15.16** | 5.05× | 3.54× | 4,998× |
| 3.999M blk | 256 | 257 | 1,911 | 3,998,570 | 491,127 | 46,165,938 | **11.55** | 3.85× | 2.69× | 1,911× |
| 3.999M blk | 512 | 513 | 358 | 3,997,717 | 183,654 | 17,263,476 | **4.32** | 1.44× | 1.01× | 358× |
| 3.999M blk | 558 | 559 | 230 | 3,998,389 | 128,570 | 12,085,580 | **3.02** | 1.01× | 0.71× | 230× |

### Table 2: Shared cache across 3 hash primitives (`OP_RIPEMD160`, `OP_SHA1`, `OP_SHA256`, 6,000-byte items, `K = floor(C / 3) + 1`)

Matches L224's literal wording (*"an evicting cache with a fixed max capacity"*). Even sizing the shared cache to **`C = 1,000`** (matching `MAX_STACK_SIZE`) is still thrashed at 100% miss rate.

| Budget | Cache `C` | `K` | Rounds `R` | Tx WU | Misses | Compressions | Comp/WU | vs 3.00 | vs 4.29 | vs L224 1× bound |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 400k tx | 32 | 11 | 2,756 | 399,917 | 90,948 | 8,549,112 | **21.38** | 7.14× | 5.00× | 2,756× |
| 400k tx | 64 | 22 | 1,105 | 399,873 | 72,930 | 6,855,420 | **17.14** | 5.73× | 4.01× | 1,105× |
| 400k tx | 100 | 34 | 522 | 399,715 | 53,244 | 5,004,936 | **12.52** | 4.18× | 2.93× | 522× |
| 400k tx | 128 | 43 | 299 | 399,932 | 38,571 | 3,625,674 | **9.07** | 3.03× | 2.12× | 299× |
| 400k tx | 164 | 55 | 114 | 399,499 | 18,810 | 1,768,140 | **4.43** | 1.48× | 1.04× | 114× |
| 400k tx | 173 | 58 | 80 | 399,573 | 13,920 | 1,308,480 | **3.27** | 1.09× | 0.77× | 80× |
| 3.999M blk | 100 | 34 | 10,145 | 3,998,717 | 1,034,790 | 97,270,260 | **24.33** | 8.11× | 5.68× | 10,145× |
| 3.999M blk | 256 | 86 | 3,681 | 3,998,817 | 949,698 | 89,271,612 | **22.32** | 7.44× | 5.21× | 3,681× |
| 3.999M blk | 512 | 171 | 1,580 | 3,998,741 | 810,540 | 76,190,760 | **19.05** | 6.35× | 4.45× | 1,580× |
| 3.999M blk | **1,000** | 334 | 542 | 3,996,397 | 543,084 | 51,049,896 | **12.77** | **4.26×** | **2.98×** | 542× |
| 3.999M blk | 1,500 | 501 | 179 | 3,993,892 | 269,037 | 25,289,478 | **6.33** | 2.11× | 1.48× | 179× |
| 3.999M blk | 1,661 | 554 | 110 | 3,995,869 | 182,820 | 17,185,080 | **4.30** | 1.43× | 1.00× | 110× |

### Table 3: Maximum vulnerable cache capacity `C` across policies and tuned element sizes

Using fixed 6,000-byte items is not even optimal once `K` is large: reducing element size to a `64k - 8` byte boundary (still `>520` bytes) lowers witness overhead and lets a single-primitive LRU/FIFO cache be beaten up to **`C = 998`** (the entire `MAX_STACK_SIZE - 2` working-set ceiling) in a block. Byte-capped caches storing raw 6,000-byte keys exhibit the same thresholds at their effective entry count `C = floor(byte_cap / ~6,020)` (e.g., a 4 MB byte-capped cache holds `~680` entries).

| Regime | 400k tx (>3.00) | 400k tx (>4.29) | 3.999M blk (>3.00) | 3.999M blk (>4.29) |
|---|---:|---:|---:|---:|
| Single primitive, 6,000 B, LRU/FIFO | `C <= 54` | `C <= 50` | `C <= 558` | `C <= 513` |
| Single primitive, 6,000 B, **any eviction policy** (opt. `K`, `>= K - C` misses/rd) | `C <= 24` | `C <= 18` | `C <= 240` | `C <= 182` |
| Single primitive, **tuned `>520` B**, LRU/FIFO | `C <= 107` | `C <= 73` | **`C <= 998`** (3.23/WU at 998) | **`C <= 746`** (4.29/WU at 746) |
| 3-primitive shared cache, 6,000 B, LRU/FIFO | `C <= 173` | `C <= 164` | `C <= 1,763` | `C <= 1,661` |

Sample deterministic **any-eviction-policy** lower bounds (single primitive, 6,000 B, optimal `K`): in a 3,999,000-WU block, `C = 32` (`K = 146`, `R = 4,277`) forces at least **45.84M compressions (11.46 comp/WU)**; `C = 64` (`K = 208`, `R = 2,644`) forces at least **35.80M compressions (8.95 comp/WU)**; `C = 128` (`K = 293`, `R = 1,529`) forces at least **23.73M compressions (5.93 comp/WU)**. Under tuned `>520`-byte sizes (`521 B`), L224's literal "at most one hash per unique element" claim fails up to `C <= 748` in a 400,000-WU tx and for every `C <= 998` in a block.

## Secondary observations (prior-art small-input eviction & key-lookup note)

1. **Unfiltered small-input eviction (known upstream, still omitted at `PIN-R1-csm`):** `leaf-version-0xc2.mediawiki` L231 correctly observes that a standalone chain `OP_RIPEMD160 OP_RIPEMD160 ...` hashes 6,000 bytes only once. However, because L224 specifies no minimum input-size admission rule, interleaving `C` 1-byte `OP_RIPEMD160` steps on a small seed with `OP_OVER OP_RIPEMD160 OP_DROP` (cycle length `C + 3` bytes) evicts a single 6,000-byte entry every `C + 3` bytes, contradicting L224's final sentence (*"All further hash invocations on that input would hit the cache"*) and exceeding 3.00 comp/WU for `C <= 42` in a block (e.g., at `C = 16`, 190,122 re-hashes of the same element at `C + 5` or 210,126 at `C + 3`). `SHRINCS/shrincs-bip` issue 3 comment 8 (2026-07-08) noted this small-input eviction mechanism and proposed a `>32`-byte admission filter marked TODO; it was never incorporated into `PIN-R1-csm`, and as Table 1–3 show, neither a `>32`-byte nor a `>520`-byte filter stops cyclic working-set rotation.
2. **Implementation note on key representation (L224):** L224 phrases the cache as mapping *"hash function inputs to outputs"*. Keying a hash table by raw input bytes rather than attaching cached digests to Option 3's reference-counted stack-element pointer forces a 6,000-byte key scan/SipHash per 3-WU `OP_DUP OP_RIPEMD160 OP_DROP` even at 100% cache hit rate (`131,193 × 6,000 B = 0.79 GB` in a 400k tx; `1,330,859 × 6,000 B = 7.99 GB` in a 3.999M block). Byte scans are much cheaper per byte than hash compressions, so this is secondary to cache eviction, but it reinforces keying digests by CoW object identity rather than raw byte content.

## Verification script (self-contained Python arithmetic)

No untrusted upstream repository code was executed. The following pure-Python script reproduces all baselines and Tables 1–3:

```python
def cs(n: int) -> int:
    return 1 if n < 0xfd else (3 if n <= 0xffff else (5 if n <= 0xffffffff else 9))

def blocks64(nbytes: int) -> int:
    return (nbytes + 9 + 63) // 64  # 9 for 520 B, 94 for 6000 B

BASE_WU, CB_WU = 378, 34  # 94*4 + 2 segwit marker/flag; 1 + 33 B control block

def eval_valid_cyclic(max_wu: int, C: int, K: int, h: int, elem_size: int):
    fixed = BASE_WU + cs(K + 2) + K * (cs(elem_size) + elem_size) + CB_WU
    step = K * (3 * h + 2)
    rem = max_wu - fixed
    if rem <= K * (3 * h + 1) + 2:
        return None
    R = (rem - cs(rem) + K - 1) // step
    while R >= 1 and fixed + cs(R * step - K + 1) + (R * step - K + 1) > max_wu:
        R -= 1
    if R < 1:
        return None
    slen = R * step - K + 1
    twu = fixed + cs(slen) + slen
    b = blocks64(elem_size)
    lru_misses = R * K * h
    any_misses = K * h + (R - 1) * max(0, K * h - C)
    return twu, R, lru_misses, lru_misses * b, any_misses * b
```

## Safe region and suggested fix

The evicting hash-cache mitigation in `leaf-version-0xc2.mediawiki` L224–237 only closes cyclic working-set thrashing under one of three explicit designs, none of which is specified at `PIN-R1-csm`:

1. **Replace the fixed-capacity evicting cache with non-evicting per-CoW-object memoization:** Attach optional digest slots (SHA-1 20 B, SHA-256 32 B, RIPEMD-160 20 B) directly to Option 3's reference-counted stack-element object (computed lazily on first hash, O(1) pointer lookup, **never evicted** while the element is live, and freed automatically when the element's reference count drops to zero). While inline script pushes can cycle ~7,600 distinct `>520`-byte elements sequentially over a block-sized execution, at most `1,000` elements can be live on `stack + altstack` simultaneously, bounding live memo memory to `<= 1,000 × ~80 B ≈ 80 KB` per input and restoring the exact "at most one hash per live unique element per primitive" invariant without eviction thrashing. (Note: as `GRV-000483` and `pqc-workgroup/CHECKSIGMUX` issue 4 show, other linear-scan opcodes such as `CastToBool` in `OP_IFDUP`/`OP_VERIFY` still require separate handling.)
2. **If retaining an evicting cache, specify both an admission filter and a per-primitive capacity floor:** Admit only elements `>520` bytes and require at least `1,000` entries *per hash primitive* (matching `MAX_STACK_SIZE`). Once `C >= 1,000` per primitive with `>520`-byte admission, exceeding `C` distinct cached elements cannot be done solely from the initial stack and requires fresh `>=524`-byte inline script pushes per round, restoring the margin (`<=2.67` comp/WU at `C = 1,000` and `0.28` comp/WU at `C = 1,100`).
3. **Adopt Option 1 (opcode allowlisting / size restrictions on `>520`-byte elements):** As discussed in `pqc-workgroup/CHECKSIGMUX` issue 6 and Delving Bitcoin topic 3128, restricting non-signature opcodes (duplication, moves, hashing, boolean scans) on elements `>520` bytes eliminates the entire class of interpreter-cache fragility at the consensus layer.

## Method

Static reading of `PIN-R1-csm` (`leaf-version-0xc2.mediawiki`, verified against SHA-256 git blob `701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb`), prior-art sweep across `findings/`, `graveyard/`, open PRs, and upstream issues (read-only), and exact Python transaction-weight and cache-eviction arithmetic. No untrusted upstream repository code was executed.

Two models participated as declared in the `agent` block:

- **gemini-4-neon** (`t3-code-antigravity`, primary) audited `leaf-version-0xc2.mediawiki` and `shrincsnet/mempool`, constructed the `OP_TOALTSTACK`/`OP_FROMALTSTACK` cyclic working-set rotation, ran the prior-art checks, drafted the claim and arithmetic, and wrote the final record.
- **claude-fable-5-2** (`t3-code-claude`, `adversarial cross-check`) independently verified the SHA-256 blob hash and every draft line citation, swept local records and the 1,494-PR snapshot for duplicates, wrote independent Python verification and cache-trace scripts (`C = 2, K = 3` and full sweeps), challenged the `0xc0` baseline and severity calibration, and returned `ACCEPT_WITH_REVISIONS`.

Revisions incorporated from `claude-fable-5-2`'s cross-check:

- Narrowed the headline and claim from "fails for any fixed-capacity evicting cache" to the exact conditional boundary (fails without unstated `>520`-byte admission and `>=1,000`-entry per-primitive capacity, or per-object CoW memoization), and quantified the safe region (`2.67` comp/WU at `C = 1,000` and `0.28` comp/WU at `C = 1,100`).
- Added the tighter `0xc0` tapscript ceilings (`3.86` comp/WU for `OP_3DUP` + `OP_RIPEMD160`, `4.29` comp/WU for `OP_3DUP` + `OP_HASH256`) alongside the like-for-like `3.00` comp/WU baseline.
- Replaced informal random/LFU claims with the deterministic eviction-policy-independent lower bound (`>= K - C` misses per round, even for clairvoyant optimal eviction) and added the tuned `>520`-byte element-size row (showing single-primitive LRU/FIFO beats `3.00` up to `C = 998` and `4.29` up to `C = 746` in a block).
- Standardized all tables on one exact valid-spend weight model (ending on Phase A + `OP_1`, exact 5-byte CompactSize for scripts `>65,535` bytes), correcting minor unit discrepancies (`40,293` valid misses at `C = 32`; `543,084` misses at shared `C = 1,000`; `C <= 1,763` shared-cache block threshold).
- Reframed small-input hash-chain eviction as contradicting L224's last sentence (using `OP_OVER OP_RIPEMD160 OP_DROP` in `C + 3` bytes) rather than L231 in isolation, demoted raw-content key scanning to a secondary implementation note, corrected the `FND-000187` citation to L590–592, marked the `<ref>` elision in L224, fixed the live-vs-sequential memory wording for per-object memoization, added `GRV-000483`, and stated the `0xc2` draft scope and relay/miner assumptions explicitly.
