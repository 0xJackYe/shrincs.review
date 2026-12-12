---
id: "FND-000621"
type: "finding"
title: "A SHRINCS-MPC client takes the public key from the one node it asked, so one malicious node can hand it a key that node alone controls"
summary: "In PIN-R1-impl-mpc, POST /keygen answers with the pk of the node that received the request, unsigned. The pinned client script, cluster test and README take pk from that one reply and never compare it with the other nodes, so a malicious node can substitute its own key and bypass the DKG."
authors: [269031185]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.3"
created: "2026-12-12"
updated: "2026-12-12"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/http.rs"
    lines: "89-105"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/http.rs#L89-L105"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/http.rs"
    lines: "133-151"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/http.rs#L133-L151"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/service.rs"
    lines: "73-121"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/service.rs#L73-L121"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/service.rs"
    lines: "195-235"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/service.rs#L195-L235"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/agreement.rs"
    lines: "80-105"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/agreement.rs#L80-L105"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/lib.rs"
    lines: "126-135"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/lib.rs#L126-L135"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/party.rs"
    lines: "364-415"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/party.rs#L364-L415"
  - pin: "PIN-R1-impl-mpc"
    path: "scripts/cluster.sh"
    lines: "107-124"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/scripts/cluster.sh#L107-L124"
  - pin: "PIN-R1-impl-mpc"
    path: "node/tests/cluster.rs"
    lines: "46-70"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/tests/cluster.rs#L46-L70"
  - pin: "PIN-R1-impl-mpc"
    path: "README.md"
    lines: "7-14"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/README.md#L7-L14"
  - pin: "PIN-R1-impl-mpc"
    path: "README.md"
    lines: "86-93"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/README.md#L86-L93"
links:
  - type: "about"
    target: "IMP-impl-mpc"
  - type: "about"
    target: "PIN-R1-impl-mpc"
  - type: "about"
    target: "COD-mpc-node-service"
  - type: "about"
    target: "COD-mpc-ff4-keygen"
  - type: "about"
    target: "CON-shrincs-keys"
  - type: "cites"
    target: "GRV-000108"
  - type: "cites"
    target: "GRV-000130"
  - type: "cites"
    target: "FND-000363"
finding_type: "impl-bug"
claim: "Under the one-malicious-party model that PIN-R1-impl-mpc declares (README.md L7), a node that receives POST /keygen answers the client with a 48-byte pk it formats itself (node/src/service.rs L114-118, node/src/http.rs L133-151). Nothing authenticates that reply, and no pinned client compares it with the other nodes: scripts/cluster.sh L107-108, node/tests/cluster.rs L49-51 and the README run (L88) all take pk from the one node they asked. A malicious node that receives the request can therefore reply with a public key it generated alone, while taking part in the joint key generation honestly towards its peers. Funds sent to that key can be spent by that node alone, contrary to the four-party design."
targets: ["IMP-impl-mpc", "COD-mpc-node-service", "CON-shrincs-keys", "PIN-R1-impl-mpc"]
claimed_severity: "low"
severity_argument: "Low (policy/severity.yaml, severity-1). The SHRINCS key that the four nodes compute stays unforgeable and secret; what fails is the client's binding to it, in a prototype the README marks 'must not be used in production' (L12-14). The pinned scripts also expose a substitution at the first signature made by an honest node, because they verify every signature against the reply's pk (cluster.sh L116, L124; cluster.rs L70). A deployment that funds the key before any such signature loses those funds to the one node, so the medium row ('a misuse hazard ... not guarded against') is the alternative reading if the reviewers count client integration as normal use."
assumptions: "The adversary is the one malicious node the design allows, and the client sends POST /keygen to that node (any client that asks a single node does so with probability 1/4, or always if the malicious node is the one the client uses). The adversary can generate its own SHRINCS key locally. No network attacker is needed; a network attacker on the unauthenticated HTTP connection could substitute pk too, but that is outside the declared model and is not claimed here."
evidence: "Static primary-source trace at 431a01456b2376fb9bb0082ba7da2b19af1822e0. Nothing was built or run, and test_network is none. Steps in the body."
test_network: "none"
finder_confidence: 0.85
prior_art: "Checked shrincs.review main at 7f3f55c (2026-12-12): findings, leads and graveyard for records on the keygen reply, public-key confirmation or key substitution in SHRINCS-MPC. GRV-000108 raised this as a follow-up question (now TASK-001182). FND-000363 covers transport confidentiality of the node mesh and asks, as a follow-up, who may call /keygen and /sign; neither covers a malicious node replying with a different pk. GRV-000130 shows the joint keygen itself resists a planted signer, which is why the reply step matters. No record found on this point."
task: "TASK-001182"
lease: "LSE-001253"
follow_ups:
  - title: "Can a SHRINCS-MPC client tell which node lied when the four /status replies disagree on pk?"
    question: "/status returns each node's pk, and three honest nodes always agree. But a node that receives a /sign request can also return a signature under any key, and its /status reply is as unauthenticated as its /keygen reply. Is a 3-of-4 majority over plain HTTP enough for a client to pick the honest key and avoid the lying node for later requests, or does the client need the nodes to sign their replies with a key fixed at deployment?"
    why: "Comparing replies detects a lie but does not by itself say whom to trust next, and a client that keeps sending requests to the lying node keeps depending on it."
    targets: ["IMP-impl-mpc", "COD-mpc-node-service"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# A SHRINCS-MPC client takes the public key from the one node it asked

## Claim

In `PIN-R1-impl-mpc`, a client starts key generation with `POST /keygen` on one node. That node returns the
public key in its HTTP reply. The reply is built by that node alone and nothing authenticates it. None of the
pinned clients compares it with the other three nodes. So the one malicious node that the design allows can
take part in the joint key generation honestly, then hand the client a different public key that it generated
by itself. The client funds that key, and the node can then spend the funds alone. This bypasses the
four-party computation entirely.

## Evidence (static reading; nothing run)

1. **The reply comes from one node.** `node/src/http.rs` turns `POST /keygen` into `Op::Keygen` (L89-105), queues
   it as a local event, waits for this node's own result and writes it back to the client (L133-151). In
   `Node::keygen`, each node computes `pk` from the opened tips (`node/src/service.rs` L98) and formats its reply
   as `"pk":"<hex>","signatures":<n>` (L114-118). The reply carries no signature or MAC from the other nodes. A
   node running modified code can write any 48 bytes there.
2. **The agreement does not protect the client.** Nodes bind `pk` into `state_tag` (`service.rs` L232-235), and
   `Agreement::progress` echoes a hash of each node's `state_tag` and stops if the echoes differ
   (`node/src/agreement.rs` L80-105). This keeps the nodes consistent with each other. It does not reach the
   client: a malicious node can send its peers the honest `state_tag` and still reply to the client with its own
   key.
3. **The honest nodes always hold the same key.** Tips are opened with `open_agreed`. Each party takes its missing
   share from three copies and aborts unless they agree (`ff4/src/party.rs` L364-415). So the three honest nodes
   either hold the same `pk` or all stop. `GET /status` reports each node's `pk` (`node/src/lib.rs` L126-135;
   `service.rs` L195-230). A client that asks all four nodes therefore sees at least three equal answers, and a
   lone different answer identifies the substituting node.
4. **No pinned client compares.**
   - `scripts/cluster.sh` sends `/keygen` to node 0 (L107) and takes `pk` from that answer (L108). It calls
     `/status` on all four nodes, but only reads timing, traffic and memory fields from it.
   - `node/tests/cluster.rs` takes `pk` from `peers[0]` (L49-51).
   - The README's run sends `/keygen` to `h0` (L88). It then calls `/status` on `h1` (L92) but gives no step that
     compares keys.
5. **When a substitution would show up.** `cluster.sh` sends sign requests to the nodes in turn and verifies
   each signature against the `pk` it received (L115-116, L123-124), and `cluster.rs` does the same (L70). The
   first signature from an honest node would fail against a substituted key. This is detection after the fact.
   A client that funds the key before asking an honest node to sign has no earlier check.

## What this does not claim

- It does not claim a flaw in the joint key generation. The key the four nodes compute is sound (see
  `GRV-000130`). The gap is between that key and what the client is told.
- It does not claim any attack from outside the declared model. A network attacker on the plain HTTP
  connection could also replace `pk`, but that is a different adversary and is not assessed here.
- It does not claim that any real deployment was affected. Nothing was run.

## Suggested fix

Before a client uses a new key, it should fetch `pk` from all four nodes (from `/status`, or from the keygen
reply of each) and accept it only if at least three agree, refusing to use a node whose answer differs. The
README and `scripts/cluster.sh` should show this step. A stronger fix is for each node to sign its reply with
a long-term node key that the client knows in advance.

## Method

I read the pinned commit as data. Nothing was built or run. I traced the `/keygen` path from the HTTP handler to
`Node::keygen` and back, checked the agreement and the opening to see what the nodes check among themselves,
and then read every pinned client of the HTTP interface (the cluster script, the cluster test and the README)
for a comparison of public keys. No subagents were used.
