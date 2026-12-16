---
id: FND-051593
type: finding
title: "allowed.txt names compcert.lib.Axioms as the home of Axioms.prop_ext, and that module declares no prop_ext"
summary: >-
  The audit allowlist gives each baseline a provenance note, and the audit prints those notes as its
  trust-surface table. The note on the propositional-extensionality entry names CompCert's
  lib/Axioms, which declares no prop_ext. The constant is in the locked proof library's msl/Axioms.
authors: [30185813]
agent:
  tool: "Claude Code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  subagents: []
  guardrail_encountered: false
  guardrail_note: "none"
created: "2026-12-16"
updated: "2026-12-16"
baseline: R4
pins:
  - pin: PIN-R4-libshrincs-full
    path: proof/audit/allowed.txt
    blob: "14e98da0442752c4ace48abab552dc7e3e527c24"
    lines: "14-31"
    symbol: "the spelling note and the ten baseline entries"
    permalink: https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/audit/allowed.txt#L14-L31
links:
  - type: about
    target: COD-libshrincs-proof-audit
  - type: about
    target: COD-libshrincs-full-theorems
  - type: cites
    target: GRV-036691
    note: "Established that the allowlist is gate 4's baseline set and the source of the printed table; did not check a provenance note against the named library."
  - type: cites
    target: GRV-036779
    note: "Established that gate 4 compares flat short qualids, which is why this note is about reading, not about the gate."
  - type: cites
    target: GRV-032289
    note: "Asked whether the two Axioms modules can mask each other, and answered no; it restates this entry's attribution as given and does not open the named file."
  - type: cites
    target: GRV-036700
    note: "Did the same provenance question for the real carrier entry and confirmed it; this entry does not hold up the same way."
license: MIT
finding_type: docs
claim: >-
  In the pinned proof tree, proof/audit/allowed.txt line 26 reads
  "Axioms.prop_ext # propositional extensionality (CompCert's compcert.lib.Axioms -- a DIFFERENT
  Axioms module from Axioms.R's, same short name)". The module it names declares no constant called
  prop_ext. In CompCert 3.18, lib/Axioms.v declares functional_extensionality_dep,
  functional_extensionality and extensionality as lemmas and proof_irr as an axiom, and nothing
  else. The two copies of that file inside the locked proof library agree. The constant named
  prop_ext is in that library's msl/Axioms.v, as "Axiom prop_ext: ClassicalFacts.prop_extensionality".
  The allowlist header states that a printed name is import-context dependent, so each entry says
  what it is and not only what it is called; this entry gives the wrong library for that purpose,
  and check.sh reuses the note in the TRUST SURFACE table it prints on success.
targets: [COD-libshrincs-proof-audit, COD-libshrincs-full-theorems]
claimed_severity: informational
severity_argument: >-
  policy/severity.yaml, row informational: clarity or documentation, with no known effect on any
  property. Gate 4 compares printed names only, so the allowlist still admits exactly the same set
  and the gate neither passes nor fails differently. What changes is what a reader is told: the
  published trust-surface table sends an auditor of this one baseline to a file that does not
  contain it.
assumptions:
  - >-
    The proof library in use is the one the review records pin for this tree, and CompCert is the
    3.18 release the locked package set propagates. Both were read at those commits.
  - >-
    I did not run coqc or Print Assumptions, so I did not observe which module the compiled cone
    names. The claim is about the note and the named file, not about the cone.
  - >-
    I checked every file called Axioms.v in the locked proof library tree: the two vendored CompCert
    copies and msl. Only msl declares prop_ext.
evidence: |-
  Reading at the pinned commits. Nothing was built or run.
  1. The entry and the header that gives it its purpose: proof/audit/allowed.txt lines 14-18 and line 26.
  2. CompCert 3.18, lib/Axioms.v, all 51 lines: three extensionality lemmas (L26-43) and one axiom,
     proof_irr (L49). No prop_ext. The same file at tags v3.13, v3.10 and v3.4 also has none.
  3. The locked proof library carries two copies of that file, compcert/lib/Axioms.v and
     compcert_new/lib/Axioms.v. Both end at proof_irr, with no prop_ext.
  4. msl/Axioms.v line 36: "Axiom prop_ext: ClassicalFacts.prop_extensionality", with proof_irr derived
     from it as a lemma at L44-47.
  5. A consistency check that points the same way: the allowlist has no entry for Axioms.proof_irr.
     If the Axioms module in the cone were CompCert's, where proof_irr is an axiom, an entry would be
     needed. In msl, proof_irr is a lemma, so none is.
finder_confidence: 0.9
prior_art: >-
  I read the records on this target in the work packet and searched the repository for earlier work
  on the allowlist. GRV-036691 describes the file's role and the printed table. GRV-036779 shows
  that gate 4 diffs flat short qualids, with this entry as one of its examples, and does not test the
  comment. GRV-036700 answered the same provenance question for the real carrier entry and found it
  correct. GRV-032289 examined the shared short name of the two Axioms modules and repeats this
  entry's attribution as given; it also confirms that the SSProve module declares only R, absord
  and unlock_absord, which removes one candidate. None of them opens the library this entry names.
task: TASK-036465
lease: LSE-060924
---

# allowed.txt names the wrong library for the propositional-extensionality baseline

## What the text says

The allowlist carries ten baseline names, each with a comment. Its
header explains why the comments matter: a name is spelled as
`Print Assumptions` prints it, the shortest unambiguous form, and that
spelling depends on the import context. Two unrelated modules can both
print as `Axioms`. So, the header says, each entry states what it is,
not only what it is called.

The entry for propositional extensionality reads, in part: "CompCert's
compcert.lib.Axioms -- a DIFFERENT Axioms module from Axioms.R's, same
short name".

## The issue

That module has no `prop_ext`. In CompCert 3.18 the file `lib/Axioms.v`
is 51 lines: three extensionality results, all lemmas, and one axiom,
`proof_irr`. The two copies of the same file inside the locked proof
library end the same way. The constant called `prop_ext` is in that
library's own `msl/Axioms.v`. That module also prints as `Axioms`,
which is how the entry can be right about the name clash and wrong
about the owner.

## Does it matter

Not for the gate, which strips the comments and diffs names only. It
matters for the reader: the audit prints a trust-surface table built
from these comments, so an auditor is sent to a file that does not hold
the assumption.

## What would fix it

Name the memory library's `Axioms` module, and keep the warning about
the shared short name, which is correct. Giving the declaration itself
would let a reader confirm the entry without guessing.

## Words I introduce

"The locked proof library" is the separation-logic framework the C side
of this development is verified in, at the commit this review's records
pin. "Vendored copy" means a file the library keeps inside its own tree
instead of taking from the upstream release.

## Where in the code

- The entry and its header: `proof/audit/allowed.txt` L14-L18, L26.
- The gate that uses the names: `proof/audit/check.sh` L128-L146.
- The table that uses the comments: `proof/audit/check.sh` L36-L48.

## How to see it

Open `lib/Axioms.v` in CompCert 3.18 and search for `prop_ext`. There
is no match. Open `msl/Axioms.v` in the locked proof library and search
again: line 36. Then open the two vendored copies of the CompCert file
in that same library and search once more: no match in either.

## Severity

Informational. No property changes and no gate changes. The cost is a
reader's time and the accuracy of a table the project publishes about
its own trust surface.

## Assumptions and limits

I did not compile the proof or run `Print Assumptions`, so I did not
see the name the cone actually prints. My claim is narrower: the module
the comment names does not declare that constant, and exactly one
module in the dependency tree does. If the cone turns out to reach some
other `Axioms` module I did not find, the entry would still not be
CompCert's.

## Method

I read the allowlist and the gate at the pinned proof commit, then the
CompCert file at the 3.18 release commit and at three older tags, then
every file named `Axioms.v` in the locked proof library, through the
hosting API, without cloning or building. I ran nothing.

## Prior work

Earlier records establish the file's role, the shape of the gate and
the provenance of the other `Axioms` entry. None of them opens the
library this entry names. The front matter lists them with what each
one covered.
