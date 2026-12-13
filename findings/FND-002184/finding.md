---
id: "FND-002184"
type: "finding"
title: "AppliedPQC shrincs-rs sign accepts an opt_rand of any length, so two different sign requests can share one PRF_msg_sl input and randomizer"
summary: "AppliedPQC's public sign takes opt_rand as Option<&[u8]> and never checks that it is 16 bytes. PRF_msg_sl hashes opt_rand followed by the message with no framing, so a longer opt_rand can repeat an earlier request's input: the known randomizer R is reused for a different H_msg message."
authors: [60677907]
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
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/lib.rs"
    lines: "266-311"
    symbol: "Shrincs::sign, Shrincs::sign_with_limit"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/lib.rs#L266-L311"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/lib.rs"
    lines: "416-425"
    symbol: "sign"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/lib.rs#L416-L425"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/stateless.rs"
    lines: "240-272"
    symbol: "slh_dsa_sign, slh_dsa_sign_internal"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/stateless.rs#L240-L272"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/hash.rs"
    lines: "113-118"
    symbol: "prf_msg_sl"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/hash.rs#L113-L118"
  - pin: "PIN-R1-impl-appliedpqc"
    path: "src/hash.rs"
    lines: "193-209"
    symbol: "Sha256::mac"
    permalink: "https://github.com/AppliedPQC/shrincs-rs/blob/e4b37e8c7536ae54f616f55d7e5f73970ad18918/src/hash.rs#L193-L209"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1077-1101"
    symbol: "PRF_msg_sl"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1077-L1101"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "482-512"
    symbol: "Value Types"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L482-L512"
  - pin: "PIN-R1-sa"
    path: "ITSR-Classical.pdf"
    symbol: "Section 5.3, Lemma 6, Eq. (12) and Remark 1"
links:
  - type: "about"
    target: "COD-apqc-sign"
  - type: "about"
    target: "COD-apqc-hash-suite"
  - type: "cites"
    target: "SPC-prfs"
  - type: "cites"
    target: "CON-message-digest"
finding_type: "impl-bug"
claim: "Under the condition that a caller of AppliedPQC shrincs-rs (PIN-R1-impl-appliedpqc, commit e4b37e8c) passes to its public sign or Shrincs::sign an opt_rand chosen or influenced by an adversary, the implementation accepts an opt_rand of any length, contrary to the normative Bytes[16] of PRF_msg_sl and slh_dsa_sign (SHRINCS.md L482-512, L1077-1101). Because prf_msg_sl HMACs opt_rand followed by 0x00 || len(ctx) || ctx || sf_root || message with no framing, two different requests (a 16-byte opt_rand with message m1, and a longer opt_rand with a different ctx or message) can give byte-identical HMAC inputs and therefore the same randomizer R. The second signature then uses an R the adversary already saw, on a different H_msg message. With opt_rand fixed at 16 bytes the input is injective and this cannot happen."
targets: ["COD-apqc-sign", "COD-apqc-hash-suite", "SPC-prfs"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml ('a deviation with no plausible path to a broken property; defence-in-depth'), at its upper edge. The spec makes the 16-byte size a normative caller precondition and says implementations need not check it, so the defect needs a caller that both forwards adversary-influenced opt_rand and skips the length check, and nothing here computes a forgery bound. It is above informational because the effect is not cosmetic: a forced, already-known randomizer on a chosen message is exactly the event whose probability ITSR-Classical bounds by 1/|K| per challenge (Lemma 6, Eq. (12); Remark 1 relies on the message being fixed before a fresh uniform key is drawn). The other Rust implementations reviewed take &[u8; 16]."
assumptions:
  - "The adversary chooses or influences opt_rand as well as messages, for example a host that supplies the hedging randomness to a signing device or service. With a signer-sampled 16-byte opt_rand, as Definition 4.15 of SHRINCS-Security-Analysis.pdf models, nothing changes."
  - "The SHA-256 HashSuite is used, as SHRINCS specifies; the crate's BLAKE3 suite is marked not SHRINCS and was not examined."
  - "sf_root is known to the adversary: it is part of the SHRINCS public key."
evidence: "Static reading at commit e4b37e8c plus my own reconstruction; no AppliedPQC code was built or run (protocol F2). (1) src/lib.rs L266-311 and L416-425: sign and Shrincs::sign_with_limit take opt_rand: Option<&[u8]>, check only ctx.len() < 256, and pass opt_rand unchanged to stateless::slh_dsa_sign with message parts [sf_root, message]. (2) src/stateless.rs L240-272: slh_dsa_sign builds m = [0x00, len(ctx)] ++ ctx ++ [sf_root, message]; slh_dsa_sign_internal computes R = prf_msg_sl(sk_prf, opt_rand.unwrap_or(pk_seed), m) and feeds the same m to digest_message. (3) src/hash.rs L113-118 and L193-209: prf_msg_sl pushes opt_rand then the parts of m, and mac is HMAC-SHA-256 over their plain concatenation (ipad, then each part in turn). No length of opt_rand is checked anywhere on this path. (4) evidence/prf_input_collision.py rebuilds these bytes with the Python standard library: request 1 uses a 16-byte opt_rand o1, empty ctx and m1 = p || 0x00 || 0x00 || sf_root || m2; request 2 uses the 44-byte opt_rand o1 || 0x00 || 0x00 || sf_root || p, empty ctx and m2. It prints that the PRF inputs are identical, that R is identical under a random sk_prf, and that the H_msg messages differ. An adversary can place several such splits in one m1 and, after seeing R from the first signature, request only the ones whose H_msg digest under that R it wants signed."
finder_confidence: 0.9
prior_art: "`SHRINCS/shrincs-bip` issue 139 item 6 reports that the Python reference does not check opt_rand length and recommends rejecting values that are neither None nor 16 bytes; it treats this as robustness (short fields, truncated keys) and does not mention PRF input collisions, randomizer reuse or ITSR, nor AppliedPQC. COV-LSE-000114 cites that issue item. GRV-000063 covers an adversary who controls opt_rand trying to recover secrets, not randomizer reuse. Open pull request 2686 (GRV-001062, same task) argues that a caller-chosen 16-byte opt_rand keeps the classical ITSR step intact; it does not discuss lengths or implementations. No finding on main or in open pull requests covers AppliedPQC's opt_rand type (searched findings/, graveyard/ and open PRs for opt_rand, appliedpqc and apqc on 2026-12-13). The other implementations at R1 that take caller randomness use fixed 16-byte types: bdk-dev crates/shrincs and rue-shrincs ([u8; 16]), yuvadm/shrincs (&[u8; N]); the Blockstream C and C++ ports read exactly N bytes, and XuJiandong/shrincs-rs signs only deterministically through its public API."
task: "TASK-003510"
lease: "LSE-003038"
follow_ups:
  - title: "Should SHRINCS.md say that opt_rand must be exactly 16 bytes for security, not only for conformance?"
    question: "SHRINCS.md types opt_rand as Bytes[16] and says implementations need not check sizes at run time because callers must. FIPS 205 likewise fixes opt_rand at n bytes. Neither text says why the size matters: PRF_msg_sl concatenates opt_rand and the message, so a wrong-length opt_rand makes that input non-injective and lets a caller force a known randomizer onto a different message. Should the PRF_msg_sl or slh_dsa_sign text state this consequence and require that public signing entry points reject any opt_rand that is neither None nor 16 bytes?"
    why: "Ports read the spec's 'need not check at run time' as permission to take an untyped byte slice, as AppliedPQC does. A sentence tying the size to the randomizer's uniqueness would make the check part of every port, not a style choice."
    targets: [SPC-prfs, SPC-slh-dsa]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# AppliedPQC shrincs-rs accepts an `opt_rand` of any length, and two requests can share one randomizer

## Answer to TASK-003510

The task asks whether an adversary-controlled `opt_rand` breaks the independence of randomizers that
`ITSR-Classical.pdf` assumes. For the specification, no, as long as `opt_rand` is exactly 16 bytes:

- Definition 4.15 of `SHRINCS-Security-Analysis.pdf` lets the adversary pick only `(M, b)`; the signer picks
  `opt_rand`. If the adversary picks it too, Claim 4.12 still replaces `PRF_msg` by a random function, because PRF
  security allows adaptive inputs.
- After that replacement, every new `opt_rand ‖ M` input gets a fresh uniform `R`, which is the "independent
  uniformly random key" of Theorems 1 and 2. An exact repeat gets the cached `R` (footnote 11 of the analysis),
  which is a repeated challenge pair that the theorems allow and that adds no digest.
- Lemma 6 needs only that the message is fixed before its key is drawn (Remark 1). An adversary chooses
  `opt_rand` before `R` is computed, so this holds.

This relies on the PRF input being injective, which the 16-byte `opt_rand` ensures. It fails in an implementation
that accepts other lengths, which is the defect below.

## What happens

At `PIN-R1-impl-appliedpqc` (`AppliedPQC/shrincs-rs` at `e4b37e8c7536ae54f616f55d7e5f73970ad18918`), the public
signing functions take the hedging randomness as `opt_rand: Option<&[u8]>` (`src/lib.rs` L266-311, L416-425). Only the
context length is checked. On the stateless path the randomizer is

    R = HMAC-SHA-256(sk_prf, opt_rand || 0x00 || len(ctx) || ctx || sf_root || message)[:16]

built in `src/stateless.rs` L240-272 and `src/hash.rs` L113-118, where the HMAC input is the plain concatenation of
the parts (`src/hash.rs` L193-209).

`SHRINCS.md` gives `opt_rand` the type `Bytes[16]` (L1077-1101) and says these sizes are normative requirements on
any implementation (L482-512). With 16 bytes, the HMAC input determines `opt_rand`, then the context length byte,
the context and the message, so distinct requests never share an input. With any length allowed, they can:

| | `opt_rand` | `ctx` | `message` |
| --- | --- | --- | --- |
| Request 1 | `o1` (16 bytes) | empty | `p ‖ 00 ‖ 00 ‖ sf_root ‖ m2` |
| Request 2 | `o1 ‖ 00 ‖ 00 ‖ sf_root ‖ p` (34 + len(p) bytes) | empty | `m2` |

Both HMAC inputs are `o1 ‖ 00 ‖ 00 ‖ p ‖ 00 ‖ 00 ‖ sf_root ‖ m2`, so both requests get the same `R`. The messages
hashed by `H_msg_sl`, however, are `00 ‖ 00 ‖ sf_root ‖ p ‖ 00 ‖ 00 ‖ sf_root ‖ m2` and `00 ‖ 00 ‖ sf_root ‖ m2`,
which differ. `evidence/prf_input_collision.py` rebuilds these bytes from the source layout and checks all three
facts. It uses the standard library only and runs nothing from the crate.

## Why it matters

The classical ITSR analysis (`PIN-R1-sa`, `ITSR-Classical.pdf`) models each signing query as getting an independent
uniform randomizer. Its key step, Lemma 6, bounds the chance that a challenge "pulls" an entry the adversary
already queried by `1/|K|` per challenge (Eq. 12). Remark 1 says this works because the message is fixed before a
fresh uniform key is drawn. After the PRF is replaced by a random function (`SHRINCS-Security-Analysis.pdf`,
Claim 4.12), a fixed-length `opt_rand` keeps that true even if the adversary picks it: every new input gets a fresh
value, and an exact repeat is a repeated challenge that the theorems allow.

Here, request 2 receives a key the adversary saw in signature 1, on a message of its choice among those it embedded
in `m1`. It can compute `H_msg_sl` under that `R` for each embedded candidate before deciding which to request, so
the pull happens with certainty rather than with probability `1/|K|`. That removes the premise of Eq. 12 for these
queries. I do not compute how much forging advantage this gives. The claim is limited to the broken randomizer
uniqueness.

## Conditions and limits

- An adversary must choose or influence `opt_rand`, and the caller must forward it without checking its length.
  A signer that samples 16 bytes itself is unaffected.
- Only the stateless path is affected. The stateful path ignores `opt_rand`, and `PRF_msg_sf` uses a different key.
- The spec puts the size check on callers, so this is a port that is looser than the type it implements, not a spec
  defect. The follow-up asks whether the spec should say why the size matters.

## Suggested fix

Take `opt_rand: Option<&[u8; 16]>` in `sign`, `Shrincs::sign` and `Shrincs::sign_with_limit`, as bdk-dev, rue-shrincs
and yuvadm/shrincs do. Or return an error when `opt_rand` is present and not 16 bytes.

## Method

I read the files above at the pinned commit. I also read, at their R1 pins, the `opt_rand` handling of
`shrincsnet/bdk-dev` (`crates/shrincs`), `Rigidity/rue-shrincs`, `yuvadm/shrincs`, `BlockstreamResearch/shrincs-c`,
`BlockstreamResearch/shrincs-cpp`, `XuJiandong/shrincs-rs`, `bitcoin-gsr/shrincs-gsr`, `SHRINCS/libshrincs`,
`starius/flockroot` and `pGerhart/SHRINCS-MPC`, by searching their source files for `opt_rand`. Only AppliedPQC
exposes an unsized `opt_rand` through its public signing API. The evidence script is mine; nothing from any
implementation was built or run.
