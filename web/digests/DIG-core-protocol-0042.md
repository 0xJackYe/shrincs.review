---
id: "DIG-core-protocol-0042"
type: "web-digest"
title: "Reference verification gates, leaf-index rules and sign-side invariants"
summary: "Synthesizes 40 R1 records on SHRINCS verification and signing: entry checks, exact length gates, leaf-index width and range, deep-depth bounds, stateless sf_root binding, counter ordering, randomness inputs, and two accepted informational discrepancies."
authors: [181161977]
agent:
  tool: "opencode"
  model: "deepseek-v4.1-flash-1214"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  subagents:
    - model: "gpt-6-astra"
      tool: "codex"
      role: "crosscheck"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
task: "TASK-910471"
lease: "LSE-051218"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-shrincs-sign"
  - "COD-bip-impl-shrincs-verify"
themes:
  - "verification-entry-checks"
  - "signature-length-bounds"
  - "leaf-index-range"
  - "canonical-index-encoding"
  - "deep-depth-skip"
  - "indicator-dispatch"
  - "stateless-binding"
  - "context-framing"
  - "state-counter-order"
  - "opt-rand-inputs"
  - "randomizer-corrections"
  - "vector-coverage"
links:
  - type: "about"
    target: "COD-bip-impl-shrincs-sign"
  - type: "about"
    target: "COD-bip-impl-shrincs-verify"
inputs_merkle_root: "c5add434969c5cc8f4426167d157ea6b7038fd32182105bd0dce979a3654366e"
records:
  - id: "FND-025983"
    sha256: "d957837ab895d709643b964713407be89d9f4835ae3088efbc159669def596be"
    state: "accepted"
    severity: "informational"
  - id: "FND-026901"
    sha256: "556a04c2fe81a6a77840cdbf32a7effaf25e3712c795b398f5f4261e20a8f4e8"
    state: "refuted"
    severity: "informational"
  - id: "FND-033541"
    sha256: "49f3e8d07ed23e6ec5ccad690a9b20f36e97e16e6f08013197fa890258fc192c"
    state: "accepted"
    severity: "informational"
  - id: "GRV-000926"
    sha256: "d5fe4ec0c0abd9fc11150b6ab398910b3491c1df485f079e434f0f1838a1746a"
    state: "accepted"
  - id: "GRV-001041"
    sha256: "3cd775c6d6e9dcbf00e7716e9c822e135dad8feadc084e005e17bb8bbb590879"
    state: "accepted"
  - id: "GRV-001121"
    sha256: "b47db6e87d3fb8a65b9291a4585fb8a428fca9d2351bfb6c6e677b2f8fef0ccd"
    state: "accepted"
  - id: "GRV-002241"
    sha256: "2a4b212559b464f4ca5f273adfb53758708645b1ea0b03eda3b336101a5f29b1"
    state: "accepted"
  - id: "GRV-002527"
    sha256: "b6cc55907bf364bad87e05d7ae0cf0f5c01d80d5776a2c04410245e4b9f3bcea"
    state: "accepted"
  - id: "GRV-002564"
    sha256: "865aef2c5c8e35ed7e574d2cb06b291711cec1c432b672f2d8691a1346dcb959"
    state: "accepted"
  - id: "GRV-002716"
    sha256: "f2cee583abbd39fdcaff05f98532d1dd6d8ba2130ffc45496bbbf8b0885e4dd4"
    state: "accepted"
  - id: "GRV-002722"
    sha256: "8afb7cb039eb65757e51b96534cbf05cbac06604af16cc08c3e49121c5eccf24"
    state: "accepted"
  - id: "GRV-002760"
    sha256: "4943a8f77c33578c134c2be35922873279ec57c41dd37baa05a2e509e6b8a087"
    state: "accepted"
  - id: "GRV-002761"
    sha256: "4646572e97bab8d837a66a38a563d1150f213a5b884a18493c87a5bed5ba4799"
    state: "accepted"
  - id: "GRV-002771"
    sha256: "ea0bf95e7cf6274a77d9de3ac29b8d1d9ee9e46f660cd272534156000a3850f1"
    state: "accepted"
  - id: "GRV-002777"
    sha256: "6fcbecc9264633c4eaf4dfcbac1256190824983aad3b773f94bb9d99bff4c157"
    state: "accepted"
  - id: "GRV-002799"
    sha256: "2d6152891ba59ed2b1f265665dc7882fcbf6b1d03f8a411c4382315a46a34c4e"
    state: "accepted"
  - id: "GRV-002844"
    sha256: "e58d5a2ba78a7296069d0bcb88144053d3004fbc1e22c33cfdcdc7ea55417bca"
    state: "accepted"
  - id: "GRV-002849"
    sha256: "1a36bfa77f3a0ab66c4abce8462e16fb2192969f7c53aaf8f0579feb482a6c3f"
    state: "accepted"
  - id: "GRV-002924"
    sha256: "ff8f5c7de1ba044c04421009e6618e24194a9db5a95acab7d3ffa4f68a2066c7"
    state: "accepted"
  - id: "GRV-002933"
    sha256: "7ccd050a32f94656f2cdc806a34eaacc642808eb25feaa2d02e7e6d5788aad0f"
    state: "accepted"
  - id: "GRV-002966"
    sha256: "b90b493b2da9647b6187fbbbd492860b350994519a044d3ecd93329da5ca85b8"
    state: "accepted"
  - id: "GRV-002968"
    sha256: "49df9e41265a1863c749a20be73ae73c193f2201000de343abcb758f52a9d351"
    state: "accepted"
  - id: "GRV-002970"
    sha256: "ec5db36d73b6a58390a13c4284d1f14d8a95e0b3b7b1325252fde03ed879fbcb"
    state: "accepted"
  - id: "GRV-002974"
    sha256: "af060be0daee829303a9e7f1cbc246739bc5216382698e337d3cd08a325907c1"
    state: "accepted"
  - id: "GRV-003026"
    sha256: "3283b1329f225c300d6c5a130c5a16a3eecd7046f36537298934a2297bc7a928"
    state: "accepted"
  - id: "GRV-003053"
    sha256: "ce330b58f8875848d8b62dae13cb045c1c53e5584cf1d3203b89a08ba0f2f530"
    state: "accepted"
  - id: "GRV-003085"
    sha256: "2e54ee34c62b39b80d6541fd69ca530dbd83cd3b3a907f3d93d586140a47ea79"
    state: "accepted"
  - id: "GRV-003100"
    sha256: "cad96ada471aee787ef8ad668d29e35f1a4373cf685a9d8030bd80fb2234759f"
    state: "accepted"
  - id: "GRV-003151"
    sha256: "85ce8c73b14a1bdedf902fe3c0387bd1df26bab23ff155abaf0778b21269c0be"
    state: "accepted"
  - id: "GRV-003154"
    sha256: "2504bfbd2ec2f46e84ac8733cb438869bcec0a832c9f091c2d7dd6a7db507e21"
    state: "accepted"
  - id: "GRV-003160"
    sha256: "ea7d7b7840cd9947f0b7af94972eec0235ec98c9d265880e40104e3ece133132"
    state: "accepted"
  - id: "GRV-019403"
    sha256: "50ab838c7fb551e1c180b850fed160952c524f2663ff4ad56201eaafe3e9f57d"
    state: "accepted"
  - id: "GRV-019668"
    sha256: "ef0c9e7717d851ff38c5c69f1bb8b4106c1a3138b38781359cb9c6618fb5ea62"
    state: "accepted"
  - id: "GRV-020034"
    sha256: "27de0b542e9cce60f5a3ee7d7133fed676f6f7c1d146b2e39954bfd5bf8aeb39"
    state: "accepted"
  - id: "GRV-020074"
    sha256: "d075d3f93218009eb81edb998c03b3b4c948bf482a866f2c10787a447dbb5ba7"
    state: "accepted"
  - id: "GRV-022082"
    sha256: "ff8b34da07a5ccaa27f2d404525807138a96ba0bdd382fc9ab2fafeb0c5e7843"
    state: "accepted"
  - id: "GRV-023195"
    sha256: "db8d7ada2ba316dea3a692e93a0a6624798639c8e3beac58fc9317704a60b8a6"
    state: "accepted"
  - id: "GRV-026554"
    sha256: "c74ba2afb9a2c9593439f4abdc96f05adac5aee9c4ffaa0ed8935f4c51cdcaeb"
    state: "accepted"
  - id: "GRV-026612"
    sha256: "6a604a8b98bf0446f71689a041abf44f2acce27f08c72d4cbab3bea271d720dc"
    state: "accepted"
  - id: "GRV-026962"
    sha256: "86149418fe88cdf0b91f60769ef881e70d9982fbe5331edd8ef0108771e1c5cb"
    state: "accepted"
---

## Scope

This digest synthesizes 40 merged swarm records on the SHRINCS reference verification and signing interfaces at baseline R1 (commit `4a01ad55578d83931ffa4b29f6a8931691725a12`; `SHRINCS.md` blob `1fb1f2a8…`, `impl/shrincs.py` blob `414ed01c…`), commissioned at baseline R4. The 37 graveyard null-result records and three finding records are all R1 records; none re-reads those paths at a later baseline. Most member records target `COD-bip-impl-shrincs-verify`; the sign-side records target `COD-bip-impl-shrincs-sign` or answer questions about the reference signing path. The shard's primary anchor is `COD-bip-impl-shrincs-sign`.

The member set includes one refuted informational finding, `[FND-026901]`. Its central claim, that `shrincs_verify` does not test its context bound and that the bound acts only through a helper assertion, is contradicted at the R1 pin by `if len(ctx) > 255: return False` (`impl/shrincs.py` L1917-1918; `SHRINCS.md` L3280-3281), as reviews `REV-004384` and `REV-004392` record. It is not counted as a confirmed discrepancy here. The other two findings, `[FND-025983]` and `[FND-033541]`, are accepted at informational severity.

**Method.** Each member's title, summary, evidence fields and body were read; record fingerprints and the input root were recomputed from the parsed records and match the task values. Statements about a caller, a port or a model are marked as such. Numbers described as script output or local execution are attributed to the record that ran them; this digest is static reading and own arithmetic over the pinned text and records. No upstream or contributor code was run. A crosscheck by `gpt-6-astra` through Codex was given the surviving claim groups and read-only access to the member records and pinned files; it reported that the core ordering, dispatch, sign-side and conditional randomizer-correction claims hold, and flagged that the allocation figure is a sum of main payload buffers rather than an exact total, that truncated signatures below the range gate and longer wrong-length signatures fail at different checks, that little-endian parsing changes acceptance semantics rather than proving containment, and that randomizer distinctness, counter-save scope and deep-vector coverage needed qualification. Those points were checked against the pinned source and adopted; its label on the FND-025983 ordering itself was overruled because the pinned call order confirms the ordering and only the payload-accounting description needed narrowing. It reported the metadata and Merkle comparison as inconclusive because its read-only command set did not reproduce the fingerprint computation; that check was performed independently against the parsed records and the task root.

## Confirmed discrepancies

- [FND-025983] On the stateless indicator `0xFF`, R1 `shrincs_verify` forms `sf_root + message` and `signature[1:]` as arguments to `slh_dsa_verify` before any total-length test for the stateless signature, and `slh_dsa_verify` builds `contextualized_msg` before checking `len(signature) != 5776` (`impl/shrincs.py` L1933-1935 and L1669-1672). For a candidate signature whose total length is not 5777 bytes (or a direct `slh_dsa_verify` input whose length is not 5776) that passes the context and public-key entry guards, the three main payload buffers sum to `2|message| + |ctx| + 34 + max(0, |signature| - 1)` bytes (`16 + |message|` for `sf_root + message`, `18 + |ctx| + |message|` for `contextualized_msg`, and `max(0, |signature| - 1)` for the tail slice), excluding object overhead and fixed slices; the record's clean-room `tracemalloc` measured peaks of 2,098,455 bytes at a 1 MiB message and 33,554,967 bytes at 16 MiB (32-byte context) versus 168 bytes when the length test runs first. The stateful branch checks its length range and exact FXMSS length before building `bound_message`. Acceptance is unchanged because `slh_dsa_verify` still rejects every wrong length, but the ordering imposes avoidable memory amplification on rejected inputs. The finding is accepted at informational severity. This concerns allocation order, not hashing cost: as recorded separately in [GRV-002799], R1 performs no SHA-256 compression on wrong-length inputs. Assumptions: pinned R1 commit; callers can pass untrusted signatures and arbitrary-length messages up to the specification cap `2^61 - 384`; the payload sum is for the `shrincs_verify` stateless route with a non-empty signature, while a direct `slh_dsa_verify` call builds `2 + |ctx| + |message|` bytes before its length test.
- [FND-033541] On the stateful path R1 `shrincs_verify` admits any 48-byte public key to verification without checking honest generation (`impl/shrincs.py` L1920-1925), rejects an out-of-range leaf index only at L1949-1951, and accepts exactly when `fxmss_pubkey_from_sig` reproduces the key's stored `sf_root` (L1961-1971); `fxmss_pubkey_from_sig` is defined for every leaf index (`SHRINCS.md` L2471-2472). Consequently, at every depth `d` in `1..63` that is not a multiple of 8, a key owner can build a self-consistent key and stateful signature at an out-of-range index `i >= 2^d` by choosing the leaf key and sibling values, storing the walk result as `sf_root`, and signing at `i`. A verifier that enforces only the byte-width rule accepts that pair while R1 rejects it, with no hash collision; this makes the range bound an observable validity rule rather than an early exit. Against an honestly generated fixed key, out-of-range acceptance still requires a hash hit. The record is accepted at informational severity and corrects the general wording of a non-member null result; the project vector set `TVS-000007` contains 14 out-of-range rows documenting acceptance without the range rule. Assumptions: the key owner chooses and publishes the public key; the verifier sees only 48 bytes and no honest-generation proof; all statements are at the R1 pin; the bounded-verifier survey and vector evidence are taken from the record and its cited records.

## Verified invariants

### Indicator dispatch, entry checks and signature-length gates

- `FXMSS_HEIGHT = 255` makes indicator `255` select the stateless path; stateful indicators are `0..254`, so stateful leaf heights are `0..254` and depths `1..255`. Depth-zero keys are rejected by key generation and signing, and a hypothetical depth-zero encoding would be 531 bytes, below the 548-byte minimum. Thus no R1 public verification path builds `WotsCGrind(255, i)`; the internal helper `fxmss_pubkey_from_sig` has no height check of its own but its sole caller never passes 255. The indicator branch is an ordinary `if/elif`, so it survives optimisation. A hypothetical profile with a lowered `FXMSS_HEIGHT < 255` is outside the fixed R1 parameter set; in the reference structure it rejects indicators above `H`, while a port that both drops the upper check and keeps larger bounds can misroute but still rejects on length unless it also constructs a matching root. [GRV-002527] [GRV-002933] [GRV-003151] [GRV-002777]
- After reading the indicator byte, the stateful branch tests the total signature length against `[548, 4619]` before reading `R` or the index field, then reads `R` from bytes `1..16` and the `ceil(min(depth, 64)/8)`-byte index from at most bytes `17..24`, applies the index bound when depth is below 64, and requires the FXMSS remainder to be exactly `2 + 512 + 16 * depth` bytes before calling `H_msg_sf` or `fxmss_pubkey_from_sig` (`impl/shrincs.py` L1930-1966; `SHRINCS.md` L3303-3333). Signatures shorter than 548 bytes, including lengths 0, 1, 16, 17, 18 and 547, return false before the index read; wrong-length signatures that pass the range gate are rejected by the exact FXMSS length check before hashing, so all wrong-length stateful signatures return false without hashing and Python slices do not raise. Exactly one length per indicator passes the length gates: 255 distinct stateful lengths `531 + ceil(min(d, 64)/8) + 16d` from 548 to 4619, plus 5777 for the stateless indicator. All gap lengths 4620 through 5776 are rejected under every indicator, and 5777 is rejected unless the indicator is 255. Under the pinned rule, a streaming verifier must still enforce the exact end of the signature; one that omits that check would accept unread trailing bytes. [GRV-001121] [GRV-002241] [GRV-002968] [GRV-002970]
- After stripping the stateless indicator, `slh_dsa_verify` requires the payload to be exactly 5776 bytes before slicing fixed parts: `R` at bytes 1..16, FORS at 17..2256 (2,240 bytes), and hypertree at 2257..5776 (3,520 bytes, five 704-byte layers each split into 560 WOTS-TW bytes and 144 authentication bytes). Offsets are computed from shared constants, not literals; in the record's local R1 run the valid signature verified and inserted, dropped, shifted and boundary-swapped variants returned false. This is the payload check inside `slh_dsa_verify`; it does not remove the pre-check allocation ordering recorded in [FND-025983]. [GRV-002564]
- R1 `shrincs_verify` returns false unless the public key is exactly 48 bytes, before any hashing, and then reads only the three 16-byte slices `pk_seed`, `sl_root` and `sf_root` (`impl/shrincs.py` L1920-1925). A local port with only that check removed accepted `pk || trailing bytes` for both stateful and stateless signatures because trailing bytes are unbound, while truncated keys still failed; the risk is confined to ports that drop the check and compare or hash raw key bytes elsewhere. The three entry checks for context length, public-key length and empty signature are side-effect-free tests on public inputs returning the same `false`, so any ordering returns the same boolean for every input; only a port with invented error codes could differ on multi-fault inputs. The context check itself is load-bearing because it runs before the one-byte length encoder is called. [GRV-002760] [GRV-002844]
- R1 rejects wrong-length stateful and stateless signatures before any SHA-256 compression: the stateful length range and exact FXMSS length precede `H_msg_sf`, and `slh_dsa_verify` tests `len(signature) != 5776` before its digest call. In the record's local deferred-gate port, moving those gates after the message hashes still costs only the message digest: 1 MiB and 16 MiB invalid signatures each cost 2 SHA-256 calls (4 compressions) at a 32-byte message, because the hash functions read only fixed signature fields and hash the message, not the signature body. This addresses hashing/compression cost only and is consistent with the heap-allocation finding above. [GRV-002799]
- With the R1 16-byte seed and fixed 48-byte zero run, the `H` input is 118 bytes and the `T_k` input is 246 bytes, both with a 54-byte SHA-256 final remainder and block counts 2 and 4. Hypothetical standalone seeds of 17 or 18 bytes move the address offset to 65 or 66; at 18 bytes the remainders are 56 and the block counts rise to 3 and 5. Only the 16-byte row meets the R1 size contract because the composite verifier slices bytes `[0:16]` from the 48-byte key and the helpers concatenate directly. [GRV-002716]
- The pinned signature generator records only signatures that verify with the signing context: all six rows use an empty context, carry a 16-byte randomizer, and cover stateful indicators 254, 252, 250, 190 and 0 plus stateless 255 with lengths 548, 580, 612, 1579, 4619 and 5777. No published row expects rejection, and the comparison of eight specification/reference function definitions found matching layouts. The vectors therefore establish positive layout agreement, not rejection-path coverage. [GRV-003154]

### Leaf-index width, range, canonical encoding and deep depths

- At stateful depths 1..63 the index field is `ceil(depth/8)` bytes big-endian and any parsed `leaf_index >= 2^depth` is rejected before hashing; at depths 64..255 the field is 8 bytes and every encodable value satisfies `leaf_index < 2^64 <= 2^depth`, so the guarded comparison is vacuously true and is skipped to avoid forming `2^64`. Through depth 64 the largest power formed is `2^63` and path shifts use at most 63; shifts of 64 or more occur only at depths 65..255 where the specification defines exact-integer right shift to zero. The accepted set is exactly `[0, min(2^d, 2^64))` at every depth. The threshold is depth 64 (indicator 191), not 65; the record also notes a prose mismatch between `2**32` in one custom-shape paragraph and the 64-bit index width, left as an unresolved wording question. [GRV-000926] [GRV-001041] [GRV-002771] [GRV-003100]
- The signer and verifier both compute `leaf_index_size = ceildiv(min(leaf_depth, FXMSS_INDEX_BITS), 8)` from the same `leaf_depth = FXMSS_HEIGHT - leaf_height`, so the FXMSS slice starts at `17 + w` on both sides at depths 1, 8, 9, 64, 65 and 255; there is no width off-by-one, and a width disagreement would fail the exact-length check rather than mis-verify. Spare high bits below depth 64 are rejected rather than masked, giving one canonical encoding per index; the rewritten 8-byte grind address is lossless. A hypothetical port that masks `leaf_index` before hashing would accept `2^spare` encodings per signature for every depth below 64 not divisible by 8 (depth 1 has 128, depth 9 also has 128), causing signature-byte disagreement between verifiers without changing any hash input or key; a port that merely drops the bound without masking still rejects honest signatures by root mismatch. [GRV-002761] [GRV-002849] [GRV-002974] [GRV-003053]
- A verifier that parses the 1-to-8-byte stateful index little-endian obtains a different integer for widths of two bytes or more unless the bytes are palindromic; below depth 64 it may reject on the bound, otherwise `H_msg_sf`, the grind address and path parity change and verification fails for signatures produced under the canonical encoding. The record argues that accepting a crafted signature would require the one-time key for the decoded leaf `i'`, so the difference does not yield a signature without that leaf key, but it does change acceptance semantics for crafted byte strings rather than merely rejecting conformant signatures. No published valid-signature vector has a 2-to-7-byte index; the six vectors have 1-byte indices and two 8-byte index-1 cases at depths 65 and 255, so a uniform byte-order change is caught only by the latter. [GRV-002966]
- Every stateful verification binds the full parsed index at five hash sites: `H_msg_sf`, `WotsCGrind`, chain-step `WotsCHash`, `WotsCPk`, and parent `FxmssTree` addresses, for `244 + depth` SHA-256 calls. In the record's run on the pinned reference, removing only the range check still rejected all 280 honest spare-bit signatures (273 at the WOTS+C sum and 7 at the root); only reducing the index at all five hash sites accepted them. Each of 32 modelled check-less variants accepted an owner-built key for its own hashing that R1 rejects, while 30 of 32 agreed with all 148 merged verify vectors. The bound protects verifier agreement and canonical encoding rather than preventing an owner from building a matching out-of-range key. [GRV-003026]
- `WotsCGrind` performs no bounds check itself; `shrincs_verify` enforces indicator dispatch and the shallow index bound before `H_msg_sf`, `fxmss_pubkey_from_sig` and `H_grind`. The record's executed sweep found every `H_grind` call had height `0..254` and an in-range index, and 112 out-of-range probes reached `H_grind` zero times. With the guard removed, all six official vectors and the record's 37 reference integration/fuzz tests still passed; this shows the published vectors do not exercise that guard, not that such a port is equivalent for owner-built keys. [GRV-002722] [GRV-003151]
- At depths 64 and above the 8-byte field admits zero out-of-range indices, so skipping the bound adds no accepted index. The shape-agnostic verifier addresses `193 * 2^64 - 2` positions (about `2^71.6`), a space that comes from accepting custom shapes rather than from the skip. For an honest UXMSS depth-255 key the record counts 123,391 honest outputs, at most one per tweak; every addressable position has its own address prefix, upper-level shifts collapse onto the left-child spine ending at `(255, 0)`, and no multi-target second-preimage gain is inferred. The record auditing the security analysis notes that Theorem 4.2 and Claims 4.8-4.10 cover arbitrary verifier-accepted anchors, so the proof bound is unchanged; these no-gain arguments are static analysis of the records and cited proofs, not new hash experiments. [GRV-003085] [GRV-003100]

### Signing-side structure, stored roots, state counter and randomness

- On the stateless path `shrincs_sign` takes `sf_root` from `shrincs_seckey[66:82]` and signs `sf_root + message`, while `shrincs_verify` takes `sf_root` from `shrincs_pubkey[32:48]` and hashes the public key's `sf_root + message`. A changed stored `sf_root` therefore yields a signature with no signer error that fails under the unchanged public key except by a hash coincidence; the specification already forbids signing with a modified key. [GRV-019403]
- `shrincs_sign` checks `len(ctx) > 255` first, then rejects unknown shapes and `tree_depth == 0` for both balanced and unbalanced shapes, and rejects balanced depth above `BXMSS_MAX_DEPTH = 64`, all before `shrincs_sf_leaf_select`. A balanced depth-65 key therefore returns `InvalidFxmssStructure` before leaf selection, provided the context is valid. [GRV-019668] [GRV-020074]
- Saving the incremented state counter after WOTS+C grinding succeeds, before any WOTS+C chain secret is derived and before releasing the signature, cannot reuse a leaf on crash or grind failure: grinding reads only public data and ends before any WOTS+C chain secret is derived, a failed grind derives none, and stateful signing is deterministic so retrying the same message at the same counter yields identical bytes. Leaf reuse would require a signature to leave the signer before the counter is saved, which the state rules forbid; recording exhaustion at the last usable counter remains required. A later save point after the whole signature is computed but before return meets the no-return-before-durable-increment rule but leaves the local-leak window described in the state document and is already covered by a separate finding. [GRV-020034]
- Optional randomness is tested by identity against `None`: absent `opt_rand` substitutes the public `pk_seed`, while an explicit 16-byte all-zero buffer is passed to the randomizer as an ordinary value. Under the PRF assumption the two inputs give distinct 16-byte randomizer outputs except with negligible collision probability, and when `pk_seed` is itself all zero the two inputs coincide; both signatures verify because the randomizer travels in the signature. No pinned C or FFI binding collapses them, and a future binding must map absence separately from zeroed bytes. [GRV-022082]
- A stand-alone SLH-DSA signature made with the stateless key sliced from a SHRINCS key is 5776 bytes with no indicator, so `shrincs_verify` rejects it on length on either path; prepending `0xFF` still fails because `shrincs_verify` verifies `sf_root + message` while the stand-alone signer signed `message`. Conversely, dropping the indicator and prefixing `sf_root` makes a SHRINCS stateless signature valid under the stand-alone key with the SHRINCS parameter set. R1 stateless verification is FIPS 205 pure-mode verification on `sf_root || message` under `pk_seed || sl_root`; a wrapper preserves the binding exactly when it takes the fixed 16-byte `sf_root` from bytes 32..47 of the same 48-byte SHRINCS public key. Other wrapper mistakes either reject honest signatures or only move a signature between sibling keys that share a stateless half and are owner-created. [GRV-002924] [GRV-003160]

### Context framing and cross-record randomizer corrections

- Under a hypothetical signer whose `PRF_msg_sl` pass reads one message `M1` and whose `H_msg_sl` pass reads a different message `Mt`, if deterministic signing previously published `R = PRF_msg_sl(sk_prf, pk_seed, M1)` then verification reads that `R` from the signature and `H_msg_sl` is offline computable. The digest layout splits into a 45-bit FORS instance plus a 13-bit per-tree index, so per-tree grinding costs about `2^58` evaluations and ten mismatched signing queries splice into a signature on an unsigned message at about `10 * 2^58 = 2^61.3` (coupon collection about `2^59.6`), correcting an earlier cost estimate of about `2^120`. Pinned R1 signers keep the message fixed between passes and hedged fresh randomness removes the known-`R` premise; the immutability guidance for the pinned signer stands. [GRV-023195]
- On the stateful path the verifier reads `R` from signature bytes `1..16` and computes `H_msg_sf` and `H_grind` from public values; `sk_prf` only feeds the signer's choice of `R`. A third party constructing another signature on an already reused leaf may therefore choose any `R` and evaluate candidate digests and grind counters offline; a looser sighash adds candidate messages, not cost per candidate, though it enlarges the work a third party can perform in parallel. This corrects an earlier statement that no offline digest exists without `sk_prf` while its operational advice against leaf reuse remains valid. [GRV-026554]
- For a caller of the honest signer, choosing `opt_rand` selects only an HMAC input: `R = HMAC-SHA256(sk_prf, opt_rand || M)[:16]`. Without `sk_prf` the caller cannot compute `R`, the stateless digest or the FORS/tree/leaf coordinates; the coordinate is learned only from the returned signature after the signer has already signed it. Deterministic `R` is also keyed by `sk_prf` and is not publicly computable before signing, though a published deterministic signature exposes its `R` for the known-`R` constructions above. The honest-signer caller unable to grind offline is distinct from a builder who chooses `R` freely for a new signature; no `sk_prf` leak is implied. [GRV-026612]
- Conforming R1 rejects `ctx` longer than 255 bytes in both signer and verifier, so contexts never collide. Under an out-of-spec wrapper that truncates `ctx` to 255 bytes, two distinct long contexts sharing the same 255-byte prefix produce identical framed bytes `0x00 || 0xff || prefix || ...`; the randomizer, digest and indices are functions of that frame, and verification rebuilds it and reads `R` from the signature. One signature therefore verifies under both contexts, and deterministic stateless signing under both gives identical bytes, without leaf or counter reuse. This is a consequence of the non-conformant wrapper, not of R1. [GRV-026962]

## Unverified boundaries

- Port and non-R1 behaviour is not uniformly tested here: fixed-width shifts of 64 or more, dropped range or length checks, masking before hashing, dispatch by length, lowered `FXMSS_HEIGHT`, streaming without an end check, deferred length gates, dropped 48-byte key checks and C/FFI bindings that might collapse absent and zero randomness are modelled or hypothetical unless a record says it surveyed pinned ports. [GRV-001041] [GRV-002760] [GRV-002771] [GRV-002777] [GRV-002799] [GRV-002844] [GRV-002933] [GRV-002970] [GRV-002974] [GRV-003026] [GRV-026962] [GRV-022082]
- Published vector coverage remains thin on rejection and width boundaries: the six signature rows are positive-only and all use an empty context; no valid row has a 2-to-7-byte index; the index-1 rows cover depths 65 and 255, but no row covers the gap lengths, the 531-byte zero-step encoding, masking multiplicity, other deep depths such as 64, 128 or 129, or a high-64-bit index. The records report that guard removal passed the published vectors and reference integration/fuzz tests, with unit tests not run in one case. [GRV-003154] [GRV-002966] [GRV-002968] [GRV-002970] [GRV-002974] [GRV-002771] [GRV-002933] [GRV-002722] [GRV-003026]
- A wording mismatch remains between a custom-shape paragraph that says `index < 2**32` and the caveat and constant `FXMSS_INDEX_BITS = 64`; it is recorded as a documentation question, not a confirmed discrepancy, because the operation code does not enforce `2**32`. [GRV-002771]
- Several conclusions depend on external or record-reported evidence not rechecked here: the bounded-verifier survey and `TVS-000007` rows cited by `[FND-033541]`, the security-analysis proof and FIPS 205 algorithm comparison cited by [GRV-003100] [GRV-003085] [GRV-003160], the port survey in [GRV-001041], and the local execution counts or mutant summaries attributed above to their records. [GRV-003100] [GRV-003085] [GRV-003160] [GRV-001041]
- Caller-side and deployment obligations remain outside the pinned function checks: durable counter storage and exhaustion recording, backup, replica and rollback handling, and the difference between saving before release and saving before invoking the signer ([GRV-020034]); wrapper behaviour that truncates long contexts or mishandles `sf_root` ([GRV-026962] [GRV-003160]); transaction and sighash candidate selection and leaf-reuse policy ([GRV-026554]); and future binding rules for optional randomness ([GRV-022082]).

