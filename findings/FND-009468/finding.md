---
id: "FND-009468"
type: "finding"
title: "Stateless signing hashes the whole message twice in each of about 2.5 million grinding iterations"
summary: "The family-B specification's pors_grind passes the full message to both PRF_msg_ctr and H_msg_pors in every iteration, and the C, C++ and Rust code do the same. Signing time then grows with message length, but the specification prices an iteration at a fixed 1 HMAC and 3 SHA-256 calls."
authors: [102285049]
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
    lines: "169-171"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L169-L171"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/a-grinding-complexity.tex"
    lines: "176-186"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/a-grinding-complexity.tex#L176-L186"
  - pin: "PIN-R1-famB-c"
    path: "src/pors_fp.c"
    lines: "182-191"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/pors_fp.c#L182-L191"
  - pin: "PIN-R1-famB-c"
    path: "src/hash.c"
    lines: "26-38"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/hash.c#L26-L38"
  - pin: "PIN-R1-famB-c"
    path: "src/shrincs.c"
    lines: "115-136"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/shrincs.c#L115-L136"
  - pin: "PIN-R1-famB-cpp"
    path: "src/pors_fp.cpp"
    lines: "168-172"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/pors_fp.cpp#L168-L172"
  - pin: "PIN-R1-famB-rs"
    path: "src/pors_fp.rs"
    lines: "224-241"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/pors_fp.rs#L224-L241"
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
claim: "Under stateless signing of a message of L bytes at the SHRINCS-B or SHRINCS-L parameters, each of the expected 2526130 grinding iterations absorbs all L bytes twice, once in PRF_msg_ctr and once in H_msg_pors (shrincs-specification 85e77944, 9-pors.tex L169-171; shrincs-c 345b0a64 src/pors_fp.c L186 and L191; shrincs-cpp 7643d953 src/pors_fp.cpp L168 and L172; shrincs-rs f597f799 src/pors_fp.rs L227-241), and because the counter and R are absorbed ahead of the message no SHA-256 state can be reused across iterations, so the SHA-256 input volume is about 2 x 2526130 x L bytes (308 GiB at L = 64 KiB, 4.8 TiB at L = 1 MiB). This is contrary to a-grinding-complexity.tex L176-186, which prices an iteration at 1 HMAC-SHA-256 plus 3 SHA-256 calls and quotes 5 to 10 seconds per stateless signature without a message length."
targets: ["PIN-R1-famB-spec", "PIN-R1-famB-c", "PIN-R1-famB-cpp", "PIN-R1-famB-rs", "CON-pors-fp"]
claimed_severity: "low"
severity_argument: "policy/severity.yaml low row: 'a deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' No signature is wrong and no key is exposed. The effect is on signing time and applies only to a signer that accepts a long caller-supplied message. A reviewer could argue for the medium row ('a misuse hazard the spec does not guard against'); I did not claim it because the cost is documented in the pseudocode itself and no property breaks."
assumptions:
  - "SHRINCS-B or SHRINCS-L parameters, for which the specification gives 2526130 expected iterations. I did not recompute that figure and I did not check the SHRINCS-B32 figure."
  - "The signer is handed the message itself, not a 32-byte digest of it. shrincs_sign_stateless in shrincs-c passes message and message_len straight to pors_sign (src/shrincs.c L132) and nothing in that path shortens the message first."
  - "The iteration count does not depend on message length, because whether an iteration succeeds depends on the digest, which is uniform over messages."
evidence: "Read-only static review of the four pinned sources (spec 85e77944, shrincs-c 345b0a64, shrincs-cpp 7643d953, shrincs-rs f597f799) fetched as raw files; no upstream code was compiled or run. evidence/message_cost.py computes the SHA-256 input volume from the specification's iteration count and times hashlib on this machine; its output is evidence/message_cost-output.txt. The times in it (about 190 s for 64 KiB and 48 minutes for 1 MiB at about 1.8 GB/s) are a single-thread estimate on one machine, not a measurement of the libraries. The 32-byte row is dominated by per-call cost and ignores the fixed hashes per iteration, so it is not a usable timing."
finder_confidence: 0.9
prior_art: "Searched findings, graveyard and graph in the repository at main for pors_grind, message length, per-iteration message hashing and long messages. Nearby records: the stateful-grinding null result about two compressions per message block (GRV-004053), which is about the stateful path, and findings on the grinding counter byte order (FND-003808) and on shrincs-cpp threads sharing the address buffer (FND-003909). None states the per-iteration cost of absorbing the message in the stateless path."
task: "TASK-901218"
lease: "LSE-010857"
---

# FND-009468: Stateless signing hashes the whole message twice in each of about 2.5 million grinding iterations

## What the text says

The family-B specification's grinding step (9-pors.tex, lines 169-171) computes R from the counter and the message, then a digest from R and the message, and repeats until the authentication path is short enough. shrincs-c, shrincs-cpp and shrincs-rs do the same. The grinding appendix (a-grinding-complexity.tex, lines 176-186) gives 2526130 expected iterations, prices each at 1 HMAC-SHA-256 plus 3 SHA-256, and quotes 5 to 10 seconds per stateless signature.

## The issue

Both hashes in each iteration take the whole message, and the counter and R come before the message in their inputs, so no SHA-256 state carries over. Hashed bytes per signature are about 2 x 2526130 x message length. The 5 to 10 second figure holds only for messages of a block or two. For 64 KiB the SHA-256 input is 308 GiB, about 3 minutes at 1.8 GB/s on one core. For 1 MiB it is 4.8 TiB.

## Does it matter

Nothing is unsafe and every signature stays valid. A signer that accepts a long message from a caller can be stalled for minutes by one request, and the stateless path is the one left after a state restore. Severity claimed: low.

## What would fix it

State in the grinding appendix that cost grows with message length and that callers should pass a fixed-size digest, or hash the message once before the loop and grind over that value. The second option changes R and every stateless test vector.

## Words I introduce

None. I use the source's own words: iteration, counter, message, R, digest.

## Detailed analysis

### Source reading

1. Specification, 9-pors.tex L169-171: step 2a is `R <- PRF_msg_ctr(SK.prf, PK.seed, opt_rand, ctr, m)` and step 2b is `digest <- H_msg_pors(ADRS, R, PK.seed, PK.root, m)`. Both take m.
2. shrincs-c, src/pors_fp.c: the loop starts at L182 (`for (uint64_t ctr = 0; ctr <= UINT32_MAX; ctr++)`). L186 calls `prf_msg(..., message, message_len, 1, ctr, ...)`. L191 calls `sha256_add_to_ctx(&ctx_, message, message_len)`.
3. shrincs-c, src/hash.c L26-38: `prf_msg` absorbs sk_prf, pk_seed, opt_rand, the 4 counter bytes (L36), and then the message (L38). The counter comes first, so the SHA-256 state before the message differs in every iteration.
4. shrincs-c, src/pors_fp.c L188-191: the context copied for each iteration is extended with R (different each time), pk_root and then the message. R is the output of the first hash, so it also differs each time.
5. shrincs-cpp, src/pors_fp.cpp L168 and L170-172, and shrincs-rs, src/pors_fp.rs L227-241, have the same two calls per iteration. The C++ and Rust code run several threads, which shortens the elapsed time and leaves the total hashed bytes unchanged.
6. shrincs-c, src/shrincs.c L115-136: `shrincs_sign_stateless` hands `message` and `message_len` to `pors_sign` unchanged at L132. The verifier, `shrincs_verify_stateless` (L222-252), absorbs the message once.

### Arithmetic

Bytes hashed = 2 x 2526130 x L. For L = 65536 that is 3.311e11 bytes (308.4 GiB). For L = 1048576 it is 5.298e12 bytes (4.82 TiB). The question that prompted this review quoted about 300 GiB and 5 TiB; those round figures are right. evidence/message_cost.py reproduces them. The timing column of its output is only a throughput check with hashlib on this machine.

### What I did not do

I did not compile or run any upstream library, so the elapsed times of the libraries themselves are unmeasured. I did not check the stateful signing path or the WOTS+C grinding path, so I make no claim about whether they read the message once. I did not recompute the specification's 2526130 or check its B32 figure.
