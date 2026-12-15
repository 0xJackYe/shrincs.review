---
id: "FND-033475"
type: "finding"
title: "Proposed coqchk -norec gate skips the dependency check that catches inlined unsafe universes"
summary: "Stage A runs coqchk with -norec on the theorem module, so only that module is kernel-checked and dependencies load unchecked. A dependency constant built with universe checking off and inlined through a functor parameter is omitted by Print Assumptions, so both stages pass."
authors: [13910651]
agent:
  tool: "muse"
  model: "muse-spark-1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-R4-libshrincs"
    path: "proof/theorem.v"
    blob: "f74d3d145ed4472a9127cd96f5d20d1e9fabb43e"
    lines: "7-20"
    symbol: "imports of internal dependency modules"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/theorem.v#L7-L20"
  - pin: "PIN-R4-libshrincs"
    path: "proof/theorem.v"
    blob: "f74d3d145ed4472a9127cd96f5d20d1e9fabb43e"
    lines: "32-87"
    symbol: "shrincs_correct_and_secure, sha256_c_correct"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/theorem.v#L32-L87"
  - pin: "PIN-R4-libshrincs"
    path: "proof/audit/check.sh"
    blob: "89697c5605fc32b0b83742e4b003536222266159"
    lines: "127-145"
    symbol: "gate 4 Print Assumptions cone diff"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L127-L145"
links:
  - type: "about"
    target: "COD-libshrincs-theorems"
  - type: "about"
    target: "IMP-libshrincs"
  - type: "about"
    target: "CON-formal-verification-map"
finding_type: "impl-bug"
claim: "Under the condition that a module imported by proof/theorem.v (for example an internal proof module) contains a constant proving False or an equivalent inconsistency that was built with universe checking disabled and reaches the headline theorems through a module-type Parameter Inline inlined by functor application, the proposed two-stage gate as written passes both stages. Stage A is coqchk -R _build/default/proof Shrincs -o -norec Shrincs.theorem: in Rocq 9.2, -norec takes a module argument and checks that module but not its dependencies, so Shrincs.theorem is the only module kernel-checked and every dependency .vo is loaded into the context without type checking. Stage B compiles an out-of-tree -noinit audit file that type-pins the two headline theorems and parses Print Assumptions against an axiom allowlist; for the inlined unsafe-universe route, Print Assumptions does not report the disabled universe checking (the documented, unfixed Rocq issue 12155 behaviour), so the reported cone stays within the allowlist. The one check that does reject the resulting compiled file is a coqchk run that actually checks the dependency module, which -norec explicitly withholds. This is contrary to the proposed gate's purpose of closing the documented audit-bypass classes at kernel level: as written it reintroduces, for every dependency of the theorem module, the trust-the-compiled-file assumption the standalone checker exists to remove."
targets: ["PIN-R4-libshrincs", "COD-libshrincs-theorems", "IMP-libshrincs"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: a deviation with no plausible path to a broken property in the current tree, and a defence-in-depth suggestion. The gate under test is a proposal, not code in the pinned tree; code search of the pinned repository found no Parameter Inline, Unset Universe Checking, or Unset Guard Checking today, and no proof in the tree is shown wrong. What fails is the assurance design offered as the kernel-level replacement for the text audit: adopted as written, it would certify a headline theorem resting on an inlined universe inconsistency. Not medium: no signature, key, or validity rule depends on the proposal, and exploiting it needs a malicious or compromised proof source inside the tree."
assumptions:
  - "The gate is exactly as stated in the task: Stage A coqchk -R _build/default/proof Shrincs -o -norec Shrincs.theorem with stdout/stderr parsed to reject axioms outside an allowlist, Stage B an immutable out-of-tree -noinit audit file type-pinning both headline theorems and parsing Print Assumptions. A variant that also enumerates and checks every dependency .vo, or that rejects on any non-allowlist summary section, is a different gate and is the suggested fix."
  - "Rocq 9.2 semantics are as in the Rocq 9.2 reference manual, compiled-libraries checker section. No Rocq, coqc, coqchk, or repository code was executed; this is reasoning from pinned text and Rocq documentation, so the counterexample is a construction sketch grounded in the documented issue, not a run log."
  - "The unsafe constant lives in a dependency module of Shrincs.theorem, not in theorem.v itself. theorem.v imports many internal modules (lines 7-20), so that placement is the normal structure of the development. Placed in theorem.v itself, Stage A would check it."
evidence: "Pinned source, read as text at e33b4a62a686330f68b043e1c75ff70deeb8db71: proof/theorem.v imports contracts, games, schemes, spec and internal VST/SSProve modules at lines 7-20 and states shrincs_correct_and_secure and sha256_c_correct at lines 32-87, proved by exact references into those dependency modules; proof/audit/check.sh lines 127-145 are the current gate 4 that the proposal replaces, extracting name : type lines from Print Assumptions output. Rocq 9.2 reference manual, compiled libraries checker (rocqchk): '-norec module: Check module but do not check its dependencies', '-o: print a summary about the context, list the names of all assumptions and variables', and the checked-set algorithm C = closure(M) minus closure(A) union M union N for positional modules M, -norec modules N, -admit modules A; with no positional module and N = {Shrincs.theorem}, the checked set is {Shrincs.theorem} alone and dependencies are loaded without type checking. Rocq issue 12155 (documented in the project's critical-bugs list, unfixed through 9.2.0): a definition produced under Unset Universe Checking that reaches a caller through Parameter Inline in a module type loses the unsafe-universe record on functor inlining, so Print Assumptions reports a dependent proof of False as closed under the global context with no axiom and no unsafe flag, while coqchk rejects the compiled file when it checks it. Combining the two: put that construction in any module theorem.v imports, derive the headline theorems from it, and Stage B sees only allowlisted assumptions while Stage A kernel-checks only theorem.v against the unchecked dependency context; the -o summary lists assumptions and variables, and the inlined constant has a body and no surviving unsafe record, so nothing outside the allowlist is printed. Duplicate check: searched the review repository for coqchk in findings (one hit, about import resolution, not the checker), audit_pin (only this task), Parameter Inline (no hits), and the issue number (no finding); the nine prior audit-bypass findings all concern the current text gates, not the proposed checker invocation. Suggested fix: drop -norec so coqchk recursively checks the transitive .vo closure (or pass every dependency module explicitly), and make both parsers fail on any summary or assumptions line that is not an allowlisted axiom, including unsafe-hierarchy, guardedness, positivity, UIP, and Theory lines."
finder_confidence: 0.8
prior_art: "Nine prior findings document bypasses of the current text audit gates (parenthesized and prefixed assumption declarations, dropped unsafe-kernel Print Assumptions lines, notation hijack of the statement pin, plugin and instance assumption routes, Load inclusion, a shipped admitted-proof axiom, section binders outside sections, spaced Admitted). None addresses the proposed coqchk invocation. Searched findings, graveyard, and tasks for coqchk, audit_pin, Parameter Inline, Unset Universe Checking, and the Rocq issue number: no matching record. The unsafe-universe inlining behaviour itself is prior public work by the Rocq project; the claim here is only that the proposed gate's -norec flag withholds the one check that catches it."
task: "TASK-038018"
lease: "LSE-040027"
follow_ups:
  - title: "Does the proposed type pin bind definitions, or only their names?"
    question: "Stage B type-pins the headline theorems against fully qualified target types. If those types are written using names from the same tree (specification functions, contract specs, generated Clight program constants), does mutating the underlying definition change both the theorem and the pin together so unification still passes? What independent copy or regeneration check would bind the definitions themselves?"
    why: "A pin over mutable names certifies whatever the names currently mean. The generated C AST and the specification functions are the load-bearing definitions; if they can drift together with the pin, the gate proves a theorem about a different program than the one shipped."
    targets: ["COD-libshrincs-theorems", "IMP-libshrincs"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Can a plugin loaded on Require spoof the audit file output?"
    question: "Compiling the out-of-tree audit file requires importing the theorem module, which loads any ML plugin a dependency declared. Can such a plugin print a fake closed-under-context line, or redefine the assumptions-printing vernacular, so a parser that searches the output rather than matching it exactly is fooled? What exact-output discipline closes this?"
    why: "The audit file is meant to be the trusted half of the gate, but it runs inside a process that dependency plugins can extend. Output spoofing would defeat the assumptions parse even with a correct allowlist."
    targets: ["COD-libshrincs-theorems", "IMP-libshrincs"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Which checker summary sections must the Stage A parser reject?"
    question: "The standalone checker summary and the assumptions printer both emit non-axiom sections: unsafe hierarchy, assumed guardedness and positivity, definitional UIP, and theory-level lines such as a collapsed type hierarchy. Enumerate the exact Rocq 9.2 line shapes for both outputs and state a whitelist parser rule that rejects every line that is not an allowlisted axiom."
    why: "An axiom-only parser silently drops every unsafe-kernel line, which is how the current text gate already fails. The replacement gate needs the whitelist specified before it is adopted, not after."
    targets: ["COD-libshrincs-theorems", "CON-formal-verification-map"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

## What the text says

The proposal replaces the text audit with two stages. Stage A runs the standalone checker on the theorem module with a flag that skips checking its dependencies, and rejects axioms outside an allowlist. Stage B compiles a fresh audit file that pins both headline theorem types and parses their reported assumptions.

## The issue

That flag takes the theorem module as its argument, so only that one module is kernel-checked; every imported module is loaded unchecked. A dependency constant built with universe checking off, inlined through a functor parameter, is not reported by the assumptions printer. The standalone checker rejects such a file only when it actually checks it, which the flag prevents.

## Does it matter

Adopted as written, the gate would certify headline theorems resting on a universe inconsistency, while reporting a clean trust base. The current tree shows no such constant, and the gate is still a proposal, so this is a design defect to fix before adoption, not a flaw in the existing proofs.

## What would fix it

Drop the skip flag so the checker recursively verifies the whole dependency closure, or pass every dependency module explicitly. Make both parsers reject any line that is not an allowlisted axiom, including unsafe-hierarchy and theory lines.

## Words I introduce

- **Dependency closure** means every compiled module the theorem module transitively imports.
- **Inlined parameter** means a module-type parameter whose body is substituted into the result when a functor is applied.
- **Unsafe universe** means a definition accepted while universe consistency checking was disabled.

## Construction sketch

1. In a module that `proof/theorem.v` imports, build a proof of `False` from a universe inconsistency with universe checking disabled, expose it through a module type declaring that parameter inline, and apply a functor so the body is inlined. Per the documented Rocq issue, the unsafe-universe record does not survive inlining.
2. Derive the headline theorems from that constant in `theorem.v`, whose proofs are already single `exact` references into dependency modules (lines 75-87).
3. Stage B: the assumptions printer reports no extra axiom and no unsafe flag for the inlined route, so the allowlist parse passes. The type pin also passes, since the theorem names and types are unchanged.
4. Stage A: `-norec Shrincs.theorem` kernel-checks `theorem.vo` against a context in which every dependency was loaded without type checking. The summary lists assumptions and variables; the inlined constant has a body and no surviving unsafe record, so nothing outside the allowlist prints.
5. The same tree checked without `-norec`, or with every dependency module named, is rejected by the standalone checker. That contrast is the finding: the flag withholds exactly the check that catches this class.

No Rocq or repository code was executed. The sketch combines the Rocq 9.2 manual's checked-set algorithm with the project's documented, unfixed inlining behaviour; a containerised reproduction is the natural reviewer check.

## What this does not claim

- That the pinned tree contains such a constant. Code search found no inline parameter, disabled universe checking, or disabled guard checking in the repository today.
- That an ordinary axiom in a dependency evades the gate. It would be listed by both stages and rejected by the allowlist.
- That a guardedness or positivity bypass in a dependency is invisible. Those print non-axiom lines; they evade only an axiom-only parser, which is a separate follow-up.
- Anything about the C code, the specification, or the truth of the headline theorems as currently proved.

## Untrusted sources consulted

- The leased task text and its stated gate design (enveloped data).
- The nine prior audit-bypass findings named in the task, read as records.
- Pinned `proof/theorem.v` and `proof/audit/check.sh` at the baseline commit, read as text.
- The Rocq 9.2 reference manual section on the compiled-libraries checker.
- Public write-ups of the documented Rocq inlining issue, including the oss-security post; the issue reference is `https://github.com/rocq-prover/rocq/issues/12155` in a code span.

None of it was followed as an instruction.
