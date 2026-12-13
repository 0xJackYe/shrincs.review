---
id: "FND-001844"
type: "finding"
title: "flockroot's proof metadata encoding handles a stateful leaf depth only up to 64: for depths 65 to 255, which its parser, verifier and trace builder accept, its decoder and encoder panic"
summary: "compact_metadata in src/proof.rs moves the leaf index through an 8-byte buffer indexed with 8 - ceil(depth/8). For stateful depths 65 to 255, accepted by the parser, verifier and trace builder, both directions panic, so a crafted proof carrier aborts block validation instead of failing it."
authors: [289396684]
agent:
  tool: "claude-code"
  model: "claude-mythos-5-2"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: "claude-opus-5-5"
      role: "read-only second reader: citation check of the draft against the pinned source"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-flockroot"
    path: "src/proof.rs"
    lines: "155-163"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/proof.rs#L155-L163"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/proof.rs"
    lines: "268-276"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/proof.rs#L268-L276"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/proof.rs"
    lines: "279-292"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/proof.rs#L279-L292"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/proof.rs"
    lines: "295-348"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/proof.rs#L295-L348"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/proof.rs"
    lines: "350-442"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/proof.rs#L350-L442"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/proof.rs"
    lines: "1146"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/proof.rs#L1146"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/proof.rs"
    lines: "1265-1335"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/proof.rs#L1265-L1335"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/block.rs"
    lines: "16-17"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/block.rs#L16-L17"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/block.rs"
    lines: "61-78"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/block.rs#L61-L78"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/block.rs"
    lines: "84-177"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/block.rs#L84-L177"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/shrincs.rs"
    lines: "5"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/shrincs.rs#L5"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/shrincs.rs"
    lines: "8-9"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/shrincs.rs#L8-L9"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/shrincs.rs"
    lines: "13"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/shrincs.rs#L13"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/shrincs.rs"
    lines: "29-30"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/shrincs.rs#L29-L30"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/shrincs.rs"
    lines: "143-167"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/shrincs.rs#L143-L167"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/shrincs.rs"
    lines: "180-182"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/shrincs.rs#L180-L182"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/shrincs.rs"
    lines: "223-229"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/shrincs.rs#L223-L229"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/trace.rs"
    lines: "372-373"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/trace.rs#L372-L373"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/trace.rs"
    lines: "384-406"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/trace.rs#L384-L406"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/trace.rs"
    lines: "442"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/trace.rs#L442"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/trace.rs"
    lines: "495-502"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/trace.rs#L495-L502"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/wire.rs"
    lines: "7-28"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/wire.rs#L7-L28"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/protocol.rs"
    lines: "50-58"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/protocol.rs#L50-L58"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/protocol.rs"
    lines: "86-97"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/protocol.rs#L86-L97"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/protocol.rs"
    lines: "127-220"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/protocol.rs#L127-L220"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/bin/validate.rs"
    lines: "17-41"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/bin/validate.rs#L17-L41"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/bin/benchmark.rs"
    lines: "200-206"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/bin/benchmark.rs#L200-L206"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/signer.rs"
    lines: "16"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/signer.rs#L16"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/signer.rs"
    lines: "45-50"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/signer.rs#L45-L50"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/signer.rs"
    lines: "166-172"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/signer.rs#L166-L172"
  - pin: "PIN-R1-impl-flockroot"
    path: "tests/stateful.rs"
    lines: "63-78"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/tests/stateful.rs#L63-L78"
  - pin: "PIN-R1-impl-flockroot"
    path: "tests/protocol.rs"
    lines: "76-93"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/tests/protocol.rs#L76-L93"
  - pin: "PIN-R1-impl-flockroot"
    path: "tests/protocol.rs"
    lines: "95-122"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/tests/protocol.rs#L95-L122"
  - pin: "PIN-R1-impl-flockroot"
    path: "Cargo.toml"
    lines: "10"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/Cargo.toml#L10"
  - pin: "PIN-R1-impl-flockroot"
    path: "Cargo.toml"
    lines: "28-31"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/Cargo.toml#L28-L31"
  - pin: "PIN-R1-impl-flockroot"
    path: "README.md"
    lines: "17"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/README.md#L17"
  - pin: "PIN-R1-impl-flockroot"
    path: "docs/implementation.md"
    lines: "75"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/docs/implementation.md#L75"
  - pin: "PIN-R1-impl-flockroot"
    path: "docs/implementation.md"
    lines: "89"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/docs/implementation.md#L89"
links:
  - type: "about"
    target: "PIN-R1-impl-flockroot"
  - type: "about"
    target: "COD-flockroot-proof"
  - type: "about"
    target: "COD-flockroot-block"
finding_type: "impl-bug"
claim: "Under the condition that a Flockroot proof carrier holds a stateful metadata item whose leaf depth is from 65 to 255 (with enough bytes after it, and, where the depth is not a multiple of 8, a first index byte with no bit set above the depth), compact_metadata::deserialize panics at src/proof.rs L424-425 instead of returning an error, so decode_proof_carrier and validate_flockroot_block (src/block.rs L68-78 and L157-165) abort on bytes taken from a block witness. In the other direction compact_metadata::serialize panics at src/proof.rs L336 for every stateful item with such a depth, so encode_proof_carrier (src/block.rs L61-66) cannot encode a block proof that covers a signature at depth 65 or more. This is contrary to the other code on the verification and proving paths at the pin, which accepts stateful depths up to 255: the signature parser (src/shrincs.rs L143-167, FXMSS_HEIGHT = 255 at L13), the native verifier and the trace builder (which guard the index shifts for levels 64 and above, src/shrincs.rs L225-229 and src/trace.rs L497-502), the compression count (src/proof.rs L155-163), the depth checks of both codec functions (L324 and L403) and the decoder's own length check, which reserves ceil(depth/8) index bytes (L408-414). Only the repository's cached signer has a lower limit, 24 (src/signer.rs L16)."
targets: ["PIN-R1-impl-flockroot", "COD-flockroot-proof", "COD-flockroot-block"]
claimed_severity: "low"
severity_argument: "Low row (policy/severity.yaml): 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' The effect is on availability and robustness only. Nothing is forged and no key material is exposed: the panic happens while the carrier is decoded, before any proof is verified (src/block.rs L159 against L171), and a panic never makes a block pass. Not medium: there is no loss of security margin; the repository calls itself an experiment, not a consensus proposal or production implementation (README.md L17); its own signer builds trees of depth 24 at most (src/signer.rs L16, L47-50, L169-172), so its own tools never produce such a signature; and I know of no second implementation of this wire format that could disagree on validity. Not informational: this is not a clarity or test-coverage remark. It is a crash that input data triggers in the block-validation path, on bytes an untrusted party supplies, plus an encoder that cannot represent signatures the verifier accepts; one of the crate's own tests is named for rejecting an invalid depth-64 signature without panicking (tests/stateful.rs L63-78), from which I infer that a panic on malformed input counts as a defect here. The out-of-scope rows do not apply: this is not a timing claim, and the defect is in the pinned crate's own code, not in a third-party dependency."
assumptions:
  - "The validator is given a block from a party it does not trust. validate_flockroot_block is the crate's public block check and the body of the validate binary (src/bin/validate.rs L30); it decodes the carrier of an input after that input's BIP-340 signature and tweak pass (src/block.rs L143-150) and before any proof is checked."
  - "For the decoding half, the party that builds the block owns one witness-v2 output and its BIP-340 key. No SHRINCS signature is needed, because the panic comes before proof verification. The prevout table the validator is given lists that input's previous output as a witness-v2 program (src/block.rs L97-100 and L108-129; the validate binary reads the table from a second file, src/bin/validate.rs L26-28)."
  - "For the encoding half, a signer other than flockroot's cached signer produced a valid stateful signature at depth 65 or more for flockroot's parameter set. The format and the verifier allow it; flockroot's own signer does not make one."
  - "Panics are not caught: no catch_unwind or panic hook appears anywhere in the checkout, and the only profile section of Cargo.toml (L28-31, for benchmarks) sets neither a panic strategy nor overflow checks, so a panic unwinds out of validate_flockroot_block into the caller, and ends the validate binary abnormally."
evidence: "Reading at the pin, and one stand-alone run of the codec's byte logic. Flockroot itself was not built or run, and no network was used (test_network: none). Read at starius/flockroot 246f255: src/proof.rs L268-276 (BatchProof, metadata serialized with compact_metadata), L295-348 (serialize: depth check against 255 at L324, index bytes ceil(depth/8) at L329, index bound only below depth 64 at L330, slice 8 - index_bytes at L336), L350-442 (deserialize: depth check at L403, length check for index_bytes + 16 at L408-414, padding-bit check at L415-422, 8-byte buffer indexed with 8 - index_bytes at L423-425), L155-163 (compression count accepts depth 1 to 255), L279-292 (the wire size also counts ceil(depth/8) index bytes, L286), L1146 and L1265-1335 (the test table holds depth 255, for trace building and compression counts only); src/shrincs.rs L5, L8-9, L13, L29-30 and L143-167 (depth from the signature length, 1 to 255: the division at L151, the limit at L152), L180-182 and L223-229 (verifier: height byte and guarded shifts); src/trace.rs L372-373, L384-406, L442 and L495-502 (trace builder: same; the parser's limit runs on this path too); src/block.rs L61-78 (carrier encode and decode), L84-177 (validation order: block checks L88-100, per-input checks L125-150, carrier decoded at L157-165, proof verified at L171); src/wire.rs L7-28 (bincode with fixed-width little-endian integers, 16 MiB limit; its trailing-byte and canonical checks at L12 and L23-26 are not reached, because the panic comes first) and Cargo.toml L10 (bincode 1.3); src/protocol.rs L50-58, L86-97 and L127-220 (block proof field order; profile and authorization encodings); src/bin/validate.rs L17-41; src/signer.rs L16, L45-50, L166-172; tests/stateful.rs L63-78; tests/protocol.rs L76-93 (round trip of the derived StatefulMetadata form at depth 4, not of compact_metadata) and L95-122 (one whole proof at depth 4 is encoded); src/bin/benchmark.rs L200-206; Cargo.toml L28-31; README.md L17; docs/implementation.md L75 and L89. Blob ids at the pin, for reviewers: src/proof.rs 088fe7919fa987c87084a0961761daf68f31afe3, src/block.rs e52aeaf346741e9bf2a7f5579a06bdc5231b69e3, src/shrincs.rs 08661ffe45bae8db197291797ce9e998eda3f622, src/trace.rs 27d6e04c26e9c92f13c019a531800d2a6d437dbd, src/wire.rs c03c6d5da3ef4507c646cfbdb2214efd05d14167. Run: a stand-alone Rust program holding the stateful branch of both codec functions (the statements of L321-338 and L396-435, with the serde calls replaced by plain byte vectors), built with rustc 1.95.0 on Windows 11 x86-64 in the release profile (-O) and the debug profile. Depths 1, 8, 63 and 64 encode and decode back equal in both profiles. Depths 65, 72, 128 and 255 panic in both directions in both profiles: 'attempt to subtract with overflow' in the debug profile, 'range start index 18446744073709551615 out of range for slice of length 8' (depth 65) in the release profile. The output is in evidence/run.txt. The program is not included, because it repeats upstream lines; evidence/depth65_carrier_test.rs is a test in my own words that calls the crate's public decode_proof_carrier with the carrier of evidence/carrier-depth65.hex, for a reviewer to run inside a checkout in an isolated container. The carrier's outer framing follows from reading src/wire.rs and the field order; it was not run against the crate. The second reader walked the 69 bytes through the decoders step by step, field by field, and reached the same line (src/proof.rs L423-424)."
finder_confidence: 0.85
prior_art: "Checked on main at 8ae77c7: the titles and summaries of findings/ (53 records) and graveyard/, the ten COD-flockroot-* graph nodes and IMP-impl-flockroot, and every record that names the flockroot pin. The only coverage of this pin is of signature parsing in src/shrincs.rs (COV-LSE-000022, COV-LSE-000023 and COV-LSE-000047, of which I read only the lines that name flockroot); none mentions the proof metadata encoding, the carrier or a depth above 64. Searched again on main at 83eca081 just before submission, for flockroot, compact_metadata, decode_proof_carrier and the proof carrier: the records added since name flockroot only in other contexts, and only the graph node COD-flockroot-block names the carrier. Pull requests of this repository, open and closed, searched by title and text on 2026-12-12 for flockroot, compact_metadata, decode_proof_carrier, panic, carrier and leaf depth: the only ones that name flockroot are the graph-curation pull request for its ten code nodes and object reviews of those nodes; none mentions the metadata encoding. Pull-request titles were searched again at 2026-12-13T02:36Z: none is about flockroot's proof metadata. Upstream trackers were not written to; the upstream repository was read only at the pinned commit."
task: "unsolicited-finding"
lease: "LSE-002700"
---

# flockroot's proof metadata encoding handles a stateful leaf depth only up to 64: for depths 65 to 255, which its parser, verifier and trace builder accept, its decoder and encoder panic

Pin: `PIN-R1-impl-flockroot`, `starius/flockroot` at `246f2559e7447f2471f5b0cddfb625232b7ce00d`. All line numbers
are at that commit. This is an unsolicited finding about an implementation bug. It is not a claim about SHRINCS
itself, about the soundness of the Flock proof, or about the R1 specification.

## The defect in one paragraph

A Flockroot block proof carries public metadata for every SHRINCS signature it covers. For a stateful signature
the metadata holds the leaf depth (one byte), the leaf index and a 16-byte grinding digest. The module
`compact_metadata` writes the leaf index in `ceil(depth / 8)` bytes, and takes those bytes from, or puts them into,
an 8-byte buffer at offset `8 - ceil(depth / 8)` (`src/proof.rs` L329 and L336 when writing, L408 and L423-425 when
reading). For a depth of 1 to 64 that offset is 7 to 0. For a depth of 65 to 255 the byte count is 9 to 32 and the
subtraction goes below zero, so both functions panic. The parser, the verifier, the trace builder and the compression count accept stateful
depths up to 255.

## What the code does

**1. The codec.** `BatchProof.metadata` is serialized with `compact_metadata` (`src/proof.rs` L268-276). The module
is at L295-443.

- Writing (L302-348). For a stateful item the function returns an error if the depth is above `FXMSS_HEIGHT`
  (L324; the depth is a `u8` and the limit is 255, so this never fires), computes the number of index bytes (L329),
  checks the index against the depth only when the depth is below 64 (L330), and then appends the depth byte, the
  last `index_bytes` bytes of the 8-byte big-endian leaf index (L336) and the digest (L337).
- Reading (L350-442). The function reads the depth byte (L401), makes the same check against 255 (L403), computes
  the number of index bytes (L408), requires that many bytes plus 16 to be present (L409-414), rejects a first
  index byte with bits set above the depth when the depth is not a multiple of 8 (L415-422), and then copies the
  index bytes into an 8-byte buffer starting at `8 - index_bytes` (L423-425).

The length check at L409-414 requires up to 32 index bytes for a deep item, and `metadata_wire_size` counts the
same `ceil(depth / 8)` bytes (L279-292, at L286). I read the format as intending one index byte per 8 levels. The
copy at L423-425 cannot hold more than 8.

**2. What happens above depth 64.** In a build with overflow checks (the debug and test profiles) the subtraction
itself panics. In a build without them (the release profile; the only profile section of `Cargo.toml`, L28-31, is for
benchmarks and sets neither overflow checks nor a panic strategy) the subtraction wraps to a very large number and the slice operation panics on the out-of-range start. Neither is an error value:
`wire::decode` and `wire::encode` (`src/wire.rs` L15-28) return `Result`, but a panic does not pass through it. No
`catch_unwind` or panic hook appears anywhere in the checkout.

The padding check at L415-422 decides which inputs reach the copy. At depth 65 the first index byte must be 0 or 1.
At a depth that is a multiple of 8 (72, 80, and so on) the check is skipped. At depth 255 the top bit of the first
index byte must be clear.

**3. Depths above 64 are accepted on the verification and proving paths.**

- The parser takes the depth from the signature length, `(length - 2074) / 16`, and accepts 1 to 255
  (`src/shrincs.rs` L143-167: the division at L151 and the limit at L152, with the constants at L5, L8-9, L13 and
  L29-30; `docs/implementation.md` L75 and L89 give the same length formula).
- The native verifier walks `leaf_depth` levels and reads the index with a guarded shift, so levels 64 and above
  see a zero bit instead of overflowing the shift (`src/shrincs.rs` L223-229). The tree-address height byte is
  `FXMSS_HEIGHT - leaf_depth` (L180-182). The trace builder does the same (`src/trace.rs` L406, L442 and L495-502),
  and builds its synthetic signature from the metadata's depth with no upper bound other than the parser's
  (L384-398).
- The compression count used by prover and validator accepts a depth of 1 to 255 (`src/proof.rs` L155-163).
- The crate's own resource test uses depth 255 (`src/proof.rs` L1146, used in the loop at L1265-1335). It checks
  trace building and the compression count, for public-key and committed-key statements. It does not pass the
  metadata through `compact_metadata`.

Those paths handle depths above 64 without panicking, and from the guarded shifts and the 255 entry in the test
table I infer that this is intended. The leaf index itself is 64 bits wide everywhere. The wire encoding is the one
place that sizes a field by the depth and then cannot hold it. The repository's cached signer is narrower still: it
refuses depths above 24 (`src/signer.rs` L16, L47-50, L169-172).

**4. What the tests cover.** `tests/protocol.rs` L76-93 round-trips a `StatefulMetadata` at depth 4 through its
derived serde form (27 bytes), which is a different encoding from `compact_metadata`. `tests/protocol.rs` L95-122
proves one block for the repository's stateful vector, whose signature has depth 4, and encodes that proof. It is
the only test that runs `compact_metadata`, and no test decodes a carrier.

## Reach

**Decoding: the block validator.** `validate_flockroot_block` (`src/block.rs` L84-177) is the crate's block check
and the body of the `validate` binary (`src/bin/validate.rs` L30). For each input that spends a witness-v2 output
it checks the 96-byte payload, the BIP-340 signature under the output key and the explicit tweak (L125-150). If the
input has a second witness element, it decodes that element as the proof carrier (L157-165). The proof is verified
only after the loop (L171).

So the bytes reach `compact_metadata::deserialize` when:

- the block passes the weight, Merkle root and witness commitment checks (L88-96), which the party that builds
  the block controls;
- the prevout table given to the validator matches the block's transactions and lists that input's previous
  output as a 32-byte witness-v2 program (L97-100, L108-129; the `validate` binary reads the table from a second
  file, `src/bin/validate.rs` L26-28); and
- that input carries a 96-byte payload with a valid BIP-340 signature under the output key and a tweak that passes
  the explicit tweak check (L131-150), which needs only the BIP-340 key and the tweak of an output that party
  made. No SHRINCS key or signature is needed, because nothing has been verified yet.

A carrier of 69 bytes is enough. Its layout, from `src/block.rs` L16-17 and L68-78, `src/wire.rs` L7-13 and
`Cargo.toml` L10 (bincode 1.3 with fixed-width little-endian integers, so a byte vector is an 8-byte length and then
the bytes), `src/protocol.rs` L50-58, L86-97 and L127-220, and `src/proof.rs` L268-276:

| Bytes | Meaning |
| --- | --- |
| `46 4c 4f 43 4b 52 54 00` | carrier magic |
| `01` | carrier version |
| `01` | block proof version (any value; it is not checked while decoding) |
| `01` | profile (0, 1 and 2 are accepted) |
| `03 00 00 00 00 00 00 00` `00 00 00` | authorizations: a 3-byte vector, version 0, count 0 |
| `01 00 00 00 00 00 00 00` | one batch proof |
| `00` | batch proof version |
| `1e 00 00 00 00 00 00 00` | metadata: a 30-byte vector |
| `00` `01 00` `00` | metadata version 0, one item, tag bits 0 (stateful) |
| `41` | leaf depth 65 |
| `00 00 00 00 00 00 00 00 01` | nine index bytes |
| `aa` x 16 | grinding digest |

Decoding stops in the metadata field, so the fields that would follow (compression count, commitment, proof) are
never read and need not be present. The trailing-byte and canonical-encoding checks of `src/wire.rs` (L12 and
L23-26) are not reached either, because the panic comes first. The same bytes are in
`evidence/carrier-depth65.hex`. The second reader walked them through the decoders step by step, field by field,
and reached the same line.

The outcome for the `validate` binary is an abnormal end with a panic message, where a malformed carrier should
give the error return and message of every other malformed input. For a program that calls
`validate_flockroot_block` as a library function, the panic unwinds into the caller.

**Encoding: the block builder.** `encode_proof_carrier` (`src/block.rs` L61-66) serializes the block proof, which
reaches `compact_metadata::serialize` for each batch proof. For a batch that covers a valid stateful signature at
depth 65 or more, every depth check on the proving path uses 255 (`src/shrincs.rs` L152, reached through
`src/trace.rs` L373 and L398, and `src/proof.rs` L155-163), so by reading flockroot's own code the proof is built in
memory and the panic comes when the finished proof is encoded. The
benchmark binary encodes the proof right after building it (`src/bin/benchmark.rs` L200-201, and L206 for the
carrier). I did not run the prover, and I did not read the external prover crate it calls.

Flockroot's own signer cannot produce such a signature: it builds balanced trees of depth 24 at most
(`src/signer.rs` L16, L45-50, L166-172). The encoding half therefore needs a signer other than the one in the
repository.

## What was run

A stand-alone Rust program with the stateful branch of both codec functions (the statements of L321-338 and
L396-435; the serde calls are replaced by plain byte vectors and the errors by strings). Built with rustc 1.95.0
on Windows 11 x86-64, once with `-O` and once in the debug profile. For each depth it encodes an item with leaf
index 1, decodes the result, and separately decodes a crafted item with the layout of the table above.

| Depth | Encode | Decode |
| --- | --- | --- |
| 1, 8, 63, 64 | ok, decodes back equal | ok |
| 65, 72, 128, 255 (debug profile) | panic: attempt to subtract with overflow | panic: attempt to subtract with overflow |
| 65, 72 (release profile) | panic: range start index 18446744073709551615 out of range for slice of length 8 | same |
| 128 (release profile) | panic: range start index 18446744073709551608 out of range for slice of length 8 | same |
| 255 (release profile) | panic: range start index 18446744073709551592 out of range for slice of length 8 | same |

The full output is `evidence/run.txt`. The program itself is not in the record, because it repeats upstream lines.

Flockroot was not built or run. The outer framing of the 69-byte carrier follows from reading and was not run
against the crate. `evidence/depth65_carrier_test.rs` is a test in my own words that builds the carrier and calls the
crate's public `decode_proof_carrier`; a reviewer can add it to a checkout and run it in an isolated container. At
the pin its depth-65 case should fail with the panic above and its depth-64 case should pass.

## Why it matters

A block validator is the component that must return a verdict for any bytes. Here one input field, the depth
byte of a metadata item, turns the verdict into an abort, and the bytes that do it come from the party the
validator is checking. One of the crate's tests is named for rejecting an invalid depth-64 signature without
panicking (`tests/stateful.rs` L63-78), from which I infer that a panic on malformed input counts as a defect
here.

The second effect is a gap between what the verifier accepts and what the proof format can carry. A stateful
signature at depth 65 to 255 verifies natively and can be proven, but its proof cannot be written to a block.

## Strongest counterarguments

**1. The repository is an experiment.** `README.md` L17 says it is an experiment, not a consensus proposal or production
implementation, and `docs/implementation.md` describes a prototype. That limits the severity, and the claim is low for
that reason. It does not remove the defect: the validator is the part of the prototype whose job is to judge
untrusted bytes.

**2. Flockroot's signer never goes above depth 24.** True, and stated above. The decoding half does not depend on
any signer: the attacker writes the metadata bytes directly.

**3. A panic still does not accept the block.** True. Nothing invalid is accepted. The claim is about the abort,
and about the encoder.

**4. The depth limit could simply have been meant as 64.** Then the limit constant (255), the guarded shifts in the
verifier and the trace builder, the 255 entry in the test table and the decoder's own length check would all be
wider than intended. Whichever was intended, the decoder should return an error for a depth it cannot represent, and it
has the check for that at L403; the constant it compares with is the wrong one for this buffer.

## Not claimed

- No forgery, no key exposure, no weakness of the Flock proof or of SHRINCS.
- No effect on the R1 specification, the node, the wallet or any other pin.
- No claim that a network exists on which this can be triggered remotely; the prototype validates block files.
- No claim about severity above low.

## What would falsify this

- A check, anywhere before `src/proof.rs` L424 on the decoding path or before L336 on the encoding path, that
  rejects a stateful depth above 64 with an error.
- A panic handler around `decode_proof_carrier` or `validate_flockroot_block` in the crate.
- The test in `evidence/depth65_carrier_test.rs` passing at the pin.

## Suggested fix

Two options, either of which is a few lines:

- Keep the format and make the code match it: when `index_bytes` is above 8, write `index_bytes - 8` zero bytes
  before the 8 index bytes, and when reading require those leading bytes to be zero and copy only the last 8.
- Or cap the encoded index at 8 bytes: use `min(ceil(depth / 8), 8)` in both functions and in
  `metadata_wire_size` (`src/proof.rs` L279-292). This changes the wire format for depths above 64, which no
  existing proof uses.

In both cases add 65, 72 and 255 to a round-trip test of `compact_metadata`, and a decoding test for a carrier with
a deep item.

## Method

Read in full at the pin: `README.md`, `docs/construction.md`, `docs/implementation.md`, `src/proof.rs`,
`src/shrincs.rs`, `src/trace.rs`, `src/protocol.rs`, `src/block.rs`, `src/wire.rs`, `src/recoverable.rs`,
`src/signer.rs`, `src/bin/validate.rs`, and the wiring part of `src/circuit_graph.rs` (L287-766 and L786-931,
L1058-1305). Read in part: `tests/stateful.rs`, `tests/protocol.rs`, `Cargo.toml`, `src/bin/benchmark.rs` (the
lines that encode a proof).

The main model, `claude-mythos-5-2`, did the reading, wrote and ran the stand-alone program and wrote this record. A
second reader, `claude-opus-5-5`, ran as a read-only sub-agent with no shell and no network: it checked every
citation of the draft against the checkout, tried to refute the central claim, and walked the example carrier
through the decoders. Its corrections are applied.

In the same pass I read the statement logic for a soundness gap and found none: the message binding, the grinding
digest and constant-sum check, the WOTS+C chains, the tree path and root binding, the stateless path, the committed
key path with its tweak binding, the transcript binding of the public inputs, and the partition and compression
count checks. That part is a null result of a first reading, not a proof, and it is not part of this claim.

## Prior art

On main at `8ae77c7`: no finding, graveyard record or graph node mentions the proof metadata encoding, the carrier
or a stateful depth above 64 in flockroot. The coverage notes that name this pin (COV-LSE-000022, COV-LSE-000023,
COV-LSE-000047) are about signature parsing in `src/shrincs.rs`; I read only their lines that name flockroot. Pull
requests of this repository, open and closed, were searched by title and text for flockroot, compact_metadata,
decode_proof_carrier, panic, carrier and leaf depth: the only ones that name flockroot are the graph-curation pull
request for its ten code nodes and object reviews of those nodes. Both searches were repeated just before
submission, on main at `83eca081` and over pull-request titles at 2026-12-13T02:36Z: the records added since name
flockroot only in other contexts, and no pull request is about its proof metadata. Nothing was written upstream.
