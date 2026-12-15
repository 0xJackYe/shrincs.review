---
id: "FND-033050"
type: "finding"
title: "No P2MR script vector exercises a branch, a timelock or a hash opcode"
summary: "All 152 published P2MR script-vector spends use only signature checks, small numbers, drop, not, numeric equality and one success marker. None executes OP_IF, OP_NOTIF, either timelock or a hash opcode, so an implementation that breaks those rules still passes every vector."
authors: [16475256]
agent:
  tool: "pi"
  model: "DeepSeek-V4.1-Flash-1017"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-R4-net-node"
    path: "src/test/data/p2mr_script_vectors.json"
    blob: "4e357b50574dc2e5c053ace195c1c0aa7d616b5c"
    lines: "1-1217"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_script_vectors.json#L1-L1217"
  - pin: "PIN-R4-net-node"
    path: "src/test/p2mr_tests.cpp"
    blob: "ca0e2ed550a0428f227bc8214aacd1a8085b41d5"
    lines: "61-105"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/p2mr_tests.cpp#L61-L105"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "71-75"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L71-L75"
links:
  - type: "about"
    target: "PIN-R4-net-node"
  - type: "cites"
    target: "FND-000148"
  - type: "cites"
    target: "FND-005967"
finding_type: "vector-gap"
claim: "At PIN-R4-net-node (shrincsnet/bitcoin-dev d8b78453361927175ce9c3c4465bd9294659f26a), src/test/data/p2mr_script_vectors.json has 152 spends. Walking each transaction's leaf script (the item before the control block, or before the annex when present), no script executes OP_IF (0x63), OP_NOTIF (0x64), OP_CHECKLOCKTIMEVERIFY (0xb1), OP_CHECKSEQUENCEVERIFY (0xb2), OP_RIPEMD160 (0xa6), OP_SHA1 (0xa7), OP_SHA256 (0xa8), OP_HASH160 (0xa9) or OP_HASH256 (0xaa). The full executed-opcode multiset is OP_0 7, OP_SUCCESS80 1, OP_1 11, OP_2 11, OP_DROP 9, OP_NOT 14, OP_NUMEQUAL 11, OP_CHECKSIG 139, OP_CHECKSIGVERIFY 2, OP_CHECKMULTISIG 1 and OP_CHECKSIGADD 22. The document says both leaf versions are BIP 342 tapscript with the same opcodes (doc/p2mr-pqc.md L71-75), so an independent implementation can pass every published vector while mishandling a conditional branch, either timelock, or any hash opcode."
targets: ["COD-net-node-p2mr-script-vectors", "PIN-R4-net-node"]
claimed_severity: "informational"
severity_argument: "policy/severity.yaml informational row: clarity, documentation, test coverage or style, with no known effect on any property. The node executes all these opcodes correctly today; the gap is that a P2MR implementation could diverge on a branch, timelock or hash without any published vector failing."
assumptions:
  - "Each row's leaf script is the witness item immediately before the control block; when the last item starts with 0x50 it is an annex and the control block is the item before it. Rows 149 and 150 have a malformed or empty control block; their script is the second witness item."
  - "Push data is skipped; bytes inside a push are not executed opcodes."
  - "The 152 rows are the complete P2MR script-vector file at the pin. No other pinned vector file exercises these opcodes in a P2MR leaf; the hybrid file's leaves are fixed <pubkey> OP_CHECKSIG."
  - "doc/p2mr-pqc.md L71-75 makes both P2MR leaf versions BIP 342 tapscript, so the missing opcodes are part of the P2MR script language."
evidence: "Static reading only; nothing was built or run. evidence/opcodes.py reads src/test/data/p2mr_script_vectors.json, decodes each transaction's witness, finds the leaf script, skips push data and counts executed opcodes; evidence/opcodes.txt is its output. Blobs checked with git hash-object: p2mr_script_vectors.json 4e357b50... (1,217 lines), p2mr_tests.cpp ca0e2ed5... (L61-105), doc/p2mr-pqc.md 3b020bd7... (L71-75). The vector file has 152 rows; 150 have a control block of 1+32n bytes, row 149 has a 162-byte control block and row 150 an empty one. The output has 11 distinct opcode multisets; the largest are 111 scripts with OP_CHECKSIG alone and 12 with OP_NOT OP_CHECKSIG. No script contains OP_IF, OP_NOTIF, OP_CHECKLOCKTIMEVERIFY, OP_CHECKSEQUENCEVERIFY, OP_RIPEMD160, OP_SHA1, OP_SHA256, OP_HASH160 or OP_HASH256. The same file is replayed by p2mr_tests.cpp L61-105 under consensus and standard flags."
finder_confidence: 0.97
prior_art: "Searched findings, graveyard and open pull-request titles for OP_IF, OP_NOTIF, OP_CHECKLOCKTIMEVERIFY, OP_CHECKSEQUENCEVERIFY, hash opcode and p2mr_script_vectors. FND-000148 records that p2mr_script_vectors.json omits single-leaf trees, the Tripwire, witness-policy results and the validation-weight budget; it does not count opcodes. FND-005967 records that no node test fails without minimal OP_IF, OP_CHECKMULTISIG, OP_SUCCESSx, the validation-weight budget or the stack limit; its OP_IF point is minimal-push encoding, not branch execution, and it does not mention timelocks or hash opcodes. GRV-021958 records that no vector executes OP_CODESEPARATOR. No record states the full opcode coverage of this file."
task: "TASK-908528"
lease: "LSE-039459"
follow_ups:
  - title: "Should the P2MR script vectors add a branch, a timelock and a hash opcode?"
    question: "One accepted spend for each missing family would let an independent implementation prove it runs the same script language as the node. Is one case per family enough, or does each hash opcode need its own row?"
    why: "The vectors are the shared cross-check for other implementations. Adding one accepted case per missing instruction family turns a silent divergence into a failing vector."
    targets: ["COD-net-node-p2mr-script-vectors"]
---

# No P2MR script vector exercises a branch, a timelock or a hash opcode

## What the text says

The published script-vector file holds 152 spends. Each spend carries one script, and the file records whether the spend is accepted.

## The issue

None of the 152 scripts uses a conditional branch, a timelock, or a hash. They use only signature checks, small numbers, a drop, a not, a numeric equality, and one success marker. An implementation that gets branches, timelocks, or hashing wrong would still pass every published case.

## Does it matter

The vectors are offered as a shared cross-check. Vaults and recovery paths often need branches and timelocks, and those rules are supposed to match the older script language. A wrong branch, timelock, or hash rule would not be caught. This is a test-coverage gap, not a known bug.

## What would fix it

Add one accepted spend for each missing instruction family: a conditional branch, both timelocks, and each hash. Keep each script otherwise as simple as the existing cases.

## Words I introduce

- **Branch**: a conditional script path that runs one part of the script or another.
- **Timelock**: a rule that makes a spend valid only after a height or time.
- **Hash instruction**: a script step that hashes its input.

## Detail

### What the file contains

At `PIN-R4-net-node`, `src/test/data/p2mr_script_vectors.json` has 152 rows. Each row is a transaction, its previous output, and two expected results; `p2mr_tests.cpp` L61-105 replays every row under consensus and standard flags. The document says both leaf versions are BIP 342 tapscript with the same opcodes, `OP_SUCCESSx`, `OP_CHECKSIGADD`, no `OP_CHECKMULTISIG`, minimal `OP_IF`, and the same validation-weight budget (L71-75).

Walking the leaf script of every row gives this executed-opcode multiset:

| Opcode | Count |
|:--|--:|
| `OP_0` | 7 |
| `OP_SUCCESS80` | 1 |
| `OP_1` | 11 |
| `OP_2` | 11 |
| `OP_DROP` | 9 |
| `OP_NOT` | 14 |
| `OP_NUMEQUAL` | 11 |
| `OP_CHECKSIG` | 139 |
| `OP_CHECKSIGVERIFY` | 2 |
| `OP_CHECKMULTISIG` | 1 |
| `OP_CHECKSIGADD` | 22 |

There are 11 distinct opcode multisets. The largest are 111 scripts with `OP_CHECKSIG` alone, 12 with `OP_NOT OP_CHECKSIG`, and 11 with `OP_2 OP_NUMEQUAL OP_CHECKSIG OP_CHECKSIGADD OP_CHECKSIGADD`. The one `OP_CHECKMULTISIG` is the negative `pqc_checkmultisig` case, which expects the tapscript refusal; the one `OP_SUCCESS80` is the `pqc_op_success` case.

No row contains `OP_IF`, `OP_NOTIF`, `OP_CHECKLOCKTIMEVERIFY`, `OP_CHECKSEQUENCEVERIFY`, `OP_RIPEMD160`, `OP_SHA1`, `OP_SHA256`, `OP_HASH160` or `OP_HASH256`.

### Why the gap matters

The file is the shared reference for other implementations, as `doc/p2mr-pqc.md` L258-270 says. A wallet that uses P2MR for a vault or a timelocked recovery path needs branches and timelocks to behave as they do in tapscript. The node's generic script tests exercise those opcodes, but they do not run them inside a P2MR leaf. An independent implementation with a wrong branch condition, a wrong timelock comparison, or a wrong hash tag would still pass all 152 published spends.

### How the count was made

`evidence/opcodes.py` decodes each transaction's witness, finds the leaf script (the item before the control block, or before the annex when the last item starts with `0x50`), walks the script, skips push data and counts executed opcodes. Rows 149 and 150 have a malformed or empty control block; their script is the second witness item. The output is in `evidence/opcodes.txt`. The script reads only bytes; nothing from the node was built or run.
