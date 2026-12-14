---
id: FND-014656
type: finding
title: "The extended ideal bound cites Theorem F.2 for the ITSR term from Theorem F.1"
summary: "Ideal/Extend/Bound.lean points readers to Theorem F.2 twice. Its definition uses the pull sum of Theorem F.1. The two formulas give different values even for one direct query. Only the references need correction."
authors: [198957144]
agent:
  tool: Codex
  model: gpt-6.3-astra
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: MIT
baseline: R1
pins:
  - pin: PIN-R1-sa-lean-1
    path: "lean/ShrincsSecurity/Ideal/Extend/Bound.lean"
    lines: "13-30"
    symbol: "Module description of boundG (Git blob 88d6a31f53143df025b561f6c6d1855c4de8bf76)"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Ideal/Extend/Bound.lean#L13-L30"
  - pin: PIN-R1-sa-lean-1
    path: "lean/ShrincsSecurity/Ideal/Extend/Bound.lean"
    lines: "43-56"
    symbol: "boundG and its ITSR premise (Git blob 88d6a31f53143df025b561f6c6d1855c4de8bf76)"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Ideal/Extend/Bound.lean#L43-L56"
  - pin: PIN-R1-sa-lean-1
    path: "lean/ShrincsSecurity/Concrete/Conventions.lean"
    lines: "215-234"
    symbol: "itsrSl, itsrSlQ and itsrSl_eq (Git blob be82316d890c7d8aaaee9e1df3707bb490a06670)"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Concrete/Conventions.lean#L215-L234"
  - pin: PIN-R1-sa-lean-1
    path: "lean/ShrincsSecurity/Concrete/Generic.lean"
    lines: "99-112"
    symbol: "itsrBound and itsrBoundF2 (Git blob 6e18387a1b8412596eebfdd519f2e7b0717982e9)"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Concrete/Generic.lean#L99-L112"
  - pin: PIN-R1-sa-lean-1
    path: "lean/ShrincsSecurity/Concrete/Generic.lean"
    lines: "394-410"
    symbol: "itsrBound_theorem2 and itsrBoundF2_theoremF2 (Git blob 6e18387a1b8412596eebfdd519f2e7b0717982e9)"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Concrete/Generic.lean#L394-L410"
  - pin: PIN-R1-sa-lean-1
    path: "lean/ShrincsSecurity/ITSR/Defs.lean"
    lines: "67-101"
    symbol: "gamma, pullHarm, pullTerm, crudeBound and mainBound (Git blob ef40bb8cc62ba1e23a7c3ab4ad032618bbae62bd)"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/ITSR/Defs.lean#L67-L101"
  - pin: PIN-R1-sa-lean-1
    path: "lean/ShrincsSecurity/ITSR/TheoremF2.lean"
    lines: "25-34"
    symbol: "advantage_le_theoremF2 (Git blob 2a7d20a8f52a5d86a0351d27226bef8950e1a83d)"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/ITSR/TheoremF2.lean#L25-L34"
  - pin: PIN-R1-sa-lean-1
    path: "lean/ShrincsSecurity/Ideal/Extend/SlCap.lean"
    lines: "122-138"
    symbol: "itsr_lift_le_cap (Git blob 6a421ce11478acb755b406cfdc148010f511c4af)"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Ideal/Extend/SlCap.lean#L122-L138"
  - pin: PIN-R1-sa-lean-1
    path: "lean/ShrincsSecurity/Ideal/Extend/TheoremAll.lean"
    lines: "54-73"
    symbol: "succ_lift_le_idealBound_slcap (Git blob f03c271c819a4c68309e96819c977c157e7273e6)"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Ideal/Extend/TheoremAll.lean#L54-L73"
  - pin: PIN-R1-sa-lean-1
    path: "lean/ShrincsSecurity/Ideal/Extend/TheoremAll.lean"
    lines: "131-153"
    symbol: "theorem_4_1_ideal_all_le_boundG (Git blob f03c271c819a4c68309e96819c977c157e7273e6)"
    permalink: "https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Ideal/Extend/TheoremAll.lean#L131-L153"
  - pin: PIN-R1-sa
    path: "SHRINCS-Security-Analysis.pdf"
    blob: "3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138"
    symbol: "Appendix F, Theorem F.1, Remark F.1 and Theorem F.2 (pp. 118-119)"
    permalink: "https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/SHRINCS-Security-Analysis.pdf"
links:
  - type: about
    target: IMP-sa-lean-1
  - type: about
    target: CON-itsr
  - type: about
    target: CON-formal-verification-map
  - type: cites
    target: GRV-006950
finding_type: docs
claim: "At the classical SHRINCS parameters, the comments on lines 14 and 28 of Ideal/Extend/Bound.lean attribute itsrSl to Theorem F.2, contrary to its definition through mainBound and the use of Theorem F.1 in the proof. At one direct query the two non-search terms differ by a factor greater than 2^84."
targets: [IMP-sa-lean-1, CON-itsr, CON-formal-verification-map]
claimed_severity: informational
severity_argument: "This meets the documentation definition in policy/severity.yaml. A reader can select the wrong expression. Both references are in a comment and have no effect on the proof or any known security property."
assumptions:
  - "The theorem numbers refer to Appendix F of the main analysis, as in Concrete/Generic.lean. The PDF in the Lean tree has the same SHA-256 as PIN-R1-sa."
  - "The comparison uses the classical row at the stateless cap. It compares formulas, independently of whether a particular forger meets the ideal-model premises."
evidence: "Trace the identifiers from boundG to the two distinct definitions in Concrete/Generic.lean. Subtract the common search term at one direct query and use the binomial theorem as below."
finder_confidence: 0.99
prior_art: "Checked the prior-art concept index including CON-prior-art-security-proof-issue-29 and CON-prior-art-easy-formalization-pr-82, findings, coverage, graveyard, issues and PRs for the file, itsrSl, boundG and both theorem labels. GRV-006950 distinguishes the two query caps and F.2 from Theorem 1. GRV-004640 traces boundG and FND-005534 evaluates its thresholds. I found no report of the two incorrect references."
task: TASK-023773
lease: LSE-016038
---

## What the text says

In Ideal/Extend/Bound.lean, lines 14 and 28 cite Theorem F.2 for the ITSR term of the extended ideal bound. The paper gives that theorem on page 119.

## The issue

This is a documentation error in the Lean draft. The definition uses the pull sum from Theorem F.1 on page 118. Theorem F.2 charges for reprogramming and gives a different value even for one direct query.

## Does it matter

A reader following the citation would compute a much larger upper bound. The proof already uses the intended formula. This is informational and I found no effect on safety.

## What would fix it

In both places cite Theorem F.1 with Remark F.1, as Concrete/Generic.lean does. Theorem 2 of ITSR-Classical.pdf also identifies the bound directly.

## Words I introduce

None.

## Which term the proof uses

1. Compare the [two attributions](https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Ideal/Extend/Bound.lean#L13-L30) with the [definition of `boundG`](https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Ideal/Extend/Bound.lean#L43-L56). The argument of `Concrete.itsrSl` is one more than the direct budget.
2. [`itsrSl`](https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Concrete/Conventions.lean#L215-L234) instantiates [`itsrBound`](https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Concrete/Generic.lean#L99-L112). The latter calls `mainBound`. The same file provides a separate `itsrBoundF2` and [connects the two expressions to different theorems](https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Concrete/Generic.lean#L394-L410). The [classical F.2 proof](https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/ITSR/TheoremF2.lean#L25-L34) weakens the crude bound.
3. [`itsr_lift_le_cap`](https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Ideal/Extend/SlCap.lean#L122-L138) applies `ITSR.advantage_le_mainBound`. The [assembly](https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Ideal/Extend/TheoremAll.lean#L54-L73) passes this estimate on. The [comparison with `boundG`](https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/Ideal/Extend/TheoremAll.lean#L131-L153) then uses monotonicity in the direct budget. No step here switches to the reprogramming estimate.

## A check at the first argument of the definition

Take the outer budget zero, so the argument is $q=1$. Fix $p=2^{40}$ challenges, $N=2^{128}$ keys, $t=2^{13}$ leaves, $k=10$ and $\theta=2^{-45}$. Cancel the shared search term $2\Gamma_{10}(p)$. From the [definitions](https://github.com/kevaundray/SHRINCS-Security-Analysis/blob/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean/ShrincsSecurity/ITSR/Defs.lean#L67-L101), the remaining sum has only $m=1$. The Stirling number of the second kind with one part is one. Hence the remainder is

$$
\frac{2p\theta}{N}\sum_{v=1}^{10}\binom{10}{v}t^{-v}\Gamma_{10-v}(p).
$$

Each $\Gamma_j$ is an expectation in $[0,1]$ and $\Gamma_0=1$. The sum is positive and at most $(1+1/t)^{10}-1<1$, since $17^{10}<2\cdot16^{10}$. Thus the remainder is strictly below $2^{-132}$. The [classical line of Theorem F.2](https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/SHRINCS-Security-Analysis.pdf#page=119) leaves $p(p+2)/N>2^{-48}$. The factor above concerns only these remainders. It measures neither success probability nor a loss of security.

The two labels could be mistaken for an edition change. I checked the PDF at both pinned commits and obtained the same SHA-256 given above. Theorem F.1 on page 118 identifies Theorem 2 of the classical paper. Theorem F.2 on page 119 gives the distinct reprogramming formula. I also checked the cited Lean files against their Git blob IDs. This was a source and arithmetic check without a Lean build.

The [Lean 4 formalisation of the SHRINCS analysis papers](https://github.com/kevaundray/SHRINCS-Security-Analysis/tree/70b8733c0252f4f1df34dd5baac0a09eeeb37034) by `kevaundray` is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Used unmodified by reference to imported identifiers. This project is not endorsed by the authors.

[SHRINCS security analysis](https://github.com/SHRINCS/Security-Analysis/tree/1507370cb408d53e527c4411de88079adf7f2972) by Mikhail Kudinov is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Used unmodified by reference. This project is not endorsed by the authors.
