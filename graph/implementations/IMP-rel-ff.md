---
id: "IMP-rel-ff"
type: "implementation"
title: "Related work: the shrincs-plus-research repository"
summary: "Research material from the shrincs.golf contest, extended from 9 December 2026 to the Bitcoin upgrade proposal: smaller stateless signatures measured at the draft's own costs, such as mixed layers at 5,131 bytes against 5,777, and a shared top certificate across inputs. Unaudited; related work only."
authors: [274053079]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
created: "2026-12-12"
updated: "2026-12-12"
baseline: "R1"
pins:
  - pin: "PIN-R1-rel-ff"
    path: "."
    permalink: "https://github.com/FF-GardenFn/shrincs-plus-research/tree/5d977118e6d6629b46dfd205d32a4c7fc0fc35d0/"
links:
  - type: "cites"
    target: "PIN-R1-rel-ff"
    note: "the pin of this implementation"
  - type: "cites"
    target: "IMP-rel-golf"
  - type: "cites"
    target: "SPC-stateless-parameters"
    note: "the draft parameters it measures against"
license: "MIT"
---

# Related work: the shrincs-plus-research repository

- **Repository:** `FF-GardenFn/shrincs-plus-research` at `5d977118e6d6629b46dfd205d32a4c7fc0fc35d0` (Apache-2.0).
  Pinned as related work only.
- **Origin:** five days of work (3-7 December 2026) on the `IMP-rel-golf` contest. Four entries are marked as verified
  by the organiser; the rest is the authors' own unaudited work.
- **Proposal research (since 9 December):**
  - **Mixed layers:** a stateless signature of 5,131 bytes against the draft's 5,777. It is implemented, measured
    lower on every cost the authors checked, and has a slightly larger reuse margin. It is not the standardised
    algorithm.
  - **Shared top certificate:** several inputs signed with one key share the top one-time signature, saving 704 bytes
    per added input.
  - **Cost studies:** of signature bytes against signing work.
- **Relevance:** direct input to the stateless parameter choice (`SPC-stateless-parameters`) and to the Delving thread
  on reducing the stateless SHRINCS signature size.
