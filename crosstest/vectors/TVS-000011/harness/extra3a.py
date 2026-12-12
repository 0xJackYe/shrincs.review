"""Module 3a, one-off (comparison stage): reference_unchecked for 441-ti-u64max, which gen3a.py does not compute.

It calls R1's own S.xmss_sign and S.xmss_pubkey_from_sig unchanged; only hypertree_sign's loop (:1156-1164) is copied,
without its entry assertions :1153-1154. With tree_index 2**64 - 1 and leaf_index 0 every inner call meets its own
assertions (:1071, :1110: leaf 0, then (2**64 - 1) % 512 = 511), so nothing else is bypassed.
Self-check: the result verifies (the same loop for :1195-1201, unchecked) under the root of layer 4, tree
(2**64 - 1) >> 36, computed with R1's xmss_node, and not under sl_root (meta row).
Run from ref/: python3 -I extra3a.py. Output: JSON lines on stdout.
"""
import json, sys, time
sys.path.insert(0, "impl")
import shrincs as S

assert sys.flags.optimize == 0, "assertions must be on"
MSG = bytes.fromhex("a0a1a2a3a4a5a6a7a8a9aaabacadae00")
SK = bytes(range(16))
PK = bytes(range(0x20, 0x30))
SL = bytes.fromhex("017bd5a63a0ec4689a6e7ab02a58182b")
TI, LI = 2**64 - 1, 0
t0 = time.time()

def ht_sign_unchecked(message, sk_seed, pk_seed, tree_index, leaf_index):   # :1156-1164 without :1153-1154
    sig = [b""] * S.SPHX_LAYER_COUNT
    for j in range(S.SPHX_LAYER_COUNT):
        layer_sig = S.xmss_sign(message, sk_seed, leaf_index, pk_seed, j, tree_index)
        message = S.xmss_pubkey_from_sig(leaf_index, layer_sig, message, pk_seed, j, tree_index)
        leaf_index = tree_index % (2**S.SPHX_XMSS_HEIGHT)
        tree_index >>= S.SPHX_XMSS_HEIGHT
        sig[j] = layer_sig
    return S.concat(sig)

def ht_verify_unchecked(message, signature, pk_seed, tree_index, leaf_index, root):   # :1195-1201 without :1192-1193
    for j in range(S.SPHX_LAYER_COUNT):
        layer_sig = signature[j * S.SPHX_XMSS_SIGNATURE_SIZE : (j + 1) * S.SPHX_XMSS_SIGNATURE_SIZE]
        message = S.xmss_pubkey_from_sig(leaf_index, layer_sig, message, pk_seed, j, tree_index)
        leaf_index = tree_index % (2**S.SPHX_XMSS_HEIGHT)
        tree_index >>= S.SPHX_XMSS_HEIGHT
    return message == root

sig = ht_sign_unchecked(MSG, SK, PK, TI, LI)
print(json.dumps({"id": "441-ti-u64max", "reference_unchecked": {"result": "bytes", "len": len(sig), "hex": sig.hex()}}))
top_tree = TI >> (S.SPHX_XMSS_HEIGHT * (S.SPHX_LAYER_COUNT - 1))
top_root = S.xmss_node(SK, 0, S.SPHX_XMSS_HEIGHT, PK, S.SPHX_LAYER_COUNT - 1, top_tree)
print(json.dumps({"check": "verifies-under-layer4-tree-root", "layer4_tree": top_tree, "root": top_root.hex(),
                  "result": ht_verify_unchecked(MSG, sig, PK, TI, LI, top_root)}))
print(json.dumps({"check": "does-not-verify-under-sl_root", "result": not ht_verify_unchecked(MSG, sig, PK, TI, LI, SL)}))
try:
    S.hypertree_sign(MSG, SK, PK, TI, LI)
    print(json.dumps({"check": "R1-asserts-at-1153", "result": False}))
except AssertionError as e:
    import traceback
    print(json.dumps({"check": "R1-asserts-at-1153", "result": traceback.extract_tb(e.__traceback__)[-1].lineno == 1153}))
print(json.dumps({"seconds": round(time.time() - t0, 1)}))
