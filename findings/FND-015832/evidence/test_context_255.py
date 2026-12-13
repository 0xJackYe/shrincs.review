# The longest valid context, exactly 255 bytes, on both signing paths, and the
# shortest refused one.

import unittest

from impl.shrincs import (
  ContextTooLong, Err, FXMSS_SHAPE_BALANCED, shrincs_keygen,
  shrincs_sign, shrincs_verify,
)

SEED = bytes(range(48))
MESSAGE = b"boundary"


class TestContextLength(unittest.TestCase):
  @classmethod
  def setUpClass(cls):
    keypair = shrincs_keygen(SEED, bytes([FXMSS_SHAPE_BALANCED, 2]))
    assert not isinstance(keypair, Err), keypair
    cls.sk, cls.pk = keypair

  def test_255_byte_context_signs_and_verifies(self):
    ctx = bytes(range(255))
    for state_ctr in (0, None):
      with self.subTest(state_ctr=state_ctr):
        sig = shrincs_sign(MESSAGE, ctx, self.sk, state_ctr, None)
        self.assertNotIsInstance(sig, Err)
        self.assertTrue(shrincs_verify(MESSAGE, sig, ctx, self.pk))
        self.assertFalse(shrincs_verify(MESSAGE, sig, ctx[:-1], self.pk))

  def test_256_byte_context_is_refused(self):
    ctx = bytes(256)
    self.assertEqual(shrincs_sign(MESSAGE, ctx, self.sk, 0, None), Err(ContextTooLong()))
    sig = shrincs_sign(MESSAGE, ctx[:255], self.sk, 0, None)
    self.assertFalse(shrincs_verify(MESSAGE, sig, ctx, self.pk))


if __name__ == "__main__":
  unittest.main()
