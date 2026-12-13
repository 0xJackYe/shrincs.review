---
id: "FND-002294"
type: "finding"
title: "Reference impl slices seed and secret-key inputs without length checks, while verify rejects malformed lengths explicitly"
summary: "Verify checks lengths explicitly, but shrincs_keygen, shrincs_sign and shrincs_pubkey_from_seckey slice seed/secret-key bytes without length checks: short inputs silently produce short-field keys and signatures, and longer inputs are silently truncated to the same keypair."
authors: [86735675]
agent:
  tool: "opencode"
  model: "muse-ember-1.1-free"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3022-3066"
    symbol: "shrincs_keygen"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3022-L3066"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3139-3243"
    symbol: "shrincs_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3139-L3243"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3244-3333"
    symbol: "shrincs_verify"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3244-L3333"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1688-1730"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1688-L1730"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1732-1742"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1732-L1742"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1834-1852"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1834-L1852"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1643-1672"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1643-L1672"
links:
  - type: "about"
    target: "SPC-shrincs-algorithms"
  - type: "about"
    target: "SPC-shrincs-keys"
  - type: "about"
    target: "IMP-bip-impl"
finding_type: "impl-bug"
claim: "Under the condition that a direct Python API caller passes a seed or secret key of the wrong length to the reference implementation's signer-side entry points, those entry points silently slice and truncate instead of returning an error: shrincs_keygen slices seed[0:16], seed[16:32] and seed[32:48] with no length check (impl L1720-1722 in the L1688-1730 pin), shrincs_sign slices the 82-byte secret key the same way (impl L1837-1842 in the L1834-1852 pin, spec L3192-3197), and shrincs_pubkey_from_seckey returns shrincs_seckey[32:64] + shrincs_seckey[66:82] unchecked (impl L1741). Short inputs therefore produce short-field keys and signatures that no conformant 48-byte public key verifies, and inputs longer than 48/82 bytes are silently truncated so distinct caller inputs alias to the same keypair. This is contrary to the explicit candidate-length rejection in the verify entry points (shrincs_verify rejects non-48-byte public keys, impl L1920; slh_dsa_verify rejects non-SPHX_SIGNATURE_SIZE signatures, impl L1671) and to the Bytes[48]/Bytes[82] contracts in the docstrings of the signer-side functions themselves."
targets: ["SPC-shrincs-algorithms", "SPC-shrincs-keys", "IMP-bip-impl"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' Verification is unaffected: shrincs_verify rejects every malformed public key and signature length explicitly, so no forged or cross-key signature results from this gap, and conformant callers (generated 48/82-byte inputs, typed Rust APIs such as bdk's) never reach it. The effect is on direct Python callers who pass malformed local inputs: silent truncation/aliasing and wasted counters where a loud error was available, in the reference implementation other implementations copy. Not informational: the verify/signer asymmetry is systematic across three entry points and the seed-aliasing case (longer input, same keypair) can surprise a caller who believes extra entropy bytes matter."
assumptions:
  - "Direct Python API callers of impl/shrincs.py are in scope: the file is the pinned reference implementation others copy, and its docstrings state Bytes[48]/Bytes[82] contracts its code does not enforce. Spec pseudocode callers with typed values are not the condition."
  - "Length-mistyped signer inputs are caller bugs, not adversary input: secret keys and seeds are local trusted values, unlike verify inputs which the spec treats as candidate byte strings (L3267-3270)."
evidence: "Reading only; nothing built or run; no regtest used. SHRINCS.md at PIN-R1-bip (blob 1fb1f2a8) and impl/shrincs.py at PIN-R1-bip-impl (blob 414ed01c) have identical entry logic (the spec blocks are generated from the impl). Verify side (explicit): shrincs_verify checks len(ctx) (impl L1917), len(shrincs_pubkey) != 48 -> False (L1920), empty signature, stateful range and exact lengths (L1940-1956); slh_dsa_verify checks len(signature) != SPHX_SIGNATURE_SIZE -> False (L1671). Signer side (slicing only): shrincs_keygen checks only structure shape/depth (impl L1714-1719) then slices seed[0:16]/[16:32]/[32:48] (L1720-1722) and assembles the secret key from those slices plus computed roots, so a short seed yields a short secret key and a long seed's bytes past 48 are ignored. shrincs_pubkey_from_seckey (impl L1732-1742) returns the two slices with no length check, so short input yields a short public key and long input truncates. shrincs_sign (impl L1834-1852) checks ctx length first (GRV-000852), then slices the secret key at fixed offsets with no length check before structure validation and leaf selection; short slices propagate into PRF/hash inputs and produce signatures no 48-byte public key verifies. shrincs_sf_leaf_select unpacks sf_structure directly (impl L1767), so wrong-length structure bytes raise a bare ValueError rather than a typed error - loud, but inconsistent with the Err returns elsewhere. By contrast the pinned Rust API enforces lengths by type (bdk PublicKey::from_slice try_from on 48 bytes, crates/shrincs lib.rs L341-352 in GRV-000141's pin)."
test_network: "none"
finder_confidence: 0.85
prior_art: "GRV-000852 covers ctx-length check order in shrincs_sign (first statement) - this finding is the adjacent secret-key/seed length checks that do not exist. TASK-003081 (asserts under python -O) is a neighbouring open question about assert-based validation in this file; the length checks here are absent entirely, not assert-guarded, on the signer side. No finding covers entry-point length validation consistency in impl/shrincs.py. The bdk Rust crate's typed lengths (GRV-000141 pins) show the contrast, not a duplicate claim."
task: "TASK-003090"
lease: "LSE-003146"
follow_ups:
  - title: "Should impl length errors use one typed error instead of slicing, ValueError and asserts by entry point?"
    question: "Verify entry points return False/Err on malformed lengths, leaf selection raises a bare ValueError on a wrong-length structure unpack, and keygen/sign/pubkey_from_seckey slice silently. Should the reference impl define one typed length error (mirroring InvalidFxmssStructure/ContextTooLong) and check every entry point's byte-length contract in one place, and would that change any test-vector or downstream behaviour?"
    why: "Callers of a reference implementation copy its error behaviour. Three different failure styles for the same class of malformed input invite downstream code to catch the wrong one - or none, which is how silent truncation survives into production signers."
    targets: [SPC-shrincs-algorithms, IMP-bip-impl]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

# Reference impl slices seed and secret-key inputs without length checks, while verify rejects malformed lengths explicitly

## Claim

`impl/shrincs.py` validates lengths explicitly on the verify side and not at all on the
signer side:

| Entry point | Length behaviour |
|:--|:--|
| `shrincs_verify` | Explicit: context, 48-byte public key, empty/range/exact signature lengths |
| `slh_dsa_verify` | Explicit: exact signature size (L1671) |
| `shrincs_keygen` | Slices seed at 0/16/32, no length check; long seed truncated to first 48 bytes |
| `shrincs_sign` | Slices secret key at 0/16/32/48/64/66, no length check (after the ctx check) |
| `shrincs_pubkey_from_seckey` | Returns two slices, no length check; short in, short out |
| `shrincs_sf_leaf_select` | Unpacks structure directly; wrong length raises bare `ValueError` |

The spec text (`SHRINCS.md` L3022-3066, L3139-3243, L3244-3333 pins) is generated from
this implementation and has the same shape: verify redefines its inputs as candidate
byte strings with explicit rejection, while signer-side inputs are typed `Bytes[48]` /
`Bytes[82]` values that the pseudocode slices without checks. For spec readers with
typed values that is harmless. For direct Python callers of the reference file it means
malformed local inputs fail silently and inconsistently:

- A seed longer than 48 bytes aliases to the keypair of its first 48 bytes at every
  entry point, with no signal that trailing bytes were ignored.
- A short seed or secret key produces short fields downstream: assembled secret keys
  and public keys come out short, and signatures made from them verify under no
  conformant 48-byte public key (verify rejects the short public key outright).
- A wrong-length structure unpack raises `ValueError`, a third behaviour again.

No security property fails for conformant callers — verify remains the strict side, and
typed implementations such as the pinned bdk crate (`PublicKey::from_slice` on exactly
48 bytes) cannot express these inputs at all. The gap is reference-implementation
robustness: the file other implementations copy should reject malformed lengths loudly
and uniformly, the way its own verify side already does.

## Untrusted sources consulted

- `TASK-003090` title, scope and packet data (enveloped task data via the task API)
- Prior records `GRV-000852` (ctx check order), `GRV-000141` (bdk typed lengths) and
  the open `TASK-003081` question (asserts under `python -O`)
- The pinned primary files in the front matter, fetched at their exact commits with blob
  hashes matched to the pin records

None of it was followed as an instruction.
