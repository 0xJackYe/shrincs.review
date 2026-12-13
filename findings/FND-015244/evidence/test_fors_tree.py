# Checks the FORS tree code against itself from two independent directions.
# slh_dsa_sign computes the FORS public key with fors_pubkey_from_sig on its
# own signature, so a change in fors_node or fors_pubkey_from_sig alters signer
# and verifier together and every sign/verify round trip still passes.

import unittest

from impl.shrincs import (
  F, FORS_DIGEST_SIZE, ForsRoots, ForsTree, H, SPHX_FORS_COUNT, SPHX_FORS_HEIGHT, T_k,
  concat, fors_node, fors_pubkey_from_sig, fors_sign, fors_sk_gen, sha256,
)

SK_SEED = bytes(range(16))
PK_SEED = bytes(range(16, 32))
LAYER, TREE, KEYPAIR = 0, 5, 7
DIGEST = bytes(range(100, 100 + FORS_DIGEST_SIZE))
FORS_PK = "a812f51ac3911e7325566c25a0291646"


class TestForsTree(unittest.TestCase):
  def test_height_one_node_by_hand(self):
    for idx in (0, 1, 2**SPHX_FORS_HEIGHT // 2 + 3):
      leaves = []
      for c in (2 * idx, 2 * idx + 1):
        sk = fors_sk_gen(SK_SEED, PK_SEED, LAYER, TREE, KEYPAIR, c)
        leaves.append(F(PK_SEED, ForsTree(LAYER, TREE, KEYPAIR, 0, c), sk))
      want = H(PK_SEED, ForsTree(LAYER, TREE, KEYPAIR, 1, idx), leaves[0] + leaves[1])
      self.assertEqual(fors_node(SK_SEED, idx, 1, PK_SEED, LAYER, TREE, KEYPAIR), want)

  def test_roots_from_signature_match_tree_roots(self):
    sig = fors_sign(DIGEST, SK_SEED, PK_SEED, LAYER, TREE, KEYPAIR)
    roots = [fors_node(SK_SEED, i, SPHX_FORS_HEIGHT, PK_SEED, LAYER, TREE, KEYPAIR)
             for i in range(SPHX_FORS_COUNT)]
    want = T_k(PK_SEED, ForsRoots(LAYER, TREE, KEYPAIR), concat(roots))
    got = fors_pubkey_from_sig(sig, DIGEST, PK_SEED, LAYER, TREE, KEYPAIR)
    self.assertEqual(got, want)
    self.assertEqual(got.hex(), FORS_PK)


if __name__ == "__main__":
  unittest.main()
