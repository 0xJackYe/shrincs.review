---
id: "FND-002517"
type: "finding"
title: "The depth-6 signature rows use a keypair that no keygen row produces, and its seed lineage names no documented structure"
summary: "Rows 3, 5 and 6 of the R1 signature vectors carry a seckey byte-identical to a keygen row; rows 1, 2 and 4, including the only stateless row, sign under a keypair no keygen row makes, and its label `uxmss2` names no structure. The depth-6 keygen row is orphaned and its pubkey contradicts theirs."
authors: [3180203]
agent:
  tool: "maple"
  model: "deepseek-v4-1-flash-1017-uncensored"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip-vectors"
    path: "tools/gen_test_vectors.py"
    blob: "2dfbbec79496aa958a73889410961f10d1c263a5"
    lines: "26-51"
    symbol: "KEYGEN_TEST_VEC_INPUTS, generate_keygen_vectors"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/tools/gen_test_vectors.py#L26-L51"
  - pin: "PIN-R1-bip-vectors"
    path: "tools/gen_test_vectors.py"
    blob: "2dfbbec79496aa958a73889410961f10d1c263a5"
    lines: "71-192"
    symbol: "SIGNATURES_VALID_TEST_VEC_INPUTS"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/tools/gen_test_vectors.py#L71-L192"
  - pin: "PIN-R1-bip-vectors"
    path: "vectors/signatures_valid.csv.fp"
    blob: "c1401ce51e4cd6f9beed1f08954dfecf9602a181"
    lines: "1"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/vectors/signatures_valid.csv.fp#L1"
  - pin: "PIN-R1-bip-vectors"
    path: "vectors/keygen.csv.fp"
    blob: "b60cb27aa990692acf250ded00cc9eac8ac2995c"
    lines: "1"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/vectors/keygen.csv.fp#L1"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2961-2963"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2961-L2963"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3301-3352"
    symbol: "shrincs_verify (stateful path and length checks)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3301-L3352"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3371"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3371"
links:
  - type: "about"
    target: "COD-bip-vectors-signatures"
  - type: "about"
    target: "COD-bip-vectors-keygen"
  - type: "about"
    target: "SPC-shrincs-algorithms"
  - type: "cites"
    target: "CON-prior-art-test-vectors-todo"
  - type: "cites"
    target: "FND-000154"
  - type: "cites"
    target: "FND-001349"
finding_type: "vector-gap"
claim: "At PIN-R1-bip-vectors the two CSVs are meant to share keypairs: rows 3, 5 and 6 of vectors/signatures_valid.csv carry a secret key byte-identical to a vectors/keygen.csv row, and the keygen seed column is the very derivation of the label naming that row's structure (`bxmss-5`, `uxmss-255`). Rows 1 and 2 (the two UXMSS depth-6 stateful rows) and row 4 (the only stateless row) do not: all three sign under one keypair that no keygen row produces, whose seed is the same derivation applied to the label `uxmss2`, which names no shape and no depth. The keygen row published for depth 6 (label `uxmss-6`, structure `0006`) is therefore orphaned, and its public key differs from the public key those three rows carry, so the two CSVs state two different keypairs for the same structure. 3 of 6 signature rows, including the only stateless one, consequently have no keygen vector, contrary to SHRINCS.md L2961-2963, which makes 'seckey equals shrincs_keygen output for that seed and sf_structure' a MUST for importers."
targets: ["COD-bip-vectors-signatures", "COD-bip-vectors-keygen", "SPC-shrincs-algorithms"]
claimed_severity: "informational"
severity_argument: "The informational row of policy/severity.yaml ('Clarity, documentation, test coverage or style. No known effect on any property.') applies. Every row stays self-contained and still verifies; nothing about signature validity changes. What is lost is the published set's ability to check the key-integrity MUST against its own keygen data for the depth-6 and stateless keypair, and the depth-6 keygen row's ability to be checked by a signature at all."
assumptions:
  - "A signature row is meant to be checkable against a keygen row for its keypair. The generator derives keygen seeds from structure-naming labels and rows 3, 5 and 6 carry a byte-identical secret key to their keygen row, which is what a deliberate linkage looks like."
  - "The label `uxmss2` is a leftover from an earlier generation of the input list rather than a deliberately separate keypair. Line 40's own derivation under that label reproduces the seed exactly, and nothing names it."
  - "Not checked: which of the two depth-6 keypairs was intended. Either the three rows should move to seed `62549f08`…, or the keygen row should move to `9808b8a2`…; the CSVs are self-contained, so both are internally consistent today."
evidence: "Executed locally, test network none. Two steps. (1) evidence/keypair_linkage.py re-implements the seed derivation of the generator's line 40 with hashlib only and compares all six keygen labels against the 48-byte seed prefix of all six signature rows: rows 3, 5 and 6 match `bxmss-5` and `uxmss-255`, rows 1, 2 and 4 match nothing, and their prefix is exactly the derivation of `uxmss2`; keygen rows `bxmss-8`, `uxmss-5`, `uxmss-6`, `uxmss-8` are orphaned (evidence/keypair_linkage.txt). (2) evidence/keypair_linkage_executed.py copies the pinned generator and reference into a scratch tree, regenerates both CSVs, checks the SHA-256 of each against the committed `.fp` (both match: `bb95274a`…, `d63891b6`…), then compares seckeys field by field. Rows 3, 5 and 6 hold a seckey byte-identical to their keygen row; rows 1, 2 and 4 hold none. The keygen `0006` pubkey is `975d313c`… and the pubkey rows 1, 2 and 4 carry is `759a6b5e`…, so the two files disagree about the depth-6 keypair (evidence/keypair_linkage_executed.txt). Python 3.9.6, 15.0 s."
finder_confidence: 0.85
prior_art: "Searched findings, graveyard, coverage notes, follow-ups and tasks for the generator, the two CSV names, `uxmss-6`, the seed prefix `9808b8a2` and keypair linkage; nothing in the tree mentions `uxmss-6` or `9808b8a2`. CON-prior-art-test-vectors-todo and SHRINCS.md L3371 record that comprehensive vectors and negative vectors are still TODO. FND-000154 names the single stateless row and the empty contexts but not the keypair. FND-001349 names index widths. `SHRINCS/shrincs-bip` issue 135 covers counter sum, ctx and last-UXMSS-leaf negatives, not keypair provenance. The two open submissions on this task (PRs 2660 and 2856) catalog the reject guards and their test-mutability; neither looks at the keygen-to-signature linkage, and the guard analysis below was done independently of them."
task: "TASK-003096"
lease: "LSE-003368"
follow_ups:
  - title: "Do any pinned importers enforce L2961-2963, and what do they do with the three rows that have no keygen vector?"
    question: "SHRINCS.md L2961-2963 makes 'a secret key MUST equal shrincs_keygen output' a MUST for any implementation that imports a key. Rows 1, 2 and 4 of the published signature vectors carry a keypair that no published keygen row produces, so the rule can be checked from the published data on only 3 of 6 rows. Do the pinned importers re-derive and compare, and if they do, do they pass the depth-6 rows and fail a keypair rebuilt from the `uxmss-6` keygen row?"
    why: "If an importer enforces the MUST and a vector consumer pairs the published keygen rows with the published signature rows by label, the depth-6 pair silently disagrees and a conformant implementation looks broken on the only stateless row. If no importer enforces it at all, the MUST is unexercised by the whole published set, which is a stronger statement than this finding makes."
    targets: ["COD-bip-vectors-keygen", "COD-bip-vectors-signatures", "SPC-shrincs-algorithms"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Should the vector CSVs carry a keypair identifier column so cross-file linkage is checkable at all?"
    question: "The two CSVs are the only link between keygen and signing, and the link is a seed string that is derived from a label living in a third place. A `keypair` column (or a label column) written by both generators would make 'this signature row belongs to that keygen row' checkable instead of inferable, and would have made this finding a CI failure rather than a review note. Is a shared identifier enough, or does the set need the derivation rule stated as part of the vector format?"
    why: "The label-to-seed derivation exists only inside the generator, so any consumer that wants to pair rows by structure has to reimplement the generator. An identifier also lets a later re-pin tell 'the label moved' apart from 'the key changed', which nothing can do today."
    targets: ["COD-bip-vectors-keygen", "COD-bip-vectors-signatures"]
    severity_guess: "informational"
---

# The depth-6 signature rows sign under a keypair no keygen vector produces

## Answer to the task question

**Every verifier reject branch is unreachable from the published CSVs, and no negative vector built by mutating
them can prove which branch rejected.** Both CSVs hold accepted rows only: `generate_keygen_vectors` raises if
`shrincs_keygen` returns `Err` (42-43 tools/gen_test_vectors.py), and `generate_signatures_valid_test_vectors`
raises if `shrincs_verify` returns false (184). So the twelve rows enter no reject branch, and the test gap the
question asks about is total, not partial.

That much is a restatement. The two things worth pinning down are which branches a negative CSV *could* attribute
and which it could not, and one concrete defect the audit turned up in the way the two CSVs relate — the keypair
linkage, below.

## Why a mutation-built negative CSV attributes nothing

The verifier compares a recomputed root against the key (`root == sf_root`, SHRINCS.md 3333; `hypertree_verify`
on the stateless path). Any single-field mutation of a valid row changes the digest or the key material, so the
root diverges and the final comparison returns false. The final comparison is the last step and its answer is
`false` either way.

A row therefore only *attributes* a rejection to a guard if the same input with that guard removed **verifies**.
That is a near-miss, not a mutation: the input has to be internally consistent up to the guard under test.
Six branches (V1, V2, V4, V6, V7, V8) can be given near-misses. V5, V10 and K3 cannot be attributed at all, and V1 and K1 only against a port that drops the reference's entry assertions.

| # | Guard | How a row can reach it | Attributable? |
|:--|:--|:--|:--|
| V1 | `len(ctx) > 255` (3280-3281) | 256-byte ctx on a valid row | only if nothing truncates the length byte: with the guard gone the one-byte length wraps to 0, so the row verifies only against the empty-context digest of `ctx ‖ sl_root ‖ M` (3324), i.e. the row must be *built*, not mutated |
| V2 | `len(shrincs_pubkey) != 48` (3283-3284) | key cut to 32 + k bytes, 0 ≤ k < 16, message prefixed with `sf_root[k:]` (3298) | yes, built |
| V3 | `len(signature) == 0` (3290-3291) | empty signature | reachable, not attributable: 0 is outside the length band, so V5 answers identically |
| V4 | stateless body `!= SPHX_SIGNATURE_SIZE` (2910) | appended byte on the stateless row | yes, built |
| V5 | stateful length outside 548..4,619 (3303-3304) | any length outside the band | no, see below |
| V6 | index ≥ 2^depth, depth < 64 (3313-3314) | index byte above 2^depth − 1 | yes, but needs a key built for the out-of-range position, otherwise the root comparison absorbs it |
| V7 | FXMSS part `!= 2 + 512 + 16·depth` (3319-3320) | any length inside the band but not the exact one | yes, built |
| V8 | WOTS+C counter not at the constant sum (1831-1832) | signature whose counter digits do not sum to 240 | yes, needs a signer that skips the grind |
| V9 | recovered root `!= sf_root` (3333) | one flipped byte | degenerate: V9 *is* the absorber |
| V10 | indicator above `FXMSS_HEIGHT` (3335-3338) | — | never |
| K1 | shape byte not 0 or 1 (3051) | structure `02 41`: unmatched shape, but a depth that is legal for an unbalanced tree, so only K1 answers | built; attribution needs a port without the `fxmss_node` entry assertion (2354), which otherwise raises instead of returning |
| K2 | depth byte 0 (3053) | structure `00 00` | yes, and no assertion stands behind it: shape `00` is valid, so K1 passes and K2 alone answers |
| K3 | balanced depth above `BXMSS_MAX_DEPTH` (3055) | structure `01 41` | no: a depth-65 row can show the refusal, but nothing can show the accept side, because generating a depth-65 root is 2^65 leaf keys |

V1 and K3 are the cases where the *accept* side is the problem: a 256-byte context is a valid context for a
consumer that only length-checks, and depth 64 is the largest balanced depth that can be generated at all, so
nothing can show that 64 is allowed and 65 is not.

## V5 and V10 cannot be attributed by any input

**V5 (3303-3304) is implied by V7 (3319-3320).** For indicator `b`, let `d = 255 − b` and `w = ceil(min(d, 64)/8)`. V7 demands
`len(fxmss part) == 2 + 512 + 16d`, so it demands a total length of

    L(b) = 1 + 16 + w + 2 + 512 + 16d

`L` is strictly decreasing over `b ∈ [0, 254]`, its image is exactly the 255 distinct integers 548..4,619, and those
are exactly `SHRINCS_SF_SIGNATURE_SIZE_MIN` and `_MAX` (436-437). So for every indicator and every length, V5 rejects
iff V7 rejects: no input can separate them, and a row can only be labelled "V5" by convention. V3 is the same
argument for length 0. (V5 still earns its place: it rejects before any slice, so a fixed-offset reader stays in
bounds even when V7, V3 and the length band are reordered. It is only un-attributable, not useless.)

**V10 (3335-3338) is dead at this parameter set.** `indicator` is one byte, so `0 ≤ indicator ≤ 255`, and `FXMSS_HEIGHT`
is 255: `indicator == 255` takes the stateless branch (3296) and `0 ≤ indicator < 255` takes the stateful one, which
leaves nothing for the `else`. The comment at 3335 says so; no vector can reach it while `FXMSS_HEIGHT` is 255, and
if it were ever lowered the branch would become live without any vector changing.

## The linkage defect

Keygen rows are derived from a label, not chosen: line 40 builds the seed as
`sha256(seed + b"1") + sha256(seed + b"2")` and slices 48 bytes. The labels (`bxmss-5`, `bxmss-8`, `uxmss-5`,
`uxmss-6`, `uxmss-8`, `uxmss-255`, lines 26-33) name a shape and a depth, and where a signature row uses the same
keypair, the seed is exactly that derivation:

| Signature row | Comment | Seed prefix | Keygen label |
|:-:|:--|:--|:--|
| 1 | UXMSS depth 6, first leaf | `9808b8a2…` | **none** |
| 2 | UXMSS depth 6, third leaf | `9808b8a2…` | **none** |
| 3 | BXMSS depth 5, 23rd leaf | `659f1db5…` | `bxmss-5` |
| 4 | stateless | `9808b8a2…` | **none** |
| 5 | UXMSS depth 255, 65th leaf | `da5224d2…` | `uxmss-255` |
| 6 | UXMSS depth 255, 255th leaf | `da5224d2…` | `uxmss-255` |

Rows 1, 2 and 4 share one keypair, and its seed is the derivation of **`uxmss2`** — a label that names no shape and
no depth and is in no keygen row. The structure bytes the rows carry are `0006`, so the keypair *is* unbalanced
depth 6; only its name is stale. In the other direction the keygen row labelled `uxmss-6` (structure `0006`,
seed `62549f08…`) is used by no signature row.

That is the defect. Rows 3, 5 and 6 hold a secret key byte-identical to their keygen row, so the linkage is not
incidental; rows 1, 2 and 4 break it. The consequence chain:

1. SHRINCS.md 2961-2963 makes it a MUST for an importer to check a secret key against `shrincs_keygen` output. The
   published data now lets that check be made for 3 of 6 rows. For rows 1, 2 and 4 there is no keygen output to
   compare against, and re-deriving the depth-6 keygen row gives public key `975d313c`… instead of `759a6b5e`…, so
   the two files contradict each other on the only depth-6 keypair either of them publishes.
2. Because the seed lineage label does not match the structure label, a consumer that pairs the two CSVs by label
   (`uxmss-6` → the depth-6 rows) gets a keypair mismatch that looks like an implementation bug in the consumer.
3. Row 4 is the only stateless row (FND-000154), and it is one of the three, so the stateless keypair also has no
   keygen vector. The only cross-component key binding test in the set (stateful rows 1 and 2 plus stateless row 4
   under one pk_seed) rests entirely on the unkeygen'd keypair.
4. The depth-6 keygen row is the only depth-6 key anyone publishes and nothing verifies under it, so a keygen bug
   confined to unbalanced depth 6 still passes both CSVs.

## Fix

Three changes in the generator, none touching the verifier:

1. Rename the depth-6 label from `uxmss-6` to whatever the rows actually use and derive both from it, or regenerate
   the three rows under the `uxmss-6` seed. The second is smaller: the depth-6 keygen row already exists.
2. Emit `vectors/signatures_invalid.csv` with, per row, the valid row it derives from, the guard it targets, and an
   `isolates` flag for rows built as near-misses. Without the flag a consumer cannot tell a conformance row from an
   attribution row, which is the whole gap.
3. Add a `keypair` column to both CSVs, written by the generator, so pairing stops being inference.

The set should contain no V5 or V10 row beyond one of each for the record, and K3's threshold should be documented
as `01 41` rejected with no positive depth-65 counterpart possible.
