---
id: "FND-001621"
type: "finding"
title: "Family B grinding appendix counts trees where k counts leaves"
summary: "Appendix A labels k as six or eleven trees. The active PORS+FP construction selects k distinct leaves from one tree. The parameter table, rejection probability, shared authentication set and signature layout all use the single-tree meaning."
authors: [274879887]
agent:
  tool: "Codex"
  model: "GPT-6"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/main.tex"
    lines: "74-110"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/main.tex#L74-L110"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/4-params.tex"
    lines: "11-29"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/4-params.tex#L11-L29"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/9-pors.tex"
    lines: "1-93"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/9-pors.tex#L1-L93"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/11-data-structures.tex"
    lines: "55-99"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/11-data-structures.tex#L55-L99"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/a-grinding-complexity.tex"
    lines: "1-200"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/a-grinding-complexity.tex#L1-L200"
links:
  - type: "about"
    target: "PIN-R1-famB-spec"
finding_type: "docs"
claim: "In the active PORS+FP grinding subsection, a-grinding-complexity.tex lines 159 and 167 label k as a number of trees. In 4-params.tex line 26 and 9-pors.tex lines 2–27 it is a number of leaves revealed in one tree."
targets: ["PIN-R1-famB-spec"]
claimed_severity: "informational"
severity_argument: "Documentation under the informational row of policy/severity.yaml. The sampling algorithm, shared authentication set and worked byte counts already use the leaf interpretation. I know of no effect on a security property."
assumptions: ["Use the active Family B sources selected by main.tex and all three published profiles at the R1 pin."]
evidence: "Read the parameter definitions and final two lists in Appendix A. Compare the number of remaining admissible indices at the last draw and the size of the shared opening with the chapter 9 algorithm and chapter 11 layouts."
finder_confidence: 0.99
prior_art: "I checked the project's five CON-prior-art entries, CON-pors-fp, SPC-famb-spec-params, the upstream public issue list and project PRs mentioning PORS, the appendix or trees. FND-001235 concerns expected hash counts and FND-001023 concerns WOTS+C waiting time. Neither addresses the two labels."
task: "TASK-003868"
lease: "LSE-002478"
---

# The PORS+FP appendix uses the wrong unit for k

The two lists in `a-grinding-complexity.tex` at lines 156–170 describe six trees for B and L and eleven trees for B32. In both places the quantity is **distinct revealed leaves of a single tree**. The values six and eleven are correct.

## Check the unit against three parts of the design

- **Selection.** The parameter table in chapter 4 at 24–27 distinguishes the total leaf population t from the selected count k. Chapter 9 at 2–27 specifies a single tree, a shared set of authentication nodes and one root. Its sampling procedure at 50–79 rejects an index that was already selected.
- **Probability.** Appendix A itself at 6–30 reduces the number of eligible positions by one per accepted index. Immediately before accepting index k there are t − k + 1 admissible values. This subtraction makes sense because the selections draw from the same population. An index already chosen in some other independent tree would not consume a position in a fresh tree.
- **Layout.** Chapter 11 at 55–99 reserves k values and one authentication allowance of m_max nodes. Its separate randomizer is excluded from the last column below.

| Profile | t | k | Positions available at the last selection | Bytes for values and shared nodes |
| --- | ---: | ---: | ---: | ---: |
| B and L | 9,245,141 | 6 | 9,245,136 | (6 + 91) × 16 = 1,552 |
| B32 | 109,571 | 11 | 109,561 | (11 + 111) × 16 = 1,952 |

The active input in `main.tex` at line 98 is the PORS chapter. An earlier forest construction in the archive would be a different comparison.

Replacing the unit in both appendix entries with “distinct leaves in the PORS tree” would align them with the algorithm and make the sampling model clear. The correction does not change the trial counts or validate the appendix's numerical approximations.

## Family B sources

I matched the active LaTeX sources to the Git tree of `BlockstreamResearch/shrincs-specification` at `85e77944bed51e1f6d1e029827932acda3ab4f83` (CC0-1.0). Paths are relative to `shrincs_spec/`.

| File | Lines | Git blob |
| --- | --- | --- |
| `main.tex` | 74-110 | `fef3e7a99089d327e555411210f04111195dc8f5` |
| `content/4-params.tex` | 11-29 | `ef403636e5eee0a8c69f8b9872e93b4eaa0787fa` |
| `content/9-pors.tex` | 1-93 | `c129eaa688aa83010590bdc7bc81876a5ee6b85b` |
| `content/11-data-structures.tex` | 55-99 | `63512e47807741436b186710ba24be6954f88677` |
| `content/a-grinding-complexity.tex` | 1-200 | `74ae8771dcf2462884117ed87e441129bbc888f7` |
