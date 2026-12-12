---
id: "COD-bip-vectors-signatures"
type: "code-location"
title: "Official valid-signature vectors: six signing cases, each verified before writing"
summary: "Six fixed cases sign 'hello' with an empty context and no opt_rand: UXMSS depth 6 leaves 1 and 3, BXMSS depth 5 leaf 23, one stateless signature, and UXMSS depth 255 at the 65th and 255th leaves. Each is checked with shrincs_verify before it is written to vectors/signatures_valid.csv."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip-vectors"
    path: "tools/gen_test_vectors.py"
    blob: "2dfbbec79496aa958a73889410961f10d1c263a5"
    lines: "55-201"
    symbol: "SignVectorInput, SIGNATURES_VALID_TEST_VEC_INPUTS, generate_signatures_valid_test_vectors"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/tools/gen_test_vectors.py#L55-L201"
links:
  - type: "part-of"
    target: "IMP-bip-impl"
  - type: "implements"
    target: "SPC-shrincs-algorithms"
  - type: "depends-on"
    target: "COD-bip-vectors-fingerprints"
license: "MIT"
---

# Official valid-signature vectors: six signing cases, each verified before writing

**Cases (L71-167).** Each carries a literal secret key and a state counter.

| Case | Counter |
|:--|:--|
| UXMSS depth 6, first leaf | 0 |
| UXMSS depth 6, third leaf | 2 |
| BXMSS depth 5, 23rd leaf | 22 |
| Stateless | none |
| UXMSS depth 255, 65th leaf (index 1 at depth 65, beyond `FXMSS_INDEX_BITS`) | 64 |
| UXMSS depth 255, 255th leaf | 254 |

**Every case** signs the message `hello` with an empty context and no `opt_rand`, so the stateless signature uses the
deterministic randomizer.

**Self-check (L169-188).** Each signature is verified with `shrincs_verify` against the public key derived from the
secret key, and the generator stops on any failure.

**Output (L196-201).** `vectors/signatures_valid.csv` with columns `seckey`, `pubkey`, `message`, `ctx`, `opt_rand`,
`state_ctr`, `signature`. An empty field means `None`.

**Coverage notes.** Non-empty contexts and randomized stateless signing are not exercised; FND-000154 records this.
There are no invalid-signature vectors.
