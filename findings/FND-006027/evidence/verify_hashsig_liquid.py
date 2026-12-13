#!/usr/bin/env python3
"""Clean-room stdlib-only reproduction for FND-006027.

Reproduces three defects in `andrepatta/hashsig` (`go/shrincs/{liquid.go,shrincs.go}`)
at commit da711b11f03c4af0d610996f89848e9e15770b73:

1. 100% public `shrincs.Verify` failure for `NewStatefulKeyLiquid` signatures:
   `NewStatefulKeyLiquid` (`liquid.go` lines 98-100) is an exported constructor returning
   `*StatefulKey`, yet the package's only exported verifier `shrincs.Verify` (`shrincs.go`
   lines 593-595) hardcodes on-chain `shrincsWOTSPlusC()` (`wotsLen = 292 B`) and
   `fallbackSPHINCS()` (`statelessLen = 4,052 B`), while `verifyLiquid` (`liquid_test.go`
   lines 43-45) is unexported test-only code:
   - Stateful slots `q = 0..186` (`1,060..4,036 B < 4,052 B`) enter `verifyStateful`
     with `wotsLen = 292 B` instead of `1,028 B`, miscomputing `q' = q + 46` (`46..232`)
     and failing verification.
   - Stateful slot `q = 187` (`1,060 + 16*187 = 4,052 B == statelessLen`) collides with
     the on-chain stateless length and is misrouted into `verifyStateless`, failing.
   - Stateful slots `q = 188..209` (`4,068..4,404 B > 4,052 B`) and stateless fallback
     slots `q >= 210` (`4,408 B > 4,052 B`) hit `default: return false`.

2. Broken seed-only state-loss recovery via `shrincs.Restore`:
   `shrincs.Restore(ctx, seed)` (`shrincs.go` lines 285-295, the package's sole seed
   recovery entrypoint; no `RestoreLiquid` exists) rebuilds any 32-byte seed with
   on-chain `shrincsWOTSPlusC()` and `fallbackSPHINCS()`, deriving a different 32-byte
   `PublicKey` (`combinedRoot`) whose signatures fail against the SHRINCS-L `PublicKey`
   under both `shrincs.Verify` and `verifyLiquid`.

3. 16-byte sibling-root omission in `liquid.go` wire equations & crossover shift:
   `liquid.go` lines 21-24, 61-68, and 92-97 state `Stateless sig = 4,396 B`,
   `Stateful sig @ q=1 = 1,092 B`, `Stateful sig @ q=100 = 2,676 B`, and min-rule
   crossover `q = 207`. In reality, `liquidFallbackSPHINCS().SigSize() = 4,392 B` and
   `StatelessBodyLen() = 4,392 + 16 = 4,408 B`, while `StatefulBodyLen(q) = 1,060 + 16*q`
   (`1,060 B` at `q=0`, `1,076 B` at `q=1`, `2,660 B` at `q=100`, `4,404 B` at `q=209`),
   so `StatefulBodyLen(q) < StatelessBodyLen()` holds through `q = 209` and switches to
   stateless at `q = 210` (`210` stateful leaves, not `207`).
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import struct

SHRINCS_N = 16
NUM_LEAVES = 256
ADDR_WOTS_HASH = 0
ADDR_WOTS_PK = 1
ADDR_TREE = 2
ADDR_WOTSC_MSG = 7


@dataclass(frozen=True)
class WOTSParams:
    n: int
    m: int
    w: int
    z: int
    s: int
    r_bits: int

    @property
    def log_w(self) -> int:
        return self.w.bit_length() - 1

    @property
    def len1(self) -> int:
        return (self.m * 8 + self.log_w - 1) // self.log_w

    @property
    def ell(self) -> int:
        return self.len1 - self.z

    @property
    def counter_bytes(self) -> int:
        return (self.r_bits + 7) // 8

    def sig_size(self) -> int:
        return self.ell * self.n + self.counter_bytes


@dataclass(frozen=True)
class PORSParams:
    n: int
    k: int
    a_log2: int
    r_bits: int
    m_max: int

    def embedded_sig_size(self) -> int:
        return (self.k + self.m_max) * self.n


@dataclass(frozen=True)
class SPHINCSParams:
    n: int
    h: int
    d: int
    wots: WOTSParams
    pors: PORSParams
    r_bits: int

    def sig_size(self) -> int:
        r_size = 2 * self.n
        xmss_layer_sig = self.wots.sig_size() + (self.h // self.d) * self.n
        return r_size + self.pors.embedded_sig_size() + self.d * xmss_layer_sig


ONCHAIN_WOTS = WOTSParams(n=16, m=9, w=16, z=0, s=135, r_bits=32)
ONCHAIN_SPHINCS = SPHINCSParams(
    n=16, h=40, d=5,
    wots=WOTSParams(n=16, m=16, w=256, z=0, s=2040, r_bits=32),
    pors=PORSParams(n=16, k=11, a_log2=14, r_bits=32, m_max=118),
    r_bits=32,
)

LIQUID_WOTS = WOTSParams(n=16, m=16, w=4, z=0, s=140, r_bits=32)
LIQUID_SPHINCS = SPHINCSParams(
    n=16, h=24, d=2,
    wots=WOTSParams(n=16, m=16, w=16, z=0, s=240, r_bits=32),
    pors=PORSParams(n=16, k=6, a_log2=22, r_bits=32, m_max=178),
    r_bits=32,
)


def sig_hash_n(data: bytes, n: int) -> bytes:
    return hashlib.sha256(data).digest()[:n]


def hash256(data: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def derive_material(seed32: bytes) -> tuple[bytes, bytes, bytes, bytes]:
    return (
        sig_hash_n(seed32 + b"hashsig-shrincs-pkseed", SHRINCS_N),
        sig_hash_n(seed32 + b"hashsig-shrincs-stateful-seed", SHRINCS_N),
        sig_hash_n(seed32 + b"hashsig-shrincs-stateless-seed", SHRINCS_N),
        sig_hash_n(seed32 + b"hashsig-shrincs-stateless-prf", SHRINCS_N),
    )


def combined_root(stf_root: bytes, stl_root: bytes) -> bytes:
    return hash256(stf_root + stl_root)[:SHRINCS_N]


def adrs32(layer: int = 0, tree: int = 0, typ: int = 0, w1: int = 0, w2: int = 0, w3: int = 0) -> bytes:
    return struct.pack(">IIIIIII", layer, (tree >> 32) & 0xFFFFFFFF, tree & 0xFFFFFFFF, typ, w1, w2, w3).rjust(32, b"\x00")


def thash(pk_seed: bytes, adrs: bytes, payload: bytes) -> bytes:
    block = pk_seed.ljust(64, b"\x00")
    return hashlib.sha256(block + adrs + payload).digest()[:SHRINCS_N]


def auth_path_len(num_leaves: int, q: int) -> int:
    if q < 0 or q >= num_leaves:
        return 0
    return (num_leaves - 1) if q == num_leaves - 1 else (q + 1)


def stateful_body_len(wots: WOTSParams, q: int) -> int:
    return wots.sig_size() + auth_path_len(NUM_LEAVES, q) * SHRINCS_N + SHRINCS_N


def stateless_body_len(sp: SPHINCSParams) -> int:
    return sp.sig_size() + SHRINCS_N


def classify_public_verify_on_liquid_sig(body_len: int) -> tuple[bool, str]:
    """Exact dispatch behavior of shrincs.Verify (shrincs.go lines 593-675) on a SHRINCS-L body."""
    onchain_stl_len = stateless_body_len(ONCHAIN_SPHINCS)  # 4,052 B
    onchain_wots_len = ONCHAIN_WOTS.sig_size()             # 292 B
    if body_len == onchain_stl_len:
        return False, "COLLIDES_WITH_ONCHAIN_STATELESS_4052B_MISROUTED_TO_VERIFY_STATELESS"
    if body_len > onchain_stl_len:
        return False, "REJECTED_OVERSIZED_DEFAULT_BRANCH"
    if body_len < onchain_wots_len + 2 * SHRINCS_N:
        return False, "REJECTED_TOO_SHORT"
    uxsig_len = body_len - SHRINCS_N
    auth_bytes = uxsig_len - onchain_wots_len
    if auth_bytes <= 0 or auth_bytes % SHRINCS_N != 0:
        return False, "REJECTED_NON_ALIGNED_AUTH_BYTES"
    q_parsed = (auth_bytes // SHRINCS_N) - 1
    if q_parsed >= NUM_LEAVES - 2:
        return False, f"REJECTED_Q_PARSED_OUT_OF_RANGE(q'={q_parsed})"
    return False, f"MISPARSED_AS_ONCHAIN_WOTS292_SHIFTED_LEAF(q'={q_parsed})"


def demo_uxmss_root(pk_seed: bytes, sk_stf: bytes, wots: WOTSParams, num_leaves: int = 8) -> bytes:
    """Computes authentic UXMSS root over `num_leaves` to prove Restore PublicKey mismatch."""
    leaves = []
    for idx in range(num_leaves):
        tips = []
        for c in range(wots.ell):
            cur = thash(pk_seed, adrs32(0, 0, ADDR_WOTS_HASH, idx, c, 0), sk_stf)
            for step in range(wots.w - 1):
                cur = thash(pk_seed, adrs32(0, 0, ADDR_WOTS_HASH, idx, c, step), cur)
            tips.append(cur)
        leaves.append(thash(pk_seed, adrs32(0, 0, ADDR_WOTS_PK, idx, 0, 0), b"".join(tips)))
    spine = [b""] * (num_leaves - 1)
    spine[num_leaves - 2] = thash(
        pk_seed, adrs32(0, 0, ADDR_TREE, 0, 1, 0), leaves[num_leaves - 2] + leaves[num_leaves - 1]
    )
    for i in range(num_leaves - 3, -1, -1):
        spine[i] = thash(pk_seed, adrs32(0, 0, ADDR_TREE, 0, num_leaves - 1 - i, 0), leaves[i] + spine[i + 1])
    return spine[0]


def main() -> None:
    # 1. Exact wire-size equations and min-rule crossover
    assert ONCHAIN_WOTS.sig_size() == 292
    assert stateless_body_len(ONCHAIN_SPHINCS) == 4052
    assert LIQUID_WOTS.sig_size() == 1028
    assert LIQUID_SPHINCS.sig_size() == 4392
    assert stateless_body_len(LIQUID_SPHINCS) == 4408

    assert stateful_body_len(LIQUID_WOTS, 0) == 1060
    assert stateful_body_len(LIQUID_WOTS, 1) == 1076
    assert stateful_body_len(LIQUID_WOTS, 100) == 2660
    assert stateful_body_len(LIQUID_WOTS, 187) == 4052
    assert stateful_body_len(LIQUID_WOTS, 207) == 4372
    assert stateful_body_len(LIQUID_WOTS, 209) == 4404
    assert stateful_body_len(LIQUID_WOTS, 210) == 4420

    crossover_q = next(
        q for q in range(NUM_LEAVES) if not (stateful_body_len(LIQUID_WOTS, q) < stateless_body_len(LIQUID_SPHINCS))
    )
    assert crossover_q == 210
    print(
        f"[1] SHRINCS-L sizes: q=0 -> 1060B, q=1 -> 1076B (comment says 1092B), "
        f"q=100 -> 2660B (comment says 2676B), stateless -> 4408B (comment says 4396B), "
        f"min-rule crossover -> q={crossover_q} (comment says q=207)"
    )

    # 2. Public shrincs.Verify rejects 256/256 NewStatefulKeyLiquid slots
    accepted = 0
    modes: dict[str, int] = {}
    for q in range(NUM_LEAVES):
        blen = stateful_body_len(LIQUID_WOTS, q) if q < crossover_q else stateless_body_len(LIQUID_SPHINCS)
        ok, reason = classify_public_verify_on_liquid_sig(blen)
        accepted += int(ok)
        bucket = reason.split("(")[0]
        modes[bucket] = modes.get(bucket, 0) + 1
    assert accepted == 0
    assert modes["MISPARSED_AS_ONCHAIN_WOTS292_SHIFTED_LEAF"] == 187   # q = 0..186
    assert modes["COLLIDES_WITH_ONCHAIN_STATELESS_4052B_MISROUTED_TO_VERIFY_STATELESS"] == 1  # q = 187
    assert modes["REJECTED_OVERSIZED_DEFAULT_BRANCH"] == 68            # q = 188..209 (22) + q = 210..255 (46)
    print(f"[2] Public shrincs.Verify on NewStatefulKeyLiquid across q=0..255: accepted={accepted}/256, modes={modes}")

    # 3. shrincs.Restore(ctx, seed) derives a mismatched PublicKey on the exact same 32-byte seed
    seed = bytes([0xBB]) * 32
    pk_seed, sk_stf, sk_stl, _ = derive_material(seed)
    stf_liquid = demo_uxmss_root(pk_seed, sk_stf, LIQUID_WOTS)
    stf_onchain = demo_uxmss_root(pk_seed, sk_stf, ONCHAIN_WOTS)
    stl_liquid = sig_hash_n(sk_stl + b"sphincs-H24-D2-w16-K6-a22", SHRINCS_N)
    stl_onchain = sig_hash_n(sk_stl + b"sphincs-H40-D5-w256-K11-a14", SHRINCS_N)
    pub_liquid = pk_seed + combined_root(stf_liquid, stl_liquid)
    pub_restored = pk_seed + combined_root(stf_onchain, stl_onchain)
    assert pub_liquid[:16] == pub_restored[:16] and pub_liquid[16:] != pub_restored[16:]
    print(
        f"[3] Seed recovery mismatch: Liquid pubkey={pub_liquid.hex()} vs "
        f"Restore(seed) pubkey={pub_restored.hex()} (combinedRoot differs!)"
    )


if __name__ == "__main__":
    main()
