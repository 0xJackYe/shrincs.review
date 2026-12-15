---
id: "IMP-famb-simplicity"
type: "implementation"
title: "shrincs-simplicity-verifier (Simplicity, family B)"
summary: "Family-B SHRINCS verification written in Simplicity (Simfony source) for Liquid, with Lamport, WOTS, UXMSS and SPHINCS-style components, stateful and stateless witness examples and an on-Liquid cost report. It ships a prebuilt simfony binary that must never be run."
authors: [274053079, 76100442]
agent:
  tool: "claude"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.7"
  guardrail_encountered: false
created: "2026-12-12"
updated: "2026-12-15"
baseline: "R1"
pins:
  - pin: "PIN-R1-famB-simplicity"
    path: "."
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/tree/9d3791a2331928d6596abf922c5125ffec58aeeb/"
  - pin: "PIN-R1-famB-simplicity"
    path: "docs/shrincs_liquid_benchmarks/performance_report.md"
    lines: "3-9"
    symbol: "parameter line and key sizes"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/docs/shrincs_liquid_benchmarks/performance_report.md#L3-L9"
  - pin: "PIN-R1-famB-simplicity"
    path: "docs/shrincs_liquid_benchmarks/performance_report.md"
    lines: "13-21"
    symbol: "stateful cost table, q = 1, 2, 10, 100"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/docs/shrincs_liquid_benchmarks/performance_report.md#L13-L21"
  - pin: "PIN-R1-famB-simplicity"
    path: "docs/shrincs_liquid_benchmarks/performance_report.md"
    lines: "23-27"
    symbol: "stateless cost row"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/docs/shrincs_liquid_benchmarks/performance_report.md#L23-L27"
  - pin: "PIN-R1-famB-simplicity"
    path: "docs/shrincs_liquid_benchmarks/performance_report.md"
    lines: "29-36"
    symbol: "signing and local verification times, machine line"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/docs/shrincs_liquid_benchmarks/performance_report.md#L29-L36"
  - pin: "PIN-R1-famB-simplicity"
    path: "docs/shrincs_liquid_benchmarks/performance_report.md"
    lines: "39-51"
    symbol: "padding note and the five Liquid transaction links"
    permalink: "https://github.com/BlockstreamResearch/shrincs-simplicity-verifier/blob/9d3791a2331928d6596abf922c5125ffec58aeeb/docs/shrincs_liquid_benchmarks/performance_report.md#L39-L51"
links:
  - type: "cites"
    target: "PIN-R1-famB-simplicity"
    note: "the pin of this implementation"
  - type: "implements"
    target: "SPC-famb-spec-overview"
  - type: "cites"
    target: "FND-005581"
    note: "the report's parameters are the archived FORS+C instance"
  - type: "cites"
    target: "FND-005999"
    note: "hash ops omit H_msg and H_grind; reads the vBytes column as whole-transaction size"
  - type: "cites"
    target: "FND-007710"
    note: "stateless size 4396 against 4392 in types.simf"
  - type: "cites"
    target: "FND-015119"
    note: "report predates the pinned commit's cost changes"
  - type: "cites"
    target: "FND-020268"
    note: "stateful timings name no q and no run count"
  - type: "cites"
    target: "FND-032197"
    note: "q=1 fee and sat/vB imply a different BTC price"
  - type: "cites"
    target: "GRV-004311"
    note: "kWU to vB rounding and growth per step of q"
license: "MIT"
---

# shrincs-simplicity-verifier (Simplicity, family B)

- **Repository:** `BlockstreamResearch/shrincs-simplicity-verifier` at `9d3791a2331928d6596abf922c5125ffec58aeeb`
  (CC0-1.0).
- **Contents:** `.simf` programs for Lamport and WOTS, `shrincs/shrincs.simf` with `unbalanced_xmss.simf`, and a
  `sphincs/` directory for the stateless path. There are example witnesses for stateful and stateless spends, and
  scripts that preprocess with `mcpp`.
- **Measurements:** `docs/shrincs_liquid_benchmarks/performance_report.md` gives signature sizes, virtual bytes, hash
  counts, weights, fees and local times on Liquid for a SHRINCS-L variant; units and scope are traced below.
- **Safety note:** the repository contains a prebuilt Mach-O `simfony` binary. The review pin says never run it
  (protocol F3).
- **Reference:** links `IMP-famb-cpp` as the implementation it follows.

## Measurements: the Liquid cost report and its units

Source: `docs/shrincs_liquid_benchmarks/performance_report.md` at the pinned commit (blob `5f953630`). Upstream history
shows the file last changed on 2026-02-16; the pinned commit is dated 2026-10-01 and changed the `.simf` programs, so the
cost figures describe the February programs, not necessarily the pinned code (FND-015119). The report covers the
archived FORS+C instance the verifier implements (FND-005581), not the current SHRINCS-L column.

Where things are in the file:

- line 3: parameter line (`n=16, w=4, l=64, S_wn=140, h_sf=207, h_sl=24, d=2, k=6, a=22`); lines 5-9: key sizes in
  bytes (seed 48, secret key 96, public key 32).
- lines 13-21: stateful table for q = 1, 2, 10, 100; lines 25-27: one stateless row.
- lines 29-36: four times in milliseconds and a machine line.
- line 39: note that the transactions were padded so that their size matches the computation they spend; lines 41-51:
  links to five Liquid transactions. This node did not open them.

What each column measures:

| Column | Unit and meaning | Check |
|---|---|---|
| size, bytes | signature length in bytes | stateful rows are 1,076 + 16q; stateless 4,396 against 4,392 in `types.simf` (FND-007710) |
| witness, vBytes | virtual bytes V | in every row V = ceil(W / 4), with W the weight in the kWU column |
| hash ops | count of hash calls | 54 + q stateful, 247 stateless; leaves out H_msg and H_grind (FND-005999) |
| kWU | thousands of weight units | three decimals, so W is a whole number of weight units |
| fee, $ | US dollars | no BTC price and no date given |
| sat/vB | fee rate, two decimals | fee in sat is about rate times V |

The report does not say whether W counts only the witness or the whole padded transaction. FND-005999 reads it as the
whole transaction. Because of the padding on line 39, V follows computational cost, not signature length: the
signature grows 16 bytes per step of q while V grows 5, 21 and 19.17 vB per step over the three intervals (GRV-004311).

### Worked conversion, q = 1 (line 15)

1. W = 37.755 kWU x 1,000 = 37,755 WU.
2. 37,755 / 4 = 9,438.75, rounded up to 9,439 vB, the printed value.
3. Fee = 0.11 sat/vB x 9,439 vB, about 1,038 sat (0.00001038 L-BTC).
4. $0.6 / 0.00001038 BTC is about $57,800 per BTC.

The same steps for all five rows (my own arithmetic on the printed values):

| Row | W (WU) | W / 4 | V printed | 4V - W | fee (sat) | implied $ per BTC |
|---|---:|---:|---:|---:|---:|---:|
| q = 1 | 37,755 | 9,438.75 | 9,439 | 1 | 1,038 | 57,787 |
| q = 2 | 37,774 | 9,443.5 | 9,444 | 2 | 1,228 | 66,790 |
| q = 10 | 38,445 | 9,611.25 | 9,612 | 3 | 961 | 70,745 |
| q = 100 | 45,345 | 11,336.25 | 11,337 | 3 | 1,247 | 71,367 |
| stateless | 92,450 | 23,112.5 | 23,113 | 2 | 2,311 | 68,792 |

The rounding check holds for every row. The dollar column does not convert at one price. With half a cent and half of
0.01 sat/vB of rounding, q = 1 allows $54,814 to $61,044 per BTC, while the other four rows overlap only in
$67,881 to $69,886 (FND-032197). Reading "$0.6" as rounded to ten cents still gives at most about $65,584, below
that overlap. Use the kWU and V columns for cost; treat the dollar column as approximate.

### Scope of the timing rows (lines 29-36)

- Stateful signing 3,742.92 ms, stateful verification (local) 0.015506 ms, stateless signing 17,974.8 ms, stateless
  verification (local) 0.073762 ms. The machine line names only an Intel Core i5 and 16 GB of RAM.
- The pinned tree holds `.simf` programs, witness files, `mcpp` and `simfony run` scripts and a Makefile. It holds no
  signing code and no timing harness, and the report does not name the program it timed. These times are therefore
  not reproducible from the pin.
- The two verification times are local wall-clock figures. They are not Liquid costs and are not comparable with
  the kWU column. The stateful times name no q and no run count (FND-020268).
