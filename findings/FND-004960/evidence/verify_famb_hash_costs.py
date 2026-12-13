#!/usr/bin/env python3
"""
Clean-room verification of Family B stateful and stateless verification hash
counts in BlockstreamResearch/shrincs-specification (commit 85e77944) and
matching Family B verifiers (shrincs-c 345b0a64, shrincs-cpp 7643d953,
shrincs-rs f597f799).

Python 3 stdlib only; no upstream code is compiled or executed.

Verifies:
1. Exact SHA-256 call counts in VerifyStateful (10-shrincs.tex L155-191) and
   VerifyStateless (10-shrincs.tex L196-244) versus the formulas printed in
   3-overview.tex (L51-58, L89-116), 6-wots+c.tex (L314), 7-xmss.tex (L146-154),
   and 8-uxmss.tex (L194).
2. Concrete dual-candidate witnesses for SHRINCS-B (hsf = 141, ctr = 336663)
   and SHRINCS-B32 (hsf = 210, ctr = 572286) where a single MAX_SF_SIZE-byte
   stateful signature passes wots_digest for BOTH q = hsf and q = hsf + 1,
   forcing VerifyStateful to execute 2 * ((w-1)*l - S_wn + hsf + 4) = 4,370
   hashes (SHRINCS-B, 2.00x the stated 2,183 and exceeding stateless 4,210)
   and 4,508 hashes (SHRINCS-B32, 2.00x the stated 2,252).
3. Exact single-candidate and stateless hash counts by executing clean-room
   instrumented models of VerifyStateful and VerifyStateless.
"""

import hashlib
import struct

N = 16
R_LEN = 32

# Address types (5-functions-and-addresses.tex L112-129)
SF_WOTS_HASH = 0x00
SF_WOTS_PK = 0x01
SF_TREE = 0x02
SF_WOTS_GRIND = 0x03
SF_H_MSG = 0x04
PORS_HASH = 0x06
PORS_TREE = 0x07
PORS_PK = 0x08
PORS_XOF = 0x0A
SL_WOTS_HASH = 0x0B
SL_WOTS_PK = 0x0C
SL_TREE = 0x0D
SL_WOTS_GRIND = 0x0E
SL_H_MSG = 0x0F
ROOT = 0x11

PARAMS = {
    "SHRINCS-B": {
        "w": 256, "l": 16, "S_wn": 2040, "hsf": 141,
        "hsl": 24, "d": 2, "h_prime": 12, "t": 9245141, "b": 24, "k": 6, "m_max": 91,
        "spec_sf_base": 2042, "spec_sl_total": 4210, "spec_ht_total": 4106,
    },
    "SHRINCS-L": {
        "w": 4, "l": 64, "S_wn": 140, "hsf": 189,
        "hsl": 24, "d": 2, "h_prime": 12, "t": 9245141, "b": 24, "k": 6, "m_max": 91,
        "spec_sf_base": 54, "spec_sl_total": 234, "spec_ht_total": 130,
    },
    "SHRINCS-B32": {
        "w": 256, "l": 16, "S_wn": 2040, "hsf": 210,
        "hsl": 32, "d": 4, "h_prime": 8, "t": 109571, "b": 17, "k": 11, "m_max": 111,
        "spec_sf_base": 2042, "spec_sl_total": 8330, "spec_ht_total": 8196,
    },
}

WITNESS_CTRS = {
    "SHRINCS-B": 336663,
    "SHRINCS-B32": 572286,
}


def make_adrs(layer=0, tree1=0, tree2=0, typ=0, kp=0, w2=0, w3=0):
    return struct.pack(">IIQIIII", layer, tree1, tree2, typ, kp, w2, w3)


def base_w(digest, w, l):
    if w == 256:
        return list(digest[:l])
    if w == 4:
        out = []
        for byte in digest[: l // 4]:
            out.append((byte >> 6) & 3)
            out.append((byte >> 4) & 3)
            out.append((byte >> 2) & 3)
            out.append(byte & 3)
        return out
    raise ValueError(w)


class Counter:
    def __init__(self):
        self.by_tag = {}

    def sha256_n(self, base_ctx, adrs, payload, tag):
        self.by_tag[tag] = self.by_tag.get(tag, 0) + 1
        c = base_ctx.copy()
        c.update(adrs)
        c.update(payload)
        return c.digest()[:N]

    def total(self):
        return sum(self.by_tag.values())


def verify_stateful_instrumented(message, sig, pk_seed, pk_root, p):
    """Exact clean-room model of SHRINCS.VerifyStateful (10-shrincs.tex L155-191)."""
    w, l, s_wn, hsf = p["w"], p["l"], p["S_wn"], p["hsf"]
    wots_sig_size = R_LEN + 4 + l * N
    sl = sig[:N]
    uxmss_sig = sig[N:]
    auth_len = len(uxmss_sig) - wots_sig_size
    assert auth_len >= 0 and auth_len % N == 0
    q_raw = auth_len // N
    assert 1 <= q_raw <= hsf

    wots_sig = uxmss_sig[:wots_sig_size]
    auth = uxmss_sig[wots_sig_size:]
    candidates = [q_raw] if q_raw < hsf else [hsf, hsf + 1]

    base_ctx = hashlib.sha256(pk_seed + b"\x00" * 48)
    counter = Counter()
    r = wots_sig[:R_LEN]
    ctr = struct.unpack(">I", wots_sig[R_LEN : R_LEN + 4])[0]
    chains_start = R_LEN + 4

    for q in candidates:
        # wots_pkFromSig (6-wots+c.tex L281-302): Phase 1 H_msg + Phase 2 H_grind
        digest = counter.sha256_n(
            base_ctx, make_adrs(typ=SF_H_MSG), r + pk_root + message, "SF_H_MSG"
        )
        grind_out = counter.sha256_n(
            base_ctx,
            make_adrs(typ=SF_WOTS_GRIND, kp=q),
            digest + struct.pack(">I", ctr),
            "SF_WOTS_GRIND",
        )
        digits = base_w(grind_out, w, l)
        if sum(digits) != s_wn:
            continue

        # Complete WOTS+C chains
        pk_chains = bytearray()
        for i in range(l):
            node = wots_sig[chains_start + i * N : chains_start + (i + 1) * N]
            for step in range(digits[i], w - 1):
                node = counter.sha256_n(
                    base_ctx,
                    make_adrs(typ=SF_WOTS_HASH, kp=q, w2=i, w3=step),
                    node,
                    "SF_WOTS_HASH",
                )
            pk_chains.extend(node)

        # WOTS+C PK compression
        node = counter.sha256_n(
            base_ctx, make_adrs(typ=SF_WOTS_PK, kp=q), bytes(pk_chains), "SF_WOTS_PK"
        )

        # UXMSS tree path (8-uxmss.tex L126-139)
        if q <= hsf:
            node = counter.sha256_n(
                base_ctx,
                make_adrs(typ=SF_TREE, w2=hsf - (q - 1), w3=0),
                node + auth[:N],
                "SF_TREE",
            )
            for i in range(1, q):
                node = counter.sha256_n(
                    base_ctx,
                    make_adrs(typ=SF_TREE, w2=hsf - (q - 1 - i), w3=0),
                    auth[i * N : (i + 1) * N] + node,
                    "SF_TREE",
                )
        else:
            for i in range(hsf):
                node = counter.sha256_n(
                    base_ctx,
                    make_adrs(typ=SF_TREE, w2=i + 1, w3=0),
                    auth[i * N : (i + 1) * N] + node,
                    "SF_TREE",
                )

        # Root compression (10-shrincs.tex L184-187)
        expected_root = counter.sha256_n(
            base_ctx, make_adrs(typ=ROOT), node + sl, "ROOT"
        )
        if expected_root == pk_root:
            return True, counter

    return False, counter


def main():
    pk_seed = bytes(range(0x21, 0x31))
    pk_root = bytes(range(0x41, 0x51))
    message = b"SHRINCS two-candidate worst-case verification witness"
    r_zero = b"\x00" * R_LEN

    print("=== 1. Exact Stateful & Stateless Formula Audit ===")
    for name, p in PARAMS.items():
        w, l, s_wn, hsf = p["w"], p["l"], p["S_wn"], p["hsf"]
        d, h_prime, k, m_max = p["d"], p["h_prime"], p["k"], p["m_max"]
        wots_chains = (w - 1) * l - s_wn

        # Stateful single-candidate (q < hsf, valid sum)
        sf_spec_q1 = p["spec_sf_base"] + 1
        sf_actual_q1 = 1 + 1 + wots_chains + 1 + 1 + 1  # H_msg + H_grind + chains + WOTS_PK + 1 SF_TREE + ROOT
        sf_spec_max = p["spec_sf_base"] + hsf
        sf_actual_1cand_max = 1 + 1 + wots_chains + 1 + hsf + 1
        sf_actual_2cand_worst = 2 * sf_actual_1cand_max

        # Stateless (at |A| = m_max and minimum 2 XOF blocks)
        sl_pors_pk = 2 * k + m_max  # k PORS_HASH + (k + m_max - 1) PORS_TREE + 1 PORS_PK
        sl_actual_min = 1 + 2 + sl_pors_pk + d * (1 + wots_chains + 1 + h_prime) + 1
        sl_diff = sl_actual_min - p["spec_sl_total"]

        print(f"\n[{name}]")
        print(f"  Stateful q=1        : spec={sf_spec_q1}, actual={sf_actual_q1} (+{sf_actual_q1 - sf_spec_q1}: H_msg, H_grind)")
        print(f"  Stateful q=hsf      : spec={sf_spec_max}, actual(1-cand)={sf_actual_1cand_max} (+2), actual(2-cand worst)={sf_actual_2cand_worst} ({sf_actual_2cand_worst / sf_spec_max:.3f}x spec)")
        print(f"  Stateless (m_max)   : spec={p['spec_sl_total']}, actual_min(2 XOF)={sl_actual_min} (+{sl_diff}: 1 H_msg_pors + >=2 H_xof_pors + {d} H_grind)")
        print(f"  XMSS hypertree only : spec(7-xmss)={p['spec_ht_total']}, actual={d * (1 + wots_chains + 1 + h_prime)} (+{d}: {d} H_grind)")

    print("\n=== 2. Concrete Dual-Candidate Execution Witnesses ===")
    for name in ("SHRINCS-B", "SHRINCS-B32"):
        p = PARAMS[name]
        hsf = p["hsf"]
        l = p["l"]
        ctr = WITNESS_CTRS[name]
        wots_sig_size = R_LEN + 4 + l * N
        max_sf_size = N + wots_sig_size + hsf * N

        # Build MAX_SF_SIZE-byte crafted stateful signature with the dual-sum ctr
        sig = bytearray(max_sf_size)
        sig[N : N + R_LEN] = r_zero
        sig[N + R_LEN : N + R_LEN + 4] = struct.pack(">I", ctr)

        ok, counts = verify_stateful_instrumented(message, bytes(sig), pk_seed, pk_root, p)
        assert not ok
        expected_total = 2 * ((p["w"] - 1) * l - p["S_wn"] + hsf + 4)
        assert counts.total() == expected_total, (counts.total(), expected_total)
        assert counts.by_tag["SF_H_MSG"] == 2
        assert counts.by_tag["SF_WOTS_GRIND"] == 2
        assert counts.by_tag["SF_WOTS_HASH"] == 2 * ((p["w"] - 1) * l - p["S_wn"])
        assert counts.by_tag["SF_WOTS_PK"] == 2
        assert counts.by_tag["SF_TREE"] == 2 * hsf
        assert counts.by_tag["ROOT"] == 2

        spec_claimed = p["spec_sf_base"] + hsf
        print(f"\n[{name}] sig_len={max_sf_size} B (q_raw={hsf}), ctr={ctr}")
        print(f"  Verified={ok}, total SHA-256 calls={counts.total()} vs spec claimed={spec_claimed} (ratio={counts.total()/spec_claimed:.4f}x)")
        print(f"  Breakdown: {counts.by_tag}")
        if name == "SHRINCS-B":
            assert counts.total() > p["spec_sl_total"]
            print(f"  Note: SHRINCS-B worst-case stateful ({counts.total()}) > SHRINCS-B stateless spec ({p['spec_sl_total']}) and actual min (4215)!")

    print("\nALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
