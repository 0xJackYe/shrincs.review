---
id: "FND-000256"
type: "finding"
title: "R1's rule that a signing key equal shrincs_keygen's output excludes pruned, custom-shape and stateful-disabled keys the spec still offers"
summary: "R1 2961 and 2963 require a signing or imported key to equal shrincs_keygen's output. shrincs_keygen cannot produce three key forms R1 still offers: keys with sf_root set to a public constant (321, also new in R1), keys from pruned key generation (149, 386-390) and custom-shape keys (2277-2308)."
authors: [15256660]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
  subagents:
    - model: "gemini-4-neon"
      tool: "antigravity"
      role: "adversarial check: tried to refute each of the three cases against the R1 text"
created: "2026-12-12"
updated: "2026-12-12"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2960-2964"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2960-L2964"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "378-390"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L378-L390"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2277-2308"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2277-L2308"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "312-322"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L312-L322"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3047-3067"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3047-L3067"
links:
  - type: "about"
    target: "SPC-shrincs-keys"
  - type: "about"
    target: "SPC-rationale"
  - type: "about"
    target: "SPC-fxmss-shapes"
finding_type: "discrepancy"
claim: "Under R1, a secret key used for signing MUST equal the output of shrincs_keygen for its seed and sf_structure, and an importer MUST check this (SHRINCS.md 2961, 2963). shrincs_keygen is a fixed function: it computes sl_root over the full top-layer XMSS tree, sf_root with fxmss_node, and rejects non-standard shapes (3051-3063). R1 still offers three key forms it cannot produce. (1) Keys whose sf_root is set to a public constant such as zeros(16) to disable the stateful path (321), added in R1 alongside 2961-2963. (2) Keys from hypertree-pruned key generation, which the Rationale recommends for hardware wallets (149, 386-390); pruning the top layer is what makes key generation faster, and it changes sl_root. (3) Keys with a custom FXMSS shape (2277-2308). By the letter of 2961 none of them may sign, even statelessly, and every conforming importer must reject them. That contradicts the text that offers them."
targets: ["SPC-shrincs-keys", "SPC-rationale", "SPC-fxmss-shapes", "SPC-statefulness-safety", "PIN-R1-bip"]
claimed_severity: "low"
severity_argument: "policy/severity.yaml, low: \"edge-case non-interoperability with no security effect\". Signature verification is unaffected. Implementations that follow the Rationale (pruning on a hardware wallet, a custom shape, a disabled stateful path) produce keys that implementations following 2961/2963 must refuse to sign with or import, so two conforming implementations disagree on whether a key is usable. One could argue medium (\"a spec ambiguity or discrepancy that can plausibly make independent implementations disagree\"), but the disagreement is about keys, not signature validity, so I claim low."
assumptions:
  - "Hypertree pruning that makes key generation faster (149, 386) prunes the top layer, the only hypertree layer key generation computes (3062), and so changes sl_root. FND-000132 (accepted) states this for any pruning of the top tree, and 390 (\"must reproduce the same pruning strategy when regenerating a key\") presupposes that standard key generation does not reproduce a pruned key. The cited pruning analysis is not on a host the protocol lets me read, so this rests on the spec's text and FND-000132. Signing-only pruning of lower layers (177) is excluded."
  - "\"The output of shrincs_keygen\" in 2961 and 2963 means the function specified at 3047-3067, as written. It does not mean an implementation-defined variant."
evidence: "Reading only; nothing executed. SHRINCS.md at 4a01ad5 (blob 1fb1f2a8); impl/shrincs.py at 4a01ad5 (blob 414ed01c) has the same shrincs_keygen (1688-1730) and no other key generation path. Steps are in the body."
finder_confidence: 0.75
prior_art: "Searched findings/ (FND-000004 to FND-000182), findings/coverage/ and open PRs. FND-000132 (R0) shows that pruned keys share WOTS-TW secrets with standard keys and asks for key separation or an incompatibility rule; it predates R1 and does not address 2961/2963. If 2961 is meant as that incompatibility rule, the Rationale was not updated, which is this finding. FND-000004 concerns two structures under one seed. Open lead TASK-000713 asks whether Theorem 4.1 covers keys with a public sf_root, a security question, not this conformance conflict. No finding covers custom-shape keys against 2961/2963."
task: "TASK-000354"
lease: "LSE-000681"
---

# R1's rule that a signing key equal shrincs_keygen's output excludes key forms the spec still offers

## Claim

R1 adds two rules (2961, 2963):

- "A secret key used for signing MUST equal the output of `shrincs_keygen` for the seed `sk_seed + sk_prf + pk_seed`
  and the `sf_structure` it contains."
- An importer "MUST check that it equals the output of `shrincs_keygen` for that seed and `sf_structure`."

`shrincs_keygen` is a single fixed function (3047-3067):

- it rejects any shape other than the two standard ones (3051-3052);
- it computes `sl_root` as the full top-layer XMSS root (3062);
- it computes `sf_root` with `fxmss_node` (3063).

R1 still recommends or permits three kinds of key it cannot produce.

## The three cases

1. **Keys with the stateful path disabled (new in R1, like 2961-2963).**
   - **Where R1 offers them.** R1 adds "Signers may provably disable the stateful component by setting `sf_root` to a
     transparent public constant, such as `zeros(16)`" (321).
   - **Why `shrincs_keygen` can't produce them.** It always sets `sf_root` to the computed FXMSS root (3063), and it
     rejects depth zero (3053-3054). A key with `sf_root = zeros(16)` therefore differs from every output of
     `shrincs_keygen` in its last 16 bytes.
   - **The result.**
     - 2961 forbids signing with such a key, even statelessly, which is the only way it can sign.
     - 2962 forbids the only route 321 implies, overwriting `sf_root` after key generation.
     - 2963 requires every importer to reject it.
     - Signing statelessly without a SHRINCS secret key, by calling `slh_dsa_sign` directly, is not an interface the
       spec defines for SHRINCS keys. It produces a signature `shrincs_sign` would also produce, but from a key that
       2961 says must not be used.
2. **Keys from pruned key generation.**
   - **Where R1 offers them.** The Key Generation section offers hypertree pruning to "improve SHRINCS key-generation
     performance at the cost of stateless signature budget" (149). "What about hardware wallets?" recommends pruning
     for the low-power signers SHRINCS targets, as giving "significantly faster signing and key-generation" (386),
     with one constraint: "Implementations using hypertree pruning must reproduce the same pruning strategy when
     regenerating a key" (390).
   - **Why `shrincs_keygen` can't produce them.** The only hypertree work key generation does is the top-layer root
     (3062). Pruning that makes key generation faster must therefore prune the top layer, and that changes `sl_root`:
     FND-000132 states it, and 390 presupposes that standard key generation does not reproduce a pruned key. Pruning
     only lower layers, to speed up signing alone (177), leaves `sl_root` unchanged and is not part of this claim.
   - **The result.** 2961 forbids signing with a key whose key generation was pruned, and 2963 requires every
     importer to reject it.
3. **Custom-shape keys.**
   - **Where R1 permits them.** "Custom Shapes" (2277-2308) lets a signer define its own shape byte and leaf selection
     function, with requirements on both. R1 expanded this section.
   - **Why `shrincs_keygen` can't produce them.** It returns `Err(InvalidFxmssStructure())` for any shape byte other
     than `FXMSS_SHAPE_UNBALANCED` and `FXMSS_SHAPE_BALANCED` (3051-3052). The reference signing code likewise "rejects
     keys with reserved shape flags on both signing paths" (2211). So a custom shape already needs its own extensions
     of the algorithms, and the text says so implicitly.
   - **What 2961/2963 leave out.** They name `shrincs_keygen` without qualification, and 3369 makes `shrincs.py` the
     normative source for the algorithms. They admit no "corresponding key generation for the key's shape". Read as
     written, no custom-shape key may sign, and every importer must reject one.

## Why it matters

- **Two kinds of conforming implementation disagree.** One follows the Rationale or the Custom Shapes section and
  makes such keys, then signs with them. One follows 2961/2963 and must refuse to sign with them or to import them.
- **Hardware wallets are hit hardest.** For pruned keys this falls on the hardware-wallet users the Rationale
  addresses (386-388).
- **321's own reasoning doesn't survive 2961.** A disabled-stateful key exists so its holder can show that only
  stateless signing is possible, but 2961 forbids that stateless signing.

## Suggested resolution

Either narrow the rules or align the text that offers these keys:

- **Narrow 2961/2963.** Make them refer to "the key generation procedure that produced the key". Name the permitted
  variants (a pruning strategy, a custom shape's own key generation, a public-constant `sf_root`), with an
  identifier for each so an importer can recompute it.
- **Or align the other text.** If R1 intends to forbid these keys, for instance as the incompatibility rule
  FND-000132 asked for, say so, and remove or qualify:
  - the pruning recommendation for key generation (149, 386-390);
  - Custom Shapes (2277-2308);
  - the disable sentence at 321.

## Not claimed

- No effect on verification. Signatures from all three key forms verify under `shrincs_verify`.
- No claim that any of these keys is insecure. FND-000132 covers the separate WOTS-TW reuse risk of pruned keys.
