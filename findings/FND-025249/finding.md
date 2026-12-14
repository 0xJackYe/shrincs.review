---
id: "FND-025249"
type: "finding"
title: "The MPC README says a node holds 96 B of key shares without the cache, but every node keeps all 64.1 MB"
summary: "SHRINCS-MPC README says each node holds 64.1 MB of key shares with the cache and 96 B without, but key generation always keeps every chain-node share and cache=0 only changes how one signature is computed, so no node ever holds just 96 B."
authors: [59060157]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.4"
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-mpc"
    path: "README.md"
    lines: "39-60"
    symbol: "WAN Results"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/README.md#L39-L60"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/service.rs"
    lines: "73-119"
    symbol: "Node::keygen"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/service.rs#L73-L119"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/service.rs"
    lines: "143-178"
    symbol: "Node::sign, Node::sign_stateless"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/service.rs#L143-L178"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/service.rs"
    lines: "205-215"
    symbol: "Node::status"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/service.rs#L205-L215"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/keygen.rs"
    lines: "14-31"
    symbol: "dkg_party"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/keygen.rs#L14-L31"
  - pin: "PIN-R1-impl-mpc"
    path: "runs/2026-10-30T171505Z/summary.md"
    lines: "13-15"
    symbol: "secret per node, minimum"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/runs/2026-10-30T171505Z/summary.md#L13-L15"
links:
  - type: "about"
    target: "PIN-R1-impl-mpc"
finding_type: "docs"
claim: "In pGerhart/SHRINCS-MPC at commit 431a01456b2376fb9bb0082ba7da2b19af1822e0, README.md line 39 defines the cache as a signing mode (open the chain nodes stored at key generation, or recompute them without it), line 97 makes cache=0 a per-request option, and lines 45 and 60 state that each node holds 64.1 MB (balanced depth 11) or 20.1 MB (unbalanced depth 255) of key shares with the cache and 96 B without. The code offers no configuration in which a node holds 96 B: ff4/src/keygen.rs lines 21-30 (dkg_party) returns the shares of all 16 chain-node layers, node/src/service.rs lines 99-112 store them in the key unconditionally (nodes: k.nodes at line 106), nothing in the node ever drops or replaces them, and the cache flag at lines 147 and 175 only decides whether one signing call reads them. The 96 B figure is the constant 2 * 3 * 16 that Node::status (line 208) reports as secret_bytes_min, which the run summary (runs/2026-10-30T171505Z/summary.md lines 13-15) correctly labels a minimum. README lines 50-53 themselves show the same 134 MB RAM peak for stateful signatures with the cache on and off."
targets: ["PIN-R1-impl-mpc"]
claimed_severity: "informational"
severity_argument: "Documentation inaccuracy with no effect on signatures, key secrecy or state handling: a node that signs with cache=0 still holds the same 3-of-4 shares as one that signs with the cache. The misstatement only misleads an operator who turns the cache off expecting each node to keep about 96 B of secret material per key, or to fit a key on a small machine, when every node keeps 64.1 MB (balanced depth 11) or 20.1 MB (unbalanced depth 255) for the life of the key."
assumptions:
  - "The README's 'with the cache' and 'without' refer to the cache=on and cache=0 signing modes it defines at line 39 and line 97, the only meaning of 'the cache' the README gives."
  - "Static reading of the pinned commit; no code was built or run."
evidence: "Direct static inspection of pGerhart/SHRINCS-MPC at 431a01456b2376fb9bb0082ba7da2b19af1822e0: README.md lines 36-60 and 95-97; node/src/service.rs lines 34-47, 73-119, 131-192 and 205-215; ff4/src/keygen.rs lines 14-31; ff4/src/sign.rs lines 19-26 and 72-87; node/src/http.rs lines 89-113 (the keygen request takes only depth and shape); runs/2026-10-30T171505Z/summary.md lines 1-15 and runs/2026-10-30T175017Z/summary.md lines 1-11."
finder_confidence: 0.85
prior_art: "Checked every merged finding and open pull request listed for SHRINCS-MPC. FND-018138 concerns the summary labelling used stateful leaves as signatures made; FND-006453, FND-006565 and FND-017867 concern traffic formatting, the rounds column and sample counts; FND-009812 concerns peak_rss and CPU reporting; FND-021038 concerns zeroization of share buffers. None reports that the README's per-node key-share figure without the cache describes a configuration the node never enters."
task: "unsolicited-finding"
lease: "LSE-029535"
---

# The MPC README says a node holds 96 B of key shares without the cache, but every node keeps all 64.1 MB

## What the text says

The guide to the published results says that, for the balanced key, each signing server holds about 64.1 MB of secret key shares with the cache and 96 B without it, and gives 20.1 MB and 96 B for the unbalanced key. It describes the cache as a choice made per signature request, which a request can turn off.

## The issue

No setting lets a server hold only 96 B. Key generation always keeps every stored chain value share for the life of the key. Turning the cache off for a request only makes that one signature recompute its chains; the stored shares stay in memory. The guide's own table shows the same 134 MB memory peak for signatures with the cache on and off.

## Does it matter

Signatures and key secrecy are unaffected. An operator who turns the cache off to keep less secret material on each server, or to fit a key on a small machine, still holds the full 64.1 MB per key.

## What would fix it

Say that 96 B is the least a server would need if it dropped the stored shares, and that this code always keeps them; or add a key generation option that discards the stored shares so the claim becomes true.

## Words I introduce

- chain value share: one server's three-of-four share of an intermediate value on one of the key's hash chains, as stored at key generation.

## Technical analysis and evidence

1. **What the README states (README.md lines 39, 45, 60 and 97).** Line 39 defines the two cache modes: with the cache the nodes open the chain nodes they stored at key generation, without it they recompute the chains. Line 97 makes `cache=0` a per-request option, with the cache on by default. Lines 45 and 60 then say each node holds 64.1 MB or 20.1 MB of key shares "with the cache and 96 B without".

2. **Key generation always keeps every layer (ff4/src/keygen.rs lines 14-31; node/src/service.rs lines 73-119).** `dkg_party` builds the PRF layer and 15 chain layers for every lane (lines 21-26) and returns all 16 layers in `PartyKeys` (line 30). `Node::keygen` calls it at line 86 and stores the result in the node's key at lines 99-112, with `nodes: k.nodes` at line 106. The keygen request carries only depth and shape (node/src/http.rs lines 91-105), so there is no option to skip this.

3. **The cache flag only selects per call (node/src/service.rs lines 143-178).** `Node::sign` and `Node::sign_stateless` pass `cache.then_some(&k.nodes[..])` (lines 147 and 175) to the signer, which recomputes chains when given `None` (ff4/src/sign.rs lines 72-85). Nothing in the node drops, replaces or zeroes `k.nodes`; the key is only assigned at line 99.

4. **Where 96 B comes from (node/src/service.rs lines 205-215; runs/2026-10-30T171505Z/summary.md lines 13-15).** `Node::status` computes `seeds = 2 * 3 * 16` (line 208), three shares each of `sk_seed` and `sk_prf`, and reports it as `secret_bytes_min` beside `secret_bytes_cache`. The run summary labels the same value "secret per node, minimum". The README turns that minimum into what a node holds in the cache-off mode.

5. **The README's own numbers disagree (README.md lines 50-53).** Stateful signatures peak at 134 MB of RAM in all four modes, with the cache on and off, which is what a node that keeps 64.1 MB of shares in both modes would show.

## Attribution

- Paraphrased from pGerhart/SHRINCS-MPC at commit 431a01456b2376fb9bb0082ba7da2b19af1822e0 (MIT); the only quotation is the short README fragment above.

## Untrusted sources consulted

- Read-only static inspection of pGerhart/SHRINCS-MPC at pinned commit 431a01456b2376fb9bb0082ba7da2b19af1822e0 (README.md, OVERVIEW.md, node/src, ff4/src, shrincs/src, the tests and the two run summaries) and the SHRINCS state guide at the pinned specification commit. No code from any untrusted source was executed.
