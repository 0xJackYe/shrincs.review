#!/usr/bin/env python3
"""Clean-room reproduction of andrepatta/hashsig (da711b11) SHRIMPS DeviceID aliasing
and unnormalized FileStateIO path collision bypassing ErrDeviceInUse.

Mirrors:
- go/shrimps/shrimps.go: newSlotKey (L148-153), registry check (L300-307),
  reloadCounters (L502-513), persistState (L437-447)
- go/state/filestate/filestate.go: New (L33-38), WriteFile (L80-111)
"""
import hashlib, os, struct, tempfile, zlib

STATE_LEN = 32

def slot_key(seed: bytes, device_id: str) -> tuple[bytes, bytes]:
    return (seed, hashlib.sha256(device_id.encode("utf-8")).digest())

def write_file(path: str, body: bytes) -> None:
    crc = struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(body + crc)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)

def read_file(path: str) -> bytes:
    data = open(path, "rb").read()
    body, want = data[:-4], struct.unpack(">I", data[-4:])[0]
    assert (zlib.crc32(body) & 0xFFFFFFFF) == want, "CRC mismatch"
    assert len(body) == STATE_LEN
    return body

def main() -> None:
    seed = bytes(range(32))
    combined_root = hashlib.sha256(b"demo-combined-root").digest()[:16]

    with tempfile.TemporaryDirectory(prefix="shrimps_alias_") as td:
        registry: set[tuple[bytes, bytes]] = set()

        # Case 1: DeviceID whitespace/case alias + path normalization alias (./state vs state)
        dev_a, path_a = "phone", os.path.join(td, "wallet.state")
        dev_b, path_b = "phone ", os.path.join(td, ".", "wallet.state")

        sk_a = slot_key(seed, dev_a)
        sk_b = slot_key(seed, dev_b)
        assert sk_a != sk_b, "raw SHA-256 of unnormalized DeviceIDs differ"
        registry.add(sk_a)
        assert sk_b not in registry, "ErrDeviceInUse bypassed by DeviceID alias"
        registry.add(sk_b)

        # Case 2: Symlink path alias with distinct DeviceIDs
        sym_path = os.path.join(td, "device2.state")
        os.symlink(path_a, sym_path)
        dev_c = "tablet"
        sk_c = slot_key(seed, dev_c)
        assert sk_c not in registry, "ErrDeviceInUse bypassed across symlinked state path"
        registry.add(sk_c)

        # Initialize state file at counter=0
        write_file(path_a, struct.pack(">QQ", 0, 0) + combined_root)
        st_a, st_b, st_c = os.stat(path_a), os.stat(path_b), os.stat(sym_path)
        assert st_a.st_ino == st_b.st_ino == st_c.st_ino, "All three paths alias the same inode"

        # Demonstrate lost-update race when handle A and handle B reload before persisting
        # Handle A reloads counter=0, Handle B reloads counter=0 (independent per-Key mutexes)
        ctr_a = struct.unpack(">Q", read_file(path_a)[:8])[0]
        ctr_b = struct.unpack(">Q", read_file(path_b)[:8])[0]
        assert ctr_a == 0 and ctr_b == 0
        # Handle A persists counter=1; Handle B persists counter=1 on the exact same .tmp and state inode
        write_file(path_a, struct.pack(">QQ", ctr_a + 1, 0) + combined_root)
        write_file(path_b, struct.pack(">QQ", ctr_b + 1, 0) + combined_root)
        final_ctr = struct.unpack(">Q", read_file(path_a)[:8])[0]
        assert final_ctr == 1, f"Expected lost update (1 after 2 signs), got {final_ctr}"
        assert os.path.realpath(path_a + ".tmp") == os.path.realpath(path_b + ".tmp")

        print("PASS: DeviceID aliasing and path normalization bypass ErrDeviceInUse and collide on state/tmp:")
        print(f"  - slot(phone) != slot('phone '): {sk_a[1].hex()[:16]} != {sk_b[1].hex()[:16]}")
        print(f"  - shared inode across {os.path.basename(path_a)}, ./wallet.state, symlink: ino={st_a.st_ino}")
        print(f"  - 2 concurrent signs across aliased handles produced final DeviceCounter={final_ctr} (lost update)")

if __name__ == "__main__":
    main()
