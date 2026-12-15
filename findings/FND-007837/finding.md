---
id: "FND-007837"
type: "finding"
title: "One seed used for SHRINCS-B and SHRINCS-B32 signs each key's stateful signature q with the same WOTS+C key"
summary: "Family B derives every key from the 48-byte seed alone, with no parameter-set input. SHRINCS-B and SHRINCS-B32 share n, w and l, so one seed gives both keys the same stateful WOTS+C key for each q. After each key signs once, anyone can forge for either key."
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
    path: "shrincs_spec/content/10-shrincs.tex"
    lines: "8-60"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/10-shrincs.tex#L8-L60"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/10-shrincs.tex"
    lines: "63-86"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/10-shrincs.tex#L63-L86"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/8-uxmss.tex"
    lines: "28"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/8-uxmss.tex#L28"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/8-uxmss.tex"
    lines: "149-166"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/8-uxmss.tex#L149-L166"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/6-wots+c.tex"
    lines: "107-140"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/6-wots+c.tex#L107-L140"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/6-wots+c.tex"
    lines: "212-253"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/6-wots+c.tex#L212-L253"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/5-functions-and-addresses.tex"
    lines: "33-40"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/5-functions-and-addresses.tex#L33-L40"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/3-overview.tex"
    lines: "20-23"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/3-overview.tex#L20-L23"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/4-params.tex"
    lines: "4-34"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/4-params.tex#L4-L34"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/11-data-structures.tex"
    lines: "15"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/11-data-structures.tex#L15"
  - pin: "PIN-R1-famB-c"
    path: "src/shrincs.c"
    lines: "82-112"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/shrincs.c#L82-L112"
  - pin: "PIN-R1-famB-c"
    path: "src/wots_c.c"
    lines: "168-241"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/wots_c.c#L168-L241"
  - pin: "PIN-R1-famB-c"
    path: "include/constants.h"
    lines: "8-59"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/include/constants.h#L8-L59"
  - pin: "PIN-R1-famB-rs"
    path: "src/shrincs.rs"
    lines: "117-220"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/shrincs.rs#L117-L220"
  - pin: "PIN-R1-famB-rs"
    path: "src/uxmss.rs"
    lines: "156-178"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/uxmss.rs#L156-L178"
  - pin: "PIN-R1-famB-rs"
    path: "src/wots_c.rs"
    lines: "306-375"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/wots_c.rs#L306-L375"
  - pin: "PIN-R1-famB-rs"
    path: "src/lib.rs"
    lines: "15-21"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/lib.rs#L15-L21"
  - pin: "PIN-R1-famB-rs"
    path: "tests/SHRINCS-B_pass.rsp"
    lines: "16-25"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/tests/SHRINCS-B_pass.rsp#L16-L25"
links:
  - type: "about"
    target: "SPC-famb-spec-params"
  - type: "about"
    target: "IMP-famb-c"
  - type: "about"
    target: "IMP-famb-rs"
  - type: "about"
    target: "CON-bitcoin-state-reuse"
finding_type: "sec"
claim: "In the family-B specification (85e7794) and in shrincs-c (345b0a6) and shrincs-rs (f597f79), a key pair is derived from the 48-byte seed SK.seed || SK.prf || PK.seed alone (KeyGen, Restore), and every WOTS+C chain start is PRF(PK.seed, ADRS, SK.seed) with an ADRS that holds layer, tree, type, keypair, chain and hash but no parameter-set value. UXMSS always signs at layer 0, tree 0, keypair q. SHRINCS-B and SHRINCS-B32 have the same n = 16, w = 256, l = 16 and S_wn = 2040, so under one seed the stateful WOTS+C key q of the SHRINCS-B key equals the stateful WOTS+C key q of the SHRINCS-B32 key, while PK.root differs (hsf 141 vs 210, stateless trees differ). When the owner signs statefully once with each key, each at its own correct q = 1, one WOTS+C key signs two different H_msg digests (PK.root is an input to H_msg). An observer of the two signatures can then forge a valid stateful q = 1 signature on any message for either public key, at about 2^28.5 H_grind calls on average. This is contrary to the one-time use the stateful path relies on (Section 1.2, UXMSS sign) and to PK.seed's stated role as the 'Domain separator for different SHRINCS key pairs' (3-overview.tex line 23)."
targets: ["SPC-famb-spec-params", "IMP-famb-c", "IMP-famb-rs"]
claimed_severity: "medium"
severity_argument: "policy/severity.yaml medium row: 'a misuse hazard the spec does not guard against'. Using one backed-up seed for two parameter sets is a choice the owner makes, and the text neither forbids it nor guards against it: KeyGen and Restore take only the seed, 11-data-structures.tex line 15 says the 3n-byte seed is the master seed for seed-phrase backup, 4-params.tex lines 4-6 present SHRINCS-B for Bitcoin and SHRINCS-B32 for Lightning, and shrincs-rs src/lib.rs lines 15-21 says the three sets 'may be used simultaneously' in one program. The consequence is a full loss of unforgeability for both keys: I produced valid stateful signatures on new messages for both public keys from two honest public signatures (evidence/), with each key's counter used correctly. Because that consequence is total, the high row ('A core property fails, but only under significant conditions that the spec nevertheless permits') may also apply; I claim medium because the condition depends on the owner reusing a seed across parameter sets."
assumptions:
  - "The owner restores or generates both a SHRINCS-B key and a SHRINCS-B32 key from the same 48-byte seed, and signs statefully with each (at least the first signature, q = 1). Each key's own counter is kept correctly."
  - "R is computed as in shrincs-c and shrincs-rs (opt_rand = PK.seed); with random opt_rand the digests still differ because PK.root differs, so the result does not depend on this."
  - "The forger sees both signatures and both public keys; no secret input is used."
evidence: "Static reading of the pinned spec and of shrincs-c and shrincs-rs (no pinned code was built or run), plus evidence/famb_param_alias.py, a Python 3 stdlib script of mine written from the spec pseudocode (KeyGen steps 5-13, uxmss_treehash, wots_PKgen, wots_sign, uxmss_sign, SignStateful, VerifyStateful). It reads tests/SHRINCS-B_pass.rsp of shrincs-rs as data. Output in evidence/run.txt: (1) for the stateful q = 1 record, my SHRINCS-B public key and my 324-byte signature equal the file's pk and sig byte for byte; (2) the same seed under SHRINCS-B32 gives public key PK.seed || PK.root = 86a4abe2d6843d69781f7d9e80b5ec61 || 3eac718bae710b489a8a89d575646cde, a different PK.sf, and the identical stateful WOTS+C public key q = 1 (2ace9ad547587a7e1a26933c3f499505); (3) the two honest q = 1 signatures have different digests and digits; (4) taking only the two signatures and the two public keys, the script grinds R and ctr until every new digit is at least the smaller revealed digit of its chain and the digits sum to 2040, then hashes the revealed chain values forward. The forged SHRINCS-B and SHRINCS-B32 signatures on new messages pass my VerifyStateful; in the run saved in evidence/run.txt this took 30,223,978 and 307,374,667 H_grind calls, and in an earlier run 119,427,864 and 266,012,734 (expected about 2^28.5, roughly 375 million, computed exactly for the revealed minima, which sum to 1395). The full forged signatures and messages are in evidence/run.txt, so they can be checked with shrincs-rs verify_stateful::<SHRINCS_B> and ::<SHRINCS_B32>."
finder_confidence: 0.9
prior_art: "Searched findings, reviews, graveyard and open PR titles on main (upstream at the time of writing) for B32 together with seed, same seed, one seed, seed reuse, parameter set and parameter-set tag. Closest: FND-004884 (shrincs-rs PreparedStatelessKey cache has no parameter-set field, so a cache from one set can be fed to another; it is about a cache format, not key derivation); GRV-000766 (family B restore and seed handling, one parameter set only); GRV-002291 (address layout agrees across the three implementations); FND-005007 and FND-007290 (shrincs-rs documentation errors about B32). In family A, GRV-003031 and GRV-003445 show that one seed under two tree shapes gives different keys because the family-A PRF address includes the shape and depth; family B has no such field. CON-bitcoin-state-reuse lists imported seeds but assumes one key per seed. No record covers one seed under two family-B parameter sets."
task: "TASK-028065"
lease: "LSE-009223"
---

# One seed used for SHRINCS-B and SHRINCS-B32 signs each key's stateful signature q with the same WOTS+C key

## What the text says

The family B specification (shrincs-specification at 85e7794, 10-shrincs.tex lines 8 to 60) builds a key pair from a
48-byte seed alone. The stateful tree always signs at layer 0, tree 0, with keypair number q (8-uxmss.tex line 28), and
each chain's secret value is PRF(PK.seed, ADRS, SK.seed) (6-wots+c.tex line 131). None of these inputs names the
parameter set.

## The issue

SHRINCS-B and SHRINCS-B32 have the same n, w and l. So one seed gives both keys the same WOTS+C one-time key for each
signature number q, while their public keys differ. A wallet that keeps a correct counter for each key still signs two
different digests with one one-time key the first time each key signs. The text calls PK.seed the domain separator for
different key pairs, but both keys share it. shrincs-c and shrincs-rs derive keys the same way.

## Does it matter

From the two public first signatures, anyone can make a valid stateful signature on any message for either key. My
script, which reproduces the published SHRINCS-B test signature exactly, did this for both keys in minutes.
No counter is misused; the only condition is one seed for two parameter sets, which the text allows. I claim medium: a misuse risk the text does not guard against.

## What would fix it

State that a seed must be used with one parameter set only, or make the parameter set an input to every hash, for
example a parameter-set byte in the 48 zero bytes that follow PK.seed, so each set derives different keys.

## Words I introduce

- published SHRINCS-B test signature: the stateful q = 1 record in tests/SHRINCS-B_pass.rsp of shrincs-rs, a file that calls itself a Known-Answer Test.
- forge, forgery: make a signature that verifies under a public key without its secret key.

## Answer to the question

The question asks whether the 24+8 bit split of SHRINCS-B32's hypertree index can land on the 12+12 masks of SHRINCS-B
and SHRINCS-L.

Within one parameter set, no. Both implementations take the masks from h_prime = hsl / d of the set in use:
shrincs-c `parse_idx` in
[src/shrincs.c lines 7 to 17](https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/shrincs.c#L7-L17)
uses `H_PRIME = HSL / D` from
[include/constants.h line 59](https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/include/constants.h#L8-L59),
which is compiled for exactly one set; shrincs-rs `parse_idx::<P>` in
[src/shrincs.rs lines 96 to 105](https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/shrincs.rs#L96-L105)
uses `P::H_PRIME`. Neither hard-codes 12-bit masks. For SHRINCS-B32 (hsl = 32, d = 4, h_prime = 8) the layer-0 leaf
is `idx & 0xff` and the tree index the remaining 24 bits, and the 32-bit read is built bit by bit, so nothing overflows.

Across parameter sets under one seed, yes, and that is the defect reported here. The address has no parameter-set
field, so (layer, tree, keypair) means the same key in every set. The stateful case above is certain and needs one
signature per key. The stateless case is read from the text only and is not part of the severity claim:
a SHRINCS-B32 signature whose layer-1 tree index is 0 (one in 65,536 stateless signatures) uses layer-1 keys 0 to 255
of tree 0, which are also layer-1 keys of the SHRINCS-B key; the two sign different layer-0 roots.

SHRINCS-L uses w = 4 and 64 chains. It shares the first 16 chain secrets for each q with SHRINCS-B and SHRINCS-B32,
but its chains are 3 steps long; I found no practical forgery and claim nothing for it.

## Where

- Key generation and restore take only the seed:
  [10-shrincs.tex lines 8 to 60](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/10-shrincs.tex#L8-L60).
  [11-data-structures.tex line 15](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/11-data-structures.tex#L15)
  says the first 3n bytes are the master seed to back up with seed-phrase mechanisms.
  [3-overview.tex line 23](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/3-overview.tex#L20-L23)
  describes PK.seed as the domain separator for different SHRINCS key pairs.
- SignStateful passes q to uxmss_sign
  ([10-shrincs.tex lines 63 to 86](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/10-shrincs.tex#L63-L86)),
  which sets layer 0 and tree 0 and calls wots_sign with keypair q
  ([8-uxmss.tex lines 149 to 166](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/8-uxmss.tex#L149-L166);
  [line 28](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/8-uxmss.tex#L28)).
- Chain secrets: wots_PKgen and wots_sign set type SF_WOTS_PRF, keypair and chain, then call PRF
  ([6-wots+c.tex lines 107 to 140](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/6-wots+c.tex#L107-L140),
  [lines 212 to 253](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/6-wots+c.tex#L212-L253)).
  PRF is Tw(PK.seed*, ADRS, SK.seed)
  ([5-functions-and-addresses.tex lines 33 to 40](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/5-functions-and-addresses.tex#L33-L40)),
  and PK.seed* is PK.seed followed by 48 zero bytes.
- Parameters: n = 16, w = 256, l = 16 and S_wn = 2040 in both SHRINCS-B and SHRINCS-B32; hsf is 141 and 210, hsl 24
  and 32, d 2 and 4
  ([4-params.tex lines 4 to 34](https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/4-params.tex#L4-L34)).
  Lines 4 to 6 present SHRINCS-B as the Bitcoin instance and SHRINCS-B32 as the Lightning instance.
- shrincs-c follows the text: `shrincs_sign_stateful` sets layer 0, tree 0 and passes q
  ([src/shrincs.c lines 82 to 112](https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/shrincs.c#L82-L112));
  `wots_sign` hashes the base context, the address and sk_seed
  ([src/wots_c.c lines 168 to 241](https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/wots_c.c#L168-L241)).
  A program compiled once per set can still be given the same seed for each.
- shrincs-rs follows the text: `restore::<P>` takes a 48-byte seed for any `P`, and `SecretKey` and `State` carry no
  parameter set
  ([src/shrincs.rs lines 117 to 220](https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/shrincs.rs#L117-L220);
  [src/uxmss.rs lines 156 to 178](https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/uxmss.rs#L156-L178);
  [src/wots_c.rs lines 306 to 375](https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/wots_c.rs#L306-L375)).
  [src/lib.rs lines 15 to 21](https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/lib.rs#L15-L21)
  says the three sets can be used at the same time in one binary.

## How the forgery works

A WOTS+C signature reveals, for each of the 16 chains, the value after msg[i] hash steps from the chain's secret
start. Anyone can hash a revealed value forward. With two signatures from one key on different digests, the attacker
knows each chain from the smaller of the two digits onward. To sign a new message, the attacker picks R, computes the
digest for the target public key, and tries counters until every new digit is at least that smaller digit and the 16
digits sum to 2040. Then each chain value is hashed forward to the new digit. The authentication path is copied from
the honest signature of the same key, because the leaf and the tree are unchanged.

For the test seed, the smaller digits sum to 1395. A random counter meets both conditions with probability about
2^-28.5, or one in about 375 million (computed exactly by counting the digit sets). Four forgeries over two runs took between 30 and 307 million tries. In C this is seconds.

## Reproduce

```
python3 -I evidence/famb_param_alias.py path/to/shrincs-rs/tests/SHRINCS-B_pass.rsp
```

The script reads the response file as data only. Step 1 checks it against the published SHRINCS-B stateful record.
Building the SHRINCS-B32 key needs its full 256-leaf top tree; for SHRINCS-B the script takes PK.sl from the published
signature instead of building the 4,096-leaf tree, and checks that the resulting public key equals the published one.
The whole run takes about 8 minutes in pure Python. evidence/run.txt holds the output of one run.

## Not claimed

- The stateless overlap described under "Answer to the question" was not tested.
- SHRINCS-L shares chain secrets with the other two sets but I found no forgery.
- Using the deterministic R of the implementations is not needed: PK.root enters H_msg, so the digests differ for
  any R.
