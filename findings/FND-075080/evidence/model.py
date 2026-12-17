#!/usr/bin/env python3
"""Own checks for TASK-058593 (aws-lc 3b08e1a9, P-521).

Reads the P-521 order from crypto/fipsmodule/ec/builtin_curves.h (path given
on the command line) and models, from the C source as read, three things:

  A. bn_range_to_mask / bn_rand_range_words: mask, kept bits, acceptance.
  B. SHA512_Update / sha512_final_impl buffer handling in ECDSA_do_sign:
     which bytes of the hashed private-scalar words are still in the
     context's 128-byte block buffer after SHA512_Final, per digest length.
  C. scalar_rwnaf (window 5, 521 bits): the stored digits rebuild k | 1.

Standard library only. No upstream code is built or run.
"""
import random
import re
import sys

N_PUBLISHED = int(
    "01FF" "FFFFFFFF" "FFFFFFFF" "FFFFFFFF" "FFFFFFFF" "FFFFFFFF" "FFFFFFFF"
    "FFFFFFFF" "FFFFFFFA" "51868783" "BF2F966B" "7FCC0148" "F709A5D0"
    "3BB5C9B8" "899C47AE" "BB6FB71E" "91386409", 16)


def parse_orders(path):
    text = open(path, encoding="utf-8").read()
    out = {}
    for bits in (64, 32):
        m = re.search(r"static const uint%d_t kP521Order\[\] = \{([^}]*)\}" % bits, text)
        words = [int(w, 16) for w in re.findall(r"0x[0-9a-fA-F]+", m.group(1))]
        out[bits] = words
    return out


def words_to_int(words, bits):
    return sum(w << (bits * i) for i, w in enumerate(words))


def range_to_mask(max_exclusive, word_bits):
    # bn_range_to_mask, random.c L116-143
    words = len(max_exclusive)
    while words > 0 and max_exclusive[words - 1] == 0:
        words -= 1
    mask = max_exclusive[words - 1]
    for s in (1, 2, 4, 8, 16, 32):
        if s < word_bits:
            mask |= mask >> s
    return words, mask


def part_a(orders):
    print("== A. sampler (bn_rand_range_words) ==")
    for bits in (64, 32):
        w = orders[bits]
        n = words_to_int(w, bits)
        assert n == N_PUBLISHED, "order constant differs from the published value"
        words, mask = range_to_mask(w, bits)
        kept = (words - 1) * bits + mask.bit_length()
        print(f"{bits}-bit words: width {len(w)}, words used {words}, top-word mask {mask:#x}, "
              f"random bits kept {kept}, order bit length {n.bit_length()}")
    n = N_PUBLISHED
    reject = (1 << 521) - (n - 1)  # masked values outside [1, n)
    q_log2 = reject.bit_length() - 1 - 521
    print(f"per-draw rejection probability: {reject} / 2^521, about 2^{q_log2}")
    print(f"draw cap: count starts at 100 and is pre-decremented, so at most 99 draws; "
          f"chance all 99 are rejected is below 2^{99 * q_log2}")
    # Exhaustive toy check of the same accept/reject rule: every value in
    # [1, m) is hit by exactly one masked candidate, so the accepted output
    # is uniform on [1, m).
    for m in (0x1A5, 0x1FF, 0x101, 0x1C3):
        mask = (1 << m.bit_length()) - 1
        hits = {}
        for cand in range(1 << m.bit_length()):
            c = cand & mask
            if 1 <= c < m:
                hits[c] = hits.get(c, 0) + 1
        assert sorted(hits) == list(range(1, m)) and set(hits.values()) == {1}
    print("toy exhaustive check (9-bit orders 0x1a5, 0x1ff, 0x101, 0x1c3): every accepted value hit exactly once")


def sha512_residue(key_len, digest_len):
    """Return the set of key-byte indexes still in sha->p after Final."""
    p = [None] * 128
    num = 0

    def update(data):
        nonlocal num
        data = list(data)
        if not data:
            return
        if num != 0:
            n = 128 - num
            if len(data) < n:
                p[num:num + len(data)] = data
                num += len(data)
                return
            p[num:128] = data[:n]
            num = 0
            data = data[n:]
            # block processed; buffer contents unchanged
        if len(data) >= 128:
            data = data[(len(data) // 128) * 128:]
        if data:
            p[0:len(data)] = data
            num = len(data)

    update([("K", i) for i in range(key_len)])
    update([("D", i) for i in range(digest_len)])
    # sha512_final_impl, sha512.c L316-332
    n = num
    p[n] = ("PAD",)
    n += 1
    if n > 112:
        p[n:128] = [("Z",)] * (128 - n)
        n = 0
    p[n:112] = [("Z",)] * (112 - n)
    p[112:128] = [("LEN",)] * 16
    return {x[1] for x in p if x is not None and x[0] == "K"}


def part_b():
    print("== B. ECDSA_do_sign SHA512_CTX after SHA512_Final ==")
    for word_bits, width in ((64, 9), (32, 17)):
        key_len = width * word_bits // 8
        whole = []
        partial = []
        for d in range(0, 257):
            left = sha512_residue(key_len, d)
            sig = {i for i in left if i < 66}
            if len(sig) == 66:
                whole.append(d)
            elif sig:
                partial.append((d, len(sig)))
        lo, hi = whole[0], whole[-1]
        assert whole == list(range(lo, hi + 1))
        print(f"{word_bits}-bit build: hashed key words {key_len} bytes; all 66 significant key "
              f"bytes remain for digest lengths {lo}..{hi}; partial remainders: {partial or 'none'}")
        for name, d in (("SHA-1", 20), ("SHA-224", 28), ("SHA-256", 32), ("SHA-384", 48), ("SHA-512", 64)):
            left = len({i for i in sha512_residue(key_len, d) if i < 66})
            print(f"   {name:8s} digest {d:3d} bytes -> {left} of 66 key bytes remain")


def rwnaf(k, window_size=5, scalar_bits=521):
    # scalar_rwnaf, ec_nistp.c L283-305
    window_mask = (1 << (window_size + 1)) - 1
    window = (k & window_mask) | 1
    num_windows = -(-scalar_bits // window_size)
    out = []
    for i in range(num_windows - 1):
        d = (window & window_mask) - (1 << window_size)
        out.append(d)
        window = (window - d) >> window_size
        for j in range(1, window_size + 1):
            idx = (i + 1) * window_size + j
            if idx < scalar_bits:
                window |= ((k >> idx) & 1) << j
    out.append(window)
    return out


def part_c():
    print("== C. scalar_rwnaf digits in ec_nistp_scalar_mul_base ==")
    rng = random.Random(58593)
    n = N_PUBLISHED
    count = 0
    for t in range(4000):
        k = rng.randrange(1, n)
        if t < 4:
            k = (1, 2, n - 1, n - 2)[t]
        digits = rwnaf(k)
        assert len(digits) == 105
        assert all(d % 2 == 1 or d % 2 == -1 for d in digits[:-1])
        assert all(-31 <= d <= 31 for d in digits[:-1])
        assert sum(d << (5 * i) for i, d in enumerate(digits)) == k | 1
        count += 1
    print(f"{count} scalars (incl. 1, 2, n-1, n-2): 105 int16 digits each (210 bytes); "
          f"sum of d_i * 2^(5i) equals k | 1 every time; inner digits odd in [-31, 31]")


def main():
    orders = parse_orders(sys.argv[1])
    part_a(orders)
    part_b()
    part_c()


if __name__ == "__main__":
    main()
