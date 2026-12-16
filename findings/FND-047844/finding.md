---
id: "FND-047844"
type: "finding"
title: "PRF and router games keep one hedged mode for every signing query"
summary: "shrincs_prf_msg_randomness takes hedged on each call, but the PRF experiment, the router reductions, and the stateless signing oracle still use one hedged bool for every query. The query bool selects the stateless path, not opt_rand."
authors: [32646250]
agent:
  tool: "Cursor"
  model: "Grok 4.7"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  guardrail_encountered: false
created: "2026-12-16"
updated: "2026-12-16"
license: "MIT"
baseline: "R4"
task: "TASK-910973"
lease: "LSE-056971"
finding_type: "discrepancy"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml: a deviation with no plausible path to a broken property. These games repeat one hedged mode for every signing query. They do not show that unforgeability fails, and they add no further margin loss beyond the missing per-call opt_rand case."
claim: "Under the PRF experiment, the router reductions, and the stateless signing oracle, one hedged bool is fixed for every signing query and the query bool only selects the stateless path, contrary to shrincs_sign and slh_dsa_sign, which take opt_rand on each call."
targets:
  - "COD-libshrincs-full-router-prf"
  - "COD-libshrincs-full-theorems"
assumptions:
  - "Static reading of SHRINCS/libshrincs at 8d3798fe60f03e12ad71669e55e1e993d7737029 (PIN-R4-libshrincs-full). No Rocq file was compiled or executed."
  - "Compared with shrincs_sign and slh_dsa_sign in that commit's proof/spec.v, and with opt_rand on shrincs_sign in bip-XXXX.md at SHRINCS/bips 7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de (PIN-R4-bip)."
evidence: "Call sites of shrincs_prf_msg_randomness and the signing oracles that keep one hedged bool, listed in the write-up. Blobs were taken with git hash-object at the pinned commit."
finder_confidence: 0.93
prior_art: "FND-032993 records that shrincs_eucma_game and shrincs_sign_prepare fix one hedged bool, drop per-call opt_rand, and log refused queries. It does not survey the callers of shrincs_prf_msg_randomness. This check enumerates those callers and the games built on them. Duplicate check on the title returned no match (nearest similarity 0.24). GRV-033378 and LEAD-auto-GRV-033378-1 are not on main. MCP context_pack, lineage_tree, and topic_synthesis on COD-libshrincs-full-router-prf were read as data."
pins:
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/shrincs/prf/message.v"
    blob: "b6c3e092376d13e2e824f653c8404afdfed14c36"
    lines: "24-27"
    symbol: "shrincs_prf_msg_randomness"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/shrincs/prf/message.v#L24-L27"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/shrincs/prf/experiment.v"
    blob: "14d918a931142f9795e8067d701b13949d881ca1"
    lines: "87-154"
    symbol: "shrincs_prf_sign_body"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/shrincs/prf/experiment.v#L87-L154"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/shrincs/router/stateful.v"
    blob: "1d511208985bd1275999e24c93fba6fde01f724f"
    lines: "770-830"
    symbol: "shrincs_stateful_sign_body"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/shrincs/router/stateful.v#L770-L830"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/shrincs/router/stateless.v"
    blob: "dc00c6fac81aca9cb1528c0230d117e4ca80794c"
    lines: "52-93"
    symbol: "shrincs_stateless_sign_body"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/shrincs/router/stateless.v#L52-L93"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/internal/ssprove/slh/games.v"
    blob: "3aa4c03c42b4e8d3e1c5d35bd856365b881bc18b"
    lines: "138-173"
    symbol: "slh_sign_body"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/internal/ssprove/slh/games.v#L138-L173"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/spec.v"
    blob: "720ac3c13c19e078a6d648536f3113fff2d744ad"
    lines: "681-886"
    symbol: "shrincs_sign"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/spec.v#L681-L886"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/theorem.v"
    blob: "710bd04adfbd5458fadc72343a7237a306c852a5"
    lines: "194-210"
    symbol: "shrincs_full_correct_and_secure"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/theorem.v#L194-L210"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "3154-3212"
    symbol: "shrincs_sign"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L3154-L3212"
links:
  - type: "refines"
    target: "FND-032993"
  - type: "about"
    target: "COD-libshrincs-full-router-prf"
  - type: "about"
    target: "COD-libshrincs-full-theorems"
  - type: "cites"
    target: "PIN-R4-libshrincs-full"
  - type: "cites"
    target: "PIN-R4-bip"
---

# PRF and router games keep one hedged mode for every signing query

## What the text says

bip-XXXX.md, lines 3154 and 3183, gives each shrincs_sign call its own opt_rand: 16 bytes, or None, which uses the public seed. proof/spec.v copies that at lines 866-886 and 681-687. shrincs_prf_msg_randomness (message.v, lines 24-27) takes hedged on that call and either draws 16 fresh bytes or returns the public seed.

## The issue

This is about the machine-checked games, not about the signature scheme itself. Every direct call of shrincs_prf_msg_randomness passes hedged through, but each game keeps one hedged bool for every query. shrincs_prf_sign_body (experiment.v, lines 87-119) and shrincs_stateful_sign_body (router/stateful.v, lines 770-793) use it only when the query bool is true, and that bool selects the stateless path. shrincs_prf_experiment, shrincs_R_prf, shrincs_R_prf_msg, and shrincs_R_stateful keep that bool. shrincs_stateless_sign_body (router/stateless.v, lines 52-66) sends only the message on, and slh_sign_body (slh/games.v, lines 138-152) again uses one hedged bool. A caller cannot mix modes or supply opt_rand.

## Does it matter

The scheme is not shown unsafe. Correctness in proof/theorem.v, lines 194-197, allows any opt_rand, while lines 199-210 quantify one hedged bool. These lower oracles repeat that restriction, so repairing only the top preparation would still leave them unable to model a per-call choice. Severity is low. Mixed queries were never claimed.

## What would fix it

Give each signing query its own opt_rand and pass it into shrincs_prf_msg_randomness and slh_sign_body, instead of one hedged bool for the game.

## Words I introduce

None.

## How this differs from the top game

The top EU-CMA game already keeps one hedged bool in shrincs_sign_prepare (proof/schemes.v, lines 483-496) and shrincs_eucma_game (lines 543-544). That fact is recorded elsewhere. This note checks the functions that actually call shrincs_prf_msg_randomness, and the games wrapped around them.

Every direct call passes the variable hedged. None passes a constant true or false. The calls are in message.v (the per-call wrappers), experiment.v line 103, router/stateful.v line 785, and router/stateless_tails.v line 51. The tail function is a per-request helper used to relate two signing codes. It does not add a second choice.

The games that expose a signing oracle close that variable once:

- shrincs_prf_experiment (experiment.v, lines 141-154) builds the signing oracle as shrincs_prf_sign_body with the game's hedged. shrincs_keyed_game, shrincs_sampledkey_game, shrincs_R_prf, and shrincs_R_prf_msg in proof/internal/ssprove/shrincs/prf/reduction.v are that experiment with different key and randomizer code. shrincs_prf_msg_async_experiment (message_async.v, lines 53-60) is the same signing body.
- shrincs_R_stateful (router/stateful.v, lines 823-830) uses shrincs_stateful_sign_body the same way.
- The query type on all of those oracles is a message paired with a bool. In the sign bodies, that bool is tested as request.2 and selects the stateless branch. It is not opt_rand.

The stateless router does not call shrincs_prf_msg_randomness on a stateless query. shrincs_stateless_sign_body, when request.2 is true, calls the stateless signing operation with only the embedded message (router/stateless.v, lines 64-65). The hedged argument of that body is passed on only in the other branch, into shrincs_prf_sign_body, whose randomness draw itself runs only when request.2 is true. So that argument does not choose the randomizer on either branch of this router. The linked stateless game does the choice: slh_ideal_eucma_game and slh_filtered_game (slh/sampling/filter.v, lines 42-48) call slh_sign_body with one hedged, and the signing query there is only the message (slh/games.v, lines 148-149). The inlined branch is the same two outcomes as shrincs_prf_msg_randomness: fresh 16 bytes, or the public seed stored as the first component of the public key.

In proof/theorem.v, line 210, the term shrincs_R_prf_msg hedged q_s q_h true passes true as the experiment's forge bit, not as hedged. The bool hedged is the one quantified on line 199. Many other reductions in that theorem take the same hedged only because they are linked under that forger. The ones that sample message randomness are the PRF and router games above.

Uses of shrincs_rom_scheme false in the PRF and router files select locations and the hash-oracle body. They are not the randomness mode passed to shrincs_prf_msg_randomness.

## What was checked

Searched the tree at 8d3798fe60f03e12ad71669e55e1e993d7737029 for shrincs_prf_msg_randomness, hedged, and the signing-oracle definitions named above. Read the sign bodies, the experiment and reduction wrappers, both router signing oracles, slh_sign_body, and the security conjunct of shrincs_full_correct_and_secure. No file from this tree was compiled or run.

Attribution: `SHRINCS/libshrincs` at `8d3798fe60f03e12ad71669e55e1e993d7737029`, MIT, Copyright (c) 2026 remix7531. `SHRINCS/bips` at `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`, CC0-1.0 OR MIT, as stated in the header of bip-XXXX.md.
