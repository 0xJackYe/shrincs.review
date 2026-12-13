---
id: "FND-000825"
type: "finding"
title: "R1's XOF replacement for PRF_msg_sl makes absorbing the message only a lowercase 'should'; without it, deterministic signing lets a chosen-message adversary steer FORS instances"
summary: "SHRINCS.md L1228-1229 lets an XOF replace PRF_msg_sl but only says it 'should' absorb the same inputs. Keyed by sk_prf over opt_rand alone it is still a PRF, yet in deterministic mode its randomizers repeat, so an adversary steers chosen messages to one FORS instance: forgery in ~2^61.3 hashes."
authors: [2301075]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-12"
updated: "2026-12-12"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1224-1229"
    symbol: "Implementation Notes: XOF in place of PRF_msg_sl"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1224-L1229"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1077-1100"
    symbol: "PRF_msg_sl"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1077-L1100"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2855-2874"
    symbol: "slh_dsa_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2855-L2874"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2803-2817"
    symbol: "slh_dsa_digest_message"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2803-L2817"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2536-2545"
    symbol: "FORS: Informal Description"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2536-L2545"
links:
  - type: "about"
    target: "SPC-implementation-notes"
  - type: "about"
    target: "SPC-prfs"
  - type: "about"
    target: "SPC-slh-dsa"
finding_type: "ambiguity"
claim: "In R1 (SHRINCS.md at 4a01ad55), the implementation notes (L1228-1229) allow PRF_msg_sl to be replaced by an XOF, so that the signer can sample several randomizers and grind them for hypertree pruning. They state two conditions. The XOF 'needs to provide the required security guarantees of a PRF', and it 'should absorb the same inputs as PRF_msg_sl'. The second is a lowercase 'should', while the document writes binding rules as MUST elsewhere (for example L1626). The first is met by an XOF keyed by sk_prf over opt_rand alone, which is still a PRF. Take such an XOF in the deterministic variant that R1 defines (opt_rand = pk_seed, L1092 and L2862-2863). Its stream R_1, R_2, ... is the same for every message. The signer places the chosen R in every signature (L2874). The public key holds pk_seed, sl_root and sf_root (L76), so anyone can evaluate H_msg_sl and slh_dsa_digest_message (L1169-1172, L2803-2817) offline. An adversary who has identified R_1 from observed signatures knows that the signer will use R_1 for every chosen message whose R_1 digest lands in the kept set. For those messages it knows the FORS instance and the FORS indices in advance. It can then choose ten messages that each land on one instance and reveal one chosen index each, and forge for a message of its choice. The cost is about 10 * 2^58 = 2^61.3 H_msg_sl evaluations and ten chosen-message signatures, against the 128-bit target (L23). This contradicts the FORS argument at L2539-2540 that the adversary cannot control which index sets the signer signs. With PRF_msg_sl itself, or with an XOF that absorbs the message, the randomizers never repeat and the attack fails."
targets: ["SPC-implementation-notes", "SPC-prfs", "SPC-slh-dsa", "PIN-R1-bip"]
claimed_severity: "low"
severity_argument: "Row relied on (policy/severity.yaml): low, 'defence-in-depth suggestions'. R1's own text gives the right advice, and a signer that follows the 'should', or signs in the hedged variant with fresh opt_rand, is safe. The finding is that the sentence is the only thing between an allowed optimisation and a classical forgery far below the target. It is written as a non-binding 'should', and the binding-sounding condition beside it (PRF security) does not imply it. It is not medium ('a misuse hazard the spec does not guard against') because the spec does name the requirement. It is above informational because the gap leads to a concrete forgery, not only to unclear prose."
assumptions:
  - "The signer replaces PRF_msg_sl with an XOF as L1228 allows, keyed by sk_prf, and does not feed the message into it."
  - "The signer uses the deterministic variant (opt_rand = pk_seed), or a hedged signer whose randomness source fails to a constant."
  - "A chosen-message adversary: it can obtain signatures on messages it picks, the same model as L2540."
evidence: "evidence/steer.py, a script I wrote with the standard library only. It implements H_msg_sl and slh_dsa_digest_message as R1 defines them, with random test keys. It models a signer that grinds randomizers from an HMAC-keyed MGF1-style stream until the digest lands in a kept set of 2^(45-4) instances, with the message either absorbed or not. The adversary gets 1024 signatures on random messages and identifies R_1: the R that the signer used for every observed message whose digest under it is kept. It then predicts instance, leaf and FORS digest for 40 chosen messages. Output (evidence/steer_output.txt): without the message, R_1 is identified and all 40 predictions are exact. With the message, 1024 signatures show 1024 distinct randomizers and 0 of 40 predictions are right. Forgery cost: fix a target message M* whose R_1 digest is kept, giving instance i* and indices x_1..x_10. For each tree t find M_t whose R_1 digest has instance i* (45 bits) and index x_t in tree t (13 bits): about 2^58 evaluations each, 10 * 2^58 = 2^61.3 in all. Request signatures on M_1..M_10. Every one is signed at i*, so the ten signatures reveal x_1..x_10 and carry the hypertree signature of i*. Assemble the FORS signature for M* with R_1. No FORS or hypertree signature was implemented; the steering step is what the script checks. Suggested fix: write the XOF's inputs as a MUST (sk_prf, opt_rand and the full contextualized message), and say why: H_msg_sl alone does not protect the index selection once R is known."
finder_confidence: 0.85
prior_art: "Searched findings, graveyard, leads and coverage for XOF, PRF_msg_sl, opt_rand and grinding. FND-000132 (pruning without key separation) and FND-000443 (pruning strategy not fixed) cite the same note, but for key generation, not the randomizer's inputs. Two open slot PRs on this task, PR 1418 (GRV-000185) and PR 1419 (GRV-000202), are not merged. GRV-000185 says only the XOF's secret key is load-bearing; this finding shows the message is load-bearing as well in the deterministic variant. GRV-000202 reads L1229 as already requiring all inputs."
task: "TASK-000786"
lease: "LSE-001686"
---

# The XOF note's "should absorb the same inputs" is the only thing stopping index steering

## The text

The implementation notes (`SHRINCS.md` L1228-1229) allow an XOF, such as MGF1-SHA-256 or SHAKE256, in place of
`PRF_msg_sl`. The signer can then draw many randomizers and grind them for hypertree pruning. The notes add two
conditions:

1. the XOF must give the security guarantees of a PRF;
2. it "should absorb the same inputs as `PRF_msg_sl`".

Condition 2 is lowercase. R1 writes binding rules in capitals, for example "MUST use the smallest such counter" at
L1626. Condition 1 does not imply condition 2: an XOF keyed by `sk_prf` over `opt_rand` alone is a perfectly good
PRF. It just ignores the message.

An implementer could easily make that choice. `H_msg_sl` (L1169-1172) already hashes the message with `R`, so
feeding the message into the randomizer as well can look redundant.

## Why the message matters

`PRF_msg_sl(sk_prf, opt_rand, M)` (L1097-1098) makes `R` depend on the message. Without that dependence, in the
deterministic variant (`opt_rand = pk_seed`, L1092, L2862-2863), the randomizer stream is the same for every
message.

The signer publishes the chosen `R` as the first 16 bytes of every signature (L2874). The public key is
`pk_seed + sl_root + sf_root` (L76). So once the adversary knows the stream's first randomizer `R_1`, it can work
out, for any message, whether the signer will pick `R_1` and where that signature lands:

- The signer picks `R_1` whenever `R_1`'s digest falls in the kept set (first hit).
- In that case the adversary already knows the FORS instance and all ten FORS indices.

That breaks the property FORS relies on. In R1's words (L2539-2540, paraphrased), the adversary cannot control
which index sets the victim signs.

Identifying `R_1` is easy. Among observed signatures, `R_1` is the randomizer that the signer used for every message
whose digest under it falls in the kept set. Without pruning, every signature carries `R_1`.

## Cost of a forgery

1. Fix a target message `M*` whose `R_1` digest is kept. This gives instance `i*` and indices `x_1..x_10`.
2. For each tree `t`, search for `M_t` whose `R_1` digest has instance `i*` (45 bits) and index `x_t` in tree `t`
   (13 bits). Each search takes about `2^58` evaluations of `H_msg_sl`, so `10·2^58 ≈ 2^61.3` in all.
3. Ask for signatures on `M_1..M_10`. Each is made at `i*`, so together they reveal leaf `x_t` of tree `t` with its
   authentication path, and they carry `i*`'s hypertree signature.
4. Output `R_1`, the assembled FORS signature for `M*`, and that hypertree signature.

The cost is about `2^61.3` hash evaluations plus ten chosen-message signatures, against R1's 128-bit target (L23).

## Reproduction (steering step)

`evidence/steer.py` implements `H_msg_sl` and `slh_dsa_digest_message` as R1 defines them. It models a grinding
signer that keeps `2^(45-4)` instances, using an HMAC-keyed MGF1-style stream:

```text
XOF absorbs message: False  distinct R in 1024 signatures:   76  R_1 identified: True  (seen 70x)  signer's choice predicted exactly: 40/40
XOF absorbs message: True   distinct R in 1024 signatures: 1024  R_1 identified: False (seen  1x)  signer's choice predicted exactly: 0/40
```

"Predicted exactly" means the same `R`, tree index, leaf index and 17-byte FORS digest as the signer chose. The
FORS and hypertree signatures themselves are not built: once the indices are chosen, the forgery follows the
standard FORS argument.

## Scope and limits

- **The hedged variant is safe.** With fresh 16-byte `opt_rand` per signature, `R` is unpredictable even without the
  message.
- **Absorbing `sk_prf` is just as necessary.** An XOF without the key makes `R` public for every message and gives
  the same attack.
- **The fix is one word and one reason.** Make the inputs (`sk_prf`, `opt_rand` and the full contextualized message)
  a MUST, and say that `H_msg_sl` alone does not protect index selection once `R` is known.

Live-network testing: not-applicable: no network used. No upstream code was executed.
