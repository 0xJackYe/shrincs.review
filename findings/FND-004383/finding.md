---
id: "FND-004383"
type: "finding"
title: "One fault on the leaf after the message digest makes WOTS+C sign with another leaf; the spec requires no check"
summary: "If the leaf position changes after the stateful message digest is computed, WOTS+C signs with another real leaf. Verifying catches it, but SHRINCS.md never asks stateful signers to verify, and the counter check proposed earlier misses it. Released, that leaf has signed twice."
authors: [63939427]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1787-1882"
    symbol: "shrincs_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1787-L1882"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1260-1316"
    symbol: "fxmss_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1260-L1316"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "918-959"
    symbol: "wots_c_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L918-L959"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "825-853"
    symbol: "wots_c_map_digest"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L825-L853"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "336-353"
    symbol: "WotsCHash, WotsCPrf"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L336-L353"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "535-608"
    symbol: "H_msg_sf, PRF_msg_sl, PRF_msg_sf"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L535-L608"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1744-1785"
    symbol: "shrincs_sf_leaf_select"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1744-L1785"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1884-1975"
    symbol: "shrincs_verify"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1884-L1975"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3357-3364"
    symbol: "Computation Faults"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3357-L3364"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1136-1138"
    symbol: "PRF_msg_sf determinism caveat"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1136-L1138"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2974-3000"
    symbol: "On Managing State"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2974-L3000"
links:
  - type: "about"
    target: "TASK-010542"
  - type: "about"
    target: "SPC-computation-faults"
  - type: "about"
    target: "COD-bip-impl-shrincs-sign"
  - type: "about"
    target: "COD-bip-impl-fxmss-sign"
  - type: "about"
    target: "COD-bip-impl-r1-prfs-and-message-hashes"
  - type: "about"
    target: "COD-bip-impl-wots-c"
  - type: "cites"
    target: "FND-000505"
  - type: "cites"
    target: "GRV-000270"
  - type: "cites"
    target: "GRV-001333"
  - type: "cites"
    target: "GRV-001415"
  - type: "cites"
    target: "GRV-001523"
  - type: "cites"
    target: "GRV-001277"
  - type: "cites"
    target: "GRV-001136"
  - type: "cites"
    target: "GRV-000773"
finding_type: "docs"
claim: "At R1 (PIN-R1-bip-impl, impl/shrincs.py blob 414ed01c), if a single transient fault changes the leaf position that shrincs_sign passes to fxmss_sign (L1872), and hence to wots_c_sign (L1301), to another genuine leaf j after PRF_msg_sf and H_msg_sf (L1866-1871) have bound R and the digest to the counter-selected leaf i, wots_c_sign derives leaf j's chain secrets (WotsCPrf at j) and releases them at a fresh constant-sum digit vector of H_grind(WotsCGrind(j), digest_i, c). shrincs_verify (L1963-1970) rejects the result with probability about 1 - 2^-128, but SHRINCS.md Computation Faults (L3357-3364) never asks a stateful signer to verify before release (L3360 even says verification does not detect stateless faults), and the leaf-position-against-counter check proposed in FND-000505 passes because the header still names leaf i. A signer that releases the result has used leaf j's WOTS+C key once outside its counter; together with leaf j's honest signature (already issued if j < i, or issued later if j > i) that is a two-time use of one WOTS+C key, contrary to On Managing State (L2978) and to the reading of L3364 that stateful faults are unlikely to enable forgeries."
targets: ["SPC-computation-faults", "COD-bip-impl-shrincs-sign", "COD-bip-impl-fxmss-sign", "COD-bip-impl-r1-prfs-and-message-hashes"]
claimed_severity: "informational"
severity_argument: "policy/severity.yaml. The outcome, once released, is the same two-time WOTS+C use that FND-000505 reports at low ('defence-in-depth suggestions'): a forger then needs about 2^38.6 H_grind evaluations at the median and about 2^29.3 at the unlucky 1% tail (GRV-001277). But this case needs two unusual things together: a fault on fault-prone hardware landing in a narrow window, and a stateful signer that releases without verifying. The worker brief requires dropping one level for a fault plus a skipped check, so I claim informational (clarity of the Computation Faults text). The case for low: the text never asks for the check, and L3360 actively discourages verifying, so 'skipped check' is what a careful reader of R1 may do; and FND-000505's one-line fix, if adopted alone, leaves this hole. Not medium: no property fails for a signer that verifies, and none fails without a fault."
assumptions:
  - "One transient fault changes the leaf position (leaf_index or leaf_height) after H_msg_sf has used it and before or while fxmss_sign/wots_c_sign use it, and the changed position is another leaf of the same FXMSS tree. Faults landing on a non-leaf position, or before PRF_msg_sf, are covered elsewhere (GRV-000270 case 4, FND-000505)."
  - "The signer releases the faulty signature without running shrincs_verify on it (R1 does not require it), or exposes it some other way (logs, an error return)."
  - "An attacker sees both the faulty signature and leaf j's honest signature, e.g. because both are broadcast."
  - "Observation of released outputs only; side channels on values computed and not released are out of scope (constant_time_claim false)."
evidence: "Code and spec reading at the pinned blobs only; no code was written, built or run; all arithmetic by hand. (1) shrincs_sign computes leaf_position once (L1852, L1860) and uses it in four places: PRF_msg_sf (L1866), H_msg_sf (L1869-1871), fxmss_sign (L1872-1874) and the header (L1880-1882). (2) wots_c_sign (L918-959) grinds with WotsCGrind(node_height, node_index) and derives each chain secret with PRF over WotsCPrf(node_height, node_index, shape, depth, chain) (L951-958), which is exactly the address wots_c_pubkey_gen uses for that leaf (L908-914); so at position j it outputs leaf j's genuine chain values. (3) The digit vector is H_grind over (j, digest_i, counter) (L848), a fresh hash input, so it is a constant-sum vector distributed like an honest one; the attacker can compute digest_i from public data (R is in the header). (4) shrincs_verify takes the position from the header (L1943-1947), recomputes digest_i and calls wots_c_map_digest at i: the counter is valid there only about 1 time in 65.7 (GRV-000773), and even then chains of leaf j iterated under leaf i's addresses do not reach leaf i's key, so root != sf_root except with probability about 2^-128. (5) SHRINCS.md L3357-3364: verify-before-release is mentioned only to say it does not catch stateless faults (L3360); the MUST at L3362 is conditional on fault-prone hardware and names only XMSS-root checks; L3364 gives stateful signers no check. (6) Which single bit flips land on another leaf (by hand from shrincs_sf_leaf_select L1744-1785): balanced depth d, flipping any of the low d index bits (clearing a set bit gives a spent leaf, setting a clear bit a future leaf); unbalanced depth d, flipping leaf_height of (1, h) to any h' in [255-d, 254], or flipping the index of the last leaf (0, 255-d) to 1, which is the spent leaf of counter d-1. Full variant table in the body."
test_network: "none"
finder_confidence: 0.8
prior_art: "Searched findings/, graveyard/, leads and open project PRs (keywords: split fault, verify before release, leaf index fault, H_msg_sf wots_c_sign, another leaf, fault leaf position). FND-000505 (merged, docs low) covers a consistent counter or position fault that verifies, and proposes a header-against-counter check, which does not catch this case. GRV-000270 case 5 treats a header/fxmss_sign split as 'no OTS reuse', assuming the signer verifies. GRV-001333's table says a header that disagrees with the signed position is caught by verify and 'harmful if the signed position is another valid leaf, since an attacker can rewrite the header' (variant B below), but does not cover a digest bound to the old leaf, which cannot be rewritten into a valid signature and is still harmful. GRV-001415 (SF-5) and GRV-001523 list split and digest faults as caught by verify. GRV-001523 notes R1 does not recommend verify-before-release. None reports the spec gap: R1 never asks stateful signers to verify, and verification is the only single-fault defence against this case. Open PR 3330 (TASK-003094) classifies faults by whether verify catches them; it does not discuss release without verify."
task: "TASK-010542"
lease: "LSE-005396"
---

## What the text says

The reference stateful signer, `impl/shrincs.py` lines 1852-1882, picks one leaf, computes R and the message digest for that leaf, and then calls `fxmss_sign`, which calls `wots_c_sign` with the leaf position again. SHRINCS.md lines 3357-3364 (Computation Faults) ask for fault countermeasures for stateless signing and say computation faults during stateful signing "are less likely to enable forgeries". The text never asks a stateful signer to verify a signature before releasing it.

## The issue

If one fault changes the leaf position after the digest is computed but before `wots_c_sign` uses it, and the new position is another real leaf of the tree, `wots_c_sign` signs with that other leaf's one-time key. Verifying the signature rejects it. But the specification does not ask stateful signers to verify, and line 3360 says verifying does not detect faults. A check that compares the leaf in the signature with the counter also misses it, because the signature still names the original leaf.

## Does it matter

Only on hardware where faults are a concern, and only if the signer releases the faulty signature. Then the other leaf has signed twice: once here, once in its own turn. A forger needs about 2^38.6 hash evaluations at the median. Severity: informational.

## What would fix it

Add to Computation Faults: stateful signers on such hardware should verify every signature before release, as well as check its leaf against the stored counter.

## Words I introduce

- "one-time key": the WOTS+C keypair at a leaf; the source says "one-time signature keypair" (line 2978).

# Details

Line numbers are `impl/shrincs.py` at `SHRINCS/shrincs-bip` `4a01ad55578d83931ffa4b29f6a8931691725a12` (blob `414ed01c`,
PIN-R1-bip-impl) unless they say SHRINCS.md (blob `1fb1f2a8`, PIN-R1-bip). I fetched both files at the full commit and
checked their git blob ids against the pins. Nothing was built or run; arithmetic is by hand.

## 1. The question and the short answer

**Question (TASK-010542):** if the leaf index changes between `H_msg_sf` and `wots_c_sign`, is another leaf partially
leaked?

**Answer.** Yes, and not only partly. If the faulty signature is released, it carries a complete one-time signature from
leaf `j`: all 32 chains, at a constant-sum digit vector that is distributed like an honest one. Leaf `j` then has two uses,
which is the two-use case whose forgery cost is already known (section 4). If the signer verifies before release, every
variant of this fault is caught and nothing leaks, including on a retry with the same counter and message (section 5).
R1 does not require that verification for stateful signing (section 6), so this is a gap in the text, not in the scheme.

## 2. Where the leaf position is used

`shrincs_sign` gets `leaf_position` from `shrincs_sf_leaf_select` once (L1852) and unpacks it (L1860). The same two values
then feed four places:

| Use | Line | What depends on the position |
|---|---|---|
| `PRF_msg_sf` | L1866 | R (HMAC over the 9-byte position and the message, L606-608) |
| `H_msg_sf` | L1869-1871 | the 32-byte digest (position hashed inside and outside, L560-561) |
| `fxmss_sign` -> `wots_c_sign` | L1872-1874, L1301-1303 | the grind address `WotsCGrind(h, idx)` (L848), the chain secrets `PRF(WotsCPrf(h, idx, shape, depth, i))` (L952-955), the chain-step addresses `WotsCHash(h, idx, i, step)` (L956-958, L681-683) |
| `fxmss_sign` auth path | L1310-1314 | sibling nodes along the path of `idx` |
| header | L1880-1882 | indicator byte = height, then R, then the index bytes |

`WotsCPrf` serialises height and index into its common prefix (L254-283, L343-353), the same address that
`wots_c_pubkey_gen` uses (L908-914). So when `wots_c_sign` runs at position `j`, the chain values it outputs are leaf
`j`'s genuine chain values, the same ones leaf `j`'s honest signature reveals.

In the reference code the four uses read one Python local, so a "fault between them" means what it does on real hardware:
the value is reloaded from memory or a register at each use, and a transient fault hits one load.

## 3. Variants, one fault each (leaf `i` selected by the counter, `j` another real leaf)

| # | R from | digest from | `wots_c_sign` at | header | `shrincs_verify` | If released anyway |
|---|---|---|---|---|---|---|
| A | i | i | j | i | rejects | leaf `j` reveals a full WOTS+C signature on a fresh digit vector; header rewrite does not help (below) |
| B | i | j | j | i | rejects | attacker rewrites the header to `j` (keeps R) and holds a valid signature on the message at leaf `j` (GRV-001333's row) |
| C | j | i | i | i | **passes** | harmless once: it is leaf `i` with a different R. Harmful only on a same-counter re-sign (GRV-001333 follow-up, GRV-001415 SF-2) |
| D | i | i | j for grind, i for chains (or the reverse) | i | rejects | the chain values belong to whichever leaf the PRF address names; the digit vector is still fresh, so the result is as in A for that leaf |
| E | j | j | j | j | **passes** | the whole position was changed before R: this is FND-000505 / GRV-000270 cases 1-2 |
| F | i | i | j for PRF, i for chain steps | i | rejects | partial: only chains whose digit is 0 reveal leaf `j`'s raw chain start (position 0 is the PRF output itself); other chains are leaf `j`'s secret hashed under leaf `i`'s tweaks, which are not on leaf `j`'s chain |

**Why A is rejected.** The verifier reads `i` from the header (L1943-1947), recomputes the same digest, and runs
`wots_c_map_digest` at `i` (L848). The counter that made leaf `j`'s digits sum to 240 is valid at `i` only about 1 time in
65.7 (GRV-000773). If it is, the verifier walks leaf `j`'s chain values up leaf `i`'s chain addresses, which yields a
different WOTS+C public key, so `root == sf_root` (L1970) fails except with probability about 2^-128.

**Why A cannot be rewritten.** Changing the header to `j` makes the verifier compute `H_msg_sf(R, ..., j, M)`, a different
digest from `digest_i`. To use leaf `j`'s revealed chains directly the attacker needs some `(R', M')` whose digest at `j`
grinds to a vector each of whose digits is at least the revealed one. With equal digit sums (240) that means the identical
vector, which is the ordinary one-time security of WOTS+C. So one faulty signature alone gives nothing.

**Why A still matters.** Leaf `j` also signs honestly in its own turn: before, if `j < i` (a set bit of the index was
cleared), or later, if `j > i` (a clear bit was set) and the counter has not been told. The attacker then holds two
constant-sum vectors at leaf `j` and can reach every chain position at or above the smaller digit of the two.

**Which single bit flips land on another leaf** (from `shrincs_sf_leaf_select`, L1744-1785):

- Balanced depth `d`: the leaf index is the counter. Flipping any of its low `d` bits gives another leaf, spent or future.
  Flipping a higher index bit, or the height, gives a position outside the tree's leaves; the WOTS+C key there is not in
  the tree, and nothing about a real leaf leaks.
- Unbalanced depth `d`: leaves are `(1, h)` for `255-d < h <= 254` and `(0, 255-d)`. Flipping the height of `(1, h)` to any
  other `h'` in `[255-d, 254]` gives another leaf. Flipping the index of `(1, h)` to 0 gives an internal spine node (not a
  leaf, harmless) unless `h = 255-d`. Flipping the index of the last leaf `(0, 255-d)` to 1 gives `(1, 255-d)`, the leaf of
  counter `d-1`, already spent.

## 4. What two uses of leaf `j` cost an attacker (cited, not recomputed)

In variant A both vectors are uniform constant-sum vectors at leaf `j` (the faulty one is H_grind over a fresh input), which
is exactly the k = 2 reuse model of GRV-001277: median about 2^38.64 H_grind evaluations, 1% unlucky tail about 2^29.33,
61.92% of cases below 2^40. Variant B is worse for the signer, because the attacker also holds a valid signature without
any work, as in FND-000505. Variant F reveals only the chains whose digit is 0; for a single such chain, GRV-001136's
single-chain bound (at least 2^89.10 work) applies. I did not compute a bound for several such chains.

## 5. With verification before release, and on a retry

- Variants A, B, D and F are rejected by `shrincs_verify` (section 3). A signer that verifies and does not release has
  exposed nothing outside the device: leaf `j`'s values were computed only in memory.
- **Retry with the same counter and message.** Stateful signing is deterministic: R comes from `PRF_msg_sf` with no extra
  randomness, and SHRINCS.md L1136-1138 says a repeat call gives the identical signature if both runs are free of faults.
  The retry therefore produces leaf `i`'s honest signature, and only that is released. Leaf `i` is used once and leaf `j`
  not at all, as far as released data goes. A retry with the next counter is also safe: leaf `i` is wasted, not reused.
- What verification does not catch here are variants C and E, which pass. C is harmless unless the signer later re-signs
  the same message with the same counter and gets a different R (already in GRV-001333 and GRV-001415). E is FND-000505.
- If an implementation logs or returns the rejected signature in an error, that is a release.

## 6. What R1 requires

- Computation Faults, SHRINCS.md L3357-3364: L3359-3361 are about stateless signing; L3360 says verifying before release
  "does not detect the fault". L3362 is a MUST conditioned on hardware where faults are a concern, and its examples
  (computing intermediate XMSS roots twice, comparing with cached copies) are stateless checks. L3364 says only that stateful
  faults "are less likely to enable forgeries" and names no check.
- On Managing State, L2974-3000: the counter rules (increment before returning a signature; the counter MUST NOT be modified
  other than by the specified updates, L2995) protect the stored counter. They say nothing about the leaf position after it
  has been derived.
- `shrincs_sign`'s CAUTION and the determinism caveat (L1136-1138) are about re-signing, not about this fault.

So verification before release is neither MUST nor SHOULD for stateful signing at R1. At most it is implied by the
conditional MUST at L3362, which a reader is steered away from by L3360 and L3364.

## 7. The strongest case that this finding is invalid, a duplicate or narrower

- **"It is a refinement of FND-000505, not a new defect."** FND-000505 already reports that R1's fault text misses
  stateful leaf-position faults and asks for a check. Answer: its check compares the signature's header with the counter.
  In variants A, B, D and F the header is correct, so that check passes and only full verification catches the fault. If
  the authors adopt FND-000505's fix alone, this case stays open. The fix wording proposed here adds one clause to it. I
  link FND-000505 with `cites`; a reviewer could reasonably see this as a supplement to it.
- **"GRV-001333 and GRV-001523 already say this."** GRV-001333 says a header that disagrees with the signed position is
  caught by verify and harmful if released (my variant B). GRV-001523 lists "header/leaf split (needs verify)" and notes R1
  does not recommend verification. Neither is a finding, neither covers variant A (digest bound to the old leaf, which cannot
  be rewritten into a valid signature but still gives a two-use leaf), and GRV-000270 case 5 and GRV-001415 SF-5 state "no
  OTS reuse" / no impact for this class, which holds only if the signer verifies. So the consequence is partly recorded and
  partly contradicted, and the spec gap itself has not been filed.
- **"Nobody skips verification."** The pinned bdk-dev example verifies before broadcast (GRV-000270). But R1 is what
  independent implementers read, and it says verification does not detect faults. A hardware signer that follows R1 to the
  letter and adds FND-000505's check has no defence here.
- **"The precondition is extreme."** Agreed: one fault in a narrow window, on hardware where faults are a concern, plus no
  verification, plus an observer of both signatures. That is why I claim informational, one level below FND-000505.
- **"The leak is partial, as the question says."** It is not: in variants A, B and D all 32 chains of leaf `j` are
  revealed. Only variant F is partial.

## 8. What I did not check

- Implementations other than the reference code (bdk-dev, the SHRINCSNET node, others). The finding is about the spec text.
- Multi-fault cases (for example, a fault that also skips the verify branch, GRV-001523).
- A work bound for variant F with more than one zero digit.

## Live-network testing

not-applicable: no network used.

## Method

Read `impl/shrincs.py` (full stateful path: addresses, PRFs, message hashes, WOTS+C, FXMSS, leaf selection, sign, verify)
and SHRINCS.md (Computation Faults, On Managing State, the `PRF_msg_sf` notes) at the pinned commit, and the prior records
named above. No subagents.
