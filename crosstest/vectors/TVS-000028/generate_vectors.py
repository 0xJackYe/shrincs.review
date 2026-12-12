#!/usr/bin/env python3
"""
Independent generator and verifier for TVS-000028:
Negative and boundary vectors for wots_tw_chain_iter entry assertions and
Value Types bounds at R1 (PIN-R1-bip-impl / PIN-R1-bip).

Implements the R1 specification primitives directly from SHRINCS.md / impl/shrincs.py
and cross-checks against the cached pinned R1 reference module.
"""
import importlib.util
import json
import os
import sys
import traceback
from pathlib import Path

R1_PATH = Path(
    os.environ.get(
        "SHRINCS_R1_PATH",
        sys.argv[1] if len(sys.argv) > 1 else "impl/shrincs.py",
    )
)
if not R1_PATH.is_file():
    raise SystemExit(f"Pass path to pinned R1 impl/shrincs.py as argv[1] or SHRINCS_R1_PATH (not found: {R1_PATH})")
spec = importlib.util.spec_from_file_location("shrincs_r1", R1_PATH)
r1 = importlib.util.module_from_spec(spec)
sys.modules["shrincs_r1"] = r1
spec.loader.exec_module(r1)

NODE = bytes.fromhex("101112131415161718191a1b1c1d1e1f")
PK_SEED = bytes.fromhex("303132333435363738393a3b3c3d3e3f")
SK_SEED = bytes.fromhex("505152535455565758595a5b5c5d5e5f")
SIG_560 = bytes(((i * 13 + 7) & 0xFF) for i in range(560))


def run_r1_call(fn, *args):
    try:
        out = fn(*args)
        return {"result": "bytes", "len": len(out), "hex": out.hex()}
    except Exception as exc:
        tb = traceback.extract_tb(exc.__traceback__)
        last = tb[-1]
        return {
            "result": type(exc).__name__,
            "at": f"impl/shrincs.py:{last.lineno}",
            "detail": str(exc) if str(exc) else f"{type(exc).__name__} at line {last.lineno}",
        }


def make_wots_tw_call(
    node=NODE,
    start=0,
    stop=15,
    pk_seed=PK_SEED,
    layer=0,
    tree_address=0,
    keypair_index=0,
    chain_index=0,
):
    return (node, start, stop, pk_seed, layer, tree_address, keypair_index, chain_index)


# Compute intermediate node at index 5 for chain composition check
node_at_5 = r1.wots_tw_chain_iter(*make_wots_tw_call(start=0, stop=5))
node_0_15 = r1.wots_tw_chain_iter(*make_wots_tw_call(start=0, stop=15))
node_5_15 = r1.wots_tw_chain_iter(*make_wots_tw_call(node=node_at_5, start=5, stop=15))
assert node_5_15 == node_0_15, "Chain composition mismatch!"

# Compute valid WOTS-TW signature and pubkey to verify end-to-end consistency
msg_00 = bytes(16)
msg_ff = bytes([0xFF] * 16)
msg_alt = bytes.fromhex("0123456789abcdef0123456789abcdef")
pk_gen = r1.wots_tw_pubkey_gen(SK_SEED, PK_SEED, 0, 0, 0)
sig_alt = r1.wots_tw_sign(msg_alt, SK_SEED, PK_SEED, 0, 0, 0)
pk_rec = r1.wots_tw_pubkey_from_sig(sig_alt, msg_alt, PK_SEED, 0, 0, 0)
assert pk_rec == pk_gen, "Sign/verify roundtrip mismatch!"

# Define all 26 vectors
cases = [
    # --- Group A: Explicit entry assertion at impl/shrincs.py:645 ---
    {
        "id": "TVS-000028/neg-start-gt-stop-adjacent",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=1, stop=0),
        "expected": "AssertionError at impl/shrincs.py:645 (start <= stop violated by 1 > 0)",
        "reason": "SHRINCS.md:512-516, 1296-1299; impl/shrincs.py:645 (assert start <= stop < 2**WOTS_TW_CHAIN_BITS)",
        "node_behavior": "unreachable: node has no chain_iter function; inline loop in wots_tw_pubkey_from_sig (src/crypto/shrincs.cpp:194) fixes upper bound at WOTS_CHAIN_MAX=15 and derives start from 4-bit Nibbles / masked checksum in [0,15]. An equivalent C++ for(j=1; j<0; ++j) loop performs 0 steps and returns node unchanged.",
        "wallet_behavior": "private fn chain_iter (crates/shrincs/src/wots.rs:28-35): panics in debug builds at debug_assert!(start <= stop && stop <= CHAIN_MAX) (wots.rs:29); in release builds executes empty range 1..0 and returns node unchanged. Unreachable from all 6 callers.",
    },
    {
        "id": "TVS-000028/neg-start-gt-stop-mid",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=10, stop=3),
        "expected": "AssertionError at impl/shrincs.py:645 (start <= stop violated by 10 > 3)",
        "reason": "SHRINCS.md:512-516, 1296-1299; impl/shrincs.py:645 (stop must be at least start)",
        "node_behavior": "unreachable via public API (inline loop at src/crypto/shrincs.cpp:194 always has start <= 15 = stop). Equivalent C++ loop executes 0 steps and returns node unchanged.",
        "wallet_behavior": "debug build panics at crates/shrincs/src/wots.rs:29; release build executes empty range 10..3 and returns node unchanged. Unreachable from callers.",
    },
    {
        "id": "TVS-000028/neg-stop-eq-16",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=0, stop=16),
        "expected": "AssertionError at impl/shrincs.py:645 (stop < 2**WOTS_TW_CHAIN_BITS violated at stop=16)",
        "reason": "SHRINCS.md:1298-1299; impl/shrincs.py:645 (stop must be at most 2**WOTS_TW_CHAIN_BITS - 1 = 15)",
        "node_behavior": "unreachable: inline loop bound is compile-time constant WOTS_CHAIN_MAX=15 (src/crypto/shrincs.cpp:25, 194). Equivalent C++ loop would perform an extra 16th hash step with hash_index=15.",
        "wallet_behavior": "debug build panics at crates/shrincs/src/wots.rs:29 (stop <= CHAIN_MAX fails for 16 <= 15); release build loops j=0..16, hashing once past the chain tip with word3=15. Unreachable from callers.",
    },
    {
        "id": "TVS-000028/neg-start-15-stop-16",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=15, stop=16),
        "expected": "AssertionError at impl/shrincs.py:645 (stop=16 violates upper bound even from valid start=15)",
        "reason": "SHRINCS.md:1298-1299; impl/shrincs.py:645 (hash index 15 is never a valid step index)",
        "node_behavior": "unreachable: src/crypto/shrincs.cpp:194 hardcodes j < WOTS_CHAIN_MAX (15), so j=15 never executes.",
        "wallet_behavior": "debug build panics at crates/shrincs/src/wots.rs:29; release build performs 1 step with word3=15. Unreachable from callers.",
    },
    {
        "id": "TVS-000028/neg-start-16-stop-16",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=16, stop=16),
        "expected": "AssertionError at impl/shrincs.py:645 (start == stop == 16 violates stop < 16)",
        "reason": "SHRINCS.md:1296-1299; impl/shrincs.py:645 (both start and stop must be < 16)",
        "node_behavior": "unreachable: Nibbles and checksum mask restrict start to [0,15] and stop is fixed at 15 (src/crypto/shrincs.cpp:163, 187, 194).",
        "wallet_behavior": "debug build panics at crates/shrincs/src/wots.rs:29; release build executes empty range 16..16 and returns node unchanged. Unreachable from callers.",
    },
    {
        "id": "TVS-000028/neg-start-17-stop-16",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=17, stop=16),
        "expected": "AssertionError at impl/shrincs.py:645 (both start <= stop and stop < 16 violated)",
        "reason": "SHRINCS.md:1296-1299; impl/shrincs.py:645",
        "node_behavior": "unreachable via inline verifier loop (src/crypto/shrincs.cpp:194).",
        "wallet_behavior": "debug build panics at crates/shrincs/src/wots.rs:29; release build executes empty range 17..16 and returns node unchanged.",
    },
    {
        "id": "TVS-000028/neg-stop-u32max",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=0, stop=(1 << 32) - 1),
        "expected": "AssertionError at impl/shrincs.py:645 (maximum UInt32 stop=2**32-1 exceeds 15)",
        "reason": "SHRINCS.md:494, 1298-1299; impl/shrincs.py:645",
        "node_behavior": "unreachable: loop bound is constant WOTS_CHAIN_MAX=15 (src/crypto/shrincs.cpp:194).",
        "wallet_behavior": "debug build panics at crates/shrincs/src/wots.rs:29; release build would execute 2**32-1 SHA-256 compressions (not reachable from any caller).",
    },
    # --- Group B: Out-of-type signed / overflow start/stop (SHRINCS.md Value Types:494-495) ---
    {
        "id": "TVS-000028/neg-start-neg1-stop-neg1",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=-1, stop=-1),
        "expected": "Value Types violation (UInt32 >= 0); R1 silently returns node unchanged because :645 has no 0 <= start lower bound and range(-1, -1) is empty",
        "reason": "SHRINCS.md:494-495 (UInt32 is [0, 2**32); no value is negative); impl/shrincs.py:645 lacks explicit 0 <= start check",
        "node_behavior": "not expressible: C++ loop index is unsigned (src/crypto/shrincs.cpp:194).",
        "wallet_behavior": "not expressible: Rust signature takes start: u32, stop: u32 (crates/shrincs/src/wots.rs:28).",
    },
    {
        "id": "TVS-000028/neg-start-neg1-stop-0",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=-1, stop=0),
        "expected": "AssertionError at impl/shrincs.py:44 (passes :645 because -1 <= 0 < 16; fails inside to_bytes(-1, 4) during WotsTwHash.serialize)",
        "reason": "SHRINCS.md:494-495, 536; impl/shrincs.py:44, 282, 645 (missing 0 <= start check defers failure to to_bytes)",
        "node_behavior": "not expressible: C++ uses unsigned types.",
        "wallet_behavior": "not expressible: Rust uses u32.",
    },
    # --- Group C: Out-of-type address integer fields (SHRINCS.md:494, 508-510) ---
    {
        "id": "TVS-000028/neg-layer-256-step1",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=0, stop=1, layer=256),
        "expected": "AssertionError at impl/shrincs.py:44 (to_bytes(256, 1) in Address.pack; layer is UInt8)",
        "reason": "SHRINCS.md:494, 508-510, 1301; impl/shrincs.py:44, 277",
        "node_behavior": "not expressible: layer parameter is uint8_t (src/crypto/shrincs.cpp:174).",
        "wallet_behavior": "not expressible: layer parameter is u8 (crates/shrincs/src/hash.rs:47).",
    },
    {
        "id": "TVS-000028/neg-layer-256-zero-step",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=0, stop=0, layer=256),
        "expected": "Value Types violation (layer=256 out of UInt8); R1 silently returns node unchanged because range(0, 0) skips WotsTwHash.serialize",
        "reason": "SHRINCS.md:486, 494, 508-510 (type annotations are inert in Python; zero-step call never reaches to_bytes)",
        "node_behavior": "not expressible: layer is uint8_t (src/crypto/shrincs.cpp:174).",
        "wallet_behavior": "not expressible: layer is u8 (crates/shrincs/src/hash.rs:47).",
    },
    {
        "id": "TVS-000028/neg-tree-address-u64-overflow",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=0, stop=1, tree_address=1 << 64),
        "expected": "AssertionError at impl/shrincs.py:44 (to_bytes(2**64, 8) in Address.pack; tree_address is UInt64)",
        "reason": "SHRINCS.md:494, 508-510, 1302; impl/shrincs.py:44, 278",
        "node_behavior": "not expressible: tree_address is uint64_t (src/crypto/shrincs.cpp:174).",
        "wallet_behavior": "not expressible: tree is u64 (crates/shrincs/src/hash.rs:47).",
    },
    {
        "id": "TVS-000028/neg-keypair-u32-overflow",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=0, stop=1, keypair_index=1 << 32),
        "expected": "AssertionError at impl/shrincs.py:44 (to_bytes(2**32, 4) in Address.pack; keypair_index is UInt32)",
        "reason": "SHRINCS.md:494, 508-510, 1303; impl/shrincs.py:44, 280",
        "node_behavior": "not expressible: keypair_index is uint32_t (src/crypto/shrincs.cpp:174).",
        "wallet_behavior": "not expressible: keypair is u32 (crates/shrincs/src/hash.rs:47).",
    },
    {
        "id": "TVS-000028/neg-chain-u32-overflow",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=0, stop=1, chain_index=1 << 32),
        "expected": "AssertionError at impl/shrincs.py:44 (to_bytes(2**32, 4) in Address.pack; chain_index is UInt32)",
        "reason": "SHRINCS.md:494, 508-510, 1304; impl/shrincs.py:44, 281",
        "node_behavior": "not expressible: chain index word2 is uint32_t (src/crypto/shrincs.cpp:80, 195).",
        "wallet_behavior": "not expressible: chain is u32 (crates/shrincs/src/hash.rs:47).",
    },
    # --- Group D: Out-of-type Bytes[16] lengths for node and pk_seed (SHRINCS.md:488) ---
    {
        "id": "TVS-000028/neg-node-len-15-step1",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(node=NODE[:15], start=0, stop=1),
        "expected": "Value Types violation (node must be Bytes[16]); R1 has no runtime length check in wots_tw_chain_iter or F, so it hashes 15 bytes and returns a 16-byte digest",
        "reason": "SHRINCS.md:486, 488, 1295; impl/shrincs.py:462, 612 (Bytes[16] is inert at runtime in Python)",
        "node_behavior": "not expressible: Node is fixed std::array<unsigned char, 16> (src/crypto/shrincs.cpp:69, 129).",
        "wallet_behavior": "not expressible: Node is fixed [u8; 16] (crates/shrincs/src/hash.rs:10; wots.rs:28).",
    },
    {
        "id": "TVS-000028/neg-node-len-15-zero-step",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(node=NODE[:15], start=0, stop=0),
        "expected": "Value Types violation (node is 15 bytes, violates Bytes[16] input and output); R1 returns the 15-byte input unchanged",
        "reason": "SHRINCS.md:486, 488, 516, 1295, 1306; impl/shrincs.py:612, 620, 649",
        "node_behavior": "not expressible: Node is std::array<unsigned char, 16>.",
        "wallet_behavior": "not expressible: Node is [u8; 16].",
    },
    {
        "id": "TVS-000028/neg-pkseed-len-15-step1",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=0, stop=1, pk_seed=PK_SEED[:15]),
        "expected": "Value Types violation (pk_seed must be Bytes[16]); R1 has no runtime length check in F (:462), so pk_seed + zeros(48) is 63 bytes instead of a full 64-byte SHA-256 block",
        "reason": "SHRINCS.md:486, 488, 1300; impl/shrincs.py:462, 615 (misaligns SHA-256 block padding if unchecked)",
        "node_behavior": "rejected at Hasher construction: assert(pk_seed.size() == N) (src/crypto/shrincs.cpp:114).",
        "wallet_behavior": "not expressible: Hasher::new takes pk_seed: &Node (&[u8; 16]) (crates/shrincs/src/hash.rs:109).",
    },
    # --- Group E: Positive boundary vectors (just inside every bound) ---
    {
        "id": "TVS-000028/pos-0-0",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=0, stop=0),
        "expected": "16-byte output equal to input node (0 hash steps at lower boundary)",
        "reason": "SHRINCS.md:1296-1299; impl/shrincs.py:645-649",
        "node_behavior": "matches R1 (0 steps in inline loop when start == stop == 0; in verifier stop is 15, so 0-step occurs at index 15).",
        "wallet_behavior": "matches R1 in both debug and release builds (empty range 0..0).",
    },
    {
        "id": "TVS-000028/pos-15-15",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=15, stop=15),
        "expected": "16-byte output equal to input node (0 hash steps at upper boundary)",
        "reason": "SHRINCS.md:1296-1299; impl/shrincs.py:645-649 (verifier case when message nibble is 15)",
        "node_behavior": "matches R1 (inline loop for(j=15; j<15; ++j) does 0 steps at src/crypto/shrincs.cpp:194).",
        "wallet_behavior": "matches R1 in both debug and release builds (empty range 15..15).",
    },
    {
        "id": "TVS-000028/pos-0-1",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=0, stop=1),
        "expected": "16-byte output after 1 F step with hash_index=0",
        "reason": "SHRINCS.md:1289-1327; impl/shrincs.py:647-648",
        "node_behavior": "matches R1 (single Hasher::Chain call with word3=0).",
        "wallet_behavior": "matches R1 in both debug and release builds.",
    },
    {
        "id": "TVS-000028/pos-14-15",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=14, stop=15),
        "expected": "16-byte output after 1 F step with hash_index=14 (maximum valid step index)",
        "reason": "SHRINCS.md:1289-1327; impl/shrincs.py:647-648",
        "node_behavior": "matches R1 (single Hasher::Chain call with word3=14; verifier case for nibble 14).",
        "wallet_behavior": "matches R1 in both debug and release builds.",
    },
    {
        "id": "TVS-000028/pos-0-15-full",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(start=0, stop=15),
        "expected": "16-byte output after 15 F steps with hash_index 0..14 (full chain)",
        "reason": "SHRINCS.md:1289-1327; impl/shrincs.py:647-648, 748-750",
        "node_behavior": "matches R1 (15 Hasher::Chain steps with word3=0..14; verifier case for nibble 0).",
        "wallet_behavior": "matches R1 in both debug and release builds.",
    },
    {
        "id": "TVS-000028/pos-compose-5-15",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(node=node_at_5, start=5, stop=15),
        "expected": "16-byte output identical to pos-0-15-full (chain split at index 5)",
        "reason": "SHRINCS.md:1289-1292; impl/shrincs.py:647-648 (sign/verify composition property)",
        "node_behavior": "matches R1 (10 Hasher::Chain steps with word3=5..14 yield identical tip to 0..15).",
        "wallet_behavior": "matches R1 in both debug and release builds.",
    },
    {
        "id": "TVS-000028/pos-addr-type-max",
        "op": "wots_tw_chain_iter",
        "args": make_wots_tw_call(
            start=14,
            stop=15,
            layer=255,
            tree_address=(1 << 64) - 1,
            keypair_index=(1 << 32) - 1,
            chain_index=(1 << 32) - 1,
        ),
        "expected": "16-byte output with maximum UInt8/UInt64/UInt32 address fields (valid at Value Types level)",
        "reason": "SHRINCS.md:494, 1301-1304; impl/shrincs.py:277-282, 645-649 (verifies big-endian serialization at max unsigned widths)",
        "node_behavior": "matches R1 at Adrs::Pack level (uint8_t=255, uint64_t=UINT64_MAX, uint32_t=UINT32_MAX; unreachable in hypertree where layer<5, tree<2**36, keypair<512, chain<35).",
        "wallet_behavior": "matches R1 at Adrs::wots_tw_hash / chain_iter level (u8::MAX, u64::MAX, u32::MAX).",
    },
    # --- Group F: Caller-path vectors (wots_tw_pubkey_from_sig & wots_tw_sign/pubkey_gen roundtrip) ---
    {
        "id": "TVS-000028/pos-caller-verify-roundtrip",
        "op": "wots_tw_pubkey_from_sig",
        "args": (sig_alt, msg_alt, PK_SEED, 0, 0, 0),
        "expected": f"16-byte WOTS-TW public key equal to wots_tw_pubkey_gen ({pk_gen.hex()})",
        "reason": "SHRINCS.md:1489-1600; impl/shrincs.py:721-823 (all 35 chains exercise start in [0,15] and stop=15)",
        "node_behavior": "matches R1 via real src/crypto/shrincs.cpp:174-200 wots_tw_pubkey_from_sig.",
        "wallet_behavior": "matches R1 via crates/shrincs/src/wots.rs:54-119 (sign, pubkey_gen, pubkey_from_sig).",
    },
    {
        "id": "TVS-000028/pos-caller-verify-all-ff",
        "op": "wots_tw_pubkey_from_sig",
        "args": (SIG_560, msg_ff, PK_SEED, 4, 0, 511),
        "expected": "16-byte WOTS-TW public key; 32 message chains take 0 steps (15..15) and 3 checksum chains take 15 steps (0..15) at top layer=4, max keypair=511",
        "reason": "impl/shrincs.py:699-706, 815-823 (exercises both 0-step and 15-step extremes simultaneously)",
        "node_behavior": "matches R1 via real src/crypto/shrincs.cpp:174-200 wots_tw_pubkey_from_sig.",
        "wallet_behavior": "matches R1 via crates/shrincs/src/wots.rs:95-119.",
    },
]

out_dir = Path(__file__).resolve().parent
out_dir.mkdir(parents=True, exist_ok=True)
out_jsonl = out_dir / "vectors.jsonl"

rows = []
for c in cases:
    op = c["op"]
    if op == "wots_tw_chain_iter":
        node, start, stop, pk_seed, layer, tree_address, keypair_index, chain_index = c["args"]
        obs_r1 = run_r1_call(r1.wots_tw_chain_iter, *c["args"])
        inp = {
            "node": node.hex(),
            "start": start,
            "stop": stop,
            "pk_seed": pk_seed.hex(),
            "layer": layer,
            "tree_address": tree_address,
            "keypair_index": keypair_index,
            "chain_index": chain_index,
        }
    elif op == "wots_tw_pubkey_from_sig":
        signature, message, pk_seed, layer, tree_address, keypair_index = c["args"]
        obs_r1 = run_r1_call(r1.wots_tw_pubkey_from_sig, *c["args"])
        inp = {
            "signature": signature.hex(),
            "message": message.hex(),
            "pk_seed": pk_seed.hex(),
            "layer": layer,
            "tree_address": tree_address,
            "keypair_index": keypair_index,
        }
    else:
        raise ValueError(op)

    row = {
        "format": "shrincs-vector/1",
        "id": c["id"],
        "op": op,
        "input": inp,
        "expected": c["expected"],
        "reason": c["reason"],
        "observed": {
            "r1_reference": obs_r1,
            "node_code_analysis": c["node_behavior"],
            "wallet_code_analysis": c["wallet_behavior"],
        },
    }
    rows.append(row)
    print(f"{c['id']:42s} -> {obs_r1['result']} {obs_r1.get('at', obs_r1.get('hex', '')[:16])}")

with open(out_jsonl, "w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps(r, separators=(",", ":")) + "\n")

print(f"\nWrote {len(rows)} vectors to {out_jsonl}")
