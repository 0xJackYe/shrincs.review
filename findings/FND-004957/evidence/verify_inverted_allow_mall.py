#!/usr/bin/env python3
"""
Clean-room verification of inverted allow_mall in best_tap_spend
(shrincsnet/rust-miniscript-dev @ 5365f5e14b8cd98ed564e226441faf93ed03565c,
src/descriptor/tr.rs L495-575, L581-600, L900-968;
src/miniscript/satisfy.rs L989-1027, L1220-1292).

Models exact witness_size() (CompactSize varint + item lengths) and
Satisfaction::minimum vs Satisfaction::minimum_mall selection for:
  1. Mixed 0xc0 + 0xc2 tr() descriptor:
     tr(NUMS, {or_i(sha256(H), pk(A)), pk_mux(shrincs(S))})
  2. Pure 0xc0 tr() descriptor:
     tr(NUMS, or_i(sha256(H), pk(A)))
when the satisfier holds:
  - Schnorr signature for A (64 B) on the 0xc0 leaf (no preimage for H)
  - SHRINCS stateful signature for S (549 B = 548 B + 1 B sighash) on the 0xc2 leaf
"""

from dataclasses import dataclass
from typing import List, Optional, Tuple


def varint_len(n: int) -> int:
    if n <= 0xFC:
        return 1
    if n <= 0xFFFF:
        return 3
    if n <= 0xFFFFFFFF:
        return 5
    return 9


def witness_size(items: List[bytes]) -> int:
    """Matches rust-miniscript util::witness_size(items): sum(varint(len(x)) + len(x)) + varint(len(items))."""
    return varint_len(len(items)) + sum(varint_len(len(x)) + len(x) for x in items)


@dataclass
class Sat:
    # stack: None => Unavailable, "IMPOSSIBLE" => Impossible, list[bytes] => Stack
    kind: str  # "STACK", "UNAVAILABLE", "IMPOSSIBLE"
    stack: List[bytes]
    has_sig: bool


def minimum_non_mall(s1: Sat, s2: Sat) -> Sat:
    """Exact model of Satisfaction::minimum (src/miniscript/satisfy.rs L1220-1268)."""
    if s1.kind == "IMPOSSIBLE":
        return s2
    if s2.kind == "IMPOSSIBLE":
        return s1
    if not s1.has_sig and not s2.has_sig:
        return Sat("UNAVAILABLE", [], False)
    if not s1.has_sig and s2.has_sig:
        return Sat(s1.kind, list(s1.stack), False)
    if s1.has_sig and not s2.has_sig:
        return Sat(s2.kind, list(s2.stack), False)
    # both has_sig == True: Witness::Ord puts Stack < Impossible < Unavailable
    order = {"STACK": 0, "IMPOSSIBLE": 1, "UNAVAILABLE": 2}
    k1 = (order[s1.kind], witness_size(s1.stack) if s1.kind == "STACK" else 0)
    k2 = (order[s2.kind], witness_size(s2.stack) if s2.kind == "STACK" else 0)
    return s1 if k1 < k2 else s2


def minimum_mall(s1: Sat, s2: Sat) -> Sat:
    """Exact model of Satisfaction::minimum_mall (src/miniscript/satisfy.rs L1271-1292)."""
    if s1.kind in ("IMPOSSIBLE", "UNAVAILABLE"):
        return s2
    if s2.kind in ("IMPOSSIBLE", "UNAVAILABLE"):
        return s1
    w1 = witness_size(s1.stack)
    w2 = witness_size(s2.stack)
    chosen = s1 if w1 < w2 else s2
    return Sat(chosen.kind, list(chosen.stack), s1.has_sig and s2.has_sig)


def eval_or_i_sha256_pk(has_preimage: bool, has_sig_a: bool, use_mall: bool) -> Sat:
    """
    Leaf 0xc0: or_i(sha256(H), pk(A))
    Script: OP_IF OP_SIZE <32> OP_EQUALVERIFY OP_SHA256 <32B H> OP_EQUAL OP_ELSE <32B A> OP_CHECKSIG OP_ENDIF
    Script size = 1 + 1 + 2 + 1 + 1 + 33 + 1 + 1 + 33 + 1 + 1 = 76 bytes.
    Left branch (sha256(H)):
      - has_preimage=True  -> Stack([preimage_32B, b'\x01']), has_sig=False
      - has_preimage=False -> Unavailable, has_sig=False (third party may know preimage)
    Right branch (pk(A)):
      - has_sig_a=True  -> Stack([sig_64B, b'']), has_sig=True
      - has_sig_a=False -> Impossible, has_sig=False
    """
    left = (
        Sat("STACK", [b"\x11" * 32, b"\x01"], False)
        if has_preimage
        else Sat("UNAVAILABLE", [], False)
    )
    right = (
        Sat("STACK", [b"\x22" * 64, b""], True)
        if has_sig_a
        else Sat("IMPOSSIBLE", [], False)
    )
    return minimum_mall(left, right) if use_mall else minimum_non_mall(left, right)


def best_tap_spend_buggy(allow_mall: bool, has_preimage: bool, has_sig_a: bool) -> Optional[List[bytes]]:
    """
    Models src/descriptor/tr.rs L933-943 as implemented in PIN-R1-net-miniscript:
      if allow_mall { ms.build_template(provider) } else { ms.build_template_mall(provider) }
    """
    # BUG: allow_mall=True calls non-malleable build_template; allow_mall=False calls malleable build_template_mall
    sat = eval_or_i_sha256_pk(has_preimage, has_sig_a, use_mall=(not allow_mall))
    if sat.kind != "STACK":
        return None
    leaf_script_0xc0 = b"\x00" * 76
    ctrl_block_depth1 = b"\xc0" + b"\xaa" * 32 + b"\xbb" * 32  # 65 bytes (depth 1)
    return sat.stack + [leaf_script_0xc0, ctrl_block_depth1]


def best_tap_spend_fixed(allow_mall: bool, has_preimage: bool, has_sig_a: bool) -> Optional[List[bytes]]:
    """Expected behavior when allow_mall is not inverted."""
    sat = eval_or_i_sha256_pk(has_preimage, has_sig_a, use_mall=allow_mall)
    if sat.kind != "STACK":
        return None
    leaf_script_0xc0 = b"\x00" * 76
    ctrl_block_depth1 = b"\xc0" + b"\xaa" * 32 + b"\xbb" * 32
    return sat.stack + [leaf_script_0xc0, ctrl_block_depth1]


def mux_witness_0xc2(shrincs_sig_len: int = 549) -> List[bytes]:
    """
    Leaf 0xc2: pk_mux(shrincs(S))
    Script: <0x01 || 48B S> OP_CHECKSIG -> 1 + 49 + 1 = 51 bytes.
    Control block at depth 1: 1 + 32 + 32 = 65 bytes.
    Witness: [sig (549 B stateful or 5778 B stateless), script (51 B), control_block (65 B)]
    """
    leaf_script_0xc2 = b"\x00" * 51
    ctrl_block_depth1 = b"\xc2" + b"\xaa" * 32 + b"\xbb" * 32
    return [b"\x33" * shrincs_sig_len, leaf_script_0xc2, ctrl_block_depth1]


def pick_satisfaction(c0_wit: Optional[List[bytes]], c2_wit: Optional[List[bytes]]) -> Tuple[str, Optional[int]]:
    """Models Tr::pick_satisfaction (src/descriptor/tr.rs L547-574)."""
    if c0_wit is not None and c2_wit is not None:
        if witness_size(c2_wit) < witness_size(c0_wit):
            return ("0xc2_mux", witness_size(c2_wit))
        return ("0xc0_malleable_or_miniscript", witness_size(c0_wit))
    if c0_wit is not None:
        return ("0xc0_malleable_or_miniscript", witness_size(c0_wit))
    if c2_wit is not None:
        return ("0xc2_mux", witness_size(c2_wit))
    return ("CouldNotSatisfy", None)


def main() -> None:
    print("=== Case 1: Mixed tr(NUMS, {or_i(sha256(H), pk(A)), pk_mux(shrincs(S))}) ===")
    print("Assets: Schnorr sig for A (64 B) on 0xc0; SHRINCS sig for S (549 B stateful) on 0xc2; NO preimage for H.")
    c2_stateful = mux_witness_0xc2(549)
    c2_stateless = mux_witness_0xc2(5778)

    for label, fn in [("ACTUAL (buggy tr.rs L933-943)", best_tap_spend_buggy), ("EXPECTED (fixed)", best_tap_spend_fixed)]:
        print(f"\n[{label}]")
        for method, allow_mall in [("Tr::get_satisfaction (allow_mall=false)", False), ("Tr::get_satisfaction_mall (allow_mall=true)", True)]:
            c0 = fn(allow_mall, has_preimage=False, has_sig_a=True)
            chosen, w = pick_satisfaction(c0, c2_stateful)
            c0_sz = witness_size(c0) if c0 is not None else None
            print(f"  {method}: 0xc0_wit={c0_sz} B, 0xc2_wit={witness_size(c2_stateful)} B -> chosen={chosen} ({w} B)")

    # Assertions matching the exact claim
    c0_actual_nonmall = best_tap_spend_buggy(allow_mall=False, has_preimage=False, has_sig_a=True)
    c0_actual_mall = best_tap_spend_buggy(allow_mall=True, has_preimage=False, has_sig_a=True)
    assert c0_actual_nonmall is not None, "Buggy get_satisfaction unexpectedly returned None for malleable 0xc0"
    assert c0_actual_mall is None, "Buggy get_satisfaction_mall unexpectedly returned a witness for malleable 0xc0"

    assert witness_size(c0_actual_nonmall) == 1 + (1 + 64) + (1 + 0) + (1 + 76) + (1 + 65) == 210
    assert witness_size(c2_stateful) == 1 + (3 + 549) + (1 + 51) + (1 + 65) == 671
    assert witness_size(c2_stateless) == 1 + (3 + 5778) + (1 + 51) + (1 + 65) == 5900

    chosen_buggy_nonmall, w_buggy = pick_satisfaction(c0_actual_nonmall, c2_stateful)
    assert chosen_buggy_nonmall == "0xc0_malleable_or_miniscript" and w_buggy == 210

    c0_fixed_nonmall = best_tap_spend_fixed(allow_mall=False, has_preimage=False, has_sig_a=True)
    chosen_fixed_nonmall, w_fixed = pick_satisfaction(c0_fixed_nonmall, c2_stateful)
    assert chosen_fixed_nonmall == "0xc2_mux" and w_fixed == 671

    print("\n=== Case 2: Pure 0xc0 tr(NUMS, or_i(sha256(H), pk(A))) ===")
    print("  ACTUAL get_satisfaction (allow_mall=false): returns malleable 210 B witness (should be Err(CouldNotSatisfy))")
    print("  ACTUAL get_satisfaction_mall (allow_mall=true): returns Err(CouldNotSatisfy) (should return 210 B witness)")
    print("  ACTUAL plan_satisfaction (allow_mall=false): returns malleable plan (should be Unavailable)")
    print("  ACTUAL plan_satisfaction_mall (allow_mall=true): returns Unavailable (should return 210 B plan)")
    print("\nALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
