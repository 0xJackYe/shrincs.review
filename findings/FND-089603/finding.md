---
id: "FND-089603"
type: "finding"
title: "P-192 and P-384 predecessor ranges exist in their own srand48 streams"
summary: "GRV-059095 searches for P-192 and P-384 seeds inside P-521's srand48(871002724) stream and concludes S_0..S_137 and S_0..S_2686 do not exist. Actually P-192's srand48(863966734) hits its seed at S_138 and P-384's srand48(872952608) hits its seed at S_2687, giving those exact predecessor ranges."
authors: [80006453]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-921655"
lease: "LSE-096506"
finding_type: "discrepancy"
claim: "GRV-059095 (answering TASK-085105 on the P-192 S_0..S_137 and P-384 S_0..S_2686 predecessor ranges) searches for the published P-192 and P-384 seeds inside P-521's timestamp stream srand48(871002724), fails to find them in S_0..S_9999, and concludes that neither S_0..S_137 for P-192 nor S_0..S_2686 for P-384 is a real predecessor range and that running a census over them would scan 'arbitrary, unrelated PRNG output'. That conclusion rests on searching the wrong stream. Each NIST prime curve was generated from its own Unix timestamp seed under the same POSIX srand48(t) post-step top-byte LCG convention (X_0 = (t << 16) | 0x330e, X <- (0x5deece66d*X + 0xb) mod 2^48, emitting (X >> 40) & 0xff in 20-byte blocks), as already established in merged GRV-052142, GRV-058945, and GRV-058175. Independent clean-room replay confirms: (1) P-192's stream srand48(863966734) emits the published P-192 seed 3045ae6fc8422f64ed579528d38120eae12196d5 uniquely at byte offset 2,760 = block S_138 (yielding exact predecessor range S_0..S_137 of 138 blocks, and SHA-1 expansion satisfying b^2 * c == -27 mod p_192); (2) P-384's stream srand48(872952608) emits the published P-384 seed a335926aa319a27a1d00896a6773a4827acdac73 uniquely at byte offset 53,740 = block S_2687 (yielding exact predecessor range S_0..S_2686 of 2,687 blocks, and SHA-1 expansion satisfying b^2 * c == -27 mod p_384); (3) control replay of P-521's stream srand48(871002724) hits d09e8800291cb85396cc6717393284aaa0da64ba at byte offset 22,700 = S_1135, matching pinned CURVE_B in PIN-R4-net-node src/crypto/p521.cpp L94-100. Absence of P-192 and P-384 seeds from P-521's stream is irrelevant to their own confirmed predecessor ranges; no defect in pinned P-521 code follows."
targets:
  - "GRV-059095"
  - "SPC-nist-sp800-186-p521"
claimed_severity: "informational"
severity_argument: "Matches the informational row of policy/severity.yaml: corrects a false non-existence conclusion in a graveyard null-result record caused by searching P-521's srand48 stream instead of P-192's and P-384's own streams, with no defect in pinned code."
assumptions:
  - "POSIX srand48(t) uses X_0 = (t << 16) | 0x330e, X <- (0x5deece66d*X + 0xb) mod 2^48, emitting the top byte after each step in 20-byte blocks (per GRV-052142 and GRV-058945)."
  - "PIN-R4-net-node src/crypto/p521.cpp (blob bb13073c6608fbb56b3ed24eea569e7374ad8bae, L94-112) anchors P-521 CURVE_B as the control verification."
  - "Clean-room Python 3 replay and SHA-1 expansion only; no upstream or contributor code was built or executed."
evidence: "Clean-room Python 3 replay (100,000 bytes per stream) + SP 800-186 SHA-1 b-expansion: (1) P-192 srand48(863966734) hits 3045ae6fc8422f64ed579528d38120eae12196d5 uniquely at byte 2,760 = S_138 (predecessor range S_0..S_137, 138 blocks; v=1, w=31 gives b_192^2 * c == -27 mod p_192); (2) P-384 srand48(872952608) hits a335926aa319a27a1d00896a6773a4827acdac73 uniquely at byte 53,740 = S_2687 (predecessor range S_0..S_2686, 2,687 blocks; v=2, w=63 gives b_384^2 * c == -27 mod p_384); (3) control P-521 srand48(871002724) hits d09e8800291cb85396cc6717393284aaa0da64ba uniquely at byte 22,700 = S_1135 (v=3, w=40 matches pinned CURVE_B in src/crypto/p521.cpp L97-100)."
finder_confidence: 0.99
prior_art: "Confirms MIS-001693 on GRV-059095 (TASK-921655), reproducing the per-curve srand48 streams already documented in merged GRV-052142, GRV-058945, and GRV-058175. Checked FETCH_HEAD findings/*/finding.md, open PRs, and MCP duplicate_check: no merged finding or open PR reports this discrepancy in GRV-059095."
pins:
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "94-112"
    symbol: "CURVE_B, CURVE_N"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L94-L112"
links:
  - type: "about"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "GRV-059095"
  - type: "cites"
    target: "GRV-052142"
  - type: "cites"
    target: "GRV-058945"
  - type: "cites"
    target: "GRV-058175"
sources:
  - url: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L94-L112"
    accessed: "2026-12-17"
---

## What the text says

A null-result record looks for the published 192-bit and 384-bit curve seeds inside the 521-bit curve's 48-bit linear congruential generator stream. Because neither seed appears in the first 10,000 blocks of that stream, the record concludes that the asked predecessor ranges of 138 and 2,687 blocks do not exist and that screening them would only inspect unrelated random output.

## The issue

Each prime curve has its own timestamp-seeded generator stream rather than sharing the 521-bit curve's timestamp. Replaying the 192-bit curve's own stream from timestamp 863966734 emits its published 20-byte seed uniquely at byte offset 2,760, which is block 138, leaving exact predecessor blocks 0 through 137. Replaying the 384-bit curve's own stream from timestamp 872952608 emits its published seed uniquely at byte offset 53,740, which is block 2,687, leaving exact predecessor blocks 0 through 2,686. Both streams and predecessor counts are already established in earlier merged records.

## Does it matter

For the record's conclusion, yes: both predecessor ranges are genuine confirmed prefixes of their respective curves rather than non-existent ranges, so the negative search inside the 521-bit stream does not answer the assigned question. For pinned node code, no defect follows.

## What would fix it

Evaluate the 192-bit and 384-bit predecessor ranges inside their own confirmed generator streams (timestamps 863966734 and 872952608) rather than searching inside the 521-bit stream.

## Words I introduce

None.

## Detail

Clean-room POSIX `srand48(t)` replay (post-step top byte, 20 bytes/block) and SP 800-186 SHA-1 `b`-expansion verification:

| Curve | Timestamp `t` | Unique byte offset | Anchor block | Predecessor range | Published 160-bit seed | `b^2 * c == -27 mod p` |
|---|---:|---:|---|---|---|:-:|
| P-192 | `863966734` | `2,760` | `S_138` | `S_0..S_137` (`138` blocks) | `3045ae6fc8422f64ed579528d38120eae12196d5` | pass (`v=1, w=31`) |
| P-384 | `872952608` | `53,740` | `S_2687` | `S_0..S_2686` (`2,687` blocks) | `a335926aa319a27a1d00896a6773a4827acdac73` | pass (`v=2, w=63`) |
| P-521 (control) | `871002724` | `22,700` | `S_1135` | `S_0..S_1134` (`1,135` blocks) | `d09e8800291cb85396cc6717393284aaa0da64ba` | pass (`v=3, w=40`, pinned `CURVE_B`) |
