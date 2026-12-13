---
id: "FND-000969"
type: "finding"
title: "Node 0xc2 splits from CHECKSIGMUX on empty-sig malformed keys and reserved-flag weight"
summary: "At PIN-R1-net-node, leaf 0xc2 rejects malformed known-type keys even on empty signatures and debits 50 validation weight on unknown keys, whereas PIN-R1-csm accepts both. Local regtest confirms both consensus splits; doc/p2mr-pqc.md omits them when comparing its 0xc2 rules to CHECKSIGMUX."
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
    lines: "388-455"
    symbol: "GetP2MRKeyType; EvalChecksigP2MR"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L388-L455"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "1173-1217"
    symbol: "OP_CHECKSIG; OP_CHECKSIGVERIFY; OP_CHECKSIGADD"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1173-L1217"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2278-2284"
    symbol: "VerifyWitnessProgram (P2MR_LEAF_PQC)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2278-L2284"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "71-100"
    symbol: "PQC leaf version (0xc2) key rules"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L71-L100"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "285-298"
    symbol: "Choices table and CHECKSIGMUX comparison"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L285-L298"
  - pin: "PIN-R1-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "65-102"
    symbol: "OP_CHECKSIG; OP_CHECKSIGVERIFY; OP_CHECKSIGADD"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L65-L102"
  - pin: "PIN-R1-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "170-190"
    symbol: "Sigops Budget"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L170-L190"
  - pin: "PIN-R1-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "258-265"
    symbol: "Reserved Flags and Forward Compatibility"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L258-L265"
  - pin: "PIN-R1-csm"
    path: "schnorr-bip340.mediawiki"
    blob: "72bbfa07f77cc2fe78606b89ebe1ceaf16c27c5c51196e39798d5a2c3951350c"
    lines: "28-35"
    symbol: "Verification Procedure"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/schnorr-bip340.mediawiki#L28-L35"
links:
  - type: "about"
    target: "SPC-checksigmux-0xc2"
  - type: "about"
    target: "COD-net-node-p2mr-checksig"
  - type: "about"
    target: "SPC-net-node-p2mr-pqc-leaf"
  - type: "about"
    target: "SPC-net-node-p2mr-choices"
  - type: "about"
    target: "PIN-R1-net-node"
  - type: "about"
    target: "PIN-R1-csm"
  - type: "cites"
    target: "GRV-000009"
  - type: "cites"
    target: "FND-000250"
finding_type: "discrepancy"
claim: "Under leaf version 0xc2, PIN-R1-net-node (shrincsnet/bitcoin-dev d8b78453, src/script/interpreter.cpp EvalChecksigP2MR L395-455) and PIN-R1-csm (pqc-workgroup/CHECKSIGMUX 81bcdb21, leaf-version-0xc2.mediawiki L65-102, L170-190, L258-265) disagree on consensus validity (accept vs reject) for two independent classes of 0xc2 script spends, neither of which is listed in doc/p2mr-pqc.md's CHECKSIGMUX comparison (L293-298): (1) When a non-empty public key starts with a defined scheme byte (0x01, 0x03, or 0x07) but has the wrong length and is checked with an empty signature, PIN-R1-csm returns immediately on the empty signature before checking the flag or invoking the scheme verifier (OP_CHECKSIG step 3 L70, OP_CHECKSIGADD step 4 L92), so both '<0x01||32B> OP_CHECKSIG OP_NOT' with empty signature and a 1-of-2 OP_CHECKSIGADD spend whose unused second key is '<0x01||32B>' succeed; PIN-R1-net-node runs GetP2MRKeyType unconditionally (L435-442) and rejects both in mempool and block consensus with SCRIPT_ERR_P2MR_PUBKEY_SIZE. (2) When a non-empty signature is checked against a reserved/unknown key type (e.g. flag 0x02) more times than (witness_size + 50) / 50, PIN-R1-csm charges zero sigops budget on reserved flags (L72, L94, L186, L260-262) and accepts the spend; PIN-R1-net-node debits 50 validation weight before classifying the key (L422-431) and rejects the spend even in block-only consensus with SCRIPT_ERR_TAPSCRIPT_VALIDATION_WEIGHT."
targets: ["SPC-checksigmux-0xc2", "COD-net-node-p2mr-checksig", "SPC-net-node-p2mr-pqc-leaf", "SPC-net-node-p2mr-choices", "PIN-R1-net-node", "PIN-R1-csm"]
claimed_severity: "medium"
severity_argument: "Fits the medium row of policy/severity.yaml ('a spec ambiguity or discrepancy that can plausibly make independent implementations disagree on validity') and falls inside in_launch_scope item checksigmux (range medium to critical). Both discrepancies produce direct accept-vs-reject consensus splits on identical 0xc2 scripts and witnesses between an interpreter following PIN-R1-csm and PIN-R1-net-node, confirmed on a live local regtest node built from PIN-R1-net-node. Furthermore, doc/p2mr-pqc.md L293-298 states that its PQC leaf follows CHECKSIGMUX conventions and singles out only key type 0x02 as differing, leaving both sigop-semantic departures unflagged in that comparison; charging 50 on unknown key types also prevents any future soft fork from introducing a scheme with sigops cost below 50 without a hard fork. Counterargument for low: PIN-R1-net-node applies 0xc2 only to witness v2 P2MR and states it follows CHECKSIGMUX conventions rather than full normative compliance, and no signature forgery or fund theft occurs. Medium is claimed because the two shared-version 0xc2 dialects disagree on consensus validity across two concrete, undocumented-in-comparison execution rules."
assumptions:
  - "P2MR is active on the network (SCRIPT_VERIFY_P2MR enabled, tested on local regtest with -testactivationheight=p2mr@5)."
  - "Two verifiers evaluate the same P2MR leaf version 0xc2 script and witness, one following PIN-R1-net-node (d8b78453) and the other following PIN-R1-csm (81bcdb21) with SHRINCS assigned flag 0x01."
evidence: "Static comparison of PIN-R1-net-node (d8b78453361927175ce9c3c4465bd9294659f26a: src/script/interpreter.cpp L388-455, L1173-1217, L2278-2284; doc/p2mr-pqc.md L71-100, L285-298) and PIN-R1-csm (81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6: leaf-version-0xc2.mediawiki L65-102, L170-190, L258-265; schnorr-bip340.mediawiki L28-35), verified live on local regtest (test_network: local-regtest) built from source at PIN-R1-net-node d8b78453361927175ce9c3c4465bd9294659f26a (-regtest -testactivationheight=p2mr@5 -acceptnonstdtxn=0). Six spends (all input index 0; full logs in evidence/regtest-results.txt): Case 1 (txid 8b9a4b2ef21a2a7800766b39d8a609251946241d690ca939990b1a0e2fa61005, wit 73 B): <0x01||32B> OP_CHECKSIG OP_NOT with empty sig rejected in mempool (-26) and block (-25) with 'Public key of a known type has the wrong size'; Case 2 (txid 54d63f73c02a6f977758509e1de510005c37ab30d1484b97996795a649c7e012, wit 677 B): 1-of-2 OP_CHECKSIGADD with valid signed 49 B 0x01 key plus unused malformed <0x01||32B> key rejected in mempool and block with the same error; Case 3 control (txid 6d07cde647a7cb5dd9e038f146aec25c9be6bd09caf18e4612f1a0d73059f3e0, wit 709 B): same 1-of-2 script with valid unused 49 B key accepted in mempool and mined in block 469f21530e1589e8a03f252754e56efb1cedf36feb36080a10ad600015338382 (height 119); Case 4 control (txid 0e18da7f3649cd6a8f39e66eef57afe8cfb588cda3c509382d19023e10b7750a, wit 73 B, budget 123): single check on unknown flag 0x02 rejected in mempool (DISCOURAGE_UPGRADABLE_PUBKEYTYPE) and mined in block 2034d22c8f76a96bbbb570a52d088e5ef0fce5efaaf1c10e8eda6e46bfe150d1 (height 121); Case 5 (txid a81d46cf4519ddf2a47623fedb4825d3097d8ea31c2dcd67c753a63398770acb, wit 79 B, budget 129 < 200): 4x OP_CHECKSIG on unknown flag 0x02 rejected in block consensus (-25) with 'Too much signature validation relative to witness weight'; Case 6 (txid 2e23f794fa5c6b57729569723c4a34ff60f2946c041c7affdcc41075fb1e0d20, wit 54 B, budget 104 < 200): 4x OP_CHECKSIG/OP_CHECKSIGADD on minimal OP_2 (0x02) rejected in block consensus (-25) with the same weight error."
finder_confidence: 0.95
prior_art: "Checked on upstream/main (d2b4ff1): all CON-prior-art-* nodes, all merged findings (including FND-000005, FND-000006, FND-000187, FND-000250, FND-000408), all graveyard records (including GRV-000009, GRV-000029, GRV-000053, GRV-000062, GRV-000076, GRV-000113, GRV-000118, GRV-000144), and open pull requests on shrincsnet/shrincs.review. Existing records cover P2TR-vs-P2MR scope (GRV-000009, GRV-000062), 0x02 key-type meaning (GRV-000029), mandatory hash_type stripping vs schnorr-bip340 (FND-000250), validation-weight DoS on hashing and repeated valid checks (FND-000006, FND-000187, FND-000408), and post-debit single-check overshoot (PR 1851). GRV-000029 and GRV-000053 note the node's own wrong-size rejection on empty signatures, and GRV-000144 tested empty signatures only against valid 49-byte keys; none identifies or tests these two consensus accept/reject splits against PIN-R1-csm's OP_CHECKSIG/OP_CHECKSIGADD rules."
task: "TASK-000303"
lease: "LSE-001830"
follow_ups:
  - title: "Should P2MR 0xc2 drop its 50-unit weight charge on unknown keys so future schemes stay soft-forkable?"
    question: "In EvalChecksigP2MR, the node debits 50 validation weight on unknown key types before checking the type byte, unlike CHECKSIGMUX's zero charge on reserved flags. If a future soft fork adds a cheaper scheme with cost under 50, or aligns with CHECKSIGMUX's per-scheme cost model, does this pre-debit force a hard fork or permanent minimum cost of 50?"
    why: "BIP 342 charged 50 on unknown keys because BIP 340 cost 50 and no scheme cost less, whereas CHECKSIGMUX sets reserved-flag cost to zero so any positive scheme cost is a soft fork. Knowing whether P2MR 0xc2 intends to preserve soft-fork flexibility for sub-50 schemes or dynamic post-verification costs affects its upgrade path."
    targets: ["SPC-checksigmux-0xc2", "COD-net-node-p2mr-checksig"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# Node 0xc2 splits from CHECKSIGMUX on empty-sig malformed keys and reserved-flag weight

## Which 0xc2

This finding compares the deployed SHRINCSNET node's P2MR PQC leaf version `0xc2` (`PIN-R1-net-node`, `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`, `SigVersion::P2MR_PQC`) directly against the CHECKSIGMUX draft's leaf version `0xc2` specification (`PIN-R1-csm`, `pqc-workgroup/CHECKSIGMUX` at `81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6`). Prior records already separate the two on carrier output scope (`GRV-000009`, `GRV-000062`), key type `0x02` assignment (`GRV-000029`), and `hash_type` stripping (`FND-000250`). Here we document two additional, concrete **consensus accept-vs-reject splits** inside `OP_CHECKSIG` and `OP_CHECKSIGADD` that `doc/p2mr-pqc.md`'s CHECKSIGMUX comparison (`L293–298`) does not report.

---

## 1. Side-by-side semantic comparison

| Rule in leaf `0xc2` | `PIN-R1-csm` (`leaf-version-0xc2.mediawiki`) | `PIN-R1-net-node` (`interpreter.cpp` / `doc/p2mr-pqc.md`) | Consensus outcome on same script/witness |
|:--|:--|:--|:--|
| **Malformed key of a defined type + empty signature** | `OP_CHECKSIG` step 3 (`L70`) and `OP_CHECKSIGADD` step 4 (`L92`) check `signature` emptiness *before* reading `flag` (`L71`, `L93`) or invoking the scheme verifier (`L74`, `L96`), which is where `pubkey_data` length is validated (`schnorr-bip340.mediawiki` `L28–30`). Empty signature pushes `""` / `n` and continues. | `EvalChecksigP2MR` (`L435–442`) runs `GetP2MRKeyType` unconditionally after `pubkey.empty()`. If `pubkey[0]` is `0x01`, `0x03`, or `0x07` with any size other than `49`, `115`, or `147`, it returns `P2MRKeyType::MALFORMED` and fails immediately with `SCRIPT_ERR_P2MR_PUBKEY_SIZE` even when `sig.empty()` (`doc/p2mr-pqc.md` `L90–91`). | **`PIN-R1-csm`: ACCEPT**; **`PIN-R1-net-node`: REJECT** (both mempool and block consensus). |
| **Reserved / unknown flag + non-empty signature exceeding weight budget** | `OP_CHECKSIG` step 5 (`L72`) and `OP_CHECKSIGADD` step 6 (`L94`) push `0x01` / `n + 1` and continue immediately on reserved flags, skipping the sigops debit. "Sigops Budget" (`L186`) and "Reserved Flags and Forward Compatibility" (`L260–262`) state that reserved flags incur **zero** sigops cost. | `EvalChecksigP2MR` (`L422–431`) decrements `m_validation_weight_left` by `VALIDATION_WEIGHT_PER_SIGOP_PASSED` (50) for *every* non-empty signature **before** checking `GetP2MRKeyType` (`L435`), explicitly counting unknown key types (`L425`, `doc/p2mr-pqc.md` `L73–74`, `L286`). | **`PIN-R1-csm`: ACCEPT** (0 budget spent); **`PIN-R1-net-node`: REJECT** even in block-only consensus (`SCRIPT_ERR_TAPSCRIPT_VALIDATION_WEIGHT`) once `50 * N > witness_size + 50`. |
| **Documentation comparison** | Explicitly documents both rules as normative `0xc2` semantics (`L70`, `L72`, `L92`, `L94`, `L186`, `L260–262`). | `doc/p2mr-pqc.md` `L293–298` states that its PQC leaf follows CHECKSIGMUX conventions and mentions only type `0x02` as differing, omitting both execution-rule splits above. | Implementers porting a `0xc2` interpreter from CHECKSIGMUX to P2MR or vice versa face silent validity disagreements. |

### Secondary ordering note (error-code only, both sides reject)

In `EvalChecksigP2MR` (`interpreter.cpp` `L422–453`) and `OP_CHECKSIGADD` (`L1206–1211`), the node also checks `CScriptNum(n)` before `pubkey.empty()` and debits 50 validation weight before checking `pubkey.empty()`, `GetP2MRKeyType`, or `hashtype`. In `PIN-R1-csm` (`L67–101`), the order is `pubkey.empty()` -> `n > 4 bytes` -> `sig.empty()` -> `flag reserved` -> `hash_type` -> `verify` -> `budget`. Where both sides reject, only the error code (or pre- vs post-verification work on the final rejecting sigop) differs; the two rows in the table above are true **accept-vs-reject** splits.

---

## 2. Live local regtest verification (`PIN-R1-net-node`)

- **Test network:** `local-regtest`
- **Node:** `shrincsnet/bitcoin-dev` built from source at commit `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R1-net-node`), started with `-regtest -testactivationheight=p2mr@5 -acceptnonstdtxn=0`. `getdeploymentinfo` confirmed `p2mr` buried and active at height `5`.
- **Method:** Each spend targets input index `0` of a funded two-leaf P2MR output (`OP_2 <32-byte root>`) whose active leaf has version `0xc2` (control byte `0xc3`, depth `1`) and was submitted to both `sendrawtransaction` (mempool policy + consensus) and `generateblock` (block-only consensus flags). Full output is recorded in `evidence/regtest-results.txt`.

| Case | Leaf `0xc2` script & witness | Witness bytes / Budget | Mempool (`sendrawtransaction`) | Block consensus (`generateblock`) | `PIN-R1-csm` verdict |
|:--|:--|--:|:--|:--|:--|
| **1** | `<0x01\|\|32B> OP_CHECKSIG OP_NOT`, witness `""` | 73 / 123 | REJECT (`-26`: `Public key of a known type has the wrong size`) | REJECT (`-25`: `Public key of a known type has the wrong size`) | **ACCEPT** (`L69–70`) |
| **2** | 1-of-2 `OP_CHECKSIGADD`: valid 49 B `0x01` key + malformed `<0x01\|\|32B>` key; witness `["" , valid_sig]` | 677 / 727 | REJECT (`-26`: `Public key of a known type has the wrong size`) | REJECT (`-25`: `Public key of a known type has the wrong size`) | **ACCEPT** (`L90–92`) |
| **3 (control)** | Same 1-of-2 `OP_CHECKSIGADD` with valid 49 B second key; witness `["" , valid_sig]` | 709 / 759 | **ACCEPT** (`txid 6d07cde6…59f3e0`) | **ACCEPT** (block `469f2153…15338382`, height `119`) | **ACCEPT** |
| **4 (control)** | `<0x02\|\|32B> OP_CHECKSIG` (1 check), witness `0x01` | 73 / 123 | REJECT (`-26`: `Public key version reserved for soft-fork upgrades`) | **ACCEPT** (block `2034d22c…bfe150d1`, height `121`) | **ACCEPT** (`L72`) |
| **5** | `<0x02\|\|32B>` checked 4x (`3x OP_2DUP OP_CHECKSIGVERIFY`, `OP_CHECKSIG`), witness `0x01` | 79 / 129 (`< 200`) | REJECT (`-26`: `Public key version reserved for soft-fork upgrades`) | REJECT (`-25`: `Too much signature validation relative to witness weight`) | **ACCEPT** (`L72`, `L186`, `L260`) |
| **6** | `OP_2` (pushes `0x02`) checked 4x (`OP_CHECKSIG`, `3x OP_CHECKSIGADD`, `OP_4 OP_NUMEQUAL`), witness `4x 0x01` | 54 / 104 (`< 200`) | REJECT (`-26`: `Public key version reserved for soft-fork upgrades`) | REJECT (`-25`: `Too much signature validation relative to witness weight`) | **ACCEPT** (`L94`, `L186`, `L260`) |

All six transaction IDs (input index `0`):
- Case 1: `8b9a4b2ef21a2a7800766b39d8a609251946241d690ca939990b1a0e2fa61005`
- Case 2: `54d63f73c02a6f977758509e1de510005c37ab30d1484b97996795a649c7e012`
- Case 3: `6d07cde647a7cb5dd9e038f146aec25c9be6bd09caf18e4612f1a0d73059f3e0`
- Case 4: `0e18da7f3649cd6a8f39e66eef57afe8cfb588cda3c509382d19023e10b7750a`
- Case 5: `a81d46cf4519ddf2a47623fedb4825d3097d8ea31c2dcd67c753a63398770acb`
- Case 6: `2e23f794fa5c6b57729569723c4a34ff60f2946c041c7affdcc41075fb1e0d20`

Cases 1–3 confirm that the node rejects a malformed `0x01` key even when it is *not* being signed for (e.g., an unused branch of a 1-of-2 threshold script), whereas `PIN-R1-csm` accepts it. Cases 4–6 confirm that a single unknown-key check succeeds in block consensus while 4 checks exceed the node's pre-debited validation weight and fail block consensus, whereas `PIN-R1-csm` charges zero budget on reserved flags and accepts.

---

## 3. Impact and recommended remediation

1. **Consensus divergence across shared leaf version `0xc2`:** Any independent P2MR verifier or future wallet/simulator that implements `0xc2` `OP_CHECKSIG` / `OP_CHECKSIGADD` from `PIN-R1-csm` (`leaf-version-0xc2.mediawiki`) will accept transactions (and blocks containing them) that `PIN-R1-net-node` rejects.
2. **Soft-fork upgrade constraint:** Because `EvalChecksigP2MR` debits 50 units on unknown key types (`L422–431`), any future soft fork defining a new key type under P2MR `0xc2` can never assign a validation-weight cost below 50 without relaxing consensus (hard fork). By contrast, `PIN-R1-csm` (`L176`, `L260–262`) sets the reserved-flag cost to 0 specifically so any strictly positive future scheme cost is a valid soft fork.
3. **Recommended fixes:**
   - Either align P2MR `0xc2` with `PIN-R1-csm` (short-circuit on empty signatures before key-length validation, and charge 0 weight on unknown key types if sub-50 or dynamic per-scheme costs are desired), or explicitly document both semantic divergences in `doc/p2mr-pqc.md` `L293–298` (not only type `0x02`) and assign P2MR PQC a distinct leaf version if full CHECKSIGMUX interoperability is intended later.

## Not claimed

- No cryptographic break of SHRINCS, P-521, or BIP 340 is claimed.
- No mainnet impact is claimed (`p2mr` is inactive by default and enabled via `-testactivationheight` on signet/regtest).
- No duplication of `GRV-000009` (P2TR vs P2MR scope), `GRV-000029` (flag `0x02` scheme mapping), `FND-000250` (`hash_type` stripping), or `FND-000187`/`FND-000408` (hashing/hybrid DoS costs) is claimed.

## Attribution

- `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a, licensed under the MIT License (first party, ADR 0023).
- `pqc-workgroup/CHECKSIGMUX` at commit `81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6`, https://github.com/pqc-workgroup/CHECKSIGMUX/tree/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6, licensed under BSD-3-Clause (paraphrased only, not copied into this repository).
