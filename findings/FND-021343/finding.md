---
id: "FND-021343"
type: "finding"
title: "shrincs-bench model/measure_constants.py appends to stale {name}.log files in --logdir, corrupting script_check_ranges and parse_bench_log"
summary: "In jonasnick/shrincs-bench model/measure_constants.py, measure() reuses --logdir (default 'logs') without clearing existing {name}.log files; bitcoind appends to -debuglogfile, causing stale log lines to abort check_script_checks() or leak timings into parse_bench_log()."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "supervised"
  operator_reviewed: false
  protocol_version: "0.3.4"
  subagents:
    - model: "gemini-4-neon-medium"
      tool: "antigravity"
      role: "Wave 67 Sniper C GSR Bench Yuvadm Vectors Audit"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-024369"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low severity under policy/severity.yaml: a benchmark harness bug in model/measure_constants.py that causes false aborts or corrupted per-block timings when re-running with the default --logdir, without affecting cryptographic security."
targets:
  - "IMP-impl-bench"
assumptions:
  - "Operator runs measure_constants.py measure more than once using the default --logdir ('logs') or any reused log directory."
evidence: "Static verification of model/measure_constants.py lines 406-410, 451-452, 487-499, 518-555, and 702 in jonasnick/shrincs-bench commit 13dd66d11acad092b0bf2dae64c511eb5570bd67."
finder_confidence: 0.94
prior_art: "Distinct from FND-006749/FND-006819 (verifier/run_bench.sh results.jsonl), FND-006882 (invalidateblock try/finally and --rounds <= 0), and FND-020785 (--blocks/--margin validation and bitcoind leak); no prior finding covers stale {name}.log append corruption in measure_constants.py."
pins:
  - pin: "PIN-R1-impl-bench"
    path: "model/measure_constants.py"
    lines: "406-410"
    symbol: "Node.start (-debuglogfile)"
    permalink: "https://github.com/jonasnick/shrincs-bench/blob/13dd66d11acad092b0bf2dae64c511eb5570bd67/model/measure_constants.py#L406-L410"
  - pin: "PIN-R1-impl-bench"
    path: "model/measure_constants.py"
    lines: "451-452"
    symbol: "measure logdir creation"
    permalink: "https://github.com/jonasnick/shrincs-bench/blob/13dd66d11acad092b0bf2dae64c511eb5570bd67/model/measure_constants.py#L451-L452"
  - pin: "PIN-R1-impl-bench"
    path: "model/measure_constants.py"
    lines: "487-499"
    symbol: "measure run loop invoking parse_bench_log and script_check_ranges"
    permalink: "https://github.com/jonasnick/shrincs-bench/blob/13dd66d11acad092b0bf2dae64c511eb5570bd67/model/measure_constants.py#L487-L499"
  - pin: "PIN-R1-impl-bench"
    path: "model/measure_constants.py"
    lines: "518-555"
    symbol: "parse_bench_log, script_check_ranges, and check_script_checks"
    permalink: "https://github.com/jonasnick/shrincs-bench/blob/13dd66d11acad092b0bf2dae64c511eb5570bd67/model/measure_constants.py#L518-L555"
  - pin: "PIN-R1-impl-bench"
    path: "model/measure_constants.py"
    lines: "702-702"
    symbol: "--logdir default ('logs')"
    permalink: "https://github.com/jonasnick/shrincs-bench/blob/13dd66d11acad092b0bf2dae64c511eb5570bd67/model/measure_constants.py#L702"
links:
  - type: "about"
    target: "IMP-impl-bench"
claim: "In jonasnick/shrincs-bench at commit 13dd66d11acad092b0bf2dae64c511eb5570bd67, model/measure_constants.py defaults --logdir to 'logs' (L702) and creates it with os.makedirs(logdir, exist_ok=True) (L451-452) without truncating or removing pre-existing {name}.log files before starting bitcoind with -debuglogfile={logfile} (L406-410, L487-499). Because bitcoind appends to -debuglogfile and neither parse_bench_log() nor script_check_ranges() (L518-555) resets on a new session, re-running measure with a reused --logdir causes stale transitions at height in (first, last] to falsely fail check_script_checks() and causes incomplete or missing blocks from prior runs to corrupt parse_bench_log() timings."
---

## What the text says

In `shrincs-bench`, `model/measure_constants.py` sets `--logdir` to `"logs"` by default (line 702), creates the directory with `os.makedirs(logdir, exist_ok=True)` (lines 451–452), starts `bitcoind` with `-debuglogfile={logfile}` for each run `{name}.log` (lines 406–410, 487–499), and parses that file with `parse_bench_log` and `script_check_ranges` / `check_script_checks` (lines 518–555).

## The issue

`measure()` never deletes or truncates an existing `{name}.log` file before starting `bitcoind`. Because Bitcoin Core opens `-debuglogfile` in append mode, any second invocation using the default `--logdir` (or any reused directory) appends the new session onto the old log. Neither `parse_bench_log` nor `script_check_ranges` clears state on a new `bitcoind` startup banner.

## Does it matter

Low severity. Re-running benchmarks with the default `--logdir` causes two concrete failures:
1. If an earlier run toggled script checks at `first_old` inside `(first, last]` (for example, after increasing `--blocks` or lowering `--margin`), `script_check_ranges` includes the stale transition and `check_script_checks` returns `False`, aborting `constants()` on a valid run.
2. If a prior run exited mid-block before logging `Connect block:` (`total`), its partial `cur` timing dict leaks stale stage timings into the first block of the new run, and any missing block silently reuses stale timings from the old run.

## What would fix it

Remove or truncate `log` (for example, `if os.path.exists(log): os.remove(log)`) immediately before calling `node.start(log, extra)` in `measure()`.

## Words I introduce

None.

## Detailed Technical Analysis

In `jonasnick/shrincs-bench` (`13dd66d11acad092b0bf2dae64c511eb5570bd67`), `model/measure_constants.py`:
- Lines 451–452 and 702 reuse `logs/{name}.log` across invocations without clearing old logs.
- Lines 518–534 (`parse_bench_log`) iterate linearly over the entire file, retaining `cur` across lines until `key == "total"` and overwriting `blocks[height]`.
- Lines 537–554 (`script_check_ranges` and `check_script_checks`) scan all `Disabling`/`Enabling` lines from the start of the file; any stale transition with `first < height <= last` triggers `return False`.

## Method

A research subagent (`antigravity` using `gemini-4-neon-medium`) audited `model/measure_constants.py` in `jonasnick/shrincs-bench` and cross-checked prior findings; the primary agent verified every cited line range and checked prior work.
