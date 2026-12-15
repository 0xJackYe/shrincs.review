---
id: "FND-032879"
type: "finding"
title: "HTTPRemoteClient::Send updates m_keep_alive before m_send_mutex, dropping responses"
summary: "In bitcoin-dev (src/httpserver.cpp:606-655,1131-1145,1265-1349), HTTPRemoteClient::Send sets m_keep_alive=false on a worker thread before locking m_send_mutex. When the I/O thread finishes draining an earlier pipelined response, it sees m_keep_alive==false and disconnects before sending response 2."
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
lease: "LSE-039251"
finding_type: "impl-bug"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: concurrency race on pipelined HTTP/1.1 RPC/REST connections causing premature TCP teardown and silent loss of HTTP responses (plus unsynchronized cross-thread mutation of m_keep_alive)."
claim: "In shrincsnet/bitcoin-dev at commit d8b78453361927175ce9c3c4465bd9294659f26a, HTTPRemoteClient::Send (src/httpserver.cpp:608) mutates m_keep_alive before acquiring m_send_mutex (L617) and appending response bytes; on pipelined HTTP/1.1 connections where Request 1 drains asynchronously in MaybeSendBytesFromBuffer (L1328-1334), Worker 2 setting m_keep_alive=false causes the I/O thread to set m_disconnect=true and close the socket before Request 2's response is transmitted."
targets:
  - "IMP-net-node"
assumptions:
  - "An HTTP/1.1 RPC or REST client pipelines two requests where Request 1 (Connection: keep-alive) produces a large response that drains asynchronously and Request 2 specifies Connection: close."
  - "Static source inspection of shrincsnet/bitcoin-dev at d8b78453361927175ce9c3c4465bd9294659f26a; no code was compiled or executed."
evidence: "Direct static inspection of shrincsnet/bitcoin-dev src/httpserver.cpp L606-655, L1081, L1131-1145, L1179, and L1265-1349 at commit d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R3-net-node)."
finder_confidence: 0.96
prior_art: "Searched upstream/main findings/ for HTTPRemoteClient, MaybeSendBytesFromBuffer, and m_keep_alive; zero matches."
pins: []
links:
  - type: "about"
    target: "IMP-net-node"
  - type: "cites"
    target: "PIN-R3-net-node"
---

## What the text says

In `src/httpserver.cpp` (lines 606–655), `HTTPRemoteClient::Send()` runs on a worker thread and sets `m_keep_alive = keep_alive;` at line 608 before acquiring `m_send_mutex` (line 617) to append response bytes to `m_send_buffer`. The I/O thread drains `m_send_buffer` in `MaybeSendBytesFromBuffer()` (lines 1265–1349) under `m_send_mutex`; when the buffer empties (line 1328) and `!m_keep_alive` (line 1333), it sets `m_disconnect = true` and `DisconnectClients()` closes the socket.

## The issue

When an HTTP client pipelines Request 1 (`keep-alive`, large async-draining response) and Request 2 (`close`), Worker 2 sets `m_keep_alive = false` at line 608 before locking `m_send_mutex`. If the I/O thread finishes draining Request 1 at that moment, it sees an empty buffer and `m_keep_alive == false`, disconnects immediately, and drops Request 2's response.

## Does it matter

Pipelined HTTP RPC and REST clients suffer silent dropped responses and premature TCP teardown, alongside an unsynchronized cross-thread race on `m_keep_alive`.

## What would fix it

Guard `m_keep_alive` with `m_send_mutex` and update it inside the same critical section (lines 616–635) where response bytes are appended to `m_send_buffer`.

## Words I introduce

- **Pre-lock keep-alive clobber**: Updating `m_keep_alive = false` for a pipelined second request before acquiring `m_send_mutex` to enqueue its response bytes, causing the I/O thread to disconnect after draining the first response.

## Detailed Analysis

### Code Path

1. Request 1 (`keep-alive`) queues a multi-MB response; `TryReadRequest` (`src/httpserver.cpp:1131-1144`) dispatches pipelined Request 2 (`close`).
2. Worker 2 sets `m_keep_alive = false` at `L608` before locking `m_send_mutex` at `L617`.
3. I/O thread finishes draining Request 1 in `MaybeSendBytesFromBuffer` (`L1328-1334`), reads `m_keep_alive == false`, sets `m_disconnect = true`, and `DisconnectClients` (`L1081`) closes the socket before Request 2's bytes are sent.

### Reproduction Steps

1. Pipeline two HTTP/1.1 requests over one TCP socket: Request 1 (`Connection: keep-alive`) returning a multi-MB body, and Request 2 (`Connection: close`).
2. When Worker 2 reaches `HTTPRemoteClient::Send` L608 while the I/O thread finishes draining Request 1, the server closes the connection without sending Request 2's response.

