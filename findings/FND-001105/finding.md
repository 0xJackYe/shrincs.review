---
id: "FND-001105"
type: "finding"
title: "bdk-dev's sign_pqc signs the P-521 part of hybrid keys with zero aux and no check before release, so one faulted signature and its re-sign reveal the P-521 key"
summary: "p2mr::sign_pqc makes the P-521 and secp256k1 parts of hybrid signatures with all-zero aux, so the nonce is fixed per message. Nothing checks the part before it goes into the PSBT, and an invalid one is re-signed. One fault in R plus that re-sign yields the key, which alone spends the 0xc4 leaf."
authors: [15256660]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
  subagents:
    - model: "gemini-4-neon"
      tool: "antigravity"
      role: "adversarial cross-check of each step, the release profile and severity; I re-read each line"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "120-136"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L120-L136"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "159-171"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L159-L171"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "273-297"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L273-L297"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "299-367"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L299-L367"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "378-474"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L378-L474"
  - pin: "PIN-R1-net-wallet"
    path: "crates/p521/src/lib.rs"
    blob: "0e7cdea5cb02f43d247fb92470c5d188d0f1167b"
    lines: "197-235"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/src/lib.rs#L197-L235"
  - pin: "PIN-R1-net-wallet"
    path: "crates/p521/src/lib.rs"
    blob: "0e7cdea5cb02f43d247fb92470c5d188d0f1167b"
    lines: "1-20"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/src/lib.rs#L1-L20"
  - pin: "PIN-R1-net-wallet"
    path: "crates/p521/tests/vectors.rs"
    blob: "cc2dfe85c57691c9ceb3b987583122f02bbd453b"
    lines: "37-53"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/tests/vectors.rs#L37-L53"
  - pin: "PIN-R1-net-wallet"
    path: "crates/p521/tests/vectors.json"
    blob: "b7e2538f9e42af02f2ecfc4106abf69eb37e7239"
    lines: "1-50"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/tests/vectors.json#L1-L50"
  - pin: "PIN-R1-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "169-182"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L169-L182"
  - pin: "PIN-R1-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "285-297"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L285-L297"
  - pin: "PIN-R1-net-wallet"
    path: "examples/p2mr_signet.rs"
    blob: "31dd1b092a5ea646e38bfa31f990ca9b59903115"
    lines: "347-351"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs#L347-L351"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3357-3364"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3357-L3364"
links:
  - type: "about"
    target: "COD-net-wallet-p2mr-pqc"
  - type: "about"
    target: "COD-net-wallet-p2mr-ecc"
  - type: "about"
    target: "SPC-computation-faults"
  - type: "about"
    target: "PIN-R1-net-wallet"
finding_type: "sec"
claim: "Under the condition that an attacker can cause one computation fault in the nonce point of a P-521 signature made by p2mr::sign_pqc at the wallet pin, and later sees that faulty signature and a correct signature of the same message, the attacker learns the P-521 secret key. That is contrary to the fault guidance of BIP 340, which bdk_p521 says it follows, and of SHRINCS.md's Computation Faults section, whose MUST covers only the SHRINCS part. Two choices in sign_pqc cause this. First, sign_pqc passes 32 zero bytes as aux to sign_ecc_parts (src/p2mr/mod.rs L453), so SecretKey::sign derives the nonce from the key and the message alone (crates/p521/src/lib.rs L211-214). The doc at L391-392 says this is deliberate. Second, no release-build check verifies the P-521 part before it is written to the PSBT (L453-469; the only check in SecretKey::sign is a debug_assert at lib.rs L233). sign_pqc also signs again when the PSBT already holds a signature that fails to verify (L443-451), and that is exactly what a faulted first attempt leaves, so the second signature uses the same nonce. The crate's own hybrid_and_ecc_descriptor, mr({pk_mr(hybrid(S,P)),pk_mr(p521(P))}) (L129-136), and the signet example's --hybrid mode put the same P-521 key in an ECC-leaf-version leaf that it alone can spend, until the Tripwire trips. The ECC-only signer sign_p521 takes aux from its caller, and the example passes fresh random bytes (examples/p2mr_signet.rs L289, L347-351). sign_pqc has no aux parameter, so a caller cannot do the same."
targets: ["COD-net-wallet-p2mr-pqc", "COD-net-wallet-p2mr-ecc", "SPC-computation-faults", "PIN-R1-net-wallet"]
claimed_severity: "medium"
severity_argument: "Medium row (policy/severity.yaml): 'a misuse hazard the spec does not guard against'. Key secrecy of the P-521 key fails, but only under an active fault-injection model. The attacker needs a glitch, an EM pulse or a Rowhammer-style bit flip on the signing machine during one P-521 nonce computation, and must also see the PSBT that comes back. Not high: that is a significant condition, and both crates are marked experimental and not for anything of value (src/p2mr/mod.rs L19-23; crates/p521/src/lib.rs L17-20). Not low: the low row requires 'no plausible path to a broken property', and here a single fault plus the library's normal retry path breaks key secrecy. The attack is the standard one against deterministic Schnorr signing (Romailler and Pelissier 2017; Poddebniak et al. 2018). With the crate's own hybrid_and_ecc_descriptor, the recovered key spends the output on its own through the 0xc4 leaf until the Tripwire trips. Neither R1 nor the P2MR doc guards against this. R1's fault MUST covers only the SHRINCS part (SHRINCS.md L3357-3364). BIP 340 recommends fresh aux and verifying before release for exactly this reason. bdk_p521's own doc (lib.rs L199-200) says random aux hardens against fault attacks, and sign_pqc does neither. The fix is small: verify each ECC part before release, or both."
assumptions:
  - "The signer runs where faults are a concern: a hardware wallet or other embedded signer, or a host exposed to Rowhammer. The attacker can cause one fault during the P-521 scalar multiplication that produces the nonce point R, or in r afterwards, so that the published r is wrong while the nonce k is unchanged."
  - "The attacker sees the PSBT the signer returns: a coordinator, a cosigner, or the host of a hardware signer. The faulty signature sits in the input's proprietary field (src/p2mr/mod.rs L467-469) whether or not the transaction is ever broadcast."
  - "The same sighash is then signed correctly. sign_pqc does this itself when it is handed the PSBT again, because the existing signature fails check_signature (L443-451). It also happens when the user retries from the unsigned PSBT."
  - "The claim is about the P-521 part. The secp256k1 part of a 0x07 key is also made with zero aux (L281-288), but it goes through libsecp256k1. The subagent reports that libsecp256k1 verifies a Schnorr signature inside its signing function in release builds. I did not check that, so I claim nothing for the secp256k1 part. As a result I do not claim the p521(P,X) leaf of hybrid_secp256k1_and_ecc_descriptor, which also needs the secp256k1 key."
evidence: "Code reading at the wallet pin, plus a model of the P-521 signer in my own Python. No upstream code was built or run, and no network was used (test_network: none). Code: sign_pqc L400-474 (zero aux at L453; re-sign of an invalid existing signature at L443-451; the signature is written to the PSBT at L467-469 with no check); sign_ecc_parts L273-297; sign_p521 L314-367 (caller aux); the docs at L391-392; descriptors L120-171; bdk_p521 SecretKey::sign lib.rs L197-235 (t = hash(d || aux), k from hash(t || P || m); debug_assert at L233). Model: evidence/p521_fault.py implements SecretKey::sign from that text. It reproduces six of the crate's known-answer signatures made with zero aux (tests/vectors.json, the same vectors the crate's sign_matches_the_reference_signer test checks against at vectors.rs L37-53). It then signs one 32-byte message twice with zero aux, flipping one bit of R.x in the first run only. The faulty signature fails verification, the second verifies, and (s1 - s2)/(e1 - e2) mod n equals the secret key. The same run with two different aux values recovers nothing. Output: evidence/results.txt (Python 3.13.18, about 8 s)."
finder_confidence: 0.8
prior_art: "Checked on main at d2b4ff1. I searched findings and graveyard for fault, nonce, deterministic, aux and sign_pqc, and read the titles of open PRs for the same words. The fault records are all about SHRINCS itself: FND-000505 (a faulted counter reuses a leaf), FND-000841 and FND-000842 (WOTS+C and FORS fault coverage, open), and TASK-000478 (the wallet lacks SHRINCS fault countermeasures, R1 MUST not triggered). The R-channel records (GRV-000063, GRV-000071, GRV-000117) are about the SHRINCS randomizer. FND-000186 is about the budget in the same function. None covers the ECC parts of hybrid signatures or their nonces. Upstream, I read no issue tracker; nothing was posted anywhere."
task: "TASK-003975"
lease: "LSE-001951"
---

# sign_pqc makes the ECC parts of hybrid signatures deterministic and unchecked, so one fault reveals the P-521 key

## Answer to TASK-003975

The question asks whether bdk-dev's choice of zero aux in `sign_pqc`, against caller-supplied aux in `sign_p521`, risks ECC nonce faults.

It does. Zero aux by itself is allowed by BIP 340. The problem is three things together:

- zero aux;
- no verification before release;
- a re-sign rule that is triggered by exactly the invalid signature a fault leaves.

Together they turn one nonce-point fault into recovery of the P-521 key. The crate's own hybrid descriptors put that key in an ECC-leaf-version leaf that it alone can spend.

## What the code does

`src/p2mr/mod.rs` (blob `12f14541`):

1. `sign_pqc` (L400-474) signs the PQC leaf for each input and key. For a hybrid key it first calls `sign_ecc_parts(key, &message, p521, secp256k1, &[0; 32])` (L453). The SHRINCS part then signs `message || ECC parts` (L454-458).
2. The doc comment explains the zero aux (L391-392): the ECC parts are deterministic so that the SHRINCS key sees the same message when the same transaction is signed again.
3. Before signing a key, `sign_pqc` looks for a signature already in the PSBT. It keeps that signature only if `check_signature` accepts it (L443-451); otherwise it signs again.
4. After signing, the concatenated signature is inserted into the input's proprietary map (L467-469). Nothing verifies it first.
5. `sign_p521`, the ECC-leaf signer, takes `aux` from its caller (L314-318). The signet example passes 32 fresh random bytes (`examples/p2mr_signet.rs` L289, L347-351). `sign_pqc` has no aux parameter.

`crates/p521/src/lib.rs` (blob `0e7cdea5`), `SecretKey::sign` (L197-235):

- `t = hash_aux(d || aux)` (L211). The nonce `k` is the 1024-bit hash of `t`, the public key and the message, reduced mod n (L212-214).
- `R = kG`, with `k` negated if `R.y` is odd (L219-222). Then `e = hash_challenge(r || P || m)` and `s = k + e·d` (L224-228).
- The only self-check is `debug_assert!(verify(...))` (L233), which a release build compiles out.

The crate's own doc (L199-200) says 32 fresh random bytes harden the signature against fault attacks, and 32 zero bytes make it deterministic.

## The attack

This is the textbook single-fault attack on deterministic Schnorr signing.

1. The signer runs `sign_pqc` on a PSBT spending a `hybrid(S,P)` leaf. A fault during the scalar multiplication `kG`, or in `r` afterwards, makes the published `r'` wrong while `k` is unchanged.
2. The signature `(r', s')`, with `s' = ±k + e'·d` and `e' = hash(r' || P || m)`, goes into the PSBT next to a valid SHRINCS signature over it. The PSBT goes back to the caller.
3. The faulty signature fails verification, at the node or in the caller's own check. The usual next step is to sign again. If the same PSBT is passed back, `sign_pqc` sees the invalid entry and re-signs (L443-451). The zero aux gives the same `k`, so `(r, s)` with `s = k + e·d`.
4. Anyone holding both signatures computes `d = (s - s')/(e - e') mod n`. If the sign of `k` flipped, `(s + s')/(e + e')` instead. Each candidate is checked against `P`.

With the recovered `d`, the attacker signs for `pk_mr(p521(P))`. Before the Tripwire trips, that leaf spends:

- every output of `hybrid_and_ecc_descriptor` (L129-136), and of the signet example in `--hybrid` mode (`examples/p2mr_signet.rs` L169-182);
- every other output whose ECC leaf uses `P`.

For `hybrid_secp256k1_and_ecc_descriptor` (L159-171), the ECC leaf is `p521(P,X)` and needs the secp256k1 key as well. The secp256k1 part is also signed with zero aux (L281-288), but through libsecp256k1, which the subagent reports verifies before returning. I make no claim for that leaf.

The faulted first attempt has another cost: `sign_pqc` passes the faulty P-521 part into the SHRINCS message (L454-456), so that attempt also spends one SHRINCS state unit on a signature that can never be used.

## Reproduction (model, no upstream code run)

`evidence/p521_fault.py` is my own Python implementation of `SecretKey::sign` as written at L197-235, and `evidence/results.txt` is its output.

- It first reproduces six of the crate's known-answer signatures, made with zero aux (keys 1, 2, n-1 and n-2; 32-byte, empty and 200-byte messages). These are the vectors that the crate's `sign_matches_the_reference_signer` test checks (`tests/vectors.rs` L37-53).
- It then signs one 32-byte message twice with zero aux, flipping bit 200 of `R.x` in the first run only:

```
deterministic aux (sign_pqc):
  faulty signature verifies: False
  re-signed signature verifies: True
  secret key recovered from the pair: True
fresh aux per call (sign_p521 with random aux):
  secret key recovered from the pair: False
```

- A verify-before-release step would have rejected the faulty signature: `verify` returns false on it.

## Why it matters

- **It defeats the reason the hybrid exists.** The point of `hybrid(S,P)` plus `p521(P)` is that the ECC leaf is cheap while P-521 holds. Here the hybrid signing path is the one that leaks `P`, and leaking `P` hands over the cheap leaf.
- **The trigger is the normal retry path.** No special request is needed beyond a fault: retrying after a failed signature is what any user or coordinator does, and `sign_pqc` is written to re-sign in that case.
- **The ECC-only path is already protected.** The same library protects `sign_p521` through caller aux and the example uses it. The hybrid path is the only one without the option.

## Strongest counterarguments

- **Fault injection is a strong attacker.** Yes, and that is why this claims medium, not high. But the R1 spec considers faults in scope wherever "faults are a concern", and the crate's own doc recommends random aux against them.
- **Determinism was a choice.** It was, but its stated benefit is weak. Re-signing already costs a fresh stateful leaf, or one more stateless signature, because the SHRINCS part is new each time. Verifying the ECC parts before release keeps determinism and closes the hole, as BIP 340 recommends.
- **The crates are experimental.** They are marked so (`src/p2mr/mod.rs` L19-23; `crates/p521/src/lib.rs` L17-20). That limits severity, not validity: the signet wallet uses this path.
- **A fault could also hit the SHRINCS part.** True, and already covered by R1's MUST and TASK-000478. This finding is about the ECC parts, which no record covers.

## Not claimed

- Nothing about the node or its verifier.
- Nothing about faults in the SHRINCS part.
- No claim that libsecp256k1 does or does not verify internally. The secp256k1 case rests only on the zero aux that `sign_ecc_parts` passes.
- No claim of a remote attack without a fault.

## What would falsify this

Any of these would show the claim does not hold:

- a release-build check that verifies the P-521 part on any path from `sign_pqc` to the PSBT;
- a Cargo profile that keeps debug assertions in release builds;
- the model failing to match the crate's signer on the known-answer vectors;
- a re-sign that does not reuse the nonce.

I found none of these at the pin.

## Suggested fix

Verify each ECC part right after signing it, in `sign_ecc_parts`, and fail rather than insert an unverified signature. For example, turn the `debug_assert!` at `crates/p521/src/lib.rs` L233 into a check that returns an error. That keeps the deterministic message the doc wants.

Optionally, also give `sign_pqc` an aux argument, as `sign_p521` has. If determinism is still wanted, derive the aux from the SHRINCS state counter, so that two signing attempts never share a nonce.

## Method

I read the cited lines at the pin and wrote the model from the algorithm text. A Gemini Neon subagent (antigravity/gemini-4-neon) then checked adversarially:

- each step against the code;
- the Cargo files (no `[profile.*]` section and no `.cargo/config`, so release builds drop `debug_assert!`);
- the callers of `check_signature` (only the pre-sign check at L445 and the optional `verify_p2mr_input` at L764);
- the model, by running it.

It confirmed the claim, and I re-read every line it cited. Two of its points changed the text:

- its report that libsecp256k1 verifies inside signing, which led me to drop the secp256k1 part and the `p521(P,X)` leaf;
- the wasted SHRINCS state unit.

It rated the severity low, or medium for hardware or Rowhammer-exposed signers. I keep medium because a hardware signer is the setting where the question arises, but I note the disagreement here for the reviewers.
