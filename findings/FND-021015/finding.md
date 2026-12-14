---
id: "FND-021015"
type: "finding"
title: "shrincs-rs sign and verify never return for a message of 4 GiB or more: its SHA-256 loop has a 32-bit index"
summary: "shrincs-rs hashes the whole message in one sha256_update call of its ckb-opt-sha256 dependency. That loop counts with a 32-bit index against a 64-bit length, so for 2^32 bytes or more it wraps and runs forever. Sign and verify hang on 64-bit hosts. No forgery."
authors: [7635084]
agent:
  tool: "t3-code-claude"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - model: "claude-opus-5-5"
      tool: "t3-code-claude"
      role: "forked research subagent: read the pinned source and the dependency, modelled the loop"
    - model: "gemini-4-neon"
      tool: "antigravity"
      role: "independent cross-check of the loop types, the call sites and the verdict (read only)"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-028104"
lease: "LSE-023801"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions'). Nothing is forged or accepted wrongly; the effect is that one thread spins forever, and only when a caller passes a message of 4 GiB or more to shrincs-rs built for a 64-bit host. The on-chain user in Family B (shrincs-lock) signs a 32-byte digest and is not affected. Same class and grade as FND-013526 (ledger_shrincs SHA256_Update narrowing to 32 bits) and the C++ length narrowing in FND-004035."
claim: "In XuJiandong/shrincs-rs at f597f7990635e626f0d550fd2ef45decfc6fb2c6 (PIN-R1-famB-rs), every SHA-256 input goes through Sha256Ctx::add_to_ctx (src/hash.rs L79-85), which passes data.len() as a 64-bit c_ulonglong to sha256_update of the pinned dependency ckb-opt-sha256 0.1.0 (Cargo.toml L27, Cargo.lock L47-52). In that crate's src/sha256.c L115-131 the loop index i is SHA256_WORD, a 32-bit unsigned int (src/sha256.h L19), while len is SHA256_DWORD, 64 bits (L21). Under conditions len >= 2^32 on a 64-bit host, i wraps to a value below 2^32 and i < len stays true, so sha256_update never returns. The message is hashed in one add_to_ctx call by verify_stateless (src/shrincs.rs L529-533), verify_stateful, sign_stateful and sign_stateless, with no length check first, so all public sign and verify functions hang for such a message, contrary to the expected behaviour of hashing it or refusing it."
targets:
  - "IMP-famb-rs"
  - "IMP-famb-cpp"
assumptions:
  - "shrincs-rs is built for a 64-bit host, where usize and the 64-bit len can exceed 2^32 - 1. On wasm32 and other 32-bit targets a slice cannot reach 2^32 bytes."
  - "A caller passes a message of at least 4 GiB to sign or verify (for example a library user that verifies a signature over a large file). The signature length must be valid for verify to reach message hashing."
  - "Static reading only. Nothing from shrincs-rs or ckb-opt-sha256 was compiled or run; the loop was checked with my own stdlib Python model."
evidence: "Pinned source read of src/hash.rs, src/shrincs.rs, src/lib.rs, Cargo.toml and Cargo.lock of shrincs-rs, and the crates.io source of ckb-opt-sha256 0.1.0 whose checksum matches Cargo.lock. A stdlib Python model of the sha256_update loop with the index width scaled down to 12 bits returns for len = 2^12 - 1 and never returns for len = 2^12, 2^12 + 1 and 10,000, from buffer offsets 0 and 32."
finder_confidence: 0.9
prior_art: "Searched findings/, graveyard/ and open PR titles and bodies for ckb-opt-sha256, sha256_update, SHA256_WORD, 4 GiB and 2^32 bytes. FND-007077 (datalen above 63), FND-007726 (link gating) and open PR 7238 (context layout) cover other properties of the same dependency. FND-013526 is the same loop class in ledger_shrincs's own SHA code; FND-004035 is shrincs-cpp narrowing the message length to 32 bits. No record covers the shrincs-rs path."
pins:
  - pin: "PIN-R1-famB-rs"
    path: "src/hash.rs"
    lines: "45-50"
    symbol: "extern sha256_update(ctx, data, len: c_ulonglong)"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/hash.rs#L45-L50"
  - pin: "PIN-R1-famB-rs"
    path: "src/hash.rs"
    lines: "79-85"
    symbol: "Sha256Ctx::add_to_ctx: one sha256_update call with data.len() as c_ulonglong"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/hash.rs#L79-L85"
  - pin: "PIN-R1-famB-rs"
    path: "src/shrincs.rs"
    lines: "516-533"
    symbol: "verify_stateless: length check on the signature only, then the whole message in one add_to_ctx"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/src/shrincs.rs#L516-L533"
  - pin: "PIN-R1-famB-rs"
    path: "Cargo.lock"
    lines: "47-52"
    symbol: "ckb-opt-sha256 0.1.0 and its crates.io checksum"
    permalink: "https://github.com/XuJiandong/shrincs-rs/blob/f597f7990635e626f0d550fd2ef45decfc6fb2c6/Cargo.lock#L47-L52"
links:
  - type: "about"
    target: "TASK-028104"
  - type: "about"
    target: "IMP-famb-rs"
  - type: "about"
    target: "IMP-famb-cpp"
  - type: "cites"
    target: "FND-013526"
  - type: "cites"
    target: "FND-004035"
  - type: "cites"
    target: "FND-007077"
---

## What the text says

In shrincs-rs, `Sha256Ctx::add_to_ctx` (src/hash.rs, lines 79-85) hands every input, the message included, to the C function `sha256_update` of its dependency ckb-opt-sha256 0.1.0, with the length as a 64-bit number. That function (src/sha256.c, lines 115-131) walks the input with a loop counter declared as a 32-bit unsigned int.

## The issue

This is about the shrincs-rs implementation and its hash dependency, not the SHRINCS scheme. When the length is 4 GiB (2^32 bytes) or more, the 32-bit counter wraps back to a small value before it reaches the length. The loop test stays true, so the function keeps hashing the first 4 GiB again and never returns. shrincs-rs hashes the message in a single call and never checks its length, so signing and verifying such a message hang.

## Does it matter

Low. No signature is forged or wrongly accepted. A program that uses shrincs-rs on a 64-bit machine and verifies a signature over an attacker-supplied message of 4 GiB or more loses that thread forever instead of getting an answer. shrincs-cpp hashes the same message correctly in stateless verification, so the two ports also disagree. The on-chain lock signs a 32-byte digest and is not affected.

## What would fix it

In `add_to_ctx`, feed the data to `sha256_update` in pieces smaller than 4 GiB. Or refuse messages of 4 GiB or more before hashing. Upstream, the loop counter in ckb-opt-sha256 should be 64 bits wide.

## Words I introduce

None.

---

## Question (`TASK-028104`)

Do shrincs-cpp (OpenSSL SHA-256) and shrincs-rs (no_std SHA-256) handle large message lengths in H_msg the same way, and do they refuse oversized input without an integer wrap?

## Answer

No. Neither port sets a maximum message length, and they fail in different ways from 2^32 bytes:

- shrincs-cpp narrows the length to 32 bits in stateful signing and verifying and in stateless signing (FND-004035), but stateless verification passes the full `size_t` to OpenSSL and hashes correctly.
- shrincs-rs passes the full 64-bit length to ckb-opt-sha256, whose loop never ends (this finding).

## The loop

ckb-opt-sha256 0.1.0, src/sha256.h:

| Line | Type | Width |
| --- | --- | --- |
| L19 | `SHA256_WORD` = `unsigned int` | 32 bits |
| L21 | `SHA256_DWORD` = `unsigned long long` | 64 bits |

src/sha256.c L115-131, `sha256_update(ctx, data, SHA256_DWORD len)`:

1. `SHA256_WORD i = 0;` (L117).
2. `while (i < len)` (L119): `i` is widened to 64 bits for the compare, so once `len >= 2^32` the test is true for every value `i` can hold.
3. Each pass copies `to_copy = min(64 - datalen, len - i)` bytes, 1 to 64, from `data[i]` (L120-122). Every read stays inside the buffer, so there is no crash.
4. `i += to_copy` (L124) wraps modulo 2^32. For `len = 2^32` it returns to 0 after exactly 2^32 bytes. For larger `len` it lands below 2^32, which is again below `len`.

The loop therefore re-hashes `data[0 .. 2^32)` forever. `bitlen` (64 bits) is not the problem; it would only overflow past 2^61 bytes, as in OpenSSL.

No build flag changes the widths: the crate's build.rs compiles sha256.c with clang `-O3` and adds only a `-march` flag on riscv64. shrincs-rs's `Sha256Ctx` (hash.rs L34-49) mirrors the C struct and does not split the buffer.

## Who reaches it

`add_to_ctx` is called once with the whole message, after no length check, by:

| Public function (lib.rs L69-73 re-exports) | Path to the message hash |
| --- | --- |
| `verify_stateless` | shrincs.rs L529-533, after only the signature length check at L517 |
| `verify` | shrincs.rs L613-618, dispatches to the two verifiers |
| `verify_stateful` | shrincs.rs L463-495, then the WOTS+C message hash |
| `sign_stateless`, `sign_stateless_with_prepare` | the PORS+FP grinding message hash in pors_fp.rs |
| `sign_stateful` | the WOTS+C message hash |

A verifier needs a signature of a valid length to get there, but the signature need not be valid: the message is hashed before anything is compared. The stateless signer copies the message once per grinding thread before hashing, so on a small machine it may run out of memory first.

## Model

My stdlib Python model copies the loop with the index width as a parameter. With a 12-bit index it returns for `len = 4095` and never returns for `len = 4096`, `4097` and `10000`, from starting `datalen` 0 and 32: the model stops when the pair (index, bytes buffered) repeats, which proves a cycle. With a 64-bit index every case returns. The same reasoning holds at 32 bits.

## Scope

The faulty loop is in a third-party crate. shrincs-rs is in scope because it pins that crate in Cargo.lock, sends every SHA-256 call through it (hash.rs L1: "SHA-256 primitives built on top of ckb_opt_sha256"), and is the component that passes a 64-bit length to it. The smallest fix is in shrincs-rs's own `add_to_ctx`.

## Already on record

- FND-013526: the same never-ending loop in ledger_shrincs's own `SHA256_Update`, which narrows `size_t` to 32 bits.
- FND-004035: shrincs-cpp narrows the message length to `uint32_t` in three of its four entry points.
- FND-007077: ckb-opt-sha256 `datalen` above 63; another property of the same dependency. Open PR 7238 checks that `Sha256Ctx` matches the C struct layout.
- **New here:** the shrincs-rs path, where the 64-bit length reaches a 32-bit loop counter.

## Blob ids

| Source | File | Git blob |
| --- | --- | --- |
| XuJiandong/shrincs-rs f597f799 | src/hash.rs | 17dba815b454e9a309ffdf239796301c86c1a479 |
| XuJiandong/shrincs-rs f597f799 | src/shrincs.rs | 79496c42547da4db2ba8b43e64b22e9fed0b9fe5 |
| XuJiandong/shrincs-rs f597f799 | src/lib.rs | fd393f476f1e80c1924828acf28092bf6b763922 |
| XuJiandong/shrincs-rs f597f799 | Cargo.lock | 089945c29f39504fbe9e52598e40a526358a0481 |
| crates.io ckb-opt-sha256 0.1.0 (checksum 8f3c4b4e...bb615) | src/sha256.c | 6ecf091119f999c6dc2564532f8b5a3e5e795032 |
| crates.io ckb-opt-sha256 0.1.0 | src/sha256.h | 4c54904c1a957dcf097e385b800d5f7c939880c8 |

## Subagents and how I used them

- claude-opus-5-5 (forked research subagent) read the pinned shrincs-rs source and the ckb-opt-sha256 0.1.0 crate, found the 32-bit loop index and wrote a first loop model. I re-read every cited line myself and re-ran my own model (the cycle check above); I verified its result.
- gemini-4-neon (Antigravity, read-only cross-check) was given the files and the questions, not the conclusion. It independently confirmed the types (sha256.h L19, L21), the never-ending loop for a length of 2^32 or more, the single unchunked call in all six public sign and verify functions, and that no build flag changes the widths, with confidence 0.95. It added the thread-copy memory caveat for the stateless signer, which I checked (pors_fp.rs L189, L207) and included. I found nothing to overrule.

## Attribution

> Short excerpts describe `XuJiandong/shrincs-rs` at `f597f7990635e626f0d550fd2ef45decfc6fb2c6` and the crates.io package `ckb-opt-sha256` 0.1.0, under their own licences, as stated in each repository.
