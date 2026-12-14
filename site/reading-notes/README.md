# Reading notes

A finding can have one reading note from the maintainers. Write for someone who knows SHRINCS and nothing about
this project (owner decision 2026-12-12). When a note exists, the finding page labels it as a maintainers' note
above the finder's record. The record is unchanged. The note has no effect on state, severity, credit or points.

[ADR 0038](../../docs/adr/0038-plain-writing-rule.md) describes these notes for existing findings.
For the opening sections in a new finding, use [the contributor guide](../../CONTRIBUTING.md).
The fifth heading and the word limit differ.

## File and sections

Use `site/reading-notes/FND-nnnnnn.md` for a finding in the repository. Set `finding` in the front matter to the
identifier in the filename and provide a short `plain_title`. Use exactly these five headings in order, with text
under each one.

- `## What the text says`
- `## The issue`
- `## Does it matter`
- `## What would fix it`
- `## Words the finder uses`

Use the cited source's own words in the first four sections and check each statement against the pinned source.
Keep those sections to 40–260 words in total and leave out code blocks. Keep project identifiers out of those
sections and the plain title. The title limit is 110 characters.

The [note reader](../src/lib/reading-notes.ts) checks the filename, front matter and section structure.
The [reading note tests](../test/reading-notes.test.ts) check finding IDs, length and wording. They cannot
check a statement against its source.
