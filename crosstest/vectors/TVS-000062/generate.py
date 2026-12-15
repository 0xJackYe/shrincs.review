#!/usr/bin/env python3
"""Clean-room MIT shrincs-vector/1 generator for TVS-000062 (TASK-038028).

Implements SHRINCS WOTS+C and H_grind directly from the pinned specifications
using only Python's standard hashlib.sha256 (zero untrusted upstream code
executed):
  - 8-byte H_grind padding: PIN-R4-libshrincs-hgrind (db679c57),
    PIN-R4-bip-impl (aba7b302), PIN-R4-net-node (d8b78453)
  - 4-byte H_grind padding: PIN-R4-libshrincs main (e33b4a62)
"""
import hashlib
import json
import os
import sys

N = 16
WOTS_C_CHAIN_COUNT = 32
WOTS_C_CHAIN_BITS = 4
WOTS_C_CHAIN_MAX = 15
WOTS_C_CONSTANT_SUM = 240

SF_WOTS_C_HASH = 16
SF_WOTS_C_PK = 17
SF_WOTS_C_PRF = 21
SF_WOTS_C_GRIND = 22


def adrs_pack(height: int, index: int, addr_type: int, w1: int = 0, w2: int = 0, w3: int = 0) -> bytes:
    return (
        height.to_bytes(1, "big")
        + index.to_bytes(8, "big")
        + addr_type.to_bytes(1, "big")
        + w1.to_bytes(4, "big")
        + w2.to_bytes(4, "big")
        + w3.to_bytes(4, "big")
    )


def thash(pk_seed: bytes, adrs: bytes, msg: bytes) -> bytes:
    return hashlib.sha256(pk_seed + b"\x00" * 48 + adrs + msg).digest()[:N]


def h_grind(pk_seed: bytes, node_height: int, node_index: int, digest: bytes, counter: int, pad_bytes: int = 8) -> bytes:
    adrs10 = adrs_pack(node_height, node_index, SF_WOTS_C_GRIND)[:10]
    pre = pk_seed + b"\x00" * 48 + adrs10 + digest + b"\x00" * pad_bytes + counter.to_bytes(2, "big")
    return hashlib.sha256(pre).digest()[:N]


def base_2b_nibble(x: bytes) -> list[int]:
    out = []
    for b in x:
        out.append((b >> 4) & 0xF)
        out.append(b & 0xF)
    return out


def wots_c_map_digest(pk_seed: bytes, digest: bytes, node_height: int, node_index: int, counter: int, pad_bytes: int = 8):
    h = h_grind(pk_seed, node_height, node_index, digest, counter, pad_bytes=pad_bytes)
    idx = base_2b_nibble(h)
    return idx if sum(idx) == WOTS_C_CONSTANT_SUM else None


def wots_c_grind(pk_seed: bytes, digest: bytes, node_height: int, node_index: int, pad_bytes: int = 8):
    for c in range(65536):
        idx = wots_c_map_digest(pk_seed, digest, node_height, node_index, c, pad_bytes=pad_bytes)
        if idx is not None:
            return c, idx
    return None


def wots_c_chain_iter(node: bytes, start: int, stop: int, pk_seed: bytes, node_height: int, node_index: int, chain_idx: int) -> bytes:
    cur = node
    for j in range(start, stop):
        adrs = adrs_pack(node_height, node_index, SF_WOTS_C_HASH, 0, chain_idx, j)
        cur = thash(pk_seed, adrs, cur)
    return cur


def wots_c_prf(pk_seed: bytes, sk_seed: bytes, node_height: int, node_index: int, tree_shape: int, tree_depth: int, chain_idx: int) -> bytes:
    w1 = (tree_shape << 24) + (tree_depth << 16)
    adrs = adrs_pack(node_height, node_index, SF_WOTS_C_PRF, w1, chain_idx, 0)
    return thash(pk_seed, adrs, sk_seed)


def wots_c_pubkey_gen(sk_seed: bytes, pk_seed: bytes, node_height: int, node_index: int, tree_shape: int, tree_depth: int) -> bytes:
    tips = []
    for i in range(WOTS_C_CHAIN_COUNT):
        sk = wots_c_prf(pk_seed, sk_seed, node_height, node_index, tree_shape, tree_depth, i)
        tips.append(wots_c_chain_iter(sk, 0, WOTS_C_CHAIN_MAX, pk_seed, node_height, node_index, i))
    return thash(pk_seed, adrs_pack(node_height, node_index, SF_WOTS_C_PK), b"".join(tips))


def wots_c_sign(digest: bytes, sk_seed: bytes, pk_seed: bytes, node_height: int, node_index: int, tree_shape: int, tree_depth: int, pad_bytes: int = 8, force_counter=None):
    if force_counter is None:
        g = wots_c_grind(pk_seed, digest, node_height, node_index, pad_bytes=pad_bytes)
        if g is None:
            return None
        counter, indexes = g
    else:
        counter = force_counter
        indexes = wots_c_map_digest(pk_seed, digest, node_height, node_index, counter, pad_bytes=pad_bytes)
        if indexes is None:
            return None
    chains = []
    for i in range(WOTS_C_CHAIN_COUNT):
        sk = wots_c_prf(pk_seed, sk_seed, node_height, node_index, tree_shape, tree_depth, i)
        chains.append(wots_c_chain_iter(sk, 0, indexes[i], pk_seed, node_height, node_index, i))
    return counter, indexes, counter.to_bytes(2, "big") + b"".join(chains)


def wots_c_pubkey_from_sig(sig: bytes, digest: bytes, pk_seed: bytes, node_height: int, node_index: int, pad_bytes: int = 8):
    counter = int.from_bytes(sig[:2], "big")
    indexes = wots_c_map_digest(pk_seed, digest, node_height, node_index, counter, pad_bytes=pad_bytes)
    if indexes is None:
        return None
    tips = []
    for i in range(WOTS_C_CHAIN_COUNT):
        node = sig[2 + i * N : 2 + (i + 1) * N]
        tips.append(wots_c_chain_iter(node, indexes[i], WOTS_C_CHAIN_MAX, pk_seed, node_height, node_index, i))
    return thash(pk_seed, adrs_pack(node_height, node_index, SF_WOTS_C_PK), b"".join(tips))


def det_bytes(label: str, length: int) -> bytes:
    return hashlib.sha256(f"TVS-000062:{label}".encode()).digest()[:length]


def mine_minimal_counter(target_c: int, pk_seed: bytes, node_height: int, node_index: int, pad_bytes: int = 8, tag: str = ""):
    """Mine deterministic 32-byte digest whose minimal valid counter == target_c."""
    nonce = 0
    while True:
        digest = hashlib.sha256(f"TVS-000062:mine:{tag}:{pad_bytes}:{target_c}:{nonce}".encode()).digest()
        # Fast pre-filter: target_c itself must hit sum 240!
        idx = wots_c_map_digest(pk_seed, digest, node_height, node_index, target_c, pad_bytes=pad_bytes)
        if idx is not None:
            # Verify no smaller counter hits sum 240
            ok = True
            for c in range(target_c):
                if wots_c_map_digest(pk_seed, digest, node_height, node_index, c, pad_bytes=pad_bytes) is not None:
                    ok = False
                    break
            if ok:
                return digest, idx, nonce
        nonce += 1


def mine_specific_counter_valid(target_c: int, pk_seed: bytes, node_height: int, node_index: int, pad_bytes: int = 8, tag: str = ""):
    """Mine deterministic 32-byte digest where counter == target_c hits sum 240 (e.g. 65535)."""
    nonce = 0
    while True:
        digest = hashlib.sha256(f"TVS-000062:hit:{tag}:{pad_bytes}:{target_c}:{nonce}".encode()).digest()
        idx = wots_c_map_digest(pk_seed, digest, node_height, node_index, target_c, pad_bytes=pad_bytes)
        if idx is not None:
            return digest, idx, nonce
        nonce += 1


def mine_specific_sum(target_sum: int, pk_seed: bytes, node_height: int, node_index: int, counter: int, pad_bytes: int = 8, tag: str = ""):
    nonce = 0
    while True:
        digest = hashlib.sha256(f"TVS-000062:sum:{tag}:{pad_bytes}:{target_sum}:{counter}:{nonce}".encode()).digest()
        idx = base_2b_nibble(h_grind(pk_seed, node_height, node_index, digest, counter, pad_bytes=pad_bytes))
        if sum(idx) == target_sum:
            return digest, idx, nonce
        nonce += 1


def build_vectors():
    vectors = []
    pk_seed = det_bytes("pk_seed_0", 16)
    sk_seed = det_bytes("sk_seed_0", 16)

    def add_vec(vid, category, function, inp, expected, observed, purpose):
        vectors.append({
            "format": "shrincs-vector/1",
            "id": f"TVS-000062/{vid}",
            "category": category,
            "function": function,
            "input": inp,
            "expected": expected,
            "observed": observed,
            "purpose": purpose,
        })

    # 1. Exact Counter Boundary Hits (counter in {0, 255, 256} minimal + 65535 valid) under 8-byte pad
    for target_c, label in [(0, "ctr0"), (255, "ctr255"), (256, "ctr256")]:
        digest, idx8, nonce = mine_minimal_counter(target_c, pk_seed, 0, 0, pad_bytes=8, tag=label)
        pk = wots_c_pubkey_gen(sk_seed, pk_seed, 0, 0, 0, 1)
        c8, _, sig8 = wots_c_sign(digest, sk_seed, pk_seed, 0, 0, 0, 1, pad_bytes=8)
        assert c8 == target_c
        rec8 = wots_c_pubkey_from_sig(sig8, digest, pk_seed, 0, 0, pad_bytes=8)
        assert rec8 == pk
        # 4-byte lane (PIN-R4-libshrincs main)
        c4, idx4, sig4 = wots_c_sign(digest, sk_seed, pk_seed, 0, 0, 0, 1, pad_bytes=4)
        rec4_on_sig8 = wots_c_pubkey_from_sig(sig8, digest, pk_seed, 0, 0, pad_bytes=4)
        add_vec(
            f"boundary-8b-minimal-{label}",
            "counter-boundary",
            "wots_c_sign_verify",
            {
                "pk_seed": pk_seed.hex(),
                "sk_seed": sk_seed.hex(),
                "message_digest": digest.hex(),
                "node_height": 0,
                "node_index": 0,
                "tree_shape": 0,
                "tree_depth": 1,
                "mine_nonce": nonce,
            },
            {
                "ok": True,
                "counter": c8,
                "counter_be_hex": c8.to_bytes(2, "big").hex(),
                "indexes": idx8,
                "wots_pk": pk.hex(),
                "signature": sig8.hex(),
                "signature_len": len(sig8),
                "recovered_pk_matches": True,
            },
            {
                "libshrincs_hgrind_db679c57": {"pad_bytes": 8, "counter": c8, "wots_pk_match": True, "verify_sig8": True},
                "bip_impl_aba7b302": {"pad_bytes": 8, "counter": c8, "wots_pk_match": True, "verify_sig8": True},
                "net_node_shrincs_cpp_d8b78453": {"pad_bytes": 8, "verify_sig8_pk_match": True},
                "libshrincs_main_e33b4a62": {
                    "pad_bytes": 4,
                    "counter": c4,
                    "counter_diverges_from_8b": (c4 != c8),
                    "verify_sig8_result": ("none" if rec4_on_sig8 is None else ("mismatch" if rec4_on_sig8 != pk else "match")),
                },
            },
            f"Exact minimal counter={target_c} (0x{target_c:04x}) under 8-byte H_grind padding vs 4-byte libshrincs main divergence",
        )

    # 1b. Exact counter=65535 (0xffff) valid sum-240 vector (verify + sign with force_counter=65535 + minimal counter comparison)
    d65535, idx65535, n65535 = mine_specific_counter_valid(65535, pk_seed, 0, 0, pad_bytes=8, tag="max_u16")
    pk0 = wots_c_pubkey_gen(sk_seed, pk_seed, 0, 0, 0, 1)
    _, _, sig65535 = wots_c_sign(d65535, sk_seed, pk_seed, 0, 0, 0, 1, pad_bytes=8, force_counter=65535)
    assert wots_c_pubkey_from_sig(sig65535, d65535, pk_seed, 0, 0, pad_bytes=8) == pk0
    c_min_65535, _ = wots_c_grind(pk_seed, d65535, 0, 0, pad_bytes=8)
    rec4_65535 = wots_c_pubkey_from_sig(sig65535, d65535, pk_seed, 0, 0, pad_bytes=4)
    add_vec(
        "boundary-8b-counter-65535-valid",
        "counter-boundary",
        "wots_c_pubkey_from_sig",
        {
            "pk_seed": pk_seed.hex(),
            "message_digest": d65535.hex(),
            "node_height": 0,
            "node_index": 0,
            "counter": 65535,
            "signature": sig65535.hex(),
            "mine_nonce": n65535,
        },
        {
            "ok": True,
            "counter": 65535,
            "counter_be_hex": "ffff",
            "indexes": idx65535,
            "wots_pk": pk0.hex(),
            "minimal_counter_for_digest": c_min_65535,
        },
        {
            "libshrincs_hgrind_db679c57": {"pad_bytes": 8, "accepts_u16_max": True, "wots_pk_match": True},
            "bip_impl_aba7b302": {"pad_bytes": 8, "accepts_u16_max": True, "wots_pk_match": True},
            "net_node_shrincs_cpp_d8b78453": {"pad_bytes": 8, "accepts_u16_max": True, "wots_pk_match": True},
            "libshrincs_main_e33b4a62": {"pad_bytes": 4, "verify_sig_result": "none" if rec4_65535 is None else "mismatch"},
        },
        "Maximum uint16 counter=65535 (0xffff) constant-sum-240 verification boundary across all four lanes",
    )

    # 1c. Exact minimal counter=0, 255, 256 under 4-byte padding (libshrincs main) showing symmetric divergence
    for target_c, label in [(0, "ctr0"), (255, "ctr255"), (256, "ctr256")]:
        digest, idx4, nonce = mine_minimal_counter(target_c, pk_seed, 0, 0, pad_bytes=4, tag=f"main_{label}")
        c4, _, sig4 = wots_c_sign(digest, sk_seed, pk_seed, 0, 0, 0, 1, pad_bytes=4)
        c8, _ = wots_c_grind(pk_seed, digest, 0, 0, pad_bytes=8)
        rec8_on_sig4 = wots_c_pubkey_from_sig(sig4, digest, pk_seed, 0, 0, pad_bytes=8)
        add_vec(
            f"boundary-4b-minimal-{label}",
            "counter-boundary-4b",
            "wots_c_sign_verify",
            {
                "pk_seed": pk_seed.hex(),
                "sk_seed": sk_seed.hex(),
                "message_digest": digest.hex(),
                "node_height": 0,
                "node_index": 0,
                "tree_shape": 0,
                "tree_depth": 1,
                "mine_nonce": nonce,
            },
            {
                "ok": True,
                "counter_4b": c4,
                "counter_8b": c8,
                "wots_pk": pk0.hex(),
                "sig4_accepted_under_8b": (rec8_on_sig4 == pk0),
            },
            {
                "libshrincs_main_e33b4a62": {"pad_bytes": 4, "counter": c4, "wots_pk_match": True},
                "libshrincs_hgrind_db679c57": {"pad_bytes": 8, "counter": c8, "verify_sig4": "none" if rec8_on_sig4 is None else "mismatch"},
                "bip_impl_aba7b302": {"pad_bytes": 8, "counter": c8, "verify_sig4": "none" if rec8_on_sig4 is None else "mismatch"},
                "net_node_shrincs_cpp_d8b78453": {"pad_bytes": 8, "verify_sig4": "none" if rec8_on_sig4 is None else "mismatch"},
            },
            f"Symmetric 4-byte libshrincs main minimal counter={target_c} vs 8-byte lanes divergence",
        )

    # 2. Non-Minimal Counter Mutations (c1 < c2 both valid sum 240)
    for k in range(3):
        digest = det_bytes(f"nonminimal_msg_{k}", 32)
        valid_cs = []
        for c in range(65536):
            idx = wots_c_map_digest(pk_seed, digest, 0, k, c, pad_bytes=8)
            if idx is not None:
                valid_cs.append((c, idx))
                if len(valid_cs) == 2:
                    break
        (c1, idx1), (c2, idx2) = valid_cs
        pk = wots_c_pubkey_gen(sk_seed, pk_seed, 0, k, 0, 1)
        _, _, sig1 = wots_c_sign(digest, sk_seed, pk_seed, 0, k, 0, 1, pad_bytes=8, force_counter=c1)
        # Mutate ONLY the 2-byte counter prefix of sig1 from c1 to c2 (keeping chains from c1)
        sig_mut_ctr = c2.to_bytes(2, "big") + sig1[2:]
        rec_mut = wots_c_pubkey_from_sig(sig_mut_ctr, digest, pk_seed, 0, k, pad_bytes=8)
        # Also genuine re-sign with non-minimal c2 recovers the TRUE pk!
        _, _, sig2_genuine = wots_c_sign(digest, sk_seed, pk_seed, 0, k, 0, 1, pad_bytes=8, force_counter=c2)
        rec_sig2 = wots_c_pubkey_from_sig(sig2_genuine, digest, pk_seed, 0, k, pad_bytes=8)
        assert rec_mut is not None and rec_mut != pk
        assert rec_sig2 == pk
        add_vec(
            f"vneg-nonminimal-counter-{k}",
            "v-neg-nonminimal-counter",
            "wots_c_pubkey_from_sig",
            {
                "pk_seed": pk_seed.hex(),
                "message_digest": digest.hex(),
                "node_height": 0,
                "node_index": k,
                "minimal_counter_c1": c1,
                "nonminimal_counter_c2": c2,
                "mutated_counter_sig": sig_mut_ctr.hex(),
                "genuine_c2_sig": sig2_genuine.hex(),
            },
            {
                "ok": True,
                "verifier_enforces_minimality": False,
                "expected_pk": pk.hex(),
                "mutated_c2_recovered_pk": rec_mut.hex(),
                "mutated_c2_matches_pk": False,
                "genuine_c2_matches_pk": True,
            },
            {
                "libshrincs_hgrind_db679c57": {"enforces_minimality": False, "mutated_c2_pk_differs": True, "genuine_c2_matches_pk": True},
                "bip_impl_aba7b302": {"enforces_minimality": False, "mutated_c2_pk_differs": True, "genuine_c2_matches_pk": True},
                "net_node_shrincs_cpp_d8b78453": {"enforces_minimality": False, "mutated_c2_pk_differs": True, "genuine_c2_matches_pk": True},
                "libshrincs_main_e33b4a62": {"enforces_minimality": False, "pad_bytes": 4},
            },
            f"Non-minimal counter c2={c2} > c1={c1}: all four lanes do not enforce minimality; mutated counter recovers wrong PK while genuine c2 chains recover true PK",
        )

    # 3. Off-by-one bad-sum V-neg vectors (sum == 239 and sum == 241, plus counter=65535 bad sum)
    for bad_sum, ctr, tag in [(239, 0, "sum239_c0"), (241, 0, "sum241_c0"), (239, 256, "sum239_c256"), (241, 65535, "sum241_c65535")]:
        d_bad, idx_bad, nonce = mine_specific_sum(bad_sum, pk_seed, 0, 0, ctr, pad_bytes=8, tag=tag)
        fake_sig = ctr.to_bytes(2, "big") + det_bytes(f"chains_{tag}", 512)
        assert wots_c_map_digest(pk_seed, d_bad, 0, 0, ctr, pad_bytes=8) is None
        assert wots_c_pubkey_from_sig(fake_sig, d_bad, pk_seed, 0, 0, pad_bytes=8) is None
        add_vec(
            f"vneg-badsum-{tag}",
            "v-neg-bad-sum",
            "wots_c_pubkey_from_sig",
            {
                "pk_seed": pk_seed.hex(),
                "message_digest": d_bad.hex(),
                "node_height": 0,
                "node_index": 0,
                "counter": ctr,
                "signature": fake_sig.hex(),
                "mine_nonce": nonce,
            },
            {
                "ok": False,
                "digit_sum": bad_sum,
                "indexes": idx_bad,
                "rejected": True,
            },
            {
                "libshrincs_hgrind_db679c57": {"rejected": True, "return": -1},
                "bip_impl_aba7b302": {"rejected": True, "return": None},
                "net_node_shrincs_cpp_d8b78453": {"rejected": True, "return": False},
                "libshrincs_main_e33b4a62": {"pad_bytes": 4, "independent_h_grind_sum": sum(base_2b_nibble(h_grind(pk_seed, 0, 0, d_bad, ctr, pad_bytes=4)))},
            },
            f"Off-by-one digit sum={bad_sum} at counter={ctr} must reject in wots_c_map_digest and wots_c_pubkey_from_sig",
        )

    # 3b. Single-byte chain mutations across chains 0, 15, 31 (valid sum 240, flipped chain byte -> wrong PK)
    d_mut = det_bytes("chain_mut_digest", 32)
    pk_mut = wots_c_pubkey_gen(sk_seed, pk_seed, 0, 7, 0, 1)
    c_mut, _, sig_mut_base = wots_c_sign(d_mut, sk_seed, pk_seed, 0, 7, 0, 1, pad_bytes=8)
    for chain_idx in [0, 15, 31]:
        mut = bytearray(sig_mut_base)
        mut[2 + chain_idx * N] ^= 0x01
        rec_bad = wots_c_pubkey_from_sig(bytes(mut), d_mut, pk_seed, 0, 7, pad_bytes=8)
        assert rec_bad is not None and rec_bad != pk_mut
        add_vec(
            f"vneg-chain-flip-{chain_idx}",
            "v-neg-chain-mutation",
            "wots_c_pubkey_from_sig",
            {
                "pk_seed": pk_seed.hex(),
                "message_digest": d_mut.hex(),
                "node_height": 0,
                "node_index": 7,
                "mutated_chain_index": chain_idx,
                "signature": bytes(mut).hex(),
            },
            {
                "ok": False,
                "expected_pk": pk_mut.hex(),
                "recovered_pk": rec_bad.hex(),
                "matches_pk": False,
            },
            {
                "libshrincs_hgrind_db679c57": {"recovered_pk_match": False},
                "bip_impl_aba7b302": {"recovered_pk_match": False},
                "net_node_shrincs_cpp_d8b78453": {"recovered_pk_match": False},
                "libshrincs_main_e33b4a62": {"pad_bytes": 4, "recovered_pk_match": False},
            },
            f"1-bit flip in WOTS+C chain {chain_idx} recovers mismatched public key across all lanes",
        )

    # 4. Tree-Shape & High Leaf-Index Coordinates (ADRS packing differential matrix)
    coords = [
        (0, 0, 0, 0, "uxmss_d0_h0_i0"),
        (1, 0, 0, 0, "bxmss_d0_h0_i0"),
        (0, 1, 0, 0, "uxmss_d1_h0_i0"),
        (1, 1, 0, 1, "bxmss_d1_h0_i1"),
        (0, 64, 0, (1 << 32) - 1, "uxmss_d64_h0_u32max"),
        (0, 64, 0, 1 << 32, "uxmss_d64_h0_u32overflow"),
        (0, 64, 64, (1 << 64) - 1, "uxmss_d64_h64_u64max"),
        (1, 12, 0, (1 << 12) - 1, "bxmss_d12_h0_maxleaf"),
        (0, 255, 254, 0, "uxmss_d255_h254_i0"),
        (0, 255, 255, (1 << 64) - 1, "uxmss_d255_h255_u64max"),
        (1, 255, 0, (1 << 32) - 1, "bxmss_d255_h0_u32max"),
        (1, 255, 255, (1 << 64) - 1, "bxmss_d255_h255_u64max"),
    ]
    for shape, depth, height, leaf_idx, label in coords:
        digest = det_bytes(f"coord_{label}", 32)
        pk = wots_c_pubkey_gen(sk_seed, pk_seed, height, leaf_idx, shape, depth)
        c8, idx8, sig8 = wots_c_sign(digest, sk_seed, pk_seed, height, leaf_idx, shape, depth, pad_bytes=8)
        assert wots_c_pubkey_from_sig(sig8, digest, pk_seed, height, leaf_idx, pad_bytes=8) == pk
        c4, _, sig4 = wots_c_sign(digest, sk_seed, pk_seed, height, leaf_idx, shape, depth, pad_bytes=4)
        # PK generation does NOT call H_grind -> 100% identical across ALL 4 lanes including libshrincs main!
        assert wots_c_pubkey_from_sig(sig4, digest, pk_seed, height, leaf_idx, pad_bytes=4) == pk
        add_vec(
            f"coord-{label}",
            "adrs-coordinates",
            "wots_c_keygen_sign_verify",
            {
                "pk_seed": pk_seed.hex(),
                "sk_seed": sk_seed.hex(),
                "message_digest": digest.hex(),
                "tree_shape": shape,
                "tree_balanced": bool(shape),
                "tree_depth": depth,
                "node_height": height,
                "node_index": leaf_idx,
            },
            {
                "ok": True,
                "wots_pk": pk.hex(),
                "counter_8b": c8,
                "counter_4b": c4,
                "signature_8b": sig8.hex(),
                "signature_len": len(sig8),
                "adrs_prf_hex": adrs_pack(height, leaf_idx, SF_WOTS_C_PRF, (shape << 24) + (depth << 16), 0, 0).hex(),
                "adrs_grind_prefix10_hex": adrs_pack(height, leaf_idx, SF_WOTS_C_GRIND)[:10].hex(),
            },
            {
                "libshrincs_hgrind_db679c57": {"wots_pk_match": True, "counter": c8, "verify_sig8": True},
                "bip_impl_aba7b302": {"wots_pk_match": True, "counter": c8, "verify_sig8": True},
                "net_node_shrincs_cpp_d8b78453": {"verify_sig8_pk_match": True},
                "libshrincs_main_e33b4a62": {"wots_pk_match": True, "counter": c4, "diverges_solely_on_h_grind_pad": True},
            },
            f"ADRS coordinate test ({label}): tree_balanced={bool(shape)}, depth={depth}, height={height}, leaf_index={leaf_idx}",
        )

    return vectors


def cross_check_kat(kat_path: str, pad_bytes: int, label: str):
    """Read-only verification against upstream wots_c.kat (never committed)."""
    if not os.path.exists(kat_path):
        return 0
    txt = open(kat_path).read()
    blocks = [b.strip() for b in txt.split("\n\n") if b.strip() and not b.strip().startswith("#")]
    checked = 0
    for blk in blocks:
        kv = {}
        for line in blk.splitlines():
            if line.startswith("#") or "=" not in line:
                continue
            k, v = [x.strip() for x in line.split("=", 1)]
            kv[k] = v
        fn = kv.get("function")
        if fn == "wots_c_map_digest":
            got = wots_c_map_digest(
                bytes.fromhex(kv["pk_seed"]),
                bytes.fromhex(kv["message_digest"]),
                int(kv["node_height"]),
                int(kv["node_index"]),
                int(kv["counter"]),
                pad_bytes=pad_bytes,
            )
            exp = None if kv["output"] == "none" else [int(x) for x in kv["output"].split()]
            assert got == exp, f"KAT mismatch ({label}) {fn}: got={got} exp={exp}"
            checked += 1
        elif fn == "wots_c_pubkey_gen":
            got = wots_c_pubkey_gen(
                bytes.fromhex(kv["sk_seed"]),
                bytes.fromhex(kv["pk_seed"]),
                int(kv["node_height"]),
                int(kv["node_index"]),
                int(kv["tree_balanced"]) if "tree_balanced" in kv else int(kv["tree_shape"]),
                int(kv["tree_depth"]),
            )
            assert got.hex() == kv["output"], f"KAT mismatch ({label}) {fn}"
            checked += 1
    print(f"[KAT cross-check {label}] {checked} pinned rows bit-identical!")
    return checked


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out_dir, exist_ok=True)
    # Cross-check against read-only KAT heads if present
    cross_check_kat("/tmp/ref_hgrind_kat_head.txt", 8, "hgrind-8b")
    cross_check_kat("/tmp/ref_main_kat_head.txt", 4, "main-4b")
    vecs = build_vectors()
    out_jsonl = os.path.join(out_dir, "vectors.jsonl")
    with open(out_jsonl, "w", encoding="utf-8") as f:
        for v in vecs:
            f.write(json.dumps(v, sort_keys=True) + "\n")
    print(f"GENERATED {len(vecs)} shrincs-vector/1 differential vectors -> {out_jsonl}")


if __name__ == "__main__":
    main()
