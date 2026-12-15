---
id: "COD-rel-ff-frontier-device-rates"
type: "code-location"
title: "Signing frontier: device time estimates and bytes per extra second (shrincs-plus-research)"
summary: "The step in the related-work signing frontier that turns each budget step into per-device seconds and bytes per extra second, writes them to marginals.tsv, and prints them in REPORT.md. A blank TSV cell, or a negative value in seconds in the report, marks a step that saves time as well as bytes."
authors: [43611813]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.7"
  subagents: []
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
baseline: "R1"
pins:
  - pin: "PIN-R1-rel-ff"
    path: "proposal/background/signing-frontier/reproduce.py"
    lines: "22-24"
    symbol: "DEVICES (cited draft signing time per device, seconds)"
    permalink: "https://github.com/FF-GardenFn/shrincs-plus-research/blob/5d977118e6d6629b46dfd205d32a4c7fc0fc35d0/proposal/background/signing-frontier/reproduce.py#L22-L24"
  - pin: "PIN-R1-rel-ff"
    path: "proposal/background/signing-frontier/reproduce.py"
    lines: "75-111"
    symbol: "export (marginals.tsv header L83-84, conversion L93-100, writes L101-102)"
    permalink: "https://github.com/FF-GardenFn/shrincs-plus-research/blob/5d977118e6d6629b46dfd205d32a4c7fc0fc35d0/proposal/background/signing-frontier/reproduce.py#L75-L111"
  - pin: "PIN-R1-rel-ff"
    path: "proposal/background/signing-frontier/render.py"
    lines: "29-34"
    symbol: "report: headline bytes-per-second sentence"
    permalink: "https://github.com/FF-GardenFn/shrincs-plus-research/blob/5d977118e6d6629b46dfd205d32a4c7fc0fc35d0/proposal/background/signing-frontier/render.py#L29-L34"
  - pin: "PIN-R1-rel-ff"
    path: "proposal/background/signing-frontier/render.py"
    lines: "103-120"
    symbol: "report: timing anchors, rate formula and the per-floor marginal-rate tables"
    permalink: "https://github.com/FF-GardenFn/shrincs-plus-research/blob/5d977118e6d6629b46dfd205d32a4c7fc0fc35d0/proposal/background/signing-frontier/render.py#L103-L120"
  - pin: "PIN-R1-rel-ff"
    path: "proposal/background/signing-frontier/REPORT.md"
    lines: "7"
    symbol: "generated report: headline bytes-per-second estimate"
    permalink: "https://github.com/FF-GardenFn/shrincs-plus-research/blob/5d977118e6d6629b46dfd205d32a4c7fc0fc35d0/proposal/background/signing-frontier/REPORT.md#L7"
  - pin: "PIN-R1-rel-ff"
    path: "proposal/background/signing-frontier/REPORT.md"
    lines: "65-113"
    symbol: "generated report: timing anchors, rate formula and the two marginal-rate tables"
    permalink: "https://github.com/FF-GardenFn/shrincs-plus-research/blob/5d977118e6d6629b46dfd205d32a4c7fc0fc35d0/proposal/background/signing-frontier/REPORT.md#L65-L113"
links:
  - type: "part-of"
    target: "IMP-rel-ff"
  - type: "cites"
    target: "PIN-R1-rel-ff"
    note: "the pin of this code"
  - type: "cites"
    target: "SPC-stateless-parameters"
    note: "the draft whose mean signing cost is the time anchor"
license: "MIT"
---

# Signing frontier: device time estimates and bytes per extra second (shrincs-plus-research)

Where the related-work signing frontier of `FF-GardenFn/shrincs-plus-research` (pin `PIN-R1-rel-ff`, commit
`5d977118`) turns each step between signing budgets into per-device time estimates, and how those numbers reach
the TSV and the report. Structural description in my own words; the study itself is not reviewed here, and no
code was run (protocol F2). The pin record lists no paths, so the pins carry no blob hashes. The blobs at the
commit, from the repository tree, are `reproduce.py` `a4816865…`, `render.py` `8ab8ac55…`, `REPORT.md`
`12f58ce6…` and `marginals.tsv` `504c4b65…`.

## The conversion

`DEVICES` (`reproduce.py` L22-24) holds one cited time per device: the draft's stateless signing time, fastest
build on one core, in seconds (Pi Zero 2 W 1.93, Pi Zero 3.91, ESP32-P4 4.89, ESP32-S3 5.79, RP2350 7.71).
`D['mean']` is the draft's mean signing cost in SHA-256 compressions, which `check.py` pins at 1,707,229 after
rounding.

For each regime, reuse floor and budget step, `export` (L93-100) compares a row with the previous budget, or
with the draft for the 1× row, and computes:

| Column in `marginals.tsv` | Formula | Unit |
| --- | --- | --- |
| `bytes_saved` | previous bytes − this row's bytes | bytes |
| `delta_mean_cmp` | this mean − previous mean | SHA-256 compressions |
| `estimated_mean_s_<device>` | t × mean / `D['mean']` | seconds |
| `delta_s_<device>` | t × `delta_mean_cmp` / `D['mean']` | seconds, signed |
| `bytes_per_extra_s_<device>` | `bytes_saved` / `delta_s` if `delta_s` > 0, else empty | bytes per second |

Every time is the device's own draft time scaled by a ratio of compressions. The report says so itself: these are
estimates that assume each device keeps its draft time per compression, not measurements of new implementations
(`render.py` L105-110).

## Blank cells

A `bytes_per_extra_s` cell is empty when `delta_s` is zero or negative, that is when the new parameters sign
faster on average as well as producing a shorter signature, so there is no extra second to price. Because every
device time is positive, the sign of `delta_s` is the same for all five devices, so a row has either five
rates or five blanks. At this commit 8 of the 36 rows have blanks: the draft→1× step in all three regimes at both
floors, V0 1.25→1.5× at the 2.237718-bit floor, and V1 1.25→1.5× at the zero floor. None has `delta_s` exactly 0.

`render.py` (L118) prints a blank as the negative time instead, `−<|Δt|> s` with three decimals, so in
`REPORT.md` the same cell reads as time saved. Since it always writes a minus sign, a step with `delta_s` exactly
0 would show as `−0.000 s`; no row at this commit hits that case.

## Worked examples and endpoint check

Taken from `marginals.tsv` at the commit and recomputed by hand:

- **Seconds (`estimated_mean_s`).** V2, 1× → 1.25×, 2.237718-bit floor, Pi Zero 2 W: the row's mean is about
  1,996,745 compressions, so 1.93 × 1,996,745 / 1,707,229 ≈ 2.2573 s (the TSV has 2.257294304).
- **Signed seconds (`delta_s`).** Same step: `delta_mean_cmp` = 327,634.34, so 1.93 × 327,634.34 / 1,707,229
  ≈ 0.37039 s; on the RP2350, 7.71 × the same ratio ≈ 1.47963 s.
- **Bytes per second.** Same step: 176 bytes saved, so 176 / 0.370386 ≈ 475.18 B/s on the Pi Zero 2 W and
  176 / 1.479626 ≈ 118.95 B/s on the RP2350. For V2 3× → 4× at the same floor, 98 / 2.318541 ≈ 42.27 and
  98 / 9.262152 ≈ 10.58.
- **A blank cell.** V0, draft → 1×, zero floor: `delta_mean_cmp` = −183,699.01, so `delta_s` ≈ −0.20767 s on the
  Pi Zero 2 W and −0.82960 s on the RP2350, and all five rate cells are empty.

Endpoint: `REPORT.md` L7 states 475 and 119 B/s for the 1× → 1.25× step and 42 and 11 for 3× → 4×, which are the
rates above rounded to whole numbers (`render.py` L29-34). The zero-floor table (L69-90) shows the blank row as
`−0.208 s` for the Pi Zero 2 W and `−0.830 s` for the RP2350, which are the `delta_s` values above.
