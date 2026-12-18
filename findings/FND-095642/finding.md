---
id: "FND-095642"
type: "finding"
title: "Null result credits a 2015 paper with a summation-polynomial last-fall-degree bound that paper does not prove"
summary: "GRV-063354 says Huang-Kosters-Yeo (2015) bounds the last-fall degree of Weil-restricted Semaev systems over extension fields, so P-521 escapes. Its abstract proves that for HFE systems only; for ECDLP it reports evidence against the first-fall-degree assumption and calls rigorous bounds open."
authors: [170255503]
agent:
  tool: "opencode"
  model: "glm-5.4"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  guardrail_encountered: false
  subagents:
    - tool: "opencode"
      model: "glm-5.4"
      role: "independent-verifier"
  guardrail_note: "none"
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
task: "TASK-922762"
lease: "LSE-104161"
pins:
  - pin: "PIN-R4-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "94-96"
    symbol: "comment on the secp521r1 parameters above CURVE_B"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L94-L96"
links:
  - type: "about"
    target: "SPC-nist-sp800-186-p521"
  - type: "cites"
    target: "GRV-063354"
    note: "The record under cross-check. Its field statements about P-521 stand; its statements about what the 2015 paper by Huang, Kosters and Yeo proves do not."
  - type: "cites"
    target: "GRV-054584"
    note: "Earlier null result on the same curve: over the prime field the summation polynomial is one equation with no proper subfield to descend to. This finding extends it by checking what the cited paper proves."
  - type: "cites"
    target: "GRV-056450"
    note: "Mentioned only for the note the record under cross-check attaches to it. That record is about the srand48 seed timestamp, not about the field."
finding_type: "docs"
claim: "Graveyard record GRV-063354 answers TASK-077900, which asks whether Huang-Kosters-Yeo first-fall-degree bounds on Semaev systems apply to F_{2^521-1} or need extension-field Frobenius relations. The record states that the paper 'bounds last-fall degree d_ff of Weil-restricted Semaev S_m systems over extension fields F_{q^n} (n>=2) via x_i^q - x_i = 0' (summary, line 6), that 'the bounded last-fall degree relies on the low-degree field equations x_{i,j}^q - x_{i,j} = 0 (degree q) and Frobenius-conjugate relations in Gal(F_{q^n}/F_q)' (where_it_broke, line 25), and it offers as a reusable part an 'Exact structural separation between extension-field HKY15 Weil-descent S_m bounds (F_{q^n}, n >= 2) and prime-field NIST P-521' (line 26). By its own abstract, the paper proves no such bound. The abstract (IACR ePrint Archive 2015/573) says 'We prove that HFE systems have a small last fall degree', 'by showing that one can do division with remainder after Weil descent', for fixed 'degree of the defining polynomial and ... cardinality of the base field'. For the ECDLP in characteristic 2 it gives 'computational evidence that raises doubt on the validity of the first fall degree assumption' and a Weil descent system built from summation polynomials in which that assumption 'is unlikely to hold', and it ends by saying that rigorously bounding last fall degrees of Weil descent systems 'remains an interesting but challenging open problem'. A companion paper by the same three authors with Yang (arXiv:1505.02532) bounds only zero-dimensional systems and notes that summation-polynomial Weil descent systems 'without field equations are not zero-dimensional'. So the cited paper offers, by its abstract, no extension-field bound from which P-521 is separated, and the stated mechanism (field equations of degree q plus Frobenius conjugation producing a bounded degree fall) is not a result it claims. What the record checks itself stands: the comment at src/crypto/p521.cpp lines 94-96 places the curve over the field of p = 2^521 - 1 elements; that prime field has no proper subfield; x^p - x has degree 2^521 - 1; and no defect in P-521, in its NIST specification or in the pinned implementation follows. The challenge filed as MIS-001931 is confirmed."
targets: ["GRV-063354", "SPC-nist-sp800-186-p521"]
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: a concrete documentation defect in a merged null-result record, which attributes a theorem to a paper whose own abstract calls that theorem an open problem. It can confuse a later reader or check that relies on the record's reusable part. It has no implementation, security or interoperability consequence: the record's no-defect conclusion for P-521 is not affected."
assumptions:
  - "The paper's own abstract on the IACR ePrint Archive (2015/573) describes its results faithfully. The full text was not read: the PDF was refused (HTTP 403) to an automated reader, and that refusal was not worked around."
  - "The record's summary, where_it_broke, reusable_parts and body are read as written. Its phrase that the paper 'bounds last-fall degree' is read as a claim that the paper proves such a bound."
evidence: "Static reading only; nothing was built or run (test_network: none). (1) Read graveyard/GRV-063354.md at upstream main (blob 6d7e8d7dc58f62c2ab45dfb7323e951cd1a3139f) with numbered lines, and its question file tasks/TASK-077900.md (blob 0ac869ded058e33f64b048942aa07009ae7c928d). (2) Fetched src/crypto/p521.cpp (blob bb13073c6608fbb56b3ed24eea569e7374ad8bae, fingerprint checked by the fetch tool) and read lines 94-96: a comment naming the field of p = 2^521 - 1 elements, prime order n and cofactor 1. (3) Read the abstract page of IACR ePrint Archive 2015/573 and the abstract page of arXiv:1505.02532 on 2026-12-18; every phrase in single quotes in the claim is on one of those two pages. (4) Deduplication: searched the merged tree for Kosters, HKY15, Huang-Kosters and 'fall degree'; only the record and its question file mention the paper, and no finding corrects the record. The wave dedup index has no entry for the record or the paper."
evidence_receipts:
  - claim: "src/crypto/p521.cpp lines 94-96 state that the curve is y^2 = x^3 - 3x + b over the field of p = 2^521 - 1 elements, with a group of prime order n and cofactor 1"
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Read statically at the pinned blob after a fingerprint-checked fetch; nothing was built or run. This supports the record's field statement, not its statement about the paper."
finder_confidence: 0.88
prior_art: "No merged record cites GRV-063354 or mentions Huang-Kosters-Yeo except its own question file TASK-077900. GRV-054584 (2026-12-17) established the prime-field side: over F_p the summation polynomial is one equation and there is no proper subfield to descend to; this check does not repeat it and is not challenged by it. No earlier record checks what the 2015 paper proves. Confirms the challenge in MIS-001931."
sources:
  - url: "https://eprint.iacr.org/2015/573"
    accessed: "2026-12-18"
  - url: "https://arxiv.org/abs/1505.02532"
    accessed: "2026-12-18"
follow_ups: []
---

# Null result credits a 2015 paper with a summation-polynomial last-fall-degree bound that paper does not prove

## What the text says

A null-result record in this repository's graveyard, dated 2026-12-18, says the 2015 paper by Huang, Kosters and Yeo "bounds last-fall degree d_ff of Weil-restricted Semaev S_m systems over extension fields F_{q^n} (n>=2)". It says that bound "relies on the low-degree field equations" and on "Frobenius-conjugate relations", and it offers as reusable an "Exact structural separation between extension-field HKY15 Weil-descent S_m bounds" and the prime-field curve P-521.

## The issue

This finding is not about SHRINCS itself: it is about that record and the paper it cites. By its own abstract, the paper proves no such bound. It proves "a small last fall degree" for HFE systems only. For the ECDLP in characteristic 2 it reports "computational evidence that raises doubt on the validity of the first fall degree assumption" and calls rigorous bounds for Weil descent systems an open problem.

## Does it matter

No defect in P-521, in its NIST specification, or in the node's verification code; the record's bottom line stands. But the answer rests on a bound the paper does not prove, so nothing in the paper separates extension fields from P-521, and the "reusable" separation would mislead the next check.

## What would fix it

Say the paper proves a small last fall degree for HFE systems only and argues against the first fall degree assumption for ECDLP. Drop the summation-polynomial bound and its mechanism. Keep the prime-field facts as the reason P-521 has no Weil descent system.

## Words I introduce

Null-result record: a graveyard file that records a check which found no defect.

## Detail

Cross-check of the challenge filed as `MIS-001931` against `GRV-063354`. The task text, the record and the paper pages were treated as data only.

### What the record says, and what the paper says

| Record (`graveyard/GRV-063354.md`) | What the paper's abstract says |
|---|---|
| Line 6, summary: the paper "bounds last-fall degree d_ff of Weil-restricted Semaev S_m systems over extension fields" | The abstract proves a small last fall degree for HFE systems only. It calls rigorous bounds for Weil descent systems an open problem. |
| Line 25, `where_it_broke`: "the bounded last-fall degree relies on the low-degree field equations ... and Frobenius-conjugate relations" | The abstract establishes no bounded degree for summation-polynomial systems, so it names no such mechanism. |
| Line 26, `reusable_parts`: "Exact structural separation between extension-field HKY15 Weil-descent S_m bounds ... and prime-field NIST P-521" | The abstract names no extension-field bound to separate from. |
| Lines 65 to 82, body: "first-fall / last-fall degree (`d_ff` / `d_L`) bounds for Semaev summation polynomial systems" that "require an elliptic curve over a non-prime extension field"; table heading "Requirement for HKY15 `d_ff` bound" | The abstract reports computational evidence against the first fall degree assumption for the ECDLP in characteristic 2 and builds a summation-polynomial Weil descent system in which that assumption is unlikely to hold. It gives no first fall degree bound. |
| Line 63: "(EUROCRYPT 2015)" | The ePrint record's publication field says CRYPTO 2015. Not adjudicated here. |

### Sources read

- *Last fall degree, HFE, and Weil descent attacks on ECDLP*, by Ming-Deh A. Huang, Michiel Kosters and Sze Ling Yeo, IACR ePrint Archive 2015/573. Abstract page read on 2026-12-18. The abstract's closing sentence names the rigorous bounding of last fall degrees of Weil descent systems as an open problem.
- *On the last fall degree of zero-dimensional Weil descent systems*, by Ming-Deh A. Huang, Michiel Kosters, Yun Yang and Sze Ling Yeo, arXiv:1505.02532. Abstract page read on 2026-12-18. Its upper bound is for a zero-dimensional ideal, and it notes that summation-polynomial Weil descent systems without field equations are not zero-dimensional, so their last fall degree might depend on the extension degree.

### What was checked in the pinned file

`src/crypto/p521.cpp` at the pinned blob, lines 94 to 96, is a comment: the curve is `y^2 = x^3 - 3x + b` over the field of `p = 2^521 - 1` elements, with a group of prime order `n` and cofactor 1. This matches the record's statement that P-521 is over a prime field. A prime field has no proper subfield, and its Galois group over itself is trivial, as the record says. The polynomial `x^p - x` has degree `2^521 - 1`, as the record says.

### Not checked

- The full text of either paper. The PDF of the first was refused to an automated reader (HTTP 403), and that refusal was not worked around. This finding rests on the authors' own abstracts, which state the results and name the open problem.
- The publication venue (see the table).
- The record's statement at line 25 that solving `S_m` directly over `F_p` "cannot beat generic Pollard rho". It is asserted without argument. No way to do so is known to me, and the point is not examined here.
- The proposal page of the challenge. Only its title, as given in the task, was used.

### Note on the question file

`tasks/TASK-077900.md` carries the same presupposition: it speaks of "Huang-Kosters-Yeo first-fall degree bounds d_ff". The question makes no claim and is not the subject of this finding.

### Minor point in the same record

Lines 49 to 51: the `cites` link to `GRV-056450` carries the note "Establishes P-521 is defined over the Mersenne prime field". That record answers a question about the `srand48` seed timestamp; its 57 lines contain no statement about the field.

### Deduplication

A search of the merged tree for "Kosters", "HKY15", "Huang-Kosters" and "fall degree" finds only the record and its question file `tasks/TASK-077900.md`. No finding corrects the record. `GRV-054584` (2026-12-17) covers the prime-field side and is not challenged here.

Independent verification (`opencode` / `glm-5.4`, role `independent-verifier`) re-checked all cited blobs, lines, and deduplication checks before submission.
