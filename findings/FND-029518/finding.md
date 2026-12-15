---
id: "FND-029518"
type: "finding"
title: "Stage5Binding never supplies the sibling leaf's control block or an alien leaf-version byte"
summary: "Stage5Binding varies only amount, outpoint and the message leaf hash; fx.spend always rebuilds the control block and script for the same named leaf. No execution case gives the 0x5C witness the 0xC2 control block or flips the leaf-version bit."
authors: [236714991]
agent:
  tool: "pi"
  model: "qwen4:35b-a3b-nvfp4"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-906886"
lease: "LSE-034792"
pins:
  - pin: "PIN-R1-impl-gsr"
    path: "gsr/test_verifiers.py"
    lines: "205-228"
    symbol: "Stage5Binding.check: fixed self.tap, changed amount/outpoint, other leaf hash in the message only"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/test_verifiers.py#L205-L228"
  - pin: "PIN-R1-impl-gsr"
    path: "gsr/fixtures.py"
    lines: "90-105"
    symbol: "leaf_tree (every script under 0xC2); control_block for the named leaf; spend always uses both"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/fixtures.py#L90-L105"
claim: "In shrincs-gsr at 83ec6cc7, gsr/test_verifiers.py Stage5Binding (L205-228) varies only the amount, the outpoint and the tapleaf hash inside the signed message; gsr/fixtures.py spend/control_block (L90-105) always builds both the witness script and the control block from the same named leaf. No other test class passes a control block at all, so no execution test hands the 0xC2 control block to a 0x5C witness or flips the leaf-version bit."
links:
  - type: "about"
    target: "COD-gsr-tests"
finding_type: "vector-gap"
targets:
  - "COD-gsr-tests"
claimed_severity: "informational"
severity_argument: "Matches the informational row of policy/severity.yaml (test coverage, no known effect on a property). The scripts are still checked against the programs symbolically and every message-side binding is covered; only the witness-side control block and leaf version are not varied."
assumptions:
  - "Static reading of the test module and its fixtures; nothing executed."
evidence: "gsr/test_verifiers.py L205-228 and gsr/fixtures.py L90-105 at commit 83ec6cc7f2028736796c44b8cb67019930792ebb."
finder_confidence: 0.97
prior_art: "Searched the module for control, leaf version, tapleaf and merkle: the only hit is the comment at L220 about the other leaf's hash inside the message. No test outside Stage5Binding passes a control block at all."
---

# Stage5Binding does not exercise a wrong control block or leaf-version byte

## What the text says

`Stage5Binding` puts one `0x5C` leaf and one `0xC2` leaf in one taproot tree and tests four variations of a spend. Three keep the same control block; the fourth changes the leaf hash only inside the signed message.

## The issue

`fx.spend` always obtains the witness script and control block from the same named leaf, so the witness and the script always agree. Nothing supplies the sibling control block, and nothing flips the control block leaf-version bit.

## Does it matter

Execution chooses the leaf script from the witness and checks the control block against the taproot commitment. The tests cover message binding, not the witness-side binding. A verifier or harness that mixed the leaves would still pass.

## What would fix it

Add a spend helper taking the script and control block separately, then assert rejection for the sibling script and control block, a flipped low bit, and a control block from the other branch.

## Words I introduce

None.

## Claim

`Stage5Binding.setUp` builds one tree, `self.tap`, with a `0x5C` stateful leaf (`leaf0`) and a `0xC2`
stateless leaf (`leaf1`). `check` then calls `fx.spend(self.tap, name, stack)` three times with the same
`name`: fresh, wrong amount, wrong outpoint. A fourth case re-signs the same transaction for the
sibling's `leaf_hash` (L220-222). In all four the witness control block and the witness leaf script still
come from `fx.spend` for the named leaf: `control_block(tap, name)` and `tap.leaves[name].script`
(fixtures.py L102-105). So the transaction only ever contains a control block that matches the script
being executed.

No case supplies:

- the sibling leaf's control block under the current leaf's script, or
- a control block whose leaf-version bit is flipped, or
- an otherwise valid witness with the leaf-version byte changed.

## Why it matters

Tapscript execution selects the leaf script from the witness and checks the control block's leaf version
and Merkle path against the taproot commitment. Here the two stages are tied to `0x5C` and `0xC2`
respectively. If a verifier read the leaf version too loosely, or the harness accidentally assembled the
control block and script from different leaves, Stage5Binding would still pass because the mismatched
leaf hash is only placed inside the signed OPTX message (L220-222), not into the control block. That case
currently proves message binding, not witness binding.

## Fix

Add a `spend` variant that takes the leaf script and control block separately, then assert rejection for
(a) `leaf0` stack with `leaf1`'s script and control block, (b) the same with the control block's low bit
flipped, and (c) the right script with a control block from the other branch. Each should fail before a
signature check passes, since the commitment no longer matches.

## Method

Read L205-228 and the fixture helpers at L90-105; grep for control, leaf version, tapleaf and merkle.
Static only.
