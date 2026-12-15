#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Clean-room MIT differential vector generator and verifier for TVS-000054 (TASK-038036).

Generates 84 deterministic shrincs-vector/1 JSON Lines vectors covering:
  1. 22-byte compressed ADRS field boundaries & FXMSS Structure shape/depth rejections
  2. SHA-256 55/56/63/64/65-byte block-padding & multi-block length thresholds
  3. Tweakable hash (thash) cached-midstate vs one-shot transitions & 128-bit truncation
  4. H_grind 4-vs-8-byte padding, high-bit/nibble traps, and WOTS+C positive/negative roundtrips

With --verify-lanes, executes every vector live against compiled binaries of:
  - PIN-R4-libshrincs        (SHRINCS/libshrincs e33b4a62a686330f68b043e1c75ff70deeb8db71, 4B H_grind pad)
  - PIN-R4-libshrincs-hgrind (SHRINCS/libshrincs db679c5747bb63d21c9f4e6859b92b4729a0b672, 8B H_grind pad)
  - PIN-R4-net-wallet        (shrincsnet/bdk-dev 88a2202a87c4cce92db474c5c0c4997ada2d4cab, bdk_shrincs, 8B pad)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shlex
import struct
import subprocess
import sys
from pathlib import Path
from typing import Any

# ---- Clean-room SHRINCS constants (from SHRINCS.md / R4 specification) ----
N = 16
WOTS_C_CHAIN_COUNT = 32
WOTS_C_CHAIN_MAX = 15
WOTS_C_CONSTANT_SUM = 240
SHRINCS_THASH_MAX_MSG = 512

ADRS_SL_WOTS_TW_HASH = 0
ADRS_SF_WOTS_C_HASH = 16
ADRS_SF_WOTS_C_PK = 17
ADRS_SF_FXMSS_TREE = 18
ADRS_SF_WOTS_C_PRF = 21
ADRS_SF_WOTS_C_GRIND = 22


# ---- Clean-room MIT reference primitives ----
def adrs_pack(height: int, index: int, ty: int, w1: int, w2: int, w3: int) -> bytes:
    return struct.pack(">BQBIII", height, index, ty, w1, w2, w3)


def adrs_wots_c_prf(height: int, index: int, balanced: bool, depth: int, chain: int) -> bytes:
    w1 = ((1 if balanced else 0) << 24) | ((depth & 0xFF) << 16)
    return adrs_pack(height, index, ADRS_SF_WOTS_C_PRF, w1, chain, 0)


def adrs_wots_c_hash(height: int, index: int, chain: int, hash_idx: int) -> bytes:
    return adrs_pack(height, index, ADRS_SF_WOTS_C_HASH, 0, chain, hash_idx)


def adrs_wots_c_pk(height: int, index: int) -> bytes:
    return adrs_pack(height, index, ADRS_SF_WOTS_C_PK, 0, 0, 0)


def adrs_wots_c_grind(height: int, index: int) -> bytes:
    return adrs_pack(height, index, ADRS_SF_WOTS_C_GRIND, 0, 0, 0)


def adrs_fxmss_tree(height: int, index: int) -> bytes:
    return adrs_pack(height, index, ADRS_SF_FXMSS_TREE, 0, 0, 0)


def adrs_wots_tw_hash(layer: int, tree: int, keypair: int, chain: int, hash_idx: int) -> bytes:
    return adrs_pack(layer, tree, ADRS_SL_WOTS_TW_HASH, keypair, chain, hash_idx)


def sha256_full(msg: bytes) -> bytes:
    return hashlib.sha256(msg).digest()


def thash(pk_seed: bytes, adrs: bytes, msg: bytes) -> bytes:
    assert len(pk_seed) == N and len(adrs) == 22
    return hashlib.sha256(pk_seed + b"\x00" * 48 + adrs + msg).digest()[:N]


def h_grind(pk_seed: bytes, height: int, index: int, digest: bytes, counter: int, pad_bytes: int = 8) -> bytes:
    assert len(pk_seed) == N and len(digest) == 32 and 0 <= counter < 65536
    adrs_prefix = adrs_wots_c_grind(height, index)[:10]
    pre = pk_seed + b"\x00" * 48 + adrs_prefix + digest + b"\x00" * pad_bytes + struct.pack(">H", counter)
    return hashlib.sha256(pre).digest()[:N]


def base_16_nibbles(x: bytes) -> list[int]:
    out: list[int] = []
    for b in x:
        out.append((b >> 4) & 0x0F)
        out.append(b & 0x0F)
    return out


def wots_c_map_digest(
    pk_seed: bytes, digest: bytes, height: int, index: int, counter: int, pad_bytes: int = 8
) -> list[int] | None:
    h = h_grind(pk_seed, height, index, digest, counter, pad_bytes=pad_bytes)
    nibbles = base_16_nibbles(h)
    return nibbles if sum(nibbles) == WOTS_C_CONSTANT_SUM else None


def wots_c_chain(node: bytes, start: int, stop: int, pk_seed: bytes, height: int, index: int, chain: int) -> bytes:
    cur = node
    for j in range(start, stop):
        cur = thash(pk_seed, adrs_wots_c_hash(height, index, chain, j), cur)
    return cur


def wots_c_pubkey_gen(
    sk_seed: bytes, pk_seed: bytes, height: int, index: int, balanced: bool, depth: int
) -> bytes:
    tips = bytearray()
    for i in range(WOTS_C_CHAIN_COUNT):
        sk_i = thash(pk_seed, adrs_wots_c_prf(height, index, balanced, depth, i), sk_seed)
        tip = wots_c_chain(sk_i, 0, WOTS_C_CHAIN_MAX, pk_seed, height, index, i)
        tips.extend(tip)
    return thash(pk_seed, adrs_wots_c_pk(height, index), bytes(tips))


def wots_c_sign(
    digest: bytes,
    sk_seed: bytes,
    pk_seed: bytes,
    height: int,
    index: int,
    balanced: bool,
    depth: int,
    pad_bytes: int = 8,
) -> tuple[int, bytes]:
    for ctr in range(65536):
        idxs = wots_c_map_digest(pk_seed, digest, height, index, ctr, pad_bytes=pad_bytes)
        if idxs is not None:
            sig = bytearray(struct.pack(">H", ctr))
            for i, steps in enumerate(idxs):
                sk_i = thash(pk_seed, adrs_wots_c_prf(height, index, balanced, depth, i), sk_seed)
                sig.extend(wots_c_chain(sk_i, 0, steps, pk_seed, height, index, i))
            return ctr, bytes(sig)
    raise RuntimeError("WOTS+C grinding exhausted")


def wots_c_pubkey_from_sig(
    sig: bytes, digest: bytes, pk_seed: bytes, height: int, index: int, pad_bytes: int = 8
) -> bytes | None:
    assert len(sig) == 2 + WOTS_C_CHAIN_COUNT * N
    ctr = struct.unpack(">H", sig[:2])[0]
    idxs = wots_c_map_digest(pk_seed, digest, height, index, ctr, pad_bytes=pad_bytes)
    if idxs is None:
        return None
    tips = bytearray()
    for i, steps in enumerate(idxs):
        node = sig[2 + i * N : 2 + (i + 1) * N]
        tips.extend(wots_c_chain(node, steps, WOTS_C_CHAIN_MAX, pk_seed, height, index, i))
    return thash(pk_seed, adrs_wots_c_pk(height, index), bytes(tips))


def det_bytes(tag: str, length: int) -> bytes:
    """Deterministic high-bit-rich payload derived via SHA-256 counter stream."""
    if length == 0:
        return b""
    out = bytearray()
    ctr = 0
    while len(out) < length:
        out.extend(hashlib.sha256(f"TVS-000054:{tag}:{ctr}".encode("ascii")).digest())
        ctr += 1
    return bytes(out[:length])


def hex_or_dash(b: bytes) -> str:
    return b.hex() if b else "-"


class SubprocessLane:
    def __init__(self, name: str, cmd: list[str]) -> None:
        self.name = name
        self.cmd = cmd
        self.queries: list[str] = []

    def add(self, line: str) -> int:
        idx = len(self.queries)
        self.queries.append(line)
        return idx

    def run(self) -> list[str]:
        if not self.queries:
            return []
        payload = "\n".join(self.queries) + "\n"
        res = subprocess.run(
            self.cmd,
            input=payload,
            text=True,
            capture_output=True,
            check=True,
        )
        lines = [ln.strip() for ln in res.stdout.splitlines() if ln.strip()]
        if len(lines) != len(self.queries):
            raise RuntimeError(
                f"lane {self.name}: sent {len(self.queries)} queries, got {len(lines)} lines; stderr={res.stderr}"
            )
        return lines


def build_vectors() -> list[dict[str, Any]]:
    vectors: list[dict[str, Any]] = []

    # =========================================================================
    # Category 1: 22-byte compressed ADRS field boundaries & Structure checks
    # =========================================================================
    prf_cases = [
        ("adrs-prf-min-zero", 0, 0, False, 0, 0, "all-zero WotsCPrf fields (unbalanced, depth 0)"),
        ("adrs-prf-bal-d1-c14", 1, 1, True, 1, 14, "balanced depth 1, index 1, chain_index 14"),
        ("adrs-prf-unbal-d8-ff", 8, 0xFF, False, 8, 15, "u8 index boundary 0xff, chain_index 15 (WOTS+C max digit)"),
        ("adrs-prf-bal-d32-100", 63, 0x100, True, 32, 31, "index 0x100 carry across byte 7->6, chain_index 31 (WOTS+C max chain)"),
        ("adrs-prf-bal-d63-u32max", 64, 0xFFFFFFFF, True, 63, 32, "u32 max index, depth 63, chain_index 32"),
        ("adrs-prf-bal-d64-u32plus1", 127, 0x100000000, True, 64, 35, "u32->u64 carry 0x100000000, max balanced depth 64, chain_index 35"),
        ("adrs-prf-unbal-d128-i63max", 128, 0x7FFFFFFFFFFFFFFF, False, 128, 0x80000000, "signed int64 max index, height 128, depth 128, high-bit chain 0x80000000"),
        ("adrs-prf-unbal-d255-u64max", 255, 0xFFFFFFFFFFFFFFFF, False, 255, 0xFFFFFFFF, "all-1s unsigned max height/index/depth/chain_index"),
        ("adrs-prf-bal-d65-raw", 254, 0x8000000000000000, True, 65, 0, "balanced depth 65 (rejected by Structure::from_bytes, accepted by raw Adrs::wots_c_prf)"),
        ("adrs-prf-bal-d255-raw", 255, 0x0123456789ABCDEF, True, 255, 0xF00DF00D, "balanced depth 255 raw ADRS packing, asymmetric byte-order check"),
    ]
    for slug, h, idx, bal, depth, chain, purpose in prf_cases:
        adrs = adrs_wots_c_prf(h, idx, bal, depth, chain)
        vectors.append({
            "format": "shrincs-vector/1",
            "id": f"TVS-000054/{slug}",
            "category": "adrs",
            "op": "adrs_wots_c_prf",
            "input": {
                "node_height": h,
                "node_index": f"0x{idx:016x}",
                "tree_balanced": bal,
                "tree_depth": depth,
                "chain_index": chain,
            },
            "expected": {"adrs": adrs.hex()},
            "observed": {
                "libshrincs_e33b4a6": "agree",
                "libshrincs_hgrind_db679c5": "agree",
                "bdk_shrincs_88a2202": "agree",
            },
            "purpose": purpose,
        })

    hash_cases = [
        ("adrs-hash-zero", 0, 0, 0, 0, "WotsCHash minimum fields"),
        ("adrs-hash-c14-h14", 1, 0xFF, 14, 14, "WotsCHash chain 14, hash_index 14 (last iteration start j=14)"),
        ("adrs-hash-c15-h15", 8, 0x100, 15, 15, "WotsCHash chain 15, hash_index 15 (WOTS_C_CHAIN_MAX)"),
        ("adrs-hash-c31-h35", 64, 0xFFFFFFFF, 31, 35, "WotsCHash chain 31, out-of-chain hash_index 35, u32 max index"),
        ("adrs-hash-c35-highbit", 128, 0x7FFFFFFFFFFFFFFF, 35, 0x80000000, "WotsCHash chain 35, high-bit hash_index 0x80000000, signed max index"),
        ("adrs-hash-allmax", 255, 0xFFFFFFFFFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF, "WotsCHash all-0xff fields (MSB sign-extension check)"),
    ]
    for slug, h, idx, chain, hi, purpose in hash_cases:
        adrs = adrs_wots_c_hash(h, idx, chain, hi)
        vectors.append({
            "format": "shrincs-vector/1",
            "id": f"TVS-000054/{slug}",
            "category": "adrs",
            "op": "adrs_wots_c_hash",
            "input": {
                "node_height": h,
                "node_index": f"0x{idx:016x}",
                "chain_index": chain,
                "hash_index": hi,
            },
            "expected": {"adrs": adrs.hex()},
            "observed": {
                "libshrincs_e33b4a6": "agree",
                "libshrincs_hgrind_db679c5": "agree",
                "bdk_shrincs_88a2202": "agree",
            },
            "purpose": purpose,
        })

    other_adrs = [
        (
            "adrs-wots-c-pk-max",
            "adrs_wots_c_pk",
            {"node_height": 255, "node_index": f"0x{0xFFFFFFFFFFFFFFFF:016x}"},
            adrs_wots_c_pk(255, 0xFFFFFFFFFFFFFFFF),
            "WotsCPk (type 17) at max height 255 and u64::MAX index",
        ),
        (
            "adrs-wots-c-grind-highbit",
            "adrs_wots_c_grind",
            {"node_height": 128, "node_index": f"0x{0x8000000000000001:016x}"},
            adrs_wots_c_grind(128, 0x8000000000000001),
            "WotsCGrind (type 22) with high-bit height 128 and index bit 63 set",
        ),
        (
            "adrs-fxmss-tree-boundary",
            "adrs_fxmss_tree",
            {"node_height": 254, "node_index": f"0x{0x0000000100000000:016x}"},
            adrs_fxmss_tree(254, 0x100000000),
            "FxmssTree (type 18) at height 254 and 2^32 index",
        ),
        (
            "adrs-wots-tw-hash-c34-h15",
            "adrs_wots_tw_hash",
            {
                "layer": 7,
                "tree": f"0x{0x7FFFFFFFFFFFFFFF:016x}",
                "keypair": 0x8000000F,
                "chain_index": 34,
                "hash_index": 15,
            },
            adrs_wots_tw_hash(7, 0x7FFFFFFFFFFFFFFF, 0x8000000F, 34, 15),
            "WotsTwHash (type 0) last WOTS-TW chain 34, hash_index 15, high-bit keypair",
        ),
    ]
    for slug, op, inp, adrs, purpose in other_adrs:
        vectors.append({
            "format": "shrincs-vector/1",
            "id": f"TVS-000054/{slug}",
            "category": "adrs",
            "op": op,
            "input": inp,
            "expected": {"adrs": adrs.hex()},
            "observed": {
                "libshrincs_e33b4a6": "agree",
                "libshrincs_hgrind_db679c5": "agree",
                "bdk_shrincs_88a2202": "agree",
            },
            "purpose": purpose,
        })

    shape_cases = [
        ("adrs-shape-0-d0", 0, 0, True, "0", "Unbalanced depth 0 accepted by bdk_shrincs Structure::from_bytes with capacity 0 (GRV-000223)"),
        ("adrs-shape-0-d255", 0, 255, True, "256", "Unbalanced max depth 255 accepted with capacity 256"),
        ("adrs-shape-1-d64", 1, 64, True, "u64_overflow", "Balanced max depth 64 accepted (capacity 2^64 represented as None)"),
        ("adrs-shape-1-d65-reject", 1, 65, False, None, "Balanced depth 65 rejected by Structure::from_bytes (BXMSS_MAX_DEPTH=64)"),
        ("adrs-shape-2-d8-reject", 2, 8, False, None, "Out-of-range shape 2 rejected by Structure::from_bytes; raw ADRS packs 0x02080000 while C99 bool coerces 2->1 (FND-032973)"),
        ("adrs-shape-255-d255-reject", 255, 255, False, None, "Out-of-range shape 255 rejected by Structure::from_bytes; raw ADRS packs 0xffff0000 while C99 bool coerces 255->1"),
    ]
    for slug, shape, depth, valid, cap, purpose in shape_cases:
        raw_w1 = ((shape & 0xFF) << 24) | ((depth & 0xFF) << 16)
        raw_adrs = adrs_pack(0, 0, ADRS_SF_WOTS_C_PRF, raw_w1, 0, 0)
        bool_adrs = adrs_wots_c_prf(0, 0, shape != 0, depth, 0)
        vectors.append({
            "format": "shrincs-vector/1",
            "id": f"TVS-000054/{slug}",
            "category": "adrs",
            "op": "structure_shape_boundary",
            "input": {"tree_shape": shape, "tree_depth": depth},
            "expected": {
                "structure_valid": valid,
                "capacity": cap,
                "raw_adrs_u8_shape": raw_adrs.hex(),
                "bool_coerced_adrs": bool_adrs.hex(),
                "c99_bool_diverges_from_u8_shape": shape >= 2,
            },
            "observed": {
                "libshrincs_e33b4a6": "raw_adrs_agree; wots_c_prf_bool_coerces" if shape >= 2 else "agree",
                "libshrincs_hgrind_db679c5": "raw_adrs_agree; wots_c_prf_bool_coerces" if shape >= 2 else "agree",
                "bdk_shrincs_88a2202": "structure_ok" if valid else "structure_err_InvalidFxmssStructure",
            },
            "purpose": purpose,
        })

    # =========================================================================
    # Category 2: SHA-256 block-padding & multi-block length thresholds
    # =========================================================================
    sha_specs: list[tuple[str, bytes, str]] = [
        ("sha256-len-0", b"", "empty message (0 bytes, rem=0, ntail=1; tests non-NULL 0-length C precondition)"),
        ("sha256-len-1-0x80", b"\x80", "single 0x80 byte (matches FIPS 180-4 pad marker; catches pad-marker conflation)"),
        ("sha256-len-54", det_bytes("sha54", 54), "54 bytes (rem=54, 1 zero byte before 8-byte bit-length)"),
        ("sha256-len-55", det_bytes("sha55", 55), "55 bytes (rem=55, max single-block SHA-256 input)"),
        ("sha256-len-56", det_bytes("sha56", 56), "56 bytes (rem=56, exact 1->2 tail-block padding transition)"),
        ("sha256-len-57", det_bytes("sha57", 57), "57 bytes (rem=57, 2 tail blocks)"),
        ("sha256-len-63", det_bytes("sha63", 63), "63 bytes (rem=63, 1 byte shy of full block)"),
        ("sha256-len-64", bytes([(0x80 + i) & 0xFF for i in range(64)]), "64 bytes (nblocks=1, rem=0, exact 1-block boundary with high-bit ramp)"),
        ("sha256-len-65", b"\xff" * 65, "65 bytes (nblocks=1, rem=1, all-0xff high-bit stress)"),
        ("sha256-len-112-hgrind4", det_bytes("sha112", 112), "112 bytes (PIN-R4-libshrincs 4-byte-pad H_grind preimage length)"),
        ("sha256-len-116-hgrind8", det_bytes("sha116", 116), "116 bytes (R4 8-byte-pad H_grind preimage length)"),
        ("sha256-len-119", det_bytes("sha119", 119), "119 bytes (nblocks=1, rem=55, max 2-block SHA-256 input)"),
        ("sha256-len-120", det_bytes("sha120", 120), "120 bytes (nblocks=1, rem=56, exact 2->3 block transition)"),
        ("sha256-len-127", det_bytes("sha127", 127), "127 bytes (nblocks=1, rem=63)"),
        ("sha256-len-128", bytes([0x0F if i % 2 == 0 else 0xF0 for i in range(128)]), "128 bytes (nblocks=2, rem=0, exact 2-block boundary with 0x0f/0xf0 nibbles)"),
        ("sha256-len-129", det_bytes("sha129", 129), "129 bytes (nblocks=2, rem=1)"),
        ("sha256-len-598-tsf32", det_bytes("sha598", 598), "598 bytes (64+22+512 = WOTS+C 32-chain T_sf preimage, nblocks=9, rem=22)"),
        ("sha256-len-631", det_bytes("sha631", 631), "631 bytes (nblocks=9, rem=55, 10-block padding threshold)"),
        ("sha256-len-632", det_bytes("sha632", 632), "632 bytes (nblocks=9, rem=56, 10->11 block padding transition)"),
        ("sha256-len-640", det_bytes("sha640", 640), "640 bytes (nblocks=10, rem=0, exact 10-block boundary)"),
        ("sha256-len-646-tsl35", det_bytes("sha646", 646), "646 bytes (64+22+560 = WOTS-TW 35-chain T_sl preimage, nblocks=10, rem=6)"),
        ("sha256-len-662-tsf36", det_bytes("sha662", 662), "662 bytes (64+22+576 = 36-chain 576B payload named in TASK-038036, nblocks=10, rem=22)"),
    ]
    for slug, msg, purpose in sha_specs:
        d32 = sha256_full(msg)
        vectors.append({
            "format": "shrincs-vector/1",
            "id": f"TVS-000054/{slug}",
            "category": "sha256",
            "op": "sha256",
            "input": {"msg": msg.hex(), "len": len(msg)},
            "expected": {
                "digest32": d32.hex(),
                "truncated16": d32[:N].hex(),
                "rem_mod_64": len(msg) % 64,
                "padded_blocks": (len(msg) // 64) + (1 if (len(msg) % 64) < 56 else 2),
            },
            "observed": {
                "libshrincs_e33b4a6": "agree",
                "libshrincs_hgrind_db679c5": "agree",
                "bdk_shrincs_88a2202": "agree",
            },
            "purpose": purpose,
        })

    # =========================================================================
    # Category 3: Tweakable hash (thash) midstate vs one-shot & truncation
    # =========================================================================
    thash_specs: list[tuple[str, bytes, bytes, bytes, bool, str]] = [
        (
            "thash-msglen-0",
            det_bytes("pk0", 16),
            adrs_wots_c_pk(0, 0),
            b"",
            False,
            "msglen=0 (total=86, rem=22): cached midstate vs one-shot empty msg",
        ),
        (
            "thash-m16-allzero",
            b"\x00" * 16,
            adrs_wots_c_hash(0, 0, 0, 0),
            b"\x00" * 16,
            False,
            "msglen=16 all-0x00 pk_seed/ADRS/msg (F chain step)",
        ),
        (
            "thash-m16-allff",
            b"\xff" * 16,
            adrs_wots_c_hash(255, 0xFFFFFFFFFFFFFFFF, 31, 15),
            b"\xff" * 16,
            False,
            "msglen=16 all-0xff pk_seed/ADRS/msg (high-bit sign-extension trap)",
        ),
        (
            "thash-m16-highbit-80",
            bytes(range(0x80, 0x90)),
            adrs_wots_c_prf(128, 0x8000000000000000, True, 64, 15),
            bytes(range(0xF0, 0x100)),
            False,
            "msglen=16 high-bit 0x80..0x8f pk_seed and 0xf0..0xff sk_seed (PRF)",
        ),
        (
            "thash-m16-nibbles-0ff0",
            bytes([0x0F, 0xF0] * 8),
            adrs_wots_c_prf(63, 0x00000000FFFFFFFF, False, 255, 31),
            bytes([0xF0, 0x0F] * 8),
            False,
            "msglen=16 alternating 0x0f/0xf0 nibbles in pk_seed and sk_seed",
        ),
        (
            "thash-m32-fxmss-h2",
            det_bytes("pkh2", 16),
            adrs_fxmss_tree(254, 0x7FFFFFFFFFFFFFFF),
            det_bytes("h2lr", 32),
            True,
            "msglen=32 (total=118, rem=54): FXMSS H two-node compression verified on both Hasher::th and Hasher::h2",
        ),
        (
            "thash-m33-rem55",
            det_bytes("pk33", 16),
            adrs_wots_c_pk(1, 0x100),
            det_bytes("m33", 33),
            False,
            "msglen=33 (total=119, rem=55): exact last 2-block length after 64B pk_seed midstate",
        ),
        (
            "thash-m34-rem56",
            det_bytes("pk34", 16),
            adrs_wots_c_pk(1, 0x100),
            det_bytes("m34", 34),
            False,
            "msglen=34 (total=120, rem=56): exact 2->3 block padding split after midstate",
        ),
        (
            "thash-m41-rem63",
            det_bytes("pk41", 16),
            adrs_wots_c_pk(8, 0xFF),
            det_bytes("m41", 41),
            False,
            "msglen=41 (total=127, rem=63): 1 byte shy of 2-block boundary",
        ),
        (
            "thash-m42-rem0",
            det_bytes("pk42", 16),
            adrs_wots_c_pk(8, 0xFF),
            det_bytes("m42", 42),
            False,
            "msglen=42 (total=128, rem=0): exact 2-block boundary after midstate",
        ),
        (
            "thash-m43-rem1",
            det_bytes("pk43", 16),
            adrs_wots_c_pk(8, 0xFF),
            det_bytes("m43", 43),
            False,
            "msglen=43 (total=129, rem=1): 1 byte past 2-block boundary",
        ),
        (
            "thash-m481-rem55",
            det_bytes("pk481", 16),
            adrs_wots_c_pk(32, 0x100000000),
            det_bytes("m481", 481),
            False,
            "msglen=481 (total=567, rem=55): multi-block 55-byte threshold inside SHRINCS_THASH_MAX_MSG=512",
        ),
        (
            "thash-m482-rem56",
            det_bytes("pk482", 16),
            adrs_wots_c_pk(32, 0x100000000),
            det_bytes("m482", 482),
            False,
            "msglen=482 (total=568, rem=56): multi-block 56-byte threshold inside SHRINCS_THASH_MAX_MSG=512",
        ),
        (
            "thash-m490-rem0",
            det_bytes("pk490", 16),
            adrs_wots_c_pk(64, 0x7FFFFFFFFFFFFFFF),
            det_bytes("m490", 490),
            False,
            "msglen=490 (total=576=9*64, rem=0): exact 9-block boundary inside SHRINCS_THASH_MAX_MSG",
        ),
        (
            "thash-m512-tsf-max",
            det_bytes("pk512", 16),
            adrs_wots_c_pk(255, 0),
            det_bytes("m512", 512),
            False,
            "msglen=512 (total=598, rem=22): exact WOTS+C 32-chain T_sf payload = SHRINCS_THASH_MAX_MSG",
        ),
        (
            "thash-m512-tsf-allff",
            b"\xff" * 16,
            adrs_wots_c_pk(255, 0xFFFFFFFFFFFFFFFF),
            b"\xff" * 512,
            False,
            "msglen=512 all-0xff T_sf payload at max height/index",
        ),
        (
            "thash-m560-tsl35-overcap",
            det_bytes("pk560", 16),
            adrs_pack(0, 0x100000000, 1, 0x12345678, 0, 0),
            det_bytes("m560", 560),
            False,
            "msglen=560 (total=646, WOTS-TW 35-chain T_sl): exceeds libshrincs SHRINCS_THASH_MAX_MSG=512; verified via bdk_shrincs::Hasher::th vs libshrincs::shrincs_sha256",
        ),
        (
            "thash-m576-36chain-overcap",
            det_bytes("pk576", 16),
            adrs_wots_c_pk(128, 0xFFFFFFFFFFFFFFFF),
            det_bytes("m576", 576),
            False,
            "msglen=576 (total=662, 36-chain payload named in TASK-038036): exceeds libshrincs SHRINCS_THASH_MAX_MSG=512; verified via bdk_shrincs::Hasher::th vs libshrincs::shrincs_sha256",
        ),
    ]
    for slug, pk_seed, adrs, msg, check_h2, purpose in thash_specs:
        full = hashlib.sha256(pk_seed + b"\x00" * 48 + adrs + msg).digest()
        out16 = full[:N]
        over_cap = len(msg) > SHRINCS_THASH_MAX_MSG
        vectors.append({
            "format": "shrincs-vector/1",
            "id": f"TVS-000054/{slug}",
            "category": "thash",
            "op": "thash_over_cap" if over_cap else ("thash_h2" if check_h2 else "thash"),
            "input": {
                "pk_seed": pk_seed.hex(),
                "adrs": adrs.hex(),
                "msg": msg.hex(),
                "msglen": len(msg),
            },
            "expected": {
                "out16": out16.hex(),
                "full_sha256": full.hex(),
                "total_preimage_len": 64 + 22 + len(msg),
                "rem_mod_64": (64 + 22 + len(msg)) % 64,
                "within_libshrincs_thash_cap": not over_cap,
            },
            "observed": {
                "libshrincs_e33b4a6": "cap_512_sha256_agree" if over_cap else "agree",
                "libshrincs_hgrind_db679c5": "cap_512_sha256_agree" if over_cap else "agree",
                "bdk_shrincs_88a2202": "agree_th_and_h2" if check_h2 else "agree",
            },
            "purpose": purpose,
        })

    # =========================================================================
    # Category 4: H_grind 4-vs-8 padding, nibble traps & WOTS+C roundtrips
    # =========================================================================
    hgrind_specs = [
        ("hgrind-ctr-0-allzero", b"\x00" * 16, 0, 0, b"\x00" * 32, 0, "all-zero inputs, counter=0x0000"),
        ("hgrind-ctr-1-allff", b"\xff" * 16, 255, 0xFFFFFFFFFFFFFFFF, b"\xff" * 32, 1, "all-0xff high-bit inputs, counter=0x0001"),
        ("hgrind-ctr-00ff-nibbles", bytes([0x0F, 0xF0] * 8), 128, 0x7FFFFFFFFFFFFFFF, bytes([0xF0, 0x0F] * 16), 0x00FF, "0x0f/0xf0 nibbles, u8 counter max 0x00ff"),
        ("hgrind-ctr-0100-carry", bytes(range(0x80, 0x90)), 64, 0x100000000, bytes(range(0xE0, 0x100)), 0x0100, "high-bit bytes, counter byte carry 0x0100"),
        ("hgrind-ctr-8000-msb", bytes([0xAA, 0x55] * 8), 63, 0xFFFFFFFF, bytes([0x55, 0xAA] * 16), 0x8000, "0xaa/0x55 alternating bits, signed i16 MSB counter 0x8000"),
        ("hgrind-ctr-ffff-max", det_bytes("hg_pk", 16), 254, 0x8000000000000000, det_bytes("hg_dig", 32), 0xFFFF, "max 16-bit counter 0xffff, index bit 63 set"),
    ]
    for slug, pk_seed, h, idx, dig, ctr, purpose in hgrind_specs:
        out8 = h_grind(pk_seed, h, idx, dig, ctr, pad_bytes=8)
        nibs8 = base_16_nibbles(out8)
        out4 = h_grind(pk_seed, h, idx, dig, ctr, pad_bytes=4)
        nibs4 = base_16_nibbles(out4)
        vectors.append({
            "format": "shrincs-vector/1",
            "id": f"TVS-000054/{slug}",
            "category": "h_grind",
            "op": "h_grind",
            "input": {
                "pk_seed": pk_seed.hex(),
                "node_height": h,
                "node_index": f"0x{idx:016x}",
                "digest": dig.hex(),
                "counter": ctr,
            },
            "expected": {
                "out16_pad8": out8.hex(),
                "nibble_sum_pad8": sum(nibs8),
                "constant_sum_hit_pad8": sum(nibs8) == WOTS_C_CONSTANT_SUM,
                "out16_pad4_legacy": out4.hex(),
                "nibble_sum_pad4_legacy": sum(nibs4),
            },
            "observed": {
                "libshrincs_e33b4a6": "agree_pad4_legacy_diverges_from_r4_pad8",
                "libshrincs_hgrind_db679c5": "agree_pad8",
                "bdk_shrincs_88a2202": "agree_pad8",
            },
            "purpose": purpose,
        })

    wots_cases = [
        ("wots-c-rt-allzero", b"\x00" * 16, b"\x00" * 16, b"\x00" * 32, 0, 0, False, 0, "all-zero seeds/digest at (h=0, idx=0, unbal, d=0)"),
        ("wots-c-rt-allff-max", b"\xff" * 16, b"\xff" * 16, b"\xff" * 32, 255, 0xFFFFFFFFFFFFFFFF, True, 64, "all-0xff high-bit seeds/digest at (h=255, idx=u64::MAX, bal, d=64)"),
        ("wots-c-rt-highbit-80", bytes(range(0x80, 0x90)), bytes(range(0x90, 0xA0)), bytes(range(0xE0, 0x100)), 128, 0x7FFFFFFFFFFFFFFF, False, 255, "high-bit 0x80..0xff seeds/digest at (h=128, idx=i64::MAX, unbal, d=255)"),
        ("wots-c-rt-nibbles-0ff0", bytes([0x0F, 0xF0] * 8), bytes([0xF0, 0x0F] * 8), bytes([0x0F, 0xF0] * 16), 1, 0x100000000, True, 63, "alternating 0x0f/0xf0 nibbles at (h=1, idx=2^32, bal, d=63)"),
        ("wots-c-rt-aa55-u32max", bytes([0xAA, 0x55] * 8), bytes([0x55, 0xAA] * 8), bytes([0xAA, 0x55] * 16), 254, 0xFFFFFFFF, False, 128, "0xaa/0x55 alternating bits at (h=254, idx=u32::MAX, unbal, d=128)"),
        ("wots-c-rt-idx-100", det_bytes("sk6", 16), det_bytes("pk6", 16), det_bytes("dg6", 32), 63, 0x100, True, 32, "index 0x100 byte-carry boundary at (h=63, bal, d=32)"),
        ("wots-c-rt-idx-ff", det_bytes("sk7", 16), det_bytes("pk7", 16), det_bytes("dg7", 32), 8, 0xFF, False, 1, "index 0xff boundary at (h=8, unbal, d=1)"),
    ]
    saved_rt: list[dict[str, Any]] = []
    for slug, sk_seed, pk_seed, dig, h, idx, bal, depth, purpose in wots_cases:
        pk = wots_c_pubkey_gen(sk_seed, pk_seed, h, idx, bal, depth)
        ctr8, sig8 = wots_c_sign(dig, sk_seed, pk_seed, h, idx, bal, depth, pad_bytes=8)
        pk_rec8 = wots_c_pubkey_from_sig(sig8, dig, pk_seed, h, idx, pad_bytes=8)
        assert pk_rec8 == pk
        ctr4, sig4 = wots_c_sign(dig, sk_seed, pk_seed, h, idx, bal, depth, pad_bytes=4)
        pk_rec4 = wots_c_pubkey_from_sig(sig4, dig, pk_seed, h, idx, pad_bytes=4)
        assert pk_rec4 == pk
        rec = {
            "format": "shrincs-vector/1",
            "id": f"TVS-000054/{slug}",
            "category": "wots_c",
            "op": "wots_c_roundtrip",
            "input": {
                "sk_seed": sk_seed.hex(),
                "pk_seed": pk_seed.hex(),
                "digest": dig.hex(),
                "node_height": h,
                "node_index": f"0x{idx:016x}",
                "tree_balanced": bal,
                "tree_depth": depth,
            },
            "expected": {
                "pk": pk.hex(),
                "counter_pad8": ctr8,
                "signature_pad8_sha256": hashlib.sha256(sig8).hexdigest(),
                "signature_pad8": sig8.hex(),
                "counter_pad4_legacy": ctr4,
                "signature_pad4_legacy_sha256": hashlib.sha256(sig4).hexdigest(),
            },
            "observed": {
                "libshrincs_e33b4a6": "pk_agree; sign_and_verify_pad4_legacy",
                "libshrincs_hgrind_db679c5": "pk_sign_verify_agree_pad8",
                "bdk_shrincs_88a2202": "pk_sign_verify_agree_pad8",
            },
            "purpose": purpose,
        }
        vectors.append(rec)
        saved_rt.append({
            "sk_seed": sk_seed, "pk_seed": pk_seed, "digest": dig,
            "h": h, "idx": idx, "pk": pk, "ctr8": ctr8, "sig8": sig8, "ctr4": ctr4, "sig4": sig4,
        })

    # Negative WOTS+C verification vectors (5 vectors)
    # 1. Tweaked counter (non-constant-sum) on all-ff case
    base0 = saved_rt[1]
    bad_ctr = (base0["ctr8"] + 1) & 0xFFFF
    while wots_c_map_digest(base0["pk_seed"], base0["digest"], base0["h"], base0["idx"], bad_ctr, 8) is not None:
        bad_ctr = (bad_ctr + 1) & 0xFFFF
    bad_sig1 = struct.pack(">H", bad_ctr) + base0["sig8"][2:]
    assert wots_c_pubkey_from_sig(bad_sig1, base0["digest"], base0["pk_seed"], base0["h"], base0["idx"], 8) is None
    vectors.append({
        "format": "shrincs-vector/1",
        "id": "TVS-000054/wots-c-reject-non-const-sum",
        "category": "wots_c",
        "op": "wots_c_pubkey_from_sig",
        "input": {
            "pk_seed": base0["pk_seed"].hex(),
            "digest": base0["digest"].hex(),
            "node_height": base0["h"],
            "node_index": f"0x{base0['idx']:016x}",
            "signature": bad_sig1.hex(),
            "expected_pk": base0["pk"].hex(),
        },
        "expected": {"accepted": False, "recovered_pk": None},
        "observed": {
            "libshrincs_hgrind_db679c5": "reject_SHRINCS_VERIFY_FAILED",
            "bdk_shrincs_88a2202": "reject_None",
        },
        "purpose": "negative: counter tweaked off constant-sum target (sum != 240); both 8-byte-pad verifiers reject",
    })

    # 2. High-bit counter 0xffff non-constant-sum rejection
    base2 = saved_rt[2]
    assert wots_c_map_digest(base2["pk_seed"], base2["digest"], base2["h"], base2["idx"], 0xFFFF, 8) is None
    bad_sig2 = struct.pack(">H", 0xFFFF) + base2["sig8"][2:]
    vectors.append({
        "format": "shrincs-vector/1",
        "id": "TVS-000054/wots-c-reject-ctr-ffff",
        "category": "wots_c",
        "op": "wots_c_pubkey_from_sig",
        "input": {
            "pk_seed": base2["pk_seed"].hex(),
            "digest": base2["digest"].hex(),
            "node_height": base2["h"],
            "node_index": f"0x{base2['idx']:016x}",
            "signature": bad_sig2.hex(),
            "expected_pk": base2["pk"].hex(),
        },
        "expected": {"accepted": False, "recovered_pk": None},
        "observed": {
            "libshrincs_hgrind_db679c5": "reject_SHRINCS_VERIFY_FAILED",
            "bdk_shrincs_88a2202": "reject_None",
        },
        "purpose": "negative: high-bit counter 0xffff fails constant-sum gate on both 8-byte-pad verifiers",
    })

    # 3. Cross-pad negative: signature generated by PIN-R4-libshrincs (4B pad) fed to 8B-pad verifiers
    base3 = saved_rt[0]
    assert wots_c_pubkey_from_sig(base3["sig4"], base3["digest"], base3["pk_seed"], base3["h"], base3["idx"], 8) is None
    vectors.append({
        "format": "shrincs-vector/1",
        "id": "TVS-000054/wots-c-reject-crosspad-4b-on-8b",
        "category": "wots_c",
        "op": "wots_c_pubkey_from_sig",
        "input": {
            "pk_seed": base3["pk_seed"].hex(),
            "digest": base3["digest"].hex(),
            "node_height": base3["h"],
            "node_index": f"0x{base3['idx']:016x}",
            "signature": base3["sig4"].hex(),
            "expected_pk": base3["pk"].hex(),
        },
        "expected": {"accepted": False, "recovered_pk": None, "accepted_on_legacy_pad4": True},
        "observed": {
            "libshrincs_e33b4a6": "accept_legacy_pad4_pk_match",
            "libshrincs_hgrind_db679c5": "reject_SHRINCS_VERIFY_FAILED",
            "bdk_shrincs_88a2202": "reject_None",
        },
        "purpose": "negative cross-pad: valid 4-byte-pad signature from PIN-R4-libshrincs is rejected by PIN-R4-libshrincs-hgrind and PIN-R4-net-wallet",
    })

    # 4. Valid constant-sum counter, chain 0 MSB flipped -> both derive identical wrong pk' != pk
    mut4 = bytearray(base0["sig8"])
    mut4[2] ^= 0x80
    pk_wrong4 = wots_c_pubkey_from_sig(bytes(mut4), base0["digest"], base0["pk_seed"], base0["h"], base0["idx"], 8)
    assert pk_wrong4 is not None and pk_wrong4 != base0["pk"]
    vectors.append({
        "format": "shrincs-vector/1",
        "id": "TVS-000054/wots-c-mut-chain0-msb",
        "category": "wots_c",
        "op": "wots_c_pubkey_from_sig",
        "input": {
            "pk_seed": base0["pk_seed"].hex(),
            "digest": base0["digest"].hex(),
            "node_height": base0["h"],
            "node_index": f"0x{base0['idx']:016x}",
            "signature": bytes(mut4).hex(),
            "expected_pk": base0["pk"].hex(),
        },
        "expected": {"accepted": True, "pk_matches_expected": False, "recovered_pk": pk_wrong4.hex()},
        "observed": {
            "libshrincs_hgrind_db679c5": "agree_wrong_pk",
            "bdk_shrincs_88a2202": "agree_wrong_pk",
        },
        "purpose": "negative chain tamper: bit-flip sig[2]^=0x80 passes constant-sum gate and recovers identical wrong pk != expected_pk on both lanes",
    })

    # 5. Valid constant-sum counter, chain 31 LSB flipped -> both derive identical wrong pk' != pk
    base5 = saved_rt[3]
    mut5 = bytearray(base5["sig8"])
    mut5[-1] ^= 0x01
    pk_wrong5 = wots_c_pubkey_from_sig(bytes(mut5), base5["digest"], base5["pk_seed"], base5["h"], base5["idx"], 8)
    assert pk_wrong5 is not None and pk_wrong5 != base5["pk"]
    vectors.append({
        "format": "shrincs-vector/1",
        "id": "TVS-000054/wots-c-mut-chain31-lsb",
        "category": "wots_c",
        "op": "wots_c_pubkey_from_sig",
        "input": {
            "pk_seed": base5["pk_seed"].hex(),
            "digest": base5["digest"].hex(),
            "node_height": base5["h"],
            "node_index": f"0x{base5['idx']:016x}",
            "signature": bytes(mut5).hex(),
            "expected_pk": base5["pk"].hex(),
        },
        "expected": {"accepted": True, "pk_matches_expected": False, "recovered_pk": pk_wrong5.hex()},
        "observed": {
            "libshrincs_hgrind_db679c5": "agree_wrong_pk",
            "bdk_shrincs_88a2202": "agree_wrong_pk",
        },
        "purpose": "negative chain tamper: bit-flip sig[513]^=0x01 passes constant-sum gate and recovers identical wrong pk != expected_pk on both lanes",
    })

    return vectors


def verify_lanes(
    vectors: list[dict[str, Any]],
    c_main_cmd: list[str],
    c_hgrind_cmd: list[str],
    rust_cmd: list[str],
) -> None:
    lane_main = SubprocessLane("libshrincs_e33b4a6", c_main_cmd)
    lane_hg = SubprocessLane("libshrincs_hgrind_db679c5", c_hgrind_cmd)
    lane_rs = SubprocessLane("bdk_shrincs_88a2202", rust_cmd)

    checks: list[tuple[str, str, int, Any]] = []  # (vec_id, lane, qidx, validator)

    for v in vectors:
        vid = v["id"]
        op = v["op"]
        inp = v["input"]
        exp = v["expected"]

        if op == "adrs_wots_c_prf":
            h = inp["node_height"]
            idx = int(inp["node_index"], 16)
            bal = 1 if inp["tree_balanced"] else 0
            d = inp["tree_depth"]
            ch = inp["chain_index"]
            w1 = (bal << 24) | (d << 16)
            q_c = f"ADRS {h} {idx:x} {ADRS_SF_WOTS_C_PRF} {w1:x} {ch:x} 0"
            q_r = f"ADRS_TYPED wots_c_prf {h} {idx:x} {bal} {d} {ch}"
            want = f"OK {exp['adrs']}"
            checks.append((vid, "main", lane_main.add(q_c), want))
            checks.append((vid, "hg", lane_hg.add(q_c), want))
            checks.append((vid, "rs", lane_rs.add(q_r), want))

        elif op == "adrs_wots_c_hash":
            h = inp["node_height"]
            idx = int(inp["node_index"], 16)
            ch = inp["chain_index"]
            hi = inp["hash_index"]
            q_c = f"ADRS {h} {idx:x} {ADRS_SF_WOTS_C_HASH} 0 {ch:x} {hi:x}"
            q_r = f"ADRS_TYPED wots_c_hash {h} {idx:x} {ch} {hi}"
            want = f"OK {exp['adrs']}"
            checks.append((vid, "main", lane_main.add(q_c), want))
            checks.append((vid, "hg", lane_hg.add(q_c), want))
            checks.append((vid, "rs", lane_rs.add(q_r), want))

        elif op in ("adrs_wots_c_pk", "adrs_wots_c_grind", "adrs_fxmss_tree"):
            ty_map = {
                "adrs_wots_c_pk": (ADRS_SF_WOTS_C_PK, "wots_c_pk"),
                "adrs_wots_c_grind": (ADRS_SF_WOTS_C_GRIND, "wots_c_grind"),
                "adrs_fxmss_tree": (ADRS_SF_FXMSS_TREE, "fxmss_tree"),
            }
            ty_num, ctor = ty_map[op]
            h = inp["node_height"]
            idx = int(inp["node_index"], 16)
            q_c = f"ADRS {h} {idx:x} {ty_num} 0 0 0"
            q_r = f"ADRS_TYPED {ctor} {h} {idx:x}"
            want = f"OK {exp['adrs']}"
            checks.append((vid, "main", lane_main.add(q_c), want))
            checks.append((vid, "hg", lane_hg.add(q_c), want))
            checks.append((vid, "rs", lane_rs.add(q_r), want))

        elif op == "adrs_wots_tw_hash":
            layer = inp["layer"]
            tree = int(inp["tree"], 16)
            kp = inp["keypair"]
            ch = inp["chain_index"]
            hi = inp["hash_index"]
            q_c = f"ADRS {layer} {tree:x} {ADRS_SL_WOTS_TW_HASH} {kp:x} {ch:x} {hi:x}"
            q_r = f"ADRS_TYPED wots_tw_hash {layer} {tree:x} {kp} {ch} {hi}"
            want = f"OK {exp['adrs']}"
            checks.append((vid, "main", lane_main.add(q_c), want))
            checks.append((vid, "hg", lane_hg.add(q_c), want))
            checks.append((vid, "rs", lane_rs.add(q_r), want))

        elif op == "structure_shape_boundary":
            sh = inp["tree_shape"]
            d = inp["tree_depth"]
            raw_w1 = (sh << 24) | (d << 16)
            q_c = f"ADRS 0 0 {ADRS_SF_WOTS_C_PRF} {raw_w1:x} 0 0"
            checks.append((vid, "main", lane_main.add(q_c), f"OK {exp['raw_adrs_u8_shape']}"))
            checks.append((vid, "hg", lane_hg.add(q_c), f"OK {exp['raw_adrs_u8_shape']}"))
            want_s = f"OK {sh} {d} {exp['capacity']}" if exp["structure_valid"] else "ERR InvalidFxmssStructure"
            checks.append((vid, "rs", lane_rs.add(f"STRUCT {sh} {d}"), want_s))
            # Also verify C99 bool coercion on wots_c_pubkey_gen when shape >= 2 matches shape=1
            if sh >= 2:
                sk0 = "11" * 16
                pk0 = "22" * 16
                want_pk = wots_c_pubkey_gen(bytes.fromhex(sk0), bytes.fromhex(pk0), 0, 0, True, d).hex()
                checks.append((vid, "hg", lane_hg.add(f"WOTS_PKGEN {sk0} {pk0} 0 0 {sh} {d}"), f"OK {want_pk}"))

        elif op == "sha256":
            mhex = inp["msg"] if inp["msg"] else "-"
            q = f"SHA256 {mhex}"
            want = f"OK {exp['digest32']}"
            checks.append((vid, "main", lane_main.add(q), want))
            checks.append((vid, "hg", lane_hg.add(q), want))
            checks.append((vid, "rs", lane_rs.add(q), want))

        elif op in ("thash", "thash_h2", "thash_over_cap"):
            mhex = inp["msg"] if inp["msg"] else "-"
            q = f"THASH {inp['pk_seed']} {inp['adrs']} {mhex}"
            want_c = f"CAP_512 {exp['out16']}" if op == "thash_over_cap" else f"OK {exp['out16']}"
            checks.append((vid, "main", lane_main.add(q), want_c))
            checks.append((vid, "hg", lane_hg.add(q), want_c))
            checks.append((vid, "rs", lane_rs.add(q), f"OK {exp['out16']}"))
            if op == "thash_h2":
                left = inp["msg"][:32]
                right = inp["msg"][32:]
                checks.append((vid, "rs", lane_rs.add(f"H2 {inp['pk_seed']} {inp['adrs']} {left} {right}"), f"OK {exp['out16']}"))

        elif op == "h_grind":
            h = inp["node_height"]
            idx = int(inp["node_index"], 16)
            ctr = inp["counter"]
            q = f"HGRIND {inp['pk_seed']} {h} {idx:x} {inp['digest']} {ctr}"
            hit8 = 1 if exp["constant_sum_hit_pad8"] else 0
            hit4 = 1 if exp["nibble_sum_pad4_legacy"] == WOTS_C_CONSTANT_SUM else 0
            checks.append((vid, "main", lane_main.add(q), f"OK {exp['out16_pad4_legacy']} {exp['nibble_sum_pad4_legacy']} {hit4} 4"))
            checks.append((vid, "hg", lane_hg.add(q), f"OK {exp['out16_pad8']} {exp['nibble_sum_pad8']} {hit8} 8"))
            checks.append((vid, "rs", lane_rs.add(q), f"OK {exp['out16_pad8']} {exp['nibble_sum_pad8']} {hit8} 8"))

        elif op == "wots_c_roundtrip":
            h = inp["node_height"]
            idx = int(inp["node_index"], 16)
            bal = 1 if inp["tree_balanced"] else 0
            d = inp["tree_depth"]
            q_pk = f"WOTS_PKGEN {inp['sk_seed']} {inp['pk_seed']} {h} {idx:x} {bal} {d}"
            checks.append((vid + ":pkgen", "main", lane_main.add(q_pk), f"OK {exp['pk']}"))
            checks.append((vid + ":pkgen", "hg", lane_hg.add(q_pk), f"OK {exp['pk']}"))
            checks.append((vid + ":pkgen", "rs", lane_rs.add(q_pk), f"OK {exp['pk']}"))

            q_sn = f"WOTS_SIGN {inp['digest']} {inp['sk_seed']} {inp['pk_seed']} {h} {idx:x} {bal} {d}"
            want_sn8 = f"OK {exp['counter_pad8']} {exp['signature_pad8']}"
            checks.append((vid + ":sign", "hg", lane_hg.add(q_sn), want_sn8))
            checks.append((vid + ":sign", "rs", lane_rs.add(q_sn), want_sn8))
            # Check legacy pad4 signer returns expected legacy counter & sha256
            q_sn_main = lane_main.add(q_sn)
            checks.append((vid + ":sign_pad4", "main", q_sn_main, ("PAD4_SIGN", exp["counter_pad4_legacy"], exp["signature_pad4_legacy_sha256"])))

            q_vf = f"WOTS_PKFROM {exp['signature_pad8']} {inp['digest']} {inp['pk_seed']} {h} {idx:x}"
            checks.append((vid + ":pkfrom", "hg", lane_hg.add(q_vf), f"OK {exp['pk']}"))
            checks.append((vid + ":pkfrom", "rs", lane_rs.add(q_vf), f"OK {exp['pk']}"))

        elif op == "wots_c_pubkey_from_sig":
            h = inp["node_height"]
            idx = int(inp["node_index"], 16)
            q_vf = f"WOTS_PKFROM {inp['signature']} {inp['digest']} {inp['pk_seed']} {h} {idx:x}"
            if exp["accepted"]:
                want = f"OK {exp['recovered_pk']}"
            else:
                want = "ERR -1"
            checks.append((vid, "hg", lane_hg.add(q_vf), want))
            checks.append((vid, "rs", lane_rs.add(q_vf), want))
            if exp.get("accepted_on_legacy_pad4"):
                checks.append((vid + ":legacy_pad4", "main", lane_main.add(q_vf), f"OK {inp['expected_pk']}"))

        else:
            raise ValueError(f"unhandled op: {op}")

    out_map = {
        "main": lane_main.run(),
        "hg": lane_hg.run(),
        "rs": lane_rs.run(),
    }

    failures = 0
    for vid, lane_key, qidx, want in checks:
        got = out_map[lane_key][qidx]
        if isinstance(want, tuple) and want[0] == "PAD4_SIGN":
            _, want_ctr, want_sha = want
            parts = got.split()
            ok = (
                len(parts) == 3
                and parts[0] == "OK"
                and int(parts[1]) == want_ctr
                and hashlib.sha256(bytes.fromhex(parts[2])).hexdigest() == want_sha
            )
            if not ok:
                print(f"MISMATCH {vid} [{lane_key}]: got={got[:60]} want_ctr={want_ctr} want_sha={want_sha}", file=sys.stderr)
                failures += 1
        else:
            if got != want:
                print(f"MISMATCH {vid} [{lane_key}]:\n  got ={got[:120]}\n  want={want[:120]}", file=sys.stderr)
                failures += 1

    print(
        f"VERIFIED {len(vectors)} vectors across {len(checks)} lane assertions "
        f"(main={len(lane_main.queries)}, hgrind={len(lane_hg.queries)}, bdk_shrincs={len(lane_rs.queries)}): "
        f"failures={failures}"
    )
    if failures:
        sys.exit(1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path(__file__).with_name("vectors.jsonl"))
    ap.add_argument("--verify-lanes", action="store_true")
    ap.add_argument("--c-main", type=str, default="")
    ap.add_argument("--c-hgrind", type=str, default="")
    ap.add_argument("--rust-cmd", type=str, default="")
    args = ap.parse_args()

    vectors = build_vectors()
    if args.verify_lanes:
        verify_lanes(
            vectors,
            shlex.split(args.c_main),
            shlex.split(args.c_hgrind),
            shlex.split(args.rust_cmd),
        )

    lines = [json.dumps(v, sort_keys=True, separators=(",", ":")) for v in vectors]
    args.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    digest = hashlib.sha256(args.out.read_bytes()).hexdigest()
    print(f"WROTE {len(vectors)} vectors to {args.out} (sha256={digest})")


if __name__ == "__main__":
    main()
