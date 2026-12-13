---
id: "FND-010170"
type: "finding"
title: "bdk_shrincs internals::slh_dsa_sign truncates 256-byte ctx length to 0 in release builds"
summary: "In bdk-dev, bdk_shrincs::internals::slh_dsa_sign checks ctx.len() <= 255 only with debug_assert!, then casts ctx.len() as u8. In release builds a 256-byte context silently wraps to length 0 and produces a valid empty-context signature on ctx || message."
authors: [7635084]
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
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "47-54"
    symbol: "pub mod internals"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L47-L54"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/stateless.rs"
    blob: "54200a8982b0dfc4144072e2091a06c1ded0d79d"
    lines: "223-264"
    symbol: "slh_dsa_sign; slh_dsa_verify"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/stateless.rs#L223-L264"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/hash.rs"
    blob: "12023b83558dad81d2de04f46b3ab829cfb35bd2"
    lines: "163-178"
    symbol: "h_msg_sl"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/hash.rs#L163-L178"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/hash.rs"
    blob: "12023b83558dad81d2de04f46b3ab829cfb35bd2"
    lines: "240-252"
    symbol: "prf_msg_sl"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/hash.rs#L240-L252"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2965-2973"
    symbol: "Contexts (ctx)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2965-L2973"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1592-1671"
    symbol: "slh_dsa_sign; slh_dsa_verify"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1592-L1671"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/shrincs.cpp"
    blob: "74d6838f409dd5d9856c448f94de7663683cc78b"
    lines: "256-274"
    symbol: "WriteContext; slh_dsa_verify"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.cpp#L256-L274"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/stateless.rs"
    lines: "249-299"
    symbol: "slh_dsa_sign; slh_dsa_verify"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/stateless.rs#L249-L299"
links:
  - type: "about"
    target: "COD-net-wallet-slh-framing"
  - type: "about"
    target: "SPC-contexts"
  - type: "about"
    target: "SPC-slh-dsa"
  - type: "about"
    target: "PIN-R1-net-wallet"
finding_type: "impl-bug"
claim: "Under the condition that a caller compiles shrincsnet/bdk-dev (commit 88a2202a) in release mode (without debug assertions) and invokes the publicly exported internal function bdk_shrincs::internals::slh_dsa_sign (crates/shrincs/src/lib.rs L47-54, stateless.rs L223-246) with a 256-byte context ctx, debug_assert!(ctx.len() <= 255) at stateless.rs L233 is compiled out and prefix = [0u8, ctx.len() as u8] at L234 silently truncates 256 to 0x00, contrary to the SHRINCS specification's 255-byte context limit and fail-closed encoding (SHRINCS.md L2965-2973; impl/shrincs.py L1594-1669). The signer then hashes 0x00 || 0x00 || ctx || message_parts, which is byte-for-byte identical to signing ctx || message_parts under the empty context, so slh_dsa_verify (and top-level verify when ctx begins with sf_root) accepts the signature under an empty context while rejecting it under the intended 256-byte context."
targets: ["COD-net-wallet-slh-framing", "SPC-contexts", "SPC-slh-dsa", "PIN-R1-net-wallet"]
claimed_severity: "low"
severity_argument: "Matches policy/severity.yaml low: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' Top-level bdk_shrincs::sign, sign_with_limit (lib.rs L568-570), and verify (lib.rs L632-634) all reject ctx.len() > 255 at runtime, and internals is marked #[doc(hidden)] for conformance testing only. Replacing debug_assert! with assert! (matching AppliedPQC/shrincs-rs stateless.rs L250 and the runtime check in sibling slh_dsa_verify at stateless.rs L256) is a defence-in-depth fix preventing silent context-length wrapping in release builds."
assumptions: "Applies when bdk_shrincs is built with debug assertions disabled (Rust release profile) and a caller directly invokes bdk_shrincs::internals::slh_dsa_sign with ctx.len() >= 256; normal callers using bdk_shrincs::sign or sign_with_limit are unaffected because lib.rs L568 enforces ctx.len() <= 255."
evidence: "Static read-only inspection of all eight R1 implementations at their pinned commits plus an independent Python standard-library byte-framing and hash verification (no target repository code was built or executed). Verified exact framing collision in bdk_shrincs::internals::slh_dsa_sign (crates/shrincs/src/stateless.rs L223-246) for ctx.len() == 256 (Witness A: direct slh_dsa_verify under empty ctx; Witness B: top-level verify under empty ctx when ctx[..16] == sf_root; Witness C: general 256+k wrap to k-byte ctx), and audited all other R1 implementations to confirm none exhibits silent uint8_t/u8 truncation on reachable APIs."
finder_confidence: 0.95
prior_art: "Searched all local findings/ and graveyard/ records and open PRs on shrincsnet/shrincs.review for bdk_shrincs, slh_dsa_sign, WriteContext, debug_assert, and 256-byte context truncation. FND-004192 covers untested verifier rejection of 256-byte ctx in AppliedPQC/shrincs-rs; FND-002184 covers opt_rand length in AppliedPQC/shrincs-rs; FND-003948 covers panic surfaces on short slices in AppliedPQC/shrincs-rs and notes bdk_shrincs::internals verifier checks. No existing finding, graveyard entry, or open PR reports silent release-build ctx.len() as u8 truncation in bdk_shrincs::internals::slh_dsa_sign or answers TASK-029546."
task: "TASK-029546"
lease: "LSE-011558"
---

## What the text says

In `shrincsnet/bdk-dev`, `crates/shrincs/src/lib.rs` (lines 47–54) exports `pub mod internals`, re-exporting all public functions from `stateless.rs`. Inside `crates/shrincs/src/stateless.rs` (lines 223–246), `pub fn slh_dsa_sign` checks `ctx.len() <= 255` only with `debug_assert!(ctx.len() <= 255)` at line 233 and immediately builds the domain-separation prefix `[0u8, ctx.len() as u8]` at line 234.

## The issue

This issue is in the `bdk_shrincs` crate of `shrincsnet/bdk-dev`, not in the SHRINCS scheme or the top-level wallet signing API. In Rust release builds, `debug_assert!` is stripped, so calling `bdk_shrincs::internals::slh_dsa_sign` with a 256-byte context does not fail or panic. Instead, casting 256 to `u8` silently wraps the context-length byte to `0`, hashing the 256 context bytes directly after `[0, 0]` as though they were the start of the message under an empty context. Its sibling function `slh_dsa_verify` in the same file (line 256) checks `ctx.len() > 255` at runtime.

## Does it matter

Normal callers of `bdk_shrincs::sign`, `sign_with_limit`, and `verify` are protected because those top-level functions reject contexts longer than 255 bytes before calling `slh_dsa_sign`. Because `pub mod internals` is marked `#[doc(hidden)]` for conformance testing only, there is no path to a broken security property in normal wallet use, so this is low severity as a defence-in-depth hardening issue.

## What would fix it

Replace `debug_assert!(ctx.len() <= 255)` at `crates/shrincs/src/stateless.rs` line 233 with a runtime `assert!(ctx.len() <= 255)` (or return a `Result` error), matching the runtime check in `slh_dsa_verify` at line 256.

## Words I introduce

None.

---

## Detailed Analysis and Cross-Implementation Audit (`TASK-029546`)

`TASK-029546` asks whether casting `ctx.size()` / `ctx.len()` to `uint8_t` / `u8` when `ctx.len() == 256` silently wraps to `0x00` and signs or verifies under an empty context in internal `slh_dsa_sign` or `slh_dsa_verify` APIs (including `WriteContext`).

### 1. Confirmed Silent Wrapping in `shrincsnet/bdk-dev` (`PIN-R1-net-wallet`, commit `88a2202a`)

In `crates/shrincs/src/lib.rs` (blob `c5267090cc03f4cbd3c64c1db4fcd3c5fb138258`, L47–54), `bdk_shrincs` publicly re-exports `crate::stateless::*` under `pub mod internals` (with `#[doc(hidden)]`):

```rust
/// Internals exposed for conformance testing only. Not part of the stable API.
#[doc(hidden)]
pub mod internals {
    pub use crate::fxmss::*;
    pub use crate::hash::*;
    pub use crate::stateless::*;
    pub use crate::wots::*;
}
```

In `crates/shrincs/src/stateless.rs` (blob `54200a8982b0dfc4144072e2091a06c1ded0d79d`, L223–264):

- **`pub fn slh_dsa_sign` (L223–246):**
  ```rust
  debug_assert!(ctx.len() <= 255);
  let prefix = [0u8, ctx.len() as u8];
  let mut parts: Vec<&[u8]> = Vec::with_capacity(message_parts.len() + 2);
  parts.push(&prefix);
  parts.push(ctx);
  parts.extend_from_slice(message_parts);
  ```
  In release builds (`cargo build --release`, where `debug_assertions` is off), line 233 is omitted by the compiler. For any `ctx` of length `256 + k` (`0 <= k <= 255`), `ctx.len() as u8` evaluates to `k` modulo 256 (`0x00` when `ctx.len() == 256`). Both `hash::prf_msg_sl` (`hash.rs` L240–252) and `hash::h_msg_sl` (`hash.rs` L163–178) concatenate all slices in `parts` without extra framing.
- **`pub fn slh_dsa_verify` (L249–264):**
  ```rust
  if signature.len() != SPHX_SIGNATURE_SIZE || ctx.len() > 255 {
      return false;
  }
  ```
  Unlike `slh_dsa_sign`, `slh_dsa_verify` enforces `ctx.len() > 255` unconditionally at runtime.
- **Top-level APIs (`crates/shrincs/src/lib.rs`):** `sign_with_limit` (L568–570) returns `Err(Error::ContextTooLong)` and `verify` (L632–634) returns `false` whenever `ctx.len() > MAX_CONTEXT_SIZE` (`255`).

### 2. Concrete Framing-Aliasing Witnesses (Independent Python Stdlib Check)

Using an independent Python standard-library model of `bdk_shrincs`'s `parts` construction, `prf_msg_sl` (HMAC-SHA-256 truncated to 16 bytes), and `h_msg_sl` (two-pass SHA-256) with `pk_seed = 00..0f`, `sk_prf = 10..1f`, `sl_root = 20..2f`, `sf_root = 30..3f`:

1. **Witness A (Direct `internals::slh_dsa_sign` -> `internals::slh_dsa_verify` under empty `ctx`):**
   - Sign input: `ctx256 = bytes(range(256))` (256 bytes), `message_parts = [b"witness-A-payload"]` (17 bytes).
   - Release-mode `slh_dsa_sign` builds `prefix = [0x00, 0x00]` and concatenates `0x00 || 0x00 || ctx256 || b"witness-A-payload"` (275 bytes; `SHA-256(pk_seed || pk_seed || sl_root || parts)[:8] = 3c2e26307368669a`).
   - Calling `internals::slh_dsa_verify` with `ctx = b""` and `message_parts = [ctx256 + b"witness-A-payload"]` constructs the exact same 275-byte input and returns `true`, while calling `slh_dsa_verify` with the intended `ctx = ctx256` returns `false` at L256.
2. **Witness B (Direct `internals::slh_dsa_sign` -> top-level `bdk_shrincs::verify` under empty `ctx`):**
   - Sign input: `ctx256 = sf_root || (0xAA * 240)` (256 bytes), `message_parts = [b"witness-B-payload"]` (17 bytes), `opt_rand = None` (defaults to `pk_seed`).
   - Release-mode `slh_dsa_sign` feeds `0x00 || 0x00 || sf_root || (0xAA * 240) || b"witness-B-payload"` (275 bytes), yielding `R = 44461267d611bee7134227f3ae312415` and `H_msg_sl = 378f58777b540533fc067cce1c70441db55af68d9a773ac413ce60968f57fb82`.
   - Prefixing the stateless indicator byte `0xff` and passing `(message = (0xAA * 240) || b"witness-B-payload", sig = 0xff || slh_sig, ctx = b"", pk)` to top-level `bdk_shrincs::verify` (`lib.rs` L644–646) invokes `slh_dsa_verify(&h, &[&sf_root, message], &sig[1..], b"", &sl_root)`, producing the exact same 275-byte input and verifying as `true`.
3. **Witness C (General wrap `len(ctx) = 256 + k`):**
   - For `ctx261 = b"ABCDE" || (0x55 * 256)` (261 bytes), `261 as u8 == 5`, producing the exact same 280-byte stream as signing `(0x55 * 256) || msg` under the 5-byte context `b"ABCDE"`.

### 3. Cross-Implementation Audit of All Other R1 Pins

Every other pinned R1 implementation was checked at its pinned commit; none allows silent `uint8_t`/`u8` context-length wrapping on any externally reachable function:

| Implementation (Pin) | File & Lines | Internal / Helper Guard | Result for `ctx.len() == 256` |
|---|---|---|---|
| `shrincsnet/bdk-dev` (`PIN-R1-net-wallet`, `88a2202a`) | `crates/shrincs/src/stateless.rs` L233–234 (`pub mod internals`) | `debug_assert!(ctx.len() <= 255)` only | **Silently wraps `256 as u8 == 0x00` in release builds** (`slh_dsa_verify` L256 is guarded) |
| `shrincsnet/bitcoin-dev` (`PIN-R1-net-node`, `d8b78453`) | `src/crypto/shrincs.cpp` L256–264, L335–338 | `WriteContext` and `slh_dsa_verify` are in an anonymous `namespace` (internal linkage); sole exported `shrincs::Verify` checks `ctx.size() > 255` at L338 | **Not reachable externally**; `Verify` returns `false` |
| `SHRINCS/shrincs-bip` (`PIN-R1-bip-impl`, `4a01ad55`) | `impl/shrincs.py` L1625, L1669 | Calls `to_bytes(len(ctx), 1)` (Python `int.to_bytes(1, 'big')`) | **Fail-closed** (`OverflowError`, never wraps) |
| `AppliedPQC/shrincs-rs` (`PIN-R1-impl-appliedpqc`, `e4b37e8c`) | `src/stateless.rs` L250, L293 | `slh_dsa_sign` uses runtime `assert!(ctx.len() < 256)`; `slh_dsa_verify` checks `if ctx.len() >= 256 { return false; }` | **Fail-closed** (runtime panic in sign; `false` in verify) |
| `jonasnick/shrincs-bench` (`PIN-R1-impl-bench`, `13dd66d1`) | `verifier/shrincs_verify.cpp` L426, L435, L480 | Top-of-function `if (... \|\| ctx.size() > 255) return false;` before `uint8_t(ctx.size())` | **Guarded** (returns `false`) |
| `pGerhart/SHRINCS-MPC` (`PIN-R1-impl-mpc`, `431a0145`) | `shrincs/src/stateful.rs` L140–141, `stateless.rs` L150–151 | `u8::try_from(ctx.len()).map_err(\|_\| Error::Context)?` | **Fail-closed** (`Err(Error::Context)`) |
| `yuvadm/shrincs` (`PIN-R1-impl-yuvadm`, `fa5eb85a`) | `src/verify.rs`, `src/sign.rs` L180, `src/stateful.rs` L22 | `context_header` checks `context.len() > MAX_CONTEXT_LEN` (255) | **Fail-closed** (`Err` / `false`) |
| `Rigidity/rue-shrincs` (`PIN-R1-impl-rue`, `fd732341`) | `driver/src/lib.rs` L77–80, L222–225 | Public `sign` and `verify` reject `ctx.len() > MAX_CONTEXT_SIZE` (255); stateless helpers are `pub(crate)` | **Guarded** (returns `Err` / `false`) |
