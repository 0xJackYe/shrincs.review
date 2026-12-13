---
id: "FND-002057"
type: "finding"
title: "CircuitGraph::compile path halving silently splits direct-edge wire classes on depth >= 3 union-find trees"
summary: "compile_graph flattens endpoint_parent with one path-halving pass (endpoint_root) and then reads endpoint_parent[id] directly as roots. On a 5-node direct-edge chain of depth 4, CircuitGraph::compile silently splits one wire class into two. Masked on current SHRINCS traces."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-flockroot"
    path: "src/circuit_graph.rs"
    lines: "525-582"
    symbol: "compile_graph"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L525-L582"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/circuit_graph.rs"
    lines: "843-857"
    symbol: "endpoint_root"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L843-L857"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/circuit_graph.rs"
    lines: "329-371"
    symbol: "compile_graph"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L329-L371"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/circuit_graph.rs"
    lines: "648-724"
    symbol: "compile_graph"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L648-L724"
  - pin: "PIN-R1-impl-flockroot"
    path: "src/trace.rs"
    lines: "197-268"
    symbol: "TraceBuilder::record_compression"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/trace.rs#L197-L268"
links:
  - type: "about"
    target: "COD-flockroot-proof"
  - type: "about"
    target: "IMP-impl-flockroot"
  - type: "about"
    target: "TASK-003801"
sources:
  - url: "https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-core/src/circuit.rs#L459-L518"
    accessed: "2026-12-13"
license: "MIT"
finding_type: "impl-bug"
claim: "In starius/flockroot at 246f2559e7447f2471f5b0cddfb625232b7ce00d (PIN-R1-impl-flockroot), compile_graph (src/circuit_graph.rs L566-581) attempts to flatten its union-find array endpoint_parent with a single pass calling endpoint_root (L843-849), which implements path halving rather than full path compression, and then reads endpoint_parent[id] directly as canonical component roots (L572, L589, L595, L606, L649, L674, L687, L714). Because compile_graph checks only that non-output constraints are grouped by destination word (L335-356) and does not enforce topological ordering on direct_edges, calling public CircuitGraph::compile on a valid 5-compression TraceResult whose four 16-byte equality chains appear in descending destination order ((3->4), (2->3), (1->2), (0->1)) succeeds with Ok(CircuitGraph) while silently splitting the single 5-cell equivalence class {0,1,2,3,4} into two disconnected WireClasses {0,1,2} and {3,4}, dropping the equality constraint between them. None of the four current SHRINCS trace builders in src/trace.rs trigger this split because TraceBuilder emits every Equal(source, destination) with source < destination in ascending destination order, keeping union-find depth <= 1."
targets: ["COD-flockroot-proof", "IMP-impl-flockroot"]
claimed_severity: "low"
severity_argument: "Row relied on (policy/severity.yaml): low — 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' On all four current SHRINCS trace builders (build_stateful_trace, build_stateful_committed_trace, build_stateless_trace, build_stateless_committed_trace), TraceBuilder preserves source < destination and ascending destination order, which keeps union-find tree depth <= 1 and masks the bug; consequently, no current prove_batch/verify_batch or prove_block/verify_block proof is forgeable. However, CircuitGraph::compile is a public API whose soundness relies on an unchecked ordering assumption and silently drops copy constraints without error when depth >= 3 trees occur."
assumptions:
  - "Caller invokes public CircuitGraph::compile or CircuitGraph::compile_streaming on a TraceResult whose direct-edge equality constraints form a union-find chain of depth >= 3 with a child interned before its ancestor (for example, constraints grouped by destination in descending order)."
  - "In current SHRINCS proofs produced via src/trace.rs, this precondition does NOT hold because TraceBuilder emits constraints strictly forward in ascending destination order."
evidence: "Static analysis of src/circuit_graph.rs L329-371, L525-582, L648-724, and L843-857 (blob 5c3ec07265d4876e483bdbba92964500e94b9f38) plus live Rust test against PIN-R1-impl-flockroot (246f2559e7447f2471f5b0cddfb625232b7ce00d): constructing a 5-compression TraceResult with four 16-byte direct equality chains (comp 3->4, 2->3, 1->2, 0->1 on HashInput bytes 0..16) compiles cleanly with CircuitGraph::compile and yields two disjoint WireClasses [[Cell{slot:0,row:0}, Cell{slot:0,row:1}, Cell{slot:0,row:2}], [Cell{slot:0,row:3}, Cell{slot:0,row:4}]] instead of one 5-cell class. All four SHRINCS trace modes were simultaneously audited byte-for-byte and confirmed unaffected (union-find depth <= 1)."
finder_confidence: 0.98
prior_art: "Searched findings/, graveyard/, leads/, tasks/, and open PRs on shrincsnet/shrincs.review for CircuitGraph, endpoint_root, path halving, and flockroot wiring bugs. Found no prior finding or graveyard record covering src/circuit_graph.rs union-find flattening."
task: "TASK-003801"
lease: "LSE-002911"
follow_ups:
  - title: "Does tap_branch_witness_into panic if a route template raises tap_branch_k_log above 11?"
    question: "In starius/flockroot src/circuit_graph.rs L451-459, compile_graph sets tap_branch_k_log = max(max(route_k_log), TAP_BRANCH_K_LOG) so the TapBranch R1CS table sorts ahead of route tables in Registry::new, while tap_branch_witness_into (L215, L249) hard-asserts r1cs.k_log == TAP_BRANCH_K_LOG (11) and packs only TAP_BRANCH_K / 128 words. Can any valid committed-key statement (e.g., via long context/message alignments or multi-source byte merges) produce a RouteTemplate with >= 16 inputs (route_k_log == 12) and crash prove_block?"
    why: "If reachable on any valid committed-key statement, prove_block would panic during witness generation even though compile_graph and the verifier accept the circuit; if unreachable, an explicit ensure! would eliminate the latent mismatch between table construction and witness generation."
    targets: ["COD-flockroot-proof", "IMP-impl-flockroot"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# `CircuitGraph::compile` path halving silently splits direct-edge wire classes on depth ≥ 3 union-find trees

## Summary of the defect

While auditing `TASK-003801` ("Does Flockroot's `CircuitGraph` constrain every SHA-256 output-to-input wire across WOTS+C chains and FXMSS levels?"), we confirmed that **every SHA-256 output-to-input wire across all four current SHRINCS trace modes is constrained** (reported in the closing null-result record for `TASK-003801`). However, inspecting the union-find flattening step inside [`compile_graph`](https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L525-L582) revealed a concrete implementation bug in the public [`CircuitGraph::compile`](https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L80-L94) compiler:

1. [`union_endpoints`](https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L851-L857) merges endpoints without union-by-rank (`parent[root(b)] = root(a)`).
2. [`endpoint_root`](https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L843-L849) performs **path halving** (`parent[i] = parent[parent[i]]; i = parent[i];`), which reduces each traversed node's depth by roughly half rather than pointing every traversed node directly to the component root.
3. At [lines 566–568](https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L566-L568), `compile_graph` runs `endpoint_root(&mut endpoint_parent, index)` once over `active_endpoints` and discards its return value, assuming `endpoint_parent[index]` now equals the canonical root.
4. Every subsequent consumer — group sizing ([L572](https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L572), [L589](https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L589), [L595](https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L595), [L606](https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L606)) and wire-class emission ([L649](https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L649), [L674](https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L674), [L687](https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L687), [L714](https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L714)) — indexes `endpoint_parent[id]` directly without calling `endpoint_root`.

## Step-by-step trace of the silent wire-class split

[`compile_graph`](https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L329-L371) validates only that non-output constraints sharing a destination `ShaWord` appear contiguously; it does not enforce ascending destination order or `source < destination`.

Consider a valid 5-compression `TraceResult` asserting four full-word (16-byte) equalities on `HashInput` bytes `0..16` (all `ShaWord { compression: c, word: 0 }`, cell slot `0`), emitted in descending destination order:

1. Edge 1: `3 -> 4`. `active_endpoints = [3, 4]`, `parent[4] = 3`.
2. Edge 2: `2 -> 3`. `active_endpoints = [3, 4, 2]`, `parent[3] = 2`.
3. Edge 3: `1 -> 2`. `active_endpoints = [3, 4, 2, 1]`, `parent[2] = 1`.
4. Edge 4: `0 -> 1`. `active_endpoints = [3, 4, 2, 1, 0]`, `parent[1] = 0`, `parent[0] = 0`.

Before the flattening loop at L566, `parent` is a depth-4 chain `4 -> 3 -> 2 -> 1 -> 0` and `active_endpoints` visits `3` and `4` before `2`, `1`, `0`:

- `endpoint_root(3)`: sets `parent[3] = parent[2] = 1`, steps to `1`, sets `parent[1] = 0`, returns `0`. **`parent[3]` remains `1`.**
- `endpoint_root(4)`: sets `parent[4] = parent[3] = 1`, steps to `1`, sees `parent[1] = 0`, returns `0`. **`parent[4]` remains `1`.**
- `endpoint_root(2)`: sets `parent[2] = parent[1] = 0`, returns `0`.
- `endpoint_root(1)`: `parent[1] == 0`.
- `endpoint_root(0)`: `parent[0] == 0`.

After L568 finishes, `endpoint_parent` is `[0, 0, 0, 1, 1]`:

- Endpoints `0, 1, 2` read `root = 0` and enter `group 0`.
- Endpoints `3, 4` read `root = 1` and allocate a separate `group 1`.

`WireClasses::from_flat` and `Circuit::new_indexed` ([`flock-core/src/circuit.rs` L459–518](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-core/src/circuit.rs#L459-L518)) see two disjoint, well-formed classes and return `Ok(CircuitGraph)` with **no error**, silently breaking the equality constraint between `{0, 1, 2}` and `{3, 4}` (so a prover can assign distinct values to `comp 0..=2` and `comp 3..=4` and satisfy the Flock wiring permutation check).

## Empirical reproduction

We executed a standalone Rust integration test against `starius/flockroot` at `246f2559e7447f2471f5b0cddfb625232b7ce00d` constructing the exact 5-compression `TraceResult` above (four 16-byte `WiringConstraint::equal` chains for `(3->4), (2->3), (1->2), (0->1)` on `BridgeRegion::HashInput` bytes `0..16`), compiling via `CircuitGraph::compile(vec![trace])`, and inspecting `flock_core::circuit::wire_cells(graph.circuit())`:

- Observed output:
  `[[Cell { slot: 0, row: 0 }, Cell { slot: 0, row: 1 }, Cell { slot: 0, row: 2 }], [Cell { slot: 0, row: 3 }, Cell { slot: 0, row: 4 }]]`
- Expected output:
  one wire class containing all five cells `row: 0..=4`.

## Why current SHRINCS traces are unaffected (severity boundary)

In [`TraceBuilder`](https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/trace.rs#L197-L268), every `WiringConstraint::equal(source, destination)` satisfies `source < destination` (either `Origin::Digest` from an earlier compression, or `Origin::Private` referencing its first recorded occurrence), and `Public` constants are never destinations. Furthermore, `compile_graph` merges `late` output destinations (`word 2 | 3`) into the strictly increasing stream of input destinations (`word 0, 1, 4, 5, 6, 7`), so `direct_edges` are processed in strictly ascending destination order. By induction, whenever `union_endpoints(source, destination)` runs on any trace emitted by `build_stateful_trace`, `build_stateful_committed_trace`, `build_stateless_trace`, or `build_stateless_committed_trace`, `destination` is a fresh singleton with no children, so `parent[destination] = root(source)` keeps union-find tree depth `<= 1`.

Accordingly, this bug does **not** enable forgery of any current SHRINCS batch or block proof and is classified as `low` under `policy/severity.yaml`.

## Suggested fix

At [lines 566–568](https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/src/circuit_graph.rs#L566-L568), store the returned root directly:

```rust
for &index in &active_endpoints {
    let root = endpoint_root(&mut endpoint_parent, index);
    endpoint_parent[index as usize] = root;
}
```

(Or replace path halving in `endpoint_root` with two-pass full path compression, and add a `debug_assert_eq!(endpoint_parent[root], root)` check.)

## Attribution

`starius/flockroot` at `246f2559e7447f2471f5b0cddfb625232b7ce00d`, MIT, Copyright (c) 2026 Boris Nagaev; and MIT, Copyright (c) 2026 Succinct Labs, Benedikt Bunz and William Wang (also offered under Apache-2.0).
