---
id: "FND-015090"
type: "finding"
title: "ledger_shrincs prf_msg is a plain SHA-256 over a key prefix with an extra block counter, not the HMAC-SHA-256 the Family B spec defines for PRF_msg"
summary: "Family B Section 5.3 defines PRF_msg and PRF_msg_ctr as HMAC-SHA-256(SK.prf, ...)[0:R_SIZE]. In ledger_shrincs, shrincs/hash.c prf_msg computes SHA-256(SK.prf || PK.seed || opt_rand || [ctr] || m || 4-byte block index) with no HMAC, so every randomizer R it produces differs from the specified one."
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
  - pin: "PIN-R1-famB-ledger"
    path: "shrincs/hash.c"
    lines: "26-54"
    symbol: "prf_msg"
    permalink: "https://github.com/DmitriiKJ/ledger_shrincs/blob/197c36ef63aa069c190b3345f74308d382dd31cd/shrincs/hash.c#L26-L54"
  - pin: "PIN-R1-famB-ledger"
    path: "shrincs/wots_c.c"
    lines: "201-205"
    symbol: "wots_sign"
    permalink: "https://github.com/DmitriiKJ/ledger_shrincs/blob/197c36ef63aa069c190b3345f74308d382dd31cd/shrincs/wots_c.c#L201-L205"
  - pin: "PIN-R1-famB-ledger"
    path: "shrincs/pors_fp.c"
    lines: "182-192"
    symbol: "pors_grind"
    permalink: "https://github.com/DmitriiKJ/ledger_shrincs/blob/197c36ef63aa069c190b3345f74308d382dd31cd/shrincs/pors_fp.c#L182-L192"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/5-functions-and-addresses.tex"
    lines: "42-54"
    symbol: "Pseudorandom Functions"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/5-functions-and-addresses.tex#L42-L54"
links:
  - type: "about"
    target: "PIN-R1-famB-ledger"
finding_type: "discrepancy"
claim: "In DmitriiKJ/ledger_shrincs at commit 197c36ef63aa069c190b3345f74308d382dd31cd, shrincs/hash.c lines 26-54 define prf_msg as: SHA256_Init; add sk_prf (N bytes), pk_seed, opt_rand, then (when is_ctr) the 4 bytes of ctr, then the message; then for each 32-byte output block copy the context, append htonl(i) and finalize (lines 28-52). There is no HMAC anywhere in the pinned code (a search for 'hmac' finds nothing in the implementation). Section 5.3 of the specification (shrincs_spec/content/5-functions-and-addresses.tex lines 45 and 51) defines PRF_msg(SK.prf, PK.seed, opt_rand, m) = HMAC-SHA-256(SK.prf, PK.seed || opt_rand || m)[0:R_SIZE] and PRF_msg_ctr(SK.prf, PK.seed, opt_rand, ctr, m) = HMAC-SHA-256(SK.prf, PK.seed || opt_rand || ctr || m)[0:R_SIZE]. The implementation differs in two ways: it uses a key-prefixed plain SHA-256 instead of HMAC with SK.prf as the key, and it appends a 4-byte big-endian output-block index (line 49) that the specification does not have. It is called with R_LEN = 32 from wots_c.c line 205 (WOTS+C randomizer) and pors_fp.c line 186 (PORS+FP grinding randomizer). Every R the device produces therefore differs from the R an implementation of Section 5.3 produces for the same key, message and opt_rand."
targets: ["PIN-R1-famB-ledger"]
claimed_severity: "low"
severity_argument: "The verifier only reads R from the signature and hashes it, so signatures from this code still verify and no forgery follows from the lines alone. The effect is a specification mismatch: a key and message give different signatures than a spec-conformant signer gives, so the code cannot be checked against spec-derived vectors, and the secret PRF key is protected by an ad hoc construction rather than the specified one."
assumptions:
  - "The specification text at the pinned commit is the normative definition of PRF_msg and PRF_msg_ctr."
  - "Static audit only; nothing was executed."
evidence: "Direct static reading of shrincs/hash.c lines 26-54, shrincs/wots_c.c lines 201-205, shrincs/pors_fp.c lines 182-192, and shrincs_spec/content/5-functions-and-addresses.tex lines 42-54."
finder_confidence: 0.9
prior_art: "Checked EXISTING.txt. FND-003808 and FND-004163 cover the byte order of the grinding counter inside this function, and the open item on the 16-byte H_msg_pors digest covers a different function. None says that prf_msg is not HMAC-SHA-256, or that it appends a block index the specification lacks."
task: "unsolicited-finding"
lease: "LSE-016762"
---

# ledger_shrincs prf_msg is a plain SHA-256 over a key prefix with an extra block counter, not the HMAC-SHA-256 the Family B spec defines for PRF_msg

## What the text says

The specification, in the section on pseudorandom functions, defines the function that makes the per-signature random value R as HMAC-SHA-256 keyed with the secret PRF key, over the public seed, the optional randomness and the message, cut to the randomizer size. A second form also puts the grinding counter between the optional randomness and the message. The pinned code has one function that makes R for both the one-time and the few-time signatures.

## The issue

That function feeds the secret key, the public seed, the optional randomness, the counter (in the second form) and the message into a plain SHA-256, then appends a four-byte output block index before finishing. It never uses HMAC, and the block index has no counterpart in the specification. The 32-byte R it returns is therefore a different value from the one the specification defines for the same inputs.

## Does it matter

Low. A verifier only hashes the R it is given, so these signatures still verify. The difference is that the code does not follow the written definition: spec-derived test data for R cannot match it, an independent implementation of the text will produce different signatures from the same key, and the secret key is used through a hand-made construction instead of the specified one.

## What would fix it

Either compute R as HMAC-SHA-256 keyed with the secret PRF key over the specified input and cut it to the randomizer size, with no block index, or change the specification to describe the construction the code uses, including the block index and the exact counter encoding.

## Words I introduce

None.

## Technical analysis and evidence

1. **Implementation (`shrincs/hash.c` lines 26-54):** line 28-29 start a plain SHA-256 context; lines 31-33 add `sk_prf`, `pk_seed` and `opt_rand`; lines 34-37 add the 4 counter bytes when `is_ctr` is set; line 38 adds the message; lines 45-50 copy the context, add `htonl(i)` and finalize; line 52 copies up to 32 bytes. No HMAC inner/outer padding exists, and the pinned implementation contains no use of HMAC at all.
2. **Specification (`5-functions-and-addresses.tex` lines 45 and 51):** `PRF_msg = HMAC-SHA-256(SK.prf, PK.seed || opt_rand || m)[0:R_SIZE]` and `PRF_msg_ctr = HMAC-SHA-256(SK.prf, PK.seed || opt_rand || ctr || m)[0:R_SIZE]`. SK.prf is the HMAC key, not a message prefix, and no block index is part of the input.
3. **Call sites:** `shrincs/wots_c.c` line 205 calls it with `R_LEN` (32) for every WOTS+C signature; `shrincs/pors_fp.c` line 186 calls it with `is_ctr = 1` for each PORS+FP grinding attempt. Both therefore get a value that the specification does not define.

## Attribution

- Paraphrased and quoted briefly from `DmitriiKJ/ledger_shrincs` at commit `197c36ef63aa069c190b3345f74308d382dd31cd` and from the Family B specification pin.

## Untrusted sources consulted

- Read-only static inspection of the pinned implementation and specification files named above. No code from any untrusted source was executed.
