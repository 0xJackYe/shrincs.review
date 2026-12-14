#!/usr/bin/env python3
"""The general stage-3 verifier on balanced depth-64 signatures whose leaf index has its top bit set.

Built like Stage3Stateful.test_balanced_depths_16_to_64: a real WOTS+C leaf, a made-up path, and as
sf_root the root they give. Run from gsr/ like test_verifiers.py.
"""
import unittest

import measure
import verifiers as v
from fixtures import digest
from verifiers import ref

FINAL = "Script evaluated without error but finished with a false/empty top stack element"


def deep_signature(depth: int, leaf: int):
    s, height = (min(depth, 64) + 7) // 8, ref.FXMSS_HEIGHT - depth
    sk_seed, pk_seed, sl_root, R = (digest("hi deep", depth, i)[:16] for i in range(4))
    auth = [digest("hi deep path", depth, k)[:16] for k in range(depth)]
    adrs = bytearray(22)
    adrs[0], adrs[1:9], adrs[10:12] = height, leaf.to_bytes(8, "big"), bytes([1, depth])
    node, level = ref.wots_c_pubkey_gen(sk_seed, pk_seed, bytearray(adrs)), bytearray(22)
    level[0], level[9] = height, ref.SF_FXMSS_TREE
    for k in range(depth):
        level[0] += 1
        level[1:9] = (leaf >> (k + 1)).to_bytes(8, "big")
        node = ref.H(pk_seed, level, auth[k] + node if leaf >> k & 1 else node + auth[k])
    pk, msg = pk_seed + sl_root + node, digest("hi deep m", depth)
    d = ref.H_msg_sf(R, pk_seed, node, adrs[:9] + bytes(13), bytes([0, len(v.CTX)]) + v.CTX + sl_root + msg)
    sig = bytes([height]) + R + leaf.to_bytes(s, "big") + ref.wots_c_sign(d, sk_seed, pk_seed, adrs) + b"".join(auth)
    return pk, msg, sig


class Stage3HighLeafIndex(unittest.TestCase):
    def test_depth_64_top_bit_set(self):
        for leaf in (2**63, 2**64 - 1, 2**63 + 0x5A5A):
            with self.subTest(leaf=hex(leaf)):
                pk, msg, sig = deep_signature(64, leaf)
                self.assertTrue(ref.shrincs_verify(msg, sig, v.CTX, pk))
                script = v.stage3(v.Key(pk[:16], pk[16:32], pk[32:48]), 64).assemble()
                self.assertIsNone(measure.evalscript(script, [sig, msg])["error"])
                bad = measure.corrupt(sig, len(sig) - 1)
                self.assertRegex(measure.evalscript(script, [bad, msg])["error"] or "accepted", f"^{FINAL}$")


if __name__ == "__main__":
    unittest.main()
