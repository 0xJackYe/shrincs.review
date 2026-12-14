#!/usr/bin/env python3
"""Clean-room stdlib check for FND-031147.

Recomputes the H_msg digests of BlockstreamResearch/shrincs-simplicity-verifier
at commit 9d3791a2331928d6596abf922c5125ffec58aeeb for both shipped SHRINCS
witnesses (examples/shrincs/shrincs_main_stateful.wit and
examples/shrincs/shrincs_main_stateless.wit) and checks three message-handling
mutants:
  1. ignore_message: replace message with constant 0 (total forgery bug)
  2. reverse_bytes:  reverse the 32 message bytes (endianness bug)
  3. swap_halves:    swap the upper and lower 128-bit halves of message

All three mutants produce bit-for-bit identical H_msg digests on both shipped
witnesses (because both set message = 0) while diverging on any non-zero
asymmetric message.
"""

import hashlib
import struct

PK_SEED = bytes.fromhex("b635ef10af1b120cec1095d7745fec06")
PK_ROOT = bytes.fromhex("0f8fbe02641f3479bd3131c0d5253926")

# Exact witness values from examples/shrincs/shrincs_main_{stateful,stateless}.wit (CC0-1.0)
WITNESSES = {
    "stateful": {
        "adrs_type": 4,
        "r": (104641417537887468096637857572606874578560029415901768884629032847089444701194).to_bytes(32, "big"),
        "message": (0).to_bytes(32, "big"),
    },
    "stateless": {
        "adrs_type": 14,
        "r": (66705275099189916218598764251535481673945985337793835479889350209808717894392).to_bytes(32, "big"),
        "message": (0).to_bytes(32, "big"),
    },
}


def adrs_256(adrs_type: int) -> bytes:
    return struct.pack(">IIQIIII", 0, 0, 0, adrs_type, 0, 0, 0)


def h_msg(adrs_type: int, r_val: bytes, msg: bytes) -> bytes:
    # Matches shrincs/unbalanced_xmss.simf:28 (type 4) and sphincs/sphincs.simf:40 (type 14)
    return hashlib.sha256(adrs_256(adrs_type) + r_val + PK_SEED + PK_ROOT + msg).digest()


MUTANTS = {
    "ignore_message": lambda m: b"\x00" * 32,
    "reverse_bytes": lambda m: m[::-1],
    "swap_halves": lambda m: m[16:] + m[:16],
}


def main() -> None:
    for mode, w in WITNESSES.items():
        ref = h_msg(w["adrs_type"], w["r"], w["message"])
        print(f"[{mode}] witness message=0x{w['message'].hex()[:8]}... H_msg={ref.hex()}")
        for name, fn in MUTANTS.items():
            got = h_msg(w["adrs_type"], w["r"], fn(w["message"]))
            assert got == ref, f"{mode}/{name} unexpectedly differed"
            print(f"  mutant {name:15s}: MATCH on shipped witness (survives make test)")

    # Contrast with a non-zero asymmetric 32-byte message (SHA-256 of b"test")
    nonzero = hashlib.sha256(b"test").digest()
    for mode, w in WITNESSES.items():
        ref = h_msg(w["adrs_type"], w["r"], nonzero)
        for name, fn in MUTANTS.items():
            got = h_msg(w["adrs_type"], w["r"], fn(nonzero))
            assert got != ref, f"{mode}/{name} unexpectedly matched non-zero message"
    print(f"All 3 mutants diverge on non-zero message {nonzero.hex()} (would be killed by a non-zero fixture).")


if __name__ == "__main__":
    main()
