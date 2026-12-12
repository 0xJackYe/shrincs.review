---
id: "PIN-R2-net-explorer"
type: "baseline-pin"
title: "SHRINCSNET explorer: mempool fork with P2MR decoding (inventory only)"
summary: "The mempool v3.3.2 fork serving mempool.shrincsnet.com: P2MR outputs, spends, script trees, key types and the Tripwire API. Inventory only; not a review target."
key: "net-explorer"
baseline: "R2"
role: "As deployed: block explorer (inventory only)"
lane: "as-deployed"
repo: "shrincsnet/mempool"
branch: "26-12-08-p2mr-shrincs-p521"
commit: "8423dac7a6d3fa7ab3f7f04fa17844443a944d8e"
object_format: "sha1"
paths:
  "P2MR.md": "647fce8dee3ce353bcd88d0c9204859f9bb167e3"
  "frontend/src/app/shared/p2mr.utils.ts": "f8d71acfad38f67456efbc75f9d5498c43e27e4b"
  "backend/src/api/bitcoin/bitcoin.routes.ts": "b8c1da94e50f32fda3975cb86fc0579a358be837"
  "backend/src/api/transaction-utils.ts": "6ea839e2d488036ed6dffb8b3c3ff7c20e815633"
license: "NOASSERTION"
family: "-"
bip_window: "n/a"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-net-explorer`. Unchanged: same commit and fields as R1."
unverified: ["license (GitHub reports NOASSERTION; upstream mempool is AGPL-3.0, not checked here)"]
---

# PIN-R2-net-explorer: SHRINCSNET explorer: mempool fork with P2MR decoding (inventory only)

Branch `26-12-08-p2mr-shrincs-p521` of `shrincsnet/mempool`, 29 commits ahead of `master` (merge base `1299fdb9dffe1e9d23370fc782f41c48ae155124`). It decodes P2MR witnesses and script trees for the explorer and serves the Tripwire status API. Inventory only: its decoding is evidence of what the explorer shows, not of consensus. Never vendored, built or run here.

## Pin

- Repository: `shrincsnet/mempool` (branch `26-12-08-p2mr-shrincs-p521`)
- Commit: `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e` (SHA-1 object format, 40 hex digits)
- Role in this review: As deployed: block explorer (inventory only)
- Lane: as-deployed
- Family: not an implementation family
- BIP window (spec commit it targets): n/a
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

| Path | Blob or SHA-256 |
|---|---|
| `P2MR.md` | `647fce8dee3ce353bcd88d0c9204859f9bb167e3` |
| `frontend/src/app/shared/p2mr.utils.ts` | `f8d71acfad38f67456efbc75f9d5498c43e27e4b` |
| `backend/src/api/bitcoin/bitcoin.routes.ts` | `b8c1da94e50f32fda3975cb86fc0579a358be837` |
| `backend/src/api/transaction-utils.ts` | `6ea839e2d488036ed6dffb8b3c3ff7c20e815633` |

## Permalinks

- Repository at the pinned commit: https://github.com/shrincsnet/mempool/tree/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e
- `P2MR.md`: https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/P2MR.md
- `frontend/src/app/shared/p2mr.utils.ts`: https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/frontend/src/app/shared/p2mr.utils.ts
- `backend/src/api/bitcoin/bitcoin.routes.ts`: https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/api/bitcoin/bitcoin.routes.ts
- `backend/src/api/transaction-utils.ts`: https://github.com/shrincsnet/mempool/blob/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e/backend/src/api/transaction-utils.ts

## License

Upstream license as stated: GitHub reports `NOASSERTION`. Upstream mempool is AGPL-3.0 (not checked for this fork): never vendor or adapt its code.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template A, docs/02 §3.3)

> `shrincsnet/mempool` at commit `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e`, https://github.com/shrincsnet/mempool/tree/8423dac7a6d3fa7ab3f7f04fa17844443a944d8e. Licence not asserted by GitHub. Not copied into this repository.

Fields marked unverified: `license (GitHub reports NOASSERTION; upstream mempool is AGPL-3.0, not checked here)`. They need checking against upstream before any finding relies on them.
