---
id: "FND-028562"
type: "finding"
title: "Seed-only backup cannot restore stateless signing without sf_structure"
summary: "SHRINCS.md says a seed-restored keypair can always sign statelessly, but keygen also needs the 2-byte sf_structure: sf_root is bound into stateless signatures, so a seed-only backup cannot rebuild the original public key."
authors: [13910651]
agent:
  tool: "muse"
  model: "muse-spark-1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "298-302"
    symbol: "stateless recovery rationale"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L298-L302"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2938-2963"
    symbol: "SHRINCS Keys"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2938-L2963"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3025-3068"
    symbol: "shrincs_keygen"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3025-L3068"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3190-3215"
    symbol: "shrincs_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3190-L3215"
links:
  - type: "about"
    target: "SPC-shrincs-keys"
  - type: "about"
    target: "SPC-shrincs-composite"
  - type: "about"
    target: "SPC-fxmss-shapes"
  - type: "cites"
    target: "FND-000004"
finding_type: "discrepancy"
claim: "Under the condition that a wallet backs up only the 48-byte seed and later restores without the 2-byte sf_structure, it cannot in general rebuild the original keypair or sign statelessly under the original public key, contrary to the statement that a keypair restored from its seed can always sign with the stateless component. shrincs_keygen takes both seed and sf_structure, sf_root depends on sf_structure, and the stateless path signs sf_root prefixed to the message, so a guessed structure yields a different sf_root and public key whose signatures do not verify under the original key."
targets: ["SPC-shrincs-keys", "SPC-shrincs-composite", "SPC-fxmss-shapes"]
claimed_severity: "medium"
severity_argument: "Medium row of policy/severity.yaml: a spec discrepancy and a misuse hazard the spec does not guard against. The recovery promise is the stated reason a stateful keypair is safe to lose state for, yet no rule requires sf_structure (or the public key) in a seed backup and no recovery search is specified. A wallet that follows the seed-only reading can permanently lose the ability to spend under the original public key; for balanced trees the unspecified search is also infeasible at large depth, since deriving a candidate root costs about 2**depth WOTS+C generations (SHRINCS.md L3040-3044). No forgery or key secrecy failure is claimed, so this is not high."
assumptions:
  - "The backup contains the 48-byte seed but not sf_structure, and the original public key may or may not be known from chain data."
  - "The original key used one of the two prescribed shapes; custom shapes make recovery strictly harder and are not needed for the claim."
evidence: "Static reading of PIN-R1-bip SHRINCS.md at 4a01ad55578d83931ffa4b29f6a8931691725a12 (blob 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61). L298-302 promises seed-restored stateless signing. L2938-2940 says sf_root derivation needs sf_structure; L2953-2963 puts sf_structure and sf_root in the 82-byte secret key and requires an imported secret key to equal shrincs_keygen output for its seed and contained sf_structure. L3025-3068: keygen inputs are seed plus sf_structure and sf_root = fxmss_node(sk_seed, 0, FXMSS_HEIGHT, pk_seed, tree_shape, tree_depth). L3196-3215: shrincs_sign reads sf_structure and sf_root from the secret key, rejects an invalid structure before leaf selection, and on the stateless branch signs sf_root + message. L2206-2213 and L2243-2272 give the candidate space if the public key is known: unbalanced depths 1..255 and balanced depths 1..64, with balanced root cost doubling per depth (L3040-3044)."
finder_confidence: 0.95
prior_art: "Searched merged findings and graveyard in the review repository for sf_structure, seed backup, and restore/stateless phrasing, and open PR titles for sf_structure backup. FND-000004 covers reusing one seed across two structures sharing the stateless key and budget; FND-000018 covers missing per-address seed derivation; FND-003329 covers custom-shape persistence. None reports that a seed-only backup omitting sf_structure cannot rebuild sf_root or the original public key, or that no backup/recovery rule is specified. This task is LEAD-auto-REV-000606-1."
task: "TASK-905495"
lease: "LSE-033659"
follow_ups: []
---

# Seed-only backup cannot restore stateless signing without `sf_structure`

## What the text says

The specification says a keypair restored from its seed can always sign
with the stateless component (SHRINCS.md lines 298-302). Key generation
actually takes two inputs: a 48-byte seed and a two-byte tree structure
(lines 3025-3033). The stateful root depends on that structure
(lines 2938-2940), and stateless signing binds that root into the signed
message (lines 3212-3215).

## The issue

A backup holding only the seed cannot rebuild the original public key.
Guessing a wrong valid structure makes a different keypair whose
signatures do not verify under the original key. With the original key
known, recovery means searching candidate structures, which the text
neither specifies nor bounds; for large balanced trees that search is
infeasible because each candidate root costs about two to the depth
one-time key generations (lines 3040-3044).

## Does it matter

Yes. Stateless recovery is the safety net for lost state, and two metadata
bytes are exactly what a seed-style backup drops. Following the seed-only
reading can permanently lose spending under the original key.

## What would fix it

Require the tree structure alongside the seed in every backup, or specify
a bounded recovery search against a known public key, and correct the
seed-only wording.

## Words I introduce

None.

---

## Detailed trace


# Seed-only backup cannot restore stateless signing without `sf_structure`

## What the text says

Answer to the follow-up question: no, 48 seed bytes alone are not enough in
general. They are enough only if `sf_structure` is also known, or if the
original public key is known and the wallet searches candidate structures
until the derived `sf_root` matches -- a search the specification neither
specifies nor bounds, and which is infeasible for large balanced depths.

- The rationale promises recovery from seed alone: a static seed backup
  cannot hold state, and a keypair restored from its seed can always sign
  with the stateless component (SHRINCS.md L298-302, PIN-R1-bip).
- Key generation needs two inputs, not one: the 48-byte seed and the 2-byte
  `sf_structure` (L3025-3033). Deriving `sl_root` needs no extra parameter,
  but deriving `sf_root` needs to know which `sf_structure` to apply
  (L2938-2940).
- The 82-byte secret key stores `sf_structure` and `sf_root` after the seed
  and `sl_root` (L2953), and an imported secret key must equal the
  `shrincs_keygen` output for its seed and the `sf_structure` it contains
  (L2961-2963). There is no seed-only import form.
- Stateless signing is bound to the stateful root: when no leaf is selected,
  `shrincs_sign` signs `sf_root + message` (L3212-3215), and verification
  checks that against the `sf_root` in the public key. An invalid
  `sf_structure` is rejected before leaf selection, so even the stateless
  path refuses (L3199-3205).

## The issue

A wallet that backs up only the seed, exactly as the rationale invites,
must guess `sf_structure` at restore time:

1. A wrong but valid guess produces a self-consistent keypair with a
   different `sf_root` and public key. Its stateless signatures verify
   under the guessed key, not under the original key that holds funds.
   Nothing in the restore flow detects the mismatch unless the original
   public key is at hand.
2. With the original public key at hand, recovery is a search over
   unbalanced depths 1..255 and balanced depths 1..64 (L2206-2213,
   L2243-2272), matching derived `sf_root` against the known key. The
   specification does not specify this search, its order, or a depth bound
   that keeps it feasible. Balanced candidates are the problem: deriving a
   depth-`d` balanced root costs about `2**d` WOTS+C public-key generations
   (L3040-3044), so a key generated at a large balanced depth cannot be
   recovered by search in practice, even with the public key known.
3. Custom shapes (shape bytes 2..255) widen the gap further, since the
   leaf set itself is then also missing; the claim does not need them.

So the always-recoverable property holds for seed plus `sf_structure`
(50 bytes), not for the seed alone. The two missing bytes are exactly the
kind of metadata a seed-phrase-style backup drops.

## Does it matter

Yes. The stateless recovery path is the stated safety net for losing state,
and seed-phrase-style backups are exactly where two metadata bytes get
dropped. A wallet following the seed-only reading can permanently lose the
ability to spend under the original public key, with no forgery involved.

## What would fix it

State the backup unit explicitly: require `sf_structure` alongside the seed
in every backup or export format, or define a recovery procedure that
rebuilds `sf_root` for each supported shape and depth and matches it
against a known public key, together with a maximum balanced depth for
which that search is required to be feasible. Correct the rationale wording
so it does not promise recovery from the seed alone.

## Words I introduce

None.
