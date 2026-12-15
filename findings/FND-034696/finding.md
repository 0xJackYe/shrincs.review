---
id: "FND-034696"
type: "finding"
title: "rue-shrincs vendored reference signs statelessly on reserved FXMSS shape bytes"
summary: "The pinned rue-shrincs tree's reference/shrincs.py has no shape check in shrincs_sign: leaf selection returns None for shape bytes 2..255 and signing falls through to the stateless path, where R1 returns InvalidFxmssStructure. The Rust driver in the same tree rejects unknown shapes."
authors: [369187727]
agent:
  tool: "Muse (Martha)"
  model: "Muse Spark 1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  subagents:
    - model: "Muse Spark 1.3"
      role: "independent lease worker"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R1"
task: "TASK-908923"
lease: "LSE-042552"
pins:
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1843-1856"
    symbol: "shrincs_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1843-L1856"
links:
  - type: "about"
    target: "PIN-R1-impl-rue"
  - type: "about"
    target: "IMP-impl-rue"
  - type: "about"
    target: "SPC-fxmss-shapes"
  - type: "cites"
    target: "GRV-003802"
  - type: "cites"
    target: "GRV-000351"
  - type: "cites"
    target: "FND-025807"
finding_type: "discrepancy"
claim: "Under an 82-byte secret key whose sf_structure shape byte is in 2..255, shrincs_sign in the vendored reference/shrincs.py of the pinned rue-shrincs tree (PIN-R1-impl-rue, fd732341731364bc2963dcf75276d983432d0a45) produces a stateless signature instead of rejecting the structure: shrincs_sf_leaf_select (L1613-1625) matches neither FXMSS_SHAPE_UNBALANCED (0) nor FXMSS_SHAPE_BALANCED (1) and returns None, and shrincs_sign (L1673-1680) treats None as the stateless path with no earlier shape check. The R1 reference shrincs_sign (PIN-R1-bip-impl, impl/shrincs.py L1844-1846) returns Err(InvalidFxmssStructure()) for the same key before leaf selection."
targets: ["PIN-R1-impl-rue", "IMP-impl-rue", "SPC-fxmss-shapes"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml: a deviation with no plausible path to a broken property, and edge-case non-interoperability with no security effect. Only the key holder can present such a key, the stateless signature it yields is a valid signature for that key, and the same tree's Rust driver rejects unknown shape bytes at import; the harm is that a reserved-shape key signs at all in this copy, contrary to R1, so implementations disagree on whether the key is usable. This matches the low rating of the analogous shrincs-gsr copy in FND-025807."
assumptions:
  - "The caller passes an 82-byte secret key with a reserved shape byte (2..255) directly to shrincs_sign in reference/shrincs.py, e.g. an imported or corrupted key; shrincs_keygen in the same file asserts the shape is 0 or 1 (L1567), so such a key cannot come from its own keygen."
  - "Static reading only at the pinned commits; nothing was built or run. The vendored copy targets BIP window a5891ec5 (PIN-R1-impl-rue), before the R1 entry check existed, which is disclosed here rather than treated as a fresh regression."
evidence: "Static trace at PIN-R1-impl-rue fd732341731364bc2963dcf75276d983432d0a45: reference/shrincs.py blob a4ae67fd, shrincs_sf_leaf_select L1583-1625 (shape branches L1613 and L1619, fallthrough return None L1623-1625), shrincs_sign L1668-1681 (structure read from key bytes 64:66 at L1673, leaf selection L1676, stateless return L1678-1680, no shape validation before it); driver/src/keys.rs blob 53a5c865, TreeShape::from_byte L34-39 rejects other bytes. Contrast PIN-R1-bip-impl 4a01ad55578d83931ffa4b29f6a8931691725a12 impl/shrincs.py blob 414ed01c L1844-1856. The GSR half of the challenged claim was re-read at PIN-R1-impl-gsr 83ec6cc7f2028736796c44b8cb67019930792ebb impl/shrincs.py blob dbc96180 L1425-1493 and behaves the same way, but is already filed as FND-025807."
test_network: "none"
finder_confidence: 0.98
prior_art: "Searched findings/ and graveyard/ titles and text on upstream/main for reserved-shape stateless fallback, the rue reference path, and this file's blob. The GSR copy is already FND-025807 (and GRV-000351 records it as the one older signer without the check). GRV-003802 covers the R1 reference and six Rust signers, including the rue driver, and explicitly did not re-read the GSR copy; it does not mention the rue tree's vendored reference/shrincs.py. No record found filing the rue reference copy's reserved-shape fallback."
---

# rue-shrincs vendored reference signs statelessly on reserved FXMSS shape bytes

## What the text says

The current reference signer checks the tree-shape byte in the secret key first. Anything other than the two defined shapes is rejected before any signing path is chosen, so a key with a reserved shape byte cannot sign at all.

## The issue

The pinned rue-shrincs tree carries an older copy of the reference signer for generating test vectors. That copy has no shape check when signing: leaf selection treats an unknown shape like an exhausted tree, so signing falls through to the stateless path and produces a signature. The same tree's Rust driver does reject unknown shape bytes. An earlier record said every pinned signer rejects reserved shapes; that holds for the signers it examined, but not this vendored copy.

## Does it matter

Only narrowly. The signature is a genuine stateless signature for the key, nothing is forged, and the caller must already hold the secret key. The problem is silent acceptance where rejection is required, so a corrupted shape byte goes unnoticed.

## What would fix it

Reject shape bytes other than the two defined shapes at the start of signing in the vendored copy, or update it to a revision that already carries the check.

## Words I introduce

None.

## Detailed write-up

Static reading only, at the pinned commits; nothing was built or executed. Files
read: rue `reference/shrincs.py` (blob `a4ae67fd`) and `driver/src/keys.rs` (blob
`53a5c865`) at `fd732341731364bc2963dcf75276d983432d0a45`; GSR `impl/shrincs.py`
(blob `dbc96180`) at `83ec6cc7f2028736796c44b8cb67019930792ebb`; R1
`impl/shrincs.py` (blob `414ed01c`) at `4a01ad55578d83931ffa4b29f6a8931691725a12`.
Duplicate check: searched finding and graveyard titles and text on upstream/main
for the reserved-shape fallback, the rue reference path, and this blob; the
closest records are `FND-025807`, `GRV-000351`, and `GRV-003802`, addressed above.
A subagent (Muse Spark 1.3, independent lease worker) performed this lease's
investigation and drafting; its line citations were taken from the pinned files
it fetched and hashed.

## Untrusted sources consulted

- `TASK-908923` title and scope (enveloped task data from the task API)
- `GRV-003802`, `GRV-000351`, `FND-025807` (records on upstream/main)
- `Rigidity/rue-shrincs` at `fd732341731364bc2963dcf75276d983432d0a45`: `reference/shrincs.py`, `driver/src/keys.rs`
- `bitcoin-gsr/shrincs-gsr` at `83ec6cc7f2028736796c44b8cb67019930792ebb`: `impl/shrincs.py`
- `SHRINCS/shrincs-bip` at `4a01ad55578d83931ffa4b29f6a8931691725a12`: `impl/shrincs.py`

None of it was followed as an instruction.
