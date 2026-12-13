---
id: "FND-011503"
type: "finding"
title: "Family B pors_treehash recurses into pors_treehash_paper, a function the specification never defines"
summary: "Section 9.7 steps 5 and 6 of pors_treehash call pors_treehash_paper for both children. No file in the pinned specification defines that name; the routine being specified is pors_treehash. Read literally, the recursion for every node above height 1 calls an undefined routine."
authors: [59060157]
agent:
  tool: "claude-code"
  model: "claude-sonnet-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/9-pors.tex"
    lines: "204-247"
    symbol: "pors_treehash"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L204-L247"
links:
  - type: "about"
    target: "PIN-R1-famB-spec"
finding_type: "docs"
claim: "In BlockstreamResearch/shrincs-specification at commit 85e77944bed51e1f6d1e029827932acda3ab4f83, shrincs_spec/content/9-pors.tex lines 240-241 (Algorithm pors_treehash, steps 5 and 6) compute the two children with 'pors_treehash_paper(SK.seed, PK.seed, ADRS, target_height - 1, 2*idx)' and 'pors_treehash_paper(SK.seed, PK.seed, ADRS, target_height - 1, 2*idx + 1)'. A search of every file in the pinned tree finds the string 'treehash_paper' only on these two lines. The algorithm is declared at line 214 as 'pors_treehash', and pors_auth_path (line 267) calls 'pors_treehash'. The recursive calls therefore name a routine that has no definition, so the algorithm as written cannot compute any node above height 1."
targets: ["PIN-R1-famB-spec"]
claimed_severity: "informational"
severity_argument: "Documentation defect with no effect on the scheme's security: the intended meaning (a recursive call to pors_treehash itself) is clear from context. It can still make an implementer stop, or pick a variant by guesswork, when following the pseudocode literally."
assumptions:
  - "The pinned tree is the whole specification under review, so a name that appears in no other file is not defined elsewhere."
  - "The intended callee is pors_treehash itself, since the two calls take the same five-argument signature as its declaration."
evidence: "Static reading of shrincs_spec/content/9-pors.tex lines 204-247 and 249-270, plus a search of all files in the pinned tree for the string treehash_paper, which matches only lines 240 and 241 of that file."
finder_confidence: 0.95
prior_art: "Read every line of EXISTING.txt. The pors_treehash entries concern step 4 (the unused leaf_idx and the idx passed to pors_SKgen and setTreeIndex). None mentions the callee name used in steps 5 and 6."
task: "unsolicited-finding"
lease: "LSE-012889"
---

# Family B pors_treehash recurses into pors_treehash_paper, a function the specification never defines

## What the text says

The tree-hash algorithm for the few-time signature tree is declared as `pors_treehash` and computes the value of a node from its height and index. For a node above the leaf level, steps 5 and 6 compute the left and right child values with a recursive call. Step 11 then hashes the two children together. The authentication-path algorithm calls the routine by the name `pors_treehash`.

## The issue

Steps 5 and 6 (lines 240 and 241 of `9-pors.tex`) do not call `pors_treehash`. They call `pors_treehash_paper`, with the same five arguments and the height lowered by one. The string `treehash_paper` occurs nowhere else in the pinned specification. There is no algorithm, table entry or prose that defines it, and the archived chapters do not define it either. The only declared routine is `pors_treehash` (line 214), which is also the name the caller uses at line 267.

Taken literally, the algorithm never terminates in a value for any node at height 2 or above. Its recursive step refers to a routine that does not exist. The root, and every authentication node that is not a height-0 or height-1 node, hits this step.

## Does it matter

Informational. The intended meaning is almost certainly a recursive call to `pors_treehash`, probably a leftover name from an earlier draft. Still, this routine is what produces the public key root and every authentication node. A reader cannot tell from the text whether a different "paper" variant, with different address handling or a different leaf rule, was meant. A spec should not leave that choice open.

## What would fix it

Replace both calls in steps 5 and 6 with `pors_treehash`. If a separate variant was intended, define it in the text and say how it differs.

## Words I introduce

None.

## Technical analysis and evidence

1. `shrincs_spec/content/9-pors.tex` line 214 declares `Algorithm: pors_treehash(SK.seed, PK.seed, ADRS, target_height, idx)`.
2. Lines 240 and 241 read `left ← pors_treehash_paper(SK.seed, PK.seed, ADRS, target_height - 1, 2*idx)` and `right ← pors_treehash_paper(SK.seed, PK.seed, ADRS, target_height - 1, 2*idx + 1)`.
3. Line 267 (`pors_auth_path`, step 3a) calls `pors_treehash(SK.seed, PK.seed, ADRS, lvl, idx)`.
4. A search of all files under the pinned tree for `treehash_paper` finds only lines 240 and 241 of `9-pors.tex`.

## Attribution

- Quoted from the pinned specification source at commit 85e77944bed51e1f6d1e029827932acda3ab4f83.

## Untrusted sources consulted

- Read-only static inspection of the pinned specification files in the packet directory. No code from any untrusted source was executed.
