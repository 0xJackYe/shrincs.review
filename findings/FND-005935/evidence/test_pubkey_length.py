# A valid signature must not verify under its public key with bytes appended or removed: shrincs_verify rejects
# any public key length other than 48 bytes, and no other test offers it a valid key of the wrong length.

import unittest

from impl.shrincs import FXMSS_SHAPE_UNBALANCED, Err, shrincs_keygen, shrincs_sign, shrincs_verify

SEED = bytes(range(48))
MESSAGE = b"pubkey length"


class PubkeyLengthTest(unittest.TestCase):
  def test_valid_key_with_appended_or_missing_bytes_is_rejected(self):
    keypair = shrincs_keygen(SEED, bytes([FXMSS_SHAPE_UNBALANCED, 2]))
    assert not isinstance(keypair, Err), keypair
    sk, pk = keypair
    self.assertEqual(len(pk), 48)
    for state_ctr in (0, None):
      sig = shrincs_sign(MESSAGE, b"", sk, state_ctr, None)
      assert not isinstance(sig, Err), sig
      self.assertTrue(shrincs_verify(MESSAGE, sig, b"", pk))
      for longer in (pk + b"\x00", pk + pk[:16], pk + bytes(100)):
        self.assertFalse(shrincs_verify(MESSAGE, sig, b"", longer), (state_ctr, len(longer)))
      self.assertFalse(shrincs_verify(MESSAGE, sig, b"", pk[:47]), state_ctr)


if __name__ == "__main__":
  unittest.main()
