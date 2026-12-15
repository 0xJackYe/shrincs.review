---
id: "FND-032819"
type: "finding"
title: "SQLiteBatch::SetupSQLStatements leaks sqlite3_stmt* on failure, triggering std::terminate"
summary: "In bitcoin-dev (src/wallet/sqlite.cpp:150-189,383-390), SetupSQLStatements throws from SQLiteBatch ctor on partial prepare failure without finalizing earlier sqlite3_stmt* handles, so SQLiteDatabase::Cleanup() noexcept -> Close() gets SQLITE_BUSY and calls std::terminate()."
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
lease: "LSE-039191"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: any transient prepare error in SetupSQLStatements permanently poisons the SQLiteDatabase handle so unloading the wallet or shutting down deterministically crashes bitcoind via std::terminate() (SIGABRT)."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, SQLiteBatch::SetupSQLStatements (src/wallet/sqlite.cpp:150-169) called from SQLiteBatch::SQLiteBatch (L409-416) throws std::runtime_error on partial prepare failure without finalizing previously prepared sqlite3_stmt* pointers (and C++ does not run ~SQLiteBatch), so SQLiteDatabase::Cleanup() noexcept (L176-189) -> Close() (L383-390) receives SQLITE_BUSY, throws out of noexcept, and invokes std::terminate()."
targets:
  - "IMP-net-node"
assumptions:
  - "sqlite3_prepare_v2 succeeds for m_read_stmt and fails (e.g., SQLITE_NOMEM, SQLITE_IOERR, or SQLITE_CORRUPT) for a subsequent statement in SQLiteBatch::SetupSQLStatements(), and the wallet is later unloaded or shut down."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/wallet/sqlite.cpp L150-189, L383-390, and L409-416 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for SetupSQLStatements and SQLiteDatabase::Cleanup; distinct from wallet-sqlite-autorollback-sigabrt (which covers TxnAbort/force_conn_refresh)."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/wallet/sqlite.cpp` (lines 409–416), `SQLiteBatch::SQLiteBatch()` invokes `SetupSQLStatements()` (lines 150–169), which sequentially prepares five raw `sqlite3_stmt*` handles (`m_read_stmt`, `m_insert_stmt`, `m_overwrite_stmt`, `m_delete_stmt`, `m_delete_prefix_stmt`). If any `sqlite3_prepare_v2` call fails, line 164 throws `std::runtime_error`. When the wallet is unloaded or destroyed, `SQLiteDatabase::~SQLiteDatabase()` calls `SQLiteDatabase::Cleanup() noexcept` (lines 176–189), which calls `Close()` (lines 383–390); if `sqlite3_close(m_db) != SQLITE_OK`, `Close()` throws `std::runtime_error` (lines 386–387).

## The issue

When `SetupSQLStatements()` throws while preparing statement `k > 0`, `SQLiteBatch`'s constructor never completes, so C++ does not invoke `~SQLiteBatch()`. Statements `0 .. k-1` remain permanently unfinalized on `m_database.m_db`. Because `sqlite3_close(m_db)` returns `SQLITE_BUSY` whenever any unfinalized `sqlite3_stmt*` exists on the connection, `SQLiteDatabase::Close()` throws `std::runtime_error` inside `noexcept` `SQLiteDatabase::Cleanup()`, unconditionally invoking `std::terminate()`.

## Does it matter

Any transient `SQLITE_NOMEM`, `SQLITE_IOERR`, or corruption error during `WalletBatch` construction permanently poisons the wallet's `SQLiteDatabase` handle. Later unloading that wallet (`unloadwallet`) or shutting down `bitcoind` deterministically aborts the entire daemon with `SIGABRT` (`std::terminate()`), risking dirty shutdown of other loaded wallets and chainstate.

## What would fix it

Finalize all previously prepared statements before throwing in `SetupSQLStatements()` (or wrap `sqlite3_stmt*` in an RAII `std::unique_ptr` with a `sqlite3_finalize` deleter), and catch/log exceptions (or use `sqlite3_close_v2`) inside `SQLiteDatabase::Cleanup() noexcept` so destructor cleanup can never call `std::terminate()`.

## Words I introduce

- **Constructor-throw statement leak**: Throwing out of `SQLiteBatch`'s constructor after preparing a subset of raw `sqlite3_stmt*` handles so `~SQLiteBatch()` never runs to finalize them.

## Detailed Analysis

### Code Path

1. `SQLiteBatch::SQLiteBatch` (`src/wallet/sqlite.cpp:409-416`) calls `SetupSQLStatements()` (`L150-169`).
2. `m_read_stmt` succeeds; a subsequent `sqlite3_prepare_v2` fails and throws at `L164`, leaking `m_read_stmt`.
3. On `unloadwallet` or shutdown, `SQLiteDatabase::Cleanup() noexcept` (`L176-189`) calls `Close()` (`L383-390`), where `sqlite3_close` returns `SQLITE_BUSY` and `Close()` throws -> `std::terminate()`.

### Reproduction Steps

1. Induce `sqlite3_prepare_v2` to succeed on `m_read_stmt` and fail on `m_insert_stmt` during `SQLiteBatch` construction.
2. Call `unloadwallet` (or stop `bitcoind`).
3. `SQLiteDatabase::Cleanup() noexcept` -> `Close()` throws on `SQLITE_BUSY`, immediately terminating `bitcoind` with `SIGABRT`.

