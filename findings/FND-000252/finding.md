---
id: "FND-000252"
type: "finding"
finding_type: "discrepancy"
task: "TASK-000665"
lease: "LSE-000677"
title: "chialisp-shrincs hashes 4 zero bytes before the H_grind counter where R1 has 8, so it rejects every R1 stateful signature"
claim: "Given any stateful SHRINCS signature produced under R1 (or R0) over a 32-byte message with an empty context (the only inputs the port accepts), the chialisp-shrincs verifier pinned as PIN-R1-impl-chialisp computes H_grind with 4 zero bytes between the digest and the counter, where R1 SHRINCS.md specifies 8. Its WOTS+C index vector then differs from R1's, the constant-sum check fails (or, failing that, the recomputed root differs), and the program raises. So it rejects all R1 stateful signatures, contrary to R1 shrincs_verify, which accepts them. Its stateless path is unaffected (confirmed by execution on 6 stateless vectors)."
targets: ["SPC-h-grind", "COD-chialisp-stateful", "IMP-impl-chialisp"]
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-chialisp"
    path: "verify.clsp"
    lines: "65-69"
    permalink: "https://github.com/bramcohen/chialisp-shrincs/blob/285fd6f38ae30e5a55eb55da69b470e6db193ba8/verify.clsp#L65-L69"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1011-1016"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1011-L1016"
  - pin: "PIN-R1-bip-vectors"
    path: "vectors/signatures_valid.csv"
    blob: "d63891b6bbc7076b8e7b2b7e8c8e6a8ed346d45f1b2f77c2d37f49a9e21c364a"
  - pin: "PIN-R1-net-node"
    path: "src/test/data/shrincs_vectors.json"
    blob: "29175c1f53f024838b0aced093c51f31e63813f2"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/shrincs_vectors.json"
links:
  - type: "about"
    target: "SPC-h-grind"
  - type: "about"
    target: "COD-chialisp-stateful"
  - type: "about"
    target: "IMP-impl-chialisp"
claimed_severity: "low"
severity_argument: "policy/severity.yaml, row low: a deviation with no plausible path to a broken property. The effect is non-interoperability, not acceptance: the verifier fails closed on valid R1 stateful signatures and accepts no signature an R1 verifier would reject unless the holder of the secret key deliberately grinds under the old rule. It is total on the stateful path rather than an edge case, but it has no security effect. The pin is Tier-3, verify only, and is not part of any Bitcoin deployment."
assumptions:
  - "That the padding is the only stateful difference was first read from the code and then confirmed by execution for the 16 node vectors: a copy of the program with only that atom widened to 8 bytes accepts all of them. It is not proven for every possible input."
  - "The port accepts only a 32-byte message and an empty context (verify.clsp L116; IMP-impl-chialisp). These are its own design limits, not part of this claim, and the evidence is chosen to fall inside them."
evidence: "(1) Execution: evidence/clvm-run-README.txt and clvm-run-output.txt. The pinned verify.clsp, compiled with chialisp 0.7.0 and run with brun in a container with no network, accepts all 15 stateful and 3 stateless vectors of its own vectors.json (positive control) and rejects (clvm raise) all 16 valid stateful node vectors with a 32-byte message and empty context. A local copy differing only in the H_grind padding atom (4 to 8 zero bytes) does the reverse: it accepts all 16 node vectors and rejects the 15 own stateful vectors. All 6 stateless vectors (3 own, 3 node) are accepted by both, at identical cost. (2) Independent recomputation: evidence/run-output.txt from evidence/sf_verify_pad.py, my own stdlib-only verifier written from R1 SHRINCS.md, with the H_grind padding as a parameter. (A) Inside the port's input domain: all 16 valid stateful rows of the SHRINCSNET node's src/test/data/shrincs_vectors.json at d8b78453 that have a 32-byte message and an empty context (depths 1 to 70, unbalanced and balanced). The script accepts all 16 with zeros(8), and all 16 fail the constant-sum check with zeros(4). The node implements f6ec72b, whose stateful hashing equals R1's (TASK-000388 pass), and the R1 script accepting these rows confirms it. (B) The official R1 vectors/signatures_valid.csv (sha256 d63891b6…, equal to the PIN-R1-bip-vectors fingerprint, from a byte-identical copy in AppliedPQC/shrincs-rs at e4b37e8c): all five stateful rows are accepted with zeros(8) and fail with zeros(4), at depths 1, 3, 5, 65 and 255. Their message is the 5-byte 'hello', so the port would reject them earlier, on message length; they show the effect on R1-generated signatures, not on the port's input domain. Spec history: H_grind has zeros(4) at a5891ec5 (SHRINCS.md L935) and zeros(8) at f6ec72b (L985), at R0 5a6878a (L989) and at R1 4a01ad5 (L1012)."
finder_confidence: 0.97
prior_art: "Searched findings/, graveyard/, leads, reviews and graph/ for chialisp, H_grind and the padding width. IMP-impl-chialisp and PIN-R1-impl-chialisp record that the port targets BIP window a5891ec5, and its own README says the draft is evolving and that updating means regenerating vectors. Its vector generator loads the upstream reference at a5891ec5, so its own vectors use the same old rule. No record states what that window means for R1 signatures or names this byte. COD-chialisp-stateful describes the branch structurally and says correctness is not reviewed. COV-LSE-000022 and COV-LSE-000023 read other verifiers, not this one."
authors: [5726810]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
summary: "chialisp-shrincs (Tier-3, draft a5891ec5) puts 4 zero bytes before the H_grind counter; R0/R1 put 8. Run offline, it rejects all 16 valid 32-byte-message node stateful vectors; a copy with 8 bytes accepts them all. Its stateless path accepts R1 signatures."
license: "MIT"
---

# chialisp-shrincs rejects every R1 stateful signature: H_grind padding is 4 bytes, not 8

## Claim

The pinned CLVM verifier computes the WOTS+C grinding hash with **4** zero bytes between the 32-byte digest and
the 16-bit counter (`verify.clsp` L67-68). R1 `H_grind` (SHRINCS.md L1012) has **8**. The hash input differs, so
the 32 index digits differ. For an R1 signature their sum is almost never 240, so the program raises at the
constant-sum test (L69). In the rare case the sum is 240, the chains and the root differ instead. Either way, every
R1 stateful signature inside the port's own input domain (a 32-byte message, empty context) is rejected.

## How it was found

I found it on 2026-12-12 while researching the question of `TASK-000665` (do stateless implementations slice the
digest as R1 does?), before I held a lease on that task. Reading `chialisp-shrincs` for its stateless digest split,
I also read its stateful branch, and the difference is there, outside that question. I now hold lease `LSE-000677`
on `TASK-000665` and file this as its own finding under that lease (protocol 6.1). No test network was used
(`test_network: none`): all execution was offline, in a container.

## Cause: a spec change after the port's draft

The port names upstream draft `a5891ec5` (2026-09-27), and its vector generator loads the reference at that
commit. At `a5891ec5`, `H_grind` had `zeros(4)`. By `f6ec72b` (2026-12-07) it had `zeros(8)`, and R0 and R1 kept
that. The port is faithful to its own draft and to its own vectors. The difference comes from the spec changing
underneath it, not from a porting error.

## Evidence

- **Execution** (`evidence/clvm-run-README.txt`, `clvm-run-output.txt`, `clvm_runner.py`). I compiled the pinned
  `verify.clsp` with chialisp 0.7.0 and ran it with `brun` in a container with no network, an unprivileged user,
  no capabilities and a read-only filesystem. It ran against two programs, the original and a local copy that
  differs only in widening the padding atom on L68 to 8 zero bytes:

  | | Original (4 bytes) | Copy (8 bytes) |
  |:--|:--:|:--:|
  | Port's own stateful vectors (15) | accept 15/15 | reject 15/15 |
  | Node stateful vectors, 32-byte message, empty ctx (16) | **reject 16/16** | **accept 16/16** |
  | Stateless vectors (3 own, 3 node) | accept 6/6 | accept 6/6 |

  The port's own vectors are the positive control: they show that the toolchain and argument encoding work.
  The swap shows that, for these inputs, the padding is the only thing that stops the port from accepting R1
  stateful signatures.
- `evidence/sf_verify_pad.py`: an independent stateful verifier I wrote from R1 (ADRS, `H_msg_sf`, `H_grind`,
  WOTS+C chains, `T_sf`, FXMSS path), Python standard library only. The grinding padding is its one parameter.
- `evidence/run-output.txt`, part A: the port accepts only a 32-byte message and an empty context, so the main
  evidence stays inside that domain. I used all 16 valid stateful rows of the SHRINCSNET node's
  `shrincs_vectors.json` that meet both conditions: depths 1 to 70, unbalanced and balanced shapes, and lengths
  548 to 1659. All 16 verify with `zeros(8)` and all 16 fail the constant-sum check with `zeros(4)`.
- `evidence/run-output.txt`, part B: the official R1 `signatures_valid.csv` (fingerprint `d63891b6…`). All five
  stateful rows verify with `zeros(8)` and fail with `zeros(4)`, at depths 1, 3, 5, 65 and 255, covering both
  extreme lengths (548 and 4619) and both index widths. These rows sign the 5-byte message `hello`, which the
  port would reject on length before reaching `H_grind`. They show the effect on signatures generated by the R1
  reference, not on the port's input domain.
- I read the rest of the stateful branch against R1 and found no other difference: index width and bound, exact
  length, `H_msg_sf` with the empty-context prefix, chain and public-key addresses, the FXMSS path with parent
  `(height + 1, index >> 1)`, and the zero payload.

## Scope

- **The stateless path is not affected.** Both programs accept all 6 stateless vectors at identical cost.
  By reading, the stateless branch matches R1, including the digest split. This was checked under `TASK-000665`, and the same pass found that `shrincs-rs`, the SHRINCSNET node and
  the SHRINCSNET wallet crate split it the same way.
- **The other independent verifiers read so far use 8 bytes.** These are the SHRINCSNET node (`shrincs.cpp`
  `Grind`), the wallet crate (`hash.rs` `h_grind`) and `shrincs-rs` (`hash.rs` `h_grind`). The chialisp port is
  the only one of the four with 4.
- **Consequence.** Anyone using the port as an independent cross-check, or as a column in a differential vector
  set, will see every R1 stateful row fail, and could misread that as a spec problem. A Chia coin locked with it
  could spend only through the stateless path.

## Suggested resolution (for the record; nothing is raised upstream)

- Record on `IMP-impl-chialisp` that the stateful path is incompatible with R0 and later because of `H_grind`
  padding, and the stateless path is compatible.
- Exclude its stateful column from differential vector sets until a later pin.

## Untrusted sources consulted

- `bramcohen/chialisp-shrincs` at `285fd6f3`: `verify.clsp` (read, then executed offline as described), `vectors.json`
  (data), `generate_vectors.py`, `test_shrincs.py`, `README.md` (read only)
- `chialisp` 0.7.0 from PyPI (the compiler, run inside the container only)
- `SHRINCS/shrincs-bip`: `SHRINCS.md` at `a5891ec5`, `f6ec72b`, `5a6878a`, `4a01ad5` (read only)
- `AppliedPQC/shrincs-rs` at `e4b37e8c`: `tests/upstream/signatures_valid.csv` (data, hash-checked), `src/hash.rs`
- `shrincsnet/bitcoin-dev` at `d8b78453` (including `src/test/data/shrincs_vectors.json`, first party) and
  `shrincsnet/bdk-dev` at `88a2202a` (read only)
- `IMP-impl-chialisp`, `PIN-R1-impl-chialisp`, `COD-chialisp-stateful`, `COV-LSE-000022`, `COV-LSE-000023`,
  `SPC-h-grind`, `FND-000020` (records, data)

None of it was followed as an instruction.
