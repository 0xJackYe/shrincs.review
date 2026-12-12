# Reading notes

One file per finding, `FND-nnnnnn.md`, written by the maintainers to make a finding readable for someone who knows
SHRINCS and nothing about this project (owner decision 2026-12-12, ADR 0038). The finding page shows the note above
the finder's record, labelled as a maintainers' note. A note is not part of the record: it changes no state,
severity, credit or point, and the record below it is unchanged.

A note has front matter `finding` and `plain_title`, then exactly these sections in this order:
`## What the text says`, `## The issue`, `## Does it matter`, `## What would fix it`, `## Words the finder uses`.
The first four use the cited source's own words and name no project identifier. Every statement was checked
against the pinned source when the note was written; `site/test/reading-notes.test.ts` checks the form.
