#!/usr/bin/env python3
"""Clean-room verification of RFC 9496 decaf448 Appendix B.1/B.2/B.3 vector lengths
and Decode wrong-length bypasses (FND-086914).

Usage:
    python3 -I check_b2_lengths.py <path-to-draft-irtf-cfrg-ristretto255-decaf448.md>
"""
import hashlib
import re
import sys

P = (1 << 448) - (1 << 224) - 1
D = (-39081) % P
SQRT_MINUS_D = pow((-D) % P, (P + 1) // 4, P)
if SQRT_MINUS_D & 1:
    SQRT_MINUS_D = P - SQRT_MINUS_D
INVSQRT_MINUS_D = pow(SQRT_MINUS_D, -1, P)


def ct_abs(x: int) -> int:
    x %= P
    return P - x if (x & 1) else x


def sqrt_ratio_m1(u: int, v: int) -> tuple[bool, int]:
    u %= P
    v %= P
    r = (u * pow((u * v) % P, (P - 3) // 4, P)) % P
    return ((v * r * r) % P == u), ct_abs(r)


def decode_core(b56: bytes) -> tuple[bool, str]:
    s = int.from_bytes(b56, "little")
    if s >= P:
        return (False, "step1_noncanonical")
    if s & 1:
        return (False, "step2_negative")
    ss = (s * s) % P
    u1 = (1 + ss) % P
    u2 = (u1 * u1 - 4 * D * ss) % P
    was_sq, invsqrt = sqrt_ratio_m1(1, (u2 * u1 * u1) % P)
    if not was_sq:
        return (False, "step4_nonsquare")
    return (True, "ok")


def decode_strict(buf: bytes) -> tuple[bool, str]:
    if len(buf) != 56:
        return (False, "step1_length")
    return decode_core(buf)


def decode_bug_trailing(buf: bytes) -> tuple[bool, str]:
    if len(buf) < 56:
        return (False, "too_short")
    return decode_core(buf[:56])


def decode_bug_zeropad(buf: bytes) -> tuple[bool, str]:
    if len(buf) > 56:
        return (False, "too_long")
    return decode_core(buf.ljust(56, b"\x00"))


def parse_b1(lines: list[str]) -> list[bytes]:
    # Extract B[ 0]..B[15] entries inside Appendix B.1 (L1044-1075)
    vecs, cur = [], ""
    for l in lines[1043:1075]:
        m = re.match(r"^B\[\s*\d+\]:\s*(.+)$", l)
        if m:
            if cur:
                vecs.append(bytes.fromhex(cur))
            cur = m.group(1).replace(" ", "")
        else:
            s = l.strip()
            if s and re.fullmatch(r"[0-9a-fA-F ]+", s):
                cur += s.replace(" ", "")
    if cur:
        vecs.append(bytes.fromhex(cur))
    return vecs


def parse_b2(lines: list[str]) -> list[bytes]:
    vecs, cur = [], ""
    for l in lines[1082:1149]:
        s = l.strip()
        if not s or s.startswith("#") or s.startswith("```"):
            if cur:
                vecs.append(bytes.fromhex(cur))
                cur = ""
        else:
            cur += s.replace(" ", "")
    if cur:
        vecs.append(bytes.fromhex(cur))
    return vecs


def parse_b3(lines: list[str]) -> tuple[list[bytes], list[bytes]]:
    ins, outs, cur, mode = [], [], "", None
    for l in lines[1150:1205]:
        s = l.strip()
        if s.startswith("I:"):
            if mode == "O" and cur:
                outs.append(bytes.fromhex(cur))
            mode, cur = "I", s[2:].strip().replace(" ", "")
        elif s.startswith("O:"):
            if mode == "I" and cur:
                ins.append(bytes.fromhex(cur))
            mode, cur = "O", s[2:].strip().replace(" ", "")
        elif s and not s.startswith("```") and mode in ("I", "O") and re.fullmatch(r"[0-9a-fA-F ]+", s):
            cur += s.replace(" ", "")
    if mode == "O" and cur:
        outs.append(bytes.fromhex(cur))
    return ins, outs


def main() -> None:
    raw = open(sys.argv[1], "rb").read()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    lines = raw.decode("utf-8").splitlines()
    print(f"blob_sha1: {blob} ({len(lines)} lines)")

    b1 = parse_b1(lines)
    b2 = parse_b2(lines)
    b3_in, b3_out = parse_b3(lines)
    print(f"Appendix B.1 valid vectors:   {len(b1)}, byte_lengths={sorted(set(len(v) for v in b1))}")
    print(f"Appendix B.2 invalid vectors: {len(b2)}, byte_lengths={sorted(set(len(v) for v in b2))}")
    print(f"Appendix B.3 MAP vectors:     {len(b3_in)}, I_lens={sorted(set(len(v) for v in b3_in))}, O_lens={sorted(set(len(v) for v in b3_out))}")

    assert len(b1) == 16 and all(len(v) == 56 for v in b1)
    assert len(b2) == 21 and all(len(v) == 56 for v in b2)
    assert len(b3_in) == 7 and all(len(v) == 112 for v in b3_in)
    assert len(b3_out) == 7 and all(len(v) == 56 for v in b3_out)

    # Breakdown of Appendix B.2 rejection causes under strict RFC 9496 Decode
    counts: dict[str, int] = {}
    for v in b2:
        ok, why = decode_strict(v)
        assert not ok
        counts[why] = counts.get(why, 0) + 1
    print(f"B.2 strict rejection breakdown: {counts}")

    # Test strict and both defective decoders on all 37 Decode vectors (16 valid + 21 invalid)
    for name, fn in [
        ("decode_strict", decode_strict),
        ("decode_bug_trailing", decode_bug_trailing),
        ("decode_bug_zeropad", decode_bug_zeropad),
    ]:
        ok_b1 = sum(1 for v in b1 if fn(v)[0])
        rej_b2 = sum(1 for v in b2 if not fn(v)[0])
        print(f"{name:20s}: B.1 valid={ok_b1}/16, B.2 rejected={rej_b2}/21 (total={ok_b1 + rej_b2}/37)")
        assert ok_b1 == 16 and rej_b2 == 21

    # Test wrong-length inputs (using valid 56-byte generator 1*G from B.1[1] and identity B.1[0])
    probes = [
        ("0B empty", b""),
        ("55B truncated identity", b1[0][:55]),
        ("57B identity + 0x00", b1[0] + b"\x00"),
        ("57B generator + 0xaa", b1[1] + b"\xaa"),
        ("64B generator + 8B pad", b1[1] + b"\xff" * 8),
    ]
    print("\nWrong-length probe acceptance (True = erroneously accepted):")
    for label, buf in probes:
        print(
            f"  {label:24s} (len={len(buf):2d}): "
            f"strict={decode_strict(buf)[0]!s:5s} "
            f"trailing_bug={decode_bug_trailing(buf)[0]!s:5s} "
            f"zeropad_bug={decode_bug_zeropad(buf)[0]!s:5s}"
        )


if __name__ == "__main__":
    main()
