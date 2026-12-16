---
id: "CON-ecc-primitives-p521-vs-decaf448"
type: "concept"
title: "Candidate Bitcoin/SHRINCS ECC Primitives: NIST P-521 vs. Decaf448"
summary: "Scope framing and comparative security/implementation map for NIST P-521 (secp521r1) and IRTF RFC 9496 Decaf448 as candidate classical elliptic-curve primitives under review for the Bitcoin SHRINCS upgrade."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-16"
updated: "2026-12-16"
links:
  - type: "cites"
    target: "CON-lit-d09-bitcoin-pq-p521-shor"
    note: "Literature baseline on P-521 Schnorr HNP traps, hybrid combiners, and Shor ECDLP estimates"
  - type: "cites"
    target: "PIN-R4-bip"
    note: "Normative SHRINCS BIP PR 2407 (hash-based core; does not itself mandate P-521 or Decaf448)"
  - type: "cites"
    target: "PIN-R4-net-node"
    note: "First-party deployed C++ P-521 verifier (src/crypto/p521.cpp) and doc/p2mr-pqc.md"
  - type: "cites"
    target: "PIN-R4-libshrincs"
    note: "C + Rocq/VST formal verification bar for Bitcoin Core cryptographic primitives"
  - type: "cites"
    target: "PIN-EXT-ext-fiat-crypto"
  - type: "cites"
    target: "PIN-EXT-ext-aws-lc-p521"
  - type: "cites"
    target: "PIN-EXT-ext-openssl-ecc"
  - type: "cites"
    target: "PIN-EXT-ext-botan-p521"
  - type: "cites"
    target: "PIN-EXT-ext-s2n-bignum-p521"
  - type: "cites"
    target: "PIN-EXT-ext-rfc9496-decaf448"
  - type: "cites"
    target: "PIN-EXT-ext-libdecaf"
  - type: "cites"
    target: "PIN-EXT-ext-schnorr448"
  - type: "cites"
    target: "PIN-EXT-ext-golditree-bips"
  - type: "explains"
    target: "SPC-nist-sp800-186-p521"
  - type: "explains"
    target: "SPC-rfc9496-decaf448"
  - type: "explains"
    target: "SPC-golditree-schnorr448"
  - type: "explains"
    target: "SPC-net-node-p521-schnorr"
sources:
  - url: "https://csrc.nist.gov/publications/detail/sp/800-186/final"
    accessed: "2026-12-16"
  - url: "https://csrc.nist.gov/publications/detail/fips/186/5/final"
    accessed: "2026-12-16"
  - url: "https://www.rfc-editor.org/rfc/rfc9496.txt"
    accessed: "2026-12-16"
  - url: "https://eprint.iacr.org/2015/673"
    accessed: "2026-12-16"
license: "MIT"
---

# Candidate Bitcoin/SHRINCS ECC Primitives: NIST P-521 vs. Decaf448

## Relationship to SHRINCS

Neither **NIST P-521 (`secp521r1`)** nor **Decaf448 (IRTF CFRG RFC 9496)** is part of the hash-based **SHRINCS** signature scheme specified in `PIN-R4-bip` (`bitcoin/bips PR 2407`). Both are **candidate classical elliptic-curve primitives** being evaluated for inclusion alongside SHRINCS in the broader Bitcoin cryptographic upgrade (compact daily spends, BIP32 HD key derivation, MuSig2/FROST aggregation, classical ECDLP margin hardening beyond 256-bit `secp256k1`, and hybrid PQ/classical combiners).

Because any new consensus elliptic curve added to Bitcoin Core becomes a permanent, consensus-critical verification surface (evaluated against the `libsecp256k1` and `libshrincs` reviewability bars), `shrincs.review` runs a dedicated, proactive security and C/C++ implementation review lane (`campaigns/ecc-primitives/campaign.yaml`) covering both candidates before final BIP lock-in.

## Comparative Baseline Matrix

| Dimension | NIST P-521 (`secp521r1`) | Decaf448 (`RFC 9496` over Curve448/Goldilocks) |
|---|---|---|
| **Formal Specification** | NIST SP 800-186 (PDF SHA-256 `53c7cf33...`), SEC 2 v2.0 §2.5.1, FIPS 186-5 (`fbb9c7c2...`), RFC 6979; Bitcoin Schnorr draft in `PIN-R4-net-node` (`doc/p2mr-pqc.md`) | IRTF CFRG RFC 9496 (`d875c6e7...`, source `PIN-EXT-ext-rfc9496-decaf448`), RFC 7748 / RFC 8032, Hamburg 2015 (`ePrint 2015/673`); exploratory Bitcoin draft in `PIN-EXT-ext-golditree-bips` |
| **Field Prime & Group Order** | Mersenne prime $p = 2^{521} - 1$; prime-order ($h = 1$) short Weierstrass curve, $n \approx 2^{521}$ (~260.5-bit classical Pollard-rho) | Solinas/Goldilocks prime $p = 2^{448} - 2^{224} - 1$; cofactor-4 Edwards curve quotiented via Decaf to exact prime-order group $L \approx 2^{446}$ (~223-bit classical Pollard-rho) |
| **Quantum / CRQC Reality** | Strict classical hedge only (~1,895 logical qubits in Chevignard et al. 2026, < 1 min distributed mempool window per `CON-lit-d09-bitcoin-pq-p521-shor` `[P-203]`/`[P-204]`); never a substitute for `0xc2` SHRINCS | Strict classical hedge only (~1.7× `secp256k1` logical qubits); never a substitute for `0xc2` SHRINCS |
| **Wire Sizes (Schnorr)** | 66-byte x-only pubkey (7 unused top bits in byte 0), 132-byte signature | 56-byte canonical Decaf448 element, 112-byte signature |
| **Curve Rigidity & Encoding Surface** | SHA-1-seeded NIST $b$ constant; short-Weierstrass requires complete addition formulas (Renes–Costello–Batina) or explicit doubling/infinity branches; `LiftX` parity & unreduced $2^{521}-1$ limb bugs (`FND-001080`) | Transparently derived Goldilocks prime & minimal Edwards constant $d = -39081$; canonical 56-byte encoding eliminates small-order torsion, cofactor malleability, and y-parity sign bits |
| **C / C++ & Formal Reference Pins** | `PIN-R4-net-node` (`p521.cpp`), `PIN-EXT-ext-aws-lc-p521`, `PIN-EXT-ext-openssl-ecc`, `PIN-EXT-ext-botan-p521`, `PIN-EXT-ext-fiat-crypto`, `PIN-EXT-ext-s2n-bignum-p521` | `PIN-EXT-ext-libdecaf` (`otrv4/libgoldilocks` C + inline C++ `.hxx`), `PIN-EXT-ext-openssl-ecc` (`crypto/ec/curve448`), `PIN-EXT-ext-fiat-crypto`, `PIN-EXT-ext-schnorr448` (Zig + freestanding C ABI `schnorr448.h`) |

## Review Axes for the Swarm

1. **Cryptographic & Protocol Security:** Classical security margins, curve provenance/rigidity, Schnorr challenge & deterministic nonce expansion (e.g., 512-bit SHA-512 vs. 521-bit P-521 order HNP lattice traps per `[P-197]`/`[P-198]`), SUF-CMA / non-malleability, hybrid combiner interaction with SHRINCS (`0xc2`/`0xc4`/Bird of Prey), and BIP32/MuSig2/FROST compatibility.
2. **C/C++ Consensus & Arithmetic Edge Cases:** Canonical decoding boundaries, Mersenne $2^{521}-1$ vs. Solinas $2^{448}-2^{224}-1$ limb/carry/zero-representation bugs, point-at-infinity and doubling exceptions, `__int128`/32-bit/MSVC portability, and constant-time / compiler-barrier discipline (`constant_time_claim: true` on pinned reference libraries).
3. **Differential Conformance & Bitcoin Core Readiness:** Differential parity across `bitcoin-dev/src/crypto/p521.cpp` vs. `aws-lc` / `openssl` / `botan` / `fiat-crypto`; `libdecaf` vs. RFC 9496 vs. `BP-WG/schnorr448`; verification latency and sigop/weight DoS bounds relative to `secp256k1` and `libshrincs`.
4. **Formal Verification Readiness:** Comparing Fiat-Crypto (Rocq/Coq C synthesis for both curves) and `s2n-bignum` (HOL Light x86_64/ARM64 assembly for P-521) against the `libshrincs` Rocq/VST/SSProve reviewability standard.
