#!/usr/bin/env python3
"""Arithmetic behind the message-length cost of stateless SHRINCS signing.

Standard library only. It builds and runs no repository code. It does two things:
  1. Computes the SHA-256 input volume if each grinding iteration absorbs the whole message twice
     (once in PRF_msg_ctr, once in H_msg_pors), using the iteration count the family-B specification
     gives (2526130 for SHRINCS-B and SHRINCS-L).
  2. Measures this machine's SHA-256 throughput on large inputs with hashlib, and divides.

The throughput is a property of the machine that ran this script, not of the pinned libraries.
"""
import hashlib
import time

ITERATIONS = 2526130  # a-grinding-complexity.tex, expected iterations for SHRINCS-B and SHRINCS-L
ABSORPTIONS = 2       # PRF_msg_ctr(..., m) and H_msg_pors(..., m) both take the full message


def throughput(length: int) -> float:
    msg = b"a" * length
    reps = max(1, (256 << 20) // length)
    start = time.perf_counter()
    for _ in range(reps):
        hashlib.sha256(msg).digest()
    return reps * length / (time.perf_counter() - start)


for length in (32, 64 * 1024, 1024 * 1024):
    total = ABSORPTIONS * ITERATIONS * length
    rate = throughput(length)
    print(
        f"message {length:>8} B: SHA-256 input {total:.3e} B = {total / 2**30:9.1f} GiB"
        f" ({total / 2**40:6.2f} TiB); at {rate / 1e9:4.2f} GB/s about {total / rate:7.0f} s"
    )
