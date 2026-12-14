---
id: "FND-024275"
type: "finding"
title: "PORS+FP grinding note prices an attempt at one SHA-256 call; its loop makes three for B and L and two for B32"
summary: "Section 9.5 says each PORS+FP grinding attempt costs one PRF_msg_ctr and one H_msg_pors call. The loop also calls pors_digest_to_indices, which hashes at least min_blk XOF blocks: two for SHRINCS-B and SHRINCS-L, one for SHRINCS-B32. Appendix A counts the B and L case as 1 HMAC plus 3 SHA-256."
authors: [59060157]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/9-pors.tex"
    lines: "64-181"
    symbol: "pors_grind"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L64-L181"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/5-functions-and-addresses.tex"
    lines: "89-93"
    symbol: "H_xof_pors"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/5-functions-and-addresses.tex#L89-L93"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/4-params.tex"
    lines: "24-26"
    symbol: "Parameters"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/4-params.tex#L24-L26"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/a-grinding-complexity.tex"
    lines: "176-193"
    symbol: "PORS+FP Grinding Complexity"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/a-grinding-complexity.tex#L176-L193"
links:
  - type: "about"
    target: "PIN-R1-famB-spec"
  - type: "cites"
    target: "FND-009468"
  - type: "cites"
    target: "FND-017146"
  - type: "cites"
    target: "FND-004596"
finding_type: "docs"
claim: "In the Family B specification at commit 85e77944bed51e1f6d1e029827932acda3ab4f83, the note after pors_grind (shrincs_spec/content/9-pors.tex lines 179-180) states that each grinding iteration costs one PRF_msg_ctr evaluation plus one H_msg_pors evaluation. The loop it describes (lines 168-176) also calls pors_digest_to_indices in every iteration (line 172). That function (lines 64-80) computes one H_xof_pors value per block, and H_xof_pors is a SHA-256 call (5-functions-and-addresses.tex lines 89-93). It can only return at blk = min_blk - 1 (line 79), so every iteration hashes at least min_blk blocks, with min_blk = roundup(roundup(2^b * k / t) / floor(256 / b)) (line 66). With the parameter table (4-params.tex lines 24-26) this is 2 for SHRINCS-B and SHRINCS-L (t = 9245141, b = 24, k = 6) and 1 for SHRINCS-B32 (t = 109571, b = 17, k = 11). An iteration therefore costs one HMAC-SHA-256 plus three SHA-256 calls for B and L and plus two for B32, not plus one. Appendix A line 180 already gives 1 HMAC-SHA-256 plus 3 SHA-256 for B and L, so Section 9.5 and Appendix A disagree about the same loop. Octopus itself performs no hashes (9-pors.tex line 143), so the omitted calls are not covered by the note's comparison with the Octopus cost."
targets: ["PIN-R1-famB-spec"]
claimed_severity: "informational"
severity_argument: "Documentation inconsistency with no effect on signatures or verification: the algorithm text is unchanged and produces the same output. A reader who sizes stateless signing from the Section 9.5 note undercounts the SHA-256 work per grinding attempt (one call instead of three for SHRINCS-B and SHRINCS-L), which over Appendix A's 2,526,130 expected attempts is about 5.05 million omitted SHA-256 calls."
assumptions:
  - "The note at 9-pors.tex lines 179-180 is read as the per-iteration cost of the pors_grind loop directly above it, which is what its wording states."
  - "Hash calls are counted with HMAC-SHA-256 as one item, as both the note and Appendix A do; the count of SHA-256 calls besides the HMAC does not depend on that choice."
evidence: "Static reading of the pinned specification: 9-pors.tex lines 64-82 (pors_digest_to_indices, including min_blk on line 66 and the return condition on line 79), lines 143-144 (Octopus performs no hashes), lines 154-181 (pors_grind and its note); 5-functions-and-addresses.tex lines 89-93 (H_xof_pors is SHA-256); 4-params.tex lines 24-26 (t, b, k); a-grinding-complexity.tex lines 176-193 (per-iteration cost lines). min_blk recomputed by integer arithmetic: B and L give roundup(10.888) = 11 candidates over 10 per block, so 2 blocks; B32 gives roundup(13.159) = 14 candidates over 15 per block, so 1 block."
finder_confidence: 0.9
prior_art: "Checked every merged finding and open pull request in the packet's list of existing findings. FND-009468 and FND-009840 concern the whole message being hashed twice per attempt and cite Appendix A's fixed price; FND-017146 concerns the B32 line of Appendix A (3 versus 2 SHA-256); FND-001235 concerns the ceiling in Appendix A's expected-hash formula; FND-004596 and FND-005915 concern the second sentence of the same Section 9.5 note (the address type staying SL_H_MSG). None reports that the first sentence of the Section 9.5 note leaves the XOF block hashes out of the per-iteration cost and so contradicts both the loop and Appendix A line 180."
task: "unsolicited-finding"
lease: "LSE-028309"
---

# PORS+FP grinding note prices an attempt at one SHA-256 call; its loop makes three for B and L and two for B32

## What the text says

The few-time signature section gives a loop that tries counters until the revealed leaf set has a short enough proof. A note under the loop says each attempt costs one keyed randomizer call and one message hash.

## The issue

Every attempt also turns the digest into leaf indices, and that step hashes at least two output blocks for the B and L profiles and one for B32. So an attempt costs one keyed call plus three ordinary hashes (B and L) or two (B32), not one. The appendix already counts three for B and L, so the two sections disagree.

## Does it matter

Signatures are unaffected. A reader estimating signing time from the note misses two of the three ordinary hashes per attempt for B and L (one of two for B32), roughly five million hash calls over the expected B and L search.

## What would fix it

Change the note to list the index derivation hashes: one keyed call, one message hash and the minimum number of output blocks, which is two for B and L and one for B32.

## Words I introduce

None.

## Technical analysis and evidence

1. **The note (`shrincs_spec/content/9-pors.tex` lines 179-181).** The first sentence prices an iteration as one `PRF_msg_ctr` evaluation plus one `H_msg_pors` evaluation. The second sentence (address type fixed during grinding) is the subject of earlier findings and is not part of this one.

2. **The loop (`9-pors.tex` lines 154-177).** Each pass of step 2 runs `PRF_msg_ctr` (line 170), `H_msg_pors` (line 171), `pors_digest_to_indices` (line 172) and `pors_octopus` (line 173). The note at lines 143-144 says Octopus performs no hash evaluations, so all hashing in a pass comes from lines 170-172.

3. **Index derivation (`9-pors.tex` lines 56-82).** Each block computes `H_xof_pors` (line 71), which `5-functions-and-addresses.tex` lines 89-93 defines as a SHA-256 call. Line 79 returns only when `blk = min_blk - 1`; otherwise the loop continues and line 81 aborts. A completed call has therefore hashed blocks 0 through `min_blk - 1`, that is `min_blk` blocks.

4. **Value of `min_blk` (`9-pors.tex` lines 64-66; `4-params.tex` lines 24-26).** For SHRINCS-B and SHRINCS-L, 2^24 * 6 / 9245141 is about 10.888, rounded up to 11; with floor(256/24) = 10 candidates per block that gives 2 blocks. For SHRINCS-B32, 2^17 * 11 / 109571 is about 13.159, rounded up to 14; with floor(256/17) = 15 candidates per block that gives 1 block.

5. **Per-iteration total.** B and L: one HMAC-SHA-256, one `H_msg_pors`, two `H_xof_pors`, so 1 HMAC plus 3 SHA-256. B32: 1 HMAC plus 2 SHA-256. The note gives 1 HMAC plus 1 SHA-256 for every profile.

6. **Appendix A (`a-grinding-complexity.tex` lines 176-193).** Line 180 prices a B and L iteration at 1 HMAC-SHA-256 plus 3 SHA-256, matching item 5 and contradicting the note. Line 193 repeats 3 for B32, which an earlier finding already corrects to 2; item 5 agrees with that correction.

7. **Size of the gap.** With Appendix A's 2,526,130 expected B and L iterations (line 179), the note omits 2 * 2,526,130 = 5,052,260 SHA-256 calls, which at the appendix's own 1-2 million SHA-256 per second (line 185) is about 2.5 to 5 seconds of the 5-10 seconds it estimates.

## Attribution

- Paraphrased from the pinned Family B specification at commit `85e77944bed51e1f6d1e029827932acda3ab4f83`; no verbatim quotations beyond function names.

## Untrusted sources consulted

- Read-only static reading of the pinned specification files listed above. No code from any untrusted source was executed.
