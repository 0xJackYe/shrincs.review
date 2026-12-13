#!/usr/bin/env python3
"""Clean-room verifier for rust-miniscript-dev mr_spend_commitment_check leaf-version rejection.

Implements real SHA-256 BIP 341 TapLeaf / TapBranch Merkle commitments and compares:
  - bitcoin-dev consensus VerifyWitnessProgram (PIN-R1-net-node @ d8b78453,
    src/script/interpreter.cpp L2242-2296)
  - rust-miniscript-dev verify_p2mr_commitment & mr_spend_commitment_check
    (PIN-R1-net-miniscript @ 5365f5e1, src/descriptor/mr.rs L229-235 & L852-878,
    src/psbt/finalizer.rs L324-343, L411-455, src/psbt/mod.rs L715-735)

Demonstrates that PsbtExt::extract() and psbt::interpreter_check() reject valid
finalized P2MR spends for:
  - leaf version 0xc0 (BIP 360 0.13 / HashCover SCRIPT_VERIFY_P2MR_TAPSCRIPT)
  - upgradable leaf versions 0xc6..0xfe
  - depth-0 P2MR spends (1-byte control block)
while bitcoin-dev accepts their Merkle commitments.
"""

import hashlib
from typing import List, Optional, Tuple

MR_MAX_DEPTH = 128
P2MR_LEAF_PQC = 0xC2
P2MR_LEAF_ECC = 0xC4
P2MR_LEAF_TAPSCRIPT = 0xC0


def tagged_hash(tag: bytes, data: bytes) -> bytes:
    th = hashlib.sha256(tag).digest()
    return hashlib.sha256(th + th + data).digest()


def compact_size(n: int) -> bytes:
    if n < 0xFD:
        return bytes([n])
    if n <= 0xFFFF:
        return b"\xfd" + n.to_bytes(2, "little")
    raise ValueError("script too large for test")


def tapleaf_hash(leaf_version: int, script: bytes) -> bytes:
    return tagged_hash(b"TapLeaf", bytes([leaf_version]) + compact_size(len(script)) + script)


def tapbranch_hash(a: bytes, b: bytes) -> bytes:
    return tagged_hash(b"TapBranch", (a + b) if a <= b else (b + a))


def make_p2mr_spk(root: bytes) -> bytes:
    assert len(root) == 32
    return b"\x52\x20" + root  # OP_2 <32-byte Merkle root>


def is_p2mr(spk: bytes) -> bool:
    return len(spk) == 34 and spk[0] == 0x52 and spk[1] == 0x20


def verify_p2mr_commitment_miniscript(spk: bytes, script: bytes, control: bytes) -> Tuple[bool, str]:
    """Exact mirror of src/descriptor/mr.rs L852-878 + L229-235."""
    if not is_p2mr(spk):
        return False, "not_p2mr"
    if len(control) == 0:
        return False, "empty_control"
    first, branch = control[0], control[1:]
    # L861: rejects branch.is_empty() (depth-0) as well as parity/alignment
    if (first & 1) != 1 or len(branch) == 0 or (len(branch) % 32) != 0:
        return False, "ControlBlockVerificationError(depth0_or_parity_or_len)"
    if len(branch) // 32 > MR_MAX_DEPTH:
        return False, "ControlBlockVerificationError(max_depth)"
    # L867: MrLeafVersion::from_consensus(first & 0xfe)? ONLY allows 0xc2 and 0xc4!
    leaf_ver = first & 0xFE
    if leaf_ver not in (P2MR_LEAF_PQC, P2MR_LEAF_ECC):
        return False, f"ControlBlockVerificationError(unsupported_leaf_version_0x{leaf_ver:02x})"
    node = tapleaf_hash(leaf_ver, script)
    for i in range(0, len(branch), 32):
        node = tapbranch_hash(node, branch[i : i + 32])
    if node == spk[2:]:
        return True, f"OK(leaf_version=0x{leaf_ver:02x})"
    return False, "ControlBlockVerificationError(root_mismatch)"


def verify_p2mr_commitment_consensus(spk: bytes, script: bytes, control: bytes) -> Tuple[bool, str]:
    """Exact mirror of bitcoin-dev src/script/interpreter.cpp L2260-2296."""
    if not is_p2mr(spk):
        return False, "not_p2mr"
    if len(control) < 1 or len(control) > 1 + 32 * MR_MAX_DEPTH or ((len(control) - 1) % 32) != 0:
        return False, "SCRIPT_ERR_TAPROOT_WRONG_CONTROL_SIZE"
    if (control[0] & 1) == 0:
        return False, "SCRIPT_ERR_P2MR_CONTROL_BIT"
    leaf_ver = control[0] & 0xFE
    node = tapleaf_hash(leaf_ver, script)
    branch = control[1:]
    for i in range(0, len(branch), 32):
        node = tapbranch_hash(node, branch[i : i + 32])
    if node != spk[2:]:
        return False, "SCRIPT_ERR_WITNESS_PROGRAM_MISMATCH"
    if len(control) == 1:
        return True, "CONSENSUS_OK(depth_0_upgradable)"
    if leaf_ver == P2MR_LEAF_PQC:
        return True, "CONSENSUS_OK(0xc2_PQC)"
    if leaf_ver == P2MR_LEAF_ECC:
        return True, "CONSENSUS_OK(0xc4_ECC)"
    if leaf_ver == P2MR_LEAF_TAPSCRIPT:
        return True, "CONSENSUS_OK(0xc0_HashCover_Tapscript_or_upgradable)"
    return True, f"CONSENSUS_OK(0x{leaf_ver:02x}_upgradable)"


def main() -> None:
    script = b"\x51"  # OP_TRUE (valid minimal witness script)
    sibling = hashlib.sha256(b"sibling_leaf").digest()

    vectors: List[Tuple[str, bytes, bytes, bytes, bool, bool]] = []

    # 1. Valid 0xc2 PQC depth-1 spend
    lh_c2 = tapleaf_hash(0xC2, script)
    vectors.append(("0xc2_pqc_depth1", make_p2mr_spk(tapbranch_hash(lh_c2, sibling)), script, bytes([0xC2 | 1]) + sibling, True, True))

    # 2. Valid 0xc4 ECC depth-1 spend
    lh_c4 = tapleaf_hash(0xC4, script)
    vectors.append(("0xc4_ecc_depth1", make_p2mr_spk(tapbranch_hash(lh_c4, sibling)), script, bytes([0xC4 | 1]) + sibling, True, True))

    # 3. Valid 0xc0 BIP 360 0.13 / HashCover Tapscript depth-1 spend
    lh_c0 = tapleaf_hash(0xC0, script)
    vectors.append(("0xc0_tapscript_depth1", make_p2mr_spk(tapbranch_hash(lh_c0, sibling)), script, bytes([0xC0 | 1]) + sibling, True, False))

    # 4. Valid 0xc6 upgradable leaf version depth-1 spend
    lh_c6 = tapleaf_hash(0xC6, script)
    vectors.append(("0xc6_upgradable_depth1", make_p2mr_spk(tapbranch_hash(lh_c6, sibling)), script, bytes([0xC6 | 1]) + sibling, True, False))

    # 5. Valid depth-0 spend (1-byte control block)
    vectors.append(("0xc2_depth0", make_p2mr_spk(lh_c2), script, bytes([0xC2 | 1]), True, False))

    # 6. Negative control: invalid parity bit (0xc2 instead of 0xc3)
    vectors.append(("bad_parity_even_0xc2", make_p2mr_spk(tapbranch_hash(lh_c2, sibling)), script, bytes([0xC2]) + sibling, False, False))

    # 7. Negative control: wrong Merkle root
    vectors.append(("bad_root_0xc2", make_p2mr_spk(b"\x00" * 32), script, bytes([0xC2 | 1]) + sibling, False, False))

    print("=== P2MR PSBT Commitment Verification: bitcoin-dev vs rust-miniscript-dev ===")
    for name, spk, sc, cb, exp_cons, exp_ms in vectors:
        ok_c, msg_c = verify_p2mr_commitment_consensus(spk, sc, cb)
        ok_m, msg_m = verify_p2mr_commitment_miniscript(spk, sc, cb)
        print(f"{name:24s} | bitcoin-dev={str(ok_c):5s} ({msg_c}) | miniscript={str(ok_m):5s} ({msg_m})")
        assert ok_c is exp_cons, f"{name}: consensus mismatch"
        assert ok_m is exp_ms, f"{name}: miniscript mismatch"

    print("\nALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
