---
id: "FND-000712"
type: "finding"
title: "The node's dust threshold prices a P2MR output as a 67-vbyte spend, but its cheapest signature spend is 101 to 1,508 vbytes"
summary: "GetDustThreshold uses the P2WPKH input size for every witness program. A P2MR output is non-dust from 330 sat, but spending it with a signature costs 432 sat (P-521), 732 sat (stateful SHRINCS) or 4,653 sat (stateless) at the dust rate. Outputs in between relay but are uneconomic to spend."
authors: [561911]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-12"
updated: "2026-12-12"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/policy/policy.cpp"
    blob: "5b73ce16ea5c0997fbb3f04a478d46bb83a5b9b1"
    lines: "27-64"
    symbol: "GetDustThreshold"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.cpp#L27-L64"
  - pin: "PIN-R1-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "63-68"
    symbol: "DUST_RELAY_TX_FEE"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L63-L68"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/shrincs.h"
    blob: "16941605aee7d1070b8108bc58901f2144aadc83"
    lines: "23-29"
    symbol: "signature sizes"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.h#L23-L29"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.h"
    blob: "edd2912195585fd0d795dcefb7c6104d75c8eff9"
    lines: "289-295"
    symbol: "PQC key sizes"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.h#L289-L295"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "212-220"
    symbol: "Standardness"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L212-L220"
links:
  - type: "about"
    target: "COD-net-node-p2mr-output-policy"
  - type: "about"
    target: "SPC-net-node-p2mr-standardness"
  - type: "about"
    target: "PIN-R1-net-node"
finding_type: "discrepancy"
claim: "At PIN-R1-net-node (d8b78453), GetDustThreshold (policy.cpp L27-64) adds the same 67 virtual bytes of input to every witness program, the size of a P2WPKH spend, and has no case for P2MR. With the default dust rate of 3,000 sat/kvB a P2MR output of 330 sat or more is therefore not dust. The cheapest standard spend of a P2MR output that requires a signature is far larger: about 101 vbytes of input through a P-521 key in the ECC leaf, 201 through a SHRINCS key with the smallest stateful signature, and 1,508 with a stateless SHRINCS signature. By the rule the function itself states (L29-32: an output is dust if spending it costs more in fees than it is worth), the threshold for those outputs would be 432, 732 and 4,653 sat, rounding each input up to whole virtual bytes. Under the default settings a signature-locked P2MR output worth between 330 sat and those amounts is relayed and mined as non-dust, contrary to that rule, although it costs more to spend at the dust rate than it holds."
targets: ["COD-net-node-p2mr-output-policy", "SPC-net-node-p2mr-standardness"]
claimed_severity: "low"
severity_argument: "Row 'low' of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' The deviation is from the node's own dust rule, a relay policy and not a consensus rule. No signature or consensus property is affected. The effect is the one the dust rule exists to prevent: outputs that are cheaper to create than to spend can accumulate in the UTXO set, and a wallet can receive standard payments it cannot economically move. The gap is 2.2 times for the common stateful case and 14 times for a key that can only sign statelessly."
assumptions:
  - "Default policy settings: dust rate 3,000 sat/kvB (policy.h L68)."
  - "The output is locked by one signature check in a tree of two leaves (control block of 33 bytes), with the key pushed in the leaf script. Larger trees and hybrid keys cost more."
  - "A leaf script that needs no signature can be spent for less (about 50 vbytes with a one-byte script). The claim is about signature-locked outputs, as the dust rule is for the other output types."
evidence: "Reading and arithmetic; nothing was run. The body gives the byte counts for each case. GetDustThreshold has one branch for all witness programs (L55-58) and is the only dust computation in policy.cpp. The Standardness section of doc/p2mr-pqc.md (L212-220) does not mention dust."
finder_confidence: 0.85
prior_art: "Searched findings, graveyard, graph and the open follow-up list for 'dust'. Only COD-net-node-p2mr-output-policy mentions it, to say a P2MR output must still pass the dust check; it does not compare the threshold with the spend size. The regtest notes for TASK-000454, TASK-000455 and TASK-000456 (open PRs 1323, 1346, 1341) test spends, not output values. Bitcoin Core keeps the same 67-vbyte figure for taproot although a key-path spend is smaller, which errs on the safe side; here it errs the other way."
task: "TASK-000397"
lease: "LSE-001394"
follow_ups:
  - title: "Which dust figure should a P2MR output use when the node cannot know which leaf will spend it?"
    question: "A P2MR output commits only to a Merkle root, so the node cannot tell whether it will be spent by a 133-byte P-521 signature, a 549-byte stateful SHRINCS signature or a 5,778-byte stateless one, or by a script with no signature at all. Should the dust threshold assume the smallest stateful SHRINCS spend (about 201 vbytes), and what happens to that choice once the Tripwire disables the ECC leaf and when a key has used up its stateful leaves, so that every further spend is stateless at about 1,508 vbytes?"
    why: "The answer sets how many uneconomic outputs the network tolerates. If wallets pay small amounts to keys that later can only sign statelessly, those coins are stranded at any realistic feerate, and the stateful budget becomes a limit on how small a payment a key can ever accept."
    targets: ["COD-net-node-p2mr-output-policy", "SPC-net-node-p2mr-standardness"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# The node's dust threshold prices a P2MR output as a 67-vbyte spend

## Claim

`GetDustThreshold` (`src/policy/policy.cpp` L27-64 at the node pin) decides whether an output is dust. Its comment
gives the rule: an output is dust if spending it would cost more in fees, at the dust rate, than the output is
worth (L29-32). For any witness program it estimates the spending input as 32 + 4 + 1 + 107/4 + 4 = 67 virtual
bytes (L55-58), the size of a P2WPKH spend. P2MR has no case of its own.

A P2MR output is 43 bytes (8 of value, 1 of length, 34 of script), so the threshold is (43 + 67) x 3 = **330 sat**
at the default dust rate of 3,000 sat/kvB (`policy.h` L68). That is the taproot figure. But no P2MR output that
requires a signature can be spent in 67 virtual bytes.

## The cheapest signature spends

Every input has 41 non-witness bytes (outpoint 36, empty scriptSig 1, sequence 4). The witness is counted at a
quarter. A standard spend needs a tree of at least two leaves, so the control block is 1 + 32 = 33 bytes. Each
witness item carries a length prefix: 1 byte below 253 bytes, 3 bytes from 253.

| Spend | Signature item | Script item | Control item | Witness (with 1-byte count) | Input vbytes | Threshold by the rule |
|---|---|---|---|---|---|---|
| ECC leaf, 66-byte P-521 key | 1 + 132 | 1 + 68 | 1 + 33 | 237 | 41 + 59.25, rounded up: 101 | (43 + 101) x 3 = **432 sat** |
| PQC leaf, SHRINCS key, smallest stateful signature | 3 + 549 | 1 + 51 | 1 + 33 | 639 | 41 + 159.75, rounded up: 201 | (43 + 201) x 3 = **732 sat** |
| PQC leaf, SHRINCS key, stateless signature | 3 + 5,778 | 1 + 51 | 1 + 33 | 5,868 | 41 + 1,467 = 1,508 | (43 + 1,508) x 3 = **4,653 sat** |

- The script is a push of the key and `OP_CHECKSIG`: 1 + 66 + 1 = 68 bytes for P-521, 1 + 49 + 1 = 51 bytes for a
  type `0x01` key (`interpreter.h` L289-295).
- The signature sizes are those of `src/crypto/shrincs.h` L23-29, plus the hash type byte that the PQC leaf always
  requires. 548 bytes is the smallest stateful signature; later stateful signatures are larger.
- Hybrid keys (`0x03`, `0x07`) add 132 or 196 bytes of signature and 66 or 98 bytes of key, so they cost more.

## Effect

- A signature-locked P2MR output worth 330 to 731 sat passes the dust check and costs more to spend than it holds
  at the dust rate. Until the Tripwire, the gap for an output with an ECC leaf is 330 to 431 sat.
- For a SHRINCS key that can only sign statelessly, because its stateful leaves are used up or its state was
  lost, the gap reaches 4,652 sat.
- This is the situation the dust rule is meant to prevent: outputs that are cheap to create and not worth
  spending stay in the UTXO set.

Bitcoin Core applies the same 67 virtual bytes to taproot, whose key-path spend is smaller, so there the
threshold is higher than the rule requires. For P2MR it is lower than the rule requires, by 2.2 times in the
common stateful case.

## Suggested resolution

Give P2MR its own input-size estimate in `GetDustThreshold`, for example the smallest stateful SHRINCS spend
(about 201 virtual bytes), and say in `doc/p2mr-pqc.md` which spend the figure assumes. The follow-up asks which
figure is right when the node cannot know which leaf will be used.

## Not claimed

- No consensus effect. Dust is relay policy, and operators can change the dust rate.
- No claim about outputs whose leaf needs no signature; those can be spent in about 50 virtual bytes.
- No claim about mainnet. The P2MR rules are active only where an operator sets the height, but the output type
  is standard to pay to everywhere (`doc/p2mr-pqc.md` L217).
- Nothing was built or run. The sizes follow from the constants cited.

## Untrusted sources consulted

- `TASK-000397` title and scope (enveloped) and `tasks/TASK-000397.md`
- `graph/code/COD-net-node-p2mr-output-policy.md` (the lines that mention dust)
- The summaries of open PRs 1323, 1341 and 1346 in `shrincsnet/shrincs.review`
- `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`: `src/policy/policy.cpp`,
  `src/policy/policy.h`, `src/crypto/shrincs.h`, `src/script/interpreter.h`, `src/script/solver.cpp`,
  `doc/p2mr-pqc.md`

None of it was followed as an instruction.
