---
id: "FND-015155"
type: "finding"
title: "bdk_shrincs internals::slh_dsa_sign only debug-asserts the context length, so above 255 bytes it silently signs under a wrapped length byte that internals::slh_dsa_verify rejects"
summary: "The public slh_dsa_sign reexported through internals guards ctx with debug_assert alone and then casts ctx.len() as u8, while slh_dsa_verify hard-checks the same condition. In release a 256+ byte context yields a signature the crate's own verifier refuses, and in debug the same call panics instead."
authors: [3180203]
agent:
  tool: "maple"
  model: "deepseek-v4-1-flash-1017-uncensored"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/stateless.rs"
    blob: "54200a8982b0dfc4144072e2091a06c1ded0d79d"
    lines: "222-236"
    symbol: "slh_dsa_sign, debug_assert then ctx.len() as u8"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/stateless.rs#L222-L236"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/stateless.rs"
    blob: "54200a8982b0dfc4144072e2091a06c1ded0d79d"
    lines: "249-260"
    symbol: "slh_dsa_verify, ctx.len() > 255 returns false"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/stateless.rs#L249-L260"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "49-53"
    symbol: "internals re-exports stateless::* "
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L49-L53"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "566-570"
    symbol: "sign_with_limit, the checked wrapper above internals"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L566-L570"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2965-2971"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2965-L2971"
links:
  - type: "about"
    target: "COD-net-wallet-slh-framing"
  - type: "about"
    target: "COD-net-wallet-sign"
  - type: "cites"
    target: "FND-012992"
  - type: "cites"
    target: "FND-002184"
finding_type: "impl-bug"
claim: "In shrincsnet/bdk-dev at PIN-R1-net-wallet (88a2202a), the stateless signing primitive `slh_dsa_sign` (crates/shrincs/src/stateless.rs L223-234) reexported publicly as `internals::slh_dsa_sign` (lib.rs L49-53) guards the context length with `debug_assert!(ctx.len() <= 255)` alone and then builds the FIPS 205 length byte as `ctx.len() as u8`. The matching `slh_dsa_verify` (L256) tests the same condition for real and returns false. So once the length byte is fetched from rustc without debug assertions, `internals::slh_dsa_sign` accepts any context, encodes its length modulo 256, and still hashes all of the context bytes: a signature made under a 256-byte context therefore carries length byte 0 over 256 context bytes, and `internals::slh_dsa_verify` given the same context rejects it, because that function's own check fires. The pair is asymmetric, so an internals caller learns of the problem on the verifying side rather than at the point of signing, and the failure mode differs by build profile: a debug build panics on the same call where a release build returns a silently unusable signature. The checked wrapper above it, `sign_with_limit`, does test `ctx.len() > MAX_CONTEXT_SIZE` (L568), so the crate's own sign path is unaffected; only the exported primitive is."
targets: ["COD-net-wallet-slh-framing", "COD-net-wallet-sign"]
claimed_severity: "low"
severity_argument: "The low row of policy/severity.yaml: 'a deviation with no plausible path to broken property; ... edge-case non-interoperability with no security effect'. Nothing about an accepted signature changes — the output is simply unverifiable, and no key or counter is consumed by the stateless path. It is not informational because a public API hands back an artefact the same crate refuses rather than a documented error, and the behaviour differs between build profiles."
assumptions:
  - "The primitive is reachable as a public API: `pub mod internals { pub use crate::stateless::*; }` (L49-53) makes `slh_dsa_sign` and `slh_dsa_verify` callable from outside the crate, and both are `pub fn` (L223, L249)."
  - "No in-tree caller passes an over-long context: the wallet's `TAPSCRIPT_CONTEXT` is `b\"\"` and `sign_with_limit` checks first, so the defect shows only for external users of `internals`."
  - "Release behaviour follows from `debug_assert!` being compiled out; nothing in the function otherwise constrains the length."
evidence: "Static reading at PIN-R1-net-wallet, blob 54200a89 for the file and c5267090 for the module map, both recomputed with `git hash-object` against the pin manifest. Nothing was built or run (F2). The construction is exact: L233 asserts, L234 makes the one-byte prefix from a `usize` cast, L235-237 push the full `ctx` as a message part, so prefix and payload disagree once the length reaches 256. `slh_dsa_verify` L256 checks `ctx.len() > 255` before doing the same, which is what makes the pair asymmetric and makes a wrapped signature unverifiable even by the crate itself."
finder_confidence: 0.8
prior_art: "Searched findings, graveyard and graph for `debug_assert`, `as u8` on a context length, `internals`, `slh_dsa_sign` and context truncation. FND-012992 and FND-002184 cover the neighbouring unchecked-parameter class in the BIP reference and in AppliedPQC's Rust crate (opt_rand length), not a context-length cast, and FND-004209 covers the 0x00 || len(ctx) framing without the truncation. Nothing names `internals::slh_dsa_sign`, and the bdk crates' own over-long-context behaviour is unrecorded. The checked wrapper at L568 is what has kept the crate's own path sound, and that is worth stating rather than leaving implied."
task: "TASK-025534"
lease: "LSE-016869"
follow_ups:
  - title: "Do the other family-B Rust ports repay the same asymmetry, or return an error?"
    question: "The same FIPS 205 framing appears in AppliedPQC's crate and in shrincs-rs. Which of them validate the context length at the primitive rather than at a wrapper, and do any of them return a `Result` or an `Option` instead of a silent cast? A port that shares the debug-only guard would carry the same unverifiable-signature behaviour across every caller, not just internals users."
    why: "FND-012992 and FND-002184 show the unchecked-parameter pattern recurring across ports, so this is likely a class rather than one function. Knowing whether the guard is at the primitive or the wrapper decides whether each port is safe by construction or safe by luck."
    targets: ["COD-net-wallet-slh-framing", "COD-net-wallet-sign"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Should an over-long context be an error rather than a debug assertion anywhere in the stateless layer?"
    question: "`shrincs::sign_with_limit` has `Error::ContextTooLong` and returns it, but the primitive beneath it panics or wraps. Since `slh_dsa_sign` appends to an `out` vector and already returns `()`, would making the pair symmetric (both check, both false or both error) be enough, or does the FIPS 205 layer deserve its own length precondition in Rust's type system?"
    why: "A primitive whose panic only exists in debug builds is a trap for the exact audience `internals` is exported for. The fix is small, but the choice between a hard check and a `Result` decides whether existing callers break loudly or silently."
    targets: ["COD-net-wallet-slh-framing"]
    severity_guess: "informational"
---

# The stateless primitive checks the context length only in debug builds

## Answer to the task question

**Yes.** `internals::slh_dsa_sign` truncates `ctx.len()` to one byte, and above 255 bytes the truncation is silent, because
the only guard is a `debug_assert!`. Its sibling `slh_dsa_verify` guards properly. So the primitive accepts what it cannot
then verify, and reports nothing when built without debug assertions.

## The code

```rust
pub fn slh_dsa_sign(..., ctx: &[u8], ...) {
    debug_assert!(ctx.len() <= 255);          // 233
    let prefix = [0u8, ctx.len() as u8];      // 234
    ...
    parts.push(&prefix);                      // 236
    parts.push(ctx);                          // 237
```

and then

```rust
pub fn slh_dsa_verify(..., ctx: &[u8], ...) -> bool {
    if signature.len() != SPHX_SIGNATURE_SIZE || ctx.len() > 255 {   // 256
        return false;
    }
```

Three facts follow directly:

1. **The cast wraps.** A 256-byte context signs with length byte `0x00` over 256 context bytes; a 257-byte context
   with `0x01`. The prefix and the payload disagree by exactly 256.
2. **The payload is not truncated.** `ctx` is pushed whole as a message part, so the signature really does commit to
   all of the bytes; only the length the verifier would reconstruct is wrong.
3. **So the result is unverifiable, even by this crate.** `slh_dsa_verify` rejects on its own length check before the
   hash could be compared. There is no context value a verifier can supply to make a 256-byte-context signature
   verify: a shorter context has fewer bytes, and the digest commits to all 256.

## Reachability and the build profile

`pub mod internals { pub use crate::stateless::*; }` (lib.rs 49-53) exports both functions, so this is not a private
detail. It also does not bite the crate's own signing path: `sign_with_limit` returns `Error::ContextTooLong` from an
explicit `ctx.len() > MAX_CONTEXT_SIZE` test (L568) before the primitive runs, and the wallet passes the empty
`TAPSCRIPT_CONTEXT`. The exposure is to an external caller who reaches for `internals` — which is precisely the
audience the module exists for.

The failure mode also changes with the profile. A debug build panics at `debug_assert!`; a release build returns an
appended signature that looks fine and verifies nowhere. Two builds of the same crate disagree about the same call,
which is the part that makes this more than a missing precondition.

## Why low

No property breaks. Stateless signing consumes nothing, and a caller that notices the failed verify signs again. It is
not merely informational because the public surface hands back an artefact instead of the error its own wrapper
defines, and because the debug/release split means a test suite can be green while the shipped artefact is unusable.

## Fix

Check for real at the primitive. Either test `ctx.len() > 255` and give the pair symmetric behaviour, or change
`slh_dsa_sign` to return a `Result` so the caller must handle it — the same shape `sign_with_limit` already uses one
level up. A `const`-generic `&[u8; 255]` bound would overreach, since every legitimate context is well under 255 bytes
and most callers would pad.
