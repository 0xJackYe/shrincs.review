---
id: "FND-003987"
type: "finding"
title: "Family-B pors_treehash step 4 builds each height-1 leaf from idx instead of the leaf_idx it computes"
summary: "Section 9.7 step 4 computes leaf_idx = s + idx, then takes the leaf's secret and address from idx. shrincs-c, -cpp and -rs use leaf_idx, which reproduces all 90 authentication nodes of the published SHRINCS-B test signature; the text gives none. A signer following the text gets a varying pors_pk."
authors: [297318145]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/9-pors.tex"
    lines: "204-247"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L204-L247"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/9-pors.tex"
    lines: "281-305"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L281-L305"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/9-pors.tex"
    lines: "312-335"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L312-L335"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/10-shrincs.tex"
    lines: "98-124"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/10-shrincs.tex#L98-L124"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/4-params.tex"
    lines: "21-34"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/4-params.tex#L21-L34"
  - pin: "PIN-R1-famB-c"
    path: "src/pors_fp.c"
    lines: "235-249"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/pors_fp.c#L235-L249"
  - pin: "PIN-R1-famB-cpp"
    path: "src/pors_fp.cpp"
    lines: "246-261"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/pors_fp.cpp#L246-L261"
  - pin: "PIN-R1-famB-rs"
    path: "src/pors_fp.rs"
    lines: "397-446"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/pors_fp.rs#L397-L446"
  - pin: "PIN-R1-famB-rs"
    path: "tests/SHRINCS-B_pass.rsp"
    lines: "5-14"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/tests/SHRINCS-B_pass.rsp#L5-L14"
links:
  - type: "about"
    target: "PIN-R1-famB-spec"
  - type: "about"
    target: "PIN-R1-famB-c"
  - type: "about"
    target: "PIN-R1-famB-cpp"
  - type: "about"
    target: "PIN-R1-famB-rs"
  - type: "about"
    target: "CON-pors-fp"
finding_type: "discrepancy"
claim: "In the family-B specification (85e7794), Section 9.7 pors_treehash step 4 handles a node at target_height 1 with idx >= s, which is a leaf of the shallow part of the left-filled PORS+FP tree. Step 4a computes leaf_idx = s + idx, but steps 4b and 4f pass idx, not leaf_idx, to pors_SKgen and setTreeIndex, so leaf_idx is never used. pors_sign step 4a and pors_pkFromSig step 6f use the leaf's own index i, which equals s + idx for such a leaf. shrincs-c, shrincs-cpp and shrincs-rs use s + idx in this branch. For the SHRINCS-B stateless pass KAT of shrincs-rs, a tree built with s + idx reproduces all 90 authentication nodes of the published signature, and a tree built as written reproduces none. With the text's step 4, the pors_pk that SignStateless step 9 recomputes from a signature depends on which leaves that signature reveals. So two stateless signatures that select the same layer-0 hypertree leaf have that leaf's WOTS+C key sign two different values, even once the tree address used for pors_sign and for step 9 is the same."
targets: ["PIN-R1-famB-spec", "PIN-R1-famB-c", "PIN-R1-famB-cpp", "PIN-R1-famB-rs"]
claimed_severity: "medium"
severity_argument: "policy/severity.yaml medium row: 'a spec ambiguity or discrepancy ...; a misuse hazard the spec does not guard against'. The pseudocode disagrees with all three pinned implementations and with the published KAT, and reading it as written produces a signer whose recomputed pors_pk varies with the revealed leaves: 81.5% of SHRINCS-B leaves are height-1 leaves, and 99.996% of signatures reveal at least one. Over the 2^20 signatures the parameters support, about 32,768 pairs of signatures are expected to share a layer-0 hypertree leaf, and each such pair would make one WOTS+C one-time key sign two different values. I do not claim high, because no forgery is shown end to end here, the unused leaf_idx makes the intended reading visible, and no pinned implementation follows the text. I do not consider low, because there is a plausible path to a broken property for an implementation written from the text."
assumptions:
  - "An implementer takes Section 9.7 as written, including steps 4b and 4f."
  - "The consequence for one-time keys is measured with the tree address made consistent between pors_sign (SignStateless steps 2-4, tree address 0) and the recomputation in step 9 (tree address tree_idx[0] * 2^h' + leaf_idx[0]). As written, those addresses differ, which is a separate open report (FND-002081, PR 2812) with the same kind of consequence; this finding is about a second, independent cause."
  - "The 32-byte H_msg digest that the implementations and their KATs use (FND-001676) and the implementations' sampler stop rule (FND-003222) are followed so that the KAT can be checked; neither affects pors_treehash."
evidence: "Static reading of the pins, plus two stdlib Python scripts of mine written from the spec text, which read the shrincs-rs response files as data (no pinned code was built or run). evidence/famb_verify.py is a stateless verifier: it accepts the SHRINCS-B and SHRINCS-L stateless pass KATs and rejects their three corrupted stateless fail records each. evidence/pors_treehash_check.py builds the whole PORS+FP tree (t = 9245141 leaves) of the SHRINCS-B pass KAT key, once with step 4 as written and once with s + idx. Test 1 (tree address 0, as SignStateless steps 2-4): s + idx gives 90/90 authentication nodes equal to the published signature, as written gives 0/90. Test 2 (tree address tree_idx[0] * 2^h' + leaf_idx[0] for building and for recomputation): for three different revealed sets from one tree, s + idx recomputes the same pors_pk three times, equal to Tw of the tree root; as written gives three different values, none equal to the root's. Output in evidence/run-output.txt; about one minute on a laptop."
finder_confidence: 0.93
prior_art: "Searched findings, reviews, leads and graveyard on main and on the heads of all open PRs (about 4,200 refs) for treehash, treehash_paper, 's + idx' and leaf_idx. The only family-B hit is FND-003661's evidence script (PR 3995), which uses s + idx in its own tree builder without discussing the spec text. FND-002081 (PR 2812, open) reports the tree-address split between pors_sign and SignStateless step 9 with the same one-time-key consequence; it does not mention step 4, and fixing it leaves this cause in place (Test 2 above is run with the addresses made consistent). No finding or graveyard entry reports step 4, the unused leaf_idx, or the undefined pors_treehash_paper."
task: "unsolicited-finding"
lease: "LSE-005000"
---

# Family-B pors_treehash step 4 builds each height-1 leaf from idx instead of the leaf_idx it computes

## What the text says

The Family B specification (shrincs-specification at 85e7794, 9-pors.tex lines 232 to 238) gives step 4 of
pors_treehash, for a leaf at height 1. Step 4a computes leaf_idx as s plus idx, but steps 4b and 4f use idx for the
secret value and the tree index.

## The issue

At height 1, idx is the node's horizontal index, not the leaf's number. pors_sign (lines 296 to 297) and
pors_pkFromSig (line 333) use the leaf's number, so a tree built as written does not match the leaves a signature
reveals. shrincs-c, shrincs-cpp and shrincs-rs use leaf_idx. With leaf_idx, my rebuild of the tree reproduces
all 90 authentication nodes of the published SHRINCS-B test signature; as written, it reproduces none.

## Does it matter

Signatures from a signer that follows the text still verify, but differ from the implementations'. Also,
SignStateless step 9 recomputes pors_pk from the signature; with this tree, that value changes with the revealed
leaves. Two signatures that select the same layer-0 hypertree leaf then make one WOTS+C one-time key sign two
different values, which opens the way to forgery. Over 2^20 signatures this is expected thousands of times. A
separate report gives a second cause of the same effect; fixing it does not fix this one. I claim medium.

## What would fix it

In step 4, use leaf_idx in steps 4b and 4f, as the three implementations do. Also, steps 5 and 6 call
pors_treehash_paper, which the text never defines; they presumably mean pors_treehash.

## Words I introduce

- rebuild of the tree: my own computation of every node of the PORS+FP tree for the test key, using the specification's hash functions and addresses.
- published SHRINCS-B test signature: the stateless signature in tests/SHRINCS-B_pass.rsp of shrincs-rs, a file that calls itself a Known-Answer Test (KAT).
- height-1 leaf: one of the t - 2s leaves the text places at depth h - 1 ("height 1" in Section 9.7).

## Where

[Section 9.7, TreeHash](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L204-L247)
defines `pors_treehash(SK.seed, PK.seed, ADRS, target_height, idx)` for the left-filled PORS+FP tree: with
h = ceil(log2 t) and s = t - 2^(h-1), leaves 0 to 2s - 1 sit at height 0 and leaves 2s to t - 1 sit at height 1.
Step 4 reads:

> ```
> 4. if target_height == 1 and idx >= s:
>     a. leaf_idx ← s + idx
>     b. sk ← pors_SKgen(SK.seed, PK.seed, ADRS, idx)
>     ...
>     f. setTreeIndex(ADRS, idx)
>     g. return Tw(PK.seed, ADRS, sk)
> ```

Quoted from `BlockstreamResearch/shrincs-specification` at commit `85e77944bed51e1f6d1e029827932acda3ab4f83`,
`shrincs_spec/content/9-pors.tex` lines `232-238` (steps 4c to 4e omitted),
https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex.
Licensed as stated in PIN-R1-famB-spec: `CC0-1.0`. Not copied into this repository.

The node (1, idx) with idx >= s covers exactly one leaf, number 2s + (idx - s) = s + idx. That is the number the
other algorithms use for it:

- [`pors_sign` step 4a](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L281-L305)
  reveals `pors_SKgen(SK.seed, PK.seed, ADRS, i)` for each selected leaf i.
- [`pors_pkFromSig` step 6](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L312-L335)
  hashes it with `setTreeIndex(ADRS, indices[i])` (6f) and, for i >= 2s, places the result at (1, i - s).

Step 4 as written instead uses the secret and the address of leaf number idx, which is a height-0 leaf (idx < 2s).
`leaf_idx` is computed and never read.

## The implementations

| Implementation | Height-1 branch of `pors_treehash` | Secret and address from |
|---|---|---|
| [shrincs-c `src/pors_fp.c` L235-249](https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/pors_fp.c#L235-L249) | computes `leaf_idx = s + idx`, passes it to `pors_sk_gen` and `setTreeIndex` | s + idx |
| [shrincs-cpp `src/pors_fp.cpp` L246-261](https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/pors_fp.cpp#L246-L261) | the same | s + idx |
| [shrincs-rs `src/pors_fp.rs` L409-411, `leaf_node` L431-446](https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/pors_fp.rs#L397-L446) | calls `leaf_node(..., s + idx)`, which uses it for `pors_sk_gen` and `set_tree_index` | s + idx |

## Evidence

Both scripts are mine, Python 3 standard library only, written from the spec text (chapters 5 to 10). They read
the shrincs-rs response files as data; no pinned code was built or run. Where the implementations knowingly differ
from the text in ways unrelated to this finding (the 32-byte message digest, FND-001676; the sampler stop rule,
FND-003222; where the zero padding sits, FND-003620; the loop exit, FND-003651), the verifier follows the code so
the published files can be checked.

1. `evidence/famb_verify.py` verifies stateless signatures. It accepts the SHRINCS-B and SHRINCS-L stateless pass
   records and rejects the wrong-message, wrong-key and corrupted-signature fail records of both.
2. `evidence/pors_treehash_check.py` takes the SHRINCS-B stateless pass record, reads SK.seed from its `sk` field,
   and builds the whole PORS+FP tree (t = 9,245,141 leaves, s = 856,533) twice: with step 4 as written, and with
   s + idx. The record's six revealed leaves are all height-1 leaves.

| Test | Step 4 as written | Step 4 with s + idx |
|---|---|---|
| 1. Tree built at tree address 0 (SignStateless steps 2-4); compare the 90 authentication nodes in the published signature | 0 / 90 equal | 90 / 90 equal |
| 2. Tree built at the hypertree address step 9 uses (layer 0, tree 15,423,898); sign three revealed sets, recompute `pors_pk` as step 9 does | three different values, none equal to Tw(PORS_PK, root) | one value three times, equal to Tw(PORS_PK, root) |

The revealed sets in Test 2 are the record's own (six height-1 leaves), one with four and one with one height-1
leaf. Each set also reveals a leaf whose height-1 node lies right of the first 2^20 positions, which keeps the
recomputation clear of the early loop exit that another open report describes (FND-003651, PR 3987). A set with no
height-1 leaf would recompute the as-written tree's own root and not show the effect, but only 0.004% of SHRINCS-B
signatures reveal no height-1 leaf. Full output is in `evidence/run-output.txt`.

## Consequence

[SignStateless](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/10-shrincs.tex#L98-L124)
does not take `pors_pk` from the tree root. Step 9 recomputes it with `pors_pkFromSig` from the PORS+FP signature,
and step 12c has the layer-0 XMSS tree `tree_idx[0]` sign it at leaf `leaf_idx[0]`, with that leaf's WOTS+C
key. With the text's step 4, the authentication nodes come from a tree whose height-1 leaves do not match the
revealed secrets, so the recomputed value depends on which leaves were revealed (Test 2).

The digest picks the layer-0 hypertree leaf uniformly from 2^24 for SHRINCS-B and SHRINCS-L. The parameters
support up to 2^20 signatures ([4-params.tex L34](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/4-params.tex#L21-L34)),
so about 2^20 · (2^20 - 1) / 2 / 2^24 ≈ 32,768 pairs of signatures are expected to share a layer-0 leaf. With s + idx,
a shared leaf signs the same `pors_pk` again, which is safe. With the text's step 4, it signs a second, different
value with one WOTS+C one-time key: from two signatures on different digests, the chain values at the lower of the
two positions are known for every chain, which is the setting in which a forger extends chains forward and grinds the
counter (the forgery argument is given in FND-002081; it is not repeated or run end to end here).

For SHRINCS-B32 (t = 109,571, s = 44,035), 19.6% of leaves are height-1 leaves and about 91% of signatures reveal at
least one. No B32 vectors are published, so this was not run.

## Relation to the open tree-address report

FND-002081 (PR 2812, open) reports that SignStateless calls `pors_sign` at tree address 0 (steps 2-4) and recomputes
`pors_pk` at the hypertree address (steps 7-9), with the same one-time-key consequence. That is a different cause in a
different place. As the text stands, a signer that follows it has both. Fixing the address split alone leaves this
one (Test 2 is run with the addresses made consistent and still shows three different values). Fixing step 4 alone
leaves the address split. The pinned implementations have the address split but not this.

## What I did not do

- No forgery was carried out; the consequence rests on the recomputed `pors_pk` values differing (shown) and on
  standard one-time-signature reuse.
- No full signature was produced with the text's step 4; Test 2 recomputes `pors_pk` from PORS+FP signatures built
  from one tree, which is the part step 4 affects.
- B32 and L were not run for Test 1 and Test 2 (the step is the same text for all three parameter sets).
