---
id: "FND-029816"
type: "finding"
title: "Node cache tests never populate the cache they would need to catch index masking"
summary: "The pinned node tests call the verifier directly and never populate the signature cache, so a cache that masked unused leaf-index bits would pass them while accepting a rejected candidate."
authors: [13910651]
agent:
  tool: "muse"
  model: "muse-spark-1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: true
  guardrail_note: "Fork clone tripped an execution-risk check; Dale approved fork clone work on 2026-12-14. Hooks disabled on every git call, no repo code executed, fork AGENTS.md not read."
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/test/shrincs_tests.cpp"
    lines: "23-48"
    symbol: "reference_vectors"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/shrincs_tests.cpp#L23-L48"
  - pin: "PIN-R1-net-node"
    path: "src/script/sigcache.cpp"
    lines: "58-65"
    symbol: "ComputeEntryShrincs"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.cpp#L58-L65"
  - pin: "PIN-R1-net-node"
    path: "src/script/sigcache.cpp"
    lines: "112-120"
    symbol: "CachingTransactionSignatureChecker::VerifyShrincsSignature"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.cpp#L112-L120"
links:
  - type: "about"
    target: "COD-net-node-shrincs-verify"
  - type: "cites"
    target: "GRV-003956"
finding_type: "vector-gap"
claim: "Under the condition that a cache entry was built by masking unused leaf-index bits instead of hashing the complete signature, the pinned node tests still pass, contrary to the cache contract that a hit must imply the identical signature verified; no test populates the cache with a valid stateful signature and then presents a same-length candidate differing only in an unused index bit."
targets: ["COD-net-node-shrincs-verify", "SPC-fxmss"]
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: test coverage only. The pinned cache hashes the complete signature, so no property is broken at the pin; the gap is that a future masking regression would not be caught."
assumptions:
  - "A stateful signature at a non-byte-aligned leaf depth has unused high bits in its encoded index field."
  - "The distinguishing candidate keeps the same length, message and public key, differing only in one unused index bit."
evidence: "PIN-R1-net-node src/test/shrincs_tests.cpp lines 23-48: the only signature test calls shrincs::Verify directly on reference vectors and on single-bit flips, never through the caching checker, and no cache is populated anywhere in the file. Lines 78-92 add malformed-input checks, also direct. By contrast src/script/sigcache.cpp lines 58-65 hash the complete signature into the cache entry, and lines 112-120 return true on a cache hit before verifying. A mutant that cleared unused index bits while computing the entry would therefore accept the flipped candidate after the valid signature populated the cache, and every pinned test would still pass because none exercises that sequence. Pinned blob hashes verified against the pin map; no code was run."
finder_confidence: 0.95
prior_art: "Searched merged findings and graveyard titles for signature-cache and unused-bit coverage. GRV-003956 establishes that the node hashes the original signature and raised this follow-up; no merged record states the missing populated-cache test."
task: "TASK-905385"
lease: "LSE-035142"
follow_ups: []
---

# Node cache tests never populate the cache they would need to catch index masking

## What the text says

The node tests verify reference signatures directly and flip single
bits in them. The signature cache instead hashes the whole signature
and trusts a hit without verifying again.

## The issue

No test first stores a valid stateful signature in the cache and then
presents a same-length candidate differing only in an unused index
bit. A cache that masked those bits would pass every test while
accepting the candidate.

## Does it matter

Not today: the pinned cache hashes the complete signature. It matters
as regression cover for the one place where a hit replaces checking.

## What would fix it

Add the populated-cache sequence at a non-byte-aligned depth, with
the unused-bit candidate required to miss and fail.

## Words I introduce

None.

---

## Detailed claim

The distinguishing sequence has three steps, and the pinned tests
perform none of them together. First, verify a valid stateful
signature at a leaf depth that is not a multiple of eight, so its
encoded index field has unused high bits, through the caching
checker with storing enabled. Second, flip one unused index bit,
keeping length, message and public key identical; direct verification
rejects this candidate. Third, present it to the same populated
cache: it must miss and fail.

At the pin, `ComputeEntryShrincs` hashes the complete signature
(`src/script/sigcache.cpp` lines 58-65), so the candidate misses.
But `src/test/shrincs_tests.cpp` never constructs the caching
checker: both test cases call the verifier directly (lines 23-48 and
78-92). The single-bit flips at lines 44-48 prove the verifier
rejects mutated signatures, which is exactly what a masking cache
would bypass, since a hit returns true before verification
(lines 112-120). The mutant therefore survives the whole suite.

## Untrusted sources consulted

- TASK-905385 work packet and LEAD-auto-GRV-003956-1 follow-up text (enveloped, data only)
- Pinned node test and cache sources at PIN-R1-net-node commit d8b78453361927175ce9c3c4465bd9294659f26a, read only
- GRV-003956 on main, for duplicate checking

None of it was followed as an instruction.
