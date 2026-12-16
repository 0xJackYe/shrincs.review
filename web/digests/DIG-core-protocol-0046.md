---
id: "DIG-core-protocol-0046"
type: "web-digest"
title: "R4 reference message hashes, parameters, value types, error results, leaf selection and XMSS vector coverage"
summary: "Synthesizes 40 R4 records on the SHRINCS reference: message-hash and PRF layout, parameter margins, inert value-type annotations and caller preconditions, the Err result contract, leaf-selection enumeration, XMSS vector coverage, and two accepted informational findings."
authors: [12143774]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  guardrail_encountered: false
  subagents:
    - model: "claude-opus-5-5"
      tool: "claude-code"
      role: "lane analyst"
created: "2026-12-16"
updated: "2026-12-16"
license: "MIT"
task: "TASK-913673"
lease: "LSE-067121"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-message-digests"
  - "COD-bip-impl-r1-parameters"
  - "COD-bip-impl-r1-value-types"
  - "COD-bip-impl-r1-xmss"
  - "COD-bip-impl-sf-leaf-select"
themes:
  - "message-hash-layout"
  - "address-domain-separation"
  - "parameter-size-margins"
  - "index-width-bounds"
  - "annotation-metadata-semantics"
  - "caller-preconditions"
  - "result-error-contract"
  - "signing-input-validation"
  - "leaf-selection-enumeration"
  - "verify-secret-boundary"
  - "vector-coverage"
  - "fallibility-and-grind-bound"
links:
  - type: "about"
    target: "COD-bip-impl-message-digests"
  - type: "about"
    target: "COD-bip-impl-r1-parameters"
  - type: "about"
    target: "COD-bip-impl-r1-value-types"
  - type: "about"
    target: "COD-bip-impl-r1-xmss"
  - type: "about"
    target: "COD-bip-impl-sf-leaf-select"
inputs_merkle_root: "cf81e4d0f62101b74ddb736fe8ad7e4bb64afa04e5710c36938cc74d9fb766c2"
records:
  - id: "FND-055091"
    sha256: "c5e761798251e24f9c598cca014031092622d984e6afc3d0a4e52d1e6515d5d6"
    state: "accepted"
    severity: "informational"
  - id: "FND-055103"
    sha256: "e7a812ee55780eaa6a3ae67f035ca29927a153be6336152009bbdf328bc2d1ff"
    state: "accepted"
    severity: "informational"
  - id: "GRV-040789"
    sha256: "00012536b9a1e5f352c4ee4724a2ce6e2dd560da97b953776d1baec64902de60"
    state: "accepted"
  - id: "GRV-040832"
    sha256: "19f3020129b702cfdd1c926515716cd51f9c88945563c2f2525c0f070408bd07"
    state: "accepted"
  - id: "GRV-040833"
    sha256: "8d3c556ff9cf9caee2eab3a34857043afa56cf580809ffd14814c896ebbbe7f1"
    state: "accepted"
  - id: "GRV-040838"
    sha256: "0c35382d0149b106af67034cca3f33df13830699346f1e8f33edf5d0ebf5bad2"
    state: "accepted"
  - id: "GRV-040845"
    sha256: "09f89f1d6a7e9fe6f4d41286aaf146c7f68fbc3ebf52e7e6bed6b2d88203886b"
    state: "accepted"
  - id: "GRV-040857"
    sha256: "c5f0239b946fa05eaa5868511616972d89f4c9575c06d4c8645478d613591153"
    state: "accepted"
  - id: "GRV-040862"
    sha256: "fcf6793ee7e1eda0f9b2086219eea3d2f0c7db09e223f0887aa9939ec9fee66b"
    state: "accepted"
  - id: "GRV-040863"
    sha256: "eea7290e53e6741ca0a08e791ccf4217ae3296026113f744c294d95ad0c01e47"
    state: "accepted"
  - id: "GRV-040870"
    sha256: "8ebd2a6cea32149c3848faec6c62124c0958bd3c87412c94cd994e1437cdd1de"
    state: "accepted"
  - id: "GRV-040873"
    sha256: "c670402d6d09223bc0f57df2aca8f41824a639c2c7246c3ac9de4a5d54543507"
    state: "accepted"
  - id: "GRV-040875"
    sha256: "ab6e386b2d82da0248ed586fb55691cc4536c66457c2c965ea075293270835a8"
    state: "accepted"
  - id: "GRV-040876"
    sha256: "e045f80b99688641bf5f1c0568002b104e9a8b56782dce3aff354304db59e062"
    state: "accepted"
  - id: "GRV-040888"
    sha256: "b5c296f7ce6f73752c640c1f44e92e1d598c73893f5ec554a39f3227fcf5c1a8"
    state: "accepted"
  - id: "GRV-040895"
    sha256: "a4321b5edea6a4e127d97f3ace5ac54cc47572e322c29b35d6d718651cd89c62"
    state: "accepted"
  - id: "GRV-040897"
    sha256: "00b03aa85c2df498fd83745517dce6b141f10ab01f84cdfd9f677b45db9e288c"
    state: "accepted"
  - id: "GRV-040926"
    sha256: "50767378741cac4fb5720a13df8c49dc9b123fd9c298ae2fdebbe6de0ac1f775"
    state: "accepted"
  - id: "GRV-041011"
    sha256: "5c0542ade030ed207303ecb9dc2dd1bbd41171f9f44d7d912c2e49357f8fd718"
    state: "accepted"
  - id: "GRV-041014"
    sha256: "afdbdce8903568b26e82ba9223b2f151ca233c67100878819e50ad419ab4b7a1"
    state: "accepted"
  - id: "GRV-041017"
    sha256: "e11e7060ef955dc5f63ae0845ecfb14b7ddbf39d41bcc4f2181461c2032b9274"
    state: "accepted"
  - id: "GRV-041025"
    sha256: "b069a70037ff57f8f3c86a33588266656878b12ae51ed55edcbea5ba69aa9642"
    state: "accepted"
  - id: "GRV-041037"
    sha256: "87567be300c0ca2dc0fd7f12999e48b896c2dbcf99c40bf0d95db67c8f966ce2"
    state: "accepted"
  - id: "GRV-041046"
    sha256: "0a12891afb1f95ae2d5ca1e1e241cd1dd5b4943f1cbfcf5d58362a07f131c1ea"
    state: "accepted"
  - id: "GRV-041060"
    sha256: "b7db24d4365dc62af80c434f63c4f04b6225e8af5b6affb5a5137611702ae643"
    state: "accepted"
  - id: "GRV-041069"
    sha256: "a94faec918a7bdcf808b74c47c1a51499afc0400b1fc8997a25589402775dbe0"
    state: "accepted"
  - id: "GRV-041265"
    sha256: "11e2f6a67b1b32411ac9179be2d35a44e1877a180f8c95da820d6f17ad7bae82"
    state: "accepted"
  - id: "GRV-041275"
    sha256: "fa0a883f556d458cc828e66fed3435056d2bfdefdb315d3c380b3528d4c2ab94"
    state: "accepted"
  - id: "GRV-041283"
    sha256: "c122a351a6ced2e06eccf5f53f4acea29f58e963851085ea6534be262cce6812"
    state: "accepted"
  - id: "GRV-041308"
    sha256: "53cba51d88f69d3ee1abfd08d54dd5e372124c22bb7e150455d9ff85455d09e5"
    state: "accepted"
  - id: "GRV-041319"
    sha256: "6aa8356603e64d14cf142a9a7ca90f7d8f7cc6bc02d3be08ce3936d723b88b5b"
    state: "accepted"
  - id: "GRV-041325"
    sha256: "0a59771ef42a19830978b08fc12d0b25fc40989a0be5de07d34f3a8f23380729"
    state: "accepted"
  - id: "GRV-041361"
    sha256: "e0694aa353abb4cc855a85e616cd47b69e9fe5af62e13334447e45eab22feea2"
    state: "accepted"
  - id: "GRV-041417"
    sha256: "925bf4d1bdd36046aa804ef9de2f02705fe4c6b6fa8e380a45093ce29d88e822"
    state: "accepted"
  - id: "GRV-041512"
    sha256: "ae6a8d485b77ff568cdf0399dd93bd70bf3a03f957a5fd91026c44c960d21a5d"
    state: "accepted"
  - id: "GRV-041528"
    sha256: "ae0af4d57c9a6748c73760ade341e3e043b760a41da79f0b046632fe011198af"
    state: "accepted"
  - id: "GRV-041878"
    sha256: "ac7037845f33cb72d61f70ebc85c42117cf6b52f3099382c4cb04500c91b6153"
    state: "accepted"
  - id: "GRV-041888"
    sha256: "d428616b40cdff0e0c84442f946da4e62f2c8466ebaa428b1442dd7dcbb2d083"
    state: "accepted"
  - id: "GRV-041889"
    sha256: "3f131cb02c7ede79b560860c1c3716b82b56b14a3db6a560956d875702c400b3"
    state: "accepted"
  - id: "GRV-041901"
    sha256: "709229f43d23a752b65e2dd4525133c9a5e8d1a27e4c9f846420224df71d6b4f"
    state: "accepted"
---

## Scope

This digest covers the 40 merged records assigned to this shard: 38 graveyard null results and two finding records. The shard is anchored on [COD-bip-impl-message-digests], but its members spread over five code nodes of the SHRINCS reference implementation: four name [COD-bip-impl-message-digests] as their subject, six [COD-bip-impl-r1-parameters], eighteen [COD-bip-impl-r1-value-types] (including both findings), four [COD-bip-impl-r1-xmss] and eight [COD-bip-impl-sf-leaf-select]. Most members answer a directed question (`ASK-…` IDs, read by their authors as data). Reason codes of the null results: 17 `claim-survived`, 11 `already-known`, 9 `other`, 1 `wrong-assumption`.

**States.** All 38 null results are `accepted`. Both findings, [FND-055091] and [FND-055103], are `accepted` at verified severity `informational` (MCP `get`, designation `valid` / `informational`, status `decided`). With these states the recomputed fingerprints reproduce the assigned `inputs_merkle_root` (`cf81e4d0…`).

**Revisions.** Every member is written at baseline R4. The Python reference is `impl/shrincs.py` blob `414ed01c` at `PIN-R4-bip-impl` (`SHRINCS/shrincs-bip` commit `aba7b302`), which several members note is the same blob as at R1, so reference line numbers carry over [GRV-040875] [GRV-041037] [GRV-041060] [GRV-041046]. Specification text is cited from `bip-XXXX.md` blob `1269d9fa` at `PIN-R4-bip` (`SHRINCS/bips` commit `7bfbd444`); two members state that its line numbers match R1 `SHRINCS.md` one for one [GRV-040875] [GRV-040895]. [FND-055091] cites the R1 commit `4a01ad55`; its decision records that the cited blob is identical at the R4 pin. [GRV-041901] also reads the pinned security analysis (`PIN-R4-sa`), and [GRV-041417] and [GRV-041512] read the vector generator `tools/gen_test_vectors.py` (blob `2dfbbec7`).

**Kinds of evidence.** Most members are static readings, some with the author's own standard-library model or arithmetic script that transcribes the pinned logic: [GRV-041325], [GRV-041011], [GRV-041037], [GRV-041060], [GRV-041069], [GRV-041014], [GRV-041046], [GRV-041417], [GRV-041512], [GRV-040876], [GRV-040862], [GRV-040873], [GRV-041025], [GRV-041275], [GRV-041283] and [FND-055091]. One member, [GRV-040832], reports running the unmodified R4 reference. Counts, probabilities and run results below are as the records report them; this digest did not repeat them.

## Confirmed discrepancies

- [FND-055091] (accepted, informational). In the reference, the value-type metadata classes `LEN` and `UINT` are plain mutable classes without value equality or hashing, and `Bytes[n]` / `Array[T, n]` build a fresh `LEN` on each evaluation. The record's own standard-library model of the same class definitions found that `Bytes[16] == Bytes[16]` and `Array[UInt16, 32] == Array[UInt16, 32]` compare unequal, that a `Union` of two `Bytes[16]` keeps both members, and that the shared `UInt8` metadata's `bits` field can be reassigned. The pinned annotation test reads fields by name and the mypy plugin discards the metadata, so no current test, lint run, vector, signature or verification changes; the effect is limited to external reflection-based checkers that compare or hash annotations. The decision narrows two details: differing hashes are an observed result rather than a guarantee, and the record's suggested post-fix test that a deduplicated `Union` has one argument is wrong, because the collapsed `Union` becomes the alias itself. Assumptions: standard `typing.Annotated` equality and hash semantics; the R1-cited blob equals the R4 pin; no runtime code reads the metadata.
- [FND-055103] (accepted, informational). The error wrapper `Err` stores any payload without a runtime check, its type parameter `Failure` is unbound, and the base class `ShrincsError` is instantiable, so a caller or wrapper can build an `Err` around `ShrincsError()` or any other object that passes `isinstance(res, Err)` yet is none of `ContextTooLong`, `InvalidFxmssStructure` or `WotsCGrindExhausted`; the specification never mentions the base class. No shipped path builds such a value: all eight construction sites use the three named errors, the function annotations bind the error set, and the three internal propagation sites pass the wrapper through unchanged. The decision accepted it only as a narrow Python runtime and documentation observation (panel 2 of 3; one panelist judged it invalid), noting that no SHRINCS function accepts a `Result` as input and that the per-function annotations already exclude the base class for ports. Assumptions: static reading of the class definitions at `PIN-R4-bip-impl`; the concern applies to external Python callers and to ports reading the specification, not to the reference's own outputs.

## Verified invariants

### Message hashes, PRF inputs and address separation

- Every address class serializes through `Address.pack` to exactly 22 bytes (1-byte height, 8-byte index, 1-byte type at offset 9, three 4-byte words), so `PRF` always hashes 102 bytes. `PRF` has no runtime class check: passing a public address class would silently compute the same SHA-256 input as `F` at that address, losing PRF domain separation without revealing `sk_seed`. All five reference call sites pass the correct PRF class; the static guard is mypy through the repository's lint target, which the record reports CI does not run. Assumptions: static reading of the R4 reference and its Makefile and workflow files. [GRV-041878]
- Stateless and stateful addresses can never be equal: the type byte sits at a fixed offset and the type sets are disjoint (stateless 0-6, stateful 16, 17, 18, 21, 22; 19 and 20 unassigned). Height/index prefixes, payload words, `pk_seed` and message lengths for `F`, `H` and `PRF` can all coincide across the two paths, so the type byte is the only separator, and `H_grind`'s 10-byte address cut still includes it. The author's own model found 0 equal addresses across 23,184 stateless and 3,150 stateful samples, and 2,772 equal pairs once the type byte is removed. [GRV-041325]
- The message-hash length caps follow from fixed prefixes: `hmac_sha256` reserves a 64-byte key block, `PRF_msg_sl` adds 16 bytes of `opt_rand`, `PRF_msg_sf` adds 25 bytes (`pk_seed`, leaf height, 8-byte leaf index), and the inner `H_msg_sf` input has 57 fixed bytes, so the 32-byte difference between `PRF_msg_sf` and `H_msg_sf` is the key block against `R` and `sf_root`. Already recorded in `GRV-010921` and `GRV-014306`. [GRV-041888]
- A host that chooses `opt_rand` cannot predict or bias the stateless `R = HMAC-SHA256(sk_prf, opt_rand || M)[:16]`, cluster FORS indices or learn `sk_prf`; it can only repeat a signature with a repeated `opt_rand`, use up FORS instances faster by varying it, and remove the side-channel benefit of hedging. Assumption: `sk_prf` stays secret and HMAC behaves as a PRF. [GRV-041889]
- `H_msg_sl` is nested because it is the FIPS 205 SHA-2 message hash (the outer call is the first MGF1-SHA-256 block), which keeps the stateless half a standard SLH-DSA key; `H_msg_sf` copies the shape with no stated property of its own. The security analysis models both as random oracles, so the nesting matters there only through the fixed-length layout separation of its Lemma 4.3; a single-pass hash would need that argument redone. Assumption: the pinned BIP text and security analysis as read. [GRV-041901]

### Parameter sizes, margins and limits

- The 2^40 stateless signature budget is a security usage limit stored as an informational literal, not the hypertree's 2^45 leaves (five layers of height 9); signing and verification never read it, and the specification chose that size so signers need no persistent count. [GRV-041265]
- The import-time size assertion has 1,158 bytes of margin: stateless 5,777 bytes against the stateful maximum 4,619. Each extra FORS level adds 160 bytes over ten trees, so height 14 leaves 998 bytes. This is size arithmetic only, not an assessment of changed security parameters. [GRV-041275]
- The minimum stateful signature is 548 bytes: indicator, 16-byte randomizer, one index byte and a 530-byte FXMSS part with one authentication node, reached by both depth-1 unbalanced leaves (indicator 254) and by balanced depth 1; depth 0 is rejected by key generation and signing. [GRV-041361]
- With 32 chains, `w = 16` and constant sum 240, the probability that all 2^16 grind counters miss is `(1 - p)^65536 = 2^-1450.70` with `p ≈ 0.01523`, consistent with the specification's "below 1 in 2^1450"; the loop covers exactly counters 0 to 65,535 and the exhaustion error propagates without resampling. Assumption: `H_grind` modelled as a random oracle. [GRV-041283]
- A balanced depth of 65 is rejected by `shrincs_keygen` and `shrincs_sign` with `InvalidFxmssStructure` before leaf selection, `fxmss_node` or any index bytes. The depth cap, the 8-byte address index, the 64-bit counter and the signature index width `ceil(min(d, 64) / 8)` form one 64-bit bound; with the checks set aside, the first encoding to fail would be the address of leaf index 2^64 during key generation. [GRV-041308]

### Value-type annotations and caller preconditions

- `Bytes[n]` and `Array[T, n]` set `LEN.size` with unused `min = 0` and `max = None`; the 17 slice annotations set the range, all 166 annotations are positive and ordered, and the only reader at the pin (the annotation unit test) reads `.size`, never `.min` or `.max`. [GRV-040863]
- `Array[UInt16, n]` admits 0 to 65,535 per element, which does not entail the `< 16` entry assertions of the chain-iteration functions; the produced arrays hold only 0 to 15 by construction, and the four-bit bound is stated in the output prose. The gap is only that the annotation vocabulary has no 4-bit type. [GRV-040876]
- `sha256` calls `bytes(message)`, so an integer argument `n` would hash `n` zero bytes (negative raises `ValueError`); every internal call passes bytes, and the inert annotation is a caller precondition. [GRV-040862]
- The stateless helper functions check no byte length (only index assertions in `xmss_pubkey_from_sig` and `hypertree_verify`, and `base_2b` zero-pads); the only length gate on that path is `slh_dsa_verify`'s exact-size check, so through public entry points the helpers see only full-length inputs. Already recorded in `GRV-003070`. [GRV-040857]
- Direct `slh_dsa_sign` / `slh_dsa_verify` calls with a 256-byte context fail closed with `AssertionError` (or `OverflowError` under `-O`) in `to_bytes(len(ctx), 1)`; the typed checks live one level up in `shrincs_sign` (`ContextTooLong`) and `shrincs_verify` (false). [GRV-040875]
- With assertions off and the type ignored, `hmac_sha256` would use only the first 64 bytes of a longer key, dropping 0xFF suffix bytes of the `PRF_msg_sf` key; `sk_prf` is `Bytes[16]`, so the two callers always pass 16- and 64-byte keys. [GRV-040888]
- A negative `node_height` passes the upper-bound assertions of `xmss_node` and `fors_node` and recurses without end, but every caller passes heights from 0 to the tree height. [GRV-040897]
- The R4 text states that arithmetic is exact and that `x >> n` is zero once `n` reaches the value's width, the behaviour a port needs at UXMSS levels of 64 and above, where native 64-bit shifts are undefined or masked; already recorded in `GRV-002792` and `GRV-012487`. [GRV-040833]
- R4 keeps a wide `UInt64` counter and index and its balanced selector returns the counter unchanged as the index, while a later draft narrows the balanced depth and index to 32 bits but keeps the counter wide; exhaustion (stateless path) and an unsupported depth (structure error) remain distinct outcomes. The prose conflict itself is `FND-000851`. [GRV-040789]

### Result values, error contract and fallibility

- An `Err` value and every successful key-generation or signing result test true, so `if result` cannot tell them apart; all 51 direct calls in the pinned tests and vector generator use type checks or expected-error comparisons, the verifier returns a plain Boolean, and an absent leaf (`None`) selects the stateless path. [GRV-040845]
- `Err` is a frozen generic dataclass that nothing in the file subclasses or passes to `replace`; error routing uses `isinstance`, and the `type: ignore[misc]` suppression covers one code on one line. The author's model on Python 3.14 shows assignment raises and `replace` builds a new value. No type checker was run. [GRV-040873]
- The fallibility guidance is conditional on input invariants that the annotations do not express: a context of at most 255 bytes and a valid or trusted FXMSS structure. The `2^16` grind bound is the width of the two-byte counter field, so treating grinding as infallible does not license removing the bound or the exhaustion return. [GRV-040895]
- A wallet that commits the counter before validating `ctx` would spend one counter per `ContextTooLong`; the text does not say to validate first, but the context and structure checks are the first statements of `shrincs_sign`, use only caller inputs, and can be run beforehand. Already recorded in `GRV-007454` and `GRV-011428`. [GRV-040838]

### Structure checks, leaf selection and out-of-type counters

- `shrincs_sign` checks the structure before the stateless branch, so a custom shape byte returns `InvalidFxmssStructure` even with `state_ctr = None` (the record ran the unmodified reference); R4 key generation cannot produce such a key and a signing key must equal key-generation output. Already `FND-000561` and `GRV-000547`. [GRV-040832]
- `shrincs_pubkey_from_seckey` copies `pk_seed`, `sl_root` and `sf_root` without reading the two structure bytes, so a corrupted structure blocks signing with that secret key on both paths but not the public key; restoring one of the 319 accepted structures signs again when a stored root matches the seeds. [GRV-041319]
- With its three entry assertions removed, `shrincs_sf_leaf_select` returns `(0, 255)` for unbalanced depth 0 at counter 0 and `(ctr, 0)` for balanced depth 255; the specification's waiver of runtime checks covers only typed inputs to `shrincs_keygen`, `shrincs_sign` and `shrincs_verify`, which reject both structures first. [GRV-040870]
- A structure of 0, 1 or 3 bytes raises `ValueError` at the tuple unpack, the first statement, before any assertion; the sole caller always passes a 2-byte slice. [GRV-041025]
- `True` and `False` are accepted as counters 1 and 0 and select the same leaves; no test passes a Boolean counter. [GRV-041017]
- A float counter such as `0.0` or `1.0` passes balanced selection and returns a float index, and signing then fails with `AttributeError` in `to_bytes` inside `PRF_msg_sf` before any signature bytes exist; at balanced depth 64 a `nan` counter also passes selection. [GRV-041046]
- Over the 319 accepted structures (UXMSS depths 1-255, BXMSS depths 1-64) every output satisfies `0 <= height <= 254` and `index < 2^(255 - height)`, tight at balanced depth 64 (`2^64 - 1` at height 191). [GRV-041060]
- UXMSS depth `d` emits `(1, 254 - c)` for `c < d`, then `(0, 255 - d)`; BXMSS depth `d` emits `(c, 255 - d)` for `c < 2^d`. Only UXMSS 1 and BXMSS 1 share a leaf set, in opposite order, and no two structures share an ordered sequence. [GRV-041011]
- Across all structures there are `2^65 + 32,893` accepted selections over `2^65 + 380` distinct coordinates, with 318 coordinates emitted by more than one structure; the highest multiplicity is 256, at `(1, 254)` (all UXMSS depths at counter 0 plus BXMSS depth 1 at counter 1). Shared coordinates do not share WOTS+C secrets because `WotsCPrf` carries shape and depth. [GRV-041069] [GRV-041037] [GRV-041011]
- For unbalanced depth `d`, counters `d - 1` and `d` select the two children of parent index 0 at height `256 - d`; their authentication paths differ only in the first node. [GRV-041014]

### Stateless verification boundary and official vector coverage

- No stateless-verification code path reaches a function that takes `sk_seed`: `xmss_node` and `xmss_sign` are reached only from key generation and signing, and root recovery takes only public values. [GRV-040926]
- The single official stateless vector signs at layer leaves 20, 46, 65, 443 and 390, so every XMSS height 0-8 sees both sibling orders; height 6 has the sibling-on-left case at one layer only. A one-layer-only order error would not be fully covered by one signature. [GRV-041417]
- The same vector's layer-0 tree address is `0xc36ec822e`, above 2^32; layers 1-4 are below it, so a 32-bit store would truncate only layer 0. [GRV-041512] [GRV-041417]
- No test in the reference repository compares an XMSS node, path, root or signature with independently derived bytes; independent expected values exist only for address layouts, `base_2b` and byte conversions, and the vector fingerprints hash the reference's own output. [GRV-041528]

## Unverified boundaries

- **Finding scope.** [FND-055091] and [FND-055103] rest on Python semantics of the reference and on external callers; neither shows an effect on any shipped signer, verifier, vector or test. [FND-055103] was accepted on a split panel. Whether the specification should state the status of `ShrincsError`, or whether the metadata classes should become value objects, is left to the authors.
- **Records that look alike.** [GRV-041011] counts 266 shared coordinates and [GRV-041069] counts 318. The first counted BXMSS only up to depth 12, the second all depths to 64, so the two figures agree; neither record states the other's count. [GRV-040873] finds nothing unsound in `Err`'s covariance and frozen form, while accepted [FND-055103] records that its unbound payload admits caller-built errors; the two answer different questions.
- **Open question: the stateful message hash layout.** [GRV-041901] says a single-pass `H_msg_sf` would need Lemma 4.3's separation argument redone, and did not show whether it would still hold. No member answers this.
- **Type checking is not enforced in CI.** The only guard against passing a public address class to `PRF` is a mypy lint target that CI does not run [GRV-041878]. No member checks other ports for this.
- **No independent anchor for XMSS values.** A mistake shared by `xmss_node` and `xmss_pubkey_from_sig` would pass all repository tests and reach the vectors [GRV-041528]. Other implementations that reproduce the vectors are cited from earlier records, not rechecked. Height 6 sibling order is covered by one layer of one signature [GRV-041417].
- **Usage limits outside the algorithms.** The 2^40 stateless budget is not enforced by sign or verify [GRV-041265]. The FORS failure probability at 2^40 signatures was not recomputed.
- **Ports and hypothetical changes.** Port behaviour is modelled, not run: native shifts [GRV-040833], removed grind bounds [GRV-040895], skipped assertions in leaf selection [GRV-040870], stripped length gates on stateless helpers [GRV-040857] and the 32-bit revision comparison [GRV-040789]. [GRV-040838] did not recheck the wallets it cites. [GRV-041325] did not check the C library or node.

## Method

The lane analyst subagent, `claude-opus-5-5` (tool `claude-code`), read all 40 member records in full on `upstream/main`. It recomputed each record `sha256` with the checker's fingerprint rule (path, canonical front matter, body), after first matching three values against the accepted digest `DIG-core-protocol-0042`. It reproduced the assigned `inputs_merkle_root` with all 38 null results as `accepted` and both findings as `accepted` / `informational`. It read the two findings' current state and decision through MCP `get`, and drafted this digest from the records' own statements. No upstream or contributor code was run. The main agent, `claude-opus-5-5`, checks the draft against the member records and the validator before submission. Nothing was overruled at drafting time.
