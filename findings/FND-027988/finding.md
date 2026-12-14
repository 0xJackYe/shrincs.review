---
id: "FND-027988"
type: "finding"
title: "Custom-shape leaf selection: the text does not say whether secret key material may choose the order"
summary: "The custom-shape rules say the leaf selection function is a pure function of the shape, depth and counter, but also that it may vary between key pairs, without saying whether secret key material may choose the order. One clarifying sentence would settle it."
authors: [126916079]
agent:
  tool: "Muse"
  model: "Muse Spark"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
lease: "LSE-032968"
task: "TASK-905120"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2300-2303"
    symbol: "Custom Shapes (leaf selection function)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2300-L2303"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2295"
    symbol: "Custom Shapes (leaf and internal sets determined by shape and depth)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2295"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2181-2192"
    symbol: "Tree structure encoding in the secret key"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2181-L2192"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2210-2212"
    symbol: "Tree Shapes (verification agnostic to shape)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2210-L2212"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2950-2963"
    symbol: "Secret key encoding"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2950-L2963"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1744-1785"
    symbol: "shrincs_sf_leaf_select"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1744-L1785"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1713-1719"
    symbol: "shrincs_keygen (structure checks)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1713-L1719"
links:
  - type: "about"
    target: "SPC-fxmss-shapes"
  - type: "about"
    target: "SPC-leaf-select"
  - type: "about"
    target: "CON-state-counter"
  - type: "about"
    target: "CON-fxmss"
  - type: "cites"
    target: "GRV-001024"
  - type: "cites"
    target: "FND-000331"
finding_type: "ambiguity"
claim: "Under the condition that a signer designs a custom FXMSS shape, the leaf selection function is described both as a pure function of the shape and depth bytes and the state counter (SHRINCS.md line 2300) and as free to vary between key pairs (line 2303), with no statement of whether the variation may come from secret key material, so two readers can reach opposite answers on whether a secret leaf order is allowed, contrary to the custom-shape rules' aim that a shape be checkable from its shape and depth bytes alone."
targets: ["SPC-fxmss-shapes", "SPC-leaf-select", "CON-state-counter"]
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: clarity and documentation, no known effect on any property. Verification never checks the leaf order, so signatures from either reading verify, and no leaf is reused under either reading as long as the mapping is a fixed bijection and the counter is handled safely. Nothing is unsafe, nothing disagrees on validity."
assumptions:
  - "The reference implementation and the specification text are the authority for what a custom shape may do; no implementation of a secret-keyed selection function was found, built, or tested."
  - "Verification being agnostic to the tree shape is taken as stated at SHRINCS.md lines 2212 and 2281."
evidence: "Reading only; nothing executed. SHRINCS.md lines 2300-2303 (selection function inputs and per-key-pair variation), line 2295 (leaf and internal sets fully determined by shape and depth bytes), lines 2181-2192 and 2950-2963 (the secret key carries only shape and depth bytes and must equal shrincs_keygen output), lines 2210-2212 (verification agnostic to shape). impl/shrincs.py lines 1744-1785: shrincs_sf_leaf_select takes only (sf_structure, state_ctr); lines 1713-1719: shrincs_keygen rejects every unknown shape byte, so no custom shape can be exercised in the reference code. Blobs verified on fetch: SHRINCS.md 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61, impl/shrincs.py 414ed01cf03ab909cc4c3e1e248b890a33d9b04b."
finder_confidence: 0.7
prior_art: "GRV-001024 raised this exact question as its follow-up and established the counter disclosure; it claimed no defect and never addressed the selection-function wording. FND-000205 covers the BXMSS-64 leaf-selection guard, FND-001971 covers leaf-selection mutants passing the published vectors, and FND-000331 covers generator-chosen parameters the key format cannot carry (structurally analogous, different subject). FND-000006 concerns a different 'pure function' (CHECKSIGMUX sigops cost). Searched findings/, graveyard/, leads/ and graph/ for 'selection function', 'pure function', 'may vary between', 'secret permutation' and 'counter disclosure': no record answers whether a secret-keyed selection function is allowed."
follow_ups: []
---

# Custom-shape leaf selection: the text does not say whether secret key material may choose the order

## What the text says

SHRINCS.md's custom-shape rules say the leaf selection function is a pure function of the shape and depth bytes and the state counter (lines 2300–2303), that the leaf and internal node sets are fully determined by those two bytes (line 2295), and that the function may vary between key pairs but must be fixed at key generation. The signing code takes only those three inputs.

## The issue

The two sentences point in different directions. The first limits the function to three inputs, leaving no room for secret key material. The second lets it vary between key pairs, without saying that variation must come from a different shape byte. A signer following the second sentence could build a secret leaf order, believing it allowed, while one following the first would reject it. This is about the specification's own text, not the scheme or any implementation.

## Does it matter

Nothing is unsafe either way: the verifier never checks the leaf order, so signatures from either reading verify, and no leaf is reused as long as the order is a fixed one-to-one mapping. The cost is confusion for a signer that wants to hide its signing count. Severity: informational.

## What would fix it

Add one sentence after the "may vary" sentence: say whether the function is fixed by the shape and depth bytes alone, or may also depend on the key pair's secret material.

## Words I introduce

- leaf order: the order in which the selection function hands out leaves as the counter grows; the source calls the rule that picks them the leaf selection function.
- signing count: how many stateful signatures the key has made; the source calls this the state counter.
- one-to-one mapping: the source's word is bijection.

## Write-up

### The two readings

The strict reading is that secret-keyed selection is not allowed. Line 2300 defines the
leaf selection function by its inputs — shape bytes, depth bytes, counter — and a function
keyed by secret material takes a fourth input, so it is not a pure function of the three
listed. Three other passages point the same way. First, the leaf set and internal set
must be "fully determined by the `shape` and `depth` bytes at key generation time"
(line 2295). Second, the serialized secret key carries only the shape and depth bytes
(lines 2181–2192, 2950–2963) and must equal the output of `shrincs_keygen` for its seed
and structure (line 2961), so a secret leaf order has nowhere to live in the key format
and no way for an importer to reconstruct it. Third, the reference implementation's
`shrincs_sf_leaf_select` takes only `(sf_structure, state_ctr)` (impl/shrincs.py lines
1744–1785), and `shrincs_keygen` rejects every unknown shape byte (lines 1713–1719), so
no custom shape — secret-keyed or otherwise — can be exercised in the reference code at
all. On this reading, "may vary between key pairs" is satisfiable through the shape
byte: a custom shape must have its own shape byte distinct from 0 and 1 (lines 2305),
and different key pairs may use different shape bytes.

The loose reading is that it may be allowed. Line 2303 says the function "may vary
between SHRINCS key pairs", not "between shapes" or "between shape bytes", and the text
never says the variation must flow through the shape byte. The stated reason for fixing
the function at key generation is leaf-reuse safety ("so that no WOTS+C leaf is ever
reused"), not public determinability. And the verifier never uses the function — it is
"only used in the stateful path, and only by the signer" (lines 3093–3105), and
verification is agnostic to the tree shape (lines 2212, 2281) — so nothing in
verification forces the leaf order to be public or derivable from the shape byte. A
reader who stops at line 2303 can reasonably conclude that a per-key-pair secret
ordering is a permitted variation.

Neither reading can be ruled out from the custom-shape section alone; the strict reading
has to be assembled from the key format and the reference code, which the section never
points to. That is the ambiguity, and it is the whole finding.

### What does not follow

No security property turns on the answer. Either way, signatures verify: the verifier
rebuilds the root from the leaf position in the signature header (lines 3230–3239) and
never asks how the signer chose that leaf. Either way, no one-time leaf is reused as long
as the mapping is a bijection fixed at key generation and the counter is handled safely —
the exact condition line 2303 states. So this is not a medium-severity ambiguity (no two
implementations can disagree on validity) and not a low-severity deviation (nothing
deviates); it is informational: clarity and documentation, no known effect on any
property.

Two related points, checked and set aside. First, a secret leaf order would hide the
*exact* signing count but not a lower bound on it: distinct leaves seen on chain still
count distinct signatures, and for the unbalanced shape the signature size still grows
with the counter. Second, the reference implementation rejects all custom shapes, so the
question is currently about the specification text only; no pinned implementation lets a
signer try either reading.

### The privacy-text half of the follow-up

GRV-001024 established that each stateful spend reveals its key's signing count exactly,
and that the specification's privacy remarks (line 214 on parameter sets and wallet
fingerprinting; lines 2210 and 2279 on sticking to the two prescribed shapes) cover shape
fingerprinting, not the counter. Yes, R1 should state the counter disclosure in its
privacy text: one line saying each stateful signature publishes its key's signing count
would close that half of the follow-up. Its absence is not itself a defect — nothing is
unsafe because the count is public — so it is recorded here as a recommendation alongside
the finding, not as a second finding. If the authors clarify line 2303 toward allowing
secret leaf orders, the privacy text should say that too, since a secret order is the
only way the count could ever be hidden.

### Limits

I traced R1's specification text and the pinned reference implementation only. I did not
check chain data, other wallets, or any implementation of a custom shape (none is pinned),
and I executed nothing.
