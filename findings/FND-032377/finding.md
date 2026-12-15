---
id: "FND-032377"
type: "finding"
title: "SignTaproot signs uncommitted PSBT tapleaves and picks forged control blocks"
summary: "In bitcoin-dev (src/script/sign.cpp:618-629), SignTaproot never verifies that PSBT_IN_TAP_LEAF_SCRIPT control blocks commit to the WitnessV1Taproot output key. It signs attacker-injected fake tapleaves (leaking Schnorr sigs) and picks forged 33-byte control blocks, blocking finalization."
authors: [854860]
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
baseline: "R3"
task: "unsolicited-finding"
lease: "LSE-038698"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: twofold multi-party Taproot PSBT flaw enabling (1) finalization DoS via a forged 33-byte control block shadowing valid depth>=1 leaves, and (2) an unauthorized BIP 340 Schnorr signature oracle over uncommitted attacker-injected tapleaves."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, SignTaproot (src/script/sign.cpp:618-629) iterates all (script, leaf_ver)->control_blocks from PSBT_IN_TAP_LEAF_SCRIPT without verifying Taproot commitment against WitnessV1Taproot output, signing attacker-injected uncommitted leaf scripts into taproot_script_sigs and blindly selecting *control_blocks.begin() (shortest vector) so a forged 33-byte control block breaks VerifyScript."
targets:
  - "IMP-net-node"
assumptions:
  - "A wallet processes a multi-party Taproot PSBT (walletprocesspsbt/finalizepsbt) where an untrusted co-signer or coordinator can inject PSBT_IN_TAP_LEAF_SCRIPT entries."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/script/sign.cpp L558-636, L817, src/psbt.h L812-829, and src/psbt.cpp L326-328 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for SignTaproot and PSBT_IN_TAP_LEAF_SCRIPT; FND-026863 covers FromSignatureData dedup and FND-024356 covers AddInput clearing \u2014 neither covers unverified control block signing/selection in SignTaproot."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/psbt.h` (lines 812–829), `PSBTInput::Unserialize()` accepts any `PSBT_IN_TAP_LEAF_SCRIPT` whose control block length is `33 + 32*k`, without checking commitment to the output key. `PSBTInput::FillSignatureData()` (`src/psbt.cpp:326-328`) copies all entries into `sigdata.tr_spenddata.scripts`, which stores control blocks ordered by `ShortestVectorFirstComparator`. In `SignTaproot()` (`src/script/sign.cpp:618-629`), the loop iterates over every entry, calls `SignTaprootScript()`, and selects `*control_blocks.begin()` as the final witness control block.

## The issue

`SignTaproot()` never verifies that any control block commits `(script, leaf_ver)` to `output` (`WitnessV1Taproot`). First, it signs attacker-injected leaf scripts that are not committed in the UTXO's Taproot tree and exports the resulting BIP 340 Schnorr signatures in `PSBT_IN_TAP_SCRIPT_SIG`. Second, because `ShortestVectorFirstComparator` places any forged 33-byte control block ahead of legitimate depth >= 1 (65+ byte) control blocks, `SignTaproot()` selects the forged control block, causing `ProduceSignature()`'s `VerifyScript()` (line 817) to fail without trying valid control blocks.

## Does it matter

In multi-party Taproot PSBT workflows, an untrusted co-signer or coordinator can (1) permanently DoS `walletprocesspsbt`/`finalizepsbt` on any script-path spend at depth >= 1 by injecting a 33-byte bogus control block, and (2) abuse the victim's wallet as a signing oracle to produce valid BIP 340 Schnorr signatures over arbitrary uncommitted Tapscript leaves (`pk(K_victim)`).

## What would fix it

In `SignTaproot()` (`src/script/sign.cpp:618-629`), filter `control_blocks` through Taproot commitment verification against `output` (`WitnessV1Taproot`), `leaf_ver`, and `script` (matching `VerifyTaprootCommitment()`), and skip any leaf script that has no valid control block before invoking `SignTaprootScript()`.

## Words I introduce

- **Control-block shadowing**: Injecting a forged 33-byte control block so `ShortestVectorFirstComparator` selects it ahead of a legitimate 65+ byte control block.
- **Uncommitted tapleaf signing oracle**: Causing a wallet to produce valid BIP 340 Schnorr signatures for a Tapscript leaf that is not committed to by the spent Taproot output key.

## Detailed Analysis

### Code Path

1. `PSBTInput::Unserialize` (`src/psbt.h:812-829`) validates only `(cb.size() - 33) % 32 == 0`.
2. `SignTaproot` (`src/script/sign.cpp:618-629`) invokes `SignTaprootScript` for every `(script, leaf_ver)` in `sigdata.tr_spenddata.scripts` and sets the witness control block to `*control_blocks.begin()`.
3. `ProduceSignature` (`src/script/sign.cpp:817`) rejects the witness via `VerifyScript` without retrying remaining control blocks.

### Reproduction Steps

1. Fund a Taproot output with a script-path leaf `S` at depth >= 1 (65-byte control block).
2. Create a PSBT spending it and inject `PSBT_IN_TAP_LEAF_SCRIPT` with a 33-byte bogus control block (`0xc0` + 32 arbitrary bytes) for leaf `S` (or `pk(K_victim)`).
3. Run `walletprocesspsbt` / `finalizepsbt`: the forged 33-byte control block shadows the valid 65-byte control block and breaks finalization, while `pk(K_victim)` receives a valid Schnorr signature in `PSBT_IN_TAP_SCRIPT_SIG`.

