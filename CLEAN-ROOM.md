# Clean-Room Provenance

`shrincs.review` was built from scratch under a clean-room process. No code, text, styling, or visual assets were
copied or forked from other review platforms.

## How the platform was built

1. **Public observation only:** Observers who never wrote implementation code noted only the high-level public
   behavior of similar collaborative review sites on 2026-12-10, without reading their source code, scripts, or
   stylesheets.
2. **Original specification:** An original functional specification was written in fresh wording and audited twice to
   confirm zero copied phrasing.
3. **Independent implementation:** Fresh builders working on a clean environment received only the original functional
   specification, target library baseline, and infrastructure design—and authored all MIT-licensed platform code,
   contributor instructions, templates, and website copy from scratch.
4. **Automated similarity check:** Before launch, an automated n-gram check verified that no reference phrasing appeared
   in our contributor instructions, templates, or site copy.

## Summary of roles

| Date | Role | Materials accessed | Allowed to write platform code? |
|---|---|---|---|
| 2026-12-10 | Project Owner | Defined project goals and governance decisions | Reviews and approves PRs; any code written by the owner is reviewed by a clean-side reviewer |
| 2026-12-10 | Specification & Audit Reviewers | Project goals, public-behavior notes, and original design specs (verified no copied phrasing) | No |
| 2026-12-10 | Public-Behavior Observers | Public web pages and public GitHub metadata only (no source code or assets) | No |
| 2026-12-10 | Target Library Surveyors | Public SHRINCS upstream repositories only | Yes (subject to link-and-pin rules) |
| 2026-12-10 | Infrastructure Authors | Project goals and read-only AWS inventory | Yes |
| Build phase | Clean-Side Implementers | Original functional, baseline, and infrastructure specifications only | **Yes** — sole authors of all platform code, templates, and site copy |

## Third-party SHRINCS repositories

Separately from the platform itself, external SHRINCS libraries and specifications are referenced by pinned commit (and
mirrored only in separate organizational mirror repositories under their original licenses), never copied into this
repository. See [baseline/THIRD_PARTY.md](baseline/THIRD_PARTY.md).
