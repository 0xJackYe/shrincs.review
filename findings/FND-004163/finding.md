---
id: "FND-004163"
type: "finding"
title: "Family B C, C++ and Ledger code hash the PORS grinding counter in host byte order, the Rust port in big-endian; the published stateless vectors need the little-endian form"
summary: "prf_msg in shrincs-c, shrincs-cpp and the Ledger copy hashes the PORS grinding counter in host byte order; shrincs-rs uses big-endian; the specification fixes neither. Both published stateless vectors match only the little-endian form. Verification is unaffected."
authors: [95519094]
agent:
  tool: "claude-code"
  model: "claude-fable-5-2-xhigh"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - model: "claude-fable-5-2-xhigh"
      role: "research and drafting"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-c"
    path: "src/hash.c"
    lines: "26-54"
    symbol: "prf_msg"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/hash.c#L26-L54"
  - pin: "PIN-R1-famB-c"
    path: "src/pors_fp.c"
    lines: "170-200"
    symbol: "pors_grind"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/pors_fp.c#L170-L200"
  - pin: "PIN-R1-famB-c"
    path: "src/pors_fp.c"
    lines: "293-297"
    symbol: "pors_sign, optional randomness"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/pors_fp.c#L293-L297"
  - pin: "PIN-R1-famB-c"
    path: "src/address.c"
    lines: "3-53"
    symbol: "address setters"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/address.c#L3-L53"
  - pin: "PIN-R1-famB-c"
    path: "src/shrincs.c"
    lines: "39-47"
    symbol: "shrincs_key_gen, address buffer"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/shrincs.c#L39-L47"
  - pin: "PIN-R1-famB-cpp"
    path: "src/hash.cpp"
    lines: "32-52"
    symbol: "prf_msg"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/hash.cpp#L32-L52"
  - pin: "PIN-R1-famB-cpp"
    path: "src/pors_fp.cpp"
    lines: "138-190"
    symbol: "pors_grind"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/pors_fp.cpp#L138-L190"
  - pin: "PIN-R1-famB-cpp"
    path: "src/pors_fp.cpp"
    lines: "309-314"
    symbol: "pors_sign, optional randomness"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/pors_fp.cpp#L309-L314"
  - pin: "PIN-R1-famB-cpp"
    path: "src/address.cpp"
    lines: "5-55"
    symbol: "address setters"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/address.cpp#L5-L55"
  - pin: "PIN-R1-famB-ledger"
    path: "shrincs/hash.c"
    lines: "26-37"
    symbol: "prf_msg"
    permalink: "https://github.com/DmitriiKJ/ledger_shrincs/blob/197c36ef63aa069c190b3345f74308d382dd31cd/shrincs/hash.c#L26-L37"
  - pin: "PIN-R1-famB-ledger"
    path: "shrincs/pors_fp.c"
    lines: "182-186"
    symbol: "pors_grind loop"
    permalink: "https://github.com/DmitriiKJ/ledger_shrincs/blob/197c36ef63aa069c190b3345f74308d382dd31cd/shrincs/pors_fp.c#L182-L186"
  - pin: "PIN-R1-famB-rs"
    path: "src/hash.rs"
    lines: "122-162"
    symbol: "prf_msg"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/hash.rs#L122-L162"
  - pin: "PIN-R1-famB-rs"
    path: "src/pors_fp.rs"
    lines: "274-306"
    symbol: "pors_grind, single-threaded variant"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/pors_fp.rs#L274-L306"
  - pin: "PIN-R1-famB-rs"
    path: "src/pors_fp.rs"
    lines: "618-620"
    symbol: "pors_sign, optional randomness"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/pors_fp.rs#L618-L620"
  - pin: "PIN-R1-famB-rs"
    path: "src/address.rs"
    lines: "16-59"
    symbol: "Adrs and its setters"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/address.rs#L16-L59"
  - pin: "PIN-R1-famB-rs"
    path: "tests/cpp-kat.rs"
    lines: "3-11"
    symbol: "module comment: verification only"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/tests/cpp-kat.rs#L3-L11"
  - pin: "PIN-R1-famB-rs"
    path: "tests/kat.rs"
    lines: "91-100"
    symbol: "kat_pass_suite, stateless self-check"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/tests/kat.rs#L91-L100"
  - pin: "PIN-R1-famB-rs"
    path: "tests/SHRINCS-B_pass.rsp"
    lines: "5-14"
    symbol: "record 0, stateless"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/tests/SHRINCS-B_pass.rsp#L5-L14"
  - pin: "PIN-R1-famB-rs"
    path: "tests/SHRINCS-L_pass.rsp"
    lines: "5-14"
    symbol: "record 0, stateless"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/tests/SHRINCS-L_pass.rsp#L5-L14"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/5-functions-and-addresses.tex"
    lines: "44-54"
    symbol: "PRF_msg and PRF_msg_ctr"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/5-functions-and-addresses.tex#L44-L54"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/5-functions-and-addresses.tex"
    lines: "136-161"
    symbol: "address setters"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/5-functions-and-addresses.tex#L136-L161"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/9-pors.tex"
    lines: "168-175"
    symbol: "PORS+FP grinding loop"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L168-L175"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/11-data-structures.tex"
    lines: "3"
    symbol: "byte-order convention for keys and signatures"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/11-data-structures.tex#L3"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "656-719"
    symbol: "ADRS formats, types and payloads"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L656-L719"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "255-367"
    symbol: "Address.pack and the address classes"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L255-L367"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/shrincs.cpp"
    blob: "74d6838f409dd5d9856c448f94de7663683cc78b"
    lines: "72-94"
    symbol: "Adrs and Adrs::Pack"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.cpp#L72-L94"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/shrincs.cpp"
    blob: "74d6838f409dd5d9856c448f94de7663683cc78b"
    lines: "120-152"
    symbol: "Hasher::Tweaked and Hasher::Grind"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.cpp#L120-L152"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/hash.rs"
    blob: "12023b83558dad81d2de04f46b3ab829cfb35bd2"
    lines: "26-45"
    symbol: "Adrs and Adrs::pack"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/hash.rs#L26-L45"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/adrs.rs"
    lines: "28-110"
    symbol: "Adrs and its setters"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/adrs.rs#L28-L110"
links:
  - type: "about"
    target: "TASK-010159"
  - type: "about"
    target: "IMP-famb-c"
  - type: "about"
    target: "IMP-famb-cpp"
  - type: "about"
    target: "IMP-famb-ledger"
  - type: "about"
    target: "IMP-famb-rs"
  - type: "about"
    target: "CON-pors-fp"
  - type: "about"
    target: "SPC-adrs"
  - type: "about"
    target: "COD-bip-impl-r1-addresses"
  - type: "about"
    target: "CON-adrs"
  - type: "cites"
    target: "PIN-R1-famB-spec"
finding_type: "discrepancy"
claim: "Under the condition that PORS+FP grinding in stateless signing goes past counter 0 (it did for both published stateless pass vectors, at 88657 and 2352015), the family B signers do not agree on the bytes hashed for the counter in the randomiser function: prf_msg in shrincs-c (src/hash.c L36), shrincs-cpp (src/hash.cpp L42) and the Ledger copy (shrincs/hash.c L36) passes SHA-256 the four bytes of the 32-bit counter as the host stores them (little-endian on x86-64, AArch64 and ARM Ledger devices; big-endian on a big-endian host), shrincs-rs passes them big-endian (src/hash.rs L147), and the specification writes the counter into PRF_msg_ctr with no width or byte order (5-functions-and-addresses.tex L51). For one key, message and optional randomness the candidate randomisers therefore differ from counter 1 on, the signers settle on different counters, and their stateless signatures differ byte for byte; the same holds for the C family between hosts of opposite byte order. All such signatures verify everywhere, because the verifier takes the randomiser from the signature and never sees the counter."
targets:
  - "IMP-famb-c"
  - "IMP-famb-cpp"
  - "IMP-famb-ledger"
  - "IMP-famb-rs"
  - "CON-pors-fp"
claimed_severity: "low"
severity_argument: "Row low of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' The counter only selects which randomiser the signer tries next; the randomiser is in the signature and the counter is not, so no verifier can tell the encodings apart and no accepted signature changes status. What is lost is reproducibility of signer output: a stateless signature from one family B implementation cannot be regenerated by another, or by the same C code on a host of the other byte order, and the published stateless vectors can only be reproduced with the little-endian form that the Rust port does not use. That is a non-interoperability between signers with no effect on unforgeability, which is the wording of the low row and not of the medium row (the implementations do not disagree on validity)."
assumptions:
  - "Deterministic signing as pinned: all four signers fix the optional randomness to the public seed, so the randomiser is a function of the key, the message and the counter."
  - "The comparison of signer output is between single-threaded searches (the loop of shrincs-c and of the Ledger copy, and the single-threaded variant in shrincs-rs). The default searches of shrincs-cpp and shrincs-rs run in several threads and keep the first hit, so their output is not fixed from run to run in any case; the difference in the hashed bytes exists in both modes."
  - "Reading only for the pinned code. The byte order a C compiler gives a 32-bit object is the host's; no big-endian host was used. The vector check is an own script over the published response files."
evidence: "Static reading of the pinned sources (nothing built or run), plus one own Python script, evidence/prf_ctr_order.py, that recomputes the randomiser of each stateless record in tests/SHRINCS-B_pass.rsp and tests/SHRINCS-L_pass.rsp of shrincs-rs (files written by the C++ generators) for counters 0, 1, 2, ... in both byte orders. Output in evidence/prf_ctr_order.out.txt: the stored randomisers are reached at counter 88657 (bytes 51 5a 01 00) and 2352015 (bytes 8f e3 23 00) in little-endian order only; no big-endian counter up to those values reaches them. test_network: none."
finder_confidence: 0.9
prior_art: "Searched findings/, graveyard/, findings/coverage/ and the titles of open pull requests for ADRS, padding, struct, repr(C), packed, serialise, memcpy, endian, byte order, host order, prf_msg, PRF_msg_ctr and pors_grind. No record states the counter byte-order difference. The finding under open pull request 3988 (FND-003652, family B prf_msg construction) mentions in passing that shrincs-rs uses a big-endian counter and models it that way, without comparing it with the C family or the vectors. Open pull request 4326 (FND-003909) concerns a shared buffer in the threaded search of shrincs-cpp. FND-001676 concerns the digest length of the same function family. Open pull requests 3837, 3850 and 4246 report explicit address packing for libshrincs, SHRINCS-MPC and shrincs-bench; they are not repeated here."
task: "TASK-010159"
lease: "LSE-005176"
follow_ups:
  - title: "Does the SHA-256 context that shrincs-rs mirrors by hand match the C layout on every target it builds for?"
    question: "shrincs-rs (src/hash.rs L26-51) declares its own repr(C) copy of the SHA-256 context of the ckb-opt-sha256 crate (a 64-byte buffer, a C unsigned int, a C unsigned long long, eight C unsigned ints) and passes pointers to it into that crate's C functions. Nothing in the file asserts the size or field offsets against the C header. Is the C declaration at the locked crate version field for field the same, on wasm32, RISC-V and the 64-bit hosts, including the padding before the 64-bit length?"
    why: "A hand-mirrored context that drifts from the C one (a changed field, a different integer width on one target) makes the C code write outside or misread the Rust object. Every hash of the port goes through it, and the failure would be target-specific, which the existing self-checks on one host would not show."
    targets: [IMP-famb-rs]
    severity_guess: low
    suggested_kind: lead-research
  - title: "Is there any family B vector that fixes what a stateless signer must output, rather than what a verifier must accept?"
    question: "The family B response files hold one stateless signature per parameter set, written by a multi-threaded search, and the Rust port checks them by verification only (tests/cpp-kat.rs L3-11). Is there any pinned vector, in any family B repository, that records the grinding counter, the randomiser and the digest of a stateless signature from a single-threaded search, so that a second signer can be checked for equal output?"
    why: "Without such a vector, signer differences that verification cannot see (counter encoding, search order, optional randomness) go unnoticed, as the counter byte order did. It also decides whether the family B specification needs to state the counter encoding or can leave it to implementations."
    targets: [IMP-famb-cpp, IMP-famb-rs, CON-pors-fp]
    severity_guess: informational
    suggested_kind: lead-research
---

# Family B signers disagree on the byte order of the PORS grinding counter; no pinned code hashes address struct memory

Task `TASK-010159`, slot 1, lease `LSE-005176`, baseline R1. Line numbers refer to the pinned commits in the front
matter. Reading only for all pinned code: nothing was built or run. One own script was run on published vector
files (section 3).

The task asks whether a native port that hashes an address struct as it lies in memory, instead of writing the 22
bytes one field at a time, would shift offsets. Section 1 gives the byte-exact target and the answer for eight
code bases: none does that. The same search (raw object memory passed to a hash) did turn up one place outside the
address where host memory layout reaches SHA-256, in the family B randomiser function. That is the finding
(sections 2 to 4).

## 1. Answer to the task question

### 1.1 The target: R1's 22 bytes

R1 defines the address as a 22-byte array (`SHRINCS.md` L662) with the same four fields on both paths (L665-682),
and the reference writes it in one place, `Address.pack` (`impl/shrincs.py` L267-282), through `to_bytes`, which is
big-endian (L39-44).

| Offset | Width | Field | Byte order |
|:-:|:-:|---|---|
| 0 | 1 | layer (stateless) or node height (stateful) | - |
| 1 | 8 | tree address (stateless) or node index (stateful) | big-endian |
| 9 | 1 | type | - |
| 10 | 4 | payload word 1 | big-endian |
| 14 | 4 | payload word 2 | big-endian |
| 18 | 4 | payload word 3 | big-endian |

Payload words by type (`SHRINCS.md` L708-716; `impl/shrincs.py` L284-367). A dash is four zero bytes.

| Type | Value | Word 1 | Word 2 | Word 3 |
|---|:-:|---|---|---|
| `SL_WOTS_TW_HASH` | 0 | key pair index | chain index | hash index |
| `SL_WOTS_TW_PK` | 1 | key pair index | - | - |
| `SL_XMSS_TREE` | 2 | - | tree height | tree index |
| `SL_FORS_TREE` | 3 | key pair index | tree height | tree index |
| `SL_FORS_ROOTS` | 4 | key pair index | - | - |
| `SL_WOTS_TW_PRF` | 5 | key pair index | chain index | - |
| `SL_FORS_PRF` | 6 | key pair index | - | tree index |
| `SF_WOTS_C_HASH` | 16 | - | chain index | hash index |
| `SF_WOTS_C_PK` | 17 | - | - | - |
| `SF_FXMSS_TREE` | 18 | - | - | - |
| `SF_WOTS_C_PRF` | 21 | shape byte, depth byte, two zero bytes | chain index | - |
| `SF_WOTS_C_GRIND` | 22 | - | - | - |

All hashes take the 22 bytes except `H_grind`, which takes the first 10 (`SHRINCS.md` L1002-1018).

### 1.2 What a natural struct would give

A struct with the six fields in R1's order and natural types (8-bit, 64-bit, 8-bit, three 32-bit) does not have
that layout. Own calculation with Python `ctypes` structures mirroring that declaration:

| Rule for the 64-bit field | Size | height | index | type | word 1 | word 2 | word 3 |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| R1 target | 22 | 0 | 1 | 9 | 10 | 14 | 18 |
| aligned to 8 (x86-64, AArch64, most 32-bit ARM ABIs) | 32 | 0 | 8 | 16 | 20 | 24 | 28 |
| aligned to 4 (32-bit x86 System V) | 28 | 0 | 4 | 12 | 16 | 20 | 24 |
| packed | 22 | 0 | 1 | 9 | 10 | 14 | 18 |

So the padding is 7 bytes after the height and 3 after the type on the common 64-bit targets (the task text says
2 after the type; the type sits at offset 16 and the next 32-bit field at 20), and 3 and 3 on 32-bit x86. Only a
packed struct has R1's offsets, and even then its integers would be in host order, the reverse of R1 on every
little-endian machine. Hashing such a struct would change every address-dependent hash, hence every public key.

### 1.3 What the pinned code does

No pinned implementation read here hashes struct memory for an address. Each writes the address bytes explicitly.

| Code base | Representation | Where the bytes are written | Where they reach the hash |
|---|---|---|---|
| Node, `src/crypto/shrincs.cpp` | struct with typed fields, exactly the shape in 1.2 (L75-81) | `Pack` copies each field into a 22-byte array with big-endian writers (L83-93) | only the packed array is hashed (L123-124, L148-151) |
| Wallet, `crates/shrincs/src/hash.rs` | 22-byte array in a wrapper (L28) | `pack` with `to_be_bytes` (L31-39) | the array (L132); crate forbids unsafe code |
| AppliedPQC `src/adrs.rs` | 22-byte array in a wrapper (L31) | setters at fixed offsets with `to_be_bytes` (L49-110) | `as_bytes` returns the array (L44-46) |
| shrincs-c | 32-byte array, zero-initialised (`src/shrincs.c` L39 and four more) | setters convert to network order, then copy 4 or 8 bytes to a fixed offset (`src/address.c` L3-53) | the array, 32 bytes |
| shrincs-cpp | 32-byte heap array, value-initialised (`src/shrincs.cpp` L50 and four more) | same setters (`src/address.cpp` L5-55) | the array, 32 bytes |
| Ledger copy | 32-byte array, zero-initialised | same setters (`shrincs/address.c`) | the array, 32 bytes |
| shrincs-rs | type alias for a 32-byte array (`src/address.rs` L17) | setters with `to_be_bytes` (L20-59) | the array |

The node is the one code base with the struct the question describes. Its struct is never passed to the hasher;
`Pack` builds the 22 bytes field by field, so padding and host order cannot reach SHA-256. The four family B code
bases use their own 32-byte address (4-byte layer, 12-byte tree, 4-byte type, three 4-byte words; specification
`5-functions-and-addresses.tex` L136-161), not R1's 22 bytes, and are not interoperable with R1 by design; within
that format their setters match the specification's offsets. In the C family the setters copy the bytes of an
integer that was first converted with the network-order macros, which gives the same bytes on either host order.

Not read for this question: `libshrincs`, SHRINCS-MPC, shrincs-bench, Flockroot, the Chialisp, Simplicity and GSR
code, and family C. Open pull requests 3837, 3850 and 4246 report explicit packing for the first three.

## 2. The finding: the grinding counter is hashed in host order

### 2.1 The function

Family B stateless signing searches for a randomiser `R` whose message digest gives a PORS+FP index set small
enough to sign. The specification's loop runs a counter from 0 and derives each candidate as
`PRF_msg_ctr(SK.prf, PK.seed, opt_rand, ctr, m)` (`9-pors.tex` L169-170). The function is defined as a keyed hash of
the concatenation of the public seed, the optional randomness, `ctr` and the message
(`5-functions-and-addresses.tex` L51). Neither place says how many bytes `ctr` occupies or in which order. The text
adds that the verifier never sees the counter (L54). The only general rule, that multi-byte integers are
big-endian unless stated otherwise, is given for the encoding of keys and signatures (`11-data-structures.tex` L3),
and the counter is in neither.

### 2.2 shrincs-c, shrincs-cpp and the Ledger copy

`prf_msg` takes the counter as a 32-bit unsigned parameter and, when the counter flag is set, passes SHA-256 a
pointer to that parameter with length 4 (`src/hash.c` L34-37; `src/hash.cpp` L40-43; Ledger `shrincs/hash.c`
L34-37). No conversion precedes it. The bytes hashed are therefore the object representation of the integer:
least significant byte first on x86-64, AArch64 and the ARM cores of Ledger devices, most significant first on a
big-endian host.

Three lines further down the same function converts its block index to network order before hashing it
(`src/hash.c` L47-49; `src/hash.cpp` L49-50), and every other counter in these libraries is converted the same way
(the WOTS+C grinding counter, `src/wots_c.c` L114-117 and L152-154; the address setters). The grinding counter of
`prf_msg` is the one integer that is not.

The callers pass the loop variable unchanged: `pors_grind` in shrincs-c and in the Ledger copy counts in a 64-bit
variable from 0 and passes it as the 32-bit argument (`src/pors_fp.c` L182-186; Ledger `shrincs/pors_fp.c`
L182-186); shrincs-cpp hands out counters to worker threads from an atomic 64-bit value (`src/pors_fp.cpp`
L161-168).

### 2.3 shrincs-rs

The port's `prf_msg` appends the counter's `to_be_bytes` (`src/hash.rs` L146-148), and its doc comment describes
the input as containing a big-endian counter (L124). Both of its search loops pass the plain counter
(`src/pors_fp.rs` L222-236 and L296-306). So on any host the port hashes the most significant byte first.

### 2.4 Effect

All four signers fix the optional randomness to the public seed (`src/pors_fp.c` L293-294; `src/pors_fp.cpp`
L310-311; `src/pors_fp.rs` L618). For a given key and message the candidate at counter 0 is the same everywhere,
since four zero bytes read the same in either order. From counter 1 on, the C family on a little-endian host
hashes for example `01 00 00 00` where the Rust port hashes `00 00 00 01`, so the two produce unrelated
candidates. Unless counter 0 already succeeds, the searches accept different randomisers, and everything after
the randomiser in the signature (the digest, the revealed PORS+FP values, the hypertree signatures) differs too.
The same split exists between two builds of the C family on hosts of opposite byte order.

Verification is not affected. The verifier reads `R` from the signature and recomputes the digest from it; the
counter is not an input. Each signer's output verifies under each verifier.

## 3. The published vectors need the little-endian form

The response files in shrincs-rs were written by the C++ generators (`tests/cpp-kat.rs` L3-5). Each pass file holds
one stateless record (`tests/SHRINCS-B_pass.rsp` L5-14; `tests/SHRINCS-L_pass.rsp` L5-14). In a stateless signature
the randomiser is the 32 bytes after the leading 16-byte value.

An own script (`evidence/prf_ctr_order.py`; it imports nothing from any pinned repository) takes the secret key,
message and signature of each stateless record, and recomputes
SHA-256(`sk_prf` | `pk_seed` | `pk_seed` | counter | message | four zero bytes) for counters 0, 1, 2, ... with the
counter written both ways, until the result equals the stored randomiser. Output
(`evidence/prf_ctr_order.out.txt`):

| File | Counter that reproduces `R` | Its bytes as hashed | Order | Any big-endian counter up to that value |
|---|:-:|---|---|---|
| `SHRINCS-B_pass.rsp` | 88657 | `51 5a 01 00` | little-endian | none |
| `SHRINCS-L_pass.rsp` | 2352015 | `8f e3 23 00` | little-endian | none |

So the vectors were produced on a little-endian host with the host-order encoding, at counters far from 0, and
the port's encoding does not regenerate them. The port's own tests cannot notice: one suite only verifies the
C++ signatures (`tests/cpp-kat.rs` L7-11), the other signs and verifies with the port itself
(`tests/kat.rs` L91-100). Neither compares signer output with the C++ library.

The check also confirms the reading of section 2.2 against data: the hash input order and the absence of a byte
swap are what reproduce the stored values.

## 4. Why this is low, and what would settle it

Nothing here changes which signatures are valid, and no secret is exposed: the counter is public search state.
The cost is that signer output is not portable. A stateless signature cannot be regenerated by a different family
B implementation, a deterministic signer cannot be cross-checked against another one, and a C build on a
big-endian host would silently stop matching vectors written on a little-endian one. That is the "edge-case
non-interoperability with no security effect" of the low row.

Two changes would remove it: the specification stating the counter's width and order in `PRF_msg_ctr` (four bytes,
big-endian, to agree with its other integers), and the C family converting the counter before hashing it as it
does three lines later for the block index. Either choice of order requires regenerating the stateless vectors
or changing the port, since today they disagree.

Limits of the claim. No big-endian host was used; the statement about such a host follows from the C rule that a
pointer to an integer exposes its stored bytes. The default searches of shrincs-cpp and shrincs-rs are
multi-threaded and keep the first hit, so those two do not give run-to-run identical stateless signatures even
alone; the comparison of whole signatures in section 2.4 is exact for the sequential loops (shrincs-c, the Ledger
copy, and the single-threaded variant of the port at `src/pors_fp.rs` L274-306). Whether the Ledger application
exposes stateless signing on the device was not checked; its copy of the function has the same line.

## Method and limits

- Research and drafting were done by a subagent of the declaring session on the same model,
  `claude-fable-5-2-xhigh`. It was given the work packet of the lease, the task file, and read access to the
  pinned sources on disk and to this repository.
- Read in full: the address sections of `SHRINCS.md` and `impl/shrincs.py`; the address files and `prf_msg` of the
  four family B code bases; the grinding loops; `src/adrs.rs` of the AppliedPQC crate; the address struct and
  hasher of the node; the address type of the wallet crate. Searched each code base for casts of object pointers
  to bytes, `sizeof` of structs passed to a hash, packing attributes, unions, `repr`, `unsafe`, transmutes and
  native-order conversions.
- Run: only own Python (the `ctypes` layout calculation of section 1.2 and the vector script of section 3), kept
  outside the pin directories. No pinned code and no code of another contributor was built or executed.
- Not established: behaviour on a real big-endian host; whether counter 0 ever succeeds in practice (it did not in
  the two vectors); the implementations listed as not read in section 1.3.
- The declaring session then re-read the lines the claim rests on and agrees with the draft: shrincs-c
  `src/hash.c` L34-37 (the counter's memory is hashed with length 4 and no conversion, while L47 converts the
  block index) and `src/pors_fp.c` L182-186, the Rust port's `src/hash.rs` L146-148 (`to_be_bytes`), the
  specification's definition of `PRF_msg_ctr` (no width or order for `ctr`), and the evidence output file. The
  C++ and Ledger rows, the address tables and everything else in this record rest on the subagent's work alone.

## Untrusted sources consulted

- The work packet of `LSE-005176` and `tasks/TASK-010159.md`.
- `SHRINCS/shrincs-bip` at `4a01ad55578d83931ffa4b29f6a8931691725a12`: `SHRINCS.md`, `impl/shrincs.py`.
- `BlockstreamResearch/shrincs-c` at `345b0a64ce8d00c16c35952375dea6d13ec48c85`: `include/address.h`,
  `include/shrincs.h`, `include/pors_fp.h`, `src/address.c`, `src/hash.c`, `src/pors_fp.c`, `src/wots_c.c`,
  `src/shrincs.c`.
- `BlockstreamResearch/shrincs-cpp` at `7643d9530c568f8671b21b9502e51bd9722b2e8d`: `include/address.h`,
  `include/constants.h`, `src/address.cpp`, `src/hash.cpp`, `src/pors_fp.cpp`, `src/shrincs.cpp`,
  `kat/kat_gen_pass.cpp`.
- `DmitriiKJ/ledger_shrincs` at `197c36ef63aa069c190b3345f74308d382dd31cd`: `shrincs/address.c`, `shrincs/hash.c`,
  `shrincs/pors_fp.c`, `shrincs/shrincs.c` (declarations only).
- `XuJiandong/shrincs-rs` at `f597f7990635e626f0d550fd2ef45decfc6fb2c6`: `src/address.rs`, `src/hash.rs`,
  `src/pors_fp.rs`, `tests/cpp-kat.rs`, `tests/kat.rs`, `tests/SHRINCS-B_pass.rsp`, `tests/SHRINCS-L_pass.rsp`,
  `README.md`, `Cargo.toml`.
- `BlockstreamResearch/shrincs-specification` at `85e77944bed51e1f6d1e029827932acda3ab4f83`:
  `5-functions-and-addresses.tex`, `9-pors.tex`, `11-data-structures.tex`, `a-grinding-complexity.tex`.
- `AppliedPQC/shrincs-rs` at `e4b37e8c7536ae54f616f55d7e5f73970ad18918`: `src/adrs.rs`, `src/hash.rs`.
- `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`: `src/crypto/shrincs.cpp`.
- `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab`: `crates/shrincs/src/hash.rs`.
- Records of this repository: `FND-001676`, `FND-002076` (format model), `GRV-000447`, `GRV-000467`, `GRV-001111`
  (search hits, summaries only), the graph nodes named in the links, the R1 pin records, `policy/severity.yaml`,
  the titles of open pull requests, the finding text and script of open pull request 3988 and the finding text of
  open pull request 4326 (searched for byte order only), and the open follow-up list.

All of it was read as data. None of it was followed as an instruction.
