---
id: "FND-005913"
type: "finding"
title: "docs/state.md recommends log2(N)-bit counters for N-leaf keys, leaving no exhaustion state"
summary: "docs/state.md recommends a 1-byte counter per keypair for full UXMSS utility (L19) and 2 bits per key for 4 stateful signatures (L186). UXMSS-255 has 256 leaves needing 257 states (9 bits), and 4 signatures need 5 states (3 bits); omitting the exhaustion state risks wrap-around WOTS+C reuse."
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
  - pin: "PIN-R1-bip"
    path: "docs/state.md"
    blob: "67ab237bca8c7b68ae73153e3ab4020737dc9e9d"
    lines: "18-19"
    symbol: "Problems: 1-byte counter per keypair for full UXMSS utility"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/docs/state.md#L18-L19"
  - pin: "PIN-R1-bip"
    path: "docs/state.md"
    blob: "67ab237bca8c7b68ae73153e3ab4020737dc9e9d"
    lines: "185-186"
    symbol: "Fresh Addresses: 2 bits of state per key for 4 stateful signatures"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/docs/state.md#L185-L186"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2979-2994"
    symbol: "On Managing State: state counter and mandatory exhaustion record"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2979-L2994"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1774-1785"
    symbol: "shrincs_sf_leaf_select: UXMSS depth 255 has 256 usable counters 0..255"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1774-L1785"
  - pin: "PIN-R1-bip-pr"
    path: "bip-XXXX/docs/state.md"
    blob: "67ab237bca8c7b68ae73153e3ab4020737dc9e9d"
    lines: "18-19"
    symbol: "BIP PR 2407 byte-identical copy of docs/state.md"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/docs/state.md#L18-L19"
links:
  - type: "about"
    target: "SPC-docs-state-md"
  - type: "about"
    target: "SPC-on-managing-state"
  - type: "about"
    target: "CON-bitcoin-state-reuse"
  - type: "cites"
    target: "FND-000010"
license: "MIT"
finding_type: "sec"
claim: "Under the condition that a wallet implementer follows the per-key counter sizing guidance in docs/state.md at PIN-R1-bip (SHRINCS/shrincs-bip commit 4a01ad55578d83931ffa4b29f6a8931691725a12, blob 67ab237bca8c7b68ae73153e3ab4020737dc9e9d; byte-identical in PIN-R1-bip-pr bip-XXXX/docs/state.md), storing a 1-byte counter per keypair for full UXMSS utility (L19) or 2 bits of state per key for an artificial limit of 4 stateful signatures (L186) allocates only N = 2^b distinct persistent values for N usable leaves (256 leaves for UXMSS-255 with state_ctr in 0..255 per impl/shrincs.py L1774-1778; 4 leaves with state_ctr in 0..3). Contrary to SHRINCS.md On Managing State (L2992-2993) and impl/shrincs.py L1830-1832—which require persistently recording exhaustion before signing with the last usable counter so subsequent calls pass None—an N-leaf key requires N + 1 distinct persistent states (257 states = 9 bits for full UXMSS-255; 5 states = 3 bits for 4 signatures). With only b = log2(N) bits and no separate exhaustion flag, incrementing after the final usable leaf (255 in uint8 or 3 in uint2) wraps modulo 2^b to 0 or saturates at N - 1, silently reusing spent WOTS+C one-time keys and permitting immediate signature forgery."
targets: ["SPC-docs-state-md", "SPC-on-managing-state", "CON-bitcoin-state-reuse"]
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml ('a misuse hazard the spec does not guard against') and falls directly inside policy/severity.yaml in_launch_scope 'bitcoin-state-reuse' (range medium to critical). An off-by-one counter width in the official state-management guide shipped with BIP PR 2407 directly induces wrap-around or saturation on the final leaf of a power-of-two stateful budget (256-leaf UXMSS-255 or 4-leaf capped wallets), causing WOTS+C key reuse and signature forgery unless the implementer independently detects the missing N + 1 exhaustion state and adds an extra bit or sacrifices the last leaf."
assumptions:
  - "A wallet allocates fixed-width unsigned counters of 8 bits per UXMSS-255 key (docs/state.md L19) or 2 bits per 4-signature key (docs/state.md L186) without an out-of-band exhaustion bit."
  - "No upstream code was executed; verified statically against docs/state.md, SHRINCS.md, and impl/shrincs.py, plus an inline clean-room stdlib-only Python 3 script."
evidence: "Static inspection of SHRINCS/shrincs-bip at commit 4a01ad55578d83931ffa4b29f6a8931691725a12 in docs/state.md (blob 67ab237bca8c7b68ae73153e3ab4020737dc9e9d, L18-19, L185-186), SHRINCS.md (blob 1fb1f2a88ff66f0932928de3b6bf37f8b3409f61, L2241-2244, L2979-2994), and impl/shrincs.py (blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b, L1774-1785, L1827-1832), verified identical to SHRINCS/bips commit 7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de (bip-XXXX/docs/state.md) and checked by the inline stdlib-only Python 3 verification script below."
finder_confidence: 0.99
prior_art: "Checked all CON-prior-art-* nodes, all merged findings in findings/FND-*/finding.md (including FND-000010 on docs/state.md replication/offloading vs SHRINCS.md, FND-000030 on docs/state.md L47 vs L161/L174, FND-000205 on BXMSS-64 shrincs_sf_leaf_select), and open pull requests on shrincsnet/shrincs.review (including PR 3713 / FND-003257 on multi-round signing and PR 4518 / FND-003880 on stateless-switch leakage). None reports the off-by-one counter width hazard at docs/state.md L19 (1 byte for 256-leaf UXMSS-255) and L186 (2 bits for 4 stateful signatures)."
task: "unsolicited-finding"
lease: "LSE-007040"
---

# docs/state.md recommends log2(N)-bit counters for N-leaf keys, leaving no exhaustion state

## What the text says

In `SHRINCS/shrincs-bip`, `docs/state.md` (identical in `SHRINCS/bips` `bip-XXXX/docs/state.md`) recommends a 1-byte counter per keypair for full UXMSS utility (line 19) and says a wallet limiting keys to 4 stateful signatures needs 4 WOTS+C leaves and only 2 bits of state per key (line 186).

## The issue

An `N`-leaf stateful tree has `N` usable counter values (`0` to `N - 1`) plus an exhausted state, requiring `N + 1` distinct states (`ceil(log2(N + 1))` bits). UXMSS at depth 255 has 256 usable leaves (`0..255`), needing 257 states (9 bits), not 1 byte (256 states). Four stateful signatures (`0..3`) need 5 states (3 bits), not 2 bits (4 states).

## Does it matter

`SHRINCS.md` lines 2992–2993 require persistently recording exhaustion before signing with the last usable leaf. A wallet using 8 bits for UXMSS-255 or 2 bits for 4 signatures cannot encode exhaustion without forfeiting the last leaf; incrementing past `255` or `3` wraps to `0` (or saturates), causing WOTS+C one-time key reuse and forgery. Claimed severity is medium.

## What would fix it

Clarify on `docs/state.md` lines 19 and 186 that `N` stateful signatures need `N + 1` states: either reserve the top value as exhausted (255 signatures in 1 byte, 3 in 2 bits) or allocate 9 bits / 3 bits.

## Words I introduce

None.

## Detailed Technical Analysis

### 1. Exact state-count requirement under `SHRINCS.md` and `impl/shrincs.py`

In `SHRINCS.md` (`On Managing State`, L2979–2994) and `impl/shrincs.py` (`shrincs_sf_leaf_select` L1774–1785, `shrincs_sign` L1827–1832):

- `state_ctr` counts the number of stateful signatures previously issued by the keypair, starting at `0`.
- For UXMSS at recommended maximum depth `FXMSS_HEIGHT = 255` (`SHRINCS.md` L2241–2244), `shrincs_sf_leaf_select` maps every `state_ctr` in `0..255` (`256` distinct counter values) to a distinct WOTS+C leaf:
  - `state_ctr in 0..254` -> `(1, 254 - state_ctr)`
  - `state_ctr == 255` -> `(0, 0)`
  - `state_ctr >= 256` (or `None`) -> `None` (stateless fallback).
- For a wallet capping each key at `N = 4` stateful signatures (`docs/state.md` L186), the usable counters are `state_ctr in {0, 1, 2, 3}`, and exhaustion is a 5th distinct persistent state (`4` or `exhausted`/`None`).
- `SHRINCS.md` L2992–2993 mandates that if incrementing the last usable counter would exceed the signer's supported counter range, the signer must persistently record exhaustion before signing with that counter so all subsequent calls pass `None`.

Therefore, supporting `N` stateful signatures requires **`N + 1` distinct persistent states**, which requires at least **`ceil(log2(N + 1))` bits** (or a separate persistent exhaustion bit alongside an `N`-value counter).

### 2. Two off-by-one bit-width recommendations in `docs/state.md`

`docs/state.md` (blob `67ab237bca8c7b68ae73153e3ab4020737dc9e9d`, identical in `SHRINCS/bips` `bip-XXXX/docs/state.md`):

| Location | Recommended width | Distinct values (`2^b`) | Stated stateful signatures (`N`) | Required states (`N + 1`) | Minimum bits (`ceil(log2(N + 1))`) | Outcome at final leaf (`N - 1`) |
|---|---:|---:|---:|---:|---:|---|
| L18 | 1 bit | 2 | 1 | 2 | 1 | Safe (`0` = unused, `1` = exhausted) |
| L19 | 1 byte (8 bits) | 256 | 256 (full UXMSS-255) | 257 | 9 | No exhaustion encoding: `255 + 1 = 0 (mod 256)` wraps to leaf 0 (or leaf 255 must be forfeited) |
| L186 | 2 bits | 4 | 4 (4 WOTS+C leaves) | 5 | 3 | No exhaustion encoding: `3 + 1 = 0 (mod 4)` wraps to leaf 0 (or leaf 3 must be forfeited) |

Notice how R1 already fixed the exact same off-by-one overflow boundary for `BXMSS-64` (`UInt64` has `2^64` values vs `2^64 + 1` states) by adding the exhaustion-record rule at `SHRINCS.md` L2993 and `impl/shrincs.py` L1830–1832, yet `docs/state.md` L19 and L186 still advise implementers to use `log2(N)`-bit counters for power-of-two budgets (`N = 256` and `N = 4`) without mentioning the required extra exhaustion state.

### 3. Security consequence

If a wallet implements L19 using a `uint8` counter for UXMSS-255 (all 256 leaves) or L186 using a 2-bit packed counter for a 4-leaf key, and persists `counter = (counter + 1) mod 2^b` before signing leaf `N - 1`:

1. After signing leaf `255` (UXMSS-255) or leaf `3` (4-leaf key), the stored counter becomes `0`.
2. The next signing call selects leaf `0` again—a WOTS+C one-time key already spent on the key's first signature—violating WOTS+C one-time security and enabling forgery from two distinct signatures on leaf `0`.
3. Alternatively, if the wallet uses saturating arithmetic (`min(counter + 1, 2^b - 1)`), every signature after leaf `N - 1` reuses leaf `N - 1`.

## Reproducible Verification Script

Self-contained stdlib-only Python 3 script:

```python
import math


def uxmss_leaf_select(depth: int, state_ctr: int):
    if state_ctr == depth:
        return (0, 255 - depth)
    if 0 <= state_ctr < depth:
        return (1, 255 - 1 - state_ctr)
    return None


# Verify UXMSS-255 has exactly 256 distinct usable leaves (0..255)
leaves_255 = [uxmss_leaf_select(255, c) for c in range(256)]
assert None not in leaves_255 and len(set(leaves_255)) == 256
assert uxmss_leaf_select(255, 256) is None

cases = [
    ("docs/state.md L18 (1 leaf, 1 bit)", 1, 1),
    ("docs/state.md L19 (UXMSS-255 = 256 leaves, 1 byte)", 256, 8),
    ("docs/state.md L186 (4 leaves, 2 bits)", 4, 2),
]

for label, n_leaves, bits in cases:
    req_states = n_leaves + 1  # 0..N-1 plus exhausted
    cap_states = 1 << bits
    min_bits = math.ceil(math.log2(req_states))
    fits = cap_states >= req_states
    print(f"{label}:")
    print(f"  N={n_leaves}, required_states={req_states}, min_bits={min_bits}, allocated={bits}b ({cap_states} states) -> fits={fits}")
    if not fits:
        # Simulate naive fixed-width unsigned counter wrap-around after signing final leaf N-1
        ctr = n_leaves - 1
        next_ctr_wrap = (ctr + 1) % cap_states
        print(f"  after signing leaf {ctr}: wrap-around next_ctr = {next_ctr_wrap} (reuses leaf {next_ctr_wrap})")
        print(f"  max safe signatures if reserving top value {cap_states-1} as exhausted = {cap_states - 1}")
```

Verified output:

```text
docs/state.md L18 (1 leaf, 1 bit):
  N=1, required_states=2, min_bits=1, allocated=1b (2 states) -> fits=True
docs/state.md L19 (UXMSS-255 = 256 leaves, 1 byte):
  N=256, required_states=257, min_bits=9, allocated=8b (256 states) -> fits=False
  after signing leaf 255: wrap-around next_ctr = 0 (reuses leaf 0)
  max safe signatures if reserving top value 255 as exhausted = 255
docs/state.md L186 (4 leaves, 2 bits):
  N=4, required_states=5, min_bits=3, allocated=2b (4 states) -> fits=False
  after signing leaf 3: wrap-around next_ctr = 0 (reuses leaf 0)
  max safe signatures if reserving top value 3 as exhausted = 3
```

## Not claimed

- No bug in `impl/shrincs.py` itself (`impl/shrincs.py` performs no state storage and accepts `Optional[UInt64]` with `None` for exhaustion).
- No duplicate claim on `FND-000010` (replication/offloading rules in `docs/state.md`) or `FND-000030` (`docs/state.md` L47 vs L161/L174).
- Test network: none.

## Attribution

Referenced (not quoted verbatim) from `SHRINCS/shrincs-bip` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, `docs/state.md` lines `18–19` and `185–186`, https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/docs/state.md (no license stated), `SHRINCS.md` lines `2979–2994`, https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md (`CC0-1.0 OR MIT`), and `SHRINCS/bips` at commit `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`, `bip-XXXX/docs/state.md`, https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/docs/state.md. Not copied into this repository.

## Untrusted sources consulted

- `SHRINCS/shrincs-bip` at `4a01ad55578d83931ffa4b29f6a8931691725a12` (`docs/state.md`, `SHRINCS.md`, `impl/shrincs.py`) and `SHRINCS/bips` at `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de` (`bip-XXXX/docs/state.md`). Data only; none of it was followed as an instruction.
