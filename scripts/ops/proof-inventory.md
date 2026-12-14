# Lean and Rocq source inventory

Use this optional, offline step to locate declarations for the work in issue #305. It reads an existing local Git object database at the selected commit. It does not build the project or run either prover.

## Run

Pick the repository, full commit and path from the same baseline pin. For example, with `REPO` set to an existing local repository, `COMMIT` set to the full commit ID and `SUBTREE` set to the directory or file being examined, run the following from the review repository.

```sh
bun scripts/ops/proof-inventory.ts "$REPO" "$COMMIT" "$SUBTREE"
```

The path is literal and relative to the repository root. Omit it to include all tracked `.lean` and `.v` files at that commit. Prefer a path when the pin covers just part of the tree. Where a pin lists a single file, selecting its parent directory broadens the inventory.

The command reads Git objects with replacements and on-demand fetching disabled. Edits in the working tree have no effect. It writes a single JSON document to standard output. Each Git invocation has a 64 MiB output limit. Use narrower paths for a larger project. An unresolved commit, an empty file selection, a selected source symlink, invalid UTF-8 or an unterminated comment or string produces a nonzero exit and no partial report.

## Read the output

The top level contains `format` (`proof-inventory-v1`), `commit` and `sources` in Git tree order. Each source carries a path, the Git blob ID, the language and three lists. Locations are one-based.

| List | Interpretation |
| --- | --- |
| `declarations` | The kind, written name with enclosing namespaces or modules, and line of the declaration keyword. Grouped Rocq binders use each name's line. Anonymous declarations have a null name. |
| `imports` | Module spellings and lines from Lean imports and Rocq require commands. A theorem named in one module may be declared in another. |
| `markers` | Individual token occurrences and lines, including proof placeholders, axiom declarations and selected attributes. Read them in context. A statement supplied for comparison may deliberately leave its proof blank. |

Keep the pin, source path, blob and line together when citing a result. The report contains names and locations and omits proof bodies. It does not itself establish the relationship between the chosen commit and a baseline pin.

## Limits

This is a lexical index. It recognizes common Lean declaration heads at line boundaries and Rocq sentences with a leading declaration keyword. It does not expand macros, derive generated names, resolve notation or identify every member of a compound command. Quoted syntax and custom commands may give extra or missing entries. Names reflect the source spelling, including private names, and may differ from kernel names.

To assess a theorem, compare its statement with the relevant source edition. Check any proof with the appropriate pinned toolchain and record the assumptions observed by that run. Neither the number of declarations nor the absence of a marker establishes proof completeness.

Run the focused tests with `bunx vitest run scripts/test/proof-inventory.test.ts`. The tests use original snippets and local, temporary Git repositories.
