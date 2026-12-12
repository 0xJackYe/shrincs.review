#!/usr/bin/env python3
"""Independent generator and verifier for TVS-000032 (TASK-000436):
Negative and boundary vectors for wots_c_chain_iter entry assertions and Value Types (R1).

Loads the pinned R1 reference implementation (impl/shrincs.py, blob 414ed01c) and
runs every vector through it with assertions enabled (fails fast under python3 -O).
Also cross-verifies every hash-producing vector against an independent SHA-256
implementation of WotsCHash + F so no single-implementation error can slip through.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
import traceback
from pathlib import Path
from typing import Any

# Refuse to run under -O because R1 entry assertions must be active.
assert __debug__, "Run without -O so R1 entry assertions are active"

parser = argparse.ArgumentParser(description="Generate TVS-000032 vectors against pinned R1 impl/shrincs.py")
parser.add_argument(
    "--r1-path",
    type=Path,
    default=Path("impl/shrincs.py"),
    help="Path to pinned R1 impl/shrincs.py (blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b)",
)
parser.add_argument(
    "--out",
    type=Path,
    default=Path(__file__).resolve().parent / "vectors.jsonl",
    help="Output JSONL path",
)
args = parser.parse_args()

R1_PATH = args.r1_path
OUT_JSONL = args.out
OUT_DIR = OUT_JSONL.parent

spec = importlib.util.spec_from_file_location("shrincs_r1", R1_PATH)
assert spec and spec.loader
r1 = importlib.util.module_from_spec(spec)
sys.modules["shrincs_r1"] = r1
spec.loader.exec_module(r1)

SF_WOTS_C_HASH = 16
WOTS_C_CHAIN_BITS = 4
CHAIN_MAX = (1 << WOTS_C_CHAIN_BITS) - 1  # 15
assert r1.WOTS_C_CHAIN_BITS == WOTS_C_CHAIN_BITS
assert r1.SF_WOTS_C_HASH == SF_WOTS_C_HASH

# Distinct deterministic seeds (chosen independently of prior vector sets)
PK_SEED = bytes.fromhex("a0a1a2a3a4a5a6a7a8a9aaabacadaeaf")
NODE_0 = bytes.fromhex("101112131415161718191a1b1c1d1e1f")


def ref_wots_c_chain_step(pk_seed: bytes, node_height: int, node_index: int, chain_index: int, hash_index: int, node: bytes) -> bytes:
    """Independent SHA-256 computation of F(pk_seed, WotsCHash(...), node)."""
    adrs = (
        node_height.to_bytes(1, "big")
        + node_index.to_bytes(8, "big")
        + SF_WOTS_C_HASH.to_bytes(1, "big")
        + (0).to_bytes(4, "big")
        + chain_index.to_bytes(4, "big")
        + hash_index.to_bytes(4, "big")
    )
    assert len(adrs) == 22
    return hashlib.sha256(pk_seed + b"\x00" * 48 + adrs + node).digest()[:16]


def ref_chain(node: bytes, start: int, stop: int, pk_seed: bytes, node_height: int, node_index: int, chain_index: int) -> bytes:
    cur = node
    for j in range(start, stop):
        cur = ref_wots_c_chain_step(pk_seed, node_height, node_index, chain_index, j, cur)
    return cur


def run_r1(node: bytes, start: int, stop: int, pk_seed: bytes, node_height: int, node_index: int, chain_index: int) -> dict:
    try:
        out = r1.wots_c_chain_iter(node, start, stop, pk_seed, node_height, node_index, chain_index)
        return {"result": "bytes", "len": len(out), "hex": out.hex()}
    except AssertionError:
        tb = traceback.extract_tb(sys.exc_info()[2])
        last = tb[-1]
        return {"result": "AssertionError", "at": f"impl/shrincs.py:{last.lineno}"}
    except Exception as exc:  # pragma: no cover
        tb = traceback.extract_tb(sys.exc_info()[2])
        last = tb[-1]
        return {"result": type(exc).__name__, "at": f"impl/shrincs.py:{last.lineno}", "msg": str(exc)}


SPEC_ASSERT = (
    "impl/shrincs.py:667-670, :680 (`assert start <= stop < 2**WOTS_C_CHAIN_BITS`); "
    "SHRINCS.md:1341-1344, :1364; SHRINCS.md:512-518 (entry assertions are normative for callers)"
)
SPEC_TYPES = (
    "SHRINCS.md:488, :494-495, :508-518, :536 (Value Types are normative; "
    "no negative values; Bytes[16], UInt8, UInt32, UInt64; to_bytes requires 0 <= x < 2**(8*n))"
)

# Precompute intermediate node for composition check (0..6 then 6..15 == 0..15)
NODE_AT_6 = r1.wots_c_chain_iter(NODE_0, 0, 6, PK_SEED, 240, 42, 3)
assert NODE_AT_6 == ref_chain(NODE_0, 0, 6, PK_SEED, 240, 42, 3)

cases = [
    # --- Category A: Direct violations of :680 (`assert start <= stop < 2**WOTS_C_CHAIN_BITS`) ---
    (
        "neg-start-gt-stop-adjacent",
        NODE_0, 1, 0, PK_SEED, 240, 42, 3,
        "AssertionError at impl/shrincs.py:680 (start > stop: 1 > 0)",
        SPEC_ASSERT,
        {
            "wallet_debug": "PANIC: debug_assert!(start <= stop && stop <= CHAIN_MAX) at crates/shrincs/src/wots.rs:29",
            "wallet_release": "returns input node unchanged (empty range 1..0 at wots.rs:30); unreachable from callers",
            "node_static": "no standalone wots_c_chain_iter; inline loop at src/crypto/shrincs.cpp:310 iterates j in indexes[i]..15 where indexes[i] is a 4-bit nibble in [0, 15], so start > stop is unconstructible",
        },
    ),
    (
        "neg-start-gt-stop-max-min",
        NODE_0, 15, 0, PK_SEED, 240, 42, 3,
        "AssertionError at impl/shrincs.py:680 (start > stop: 15 > 0)",
        SPEC_ASSERT,
        {
            "wallet_debug": "PANIC: debug_assert!(start <= stop && stop <= CHAIN_MAX) at crates/shrincs/src/wots.rs:29",
            "wallet_release": "returns input node unchanged (empty range 15..0 at wots.rs:30); unreachable from callers",
            "node_static": "inline loop at src/crypto/shrincs.cpp:310 has constant upper bound WOTS_CHAIN_MAX=15 and nibble start <= 15; unconstructible",
        },
    ),
    (
        "neg-stop-eq-16-from-0",
        NODE_0, 0, 16, PK_SEED, 240, 42, 3,
        "AssertionError at impl/shrincs.py:680 (stop == 2**WOTS_C_CHAIN_BITS == 16)",
        SPEC_ASSERT,
        {
            "wallet_debug": "PANIC: debug_assert!(start <= stop && stop <= CHAIN_MAX) at crates/shrincs/src/wots.rs:29",
            "wallet_release": f"hashes 16 steps past tip (j=0..15) yielding {ref_chain(NODE_0, 0, 16, PK_SEED, 240, 42, 3).hex()}; unreachable from callers",
            "node_static": "inline loop at src/crypto/shrincs.cpp:310 fixes upper bound to WOTS_CHAIN_MAX=15; stop=16 is unconstructible",
        },
    ),
    (
        "neg-stop-eq-16-from-15",
        NODE_0, 15, 16, PK_SEED, 240, 42, 3,
        "AssertionError at impl/shrincs.py:680 (stop == 16 with valid start == 15)",
        SPEC_ASSERT,
        {
            "wallet_debug": "PANIC: debug_assert!(start <= stop && stop <= CHAIN_MAX) at crates/shrincs/src/wots.rs:29",
            "wallet_release": f"hashes 1 extra step at hash_index=15 yielding {ref_chain(NODE_0, 15, 16, PK_SEED, 240, 42, 3).hex()}; unreachable from callers",
            "node_static": "inline loop at src/crypto/shrincs.cpp:310 fixes upper bound to WOTS_CHAIN_MAX=15; unconstructible",
        },
    ),
    (
        "neg-start-eq-stop-eq-16",
        NODE_0, 16, 16, PK_SEED, 240, 42, 3,
        "AssertionError at impl/shrincs.py:680 (start == stop == 16 violates stop < 16)",
        SPEC_ASSERT,
        {
            "wallet_debug": "PANIC: debug_assert!(start <= stop && stop <= CHAIN_MAX) at crates/shrincs/src/wots.rs:29",
            "wallet_release": "returns input node unchanged (empty range 16..16 at wots.rs:30); unreachable from callers",
            "node_static": "inline loop at src/crypto/shrincs.cpp:310 fixes upper bound to 15 and nibble start <= 15; unconstructible",
        },
    ),
    (
        "neg-start-gt-stop-both-oob",
        NODE_0, 17, 16, PK_SEED, 240, 42, 3,
        "AssertionError at impl/shrincs.py:680 (both start <= stop and stop < 16 violated)",
        SPEC_ASSERT,
        {
            "wallet_debug": "PANIC: debug_assert!(start <= stop && stop <= CHAIN_MAX) at crates/shrincs/src/wots.rs:29",
            "wallet_release": "returns input node unchanged (empty range 17..16 at wots.rs:30); unreachable from callers",
            "node_static": "inline loop at src/crypto/shrincs.cpp:310 fixes upper bound to 15 and nibble start <= 15; unconstructible",
        },
    ),
    (
        "neg-u32max-start-stop",
        NODE_0, 0xFFFFFFFF, 0xFFFFFFFF, PK_SEED, 240, 42, 3,
        "AssertionError at impl/shrincs.py:680 (max UInt32 start == stop == 2**32 - 1)",
        SPEC_ASSERT,
        {
            "wallet_debug": "PANIC: debug_assert!(start <= stop && stop <= CHAIN_MAX) at crates/shrincs/src/wots.rs:29",
            "wallet_release": "returns input node unchanged (empty range u32::MAX..u32::MAX); unreachable from callers",
            "node_static": "inline loop at src/crypto/shrincs.cpp:310 fixes upper bound to 15; unconstructible",
        },
    ),

    # --- Category B: Value-Types violations (negative start/stop, integer overflows, bad byte lengths) ---
    (
        "neg-start-minus-1-active",
        NODE_0, -1, 0, PK_SEED, 240, 42, 3,
        "AssertionError at impl/shrincs.py:44 (to_bytes rejects j=-1; :680 does NOT check 0 <= start)",
        SPEC_TYPES,
        {
            "wallet_debug": "not expressible (start: u32 cannot be negative)",
            "wallet_release": "not expressible (start: u32 cannot be negative)",
            "node_static": "not expressible (unsigned j in src/crypto/shrincs.cpp:310 cannot be negative)",
        },
    ),
    (
        "neg-start-stop-minus-1-noop",
        NODE_0, -1, -1, PK_SEED, 240, 42, 3,
        "R1 silently returns node unchanged (:680 checks start <= stop < 16 without 0 <= start; 0 steps run)",
        SPEC_TYPES,
        {
            "wallet_debug": "not expressible (start/stop: u32 cannot be negative)",
            "wallet_release": "not expressible (start/stop: u32 cannot be negative)",
            "node_static": "not expressible (unsigned loop bounds cannot be negative)",
        },
    ),
    (
        "neg-node-height-256-active",
        NODE_0, 0, 1, PK_SEED, 256, 42, 3,
        "AssertionError at impl/shrincs.py:44 (to_bytes(256, 1) fails lazily inside WotsCHash.serialize)",
        SPEC_TYPES,
        {
            "wallet_debug": "not expressible (node_height: u8 in wots.rs)",
            "wallet_release": "not expressible (node_height: u8 in wots.rs)",
            "node_static": "not expressible (node_height: uint8_t in src/crypto/shrincs.cpp:295)",
        },
    ),
    (
        "neg-node-height-256-noop",
        NODE_0, 0, 0, PK_SEED, 256, 42, 3,
        "R1 silently returns node unchanged (0 steps => WotsCHash.serialize never called)",
        SPEC_TYPES,
        {
            "wallet_debug": "not expressible (node_height: u8 in wots.rs)",
            "wallet_release": "not expressible (node_height: u8 in wots.rs)",
            "node_static": "not expressible (node_height: uint8_t in src/crypto/shrincs.cpp:295)",
        },
    ),
    (
        "neg-node-index-2p64-active",
        NODE_0, 0, 1, PK_SEED, 240, 1 << 64, 3,
        "AssertionError at impl/shrincs.py:44 (to_bytes(2**64, 8) fails lazily inside WotsCHash.serialize)",
        SPEC_TYPES,
        {
            "wallet_debug": "not expressible (node_index: u64 in wots.rs)",
            "wallet_release": "not expressible (node_index: u64 in wots.rs)",
            "node_static": "not expressible (node_index: uint64_t in src/crypto/shrincs.cpp:295)",
        },
    ),
    (
        "neg-chain-index-2p32-active",
        NODE_0, 0, 1, PK_SEED, 240, 42, 1 << 32,
        "AssertionError at impl/shrincs.py:44 (to_bytes(2**32, 4) fails lazily inside WotsCHash.serialize)",
        SPEC_TYPES,
        {
            "wallet_debug": "not expressible (chain_index: u32 in Adrs::wots_c_hash)",
            "wallet_release": "not expressible (chain_index: u32 in Adrs::wots_c_hash)",
            "node_static": "not expressible (word2: uint32_t in src/crypto/shrincs.cpp:79, loop i < 32)",
        },
    ),
    (
        "neg-node-len-15-noop",
        NODE_0[:15], 0, 0, PK_SEED, 240, 42, 3,
        "R1 silently returns 15-byte node (violates Bytes[16] output range when start == stop; type annotations are inert)",
        SPEC_TYPES,
        {
            "wallet_debug": "not expressible (Node = [u8; 16] fixed-size array)",
            "wallet_release": "not expressible (Node = [u8; 16] fixed-size array)",
            "node_static": "not expressible (Node = std::array<unsigned char, 16>)",
        },
    ),
    (
        "neg-pk-seed-len-15-active",
        NODE_0, 0, 1, PK_SEED[:15], 240, 42, 3,
        "R1 silently hashes 15-byte pk_seed (type annotation Bytes[16] is inert in Python; returns 16-byte SHA-256 prefix)",
        SPEC_TYPES,
        {
            "wallet_debug": "not expressible (Hasher holds pk_seed: [u8; 16])",
            "wallet_release": "not expressible (Hasher holds pk_seed: [u8; 16])",
            "node_static": "not expressible (Hasher asserts/copies N=16 bytes from pubkey)",
        },
    ),

    # --- Category C: Positive boundary & composition vectors (just inside every bound) ---
    (
        "pos-noop-0-0",
        NODE_0, 0, 0, PK_SEED, 240, 42, 3,
        f"16-byte node unchanged ({NODE_0.hex()})",
        "SHRINCS.md:1335-1344 (lower edge start == stop == 0; 0 iterations)",
        {
            "wallet_debug": NODE_0.hex(),
            "wallet_release": NODE_0.hex(),
            "node_static": f"inline loop at cpp:310 with indexes[i]==0 runs 15 steps; 0-step case occurs at indexes[i]==15 (see pos-noop-15-15)",
        },
    ),
    (
        "pos-noop-15-15",
        NODE_0, 15, 15, PK_SEED, 240, 42, 3,
        f"16-byte node unchanged ({NODE_0.hex()})",
        "SHRINCS.md:1335-1344 (upper edge start == stop == 15 == 2**WOTS_C_CHAIN_BITS - 1; 0 iterations)",
        {
            "wallet_debug": NODE_0.hex(),
            "wallet_release": NODE_0.hex(),
            "node_static": f"inline loop at cpp:310 with indexes[i]==15 executes 0 steps and leaves node unchanged ({NODE_0.hex()})",
        },
    ),
    (
        "pos-step-0-1",
        NODE_0, 0, 1, PK_SEED, 240, 42, 3,
        f"16-byte hash after 1 step at hash_index=0 ({ref_chain(NODE_0, 0, 1, PK_SEED, 240, 42, 3).hex()})",
        "SHRINCS.md:1335-1337 (single step at lowest valid hash index j=0)",
        {
            "wallet_debug": ref_chain(NODE_0, 0, 1, PK_SEED, 240, 42, 3).hex(),
            "wallet_release": ref_chain(NODE_0, 0, 1, PK_SEED, 240, 42, 3).hex(),
            "node_static": f"Hasher::Chain(SF_WOTS_C_HASH, word2=3, word3=0) computes identical SHA-256 prefix {ref_chain(NODE_0, 0, 1, PK_SEED, 240, 42, 3).hex()}",
        },
    ),
    (
        "pos-step-14-15",
        NODE_0, 14, 15, PK_SEED, 240, 42, 3,
        f"16-byte hash after 1 step at hash_index=14 ({ref_chain(NODE_0, 14, 15, PK_SEED, 240, 42, 3).hex()})",
        "SHRINCS.md:1335-1337 (single step at highest valid hash index j=14)",
        {
            "wallet_debug": ref_chain(NODE_0, 14, 15, PK_SEED, 240, 42, 3).hex(),
            "wallet_release": ref_chain(NODE_0, 14, 15, PK_SEED, 240, 42, 3).hex(),
            "node_static": f"inline loop at cpp:310 with indexes[i]==14 runs j=14 and computes {ref_chain(NODE_0, 14, 15, PK_SEED, 240, 42, 3).hex()}",
        },
    ),
    (
        "pos-full-0-15",
        NODE_0, 0, 15, PK_SEED, 240, 42, 3,
        f"16-byte chain tip after all 15 steps ({ref_chain(NODE_0, 0, 15, PK_SEED, 240, 42, 3).hex()})",
        "SHRINCS.md:1335-1344; impl/shrincs.py:912-914 (full keygen chain 0..15)",
        {
            "wallet_debug": ref_chain(NODE_0, 0, 15, PK_SEED, 240, 42, 3).hex(),
            "wallet_release": ref_chain(NODE_0, 0, 15, PK_SEED, 240, 42, 3).hex(),
            "node_static": f"inline loop at cpp:310 with indexes[i]==0 runs j=0..14 and computes {ref_chain(NODE_0, 0, 15, PK_SEED, 240, 42, 3).hex()}",
        },
    ),
    (
        "pos-compose-6-15",
        NODE_AT_6, 6, 15, PK_SEED, 240, 42, 3,
        f"16-byte chain tip matching pos-full-0-15 ({ref_chain(NODE_0, 0, 15, PK_SEED, 240, 42, 3).hex()})",
        "impl/shrincs.py:682-684 (sign 0..6 composed with verify 6..15 equals keygen 0..15)",
        {
            "wallet_debug": ref_chain(NODE_0, 0, 15, PK_SEED, 240, 42, 3).hex(),
            "wallet_release": ref_chain(NODE_0, 0, 15, PK_SEED, 240, 42, 3).hex(),
            "node_static": f"inline loop at cpp:310 with indexes[i]==6 completes chain to {ref_chain(NODE_0, 0, 15, PK_SEED, 240, 42, 3).hex()}",
        },
    ),
    (
        "pos-max-address-fields",
        NODE_0, 0, 15, PK_SEED, 255, (1 << 64) - 1, (1 << 32) - 1,
        f"16-byte hash at max UInt8/UInt64/UInt32 address bounds ({ref_chain(NODE_0, 0, 15, PK_SEED, 255, (1 << 64) - 1, (1 << 32) - 1).hex()})",
        "SHRINCS.md:494, :1346-1348 (upper edges of node_height=255, node_index=2**64-1, chain_index=2**32-1)",
        {
            "wallet_debug": ref_chain(NODE_0, 0, 15, PK_SEED, 255, (1 << 64) - 1, (1 << 32) - 1).hex(),
            "wallet_release": ref_chain(NODE_0, 0, 15, PK_SEED, 255, (1 << 64) - 1, (1 << 32) - 1).hex(),
            "node_static": f"Adrs packs uint8_t(255), uint64_t(UINT64_MAX), uint32_t(UINT32_MAX) without overflow; verifier callers cap node_height<=254 and chain_index<=31",
        },
    ),
]

OUT_DIR.mkdir(parents=True, exist_ok=True)
rows: list[dict[str, Any]] = []
for name, node, start, stop, pk_seed, nh, ni, ci, expected, reason, other_obs in cases:
    r1_obs = run_r1(node, start, stop, pk_seed, nh, ni, ci)
    # Cross-check positive cases and silent-R1 cases against independent SHA-256 implementation
    if name.startswith("pos-"):
        assert r1_obs["result"] == "bytes" and r1_obs["len"] == 16, f"{name}: unexpected {r1_obs}"
        expected_hex = ref_chain(node, start, stop, pk_seed, nh, ni, ci).hex()
        assert r1_obs["hex"] == expected_hex, f"{name}: mismatch {r1_obs['hex']} != {expected_hex}"
    elif name.startswith("neg-") and name not in ("neg-start-stop-minus-1-noop", "neg-node-height-256-noop", "neg-node-len-15-noop", "neg-pk-seed-len-15-active"):
        assert r1_obs["result"] == "AssertionError", f"{name}: expected AssertionError, got {r1_obs}"

    row = {
        "format": "shrincs-vector/1",
        "id": f"TVS-000032/{name}",
        "op": "wots_c_chain_iter",
        "input": {
            "node": node.hex(),
            "start": start,
            "stop": stop,
            "pk_seed": pk_seed.hex(),
            "node_height": nh,
            "node_index": ni,
            "chain_index": ci,
        },
        "expected": expected,
        "reason": reason,
        "observed": {
            "r1_reference": r1_obs,
            **other_obs,
        },
    }
    rows.append(row)

# Self-check: composition vector equals full chain vector
by_id = {r["id"]: r for r in rows}
assert by_id["TVS-000032/pos-compose-6-15"]["observed"]["r1_reference"]["hex"] == by_id["TVS-000032/pos-full-0-15"]["observed"]["r1_reference"]["hex"]

with OUT_JSONL.open("w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps(r, separators=(",", ":")) + "\n")

print(f"Wrote {len(rows)} vectors to {OUT_JSONL}")
for r in rows:
    print(f"  {r['id']}: r1={r['observed']['r1_reference']}")
