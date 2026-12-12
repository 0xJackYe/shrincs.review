---
id: "FND-000347"
type: "finding"
title: "The wallet crate imports a SHRINCS secret key without the keygen check R1 makes mandatory, and signs with its stored roots"
summary: "R1 (L2961-2963) says an implementation that imports a secret key MUST check it equals shrincs_keygen's output. bdk_shrincs SecretKey::from_bytes checks only the structure bytes and trusts the stored sl_root and sf_root, which sign and ShrincsSigner::new then use as given."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2959-2963"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2959-L2963"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "434-442"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L434-L442"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "568-591"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L568-L591"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "148-160"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L148-L160"
links:
  - type: "about"
    target: "SPC-shrincs-keys"
  - type: "about"
    target: "IMP-net-wallet"
finding_type: "discrepancy"
claim: "Under the condition that a caller builds a bdk_shrincs secret key from bytes (SecretKey::from_bytes, a public API) rather than from a seed, the crate at PIN-R1-net-wallet (88a2202a) accepts any 82 bytes whose structure bytes parse, without recomputing sl_root or sf_root (crates/shrincs/src/lib.rs L434-442; its doc comment says the roots are trusted, not recomputed). sign then takes sl_root and sf_root from those bytes (L574-575) and feeds them into both paths, and ShrincsSigner::new (src/shrincs/signer.rs L148-160) accepts such a key and derives its public key from the same stored roots. This is contrary to SHRINCS.md at R1 (L2961-2963): a secret key used for signing MUST equal the output of shrincs_keygen for its seed and structure, and an implementation that imports one MUST check that. The rule entered the spec in commit 9627a3e (2026-12-10), after the crate's basis ab78e53."
targets: ["PIN-R1-net-wallet", "SPC-shrincs-keys"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions.' It is a direct departure from a MUST, but I found no way it breaks a property. A modified sl_root or sf_root makes the signer produce signatures that fail under the real public key (or derive a wrong public key), so the visible effect is lost availability and, on the stateful path, counters consumed by signatures that fail. A modified structure byte changes the WOTS+C secret values through the SF_WOTS_C_PRF address, so it does not reuse a one-time key. The wallet's own signer avoids the path: ShrincsSigner::generate regenerates the key from the seed (signer.rs L172-173). The gap is for other users of the public crate API. Not informational: the spec states the check as a MUST for importers, and the crate exposes exactly that import without it."
assumptions:
  - "SecretKey::from_bytes and ShrincsSigner::new are the crate's import path for a serialized key, for example one read back from storage or a backup."
  - "Recomputing at import costs a full key generation, from about 3 x 10^5 compressions (UXMSS) to 5.5 x 10^8 (BXMSS depth 20, SHRINCS.md L136-145). The spec makes no exception for that cost."
evidence: "Reading only; nothing built or run. SHRINCS.md at PIN-R1-bip (blob 1fb1f2a8) L2959-2963: the secret key holds copies of both roots that signing uses without recomputing; a secret key used for signing MUST equal shrincs_keygen's output for its seed and sf_structure; implementations MUST prevent its modification; an importer MUST check equality with shrincs_keygen. In SHRINCS/shrincs-bip the paragraph is added by commit 9627a3e (2026-12-10, 'note that secret key roots must not be modified'); it is absent at ab78e53, the commit the crate states. bdk-dev at 88a2202a: crates/shrincs/src/lib.rs (blob c5267090) L434-442, SecretKey::from_bytes calls Structure::from_bytes on bytes 64-65 and returns the key; its doc comment says the embedded roots are trusted, not recomputed, and that mismatched roots give signatures that fail. L450-455 public_key() copies pk_seed and sf_root and sl_root from the stored bytes. L568-591 sign_with_limit reads sl_root and sf_root from the key (L574-575) and passes them to the stateless path (L583-590) and the stateful path. src/shrincs/signer.rs (blob bd2512d3) L148-160 ShrincsSigner::new takes any SecretKey; L166-176 generate instead calls keygen on the seed. Callers of SecretKey::from_bytes in the repository: crates/shrincs/tests only."
finder_confidence: 0.85
prior_art: "COV-LSE-000435 notes that secret-key import checks the structure (lib.rs L439-441) and does not consider the roots. TASK-000775 asks whether the new MUST changes the practical fallback; it makes no claim about any implementation. GRV-000004 compares the reference code at f6ec72b and ab78e53 and finds them equal apart from assertions; this rule is prose, not reference code. Searched findings, graveyard, leads and reviews on main for 'imports a secret key', 'MUST equal the output', '9627a3e' and 'from_bytes': no record of this gap."
task: "TASK-000412"
lease: "LSE-000967"
---

# The wallet crate imports a SHRINCS secret key without the keygen check R1 makes mandatory

## Claim

R1 added a rule for implementations that import a secret key: check that it equals `shrincs_keygen`'s output for its
seed and structure (`SHRINCS.md` L2961-2963, added in `9627a3e` on 2026-12-10). The wallet crate `bdk_shrincs` follows
`ab78e53`, which predates the rule, and does not do it:

- **No check on import.** `SecretKey::from_bytes` validates only the two structure bytes. Its own doc comment says the
  embedded roots are trusted, not recomputed (`crates/shrincs/src/lib.rs` L434-442).
- **The stored roots are used to sign.** `sign` takes `sl_root` and `sf_root` from the key (L574-575) and uses them on
  both paths. `ShrincsSigner::new` accepts such a key and derives its public key from the same bytes
  (`src/shrincs/signer.rs` L148-160).

## Effect

I found no security break. Modified roots give signatures that fail under the real key, or a signer with a wrong
public key. On the stateful path, each such signature still consumes a counter. A modified structure byte changes the
one-time secrets through the address, so it does not reuse a leaf. The wallet's own `ShrincsSigner::generate` avoids
the path by regenerating from the seed. Other users of the public crate API do not.

## Suggested resolution

Either recompute the key in `SecretKey::from_bytes`, or in a separate checked constructor that `ShrincsSigner::new`
requires. Or rebuild keys from the 48-byte seed and structure only, which is what `generate` already does. Recomputing
costs a full key generation, from about 3 × 10^5 compressions (UXMSS) to 5.5 × 10^8 (BXMSS depth 20, L136-145). The
spec makes no exception for that cost.

## Not claimed

- **No forgery, key recovery or one-time key reuse.**
- **No defect in the wallet's own generate-and-sign flow.**
