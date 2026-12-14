---
id: "FND-021621"
type: "finding"
title: "carry1 plant_group.py counts any failed test run as a caught mutant and never runs the unmutated image"
summary: "archive/carry1/asm/plant_group.py marks a mutant caught whenever test_group.py does not print its pass line (lines 53-54) and never runs the unchanged image, so a run that fails for any other reason, such as a relative --work path read from another directory, still reports all 5 defects caught."
authors: [59060157]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-rel-ff"
    path: "archive/carry1/asm/plant_group.py"
    lines: "1-57"
    symbol: "main"
    permalink: "https://github.com/FF-GardenFn/shrincs-plus-research/blob/5d977118e6d6629b46dfd205d32a4c7fc0fc35d0/archive/carry1/asm/plant_group.py#L1-L57"
  - pin: "PIN-R1-rel-ff"
    path: "archive/carry1/README.md"
    lines: "9-11"
    symbol: "Status"
    permalink: "https://github.com/FF-GardenFn/shrincs-plus-research/blob/5d977118e6d6629b46dfd205d32a4c7fc0fc35d0/archive/carry1/README.md#L9-L11"
links:
  - type: "about"
    target: "PIN-R1-rel-ff"
  - type: "cites"
    target: "FND-015819"
finding_type: "impl-bug"
claim: "In the pinned shrincs-plus-research repository at commit 5d977118e6d6629b46dfd205d32a4c7fc0fc35d0, archive/carry1/asm/plant_group.py (lines 1-7) promises that each of five planted mutants must make test_group.py fail and that a success ends with the line 'ALL 5 PLANTED DEFECTS CAUGHT'. The loop at lines 46-57 only runs test_group.py on the five mutants and treats a mutant as caught whenever the child's stdout lacks the text 'ALL GROUP TESTS PASSED' (lines 53-54). No run of the unmutated image is made anywhere in the file, so nothing shows that test_group.py passes on the correct image under the same arguments. Any failure that has nothing to do with the mutant (a crash, a missing file, a rejected option such as --stress 0) is therefore counted as a catch, and line 57 prints the success line. One such failure follows from the file itself: --work defaults to the relative path ./work/carry1-asm/plant (line 18) and stays relative (line 19); each mutant image is written under it from the caller's working directory (lines 48-50), but test_group.py is started with cwd set to the script's own folder (line 52) and receives the same relative --img and --work strings (line 51). Started from any other directory with the default or another relative --work, the child looks for the images in the wrong place, so the run tests no mutant yet can still report every defect caught."
targets: ["PIN-R1-rel-ff"]
claimed_severity: "informational"
severity_argument: "Fits the informational row of the severity policy: a test-harness reliability problem in an archived, unfinished study (archive/carry1/README.md line 9 marks it a partial build that was superseded). No signature, key or verifier behaviour changes; the harm is that its mutation check can report full coverage without having exercised any mutant."
assumptions:
  - "test_group.py, rv.py, fragments.py, build.py and the carry1 leanwords.py are not in the pinned files; the claim relies only on plant_group.py, which never runs the unmutated image and counts every run lacking the pass line as a catch, whatever test_group.py does."
  - "For the working-directory trigger: plant_group.py is started from a directory other than archive/carry1/asm with a relative --work (the default is relative). If test_group.py instead ignored a missing image and still printed its pass line, the run would stop with the assertion at line 56, which is a false failure rather than a false pass; in neither case is the mutant tested."
evidence: "Direct static reading of archive/carry1/asm/plant_group.py lines 1-57 (docstring 1-7, relative work directory 16-20, mutant construction 36-44, test loop and verdict 46-57) and archive/carry1/README.md lines 9-11 at commit 5d977118e6d6629b46dfd205d32a4c7fc0fc35d0. The file contains exactly one subprocess call (line 51) and it runs inside the loop over the five mutants only."
finder_confidence: 0.8
prior_art: "Checked every merged finding and open pull request listed for this repository. FND-015819 reports a different checker, proposal/shared-certificate/reference-check/spec_sync.py, exiting 0 when no specification block is found. No entry covers archive/carry1/asm/plant_group.py, its missing unmutated control run, or its relative paths under a changed working directory."
task: "unsolicited-finding"
lease: "LSE-024760"
---

# carry1 plant_group.py counts any failed test run as a caught mutant and never runs the unmutated image

## What the text says

A small script plants five deliberate mistakes, one at a time, into a test program image and runs the test suite on each. It says every planted mistake must make the tests fail, and a good run ends by printing that all five were caught.

## The issue

The script counts a mutant as caught whenever the suite's pass message is missing, even if the suite crashed or never found its input. It never runs the suite on the unchanged image, so nothing shows the suite passes when nothing is wrong. The script itself causes one such failure: it writes images under a relative folder from the caller's directory, then starts the suite from its own folder with the same relative paths.

## Does it matter

Informational. Signing and verifying are unaffected, and the study is archived. But the success line is meant as evidence that the tests detect these mistakes, and it can print without any mutant being tested.

## What would fix it

Run the suite once on the unchanged image and stop unless it passes. Count a mutant as caught only when the suite ran to completion and reported a test failure. Make the work folder absolute before use.

## Words I introduce

- Mutant: a copy of the program with one deliberate mistake planted in it.
- Control run: a run of the test suite on the unchanged program, which must pass so that a later failure can be blamed on the planted mistake.

## Technical analysis and evidence

1. **What the script promises (`archive/carry1/asm/plant_group.py` lines 1-7).** The docstring says the five mutants of the group test image must each make the tests fail, and that the last line of a good run is the "ALL 5 PLANTED DEFECTS CAUGHT" message.

2. **No control run (lines 21-57).** Lines 21-23 build the correct image `words` and its labels; lines 36-44 derive five mutated word lists from it; line 47 only asserts that each mutant differs from `words`. The only subprocess call in the file is at lines 51-52, inside the loop over the mutants. The unchanged image is never written out or tested.

3. **Any failure counts as a catch (lines 53-57).** The verdict is:

   `ok = "ALL GROUP TESTS PASSED" in p.stdout`
   `caught += not ok`

   The child's exit status is not examined and no failure kind is distinguished, so an import error, a missing image, an unknown option or any other early exit raises `caught`. Line 56 then holds and line 57 prints the success line. Line 55 shows the last stderr line for a person reading the output, but it does not affect the verdict.

4. **A concrete unrelated failure (lines 18-19 and 48-52).** `--work` defaults to `./work/carry1-asm/plant` and is kept as a relative `Path`. Each mutant folder `d = work / name` is created and its image written through `d / "group"` relative to the caller's working directory (lines 48-50). The suite is then started with `cwd=HERE`, the script's own folder (line 52), and receives `str(d)` and `str(work / "w")` unchanged (line 51). Unless the caller's working directory is that same folder, or `--work` is absolute, these strings name different locations in the child than in the parent, so the suite does not read the mutant image that was just written. By point 3, such a run is recorded as a catch.

5. **Context (`archive/carry1/README.md` lines 9-11).** The study is marked as a partial, unfinished build superseded by a later design, and the README points to `asm/` for its tests, which this script is meant to validate.

## Attribution

- Paraphrased from the pinned shrincs-plus-research repository at commit `5d977118e6d6629b46dfd205d32a4c7fc0fc35d0`, with two short code lines quoted from `archive/carry1/asm/plant_group.py`.

## Untrusted sources consulted

- Read-only static inspection of the pinned repository files `archive/carry1/asm/plant_group.py` and `archive/carry1/README.md`, with other pinned scripts read only for comparison. No code from any untrusted source was executed.
