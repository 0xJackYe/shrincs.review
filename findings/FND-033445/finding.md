---
id: "FND-033445"
type: "finding"
title: "Uncaught UniValue exception in OptionsModel::Init on non-string 'lang' aborts Qt"
summary: "In bitcoin-dev (src/qt/optionsmodel.cpp:160-165; bitcoin.cpp:651), OptionsModel::Init calls SettingToString(getPersistentSetting(\"lang\")) before its try/catch block and before GuiMain's try block. A non-string 'lang' (e.g. [] or {}) in settings.json aborts bitcoin-qt with SIGABRT."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R3"
task: "unsolicited-finding"
lease: "LSE-039982"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: guaranteed std::terminate() / SIGABRT startup crash from a single malformed 'lang' JSON value in settings.json, completely bypassing Bitcoin-Qt's corrupt-settings diagnostic dialog."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, OptionsModel::Init (src/qt/optionsmodel.cpp:163) calls SettingToString(node().getPersistentSetting(\"lang\"), \"\") before its try/catch block at L216-229, and GuiMain (src/qt/bitcoin.cpp:651) invokes createOptionsModel before its try block at L660; any JSON array/object 'lang' value throws uncaught std::runtime_error -> std::terminate() (SIGABRT)."
targets:
  - "IMP-net-node"
assumptions:
  - "settings.json contains a non-string 'lang' value such as {\"lang\": []} or {\"lang\": {}} and the user launches bitcoin-qt."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/qt/optionsmodel.cpp L160-165, L216-229, src/common/args.cpp L528-540, and src/qt/bitcoin.cpp L238-257, L651-660 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for OptionsModel::Init and getPersistentSetting; zero matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/qt/optionsmodel.cpp` (lines 216–229), `OptionsModel::Init(bilingual_str& error)` wraps `getOption(option)` in `try { ... } catch (const std::exception& e)` so type mismatches in `settings.json` return `false` and display a graceful corrupt-settings dialog. However, line 163 calls `SettingToString(node().getPersistentSetting("lang"), "")` (and line 165 calls `checkAndMigrate()`) *before* that `try/catch` block. In `src/qt/bitcoin.cpp` (line 651), `GuiMain()` calls `app.createOptionsModel(...)` *before* `GuiMain()`'s `try` block starts at line 660.

## The issue

When `settings.json` contains a JSON array `[]` or object `{}` for `"lang"`, `SettingToString()` (`src/common/args.cpp:528-535`) falls through to `value.get_str()`, throwing `std::runtime_error("JSON value is not a string as expected")`. Because neither `OptionsModel::Init()` (at line 163) nor `GuiMain()` (at line 651) has entered a `try` block, the exception is completely uncaught.

## Does it matter

A single malformed `"lang": []` or `"lang": {}` entry in `settings.json` immediately aborts `bitcoin-qt` at startup with `std::terminate()` (`SIGABRT`), bypassing the corrupt-settings recovery dialog.

## What would fix it

Move `language = ...` and `checkAndMigrate()` inside the `try/catch (const std::exception& e)` block in `OptionsModel::Init()` (or read `"lang"` via `getOption(Language)` inside lines 216–229), returning `false` with `error` populated on type mismatch.

## Words I introduce

- **Pre-try-block settings crash**: Reading a persistent `settings.json` value before `OptionsModel::Init()` and `GuiMain()` enter their `try/catch` handlers, turning a JSON type mismatch into `std::terminate()`.

## Detailed Analysis

### Code Path

1. `GuiMain` (`src/qt/bitcoin.cpp:651`) calls `app.createOptionsModel()` before `try` at L660.
2. `OptionsModel::Init` (`src/qt/optionsmodel.cpp:163`) calls `SettingToString(node().getPersistentSetting("lang"), "")` before `try` at L216.
3. `SettingToString` (`src/common/args.cpp:535`) calls `value.get_str()` on `VARR`/`VOBJ` -> uncaught `std::runtime_error` -> `SIGABRT`.

### Reproduction Steps

1. Put `{"lang": []}` in `<datadir>/settings.json`.
2. Launch `bitcoin-qt`: immediately aborts with `std::terminate()` (`SIGABRT`) at `optionsmodel.cpp:163`.

