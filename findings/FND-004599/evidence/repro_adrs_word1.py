#!/usr/bin/env python3
"""Clean-room verification of Family B ADRS Table 1 word1 contradictions.

Tests the three ADRS types where Table 1 in shrincs_spec/content/5-functions-and-addresses.tex
(lines 177, 184, 188) specifies a non-zero word1 (bytes [20:24]), contradicting Sections 7-9
and the pinned Family B implementations (shrincs-rs, shrincs-c, shrincs-cpp):
  - 0x02 SF_TREE:  Table 1 puts `keypair` in word1; 8-uxmss.tex leaves word1 = 0.
  - 0x0D SL_TREE:  Table 1 puts `keypair` in word1; 7-xmss.tex leaves word1 = 0.
  - 0x09 PORS_PRF: Table 1 puts `tree_idx` in word1; 9-pors.tex sets word1 = 0.
"""
import hashlib
import struct

N = 16
SF_TREE = 0x02
PORS_HASH = 0x06
PORS_PRF = 0x09
SL_TREE = 0x0D


def new_adrs() -> bytearray:
    return bytearray(32)


def set_layer(adrs: bytearray, layer: int) -> None:
    adrs[0:4] = struct.pack(">I", layer)


def set_tree(adrs: bytearray, tree_addr: int) -> None:
    adrs[4:16] = tree_addr.to_bytes(12, "big")


def set_type_and_clear(adrs: bytearray, ty: int) -> None:
    adrs[16:20] = struct.pack(">I", ty)
    adrs[20:32] = b"\x00" * 12


def set_word1(adrs: bytearray, val: int) -> None:
    adrs[20:24] = struct.pack(">I", val)


def set_tree_height(adrs: bytearray, height: int) -> None:
    adrs[24:28] = struct.pack(">I", height)


def set_tree_index(adrs: bytearray, index: int) -> None:
    adrs[28:32] = struct.pack(">I", index)


def tw(pk_seed: bytes, adrs: bytearray, msg: bytes) -> bytes:
    assert len(pk_seed) == N and len(adrs) == 32
    return hashlib.sha256(pk_seed + b"\x00" * 48 + bytes(adrs) + msg).digest()[:N]


def mock_leaf(tag: bytes, idx: int) -> bytes:
    return hashlib.sha256(tag + struct.pack(">I", idx)).digest()[:N]


def test_sf_tree(pk_seed: bytes, hsf: int = 3) -> None:
    """Right-skewed UXMSS tree of height hsf (hsf + 1 leaves, q in 1..hsf+1)."""
    leaves = {q: mock_leaf(b"sf-leaf", q) for q in range(1, hsf + 2)}

    def uxmss_treehash(level: int) -> bytes:
        left = leaves[level + 1]
        right = leaves[hsf + 1] if level == hsf - 1 else uxmss_treehash(level + 1)
        adrs = new_adrs()
        set_type_and_clear(adrs, SF_TREE)
        set_tree_height(adrs, hsf - level)
        set_tree_index(adrs, 0)
        return tw(pk_seed, adrs, left + right)

    pk_sf = uxmss_treehash(0)

    def uxmss_auth_path(q: int) -> list[bytes]:
        if q <= hsf:
            first = leaves[hsf + 1] if q == hsf else uxmss_treehash(q)
            return [first] + [leaves[q - i] for i in range(1, q)]
        return [leaves[hsf - i] for i in range(hsf)]

    def uxmss_recover(q: int, auth: list[bytes], table1_word1: bool) -> bytes:
        node = leaves[q]
        adrs = new_adrs()
        set_type_and_clear(adrs, SF_TREE)
        if table1_word1:
            set_word1(adrs, q)
        if q <= hsf:
            set_tree_height(adrs, hsf - (q - 1))
            set_tree_index(adrs, 0)
            node = tw(pk_seed, adrs, node + auth[0])
            for i in range(1, q):
                set_tree_height(adrs, hsf - (q - 1 - i))
                set_tree_index(adrs, 0)
                node = tw(pk_seed, adrs, auth[i] + node)
        else:
            for i in range(hsf):
                set_tree_height(adrs, i + 1)
                set_tree_index(adrs, 0)
                node = tw(pk_seed, adrs, auth[i] + node)
        return node

    pass_algo = 0
    pass_table1 = 0
    print(f"=== 1. SF_TREE (0x02), hsf={hsf}, PK.sf={pk_sf.hex()} ===")
    for q in range(1, hsf + 2):
        auth = uxmss_auth_path(q)
        r_algo = uxmss_recover(q, auth, table1_word1=False)
        r_tab1 = uxmss_recover(q, auth, table1_word1=True)
        ok_a = r_algo == pk_sf
        ok_t = r_tab1 == pk_sf
        pass_algo += int(ok_a)
        pass_table1 += int(ok_t)
        print(f"  q={q}: word1=0 -> {'MATCH' if ok_a else 'MISMATCH'} ({r_algo.hex()}); "
              f"word1=keypair({q}) -> {'MATCH' if ok_t else 'MISMATCH'} ({r_tab1.hex()})")
    assert pass_algo == hsf + 1 and pass_table1 == 0
    print(f"  Summary: word1=0 passes {pass_algo}/{hsf+1}; Table 1 word1=keypair passes {pass_table1}/{hsf+1}")


def test_sl_tree(pk_seed: bytes, h_prime: int = 2) -> None:
    """Balanced XMSS tree of height h_prime (2^h_prime leaves, idx in 0..2^h_prime-1)."""
    n_leaves = 1 << h_prime
    leaves = [mock_leaf(b"sl-leaf", i) for i in range(n_leaves)]

    def xmss_treehash(height: int, start_idx: int) -> bytes:
        if height == 0:
            return leaves[start_idx]
        left = xmss_treehash(height - 1, start_idx)
        right = xmss_treehash(height - 1, start_idx + (1 << (height - 1)))
        adrs = new_adrs()
        set_type_and_clear(adrs, SL_TREE)
        set_tree_height(adrs, height)
        set_tree_index(adrs, start_idx >> height)
        return tw(pk_seed, adrs, left + right)

    root = xmss_treehash(h_prime, 0)

    def xmss_auth(idx: int) -> list[bytes]:
        return [
            xmss_treehash(h, (idx ^ (1 << h)) & (0xFFFFFFFF << h))
            for h in range(h_prime)
        ]

    def xmss_recover(idx: int, auth: list[bytes], table1_word1: bool) -> bytes:
        node = leaves[idx]
        cur = idx
        adrs = new_adrs()
        for h in range(h_prime):
            set_type_and_clear(adrs, SL_TREE)
            if table1_word1:
                set_word1(adrs, idx)
            set_tree_height(adrs, h + 1)
            set_tree_index(adrs, cur >> 1)
            if (cur & 1) == 0:
                node = tw(pk_seed, adrs, node + auth[h])
            else:
                node = tw(pk_seed, adrs, auth[h] + node)
            cur >>= 1
        return node

    pass_algo = 0
    pass_table1 = 0
    print(f"\n=== 2. SL_TREE (0x0D), h'={h_prime}, root={root.hex()} ===")
    for idx in range(n_leaves):
        auth = xmss_auth(idx)
        r_algo = xmss_recover(idx, auth, table1_word1=False)
        r_tab1 = xmss_recover(idx, auth, table1_word1=True)
        ok_a = r_algo == root
        ok_t = r_tab1 == root
        pass_algo += int(ok_a)
        pass_table1 += int(ok_t)
        print(f"  idx={idx}: word1=0 -> {'MATCH' if ok_a else 'MISMATCH'} ({r_algo.hex()}); "
              f"word1=keypair({idx}) -> {'MATCH' if ok_t else 'MISMATCH'} ({r_tab1.hex()})")
    assert pass_algo == n_leaves and pass_table1 == 1
    print(f"  Summary: word1=0 passes {pass_algo}/{n_leaves}; Table 1 word1=keypair passes {pass_table1}/{n_leaves} (only idx=0)")


def test_pors_prf(pk_seed: bytes, sk_seed: bytes) -> None:
    """Compare PORS_PRF secret derivation with word1=0 (Sec 9.6 / code) vs word1=tree_idx (Table 1)."""
    print("\n=== 3. PORS_PRF (0x09) secret derivation ===")
    for tree_idx, leaf_idx in [(0, 42), (1, 42), (15423898, 7)]:
        adrs_algo = new_adrs()
        set_tree(adrs_algo, tree_idx)
        set_type_and_clear(adrs_algo, PORS_PRF)
        set_word1(adrs_algo, 0)
        set_tree_index(adrs_algo, leaf_idx)
        sk_algo = tw(pk_seed, adrs_algo, sk_seed)

        adrs_tab1 = new_adrs()
        set_tree(adrs_tab1, tree_idx)
        set_type_and_clear(adrs_tab1, PORS_PRF)
        set_word1(adrs_tab1, tree_idx)
        set_tree_index(adrs_tab1, leaf_idx)
        sk_tab1 = tw(pk_seed, adrs_tab1, sk_seed)

        same = sk_algo == sk_tab1
        print(f"  tree_idx={tree_idx}, leaf_idx={leaf_idx}: "
              f"word1=0 -> {sk_algo.hex()}; word1=tree_idx -> {sk_tab1.hex()} "
              f"({'SAME' if same else 'DIFFERENT'})")
        assert same == (tree_idx == 0)


if __name__ == "__main__":
    pk_seed = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
    sk_seed = bytes.fromhex("101112131415161718191a1b1c1d1e1f")
    test_sf_tree(pk_seed, hsf=3)
    test_sl_tree(pk_seed, h_prime=2)
    test_pors_prf(pk_seed, sk_seed)
    print("\nALL ASSERTIONS PASSED.")
