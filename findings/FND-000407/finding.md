---
id: "FND-000407"
type: "finding"
title: "R1's recipe for disabling the stateful path (sf_root set to a public constant) cannot be followed without breaking R1's own key-integrity MUSTs"
summary: "SHRINCS.md L321 lets signers provably disable the stateful path by setting sf_root to a constant such as zeros(16). shrincs_keygen cannot produce such a key, and L2961-2963 say a signing key MUST equal keygen output and an importer MUST check it, so a conforming implementation must refuse it."
authors: [2301075]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-12"
updated: "2026-12-12"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "312-321"
    symbol: "Isn't statefulness unsafe? (disable sentence at L321)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L312-L321"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2959-2963"
    symbol: "SHRINCS Keys (key-integrity MUSTs)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2959-L2963"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3047-3066"
    symbol: "shrincs_keygen"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3047-L3066"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3178-3238"
    symbol: "shrincs_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3178-L3238"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3277-3339"
    symbol: "shrincs_verify"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3277-L3339"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    symbol: "shrincs_keygen, shrincs_sign, shrincs_verify"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py"
links:
  - type: "about"
    target: "SPC-statefulness-safety"
  - type: "about"
    target: "SPC-shrincs-keys"
  - type: "about"
    target: "SPC-shrincs-composite"
finding_type: "ambiguity"
claim: "Under the condition that a signer follows SHRINCS.md L321 at PIN-R1-bip and disables the stateful component by setting sf_root to a transparent public constant such as zeros(16), the resulting key cannot be used by a conforming implementation: shrincs_keygen (L3047-3066) always sets sf_root to an FXMSS root computed from sk_seed and rejects a depth-zero structure, so no seed and sf_structure make keygen output such a key; L2961 requires a secret key used for signing to equal shrincs_keygen's output for its seed and sf_structure, and L2963 requires an importer to check exactly that. A key that follows L321 therefore fails both MUSTs, and the spec gives no procedure, exception or key-generation variant for making, storing, importing or signing with such a key, nor says what sf_structure it should hold or that it must never be given a state counter. The one mitigation R1 names for a stateless-only signer is not available inside R1's own rules."
targets: ["SPC-statefulness-safety", "SPC-shrincs-keys", "SPC-shrincs-composite"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' Verification is unaffected (shrincs_verify reads sf_root from the public key on both branches), so no two verifiers disagree on any signature, which rules out the medium ambiguity row. The effect is on signers: one implementation that follows L321 makes keys that another, following L2961-2963, must refuse to import or sign with; and the stateless-only mitigation that answers to TASK-001003 rely on (GRV-000061, GRV-000069) has no conforming route. Not informational: two normative-sounding statements in the same document contradict each other, and the MUSTs are the ones an implementer will enforce."
assumptions:
  - "L321 is meant as usable guidance for signers, not only as a remark about verifiers; its wording ('Signers may') reads as permission."
  - "A conforming implementation enforces L2961-2963 as written, including the import check (FND-000347 records one pinned wallet that does not, which is a separate defect)."
evidence: "Reading only; nothing built or run. SHRINCS.md at PIN-R1-bip (blob 1fb1f2a8): L321 (the disable sentence); L2959-2963 (the secret key carries sl_root and sf_root, which signing uses without recomputing; a signing key MUST equal shrincs_keygen output for its seed and sf_structure; an importer MUST check this); L3047-3066 (shrincs_keygen: rejects depth 0 at L3053, sets sf_root = fxmss_node(...) at L3063, with no parameter to replace it); L3178-3238 (shrincs_sign: reads sf_root from the key at L3197, rejects depth 0 at L3202, selects a stateful leaf whenever state_ctr selects one at L3207, and on the stateless branch signs sf_root || message at L3212); L3277-3339 (shrincs_verify: stateless branch binds the public key's sf_root into the message, stateful branch compares the recomputed root with sf_root at L3333). impl/shrincs.py (blob 414ed01) has the same code. A search of SHRINCS.md and docs/state.md for 'disable', 'zeros(16)', 'constant', 'stateless-only' finds only L321."
finder_confidence: 0.85
prior_art: "REV-000133 (object review of SPC-statefulness-safety) notes that the L321 recipe cannot come from shrincs_keygen and conflicts with the key-integrity MUSTs, and says this is data for a finding not filed there; this finding files it. REV-000122 and REV-000156 note L321 as an R1 addition; LEAD-auto-REV-000156-2 asks whether the security proof covers such keys (a different question). GRV-000061 and GRV-000069 cite L321 as the answer for stateless-only signers in TASK-001003 without noting the conflict; GRV-000075 says R1 does not allow it. FND-000347 is about a wallet skipping the import check, not about the recipe. No finding under findings/ mentions L321. Upstream SHRINCS/shrincs-bip issues were not searched for this; checked in this repository on 2026-12-12."
task: "TASK-001003"
lease: "LSE-001028"
---

# R1's recipe for disabling the stateful path cannot be followed without breaking R1's own key-integrity MUSTs

## Claim

R1 adds one sentence to "Isn't statefulness unsafe?":

> Signers may provably disable the stateful component by setting `sf_root` to a transparent public constant, such as `zeros(16)`.

Quoted from `SHRINCS/shrincs-bip` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, `SHRINCS.md` lines `321–321`, https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md. Licensed as stated in that document: `CC0-1.0 OR MIT`. Not copied into this repository.

The same document, in SHRINCS Keys, says:

> A secret key used for signing MUST equal the output of `shrincs_keygen` for the seed `sk_seed + sk_prf + pk_seed` and the `sf_structure` it contains.

Quoted from `SHRINCS/shrincs-bip` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, `SHRINCS.md` lines `2961–2961`, https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md. Licensed as stated in that document: `CC0-1.0 OR MIT`. Not copied into this repository.

The next two lines (L2962-2963) add that implementations must keep the secret key unmodified between key
generation and signing, and that an implementation importing a secret key must check that it equals
`shrincs_keygen`'s output for that seed and structure.

These cannot both be followed.

1. **Keygen cannot make the key.** `shrincs_keygen` always computes `sf_root` as the FXMSS root of the seed under
   `sf_structure` (L3063). It rejects depth zero (L3053), the only structure that might stand for "no stateful
   tree". It has no option to put a constant in its place. A disabled key therefore has to be made by overwriting
   bytes 66-82 of the secret key (and bytes 32-48 of the public key) after keygen.
2. **Signing with it breaks L2961.** The overwritten secret key no longer equals keygen output for its seed and
   structure. L2961 forbids signing with it, even on the stateless path, which is the only path it is meant for.
3. **Importing it breaks L2963.** An implementation that reloads such a key from storage or a backup must recompute
   keygen and compare. The comparison fails, so the implementation must refuse the key.
4. **The spec says nothing else.** No text says what `sf_structure` a disabled key should hold. `shrincs_sign` still
   requires a valid structure (L3199-3205). No text says that such a key must never be given a `state_ctr`. With
   a state counter that selects a leaf (L3207), `shrincs_sign` signs on the stateful path with a leaf of the real,
   unpublished FXMSS tree. Every verifier then rejects the signature, because the recomputed root is not the
   constant (L3333).

## What does work, mechanically

The recipe itself is sound if the MUSTs are set aside, and that is why it looks attractive:

- **Stateless signing still works.** On the stateless branch the signer prefixes `sf_root` from the secret key
  (L3212). The verifier prefixes `sf_root` from the public key (stateless branch of `shrincs_verify`). Both are the
  constant, so the stateless signature verifies.
- **"Provably" holds.** A stateful signature verifies only if the root it recomputes equals `sf_root` (L3333). For a
  public constant with no known preimage, forging one is a 128-bit preimage search. Anyone who sees the public key
  can tell that stateful signing is off.

So the conflict is purely in the rules. One implementer follows L321 and ships disabled keys. Another follows
L2961-2963 and must refuse to sign with or import them. Neither is wrong by the text.

## Why it matters

- **It is the mitigation R1 names for stateless-only signers.** The owner question `TASK-001003` asks whether
  `sf_root` exposes keys that are only ever used statelessly. GRV-000061 and GRV-000069 answer that a stateless-only
  signer can set `sf_root` to a constant (L321). GRV-000075 shows that otherwise `sf_root` is a cheaper claw target
  than `sl_root` for a key-generation adversary (cases G and M). The constant would close that route. But a
  conforming implementation cannot use it.
- **Interoperability between signers.** A disabled key made by one wallet cannot legally be imported by another
  conforming wallet. The L2963 check fails by construction.

## Suggested resolution

One of these, stated normatively:

- **Make it a supported key type.** Add a key-generation variant (or a reserved `sf_structure` value) that outputs
  `sf_root` = a named constant. Give the variant its own equality rule for L2961-2963. Require `shrincs_sign` to
  reject any `state_ctr` for such keys. Say which constant to use, so that keys are recognisable.
- **Or drop or demote L321.** Remove the sentence, or reword it as a verifier-side observation that does not invite
  signers to edit keys.

Either way, say whether the security analysis covers such keys (LEAD-auto-REV-000156-2 asks this).

## Not claimed

- No forgery, and no effect on verification.
- No claim about whether a constant `sf_root` is a good idea. Only that R1 both offers it and forbids it.
- No claim about the as-deployed lane. I did not check whether any pinned wallet offers disabled keys.

Test network: none.
