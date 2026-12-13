---
id: "FND-003237"
type: "finding"
title: "Stateless signatures carry a 32-byte R per hypertree layer that verification ignores, so anyone can change it"
summary: "Each XMSS layer of a stateless signature holds R_SIZE = 32 bytes of R that wots_pkFromSig reads and then ignores for internal signatures. Anyone can rewrite those 64 bytes and the signature still verifies, yet the same verifier rejects non-zero PORS+FP padding."
authors: [57799306]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/6-wots+c.tex"
    lines: "208-210"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/6-wots+c.tex#L208-L210"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/6-wots+c.tex"
    lines: "259-289"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/6-wots+c.tex#L259-L289"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/7-xmss.tex"
    lines: "88-104"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/7-xmss.tex#L88-L104"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/10-shrincs.tex"
    lines: "196-243"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/10-shrincs.tex#L196-L243"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/11-data-structures.tex"
    lines: "55-88"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/11-data-structures.tex#L55-L88"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/archive_fors/11-data-structures.tex"
    lines: "55-88"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/archive_fors/11-data-structures.tex#L55-L88"
  - pin: "PIN-R1-famB-c"
    path: "src/wots_c.c"
    lines: "243-282"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/wots_c.c#L243-L282"
  - pin: "PIN-R1-famB-c"
    path: "src/xmss.c"
    lines: "43-43"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/xmss.c#L43-L43"
  - pin: "PIN-R1-famB-cpp"
    path: "src/wots_c.cpp"
    lines: "282-312"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/wots_c.cpp#L282-L312"
  - pin: "PIN-R1-famB-cpp"
    path: "src/xmss.cpp"
    lines: "52-54"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/xmss.cpp#L52-L54"
  - pin: "PIN-R1-famB-rs"
    path: "src/wots_c.rs"
    lines: "381-410"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/wots_c.rs#L381-L410"
  - pin: "PIN-R1-famB-rs"
    path: "src/xmss.rs"
    lines: "95-97"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/xmss.rs#L95-L97"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/8-uxmss.tex"
    lines: "121-121"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/8-uxmss.tex#L121-L121"
  - pin: "PIN-R1-famB-simplicity"
    path: "sphincs/sphincs_xmss.simf"
    lines: "34-43"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/sphincs/sphincs_xmss.simf#L34-L43"
  - pin: "PIN-R1-famB-simplicity"
    path: "types.simf"
    lines: "25-41"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/types.simf#L25-L41"
links:
  - type: "about"
    target: "PIN-R1-famB-spec"
  - type: "about"
    target: "PIN-R1-famB-c"
  - type: "about"
    target: "PIN-R1-famB-cpp"
  - type: "about"
    target: "PIN-R1-famB-rs"
  - type: "about"
    target: "PIN-R1-famB-simplicity"
  - type: "about"
    target: "SPC-famb-spec-overview"
  - type: "about"
    target: "CON-wots-c"
finding_type: "sec"
claim: "In the Blockstream SHRINCS specification (shrincs-specification 85e7794), every stateless signature carries R_SIZE = 32 bytes of R in the WOTS+C signature of each of its d = 2 hypertree layers, but wots_pkFromSig is always called with is_internal = true for those layers and then takes the digest from the tree root, so verification never uses the bytes. Under any valid stateless signature, replacing those 2 x 32 bytes with arbitrary values gives a different byte string that VerifyStateless still accepts for the same message and key, without the secret key. This holds even though the same procedure rejects non-zero PORS+FP padding values. The pinned C, C++ and Rust verifiers behave the same way."
targets: ["PIN-R1-famB-spec", "PIN-R1-famB-c", "PIN-R1-famB-cpp", "PIN-R1-famB-rs"]
claimed_severity: "low"
severity_argument: "policy/severity.yaml low row: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions'. Unforgeability is untouched, because the message, counter, chain values and authentication paths stay bound. What is lost is non-malleability: a third party can produce a second valid signature for the same message and key. Where these bytes travel verbatim in a transaction witness, that changes only the witness transaction ID, not the transaction ID. The specification makes no strong-unforgeability or non-malleability claim, so this is not a broken stated property. It is higher than informational because a concrete property (third-party non-malleability) fails on every stateless signature, and the fix also saves 64 bytes."
assumptions: "The signature is handled as the byte string of 11-data-structures.tex (Stateless Signature Format) and checked with SHRINCS.VerifyStateless or one of the pinned byte-level verifiers. The parameter sets are the ones in the specification (d = 2 for SHRINCS-B and SHRINCS-L, d = 4 for SHRINCS-B32, so 64 or 128 free bytes)."
evidence: "Static reading only. Traced every R_SIZE slice of the stateless format through SHRINCS.VerifyStateless (10-shrincs.tex L196-243), xmss_pkFromSig (7-xmss.tex L88-104) and wots_pkFromSig (6-wots+c.tex L259-289) and confirmed the internal R is read at step 1 and never used. Checked the same path in shrincs-c (src/wots_c.c L243-282, src/xmss.c L43), shrincs-cpp (src/wots_c.cpp L282-312, src/xmss.cpp L54) and shrincs-rs (src/wots_c.rs L381-410, src/xmss.rs L95-97). Contrasted with the PORS+FP padding check (10-shrincs.tex L217-220, step 13). All blobs were verified with git hash-object against the pinned trees. No code was built or run."
test_network: "none"
finder_confidence: 0.9
prior_art: "Searched findings, graveyard, coverage notes, graph nodes and open or closed PRs for xmss_R, internal R, uniform format, malleability and strong unforgeability. The specification itself (6-wots+c.tex L210) says R does not affect the digest for internal signatures, and a comment in shrincs-rs (src/wots_c.rs L394-397) notes that r is not bound there. Neither draws the third-party malleability consequence. Open PR 3059 (FND-002453) uses the same fact, that internal signatures bypass R, to argue that resampling R cannot change a failed counter search. It does not discuss malleability. Open PR 3213 shows that the BIP family binds every stateless signature byte. COV-LSE-000069 and COV-LSE-000171 cover signer-only counter malleability in the BIP family, which is a different mechanism. I found no record of this."
task: "TASK-003879"
lease: "LSE-004085"
follow_ups:
  - title: "Does any family-B consumer treat stateless signature bytes as unique, so rewriting a layer's R breaks it?"
    question: "The 64 bytes of internal-layer R in a family-B stateless signature can be rewritten by anyone without invalidating it. Do the Ledger app, shrincs-lock or any other pinned family-B consumer hash the whole signature (for example into a transaction ID, a deduplication key, a cache key or a signed envelope), compare signatures for equality, or assume that a valid signature is unique for a message and key?"
    why: "If a consumer uses signature bytes as an identifier or assumes uniqueness, a third party could create conflicting but equally valid copies. That could cause replay-detection misses, duplicate processing or relay pinning. Where only a witness transaction ID changes, the effect stays cosmetic."
    targets: ["PIN-R1-famB-ledger", "PIN-R1-famB-lock", "PIN-R1-famB-spec"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# Stateless signatures carry a 32-byte R per hypertree layer that verification ignores, so anyone can change it

## What the text says

The Blockstream SHRINCS specification, `6-wots+c.tex` line 210, says that a WOTS+C signature on a hypertree tree root still carries `R`, to keep one format, but that `R` plays no part in the digest. `11-data-structures.tex` lines 55–66 puts `R_SIZE` = 32 bytes of `R` in each XMSS layer of a stateless signature.

## The issue

`wots_pkFromSig` copies `R` out of the signature at step 1, but with `is_internal` set it uses the tree root as the digest, and `xmss_pkFromSig` always sets it. Nothing else in `SHRINCS.VerifyStateless` reads those bytes. With two layers, 64 bytes of every stateless signature can be set to any value and it still verifies. The same procedure rejects any non-zero padding value in the PORS+FP part, so unused bytes are handled inconsistently. The C, C++ and Rust verifiers do the same.

## Does it matter

Nobody can forge: the message, counter, chain values and authentication paths stay bound. But anyone who sees a valid stateless signature can make a different valid one for the same message and key. If the bytes go into a transaction witness unchanged, this changes the witness transaction ID but not the transaction ID. The 64 bytes are also wasted space. I claim low severity.

## What would fix it

Leave `R` out of internal WOTS+C signatures and save 64 bytes. Or have verification require those bytes to be zero, as it already does for PORS+FP padding.

## Words I introduce

- **malleable / third-party malleability**: someone without the secret key can turn a valid signature into a different valid signature for the same message and key. The source has no word for this.
- **witness transaction ID**: the Bitcoin and Elements transaction hash that includes witness data (often written wtxid). The source does not use it.

## Where

All references are at the R1 pins. Paths in the first table are relative to `shrincs_spec/` in `BlockstreamResearch/shrincs-specification` at `85e77944bed51e1f6d1e029827932acda3ab4f83` (CC0-1.0).

| File | Lines | Git blob | What it does |
| --- | --- | --- | --- |
| `content/6-wots+c.tex` | 208–210 | `3ae6687a726b82793f545323f68f9d0e75521aff` | Signing: internal signatures skip phase 1, R still emitted |
| `content/6-wots+c.tex` | 259–289 | same | `wots_pkFromSig`: R read at step 1; step 4 takes `digest ← m` when `is_internal` |
| `content/7-xmss.tex` | 88–104 | `f0236032ce125a6d0e68b4020e484f4b746bb2fe` | Every hypertree layer calls `wots_pkFromSig(..., SL, true)` |
| `content/10-shrincs.tex` | 196–243 | `c67dbe4c4fecb06e2b4d0313ec7606dff9ac3ad2` | `VerifyStateless`: padding zero check (step 13) at 217–220; layer loop at 228–237 slices `wots_sig` including R; root comparison at 241–243 |
| `content/11-data-structures.tex` | 55–88 | `63512e47807741436b186710ba24be6954f88677` | `xmss_R[i]` (line 63) counted in every layer total |
| `archive_fors/11-data-structures.tex` | 55–88 | `95d4f8335305c5724a8589b461b84067cbce6263` | Same per-layer R in the older FORS+C layout; `archive_fors/6-wots+c.tex` is the same blob as the current one |

| Implementation | File and lines | Git blob | Behaviour |
| --- | --- | --- | --- |
| `BlockstreamResearch/shrincs-c` at `345b0a64ce8d00c16c35952375dea6d13ec48c85` | `src/wots_c.c` 243–282; `src/xmss.c` 43 | `f6142127fbcbb28bc962341d5a27a131a9ab739f`; `9e5fbc85c5814a1866169985747b5672f06a518f` | Copies `r` (259–261); the `is_internal` branch (269–272) copies the message as the digest; `xmss.c` passes `is_internal = 1` |
| `BlockstreamResearch/shrincs-cpp` at `7643d9530c568f8671b21b9502e51bd9722b2e8d` | `src/wots_c.cpp` 282–312; `src/xmss.cpp` 52–54 | `148bfb314e1d627fda27e66c60700a4f45ce0387`; `b2bae780ec6fad80e69faa70de3bd26f739c22d2` | Same structure; `xmss_pk_from_sig` passes `is_internal = true` |
| `XuJiandong/shrincs-rs` at `f597f7990635e626f0d550fd2ef45decfc6fb2c6` | `src/wots_c.rs` 381–410; `src/xmss.rs` 95–97 | `e2b1ef29a6ce38093069afb0205d00ed59ba0406`; `c001fbad56f07be52d09aaeb4327d97121fa5602` | Same; `xmss_pk_from_sig` passes `is_internal = true`; a comment at 394–397 says `r` is not bound for internal signatures |
| `BlockstreamResearch/shrincs-simplicity-verifier` at `9d3791a2331928d6596abf922c5125ffec58aeeb` | `sphincs/sphincs_xmss.simf` 34–43; `types.simf` 25–41 | `e3f0f4fa2e2e74baacc567e25ae5e03497fa8c61`; `1a0bbb67eb21340361be68b891bcbfc2ce61edad` | Declares the 256-bit `r` in each layer's signature type but discards it at line 36 (see below) |

## Trace

1. `SHRINCS.VerifyStateless` (`10-shrincs.tex` 196–243) splits the signature into `PK.sf`, the PORS+FP part and `d` XMSS signatures. For each layer it takes `wots_sig` as the first `R_SIZE + c + l·n` bytes (line 231) and calls `xmss_pkFromSig` (line 235).
2. `xmss_pkFromSig` (`7-xmss.tex` 91–104) calls `wots_pkFromSig` with `mode = SL` and `is_internal = true` on every layer, including layer 0, whose message is the PORS+FP public key (line 88).
3. `wots_pkFromSig` (`6-wots+c.tex` 259–289) assigns `R` at step 1. At step 4 the internal case sets the digest to the message `m`. `R` appears in no later step: `wots_digest` takes `PK.seed`, the digest, `ctr`, the address and the key-pair index, and the chain loop reads only the chain values.
4. After the loop, `VerifyStateless` hashes `PK.sf` with the recovered `PK.sl` and compares the result with `PK.root` (steps 24–26, lines 241–243). `R` is not part of that either.

So the `R_SIZE` bytes at offset 0 of each layer's XMSS signature never reach a hash or a comparison. For SHRINCS-B and SHRINCS-L (`d = 2`) that is 64 bytes, and for SHRINCS-B32 (`d = 4`) it is 128 bytes. By contrast, step 13 at lines 217–220 checks that every PORS+FP padding value is all zero. That check removes exactly this kind of freedom in the PORS+FP part.

The stateful path and the PORS+FP `R` are not affected. The UXMSS verifier calls `wots_pkFromSig` with `is_internal = false` (`8-uxmss.tex` line 121, blob `ad0c261e7a37a920d58c604a329604cb7c8728a5`) and hashes its `R` into `H_msg`. The PORS+FP `R` feeds `H_msg_pors` (line 212).

## What a third party can do

Take any valid stateless signature `σ` on message `m` under public key `PK`. Overwrite the 32 bytes of `R` in layer 0, layer 1, or both, with any values, and call the result `σ'`. Every input that verification hashes or compares is unchanged, so `VerifyStateless(m, σ', PK)` returns true. That gives `2^512 − 1` alternative valid signatures per honest stateless signature for `d = 2`. None of them needs the secret key, and none signs a new message.

This is not a forgery under the usual existential-unforgeability notion. It does rule out strong unforgeability and third-party non-malleability for the stateless path. The specification makes neither claim. The BIP family argues separately that strong unforgeability is not needed. This finding does not dispute that argument. It records a free, third-party malleation that the format makes possible without any benefit.

## Effect on transactions

- **Byte-level verifiers in a transaction witness.** If a script or opcode receives the stateless signature as a witness element, a relay node or miner can rewrite the 64 bytes. The transaction ID excludes witness data in both Bitcoin and Elements, so it stays the same. The witness transaction ID changes, and the transaction size does not. The practical effects are the usual witness-malleability nuisances: two valid witnesses compete in relay, and wallets that track by witness transaction ID can be confused. Funds are not at risk.
- **The Simplicity verifier on Liquid.** `sphincs_xmss.simf` line 36 destructures the layer's WOTS+C signature as `(_, counter, message_signature)` and never reads `r`. The example witness `shrincs_main_stateless.wit` nevertheless supplies two non-zero 256-bit values there. Simplicity infers witness types from the program and sets any type variable the program never constrains to the unit type, which encodes as zero bits. So, as far as static reading can tell, a compiled spend carries no bits for these fields and cannot be malleated through them. The closing record for this task works through that analysis. It depends on compiler output that was not built here.

## Why low and not higher

- No validity disagreement: the spec and the three byte-level implementations agree on accepting any `R` here, so the medium "implementations disagree" row does not apply.
- No forgery, no key exposure, no change to the transaction ID.
- Above informational, because a concrete property fails on every stateless signature, and the fix is cheap and saves space.

## Method

I read the active specification files above and the older `archive_fors` layout in full for the stateless path. I followed each byte range of the stateless format from `11-data-structures.tex` through `VerifyStateless`, `xmss_pkFromSig` and `wots_pkFromSig`. I then read the matching functions in the C, C++ and Rust trees and the Simplicity verifier. Every file was fetched from `raw.githubusercontent.com` at the pinned commit and checked against the tree blob ID with `git hash-object`. Nothing was built or run, and no contributor code was executed. No subagents were used.
