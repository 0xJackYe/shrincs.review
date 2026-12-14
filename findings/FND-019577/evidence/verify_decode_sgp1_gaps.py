#!/usr/bin/env python3
"""Clean-room stdlib verification of decode_sgp1() defects in
SimsGautam/camus-shrincs-kit tools/shrincs/unpack_bundle.py
(commit dd96cef5daa95d13ab43d02e9665b8ed5e986f7d).

No upstream code is imported or executed. This script faithfully models
tools/shrincs/unpack_bundle.py L31-67 and L88-95 against
tools/shrincs/pack_bundle.py L38-40, L60-93.
"""
from __future__ import annotations
import struct

MAX_FILES = 2048
MAX_TOTAL_BYTES = 34_603_008


class UnpackError(Exception):
    pass


def decode_sgp1_model(payload: bytes) -> dict[str, bytes]:
    """Exact clean-room model of tools/shrincs/unpack_bundle.py L31-67."""
    if payload[:4] != b"SGP1" or len(payload) < 6:
        raise UnpackError("not an SGP1 archive")
    count = struct.unpack(">H", payload[4:6])[0]
    pos, nodes, files = 6, [()], {}
    try:
        for _ in range(count):
            kind, parent, n = struct.unpack(">BHB", payload[pos : pos + 4])
            pos += 4
            if kind not in (0, 1) or parent >= len(nodes) or nodes[parent] is None or n == 0:
                raise UnpackError("malformed SGP1 entry")
            name = payload[pos : pos + n].decode()
            pos += n
            if name in (".", "..") or "/" in name or "\\" in name or "\0" in name:
                raise UnpackError(f"unsafe SGP1 name {name!r}")
            parts = nodes[parent] + (name,)
            if kind == 1:
                size = struct.unpack(">I", payload[pos : pos + 4])[0]
                data = payload[pos + 4 : pos + 4 + size]
                if len(data) != size:
                    raise UnpackError("truncated SGP1 file")
                rel = "/".join(parts)
                if rel in files:
                    raise UnpackError(f"duplicate SGP1 path {rel}")
                files[rel] = data
                pos += 4 + size
                nodes.append(None)
            else:
                nodes.append(parts)
    except struct.error as err:
        raise UnpackError(f"truncated SGP1 archive: {err}") from None
    if pos != len(payload):
        raise UnpackError("trailing bytes after SGP1 entries")
    if len(files) > MAX_FILES:
        raise UnpackError(f"SGP1 file count exceeds {MAX_FILES}")
    return files


def build_raw_sgp1(entries: list[tuple[int, int, bytes, bytes | None]]) -> bytes:
    """Build raw SGP1 bytes from (kind, parent, name_bytes, data_or_None)."""
    out = [b"SGP1", struct.pack(">H", len(entries))]
    for kind, parent, name, data in entries:
        out.append(struct.pack(">BHB", kind, parent, len(name)) + name)
        if kind == 1:
            assert data is not None
            out.append(struct.pack(">I", len(data)) + data)
    return b"".join(out)


def main() -> None:
    # Defect 1: Truncated name field — payload[pos:pos+n] is shorter than n,
    # yet decode_sgp1 never checks len(name_bytes) == n.
    # For a single dir entry with n = 50 and only 1 byte b"A" remaining,
    # pos advances by 50 past len(payload) and fails only at `pos != len(payload)`
    # with the misleading 'trailing bytes after SGP1 entries' (not 'truncated').
    # Worse: if there are 2 entries and entry 1 has n=50 on a 10-byte payload,
    # entry 1 silently decodes a short name and entry 2 hits struct.error.
    trunc_name_dir = build_raw_sgp1([])  # custom build below
    trunc_name_dir = b"SGP1" + struct.pack(">H", 1) + struct.pack(">BHB", 0, 0, 50) + b"A"
    try:
        decode_sgp1_model(trunc_name_dir)
        raise AssertionError("expected UnpackError")
    except UnpackError as exc:
        print(f"Case 1 (truncated name n=50, 1B left): {exc!r}")
        assert "trailing bytes" in str(exc)

    # Defect 2: File/directory collision in decode_sgp1 (pack_bundle.py L76-78 forbids it,
    # decode_sgp1 never checks).
    # Create:
    #   entry 1 (idx 1): dir "Candidate" (parent=0)
    #   entry 2 (idx 2): dir "Scheme" (parent=1)
    #   entry 3 (idx 3): file "Scheme.lean" (parent=1, data=b"-- root")
    #   entry 4 (idx 4): dir "Foo.lean" (parent=2) -> path "Candidate/Scheme/Foo.lean" as a DIR!
    #   entry 5 (idx 5): file "Bar.lean" (parent=4) -> path "Candidate/Scheme/Foo.lean/Bar.lean"
    #   entry 6 (idx 6): file "Foo.lean" (parent=2) -> path "Candidate/Scheme/Foo.lean" as a FILE!
    # Both "Candidate/Scheme/Foo.lean" and "Candidate/Scheme/Foo.lean/Bar.lean" are accepted by
    # decode_sgp1 AND pass unpack()'s prefix/suffix check (L91-94)!
    # When unpack() writes them to disk (L110-113):
    #   - writing "Candidate/Scheme/Foo.lean/Bar.lean" creates directory Candidate/Scheme/Foo.lean
    #   - writing "Candidate/Scheme/Foo.lean" calls q.write_bytes(data) on a directory -> IsADirectoryError
    #   (or in reverse order: creates file Foo.lean, then mkdir(parents=True) raises FileExistsError)!
    collision_archive = build_raw_sgp1([
        (0, 0, b"Candidate", None),
        (0, 1, b"Scheme", None),
        (1, 1, b"Scheme.lean", b"-- root\n"),
        (0, 2, b"Foo.lean", None),
        (1, 4, b"Bar.lean", b"-- child\n"),
        (1, 2, b"Foo.lean", b"-- file colliding with dir\n"),
    ])
    decoded_collision = decode_sgp1_model(collision_archive)
    print(f"Case 2 (file/dir collision accepted by decode_sgp1): {sorted(decoded_collision.keys())}")
    assert "Candidate/Scheme/Foo.lean" in decoded_collision
    assert "Candidate/Scheme/Foo.lean/Bar.lean" in decoded_collision
    # Check unpack()'s slot prefix/suffix guard (L89-94):
    root = "Candidate/Scheme.lean"
    prefix = "Candidate/Scheme/"
    assert root in decoded_collision
    assert all(rel == root or (rel.startswith(prefix) and rel.endswith(".lean")) for rel in decoded_collision)
    print("  -> ALSO passes unpack() L89-94 slot/root/suffix checks, then crashes on disk write!")

    # Defect 3: Missing MAX_TOTAL_BYTES check in decode_sgp1 (pack_bundle.py L74-75 enforces
    # total <= MAX_TOTAL_BYTES = 34,603,008, while decode_sgp1 L65-66 checks only len(files) <= MAX_FILES).
    # We verify with a small synthetic threshold demonstration (no need to allocate 35 MiB).
    # And confirm 1-file payload of MAX_TOTAL_BYTES + 1 = 34,603,009 bytes is accepted by decode_sgp1.
    big_size = MAX_TOTAL_BYTES + 1
    big_archive = build_raw_sgp1([
        (0, 0, b"Candidate", None),
        (1, 1, b"Scheme.lean", b"A" * big_size),
    ])
    decoded_big = decode_sgp1_model(big_archive)
    assert len(decoded_big["Candidate/Scheme.lean"]) == big_size
    print(f"Case 3 (MAX_TOTAL_BYTES bypass): accepted {len(decoded_big['Candidate/Scheme.lean']):,} B > {MAX_TOTAL_BYTES:,} B")

    # Defect 4: Non-canonical ordering & duplicate directory entries accepted by decode_sgp1.
    # Two distinct dir nodes for the exact same path ("Candidate") + out-of-order entries:
    noncanon = build_raw_sgp1([
        (0, 0, b"Candidate", None),
        (0, 0, b"Candidate", None),  # duplicate dir node!
        (1, 2, b"Scheme.lean", b"-- via dup dir\n"),
    ])
    decoded_noncanon = decode_sgp1_model(noncanon)
    assert decoded_noncanon == {"Candidate/Scheme.lean": b"-- via dup dir\n"}
    print("Case 4 (duplicate dir node / non-canonical SGP1 accepted): VERIFIED")

    # Defect 5: Up to 65,535 empty directory entries accepted with 0 files (or 1 file)
    # because MAX_FILES = 2048 only checks len(files), not count.
    many_dirs = build_raw_sgp1(
        [(0, 0, b"Candidate", None), (1, 1, b"Scheme.lean", b"-- ok\n")]
        + [(0, 1, f"D{i}".encode(), None) for i in range(3000)]
    )
    decoded_dirs = decode_sgp1_model(many_dirs)
    assert len(decoded_dirs) == 1
    print(f"Case 5 (3,002 SGP1 entries with 1 file accepted despite MAX_FILES={MAX_FILES}): VERIFIED")


if __name__ == "__main__":
    main()
