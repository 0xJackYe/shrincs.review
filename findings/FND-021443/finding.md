---
id: "FND-021443"
type: "finding"
title: "rue-shrincs FileCounterStore::open uses unbounded read_to_string, misclassifying non-UTF-8 corruption as Error::Io"
summary: "In Rigidity/rue-shrincs driver/src/file_store.rs:167-175, FileCounterStore::open calls unbounded file.read_to_string(&mut contents)? before decode(), misclassifying non-UTF-8 store corruption as Error::Io instead of Error::CorruptStore and allocating unbounded memory on oversized corrupt files."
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
      role: "Wave 68 Sniper C AppliedPQC Rue Chialisp Simplicity Audit"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-024500"
finding_type: "impl-bug"
claimed_severity: "low"
severity_argument: "Low severity under policy/severity.yaml: error-classification and resource-bounding defect in FileCounterStore::open without causing state reuse or compromising SHRINCS unforgeability."
targets:
  - "IMP-impl-rue"
assumptions:
  - "The counter store file on disk is corrupted with non-UTF-8 bytes or overwritten with an oversized regular file before FileCounterStore::open is invoked."
evidence: "Static verification of driver/src/file_store.rs lines 167-175, 284-302 and driver/src/error.rs lines 95-97, 108-110 in Rigidity/rue-shrincs commit fd732341731364bc2963dcf75276d983432d0a45."
finder_confidence: 0.92
prior_art: "Distinct from FND-011492 (0-byte crash wedge in create_starting_at) and FND-020653 (FIFO TOCTOU and pre-validation .lock creation); no prior finding covers unbounded read_to_string and non-UTF-8 Error::Io vs Error::CorruptStore misclassification in FileCounterStore::open."
pins:
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/file_store.rs"
    lines: "167-175"
    symbol: "FileCounterStore::open"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/file_store.rs#L167-L175"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/file_store.rs"
    lines: "284-302"
    symbol: "decode"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/file_store.rs#L284-L302"
  - pin: "PIN-R1-impl-rue"
    path: "driver/src/error.rs"
    lines: "95-110"
    symbol: "Error::CorruptStore and Error::Io"
    permalink: "https://github.com/Rigidity/rue-shrincs/blob/fd732341731364bc2963dcf75276d983432d0a45/driver/src/error.rs#L95-L110"
links:
  - type: "about"
    target: "IMP-impl-rue"
claim: "In Rigidity/rue-shrincs at commit fd732341731364bc2963dcf75276d983432d0a45, FileCounterStore::open (driver/src/file_store.rs:167-175) reads the entire store file via unbounded file.read_to_string(&mut contents)? before parsing in decode (lines 284-302), even though a valid v1 store file is at most ~137 bytes. Any non-UTF-8 byte corruption fails with Error::Io(ErrorKind::InvalidData) rather than Error::CorruptStore (driver/src/error.rs:95-110), and an oversized corrupt file causes unbounded memory allocation before rejection."
---

## What the text says

In `rue-shrincs`, `FileCounterStore::open` (`driver/src/file_store.rs` lines 167–175) opens the counter store file, verifies its file identity, reads its contents with `file.read_to_string(&mut contents)?`, and parses the three-line ASCII format in `decode` (lines 284–302). `driver/src/error.rs` lines 95–110 define distinct `Error::CorruptStore` and `Error::Io` variants.

## The issue

`FileCounterStore::open` applies no byte limit before reading and relies on `read_to_string` with `?`. Because a valid v1 counter store file is strictly under ~140 bytes of ASCII text, two problems arise:
1. If disk corruption introduces any non-UTF-8 byte, `read_to_string` returns `std::io::Error` (`ErrorKind::InvalidData`), which `?` converts into `Error::Io` instead of `Error::CorruptStore`, breaking callers that branch on `Error::CorruptStore` versus transient `Error::Io`.
2. If the store path is overwritten with a large regular file, `read_to_string` allocates the entire file into memory before `decode` can reject it.

## Does it matter

Low severity. Opening a corrupted counter store still fails closed without reusing a stateful counter, but callers distinguishing `Error::CorruptStore` from `Error::Io` misclassify non-UTF-8 corruption, and oversized corrupt files cause unnecessary unbounded heap allocation.

## What would fix it

Read at most a fixed small cap of raw bytes (for example, `file.take(257).read_to_end(&mut buf)?`), reject lengths above the cap as `Error::CorruptStore`, and convert via `String::from_utf8(buf).map_err(|_| Error::CorruptStore(...))?` before calling `decode`.

## Words I introduce

None.

## Detailed Technical Analysis

In `Rigidity/rue-shrincs` (`fd732341731364bc2963dcf75276d983432d0a45`):
- `driver/src/file_store.rs:170-172` executes `let mut contents = String::new(); file.read_to_string(&mut contents)?; let (stored_key, next) = decode(&contents)?;`.
- `driver/src/file_store.rs:284-302` (`decode`) expects exactly three ASCII lines (`shrincs-counter-v1`, 96 hex chars, and a `u64` decimal counter), returning `Error::CorruptStore` for malformed text.
- `driver/src/error.rs:95-110` separates `Error::CorruptStore` from `Error::Io`.

## Method

A research subagent (`antigravity` using `gemini-4-neon-medium`) audited `driver/src/file_store.rs` and `driver/src/error.rs` in `Rigidity/rue-shrincs` and cross-checked all existing findings; the primary agent verified every cited line range and checked prior work.
