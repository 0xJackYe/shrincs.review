# Pins the WOTS+C constant sum and the exact accept/reject rule of
# wots_c_map_digest, the WOTS-TW checksum digits, and one stateful and one
# stateless signature by hash.

import unittest

from impl.shrincs import (
  Err, FXMSS_SHAPE_UNBALANCED, H_grind, WOTS_C_CHAIN_BITS, WOTS_C_CHAIN_COUNT,
  WOTS_C_CONSTANT_SUM, WotsCGrind, base_2b, sha256, shrincs_keygen, shrincs_sign,
  shrincs_verify, wots_c_map_digest, wots_tw_message_to_indexes,
)

PK_SEED = bytes(range(16))
DIGEST = bytes(range(32, 64))
SEED1 = bytes.fromhex(
  "ef862b9fa7e16b7e3b8ec18c1a8ce841"
  "00c61a8671657bf28c6588d33122c62e"
  "fa26824bc71423763fd09a9efbc5ba1a"
)
SL_SIG_SHA256 = "91bb2a01b4a67e84bee4509d62759f17e8d4bf3e833bc42e8d8b66a275768bb2"
SIG_SHA256 = "296bfb0247ca6ff609202baf5286506dd080d0bac6afb4bca76bd1e41d8c9a90"


class TestWotsCConstantSum(unittest.TestCase):
  def test_constant_sum_matches_spec_table(self):
    # SHRINCS.md parameter table: WOTS_C_CONSTANT_SUM = 240.
    self.assertEqual(WOTS_C_CONSTANT_SUM, 240)

  def test_map_digest_accepts_exactly_sum_240(self):
    accepted = rejected = 0
    for counter in range(512):
      adrs = WotsCGrind(3, 5)
      idx = base_2b(H_grind(PK_SEED, adrs, DIGEST, counter), WOTS_C_CHAIN_BITS, WOTS_C_CHAIN_COUNT)
      got = wots_c_map_digest(PK_SEED, DIGEST, 3, 5, counter)
      if sum(idx) == 240:
        self.assertEqual(got, idx)
        accepted += 1
      else:
        self.assertIsNone(got)
        rejected += 1
    self.assertGreater(accepted, 0)
    self.assertGreater(rejected, 0)

  def test_stateful_signature_bytes(self):
    keypair = shrincs_keygen(SEED1, bytes([FXMSS_SHAPE_UNBALANCED, 3]))
    assert not isinstance(keypair, Err), keypair
    sk, pk = keypair
    sig = shrincs_sign(b"foobar!", b"", sk, 1, None)
    assert not isinstance(sig, Err), sig
    self.assertTrue(shrincs_verify(b"foobar!", sig, b"", pk))
    self.assertEqual(sha256(sig).hex(), SIG_SHA256)

  def test_stateless_signature_bytes(self):
    keypair = shrincs_keygen(SEED1, bytes([FXMSS_SHAPE_UNBALANCED, 3]))
    assert not isinstance(keypair, Err), keypair
    sk, pk = keypair
    sig = shrincs_sign(b"foobar!", b"", sk, None, None)
    assert not isinstance(sig, Err), sig
    self.assertTrue(shrincs_verify(b"foobar!", sig, b"", pk))
    self.assertEqual(sha256(sig).hex(), SL_SIG_SHA256)


class TestWotsTwChecksum(unittest.TestCase):
  def test_checksum_digits(self):
    # 32 message digits of 15 give checksum 0; of 0 give 32 * 15 = 480 = 0x1e0.
    self.assertEqual(wots_tw_message_to_indexes(bytes(16))[32:], [1, 14, 0])
    self.assertEqual(wots_tw_message_to_indexes(b"\xff" * 16)[32:], [0, 0, 0])
    self.assertEqual(wots_tw_message_to_indexes(b"\x0f" * 16)[32:], [0, 15, 0])


if __name__ == "__main__":
  unittest.main()
