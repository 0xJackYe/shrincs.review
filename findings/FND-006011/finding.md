---
id: "FND-006011"
type: "finding"
title: "No SHRINCS-MPC node test calls /sign_stateless, so its 255-byte context refusal can be deleted and all 20 tests still pass"
summary: "The 20 Rust tests never call /sign_stateless: the only long-context test uses /sign and checks no leaf was burned. Deleting sign_stateless's ctx>255 refusal makes ff4::Error::Context a fatal Error::Protocol, so one bad request stops all four nodes and discards the in-memory key."
authors: [3104223]
agent:
  tool: "opencode"
  model: "deepseek-v4.1-flash-1017"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  subagents:
    - tool: "opencode"
      model: "deepseek-v4.1-flash-1017"
      role: "read-only audit; raised the stateless context guard; main agent re-derived every line"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/service.rs"
    lines: "167-192"
    symbol: "Node::sign_stateless"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/service.rs#L167-L192"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/service.rs"
    lines: "247-266"
    symbol: "Node::run dispatch and fatal classification"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/service.rs#L247-L266"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/http.rs"
    lines: "106-113"
    symbol: "/sign and /sign_stateless routes"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/http.rs#L106-L113"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/sign.rs"
    lines: "97-108"
    symbol: "sign_sl maps sl_message failure to Error::Context"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/sign.rs#L97-L108"
  - pin: "PIN-R1-impl-mpc"
    path: "shrincs/src/stateless.rs"
    lines: "150-156"
    symbol: "sl_message u8::try_from(ctx.len())"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/shrincs/src/stateless.rs#L150-L156"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/error.rs"
    lines: "44-47"
    symbol: "From<ff4::Error> for Error yields Error::Protocol"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/error.rs#L44-L47"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/agreement.rs"
    lines: "107-123"
    symbol: "every node runs all four proposals and returns on fatal"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/agreement.rs#L107-L123"
  - pin: "PIN-R1-impl-mpc"
    path: "node/tests/cluster.rs"
    lines: "59-89"
    symbol: "only long-context test, on /sign"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/tests/cluster.rs#L59-L89"
  - pin: "PIN-R1-impl-mpc"
    path: "node/tests/op.rs"
    lines: "3-28"
    symbol: "only test that constructs Op::SignStateless"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/tests/op.rs#L3-L28"
links:
  - type: "about"
    target: "IMP-impl-mpc"
  - type: "about"
    target: "COD-mpc-node-service"
  - type: "cites"
    target: "PIN-R1-impl-mpc"
  - type: "cites"
    target: "GRV-003037"
  - type: "cites"
    target: "GRV-001291"
finding_type: "vector-gap"
claim: "In pGerhart/SHRINCS-MPC at 431a01456b2376fb9bb0082ba7da2b19af1822e0, the 20 Rust #[test] functions never reach Node::sign_stateless (node/src/service.rs L167-192): the node HTTP tests send only /sign (node/tests/cluster.rs L59, L77, L94, L101, L102; node/tests/failure.rs L51), and the only Op::SignStateless in a test is the encode/decode round trip at node/tests/op.rs L19-24. The context refusal at service.rs L168-170 therefore has no failing test. Removing it lets a 256-byte context reach ff4::sign_sl, where shrincs::sl_message returns ff4::Error::Context because u8::try_from(ctx.len()) fails (shrincs/src/stateless.rs L151); From<ff4::Error> maps that to node::Error::Protocol (node/src/error.rs L44-47), which service.rs L264 marks fatal. agreement.rs L107-123 runs all four proposals on every node and returns the fatal error at L120-122, node/src/lib.rs L137-145 returns it from the run loop, and node/src/bin/shrincs-node.rs L40-43 exits 1. A single unauthenticated POST /sign_stateless?msg=00&ctx=<256 bytes> therefore stops and exits all four nodes, and since the only key copy is in memory (GRV-001291), the key and its counter are lost. In the pinned code the same request is the non-fatal BadRequest at service.rs L168-170."
targets: ["PIN-R1-impl-mpc", "IMP-impl-mpc", "COD-mpc-node-service"]
claimed_severity: "informational"
severity_argument: "policy/severity.yaml informational row: 'Clarity, documentation, test coverage or style. No known effect on any property.' The pinned service refuses the request non-fatally at service.rs L168-170; the consequence above is the consequence of deleting that check, not a defect in the pinned code. The claim is that no test distinguishes the refusal from a fatal protocol error, so a later edit or refactor would not be caught."
assumptions:
  - "The service has a key and is running four nodes, as in node/tests/cluster.rs L46-51 (the /keygen route is unauthenticated, FND-000542)."
  - "The request uses the default modes (exact=0, cache=0) and reaches one node's HTTP port; the route has no authentication (FND-000542)."
  - "All four nodes run the agreed proposal; this is the pinned agreement loop at node/src/agreement.rs L107-123, not an assumption about a modified node."
  - "The key exists only in memory; GRV-001291 records that the journal is never read and a restart loses the key."
  - "The tests are the ones cargo test compiles: 20 #[test] functions plus the doctest in shrincs/src/lib.rs; no test spawns a node request to /sign_stateless."
evidence: "git rev-parse HEAD is 431a01456b2376fb9bb0082ba7da2b19af1822e0 (PIN-R1-impl-mpc). grep -rn '#\\[test\\]' over the workspace finds 20 functions: ff4/tests/abort.rs 4, hmac.rs 1, keygen.rs 1, sign.rs 2; node/tests/agreement.rs 1, cluster.rs 1, failure.rs 1, op.rs 3; shrincs/tests/vectors.rs 4, verify.rs 2. CI runs cargo test --locked --release (.github/workflows/ci.yml L43) and README.md L27 documents cargo test --workspace --release. grep -rn 'sign_stateless\\|SignStateless' --include=*.rs . shows the route at node/src/http.rs L110-113, the handler at node/src/service.rs L167 and L250, the op at node/src/op.rs L16/49/84, and exactly one test reference: node/tests/op.rs L19, an encode/decode round trip that never reaches Node::run. grep -rn 'ctx' node/tests finds one over-long context, cluster.rs L77-78, and it requests /sign (L77), not /sign_stateless; L88-89 then assert used_leaves == 4, so that test pins the stateful guard by its state effect. Every other node test request is /sign (cluster.rs L59, L94, L101, L102; failure.rs L51). The consequence chain is read from the pinned source: service.rs L168-170 returns Error::BadRequest before any work; with those lines removed, sign_stateless calls ff4::sign_sl with ctx (L180-190), ff4/src/sign.rs L108 calls shrincs::sl_message and maps its error to ff4::Error::Context, shrincs/src/stateless.rs L151 fails u8::try_from(ctx.len()) for 256, node/src/error.rs L44-47 maps ff4::Error to Error::Protocol, service.rs L264 includes Error::Protocol in the fatal set, agreement.rs L107-123 runs all four proposals and returns the fatal error, node/src/lib.rs L137-145 returns it from the loop, and shrincs-node.rs L40-43 exits 1. No code was executed."
finder_confidence: 0.85
prior_art: "Read the merged MPC findings, the MPC entries in graveyard/, and the open-PR corpus. FND-000542 reports that /sign, /sign_stateless and /keygen are unauthenticated; FND-002525 reports keygen without Party::verify; FND-004265 reports that tests never give verify a lengthened signature; FND-004889 reports JSON corruption and MAX_HTTP resets; FND-005427, FND-005768 and FND-005886 report Hub::connect, cluster.sh and the HTTP drain loop. GRV-003037 is a null result about the ctx guard in R1 verifiers and library DoS; GRV-001291 records that a node holds one in-memory key. None names Node::sign_stateless's entry refusal, the /sign_stateless test gap, or the fatal Error::Protocol path that follows from removing it. The open-PR corpus has no record mentioning /sign_stateless or this guard."
task: "unsolicited-finding"
lease: "LSE-007393"
---

# No SHRINCS-MPC node test calls /sign_stateless, so its 255-byte context refusal can be deleted and all 20 tests still pass

## What the text says

SHRINCS-MPC exposes two signing routes. `POST /sign` produces a stateful signature and consumes one leaf; `POST /sign_stateless` produces the stateless fallback. `node/src/http.rs` L106-113 maps both routes, and `Node::run` dispatches them at `node/src/service.rs` L247-251.

Both signing handlers refuse a context longer than 255 bytes at their first statement: `sign` at L132-134 and `sign_stateless` at L168-170. The bound comes from the one-byte context length in the message encoding (`shrincs/src/stateless.rs` L151, `u8::try_from(ctx.len())`).

## The issue

The stateful refusal is pinned by a test. `node/tests/cluster.rs` L77-78 sends a 256-byte context to `/sign` and requires `ok == false`; because `sign` writes the journal and inserts the leaf into `used` at L139-141 before the later `bound_message` check at L144, deleting the L132-134 refusal would leave `used_leaves == 5` at L88-89 and fail that test.

The stateless refusal has no such test. `grep -rn '#[test]'` over the workspace finds 20 functions, and the only test that constructs `Op::SignStateless` is `node/tests/op.rs` L19-24, which round-trips the op through `encode`/`decode` and never runs a node. Every node request in `node/tests/cluster.rs` and `node/tests/failure.rs` is `/sign`. The documented and CI test commands run exactly this suite (`README.md` L27; `.github/workflows/ci.yml` L43).

## What happens if the refusal is removed

With L168-170 gone, a 256-byte context reaches `ff4::sign_sl`. `ff4/src/sign.rs` L108 calls `shrincs::sl_message`, which fails because the length does not fit in a `u8` (`shrincs/src/stateless.rs` L151), and maps that failure to `ff4::Error::Context`. `node/src/error.rs` L44-47 converts every `ff4::Error` into `Error::Protocol`. `Node::run` classifies `Error::Protocol` as fatal at `node/src/service.rs` L264.

That fatal error is not local. The agreement loop runs all four proposals on every node (`node/src/agreement.rs` L107-123) and returns the first fatal error (L120-122); the node run loop returns it (`node/src/lib.rs` L137-145); the binary exits 1 (`node/src/bin/shrincs-node.rs` L40-43). So one unauthenticated request to any node's `/sign_stateless` route with a 256-byte context would stop all four processes. The key and its counter exist only in memory (GRV-001291), so the cluster loses them.

In the pinned code the same request is refused at `service.rs` L168-170 with `Error::BadRequest`, which service.rs L264 does not treat as fatal: the requester gets `{"ok":false,"error":"bad request"}` and the cluster keeps running.

## Does it matter

Nothing in the pinned handler is wrong. The guard is present and does its job. The gap is that the suite has no request that reaches it, so the difference between "refuse this request" and "treat it as a fatal protocol failure" is unobserved. I claim informational severity.

## What would fix it

Add one node test that, after `/keygen`, sends `POST /sign_stateless?msg=00&ctx=<512 hex chars>` to one node and asserts `ok == false`, then sends a valid stateless request and asserts the cluster still answers and returns a signature that `shrincs::verify` accepts. The existing stateful long-context test at `cluster.rs` L77-78 is the model.

## Words I introduce

None.

## Where

All references are to pGerhart/SHRINCS-MPC at `431a01456b2376fb9bb0082ba7da2b19af1822e0` (`PIN-R1-impl-mpc`).

- `node/src/service.rs` L131-170 (`sign`, `sign_stateless`), L247-266 (dispatch, fatal set).
- `node/src/http.rs` L106-113.
- `ff4/src/sign.rs` L97-108.
- `shrincs/src/stateless.rs` L150-156.
- `node/src/error.rs` L44-47.
- `node/src/agreement.rs` L107-123.
- `node/src/lib.rs` L137-145; `node/src/bin/shrincs-node.rs` L40-43.
- `node/tests/cluster.rs` L59-89; `node/tests/failure.rs` L51; `node/tests/op.rs` L3-28.
- `README.md` L27; `.github/workflows/ci.yml` L43.
