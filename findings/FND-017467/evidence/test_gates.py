"""Inputs that only the WOTS+C sum conjunct or the leaf-index range conjunct of verify_shrincs refuses.

Run like tests/test_chialisp_compat.py (brun on PATH, build/verify.rue.hex built). Signatures come
from the repository's pinned reference, reference/shrincs.py (SHRINCS BIP revision a5891ec5).
"""
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_chialisp_compat import ShrincsTests  # noqa: E402

REF = Path(__file__).resolve().parent.parent / 'reference' / 'shrincs.py'
spec = importlib.util.spec_from_file_location('shrincs_reference', REF)
s = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = s
spec.loader.exec_module(s)

SEED = bytes(range(48))
MESSAGE = s.sha256(b'rue-shrincs gate test')


class GateTests(ShrincsTests):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.sk, cls.pk = s.shrincs_keygen(SEED, bytes([1, 3]))

    def test_constant_sum(self):
        # Chains consistent with the key, at a counter whose digits sum to 241: WOTS+C's only checksum.
        sig = s.shrincs_sign(MESSAGE, b'', self.sk, 2, None)
        self.verify(self.pk, MESSAGE, sig, True)
        with patch.object(s, 'WOTS_C_CONSTANT_SUM', 241):
            forged = s.shrincs_sign(MESSAGE, b'', self.sk, 2, None)
        self.assertNotEqual(forged, sig)
        self.assertFalse(s.shrincs_verify(MESSAGE, forged, b'', self.pk))
        self.verify(self.pk, MESSAGE, forged, False)

    def test_leaf_index_range(self):
        # A depth-3 leaf whose index has a bit above the depth, under the key its path gives
        # (built like scripts/generate_vectors.py's sparse trees).
        depth, height = 3, 252
        sk_seed, sk_prf, pk_seed = SEED[:16], SEED[16:32], SEED[32:]
        sl_root = s.sha256(b'gate stateless root')[:16]
        for index in (5, 8, 13):  # in range, then 2^3 and 8 + 5
            auth = [s.sha256(bytes([i]))[:16] for i in range(depth)]
            root = s.wots_c_pubkey_gen(sk_seed, pk_seed, height, index, True, depth)
            for k, sibling in enumerate(auth):
                children = sibling + root if (index >> k) & 1 else root + sibling
                root = s.H(pk_seed, s.FxmssTree(height + k + 1, index >> (k + 1)), children)
            pk = pk_seed + sl_root + root
            bound = b'\x00\x00' + sl_root + MESSAGE
            r = s.PRF_msg_sf(sk_prf, pk_seed, height, index, bound)
            digest = s.H_msg_sf(r, pk_seed, root, height, index, bound)
            wots = s.wots_c_sign(digest, sk_seed, pk_seed, height, index, True, depth)
            sig = bytes([height]) + r + index.to_bytes(1, 'big') + wots + b''.join(auth)
            with self.subTest(index=index):
                self.verify(pk, MESSAGE, sig, index < 2 ** depth)


for name in [n for n in dir(ShrincsTests) if n.startswith('test_')]:
    if name not in vars(GateTests):
        setattr(GateTests, name, None)
del ShrincsTests

if __name__ == '__main__':
    unittest.main()
