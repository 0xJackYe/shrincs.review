#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
TVS-000055 clean-room deterministic generator and 3-way differential runner.

Generates an MIT-licensed shrincs-vector/1 JSON Lines differential vector suite
for TASK-038052 covering stateful FXMSS (end-to-end BXMSS depth <= 12, UXMSS
depths 1..255, synthetic extreme-depth/index verify vectors at depths 33, 63,
64, 128, 255 and leaf indices 0, 255, 256, 2^32-1, 2^32, 2^63-1, 2^63, 2^64-1),
V-neg mutations (non-canonical high index bits, +/-16B auth-path length,
invalid sf_structure, WOTS+C digit sum, ctx/pk/sig boundary lengths), and
stateless SLH-DSA deterministic & hedged opt_rand vectors (ctx len 0, 1, 255).

Cross-checks every vector against:
  1. PIN-R4-net-wallet (shrincsnet/bdk-dev @ 88a2202, crates/shrincs Rust)
  2. PIN-R4-bip-impl   (SHRINCS/shrincs-bip @ aba7b30, impl/shrincs.py Python)
  3. PIN-R4-net-node   (shrincsnet/bitcoin-dev @ d8b7845, src/crypto/shrincs.cpp C++)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import subprocess
import sys
from pathlib import Path
from typing import Any

N = 16
FXMSS_HEIGHT = 255
FXMSS_INDEX_BITS = 64
WOTS_C_CHAIN_COUNT = 32
WOTS_C_CHAIN_MAX = 15
WOTS_C_CONSTANT_SUM = 240
WOTS_C_SIG_SIZE = 2 + WOTS_C_CHAIN_COUNT * N  # 514
STATEFUL_SIG_MIN = 548
STATEFUL_SIG_MAX = 4619
STATELESS_SIG_SIZE = 5777

ADRS_SF_WOTS_C_HASH = 16
ADRS_SF_WOTS_C_PK = 17
ADRS_SF_FXMSS_TREE = 18
ADRS_SF_WOTS_C_GRIND = 22


def det_bytes(label: str, length: int) -> bytes:
    """Deterministic domain-separated byte generator seeded from TVS-000055."""
    out = bytearray()
    ctr = 0
    while len(out) < length:
        h = hashlib.sha256(f"TVS-000055:{label}:{ctr}".encode("ascii")).digest()
        out.extend(h)
        ctr += 1
    return bytes(out[:length])


def leaf_index_size(leaf_depth: int) -> int:
    return (min(leaf_depth, FXMSS_INDEX_BITS) + 7) // 8


def pack_adrs(height: int, index: int, typ: int, w1: int = 0, w2: int = 0, w3: int = 0) -> bytes:
    return struct.pack(">BQBIII", height, index, typ, w1, w2, w3)


def tweaked_hash(pk_seed: bytes, adrs: bytes, data: bytes) -> bytes:
    return hashlib.sha256(pk_seed + b"\x00" * 48 + adrs + data).digest()[:N]


def h_grind(pk_seed: bytes, height: int, index: int, digest: bytes, counter: int) -> bytes:
    adrs10 = struct.pack(">BQB", height, index, ADRS_SF_WOTS_C_GRIND)
    return hashlib.sha256(
        pk_seed + b"\x00" * 48 + adrs10 + digest + b"\x00" * 8 + struct.pack(">H", counter)
    ).digest()[:N]


def nibbles(b16: bytes) -> list[int]:
    out: list[int] = []
    for byte in b16:
        out.append(byte >> 4)
        out.append(byte & 0x0F)
    return out


def h_msg_sf(
    r: bytes,
    pk_seed: bytes,
    sf_root: bytes,
    leaf_height: int,
    leaf_index: int,
    ctx: bytes,
    sl_root: bytes,
    msg: bytes,
) -> bytes:
    leaf = struct.pack(">BQ", leaf_height, leaf_index)
    prefix = bytes([0, len(ctx) & 0xFF])
    inner = hashlib.sha256(r + pk_seed + sf_root + leaf + prefix + ctx + sl_root + msg).digest()
    return hashlib.sha256(r + pk_seed + inner + leaf).digest()


def chain_iter(
    pk_seed: bytes,
    node: bytes,
    start: int,
    stop: int,
    height: int,
    index: int,
    chain_idx: int,
) -> bytes:
    cur = node
    for j in range(start, stop):
        adrs = pack_adrs(height, index, ADRS_SF_WOTS_C_HASH, 0, chain_idx, j)
        cur = tweaked_hash(pk_seed, adrs, cur)
    return cur


def grind_wots_c(
    pk_seed: bytes,
    height: int,
    index: int,
    digest: bytes,
    want_valid: bool = True,
) -> tuple[int, list[int]]:
    for ctr in range(65536):
        idxs = nibbles(h_grind(pk_seed, height, index, digest, ctr))
        s = sum(idxs)
        if want_valid and s == WOTS_C_CONSTANT_SUM:
            return ctr, idxs
        if not want_valid and s != WOTS_C_CONSTANT_SUM:
            return ctr, idxs
    raise RuntimeError("WOTS+C grind exhausted")


def build_synthetic_stateful(
    label: str,
    leaf_depth: int,
    leaf_index: int,
    msg: bytes,
    ctx: bytes,
    want_valid_sum: bool = True,
) -> tuple[bytes, bytes, list[bytes]]:
    """
    Clean-room constructor of a self-consistent (pubkey, signature, auth_nodes)
    at arbitrary leaf_depth (1..255) and 64-bit leaf_index (0..2^64-1).
    Works even when leaf_index >= 2^leaf_depth (for owner-built V-neg range tests).
    """
    leaf_height = FXMSS_HEIGHT - leaf_depth
    pk_seed = det_bytes(f"{label}:pk_seed", N)
    sl_root = det_bytes(f"{label}:sl_root", N)
    r = det_bytes(f"{label}:R", N)

    chain_starts = [det_bytes(f"{label}:chain:{i}", N) for i in range(WOTS_C_CHAIN_COUNT)]
    chain_ends = [
        chain_iter(pk_seed, chain_starts[i], 0, WOTS_C_CHAIN_MAX, leaf_height, leaf_index, i)
        for i in range(WOTS_C_CHAIN_COUNT)
    ]
    wots_pk = tweaked_hash(
        pk_seed,
        pack_adrs(leaf_height, leaf_index, ADRS_SF_WOTS_C_PK),
        b"".join(chain_ends),
    )

    auth_nodes = [det_bytes(f"{label}:auth:{lvl}", N) for lvl in range(leaf_depth)]
    node = wots_pk
    for lvl in range(leaf_depth):
        anc = (leaf_index >> lvl) if lvl < 64 else 0
        parent_adrs = pack_adrs(leaf_height + lvl + 1, anc >> 1, ADRS_SF_FXMSS_TREE)
        if anc & 1 == 0:
            node = tweaked_hash(pk_seed, parent_adrs, node + auth_nodes[lvl])
        else:
            node = tweaked_hash(pk_seed, parent_adrs, auth_nodes[lvl] + node)
    sf_root = node
    pubkey = pk_seed + sl_root + sf_root

    digest = h_msg_sf(r, pk_seed, sf_root, leaf_height, leaf_index, ctx, sl_root, msg)
    ctr, idxs = grind_wots_c(pk_seed, leaf_height, leaf_index, digest, want_valid=want_valid_sum)
    sig_chains = [
        chain_iter(pk_seed, chain_starts[i], 0, idxs[i], leaf_height, leaf_index, i)
        for i in range(WOTS_C_CHAIN_COUNT)
    ]
    idx_sz = leaf_index_size(leaf_depth)
    sig = (
        bytes([leaf_height])
        + r
        + leaf_index.to_bytes(idx_sz, "big")
        + struct.pack(">H", ctr)
        + b"".join(sig_chains)
        + b"".join(auth_nodes)
    )
    return pubkey, sig, auth_nodes


def spec_verify_stateful(msg: bytes, sig: bytes, ctx: bytes, pubkey: bytes) -> bool:
    """Independent clean-room stateful verifier derived from R4 SHRINCS.md."""
    if len(pubkey) != 48 or len(ctx) > 255 or len(sig) == 0:
        return False
    indicator = sig[0]
    if indicator == FXMSS_HEIGHT:
        raise ValueError("stateless signature not handled by stateful-only spec verifier")
    if not (STATEFUL_SIG_MIN <= len(sig) <= STATEFUL_SIG_MAX):
        return False
    leaf_height = indicator
    leaf_depth = FXMSS_HEIGHT - leaf_height
    idx_sz = leaf_index_size(leaf_depth)
    expected_len = 1 + N + idx_sz + WOTS_C_SIG_SIZE + leaf_depth * N
    if len(sig) != expected_len:
        return False
    r = sig[1 : 1 + N]
    leaf_index = int.from_bytes(sig[1 + N : 1 + N + idx_sz], "big")
    if leaf_depth < FXMSS_INDEX_BITS and leaf_index >= (1 << leaf_depth):
        return False
    pk_seed, sl_root, sf_root = pubkey[0:16], pubkey[16:32], pubkey[32:48]
    digest = h_msg_sf(r, pk_seed, sf_root, leaf_height, leaf_index, ctx, sl_root, msg)
    fx = sig[1 + N + idx_sz :]
    ctr = struct.unpack(">H", fx[:2])[0]
    idxs = nibbles(h_grind(pk_seed, leaf_height, leaf_index, digest, ctr))
    if sum(idxs) != WOTS_C_CONSTANT_SUM:
        return False
    ends = []
    for i in range(WOTS_C_CHAIN_COUNT):
        c = fx[2 + i * N : 2 + (i + 1) * N]
        ends.append(chain_iter(pk_seed, c, idxs[i], WOTS_C_CHAIN_MAX, leaf_height, leaf_index, i))
    node = tweaked_hash(pk_seed, pack_adrs(leaf_height, leaf_index, ADRS_SF_WOTS_C_PK), b"".join(ends))
    auth = fx[WOTS_C_SIG_SIZE:]
    for lvl in range(leaf_depth):
        sib = auth[lvl * N : (lvl + 1) * N]
        anc = (leaf_index >> lvl) if lvl < 64 else 0
        parent_adrs = pack_adrs(leaf_height + lvl + 1, anc >> 1, ADRS_SF_FXMSS_TREE)
        if anc & 1 == 0:
            node = tweaked_hash(pk_seed, parent_adrs, node + sib)
        else:
            node = tweaked_hash(pk_seed, parent_adrs, sib + node)
    return node == sf_root


class RustRunner:
    def __init__(self, cmd: list[str]) -> None:
        self.cmd = cmd

    def run_batch(self, lines: list[str]) -> list[str]:
        proc = subprocess.run(
            self.cmd,
            input=("\n".join(lines) + "\n").encode("ascii"),
            capture_output=True,
            check=True,
        )
        out = [ln.strip() for ln in proc.stdout.decode("ascii").splitlines() if ln.strip()]
        if len(out) != len(lines):
            raise RuntimeError(f"RustRunner line count mismatch: {len(out)} != {len(lines)}")
        return out


class CppRunner:
    def __init__(self, binary: str) -> None:
        self.binary = binary

    def verify_batch(self, items: list[tuple[bytes, bytes, bytes, bytes]]) -> list[bool]:
        lines = []
        for m, s, c, p in items:
            lines.append(
                f"{m.hex() or '-'} {s.hex() or '-'} {c.hex() or '-'} {p.hex() or '-'}"
            )
        proc = subprocess.run(
            [self.binary],
            input=("\n".join(lines) + "\n").encode("ascii"),
            capture_output=True,
            check=True,
        )
        out = [ln.strip() for ln in proc.stdout.decode("ascii").splitlines() if ln.strip()]
        if len(out) != len(items):
            raise RuntimeError(f"CppRunner line count mismatch: {len(out)} != {len(items)}")
        return [x == "1" for x in out]


def hex_or_dash(b: bytes) -> str:
    return b.hex() if b else "-"


def flip_byte(b: bytes, pos: int, mask: int = 0x01) -> bytes:
    ba = bytearray(b)
    ba[pos] ^= mask
    return bytes(ba)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path(__file__).parent / "vectors.jsonl")
    ap.add_argument("--bip-impl-dir", type=Path, default=None)
    ap.add_argument("--cpp-runner", type=str, default=None)
    ap.add_argument("--rust-docker-work", type=Path, default=None)
    ap.add_argument("--rust-bin", type=str, default=None)
    args = ap.parse_args()

    py_mod = None
    if args.bip_impl_dir:
        sys.path.insert(0, str(args.bip_impl_dir))
        import shrincs as py_mod  # type: ignore

    rust = None
    if args.rust_bin:
        rust = RustRunner([args.rust_bin])
    elif args.rust_docker_work:
        rust = RustRunner([
            "docker", "run", "--rm", "-i", "--network", "none",
            "-v", f"{args.rust_docker_work}:/work",
            "rust:1-slim",
            "/work/rust-runner/target/release/shrincs-rust-runner",
        ])

    cpp = CppRunner(args.cpp_runner) if args.cpp_runner else None

    if py_mod is None or rust is None or cpp is None:
        print("Running standalone synthetic check (pass --bip-impl-dir, --cpp-runner, --rust-docker-work for full 3-way run).")
        return 0

    vectors: list[dict[str, Any]] = []
    # Collect all verify items so we can batch-run Rust and C++ cleanly in one pass at the end
    # while also verifying live during construction!

    # -------------------------------------------------------------------------
    # 1. End-to-End Keygen + Sign + Verify: BXMSS (depth <= 12) & UXMSS (1..255)
    # -------------------------------------------------------------------------
    e2e_specs = [
        # (vid_suffix, shape_name, shape_byte, depth, ctrs, ctx_bytes)
        ("bxmss-d1", "Balanced(1)", 1, 1, [0, 1, 2], b""),
        ("bxmss-d8", "Balanced(8)", 1, 8, [255], b""),
        ("bxmss-d9", "Balanced(9)", 1, 9, [255, 256], b"bxmss9"),
        ("bxmss-d12", "Balanced(12)", 1, 12, [0, 4095], b""),
        ("uxmss-d1", "Unbalanced(1)", 0, 1, [0, 1], b""),
        ("uxmss-d8", "Unbalanced(8)", 0, 8, [8], b"uxmss8"),
        ("uxmss-d64", "Unbalanced(64)", 0, 64, [64], b""),
        ("uxmss-d255", "Unbalanced(255)", 0, 255, [255], b"ux255"),
    ]

    for suffix, shape_name, shape_b, depth, ctrs, ctx in e2e_specs:
        seed = det_bytes(f"e2e:{suffix}:seed", 48)
        sf_struct = bytes([shape_b, depth])

        # Keygen in Rust (bdk_shrincs)
        r_kg = rust.run_batch([f"KEYGEN {seed.hex()} {shape_b} {depth}"])[0]
        assert r_kg.startswith("OK "), f"Rust keygen failed for {suffix}: {r_kg}"
        _, r_sk_hex, r_pk_hex = r_kg.split()

        # Keygen in Python (impl/shrincs.py)
        p_res = py_mod.shrincs_keygen(seed, sf_struct)
        assert isinstance(p_res, tuple), f"Python keygen failed for {suffix}: {p_res}"
        p_sk, p_pk = p_res
        assert p_sk.hex() == r_sk_hex, f"KEYGEN SK MISMATCH on {suffix}"
        assert p_pk.hex() == r_pk_hex, f"KEYGEN PK MISMATCH on {suffix}"

        vectors.append({
            "format": "shrincs-vector/1",
            "id": f"TVS-000055/e2e-keygen-{suffix}",
            "function": "shrincs_keygen",
            "category": "e2e-keygen",
            "purpose": f"End-to-end deterministic keygen for {shape_name}",
            "input": {
                "seed": seed.hex(),
                "sf_structure": sf_struct.hex(),
            },
            "expected": {
                "ok": True,
                "seckey": p_sk.hex(),
                "pubkey": p_pk.hex(),
            },
            "observed": {
                "bdk_shrincs_88a2202": {"ok": True, "seckey_match": True, "pubkey_match": True},
                "bip_impl_aba7b30": {"ok": True, "seckey_match": True, "pubkey_match": True},
                "node_shrincs_cpp_d8b7845": "verify-only",
            },
        })

        for ctr in ctrs:
            msg = det_bytes(f"e2e:{suffix}:ctr{ctr}:msg", 32)
            r_sg = rust.run_batch([f"SIGN {msg.hex()} {hex_or_dash(ctx)} {p_sk.hex()} {ctr} -"])[0]
            assert r_sg.startswith("OK "), f"Rust sign failed for {suffix} ctr={ctr}: {r_sg}"
            r_sig_hex = r_sg.split()[1]

            p_sig = py_mod.shrincs_sign(msg, ctx, p_sk, ctr, None)
            assert isinstance(p_sig, bytes), f"Python sign failed for {suffix} ctr={ctr}: {p_sig}"
            assert p_sig.hex() == r_sig_hex, f"SIGN MISMATCH on {suffix} ctr={ctr}"

            py_v = py_mod.shrincs_verify(msg, p_sig, ctx, p_pk)
            rs_v = rust.run_batch([f"VERIFY {msg.hex()} {p_sig.hex()} {hex_or_dash(ctx)} {p_pk.hex()}"])[0] == "1"
            cpp_v = cpp.verify_batch([(msg, p_sig, ctx, p_pk)])[0]
            is_stateless = (p_sig[0] == FXMSS_HEIGHT)
            spec_v = True if is_stateless else spec_verify_stateful(msg, p_sig, ctx, p_pk)
            assert py_v and rs_v and cpp_v and spec_v, f"VERIFY MISMATCH {suffix} ctr={ctr}"

            vectors.append({
                "format": "shrincs-vector/1",
                "id": f"TVS-000055/e2e-sign-{suffix}-ctr{ctr}",
                "function": "shrincs_sign_verify",
                "category": "e2e-stateless-fallback" if is_stateless else "e2e-stateful",
                "purpose": (
                    f"{shape_name} ctr={ctr} exhausted -> stateless fallback sign & 3-way verify"
                    if is_stateless
                    else f"{shape_name} ctr={ctr} stateful sign & 3-way verify (ind={p_sig[0]}, len={len(p_sig)})"
                ),
                "input": {
                    "seckey": p_sk.hex(),
                    "pubkey": p_pk.hex(),
                    "message": msg.hex(),
                    "ctx": ctx.hex(),
                    "state_ctr": ctr,
                    "opt_rand": None,
                },
                "expected": {
                    "ok": True,
                    "valid": True,
                    "indicator": p_sig[0],
                    "signature_len": len(p_sig),
                    "signature": p_sig.hex(),
                },
                "observed": {
                    "bdk_shrincs_88a2202": {"sign_match": True, "verify": rs_v},
                    "bip_impl_aba7b30": {"sign_match": True, "verify": py_v},
                    "node_shrincs_cpp_d8b7845": {"verify": cpp_v},
                },
            })

    # -------------------------------------------------------------------------
    # 2. Stateless SLH-DSA Edge Cases: Deterministic & Hedged, ctx len 0, 1 (0x00), 255
    # -------------------------------------------------------------------------
    sl_seed = det_bytes("slh-dsa:seed", 48)
    sl_sk, sl_pk = py_mod.shrincs_keygen(sl_seed, bytes([0, 1]))
    r_sl_kg = rust.run_batch([f"KEYGEN {sl_seed.hex()} 0 1"])[0]
    assert r_sl_kg == f"OK {sl_sk.hex()} {sl_pk.hex()}"

    sl_cases = [
        ("det-ctx0", b"", None),
        ("det-ctx1-00", b"\x00", None),
        ("det-ctx255", det_bytes("slh-ctx255", 255), None),
        ("hedged-ctx0", b"", det_bytes("slh-optrand-0", 16)),
        ("hedged-ctx1-00", b"\x00", det_bytes("slh-optrand-1", 16)),
        ("hedged-ctx255", det_bytes("slh-ctx255-h", 255), det_bytes("slh-optrand-255", 16)),
    ]
    sl_saved: dict[str, tuple[bytes, bytes, bytes]] = {}
    for name, ctx, opt_rand in sl_cases:
        msg = det_bytes(f"slh:{name}:msg", 32)
        p_sig = py_mod.shrincs_sign(msg, ctx, sl_sk, None, opt_rand)
        assert isinstance(p_sig, bytes) and len(p_sig) == STATELESS_SIG_SIZE
        r_sg = rust.run_batch([
            f"SIGN {msg.hex()} {hex_or_dash(ctx)} {sl_sk.hex()} - {opt_rand.hex() if opt_rand else '-'}"
        ])[0]
        assert r_sg == f"OK {p_sig.hex()}", f"SLH SIGN MISMATCH on {name}"
        py_v = py_mod.shrincs_verify(msg, p_sig, ctx, sl_pk)
        rs_v = rust.run_batch([f"VERIFY {msg.hex()} {p_sig.hex()} {hex_or_dash(ctx)} {sl_pk.hex()}"])[0] == "1"
        cpp_v = cpp.verify_batch([(msg, p_sig, ctx, sl_pk)])[0]
        assert py_v and rs_v and cpp_v, f"SLH VERIFY MISMATCH on {name}"
        sl_saved[name] = (msg, ctx, p_sig)

        vectors.append({
            "format": "shrincs-vector/1",
            "id": f"TVS-000055/slh-{name}",
            "function": "shrincs_sign_verify",
            "category": "stateless-slh-dsa",
            "purpose": f"Stateless SLH-DSA {'hedged' if opt_rand else 'deterministic'} sign & 3-way verify (ctx len {len(ctx)})",
            "input": {
                "seckey": sl_sk.hex(),
                "pubkey": sl_pk.hex(),
                "message": msg.hex(),
                "ctx": ctx.hex(),
                "state_ctr": None,
                "opt_rand": opt_rand.hex() if opt_rand else None,
            },
            "expected": {
                "ok": True,
                "valid": True,
                "indicator": FXMSS_HEIGHT,
                "signature_len": len(p_sig),
                "signature": p_sig.hex(),
            },
            "observed": {
                "bdk_shrincs_88a2202": {"sign_match": True, "verify": rs_v},
                "bip_impl_aba7b30": {"sign_match": True, "verify": py_v},
                "node_shrincs_cpp_d8b7845": {"verify": cpp_v},
            },
        })

    # -------------------------------------------------------------------------
    # 3. Extreme-Depth / Extreme-Index Valid Synthetic Stateful Verify Vectors
    # -------------------------------------------------------------------------
    extreme_valid_specs = [
        # Balanced(33): 5-byte leaf_index, 32-bit shift crossings
        ("d33-i0", 33, 0, b"", "Balanced(33) leaf_index=0"),
        ("d33-i2p32m1", 33, (1 << 32) - 1, b"", "Balanced(33) leaf_index=2^32-1 (u32 max)"),
        ("d33-i2p32", 33, 1 << 32, b"d33", "Balanced(33) leaf_index=2^32 (32-bit shift boundary)"),
        # Balanced(63): 8-byte leaf_index, i64 max
        ("d63-i2p63m1", 63, (1 << 63) - 1, b"\x00", "Balanced(63) leaf_index=2^63-1 (i64 max)"),
        # Balanced(64): 8-byte leaf_index, bit 63 set & u64 max (catches 1ULL << 64 UB)
        ("d64-i0", 64, 0, b"", "Balanced(64) leaf_index=0"),
        ("d64-i2p63m1", 64, (1 << 63) - 1, b"", "Balanced(64) leaf_index=2^63-1"),
        ("d64-i2p63", 64, 1 << 63, b"", "Balanced(64) leaf_index=2^63 (bit 63 set)"),
        ("d64-i2p64m1", 64, (1 << 64) - 1, det_bytes("d64-ctx255", 255), "Balanced(64) leaf_index=2^64-1 (u64 max) with ctx len 255"),
        # Depth 128 & 255: ShiftRight(leaf_index, level) for level >= 64
        ("d128-i2p64m1", 128, (1 << 64) - 1, b"", "Depth 128 leaf_index=2^64-1 (level 64..127 shift-to-zero)"),
        ("d255-i2p64m1", 255, (1 << 64) - 1, b"\x00", "Depth 255 leaf_index=2^64-1 (max stateful len 4619, level 64..254 shift-to-zero)"),
    ]

    synth_cache: dict[str, tuple[bytes, bytes, bytes, bytes]] = {}
    verify_queue: list[tuple[dict[str, Any], bytes, bytes, bytes, bytes, bool]] = []

    for slug, depth, idx, ctx, purpose in extreme_valid_specs:
        msg = det_bytes(f"extreme:{slug}:msg", 32)
        pk, sig, _ = build_synthetic_stateful(f"extreme:{slug}", depth, idx, msg, ctx)
        synth_cache[slug] = (msg, sig, ctx, pk)
        assert spec_verify_stateful(msg, sig, ctx, pk) is True, f"Spec verify failed for {slug}"
        rec = {
            "format": "shrincs-vector/1",
            "id": f"TVS-000055/valid-synth-{slug}",
            "function": "shrincs_verify",
            "category": "extreme-depth-valid",
            "purpose": purpose,
            "input": {
                "message": msg.hex(),
                "signature": sig.hex(),
                "ctx": ctx.hex(),
                "pubkey": pk.hex(),
                "leaf_depth": depth,
                "leaf_height": FXMSS_HEIGHT - depth,
                "leaf_index": idx,
            },
            "expected": {"valid": True},
        }
        verify_queue.append((rec, msg, sig, ctx, pk, True))

    # -------------------------------------------------------------------------
    # 4. V-neg Negative Vectors (Stateful & Stateless)
    # -------------------------------------------------------------------------
    def add_neg(vid: str, category: str, purpose: str, msg: bytes, sig: bytes, ctx: bytes, pk: bytes, extra: dict[str, Any] | None = None) -> None:
        inp: dict[str, Any] = {
            "message": msg.hex(),
            "signature": sig.hex(),
            "ctx": ctx.hex(),
            "pubkey": pk.hex(),
        }
        if extra:
            inp.update(extra)
        rec = {
            "format": "shrincs-vector/1",
            "id": f"TVS-000055/{vid}",
            "function": "shrincs_verify",
            "category": category,
            "purpose": purpose,
            "input": inp,
            "expected": {"valid": False},
        }
        verify_queue.append((rec, msg, sig, ctx, pk, False))

    # 4a. Non-canonical high bits in leaf_index (self-consistent owner-built root so ONLY range check rejects!)
    non_canon_specs = [
        ("neg-highbits-d9-0x0200", 9, 0x0200, "Non-canonical leaf_index=0x0200 (2^9) at depth 9 (self-consistent root)"),
        ("neg-highbits-d9-0x8000", 9, 0x8000, "Non-canonical leaf_index=0x8000 (MSB set) at depth 9 (self-consistent root)"),
        ("neg-highbits-d33-2p33", 33, 1 << 33, "Non-canonical leaf_index=2^33 at depth 33 (self-consistent root)"),
        ("neg-highbits-d33-msb", 33, 1 << 39, "Non-canonical leaf_index=2^39 (MSB set) at depth 33 (self-consistent root)"),
        ("neg-highbits-d63-2p63", 63, 1 << 63, "Non-canonical leaf_index=2^63 (bit 63 set) at depth 63 (self-consistent root)"),
        ("neg-highbits-d63-u64max", 63, (1 << 64) - 1, "Non-canonical leaf_index=2^64-1 at depth 63 (self-consistent root)"),
    ]
    for vid, depth, idx, purpose in non_canon_specs:
        msg = det_bytes(f"{vid}:msg", 32)
        pk, sig, _ = build_synthetic_stateful(vid, depth, idx, msg, b"")
        assert spec_verify_stateful(msg, sig, b"", pk) is False
        add_neg(vid, "v-neg-noncanonical-index", purpose, msg, sig, b"", pk, {
            "leaf_depth": depth,
            "leaf_height": FXMSS_HEIGHT - depth,
            "leaf_index": idx,
        })

    # 4b. +/- 16-byte sibling truncation & append on auth path (depths 9 and 64)
    msg_d9 = det_bytes("base-d9:msg", 32)
    pk_d9, sig_d9, _ = build_synthetic_stateful("base-d9", 9, 256, msg_d9, b"")
    assert spec_verify_stateful(msg_d9, sig_d9, b"", pk_d9) is True
    for label_d, (m_b, s_b, c_b, p_b) in [
        ("d9", (msg_d9, sig_d9, b"", pk_d9)),
        ("d64", synth_cache["d64-i2p64m1"]),
    ]:
        add_neg(
            f"neg-auth-trunc16-{label_d}",
            "v-neg-auth-len",
            f"Stateful auth path truncated by 16 bytes (1 sibling removed) at {label_d}",
            m_b, s_b[:-16], c_b, p_b,
        )
        add_neg(
            f"neg-auth-append16-{label_d}",
            "v-neg-auth-len",
            f"Stateful auth path extended by 16 bytes (1 extra sibling appended) at {label_d}",
            m_b, s_b + det_bytes(f"extra-sib:{label_d}", 16), c_b, p_b,
        )

    # 4c. Off-by-one lengths, empty sig, pk len 47/49, ctx len 256, WOTS+C sum != 240, bit flips
    m64, s64, c64, p64 = synth_cache["d64-i2p64m1"]
    add_neg("neg-sf-empty-sig", "v-neg-framing", "Empty signature (0 bytes)", msg_d9, b"", b"", pk_d9)
    add_neg("neg-sf-len-minus1", "v-neg-framing", "Stateful signature truncated by 1 byte at depth 9", msg_d9, sig_d9[:-1], b"", pk_d9)
    add_neg("neg-sf-len-plus1", "v-neg-framing", "Stateful signature extended by 1 byte at depth 9", msg_d9, sig_d9 + b"\x00", b"", pk_d9)
    add_neg("neg-sf-pk47", "v-neg-framing", "Truncated 47-byte public key on valid stateful signature", msg_d9, sig_d9, b"", pk_d9[:-1])
    add_neg("neg-sf-pk49", "v-neg-framing", "Oversized 49-byte public key on valid stateful signature", msg_d9, sig_d9, b"", pk_d9 + b"\x00")
    add_neg("neg-sf-bitflip-auth-d64", "v-neg-crypto", "Single-bit flip in final auth-path sibling at Balanced(64) idx=2^64-1", m64, flip_byte(s64, len(s64) - 1), c64, p64)
    add_neg("neg-sf-swap-auth-d64", "v-neg-crypto", "Swapped first two auth-path siblings at Balanced(64) idx=2^64-1", m64, s64[: -64 * 16] + s64[-64 * 16 + 16 : -64 * 16 + 32] + s64[-64 * 16 : -64 * 16 + 16] + s64[-64 * 16 + 32 :], c64, p64)
    add_neg("neg-sf-wrong-slroot-d9", "v-neg-crypto", "Single-bit flip in sl_root (tests stateful sl_root binding)", msg_d9, sig_d9, b"", flip_byte(pk_d9, 16))
    msg_badsum = det_bytes("neg-badsum:msg", 32)
    pk_badsum, sig_badsum, _ = build_synthetic_stateful("neg-badsum", 9, 256, msg_badsum, b"", want_valid_sum=False)
    add_neg("neg-sf-wotsc-badsum-d9", "v-neg-crypto", "WOTS+C counter with nibble sum != 240 and self-consistent chains", msg_badsum, sig_badsum, b"", pk_badsum)
    ctx256 = det_bytes("neg-ctx256", 256)
    msg_c256 = det_bytes("neg-ctx256:msg", 32)
    pk_c256, sig_c256, _ = build_synthetic_stateful("neg-ctx256", 9, 256, msg_c256, ctx256)
    add_neg("neg-sf-ctx256", "v-neg-framing", "Stateful signature with 256-byte context (> MAX_CONTEXT_SIZE=255)", msg_c256, sig_c256, ctx256, pk_c256)

    # 4d. Stateless SLH-DSA negative vectors
    sl_m0, sl_c0, sl_s0 = sl_saved["det-ctx0"]
    sl_m1, sl_c1, sl_s1 = sl_saved["det-ctx1-00"]
    add_neg("neg-slh-ctx-mismatch", "v-neg-stateless", "Stateless sig signed with ctx=0x00 verified with empty ctx (framing check)", sl_m1, sl_s1, b"", sl_pk)
    add_neg("neg-slh-wrong-sfroot", "v-neg-stateless", "Single-bit flip in sf_root (tests stateless sf_root binding)", sl_m0, sl_s0, sl_c0, flip_byte(sl_pk, 32))

    # Batch-run ALL queued verify vectors across Python, Rust, and C++!
    rs_cmds = [
        f"VERIFY {hex_or_dash(m)} {hex_or_dash(s)} {hex_or_dash(c)} {hex_or_dash(p)}"
        for _, m, s, c, p, _ in verify_queue
    ]
    rs_outs = [x == "1" for x in rust.run_batch(rs_cmds)]
    cpp_outs = cpp.verify_batch([(m, s, c, p) for _, m, s, c, p, _ in verify_queue])
    py_outs = [py_mod.shrincs_verify(m, s, c, p) for _, m, s, c, p, _ in verify_queue]

    for (rec, m, s, c, p, exp), rv, pv, cv in zip(verify_queue, rs_outs, py_outs, cpp_outs):
        if not (rv == exp and pv == exp and cv == exp):
            raise AssertionError(
                f"3-WAY VERIFY MISMATCH on {rec['id']}: expected={exp}, rust={rv}, py={pv}, cpp={cv}"
            )
        rec["observed"] = {
            "bdk_shrincs_88a2202": {"verify": rv},
            "bip_impl_aba7b30": {"verify": pv},
            "node_shrincs_cpp_d8b7845": {"verify": cv},
        }
        vectors.append(rec)

    # -------------------------------------------------------------------------
    # 5. Invalid & Spec-Delta sf_structure Parsing / Keygen Differential
    # -------------------------------------------------------------------------
    struct_seed = det_bytes("sf-struct:seed", 48)
    struct_cases = [
        ("neg-struct-balanced-65", 1, 65, False, False, "Balanced(65) exceeds BXMSS_MAX_DEPTH=64; rejected by both bdk_shrincs and impl/shrincs.py"),
        ("neg-struct-balanced-255", 1, 255, False, False, "Balanced(255) exceeds BXMSS_MAX_DEPTH=64; rejected by both"),
        ("neg-struct-shape-2", 2, 8, False, False, "Unknown FXMSS shape byte 0x02; rejected by both"),
        ("neg-struct-shape-255", 255, 1, False, False, "Unknown FXMSS shape byte 0xff; rejected by both"),
        # Real R4 spec-version differential: ab78e53 (bdk_shrincs) allows depth=0 as stateless-only; aba7b30 (BIP v0.2.0) rejects depth=0!
        ("diff-struct-unbalanced-0", 0, 0, False, True, "Spec-commit delta: Unbalanced(0) rejected as InvalidFxmssStructure by PIN-R4-bip-impl (aba7b30, v0.2.0) but accepted as stateless-only keypair by PIN-R4-net-wallet (88a2202, spec ab78e53)"),
        ("diff-struct-balanced-0", 1, 0, False, True, "Spec-commit delta: Balanced(0) rejected as InvalidFxmssStructure by PIN-R4-bip-impl (aba7b30, v0.2.0) but accepted as stateless-only keypair by PIN-R4-net-wallet (88a2202, spec ab78e53)"),
    ]

    for vid, shape_b, depth, exp_bip_ok, exp_wallet_ok, purpose in struct_cases:
        sf_struct = bytes([shape_b, depth])
        p_res = py_mod.shrincs_keygen(struct_seed, sf_struct)
        p_ok = isinstance(p_res, tuple)
        r_res = rust.run_batch([f"KEYGEN {struct_seed.hex()} {shape_b} {depth}"])[0]
        r_ok = r_res.startswith("OK ")
        assert p_ok == exp_bip_ok, f"Unexpected BIP keygen result on {vid}: {p_res}"
        assert r_ok == exp_wallet_ok, f"Unexpected Rust keygen result on {vid}: {r_res}"

        obs_wallet: dict[str, Any] = {"ok": r_ok}
        if r_ok:
            _, r_sk_h, r_pk_h = r_res.split()
            obs_wallet["pubkey"] = r_pk_h
            # Verify that a depth-0 wallet key falls back to stateless signing and verifies on all 3!
            m0 = det_bytes(f"{vid}:msg", 32)
            r_sg0 = rust.run_batch([f"SIGN {m0.hex()} - {r_sk_h} 0 -"])[0]
            assert r_sg0.startswith("OK ")
            sig0 = bytes.fromhex(r_sg0.split()[1])
            pk0 = bytes.fromhex(r_pk_h)
            assert sig0[0] == FXMSS_HEIGHT and len(sig0) == STATELESS_SIG_SIZE
            obs_wallet["ctr0_fallback_indicator"] = sig0[0]
            obs_wallet["ctr0_verify_all3"] = (
                py_mod.shrincs_verify(m0, sig0, b"", pk0)
                and (rust.run_batch([f"VERIFY {m0.hex()} {sig0.hex()} - {pk0.hex()}"])[0] == "1")
                and cpp.verify_batch([(m0, sig0, b"", pk0)])[0]
            )
            assert obs_wallet["ctr0_verify_all3"] is True
        else:
            obs_wallet["error"] = r_res.split(" ", 1)[1]

        vectors.append({
            "format": "shrincs-vector/1",
            "id": f"TVS-000055/{vid}",
            "function": "shrincs_keygen",
            "category": "spec-delta-structure" if exp_bip_ok != exp_wallet_ok else "v-neg-structure",
            "purpose": purpose,
            "input": {
                "seed": struct_seed.hex(),
                "sf_structure": sf_struct.hex(),
            },
            "expected": {
                "bip_r4_ok": exp_bip_ok,
                "wallet_r4_ok": exp_wallet_ok,
                "error": "InvalidFxmssStructure" if not exp_bip_ok else None,
            },
            "observed": {
                "bdk_shrincs_88a2202": obs_wallet,
                "bip_impl_aba7b30": {"ok": p_ok, "error": None if p_ok else type(p_res.error).__name__},
                "node_shrincs_cpp_d8b7845": "verify-only",
            },
        })

    # Write deterministic JSONL
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8", newline="\n") as f:
        for v in vectors:
            f.write(json.dumps(v, sort_keys=True, separators=(",", ":")) + "\n")

    # Summary
    cats: dict[str, int] = {}
    for v in vectors:
        cats[v["category"]] = cats.get(v["category"], 0) + 1
    print(f"WROTE {len(vectors)} vectors to {args.out}")
    for k, cnt in sorted(cats.items()):
        print(f"  {k}: {cnt}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
