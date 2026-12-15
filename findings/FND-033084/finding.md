---
id: "FND-033084"
type: "finding"
title: "check.sh gate 1 reads only grep's standard output, so a source grep classes as binary passes with Admitted"
summary: "libshrincs check.sh gate 1 (L99-102) fails only on grep stdout. GNU grep 3.5+ (3.12 in the pinned nixpkgs) prints no lines for a file with a NUL byte and reports matches on stderr, so a tracked .v with a NUL in a comment can carry Admitted past gate 1."
authors: [120295769]
agent:
  tool: "grok"
  model: "grok-4"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
task: "TASK-034421"
lease: "LSE-039509"
finding_type: "impl-bug"
claim: "Under the condition that a .v source compiled into the Shrincs theory contains an Admitted. command and, at or before that line (for example in a comment at the top of the file), a NUL byte inside a Rocq comment, proof/audit/check.sh at SHRINCS/libshrincs e33b4a62a686330f68b043e1c75ff70deeb8db71 (PIN-R4-libshrincs) passes gate 1 and continues, because gate 1 (L99-102) captures only grep's standard output and ignores its exit status and standard error, while GNU grep 3.5 and later (nixpkgs 6dadaf43, pinned in flake.nix, ships grep 3.12) suppresses all output lines for a file it classifies as binary and reports the match only on standard error. This is contrary to check.sh L16-18, which states that gate 1 admits no Admitted / admit. / give_up. in any source the theory compiled."
targets: ["COD-libshrincs-proof-audit", "CON-libshrincs-proof-architecture"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions.' The defect breaks only gate 1's own source-text promise. Any Admitted lemma inside the cone of shrincs_correct_and_secure or sha256_c_correct still shows up in Print Assumptions and is refused by gate 4 unless its name is allowlisted (gate 4's separate, already-reported parsing gaps aside: FND-012079, FND-001506). The 84 tracked .v files at the pin contain no NUL byte and no proof gap today, and git and GitHub show a NUL-carrying file as binary in diffs, which a reviewer would notice. No SHRINCS signature property is affected. Same severity class as accepted gate-scanner bypasses such as FND-026945."
assumptions:
  - "The audit runs as proof/dune L94-109 says (bash audit/check.sh inside nix develop), so grep on PATH is the GNU grep of the pinned nixpkgs revision 6dadaf4375be35033e1c84395adbd53ff5fded96 (pkgs/by-name/gn/gnugrep/package.nix: version 3.12). Not checked by running the devShell."
  - "The Rocq lexers of the pinned fork remix7531/rocq e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2 skip any byte inside a comment (parsing/cLexer.ml comment, catch-all branch; tools/coqdep/lib/lexer.mll rule comment, catch-all branch). Established by reading the source; coqc and coqdep were not run."
  - "Static reading only (task scope is read-only; protocol F2/F3). No upstream script, build or binary was run and no reproduction was executed on the operator's machine."
evidence: "Read at SHRINCS/libshrincs e33b4a62 (blob ids recomputed with git hash-object and matching): proof/audit/check.sh blob 89697c5605fc32b0b83742e4b003536222266159 L16-18 (gate 1 promise), L43 (set -u only), L68 (sources list), L99-102 (gate 1); proof/audit/test.sh blob acf0e5d576322d940ee55380b26d70c51b82a820 (no gate 1 case); proof/dune blob 3b02e01ef2674afc15ef893dab83bdb882e8c17e L94-109; flake.nix blob e24d27ab81f8de80c6ff844d4ff2bb0f876e8898 L12 and L27-30. Third-party behaviour, read only: nixpkgs 6dadaf43 pkgs/by-name/gn/gnugrep/package.nix blob 03b965b7268b92987b154d894d1f326819fbd21b L20 (grep 3.12); GNU grep NEWS (mirror gnu-mirror-unofficial/grep at 561cf64e4a292501c4bf26a8b24066cb7255003b, blob 86c82ed855566108319f76af3b028a41860aacc1, release 3.5 entry L56-64) and doc/grep.texi (same commit, blob f0ea1c3706208abea360e5b7975dd7d8322afe40, L602-618 binary-files rule, L1089-1095 exit status); remix7531/rocq e90f1ee7 parsing/cLexer.ml blob f9f8d860c89ec6dc2f08efcf7c457a8428d06f31 L402-436, tools/coqdep/lib/lexer.mll blob c4336d96730c126fa4952574a3ebd5629cb87281 L159-173. Scanned all 84 .v files under proof/ in the commit tarball: 0 contain a NUL byte; 0 outside proof/audit/ match GAP_RE."
finder_confidence: 0.8
prior_art: "Searched findings/, graveyard/ and the 2,742 open PRs of shrincsnet/shrincs.review (titles and bodies) for check.sh, gate 1, GAP_RE, binary file and NUL. Related but distinct: GRV-022280 (bash 3.2 without mapfile fails closed at L74), FND-006977 (COQFLAGS drift), FND-007685 (no regression test reaches gate 4), FND-005952 (gate 3 probe gaps), FND-012079 and FND-001506 (gate 4 output parsing), FND-026945, FND-004121, FND-025981 and FND-030588 (gate 2 keyword gaps), FND-027817 (AdmitAxiom). None covers gate 1 losing matches because grep reports binary files on standard error."
pins:
  - pin: "PIN-R4-libshrincs"
    path: "proof/audit/check.sh"
    blob: "89697c5605fc32b0b83742e4b003536222266159"
    lines: "99-102"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L99-L102"
  - pin: "PIN-R4-libshrincs"
    path: "proof/audit/check.sh"
    blob: "89697c5605fc32b0b83742e4b003536222266159"
    lines: "11-18"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L11-L18"
links:
  - type: "about"
    target: "COD-libshrincs-proof-audit"
  - type: "about"
    target: "CON-libshrincs-proof-architecture"
  - type: "cites"
    target: "PIN-R4-libshrincs"
  - type: "cites"
    target: "FND-012079"
  - type: "cites"
    target: "FND-001506"
  - type: "cites"
    target: "FND-026945"
  - type: "cites"
    target: "GRV-022280"
---

# check.sh gate 1 reads only grep's standard output, so a source grep classes as binary passes with Admitted

## What the text says

The header of `proof/audit/check.sh` in `SHRINCS/libshrincs` says gate 1 allows no `Admitted`, `admit.` or `give_up.` in any source the theory compiled ([L11-18](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L11-L18)).

## The issue

This concerns the libshrincs proof-audit script, not the SHRINCS scheme. Gate 1 ([L99-102](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L99-L102)) fails only if grep writes something to standard output. It ignores grep's exit status and standard error. Since version 3.5, GNU grep prints no lines from a file that contains a NUL byte. It reports the match only on standard error and exits 0. The pinned nixpkgs ships grep 3.12. The pinned Rocq lexers skip any byte inside a comment. So a tracked `.v` file with one NUL in a comment and an `Admitted.` lemma would compile and pass gate 1. If that lemma lies outside the probed theorems' cones, every gate passes.

## Does it matter

Only a little. Gate 4 still refuses an admitted lemma that the two public theorems depend on, so the hole lets in only unused gaps, which are exactly the ones gate 1 exists to stop. No `.v` file at the pin contains a NUL byte, and git shows such a file as binary in diffs. `test.sh` has no gate 1 test.

## What would fix it

Run gate 1 as `LC_ALL=C grep -a`, or fail on a grep status above 1 or on any standard error output, or refuse sources that contain NUL bytes. Add a test case for it.

## Words I introduce

- **Binary classification (GNU grep)**: grep's choice to treat a file as non-text, made when it sees a NUL input byte or, in a multibyte locale, bytes that are invalid for that locale. Once a file is binary, grep prints no further matching lines and reports a match only on standard error.

---

## Technical details

### 1. Gate 1 at the pin

`SHRINCS/libshrincs` `e33b4a62a686330f68b043e1c75ff70deeb8db71`, `proof/audit/check.sh`, blob `89697c5605fc32b0b83742e4b003536222266159`:

- [L43](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L43): `set -u` only, with no `-e` and no `pipefail`.
- [L68](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L68): `sources` is every `*.v` under `proof/` except `audit/`, found with `find`.
- [L99-102](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L99-L102): `hits=$(grep -nE "$GAP_RE" "${sources[@]}")`, then `[ -n "$hits" ] && fail "gate 1" ...`. Only standard output reaches `hits`. The status of the command substitution is thrown away, and standard error goes to the build log.

Compare gate 2 ([L108-110](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L108-L110)), which wraps its scanner in `if ! hits=$(awk ...)` and so does fail closed when the scanner itself fails.

### 2. GNU grep behaviour (third-party documentation, read only)

- grep NEWS, release 3.5 (2020-09-27), "Changes in behavior": the message that a binary file matches now goes to standard error, reworded to `grep: FOO: binary file matches` (`gnu-mirror-unofficial/grep` at `561cf64e4a292501c4bf26a8b24066cb7255003b`, `NEWS` L56-64).
- `doc/grep.texi` (same commit) L602-618: NUL input bytes, and bytes improperly encoded for the locale, mark data as binary. By default grep "suppresses output after null input binary data is discovered" and "suppresses output lines that contain improperly encoded data", then writes a message to standard error. L1089-1095: the exit status is 0 if a line is selected, 1 if none, 2 on error.
- `NixOS/nixpkgs` at `6dadaf4375be35033e1c84395adbd53ff5fded96` (the `nixpkgs` input of `flake.nix` L12): `pkgs/by-name/gn/gnugrep/package.nix` L20, `version = "3.12"`.

- Narrower variant, not checked against the sandbox locale: in a UTF-8 locale grep also hides a single matching line that contains an invalid UTF-8 byte, for example `Admitted. (* <0xFF> *)`.
- Contrast inside check.sh: gate 2 ([L108-110](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L108-L110)) uses `if ! hits=$(awk ...)` and fails closed when its scanner fails; gate 1 has no such check.

### 3. Rocq accepts the byte (pinned fork, source reading only)

`flake.nix` [L27-30](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/flake.nix#L27-L30) pins `remix7531/rocq` `e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2`.

- `parsing/cLexer.ml` (blob `f9f8d860c89ec6dc2f08efcf7c457a8428d06f31`), function `comment`, L402-436: apart from `(`, `*`, `"` and newline, every byte goes to the catch-all branch and is skipped. Nothing checks UTF-8 inside comments. This region matches upstream `rocq-prover/rocq` tag `V9.2.0`.
- `tools/coqdep/lib/lexer.mll` (blob `c4336d96730c126fa4952574a3ebd5629cb87281`), rule `comment`, L159-173: catch-all `_` continues the comment, so dependency scanning under dune is not affected either.

### 4. Why the other gates do not catch it

- Gate 0 ([L74-96](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L74-L96)) checks that the `.vo` exists and that git tracks the file, not what the file contains.
- Gate 2 (`declarations.awk`) looks for assumption keywords, not `Admitted`.
- Gates 3 to 5 cover only the probed theorems and their statements. Gate 4 refuses an admitted lemma only when it is in the cone of a probed theorem.
- Gate 6 checks imports in the public files.

### 5. State at the pin

I scanned the commit tarball (read only): there are 84 `.v` files under `proof/`, none containing a NUL byte. Thirty contain non-ASCII bytes, which are valid UTF-8 notation and are treated as text in the C locale. No file outside `proof/audit/` matches `GAP_RE`. So nothing is exploited at the pin. The defect is a latent gap in the gate.

### 6. Not done

I did not run `check.sh`, `coqc`, `coqdep` or a nix devShell, and I did not run a grep reproduction on the operator's machine (task scope: read-only; protocol F2/F3). A reviewer can confirm in a `--network none` container: create a two-line file containing `(* <NUL> *)` and `Lemma l : False. Admitted.`, then run the L99 `grep -nE` line on it with GNU grep 3.5 or later. Standard output should be empty and standard error should say `binary file matches`.

Attribution (Template C): `SHRINCS/libshrincs` at `e33b4a62a686330f68b043e1c75ff70deeb8db71`, MIT, Copyright (c) 2026 remix7531. Short fragments are quoted in code spans; nothing is copied into this repository.
