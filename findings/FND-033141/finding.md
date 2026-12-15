---
id: "FND-033141"
type: "finding"
title: "bitcoin-cli ProcessReply performs unchecked OOB heap read on short batch replies"
summary: "In bitcoin-dev (src/bitcoin-cli.cpp:340-377,512-518; rpc/request.cpp:181-199), JSONRPCProcessBatchReply sizes its vector solely by the untrusted JSON array length, and Getinfo/Netinfo ProcessReply index batch[0..3] via operator[] without size checks, causing OOB heap read and SIGSEGV."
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
lease: "LSE-039600"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: immediate out-of-bounds heap read, C++ UB, and SIGSEGV crash in bitcoin-cli -getinfo / -netinfo when an HTTP RPC server or reverse proxy returns a short or empty JSON array."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, JSONRPCProcessBatchReply (src/rpc/request.cpp:181-199) returns a std::vector<UniValue> of size in.size() with no expected minimum length, and GetinfoRequestHandler::ProcessReply (src/bitcoin-cli.cpp:340-377) and NetinfoRequestHandler::ProcessReply (L512-518) index batch[ID_*] with unchecked operator[], causing OOB heap reads and SIGSEGV on short batch replies."
targets:
  - "IMP-net-node"
assumptions:
  - "bitcoin-cli -getinfo or -netinfo connects to a misconfigured, compromised, or MITM HTTP RPC server or reverse proxy that returns a valid JSON array with fewer than 4 (or 2) elements such as []."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/bitcoin-cli.cpp L340-377, L512-518 and src/rpc/request.cpp L181-199 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for JSONRPCProcessBatchReply, GetinfoRequestHandler, and NetinfoRequestHandler; zero matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/rpc/request.cpp` (lines 181–199), `JSONRPCProcessBatchReply(const UniValue& in)` allocates `std::vector<UniValue> batch(in.size())` sized solely by the untrusted JSON array returned by the server. In `src/bitcoin-cli.cpp`, `GetinfoRequestHandler::ProcessReply()` (lines 340–377) indexes `batch[ID_NETWORKINFO]` through `batch[ID_BALANCES]` (`0..3`) and `NetinfoRequestHandler::ProcessReply()` (lines 512–518) indexes `batch[ID_PEERINFO]` and `batch[ID_NETWORKINFO]` (`0..1`) via unchecked `operator[]`.

## The issue

Neither `JSONRPCProcessBatchReply()` nor either `ProcessReply()` handler checks that `batch.size()` matches the expected number of batch replies before indexing `batch[ID_*]`. If the HTTP endpoint returns an empty array `[]` or any array shorter than 4 (for `-getinfo`) or 2 (for `-netinfo`), `operator[]` reads out of bounds past the heap allocation.

## Does it matter

A misconfigured, compromised, or MITM RPC server or reverse proxy returning a short JSON array immediately causes a heap buffer over-read, C++ undefined behavior, and `SIGSEGV` crash in `bitcoin-cli`.

## What would fix it

Pass `size_t expected_size` into `JSONRPCProcessBatchReply()` (or verify `batch.size() == expected_size` in both `ProcessReply()` handlers), ensure every slot was populated (rejecting duplicate IDs), and access entries via `.at()`.

## Words I introduce

- **Short-batch OOB index**: Indexing fixed reply slots `batch[0..3]` via unchecked `std::vector::operator[]` when the server returned a shorter JSON array.

## Detailed Analysis

### Code Path

1. `JSONRPCProcessBatchReply` (`src/rpc/request.cpp:186-187`) returns `batch` of size `in.size()` (e.g., `0` for `[]`).
2. `GetinfoRequestHandler::ProcessReply` (`src/bitcoin-cli.cpp:340-377`) and `NetinfoRequestHandler::ProcessReply` (`L512-518`) dereference `batch[0..3]` / `batch[0..1]` out of bounds.

### Reproduction Steps

1. Point `bitcoin-cli -getinfo` or `bitcoin-cli -netinfo` at an HTTP endpoint returning `HTTP/1.1 200 OK` with body `[]` (or `[{"id":0,"result":{}}]`).
2. Observe immediate out-of-bounds heap read (ASan `heap-buffer-overflow` / `SIGSEGV`).

