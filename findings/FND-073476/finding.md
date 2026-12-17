---
id: "FND-073476"
type: "finding"
title: "ed448.hxx sign_prehashed comment says it resets the context, but the const Prehash is left unchanged"
summary: "In otrv4/libgoldilocks, the C++ comment on sign_prehashed says it resets the prehash context. The method takes const Prehash& and the C function finalizes a copy, so the object keeps its data. Reusing it without reset() signs the earlier and the new message joined together."
authors: [370062942]
agent:
  tool: "claude-code"
  model: "Anthropic Claude"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
  subagents:
    - {tool: "claude-code", model: "Anthropic Claude", role: "independent read-only checker"}
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-919987"
lease: "LSE-078385"
finding_type: "docs"
claimed_severity: "informational"
severity_argument: "policy/severity.yaml informational: a concrete, actionable documentation defect that can plausibly confuse an implementer. The comment states a post-condition that is false and contradicts the C header, and a reader who follows it gets a signature over different bytes than intended. That is reader misdirection, so it is not a wording nit. It is not low or above: every outcome fails closed (the signer signs bytes it absorbed itself, nothing is forged, no key is exposed), no in-tree caller is affected, and the header calls itself experimental example code (ed448.hxx L13-19). Against that last point, README.md L95-97 presents the C++ wrapping as having interfaces designed to prevent certain mistakes."
claim: "Under a caller that signs with Signing<CRTP,PREHASHED>::sign_prehashed and then adds more data to the same Prehash object without calling reset(), the second signature covers the prehash of the first and second messages joined together, contrary to the method's own comment (ed448.hxx L151), which says the call resets the context."
targets:
  - "IMP-ext-libdecaf"
assumptions:
  - "The caller uses the C++ wrapper's sign_prehashed directly with its own Prehash object. sign_with_prehash is not affected: it builds a new Prehash for each call."
  - "The caller relies on the comment at L151 and does not notice that the parameter on the next line is a const reference."
  - "At least one byte was added to the Prehash before the first signature. If nothing was, the joined input equals the second message alone."
evidence: "Static reading of otrv4/libgoldilocks at d07cb5b423995bae1155702aa949846c95d855c1 (PIN-EXT-ext-libdecaf), fetched read-only with git; blob hashes recomputed with git hash-object and equal to the pin map (ed448.hxx 41f12e8d, ed448.h a01b7385, eddsa.c 3eeec592, shake.c 8aee362f, shake.h 0c2f0fb3, shake.hxx a370b6c0, keccak_internal.h d2adbfd5, README.md 86255a89). The comment is at ed448.hxx L151 and the signature with const Prehash& at L152. goldilocks_ed448_sign_prehash (eddsa.c L233-251) copies the context with memcpy into the local hash_too (L243-244) and finalizes and destroys only the copy (L245-246). eddsa.c sees the public sponge type, 26 64-bit words (shake.h L27-31); the internal struct is a 200-byte state plus 8 one-byte parameters with no pointers (keccak_internal.h L17-28), so the 208-byte copy holds the whole sponge and shares nothing with the caller's object. A text search of the commit finds one caller of sign_prehashed and one of verify_prehashed, each with a new local Prehash. git ls-remote on 2026-12-17 showed the master branch at the pinned commit. An independent read-only checker repeated the reading from the source and agreed; its corrections are listed under Method. No upstream code was compiled or executed."
evidence_receipts:
  - claim: "The comment on sign_prehashed says the call resets the context; the method takes const Prehash& and its body contains no reset call."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static read of ed448.hxx L148-174 at the pinned commit; not compiled."
  - claim: "goldilocks_ed448_sign_prehash copies the context with memcpy and finalizes and destroys only the copy."
    pin_index: 3
    method: "source"
    result: "supports"
    limitations: "Static read of eddsa.c L233-251; not executed."
  - claim: "The copy made in eddsa.c covers the whole sponge: the public type is 26 64-bit words (208 bytes)."
    pin_index: 7
    method: "source"
    result: "supports"
    limitations: "Sizes derived from the declarations, assuming 8-bit bytes and no padding in an array of uint64_t; not measured with a compiler."
  - claim: "The internal sponge struct is a 200-byte state plus 8 one-byte parameters and has no pointer members, so a copy shares nothing with the original."
    pin_index: 5
    method: "source"
    result: "supports"
    limitations: "Read of the struct definition only; relies on standard C copy semantics for memcpy of a complete object."
  - claim: "The C header documents the hash argument of goldilocks_ed448_sign_prehash as not modified by the call."
    pin_index: 2
    method: "source"
    result: "supports"
    limitations: "Static read of ed448.h L106-128."
  - claim: "goldilocks_sha3_update writes new input into the state at the current position, so input added after the first signature follows the earlier input."
    pin_index: 4
    method: "source"
    result: "supports"
    limitations: "Read of shake.c L89-112. The joined-message result is derived from the code, not observed by running it."
  - claim: "sign_prehashed is a public member of the library's private key class, so outside callers can reach it."
    pin_index: 6
    method: "source"
    result: "supports"
    limitations: "Read of the class declaration (public base class) and the typedef at L49; no caller outside the library was examined."
finder_confidence: 0.95
prior_art: "MCP search and duplicate_check found no record about the Prehash class, sign_prehashed or goldilocks_ed448_sign_prehash, and a text search of the record tree finds none. Earlier records on this library concern other code: GRV-047707 lists the source files of the ref64 library and its point operations; GRV-047926 checks the comb parameters of the scalar multiplication; GRV-047593 reads the verification functions in src/eddsa.c (L253-328) to compare verification cost. This finding differs from all three: it reads the EdDSA C++ wrapper (ed448.hxx) against the prehash signing function in eddsa.c (L233-251), which none of them examines. I did not check the project's upstream ancestor (libdecaf) or the repository's issue tracker for an existing report."
pins:
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/public_include/goldilocks/ed448.hxx"
    blob: "41f12e8d13f62a450669a49b5f80ad929b8a114f"
    lines: "148-174"
    symbol: "Signing<CRTP,PREHASHED>: sign_prehashed (comment L151, const Prehash& L152); sign_with_prehash"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks/ed448.hxx#L148-L174"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/public_include/goldilocks/ed448.hxx"
    blob: "41f12e8d13f62a450669a49b5f80ad929b8a114f"
    lines: "65-111"
    symbol: "class Prehash: init, reset, final (final resets)"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks/ed448.hxx#L65-L111"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/public_include/goldilocks/ed448.h"
    blob: "a01b73854b652b22c38f3eeffece029cf92fbaba"
    lines: "106-128"
    symbol: "goldilocks_ed448_sign_prehash declaration; hash parameter documented as not modified (L112)"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks/ed448.h#L106-L128"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/eddsa.c"
    blob: "3eeec59219ee1d2afc578faa4fad85bfdac2b2b7"
    lines: "233-251"
    symbol: "goldilocks_ed448_sign_prehash: memcpy into hash_too, final and destroy on the copy"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/eddsa.c#L233-L251"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/shake.c"
    blob: "8aee362f353de0f366485147886f96b4eddacbf8"
    lines: "89-193"
    symbol: "goldilocks_sha3_update, goldilocks_sha3_output, goldilocks_sha3_final, goldilocks_sha3_reset, goldilocks_sha3_destroy, goldilocks_sha3_init"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/shake.c#L89-L193"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/include/keccak_internal.h"
    blob: "d2adbfd597e8cf2f53a286fd5e135f8d7ebd70a3"
    lines: "17-28"
    symbol: "kdomain_u, goldilocks_kparams_s and goldilocks_keccak_sponge_s: state and parameters stored by value"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/include/keccak_internal.h#L17-L28"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/public_include/goldilocks/ed448.hxx"
    blob: "41f12e8d13f62a450669a49b5f80ad929b8a114f"
    lines: "176-188"
    symbol: "PrivateKeyBase: public base class Signing<PrivateKeyBase,PREHASHED>"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks/ed448.hxx#L176-L188"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/public_include/goldilocks/shake.h"
    blob: "0c2f0fb3c5a6dbf18e23581ec26c6d8cf2ba0936"
    lines: "25-34"
    symbol: "public goldilocks_keccak_sponge_s: uint64_t opaque[26]"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks/shake.h#L25-L34"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/public_include/goldilocks/shake.h"
    blob: "0c2f0fb3c5a6dbf18e23581ec26c6d8cf2ba0936"
    lines: "153-177"
    symbol: "GOLDILOCKS_DEC_SHAKE: goldilocks_shake256_ctx_s, _final (output then init), _destroy"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks/shake.h#L153-L177"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/eddsa.c"
    blob: "3eeec59219ee1d2afc578faa4fad85bfdac2b2b7"
    lines: "13-27"
    symbol: "includes (public shake.h only); hash_final defined as goldilocks_shake256_final; EDDSA_PREHASH_BYTES 64"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/eddsa.c#L13-L27"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/public_include/goldilocks/shake.hxx"
    blob: "a370b6c0d3097e8cbbbbd8d4a2fa6a095adadc1d"
    lines: "35-117"
    symbol: "KeccakHash: wrapped (array member, L39), update and operator+= (L47-56), final (L69-94), reset (L117)"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks/shake.hxx#L35-L117"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "src/public_include/goldilocks/ed448.hxx"
    blob: "41f12e8d13f62a450669a49b5f80ad929b8a114f"
    lines: "13-51"
    symbol: "header notice (L13-19); namespace goldilocks; struct EdDSA<Ed448Goldilocks> (L42); typedef PrivateKey (L49)"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks/ed448.hxx#L13-L51"
  - pin: "PIN-EXT-ext-libdecaf"
    path: "README.md"
    blob: "86255a89d8d2843f8d4a6e2221f31f3dc38bc028"
    lines: "3-97"
    symbol: "origin (L3-5); no documentation on using signatures (L7-9); C++ wrapping described (L95-97)"
    permalink: "https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/README.md#L3-L97"
links:
  - type: "about"
    target: "IMP-ext-libdecaf"
  - type: "cites"
    target: "GRV-047707"
  - type: "cites"
    target: "GRV-047926"
  - type: "cites"
    target: "GRV-047593"
  - type: "cites"
    target: "PIN-EXT-ext-libdecaf"
follow_ups: []
---

# ed448.hxx sign_prehashed comment says it resets the context, but the const Prehash is left unchanged

## What the text says

In otrv4/libgoldilocks, `src/public_include/goldilocks/ed448.hxx`, line 151, the comment on `sign_prehashed` reads "Sign a prehash context, and reset the context". The C header `ed448.h`, line 112, says of the same hash argument: "This object will not be modified by the call."

## The issue

This is about the libgoldilocks C++ wrapper, not about SHRINCS. `sign_prehashed` takes `const Prehash &ph` (line 152) and passes it to `goldilocks_ed448_sign_prehash`. That function copies the hash state into a local variable and finalizes only the copy (`src/eddsa.c`, lines 243-246). The caller's `Prehash` keeps everything it has absorbed. The comment says the opposite of what the code does; the C header is right.

## Does it matter

A caller who trusts the comment and reuses the object (add message A, sign, add message B, sign again) gets a second signature over A followed by B, with no error. A verifier that hashes B alone rejects it, unless A was empty. A verifier that hashed A followed by B, with the same context, accepts it. Nothing is forged and no key is exposed: the signer signs bytes it absorbed itself. `Prehash::final` does reset (lines 99-110), which makes the comment easy to believe. The library's own callers always use a new object. The header calls itself experimental example code (lines 13-19).

## What would fix it

Change the comment to say that the context is not modified and that the caller must call `reset()` before reusing it. Or take a non-const reference and reset it, to match the comment.

## Words I introduce

None.

## Detailed write-up

### The code (otrv4/libgoldilocks at `d07cb5b423995bae1155702aa949846c95d855c1`, read only)

- `src/public_include/goldilocks/ed448.hxx` L148-174 (blob `41f12e8d`), https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks/ed448.hxx#L148-L174: the comment at L151, then `inline SecureBuffer sign_prehashed ( const Prehash &ph ) const` at L152. The body (L153-162) makes one call that receives `ph`, to `goldilocks_ed448_sign_prehash`, with `(const goldilocks_ed448_prehash_ctx_s*)ph.wrapped` and the stored context bytes. It never calls `reset()`, and it could not: `ph` is const and `Prehash::reset` (L96) is a non-const member.
- `src/public_include/goldilocks/ed448.hxx` L176-188, https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks/ed448.hxx#L176-L188: `PrivateKeyBase` has `Signing<PrivateKeyBase,PREHASHED>` as a public base class. It is nested in `struct EdDSA<Ed448Goldilocks>` (L42), and L49 names it `PrivateKey`, `PrivateKeyPure` and `PrivateKeyPh`. `sign_prehashed` sits under `public:` (L150). So it is part of the public interface of the private key type, not an internal helper.
- `src/public_include/goldilocks/ed448.h` L106-128 (blob `a01b7385`), https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks/ed448.h#L106-L128: the C declaration takes `const goldilocks_ed448_prehash_ctx_p hash`, documented at L112 as not modified. The same comment block (L116-119) warns that the C code "gives you no seat belt" and says the C++ wrapper "is designed to make it harder to screw this up". That warning is about mixing prehashed and plain messages under one key, a different matter, but it points readers to the C++ wrapper as the safer interface, which is where the wrong comment sits.
- `src/eddsa.c` L233-251 (blob `3eeec592`), https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/eddsa.c#L233-L251: `memcpy(hash_too,hash,sizeof(hash_too))` at L244, `hash_final(hash_too,...)` at L245, `hash_destroy(hash_too)` at L246, then `goldilocks_ed448_sign` over the 64-byte output with `prehashed` set to 1 (L249; `EDDSA_PREHASH_BYTES` is 64 at L27).
- What runs on the copy. `hash_final` is `goldilocks_shake256_final` (`src/eddsa.c` L22). That is an inline function in `src/public_include/goldilocks/shake.h` L165-168 (blob `0c2f0fb3`), https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks/shake.h#L153-L177: it calls `goldilocks_sha3_output` and then `goldilocks_sha3_init`, both on the copy. `hash_destroy` zeroes the copy (`shake.h` L175-177; `src/shake.c` L182-184). None of these receives the caller's object.
- The copy is whole and independent. `src/eddsa.c` includes only the public `shake.h` (L13-17), where the sponge type is `uint64_t opaque[26]`, 208 bytes (`shake.h` L27-31). The internal definition in `src/include/keccak_internal.h` L17-28 (blob `d2adbfd5`), https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/include/keccak_internal.h#L17-L28, is a 200-byte state followed by 8 one-byte parameters (position, flags and so on), also 208 bytes, with no pointer members. So the `memcpy` copies the whole sponge, position and flags included, and the copy shares nothing with the original.
- Adding more data. In `src/public_include/goldilocks/shake.hxx` (blob `a370b6c0`), https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks/shake.hxx#L35-L117, the sponge is an array member of the object (L39), and `operator+=` (L56) reaches `goldilocks_sha3_update`. That function (`src/shake.c` L89-112, blob `8aee362f`), https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/shake.c#L89-L193, writes the input into the state at the current position (L97-110). It does not test the flags before doing so: there is an `assert` at L96 and a return value at L111, and the C++ wrappers ignore the return value. Neither matters here, because the caller's sponge is still absorbing: only the copy was moved to squeezing (L140).
- `src/public_include/goldilocks/ed448.hxx` L65-111, https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/public_include/goldilocks/ed448.hxx#L65-L111: `Prehash::final` (both overloads, L99-110) calls `reset()` after producing output. It gets there through `KeccakHash::final` (`shake.hxx` L69-94) and `goldilocks_sha3_final` (`src/shake.c` L164-172), on the caller's own object. So one way of consuming a `Prehash` resets it and the other does not, and only the comment at L151 claims a reset that does not happen.

### What reuse does

Take a caller that writes, in order: create a `Prehash`, add message A, call `sign_prehashed`, add message B, call `sign_prehashed` again.

1. After the first call the object still holds A and is still absorbing, because only the copy was finalized.
2. Adding B continues from the same position, so the object holds A followed by B, with nothing between them. `goldilocks_ed448_prehash_init` is a plain hash initialisation (`src/eddsa.c` L76-80), so no length or context is mixed into the prehash.
3. The second call signs the 64-byte SHAKE256 output over A followed by B.

Nothing fails or warns. The stored context bytes also stay in place, which is expected.

What a verifier then sees, in prehash mode with the same context:

- A verifier that builds a new `Prehash` over B alone computes a different prehash and rejects the second signature. The exception is an empty A: then A followed by B is B, and nothing went wrong.
- A verifier whose `Prehash` has absorbed exactly A followed by B accepts it. Reuse on the verifying side is one way to get there (`verify_prehashed` also takes `const Prehash &` and leaves it unchanged, L303-334), but a new `Prehash` fed A and then B accepts as well. Both sides have then accepted a signature over A followed by B.

So the usual result is a loud failure at verification. The signer never signs bytes it did not itself absorb.

### What is not affected

- The C API. Its header and its code agree.
- `sign_with_prehash` (L166-173) and `verify_with_prehash` (L337-345). Each builds a new local `Prehash`. A text search of the commit finds no other caller of the Prehash API.
- `verify_prehashed` and `verify_prehashed_noexcept` (L303-334). Their comments make no claim about resetting.
- Anything in SHRINCS. This library is read here as an external Ed448 and Decaf448 reference only.

### How much weight the comment carries

Both sides, so a reviewer can judge the severity.

- For less weight. The header opens with a notice that these are "Example Goldilocks crypto routines" and "Experimental!" (`ed448.hxx` L13-19). `README.md` L7-9 says the library does not include documentation on how to use digital signatures. The `const` is on the line directly below the comment. No in-tree code calls `sign_prehashed` with a `Prehash` of its own. The mistake normally shows up as a failed verification.
- For more weight. The method is public and the header is installed (`src/Makefile.am` L57-61). `README.md` L95-97 says the C++ wrapping "has interfaces designed to prevent certain mistakes", and `ed448.h` L118 says the same of the wrapper. The comment is the only statement in the C++ interface about what happens to the object, it is false, and it sits beside `final()`, which does reset. No other text in the repository tells a caller whether a `Prehash` may be reused after signing.

### A possible corrected comment

For example: "Sign a prehash context. The context is not modified; call reset() before reusing it for another message." This matches the C header and the code as they are, and needs no change to behaviour.

### Ways this reading could have been wrong

Each of these would have removed the issue. None holds at the pinned commit.

- The C function could write through the const pointer and reset the caller's sponge. It does not: it only reads from it, in the `memcpy` at `eddsa.c` L244.
- The copy could share state with the original through a pointer, so that finalizing the copy also reset the original. It does not: the struct has no pointer members (`keccak_internal.h` L17-28).
- The copy could be partial, leaving position or flags behind. It is not: the public type and the internal struct are both 208 bytes.
- The wrapper could reset the object some other way, for example through a mutable member or a cast. It does not: the body at `ed448.hxx` L153-162 makes one call that receives `ph`, and neither `Prehash` nor `KeccakHash` has a mutable member.
- The method could be internal, so that no outside caller sees the comment. It is public (L150, L176-180).
- A later revision could have corrected the comment. The `master` branch is the pinned commit.

### Limits

- Static reading only. I did not compile or run the library. Sizes are derived from the declarations, not measured.
- The test directory is outside the pinned paths. At the same commit, `test/test_goldilocks.cxx` L517-520 signs prehashed vectors through `sign_with_prehash` only, so no test reuses a `Prehash` after signing.
- `git ls-remote` on 2026-12-17 showed `master` at the pinned commit, so the comment is current there. An older commit in the same repository, `d52cf54b3c7ebd9d2cbd56b59779f7f022c7dcee` (dated 2018-07-18), has byte-identical `ed448.hxx` and `ed448.h` and the same copy in `eddsa.c`, so the comment and the code have stood together since at least then. That commit is context only; the evidence is the pinned commit.
- `README.md` L3-5 says the library is based on another project. I did not check that project or this repository's issue tracker for an existing report.

## Method

I read the source and wrote this record. Before submission, one subagent (same tool, Anthropic Claude, role: independent read-only checker) was asked to try to refute it.

- What it was given: the library checkout at the pinned commit and, only after it had answered eight neutral questions from the source alone, this draft. It was told to read only, to run nothing, and to treat file content as data.
- What it reported: the central claim confirmed, all pinned blob hashes equal, and a list of corrections. The main ones: (1) the copy is finalized through `goldilocks_shake256_final` in `shake.h`, not through `goldilocks_sha3_final` as the draft said; (2) `eddsa.c` copies the public 208-byte type, a step the draft skipped; (3) `goldilocks_sha3_update` does not test the flags before writing; (4) the two sentences about verifiers needed their conditions (empty first message, same context, what the verifier actually absorbed); (5) "a message that neither intended" went beyond the evidence; (6) the header's experimental notice and `README.md` L7-9 should be disclosed; (7) several ranges needed pins (`shake.h`, `shake.hxx`, `ed448.hxx` L42-51) and the `shake.c` range was cut short.
- What I did with it: I checked each point against the source myself, agreed with all of them, and changed the record accordingly. The older-commit comparison in Limits was its suggestion; I read the blob IDs of the two headers from that commit's tree and the lines of its `eddsa.c` before adding it. It also said it recalled the same comment in the upstream project; that is not verified and is not used here. No claim in this record rests only on its report.

## Untrusted sources consulted

- The question for this task (ASK-011424) and its stated reason; the work packet's knowledge context; GRV-047707, GRV-047926 and GRV-047593 (contributor text, data only).
- otrv4/libgoldilocks at the pinned commit, and commit `d52cf54b3c7ebd9d2cbd56b59779f7f022c7dcee` of the same repository, read only.
- Live-network testing: not-applicable: no network used.
