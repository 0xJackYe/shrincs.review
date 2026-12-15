# Experiment: does the pinned Python reference verifier (PIN-R1-bip-impl,
# SHRINCS/shrincs-bip commit 4a01ad55578d83931ffa4b29f6a8931691725a12,
# impl/shrincs.py blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b) reject a
# wrong-length stateless signature before performing any SHA-256?
#
# Method: replace hashlib.sha256 with a counting wrapper BEFORE importing
# the module, then call slh_dsa_verify (impl/shrincs.py:1643, exact-length
# guard :1671-1672, first hashing call :1678). Save the pinned file in the
# same directory as shrincs_ref.py and run: python3 reference_prehash.py
import hashlib
import os
import random
import sys

calls = {"sha256": 0}
_real_sha256 = hashlib.sha256


def counting_sha256(*args, **kwargs):
    calls["sha256"] += 1
    return _real_sha256(*args, **kwargs)


hashlib.sha256 = counting_sha256

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shrincs_ref as ref  # noqa: E402  (the pinned module under test)

pk_seed = bytes(range(16))
sl_root = bytes(range(16, 32))
message = b"experiment message"

# A: wrong length (empty body) -> claim: rejected, 0 SHA-256 calls
calls["sha256"] = 0
res_a = ref.slh_dsa_verify(message, b"", b"", pk_seed, sl_root)
print(f"A wrong-length body  -> result={res_a}  sha256_calls={calls['sha256']}")

# B: exact length, random garbage -> claim: rejected only after hashing begins
random.seed(4242)
garbage = bytes(random.getrandbits(8) for _ in range(ref.SPHX_SIGNATURE_SIZE))
calls["sha256"] = 0
res_b = ref.slh_dsa_verify(message, garbage, b"", pk_seed, sl_root)
print(f"B exact-length junk  -> result={res_b}  sha256_calls={calls['sha256']}")

# C: one byte too long -> same rejection path as A
calls["sha256"] = 0
res_c = ref.slh_dsa_verify(message, garbage + b"\x00", b"", pk_seed, sl_root)
print(f"C length+1           -> result={res_c}  sha256_calls={calls['sha256']}")

print(f"SPHX_SIGNATURE_SIZE = {ref.SPHX_SIGNATURE_SIZE}")
