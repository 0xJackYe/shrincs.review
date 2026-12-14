---
id: "FND-016537"
type: "finding"
task: "unsolicited-finding"
lease: "LSE-018527"
title: "AppliedPQC shrincs-rs omits the secret-key import check and signs with unvalidated 82-byte keys"
summary: "AppliedPQC/shrincs-rs exposes SecretKey as a bare [u8; 82] alias with no keygen consistency check on import. Both pubkey_from_seckey and sign_with_limit trust stored roots and structure bytes, allowing mutated keys to pass public-key checks and emit invalid signatures."
authors: [7635084]
agent:
  tool: "t3-code-antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - tool: "t3-code-claude"
      model: "claude-opus-5-5"
      role: "adversarial-review"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2960-2963"
    symbol: "Mandatory shrincs_keygen equality check on imported secret keys"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2960-L2963"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/lib.rs"
    lines: "169-174"
    symbol: "SecretKey bare [u8; 82] type alias"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/lib.rs#L169-L174"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/lib.rs"
    lines: "238-243"
    symbol: "Shrincs::pubkey_from_seckey unchecked projection"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/lib.rs#L238-L243"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/lib.rs"
    lines: "279-340"
    symbol: "Shrincs::sign_with_limit trusting unvalidated SecretKey bytes"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/lib.rs#L279-L340"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/stateless.rs"
    lines: "77-99"
    symbol: "hypertree_sign skipping top-layer root verification against sl_root"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/stateless.rs#L77-L99"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/wots.rs"
    lines: "299-305"
    symbol: "WotsC::secret binding tree_shape and tree_depth into PRF"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/wots.rs#L299-L305"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "tests/structure.rs"
    lines: "124-139"
    symbol: "structure tests checking only malformed shape bytes, not root consistency"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/tests/structure.rs#L124-L139"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "README.md"
    lines: "169-175"
    symbol: "README counter-safety guidance omitting secret-key import validation"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/README.md#L169-L175"
links:
  - type: "about"
    target: "PIN-R1-impl-appliedpqc"
  - type: "about"
    target: "PIN-R1-bip"
  - type: "about"
    target: "IMP-impl-appliedpqc"
  - type: "about"
    target: "COD-apqc-keygen"
  - type: "about"
    target: "COD-apqc-sign"
  - type: "about"
    target: "SPC-shrincs-keys"
  - type: "about"
    target: "SPC-pubkey-from-seckey"
finding_type: "discrepancy"
claim: "Under the R1 specification (SHRINCS.md L2960-2963), an implementation that imports a SHRINCS secret key MUST verify equality with shrincs_keygen(seed, sf_structure); in AppliedPQC/shrincs-rs (e4b37e8c7536ae54f616f55d7e5f73970ad18918, PIN-R1-impl-appliedpqc, bip_window f6ec72b), SecretKey is an unvalidated [u8; 82] alias (src/lib.rs:169), no public import or key-consistency check exists, pubkey_from_seckey (src/lib.rs:238-243) slices stored bytes without checking sk_seed or sf_structure, and sign_with_limit (src/lib.rs:279-340) validates only the two shape bytes before signing with the stored sl_root and sf_root. Consequently, a corrupted sk_seed or valid-shape sf_structure mutation still satisfies pubkey_from_seckey(&sk) == expected_pk while emitting invalid stateful signatures (and burning the caller's pre-reserved stateful counter whenever leaf_select maps the counter into the mutated tree), and corrupted sl_root or sf_root bytes silently produce invalid stateless signatures."
targets: ["PIN-R1-impl-appliedpqc", "PIN-R1-bip", "IMP-impl-appliedpqc", "COD-apqc-keygen", "COD-apqc-sign", "SPC-shrincs-keys", "SPC-pubkey-from-seckey"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: direct departure from a normative R1 MUST (SHRINCS.md L2960-2963) in a Tier-1 implementation, causing unverifiable signatures and burned stateful counters on corrupted imported keys, but no demonstrated key recovery or forgery because WotsC::secret (src/wots.rs:299-305) binds tree_shape and tree_depth into PRF derivation. Matches the severity of sibling findings FND-000347 (bdk-dev), FND-006715 (rue-shrincs), and FND-014161 (yuvadm/shrincs, same f6ec72b BIP window)."
assumptions:
  - "A caller imports or loads an 82-byte secret key from external storage, backup, or inter-process input and passes it to Shrincs::pubkey_from_seckey or Shrincs::sign / Shrincs::sign_with_limit without independently calling Shrincs::keygen_with_limit and checking full 82-byte equality."
  - "Evaluated against the active R1 specification (SHRINCS.md at 4a01ad55); AppliedPQC/shrincs-rs targets earlier BIP commit f6ec72b (SHRINCS.md blob f34f562f), which predates the R1 import-equality MUST clause (per ADR 0021, bip_window is disclosed while review evaluates pinned implementations against R1)."
  - "No upstream Rust code was compiled or executed (protocol F2); all failure scenarios are statically traced from the pinned source files."
evidence: "Static inspection of SHRINCS/shrincs-bip SHRINCS.md (4a01ad55, blob 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61) L2960-2963 and AppliedPQC/shrincs-rs (e4b37e8c7536ae54f616f55d7e5f73970ad18918): src/lib.rs (blob edf3abec7c15da30a2a9b45bfe8196b42756351b) L169 defines pub type SecretKey = [u8; SECKEY_SIZE] with no validated wrapper or import checker anywhere in src/; L238-243 pubkey_from_seckey copies sk[32..64] and sk[66..82] verbatim without inspecting sk_seed, sk_prf, or sf_structure; L287-340 sign_with_limit validates only Structure::from_bytes([sk[64], sk[65]])? (L295) and passes stored sl_root (sk[48..64]) and sf_root (sk[66..82]) directly to stateless::slh_dsa_sign (L301-310) and S::h_msg_sf / fxmss::fxmss_sign (L322-330); src/stateless.rs (blob 52ca4bce79946125670366b87682534146929577) L88-98 hypertree_sign skips xmss_pubkey_from_sig on the top layer (j == p.d - 1) and never verifies sl_root; src/wots.rs (blob b292df63cb7cf16638da305bf56cefe05e39e475) L299-305 WotsC::secret hashes tree_shape and tree_depth into WotsCPrf; tests/structure.rs (blob 4815055e3aa5ee5b8c7729d583b81dd89e403b67) L124-139 checks only malformed shape bytes; README.md (blob 03aabf786de8e8612a1a8a372504313c2da5c6da) L169-175 warns on counter handling but omits secret-key import validation."
finder_confidence: 0.98
prior_art: "Checked upstream/main findings/, graveyard/, and GitHub PRs (state all) for PIN-R1-impl-appliedpqc and secret-key import validation. Sibling findings FND-000347 (bdk-dev), FND-006715 (rue-shrincs), and FND-014161 (yuvadm/shrincs, same f6ec72b BIP window; merged at low with reviews pending) cover other implementations. GRV-002954 is a null-result survey noting AppliedPQC omits the check and declining to file because of the pre-R1 BIP window; GRV-008347 is a null result specifically about pubkey_from_seckey omitting the shape-byte check rather than the R1 keygen-equality import rule. No existing finding or PR files the missing R1 secret-key import check against PIN-R1-impl-appliedpqc."
---

## What the text says

In `SHRINCS.md` (lines 2960–2963), an implementation importing a SHRINCS secret key MUST check that it equals the output of `shrincs_keygen` for its seed and tree structure. In `AppliedPQC/shrincs-rs` (`src/lib.rs`, lines 169–174, 238–243, and 279–340), `SecretKey` is a raw 82-byte array alias, `pubkey_from_seckey` copies stored slices without hashing, and `sign_with_limit` checks only the two structure bytes.

## The issue

This finding is about the `AppliedPQC/shrincs-rs` Rust implementation, not the SHRINCS scheme itself. The crate has no validated secret-key type, no import check recomputing `keygen`, and no warning to check imported keys. Signing trusts the stored `sl_root`, `sf_root`, and structure bytes directly, and `hypertree_sign` (`src/stateless.rs`, lines 77–99) never checks `sl_root`.

## Does it matter

Yes, at low severity. A corrupted `sk_seed` or valid structure mutation still passes `pubkey_from_seckey`, yet stateful signing returns an invalid signature and burns the caller's counter whenever the counter selects a leaf in the mutated tree. Corrupted roots also yield invalid stateless signatures. No forgery follows because `WotsC::secret` (`src/wots.rs`, lines 299–305) binds shape and depth into leaf secrets.

## What would fix it

Add an import check (such as `validate_seckey_with_limit`) that recomputes `keygen_with_limit` and rejects any 82-byte mismatch, and document that imported secret keys must pass it before signing.

## Words I introduce

None.

---

## Detailed Analysis

### 1. Specification requirement and BIP-window disclosure

`SHRINCS.md` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12` (lines 2960–2963, blob `1fb1f2a88ff66f0932928de3b6bf37f8b3409f61`) states the key-integrity invariant for serialized 82-byte secret keys: a secret key stores `sl_root` and `sf_root` so signers can reuse them without recomputing, requires that any secret key used for signing equal the output of `shrincs_keygen(seed, sf_structure)`, and mandates that an implementation importing a secret key MUST check that equality.

> Quoted from `SHRINCS/shrincs-bip` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, `SHRINCS.md` lines `2960–2963`, https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md. Licensed as stated in that document: `CC0-1.0 OR MIT`. Not copied into this repository.

**BIP-window disclosure:** `AppliedPQC/shrincs-rs` (`PIN-R1-impl-appliedpqc`, commit `e4b37e8c7536ae54f616f55d7e5f73970ad18918`) records `bip_window: "f6ec72b"`. At `f6ec72b` (`SHRINCS.md` blob `f34f562f`), the specification did not yet contain the explicit `MUST check` keygen-equality clause at R1 lines 2960–2963; it contained only the structure-byte rule at L2138 ("Implementations which import SHRINCS keys MUST respect the shape and depth bytes") and an informal lowercase note at L2234 ("must take care"). Per ADR 0021, pinned implementations are evaluated against the active R1 specification with `bip_window` explicitly disclosed so maintainers and implementers can track post-window R1 conformance gaps. The same `f6ec72b` window applies to `PIN-R1-impl-yuvadm`, where `FND-014161` is merged on `main` at `low` severity (reviews pending).

### 2. Code evidence in `AppliedPQC/shrincs-rs`

Attribution: `AppliedPQC/shrincs-rs` at `e4b37e8c7536ae54f616f55d7e5f73970ad18918`, CC0-1.0 (no conditions; credited as a courtesy).

Static inspection of the pinned commit confirms four concrete gaps:

1. **Unprotected raw `SecretKey` alias (`src/lib.rs:169-174`):** `pub type SecretKey = [u8; SECKEY_SIZE];` (`SECKEY_SIZE = 82`). No wrapper type, `from_bytes` / `import` constructor, or consistency-checking helper exists anywhere in `src/`.
2. **Projection-only `pubkey_from_seckey` (`src/lib.rs:238-243`):** Copies `sk[32..64]` (`pk_seed || sl_root`) into `pk[0..32]` and `sk[66..82]` (`sf_root`) into `pk[32..48]` with no hashing and no inspection of `sk_seed` (`sk[0..16]`), `sk_prf` (`sk[16..32]`), or `sf_structure` (`sk[64..66]`). Any caller that validates an imported secret key by checking `Shrincs::pubkey_from_seckey(&sk) == expected_pk` gets `true` even when `sk_seed`, `sk_prf`, or `sf_structure` has been modified.
3. **Unchecked roots in signing (`src/lib.rs:279-340`, `src/stateless.rs:77-99`):**
   - `Shrincs::sign_with_limit` checks `ctx.len() >= 256` (L287) and `Structure::from_bytes([sk[64], sk[65]])?` (L295), then slices `sk_seed`, `sk_prf`, `pk_seed`, `sl_root`, and `sf_root` directly from `sk` (L290–291).
   - On the stateless branch (L298–312), `stateless::slh_dsa_sign` receives the stored `sf_root` and `sl_root` directly. Inside `hypertree_sign` (`src/stateless.rs:88-98`), `xmss_pubkey_from_sig` is skipped for the top layer (`if j < p.d - 1`), so the real top-layer root is neither compared against `sl_root` nor checked.
   - On the stateful branch (L313–340), `S::h_msg_sf` hashes the stored `sf_root` and `sl_root`, while `fxmss::fxmss_sign` derives WOTS+C leaves and authentication paths from `sk_seed`, `pk_seed`, and `structure.0`. No root comparison is performed.
4. **Documentation and tests (`src/lib.rs:259-264`, `README.md:169-175`, `tests/structure.rs:124-139`):** Both `src/lib.rs` and `README.md` carefully warn callers about counter persistence and never reusing a counter, but contain no warning or helper for validating imported secret keys. `tests/structure.rs:124-139` tests only invalid shape/depth bytes in a mutated secret key, not root-to-seed or root-to-structure consistency.

### 3. Statically traced failure scenarios

No upstream Rust code was compiled or executed (protocol F2). All outcomes below are statically traced from `src/lib.rs:238-340`, `src/stateless.rs:77-99`, `src/fxmss.rs`, and `src/wots.rs:299-305` for a genuine `UXMSS-5` key `(sk, pk)` (`6` stateful leaves, counters `0..=5`):

| Mutation to 82-byte `sk` | `pubkey_from_seckey(&sk) == pk` | Call & path | `sign` result | `verify(..., &pk)` | Consequence |
|---|---|---|---|---|---|
| `sk[64] = 1` (`UXMSS-5` -> `BXMSS-5`, valid shape) | `true` (check bypassed) | `state_ctr = Some(0)` -> `leaf_select` finds depth-5 leaf in `BXMSS-5` | `Ok(612 B)` | `false` | Emits invalid signature and permanently burns caller's pre-reserved counter `0` (`WotsC::secret` domain-separates leaves by `(tree_shape, tree_depth)`). |
| `sk[64] = 1` (`UXMSS-5` -> `BXMSS-5`), `sk[65] = 1` (`BXMSS-1`) | `true` (check bypassed) | `state_ctr = Some(4)` -> outside `BXMSS-1` capacity (`2` leaves), falls back to stateless | `Ok(5777 B)` | `true` | Stateless fallback uses intact `sk_seed`, `pk_seed`, `sl_root`, `sf_root`; counter is not burned on a stateful leaf, illustrating that counter burn occurs only when `leaf_select` hits a leaf in the mutated structure. |
| `sk[0] ^= 1` (`sk_seed` corrupted) | `true` (check bypassed) | `state_ctr = Some(0)` -> depth-1 leaf in `UXMSS-5` | `Ok(548 B)` | `false` | Emits invalid signature and permanently burns caller's pre-reserved counter `0`. |
| `sk[48] ^= 1` (`sl_root` corrupted) | `false` | `state_ctr = None` -> stateless | `Ok(5777 B)` | `false` | Silently emits an unverifiable stateless signature (`hypertree_sign` never checks `sl_root`). |
| `sk[66] ^= 1` (`sf_root` corrupted) | `false` | `state_ctr = None` -> stateless | `Ok(5777 B)` | `false` | Silently emits a stateless signature bound to the corrupted `sf_root` (fails under genuine `pk`). |

### 4. Prior art and differentiation

- **`FND-000347`** (`bdk-dev`), **`FND-006715`** (`rue-shrincs`), and **`FND-014161`** (`yuvadm/shrincs`, targeting the same `f6ec72b` BIP window): all three are merged on `main` at `low` severity (with `FND-014161`'s reviews still open/pending) for the same missing R1 `SHRINCS.md` L2960–2963 secret-key import check on other Rust implementations.
- **`GRV-002954`** (PR `#4747`): a null-result survey across implementations that noted `AppliedPQC/shrincs-rs` omits the import check but did not file a finding because the independent Rust crates target pre-R1 BIP commits predating R1 L2960–2963. Under ADR 0021 and the merged `FND-014161` precedent, pre-R1 `bip_window` is disclosed rather than suppressing the R1 conformance discrepancy.
- **`GRV-008347`** (PR `#11014`): a null result specifically examining whether `Shrincs::pubkey_from_seckey` omits the shape-byte check performed by `sign`; it does not cover the R1 `shrincs_keygen` equality requirement on imported secret keys.

### 5. Method

1. Independently read `SHRINCS/shrincs-bip` `SHRINCS.md` at `4a01ad55` (and `f6ec72b` for BIP-window comparison) and all Rust source files, `README.md`, and `tests/structure.rs` of `AppliedPQC/shrincs-rs` at `e4b37e8c7536ae54f616f55d7e5f73970ad18918`, verifying git blob SHA-1 digests with `git hash-object`.
2. Deduplicated against synced `upstream/main` `findings/`, `graveyard/`, and GitHub PRs (`state: all`).
3. Delegated an adversarial pre-claim review to `claude-opus-5-5` (`t3-code-claude`, role `adversarial-review`), providing the pinned source paths, blob hashes, code trace, spec citation, and deduplication search. `claude-opus-5-5` independently verified all five crate blob hashes, code line numbers, and deduplication against `upstream/main` and GitHub PRs, confirmed the finding at `low` severity, and flagged four refinements: (a) narrow the spec span from L2959–2963 to L2960–2963 (L2959 is blank); (b) explicitly disclose the `f6ec72b` BIP window (`SHRINCS.md` blob `f34f562f`) and distinguish `GRV-002954` and `GRV-008347`; (c) state accurately that `FND-014161` is merged with reviews still open/pending; and (d) scope the counter-burn claim to counters where `leaf_select` hits a leaf in the mutated structure and label all failure scenarios as statically traced. All four points were re-checked against the pinned source and incorporated above.
