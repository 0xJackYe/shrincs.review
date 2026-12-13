#!/usr/bin/env python3
"""Clean-room POSIX reproduction of rue-shrincs FileCounterStore::create_starting_at
0-byte / truncated file permanent wedge (TASK-022616).

Faithfully models Rigidity/rue-shrincs (commit fd732341731364bc2963dcf75276d983432d0a45):
  - driver/src/file_store.rs (blob 968a407a65d3857f772a94ba7a3fb9f4271c10fa) L116-186, L204-226, L266-302

No upstream Rust code or binaries are compiled or executed (protocol F2).
"""

from __future__ import annotations

import errno
import fcntl
import os
import stat
import tempfile
from pathlib import Path

MAGIC = "shrincs-counter-v1"
DUMMY_PK_HEX = "22" * 48


class StoreError(Exception):
    def __init__(self, kind: str, detail: str = "") -> None:
        super().__init__(f"{kind}({detail})" if detail else kind)
        self.kind = kind
        self.detail = detail


def with_suffix(path: Path, suffix: str) -> Path:
    return path.with_name(path.name + suffix)


def encode(pk_hex: str, nxt: int) -> bytes:
    return f"{MAGIC}\n{pk_hex}\n{nxt}\n".encode("ascii")


def decode(contents: str) -> tuple[str, int]:
    """Exact transcription of driver/src/file_store.rs L284-302."""
    lines = contents.splitlines()
    it = iter(lines)
    if next(it, None) != MAGIC:
        raise StoreError("CorruptStore", "missing header")
    key_hex = next(it, None)
    if key_hex is None:
        raise StoreError("CorruptStore", "missing public key")
    try:
        key_bytes = bytes.fromhex(key_hex)
    except ValueError:
        raise StoreError("CorruptStore", "public key is not hex")
    if len(key_bytes) != 48:
        raise StoreError("CorruptStore", "public key has the wrong length")
    nxt_str = next(it, None)
    if nxt_str is None:
        raise StoreError("CorruptStore", "missing counter")
    try:
        nxt = int(nxt_str)
        if nxt < 0 or nxt >= (1 << 64) or nxt_str.strip() != nxt_str:
            raise ValueError
    except ValueError:
        raise StoreError("CorruptStore", "counter is not a number")
    if next(it, None) is not None or not contents.endswith("\n"):
        raise StoreError("CorruptStore", "unexpected trailing data")
    return key_hex, nxt


def acquire_lock(path: Path) -> int:
    lock_path = with_suffix(path, ".lock")
    fd = os.open(lock_path, os.O_RDWR | os.O_CREAT, 0o666)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError as exc:
        os.close(fd)
        raise StoreError("StoreLocked", str(path)) from exc
    return fd


def create_starting_at(path: Path, pk_hex: str, nxt: int, crash_after_bytes: int | None = None) -> None:
    """Faithful POSIX model of FileCounterStore::create_starting_at (L116-147).
    If crash_after_bytes is set, simulates a crash / ENOSPC after writing that many bytes
    directly to <path> (closing fds without removing <path>, exactly as L126-136 does).
    """
    dir_path = Path(os.path.realpath(path.parent))
    dir_fd = os.open(dir_path, os.O_RDONLY)
    canon = dir_path / path.name
    lock_fd = acquire_lock(canon)
    try:
        try:
            fd = os.open(canon, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666)
        except FileExistsError as exc:
            raise StoreError("StoreExists", canon.name) from exc
        payload = encode(pk_hex, nxt)
        try:
            if crash_after_bytes is not None:
                if crash_after_bytes > 0:
                    os.write(fd, payload[:crash_after_bytes])
                raise StoreError("SimulatedCrashOrENOSPC", f"stopped after {crash_after_bytes}/{len(payload)} bytes")
            os.write(fd, payload)
            os.fsync(fd)
        finally:
            os.close(fd)
        os.fsync(dir_fd)
    finally:
        os.close(lock_fd)
        os.close(dir_fd)


def open_store(path: Path, pk_hex: str) -> int:
    """Faithful POSIX model of FileCounterStore::open (L153-186)."""
    dir_path = Path(os.path.realpath(path.parent))
    dir_fd = os.open(dir_path, os.O_RDONLY)
    canon = dir_path / path.name
    lock_fd = acquire_lock(canon)
    try:
        st = os.lstat(canon)
        if stat.S_ISLNK(st.st_mode):
            raise StoreError("StoreSymlink", canon.name)
        if not stat.S_ISREG(st.st_mode):
            raise StoreError("InvalidStorePath", canon.name)
        contents = canon.read_text(encoding="utf-8")
        stored_pk, nxt = decode(contents)
        if stored_pk != pk_hex:
            raise StoreError("StoreKeyMismatch")
        return nxt
    finally:
        os.close(lock_fd)
        os.close(dir_fd)


def create_atomic_fixed(path: Path, pk_hex: str, nxt: int, crash_after_bytes: int | None = None) -> None:
    """Proposed Unix fix: write+fsync <path>.tmp under .lock, then link(2) -> unlink(.tmp) -> fsync(dir)."""
    dir_path = Path(os.path.realpath(path.parent))
    dir_fd = os.open(dir_path, os.O_RDONLY)
    canon = dir_path / path.name
    lock_fd = acquire_lock(canon)
    temp = with_suffix(canon, ".tmp")
    try:
        try:
            os.unlink(temp)
        except FileNotFoundError:
            pass
        fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        payload = encode(pk_hex, nxt)
        try:
            if crash_after_bytes is not None:
                if crash_after_bytes > 0:
                    os.write(fd, payload[:crash_after_bytes])
                raise StoreError("SimulatedCrashOrENOSPC", f"stopped in .tmp after {crash_after_bytes}B")
            os.write(fd, payload)
            os.fsync(fd)
        finally:
            os.close(fd)
        try:
            os.link(temp, canon)
        except FileExistsError as exc:
            os.unlink(temp)
            raise StoreError("StoreExists", canon.name) from exc
        os.unlink(temp)
        os.fsync(dir_fd)
    finally:
        os.close(lock_fd)
        os.close(dir_fd)


def main() -> None:
    full = encode(DUMMY_PK_HEX, 0)
    print(f"Encoded counter file length for next=0: {len(full)} bytes")

    print("\n=== Control: normal create_starting_at(0) ===")
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "key.counter"
        create_starting_at(p, DUMMY_PK_HEX, 0)
        print(f"  open() -> next={open_store(p, DUMMY_PK_HEX)} (file size={p.stat().st_size}B)")
        try:
            create_starting_at(p, DUMMY_PK_HEX, 0)
        except StoreError as exc:
            print(f"  second create() -> Err({exc})")

    print("\n=== Wedge test: crash/ENOSPC at every prefix 0..len-1 (118 prefixes) ===")
    wedged = 0
    misread_zero = 0
    samples = {}
    for k in range(len(full)):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "key.counter"
            try:
                create_starting_at(p, DUMMY_PK_HEX, 0, crash_after_bytes=k)
            except StoreError:
                pass
            assert p.exists() and p.stat().st_size == k
            try:
                create_starting_at(p, DUMMY_PK_HEX, 0)
                c_err = "OK"
            except StoreError as exc:
                c_err = str(exc)
            try:
                nxt = open_store(p, DUMMY_PK_HEX)
                o_err = f"OK({nxt})"
                misread_zero += 1
            except StoreError as exc:
                o_err = str(exc)
            if c_err.startswith("StoreExists") and o_err.startswith("CorruptStore"):
                wedged += 1
            if k in (0, 18, 19, 115, 116, 117):
                samples[k] = (c_err, o_err)
    print(f"  wedged prefixes: {wedged}/{len(full)} | misread as counter 0: {misread_zero}/{len(full)}")
    for k, (ce, oe) in samples.items():
        print(f"  prefix {k:3d}B: create -> {ce} | open -> {oe}")

    print("\n=== Verify proposed Unix fix (temp + fsync + link(2) + unlink(.tmp)) ===")
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "key.counter"
        try:
            create_atomic_fixed(p, DUMMY_PK_HEX, 0, crash_after_bytes=0)
        except StoreError as exc:
            print(f"  crash during .tmp write: {exc} | <path> exists={p.exists()}")
        create_atomic_fixed(p, DUMMY_PK_HEX, 0)
        st = os.lstat(p)
        print(f"  retry create_atomic_fixed -> OK | open()={open_store(p, DUMMY_PK_HEX)} | nlink={st.st_nlink}")
        # Dangling symlink refusal check
        dangling = Path(td) / "dangling.counter"
        os.symlink(Path(td) / "nowhere", dangling)
        try:
            create_atomic_fixed(dangling, DUMMY_PK_HEX, 0)
            print("  UNEXPECTED: dangling symlink overwritten")
        except StoreError as exc:
            print(f"  dangling symlink check -> Err({exc}) | nowhere exists={(Path(td) / 'nowhere').exists()}")


if __name__ == "__main__":
    main()
