#!/usr/bin/env python3
"""Clean-room stdlib verification of CScriptNum encoding and 4-byte overflow
for AbsLockTime boundary values 0x7fffffff (2147483647) vs 0x80000000 (2147483648).
"""


def write_scriptint(n: int) -> bytes:
    """Minimal signed little-endian CScriptNum encoding (bitcoin 0.32.6 write_scriptint)."""
    if n == 0:
        return b""
    neg = n < 0
    a = abs(n)
    out = bytearray()
    while a > 0xFF:
        out.append(a & 0xFF)
        a >>= 8
    if a & 0x80:
        out.append(a)
        out.append(0x80 if neg else 0x00)
    else:
        out.append(a | (0x80 if neg else 0x00))
    return bytes(out)


def read_scriptint(v: bytes, max_num_size: int = 4) -> int:
    """Minimal CScriptNum decoder (bitcoin 0.32.6 read_scriptint / bitcoin-dev CScriptNum)."""
    if not v:
        return 0
    if len(v) > max_num_size:
        raise OverflowError(f"len={len(v)} > max_num_size={max_num_size}")
    if (v[-1] & 0x7F) == 0:
        if len(v) <= 1 or (v[-2] & 0x80) == 0:
            raise ValueError("NonMinimalPush")
    val = 0
    for i, b in enumerate(v):
        val |= b << (8 * i)
    if v[-1] & 0x80:
        val &= ~(0x80 << (8 * (len(v) - 1)))
        return -val
    return val


def main() -> None:
    OP_CLTV = 0xB1
    OP_0NOTEQUAL = 0x92

    for n in (0x7FFF_FFFF, 0x8000_0000):
        raw = write_scriptint(n)
        after_script = bytes([len(raw)]) + raw + bytes([OP_CLTV])
        n_after_script = after_script + bytes([OP_0NOTEQUAL])
        cltv_val = read_scriptint(raw, max_num_size=5)
        try:
            lex_val = read_scriptint(raw, max_num_size=4)
            max4_status = f"OK ({lex_val})"
        except OverflowError as exc:
            max4_status = f"ERROR: NumericOverflow / script number overflow ({exc})"

        print(f"n = {n} (0x{n:08x})")
        print(f"  CScriptNum bytes    : {raw.hex()} ({len(raw)} bytes)")
        print(f"  after(n) script     : {after_script.hex()} ({len(after_script)} bytes)")
        print(f"  n:after(n) script   : {n_after_script.hex()} ({len(n_after_script)} bytes)")
        print(f"  OP_CLTV (max=5)     : OK ({cltv_val})")
        print(f"  lex/0NOTEQUAL/BOOL* : {max4_status}")

    assert len(write_scriptint(0x7FFF_FFFF)) == 4
    assert read_scriptint(write_scriptint(0x7FFF_FFFF), 4) == 0x7FFF_FFFF
    assert len(write_scriptint(0x8000_0000)) == 5
    assert read_scriptint(write_scriptint(0x8000_0000), 5) == 0x8000_0000
    try:
        read_scriptint(write_scriptint(0x8000_0000), 4)
        raise AssertionError("expected 4-byte overflow for 0x80000000")
    except OverflowError:
        pass
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
