---
id: "FND-003948"
type: "finding"
title: "AppliedPQC/shrincs-rs public stateless and wots verifiers panic on short slices or invalid SlhParams"
summary: "Top-level verify in AppliedPQC/shrincs-rs, yuvadm/shrincs, and bdk_shrincs is panic-free (0 panics in 550,944 calls). However, AppliedPQC/shrincs-rs exposes five public functions in stateless and wots that panic on short slices, plus public SlhParams fields that abort in release builds."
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
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/lib.rs"
    lines: "44-49"
    symbol: "pub mod stateless; pub mod wots; Shrincs::verify"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/lib.rs#L44-L49"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/stateless.rs"
    lines: "50-321"
    symbol: "xmss_pubkey_from_sig; hypertree_verify; fors_pubkey_from_sig; slh_dsa_verify; slh_dsa_verify_internal"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/stateless.rs#L50-L321"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/wots.rs"
    lines: "137-356"
    symbol: "pubkey_from_sig; wots_tw_pubkey_from_sig; WotsC::encode_verify"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/wots.rs#L137-L356"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/params.rs"
    lines: "82-124"
    symbol: "SlhParams; tree_index_bits; m"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/params.rs#L82-L124"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/hash.rs"
    lines: "145-157"
    symbol: "h_msg_sl; base_2b"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/hash.rs#L145-L157"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/fxmss.rs"
    lines: "16-145"
    symbol: "shr; index_fits; fxmss_pubkey_from_sig"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/fxmss.rs#L16-L145"
  - pin: "PIN-R1-impl-yuvadm"
    path: "src/lib.rs"
    lines: "19-40"
    symbol: "verify"
    permalink: "https://github.com/yuvadm/shrincs/blob/fa5eb85a664562efc74a50a99b69e4cdf71819ca/src/lib.rs#L19-L40"
  - pin: "PIN-R1-impl-yuvadm"
    path: "src/verify.rs"
    lines: "28-75"
    symbol: "verify; context_header; digit; merkle_root"
    permalink: "https://github.com/yuvadm/shrincs/blob/fa5eb85a664562efc74a50a99b69e4cdf71819ca/src/verify.rs#L28-L75"
  - pin: "PIN-R1-impl-yuvadm"
    path: "src/wire.rs"
    lines: "13-71"
    symbol: "PublicKey::parse; Signature::parse"
    permalink: "https://github.com/yuvadm/shrincs/blob/fa5eb85a664562efc74a50a99b69e4cdf71819ca/src/wire.rs#L13-L71"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "47-54"
    symbol: "internals; signature_kind; verify"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L47-L54"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/fxmss.rs"
    blob: "70de6a3649260fe929f92c6db19471be0de6dc6c"
    lines: "103-129"
    symbol: "fxmss_pubkey_from_sig"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/fxmss.rs#L103-L129"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/wots.rs"
    blob: "3b0d213eefd015cb38d0e433f6d4969aacf0a25b"
    lines: "94-245"
    symbol: "wots_tw_pubkey_from_sig; wots_c_pubkey_from_sig"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/wots.rs#L94-L245"
links:
  - type: "about"
    target: "COD-apqc-verify"
  - type: "about"
    target: "COD-apqc-xmss-hypertree"
  - type: "about"
    target: "COD-apqc-fors-slh-dsa"
  - type: "about"
    target: "COD-apqc-wots-tw"
  - type: "about"
    target: "COD-apqc-wots-c"
  - type: "about"
    target: "COD-yuvadm-verify-wire"
  - type: "about"
    target: "COD-net-wallet-verify"
finding_type: "impl-bug"
claim: "Under the condition that an external Rust caller invokes the public verification entry points of AppliedPQC/shrincs-rs (PIN-R1-impl-appliedpqc, commit e4b37e8c) directly with malformed byte slices or custom SlhParams, five non-hidden public functions—stateless::hypertree_verify (L101-122), stateless::xmss_pubkey_from_sig (L50-73), stateless::fors_pubkey_from_sig (L180-213), wots::wots_tw_pubkey_from_sig (L229-236), and wots::WotsC::encode_verify (L317-329)—panic unconditionally in both debug and release builds on short slices even under the standard SHRINCS_SL parameters, and stateless::slh_dsa_verify / slh_dsa_verify_internal panic in debug builds or trigger an uncatchable 2^61-byte out-of-memory SIGABRT in release builds when passed unvalidated public-field SlhParams (e.g., d = 0, h_prime = 1). This is contrary to strict panic-freedom across all public verification APIs and inconsistent with the crate's own checked public verifiers (verify, fxmss_pubkey_from_sig, wots_c_pubkey_from_sig, slh_dsa_verify at SHRINCS_SL) as well as wots_tw_pubkey_from_sig's own .expect(\"WOTS-TW encoding cannot fail\") message, which mistakes pubkey_from_sig's L143 short-slice None for an encoding failure. By contrast, all three crates' top-level verify functions and the entire public API of yuvadm/shrincs (PIN-R1-impl-yuvadm) are strictly panic-free; bdk_shrincs (PIN-R1-net-wallet) confines its unguarded component verifiers behind #[doc(hidden)] pub mod internals with documented length preconditions."
targets:
  - "COD-apqc-verify"
  - "COD-apqc-xmss-hypertree"
  - "COD-apqc-fors-slh-dsa"
  - "COD-apqc-wots-tw"
  - "COD-apqc-wots-c"
  - "COD-yuvadm-verify-wire"
  - "COD-net-wallet-verify"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'). No cryptographic property fails and untrusted signatures passed to top-level shrincs::verify (in any of the three crates) cannot reach these panics because verify enforces exact signature, context, and key bounds before descending. Per R1 SHRINCS.md L512-518, internal component preconditions do not require runtime checks when guarded by shrincs_verify. However, AppliedPQC/shrincs-rs exports pub mod stateless, pub mod wots, and pub struct SlhParams with public fields as first-class non-hidden APIs (its PIN-R1-impl-appliedpqc role is 'full API + components') with no length precondition warnings; hypertree_verify returns bool yet panics instead of returning false on short slices, wots_tw_pubkey_from_sig unwraps pubkey_from_sig's length-check None via a misleading .expect(), and invalid SlhParams cause an uncatchable out-of-memory SIGABRT in release builds. Making these public component verifiers return false/None, restricting visibility to pub(crate) as in yuvadm/shrincs, or validating SlhParams on construction is a concrete defence-in-depth improvement for Rust library consumers and differential test harnesses."
assumptions:
  - "A downstream Rust consumer or differential test harness invokes public verification functions exported from AppliedPQC/shrincs-rs's non-hidden pub mod stateless or pub mod wots (or constructs a custom SlhParams value) on untrusted or malformed inputs without independently enforcing internal byte-length invariants."
  - "Top-level composite verification (AppliedPQC::verify, yuvadm::verify, bdk_shrincs::verify) is evaluated separately and verified panic-free."
evidence: "Static line-by-line audit of all three pinned Rust crates plus live debug and release execution of a standalone Rust harness (rustc 1.89.0) archived in evidence/panic-harness-results.txt. (1) Top-level verification: 272,622 debug calls and 278,322 release calls across boundary lengths 0..=65536, all 256 indicator bytes, exact stateful lengths +/-1 at depths 1..=255, full length sweep 0..=6000, malformed pubkeys/contexts/messages up to 1 MiB, and mutated valid signatures produced 0 panics across AppliedPQC::verify, yuvadm::verify, bdk_shrincs::verify, bdk_shrincs::signature_kind, and bdk_shrincs::PublicKey::from_slice. (2) AppliedPQC/shrincs-rs non-hidden public submodules: reproduced 9 deterministic slice/expect panics in both debug and release builds across hypertree_verify (L114), xmss_pubkey_from_sig (L58, L65), fors_pubkey_from_sig (L191, L201), wots_tw_pubkey_from_sig (L235), and WotsC::encode_verify (L327), plus debug subtraction-overflow panic and release uncatchable 2,305,843,009,213,693,984-byte out-of-memory SIGABRT (exit 134) in slh_dsa_verify with SlhParams { d: 0, h_prime: 1, a: 1, k: 1 }, and base_2b assert panic with a = 0. (3) bdk_shrincs::internals (#[doc(hidden)]): reproduced debug_assert_eq! panics in debug and slice/split_at panics in release for fxmss_pubkey_from_sig, wots_c_pubkey_from_sig, and wots_tw_pubkey_from_sig; internals::slh_dsa_verify had 0 panics."
finder_confidence: 0.95
prior_art: "Checked all CON-prior-art-* nodes, findings, coverage notes, graveyard records, and follow-ups on main, plus open pull requests. No existing finding (FND-*) covers this defect. COV-LSE-000004 (R0 static reading, not executed) noted in one line under 'Observations, not findings' that lower-level public functions in AppliedPQC src/stateless.rs and src/wots.rs assume sized slices and can panic if called directly, without enumerating the five affected entry points, identifying wots_tw_pubkey_from_sig's misleading .expect() over pubkey_from_sig's length check, or identifying the SlhParams release-mode out-of-memory SIGABRT. COV-LSE-000005 confirmed yuvadm/shrincs verify statically at R0. COV-LSE-001296 confirmed bdk_shrincs::verify and signature_kind statically at R1. GRV-000327 raised follow-up LEAD-auto-GRV-000327-2 specifically on bdk_shrincs::internals fxmss height bounds."
task: "unsolicited-finding"
lease: "LSE-004961"
---

## What the text says

In `AppliedPQC/shrincs-rs` (`src/lib.rs`, lines 44–49), `stateless`, `wots`, and `params` are public modules with no slice-length preconditions. Top-level `verify` (`src/lib.rs`, lines 346–396) checks signature and context lengths first.

## The issue

This finding is about the `AppliedPQC/shrincs-rs` Rust implementation, not the SHRINCS scheme itself. Five public verification functions panic in debug and release builds on short slices under `SHRINCS_SL`: `hypertree_verify` (`src/stateless.rs`, line 114), `xmss_pubkey_from_sig` (lines 58 and 65), `fors_pubkey_from_sig` (lines 191 and 201), `wots_tw_pubkey_from_sig` (`src/wots.rs`, line 235, unwrapping a short-slice `None` with `"WOTS-TW encoding cannot fail"`), and `WotsC::encode_verify` (line 327). Also, `SlhParams` (`src/params.rs`, lines 82–92) exposes unvalidated public fields; `d = 0, h_prime = 1` makes `slh_dsa_verify` underflow in debug builds and abort on a huge out-of-memory allocation in release builds (`src/hash.rs`, line 149).

## Does it matter

No security property breaks, and top-level `verify` in `AppliedPQC/shrincs-rs`, `yuvadm/shrincs`, and `bdk_shrincs` is panic-free (0 panics in 550,944 calls). Claimed severity is low: callers invoking these public helpers directly on untrusted slices or custom `SlhParams` can panic or trigger an uncatchable process abort.

## What would fix it

Restrict `stateless` and `wots` helpers to `pub(crate)` or `#[doc(hidden)]`, or return `false` or `None` on short slices and construct `SlhParams` through a validating constructor.

## Words I introduce

None.

---

## 1. Cross-Crate Summary Matrix

| Crate (R1 Pin) | Public Verification Entry Point | Visibility / Docs | Panic-Free (Debug & Release)? | Failure Mode on Malformed Input |
|---|---|---|---|---|
| **`yuvadm/shrincs`** (`PIN-R1-impl-yuvadm`) | `shrincs::verify` (`src/verify.rs` L29–39) | Sole `pub fn` verifier; all submodules private (`mod`) | **Yes** | None (`false` on every malformed key/sig/ctx/msg) |
| **`AppliedPQC/shrincs-rs`** (`PIN-R1-impl-appliedpqc`) | `shrincs::verify` / `Shrincs256::verify` (`src/lib.rs` L346–396, L428–430) | Top-level `pub fn` | **Yes** | None (`pk: &[u8; 48]` typed; checks `ctx`, `sig`, indicator, lengths, index) |
| `AppliedPQC/shrincs-rs` | `fxmss::fxmss_pubkey_from_sig` (`src/fxmss.rs` L117–145), `fxmss::index_fits` (L30–32) | `pub mod fxmss` (non-hidden) | **Yes** | None (returns `None` on length/index mismatch; safe `shr` for shifts `>= 64`) |
| `AppliedPQC/shrincs-rs` | `wots::pubkey_from_sig` (L137–159), `wots::wots_c_pubkey_from_sig` (L349–356), `wots::wots_c_map_digest` (L265–278) | `pub mod wots` (non-hidden) | **Yes** | None (returns `None` when `sig.len() < V::PREFIX + V::chains_size()`) |
| `AppliedPQC/shrincs-rs` | `stateless::slh_dsa_verify` (L285–300), `slh_dsa_verify_internal` (L303–321) | `pub mod stateless` (non-hidden) | **No** (yes at `SHRINCS_SL` / `SLH_DSA_SHA2_128{S,F}`; **No** for custom `SlhParams`) | Debug: underflow panic at `params.rs` L105 (`d=0, h_prime=1`) or `base_2b` `assert!` (`a=0`/`k=0`). Release: **uncatchable 2^61-byte out-of-memory `SIGABRT`** at `hash.rs` L149 |
| `AppliedPQC/shrincs-rs` | `stateless::hypertree_verify` (`src/stateless.rs` L101–122) | `pub mod stateless` (non-hidden, no precondition doc) | **No** | Slice out-of-bounds panic at L114 in debug & release for `sig.len() < 3520` (`SHRINCS_SL`) |
| `AppliedPQC/shrincs-rs` | `stateless::xmss_pubkey_from_sig` (`src/stateless.rs` L50–73) | `pub mod stateless` (non-hidden, no precondition doc) | **No** | `split_at(560)` panic at L58 or slice out-of-bounds at L65 in debug & release for `sig.len() < 704` (`SHRINCS_SL`) |
| `AppliedPQC/shrincs-rs` | `stateless::fors_pubkey_from_sig` (`src/stateless.rs` L180–213) | `pub mod stateless` (non-hidden, no precondition doc) | **No** | Slice out-of-bounds panic at L191/L201 in debug & release for `sig.len() < 2240` (`SHRINCS_SL`) |
| `AppliedPQC/shrincs-rs` | `wots::wots_tw_pubkey_from_sig` (`src/wots.rs` L229–236) | `pub mod wots` (non-hidden, no precondition doc) | **No** | Unconditional `.expect("WOTS-TW encoding cannot fail")` panic at L235 in debug & release for `sig.len() < 560` |
| `AppliedPQC/shrincs-rs` | `wots::WotsC::encode_verify` (`src/wots.rs` L317–329) | `pub trait WotsVariant` on `pub struct WotsC` | **No** | Index out-of-bounds panic at L327 (`[prefix[0], prefix[1]]`) in debug & release for `prefix.len() < 2` |
| **`bdk_shrincs`** (`PIN-R1-net-wallet`) | `bdk_shrincs::verify` (L631–674), `signature_kind` (L307–327), `signature_len_from_indicator` (L278–284), `PublicKey::from_slice` (L347–351) | Top-level documented `pub` API | **Yes** | None (explicitly guarantees "Never panics, whatever the input") |
| `bdk_shrincs` | `internals::slh_dsa_verify` (`stateless.rs` L249–280) | `#[doc(hidden)] pub mod internals` | **Yes** | None (checks `signature.len() != 5776 \|\| ctx.len() > 255`) |
| `bdk_shrincs` | `internals::fxmss_pubkey_from_sig` (`fxmss.rs` L105–129), `internals::wots_c_pubkey_from_sig` (`wots.rs` L221–245), `internals::wots_tw_pubkey_from_sig` (`wots.rs` L95–119) | `#[doc(hidden)] pub mod internals` ("Not part of the stable API"; length preconditions documented) | **No** | Debug: `debug_assert_eq!` or `split_at` panic. Release: `split_at(514)` / slice out-of-bounds panic on short `signature` |

## 2. Detailed Defect Analysis (`AppliedPQC/shrincs-rs`)

`AppliedPQC/shrincs-rs` exports all six internal modules as first-class, non-hidden public modules in `src/lib.rs` lines 44–49 (`pub mod adrs; pub mod fxmss; pub mod hash; pub mod params; pub mod stateless; pub mod wots;`). Unlike `bdk_shrincs::internals`, these modules carry neither `#[doc(hidden)]` nor an unstable-API disclaimer, and the affected functions carry no doc comments stating slice-length preconditions.

1. **`wots::wots_tw_pubkey_from_sig` (`src/wots.rs` L229–236) turns a checked `Option` into a misleading panic:**
   - The shared helper `wots::pubkey_from_sig` (`src/wots.rs` L137–159) begins by checking `if sig.len() < V::PREFIX + V::chains_size() { return None; }` (L143–145) before calling `V::encode_verify` (L147).
   - `wots_tw_pubkey_from_sig` invokes `pubkey_from_sig::<S, WotsTw>(...)` and unwraps the `Option` at L235 with `.expect("WOTS-TW encoding cannot fail")`.
   - Whenever `sig.len() < 560`, `pubkey_from_sig` returns `None` from the length check at L143, and `wots_tw_pubkey_from_sig` panics unconditionally in both debug and release builds with the factually erroneous message `"WOTS-TW encoding cannot fail"`.

2. **`stateless::hypertree_verify` (`src/stateless.rs` L101–122) is a `-> bool` verifier that panics on short signatures:**
   - Unlike `stateless::slh_dsa_verify` in the same file (L285–300, which returns `false` on mismatched length), `hypertree_verify` performs no length check on `sig`.
   - At L114 it indexes `&sig[j * p.xmss_signature_size()..(j + 1) * p.xmss_signature_size()]` across `j in 0..p.d`. Under `SHRINCS_SL` (`d = 5`, `xmss_signature_size() = 704`, total `3520` bytes), any `sig.len() < 3520` panics in both debug and release builds instead of returning `false`.

3. **`stateless::xmss_pubkey_from_sig` (`src/stateless.rs` L50–73) and `stateless::fors_pubkey_from_sig` (`src/stateless.rs` L180–213) perform unchecked slicing:**
   - `xmss_pubkey_from_sig` executes `sig.split_at(WOTS_TW_CHAINS_SIZE)` at L58 (panicking for `sig.len() < 560`) and `&auth[k * N..(k + 1) * N]` at L65 (panicking for `560 <= sig.len() < 704` under `SHRINCS_SL`).
   - `fors_pubkey_from_sig` indexes `&sig[offset..offset + N]` at L191 and L201 across `p.k * (p.a + 1)` blocks (panicking for `sig.len() < 2240` under `SHRINCS_SL`).

4. **`wots::WotsC::encode_verify` (`src/wots.rs` L317–329) indexes `prefix` without bounds checks:**
   - Both `WotsVariant` (L42) and `WotsC` (L241) are public. `WotsC::encode_verify` reads `[prefix[0], prefix[1]]` at L327 without checking `prefix.len() >= 2`, panicking in both debug and release builds on empty or 1-byte prefixes instead of returning `None`.

5. **Unvalidated public-field `SlhParams` causes debug panics and an uncatchable release out-of-memory `SIGABRT` in `slh_dsa_verify` / `slh_dsa_verify_internal`:**
   - `SlhParams` (`src/params.rs` L82–92) exposes all four numeric fields as `pub` (`pub d`, `pub h_prime`, `pub a`, `pub k`) with no constructor invariant.
   - `SlhParams::tree_index_bits()` (`src/params.rs` L104–106) computes `self.h() - self.h_prime`. When a caller passes `SlhParams { name: "bad", d: 0, h_prime: 1, a: 1, k: 1 }` and a matching `sig` of length `p.signature_size() = 48` to `slh_dsa_verify`, the length check at `src/stateless.rs` L310 passes, and `digest_message` calls `p.m()` -> `p.tree_index_bits()`:
     - In **debug builds**, `0usize - 1usize` panics (`attempt to subtract with overflow`).
     - In **release builds**, `0usize.wrapping_sub(1)` wraps to `usize::MAX`, `div_ceil(8)` yields `2^61`, and `h_msg_sl` (`src/hash.rs` L149) executes `Vec::with_capacity(out_len.next_multiple_of(32))` requesting `2,305,843,009,213,693,984` bytes, aborting the process via `SIGABRT` (exit code 134), which `std::panic::catch_unwind` cannot intercept.
   - Similarly, `a = 0` or `k = 0` trips `assert!(b > 0 && b <= 32 && out_len > 0)` in `hash::base_2b` (`src/hash.rs` L253) in both debug and release builds.

## 3. Verification of Panic-Freedom in Top-Level Entry Points and Companion Crates

- **`AppliedPQC/shrincs-rs` top-level `verify` / `Shrincs256::verify` (`src/lib.rs` L346–396, L428–430):** `pk` is statically typed as `&[u8; 48]`. `ctx.len() >= 256 || sig.is_empty()` returns `false` (L347). Indicator `255` dispatches to `slh_dsa_verify(..., &SHRINCS_SL)`, which enforces `sig.len() == 5776` before slicing. Indicators `0..=254` enforce `548..=4619` (L363), decode `index_len` in `1..=8` bytes into `[0u8; 8]`, check `index_fits` without shifting by `>= 64` (`src/fxmss.rs` L30–32), and enforce exact FXMSS payload length `514 + 16 * leaf_depth` (`src/fxmss.rs` L126). `adrs.node_height()` increments from `255 - leaf_depth` to `255` without `u8` overflow, and `shr(x, n)` guards `n >= 64`. Zero panics across all 272,622 debug and 278,322 release calls.
- **`yuvadm/shrincs` (`PIN-R1-impl-yuvadm`, `src/lib.rs` L19–40, `src/verify.rs` L28–75, `src/wire.rs` L13–71):** The strongest encapsulation of the three crates. Every internal module is private (`mod ...;`), leaving `shrincs::verify(message, signature, context, public_key)` as the sole public verification entry point. `PublicKey::parse` and `Signature::parse` use checked `try_into`, `split_first`, `split_first_chunk`, and `split_at_checked`; `context_header` checks `MAX_MESSAGE_LEN` and `u8::try_from(context.len())`; `merkle_root` shifts `index >>= 1` per level and computes `height + (level + 1) as u8 <= 255`. Zero panics on any combination of `public_key`, `signature`, `context`, and `message` slices in debug and release builds.
- **`shrincsnet/bdk-dev/crates/shrincs` (`PIN-R1-net-wallet`, `crates/shrincs/src/lib.rs` L627–674):** Top-level `verify`, `signature_kind` (L307–327), `signature_len_from_indicator` (L278–284), `PublicKey::from_slice` (L347–351), and `internals::slh_dsa_verify` (`stateless.rs` L249–280) are strictly panic-free (0 panics in debug and release). Note that `crates/shrincs/src/lib.rs` L48–54 re-exports `fxmss::*`, `hash::*`, `stateless::*`, and `wots::*` under `#[doc(hidden)] pub mod internals` with the warning `"Internals exposed for conformance testing only. Not part of the stable API."` Calling `internals::fxmss_pubkey_from_sig`, `internals::wots_c_pubkey_from_sig`, or `internals::wots_tw_pubkey_from_sig` directly with short slices panics in both debug (`debug_assert_eq!` / `split_at`) and release (`split_at` / slice out-of-bounds) builds; `stateless.rs` keeps `hypertree_verify`, `xmss_pubkey_from_sig`, and `fors_pubkey_from_sig` private.

## 4. Suggested Remediation

- **For `AppliedPQC/shrincs-rs`:** Either restrict `fxmss`, `stateless`, and `wots` verification helpers to `pub(crate)` (as in `yuvadm/shrincs`) or mark them `#[doc(hidden)]` / feature-gate them for conformance tests; if they remain part of the public component API, (a) add exact-length checks returning `false`/`None` in `hypertree_verify`, `xmss_pubkey_from_sig`, `fors_pubkey_from_sig`, and `WotsC::encode_verify`, (b) change `wots_tw_pubkey_from_sig` to return `Option<Hash>` instead of calling `.expect("WOTS-TW encoding cannot fail")`, and (c) make `SlhParams` fields private behind a validating constructor enforcing `d >= 1`, `h_prime >= 1`, `1 <= a <= 31`, `k >= 1`, and `tree_index_bits() <= 64`.
- **For `bdk_shrincs`:** Consider gating `pub mod internals` behind an opt-in Cargo feature (e.g., `conformance-internals`) rather than exposing unguarded helpers in default builds.

## 5. Attribution and Sources

- `AppliedPQC/shrincs-rs` at `e4b37e8c7536ae54f616f55d7e5f73970ad18918`, CC0-1.0 (no conditions; credited as a courtesy): https://github.com/AppliedPQC/shrincs-rs/tree/e4b37e8c7536ae54f616f55d7e5f73970ad18918 (verified blob SHAs: `src/lib.rs` `edf3abec…`, `src/stateless.rs` `52ca4bce…`, `src/wots.rs` `b292df63…`, `src/params.rs` `51cb51f2…`, `src/hash.rs` `98e035d8…`, `src/fxmss.rs` `bd45666e…`).
- `yuvadm/shrincs` at `fa5eb85a664562efc74a50a99b69e4cdf71819ca`, MIT, Copyright (c) as stated in the repository LICENSE: https://github.com/yuvadm/shrincs/tree/fa5eb85a664562efc74a50a99b69e4cdf71819ca (verified blob SHAs: `src/lib.rs` `fd3cf99a…`, `src/verify.rs` `26ffca65…`, `src/wire.rs` `df27996b…`, `src/stateful.rs` `dd5baee9…`, `src/stateless.rs` `eef3540a…`).
- `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `crates/shrincs/src/{lib,fxmss,stateless,wots,hash}.rs`, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab. Licence not asserted by GitHub (`crates/shrincs/Cargo.toml` states `MIT OR Apache-2.0`). Not copied into this repository.

Test network: none.
