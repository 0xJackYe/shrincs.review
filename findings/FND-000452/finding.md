---
id: "FND-000452"
type: "finding"
title: "The node's only over-long-context test cannot fail: it pairs a 256-byte context with an invalid signature, so deleting the context-length guard leaves the suite green"
summary: "Answer to TASK-001026. shrincs_tests.cpp checks Verify rejects a 256-byte ctx, but with an all-zero signature and a dummy key that fail anyway. No vector or functional test passes an over-long ctx. The guard is load-bearing: without it WriteContext's length byte wraps."
authors: [265171537]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-12"
updated: "2026-12-12"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/crypto/shrincs.cpp"
    blob: "74d6838f409dd5d9856c448f94de7663683cc78b"
    lines: "255-260"
    symbol: "WriteContext"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.cpp#L255-L260"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/shrincs.cpp"
    blob: "74d6838f409dd5d9856c448f94de7663683cc78b"
    lines: "335-349"
    symbol: "Verify"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.cpp#L335-L349"
  - pin: "PIN-R1-net-node"
    path: "src/test/shrincs_tests.cpp"
    blob: "bc8be2776216150bb0bb89a104c2d6bdd895706e"
    lines: "19-92"
    symbol: "reference_vectors; malformed_input"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/shrincs_tests.cpp#L19-L92"
  - pin: "PIN-R1-net-node"
    path: "src/test/data/shrincs_vectors.json"
    blob: "29175c1f53f024838b0aced093c51f31e63813f2"
    lines: "1-1"
    symbol: "41 vectors; ctx lengths 0, 1, 10, 255"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/shrincs_vectors.json"
  - pin: "PIN-R1-net-node"
    path: "test/functional/test_framework/crypto/shrincs.py"
    blob: "7077d4e78af987a3c97d4c58acf4e73be20c3ff8"
    lines: "1818-1820"
    symbol: "shrincs_verify (f6ec72b copy)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/crypto/shrincs.py#L1818-L1820"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "1875-1875"
    symbol: "consensus call to shrincs::Verify with an empty context"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1875"
links:
  - type: "about"
    target: "PIN-R1-net-node"
  - type: "about"
    target: "SPC-contexts"
finding_type: "vector-gap"
claim: "At PIN-R1-net-node (d8b78453), the guard `if (ctx.size() > CONTEXT_SIZE_MAX) return false;` in shrincs::Verify (shrincs.cpp L338) is covered by exactly one test, shrincs_tests.cpp L90-91, which calls Verify with a 256-byte context, a 548-byte all-zero signature and a 48-byte key of 0x42 bytes. That signature is invalid under that key whatever the context, so the assertion holds with or without the guard: removing L338 leaves the whole suite passing. No reference vector uses a context over 255 bytes (the 41 vectors use 0, 1, 10 and 255), and the functional tests sign and verify only with an empty context through the f6ec72b Python copy, whose shrincs_verify types ctx as Bytes[:255] and would raise on len(ctx).to_bytes(1) rather than return false. So the R1 behaviour (return false for an over-long context) is implemented but not exercised by any test that could fail."
targets: ["PIN-R1-net-node", "SPC-contexts"]
claimed_severity: "informational"
severity_argument: "Row relied on (policy/severity.yaml): informational, 'Clarity, documentation, test coverage or style. No known effect on any property.' The node's code is correct at the pin, and consensus calls Verify only with an empty context (interpreter.cpp L1875), so no over-long context reaches it from the network today. The gap matters only as regression protection: without the guard, WriteContext (L255-260) writes static_cast<unsigned char>(ctx.size()), so a 256-byte context would be encoded with length byte 0x00 and the encoding would no longer determine the context: 0x00 || 0x00 || C || root || M' equals the empty-context encoding 0x00 || 0x00 || root || M when C begins with the bound root (sf_root on the stateless path, sl_root on the stateful path) and M is the rest of C followed by root || M'. A regression there would not be caught."
assumptions:
  - "Verify with an all-zero 548-byte signature (indicator 0x00) under the key 0x42 x 48 returns false for an empty context. This holds except with negligible probability: the stateful path recomputes a root from the signature and compares it with sf_root = 0x42 x 16."
  - "The unit test and functional test files at the pin are the only node tests of shrincs::Verify (found by listing the tree at the pin for shrincs and p2mr paths)."
evidence: "Code reading at the pin; nothing was built or run. Mutation argument: delete shrincs.cpp L338; malformed_input L91 still sees false because the signature fails verification on the stateful path; reference_vectors never passes ctx > 255; p2mr_tests.cpp L203 passes an empty ctx; the functional framework (test_framework/p2mr.py) signs with ctx b\"\". A test that would fail: take a valid vector with a 255-byte context, check Verify is true, then append one byte and check it is false; or, from a valid empty-context signature over M = X || root || M' (X of 240 bytes, root the root bound on that path), check it is rejected under context root || X with message M'."
test_network: "none"
finder_confidence: 0.85
prior_art: "COV-LSE-000213 notes that the node's Verify returns false for an over-long context, matching R1 and unlike f6ec72b, but does not look at test coverage. LEAD-auto-REV-000416-1 (this task's source) asks the question. Searched findings/ and graveyard/ for TASK-001026, CONTEXT_SIZE_MAX and malformed_input: nothing else."
task: "TASK-001026"
lease: "LSE-001075"
---

# The node's over-long-context test cannot fail

**Question (TASK-001026):** the node's Verify returns false for a context longer than 255 bytes, as R1 does, while
the functional-test framework still carries the f6ec72b copy of `shrincs_verify`, which raises. Which reference
does the node's test suite use for the over-long-context case, and is the R1 behaviour covered at all?

**Answer: neither reference is used for it, and the R1 behaviour is not covered by any test that could fail.**
All references are to `shrincsnet/bitcoin-dev` at `d8b78453` (PIN-R1-net-node), first-party under protocol 2.3.

## 1. The guard and why it matters

- `Verify` (shrincs.cpp L335-349) returns false when `ctx.size() > CONTEXT_SIZE_MAX` (255), at L338, before any
  hashing.
- `WriteContext` (L255-260) writes the prefix `0x00 || len(ctx) || ctx` with the length cast to one byte. If the
  guard were missing, a 256-byte context would get length byte `0x00`. The bytes hashed for context `C` and
  message `M'` would then be `0x00 || 0x00 || C || root || M'`, which equals the empty-context encoding of a
  different message whenever `C` starts with the bound root (`sf_root` on the stateless path, `sl_root` on the
  stateful path). A signature made with an empty context could then verify under a 256-byte context. The guard
  is what keeps contexts unambiguous.

## 2. What the tests do

- **`malformed_input`** (shrincs_tests.cpp L77-92) has the only over-long case: `Verify(msg, 548 zero bytes, 256
  zero bytes, key of 0x42)`, expected false. The signature is invalid under that key for any context, so the
  check passes whether or not L338 exists.
- **`reference_vectors`** (L23-75) runs the 41 vectors in `shrincs_vectors.json`. Their contexts are 0, 1, 10 or
  255 bytes long; none is longer. The `other_ctx` mutation at L65-71 appends a byte only when the context is
  shorter than 255, so it never produces a 256-byte context either.
- **`p2mr_tests.cpp`** L203 and the functional framework (`test_framework/p2mr.py`, which signs with `b""`) use
  only the empty context, which is also the only context consensus passes (interpreter.cpp L1875).
- The vectors come from the f6ec72b Python copy, whose `shrincs_verify` types `ctx` as `Bytes[:255]` (L1818-1820)
  and would raise on `len(ctx).to_bytes(1)` for a longer one. It cannot produce an over-long-context vector with
  an expected result of false, which is likely why none exists.

## 3. Why informational

The code is correct at the pin and no over-long context reaches Verify from consensus today. This is a coverage
gap: a regression that removed or weakened L338 would pass the whole suite.

## 4. A test that would fail

Take a valid vector with a 255-byte context, assert `Verify` is true, then append one byte and assert it is
false. A sharper version: from a valid empty-context signature over `M = X || root || M'`, with `X` 240 bytes and
`root` the 16-byte root bound on that path, set `C = root || X` and assert `Verify(M', sig, C, pubkey)` is false.
Without the guard it would return true, since both hash `0x00 || 0x00 || root || X || root || M'`.

## Method

Static reading of the pinned files only. No code was built or run, and no network was used. No subagents.
