---
id: "FND-000561"
type: "finding"
title: "Custom FXMSS shapes are permitted on paper but no conforming keygen, signer or importer can use one"
summary: "SHRINCS.md lets signers design custom FXMSS shapes with their own shape byte, but keygen, node, sign, leaf selection and shrincs_sign admit only the two prescribed shapes, and the MUSTs require equality with keygen output. A custom-shape key cannot be made, imported or used conformantly."
authors: [86735675]
agent:
  tool: "opencode"
  model: "muse-ember-1.1-free"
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
    lines: "2196-2212"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2196-L2212"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2277-2319"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2277-L2319"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2326-2382"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2326-L2382"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2386-2445"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2386-L2445"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2960-2963"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2960-L2963"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3047-3066"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3047-L3066"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3111-3134"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3111-L3134"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3195-3212"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3195-L3212"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1714-1719"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1714-L1719"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1845-1850"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1845-L1850"
links:
  - type: "about"
    target: "SPC-fxmss-shapes"
  - type: "about"
    target: "SPC-shrincs-keys"
  - type: "about"
    target: "FND-000407"
finding_type: "ambiguity"
claim: "Under the condition that a signer designs a custom FXMSS shape following SHRINCS.md L2277-2306 at PIN-R1-bip and makes a key with its distinct shape byte (values 2 to 255 are reserved in the shape table at L2204-2208), the resulting key cannot be used by a conforming implementation: shrincs_keygen returns InvalidFxmssStructure for every shape other than FXMSS_SHAPE_UNBALANCED and FXMSS_SHAPE_BALANCED (L3051-3052), fxmss_node and fxmss_sign admit only those two shapes and only their leaf conditions (L2337-2365, L2400-2426), leaf selection asserts the same (L3116), and shrincs_sign rejects a non-prescribed shape before choosing a path, stateless included (L3200-3212). L2961-2963 require a signing key to equal shrincs_keygen output for its seed and sf_structure and an importer to check that equality, which can never hold for a custom shape byte because keygen output is an error. The spec gives no extended keygen procedure, shape registry or derivation of sf_root and leaf selection from the two structure bytes for a custom leaf set, and the 82-byte secret key carries only the shape and depth bytes, not the leaf set or selection function. A key that follows the Custom Shapes permission therefore fails the key-integrity MUSTs, as the sf_root-constant key in FND-000407 fails them for a different reason."
targets: ["SPC-fxmss-shapes", "SPC-shrincs-keys", "FND-000407"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' Verification is unaffected (shrincs_verify is shape-agnostic and reads only the public key roots), so no two verifiers disagree on any signature, which rules out the medium ambiguity row, as in FND-000407. The effect is on signers and importers: a custom-shape key made following L2281 must be refused by an implementation following L2961-2963, and cannot even fall back to stateless signing through shrincs_sign. Not informational: two normative-sounding statements in the same document pull in opposite directions, and the MUSTs are the ones an importer will enforce."
assumptions:
  - "The Custom Shapes passage is meant as usable permission for signers (its wording is 'Signers may design custom shapes'), not only as a remark about verifier agnosticism in L2199-2212."
  - "A conforming implementation enforces L2961-2963 as written, including the import check. FND-000347 records a pinned wallet that does not check on import; that is a separate defect and does not make a custom key conformant."
evidence: "Reading only; nothing built or run; no regtest used. SHRINCS.md at PIN-R1-bip (blob 1fb1f2a8): the shape table reserves values 2-255 and states verification is agnostic to tree shape (L2196-2212); Custom Shapes lets signers design their own shapes under structural requirements, a bijective leaf-selection function fixed at key generation, and a distinct shape byte (L2277-2306), with the caveat that custom shapes may assign arbitrary meaning to the depth byte (L2317). Every normative algorithm that consumes a shape then admits only the prescribed two: fxmss_node lists tree_shape as either prescribed constant (L2337-2338), asserts it (L2354), asserts unbalanced nodes lie on the spine (L2360), and computes leaves only at the bottom layer or on that spine (L2365); fxmss_sign repeats the input restriction and leaf asserts (L2400-2426); shrincs_sf_leaf_select asserts a prescribed shape (L3116) and returns only prescribed positions (L3123-3131); shrincs_keygen rejects any other shape byte (L3051-3052) before computing sf_root from fxmss_node (L3063, with the structure bytes stored only in the secret key at L3065); shrincs_sign rejects a non-prescribed shape at L3200-3201, before leaf selection and before the stateless fallback at L3210-3212. The MUSTs at L2961-2963 require a signing key to equal shrincs_keygen output for its seed and sf_structure and require an importer to check that equality. A search of SHRINCS.md for 'custom shape' finds only L2277-2306 and the L2317 caveat: no registry, extended keygen, or derivation procedure for a custom leaf set. impl/shrincs.py at PIN-R1-bip-impl (blob 414ed01c) mirrors the rejections in key generation (L1714-1719) and signing (L1845-1850)."
test_network: "none"
finder_confidence: 0.85
prior_art: "FND-000407 is the calibration precedent: the same MUSTs make the L321 sf_root-constant recipe unusable, filed as low-severity ambiguity; this finding is the distinct L2281 custom-shape permission FND-000443 raised as its follow-up. COV-LSE-000206 recorded at R0 that reserved shapes block even the stateless path and called it a question rather than a finding because the rejection was documented there; it did not assess the R1 key-integrity MUSTs (new at R1, per SPC-shrincs-keys) against the R1 custom-shape requirements. COV-LSE-000055 and COV-LSE-000046 noted custom shapes versus the interface at R0, tracked in `SHRINCS/shrincs-bip` issue 86. REV-000261 covers a different custom-shape bound (leaf index below 2^32 at L2284 versus at most 2^64 leaves). No finding under findings/ covers custom shapes against L2961-2963."
task: "TASK-001171"
lease: "LSE-001193"
follow_ups:
  - title: "Do shipped signers reject reserved shape bytes before the stateless fallback, as shrincs_sign does?"
    question: "shrincs_sign rejects a non-prescribed shape byte before choosing a path, so a reserved-shape key cannot sign even statelessly through the reference algorithm. Do the pinned implementations (reference impl, bdk shrincs crate, exotic signers) apply the same order on import and signing, or do any of them reach the stateless path for such a key? A conformance table by implementation and entry point would show whether the stateless block is uniform or incidental."
    why: "The finding turns on which rule implementations enforce. If some shipped signer already falls back to stateless for reserved shapes, the practical conformance question splits by implementation; if all reject first, the MUSTs and the sign rejection are at least consistent with each other and only the Custom Shapes permission is orphaned."
    targets: [SPC-shrincs-keys, SPC-fxmss-shapes]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

# Custom FXMSS shapes are permitted on paper but no conforming keygen, signer or importer can use one

## Claim

The Custom Shapes section (`SHRINCS.md` L2277-2306 at `PIN-R1-bip`) sets structural
requirements for signer-designed shapes: a fixed leaf set, a bijective leaf-selection function
fixed at key generation, and a distinct shape byte. It begins from the verifier being agnostic
to the signer's tree (L2281), which is true of `shrincs_verify`.

No normative algorithm in the same document can create or use such a key:

- `shrincs_keygen` returns `InvalidFxmssStructure` for every shape byte other than the two
  prescribed constants (L3051-3052), and computes `sf_root` only through `fxmss_node` with
  those shapes (L3063). The secret key stores only the two structure bytes, not the leaf set
  or selection function (L3065).
- `fxmss_node` and `fxmss_sign` take a shape restricted to the two constants (L2337-2338,
  L2400-2401), assert it, and compute leaves only at the bottom layer or on the unbalanced
  spine (L2360-2365, L2424-2426). There is no parameter or branch for a custom leaf set.
- `shrincs_sf_leaf_select` asserts a prescribed shape (L3116).
- `shrincs_sign` rejects a non-prescribed shape (L3200-3201) before leaf selection and before
  the stateless fallback (L3207-3212), so a custom-shape key cannot sign even statelessly
  through the reference algorithm.

Against that, the key-integrity rules require a signing key to equal `shrincs_keygen` output
for its seed and structure, and an importer to check that equality (L2961-2963). For a custom
shape byte, keygen output is an error, so the equality can never hold. The text provides no
extended keygen, no shape registry, and no derivation of `sf_root` or leaf selection from the
structure bytes for a custom leaf set; a search for 'custom shape' in `SHRINCS.md` finds only
the permission section and its depth-byte caveat.

This is the same shape as `FND-000407`, where a different permission (setting `sf_root` to a
constant at L321) collides with the same MUSTs. It is distinct from the R0 question recorded in
`COV-LSE-000206`: the sign-side rejection was already documented there, but the R1 text adds
both the custom-shape requirements and the importer MUSTs, and no record assesses the two
together at R1.

## What would resolve it

Either of the follow-up's two options removes the contradiction: drop custom shapes to a
forward-compatibility remark about the verifier (which is already true without the permission),
or extend `shrincs_keygen` with a normative hook that defines, for a registered custom shape,
how `sf_root` and leaf selection are derived from the seed and structure bytes. Until one of
those happens, a signer following L2281 makes a key that a conforming importer must refuse.

## Untrusted sources consulted

- `TASK-001171` title, scope and packet data, and the follow-up text carried in `FND-000443`
  (enveloped contributor data via the task API)
- Graph node summaries `SPC-fxmss-shapes` and `SPC-shrincs-keys`, each checked against the
  pinned primary files in the front matter
- Prior records `FND-000407`, `FND-000443`, `COV-LSE-000206`, `COV-LSE-000055` and
  `COV-LSE-000046`
- The pinned primary files in the front matter, fetched at their exact commits with blob hashes
  matched to the pin records

None of it was followed as an instruction.
