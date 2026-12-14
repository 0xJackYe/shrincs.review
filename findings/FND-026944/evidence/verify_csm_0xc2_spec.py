#!/usr/bin/env python3
"""Clean-room stdlib verification for FND-026944 (PIN-R1-csm).

Demonstrates the two literal-execution consensus splits in
pqc-workgroup/CHECKSIGMUX leaf-version-0xc2.mediawiki at commit
81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6:
  1. Applicability (line 43) literal 0xc0 -> 0xc2 text substitution in BIP 342:
     - Leaves control-block parity check accepting {0xc2, 0xc1} and rejecting
       odd-parity 0xc3 control blocks (50% of P2TR 0xc2 outputs and 100% of
       P2MR 0xc3-prefixed control blocks).
     - Leaves BIP 342's inline 'witness version is 1' parenthetical intact,
       rejecting non-P2TR witness-v2 carriers (e.g., P2MR).
  2. Normative definition of 'continue' (line 63) vs OP_CHECKSIGVERIFY
     subroutine delegation (lines 70, 72, 83-84, 260):
     - Literal L63 'continue' ("the current signature operation is complete,
       and script execution proceeds with the next opcode") terminates
       OP_CHECKSIGVERIFY at L70 (empty signature) and L72 (reserved flag)
       before Step 2 (L84) pops/checks the pushed result.
"""


def bip342_applicability_literal_L43(witness_version: int, control_first_byte: int) -> bool:
    """BIP 342 Specification bullets 2 & 4 after applying L43's literal rule:
    'replace all references to leaf version 0xc0 in BIP 342 with leaf version 0xc2'.
    In BIP 342 bullet 2: 'the witness version is 1'.
    In BIP 342 bullet 4: 'the first byte ... is 0xc0 or 0xc1' -> '0xc2 or 0xc1'.
    """
    is_wv1 = (witness_version == 1)
    is_leaf_match = control_first_byte in (0xC2, 0xC1)
    return is_wv1 and is_leaf_match


def bip342_applicability_intended_0xc2(supported_versions: set[int], control_first_byte: int) -> bool:
    """Intended leaf-version mask (control[0] & 0xfe) == 0xc2 across supported SegWit carriers."""
    return (witness_version in supported_versions for witness_version in [0]) and (
        (control_first_byte & 0xFE) == 0xC2
    )


def intended_applicability(witness_version: int, control_first_byte: int) -> bool:
    return witness_version in {1, 2} and ((control_first_byte & 0xFE) == 0xC2)


def eval_checksigverify(stack: list[bytes], defined_flags: dict[int, bool], literal_L63_continue: bool) -> tuple[bool, list[bytes]]:
    """Simulates `<sig> <pk> OP_CHECKSIGVERIFY` under L63-L84.

    defined_flags maps defined flag byte -> verification boolean result `ok`.
    Returns (script_alive, resulting_stack_before_next_opcode).
    """
    st = list(stack)
    if len(st) < 2:
        return False, st
    pubkey = st.pop()
    signature = st.pop()
    if len(pubkey) == 0:
        return False, st

    # OP_CHECKSIG step 3 (L70): "If signature is empty, push the empty vector and continue."
    if len(signature) == 0:
        st.append(b"")
        if literal_L63_continue:
            # L63: "current signature operation is complete, and script execution proceeds with the next opcode"
            return True, st
        # Intended subroutine return to OP_CHECKSIGVERIFY step 2 (L84):
        res = st.pop()
        return (len(res) != 0 and any(res)), st

    flag = pubkey[0]
    # OP_CHECKSIG step 5 (L72): "If flag is reserved ..., push 0x01 and continue."
    if flag not in defined_flags:
        st.append(b"\x01")
        if literal_L63_continue:
            return True, st
        res = st.pop()
        return (len(res) != 0 and any(res)), st

    # OP_CHECKSIG steps 6-10 (L73-L79): note L79 says "Push 0x01." WITHOUT "continue"
    hash_type = signature[-1]
    if hash_type == 0x00:
        return False, st
    ok = defined_flags[flag]
    if not ok:
        return False, st
    st.append(b"\x01")

    # OP_CHECKSIGVERIFY step 2 (L84): pop result; if false, fail.
    res = st.pop()
    if len(res) == 0 or not any(res):
        return False, st
    return True, st


def main() -> None:
    # 1. Applicability split on odd-parity P2TR 0xc2 (control byte 0xc3) and P2MR v2 (0xc3)
    cases_app = [
        ("P2TR even-parity 0xc2 (ctrl=0xc2)", 1, 0xC2, True, True),
        ("P2TR odd-parity  0xc2 (ctrl=0xc3)", 1, 0xC3, False, True),
        ("P2TR odd-parity  0xc0 (ctrl=0xc1)", 1, 0xC1, True, False),
        ("P2MR witness-v2  0xc2 (ctrl=0xc3)", 2, 0xC3, False, True),
    ]
    for label, wv, ctrl, exp_lit, exp_int in cases_app:
        got_lit = bip342_applicability_literal_L43(wv, ctrl)
        got_int = intended_applicability(wv, ctrl)
        assert got_lit == exp_lit and got_int == exp_int
        print(f"[Applicability] {label}: literal_L43={got_lit} vs intended={got_int}")

    # 2. OP_CHECKSIGVERIFY split on empty signature and reserved flag in `<sig> <pk> OP_CHECKSIGVERIFY OP_1`
    defined = {0x02: True}

    # Case A: empty signature `<""> <0x02||pk32> OP_CHECKSIGVERIFY OP_1`
    alive_lit, st_lit = eval_checksigverify([b"", b"\x02" + b"\x11" * 32], defined, literal_L63_continue=True)
    alive_int, st_int = eval_checksigverify([b"", b"\x02" + b"\x11" * 32], defined, literal_L63_continue=False)
    # After OP_1 pushes 0x01, literal L63 leaves [b"", b"\x01"] (top truthy; fails only if CLEANSTACK enforced,
    # or succeeds if OP_DROP precedes OP_1!), whereas intended fails immediately at OP_CHECKSIGVERIFY!
    assert alive_lit is True and st_lit == [b""]
    assert alive_int is False

    # Case B: reserved flag `<0xaa01> <0x99||pk> OP_CHECKSIGVERIFY OP_1`
    alive_res_lit, st_res_lit = eval_checksigverify([b"\xaa\x01", b"\x99" + b"\x22" * 32], defined, literal_L63_continue=True)
    alive_res_int, st_res_int = eval_checksigverify([b"\xaa\x01", b"\x99" + b"\x22" * 32], defined, literal_L63_continue=False)
    # Literal L63 leaves an unpopped 0x01 on the stack ([b"\x01"]), so trailing OP_1 leaves 2 items [b"\x01", b"\x01"]
    # (violating BIP 342 single-element cleanstack!), whereas intended pops 0x01 and leaves [] before OP_1 -> [b"\x01"]!
    assert alive_res_lit is True and st_res_lit == [b"\x01"]
    assert alive_res_int is True and st_res_int == []

    # Case C: defined flag `<sig||0x01> <0x02||pk32> OP_CHECKSIGVERIFY` (L79 omits 'continue', so both agree)
    alive_def_lit, st_def_lit = eval_checksigverify([b"\x33" * 64 + b"\x01", b"\x02" + b"\x11" * 32], defined, literal_L63_continue=True)
    alive_def_int, st_def_int = eval_checksigverify([b"\x33" * 64 + b"\x01", b"\x02" + b"\x11" * 32], defined, literal_L63_continue=False)
    assert alive_def_lit is True and st_def_lit == []
    assert alive_def_int is True and st_def_int == []

    print(f"[OP_CHECKSIGVERIFY empty sig]    literal_L63=(alive={alive_lit}, stack={st_lit}) vs intended=(alive={alive_int}, stack={st_int})")
    print(f"[OP_CHECKSIGVERIFY reserved flg] literal_L63=(alive={alive_res_lit}, stack={st_res_lit}) vs intended=(alive={alive_res_int}, stack={st_res_int})")
    print(f"[OP_CHECKSIGVERIFY defined flg]  literal_L63=(alive={alive_def_lit}, stack={st_def_lit}) vs intended=(alive={alive_def_int}, stack={st_def_int})")
    print("ALL VERIFICATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
