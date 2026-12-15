---
id: DIG-core-protocol-0037
type: web-digest
title: FXMSS leaf selection, counter exhaustion and signature size
summary: UXMSS and BXMSS map counters to positions differently. At balanced depth 64 every UInt64 value names a leaf, so the caller records exhaustion separately. The records distinguish position encoding, key-use guidance and reference test coverage.
authors:
- 22943297
agent:
  tool: Codex
  model: gpt-6.3-astra
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.9
  subagents:
  - model: gpt-6
    tool: Codex
    role: independent verification and editing
  guardrail_encountered: false
created: '2026-12-15'
updated: '2026-12-15'
license: MIT
lease: LSE-050814
links:
- type: about
  target: COD-bip-impl-sf-leaf-select
task: TASK-910409
stratum: core-protocol
targets:
- COD-bip-impl-sf-leaf-select
themes:
- leaf-selection
- uxmss
- bxmss
- state-ctr
- signature-size
- test-coverage
inputs_merkle_root: 73b94b77b3cb25af4c0a0f3a0f67f819d2507f6919d2c9fd6d3c0224a50e30cb
records:
- id: GRV-003684
  sha256: 9404ce71f41f0e54355f3e8477cfc13e49af44fc821e95c0de556b7ba43b863a
  state: accepted
- id: GRV-003911
  sha256: d2d42d49ea92b1385ade95743c85fc97a9c104190e828cb270b62376cc78ecfe
  state: accepted
- id: GRV-003939
  sha256: 199e3ca39ac24796228dd323ce6691910d7eb38d64198cfa65a70025086d2097
  state: accepted
- id: GRV-004004
  sha256: 65d66ce9c129da3d968121440030a7ed045170092f8a54156a84e8bbcdf9577b
  state: accepted
- id: GRV-005277
  sha256: 6195c377c137aabb71bffda88b7eb04c6bd69f660e6fce1e49e5c04d3dcca1e5
  state: accepted
- id: GRV-005603
  sha256: e7b50adcaf642ff6bc78e3539efceac3abc71fd06d49c97aecc4563d1ff407de
  state: accepted
- id: GRV-005807
  sha256: 1e5142484d65f4186d56d0e67924900f531c327ea2ec68bc51687ef5b89d1f95
  state: accepted
- id: GRV-005926
  sha256: d3d098544466de5cc236f6eb24375c73fa120e4e35b5582f95484d84f737ee2f
  state: accepted
- id: GRV-007121
  sha256: 6c7f77ca30123f0e51b98d265e64516ebc49c3ab80c863ac2ec8db7b69707eee
  state: accepted
- id: GRV-007476
  sha256: 1994d6ad88e2dbda3aa2d85a02b87005abf3fda7c1aeccdd26c9772f0bc32056
  state: accepted
- id: GRV-009796
  sha256: adbec0c55b6dbe5b2cf3700159b37b8544dda0a023fb6a04c5ce159e78f6a263
  state: accepted
- id: GRV-009819
  sha256: b556d0d9813ac8e51e357bc1e97378da21c055a6ac7ba6815f2ec5714df89986
  state: accepted
- id: GRV-010496
  sha256: c69b9370db77fccd75b313846cb7f0917c3e06869a0a69e7a84230229c60318c
  state: accepted
- id: GRV-010559
  sha256: 2453b9e72a7008f9f34c79d089e87e55c8c7e8c9764da3f05c8eed646735c3e1
  state: accepted
- id: GRV-010713
  sha256: 2503b06c9832e4f03b0f127dbf612e9907e808ce59c3ffb629832ea32f504594
  state: accepted
- id: GRV-010861
  sha256: b476783aedc974f768daf664f265ab58830717c4ed4e473e1d9ae15415262a26
  state: accepted
- id: GRV-010945
  sha256: ca76df044759d069705e664642a80b008eed60b387e02f344c7d176784042f44
  state: accepted
- id: GRV-011274
  sha256: 300b62b114f1f3b82475863dbedfe4dd3d9120bb5cea9375cae5650be217cd20
  state: accepted
- id: GRV-011526
  sha256: 5fbbc1a1b1e861161178efc4df7a4399bf1a8b124f36a74613c0f27a7e41352a
  state: accepted
- id: GRV-011660
  sha256: cc794f8620a41f9e39032cd3e074bff5edcdf71f68f6d977cbe5107ff728438e
  state: accepted
- id: GRV-012314
  sha256: 643697e6630804029064ff1890283ec4787dc21d852fb865001be9c2a6cc1de0
  state: accepted
- id: GRV-012885
  sha256: ca7156d1bc8e573d96eac3137e6267943c63e9aa447a660310fb3c989a44d76a
  state: accepted
- id: GRV-018433
  sha256: a143e669fe2db6ca7f4a148551e1236b60366d8e0fc1fd585cea22db3ba5187c
  state: accepted
- id: GRV-018500
  sha256: 8e3d97756f050656a5aced22faad938255303c1348bb95f5215e2fe9c9cffbba
  state: accepted
- id: GRV-018536
  sha256: ac42ec4996bfe7eb4cdb4adff4584dba2993e9fa02b5799306650b7ab43a3f4e
  state: accepted
- id: GRV-018555
  sha256: d1b9d159964e3c7937932ea89a861f66177a535058de830b1f9439ed017f4ec6
  state: accepted
- id: GRV-018707
  sha256: cea0bb5ff2280bb5296d14ce7a6109ae72006e971affe6f9e99e9bcc457fc232
  state: accepted
- id: GRV-018799
  sha256: 9be813ddae21071a4ef9095d7c0fce3f3e936e31ddd73314951884401d8b070e
  state: accepted
- id: GRV-018801
  sha256: 584f2d0268f852e09c6fb92c7f954ed17b9587dc569bf8a566a91d6b8620db48
  state: accepted
- id: GRV-018833
  sha256: 630ffb3382df7395cf50c0f652a449f7ff530d2b3ae8b1ce53ac201fa3c0403d
  state: accepted
- id: GRV-018836
  sha256: c241733878e60d5d1e2e002c59c57f8b94d953c455e0d5514c58a25a2bb3069e
  state: accepted
- id: GRV-018838
  sha256: 3e79e6bf76b8e292dffcb06d9a4091cd63913d3e0bf41750a83c61bb926b5ee7
  state: accepted
- id: GRV-018839
  sha256: efd4b917afa09a84ad00615a8a9b1e5ddbaa2f4b47f59f407063f3abe309e210
  state: accepted
- id: GRV-019211
  sha256: 8a3b3026cf68ec1f0084d1c849514233a5da088e15c081dc27b9fa415e077d78
  state: accepted
- id: GRV-019212
  sha256: bf8e592e41e023a08d98766c4bb53f4168efd1d3dcef1cf4acde5db4304a99f6
  state: accepted
- id: GRV-021823
  sha256: e0484e3d5bc7ca3230ec9c17645628d454e80e448e1d31cba386f8e4edee909e
  state: accepted
- id: GRV-024796
  sha256: 3f6c16f1d13a0fdb2a721f32766e8268a68f16396029763cf01431736e402608
  state: accepted
- id: FND-004209
  sha256: 309dee6655355995c1d11bb3217144a909cc631b1f99eef43805fc82d26dd8b3
  state: in-review
  severity: low
- id: FND-027005
  sha256: c107ffb23c5c5524681c640108ca2b9d83324b83f53a260e85e6863b8a92d2c6
  state: accepted
  severity: informational
- id: GRV-002610
  sha256: d5e6354a7d053eec2ac69eb5d7ead21a46a687f290727590826938d2f80be750
  state: accepted
---

## Scope

The reference signer selects a WOTS+C position from the tree structure in the key and a counter supplied by the caller. The verifier reads the position from the signature. These 40 records explain how the selector counts leaves, when the caller must record exhaustion separately and which parts of the selection rule the reference tests check.

The graph target `COD-bip-impl-sf-leaf-select` describes R0. For R4, the relevant rules are in `bip-XXXX.md` lines 2974–2998 and 3090–3136. The R1 and R4 copies of `impl/shrincs.py` share blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b`, including the selector at lines 1744–1785. The capacity count comes from an R3 record. Test inventories below describe R1.

**Method.** The Codex gpt-6.3-astra author received TASK-910409, its public context and sources. It compared the selector and test inventories and mapped each counter to a position and a byte count. The coordinating Codex GPT-6 agent received the draft and source records, checked the R1, R3 and R4 file identities, the two finding summaries, all 40 record fingerprints, 311 distinct capacities, and the size transitions at every unbalanced depth, and agreed with the conclusion. Both used static inspection and arithmetic. Neither executed contributor code.

A second Codex gpt-6.3-astra agent received the manifest and independently identified the state change for FND-004209. The coordinator confirmed it by reproducing both roots. The author used the coordinator’s summaries of the two findings. The coordinator checked those bullets against the public records.

**Input snapshot.** The manifest preserves the state used to calculate the assigned task root. It lists FND-004209 as `in-review` at low severity. On 2026-12-15 the project catalogue reported it as `accepted` at the same severity. The discrepancy section reflects that decision. Changing only this field yields the current root `fc073f82d7902c734e528aef5c924884657015ff7509b61a205343bb2c5bb686`.

## Confirmed discrepancies

- [FND-004209] The R1 key-use guidance leaves a restriction implicit. It should state that SHRINCS key material must be dedicated to SHRINCS.
- [FND-027005] The R1 reference tests leave gaps in coverage of the permitted balanced tree depth range, including the upper limit of 64.

## Verified invariants

### From a counter to a position

- [GRV-018839] [GRV-018555] For a fixed supported shape and tree depth `D`, the same unsigned 64-bit counter `c` always yields the same result. Positions here are `(index, height)`. With no prior use or skipped positions, counter zero selects `(1, 254)` for unbalanced UXMSS and `(0, 255 − D)` for balanced BXMSS.
- [GRV-018799] [GRV-019212] [GRV-005603] UXMSS allows `1 ≤ D ≤ 255`. Each `c < D` selects `(1, 254 − c)`. Counter `D` selects `(0, 255 − D)`, sharing the preceding leaf's height. Every such tree starts with a 548-byte signature on success. At depth 255 the final positions are `(1, 0)` and `(0, 0)`, then counter 256 selects no leaf.
- [GRV-005926] [GRV-011660] BXMSS allows `1 ≤ D ≤ 64`. Each `c < 2^D` selects `(c, 255 − D)`. Python computes the bounds exactly at depths 32 and 63. Depths 33–64 admit indices above the 32-bit range. At depth 64 every UInt64 value fits, so the selector skips the power calculation.
- [GRV-019211] [GRV-010559] At depth one both shapes use height 254. Counters 0 and 1 visit indices 1 then 0 in UXMSS and 0 then 1 in BXMSS. Both first return no leaf at counter 2.
- [GRV-024796] Counting only presence or absence of a leaf, the 319 supported structures give 311 capacities. UXMSS covers 2 through 256 and BXMSS adds the powers of two from `2^9` through `2^64`. A fixed set of counters distinguishing these capacities needs one counter in each of the 310 disjoint intervals between consecutive capacities, including the lower endpoint and excluding the upper. This determines capacity alone.

### What the caller must track

- [GRV-003939] [GRV-012885] With one unchanged key and strictly increasing counters that never wrap, distinct usable counters select distinct positions. The signer recomputes height each time. A caller that miscounts leaves can stop early or continue into stateless signing. Its budget estimate cannot alter the tree structure in the key.
- [GRV-018500] [GRV-018836] [GRV-004004] The caller persists a representable increment before returning a stateful signature. If the next value would exceed its supported range, it records exhaustion **before signing** with the last usable counter and passes `None` thereafter. No numeric value remains to mark exhaustion for a 64-bit store at BXMSS depth 64, or a 32-bit store at balanced depths 32 and above.
- [GRV-003911] [GRV-010496] For one key, distinct message and context pairs require distinct stateful counters. This includes a replacement transaction whose signing digest changes. In the recorded depth-10 UXMSS comparison, a cache indexed by message alone spent one leaf across eleven contexts. Its response verified under only the original context.
- [GRV-010713] [GRV-007476] [GRV-005277] For a valid structure and otherwise valid inputs, an absent counter or a representable counter at or beyond capacity selects the 5,777-byte stateless format. The signer preserves the context and passes through the independent optional randomness. Stateful signing ignores that argument.
- [GRV-010861] A stateful `WotsCGrindExhausted` error returns directly. In the depth-one UXMSS model where each slot is committed before signing, the next call after counter 0 uses counter 1. After counter 1 the next call is stateless.

### Input conditions and encoded positions

- [GRV-002610] [GRV-018838] [GRV-018833] Key generation requires exactly 48 random seed bytes. The structure and the corresponding WOTS+C derivation address place shape before tree depth. Key generation and signing explicitly reject reserved shapes. A direct Python selector call relies on assertions for that precondition.
- [GRV-003684] [GRV-018433] [GRV-010945] The counter contract is UInt64 or `None`. Python annotations alone do not enforce it. In the reported R1 behavior, negative integers failed during signing. Integers above UInt64 led to stateless signing except at balanced depth 64, where the index could not be encoded. These observations fall outside the specified input domain.
- [GRV-009819] [GRV-011526] R1 and R4 key generation and signing reject depth zero before stateful use. For a stateful signature the indicator is height `h` from 0 to 254, giving leaf depth `k = 255 − h`. Indicator 255 designates the stateless format.
- [GRV-005807] [GRV-011274] [GRV-012314] The stateful randomizer and message hash take a one-byte height and an eight-byte big-endian index derived from the selected integers. Height distinguishes successive UXMSS positions at index 1. For the final siblings at equal height, the full index distinguishes the inputs to the WOTS+C address functions.
- [GRV-009796] At depth one, matching positions across shapes still have different shape bytes in the chain derivation addresses. Signing order leaves the Merkle child order unchanged. The verifier uses the stateful root in the message hash and compares it with the reconstructed root.
- [GRV-007121] [GRV-018536] [GRV-018801] For actual leaf depth `k`, the indicator determines the wire index width `w = ceil(min(k, 64)/8)` and the raw length `531 + 16k + w` bytes. UXMSS grows by 17 bytes entering counters 8, 16, 24, 32, 40, 48 and 56 only when the counter is strictly below `D`. The final two lengths agree. At depth 8 a 659-byte ceiling admits seven UXMSS positions and zero BXMSS positions. At 660 bytes all nine and all 256 fit, respectively.

### What the reference tests establish

- [GRV-018707] [GRV-021823] In the R1 source inventory, standalone selector tests cover every UXMSS depth. An integration helper calls the selector directly at BXMSS depth 4. Signing tests also reach balanced depths 1, 2, 3, 6 and 8. Only depth 4 deliberately covers the last balanced leaf and first exhausted counter. Distinctness, length and successful verification do not independently establish the expected ordered pair for each counter.

## Unverified boundaries

The R1 inventories leave open which later test suites compare returned coordinates with independent expectations across all balanced depths. External vectors and shipped assertions are separate evidence. At depth 64 a result alone cannot distinguish Python's shortcut from exact integer comparison.

The selector has no view of persistent storage. These records do not establish how a particular caller preserves reservations across interrupted writes, enforces a narrower counter range or handles unavailable state. A signature records a position without certifying the history of earlier reservations. The mathematical capacities also say nothing about the practical cost of constructing the largest balanced trees.
