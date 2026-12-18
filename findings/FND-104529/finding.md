---
id: "FND-104529"
type: "finding"
title: "Witness v0 P2WSH script starting 0xc4/0xc5 fails BAD_OPCODE, not a valid false-eviction case"
summary: "GRV-069167 claims a valid witness v0 P2WSH spend with a 1+32k-byte witnessScript starting 0xc4/0xc5 is never refused, can be falsely evicted once at Tripwire, and succeeds on rebroadcast. In WITNESS_V0, byte 0 equal to 0xc4/0xc5 (or 0x50) hits SCRIPT_ERR_BAD_OPCODE, so no valid spend exists."
authors: [12143774]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
task: "TASK-923604"
lease: "LSE-114122"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Informational per policy/severity.yaml: a concrete script-validity error in merged record GRV-069167 (L6, L24, L61-62) asserting that a valid witness v0 P2WSH spend whose witnessScript begins with 0xc4 or 0xc5 can sit in the mempool, be falsely evicted once by MaySpendP2MREccLeaf, and succeed on rebroadcast, causing a reader to take an unconditionally invalid P2WSH script (SCRIPT_ERR_BAD_OPCODE) as a valid false-eviction example. Deployed consensus and mempool code are unaffected."
claim: "While GRV-069167's call-site map of src/validation.cpp (L1140-1147, L1182-1187, L3135-3143) is accurate, its concrete witness v0 P2WSH conclusion (L6, L24, L61-62) is false. GRV-069167 states that a valid witness v0 P2WSH spend whose witnessScript is 1 + 32k bytes starting with 0xc4 or 0xc5 is never refused on admission, can sit in the mempool and be falsely evicted once by MaySpendP2MREccLeaf at the Tripwire block, and succeeds immediately on rebroadcast. Two independent read-only static/symbolic checks in Python (Method 1: parsing enum opcodetype in src/script/script.h and all 87 active EvalScript switch cases in src/script/interpreter.cpp; Method 2: extracting P2MR/Taproot constants from src/script/interpreter.h and exhaustively testing all 256 first-byte values against MaySpendP2MREccLeaf and VerifyWitnessProgram/EvalScript) on pinned PIN-R4-net-node (commit d8b78453361927175ce9c3c4465bd9294659f26a) prove: (1) VerifyWitnessProgram (src/script/interpreter.cpp:2175-2188) pops the last witness stack item as exec_script and calls ExecuteWitnessScript with SigVersion::WITNESS_V0; (2) IsTapscriptLike(SigVersion::WITNESS_V0) is false (L377-380), so ExecuteWitnessScript (L2071-2100) performs no OP_SUCCESSx bypass and invokes EvalScript; (3) on EvalScript's first iteration (L553-599), vfExec is empty (fExec == true), and byte 0 equal to 0xc4 (196) or 0xc5 (197) is undefined in opcodetype (src/script/script.h:197-214, max named opcode OP_CHECKSIGADD = 0xba) and matches none of EvalScript's 87 switch cases, unconditionally returning SCRIPT_ERR_BAD_OPCODE at L1331-1332; (4) the annex-stripping branch of MaySpendP2MREccLeaf (src/script/p2mr.cpp:49-51, ANNEX_TAG = 0x50 = OP_RESERVED at src/script/script.h:59,83) likewise fails SCRIPT_ERR_BAD_OPCODE at byte 0 in WITNESS_V0. Thus no valid witness v0 P2WSH transaction can match MaySpendP2MREccLeaf, enter the mempool, be evicted at Tripwire, or succeed on rebroadcast. Deployed consensus and mempool code are unaffected."
targets:
  - "GRV-069167"
  - "COD-net-node-p2mr-checksignature"
assumptions:
  - "Pinned PIN-R4-net-node (shrincsnet/bitcoin-dev commit d8b78453361927175ce9c3c4465bd9294659f26a) defines witness v0 P2WSH execution in src/script/interpreter.cpp and Tripwire mempool eviction in src/script/p2mr.cpp and src/validation.cpp."
  - "No upstream C++ code was built or executed; both verification methods inspected the pinned source files read-only using stdlib python3 -I."
evidence: "Two independent stdlib python3 -I static/symbolic checks in verify_mis_002185.py over pinned src/script/script.h, src/script/interpreter.h, src/script/interpreter.cpp, src/script/p2mr.cpp, and src/validation.cpp prove 0xc4, 0xc5, and 0x50 are unhandled in EvalScript (max case 0xba), returning SCRIPT_ERR_BAD_OPCODE at L1331-1332 under WITNESS_V0."
finder_confidence: 0.99
prior_art: "Corrects merged null-result GRV-069167 (TASK-923502, resolving follow-up LEAD-auto-GRV-068738-2); zero prior findings on upstream/main target GRV-069167, and duplicate_check is clear. Related prior records: GRV-068738, FND-038834, and FND-089644 (analogous 0xc4/0xc5 P2WSH BAD_OPCODE finding on an earlier record)."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2175-2188"
    symbol: "VerifyWitnessProgram (witness v0 P2WSH pops last stack item and calls ExecuteWitnessScript with SigVersion::WITNESS_V0)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2175-L2188"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "1331-1333"
    symbol: "EvalScript (default switch branch returning SCRIPT_ERR_BAD_OPCODE for undefined opcodes 0xc4, 0xc5, and OP_RESERVED 0x50)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1331-L1333"
  - pin: "PIN-R4-net-node"
    path: "src/script/p2mr.cpp"
    blob: "278cd0967b1820b5cfd21f2438c3ae7f04743952"
    lines: "45-58"
    symbol: "MaySpendP2MREccLeaf (witness-only shape predicate checking ANNEX_TAG 0x50 and control[0] & 0xfe == 0xc4)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/p2mr.cpp#L45-L58"
evidence_receipts:
  - claim: "VerifyWitnessProgram (src/script/interpreter.cpp:2175-2188) executes the last P2WSH witness item as WITNESS_V0; IsTapscriptLike is false (L377-380), so no OP_SUCCESSx bypass applies and EvalScript executes byte 0 with fExec true."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read-only inspection of pinned C++ source; no C++ executed."
  - claim: "Two independent python3 -I checks confirm 0xc4, 0xc5 (undefined in opcodetype, src/script/script.h:197-214) and 0x50 (OP_RESERVED, L83) match none of EvalScript's 87 switch cases (max 0xba) and return SCRIPT_ERR_BAD_OPCODE at L1331-1332."
    pin_index: 1
    method: "derivation"
    result: "supports"
    limitations: "Read-only static parsing and exhaustive 256-byte first-opcode check."
links:
  - type: "about"
    target: "COD-net-node-p2mr-checksignature"
  - type: "cites"
    target: "GRV-069167"
  - type: "cites"
    target: "GRV-068738"
  - type: "cites"
    target: "FND-038834"
  - type: "cites"
    target: "FND-089644"
follow_ups: []
---

## What the text says

An archived note confirms that mempool admission checks prevouts while one-shot Tripwire eviction inspects witness shapes only, then concludes that a valid witness v0 P2WSH spend whose witness script is `1 + 32k` bytes starting with `0xc4` or `0xc5` is never refused on admission, can be falsely evicted once at Tripwire, and succeeds on rebroadcast.

## The issue

This discrepancy is in that archived note, not in SHRINCS or Bitcoin node code. A witness v0 P2WSH spend executes its last witness item as a v0 script without tapscript `OP_SUCCESSx` rules. At byte zero, execution is active and neither `0xc4` nor `0xc5` is a push or defined opcode, so execution immediately fails with a bad-opcode error. The helper's `0x50` annex-strip branch cannot match a valid P2WSH spend either, because `0x50` is `OP_RESERVED`, which also fails at byte zero.

## Does it matter

Deployed consensus and mempool code are unaffected, and the call-site map is accurate. However, a reader relying on the note takes an unconditionally invalid P2WSH transaction as a valid false-eviction and rebroadcast example.

## What would fix it

Keep the call-site map, remove the invalid P2WSH `0xc4`/`0xc5` example, and note that P2WSH scripts starting with `0xc4`, `0xc5`, or `0x50` fail execution at every height, so any valid false positive must come from a non-P2WSH spend.

## Words I introduce

None.

---

## Detailed verification (`MIS-002185` / `TASK-923604` / `LSE-114122`)

### 1. Accurate call-site map vs invalid P2WSH claim in `GRV-069167`
- `src/validation.cpp` (`blob eba2764918c84faf84d79da5546a1df8e25420a5`): `L1140-1147` and `L1182-1187` set `SCRIPT_VERIFY_P2MR_ECC_DISABLED` and run prevout-aware `CheckInputScripts` / `CheckInputsFromMempoolAndCache`, while `L3135-3143` (`L3138`) is the sole call site of `MaySpendP2MREccLeaf`.
- However, `graveyard/GRV-069167.md` (`L6, L24, L61-62`) claims that a *"valid witness v0 P2WSH spend whose witnessScript is 1 + 32k bytes starting with 0xc4 or 0xc5 is therefore NEVER refused on mempool admission or block validation"*, *"sitting in the mempool at the exact Tripwire block CAN be falsely evicted once"*, and *"rebroadcasting it succeeds immediately under CheckInputScripts"*.

### 2. Independent verification by two read-only stdlib `python3 -I` methods (`verify_mis_002185.py`)
- **Method 1 (direct source enum and `EvalScript` case-table parsing)**:
  - In `src/script/script.h` (`blob 08cd18f2a27ea968a9db49b50743c46b74eb5e30`), `enum opcodetype` (`L74-214`) ends at `OP_CHECKSIGADD = 0xba` before `OP_INVALIDOPCODE = 0xff`; opcodes `0xc4` (`196`) and `0xc5` (`197`) are undefined, and `ANNEX_TAG = 0x50` (`L59`) equals `OP_RESERVED = 0x50` (`L83`).
  - Stripping comments from `EvalScript` (`src/script/interpreter.cpp:520-1353`, `blob 2f3989308d270872db9e1c869b9084d232eb8925`) yields `87` active numeric `case` labels with maximum opcode `0xba`. Neither `0xc4`, `0xc5`, nor `0x50` has a `case` label, so all three fall through to `default: return set_error(serror, SCRIPT_ERR_BAD_OPCODE);` at `L1331-1332`.
- **Method 2 (constant extraction + exhaustive 256-byte witness-v0 P2WSH simulation)**:
  - Extracted constants from `src/script/interpreter.h` (`blob edd2912195585fd0d795dcefb7c6104d75c8eff9`): `P2MR_LEAF_ECC = 0xc4` (`L314`), `TAPROOT_LEAF_MASK = 0xfe` (`L253`), `P2MR_CONTROL_BASE_SIZE = 1` (`L261`), `TAPROOT_CONTROL_NODE_SIZE = 32` (`L256`), and `ANNEX_TAG = 0x50` (`src/script/script.h:59`).
  - In `MaySpendP2MREccLeaf` (`src/script/p2mr.cpp:45-58`, `blob 278cd0967b1820b5cfd21f2438c3ae7f04743952`), `(b & 0xfe) == 0xc4` matches exactly `b in {0xc4, 0xc5}` (and the optional annex-strip branch at `L49-51` requires `stack.back()[0] == 0x50`).
  - For witness v0 P2WSH (`src/script/interpreter.cpp:2175-2188`), `VerifyWitnessProgram` pops `stack.back()` as `exec_script` and calls `ExecuteWitnessScript(..., SigVersion::WITNESS_V0, ...)`. Because `IsTapscriptLike(SigVersion::WITNESS_V0)` is `false` (`L377-380`), `ExecuteWitnessScript` (`L2071-2100`) skips `OP_SUCCESSx` and calls `EvalScript`, which reads byte 0 with `vfExec` empty (`fExec == true`, `L554-599`). Across all 256 byte values, **zero** valid P2WSH first bytes satisfy either the direct (`0xc4`/`0xc5`) or annex-stripped (`0x50`) branch of `MaySpendP2MREccLeaf`.
- Consequently, no valid witness v0 P2WSH transaction of the form claimed in `GRV-069167` can ever pass admission, sit in the mempool, be falsely evicted at the Tripwire block, or succeed on rebroadcast.
