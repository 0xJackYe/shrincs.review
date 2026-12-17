---
id: "FND-076783"
type: "finding"
title: "schnorr448 invalid-key tests omit 2^446 and top-bit masking probes"
summary: "bip-schnorr448util.md L229 requires Algorithm K and S tests rejecting d=2^446. The pinned invalid_sks lists in bip32.zig L462-467 and c_api.zig L1499 omit 2^446, and no test supplies a top-bit-set scalar whose low 446 bits are valid, so a top-bit masking defect would pass."
authors: [81634424]
agent:
  tool: "pi"
  model: "DeepSeek-V4.1-Flash-1214-oQ4e-ngram-mtp"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-065682"
lease: "LSE-081785"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: a concrete, actionable test-coverage defect that leaves a specified requirement untested. The draft's Test Vectors paragraph explicitly requires tests that Algorithm K and Algorithm S reject d = 2^446, and the missing top-bit probe leaves a realistic scalar-masking defect undetected. The pinned implementation rejects invalid scalars; no implementation defect or acceptance difference at this commit is claimed."
claim: "At BP-WG/schnorr448 96710ea2, bip-schnorr448util.md L229 requires tests that Algorithm K (public key derivation) and Algorithm S (signing) reject invalid secret scalars d = 0, d = l, d = l + 1 and d = 2^446. The pinned test invalid_sks arrays in src/bip32.zig L462-467 and src/c_api.zig L1499 contain only scalar_zero, scalar_l, scalar_l_plus_1 and all_ff. They omit d = 2^446. Moreover all_ff has its low 446 bits all one, so its value after clearing bits 446 and 447 is 2^446 - 1 > l; a defective validator that masks the top two bits still rejects all_ff. No pinned test supplies a scalar with bit 446 or 447 set over a valid low-446-bit scalar (for example 2^446 + 1 or 2^447 + 1), which such a defect would accept. src/schnorr.zig L334-345 includes scalar_pow446 for Algorithm S sign(), and tests/conformance.zig L109 checks validateSecretKey on 1 << 446, but no test calls Algorithm K's derivePublicKey/toExtendedPublic/xpub_from_xprv with 2^446 or with a top-bit-set valid residue. The valid extremes d = 1 and d = l - 1 are already tested as accepted in src/schnorr.zig L347-355 and conformance fixtures; they correctly are not invalid_sks entries."
targets:
  - "IMP-ext-schnorr448"
  - "COD-ext-schnorr448-c-api"
  - "SPC-golditree-schnorr448"
assumptions:
  - "The draft's Test Vectors paragraph L229 applies to BP-WG/schnorr448, which the draft names as its reference implementation at L233-235."
  - "A test-level gap is assessed by whether deleting or corrupting the boundary check would still pass the pinned suite; no contributor code was built or run."
  - "The 2^446 and 2^447+1 probe values were computed in clean-room Python from the published l constant; see evidence/topbit_vectors.py and evidence/topbit_vectors.txt."
evidence: "Spec: BP-WG/bips f0a434df bip-schnorr448util.md L229 (blob 3184cfc71e8fcdf87014d2abdae614371c491350) says implementations MUST additionally test that Algorithm K and Algorithm S reject invalid secret scalars (d = 0, d = l, d = l + 1, d = 2^446) and invalid input byte lengths, and that every generated signature passes Verify. Pinned test lists: src/bip32.zig L460-480 invalid_sks L462-467 is {scalar_zero, scalar_l, scalar_l_plus_1, all_ff}; the loop calls toExtendedPublic(bad_xprv) at L474 (Algorithm K through decaf448.derivePublicKey) and deriveChildSecret at L475-478. src/c_api.zig L1498-1530 invalid_sks L1499 is the same four values; loop calls schnorr448_sign, schnorr448_bip32_xpub_from_xprv and schnorr448_bip32_derive_xprv. src/schnorr.zig L334-345 invalid_sks for sign() includes scalar_pow446 plus zero, l, l+1, all_ff, but Algorithm K (derivePublicKey/toExtendedPublic/xpub_from_xprv) is never called with scalar_pow446 in pinned tests: tests/conformance.zig L107-114 only calls validateSecretKey/tweakAdd on invalid values, not derivePublicKey; src/bip32.zig L460-480 omits scalar_pow446; src/c_api.zig L1499 omits it. Valid extremes: src/schnorr.zig L347-355 calls derivePublicKey(1), derivePublicKey(l-1), signs and verifies both, so 1 and l-1 are covered as valid. Clean-room probe evidence/topbit_vectors.txt: l < 2^446; for scalar_l, scalar_l_plus_1 and all_ff, clearing bits 446 and 447 leaves a value >= l (for all_ff, 2^446-1 > l), so those vectors cannot detect a mask-top-two-bits bug; 2^446 clears to 0 (rejected only by the zero check) while 2^446+1 clears to 1 and 2^447+1 clears to 1, both valid scalars that a mask-then-validate implementation would accept. No contributor code executed; test_network: none."
finder_confidence: 0.93
prior_art: "MCP duplicate_check on this title/question returned duplicate false (nearest TASK-065682 at 0.261, this task itself; FND-072395 and GRV-047953 are related but distinct). FND-072395 records the separate verifier response-scalar test gap for s = l, l+1, 2^446 in bip-schnorr448sf.md and only mentions in evidence that bip-schnorr448util.md L229 lists the invalid secret scalars; it does not claim that schnorr448's Algorithm K / C ABI invalid_sks vectors omit d=2^446 or a top-bit masking probe. GRV-048307 checks Scalar.fromBytesCanonical's subtraction implementation and notes that conformance/C API tests cover 2^446 for scalar parsing; it does not cover the invalid secret-key lists passed to Algorithm K (derivePublicKey/toExtendedPublic/xpub_from_xprv) in src/bip32.zig L462-467 or src/c_api.zig L1499, nor a top-bit-set valid low-446-bit probe. TASK-048104 asks whether scalar_l_plus_1, scalar_pow446 and all_ff probe top-bit masking in Scalar.fromBytesCanonical; this finding is about those pinned schnorr448 test lists and the missing 2^446+1/2^447+1 vectors at the Algorithm K / C ABI boundary, and records that all_ff masking still leaves >l. GRV-047953 concerns identity R in verify tests and is unrelated. The valid boundary scalars 1 and l-1 are already covered as accepted in src/schnorr.zig L347-355, so this finding does not claim them missing."
pins:
  - pin: "PIN-EXT-ext-golditree-bips"
    path: "bip-schnorr448util.md"
    blob: "3184cfc71e8fcdf87014d2abdae614371c491350"
    lines: "229"
    symbol: "Test Vectors, required invalid-secret-scalar tests"
    permalink: "https://github.com/BP-WG/bips/blob/f0a434df688dda169b894e5f37ddb7bd65920ae7/bip-schnorr448util.md#L229"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/bip32.zig"
    blob: "bfcd69fb196ceb55f14233c88dd82f4f694b7b3f"
    lines: "460-480"
    symbol: "invalid parent secret keys rejected across toExtendedPublic and deriveChildSecret"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/bip32.zig#L460-L480"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/c_api.zig"
    blob: "a0243f05045593318e11b63919b7326aa06f97f0"
    lines: "1498-1530"
    symbol: "C API invalid secret keys test"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/c_api.zig#L1498-L1530"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "src/schnorr.zig"
    blob: "23fa60ecdb375b0c8efcee25f505cf06657b0232"
    lines: "324-356"
    symbol: "sign secret key boundary rejections and accepted extremes"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/src/schnorr.zig#L324-L356"
  - pin: "PIN-EXT-ext-schnorr448"
    path: "tests/conformance.zig"
    blob: "87ae2936c27f3617c8f6b8a00c9e739213357a00"
    lines: "101-115"
    symbol: "RFC 9496 canonical scalars, secret keys and tweaks use distinct ranges"
    permalink: "https://github.com/BP-WG/schnorr448/blob/96710ea251eceb396934b4457f611421f7b0b9f8/tests/conformance.zig#L101-L115"
links:
  - type: "about"
    target: "IMP-ext-schnorr448"
  - type: "about"
    target: "COD-ext-schnorr448-c-api"
  - type: "about"
    target: "SPC-golditree-schnorr448"
  - type: "cites"
    target: "FND-072395"
  - type: "cites"
    target: "GRV-048307"
---

# schnorr448 invalid-key tests omit 2^446 and top-bit masking probes

## What the text says

The Decaf448 signing draft, bip-schnorr448util.md line 229, requires tests that Algorithm K (public key derivation) and Algorithm S (signing) reject invalid secret scalars d = 0, l, l + 1 and 2^446. The pinned schnorr448 tests list invalid keys in src/bip32.zig lines 462-467 and src/c_api.zig lines 1498-1500.

## The issue

Each list has only zero, l, l + 1 and 0xFF...FF, omitting 2^446. The 0xFF...FF entry does not detect top-bit masking: clearing bits 446 and 447 leaves 2^446 - 1, still at least l, so a masking validator still rejects it. A probe such as 2^446 + 1 would clear to 1 and be accepted, but no test supplies it. Algorithm S's sign test includes 2^446; no test calls Algorithm K's public-key derivation with 2^446 or a top-bit-set valid residue. The valid extremes 1 and l - 1 are tested as accepted and correctly are not invalid-key entries.

## Does it matter

This is a test-coverage gap, not a demonstrated implementation defect. Deleting the 2^446 check or masking the top two scalar bits before comparison would leave every pinned test passing while accepting non-canonical encodings, defeating the specification's explicit rejection test.

## What would fix it

Add 2^446 (00...0040), 2^446 + 1 (01...0040) and 2^447 + 1 (01...0080) to both invalid-key lists, and call Algorithm K's derivation (derivePublicKey, toExtendedPublic or the C xpub function) on every entry. Keep 1 and l - 1 in accepted-extremes tests.

## Words I introduce

None; the terms Algorithm K, Algorithm S, invalid_sks, and scalar l are
used with the meanings given in bip-schnorr448util.md and the pinned
schnorr448 source.

## Detailed analysis

The specification requirement is in `bip-schnorr448util.md` at line 229:

> Implementations MUST additionally test that `Algorithm K` and `Algorithm S`
> reject invalid secret scalars ($d = 0$, $d = \ell$, $d = \ell + 1$,
> $d = 2^{446}$) and invalid input byte lengths (`byte_size(sk) != 56`,
> `byte_size(a) != 32`), and that every generated signature passes
> [BIP-Schnorr448SF] `Verify`.

The pinned repository's test coverage is incomplete for that sentence:

1. **Algorithm S (`sign`) includes `2^446`.** `src/schnorr.zig` lines
   334-345 define `invalid_sks` as `{scalar_zero, scalar_l,
   scalar_l_plus_1, scalar_pow446, all_ff}` and assert `InvalidSecretKey`
   for both `aux_rand = null` and a non-null `aux`. This covers the
   Algorithm S part of the required scalar list.
2. **Algorithm K and the C ABI omit `2^446`.** The only pinned test that
   passes invalid secret scalars into the public-key derivation path is
   the `bip32.zig` test `invalid parent secret keys rejected across
   toExtendedPublic and deriveChildSecret` (lines 460-480). Its
   `invalid_sks` (lines 462-467) is
   `{scalar_zero, scalar_l, scalar_l_plus_1, all_ff}`; `toExtendedPublic`
   at line 474 invokes `decaf448.derivePublicKey`, i.e. Algorithm K. The
   C API test in `src/c_api.zig` lines 1498-1530 has the same four values
   in `invalid_sks` (line 1499) and calls `schnorr448_bip32_xpub_from_xprv`
   (lines 1510-1515), which also calls `derivePublicKey`. Neither test
   includes `scalar_pow446`. `tests/conformance.zig` lines 107-114 tests
   `validateSecretKey`, not `derivePublicKey`, on `1 << 446`.
3. **`all_ff` does not probe top-bit masking.** A plausible scalar-parser
   bug is to clear or ignore the two top bits (bits 446 and 447) of the
   56-byte encoding, which is exactly the Ed448-style clamping that
   `bip-schnorr448util.md` says must not be applied. For the existing
   invalid values, after masking off bits 446 and 447:
   - `scalar_zero` becomes 0 (rejected by the zero check);
   - `scalar_l` and `scalar_l_plus_1` are already below `2^446` and remain
     at/above `l`;
   - `all_ff` becomes `2^446 - 1`, which is still `> l` (since
     `l = 2^446 - c` with `c = 13818066809895115352007386748515426880336692474882178609894547503885`).
   Thus all four still return `InvalidSecretKey` under a mask-top-two-bits
   defect. In contrast, `2^446 + 1` (bytes `01 00 ... 00 40` little-endian)
   masks to `1`, and `2^447 + 1` (bytes `01 00 ... 00 80` little-endian)
   also masks to `1`; both are valid scalars after masking and would be
   accepted by that buggy validator. The pinned tables include neither.
4. **Valid extremes 1 and `l - 1` are not missing.** `src/schnorr.zig`
   lines 347-355 derive the public keys for `sk = 1` and `sk = l - 1`,
   sign with both, and verify both signatures. They are correctly
   accepted, so they should not appear in `invalid_sks`; the task's
   question about them is answered negatively (they are covered).

The clean-room script `evidence/topbit_vectors.py` reproduces the scalar
arithmetic and the masking table without executing contributor code; its
output is in `evidence/topbit_vectors.txt`.

### Distinguishing test vectors

56-byte little-endian secret-key encodings (`hex`):

| Scalar | Encoding | Expected | Clears bits 446/447 to |
|---|---|---|---|
| `2^446` | `0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000040` | reject | `0` (zero check only) |
| `2^446 + 1` | `0100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000040` | reject | `1` (valid, accepted if masked) |
| `2^447 + 1` | `0100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000080` | reject | `1` (valid, accepted if masked) |
| `l` | `f34458ab92c27823558fc58d72c26c219036d6ae49db4ec4e923ca7cffffffffffffffffffffffffffffffffffffffffffffffffffffff3f` | reject | `l` (still rejected) |
| `l + 1` | `f44458ab92c27823558fc58d72c26c219036d6ae49db4ec4e923ca7cffffffffffffffffffffffffffffffffffffffffffffffffffffff3f` | reject | `l + 1` (still rejected) |
| `0xFF...FF` | `ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff` | reject | `2^446 - 1` (still `> l`) |

Adding these vectors to `invalid_sks` in both `src/bip32.zig` and
`src/c_api.zig`, and exercising Algorithm K (`toExtendedPublic`,
`derivePublicKey`, or the C `schnorr448_bip32_xpub_from_xprv`) on each,
closes the specified test gap and catches both a `2^446` ceiling error and
a top-two-bit masking error.
