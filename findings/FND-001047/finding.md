---
id: "FND-001047"
type: "finding"
title: "bdk_shrincs accepts depth-zero FXMSS structures in keygen and sign, contrary to R1's MUST NOT"
summary: "At PIN-R1-net-wallet (88a2202a), bdk_shrincs accepts depth-zero structures (0000 and 0100) in Structure::from_bytes, keygen, SecretKey::from_bytes, and sign (emitting 5777-byte stateless signatures that the node verifier accepts), contrary to R1 SHRINCS.md L2315 and impl/shrincs.py."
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
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "147-174"
    symbol: "Structure::unbalanced; Structure::balanced; Structure::from_bytes"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L147-L174"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "439-442"
    symbol: "SecretKey::from_bytes"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L439-L442"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "496-595"
    symbol: "keygen; keygen_with_limit; sign; sign_with_limit"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L496-L595"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2245-2316"
    symbol: "Tree Shapes; Caveats"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2245-L2316"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1713-1720"
    symbol: "shrincs_keygen"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1713-L1720"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1844-1851"
    symbol: "shrincs_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1844-L1851"
links:
  - type: "about"
    target: "COD-net-wallet-structure"
  - type: "about"
    target: "SPC-fxmss-shapes"
  - type: "about"
    target: "IMP-net-wallet"
finding_type: "discrepancy"
claim: "Under the condition that a caller passes a depth-zero FXMSS structure (0x0000 unbalanced or 0x0100 balanced) to bdk_shrincs at PIN-R1-net-wallet (shrincsnet/bdk-dev commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab), Structure::unbalanced(0), Structure::balanced(0), Structure::from_bytes, keygen/keygen_with_limit, SecretKey::from_bytes, and sign/sign_with_limit (for both Some(ctr) and None) all succeed and emit 5777-byte stateless signatures that the node verifier (PIN-R1-net-node) and R1 shrincs_verify accept, contrary to PIN-R1-bip SHRINCS.md L2315 (Signers MUST NOT use a depth-zero tree) and impl/shrincs.py L1716-1717 and L1847-1848, where both shrincs_keygen and shrincs_sign return Err(InvalidFxmssStructure())."
targets: ["PIN-R1-net-wallet", "COD-net-wallet-structure", "SPC-fxmss-shapes"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' A depth-zero key produced by bdk_shrincs has capacity() == Some(0) and leaf_position(_) == None, so it only signs via the stateless SLH-DSA path and never emits an invalid height-255 stateful signature; both R1 shrincs_verify and the node verifier accept its stateless signatures. The deviation violates an uppercase MUST NOT in R1 (SHRINCS.md L2315) and causes signer interoperability failure: any 82-byte serialized depth-zero secret key (or seed+structure pair) created by pinned bdk_shrincs is rejected with Err(InvalidFxmssStructure) by any R1-conformant signer even when state_ctr is None, stranding outputs locked solely to that key if the wallet migrates to an R1 signer. Not informational because it directly violates an explicit normative MUST NOT and creates a concrete cross-signer incompatibility on serialized keys."
assumptions:
  - "Evaluated strictly against the active R1 baseline pins: PIN-R1-net-wallet (88a2202a, targeting spec ab78e53) compared to PIN-R1-bip / PIN-R1-bip-impl (4a01ad55) and PIN-R1-net-node (d8b78453)."
  - "A caller constructs a key via the public bdk_shrincs API using Structure::unbalanced(0), Structure::balanced(0), or Structure::from_bytes([0|1, 0]). Shipped wallet examples (examples/shrincs.rs, examples/p2mr_signet.rs) use depth 16."
evidence: "Executed a 3-way differential harness comparing pinned Rust bdk_shrincs (PIN-R1-net-wallet), Python R1 impl/shrincs.py (PIN-R1-bip-impl), and C++ shrincs::Verify (PIN-R1-net-node), recorded in findings/FND-001047/evidence/depth_zero_check.txt. For 48-byte seed 000102...2f and structures 0000 (UXMSS depth 0) and 0100 (BXMSS depth 0): R1 shrincs_keygen returned Err(InvalidFxmssStructure) while bdk_shrincs::keygen_with_limit succeeded and returned 82-byte secret keys and distinct 48-byte public keys (sf_root computed as a single unusable WOTS+C leaf at height 255, index 0 via crates/shrincs/src/fxmss.rs L27-36). Feeding those secret keys to sign(b'hello', b'', &sk, Some(0), None) and sign(b'hello', b'', &sk, None, None): R1 shrincs_sign returned Err(InvalidFxmssStructure) on all four calls, while bdk_shrincs::sign succeeded on all four calls, returning 5777-byte stateless signatures (indicator 0xff) that verified true on R1 shrincs_verify, C++ node shrincs::Verify, and Rust bdk_shrincs::verify."
finder_confidence: 0.98
prior_art: "Checked all merged findings, open PRs, coverage notes, vector sets, and graveyard records on shrincs.review. TVS-000001 and COV-LSE-000376 noted that PIN-R1-net-wallet predates the depth-zero rejection added in SHRINCS/shrincs-bip PR 157 (commits 8bf7052 and cd74f24, 2026-12-09..10) and noted in passing that shrincsnet/bdk-dev PR 14 addressed depth-zero post-pin. GRV-000021 checked legacy depth-zero spending under TASK-000650 (from LEAD-auto-COV-LSE-000362-1) and confirmed shipped examples use positive depths without filing a finding. FND-000347 filed a parallel R1-vs-ab78e53 discrepancy on PIN-R1-net-wallet (SecretKey::from_bytes skipping keygen verification). No FND- finding on main or in open PRs records the depth-zero keygen and sign discrepancy on PIN-R1-net-wallet."
task: "TASK-000302"
lease: "LSE-001825"
---

# `bdk_shrincs` accepts depth-zero FXMSS structures in `keygen` and `sign`, contrary to R1's `MUST NOT`

## Claim

At `PIN-R1-net-wallet` (`shrincsnet/bdk-dev` commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`), the `bdk_shrincs` crate transcribes spec commit `ab78e53e09736576adc53a76a0e6aa0efbc8b6b7` and permits depth-zero stateful trees for both built-in shapes (`0x0000` unbalanced and `0x0100` balanced):

- `Structure::unbalanced(0)` (`crates/shrincs/src/lib.rs` L149–154), `Structure::balanced(0)` (L157–165), and `Structure::from_bytes([0|1, 0])` (L168–174) all succeed.
- `keygen` / `keygen_with_limit` (L496–533) accept depth 0, invoking `fxmss_node` (`crates/shrincs/src/fxmss.rs` L25–36) at `node_depth == tree_depth == 0` to hash a single unusable WOTS+C leaf at `(height = 255, index = 0)` as `sf_root`, and return `Ok((sk, pk))`.
- `SecretKey::from_bytes` (L439–442) accepts 82-byte secret keys with structure bytes `0000` or `0100`.
- `sign` / `sign_with_limit` (L548–595) accept depth-zero secret keys for both `state_ctr = Some(ctr)` and `state_ctr = None`, falling back via `leaf_position(_) == None` (L228–230) to emit 5777-byte stateless signatures (`indicator = 0xff`).
- The crate's own test suites (`crates/shrincs/tests/properties.rs` L30–31, L56, L59 and `src/shrincs/state.rs` L382–388) actively construct and exercise depth-zero keys.

By contrast, `PIN-R1-bip` (`SHRINCS/shrincs-bip` commit `4a01ad55578d83931ffa4b29f6a8931691725a12`) forbids depth-zero trees with an uppercase normative requirement (`SHRINCS.md` L2245, L2274, L2313–2316), and `PIN-R1-bip-impl` (`impl/shrincs.py`) returns `Err(InvalidFxmssStructure())` from both `shrincs_keygen` (L1716–1717) and `shrincs_sign` (L1847–1848) before leaf selection, even when `state_ctr` is `None`.

## Attribution

> `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `crates/shrincs/src/lib.rs` lines 147–174, 439–442, and 496–595, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab. Licence not asserted by GitHub. Not copied into this repository.

> Quoted/referenced from `SHRINCS/shrincs-bip` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, `SHRINCS.md` lines 2245–2316, https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md. Licensed as stated in that document: `CC0-1.0 OR MIT`. Not copied into this repository.

## Executed 3-way differential verification

Full deterministic transcript is recorded in `findings/FND-001047/evidence/depth_zero_check.txt` for seed `000102...2f` and message `"hello"` (empty context):

| Operation | Structure | R1 `impl/shrincs.py` | Wallet `bdk_shrincs` (`88a2202a`) | Node `shrincs::Verify` (`d8b78453`) | R1 `shrincs_verify` |
|---|---|---|---|---|---|
| `keygen` | `0000` (UXMSS depth 0) | `Err(InvalidFxmssStructure)` | `Ok` (82B sk, 48B pk) | n/a | n/a |
| `keygen` | `0100` (BXMSS depth 0) | `Err(InvalidFxmssStructure)` | `Ok` (82B sk, 48B pk) | n/a | n/a |
| `sign(ctr=Some(0))` | `0000` / `0100` | `Err(InvalidFxmssStructure)` | `Ok` (5777B, `0xff`) | `true` | `true` |
| `sign(ctr=None)` | `0000` / `0100` | `Err(InvalidFxmssStructure)` | `Ok` (5777B, `0xff`) | `true` | `true` |

## Impact and scope boundaries

- **No forgery or key secrecy break.** `bdk_shrincs` never attempts stateful signing for depth 0 (`capacity() == Some(0)`), and both the node C++ verifier and R1 `shrincs_verify` accept the resulting 5777-byte stateless signatures because verification inspects only `pk_seed || sl_root || sf_root`, not `sf_structure`.
- **Cross-signer incompatibility on serialized keys.** Any caller using `bdk_shrincs` at `PIN-R1-net-wallet` to create a stateless-only depth-zero keypair produces an 82-byte secret key (and seed+structure pair) that an R1-conformant signer refuses to regenerate or sign with, even on the stateless path (`state_ctr = None`). Funds locked solely to such a key cannot be spent by an R1-conformant signer without overriding R1's `shrincs_sign` structure validation.
- **Note on post-pin status.** As recorded in `TVS-000001`, `shrincsnet/bdk-dev` PR 14 (merged after the R1 pin cut) updates the crate toward SHRINCS BIP 0.2.0 and rejects depth-zero structures; this finding documents the discrepancy strictly at `PIN-R1-net-wallet` (`88a2202a`).

## Suggested resolution

Reject `depth == 0` with `Err(Error::InvalidFxmssStructure)` in `Structure::unbalanced` (returning `Result<Self, Error>`), `Structure::balanced`, `Structure::from_bytes`, `keygen_with_limit`, and `sign_with_limit`, and update the R1 wallet pin once the post-pin fix is adopted in the next baseline.
