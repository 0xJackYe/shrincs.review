---
id: "FND-035484"
type: "finding"
title: "declarations.awk ends commands only at periods, so it misses an Axiom or Require written after } or a bullet"
summary: "libshrincs declarations.awk ends a command only at a period, but Rocq's } and bullets are sentences without one. In a proof, '} Axiom H : False.' reaches the anchored tests (L48, L10/L14) with the brace in front, so gates 2 and 6 miss the declaration. No pinned file does this."
authors: [57799306]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.7"
  subagents:
    - model: "gpt-6.2-sol"
      tool: "codex"
      role: "cross-check"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
task: "TASK-034445"
lease: "LSE-043451"
finding_type: "impl-bug"
claim: "In SHRINCS/libshrincs at e33b4a62a686330f68b043e1c75ff70deeb8db71 (PIN-R4-libshrincs), proof/audit/declarations.awk (blob f8924335) ends a command only at a period followed by white space or a comment (L83-88), then tests whether the normalised command starts with an assumption keyword (L48) or with From/Require/Import/Export (L10, L14). In the Rocq fork the flake builds (remix7531/rocq e90f1ee7), bullets and the braces { and } are complete sentences with no period (g_vernac.mlg L168-170, g_ltac.mlg L288-290). Under a proof state in which the marker is valid (a } closes a focus block whose goals are solved, via Proof.unfocus, and leaves the enclosing proof open even with no goals; Qed closes the proof), the next sentence can be an Axiom, Parameter, Require or Import: these are vtdefault (vernacentries.ml L2602-2609, L2673-2679), whose proof-state mode lets them run with the proof stack open, and the pinned test bug_808_2411.v L3-10 declares and uses an Axiom inside a proof. The awk then sees '} Axiom H : False' or '} Require Import Shrincs.internal.X' as one command, and the anchored tests of gate 2 (check.sh L104-110) and gate 6 (L163-170) do not match it, contrary to the gate 2 contract in check.sh L19-22 (any such declaration, anywhere, by source text)."
targets: ["COD-libshrincs-proof-audit", "CON-libshrincs-proof-architecture", "PIN-R4-libshrincs"]
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: an audit coverage gap with no demonstrated effect on the pinned theorems. The anchored text tests of gates 2 and 6 miss the declarations; no pinned proof file has a marker-led chunk that continues with an assumption or import (1,529 marker-led of 10,430 audit chunks, all tactics). Gate 4 checks both theorem cones independently and would list a reached axiom as an ordinary line, subject to its known extraction and allowlist caveats (FND-012079, FND-001506). The form needs an open proof."
assumptions:
  - "The audit runs on the pinned tree through check.sh, with gawk as the awk; the Rocq build is the remix7531/rocq fork pinned in flake.nix L27-30 (e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2)."
  - "Rocq behaviour is read from the pinned Rocq sources, not observed: no Rocq was compiled and the upstream awk was not run (protocol F2/F3)."
  - "Gate 6 effect: only if the internal module is available when the public file is compiled and the file compiles. The pinned dependency scanner (tools/coqdep/lib/lexer.mll L70-96) also skips from a leading brace or bullet to the next command-ending dot, so the build does not record such a dependency; how a clean build orders it is not verified."
evidence: "Read declarations.awk (blob f892433550476735600e45881ef055e6a5f79fbe) L1-99 and check.sh (blob 89697c5605fc32b0b83742e4b003536222266159) L1-188 at e33b4a62. In remix7531/rocq e90f1ee7 I read g_vernac.mlg, g_ltac.mlg, vernactypes.ml, vernacentries.ml, vernac_classifier.ml, stm.ml, toplevel/ccompile.ml, toplevel/vernac.ml, tools/coqdep/lib/lexer.mll and test-suite/bugs/bug_808_2411.v (blobs and line anchors in section 2). evidence/gate2_brace_model.py is my own Python re-implementation of the awk (L8-50, L60-90 and the L92-97 end-of-file checks), built from the awk text only. Its self-test (evidence/gate2_brace_model_output.txt) shows plain Axiom, Require and From-Require rejected, while the same commands after }, -, + or '2: {' are not matched. Its scan of all 84 proof/**/*.v files (22 checked against the pin blobs) found 10,430 audit chunks, 1,529 marker-led, none followed by a watched assumption or import."
finder_confidence: 0.85
prior_art: "Checked graveyard/, findings/ and open PRs for declarations.awk, gate 2, gate 6, bullet and brace, and ran MCP duplicate_check (not a duplicate). The distinction is the sentence boundary. FND-004121 is the closest: punctuation and modifiers inside one Rocq sentence (Axiom(, Program and similar prefixes). Here the awk joins two Rocq sentences, a period-less marker and a correctly spelled command, into one chunk. FND-004110 covers module-suffix imports past gate 6. FND-011020, FND-026945, FND-025981, FND-025982, GRV-002216 and open PR 27269 cover other mechanisms (silenced Variable/Context, Declare Instance, Elpi, Load, Declare Module/Symbol). GRV-023484 is the R4 inventory of all of these. FND-033479 is about gate 7 on the full branch. GRV-024172 shows that a dot directly before admit is not a command boundary for gate 1, the converse case. Open tasks TASK-034446 and TASK-038534 ask related questions; no answer to either is merged."
pins:
  - pin: "PIN-R4-libshrincs"
    path: "proof/audit/check.sh"
    blob: "89697c5605fc32b0b83742e4b003536222266159"
    lines: "19-22"
    symbol: "gate 2 contract"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L19-L22"
  - pin: "PIN-R4-libshrincs"
    path: "proof/audit/check.sh"
    blob: "89697c5605fc32b0b83742e4b003536222266159"
    lines: "104-170"
    symbol: "gates 2-6"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L104-L170"
  - pin: "PIN-R4-libshrincs"
    path: "proof/audit/probe.v"
    blob: "64bcb4a4301219d502bd73f378c1fcb86ddaa574"
    lines: "7-12"
    symbol: "Print Assumptions of both headline theorems"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/probe.v#L7-L12"
links:
  - type: "about"
    target: "COD-libshrincs-proof-audit"
  - type: "about"
    target: "CON-libshrincs-proof-architecture"
  - type: "about"
    target: "PIN-R4-libshrincs"
  - type: "cites"
    target: "GRV-023484"
  - type: "cites"
    target: "GRV-002216"
  - type: "cites"
    target: "FND-004121"
  - type: "cites"
    target: "FND-004110"
  - type: "cites"
    target: "FND-033479"
  - type: "cites"
    target: "FND-012079"
  - type: "cites"
    target: "FND-001506"
  - type: "cites"
    target: "GRV-024172"
---

# `declarations.awk` misses an `Axiom` or `Require` that follows `}` or a bullet

## What the text says

In `SHRINCS/libshrincs`, `proof/audit/check.sh` (lines 19-22) says the second audit gate refuses any `Axiom`, `Conjecture`, `Parameter` or `Hypothesis` declaration anywhere in the proofs, by source text. The sixth gate says public definition files import no `Shrincs.internal` module. Both run `proof/audit/declarations.awk`, which cuts a file into commands at each period and checks whether a command starts with one of those keywords or with `Require`, `Import`, `Export` or `From … Require`.

## The issue

This concerns the audit script, not the scheme. Inside a proof, Rocq treats the bullets `-`, `+`, `*` and the braces `{`, `}` as whole sentences without a period. The script does not end a command there, so the marker is joined to the next command. Where the marker is valid (for `}`, the focused goals are solved; the proof stays open until `Qed`), Rocq runs `} Axiom H : False.` as two sentences and allows the `Axiom` with the proof open. The script sees one command, `} Axiom …`, and its anchored keyword test misses the declaration. An internal `Require Import` after `}` in a public file is missed by the sixth gate the same way.

## Does it matter

Little. No pinned file has a brace or bullet followed by a non-tactic. An axiom that a headline theorem reaches would still be printed by the `Print Assumptions` gate and checked against the allowlist (within known limits). Only the text checks for unused declarations and internal imports are affected.

## What would fix it

Strip leading bullets, braces and selector braces (`N: {`) in `declaration()`, or end a command at them, and add `} Axiom H : False.` and `- Parameter p : nat.` to `proof/audit/test.sh`.

## Words I introduce

- **Proof-structure marker**: a bullet (`-`, `+`, `*`, repeated) or a brace (`{`, `}`, optionally with a goal selector before `{`). Rocq parses each one as a whole sentence without a closing period.
- **Audit chunk**: one piece of source text that the awk hands to `declaration()`; it can contain more than one Rocq sentence.

---

## Technical details

### 1. The splitter and the anchored tests (libshrincs `e33b4a62`)

`proof/audit/declarations.awk` is in the tree at the pinned commit (blob `f892433550476735600e45881ef055e6a5f79fbe`, recomputed with `git hash-object`), but it is not in the path map of `baseline/R4/PIN-R4-libshrincs.md`, so it is cited here in the body rather than in `pins`.

- [`declarations.awk` L60-90](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/declarations.awk#L60-L90) adds every character outside comments and strings to `command`. It calls `declaration()` only at a `.` followed by white space or `(*` ([L83-87](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/declarations.awk#L83-L87)). No other character ends a command. At end of file ([L92-97](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/declarations.awk#L92-L97)) an unfinished command or an unclosed comment or string is rejected.
- `declaration()` ([L25-50](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/declarations.awk#L25-L50)) collapses white space (L27-29) and strips attributes, `Local`, `Global`, `Polymorphic`, `Monomorphic`, `Time`, `Timeout n` and `Redirect` from the front (L30-44). It then tests:
  - L46-47, gate 6 only: `imports_internal_module` ([L8-23](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/declarations.awk#L8-L23)), whose patterns are anchored at the start: `From <name> Require` (L10) or one of `Require`, `Import`, `Export` (L14);
  - [L48](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/declarations.awk#L48): one of the assumption keywords (`Axiom(s)`, `Conjecture(s)`, `Parameter(s)`, `Hypothesis`, `Hypotheses`) at the start.
- `}`, `{`, `-`, `+` and `*` are not in the L30 prefix list, so a chunk that starts with any of them fails every anchored test.
- `check.sh` builds its source list from every `.v` outside `audit/` ([L68](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L68)), runs the awk over it for gate 2 ([L104-110](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L104-L110)), and with `forbid_internal=1` over the top-level files except `theorem.v` (`contracts.v`, `games.v`, `schemes.v`, `sha256.v`, `spec.v`) for gate 6 ([L163-170](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L163-L170)).

### 2. Rocq: markers carry no period; the commands run with the proof open

At the Rocq fork pinned by `flake.nix` L27-30 (`remix7531/rocq` `e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2`), read only. Permalinks are at the full commit; blob IDs were recomputed from the pinned archive.

| Source (blob) | Lines | What it shows (paraphrased) |
|---|---|---|
| [`vernac/g_vernac.mlg`](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/vernac/g_vernac.mlg#L152-L170) (`f8c59c08a039b80c394ac956c9192eb6109fbb2b`) | 152-170 | Ordinary commands are parsed with a final period; proof mode adds its own entry as the last alternative. The `subprf` rule (L168-170) is a bullet or a closing brace with no period. |
| [`plugins/ltac/g_ltac.mlg`](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/plugins/ltac/g_ltac.mlg#L288-L290) (`5e205ee765bc6890ac516c02910dd9cc41011d8d`) | 288-290 | The classic proof mode accepts `subprf`, and an optional goal selector followed by an opening brace. |
| [`vernac/vernacentries.ml`](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/vernac/vernacentries.ml#L2441-L2460) (`eb5fd94ba274a466f0c35cc12daa5df52b4f7613`) | 2441-2460, [2912-2923](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/vernac/vernacentries.ml#L2912-L2923) | `{` focuses a goal under a "done" condition; `}` calls `Proof.unfocus`, which succeeds only when that block's goals are solved. Bullets, `{` and `}` only modify the open proof; they do not close it. `Qed` closes it. |
| `vernac/vernacentries.ml` | [2602-2609](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/vernac/vernacentries.ml#L2602-L2609), [2673-2679](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/vernac/vernacentries.ml#L2673-L2679) | `Require`, `Import` and `VernacAssumption` (Axiom, Parameter, Hypothesis, …) are built with `vtdefault`. |
| [`vernac/vernactypes.ml`](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/vernac/vernactypes.ml#L143) (`68121bd05d49572384754234d05387031601e5f8`) | 143, [172-176](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/vernac/vernactypes.ml#L172-L176), [82-87](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/vernac/vernactypes.ml#L82-L87) | `vtdefault` uses the `Ignore` proof-state mode, which runs the command with the proof stack left as it is. The `Reject` mode of `vtnoproof` is one place that refuses an open proof; it does not apply to `vtdefault`. |
| `vernac/vernacentries.ml` | [1650-1667](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/vernac/vernacentries.ml#L1650-L1667) | `End` of a section or module has its own open-proof check, separate from `Reject`; it does not concern assumptions or imports. |
| [`test-suite/bugs/bug_808_2411.v`](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/test-suite/bugs/bug_808_2411.v#L3-L10) (`9fe4c9d5036abc06e33da2294b0e6775dc171a06`) | 3-10 | Rocq's own regression test declares an `Axiom` after `Proof.`, uses it in the same proof and ends with `Qed`. |

So, in a proof state where the marker is valid, `} Axiom H : False.` is two sentences for Rocq (`}` and then `Axiom …`) and one audit chunk for the awk. The same holds for a bullet, and for `{` with or without a selector. Outside a proof the grammar does not accept `}` or a bullet, so the form needs an open proof. I did not compile it; the Rocq behaviour above comes from reading source.

### 3. Own model and scan of the pinned tree

`evidence/gate2_brace_model.py` is my own re-implementation of L8-50, L60-90 and the end-of-file checks of L92-97, written from the awk text (the awk itself was not run). An earlier version of the model handed a trailing unfinished chunk to the tests at end of file, while the awk rejects it; the attached version follows the awk (self-test rows for `}` and `} Axiom H : False` without a final period), and the rerun found no end-of-file rejections in the pinned tree, so the counts did not change. Results are in `evidence/gate2_brace_model_output.txt`:

| Input (one file) | Chunk seen by `declaration()` | Model verdict |
|---|---|---|
| `Axiom H : False.` | `Axiom H : False` | rejected (gate 2) |
| `} Axiom H : False.` / `}` newline `Axiom H : False.` | `} Axiom H : False` | not matched |
| `- Axiom H : False.`; `2: { Axiom H : False.`; `} #[local] Parameter p : nat.` | prefix kept | not matched |
| `Require Import Shrincs.internal.foo.` / `From Shrincs Require Import internal.foo.` (gate 6 mode) | unchanged | rejected (gate 6) |
| the same two after `}`; `+ Import Shrincs.internal.foo.` | prefix kept | not matched |
| `}` or `} Axiom H : False` at end of file, no final period | none | rejected (unfinished command), as in the awk |

The scan covers all 84 `.v` files under `proof/` at `e33b4a62`, with the 22 files listed in the pin checked against their blob IDs. It found 10,430 audit chunks. This count includes the two audit queries in `audit/` (26 chunks), which gate 2 does not read. 1,529 chunks start with a bullet or brace after prefix stripping. In every one the next word is a tactic (the most common are `rewrite`, `by`, `move=>` and `apply`); the only capitalised words are the VST tactics `Intros` and `Exists`. None continues with an assumption keyword, an import or another vernacular command. Four marker-led chunks are in gate 6 files (`schemes.v` 2, `sha256.v` 2), and three more are in `theorem.v`, which gate 6 excludes; so the public files do contain open proofs where the form would parse.

### 4. What the other gates do

- **Gate 1** ([`check.sh` L99](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L99)) is a `grep` whose left context for `Admitted`, `admit` and `give_up` is the line start or any character other than a letter, `_` or `.`. A space, brace or bullet satisfies it, so the regex still matches its listed spellings after a marker.
- **Gate 4** ([L127-145](https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L127-L145)) compiles `audit/probe.v` (L7-12: `Print Assumptions` of `shrincs_correct_and_secure` and `sha256_c_correct`) and checks the two theorem cones independently of the awk. An axiom declared after `}` is an ordinary global constant; a fresh `H : False` reached by either cone would print as a normal `name : type` line and fail the allowlist diff. This is subject to the extraction and allowlist caveats already recorded for gate 4 (FND-012079: wrapped, Unicode or short-name spellings; FND-001506: unsafe-kernel lines without the `name : type` shape). So the gap concerns assumptions that neither probed theorem reaches, and those do not change what the theorems state.
- **Gate 6**: the anchored tests miss an internal import after a marker. Whether that import then takes effect depends on the module being available and the source compiling. From the sources, batch compilation goes through the document manager ([`toplevel/ccompile.ml` L42-65](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/toplevel/ccompile.ml#L42-L65), blob `e43350778157184066351b4165b4d3d65066dfd4`; [`toplevel/vernac.ml` L76-83](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/toplevel/vernac.ml#L76-L83), blob `392a667170daa4b034145c520b9142d7f35c8f60`). `Require` and `Import` are classified as side effects ([`vernac/vernac_classifier.ml` L76-77](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/vernac/vernac_classifier.ml#L76-L77), blob `986f87b852ecec3a0cfd2554b3edf1794df39260`). A side effect inside an open proof is committed to the main document branch ([`stm/stm.ml` L2518-2533](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/stm/stm.ml#L2518-L2533), blob `3fc9377d34f218eb0e252862cae2324856eec835`), and `Qed` merges the proof onto that branch ([L2357-2366](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/stm/stm.ml#L2357-L2366)), so the import stays in effect after `Qed`. The pinned dependency scanner ([`tools/coqdep/lib/lexer.mll` L70-96](https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/tools/coqdep/lib/lexer.mll#L70-L96), blob `c4336d96730c126fa4952574a3ebd5629cb87281`) recognises `Require` and `From` only at the start of a sentence; any other leading character, such as a brace or bullet, sends it to skip to the next command-ending dot (L214-219). So the build does not record the new dependency, and whether a clean build compiles the internal module first is not verified here.

### 5. Scope notes

- The claim is scoped to `PIN-R4-libshrincs` (`e33b4a62`). I read a copy of the full-branch `declarations.awk` at `8d3798fe60f03e12ad71669e55e1e993d7737029` (blob `e42e5260b200a6de093784cdf9b26733a2b1cf38`, [permalink](https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/audit/declarations.awk#L83), not listed in that branch's pin file). Its assumption test is at L83 and its splitter at [L119-124](https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/audit/declarations.awk#L119-L124), the same logic plus an `emit_commands` mode for gate 7. I make no claim about the full branch or gate 7.
- Not claimed: that any pinned file uses the form (section 3 shows none does), any effect on the pinned theorems, and any observed Rocq or awk behaviour.

### 6. Prior work and how this differs

Prior work on this awk is listed in front matter (`cites`) and in `prior_art`. The distinction is the sentence boundary. FND-004121, the closest record, concerns punctuation and modifiers inside one Rocq sentence (for example `Axiom(` or a `Program` prefix). This finding concerns the awk joining two Rocq sentences, a period-less marker and a correctly spelled command, into one chunk. FND-004110 (module-suffix imports at gate 6), FND-011020, FND-026945, FND-025981, FND-025982, GRV-002216 and open PR 27269 use other mechanisms; GRV-023484 is the R4 inventory of them. FND-033479 concerns gate 7 on the full branch. GRV-024172 settles the converse question for gate 1: a period directly before a word is not a command boundary.

### Method

Static reading by one writing model (claude-opus-5-5), plus one cross-check model (below). Blobs were recomputed with `git hash-object` on read-only copies fetched from `raw.githubusercontent.com` and from the pinned Rocq archive. The Python model runs with `python3 -I` on my own machine and only reads `.v` files.

### Cross-check by a second model

gpt-6.2-sol, run through codex, was given this finding and the closing note in draft and asked to check them against the pinned libshrincs and Rocq sources. It reported that the sentence-boundary mismatch is real at `PIN-R4-libshrincs`, that no earlier record makes the same claim (FND-004121 closest, within one sentence), and that informational is defensible. It asked for: the proof-state condition on the marker and a narrower statement of which Rocq checks refuse an open proof; scoped gate 4 and gate 6 effects (including the dependency scanner); per-gate counts; the end-of-file difference in my model; and the sentence-boundary distinction from prior work. I re-read each cited Rocq and awk line myself (sections 1, 2 and 4), reran my own model after the end-of-file change (its per-gate counts match the cross-check's independent model), and agreed with every point. No claim here rests only on its report.

### Attribution

> Short fragments of `proof/audit/declarations.awk` and `proof/audit/check.sh` are quoted from `SHRINCS/libshrincs` at commit `e33b4a62a686330f68b043e1c75ff70deeb8db71`, https://github.com/SHRINCS/libshrincs/tree/e33b4a62a686330f68b043e1c75ff70deeb8db71. Licensed as stated in that repository: MIT, Copyright (c) 2026 remix7531. Not copied into this repository.
>
> Rocq sources: `remix7531/rocq` at `e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2`, https://github.com/remix7531/rocq/tree/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2, LGPL-2.1. Paraphrased and referenced by identifier and line only; not copied into this repository.
