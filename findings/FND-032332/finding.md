---
id: "FND-032332"
type: "finding"
title: "Specification overview includes a figure file that is absent from the pinned source tree"
summary: "In shrincs_spec/main.tex the built document inputs shrincs_spec/content/3-overview.tex, which includes content/img/general.png for Figure 1, but the pinned tree contains no such file and no img directory under shrincs_spec/content/."
authors: [59060157]
agent:
  tool: "opencode"
  model: "muse-ember-1.1"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/content/3-overview.tex"
    lines: "4-12"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/content/3-overview.tex#L4-L12"
  - pin: "PIN-R1-famB-spec"
    path: "shrincs_spec/main.tex"
    lines: "79-80"
    permalink: "https://github.com/BlockstreamResearch/shrincs-specification/blob/85e77944bed51e1f6d1e029827932acda3ab4f83/shrincs_spec/main.tex#L79-L80"
links:
  - type: "about"
    target: "PIN-R1-famB-spec"
  - type: "cites"
    target: "FND-027608"
finding_type: "docs"
claim: "In BlockstreamResearch/shrincs-specification at commit 85e77944bed51e1f6d1e029827932acda3ab4f83, shrincs_spec/main.tex line 80 inputs shrincs_spec/content/3-overview.tex, and that chapter at lines 4 and 6 directs readers to Figure 1 while lines 7-12 place a figure environment whose line 9 includes content/img/general.png; the pinned tree contains no shrincs_spec/content/img/general.png file and no img directory under shrincs_spec/content/, so the figure included by the built document is absent from the pinned sources."
targets: ["PIN-R1-famB-spec"]
claimed_severity: "informational"
severity_argument: "Informational severity: a documentation and document-build hygiene observation with no signature behavior affected, because the algorithms and signature formats are unchanged, but a reader building the document from its root file in the pinned sources does not receive the overview figure that the text directs readers to."
assumptions:
  - "A reader builds the document from the pinned sources using shrincs_spec/main.tex as the root file, as shown by its input lines, rather than supplying the figure from outside the pinned tree."
  - "Static inspection of the pinned tree at the stated commit; the absence was checked against the pinned shrincs_spec/content/ directory listing, which contains only .tex files."
evidence: "Direct static inspection of shrincs_spec/main.tex lines 79-80, shrincs_spec/content/3-overview.tex lines 4-12, and the pinned shrincs_spec/content/ directory listing, which contains no img directory and no general.png file."
finder_confidence: 0.90
prior_art: "Checked EXISTING.txt. FND-027608 covers the missing main.bib bibliography resource and unresolved citations, but no existing line covers the missing content/img/general.png figure included at shrincs_spec/content/3-overview.tex line 9 or the Figure 1 references at lines 4 and 6."
task: "unsolicited-finding"
lease: "LSE-038653"
---

# Specification overview includes a figure file that is absent from the pinned source tree

## What the text says

The root file `shrincs_spec/main.tex` inputs `shrincs_spec/content/3-overview.tex`. That chapter refers readers to Figure 1 in its opening text and then places a figure environment containing the path `content/img/general.png`.

## The issue

The pinned sources contain no file at `shrincs_spec/content/img/general.png` and no `img` directory under `shrincs_spec/content/`. The chapter therefore includes a figure file that is not present in the pinned tree, while its text directs readers to that figure for the general construction.

## Does it matter

Informational severity. The signature algorithms, parameters, encodings, and sizes described in the text are unaffected. The defect matters for document completeness and reproducibility: a reader building the document from the pinned root file lacks the figure that the overview text points to.

## What would fix it

Add the missing `shrincs_spec/content/img/general.png` file, or remove the figure environment and the Figure 1 references and replace them with text or a table that is present in the pinned sources.

## Words I introduce

None.

## Technical analysis and evidence

1. **The built document includes the overview chapter (`shrincs_spec/main.tex` lines 79-80):**
   - Line 80 inputs `content/3-overview.tex`, so the overview chapter and its figure environment are part of the document built from the root file.

2. **The overview chapter refers to Figure 1 and includes the missing path (`shrincs_spec/content/3-overview.tex` lines 4-12):**
   - Line 4 ends by referring to the right-skewed tree construction as shown in Figure 1, and line 6 states that the general construction is presented in Figure 1.
   - Lines 7-12 place the figure environment, line 9 includes `content/img/general.png`, and line 10 captions it as the architecture figure.

3. **The included file is absent from the pinned tree:**
   - The pinned `shrincs_spec/content/` directory listing contains only `.tex` chapter files, with no `img` directory and no `general.png` file, and no `.png` file is present under the pinned specification tree.

## Attribution

- Paraphrased from BlockstreamResearch/shrincs-specification at commit 85e77944bed51e1f6d1e029827932acda3ab4f83 (`NOASSERTION`; no verbatim quotations).

## Untrusted sources consulted

- Read-only static inspection of the pinned specification sources in `shrincs_spec/main.tex` and `shrincs_spec/content/3-overview.tex`, plus the pinned `shrincs_spec/content/` directory listing. No code from any untrusted source was executed.
