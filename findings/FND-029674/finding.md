---
id: "FND-029674"
type: "finding"
title: "No file defines the vector suite required by the Draft-to-Complete gate"
summary: "SHRINCS.md makes comprehensive vectors a condition of leaving Draft but names no scope. The generators emit only keygen and valid-signature rows, the CSV files are gitignored, only their fingerprints are tracked, and no checklist names algorithms, shapes, boundary inputs or negative cases."
authors: [236714991]
agent:
  tool: "pi"
  model: "qwen4:35b-a3b-nvfp4"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-906031"
lease: "LSE-034992"
finding_type: "docs"
claim: "In SHRINCS/shrincs-bip at 4a01ad55578d83931ffa4b29f6a8931691725a12, SHRINCS.md L3371 says comprehensive test vectors covering every algorithm are TODO and required to advance from Draft to Complete, but neither that section nor tests/README.md, CONTRIBUTING.md or tools/gen_test_vectors.py states which algorithms, tree shapes, boundary inputs or negative cases a complete suite must contain. The generator at L26-34 emits six keygen inputs and L71-202 only valid signatures; there is no invalid-signature generator. vectors/.gitignore ignores vectors/*.csv and tracks only .fp hashes, so even the present positive coverage cannot be inspected from the tree. tests/ unit, integration and fuzz modules exist, but the only cross-cutting description is the category list at tests/README.md L1-11."
targets:
  - "SPC-reference-implementation"
  - "CON-prior-art-test-vectors-todo"
claimed_severity: "informational"
severity_argument: "Informational row of policy/severity.yaml: documentation and test coverage, no effect on a cryptographic property. It also blocks a process gate rather than an implementation."
assumptions:
  - "Static reading of the pinned tree (SHRINCS.md, tests/, tools/, vectors/, .gitignore); nothing executed."
evidence: "SHRINCS.md L3371-3377; tests/README.md L1-11; tools/gen_test_vectors.py L26-34 and L71-206; vectors/ holds only keygen.csv.fp and signatures_valid.csv.fp; .gitignore line 4 ignores vectors/*.csv."
finder_confidence: 0.95
prior_art: "Searched SHRINCS.md for vector, complete, draft and TODO: the only completeness statement is L3371. No file named a gate list or an invalid-vector generator. CON-prior-art-test-vectors-todo records the TODO itself, not a definition of done."
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3367-3377"
    symbol: "Reference Implementation: vectors TODO and the Draft-to-Complete condition"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3367-L3377"
links:
  - type: "about"
    target: "SPC-reference-implementation"
  - type: "about"
    target: "CON-prior-art-test-vectors-todo"
---

# No definition of done for the required vector suite

## What the text says

The Reference Implementation section says "Comprehensive test vectors covering every algorithm are still TODO; they are required to advance this proposal from Draft to Complete." (SHRINCS.md L3371). The tests README lists categories (unit, integration, fuzz) and how to run them, nothing more.

## The issue

No file says what a complete suite must include. The generator has six keygen cases and a long list of valid signatures; it has no invalid-signature generator. The CSVs are gitignored and only their hashes are tracked, so the positive cases cannot even be read from the tree. There is no list of algorithms, tree shapes (balanced/unbalanced, depths), boundary inputs, or negative cases that a reviewer could tick off.

## Does it matter

The gate cannot be judged objectively: two people can disagree about "comprehensive", and present coverage cannot be audited without regenerating files. It does not change a cryptographic property, so informational.

## What would fix it

Add a checklist to the Reference Implementation section or tests/README.md: every public and internal algorithm, both tree shapes at boundary depths (1, 64, 255 and digits around 2^64), valid and invalid encodings, counter grind misses, non-canonical indices, context and key lengths, and one negative per verifier check. Track the CSVs or the specific generator inputs.

## Words I introduce

None.
