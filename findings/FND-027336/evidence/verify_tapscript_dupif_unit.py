#!/usr/bin/env python3
"""
Clean-room stdlib verification of Correctness::cast_dupif (d: wrapper) divergence
between shrincsnet/rust-miniscript-dev (5365f5e14b8cd98ed564e226441faf93ed03565c)
and shrincsnet/bitcoin-dev (d8b78453361927175ce9c3c4465bd9294659f26a) / BIP 379.

No upstream code is compiled or executed. This script directly models:
1. BIP 342 Tapscript MINIMALIF semantics on `OP_DUP OP_IF <X> OP_ENDIF` (d:X).
2. rust-miniscript-dev's context-independent `Correctness::cast_dupif` (`unit: false`).
3. bitcoin-dev's context-aware `CalcType(Fragment::WRAP_D)` (`u` iff `IsTapscript(ms_ctx)`).
4. Concrete Tapscript expressions (including bitcoin-dev's own unit-test vector at
   `src/test/miniscript_tests.cpp` L618) across all four unit-requiring combinators:
   `thresh`, `or_d`, `or_c`, and `andor`.
"""

from dataclasses import dataclass
from typing import List, Optional, Tuple


@dataclass(frozen=True)
class Corr:
    base: str          # "B", "V", "K", "W"
    inp: str           # "Zero", "One", "OneNonZero", "Any", "AnyNonZero"
    dissat: bool
    unit: bool


# --- Models of rust-miniscript-dev vs bitcoin-dev / BIP 379 ---

def corr_time() -> Corr:
    # older(n) / after(n): B, z, d=False, u=False
    return Corr("B", "Zero", False, False)


def corr_pk() -> Corr:
    # pk(K) = c:pk_k(K): B, o+n -> OneNonZero, d=True, u=True
    return Corr("B", "OneNonZero", True, True)


def corr_verify(x: Corr) -> Corr:
    assert x.base == "B"
    return Corr("V", x.inp, False, False)


def corr_swap(x: Corr) -> Corr:
    assert x.base == "B"
    assert x.inp in ("One", "OneNonZero")
    return Corr("W", "Any", x.dissat, x.unit)


def corr_dupif(x: Corr, *, is_tapscript: bool, rust_miniscript_bug: bool) -> Corr:
    assert x.base == "V"
    assert x.inp == "Zero"
    # rust-miniscript-dev src/miniscript/types/correctness.rs L212-225 hardcodes unit=False.
    # bitcoin-dev src/script/miniscript.cpp L119-127 sets "u"_mst.If(IsTapscript(ms_ctx)).
    unit = False if rust_miniscript_bug else is_tapscript
    return Corr("B", "OneNonZero", True, unit)


def check_thresh(subs: List[Corr]) -> Tuple[bool, str]:
    # rust-miniscript-dev correctness.rs L470-505
    for i, s in enumerate(subs):
        if i == 0 and s.base != "B":
            return False, f"ThresholdBase({i}, {s.base})"
        if i != 0 and s.base != "W":
            return False, f"ThresholdBase({i}, {s.base})"
        if not s.unit:
            return False, f"ThresholdNonUnit({i})"
        if not s.dissat:
            return False, f"ThresholdDissat({i})"
    return True, "Ok(B, u=True)"


def check_or_d(left: Corr, right: Corr) -> Tuple[bool, str]:
    # rust-miniscript-dev correctness.rs L375-395
    if not left.dissat:
        return False, "LeftNotDissatisfiable"
    if not left.unit:
        return False, "LeftNotUnit"
    if (left.base, right.base) != ("B", "B"):
        return False, f"ChildBase2({left.base}, {right.base})"
    return True, f"Ok(B, u={right.unit})"


def check_or_c(left: Corr, right: Corr) -> Tuple[bool, str]:
    # rust-miniscript-dev correctness.rs L398-418
    if not left.dissat:
        return False, "LeftNotDissatisfiable"
    if not left.unit:
        return False, "LeftNotUnit"
    if (left.base, right.base) != ("B", "V"):
        return False, f"ChildBase2({left.base}, {right.base})"
    return True, "Ok(V, u=False)"


def check_andor(a: Corr, b: Corr, c: Corr) -> Tuple[bool, str]:
    # rust-miniscript-dev correctness.rs L439-466
    if not a.dissat:
        return False, "LeftNotDissatisfiable"
    if not a.unit:
        return False, "LeftNotUnit"
    if a.base != "B" or b.base != c.base or b.base not in ("B", "K", "V"):
        return False, f"ChildBase3({a.base}, {b.base}, {c.base})"
    return True, f"Ok({b.base}, u={b.unit and c.unit})"


# --- Proof of Tapscript MINIMALIF unit property for `OP_DUP OP_IF <V_z> OP_ENDIF` ---

def eval_dupif_stack(witness_elem: bytes, *, minimalif_consensus: bool) -> Tuple[str, Optional[bytes]]:
    """
    Simulate `OP_DUP OP_IF <V_z> OP_ENDIF` where <V_z> consumes 0 items and pushes 0 items
    (succeeding without leaving anything on stack).
    """
    # Stack starts as [witness_elem]
    # OP_DUP -> [witness_elem, witness_elem]
    # OP_IF pops top copy and inspects it:
    if minimalif_consensus:
        if len(witness_elem) > 1 or (len(witness_elem) == 1 and witness_elem[0] != 1):
            return ("SCRIPT_ERR_TAPSCRIPT_MINIMALIF", None)
    if len(witness_elem) == 0 or (all(b == 0 for b in witness_elem[:-1]) and (witness_elem[-1] in (0, 0x80))):
        # False branch: <V_z> skipped; remaining top element is witness_elem (dissatisfaction)
        return ("DISSAT", witness_elem)
    # True branch: <V_z> runs (leaves stack unchanged); remaining top element is witness_elem
    return ("SAT", witness_elem)


def main() -> None:
    print("1. Tapscript consensus MINIMALIF check on `d:X = OP_DUP OP_IF <X> OP_ENDIF`:")
    test_inputs = [b"", b"\x01", b"\x02", b"\x01\x00", b"\xff"]
    for w in test_inputs:
        r_p2wsh = eval_dupif_stack(w, minimalif_consensus=False)
        r_tap = eval_dupif_stack(w, minimalif_consensus=True)
        print(f"   witness={w.hex() or '<empty>':8s} | P2WSH(consensus): {r_p2wsh[0]:29s} top={r_p2wsh[1]} | Tapscript: {r_tap[0]:29s} top={r_tap[1]}")

    # Under Tapscript, the ONLY satisfying witness is b"\x01", so the post-execution top
    # stack item on satisfaction is ALWAYS exact 1 (property `u` = unit).
    tap_sat_tops = {
        eval_dupif_stack(w, minimalif_consensus=True)[1]
        for w in test_inputs
        if eval_dupif_stack(w, minimalif_consensus=True)[0] == "SAT"
    }
    assert tap_sat_tops == {b"\x01"}, f"Unexpected Tapscript sat tops: {tap_sat_tops}"
    print("   => Proven: under Tapscript consensus MINIMALIF, d:X always leaves exact 0x01 on satisfaction (unit = True).\n")

    print("2. Comparison across all 4 unit-requiring combinators under Tapscript:")
    cases = [
        (
            "thresh(2,dv:older(42),s:pk(A),s:pk(B))  [bitcoin-dev miniscript_tests.cpp L618]",
            lambda bug: check_thresh([
                corr_dupif(corr_verify(corr_time()), is_tapscript=True, rust_miniscript_bug=bug),
                corr_swap(corr_pk()),
                corr_swap(corr_pk()),
            ]),
        ),
        (
            "thresh(3,pk(A),s:pk(B),s:pk(C),sdv:older(32))",
            lambda bug: check_thresh([
                corr_pk(),
                corr_swap(corr_pk()),
                corr_swap(corr_pk()),
                corr_swap(corr_dupif(corr_verify(corr_time()), is_tapscript=True, rust_miniscript_bug=bug)),
            ]),
        ),
        (
            "or_d(d:v:older(42),pk(A))",
            lambda bug: check_or_d(
                corr_dupif(corr_verify(corr_time()), is_tapscript=True, rust_miniscript_bug=bug),
                corr_pk(),
            ),
        ),
        (
            "t:or_c(d:v:older(42),v:pk(A))",
            lambda bug: check_or_c(
                corr_dupif(corr_verify(corr_time()), is_tapscript=True, rust_miniscript_bug=bug),
                corr_verify(corr_pk()),
            ),
        ),
        (
            "andor(d:v:older(42),pk(A),pk(B))",
            lambda bug: check_andor(
                corr_dupif(corr_verify(corr_time()), is_tapscript=True, rust_miniscript_bug=bug),
                corr_pk(),
                corr_pk(),
            ),
        ),
    ]

    all_diverged = True
    for expr, fn in cases:
        ok_core, msg_core = fn(False)
        ok_rust, msg_rust = fn(True)
        print(f"   {expr}")
        print(f"     bitcoin-dev / BIP 379 (Tapscript): {'ACCEPT' if ok_core else 'REJECT'} ({msg_core})")
        print(f"     rust-miniscript-dev   (Tap):       {'ACCEPT' if ok_rust else 'REJECT'} ({msg_rust})")
        assert ok_core and not ok_rust, f"Expected divergence on {expr}"

    # Verify P2WSH agreement (both reject because MINIMALIF is policy-only in P2WSH)
    p2wsh_core = check_thresh([
        corr_dupif(corr_verify(corr_time()), is_tapscript=False, rust_miniscript_bug=False),
        corr_swap(corr_pk()),
        corr_swap(corr_pk()),
    ])
    p2wsh_rust = check_thresh([
        corr_dupif(corr_verify(corr_time()), is_tapscript=False, rust_miniscript_bug=True),
        corr_swap(corr_pk()),
        corr_swap(corr_pk()),
    ])
    assert not p2wsh_core[0] and not p2wsh_rust[0]
    print("\n3. P2WSH sanity check (both reject d: as non-unit):")
    print(f"   bitcoin-dev (P2WSH): {p2wsh_core}")
    print(f"   rust-miniscript-dev: {p2wsh_rust}")

    # Verify exact compiled Tapscript hex from bitcoin-dev miniscript_tests.cpp L618
    k1 = bytes.fromhex("5cbdf0646e5db4eaa398f365f2ea7a0e3d419b7e0330e39ce92bddedcac4f9bc")
    k2 = bytes.fromhex("d30199d74fb5a22d47b6e054e2f378cedacffcb89904a61d75d0dbd407143e65")
    script = (
        bytes([0x76, 0x63, 0x01, 42, 0xb2, 0x69, 0x68])  # OP_DUP OP_IF <42> OP_CSV OP_VERIFY OP_ENDIF
        + bytes([0x7c, 0x20]) + k1 + bytes([0xac, 0x93]) # OP_SWAP <k1> OP_CHECKSIG OP_ADD
        + bytes([0x7c, 0x20]) + k2 + bytes([0xac, 0x93]) # OP_SWAP <k2> OP_CHECKSIG OP_ADD
        + bytes([0x52, 0x87])                             # OP_2 OP_EQUAL
    )
    expected = "7663012ab269687c205cbdf0646e5db4eaa398f365f2ea7a0e3d419b7e0330e39ce92bddedcac4f9bcac937c20d30199d74fb5a22d47b6e054e2f378cedacffcb89904a61d75d0dbd407143e65ac935287"
    assert script.hex() == expected, f"Hex mismatch: {script.hex()} != {expected}"
    print(f"\n4. Exact Tapscript hex verified against bitcoin-dev miniscript_tests.cpp L618 ({len(script)} bytes):")
    print(f"   {script.hex()}")
    print("\nALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
