---
id: "FND-035745"
type: "finding"
title: "libshrincs gate 5 statement pin stays green when theorem.v gains an implicit section hypothesis"
summary: "At libshrincs e33b4a62, gate 5 runs Check (name : T). If theorem.v gives the headline a maximal-implicit section premise {H : False}, Rocq inserts a hole for H, the cast to T still holds, and the Check query skips kernel typing with ?H open. Gates 0-6 and the unchanged statement.v stay green."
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
pins:
  - pin: "PIN-R4-libshrincs"
    path: "proof/audit/check.sh"
    blob: "89697c5605fc32b0b83742e4b003536222266159"
    lines: "23-32"
    symbol: "gate 3 and gate 5 descriptions"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L23-L32"
  - pin: "PIN-R4-libshrincs"
    path: "proof/audit/check.sh"
    blob: "89697c5605fc32b0b83742e4b003536222266159"
    lines: "104-161"
    symbol: "gates 2-5"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L104-L161"
  - pin: "PIN-R4-libshrincs"
    path: "proof/audit/statement.v"
    blob: "09962a1b8126459c4ea9d873435ed3fca132b3b0"
    lines: "31-77"
    symbol: "Check (shrincs_correct_and_secure : ...); Check (sha256_c_correct : ...)"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/statement.v#L31-L77"
  - pin: "PIN-R4-libshrincs"
    path: "proof/theorem.v"
    blob: "f74d3d145ed4472a9127cd96f5d20d1e9fabb43e"
    lines: "32-87"
    symbol: "shrincs_correct_and_secure; sha256_c_correct"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/theorem.v#L32-L87"
links:
  - type: "about"
    target: "COD-libshrincs-proof-audit"
  - type: "about"
    target: "CON-libshrincs-proof-architecture"
  - type: "cites"
    target: "FND-021689"
  - type: "cites"
    target: "GRV-022566"
  - type: "cites"
    target: "GRV-001949"
  - type: "cites"
    target: "FND-011020"
  - type: "cites"
    target: "GRV-023484"
  - type: "cites"
    target: "FND-027857"
  - type: "cites"
    target: "PIN-R4-libshrincs"
finding_type: "impl-bug"
claim: "In SHRINCS/libshrincs at e33b4a62, both gate 5 pins in proof/audit/statement.v are Check (name : T) with a bare name (L31, L76). If proof/theorem.v puts a headline Theorem in a Section with a maximal-implicit propositional variable used by the proof (Context {H : P}), then after End the constant has type forall {H : P}, T with H still a maximal implicit (remix7531/rocq e90f1ee7 interp/impargs.ml L570-624). Interning the bare name inserts a hole (interp/constrintern.ml L2278-2318), the default cast pretypes name applied to ?H against T (pretyping/pretyping.ml L1497-1531), which succeeds because T does not mention H, and ?H : P stays undefined. The Check query then takes the retyping branch and skips its kernel typing call (vernac/vernacentries.ml L2113-2148). Gate 2 exempts Context, gate 3 sees the same Theorem line, gate 4 sees no new global assumption from H, and statement.sh reads only the coqc exit code. The source predicts all gates green with statement.v unchanged, even for P = False, which diverges from check.sh L28-32 and L154-158 (the kernel accepts the live theorem at the pasted type)."
targets: ["COD-libshrincs-proof-audit", "CON-libshrincs-proof-architecture", "PIN-R4-libshrincs"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml (a deviation with no plausible path to a broken property; defence-in-depth). It is a concrete enforcement gap in the audit's stated guarantee for future source changes, but both pinned theorems at e33b4a62 are top-level declarations with no section premise and no implicit binder, so the pinned audit does pin both statements. This matches the low rating of FND-011020 (all three reviews low) and the low assessment two of the three reviews gave FND-033479 (REV-006600, REV-006691) for other audit-gate gaps on this pipeline."
assumptions:
  - "Rocq semantics were read from source, not run (protocol F2): remix7531/rocq at e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2, files interp/impargs.ml (blob 9d1add09ef8bd239bfcf557aba189a8aed2dee02), interp/constrintern.ml (blob 9d194813b6073a02ad498261e5e1e0773976a935), pretyping/pretyping.ml (blob 6876af0f45021176aea064fba1e0ec13e4d72f04) and vernac/vernacentries.ml (blob eb5fd94ba274a466f0c35cc12daa5df52b4f7613). These four blobs are byte-identical to the stock Rocq 9.2.0 copies. The edited theorem.v below is hypothetical and was not built; the all-green outcome is a prediction from the source."
  - "The section variable must be used by the proof (or named in Proof using); otherwise Rocq does not discharge it. Default section-variable handling is assumed; theorem.v at the pin sets no Default Proof Using."
evidence: "Static reading. (1) proof/audit/statement.sh (blob 8a77898110875ca2c1dcafe24e03dc157942bff9) L14-19 greps statement.v for '^Check (<name> :' and L21-24 fails only if coqc exits non-zero; statement.out is never parsed. (2) impargs.ml impls_of_context L570-585 maps a section variable recorded as MaxImplicit to impl_max = true, impl_force = true; discharge_implicits L604-616 prepends these to the implicit-argument list of each discharged constant. (3) constrintern.ml intern_impargs L2284-2298: for an implicit position with no explicit argument, L2292-2295 drops it only when there are no further arguments AND it is not maximal; a maximal one falls to L2297 set_hole_implicit, so a bare name becomes name applied to a fresh ?H. apply_impargs L2314-2318 calls this for references. (4) pretyping.ml pretype_cast L1497-1531: for a default cast (L1523-1524) it pretypes the body with the cast type as expected type and returns the cast type; no step requires evars to be resolved. (5) vernacentries.ml check_may_eval L2113-2148: elaborates with understand_tcc (L2115) and checks only unification problems (L2116-2117); when the term or local context has an undefined evar (L2121-2123) it uses Retyping.get_judgment_of (L2125); the kernel typing call is only in the evar-free branch (L2126-2133); L2143-2148 prints remaining evars after 'where'. (6) Gate 2: check.sh L104-110 (L107 exempts Variable and Context) and declarations.awk (blob f892433550476735600e45881ef055e6a5f79fbe) L48. Gate 3: check.sh L112-125 matches '^Theorem name :' and counts claim keywords, both unchanged by a Section wrapper. Gate 4: check.sh L127-145 diffs Print Assumptions names; a discharged section variable is a Pi binder of the constant, not a global assumption. Hypothetical one-file edit: insert 'Section Hidden.' and 'Context {H : False}.' before theorem.v L32, replace the proof at L76-83 with 'Proof using H. destruct H. Qed.', and add 'End Hidden.' after it."
finder_confidence: 0.8
prior_art: "Closest is FND-021689 (confirmed by GRV-022566): a theorem.v-only edit that leaves statement.v byte-identical passes gate 5 because an imported notation changes the meaning of the pasted type. Here the pasted type keeps its meaning; what changes is the type of the referenced theorem, and implicit insertion hides the extra premise from the cast. FND-011020 covers Variable/Context outside sections becoming global axioms; its analysis says section discharge turns a premise into an explicit forall, so wrapping a headline in a section fails gate 5. This finding qualifies that for maximal-implicit binders. GRV-001949 lists statement.v edits that keep gate 5 green; its implicit-arguments note covers a local Arguments edit in statement.v together with a matching theorem change, and it concludes that the unedited pinned audit pins both statements. The open unsolicited FND-005995 (PR 6071) covers Check lines in comments or strings, _ wildcard types, shadowing in statement.v, and statement.v's imports of internal modules, which also lets an imported-helper change pass with zero statement.v diff; none of its routes uses implicit insertion on the theorem side. FND-027857 covers unpinned internal terms in theorem.v and statement.v. REV-003867 confirmed the commented-out Check route (FND-023627). GRV-023484 maps the R4 gate bypasses named by TASK-032012 (shadowing, functors, notations, Axioms collisions, unsafe-kernel flags, statement spoofing) to earlier records; none is this one. FND-033479 covers gate 7 on the full branch. The open question TASK-034467 asks whether theorem.v can declare a section variable that alters the live type of the headline; this is one concrete answer. TASK-034455 and TASK-038499 ask about section scoping and the audit gates in general. A second-model cross-check found no earlier record of the implicit-section-premise mechanism."
task: "TASK-035855"
lease: "LSE-043716"
---

# libshrincs gate 5 statement pin stays green when theorem.v gains an implicit section hypothesis

## What the text says

The libshrincs audit script says its statement pin makes the Rocq kernel accept the live headline theorem at a
pasted, reviewed type, and that a claim not written as a one-line `Theorem name :` command is refused.

## The issue

The pin checks `(name : T)` with the bare theorem name. If `theorem.v` puts the headline in a `Section` with an
implicit propositional variable such as `Context {H : False}`, used by the proof, closing the section adds `H` as a
hidden leading argument. A bare reference gets a placeholder for it, the remaining type is still `T`, and the cast
holds with the placeholder unfilled. `Check` then skips its kernel typing step and succeeds. The other gates do not
see the premise either, so all of them should stay green.

## Does it matter

Severity: **low**. A future change to `theorem.v` alone could make the headline vacuous with no automated check
failing. Both pinned theorems are top-level, with no section premise and no implicit binder, so the audit at this
commit does pin both statements. This is in line with the low ratings of other gaps in these gates.

## What would fix it

Pin the unapplied theorem, `Check (@shrincs_correct_and_secure : <type>).`, so nothing is inserted; the grep in
`statement.sh` and the fixture extraction in `test.sh` would then need to accept `@`. The pinned Rocq's strict
`Type <term>.` command also fails on an unfilled placeholder. The audit could also refuse `Section`, `Context` and
`Variable` in `theorem.v`, which uses none today.

## Words I introduce

- **Implicit section hypothesis**: a section variable declared in braces whose type is a proposition. When the
  section closes, each theorem that uses it gains it as a leading argument that Rocq fills in automatically.
- **Evar**: Rocq's placeholder for a term it has not yet found. `Check` prints any that remain after `where`.

## Detailed technical analysis

### 1. What the audit compares

Files outside the `PIN-R4-libshrincs` manifest, read at the pinned commit:

- `proof/audit/statement.sh`, blob `8a77898110875ca2c1dcafe24e03dc157942bff9`, L14-24:
  <https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/statement.sh#L14-L24>
- `proof/audit/declarations.awk`, blob `f892433550476735600e45881ef055e6a5f79fbe`, L48:
  <https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/declarations.awk#L48>
- `proof/audit/test.sh`, blob `acf0e5d576322d940ee55380b26d70c51b82a820`, L158-159 (extracts the SHA pin with
  `/^Check \(sha256_c_correct :/`):
  <https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/test.sh#L158-L159>

| Gate | Source at e33b4a62 | What it reads | Effect of the Section/implicit `Context` edit |
|---|---|---|---|
| 0 | `check.sh` L71-96 | built and tracked `.v`/`.vo` files | unchanged |
| 1 | L98-102 | `Admitted`, `admit.`, `give_up.` | none used |
| 2 | L104-110, `declarations.awk` L48 | `Axiom(s)`, `Conjecture(s)`, `Parameter(s)`, `Hypothesis`/`Hypotheses` | `Context` exempt (L107) |
| 3 | L111-125 | `^Theorem name :` lines vs all claim keywords | the same `Theorem name :` line, same count |
| 4 | L127-145 | `Print Assumptions` names vs `allowed.txt` | no new global assumption from `H` (it is a binder) |
| 5 | L147-161, `statement.sh` L14-24 | grep for `^Check (name :`, then coqc exit code | `Check` succeeds with `?H` open (section 2) |
| 6 | L163-170 | imports of public definition files | `theorem.v` is excluded (L166) |

The guarantee that diverges is the gate 5 text at `check.sh` L28-32 and L154-158: the kernel must accept the live
theorem at the pasted type.

### 2. The Rocq steps, one by one

All four files are in `remix7531/rocq` at `e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2`. Their blobs are byte-identical
to the stock Rocq 9.2.0 copies.

1. **Recording the binder.** `Context {H : False}` records `H` as `MaxImplicit` in the section-implicits table.
2. **Discharge at `End`.** `interp/impargs.ml` (blob `9d1add09`) `impls_of_context` maps a `MaxImplicit` section
   variable to an implicit with `impl_max = true` and `impl_force = true`; `discharge_implicits` prepends it to the
   implicit-argument list of each constant that uses it.
   <https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/interp/impargs.ml#L570-L624>
   The theorem's type becomes `forall {H : False}, T`, and `H` stays maximal implicit after `End`.
3. **Hole insertion for a bare name.** `interp/constrintern.ml` (blob `9d194813`) `intern_impargs`: for an implicit
   position with no explicit argument, the argument is dropped only if no arguments follow *and* it is not maximal
   (L2292-2295); otherwise a hole is inserted (L2297). `apply_impargs` (L2314-2318) calls this for references, so
   `shrincs_correct_and_secure` inside the cast is read as `@shrincs_correct_and_secure ?H`.
   <https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/interp/constrintern.ml#L2278-L2318>
4. **The cast.** `pretyping/pretyping.ml` (blob `6876af0f`) `pretype_cast`: a default cast pretypes the body with the
   cast type as the expected type (L1523-1524) and returns that type. `@name ?H` has type `T` because `T` does not
   mention `H`, so unification succeeds and nothing constrains `?H : False`.
   <https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/pretyping/pretyping.ml#L1497-L1531>
5. **The Check query.** `vernac/vernacentries.ml` (blob `eb5fd94b`) `check_may_eval` elaborates with `understand_tcc`
   (L2115), which allows undefined evars, and checks only that unification problems are solved (L2116-2117). If the
   term or the local context still has an undefined evar (L2121-2123), the judgement comes from
   `Retyping.get_judgment_of` (L2125); the kernel typing call is only in the evar-free branch (L2126-2133, whose
   comment notes the kernel does not support evars). The remaining evars are printed after `where` (L2143-2148);
   this is output, not an error.
   <https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/vernac/vernacentries.ml#L2113-L2148>
6. **Exit code.** coqc exits 0, and `statement.sh` L21-24 checks nothing else.

For contrast: `Check @shrincs_correct_and_secure.` shows the full product type `forall {H : False}, T`, and
`Check (@shrincs_correct_and_secure : T).` fails, because no argument is inserted and the two types differ. The
strict `Type` command (`vernac/g_vernac.mlg` blob `f8c59c08` L1101, handled by `vernac_global_check` at
`vernacentries.ml` L2165-2169, which elaborates with `all_and_fail_flags`) rejects unresolved evars.
<https://github.com/remix7531/rocq/blob/e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2/vernac/vernacentries.ml#L2165-L2169>

Only the Check *query* skips kernel typing. Rocq still checks the theorem's proof term, and the discharged constant
is added at its full type `forall {H : False}, T`. The gap is that the pin no longer compares against that type.

### 3. Why a plain explicit premise is caught and this one is not

With `Context (H : False)` (explicit), the discharged type is `False -> T`; no hole is inserted, the cast against
`T` fails and gate 5 fails as intended. This is the case FND-011020's analysis describes. With a premise written in
the theorem's own binder list, `Theorem shrincs_correct_and_secure {H : False} : ...`, the gate 3 regular expression
at L117 no longer matches (it wants ` :` right after the name), the claim count at L119-121 differs, and gate 3
fails. Only the section form keeps the one-line `Theorem` shape, moves the binder out of the text gate 3 inspects,
and is hidden from the cast by maximal implicit insertion.

### 4. How this relates to earlier records

- FND-021689, confirmed by GRV-022566: a `theorem.v`-only edit, with `statement.v` byte-identical, passes gate 5
  because an imported notation changes the meaning of the pasted type. Here the meaning of the pasted type is
  unchanged; the referenced theorem's type changes, and implicit insertion hides the difference from the cast.
- FND-011020: its analysis says section discharge makes a premise explicit, so wrapping a headline in a section
  fails gate 5. That holds for explicit binders; this finding qualifies it for maximal-implicit binders.
- GRV-001949: its implicit-arguments note covers a local `Arguments` edit in `statement.v` with a matching theorem
  change. This route needs no `statement.v` change.
- FND-005995 (open PR 6071): Check lines in comments or strings, `_` types, shadowing in `statement.v`, and
  `statement.v`'s imports of internal modules, which also allow an imported-helper change with zero `statement.v`
  diff. None uses implicit insertion on the theorem side.
- FND-027857 (unpinned internal terms), REV-003867 on FND-023627 (commented-out Check), GRV-023484 (map of the R4
  gate bypasses named by TASK-032012) and FND-033479 (gate 7 on the full branch) cover other routes.
- Open TASK-034467 asks whether `theorem.v` can declare a section variable that changes the live headline type; this
  finding is one concrete answer.

### 5. The pinned declarations

`proof/theorem.v` (blob `f74d3d14`) has no `Section`, `Context`, `Variable` or `Hypothesis` line. Its two theorems
at L32 and L85 are top-level and have no binders before the colon. The anchor coordinates used by
`internal/ssprove/wots/security.v` L39-41 are data and appear as the explicit `forall` at `theorem.v` L48-50. So for
these two declarations at e33b4a62, a green audit does pin both statements, as GRV-001949 concluded. This finding
concerns the gate's guarantee for later edits.

### 6. Limits

I did not compile the edited `theorem.v` (protocol F2, and no Rocq toolchain on this machine). The all-green outcome
is a prediction from the pinned Rocq source cited above. One condition matters: the proof must use `H` (or name it
in `Proof using`), otherwise Rocq drops the unused section variable and the theorem keeps its pinned type.

### 7. Cross-check by a second model

A second model (gpt-6.2-sol via codex) cross-checked the draft against the same sources. It agreed with the
mechanism and the low rating and asked for: the hole-insertion and cast steps with their source lines (section 2,
steps 3-4); wording that only the Check query skips kernel typing; the closest precedent FND-021689 / GRV-022566 and
the correct audit-survey record GRV-023484; a fuller description of FND-005995; and the `@` and strict `Type` fixes.
I checked each point against the files above before applying it. Its brief cited `statement.sh` L28-32 and
L154-158 for the gate 5 guarantee; `statement.sh` has 24 lines, and that text is in `check.sh` at those lines, so
the record cites `check.sh`.
