#!/usr/bin/env python3
"""Clean-room Python 3 stdlib verification for FND-030542.

Compares Bitcoin Tapscript consensus instantaneous stack + altstack depth
(shrincsnet/bitcoin-dev src/script/interpreter.cpp L1335-1337, L2090 and
SatInfo semiring in src/script/miniscript.h L441-481, L1147, L1164-1188,
L1589-1600) against shrincsnet/rust-miniscript-dev's additive check
`s + h > MAX_STACK_SIZE` in Tap::check_local_consensus_validity
(src/miniscript/context.rs L621-643) and ExtData::{multi_a, threshold}
(src/miniscript/types/extra_props.rs L265-285, L867-878).
"""
from __future__ import annotations

MAX_STACK_SIZE = 1000


class SatInfo:
    """Reference semiring from bitcoin-dev src/script/miniscript.h L441-481."""

    def __init__(self, netdiff: int, exec_peak: int) -> None:
        self.netdiff = netdiff
        self.exec_peak = exec_peak

    def __add__(self, other: "SatInfo") -> "SatInfo":
        return SatInfo(
            self.netdiff + other.netdiff,
            max(other.exec_peak, other.netdiff + self.exec_peak),
        )


PUSH = SatInfo(-1, 0)
DUP = SatInfo(-1, 0)
HASH = SatInfo(0, 0)
EQUALVERIFY = SatInfo(2, 2)
EQUAL = SatInfo(1, 1)
CHECKSIG = SatInfo(1, 1)
VERIFY = SatInfo(1, 1)
BINOP = SatInfo(1, 1)


def sim_multi_a_trace(k: int, n: int) -> int:
    """Step-by-step EvalScript stack depth for multi_a(k, PK_1..PK_n)."""
    # Initial witness after popping control block and leaf script: n items
    stack = n
    peak = stack
    # <PK_1> OP_CHECKSIG
    stack += 1
    peak = max(peak, stack)
    stack -= 1  # pops sig + pk, pushes 0/1
    # (n - 1) x (<PK_i> OP_CHECKSIGADD)
    for _ in range(2, n + 1):
        stack += 1
        peak = max(peak, stack)
        stack -= 2  # pops pk, acc, sig -> pushes acc'
    # <k> OP_NUMEQUAL
    stack += 1
    peak = max(peak, stack)
    stack -= 1
    assert stack == 1
    return peak


def sim_thresh_pk_swap_trace(k: int, n: int) -> int:
    """Step-by-step EvalScript stack+altstack depth for thresh(k, pk_0, (n-1)x s:pk_i)."""
    stack = n
    alt = 0
    peak = stack + alt
    # Branch 0: <PK_0> OP_CHECKSIG
    stack += 1
    peak = max(peak, stack + alt)
    stack -= 1
    # Branches 1..n-1: OP_SWAP <PK_i> OP_CHECKSIG OP_ADD
    for _ in range(1, n):
        # OP_SWAP: unchanged
        stack += 1  # <PK_i>
        peak = max(peak, stack + alt)
        stack -= 1  # OP_CHECKSIG
        stack -= 1  # OP_ADD
    # <k> OP_EQUAL
    stack += 1
    peak = max(peak, stack + alt)
    stack -= 1
    assert stack == 1 and alt == 0
    return peak


def sim_thresh_pkh_alt_trace(k: int, n: int) -> int:
    """Step-by-step EvalScript stack+altstack depth for thresh(k, pkh_0, (n-1)x a:pkh_i)."""
    stack = 2 * n
    alt = 0
    peak = stack + alt
    # Branch 0: OP_DUP OP_HASH160 <20B> OP_EQUALVERIFY OP_CHECKSIG
    stack += 1  # OP_DUP
    peak = max(peak, stack + alt)
    # OP_HASH160: unchanged
    stack += 1  # <20B>
    peak = max(peak, stack + alt)
    stack -= 2  # OP_EQUALVERIFY
    stack -= 1  # OP_CHECKSIG
    # Branches 1..n-1: OP_TOALTSTACK (pkh_i) OP_FROMALTSTACK OP_ADD
    for _ in range(1, n):
        stack -= 1
        alt += 1  # OP_TOALTSTACK (stack + alt unchanged)
        stack += 1  # OP_DUP
        peak = max(peak, stack + alt)
        stack += 1  # <20B>
        peak = max(peak, stack + alt)
        stack -= 2  # OP_EQUALVERIFY
        stack -= 1  # OP_CHECKSIG
        alt -= 1
        stack += 1  # OP_FROMALTSTACK
        stack -= 1  # OP_ADD
    # <k> OP_EQUAL
    stack += 1
    peak = max(peak, stack + alt)
    stack -= 1
    assert stack == 1 and alt == 0
    return peak


def main() -> None:
    # Case 1: multi_a(1, PK_1..PK_999)
    n1 = 999
    cpp_multi_a = SatInfo(n1 - 1, n1).exec_peak + 1
    trace_multi_a = sim_multi_a_trace(1, n1)
    rust_h1, rust_s1 = n1, 2
    assert cpp_multi_a == trace_multi_a == 1000 <= MAX_STACK_SIZE
    assert rust_s1 + rust_h1 == 1001 > MAX_STACK_SIZE

    # Case 2: and_v(v:multi_a(1, 499), multi_a(1, 500))
    cpp_seq = (SatInfo(498, 499) + VERIFY + SatInfo(499, 500)).exec_peak + 1
    rust_h2, rust_s2 = 499 + 500, max(2, 2)
    assert cpp_seq == 1000 <= MAX_STACK_SIZE
    assert rust_s2 + rust_h2 == 1001 > MAX_STACK_SIZE

    # Case 3: thresh(1, pk(K_0), s:pk(K_1), ..., s:pk(K_500)) (n = 501 keys)
    n3 = 501
    pk_sat = PUSH + CHECKSIG
    acc3 = pk_sat
    for _ in range(1, n3):
        acc3 = acc3 + pk_sat + BINOP
    cpp_thresh_pk = (acc3 + PUSH + EQUAL).exec_peak + 1
    trace_thresh_pk = sim_thresh_pk_swap_trace(1, n3)
    rust_h3 = n3 * 1
    rust_s3 = n3 * 1  # identical whether i <= k or i < k since sat == dissat == 1
    assert cpp_thresh_pk == trace_thresh_pk == 502 <= MAX_STACK_SIZE
    assert rust_s3 + rust_h3 == 1002 > MAX_STACK_SIZE

    # Case 4: thresh(1, pkh(K_0), a:pkh(K_1), ..., a:pkh(K_250)) (n = 251 keys)
    n4 = 251
    pkh_sat = DUP + HASH + PUSH + EQUALVERIFY + CHECKSIG
    acc4 = pkh_sat
    for _ in range(1, n4):
        acc4 = acc4 + pkh_sat + BINOP
    cpp_thresh_pkh = (acc4 + PUSH + EQUAL).exec_peak + 1
    trace_thresh_pkh = sim_thresh_pkh_alt_trace(1, n4)
    rust_h4 = n4 * 2
    rust_s4 = n4 * 2  # identical whether i <= k or i < k since sat == dissat == 2
    assert cpp_thresh_pkh == trace_thresh_pkh == 504 <= MAX_STACK_SIZE
    assert rust_s4 + rust_h4 == 1004 > MAX_STACK_SIZE

    print("Case 1 multi_a(k, 999):          bitcoin-dev peak =", trace_multi_a, "<= 1000 | rust-miniscript-dev s+h =", rust_s1 + rust_h1, "> 1000 (REJECTED)")
    print("Case 2 and_v(499, 500):          bitcoin-dev peak =", cpp_seq, "<= 1000 | rust-miniscript-dev s+h =", rust_s2 + rust_h2, "> 1000 (REJECTED)")
    print("Case 3 thresh(1, 501x pk):       bitcoin-dev peak =", trace_thresh_pk, " <= 1000 | rust-miniscript-dev s+h =", rust_s3 + rust_h3, "> 1000 (REJECTED)")
    print("Case 4 thresh(1, 251x pkh):      bitcoin-dev peak =", trace_thresh_pkh, " <= 1000 | rust-miniscript-dev s+h =", rust_s4 + rust_h4, "> 1000 (REJECTED)")
    print("ALL ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
