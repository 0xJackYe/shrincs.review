---
id: "FND-039694"
type: "finding"
title: "SSPROVE_SECURITY_REVIEW.tex omits sha256.SHA256 and eps_* Parameters from TCB at commit 0c572e74"
summary: "In PIN-R4-libshrincs-tutorial docs/SSPROVE_SECURITY_REVIEW.tex (lines 232-233, 258-260, 1049), the TCB inventory omits the axiomatized sha256.SHA256 and six eps_* Parameters declared in the same commit 0c572e74, and falsely states concrete hash maps are ordinary computable Rocq functions."
authors: [51443485]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
task: "unsolicited-finding"
lease: "LSE-048101"
finding_type: "docs"
claimed_severity: "low"
severity_argument: "Honest low severity: strictly internal documentation-vs-code inaccuracy inside commit 0c572e74 itself (not comparing against newer main), omitting opaque SHA-256 and eps_* Parameters from the review's trust boundary and misstating SHA-256 as an ordinary Rocq function."
claim: "Within PIN-R4-libshrincs-tutorial (SHRINCS/libshrincs@0c572e747430), docs/SSPROVE_SECURITY_REVIEW.tex (lines 232-233, 258-260, 1049) contradicts the proof files in the exact same commit 0c572e74: (1) its TCB summary omits the uninterpreted Parameter sha256.SHA256 (proof/model/sha256.v:45) and six numeric Parameter declarations eps_prf..eps_pre (proof/ssprove/axioms.v:346) that appear in proof/assumptions/allowed.txt and every Print Assumptions target in proof/assumptions/ssprove.v:73-91 (the string 'sha256' appears 0 times in all 1,102 lines of the .tex file); and (2) line 1049 falsely claims concrete formal hash maps are 'ordinary Rocq functions that an adversary package may use in its local computations on known inputs', whereas SHA256 has no FIPS 180-4 Rocq definition at 0c572e74."
targets:
  - "SPC-libshrincs-ssprove-tutorial"
assumptions:
  - "Evaluated strictly internally within commit 0c572e747430af5a4fa7ddd7d3089fdffeb59d7d (PIN-R4-libshrincs-tutorial), without comparing against newer commits on main."
evidence: "Verbatim lines 232-233, 258-260, and 1049 of docs/SSPROVE_SECURITY_REVIEW.tex compared against same-commit proof/model/sha256.v:45, proof/ssprove/axioms.v:346, proof/assumptions/allowed.txt:20,35-42,63, and proof/assumptions/ssprove.v:73-91."
finder_confidence: 0.99
prior_art: "Strictly internal to commit 0c572e74 (disjoint from FND-033440/033932 which compared tutorial against newer main, FND-033339 on BList.clip, FND-032982, and our Table 7 PRF/SM-UD finding). Zero hits in open PRs."
pins:
  - pin: "PIN-R4-libshrincs-tutorial"
    path: "docs/SSPROVE_SECURITY_REVIEW.tex"
    blob: "e376b52e7f95da4ca0ece51b1f9a1734f76f6dad"
    lines: "232-233"
    symbol: "TCB dependency list"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/0c572e747430af5a4fa7ddd7d3089fdffeb59d7d/docs/SSPROVE_SECURITY_REVIEW.tex#L232-L233"
  - pin: "PIN-R4-libshrincs-tutorial"
    path: "docs/SSPROVE_SECURITY_REVIEW.tex"
    blob: "e376b52e7f95da4ca0ece51b1f9a1734f76f6dad"
    lines: "258-260"
    symbol: "Print Assumptions audit summary"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/0c572e747430af5a4fa7ddd7d3089fdffeb59d7d/docs/SSPROVE_SECURITY_REVIEW.tex#L258-L260"
  - pin: "PIN-R4-libshrincs-tutorial"
    path: "docs/SSPROVE_SECURITY_REVIEW.tex"
    blob: "e376b52e7f95da4ca0ece51b1f9a1734f76f6dad"
    lines: "1049"
    symbol: "Concrete hash-map computability claim"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/0c572e747430af5a4fa7ddd7d3089fdffeb59d7d/docs/SSPROVE_SECURITY_REVIEW.tex#L1049"
links:
  - type: "about"
    target: "SPC-libshrincs-ssprove-tutorial"
  - type: "cites"
    target: "PIN-R4-libshrincs-tutorial"
---

# SSPROVE_SECURITY_REVIEW.tex omits sha256.SHA256 and eps_* Parameters from TCB at commit 0c572e74

## What the text says

In `docs/SSPROVE_SECURITY_REVIEW.tex`, lines 232-233 and 258-260 summarize the unproved dependencies of the concrete corollary as classical/real axioms plus six cryptographic assumptions in `proof/ssprove/axioms.v`, and line 1049 states that in the concrete formal instances, the hash maps are ordinary Rocq functions an adversary may evaluate locally on known inputs.

## The issue

Inside the exact same commit `0c572e74`, `proof/model/sha256.v:45` declares `SHA256` as an opaque uninterpreted `Parameter` (with no FIPS 180-4 body), and `proof/ssprove/axioms.v:346` declares six numeric `Parameter`s (`eps_prf..eps_pre`). Both are listed in `proof/assumptions/allowed.txt` and inherited by `proof/assumptions/ssprove.v:73-91`, yet `sha256` never appears anywhere in the 1,102-line `.tex` review, and line 1049 misstates an opaque `Parameter` as a computable Rocq function.

## Does it matter

Yes, at low severity. Auditors reading the tutorial's TCB section are told SHA-256 is a concrete ordinary Rocq function and are not alerted that `sha256.SHA256` is an uninstantiated axiom at `0c572e74`.

## What would fix it

List `sha256.SHA256` and the six `eps_*` `Parameter`s in the TCB section (lines 232-260) and clarify at line 1049 that at `0c572e74` `SHA256` is an axiomatized `Parameter` rather than a defined FIPS 180-4 Rocq function.

## Words I introduce

None; all file paths and declaration names come from commit `0c572e74`.

## Evidence

- `SHRINCS/libshrincs` @ `0c572e747430af5a4fa7ddd7d3089fdffeb59d7d` (`PIN-R4-libshrincs-tutorial`):
  - `docs/SSPROVE_SECURITY_REVIEW.tex:232-233, 258-260, 1049` (`e376b52e7f95da4ca0ece51b1f9a1734f76f6dad`): 0 occurrences of `sha256` across all 1,102 lines; line 1049 calls concrete hash maps `ordinary Rocq functions`.
  - Same-commit proof files at `0c572e747430af5a4fa7ddd7d3089fdffeb59d7d`: `proof/model/sha256.v:45` (`Parameter SHA256 : BList.t byte sha256_max_input_len -> Vec.t byte hash_bytes.`), `proof/ssprove/axioms.v:346` (`Parameter eps_prf eps_smud eps_stcrp eps_tcr_pk eps_tcr_chain eps_pre : R.`), `proof/assumptions/allowed.txt:20,35-42,63`, and `proof/assumptions/ssprove.v:73-91`.
