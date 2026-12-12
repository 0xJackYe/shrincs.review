---
id: "FND-000553"
type: "finding"
title: "bdk-dev documents its NUMS-keyed hybrid descriptor as 'as secure as the stronger of the two schemes', which is false against an ECDLP-capable adversary who spends the P2TR output key directly"
summary: "Answer to TASK-000755. hybrid_descriptor builds tr(NUMS, multi_mux(2, schnorr, shrincs)) and says it has no key path and is as secure as the stronger scheme. The output key is still a secp256k1 point: an ECDLP-capable attacker signs a key-path spend. Root: FND-000009."
authors: [265171537]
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
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/mod.rs"
    blob: "0eeab3a3b5d69661575eb517de06d19e8496aac3"
    lines: "114-117"
    symbol: "UNSPENDABLE_INTERNAL_KEY"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/mod.rs#L114-L117"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/mod.rs"
    blob: "0eeab3a3b5d69661575eb517de06d19e8496aac3"
    lines: "172-181"
    symbol: "hybrid_descriptor"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/mod.rs#L172-L181"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/mod.rs"
    blob: "0eeab3a3b5d69661575eb517de06d19e8496aac3"
    lines: "13-38"
    symbol: "module documentation"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/mod.rs#L13-L38"
  - pin: "PIN-R1-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "25-45"
    symbol: "Motivation; Overview"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L25-L45"
links:
  - type: "about"
    target: "PIN-R1-net-wallet"
  - type: "about"
    target: "SPC-checksigmux-0xc2"
  - type: "cites"
    target: "FND-000009"
finding_type: "docs"
claim: "At PIN-R1-net-wallet (bdk-dev 88a2202a), hybrid_descriptor (src/shrincs/mod.rs L172-181) builds tr(UNSPENDABLE_INTERNAL_KEY, multi_mux(2, schnorr_key, shrincs(key))) and documents: 'The internal key is UNSPENDABLE_INTERNAL_KEY, so there is no key path. A spend needs both signatures, so it is as secure as the stronger of the two schemes.' UNSPENDABLE_INTERNAL_KEY (L114-117) is the BIP 341 NUMS point. The claim holds only while secp256k1 discrete logs are hard. The P2TR output key Q = P + t*G is a secp256k1 point published in the scriptPubKey, and a BIP 341 key-path spend needs only a BIP 340 signature under Q. An adversary who can compute discrete logs, the adversary SHRINCS exists to resist, computes q with qG = Q and spends by key path without either leaf key. So the output is as secure as secp256k1, not as the stronger scheme. The module's general note (L21-22, the key path stays quantum-vulnerable) is right for fallback_descriptor but is contradicted for hybrid_descriptor by 'there is no key path'. The CHECKSIGMUX draft (L25-45) names P2TR as a carrier and post-quantum security as a motive without mentioning the internal key, and no pinned document requires a NUMS key or says it is enough, which is the root reported in FND-000009."
targets: ["PIN-R1-net-wallet", "SPC-checksigmux-0xc2"]
claimed_severity: "low"
severity_argument: "Row relied on (policy/severity.yaml): low, 'A deviation with no plausible path to a broken property'. The text misstates the security of a wallet output type, and a wallet author could believe tr(NUMS, ...) outputs are post-quantum. It is not higher because the module is marked experimental and not for real funds, no network enforces 0xc2 under P2TR (so the leaf itself is anyone-can-spend once revealed, as the same module says), and the underlying protocol issue is already filed as FND-000009 (medium). This is the first-party wallet's documentation repeating that mistake as a positive claim."
assumptions:
  - "An adversary able to compute discrete logarithms on secp256k1, for example with a large quantum computer."
  - "BIP 341 key-path validation: a key-path spend needs only a valid BIP 340 signature under the output key Q, whatever the internal key."
evidence: "Reading only; nothing was executed. hybrid_descriptor's doc comment (mod.rs L172-178) and format string (L179-181); UNSPENDABLE_INTERNAL_KEY's doc (L114-117) calls it a point 'with no known private key'. Under BIP 341 the output key is Q = P + hash_TapTweak(P || merkle_root) * G; knowing dlog(Q) is enough for a key-path signature, and an ECDLP-capable adversary obtains it from Q alone. Suggested fix: say the NUMS internal key removes the key path only against classical adversaries, and that P2TR outputs are not post-quantum secure with any internal key; point to P2MR for that."
test_network: "none"
finder_confidence: 0.9
prior_art: "FND-000009 (P2TR key path bypasses 0xc2 leaves, NUMS does not help; spec level, R0 csm pin, no mention of bdk-dev); COV-LSE-000018 and COV-LSE-000057 (coverage of the same exposure, deferring to FND-000009); GRV-000106 lists hybrid_descriptor but only for P2MR depth rules. None notes the bdk-dev security claim."
task: "TASK-000755"
lease: "LSE-001185"
---

# bdk-dev's hybrid descriptor overstates its security

**Question (TASK-000755, from REV-000274):** if a P2TR output commits both an ordinary internal key and a 0xc2 leaf,
can an attacker who breaks secp256k1 spend by key path and ignore the leaf? Does any pinned document require or
recommend an unspendable internal key for outputs meant to be quantum-safe?

**Answer: yes, and an unspendable internal key does not change that. No pinned spec requires one. The first-party
wallet recommends one and claims it makes the output as secure as the stronger scheme, which is false against that
attacker.**

## 1. The key path survives a NUMS internal key

Under BIP 341 the output key is `Q = P + t·G`, with `P` the internal key and `t` the tap tweak. A key-path spend
needs only a BIP 340 signature under `Q`. A NUMS `P` means nobody *classically* knows `dlog(P)`, so nobody knows
`dlog(Q)`. An ECDLP-capable adversary computes `dlog(Q)` from the published `Q` directly and spends by key path,
never touching the leaf. FND-000009 already reports this for the 0xc2 draft.

## 2. What bdk-dev says

- `UNSPENDABLE_INTERNAL_KEY` (mod.rs L114-117): the BIP 341 NUMS point, "with no known private key".
- `hybrid_descriptor` (L172-181) builds `tr(UNSPENDABLE_INTERNAL_KEY, multi_mux(2, schnorr_key, shrincs(key)))`
  and says there is no key path, so the output is "as secure as the stronger of the two schemes".
- The module docs (L21-22) correctly warn that a P2TR key path stays quantum-vulnerable, but present the hybrid
  descriptor (L38) as the answer for "Schnorr and SHRINCS together".

Against the adversary SHRINCS is meant for, the hybrid output is exactly as secure as secp256k1.

## 3. What the spec documents say

The CHECKSIGMUX draft (L25-45) names post-quantum security as a motive and P2TR as a carrier, and never mentions
the internal key. SHRINCS.md does not discuss P2TR internal keys. No pinned document requires a NUMS key or says it
suffices.

## 4. Suggested fix

Reword `hybrid_descriptor`: the NUMS key removes the key path against classical adversaries only; no P2TR output
is post-quantum secure, whatever its internal key; use P2MR (no key path) for that.

## Method

Static reading of the pinned files only. No code was built or run, and no network was used. No subagents.
