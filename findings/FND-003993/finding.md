---
id: "FND-003993"
type: "finding"
title: "SHRINCS.md names only sk_seed exposure as a key compromise, yet a known sk_prf allows a 2^68 stateful forgery"
summary: "SHRINCS.md lines 466-470 warn only about exposing sk_seed, and footnote why128 says forgery does not rely on preventing collisions. Both hold only while R is unpredictable. With sk_prf known, a stateful forgery needs one chosen message and about 2^68 SHA-256 compressions, and no option prevents it."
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
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "463-471"
    symbol: "Key Generation Inputs (sk_seed, sk_prf, pk_seed)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L463-L471"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1023-1138"
    symbol: "Pseudorandom Functions; PRF_msg_sl; PRF_msg_sf (deterministic stateful signing)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1023-L1138"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1143-1222"
    symbol: "Message Digest Functions; H_msg_sl; H_msg_sf"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1143-L1222"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1224-1236"
    symbol: "Implementation Notes (side-channel note names sk_seed only)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1224-L1236"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1617-1630"
    symbol: "WOTS+C constant sum (about 2^122 of 2^128 index sets), smallest counter, verifier accepts any valid counter"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1617-L1630"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2765-2769"
    symbol: "Role of the randomizer in SLH-DSA"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2765-L2769"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3213-3237"
    symbol: "shrincs_sign stateful path (R = PRF_msg_sf, H_msg_sf, signature layout)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3213-L3237"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3300-3333"
    symbol: "shrincs_verify stateful path (R read from the signature)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3300-L3333"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3438-3440"
    symbol: "Footnote why128"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3438-L3440"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "480-495"
    symbol: "H_grind"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L480-L495"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "515-606"
    symbol: "H_msg_sl, H_msg_sf, PRF_msg_sl, PRF_msg_sf"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L515-L606"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "825-880"
    symbol: "wots_c_map_digest, wots_c_grind_to_constant_sum"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L825-L880"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "961-1000"
    symbol: "wots_c_pubkey_from_sig"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L961-L1000"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1558-1641"
    symbol: "slh_dsa_digest_message, slh_dsa_sign (deterministic mode)"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1558-L1641"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1744-1786"
    symbol: "shrincs_sf_leaf_select"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1744-L1786"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1859-1882"
    symbol: "shrincs_sign stateful path"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1859-L1882"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1937-1970"
    symbol: "shrincs_verify stateful path"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1937-L1970"
links:
  - type: "about"
    target: "TASK-010274"
  - type: "about"
    target: "COD-bip-impl-r1-prfs-and-message-hashes"
  - type: "about"
    target: "COD-bip-impl-message-digests"
  - type: "about"
    target: "CON-message-digest"
  - type: "about"
    target: "SPC-keygen-inputs"
  - type: "about"
    target: "SPC-prfs"
  - type: "about"
    target: "SPC-message-digests"
  - type: "about"
    target: "SPC-footnotes"
  - type: "about"
    target: "SPC-wots-c"
  - type: "about"
    target: "PIN-R1-bip-impl"
  - type: "cites"
    target: "FND-000020"
  - type: "cites"
    target: "GRV-001612"
  - type: "cites"
    target: "GRV-001154"
  - type: "cites"
    target: "GRV-001728"
  - type: "cites"
    target: "GRV-000715"
  - type: "cites"
    target: "GRV-000961"
  - type: "cites"
    target: "GRV-002440"
  - type: "cites"
    target: "GRV-000300"
finding_type: "docs"
claim: "Under an exposure of sk_prf alone (sk_seed still secret), or a signer that computes R other than by PRF_msg_sf, the stateful path's forgery margin falls from the 128-bit target-collision level to a collision search of about 2^68 SHA-256 compressions with one chosen message (R is then predictable, PRF_msg_sf takes no fresh randomness, and the verifier accepts any R), contrary to what the text conveys: SHRINCS.md lines 466-470 name only sk_seed exposure as compromising the key pair and describe sk_prf only as the source of per-message randomness, and footnote why128 (lines 3438-3440) says forgery resistance does not rely on preventing collisions, which holds only while R is unpredictable to the attacker. The defect is in the wording; the attack arithmetic is not new."
targets: ["COD-bip-impl-r1-prfs-and-message-hashes", "COD-bip-impl-message-digests", "CON-message-digest", "SPC-keygen-inputs", "SPC-prfs", "SPC-footnotes"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml ('defence-in-depth suggestions'), one level down from medium. Read alone, the wording fits the medium row ('a misuse hazard the spec does not guard against'): it lets a reader treat sk_prf as a lesser secret, and a merged project record (GRV-001612) did exactly that. But every route to harm needs an unusual precondition outside the standard chosen-message model: a partial key leak (sk_prf without sk_seed) or a non-conforming signer that does not compute R by PRF_msg_sf. Under the operator rule that drops it one level, to low. It could even be informational: the text does call sk_prf 'a secret value', a conforming signer keeps it in the same 82-byte secret key as sk_seed so a leak usually exposes both, and the fix is wording only, with no change to any algorithm."
assumptions:
  - "SHA-256 (and so H_msg_sf, H_grind and HMAC-SHA256) behaves as a random function; no structural weakness is used."
  - "The adversary knows sk_prf but not sk_seed (a partial key leak, outside the standard chosen-message model), or the signer computes R as a constant or from public data. R1 mandates R = PRF_msg_sf, so the second case is a non-conforming signer the verifier cannot detect."
  - "The adversary knows the public key (pk_seed, sl_root, sf_root) and can predict the next leaf position, which shrincs_sf_leaf_select derives from the tree structure and the state counter; past signatures carry the leaf height and index."
  - "The adversary can choose (within a family of acceptable variants) the message the signer signs at that leaf, and the signer signs it as its next stateful signature. In Bitcoin terms, the adversary builds the transaction a co-signer or wallet signs, and can vary fields such as nLockTime or output amounts to produce many candidate signature messages."
  - "Cost unit: one SHA-256 compression, with the padded pk_seed midstate cached as SHRINCS.md lines 1231-1232 recommend, so one H_grind call is about one compression (as GRV-000715 counts)."
evidence: "Static reading of SHRINCS.md and impl/shrincs.py at 4a01ad5 (blobs 1fb1f2a8 and 414ed01c recomputed with git hash-object on fetched copies). Cost arithmetic by hand in the write-up, sections 4 to 6; the constant-sum count 2^121.96 and 1/p = 65.68 agree with GRV-001314 and GRV-000715. No code was run."
test_network: "none"
finder_confidence: 0.8
prior_art: "The attack and its cost are not new. Two open project pull requests answering TASK-003594 (not yet merged, so not linked) already state the one-query stateful forgery with a known sk_prf at about 2^68 as null results: GRV-001957 (reason outside-model; it notes the text describes sk_prf only as the source of randomness and proposes that PRF_msg_sf absorb sk_seed) and GRV-002448 (2^68.0 classical, 2^45.4 quantum). FND-000020 and GRV-000300 compute the same collision (about 2^67.3 to 2^67.5) for a malicious signer. GRV-001154 and GRV-001728 cover the stateless path with a known sk_prf (about 2^59.6 trials) and close as outside the model. GRV-000715 covers a leaked sk_prf on the stateful path only with leaf reuse. GRV-001612 concludes a leaked sk_prf gives 'precomputation, not forgery', which section 6 contradicts. What this record adds: it treats the spec wording (lines 466-470 and footnote why128) as a documentation defect with a proposed text change, rather than closing the attack as outside the model."
task: "TASK-010274"
lease: "LSE-005006"
follow_ups:
  - title: "Is the message fixed before a jointly drawn stateful R is opened in SHRINCS-MPC signing?"
    question: "SHRINCS-MPC can draw the stateful randomizer R jointly at random, and a rushing party learns R first (GRV-001314). If any party, or the coordinator, learns R before the message to sign is fixed (for example from a pre-drawn coin, a cached R, or a retry that keeps R and changes the message), it can run the collision search of FND-003993 at the next leaf (about 2^68 SHA-256 compressions) and later reuse the group's signature for a second message, even though it cannot sign alone. Does every pinned MPC signing flow fix and agree the message before R is opened or used, and does a retry with a new message always use a new leaf?"
    why: "A predictable R before the message is chosen is the only condition the attack needs; in a threshold signer it would let one party forge for the group at about 2^68 work instead of 2^128."
    targets: ["COD-mpc-ff4-sign", "COD-mpc-shrincs-stateful", "SPC-prfs"]
    severity_guess: "medium"
    suggested_kind: "lead-research"
---

# SHRINCS.md names only sk_seed exposure as a key compromise, yet a known sk_prf allows a 2^68 stateful forgery

## What the text says
SHRINCS.md, lines 466-470, says exposing sk_seed compromises the key pair and describes sk_prf only as "a secret value used to derive per-message randomness". Footnote why128 (lines 3438-3440) says forgery resistance does not rely on preventing collisions. Stateful signing takes no fresh randomness (lines 1136-1138).

## The issue
The text never says what an exposed sk_prf costs. Both statements above hold only while the randomizer R is unpredictable. With sk_prf known, R is predictable, so an attacker can find a harmless and a harmful message that give the same chain indexes at the next leaf, in about 2^68 SHA-256 compressions, get the harmless one signed, and reuse the signature for the harmful one. On the stateful path no option prevents this.

## Does it matter
Only if sk_prf leaks without sk_seed, or a signer computes R some other way. Then a stateful forgery drops from about 2^128 to about 2^68 work. A reader could protect sk_prf less than sk_seed. I claim low.

## What would fix it
At lines 466-470, say that exposing sk_prf, or computing R other than by PRF_msg_sf and PRF_msg_sl, allows forgery with about 2^68 work, so sk_prf needs the same protection as sk_seed. Qualify footnote why128 likewise.

## Words I introduce
- harmless / harmful message: the message the signer agrees to sign, and the different message the attacker wants a signature on. The source has no word for either.

## 1. What this record claims, and what it does not

The defect is in the wording of `SHRINCS.md` (`PIN-R1-bip`, `4a01ad55578d83931ffa4b29f6a8931691725a12`):

- Lines 466-470 give the consequence of exposing `sk_seed` (it compromises the key pair) and give none for
  `sk_prf`, which is described only by its role. The implementation notes (lines 1233-1234) likewise name `sk_seed`,
  not `sk_prf`, as the secret input to protect from side channels.
- Footnote why128 (lines 3438-3440) says SHRINCS does not rely on preventing collisions to resist forgery. In
  context it explains 16-byte outputs, but it is stated without condition. It is true only while the attacker cannot
  predict `R` before choosing the message the signer signs.
- On the stateless path a fresh `opt_rand` keeps `R` unpredictable even if `sk_prf` leaks, but the text credits
  hedging only with side-channel resistance (lines 1092-1094). On the stateful path there is no such option:
  `PRF_msg_sf` takes no extra input (lines 1136-1138), so `sk_prf` is the only thing keeping `R` unpredictable.

The attack that shows why the wording matters (sections 4-6) is not new. Two open project pull requests answering
`TASK-003594`, proposing `GRV-001957` (outside-model) and `GRV-002448` (claim-survived), state the same one-query
stateful forgery with a known `sk_prf` at about 2^68 classical, and `GRV-001957` already observes that the text
describes `sk_prf` only by its role. `FND-000020` and `GRV-000300` compute the same collision for a malicious signer.
`GRV-001154` and `GRV-001728` do the stateless case. The two pull requests are not on main, so they
are credited here in prose only. This record differs only in filing the wording as a documentation defect with a text
fix, instead of closing the attack as outside the model.

## 2. The case against this record

I argued the strongest case that it is invalid, a duplicate or narrower, before keeping it.

- **Invalid?** The text does call `sk_prf` "a secret value", so a careful reader should keep it secret. A conforming
  signer stores it in the same 82-byte secret key as `sk_seed` (lines 2953, 3193), so most real leaks expose both,
  and then the key is lost anyway. A partial key leak is outside the standard chosen-message model, and R1 makes no
  claim there. Answer: all true, which is why the severity is low, but the text actively ranks the two secrets (one
  "compromises", the other is just "used to derive randomness") and its footnote states the collision claim without
  the condition it needs. A merged project record (`GRV-001612`) drew the wrong conclusion from exactly this text.
- **Duplicate?** The arithmetic is a duplicate of the two open pull requests and of `FND-000020` and `GRV-000300`.
  The claim made here, that the spec wording should change, is not made as a finding by any of them; `GRV-001957`
  raises a related follow-up proposing an algorithm change (`PRF_msg_sf` absorbing `sk_seed`), which is a different
  fix. If reviewers judge that follow-up enough, this record should be closed as a duplicate.
- **Narrower?** Yes, compared with the first version of this record: it is now a documentation finding about two
  passages, not a security finding. Fixed-`R` implementations are a second route, but they are non-conforming, so
  they support the wording point rather than add a separate defect.

## 3. Question answered

`TASK-010274` asks whether a predictable or fixed `R` in `H_msg_sl` or `H_msg_sf` enables precomputed message
forgeries. Yes:

| Path | Who can predict `R` | Forgery cost with predictable `R` | Without it |
|---|---|---|---|
| Stateful | anyone holding `sk_prf` (`PRF_msg_sf` is deterministic), or anyone if the signer fixes `R` | one signing query at the next leaf, about 2^68 SHA-256 compressions | about 2^128 |
| Stateless, deterministic (`opt_rand` = `None`, the default) | anyone holding `sk_prf` | about 2^59.6 trials with 10 queries (`GRV-001154`, `GRV-001728`); about 2^88 with one query | about 2^128 |
| Stateless, hedged (fresh `opt_rand`) | nobody, even with `sk_prf` | n/a | about 2^128 |

## 4. What a signature depends on, and what the digest binds

References are to `impl/shrincs.py` (`PIN-R1-bip-impl`) unless marked `SHRINCS.md`, both at `4a01ad5`.

**Stateful.** `shrincs_sign` (L1859-1882) computes `R = PRF_msg_sf(sk_prf, pk_seed, leaf_height, leaf_index,
bound_message)` (L1866); `bound_message` is the context prefix, `sl_root` and the message. `H_msg_sf` (L535-561)
hashes `R`, `pk_seed`, `sf_root`, the 9-byte leaf encoding and `bound_message` in an inner SHA-256, then `R`,
`pk_seed`, the inner digest and the leaf encoding in an outer one. The 32-byte digest is used only through
`wots_c_map_digest` (L825-853): `H_grind(pk_seed, WotsCGrind(leaf), digest, counter)` (L480-495) gives 16 bytes,
split into 32 indexes of 4 bits, accepted when they sum to 240. The signer takes the smallest accepted counter
(L855-880; `SHRINCS.md` L1626). The verifier (L1937-1970) takes `R` (L1943) and the counter from the signature and
accepts any counter that gives a constant-sum set (L961-1000; `SHRINCS.md` L1629-1630); it cannot check how `R` was
made. So a stateful signature depends on the message only through the 128-bit index set at its leaf.

**Stateless.** `slh_dsa_digest_message` (L1558-1590) reads 175 bits of `H_msg_sl`: 130 bits of FORS indexes, a
36-bit tree index and a 9-bit leaf index.

**Binding.** Both digests bind `R`, `pk_seed` and a root; the stateful one also binds the leaf, in both hashes and in
`H_grind`'s address. Work cannot be shared across keys or leaves: it is done per key, after the public key is known,
for one leaf.

## 5. The stateful forgery with predictable R

The attacker knows `sk_prf` and the public key, but not `sk_seed`, and predicts the next leaf
(`shrincs_sf_leaf_select`, L1744-1786, and leaf positions in earlier signatures).

1. For each candidate message it computes what the honest signer will: `R`, the digest, and the smallest accepted
   counter with its index set. Stateful signing is deterministic (`SHRINCS.md` L1136-1138).
2. It runs a parallel collision search between a harmless and a harmful family for a shared index set. For harmful
   candidates any rule for `R` works, since the verifier accepts any `R`.
3. The signer signs the harmless message at that leaf, a single normal use.
4. The attacker swaps in the harmful message's `R` and counter. The index set is the same, so the chains, the leaf
   public key and the root are the same, and verification succeeds.

**Cost, by hand.** About 2^121.96 of the 2^128 index sets sum to 240 (`SHRINCS.md` L1620; exact count in
`GRV-001314`), so a random `H_grind` output is accepted with probability 2^-6.04. A collision search over that set
needs about sqrt(pi N / 2) = 2^61.3 steps; only cross-family collisions count, about half, so about 2^62.3. Each step
costs about 6 compressions for `PRF_msg_sf` and `H_msg_sf` plus 65.68 `H_grind` calls, about 2^6.1. Total about
2^68.4, rounded to 2^68, matching `GRV-002448` (2^68.0) and close to `FND-000020` (2^67.5). Quantum collision search
gives roughly 2^44 to 2^47 (`GRV-002448`: 2^45.4).

**Without predictable R** the attacker must hit a fixed 128-bit set chosen after signing: about 2^128. **One-time use
does not help**: the leaf is never used twice.

## 6. Stateless path and fixed R

With deterministic signing (`slh_dsa_sign` L1628-1632; `SHRINCS.md` L2862-2863) an `sk_prf` holder predicts `R`.
A one-query full match on 175 bits costs about 2^87.5 steps; the cheaper multi-query route of `GRV-001154` and
`GRV-001728` costs about 2^59.6 trials. A fresh 16-byte `opt_rand` blocks every version.

A signer that sets `R` to a constant or derives it from public data gives any chosen-message attacker the stateful
attack without a leak. It is non-conforming, since R1 mandates `PRF_msg_sf`, and the verifier cannot detect it; the
text does not say why `R` must be secret-keyed. The same holds for any protocol that lets another party learn or
choose the stateful `R` before the message is fixed (compare the anti-exfiltration follow-up of `GRV-002440`).

## 7. Prior records on main

- `GRV-001612` concludes that a leaked `sk_prf` gives the stateful path "precomputation, not forgery", because the
  signature still needs `sk_seed`. Section 5 contradicts that: the honest signer's one signature supplies the
  secrets. The record does not consider collisions. (`contradicts` cannot target a graveyard record under
  `policy/link-types.yaml`, so it is linked with `cites`.)
- `FND-000020` and `GRV-000300`: same collision for a malicious signer; `FND-000020` says honest-key unforgeability
  is unaffected, which holds while `sk_prf` is secret.
- `GRV-001154`, `GRV-001728`: stateless path with a known `sk_prf`, closed as outside the model.
- `GRV-000715`: leaked `sk_prf` on the stateful path only together with leaf reuse.

## 8. What was checked

- Fetched `SHRINCS.md`, `impl/shrincs.py`, `impl/meta/*.py` and `docs/state.md` at `4a01ad5`; every blob matches
  `PIN-R1-bip` and `PIN-R1-bip-impl`. `docs/state.md` does not mention `sk_prf`.
- Read the functions in section 4 in full in both files and traced every use of `sk_prf` and `R`.
- Read the two open pull-request texts for `TASK-003594` as data, to credit them.
- No code was run; the arithmetic is by hand as shown.
