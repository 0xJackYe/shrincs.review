"""Cross-check the C reader with independent whole-record R1 field slices."""
import ctypes as ct
import os
from pathlib import Path
import shlex
from struct import pack
import subprocess
import tempfile


def schedule(d):
    # (role, length). The indicator is a separate one-byte dispatch.
    yield "R", 16
    if d:
        yield "index", min(8, (((1 << d) - 1).bit_length() + 7) // 8)
        yield "counter", 2
        for i in range(32):
            yield f"WOTS+C/{i}", 16
        for i in range(d):
            yield f"FXMSS/{i}", 16
    else:
        for tree in range(10):
            yield f"FORS/{tree}/preimage", 16
            for level in range(13):
                yield f"FORS/{tree}/path/{level}", 16
        for layer in range(5):
            for i in range(35):
                yield f"XMSS/{layer}/chain/{i}", 16
            for level in range(9):
                yield f"XMSS/{layer}/path/{level}", 16


def example(d, use_max):
    # Artificial payloads for framing only. They carry no cryptographic meaning.
    buf = bytearray([255 - d])
    events = bytearray()
    for j, (role, length) in enumerate(schedule(d)):
        field = bytes((23 * d + 17 * j + i + use_max) % 256 for i in range(length))
        if role == "index":
            v = min(2**d, 2**64) - 1 if use_max else 0
            field = v.to_bytes(length, "big")
        buf.extend(field)
        events.extend(pack(">HBHB16s", len(buf), 255 - d, j, length, field))
    assert len(buf) == (531 + (min(d, 64) + 7) // 8 + 16 * d if d else 5777)
    return bytes(buf), bytes(events)


def run(folder, mode):
    name = Path(folder) / "test.so"
    flags = shlex.split(os.environ.get("CFLAGS", ""))
    build = [os.environ.get("CC", "cc"), "-std=c99", "-pedantic", "-Werror",
             "-Wconversion", "-Wall", "-Wextra", "-fPIC", "-shared", *flags, *mode,
             "probe.c", "-o", str(name)]
    subprocess.run(build, check=True, cwd=Path(__file__).resolve().parent)
    lib = ct.CDLL(str(name))
    lib.check_codes.argtypes = []
    lib.check_codes.restype = ct.c_uint
    lib.trace.argtypes = (ct.c_char_p, ct.c_uint, ct.POINTER(ct.c_ubyte))
    lib.trace.restype = ct.c_int
    lib.index_octet.argtypes = (ct.c_ubyte, ct.c_ubyte)
    lib.index_octet.restype = ct.c_int

    tags = sum(len(list(schedule(d))) for d in range(256))
    assert lib.check_codes() == tags * 16
    wide = sum(width == 16 for d in range(256) for _, width in schedule(d))
    assert wide == 361 + 255*33 + 255*256//2 == 41416
    assert 2**135 < wide * 256**15 < 2**136
    lib.check_labels.argtypes = []
    lib.check_labels.restype = ct.c_ulong
    continuations = lib.check_labels()
    assert continuations == wide * 3 * 256
    print(f"{mode[0]}: {wide} 16-byte positions, {continuations} labelled continuations")
    splits = fields = records = indexes = 0
    for depth in range(256):
        for maximum in (0, 1):
            src, expected = example(depth, maximum)
            out = (ct.c_ubyte * (22 * 361))()
            n = lib.trace(src, len(src), out)
            assert n > 0 and bytes(out[:22*n]) == expected, (depth, maximum, n)
            fields += n
            splits += len(src)
            records += 1
        if depth:
            width = (min(depth, 64) + 7) // 8
            for first in range(256):
                largest = int.from_bytes(bytes([first]) + bytes([255])*(width-1), "big")
                assert lib.index_octet(255-depth, first) == (largest < 2**depth)
                indexes += 1
    print(f"{mode[0]}: {records} records, {fields} fields, {splits} proper prefixes, "
          f"{records * 256} one-byte extensions, {indexes} index cases, "
          f"{16 * tags} position/fill pairs")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for options in (["-O2"], ["-O1", "-fsanitize=undefined",
                              "-fsanitize-undefined-trap-on-error"]):
        with tempfile.TemporaryDirectory() as root:
            run(root, options)
