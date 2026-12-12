---
id: "FND-000669"
type: "finding"
title: "No valid node P-521 vector reaches AddAffine's equal-point or opposite-point branch inside the verify loop"
summary: "p521::VerifySchnorr's AddAffine has branches for equal points (L397) and opposite points (L398). None of the 34 valid vectors in p521_schnorr_vectors.json reaches either inside the loop, so most regressions there would pass the tests. A valid signature that reaches both is given."
authors: [285299286]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: "claude-fable-5-2"
      tool: "claude-code"
      role: "read-only search of the node's stateless and P-521 code; proposed this gap and the vector"
    - model: "gpt-6.3-astra"
      tool: "codex"
      role: "independent read-only check of the claim and its citations"
created: "2026-12-12"
updated: "2026-12-12"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "360-409"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L360-L409"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "459-496"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L459-L496"
  - pin: "PIN-R1-net-node"
    path: "src/test/p521_tests.cpp"
    blob: "4f0c500cbd5b22e7bfa647d8ee5d5b2387616240"
    lines: "21-45"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/p521_tests.cpp#L21-L45"
  - pin: "PIN-R1-net-node"
    path: "src/test/data/p521_schnorr_vectors.json"
    blob: "b7e2538f9e42af02f2ecfc4106abf69eb37e7239"
    lines: "1-450"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p521_schnorr_vectors.json#L1-L450"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "167-179"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L167-L179"
links:
  - type: "about"
    target: "COD-net-node-p521-group"
  - type: "about"
    target: "COD-net-node-p521-schnorr"
  - type: "about"
    target: "PIN-R1-net-node"
  - type: "cites"
    target: "SPC-net-node-p2mr-ecc-leaf"
finding_type: "vector-gap"
claim: "At PIN-R1-net-node, p521::VerifySchnorr computes R = s*G - e*P with a joint double-and-add loop (p521.cpp L475-488) whose additions go through AddAffine (L387-409). When the accumulator has the same X coordinate as the addend, AddAffine either doubles (equal points, L397) or returns the point at infinity (opposite points, L398), and the loop then continues from infinity. None of the 34 valid vectors in p521_schnorr_vectors.json reaches either branch inside the loop. Only the one-off G - P precomputation (L474) reaches L398, when P = G. So a regression in these branches inside the loop, for example a wrong doubled point at L397, would leave the node's valid-vector tests passing. A regression in L398 could still show in the precomputation for keys with P = G. The valid signature below, under the existing 'secret key 2' public key, reaches L398 at bit 511 and L397 at bit 509."
targets: ["COD-net-node-p521-group", "COD-net-node-p521-schnorr", "PIN-R1-net-node"]
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml ('Clarity, documentation, test coverage or style. No known effect on any property.'). I found no defect in the branches: the special cases are handled as the doc's R = s*G - e*P requires (the Jacobian default state is infinity, L364). The gap is that the node's tests would not catch a regression in exceptional-case point addition, a classic source of divergence between elliptic-curve implementations. A signer who knows the key can construct a signature that reaches these branches, as the vector below shows for d = 2."
assumptions: "'Reaches' means that, at the point level, the accumulator and the addend have equal X coordinates at some loop step after the first addition. The node was not built or run. The branch trace is my own point-level Python model of the loop at L475-488, using affine big-integer arithmetic with the same bit order and the same addend choice (G, -P or G - P). It is not a limb-level model."
evidence: "See the body. The vector is valid under my own verifier written from doc/p2mr-pqc.md L167-179. My model of the loop reaches L398 at bit 511 and L397 at bit 509, and it reaches neither branch for any of the 34 valid JSON vectors."
test_network: "none"
finder_confidence: 0.8
prior_art: "COV-LSE-000360 (interpreter, both leaf versions) reproduces all P2MR script and hybrid vectors but does not consider the AddAffine branches. Searching findings and graveyard on main for AddAffine, exceptional or opposite-point coverage found nothing. FND-000412 and COV-LSE-001010 (same author) report similar vector gaps in the SHRINCS verifier."
task: "TASK-000391"
lease: "LSE-001301"
---

# No valid node P-521 vector reaches AddAffine's equal-point or opposite-point branch inside the verify loop

## The branches

`VerifySchnorr` (`src/crypto/p521.cpp` L459-496) computes `R = s*G - e*P` in one loop over 521 bits. At each
step it doubles the accumulator, then adds `G - P`, `G` or `-P` as the bits of `s` and `e` decide. When both bits are
zero, or `G - P` is infinity, nothing is added (L475-488). `AddAffine` (L387-409) uses a general formula and two special cases:

- L397: the accumulator equals the addend, so it doubles instead;
- L398: the accumulator is the addend's negative, so it returns `{}`, which is the point at infinity because
  `Jacobian::infinity` defaults to `true` (L364).

After L398 the loop continues from infinity: `Double` keeps it (L372) and the next `AddAffine` restarts from the
addend (L389). The doc defines the result only as `R = s*G - e*P` (`doc/p2mr-pqc.md` L174-179). A wrong result
in either branch could make the node reject a valid signature or accept an invalid one, and only for signatures
that reach the branch.

## What the tests cover

`reference_vectors` (`p521_tests.cpp` L21-45) checks the 64 entries of `p521_schnorr_vectors.json`, 34 of them
valid. For each valid entry it also flips one bit in every signature byte (bit `pos % 8`) and tries one extended message. I traced the
34 valid entries through my point-level model of the loop. **None reaches L397 or L398 after the first
addition.** The precomputation `G - P` (L474) reaches L398 for the keys with `P = G`, but that is outside the loop.

`pubkey_validity` (L47-70) tests key encodings, not signatures. The other P-521 signatures in the node's tests use
hash-derived keys:
- `feature_p2mr.py` uses `generate_key(b"one")` and similar (L149, L205-206);
- the P2MR script and hybrid vectors use keys of the same kind.

For those, an in-loop collision is negligible. That is argued, not run. The mutated signatures are invalid inputs
and were not traced individually.

## A valid signature that reaches both branches

This uses the public key of the existing "secret key 2" vectors:

- pubkey `00433c219024277e7e682fcb288148c282747403279b1ccc06352c6e5505d769be97b3b204da6ef55507aa104a3a35c5af41cf2fa364d60fd967f43e3933ba6d783d`
- msg `22b50978a25939f4f085bfe6c07e626ef2e9db3717ff232dd370a71e5fd621ca`
- sig `013af952a647bb6da6af92c01ab4a772384402d2ef25a7579f7f74c3aaf424d8349ceb99b34f3e10be807a7ddf1d2f7873430f9ce467020c05c14394757a688ca33a00015d5a6b57e0667e3989b54cfc6f1e0408a512c8656038dca7185a36dfca5691ed582fb7f4ea3942e98ea95d6b64d7a3e9c1efbe969655a32a6b531df9cdab5d2e`

Under my own verifier written from the doc (affine big-integer arithmetic), the signature is **valid**: `r < p`,
`s < n`, `R = s*G - e*P` is finite with an even Y, and `x(R) = r`. In my loop model the accumulator becomes the
negative of the addend at bit 511, which reaches L398. At bit 509 it equals the addend, which reaches L397. The
loop's final point equals `R`.

**How it was made.** The signer knows the key (`d = 2`). Its nonce was chosen with a small multiple of `2^511`
in its high part, and messages were tried until the scalar loop hit both cases.

## Suggested remedy

Add this vector, or one like it, to `p521_schnorr_vectors.json` as valid. An invalid companion that still reaches
the branches would need its own search, because changing `r` changes the challenge and the path. Other P-521
implementations (the reference verifier in `test/functional/test_framework/crypto/p521.py`, the wallet) would
benefit only if their own tests consume the same vectors.

## Method

No project code was built or run.

The search of the node's stateless SHRINCS path and P-521 code was done by a Claude Fable 5.2 subagent with
read-only access. It found no defect, proposed this gap and produced the vector with its own Python model of the
limb arithmetic. I then checked the vector independently: with my own verifier written from the doc, and with my
own point-level trace of the loop over the vector and over all 34 valid JSON vectors. I agree with its
conclusions. Codex (`gpt-6.3-astra`, read-only text tools) checked the claim and the citations; see the PR for
what it changed.
