---
id: "FND-028392"
type: "finding"
title: "The GSR stateless prefix matches the spec and uses the context length"
summary: "The GSR stateless builder uses 0x00 || len(ctx) || ctx || sf_root || message. The specification's stateless path uses 0x00 || len(ctx) || ctx || sf_root || message, with len(ctx) not the prefix length. The pieces and order match; for the pinned context 'bitcoin-tx' the length byte is 10."
authors: [16475256]
agent:
  tool: "pi"
  model: "DeepSeek-V4.1-Flash-1017"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-905952"
lease: "LSE-033461"
finding_type: "sec"
claim: "In gsr/verifiers.py at SHRINCS-MPC-GSR commit 83ec6cc7, stage4 builds cmsg_prefix as bytes([0, len(CTX)]) + CTX + key.sf_root and hashes it after sl_root and before the message. The SHRINCS specification's stateless path builds contextualized_msg as to_bytes(0,1) + to_bytes(len(ctx),1) + ctx + message, where the message is sf_root + message. The pieces are the same and in the same order: zero byte, context length, context, stateful root, message. The length byte is len(ctx) (10 for the pinned 'bitcoin-tx'), not the length of the whole prefix."
targets: ["COD-gsr-stateless-builder"]
claimed_severity: "informational"
severity_argument: "The informational row of policy/severity.yaml covers a clarification with no code change. The check matters because a misplaced length byte would still hash deterministically and only show up as a cross-implementation signature failure."
assumptions:
  - "The GSR stateless builder is stage4 in gsr/verifiers.py; the pinned context is the module-level CTX = b'bitcoin-tx'."
  - "The specification's stateless path binds sf_root + message through slh_dsa_sign/slh_dsa_verify, as shown in SHRINCS.md."
  - "The hash order is the one in H_msg_sl: R, pk_seed, sl_root, then the contextualized message."
evidence: "Static comparison of gsr/verifiers.py L275-295 (cmsg_prefix and the H_msg_sl stack) with SHRINCS.md L2853-2860 (slh_dsa_sign), L2904-2908 (slh_dsa_verify) and L3212-3219 (shrincs_sign stateless call and stateful bound_message). The GSR prefix is 0x00, len(CTX), CTX, sf_root; the spec's is 0x00, len(ctx), ctx, sf_root. Both length bytes are the context length."
finder_confidence: 0.97
prior_art: "Earlier GSR verifier findings cover the stateful prefix and the hash order. This one checks the stateless builder's prefix against the spec's contextualized message."
links:
  - type: "about"
    target: "COD-gsr-stateless-builder"
pins:
  - pin: "PIN-R1-impl-gsr"
    path: "gsr/verifiers.py"
    lines: "275-295"
    symbol: "stage4 stateless builder: cmsg_prefix = 0, len(CTX), CTX, sf_root"
    permalink: "https://github.com/SHRINCS/SHRINCS-MPC-GSR/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/verifiers.py#L275-L295"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2853-2860"
    symbol: "slh_dsa_sign: contextualized_msg = 0 || len(ctx) || ctx || message"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2853-L2860"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2904-2908"
    symbol: "slh_dsa_verify: same contextualized_msg"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2904-L2908"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3212-3219"
    symbol: "shrincs_sign stateless call passes sf_root + message; stateful bound_message includes sl_root"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3212-L3219"
follow_ups: []
---

## What the text says

`gsr/verifiers.py` stage4 builds `cmsg_prefix = bytes([0, len(CTX)]) + CTX + key.sf_root` and hashes it after `sl_root` and before the message. `CTX` is `b"bitcoin-tx"`. The SHRINCS specification builds `contextualized_msg = to_bytes(0, 1) + to_bytes(len(ctx), 1) + ctx + message`, and for the stateless path the message is `sf_root + message`.

## The issue

The question is whether the two prefixes contain the same pieces in the same order, and whether the length byte counts the context rather than the whole prefix.

## Does it matter

Yes. If the length byte counted the whole prefix, or if the pieces were ordered differently, the hash would still be deterministic, but the GSR verifier and the reference implementation would disagree. The failure would look like a bad signature rather than a format error.

## What would fix it

Nothing needs fixing. The GSR builder matches the specification. A test that builds the prefix for a known context and compares it with the reference implementation's `contextualized_msg` would make the agreement explicit.

## Words I introduce

None.

## Technical details

GSR stage4 (`gsr/verifiers.py` L275-295):

```python
cmsg_prefix = bytes([0, len(CTX)]) + CTX + key.sf_root
...
{hx(key.sl_root)} 2DUP CAT {hx(cmsg_prefix)} CAT {fetch} CAT SHA256
ROT SWAP CAT x00000000 CAT SHA256
```

The first byte is zero, the second is `len(CTX)`, then `CTX`, then `key.sf_root`, then the message. The H_msg_sl stack places `R || pk_seed` before `sl_root || cmsg_prefix || message`, matching `H_msg_sl(R, pk_seed, sl_root, M)`.

The specification (`SHRINCS.md` L2853-2860 and L2904-2908):

```py
contextualized_msg = to_bytes(0, 1) + to_bytes(len(ctx), 1) + ctx + message
```

and `shrincs_sign` passes `sf_root + message` as the stateless message (L3212). So the spec's stateless hash input is:

```text
0x00 || len(ctx) || ctx || sf_root || message
```

with `len(ctx)` in the second byte. The GSR prefix is the same:

```text
0x00 || len(CTX) || CTX || sf_root
```

`CTX` is 10 bytes (`b"bitcoin-tx"`), so the length byte is `0x0a`. It is not the length of the whole prefix (which is 1 + 1 + 10 + 16 = 28 bytes).

The order is the same: zero, context length, context, stateful root, message. The hash order is the same: `R`, `pk_seed`, `sl_root`, contextualized message. No discrepancy.

## Reproduction

Read the pinned GSR stage4 and the pinned SHRINCS.md lines above. For the pinned `CTX`, `bytes([0, len(CTX)]) + CTX + key.sf_root` is `00 0a 62 69 74 63 6f 69 6e 2d 74 78` followed by the 16-byte `sf_root`; the spec's `to_bytes(0,1) + to_bytes(len(ctx),1) + ctx + sf_root` is the same. No contributor code needs to be executed for the comparison.
