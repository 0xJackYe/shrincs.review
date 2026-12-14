#!/usr/bin/env python3
"""Model of the Offloading hash in docs/state.md. Uses only the Python standard library.

The guide hashes a counter packet and a pair of merkle-node hashes with one hash,
then repeats the path step as many times as the host sends. This script checks
that procedure. It does not import or run any upstream file.
"""
import hashlib

def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()

def h(data: bytes, n: int) -> bytes:
    return sha256(data)[:n]

def fold(start: bytes, siblings: list[bytes], n: int) -> bytes:
    """All-equal trees only: both orders hash the same pair of equal inputs."""
    x = start
    for s in siblings:
        x = h(s + x, n)
    return x

def fold_sided(start: bytes, steps: list[tuple[str, bytes]], n: int) -> bytes:
    x = start
    for side, s in steps:
        x = h(s + x, n) if side == "L" else h(x + s, n)
    return x

def zero_tree(depth: int, packet_len: int, n: int) -> list[bytes]:
    """Z[0] hashes an all-zero packet. Z[i+1] hashes Z[i] concatenated with itself."""
    z = [h(bytes(packet_len), n)]
    for _ in range(depth):
        z.append(h(z[-1] + z[-1], n))
    return z

def separated_root_matches(depth: int, packet_len: int, n: int) -> bool:
    """Leaf prefix 0x00, inner prefix 0x01. Shorter path of the node pair."""
    def hl(data: bytes) -> bytes:
        return h(b"\x00" + data, n)
    def hi(left: bytes, right: bytes) -> bytes:
        return h(b"\x01" + left + right, n)
    z = [hl(bytes(packet_len))]
    for _ in range(depth):
        z.append(hi(z[-1], z[-1]))
    x = hl(z[0] + z[0])
    for i in range(1, depth):
        x = hi(x, z[i])
    return x == z[depth]

def report_zero(depth: int, packet_len: int, n: int) -> None:
    z = zero_tree(depth, packet_len, n)
    root = z[depth]
    honest = fold(z[0], z[0:depth], n)
    forged = z[0] + z[0]
    shorter = fold(h(forged, n), z[1:depth], n)
    fixed = fold(h(forged, n), z[0:depth], n)
    zero_bytes = sum((z[i] + z[i]).count(0) for i in range(depth))
    print(f"zero depth={depth} packet_len={packet_len} hash_len={n}")
    print(f"  honest_{depth}_matches={honest == root}")
    print(f"  forged_len={len(forged)} shorter_siblings={depth - 1} shorter_matches={shorter == root}")
    print(f"  fixed_{depth}_matches={fixed == root}")
    print(f"  domain_sep_shorter_matches={separated_root_matches(depth, packet_len, n)}")
    print(f"  forged_is_zero_packet={forged == bytes(packet_len)}")
    print(f"  forged_head={forged[:8].hex()}")
    print(f"  zero_bytes_among_{depth}_distinct_pairs={zero_bytes}")

def mixed(depth: int, n: int = 32) -> None:
    """Packet 0 holds next-counter 1 (counter 0 already used). Other packets differ."""
    count = 1 << depth
    packets = []
    for i in range(count):
        p = bytearray(32)
        if i == 0:
            p[0] = 1
        else:
            p[0] = i & 0xFF
            p[1] = (i >> 8) & 0xFF
            p[2] = 0xA5
        packets.append(bytes(p))
    level = [h(p, n) for p in packets]
    levels = [level]
    while len(level) > 1:
        level = [h(level[i] + level[i + 1], n) for i in range(0, len(level), 2)]
        levels.append(level)
    root = levels[-1][0]

    def steps_from(start_level: int, index: int) -> list[tuple[str, bytes]]:
        sibs = []
        for level_i in levels[start_level:-1]:
            if index % 2 == 0:
                sibs.append(("R", level_i[index + 1]))
            else:
                sibs.append(("L", level_i[index - 1]))
            index //= 2
        return sibs

    honest = fold_sided(h(packets[0], n), steps_from(0, 0), n)
    hits = 0
    early = 0
    nodes = 0
    zero_bytes = 0
    sample = None
    for d in range(len(levels) - 1):
        level = levels[d]
        for i in range(0, len(level), 2):
            nodes += 1
            pair = level[i] + level[i + 1]
            zero_bytes += pair.count(0)
            if 0 in pair:
                hits += 1
            if 0 in pair[:32]:
                early += 1
            if sample is None and 0 in pair[:32]:
                parent = i // 2
                opened = fold_sided(h(pair, n), steps_from(d + 1, parent), n)
                sample = (d, parent, pair.index(0), len(steps_from(d + 1, parent)), opened == root)
    print(f"mixed depth={depth} hash_len={n} leaves={count}")
    print(f"  honest_matches={honest == root} honest_siblings={depth}")
    print(f"  internal_nodes={nodes} nodes_whose_pair_contains_0={hits} nodes_with_0_in_first_32={early} zero_byte_occurrences={zero_bytes}")
    print(f"  sample_level_parent_offset_siblings_matches={sample}")
    if sample is not None:
        d, parent, _off, _slen, _ok = sample
        pair = levels[d][parent * 2] + levels[d][parent * 2 + 1]
        parent_hash = levels[d + 1][parent]
        pad = [("L", levels[0][1])] * (depth - sample[3])
        forced = fold_sided(h(pair, n), pad + steps_from(d + 1, parent), n)
        print(f"  raw_hash_equals_parent={h(pair, n) == parent_hash}")
        print(f"  leaf_prefix_equals_parent={h(bytes([0]) + pair, n) == parent_hash}")
        print(f"  forced_{depth}_matches={forced == root}")

def main() -> None:
    report_zero(27, 32, 32)
    report_zero(27, 64, 32)
    report_zero(27, 32, 16)
    mixed(10, 32)
    mixed(10, 16)
    internal = (1 << 27) - 1
    print(f"depth27_internal_nodes={internal}")
    print(f"depth27_expected_offsets_per_byte_64byte_pair={(internal * 64) / 256:.1f}")
    print(f"depth27_expected_offsets_per_byte_32byte_pair={(internal * 32) / 256:.1f}")

if __name__ == "__main__":
    main()
