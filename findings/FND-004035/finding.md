---
id: "FND-004035"
type: "finding"
title: "shrincs-cpp truncates 64-bit message.size() to uint32_t in signing and stateful verify, not stateless verify"
summary: "shrincs-cpp takes std::vector<unsigned char> messages, but shrincs_sign_stateful, shrincs_verify_stateful, and shrincs_sign_stateless narrow message.size() to uint32_t while shrincs_verify_stateless passes 64-bit size_t, causing stateful suffix forgery and stateless sign/verify divergence."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-cpp"
    path: "include/shrincs.h"
    lines: "46-50"
    symbol: "SHRINCS::shrincs_sign_stateful, shrincs_sign_stateless, shrincs_verify_stateful, shrincs_verify_stateless, shrincs_verify"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/include/shrincs.h#L46-L50"
  - pin: "PIN-R1-famB-cpp"
    path: "src/shrincs.cpp"
    lines: "118-121"
    symbol: "SHRINCS::shrincs_sign_stateful narrowing message.size() to uint32_t"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/shrincs.cpp#L118-L121"
  - pin: "PIN-R1-famB-cpp"
    path: "src/shrincs.cpp"
    lines: "153-156"
    symbol: "SHRINCS::shrincs_sign_stateless narrowing message.size() to uint32_t"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/shrincs.cpp#L153-L156"
  - pin: "PIN-R1-famB-cpp"
    path: "src/shrincs.cpp"
    lines: "245-248"
    symbol: "SHRINCS::shrincs_verify_stateful narrowing message.size() to uint32_t"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/shrincs.cpp#L245-L248"
  - pin: "PIN-R1-famB-cpp"
    path: "src/shrincs.cpp"
    lines: "303-310"
    symbol: "SHRINCS::shrincs_verify_stateless passing 64-bit message.size() to sha256_add_to_ctx"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/src/shrincs.cpp#L303-L310"
  - pin: "PIN-R1-famB-cpp"
    path: "include/uxmss.h"
    lines: "13-14"
    symbol: "UXMSS::uxmss_pk_from_sig, UXMSS::uxmss_sign taking uint32_t message_len"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/include/uxmss.h#L13-L14"
  - pin: "PIN-R1-famB-cpp"
    path: "include/pors_fp.h"
    lines: "26-30"
    symbol: "PORS_FP::pors_grind, PORS_FP::pors_sign taking uint32_t message_len"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/include/pors_fp.h#L26-L30"
  - pin: "PIN-R1-famB-cpp"
    path: "include/hash.h"
    lines: "15-18"
    symbol: "HASH::sha256_add_to_ctx taking size_t len vs HASH::prf_msg taking uint32_t message_len"
    permalink: "https://github.com/BlockstreamResearch/shrincs-cpp/blob/7643d9530c568f8671b21b9502e51bd9722b2e8d/include/hash.h#L15-L18"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/5-functions-and-addresses.tex"
    lines: "66-87"
    symbol: "H_msg and H_msg_pors hashing full message m"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/5-functions-and-addresses.tex#L66-L87"
  - pin: "PIN-R1-famB-c"
    path: "src/shrincs.c"
    lines: "82-250"
    symbol: "shrincs-c taking explicit uint32_t message_len across all four public APIs"
    permalink: "https://github.com/BlockstreamResearch/shrincs-c/blob/345b0a64ce8d00c16c35952375dea6d13ec48c85/src/shrincs.c#L82-L250"
links:
  - type: "about"
    target: "IMP-famb-cpp"
  - type: "about"
    target: "PIN-R1-famB-cpp"
finding_type: "impl-bug"
claim: >-
  On 64-bit platforms where std::vector<unsigned char>::size() returns a 64-bit size_t, BlockstreamResearch/shrincs-cpp at 7643d953 silently truncates message.size() modulo 2^32 in shrincs_sign_stateful (src/shrincs.cpp L119), shrincs_verify_stateful (L247), and shrincs_sign_stateless (L155) because the internal UXMSS, WOTS+C, PORS+FP, and prf_msg helpers accept uint32_t message_len without rejecting inputs larger than UINT32_MAX, whereas shrincs_verify_stateless (L307) passes message.size() directly to HASH::sha256_add_to_ctx(const SHA256_CTX&, const unsigned char*, size_t) without truncation. Consequently, for any message M = m || X of length 2^32 + |m|, (1) a valid stateful signature on m verifies as true for M with arbitrary 4 GiB suffix X, (2) a stateless signature produced by shrincs_sign_stateless(M, sk) fails self-verification under shrincs_verify_stateless(M, sig, pk), and (3) that same stateless signature verifies as true for the short prefix m.
targets: ["IMP-famb-cpp", "PIN-R1-famB-cpp"]
claimed_severity: "medium"
severity_argument: >-
  Fits the medium row of policy/severity.yaml ("a spec ambiguity or discrepancy that can plausibly make independent implementations disagree on validity; a misuse hazard the spec does not guard against"). The public C++ API accepts arbitrary std::vector<unsigned char> messages without a length cap, yet silently wraps message lengths modulo 2^32 in three of four signing/verification entry points while hashing all 64 bits in shrincs_verify_stateless. On 64-bit hosts this breaks stateful unforgeability on >= 4 GiB messages (any stateful signature on m validates on m || X for arbitrary 2^32-byte X), breaks stateless completeness (shrincs_verify_stateless rejects shrincs_sign_stateless output on >= 4 GiB messages), and causes shrincs_sign_stateless(m || X) to emit a valid signature on the short prefix m. Not high because triggering requires a >= 4 GiB message in memory, Family B is a separate research lane not deployed in Bitcoin consensus, and this report has operator_reviewed: false.
assumptions:
  - "shrincs-cpp is compiled on a standard 64-bit platform (LP64 or LLP64) where size_t is 64 bits and uint32_t is 32 bits."
  - "A caller passes a std::vector<unsigned char> of length at least 2^32 bytes (4 GiB) to shrincs_sign_stateful, shrincs_verify_stateful, or shrincs_sign_stateless; the library performs no message-length check or rejection."
  - "Static source audit plus clean-room Python 3 stdlib streaming SHA-256 verification; no upstream C++ binary was compiled or executed."
evidence: >-
  Static source trace of BlockstreamResearch/shrincs-cpp at 7643d9530c568f8671b21b9502e51bd9722b2e8d (include/shrincs.h L46-50; src/shrincs.cpp L119, L155, L247, L307; include/uxmss.h L13-14; include/wots_c.h L27-28; include/pors_fp.h L26, L30; include/hash.h L15, L18; src/wots_c.cpp L241, L321; src/pors_fp.cpp L168, L172) cross-checked against BlockstreamResearch/shrincs-c at 345b0a64 (src/shrincs.c L82-250) and BlockstreamResearch/shrincs-specification at 85e77944 (shrincs_spec/content/5-functions-and-addresses.tex L66-87). Clean-room Python script evidence/model_msglen_truncation.py streams 4 GiB in 1 MiB chunks and confirms exact SHA-256 digest equality for stateful H_msg(m) == verify_stateful(m || 4 GiB) and exact stateless divergence sign_stateless(m || 4 GiB) != verify_stateless(m || 4 GiB) while sign_stateless(m || 4 GiB) == verify_stateless(m) for both k=0 (empty prefix) and k=32.
finder_confidence: 0.98
prior_art: >-
  Searched all merged findings, graveyard entries, and open pull requests on shrincsnet/shrincs.review for shrincs-cpp, message_len, uint32_t, 4 GiB, and 2^32. Existing Family-B findings cover PORS digest truncation to 16 bytes (FND-001676), stateful counter wrap at 2^32-1 (FND-002076), stateless signature length over-reads (FND-000783, FND-002356), PORS address split (FND-002081), PORS Octopus early break (FND-003661), unverified internal XMSS R (FND-003662), parallel WOTS grinding (FND-003585), PORS counter endianness (FND-003808), prf_msg length extension (FND-003652), and pors_grind shared adrs race (FND-003909). None reports the 64-bit to 32-bit message.size() truncation or the asymmetric stateless sign/verify width mismatch in shrincs-cpp.
task: "unsolicited-finding"
lease: "LSE-005048"
---

# shrincs-cpp truncates 64-bit message.size() to uint32_t in signing and stateful verify, not stateless verify

## What the text says

In `shrincs-cpp`, the public signing and verification functions in `include/shrincs.h` (lines 46–50) accept `const std::vector<unsigned char> message`, whose `.size()` returns a 64-bit `size_t` on 64-bit platforms. In `src/shrincs.cpp`, `shrincs_sign_stateful` (line 119), `shrincs_sign_stateless` (line 155), and `shrincs_verify_stateful` (line 247) pass `message.size()` to helpers whose `message_len` parameter is `uint32_t`, while `shrincs_verify_stateless` (line 307) passes `message.size()` directly to `sha256_add_to_ctx`, which takes `size_t`.

## The issue

This issue is in the `shrincs-cpp` implementation, not the SHRINCS scheme itself: passing a 64-bit `size_t` into a `uint32_t` parameter silently reduces the length modulo `2^32` without error. Neither signing nor verification rejects messages longer than `UINT32_MAX`. Three entry points hash only the first `message.size() mod 2^32` bytes, whereas `shrincs_verify_stateless` hashes the entire buffer.

## Does it matter

On 64-bit hosts, a valid stateful signature on any short message `m` also verifies for `m || X` with any `2^32`-byte suffix `X`. In stateless mode, `shrincs_sign_stateless` on `m || X` produces a signature that `shrincs_verify_stateless` rejects for `m || X` yet accepts for the short prefix `m`. This is claimed as medium severity.

## What would fix it

Change `message_len` from `uint32_t` to `size_t` in `uxmss_sign`, `uxmss_pk_from_sig`, `wots_sign`, `wots_pk_from_sig`, `pors_sign`, `pors_grind`, and `prf_msg`, or explicitly reject `message.size() > UINT32_MAX` at all four public entry points.

## Words I introduce

None.

---

## Detailed technical trace

### Attribution

- `BlockstreamResearch/shrincs-cpp` at `7643d9530c568f8671b21b9502e51bd9722b2e8d`, CC0-1.0 (no conditions; credited as a courtesy).
- `BlockstreamResearch/shrincs-specification` at `85e77944bed51e1f6d1e029827932acda3ab4f83`, CC0-1.0 (no conditions; credited as a courtesy).
- `BlockstreamResearch/shrincs-c` at commit `345b0a64ce8d00c16c35952375dea6d13ec48c85`, https://github.com/BlockstreamResearch/shrincs-c/tree/345b0a64ce8d00c16c35952375dea6d13ec48c85. Licensed as stated in that repository: no license stated. Not copied into this repository.

### Call-chain width matrix

Every top-level function in `include/shrincs.h` (L46–50) takes `const std::vector<unsigned char> message` and never checks `message.size()` against `UINT32_MAX`. Downstream, the four paths diverge in integer width:

| Entry point (`src/shrincs.cpp`) | Call site | Callee parameter type | Bytes actually hashed on 64-bit host |
| :--- | :--- | :--- | :--- |
| `shrincs_sign_stateful` | L119 -> `UXMSS::uxmss_sign` -> `WOTS_C::wots_sign` (`src/wots_c.cpp` L225, L241) | `uint32_t message_len` (`include/uxmss.h` L14, `include/wots_c.h` L27, `include/hash.h` L18) | `message.size() mod 2^32` |
| `shrincs_verify_stateful` | L247 -> `UXMSS::uxmss_pk_from_sig` -> `WOTS_C::wots_pk_from_sig` (`src/wots_c.cpp` L321) | `uint32_t message_len` (`include/uxmss.h` L13, `include/wots_c.h` L28) | `message.size() mod 2^32` |
| `shrincs_sign_stateless` | L155 -> `PORS_FP::pors_sign` -> `PORS_FP::pors_grind` (`src/pors_fp.cpp` L168, L172) | `uint32_t message_len` (`include/pors_fp.h` L26, L30, `include/hash.h` L18) | `message.size() mod 2^32` |
| `shrincs_verify_stateless` | L307 -> `HASH::sha256_add_to_ctx(ctx, message.data(), message.size())` | `size_t len` (`include/hash.h` L15, `src/hash.cpp` L5) | Full 64-bit `message.size()` |

By contrast, `BlockstreamResearch/shrincs-c` (`src/shrincs.c` L82, L115, L166, L222) exposes `uint32_t message_len` directly in all four public signatures, so a caller cannot pass a length above `2^32 - 1` into one path and a different width into another.

### Three concrete failure modes

Let `M = m || X` where `|m| = k < 2^32` and `|X| = c * 2^32` for any integer `c >= 1`, so `|M| mod 2^32 = k`.

1. **Stateful existential suffix forgery:** Given any valid stateful signature `sig` on `m` (including `k = 0`, the empty message), `shrincs_verify_stateful(M, sig, sig_len, pk)` narrows `M.size()` to `k` at `src/shrincs.cpp` L247 and passes `(M.data(), k)` to `wots_pk_from_sig`. Because `M[0 : k] == m`, `H_msg` hashes the exact same `k` bytes as during signing, so `shrincs_verify` returns `true` for any arbitrary `2^32`-byte suffix `X`.
2. **Stateless completeness failure (self-verification rejection):** `shrincs_sign_stateless(M, sk)` narrows `M.size()` to `k` at `src/shrincs.cpp` L155, computing both `PRF_msg` (`src/pors_fp.cpp` L168) and `H_msg_pors` (`src/pors_fp.cpp` L172) over `M[0 : k] = m`. When `shrincs_verify_stateless(M, sig, pk)` runs, line 307 feeds all `|M| = 2^32 + k` bytes into `sha256_add_to_ctx`, producing a different digest and rejecting the library's own signature.
3. **Stateless short-prefix forgery:** Because `shrincs_sign_stateless(M, sk)` actually hashed `m = M[0 : k]`, the resulting signature `sig` verifies as `true` under `shrincs_verify_stateless(m, sig, pk)` (and under any compliant Family-B verifier) for the short `k`-byte prefix `m`, even though the signer was invoked on the `(2^32 + k)`-byte message `M`.

### Clean-room verification

The standalone Python 3 script `evidence/model_msglen_truncation.py` models both `HASH::prf_msg` and `H_msg` / `H_msg_pors` using streaming 1 MiB chunks (`4096 * 1 MiB = 2^32` bytes) and verifies both `k = 0` (`|M| = 4,294,967,296`) and `k = 32` (`|M| = 4,294,967,328`):

- For `k = 0`, stateful `H_msg("")` and truncated `verify_stateful(X)` both yield `9eb6fb43a7e931a7d7b068481bfed7b7` (vs. full 64-bit `3f1e55ca59d4d01539dee2da2baa074a`). Stateless `sign_stateless(X)` yields `255e1cdbdffe3eedf16354475f72ab1a441bdfba80d4c01a2f7bf7496a7b4138`, which differs from `verify_stateless(X)` (`9eb9ecb90740e28be833cfbca4b4966e8aed068e904ea4e71aa67b8e25d0e464`) and matches `verify_stateless("")` bit-for-bit.
- For `k = 32`, stateful `H_msg(m)` and truncated `verify_stateful(m || X)` both yield `324a11f75163fffc79318a5f115321c1` (vs. full 64-bit `9b73b690f1e1e510cffbf50bdd3d10e6`). Stateless `sign_stateless(m || X)` yields `7ccc057c25fa962fa7fdb298cb17502e755d6a335ce7317033a985ffe22a705e`, which differs from `verify_stateless(m || X)` (`28b7e16f512fe2c2111e3cedbb5d3524aa0efea4a3827e91826d2454101a3dd5`) and matches `verify_stateless(m)` bit-for-bit.
