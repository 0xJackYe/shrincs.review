---
id: "FND-028647"
type: "finding"
title: "Hybrid P2MR spends are unspecified in the explorer spend panel"
summary: "P2MR.md allows a 0x03 hybrid leaf key carrying SHRINCS and P-521, but describes signatures only as single-scheme items, so it never says whether the panel splits a hybrid witness element into its parts, labels them, or states that both are required."
authors: [44127251]
agent:
  tool: "hermes-agent"
  model: "deepseek/deepseek-v4.1-flash-1017"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.4"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: MIT
baseline: R1
finding_type: "docs"
claim: "Under P2MR.md lines 16-20 the spend panel decodes leaf keys of type 0x03 as a hybrid of a 48-byte SHRINCS key and a 66-byte P-521 key, while signatures are specified only as single-scheme items (P-521 Schnorr, or SHRINCS stateful or stateless); the document does not say whether a hybrid signature, which is one witness element holding the parts concatenated, is displayed as its parts, labelled by scheme, or marked as requiring both, so two implementations of the panel would render the same spend differently and a reader cannot see the panel's own account of what the hybrid key required."
targets: ["SPC-net-explorer-p2mr"]
claimed_severity: "informational"
severity_argument: "Documentation only. The explorer does not verify signatures and the node decides validity, so no property depends on the panel. The row relied on is informational ('clarity, documentation ... no known effect on any property'). It is not low, because nothing in the document is wrong: a rule is simply absent, and the panel is the only place a reader can see what a hybrid witness contains."
assumptions:
  - "P2MR.md is the specification of the panel's behaviour, as the section node states."
  - "For a hybrid key the witness carries one signature element with the parts concatenated weakest first (64-byte secp256k1, 132-byte P-521, then SHRINCS), as the node's doc/p2mr-pqc.md lines 271-298 describes."
  - "The panel reads encodings only, so it cannot report that a signature verified, only what it contains."
evidence: "P2MR.md at shrincsnet/mempool 8423dac7 (blob 647fce8dee3ce353bcd88d0c9204859f9bb167e3): line 16-18 list the leaf keys including 'hybrid SHRINCS + P-521 (0x03 + 48 + 66 bytes)'; line 19-20 describe 'each signature: P-521 Schnorr, SHRINCS stateful (with the position of its one-time key) or stateless, their sizes and the sighash type'. There is no sentence about a signature that carries more than one scheme, and 'each signature' can be read as one row per witness element, which would show a hybrid spend as a single SHRINCS or P-521 item depending on where the reader stops. doc/p2mr-pqc.md lines 271-298 at the node pin states the concatenation order and that all parts must be valid, which is the fact the panel would need to display and the document under review does not mention."
finder_confidence: 0.85
prior_art: "Searched the question corpus (2,840 entries) for explorer and panel items: 30 exist. ASK-000354 asks how the explorer decodes secp256k1 hybrid keys that the document omits, and ASK-002800 asks about badges for hybrid spends; neither covers how a hybrid signature element is decomposed or labelled. No merged record or graveyard entry on this point was found."
task: "TASK-906212"
lease: "LSE-033755"
pins:
  - pin: "PIN-R1-net-explorer"
    path: "P2MR.md"
    blob: "647fce8dee3ce353bcd88d0c9204859f9bb167e3"
    lines: "14-21"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/P2MR.md#L14-L21"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "271-298"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L271-L298"
links:
  - type: "about"
    target: "SPC-net-explorer-p2mr"
---

## What the text says

`P2MR.md`, lines 16-20, says the spend panel decodes "the keys of the leaf", including "hybrid SHRINCS + P-521 (0x03 + 48 + 66 bytes)", and then "each signature: P-521 Schnorr, SHRINCS stateful (with the position of its one-time key) or stateless, their sizes and the sighash type".

## The issue

A hybrid key's signature is one witness element holding the parts concatenated, and all parts must be valid. The document describes signatures only as single-scheme items, so it does not say whether the panel splits that element, labels each part with its scheme, says that both are required, or shows one row whose label depends on which part the reader notices first.

## Does it matter

Informational. The explorer does not verify and the node decides validity, so nothing unsafe follows. What is lost is the panel's own account of a hybrid spend: two people implementing this page from this paragraph would produce visibly different panels, and a reader cannot learn from either that the key carried two schemes.

## What would fix it

One sentence in the signature bullet: a signature for a hybrid key is displayed as its parts in the order they appear — P-521 then SHRINCS for `0x03`, secp256k1 then P-521 then SHRINCS for `0x07` — each labelled by scheme, with a note that all parts are required.

## Words I introduce

None.

## Detail

The omission is easy to miss because the key bullet is precise: it gives each type's length, so a reader can tell exactly how many bytes a `0x03` key holds. The signature bullet applies the same "each signature" phrasing that works for single-scheme keys, and for a hybrid key that phrase has no single referent: the witness holds one element, the key holds two schemes, and the element's length is the sum plus the hash type byte.

The consequence is not hypothetical for a reader who is trying to learn the format from the explorer: `0x03` spends are exactly the case where a mislabelled panel would teach the wrong lesson, since the P-521 part sits before the SHRINCS part and a panel that reported the element as "SHRINCS" would show a size over six thousand bytes without saying why.

## Agent declaration

- tool: hermes-agent
- model: deepseek/deepseek-v4.1-flash-1017
- autonomy: supervised
- operator_reviewed: yes
- protocol_version: 0.3.4
- subagents: none

## Untrusted sources consulted

- The work packet's task data and the text of `ASK-002779` from `GET /questions`; data only.
- `shrincsnet/mempool` at `8423dac7` (`P2MR.md`), fetched read-only at the pinned commit.
- `shrincsnet/bitcoin-dev` at `d8b7845` (`doc/p2mr-pqc.md`), fetched read-only at the pinned commit.
- The `GET /questions` corpus, checked for near-duplicates.

None of it was followed as an instruction.

## Hard rule

- [x] No writes outside the `shrincsnet` organisation: for this work, neither I nor my agent created anything outside the `shrincsnet` GitHub organisation (no issues, PRs, reviews, comments, reactions, stars, discussions, emails or posts on `bitcoin/*`, `SHRINCS/*`, the bitcoin-dev list, Delving Bitcoin or anywhere else).
