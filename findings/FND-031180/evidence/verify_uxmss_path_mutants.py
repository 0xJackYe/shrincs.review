#!/usr/bin/env python3
"""Clean-room stdlib check for FND-031180.

Models the UXMSS authentication-path fold in shrincs/unbalanced_xmss.simf
(L7-20, L36-41) of BlockstreamResearch/shrincs-simplicity-verifier at commit
9d3791a2331928d6596abf922c5125ffec58aeeb and tests three climbing mutants:
  1. swap_right_child:    L11 `true => (node, el)` instead of `(el, node)`
  2. no_height_increment: L17 drops `jet::add_32(tree_height, 1)`
  3. drop_last_leaf_207:  L36/L41 replaces `key_idx == 207` branch with `false`

Demonstrates that all three mutants produce the exact same root on the sole
shipped stateful witness (key_idx = 1, 1-node merkle_path) while failing on
multi-step stateful signatures (key_idx = 2..207).
"""

import hashlib
import struct

PK_SEED = bytes.fromhex("b635ef10af1b120cec1095d7745fec06")
SHIPPED_SIBLING = (278383999423802883450225662559784840723).to_bytes(16, "big")


def adrs_256(adrs_type: int, tree_height: int) -> bytes:
    return struct.pack(">IIQIIII", 0, 0, 0, adrs_type, 0, tree_height, 0)


def uxmss_climb(leaf: bytes, merkle_path: list[bytes], key_idx: int, mutant: str = "reference") -> bytes:
    # Matches shrincs/unbalanced_xmss.simf L36-41
    is_last = False if mutant == "drop_last_leaf_207" else (key_idx == 207)
    tree_height = 1 if is_last else (207 - key_idx)
    node = leaf
    is_right_child = is_last

    for el in merkle_path:
        if is_right_child:
            left, right = (node, el) if mutant == "swap_right_child" else (el, node)
        else:
            left, right = (node, el)
        # Matches midstate (pk_seed || 0^48) + adrs(type=2, tree_height) + (left || right)
        h = hashlib.sha256(PK_SEED + b"\x00" * 48 + adrs_256(2, tree_height) + left + right).digest()[:16]
        if mutant != "no_height_increment":
            tree_height += 1
        node = h
        is_right_child = True
    return node


def main() -> None:
    leaf = hashlib.sha256(b"synthetic-leaf-0").digest()[:16]
    mutants = ["swap_right_child", "no_height_increment", "drop_last_leaf_207"]

    # 1. Shipped witness shape: key_idx = 1, 1-element merkle_path
    ref_1 = uxmss_climb(leaf, [SHIPPED_SIBLING], key_idx=1)
    print(f"[key_idx=1, len(path)=1] reference root={ref_1.hex()}")
    for m in mutants:
        got = uxmss_climb(leaf, [SHIPPED_SIBLING], key_idx=1, mutant=m)
        assert got == ref_1, f"mutant {m} unexpectedly differed at key_idx=1"
        print(f"  mutant {m:20s}: MATCH (survives make test)")

    # 2. Multi-step signature: key_idx = 2, 2-element merkle_path
    path_2 = [hashlib.sha256(b"sib0").digest()[:16], hashlib.sha256(b"sib1").digest()[:16]]
    ref_2 = uxmss_climb(leaf, path_2, key_idx=2)
    for m in ["swap_right_child", "no_height_increment"]:
        got = uxmss_climb(leaf, path_2, key_idx=2, mutant=m)
        assert got != ref_2, f"mutant {m} unexpectedly matched at key_idx=2"
    print(f"[key_idx=2, len(path)=2] swap_right_child and no_height_increment both DIVERGE (ref={ref_2.hex()})")

    # 3. Last stateful leaf: key_idx = 207, 207-element merkle_path
    path_207 = [hashlib.sha256(f"sib-{i}".encode()).digest()[:16] for i in range(207)]
    ref_207 = uxmss_climb(leaf, path_207, key_idx=207)
    for m in mutants:
        got = uxmss_climb(leaf, path_207, key_idx=207, mutant=m)
        assert got != ref_207, f"mutant {m} unexpectedly matched at key_idx=207"
    print(f"[key_idx=207, len(path)=207] all 3 mutants DIVERGE (ref={ref_207.hex()})")


if __name__ == "__main__":
    main()
