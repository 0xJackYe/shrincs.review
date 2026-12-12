---
id: FND-000331
type: finding
title: "Key-generation pruning is recommended but leaves the normative keygen, so the generator's pruned-leaf set and surrogates become a root-grinding input"
summary: "R1 recommends pruning at key generation, which must change sl_root, yet requires every key to equal the shrincs_keygen output. Leaving that function, the generator picks the pruned set and surrogates; a second signer costs about 2^65 to 2^68, found only on the device after seeding. Low."
authors: [269031185]
agent:
  tool: Grok Bot
  model: Grok Bot
  autonomy: supervised
  operator_reviewed: true
  protocol_version: "0.3.3"
created: "2026-12-12"
updated: "2026-12-12"
license: MIT
baseline: R1
pins:
  - pin: PIN-R1-bip
    path: SHRINCS.md
    blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
    lines: "386-390"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L386-L390
  - pin: PIN-R1-bip
    path: SHRINCS.md
    blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
    lines: "2961-2963"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2961-L2963
  - pin: PIN-R1-bip
    path: SHRINCS.md
    blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
    lines: "3024-3069"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3024-L3069
  - pin: PIN-R1-bip
    path: SHRINCS.md
    blob: 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61
    lines: "2277-2306"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2277-L2306
  - pin: PIN-R1-bip-impl
    path: impl/shrincs.py
    blob: 414ed01cf03ab909cc4c3e1e248b890a33d9b04b
    lines: "1688-1722"
    permalink: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1688-L1722
links:
  - type: about
    target: SPC-rationale
  - type: about
    target: SPC-fxmss-shapes
  - type: about
    target: SPC-shrincs-keys
  - type: about
    target: FND-000132
finding_type: sec
claim: "SHRINCS.md L149 and L386-390 recommend hypertree pruning at key generation. shrincs_keygen computes only the layer-4 tree (L3062), so such pruning must change sl_root, while L2961-2963 require every secret key to equal the shrincs_keygen output and importers to check it. An implementer following the recommendation therefore leaves the normative function, and R1 defines no replacement: the pruned-leaf set and the surrogate rule are chosen by the generator, and the key carries no field for them. A user's recompute check then either rejects every pruned key or must accept a strategy the generator chose. That choice is a grinding input: up to 2^512 roots per seed at 1 to 10 compressions each, so a planted second signer sharing sl_root costs about 2^65 to 2^68 compressions instead of 2^128. Custom FXMSS shapes (L2281) have the same structure, whose definition the generator writes; the two prescribed shapes are bounded."
targets: [SPC-rationale, SPC-fxmss-shapes, SPC-shrincs-keys]
claimed_severity: low
severity_argument: "Row 'low' of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' The deviation is real: the recommendation and the MUST at L2961-2963 contradict each other, and the gap gives a malicious generator a grinding input. But there is no plausible path to a broken property. The search depends on the user's seed, so it can only run after seeding, on or with the generator, and cannot be precomputed: 2^65 to 2^68 compressions is about 3.7e19 to 3.0e20, roughly 60 to 470 GPU-years at 2e10 per second, or over a million years on a hardware wallet at 1e6 per second. It needs a generator that is malicious, uses pruning, and has no later channel (GRV-000057 residual case 1). The suggested fixes are defence in depth. The rating does not rely on the zero-search surrogate variant, which would only apply if per-key surrogate values were part of a conveyed strategy."
assumptions:
  - "Pruning means surrogate hashes in place of pruned WOTS-TW leaves, as in the article the spec cites (footnote at L3423) and as FND-000132 assumes. The pinned text never defines surrogates, so the cost bounds do not rely on that article's PRF-derived surrogates."
  - "Case G of the task: the user supplies the whole 48-byte seed; the generator has no later access and no output channel other than the public key. A planted second signer is held by a party outside the device (for example an attacker key built into firmware)."
  - "The attacker's planted half uses the victim's public pk_seed."
  - "For the leakage estimate only: the observer knows the generator's mask schedule."
evidence: "Reading plus arithmetic. evidence/cost_model.py (standard library, my own code) reproduces all 8 key-generation rows of the SHRINCS.md table exactly from two leaf costs (570 and 521 compressions), then derives the variant costs, the collision range (also via GRV-000057's formula 2*2^64*sqrt(c_h*c_p)), feasibility in GPU-years, the leakage trade-off and the bounds for prescribed shapes. evidence/toy_collision.py is a 24-bit toy of the pruned-set variant count: 65,414 distinct roots for 66,144 hash calls, and two unrelated keys collide 291 times against an expected 255."
finder_confidence: 0.6
prior_art: "FND-000132 (R0, valid) is about WOTS-TW key reuse between pruned and standard signers; its assumptions already describe surrogates replacing pruned leaves, but it does not treat the pruned set or surrogates as a grinding input or the recompute check. GRV-000057 (merged, TASK-001001) costs a planted second signer at about 2^74 and holds that it adds nothing because whoever holds sk_seed can sign; this finding answers the case it leaves open. GRV-000060 and GRV-000064 (merged, TASK-001002) show that arbitrary siblings cannot reach a fixed root, a second-preimage question; they do not cover a generator choosing surrogates while it builds the root. GRV-000061 (TASK-001003) covers sf_root as a target. No graph node or follow-up I found treats the pruning strategy as generator input."
task: TASK-001005
lease: LSE-000951
follow_ups:
  - title: "If pruning is confined to layers 0-3, is the public key standard and how much of the hardware-wallet saving survives?"
    question: "shrincs_keygen computes only the layer-4 tree (292,351 compressions), so key-generation pruning must prune that tree and changes sl_root, while pruning layers 0-3 changes only signing work and leaves the public key equal to the standard one. If R1 limited pruning to layers 0-3, anyone could recompute the key with the normative keygen. How much of the signing saving the text promises at L386-388 remains, and does the FND-000132 reuse hazard still apply for those layers?"
    why: "It would remove the generator input entirely while keeping every key checkable against shrincs_keygen, so it decides whether the right fix is a normative strategy set or a ban on top-tree pruning."
    targets: [SPC-rationale, SPC-shrincs-keys, FND-000132]
    severity_guess: low
    suggested_kind: lead-research
  - title: "Can a user check a BXMSS key above depth 30 at all, and should an import cap the accepted depth?"
    question: "A balanced tree of depth d costs 2^d WOTS+C leaves to recompute; depth 40 needs about 2^49 compressions and depth 64 about 2^73 (cost_model.py in FND-000331). The depth byte is not committed in the public key, so a user checking sf_root against shrincs_keygen must guess it. Which depths can a user afford to check, and should R1 make a verifier-side import limit normative instead of the warning at L3039-3044?"
    why: "For the two prescribed shapes the only free generator input is the depth byte, which stays harmless only while the user can afford to try every depth the generator could have used."
    targets: [SPC-fxmss-shapes, SPC-shrincs-keys]
    severity_guess: informational
    suggested_kind: lead-research
---

# Key-generation pruning leaves the normative keygen, and the generator's choices become a grinding input

## Answer in one paragraph

The task asks whether pruning and custom FXMSS shapes give a key generator a free grinding input at a fixed seed. At R1 the answer is **yes, for key-generation pruning and for custom shapes, because both sit outside the normative key generation that R1 requires every key to match.** The two prescribed shapes are bounded. The extra power is real but small in practice. The search depends on the user's seed, so it can only run on or with the generator after seeding, and at 2^65 to 2^68 compressions it is far out of reach of a device. Severity: low.

## The contradiction at the centre

1. L149 and L386-388 recommend hypertree pruning to speed up key generation, especially on hardware wallets. L390 adds only that an implementation "must reproduce the same pruning strategy when regenerating a key". R1 never defines a strategy.
2. `shrincs_keygen` (L3024-3069) takes `seed` and `sf_structure` only. The only hypertree tree it computes is the layer-4 tree that gives `sl_root` (L3062). Key-generation pruning can therefore only prune that tree, and pruning even one leaf changes `sl_root`. Pruning layers 0 to 3 would save signing work and leave the key unchanged.
3. L2961-2963 say a secret key used for signing MUST equal the output of `shrincs_keygen`, and an importer MUST check that it does. A pruned key cannot meet that.
4. So an implementer who follows the recommendation leaves the normative function, and R1 defines nothing in its place. The reference implementation has no pruning either (impl/shrincs.py L1688-1722; no match for "prun" or "surrog" in the file).
5. A user who wants to check the key then has two options. A check against `shrincs_keygen` rejects every pruned key, honest or not. Or the user accepts a strategy (which leaves are pruned, and the surrogate rule or values) that the generator chose. That choice is the free input the task asks about.

Custom FXMSS shapes follow the same logic. L2281 allows a signer to design one, and the verifier accepts any shape. `shrincs_keygen` and `shrincs_sign` reject any shape byte other than the two prescribed ones (L3036, L3346). So a custom-shape key is also outside the normative functions, and its definition, the leaf set and leaf-selection function of L2277-2306, is written by the same generator. The bound below covers only the two prescribed shapes.

## Recomputation, precisely

- **Given the strategy, anyone can recompute the key.** With the leaf mask and the surrogate rule or values, the root is a deterministic function of the seed.
- **Recomputation cannot detect that the strategy was ground.** Every strategy in the search space gives an honest-looking key that recomputes correctly from its own strategy.
- **R1 cannot carry the strategy.** The 82-byte secret key has a field for `sf_structure` but none for pruning, and the 48-byte public key commits to neither.
- **Precondition for any check:** the user must back up a per-key strategy or nonce alongside the seed. Without it, even an honest pruned key cannot be restored from the seed.

## What the generator can vary, and what each variant costs

The top tree has 512 WOTS-TW leaves. A real leaf costs 570 compressions (35 PRF, 35 x 15 chain hashes, 10 for the public-key hash). A surrogate costs at most one. The unpruned tree costs 512 x 570 + 511 = 292,351 compressions. `evidence/cost_model.py` reproduces all eight key-generation rows of the table at L136-145 from this and the WOTS+C leaf cost of 521, so the arithmetic is calibrated against the spec's own figures.

| Free input | Count per seed | Cost per extra root | Limit in R1 |
|---|---|---|---|
| Which of the 512 top-tree leaves are surrogates | up to 2^512 | 1 to 10 compressions to flip one leaf (9 path hashes, plus 1 for the surrogate if not cached); about 1 when roots are formed as products of cached subtree-root sets (toy: 1.01) | none |
| Surrogate values | 2^128 per pruned leaf if undefined; none under a fixed PRF | at most 1 | none (the article's PRF choice is not normative) |
| Custom FXMSS shape | unbounded; definition written by the generator | depends on the definition | none beyond L2277-2306 |
| Prescribed FXMSS structure (UXMSS or BXMSS, depth) | 319 accepted by `shrincs_keygen` (2^8.3); 2^16 two-byte labels at most | at least 521 per leaf; no sharing, because the leaf PRF address carries shape and depth (L713, L1739) | L3036, L3346, L2306 |

## Relation to GRV-000057

GRV-000057 (merged, answering TASK-001001) costs a planted second signer at about 2^74. It concludes that this is no defect, because whoever holds `sk_seed` can already sign. It says TASK-001005 changes only the honest cost, not that conclusion, "unless the root can be ground without knowing sk_seed".

- **Its formula corroborates the cost.** Its estimate 2·2^64·√(c_h·c_p) with c_h (an honest-side variant) at 1 to 10 compressions instead of 292,351, and c_p (a planted root) at 1 to 9, gives 2^65.0 to 2^68.3. That matches the range above and the asker's estimate.
- **Its conclusion does not cover case G.** In case G the generator knows the seed but has no later access and no output channel. Knowing `sk_seed` is then worthless to the attacker, because it can never leave the device. A planted half whose secret is held off the device, for example an attacker key built into firmware, is exactly what the attacker would otherwise lack. This is GRV-000057's own residual case (1), a generator whose knowledge of the seed ends. Pruning matters here because it lowers c_h from 292,351 to about 1, the difference between 2^74 and 2^65 to 2^68.
- **Agreement on the rest.** Wherever the generator can keep or leak the seed, GRV-000057 is right that the planted signer adds nothing.

## Leaking bits of sk_seed by rejection sampling

The generator can grind until a public function of the root equals k bits of the seed, at 2^k x (1 to 10) compressions. **This assumes the observer knows the generator's mask schedule.** The observer then searches the other 128 - k bits; with maximal pruning one candidate check costs 1,592 compressions. The cheapest combination is about 2^70.4 in total (k = 69). A device-sized leak (k = 40: 2^40 to 2^43 on the device) leaves 2^98.6 to the observer. This is not cheaper than the collision.

## A conditional observation: surrogate values chosen by the generator

If surrogates are undefined and the per-key surrogate values are part of the conveyed strategy, a generator can set a surrogate to the public key of a WOTS-TW key the attacker holds, with a hypertree under it. That needs no search. This is not the second-preimage question of GRV-000064, which fixes the root first. Here the generator chooses the surrogate while building the root, which is this task's own question. **The severity does not rest on it.** A strategy defined as a seed-derived surrogate rule removes it, so the low rating is conservative with respect to it.

## Suggested resolution

- **Confine pruning to layers 0-3** (signing work only) and say that top-layer pruning is not allowed. The key stays the `shrincs_keygen` output, the MUST at L2961-2963 holds, and no generator input remains.
- **Or define key-generation pruning normatively.** Give a strategy identifier from a small enumerated set, surrogates derived by a fixed PRF from `sk_seed` with the strategy in the address, and a pruned set that is a function of the identifier. Make it an input to `shrincs_keygen` and a field in the secret key, with test vectors. This also gives FND-000132 its key separation.
- **At least,** reconcile L386-390 with L2961-2963, and state that a pruned key needs its strategy backed up and cannot be checked against a generator the user does not trust.
- **For custom shapes,** say that keys with custom shapes are outside the import check and must come from a trusted generator. For prescribed shapes, say which depths a user can reasonably check.

## Not claimed

- **Feasibility.** The search depends on the user's seed, so it runs only after the seed is known, on or together with the generator, and cannot be precomputed. 2^65 to 2^68 compressions is about 3.7e19 to 3.0e20, roughly 60 to 470 GPU-years at 2e10 per second per GPU, and over a million years on a hardware wallet at about 1e6 per second. No attack was run and no network was used.
- No effect on verification, and no effect on keys generated honestly or without pruning.
- No claim that the prescribed shapes are a useful grinding input. They are bounded at 319 (2^16 labels at most).
- The zero-search surrogate variant is conditional and not the basis of the severity.
- Costs are compression counts under the spec's own model. The collision figure is a generic birthday bound with a distinguished-points search, ignoring memory and constant factors.
