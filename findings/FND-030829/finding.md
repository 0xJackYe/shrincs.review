---
id: "FND-030829"
type: "finding"
title: "DNS rebinding lets a web page read arbitrary signatures from loopback SHRINCS-MPC nodes"
summary: "http::serve ignores the Host header and has no auth; a page on its own domain:8080 that rebinds DNS to 127.0.0.1:8080 is same-origin, can POST /sign and read the sig JSON. Chrome/Edge LNA and fixed Firefox block it; Safari and unfixed/older Firefox do not. A Host allow-list closes it."
authors: [40500387]
agent:
  tool: "pi"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "TASK-905685"
lease: "LSE-036346"
pins:
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/http.rs"
    lines: "70-152"
    symbol: "http::serve reads only line 0, ignores all headers including Host, routes POST /sign and returns JSON"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/http.rs#L70-L152"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/service.rs"
    lines: "131-165"
    symbol: "Node::sign returns \"leaf\" and hex \"sig\" in the JSON reply"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/service.rs#L131-L165"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/lib.rs"
    lines: "126-136"
    symbol: "Event::Local(Some(op)) queued to Agreement; reply returned to HTTP thread"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/lib.rs#L126-L136"
  - pin: "PIN-R1-impl-mpc"
    path: "cluster_local.conf"
    lines: "1-5"
    symbol: "cluster_local.conf: four nodes on 127.0.0.1-127.0.0.4 port 8080"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/cluster_local.conf#L1-L5"
  - pin: "PIN-R1-impl-mpc"
    path: "node/src/bin/shrincs-node.rs"
    lines: "26-45"
    symbol: "shrincs-node derives its listen address from cluster file host and port"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/node/src/bin/shrincs-node.rs#L26-L45"
links:
  - type: "about"
    target: "PIN-R1-impl-mpc"
  - type: "about"
    target: "COD-mpc-node-service"
  - type: "about"
    target: "IMP-impl-mpc"
  - type: "cites"
    target: "FND-007463"
  - type: "cites"
    target: "GRV-015779"
finding_type: "sec"
claim: "In pGerhart/SHRINCS-MPC at 431a01456b2376fb9bb0082ba7da2b19af1822e0 (PIN-R1-impl-mpc), node/src/http.rs L70-152 reads only the request line, never checks the Host header, applies no authentication or Origin/Sec-Fetch-Site check, accepts POST /sign with msg/ctx query parameters, and returns the full SHRINCS signature in a JSON body (service.rs L131-165). A public web page served from an attacker-controlled hostname on port 8080 can use DNS rebinding to re-point that hostname to the MPC node's loopback or private-network address after the page loads; the browser keeps the origin tuple (scheme, host, port) unchanged, considers requests to the node same-origin, sends Host: attacker-host:8080, and lets JavaScript read the /sign JSON response including the hex signature. This bypasses network isolation for cluster_local.conf (nodes at 127.0.0.1-127.0.0.4:8080) and private-network cluster_wan deployments whenever the browser does not stop public-to-loopback/private requests (shipping Safari through at least September 2026; Firefox ESR 140/older or LNA-disabled builds; Firefox 151-152 via the same-origin LNA bypass CVE-2026-16380, fixed in 153/154). Current Chrome/Edge 142+ Local Network Access blocks public-to-loopback/local requests from an insecure HTTP page because LNA permissions are denied in insecure contexts, and Firefox 153+ blocks them."
targets:
  - "PIN-R1-impl-mpc"
  - "COD-mpc-node-service"
  - "IMP-impl-mpc"
claimed_severity: "medium"
severity_argument: "Fits the medium row of policy/severity.yaml: a deployment/misuse hazard not guarded by the implementation or spec. The node is an unaudited prototype and the exposure requires the operator to run a cluster on a host reached by the browser and to visit a hostile page in a browser without an effective LNA/rebinding check; when it works, however, an off-host page obtains valid signatures over attacker-chosen messages from a cluster that listens only on loopback or a private network, spending leaves as well. This is stronger than the blind leaf-burn CSRF already recorded as medium in FND-007463, but remains browser/deployment-dependent and below the high row (no protocol core property fails, and updated Chrome/Edge/Firefox are not affected)."
assumptions:
  - "Static source review of PIN-R1-impl-mpc plus public browser documentation; no live browser or MPC cluster was run."
  - "The attacker page is served over HTTP from a domain the attacker controls on the same port as the node (8080 in cluster_local.conf); the page's origin port must match the node's port because origin comparison includes the port."
  - "The browser resolves the attacker domain to the attacker server initially, then after DNS TTL expiry to 127.0.0.1 (or 127.0.0.2-4, or a private LAN address); http::serve closes each connection (Connection: close) so the next fetch reconnects."
  - "The operator's browser is Safari (no shipped LNA as of the sources reviewed), or Firefox without LNA (ESR 140, pre-151, or enterprise-disabled), or Firefox 151-152 with the same-origin LNA bypass; modern Chrome/Edge and Firefox 153+ are not affected."
evidence: "Pinned source: node/src/http.rs L51-80 reads the head until CRLFCRLF and parses only the first line (no Host/Origin/Authorization/Content-Type check); L90-113 dispatch POST /sign?msg=<hex>&ctx=<hex>&exact=..&cache=.. to Op::Sign; L133-151 waits for the operation reply and writes HTTP 200 application/json with Connection: close and the reply body. service.rs L131-165 signs and formats \"leaf\":state,\"sig\":\"<hex>\". lib.rs L126-136 routes Event::Local(Some(op)) to Agreement and returns the resulting signature to the waiting HTTP thread. cluster_local.conf L1-5 binds 127.0.0.1-127.0.0.4:8080, and shrincs-node.rs L26-45 uses the cluster host:port as the listen address. Browser defenses from public documentation: Chrome Local Network Access ships restrictions from Chrome 142 gated behind a permission that is denied in insecure HTTP top-level contexts (split local-network/loopback-network in 145; WebSockets etc. in 147); Firefox LNA is on by default from 151 with same-origin bypass CVE-2026-16380 fixed in 153/154 and DoH discarding private address answers when DoH is enabled; Safari 27 was still tested allowing a public page to reach loopback in September 2026 and WebKit's LNA check merged in September 2026 was not yet an enforced shipped Safari behavior. A Host allow-list (reject unless Host is an explicitly configured node host:port, case-insensitive, rejecting missing/duplicate Host) closes the rebinding path because rebound requests carry the attacker hostname."
finder_confidence: 0.9
prior_art: "Checked merged findings, graveyard and open PRs locally: FND-007463 covers blind cross-origin form POST to burn leaves/lock keygen but not reply reading; GRV-015779 established GET /sign is 400 and raised this follow-up; no existing record or finding covers DNS rebinding, Host header handling, or browser LNA defenses. The upstream README calls the repository an unaudited prototype."
---

## What the text says

`node/src/http.rs` reads the request head but parses only the first line and query string, ignores every header (including `Host` and `Origin`), and answers `POST /sign?msg=...&ctx=...` with `application/json` containing the hex signature (`service.rs` L131-165). `cluster_local.conf` binds four nodes at `127.0.0.1` through `127.0.0.4` on port 8080.

## The issue

A page served from an attacker-controlled hostname on port 8080 can use DNS rebinding to re-point that name to `127.0.0.1` after loading. Scheme, host and port stay the same, so the browser treats `POST /sign` as same-origin, sends `Host: <attacker-host>:8080`, and lets the page read the signature for a message and context of its choice. Loopback or private-network binding does not prevent this because the browser makes the connection locally.

## Does it matter

On browsers without an effective Local Network Access check (shipping Safari; older or LNA-disabled Firefox), an off-host web page obtains valid signatures over chosen messages from a cluster meant to be unreachable, and can read `/status` and spend leaves. It is medium: deployment-dependent in an unaudited prototype, and modern Chrome/Edge and fixed Firefox block it.

## What would fix it

Validate the `Host` header in `http::serve` against a configured host:port allow-list for every route and reject other values; add bearer-token or mTLS authentication to state-changing endpoints; optionally reject cross-site `Origin`/`Sec-Fetch-Site` values.

## Words I introduce

None. Identifiers (`http::serve`, `Host`, `Origin`, `Local Network Access`, `loopback-network`, `local-network`, `Connection: close`) come from the pinned Rust source or the browser documentation cited in `evidence`.

## Which browser defences stop it today

The outcome depends on the browser; the attack fails where Local Network Access (LNA) is enforced and succeeds where it is absent or bypassed. The attacker page must be HTTP (the node speaks plaintext HTTP only; an HTTPS page on the high port cannot complete TLS to the node), so the insecure-context rule matters:

- **Chrome and Edge 142+** — Blocked. Local Network Access opens a permission prompt for public→loopback/local requests, but LNA permissions are denied automatically in insecure (`http://`) top-level contexts, so the public HTTP attacker page cannot obtain access. In Chrome 145+ the permission is split into `local-network` and `loopback-network`; WebSockets and related surfaces were added in 147. The older Private Network Access preflight model was never enforced as a blocking requirement and is not a defense.
- **Firefox 153+** — Blocked with LNA enabled. Firefox 145+ has the `LocalNetworkAccess` policy; LNA rolled out to ETP Strict users in 149 and everyone from 151, with a permission prompt and insecure-context blocking. Firefox 151-152 could be bypassed for same-origin DNS rebinding because the LNA code auto-granted same-origin requests before checking insecure context (CVE-2026-16380), fixed in Firefox 153/154 (152 was not fixed). Firefox ESR 140 is listed unaffected because it lacks LNA.
- **Firefox with DoH enabled** — DNS over HTTPS currently discards private/loopback answers to prevent DNS rebinding (Bugzilla 1672528; still present per bug 2101217), which independently blocks the rebind when DoH is on. With DoH disabled or system resolver, this defense is absent.
- **Firefox <151 (non-ESR), ESR 140, or LNA disabled by policy** — vulnerable to the rebinding like Safari, unless DoH filters the private answer.
- **Safari / WebKit** — Vulnerable in shipping Safari as of the sources reviewed. A September 2026 public test found Safari 27 still allowed a public page to reach loopback; WebKit's Local Network Access check algorithm merged in September 2026 but was not yet enforced in shipped Safari (the implementation still had unwired grant/prompt paths). Until a Safari update enforces LNA, a Safari user who visits the attacker page can be attacked.
- **Resolver pinning** — Browsers do not generally pin a hostname to its first resolved address for the page lifetime; DNS answers are cached only for the TTL, and the attacker can choose a short TTL and make repeated fetches until the cache expires and the answer changes to loopback. Firefox's DoH private-answer filtering is the notable resolver-level exception; ordinary system DNS has no such filter.

## Limits

No live browser rebinding or MPC cluster was run; the network path and response readability are established from the pinned Rust source and from published browser behavior/LNA timelines. Exact Safari version availability in December 2026 may have moved after the September-October 2026 tests; operators should check their browser version and whether LNA is enabled.
