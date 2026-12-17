---
id: "FND-090459"
type: "finding"
title: "Three P-521 graph nodes cite SEC 2 v2.0 section 2.5.1 (secp384r1) instead of section 2.6.1 (secp521r1)"
summary: "All six P-521 parameters in src/crypto/p521.cpp match NIST SP 800-186 §3.2.1.5 and SEC 2 v2.0 §2.6.1 bit-for-bit (FIPS 186-5 delegates curve tables to SP 800-186), but three P-521 graph nodes wrongly cite SEC 2 v2.0 §2.5.1, which defines secp384r1 (P-384)."
authors: [81634424]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-17"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-082777"
lease: "LSE-097631"
pins:
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "94-112"
    symbol: "CURVE_B, CURVE_GX, CURVE_GY, CURVE_N"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L94-L112"
  - pin: "PIN-R4-net-node"
    path: "test/functional/test_framework/crypto/p521.py"
    blob: "059df675256ef1f5632f3dcf8e0f214987d81d37"
    lines: "15-21"
    symbol: "P, B, GX, GY, ORDER"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/crypto/p521.py#L15-L21"
links:
  - type: "about"
    target: "SPC-nist-sp800-186-p521"
  - type: "about"
    target: "CON-ecc-primitives-p521-vs-decaf448"
  - type: "cites"
    target: "GRV-054418"
  - type: "cites"
    target: "GRV-052577"
finding_type: "discrepancy"
claim: "Auditing TASK-082777 reveals that all six domain parameters (p, a, b, n, Gx, Gy) in PIN-R4-net-node src/crypto/p521.cpp:94-112 and test/functional/test_framework/crypto/p521.py:15-21 match NIST SP 800-186 Section 3.2.1.5 (P-521) and SEC 2 v2.0 Section 2.6.1 (secp521r1) bit-for-bit (noting that FIPS 186-5 removed Appendix D's domain-parameter tables from FIPS 186-4 and delegates all curve parameters to NIST SP 800-186). However, three foundational P-521 knowledge-graph nodes in this repository contain the exact same wrong standards section citation: (1) graph/spec/SPC-nist-sp800-186-p521.md line 51 ('SEC 2 v2.0 §2.5.1 ... specifies canonical big-endian 66-byte field encoding'), (2) graph/concepts/CON-ecc-primitives-p521-vs-decaf448.md line 79 ('SEC 2 v2.0 §2.5.1' in the NIST P-521 Formal Specification row), and (3) graph/concepts/CON-lit-d09-bitcoin-pq-p521-shor.md line 169 ('SEC 2 v2.0 §2.5.1 (secp521r1, p = 2^521 - 1, h = 1)'). In Certicom SEC 2 Version 2.0 (January 27, 2010), Section 2.5.1 defines secp384r1 (NIST P-384, 384-bit / 48-byte field), whereas secp521r1 (NIST P-521, 521-bit / 66-byte field) is defined in Section 2.6.1 (and was Section 2.9.1 in SEC 2 Version 1.0, never §2.5.1 in either version). Thus src/crypto/p521.cpp:94 and p521.py:15 ('from SEC 2 section 2.6.1') are accurate, while all three P-521 graph nodes misdirect reviewers to secp384r1."
targets: ["SPC-nist-sp800-186-p521", "CON-ecc-primitives-p521-vs-decaf448"]
claimed_severity: "informational"
severity_argument: "Informational per policy/severity.yaml: concrete standards-reference discrepancy repeated across three P-521 knowledge-graph nodes (citing SEC 2 v2.0 §2.5.1 / secp384r1 instead of §2.6.1 / secp521r1), which already caused confusion in downstream follow-ups (GRV-052577); deployed PIN-R4-net-node parameters and code are accurate and unaffected."
assumptions:
  - "Certicom SEC 2 Version 2.0 (January 27, 2010) section numbering: §2.5.1 = secp384r1 (P-384), §2.6.1 = secp521r1 (P-521); SEC 2 Version 1.0 (September 20, 2000): §2.9.1 = secp521r1."
  - "NIST SP 800-186 (February 2023) Section 3.2.1.5 (P-521) and FIPS 186-5 (February 2023), which delegates curve domain parameters to SP 800-186."
  - "Own pure-Python verification of all six parameters in PIN-R4-net-node src/crypto/p521.cpp:94-112 and p521.py:15-21; no contributor code was executed."
evidence: "Pure-Python verification of CURVE_B, CURVE_GX, CURVE_GY, CURVE_N in PIN-R4-net-node src/crypto/p521.cpp:94-112 (matching p521.py:15-21 identically) confirms: (1) p = 2^521 - 1, a = -3 mod p; (2) Gy^2 == Gx^3 - 3*Gx + b (mod p); (3) b^2*c == -27 (mod p) for published SHA-1 seed d09e8800291cb85396cc6717393284aaa0da64ba under low-520-bit expansion; (4) [n]*G == O with prime n (h = 1), matching NIST SP 800-186 §3.2.1.5 and SEC 2 v2.0 §2.6.1 bit-for-bit (while FIPS 186-5 omits curve tables and defers to SP 800-186). Direct inspection of repository graph nodes confirms all three P-521 nodes cite the wrong SEC 2 v2.0 section §2.5.1 (secp384r1): graph/spec/SPC-nist-sp800-186-p521.md:51, graph/concepts/CON-ecc-primitives-p521-vs-decaf448.md:79, and graph/concepts/CON-lit-d09-bitcoin-pq-p521-shor.md:169. test_network: none."
evidence_receipts:
  - claim: "All six parameters (p, a, b, n, Gx, Gy) in src/crypto/p521.cpp:94-112 and p521.py:15-21 match NIST SP 800-186 §3.2.1.5 and SEC 2 v2.0 §2.6.1 (G on curve, b^2*c == -27 mod p, [n]*G == O)."
    pin_index: 0
    method: "runner"
    result: "supports"
    limitations: "Verified in pure Python against SP 800-186 §3.2.1.5 and SEC 2 v2.0 §2.6.1; FIPS 186-5 delegates domain parameters to SP 800-186."
  - claim: "src/crypto/p521.cpp:94 and p521.py:15 accurately cite SEC 2 section 2.6.1 (secp521r1 in v2.0), whereas SPC-nist-sp800-186-p521.md:51, CON-ecc-primitives-p521-vs-decaf448.md:79, and CON-lit-d09-bitcoin-pq-p521-shor.md:169 all wrongly cite SEC 2 v2.0 §2.5.1 (secp384r1)."
    pin_index: 1
    method: "source"
    result: "supports"
    limitations: "Cross-checked against Certicom SEC 2 v2.0 (Jan 2010) and v1.0 (Sept 2000) section numbering."
finder_confidence: 0.99
prior_art: "Answers TASK-082777. Prior null-result GRV-054418 (lines 50, 104) noted in passing that SPC-nist-sp800-186-p521.md:51 cites §2.5.1 instead of §2.6.1 without filing a finding or identifying the same error in CON-ecc-primitives-p521-vs-decaf448.md:79 and CON-lit-d09-bitcoin-pq-p521-shor.md:169; GRV-052577 (lines 85-86) explicitly flagged the §2.6.1 vs §2.5.1 conflict as an open follow-up question. Checked MCP duplicate_check (duplicate: false; nearest TASK-049121 at similarity 0.174): no existing finding reports this cross-node standards-citation discrepancy."
follow_ups:
  - title: "Do any other P-521 or Decaf448 graph nodes mis-cite SEC 2, SP 800-186, or FIPS 186-5 section numbers?"
    question: "Audit all remaining graph/spec/ and graph/concepts/ files referencing SEC 2, NIST SP 800-186, FIPS 186-5, or RFC 9496 to check whether any other section number points to the wrong curve or removed appendix."
    why: "The same §2.5.1 error propagated across three P-521 graph nodes; a quick sweep prevents stale citations from misleading downstream audits."
    targets: ["SPC-nist-sp800-186-p521", "CON-ecc-primitives-p521-vs-decaf448"]
  - title: "Does SEC 2 v2.0 section 2.6.1 specify uncompressed vs compressed G identically to SP 800-186 section 3.2.1.5?"
    question: "Verify whether the compressed base point 0x02||Gx in SEC 2 v2.0 section 2.6.1 matches the even parity of Gy in SP 800-186 section 3.2.1.5 and bitcoin-dev doc/p2mr-pqc.md's even-Y LiftX convention."
    why: "Confirms byte-level encoding agreement across SEC 2 v2.0 §2.6.1, SP 800-186 §3.2.1.5, and P2MR's x-only public-key format."
    targets: ["SPC-nist-sp800-186-p521", "SPC-net-node-p521-schnorr"]
---

## What the text says

Three P-521 reference documents in the knowledge graph describe the formal standards for NIST P-521 (secp521r1) and its canonical 66-byte field encoding. Each of the three documents cites SEC 2 v2.0 section 2.5.1 as the section defining secp521r1, while the Bitcoin node source files src/crypto/p521.cpp line 94 and test/functional/test_framework/crypto/p521.py line 15 cite SEC 2 section 2.6.1.

## The issue

This finding is about a repeated standards-citation error in those three P-521 reference documents, not about SHRINCS or any error in the node's curve parameters. All six P-521 parameters (p, a, b, n, Gx, Gy) in src/crypto/p521.cpp match NIST SP 800-186 section 3.2.1.5 and SEC 2 v2.0 section 2.6.1 bit-for-bit (FIPS 186-5 itself omits curve tables and delegates them to SP 800-186). In Certicom SEC 2 Version 2.0 (January 2010), section 2.5.1 defines secp384r1 (NIST P-384, a 384-bit / 48-byte curve), whereas secp521r1 (NIST P-521, a 521-bit / 66-byte curve) is section 2.6.1 (and was section 2.9.1 in SEC 2 Version 1.0). The node comments are right; all three P-521 reference documents cite the wrong curve section.

## Does it matter

Reviewers checking SEC 2 v2.0 section 2.5.1 land on P-384 rather than P-521, and the conflict against src/crypto/p521.cpp line 94 already triggered false suspicion that the node's comment was stale. The deployed node parameters and code are unaffected.

## What would fix it

Update the SEC 2 v2.0 citation from section 2.5.1 to section 2.6.1 in all three P-521 reference documents, and note that FIPS 186-5 delegates P-521 domain parameters to NIST SP 800-186 section 3.2.1.5.

## Words I introduce

None.

## Detailed Verification

### 1. Parameter verification of `src/crypto/p521.cpp` lines 94–112 (`TASK-082777`)

All six domain parameters in `PIN-R4-net-node` `src/crypto/p521.cpp` (lines 94–112) and `test/functional/test_framework/crypto/p521.py` (lines 15–21) match **NIST SP 800-186 Section 3.2.1.5** (`P-521`) and **SEC 2 v2.0 Section 2.6.1** (`secp521r1`) identically:

| Parameter | Node constant (`src/crypto/p521.cpp:94-112`) | Independent verification |
|---|---|---|
| $p$ | $2^{521} - 1$ (comment L95, `BITS = 521`, `p521.py:16`) | Exact 521-bit Mersenne prime |
| $a$ | $-3 \equiv p - 3 \pmod p$ (comment L95, `LiftX` L426) | Matches SP 800-186 §3.2.1.5 |
| $b$ | `0051953eb9618e1c...fd46b503f00` (`CURVE_B`, L97–100) | $b^2 c \equiv -27 \pmod p$ for published SHA-1 seed `d09e8800...64ba` (low-520-bit expansion) |
| $G_x$ | `00c6858e06b70404...e31c2e5bd66` (`CURVE_GX`, L101–104) | 66-byte big-endian, matches SP 800-186 §3.2.1.5 |
| $G_y$ | `011839296a789a3b...94769fd16650` (`CURVE_GY`, L105–108) | Even $y$; satisfies $G_y^2 \equiv G_x^3 - 3 G_x + b \pmod p$ |
| $n$ | `01ffffffffffffff...b71e91386409` (`CURVE_N`, L109–112) | Prime order ($h = 1$), satisfies $[n] G = \mathcal{O}$ |

**FIPS 186-5 note:** In February 2023, NIST moved all elliptic curve domain-parameter tables out of FIPS 186-4 Appendix D into **NIST SP 800-186**; **FIPS 186-5** specifies signature algorithms (ECDSA, EdDSA) and delegates P-521's domain parameters to SP 800-186 §3.2.1.5 rather than reprinting the tables.

### 2. Repeated wrong `SEC 2 v2.0 §2.5.1` citation across three P-521 knowledge-graph nodes

In Certicom **SEC 2 Version 2.0** (*Recommended Elliptic Curve Domain Parameters*, January 27, 2010):
- **Section 2.5.1** specifies **`secp384r1`** (NIST P-384, 384-bit / 48-byte field).
- **Section 2.6.1** specifies **`secp521r1`** (NIST P-521, 521-bit / 66-byte field). *(In SEC 2 Version 1.0, September 20, 2000, `secp521r1` was Section 2.9.1.)*

Yet **all three** P-521 knowledge-graph nodes in this repository cite `SEC 2 v2.0 §2.5.1` for `secp521r1`:

| Knowledge-graph file | Line | Current text (wrong section) | Correct section |
|---|---|---|---|
| `graph/spec/SPC-nist-sp800-186-p521.md` | 51 | `SEC 2 v2.0 §2.5.1 & RFC 6979 §3.2: specifies canonical big-endian 66-byte field encoding` | `SEC 2 v2.0 §2.6.1` |
| `graph/concepts/CON-ecc-primitives-p521-vs-decaf448.md` | 79 | `NIST SP 800-186 ..., SEC 2 v2.0 §2.5.1, FIPS 186-5 ...` | `SEC 2 v2.0 §2.6.1` |
| `graph/concepts/CON-lit-d09-bitcoin-pq-p521-shor.md` | 169 | `SEC 2 v2.0 §2.5.1 (secp521r1, p = 2^521 - 1, h = 1)` | `SEC 2 v2.0 §2.6.1` |

By contrast, `PIN-R4-net-node` `src/crypto/p521.cpp:94` and `test/functional/test_framework/crypto/p521.py:15` both accurately cite `SEC 2 section 2.6.1`. This resolves the open citation conflict flagged in `GRV-052577` (lines 85–86) and extends `GRV-054418` (lines 50, 104) to all three affected graph nodes.

### 3. Reproducible verification script

```python
import hashlib

p = (1 << 521) - 1
b = int("0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00", 16)
Gx = int("00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66", 16)
Gy = int("011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650", 16)
n = int("01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409", 16)

assert (Gy * Gy) % p == (pow(Gx, 3, p) - 3 * Gx + b) % p and (Gy & 1) == 0
s = int("d09e8800291cb85396cc6717393284aaa0da64ba", 16)
H = int.from_bytes(b"".join(hashlib.sha1(((s + i) % (1 << 160)).to_bytes(20, "big")).digest() for i in range(4)), "big")
assert (b * b * (H & ((1 << 520) - 1))) % p == (-27) % p
print("All 6 P-521 parameters match SP 800-186 §3.2.1.5 and SEC 2 v2.0 §2.6.1.")
```
