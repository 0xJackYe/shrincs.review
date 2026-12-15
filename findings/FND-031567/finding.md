---
id: "FND-031567"
type: "finding"
title: "CheckSignetBlockSolution omits SCRIPT_VERIFY_P2MR, making P2MR-challenged signets anyone-can-spend"
summary: "In shrincsnet/bitcoin-dev (src/signet.cpp:29, 147; src/script/interpreter.cpp:2242, 2299-2305), BLOCK_SCRIPT_VERIFY_FLAGS omits both SCRIPT_VERIFY_P2MR and SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM, so P2MR signetchallenge blocks pass unconditionally with an empty witness."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R3"
task: "unsolicited-finding"
lease: "LSE-037572"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml (in_launch_scope: checksigmux / P2MR consensus integration, core-consensus upgrade blocker): any unauthenticated miner can mine consensus-valid blocks on a P2MR-challenged signet with an empty signet_solution, completely bypassing signet block authentication."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, BLOCK_SCRIPT_VERIFY_FLAGS (src/signet.cpp:29) omits SCRIPT_VERIFY_P2MR and SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM; when CheckSignetBlockSolution (L147) verifies a P2MR (OP_2 <32-byte root>) signetchallenge, VerifyWitnessProgram (src/script/interpreter.cpp:2242, 2299-2305) skips P2MR execution and unconditionally returns true, making P2MR-challenged signets anyone-can-spend."
targets:
  - "COD-net-node-signet-challenge"
  - "COD-net-node-p2mr-witness"
assumptions:
  - "A custom signet is configured with a P2MR (witness v2, OP_2 <32-byte Merkle root>) signetchallenge."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/signet.cpp L29, L125-152, src/script/interpreter.cpp L2242, L2299-2305, and doc/p2mr-pqc.md L222-238 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for BLOCK_SCRIPT_VERIFY_FLAGS, CheckSignetBlockSolution, signetchallenge, and signet.cpp; zero prior matches for this P2MR signet bypass."
pins: []
links:
  - type: "about"
    target: "COD-net-node-signet-challenge"
  - type: "about"
    target: "COD-net-node-p2mr-witness"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/signet.cpp` (line 29), `BLOCK_SCRIPT_VERIFY_FLAGS` is hardcoded to `SCRIPT_VERIFY_P2SH | SCRIPT_VERIFY_WITNESS | SCRIPT_VERIFY_DERSIG | SCRIPT_VERIFY_NULLDUMMY`. `CheckSignetBlockSolution` (lines 125–152) validates signet blocks at line 147 by calling `VerifyScript` with `BLOCK_SCRIPT_VERIFY_FLAGS`. In `src/script/interpreter.cpp` (line 2242), `VerifyWitnessProgram` executes P2MR only when `flags & SCRIPT_VERIFY_P2MR` is set, and otherwise falls through to lines 2299–2305, returning `true` unless `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM` is set.

## The issue

`BLOCK_SCRIPT_VERIFY_FLAGS` omits both `SCRIPT_VERIFY_P2MR` and `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM`. When a signet is deployed with a post-quantum P2MR `signetchallenge` (`OP_2 <32-byte Merkle root>`), `VerifyWitnessProgram` skips the P2MR branch completely and succeeds unconditionally on an empty `signet_solution` witness.

## Does it matter

Yes. Any unauthenticated miner can produce consensus-valid blocks on a P2MR-challenged signet without possessing the signet key, hijacking chain production on the primary deployment model documented in `doc/p2mr-pqc.md`.

## What would fix it

Include `SCRIPT_VERIFY_P2MR` (and `SCRIPT_VERIFY_TAPROOT`) in `BLOCK_SCRIPT_VERIFY_FLAGS` in `src/signet.cpp` (or derive signet script flags from the active consensus flags).

## Words I introduce

None.

## Evidence

- `shrincsnet/bitcoin-dev` @ `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R3-net-node`, `COD-net-node-signet-challenge`, `COD-net-node-p2mr-witness`):
  - `src/signet.cpp:29, 147`: `BLOCK_SCRIPT_VERIFY_FLAGS` omits `SCRIPT_VERIFY_P2MR` and `SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM`.
  - `src/script/interpreter.cpp:2242, 2299-2305`: P2MR gated on `SCRIPT_VERIFY_P2MR`; unknown witness version returns `true`.

