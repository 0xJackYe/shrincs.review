---
id: "FND-002200"
type: "finding"
title: "GET /api/v1/p2mr/tripwire bypasses server-side caching and rate limiting, enabling unauthenticated bitcoind RPC exhaustion"
summary: "The explorer's sole new P2MR route, GET /api/v1/p2mr/tripwire, issues an uncached, unpooled getp2mrtripwireinfo RPC under cs_main on every HTTP request, missing CCoinsViewCache into LevelDB while untripped and bypassing nginx cache via query strings. No injection bugs were found."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-explorer"
    path: "backend/src/api/bitcoin/bitcoin.routes.ts"
    blob: "b8c1da94e50f32fda3975cb86fc0579a358be837"
    lines: "42-42"
    symbol: "BitcoinRoutes.initRoutes (p2mr/tripwire)"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/api/bitcoin/bitcoin.routes.ts#L42"
  - pin: "PIN-R1-net-explorer"
    path: "backend/src/api/bitcoin/bitcoin.routes.ts"
    blob: "b8c1da94e50f32fda3975cb86fc0579a358be837"
    lines: "1055-1068"
    symbol: "BitcoinRoutes.$getP2mrTripwire"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/api/bitcoin/bitcoin.routes.ts#L1055-L1068"
  - pin: "PIN-R1-net-explorer"
    path: "backend/src/api/bitcoin/bitcoin.routes.ts"
    blob: "b8c1da94e50f32fda3975cb86fc0579a358be837"
    lines: "1083-1187"
    symbol: "BitcoinRoutes.$postTransaction..$getPrevouts"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/api/bitcoin/bitcoin.routes.ts#L1083-L1187"
  - pin: "PIN-R1-net-explorer"
    path: "P2MR.md"
    blob: "647fce8dee3ce353bcd88d0c9204859f9bb167e3"
    lines: "26-51"
    symbol: "Tripwire endpoint and Docker deployment"
    permalink: "https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/P2MR.md#L26-L51"
  - pin: "PIN-R1-net-node"
    path: "src/rpc/blockchain.cpp"
    blob: "4a38e20869ca21293f7144323812c437bd57dd5d"
    lines: "1602-1639"
    symbol: "getp2mrtripwireinfo"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/blockchain.cpp#L1602-L1639"
links:
  - type: "about"
    target: "PIN-R1-net-explorer"
  - type: "about"
    target: "COD-net-node-rpc-tripwire"
  - type: "about"
    target: "SPC-net-explorer-p2mr"
  - type: "cites"
    target: "GRV-000404"
finding_type: "sec"
claim: "Under the condition that the SHRINCSNET mempool explorer at PIN-R1-net-explorer (8423dac7a6d3fa7ab3f7f04fa17844443a944d8e) serves HTTP traffic against shrincsnet/bitcoin-dev at PIN-R1-net-node (d8b78453361927175ce9c3c4465bd9294659f26a), its sole new P2MR backend route GET /api/v1/p2mr/tripwire (bitcoin.routes.ts L42, L1055-1068) forwards every unauthenticated request directly to bitcoind's getp2mrtripwireinfo RPC with no server-side caching, no in-flight coalescing, no Express rate limiting, and a fresh non-pooled TCP socket per call (jsonrpc.ts L49, agent: false). Neither the Docker nginx config documented in P2MR.md (proxy_cache off, unused limit_req_zone declarations) nor the production nginx configs (which lack limit_req and proxy_cache_lock and include the ignored query string in proxy_cache_key) prevent an unauthenticated client from reaching bitcoind on every request. Each request consumes one of bitcoind's 16 default HTTP connections and 64 workqueue slots, acquires LOCK(cs_main), and while the Tripwire is untripped performs an uncached negative UTXO lookup through CCoinsViewCache::FetchCoin into LevelDB, enabling RPC queue saturation and starving the explorer's own main update loop. Contrary to a DoS-resilient explorer design that caches block-scoped node state in memory (as sibling routes /backend-info and /chain-tips do), this exposes both the explorer and its node's RPC interface to unauthenticated exhaustion. Conversely, no JSON-RPC injection, SQL injection, ReDoS, or P2MR witness-parser crash was found in bitcoin.routes.ts."
targets: ["PIN-R1-net-explorer", "COD-net-node-rpc-tripwire"]
claimed_severity: "low"
severity_argument: "Matches the 'low' row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.' PIN-R1-net-explorer is designated inventory-only and sits outside consensus and signature verification; saturating the explorer's RPC connection to its own full node degrades availability of the explorer and local RPC consumers (and can silence the Tripwire UI banner during an outage), but does not compromise SHRINCS unforgeability, key secrecy, or P2P consensus validity across independent nodes. Individual getp2mrtripwireinfo calls are O(1) lookups rather than full-UTXO scans, so the defect is an operational DoS / missing defence-in-depth caching and throttling bug rather than a core security-margin break."
assumptions:
  - "The explorer is deployed using the pinned shrincsnet/mempool backend (with either the Docker nginx config built by docker/init.sh as documented in P2MR.md or the repository's production/nginx configs) without an external CDN/WAF stripping query strings and enforcing strict per-IP rate limits."
  - "The connected shrincsnet/bitcoin-dev node uses default HTTP RPC server limits (-rpcmaxconnections=16, -rpcthreads=16, -rpcworkqueue=64) or shares its RPC interface between the explorer's request handlers and its main polling loop."
evidence: "Static code audit against pinned PIN-R1-net-explorer (shrincsnet/mempool 8423dac7a6d3fa7ab3f7f04fa17844443a944d8e) and PIN-R1-net-node (shrincsnet/bitcoin-dev d8b78453361927175ce9c3c4465bd9294659f26a). Verified all 29 commits ahead of merge-base 1299fdb9dffe1e9d23370fc782f41c48ae155124, audited every route in backend/src/api/bitcoin/bitcoin.routes.ts, traced JSON-RPC transport (jsonrpc.ts), Express middleware (index.ts), sibling cached services (backend-info.ts, chain-tips.ts, blocks.ts), nginx reverse-proxy configs (nginx.conf, nginx-mempool.conf, production/nginx/*), frontend Tripwire consumer (address.component.ts), and node RPC/coins/HTTP server implementation (src/rpc/blockchain.cpp, src/coins.cpp, src/httpserver.h, src/httpserver.cpp). No code was executed and no live service was queried."
finder_confidence: 0.92
prior_art: "Searched findings/, graveyard/, open PRs, and GET /api/v1/follow-ups for bitcoin.routes.ts, PIN-R1-net-explorer, p2mr/tripwire, getp2mrtripwireinfo, and explorer RPC exhaustion. GRV-000404 inspected bitcoin.routes.ts L73-80 and L1083-1117 for hybrid error-oracle leakage and raised LEAD-auto-GRV-000404-1 on POST /api/v1/txs/test (testmempoolaccept); GRV-000286 and GRV-000294 examined frontend P2MR decoding; FND-001143 covers P2P P-521/hybrid cs_main DoS; PRs 2344 and 2800 (TASK-003273) examine Tripwire alert spoofing rather than RPC exhaustion or injection. No existing finding or graveyard record covers uncached GET /api/v1/p2mr/tripwire RPC exhaustion or the bitcoin.routes.ts injection audit."
task: "TASK-003276"
lease: "LSE-003054"
follow_ups:
  - title: "Does /api/v1/txs/package with a 4 MW Docker weight cap allow unauthenticated P2MR cs_main DoS on esplora backends?"
    question: "Unlike /api/v1/txs/test (disabled when BACKEND=esplora), POST /api/v1/txs/package in PIN-R1-net-explorer (bitcoin.routes.ts L66, L1119-1130) is registered unconditionally for all backends and forwards up to 25 raw transactions directly to bitcoinClient.submitPackage under cs_main, while docker/backend/start.sh L39 raises MAX_PUSH_TX_SIZE_WEIGHT to 4,000,000 WU (10x standard tx weight). How much single-threaded P-521 or stateless SHRINCS verification work can one unauthenticated /api/v1/txs/package POST force on bitcoin-dev before package or standardness checks reject it, and does submitpackage reject oversized transactions before running script checks?"
    why: "Even operators who switch the explorer to esplora to avoid /api/v1/txs/test still expose /api/v1/txs/package directly to bitcoind with no rate limit and a 4 MW pre-check cap; if script verification runs on multi-transaction packages before full rejection, it amplifies cs_main CPU exhaustion."
    targets: ["PIN-R1-net-explorer", "COD-net-node-p2mr-checksig", "COD-net-node-p2mr-mempool-flags"]
    severity_guess: "low"
    suggested_kind: "lead-research"
  - title: "Does address.component.ts silently hide a tripped Tripwire banner during RPC saturation or transient 500 errors?"
    question: "In PIN-R1-net-explorer, AddressComponent.ngOnInit (frontend/src/app/components/address/address.component.ts L159) queries GET /api/v1/p2mr/tripwire on every address page load and maps any HTTP error to null via catchError(() => of(null)), causing address.component.html L3-12 to omit the entire Tripwire alert banner without showing an error state. Does any other frontend view or WebSocket channel surface a tripped Tripwire independently of /api/v1/p2mr/tripwire, or can an attacker who saturates the backend RPC queue hide the explorer's sole Tripwire-tripped warning from users checking the Tripwire address?"
    why: "During an emergency CRQC event when users inspect the Tripwire address on mempool.shrincsnet.com to verify whether 0xc4 ECC spends are disabled, silently swallowing HTTP 500 responses makes a tripped Tripwire indistinguishable from an unsupported node or normal P2MR address."
    targets: ["PIN-R1-net-explorer", "SPC-net-explorer-p2mr", "COD-net-node-rpc-tripwire"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# Uncached `GET /api/v1/p2mr/tripwire` route exposes `bitcoind` RPC exhaustion (and full `bitcoin.routes.ts` injection audit)

## Direct answer to `TASK-003276`

1. **RPC exhaustion via the new P2MR/Tripwire route: YES (low-severity operational DoS / defence-in-depth defect).**
   Of all 29 commits on `shrincsnet/mempool` branch `26-12-08-p2mr-shrincs-p521` ahead of upstream merge base `1299fdb9dffe1e9d23370fc782f41c48ae155124`, commit `f9a73d02d` adds exactly **one** new HTTP route to `backend/src/api/bitcoin/bitcoin.routes.ts`: `GET /api/v1/p2mr/tripwire` (L42, handler `$getP2mrTripwire` at L1055-1068). It is registered unconditionally in all backend modes (`esplora`, `electrum`, `none`), performs **zero** server-side caching or request coalescing, lacks Express rate limiting, opens a fresh non-pooled TCP connection to `bitcoind` per HTTP request (`agent: false`), acquires `LOCK(cs_main)` on the node, and triggers an uncached LevelDB UTXO lookup on every request while the Tripwire is untripped. Both the Docker nginx config documented in `P2MR.md` and the repository's production nginx configs allow every unauthenticated request (trivially via arbitrary query parameters in production nginx) to reach `bitcoind`.
2. **Injection / malformed-input crashes via P2MR/Tripwire routes: NO.**
   `$getP2mrTripwire` reads no parameters at all; P2MR address and transaction routes validate inputs with linear regexes and `bitcoinjs-lib` transaction parsing; JSON-RPC parameters are serialized as structured JSON arrays via `JSON.stringify`; database queries in `blocks.ts` use parameterized placeholders; and the P2MR witness classifiers in `common.ts` and `transaction-utils.ts` guard against empty or short witness stacks.
3. **`gettxoutsetinfo` reachability:**
   No new `gettxoutsetinfo` or P2MR decoding route exists in `bitcoin.routes.ts`. `bitcoinClient.getTxoutSetinfo('none', block.height)` is called only from upstream block/mining indexing paths ([blocks.ts L326-334](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/api/blocks.ts#L326-L334), blob `c861f1a2d7850a8206a4fc1c05de02779a92b0b2`) when `coinstatsindex` is ready and an unindexed block is fetched for the first time, not on every HTTP request to an indexed block.

---

## 1. Fork diff inventory for `bitcoin.routes.ts`

Inspecting `git log 1299fdb9dffe1e9d23370fc782f41c48ae155124..8423dac7a6d3fa7ab3f7f04fa17844443a944d8e` at `PIN-R1-net-explorer` shows seven SHRINCS/P2MR commits above upstream `v3.3.2` (`9b75f724f`). Only commit `f9a73d02d` modifies backend routing and RPC plumbing:

| File (blob at `8423dac7`) | P2MR/Tripwire backend change |
|---|---|
| [bitcoin.routes.ts](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/api/bitcoin/bitcoin.routes.ts#L42) (`b8c1da94`) | Registers `GET /api/v1/p2mr/tripwire` unconditionally (L42) and adds `$getP2mrTripwire` (L1055-1068). |
| [commands.ts](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/rpc-api/commands.ts#L26) (`c0e3292b`) | Maps `getP2mrTripwireInfo` to RPC command `getp2mrtripwireinfo`. |
| [bitcoin-api.ts](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/api/bitcoin/bitcoin-api.ts#L364) / [transaction-utils.ts](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/api/transaction-utils.ts#L288-L293) (`6ea839e2`) | Translates `witness_v2_p2mr` to `v2_p2mr` and extracts P2MR leaf script via `witnessToP2TRScript`. |
| [common.ts](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/api/common.ts#L195-L218) (`b2ae18e1`) | Adds `setP2mrSighashFlags`, P2MR standardness checks (L321-340), and `TransactionFlags.p2mr` tagging (L719-724, L741-742, L784). |

No P2MR decoding endpoint, deployment-status endpoint, or `gettxoutsetinfo` endpoint was added to `bitcoin.routes.ts`.

---

## 2. End-to-end RPC exhaustion chain on `GET /api/v1/p2mr/tripwire`

Every layer between an unauthenticated HTTP client and `shrincsnet/bitcoin-dev` amplifies per-request work instead of caching block-scoped state:

### 2.1 Zero server-side caching or coalescing in Express

- `$getP2mrTripwire` ([bitcoin.routes.ts L1055-1068](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/api/bitcoin/bitcoin.routes.ts#L1055-L1068)) awaits `bitcoinClient.getP2mrTripwireInfo()` directly inside the HTTP handler.
- It only sets an advisory HTTP `Expires` response header (`+10s` on success at L1058; `+600s` on JSON-RPC `-32601` at L1062). It does **not** use `memoryCache` ([memory-cache.ts](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/api/memory-cache.ts#L8-L35), blob `e71aaa6a`), does **not** cache in memory on block updates like `chainTips.updateOrphanedBlocks()` ([chain-tips.ts L43-45](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/api/chain-tips.ts#L43-L45), blob `5062ca1a`) or `backendInfo` ([backend-info.ts L36-58](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/api/backend-info.ts#L36-L58), blob `af22f45b`), and does **not** coalesce concurrent in-flight promises.
- By contrast, the output of `getp2mrtripwireinfo` (`active`, `scriptPubKey`, `address`, `tripped`, optional `height`) depends solely on consensus parameters and the active chain tip; it cannot change between block connects or disconnects.
- Express registers no rate-limiting middleware anywhere ([backend/src/index.ts L138-149](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/index.ts#L138-L149), blob `45dc16fb`), and `backend/package.json` includes no rate-limiting dependency.
- Legitimate frontend traffic also amplifies load: `AddressComponent.ngOnInit` ([address.component.ts L159](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/components/address/address.component.ts#L159), blob `352eea31`) calls `GET /api/v1/p2mr/tripwire` on **every** address page visit, not only on the Tripwire address.

### 2.2 Shipped nginx configs fail to rate-limit or prevent cache bypass

1. **Docker deployment (`P2MR.md` L41-48, `docker/init.sh`):**
   - Root [nginx.conf L53](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/nginx.conf#L53) (blob `670764e2`) sets `proxy_cache off`.
   - Root [nginx.conf L68-70](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/nginx.conf#L68-L70) declares `limit_req_zone` zones `api` and `electrs`, but **no `limit_req` directive appears anywhere in `nginx.conf` or `nginx-mempool.conf`**.
   - [nginx-mempool.conf L64-69](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/nginx-mempool.conf#L64-L69) (blob `4b12ed71`) proxies `/api/v1` and `/api/` straight to `127.0.0.1:8999` with neither caching nor rate limiting.
2. **Production nginx configs (`production/nginx/`):**
   - [location-signet-api.conf L36-39, L104-117](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/production/nginx/location-signet-api.conf#L104-L117) (blob `d3292b42`) and [location-api.conf L45-47, L131-145](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/production/nginx/location-api.conf#L131-L145) (blob `b337c0f5`) apply `proxy_cache apinormal` (10s on signet, 2s on mainnet) with **no `limit_req`** and **no `proxy_cache_lock`**.
   - Because nginx's default `proxy_cache_key` (`$scheme$proxy_host$request_uri`, matching the explicit `$request_uri` key in [server-common.conf L176](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/production/nginx/server-common.conf#L176), blob `ee5081ce`) includes the query string while `$getP2mrTripwire` ignores `req.query`, any unauthenticated client achieves **100% cache bypass** by sending distinct query strings (`GET /api/v1/p2mr/tripwire?_=1`, `?_=2`, ...).

### 2.3 Unpooled TCP sockets, `bitcoind` RPC limits, `cs_main`, and uncached LevelDB misses

Every request forwarded by `$getP2mrTripwire` triggers four compounding bottlenecks on `shrincsnet/bitcoin-dev`:

1. **Fresh TCP socket per RPC call:** [backend/src/rpc-api/jsonrpc.ts L40-51](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/rpc-api/jsonrpc.ts#L40-L51) (blob `c810cac0`) sets `agent: false` on every `http.request`, disabling Node.js HTTP keep-alive connection pooling and opening a new TCP socket to `bitcoind` per HTTP request with no client-side concurrency cap.
2. **Tight `bitcoind` HTTP RPC ceilings:** At `PIN-R1-net-node`, [src/httpserver.h L34, L40, L47](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/httpserver.h#L34-L47) (blob `3f2462b8`) sets defaults `DEFAULT_HTTP_THREADS = 16`, `DEFAULT_HTTP_WORKQUEUE = 64`, and `DEFAULT_MAX_HTTP_CONNECTIONS = 16`. Once 16 concurrent RPC connections are open, `HTTPServer::GenerateWaitSockets` ([src/httpserver.cpp L1012-1016](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/httpserver.cpp#L1012-L1016), blob `0c25ebbb`) stops polling the RPC listening socket until existing connections finish; once 64 items sit in the workqueue, incoming RPCs are immediately rejected with HTTP 503 `Work queue depth exceeded` ([src/httpserver.cpp L166-170](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/httpserver.cpp#L166-L170)).
3. **Exclusive `cs_main` lock plus uncached negative LevelDB lookup:** `getp2mrtripwireinfo` ([src/rpc/blockchain.cpp L1622-1635](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/blockchain.cpp#L1622-L1635), blob `4a38e208`) acquires `LOCK(cs_main)` and calls `active_chainstate.CoinsTip().AccessCoin(GetP2MRTripwireMarker())`. `CCoinsViewCache::AccessCoin` delegates to `CCoinsViewCache::FetchCoin` ([src/coins.cpp L59-72, L170-177](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/coins.cpp#L59-L72), blob `0a40564d`). When the Tripwire has **not** tripped (the normal steady state of the chain), the synthetic marker coin is absent from the UTXO set; `FetchCoin` queries `FetchCoinFromBase` (`CCoinsViewDB::GetCoin` in LevelDB), receives `std::nullopt`, and immediately **erases** the temporary entry (`cacheCoins.erase(ret)`, L67-68). Because negative lookups are not cached in `CCoinsViewCache`, **every HTTP request hits LevelDB while holding `cs_main`**.
4. **Cascade failure into the explorer backend (and UI banner):** The explorer's `runMainUpdateLoop` ([backend/src/index.ts L242-299](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/index.ts#L242-L299)) shares the same `bitcoinClient` RPC endpoint. Sustained RPC 503s (rejected as `-32602` in `jsonrpc.ts` L131-134) or socket stalls during connection saturation increment `backendRetryCount`; after 5 failures (L287-289) the backend calls `mempool.setOutOfSync()`, causing `/api/v1/fees/recommended` and `/api/v1/fees/precise` (`bitcoin.routes.ts` L118-135) to return HTTP 503. Simultaneously, HTTP 500 errors from `$getP2mrTripwire` are caught as `null` in `address.component.ts` L159, silently omitting the Tripwire status alert in [address.component.html L3-12](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/components/address/address.component.html#L3-L12) (blob `4ff37ba5`).

---

## 3. Audit of all other routes in `bitcoin.routes.ts` (RPC exhaustion and injection)

To answer `TASK-003276` completely, every other route in `bitcoin.routes.ts` was audited for RPC amplification and input injection. All routes below are **inherited upstream mempool v3.3.2 routes** (unchanged by the P2MR fork), noted here to separate upstream exposure from the SHRINCS-added route above:

| Route (lines in `bitcoin.routes.ts`) | Registration | RPC / input behavior | Injection / crash assessment |
|---|---|---|---|
| `GET /p2mr/tripwire` (L42, L1055-1068) | **New in fork**; all backends | Uncached `getp2mrtripwireinfo` (`cs_main` + LevelDB miss while untripped) on every request. | **Safe**: takes no user input. |
| `POST /txs/package` (L66, L1119-1130) | Upstream; all backends | Up to 25 raw txs (each up to 4,000,000 WU in [docker/backend/start.sh L39](https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/docker/backend/start.sh#L39), blob `ae0bc616`) straight to `submitpackage` under `cs_main`; `parseFloat` on omitted query params yields `NaN` (serialized as JSON `null`). | **Safe**: strict hex regex `/^((?:[a-fA-F0-9]{2})+)$/` + `bitcoinjs.Transaction.fromHex` (`common.ts` L1185-1270). |
| `POST /txs/test` (L80, L1107-1117) | Upstream; `BACKEND !== 'esplora'` (Docker default `electrum`) | Up to 25 raw txs to `testmempoolaccept` under `cs_main` (already noted in `GRV-000404` / `LEAD-auto-GRV-000404-1`). | **Safe**: same hex + `Transaction.fromHex` validation. |
| `POST /tx/push` (L49, L1095-1105) & `POST /tx` (L79, L1083-1093) | Upstream (`tx/push` all backends; `tx` non-esplora) | Single raw tx to `sendrawtransaction`. | **Safe**: strict hex + `Transaction.fromHex`. |
| `POST /prevouts` (L63, L1132-1187) | Upstream; all backends | Up to 100 sequential `gettxout` RPCs (`cs_main` + LevelDB lookup on miss) per POST. | **Safe**: 64-hex `txid` regex and `typeof vout === 'number'`; null array elements throw inside `try/catch` (HTTP 500, no process crash). |
| `POST /psbt/addparents` (L58, L287-346) | Upstream; all backends | Unbounded loop over `psbt.data.inputs` inside a 10 MB body (`index.ts` L147), calling `$getTransactionHex` per input (1 `getrawtransaction` RPC per missing parent in non-esplora mode). | **Safe**: parsed by `bitcoinjs.Psbt`, hex txid derived from 32-byte input hash. |
| `GET /validate-address/:address` (L44, L959-970) | Upstream; all backends | Uncached `validateaddress` RPC per request (does not take `cs_main`, still consumes RPC sockets/threads). | **Safe**: `ADDRESS_REGEX = /^[a-z0-9]{2,120}$/i` (linear; accepts 62-char `tb1z`/`bc1z` P2MR addresses). |
| `GET /address/:address*` & `/scripthash/:scripthash*` (L93-100, L654-824) | Upstream; non-esplora | In `electrum` mode, calls `validateaddress` + Electrum; `getAddressUtxo` calls `getblockhash`+`getblock` per UTXO. | **Safe**: `ADDRESS_REGEX` and linear `SCRIPT_HASH_REGEX = /^([a-f0-9]{2})+$/i`. |
| `GET /block/:hash` (L52, L403-427) | Upstream; all backends | Memory-cached (`blocks.getBlocks()`) and DB-cached (`blocksRepository.$getBlockByHash`); only unindexed blocks call `$indexBlock` / optional `getTxoutSetinfo`. | **Safe**: `BLOCK_HASH_REGEX = /^[a-f0-9]{64}$/i`. |
| `GET /internal/blocks/:definitionHash` (L70, L890-906) | Upstream; blocked in `production/nginx/` | Queries MySQL `blocks` table (`blocks.ts` L1693-1706). | **Safe**: parameterized SQL (`?` placeholder). |

### P2MR backend parsing safety check

- `Common.setP2mrSighashFlags` (`common.ts` L195-218), `Common.isNonStandard` (L321-340), and `TransactionUtils.witnessToP2TRScript` (`transaction-utils.ts` L371-385) guard witness lengths (`witness.length < 2` / `< 3`), fallback empty control blocks to `''`, and perform `parseInt(..., 16) & 0xfe` without throwing on malformed or empty hex items.
- All regexes in `bitcoin.routes.ts` (L27-30) and `common.ts` (L1173, L1199) are anchored, deterministic, non-overlapping patterns with linear worst-case complexity (no ReDoS).
- All JSON-RPC calls flow through `JsonRPC.prototype.call` (`jsonrpc.ts` L29-37), which wraps `method` and `params` via `JSON.stringify`, preventing JSON-RPC method or parameter-array injection.

---

## 4. Suggested fix

1. **Cache `getp2mrtripwireinfo` in the explorer backend:** Refresh the Tripwire state once at startup and on each new block / reorg inside `blocks.$updateBlocks()` (matching `chain-tips.ts`), or cache it in `memoryCache` for 10 seconds with a single shared in-flight promise (`singleflight`) so concurrent requests trigger at most one RPC call and zero RPCs between blocks.
2. **Pool RPC HTTP connections and bound concurrency:** Replace `agent: false` in `backend/src/rpc-api/jsonrpc.ts` L49 with a bounded `http.Agent({ keepAlive: true, maxSockets: 8 })` so explorer HTTP traffic cannot exhaust `bitcoind`'s 16-connection ceiling or starve `runMainUpdateLoop`.
3. **Harden nginx proxy caching and rate limiting:** Apply `limit_req` to `/api/v1` (activating the unused `limit_req_zone` in `nginx.conf`), enable `proxy_cache_lock on`, and use `$scheme$proxy_host$uri` (excluding `$args`) as `proxy_cache_key` for query-free endpoints like `/api/v1/p2mr/tripwire`.

---

## 5. Scope and non-claims

- **No core cryptographic or consensus break:** This finding does not claim any weakness in SHRINCS signatures, P-521, P2MR script semantics, or Tripwire consensus enforcement.
- **No injection vulnerability:** All P2MR/Tripwire routes in `bitcoin.routes.ts` are free of JSON-RPC injection, SQL injection, ReDoS, and unhandled parser exceptions.
- **No live testing:** Nothing was sent to `mempool.shrincsnet.com` or any live network; external reverse proxies or WAF rules deployed in front of `mempool.shrincsnet.com` outside the pinned repository were not probed.

## Method

Static code review of `PIN-R1-net-explorer` (`shrincsnet/mempool` at `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e`, cloned read-only locally and verified against pinned blob SHAs) and `PIN-R1-net-node` (`shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`, fetched read-only via GitHub API). Test network: none. No contributor code was built or executed; no subagents were used.

## Attribution

`shrincsnet/mempool` at commit `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e`, https://github.com/shrincsnet/mempool/tree/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e. Licence not asserted by GitHub (`backend/package.json` declares AGPL-3.0). Not copied into this repository; all behaviour is described in original prose.

`shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a (MIT, first-party).
