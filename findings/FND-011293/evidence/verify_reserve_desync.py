#!/usr/bin/env python3
"""Clean-room POSIX reproduction of rue-shrincs FileCounterStore / StatefulSigner
in-memory counter desync on failed persist() (TASK-022066 / FND-011293).

Faithfully models Rigidity/rue-shrincs (commit fd732341731364bc2963dcf75276d983432d0a45):
  - driver/src/file_store.rs (blob 968a407a65d3857f772a94ba7a3fb9f4271c10fa) L116-278
  - driver/src/counter.rs    (blob 2eb1750c7af213abf94597a53c3cfc52cd209237) L91-241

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
DUMMY_PK_HEX = "11" * 48


class StoreError(Exception):
    def __init__(self, kind: str, detail: str = "") -> None:
        super().__init__(f"{kind}: {detail}" if detail else kind)
        self.kind = kind
        self.detail = detail


def file_id(st: os.stat_result) -> tuple[int, int]:
    return (st.st_dev, st.st_ino)


def with_suffix(path: Path, suffix: str) -> Path:
    return path.with_name(path.name + suffix)


def encode(pk_hex: str, nxt: int) -> bytes:
    return f"{MAGIC}\n{pk_hex}\n{nxt}\n".encode("ascii")


def decode(raw: str) -> tuple[str, int]:
    lines = raw.splitlines()
    if len(lines) != 3 or lines[0] != MAGIC or not raw.endswith("\n"):
        raise StoreError("CorruptStore", "invalid format")
    return lines[1], int(lines[2])


def check_store_file(path: Path, expected: tuple[int, int]) -> None:
    try:
        st = os.lstat(path)
    except OSError as exc:
        raise StoreError("Io", exc.strerror or str(exc)) from exc
    if stat.S_ISLNK(st.st_mode):
        raise StoreError("StoreSymlink", str(path))
    if not stat.S_ISREG(st.st_mode) or file_id(st) != expected:
        raise StoreError("StoreReplaced", str(path))
    if st.st_nlink != 1:
        raise StoreError("StoreHardLinked", str(path))


def acquire_lock(path: Path) -> int:
    lock_path = with_suffix(path, ".lock")
    try:
        fd = os.open(lock_path, os.O_RDWR | os.O_CREAT, 0o666)
    except OSError as exc:
        raise StoreError("Io", f"{errno.errorcode.get(exc.errno, exc.errno)} on .lock") from exc
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError as exc:
        os.close(fd)
        raise StoreError("StoreLocked", str(path)) from exc
    return fd


class FileCounterStore:
    """Faithful POSIX model of driver/src/file_store.rs L63-278."""

    def __init__(
        self,
        dir_path: Path,
        dir_fd: int,
        dir_id: tuple[int, int],
        path: Path,
        store_id: tuple[int, int],
        pk_hex: str,
        nxt: int,
        lock_fd: int,
    ) -> None:
        self.dir = dir_path
        self.dir_fd = dir_fd
        self.dir_id = dir_id
        self.path = path
        self.store_id = store_id
        self.pk_hex = pk_hex
        self.next = nxt
        self._lock_fd = lock_fd

    def close(self) -> None:
        for attr in ("_lock_fd", "dir_fd"):
            fd = getattr(self, attr, -1)
            if fd >= 0:
                os.close(fd)
                setattr(self, attr, -1)

    @classmethod
    def create_starting_at(cls, path: Path, pk_hex: str, nxt: int) -> "FileCounterStore":
        dir_path = Path(os.path.realpath(path.parent))
        dir_fd = os.open(dir_path, os.O_RDONLY)
        dir_id = file_id(os.fstat(dir_fd))
        canon = dir_path / path.name
        lock_fd = acquire_lock(canon)
        fd = os.open(canon, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666)
        try:
            os.write(fd, encode(pk_hex, nxt))
            os.fsync(fd)
            store_id = file_id(os.fstat(fd))
        finally:
            os.close(fd)
        os.fsync(dir_fd)
        return cls(dir_path, dir_fd, dir_id, canon, store_id, pk_hex, nxt, lock_fd)

    @classmethod
    def open(cls, path: Path, pk_hex: str) -> "FileCounterStore":
        dir_path = Path(os.path.realpath(path.parent))
        dir_fd = os.open(dir_path, os.O_RDONLY)
        dir_id = file_id(os.fstat(dir_fd))
        canon = dir_path / path.name
        try:
            lock_fd = acquire_lock(canon)
        except Exception:
            os.close(dir_fd)
            raise
        try:
            st = os.lstat(canon)
            if stat.S_ISLNK(st.st_mode):
                raise StoreError("StoreSymlink", str(canon))
            if not stat.S_ISREG(st.st_mode):
                raise StoreError("InvalidStorePath", str(canon))
            with open(canon, "r", encoding="utf-8") as fh:
                store_id = file_id(os.fstat(fh.fileno()))
                check_store_file(canon, store_id)
                contents = fh.read()
            stored_pk, nxt = decode(contents)
            if stored_pk != pk_hex:
                raise StoreError("StoreKeyMismatch")
            return cls(dir_path, dir_fd, dir_id, canon, store_id, pk_hex, nxt, lock_fd)
        except Exception:
            os.close(lock_fd)
            os.close(dir_fd)
            raise

    def check_unchanged(self) -> None:
        try:
            dir_now = file_id(os.stat(self.dir))
        except OSError:
            dir_now = None
        if dir_now != self.dir_id:
            raise StoreError("StoreReplaced", str(self.path))
        check_store_file(self.path, self.store_id)

    def persist(self, nxt: int) -> None:
        # driver/src/file_store.rs L204-226
        self.check_unchanged()
        temp = with_suffix(self.path, ".tmp")
        try:
            os.unlink(temp)
        except FileNotFoundError:
            pass
        except OSError as exc:
            raise StoreError("Io", f"{errno.errorcode.get(exc.errno, exc.errno)} removing .tmp") from exc
        try:
            fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666)
        except OSError as exc:
            raise StoreError("Io", f"{errno.errorcode.get(exc.errno, exc.errno)} creating .tmp") from exc
        try:
            os.write(fd, encode(self.pk_hex, nxt))
            os.fsync(fd)
            new_id = file_id(os.fstat(fd))
        finally:
            os.close(fd)
        try:
            os.replace(temp, self.path)
        except OSError as exc:
            raise StoreError("Io", f"{errno.errorcode.get(exc.errno, exc.errno)} renaming .tmp") from exc
        self.store_id = new_id
        os.fsync(self.dir_fd)

    def reserve(self) -> int:
        # driver/src/file_store.rs L250-258
        counter = self.next
        if counter >= (1 << 64) - 1:
            raise StoreError("CounterOverflow")
        nxt = counter + 1
        # Line 255: advances self.next BEFORE persist(nxt) runs!
        self.next = nxt
        self.persist(nxt)
        return counter

    def next_counter(self) -> int:
        # driver/src/file_store.rs L260-262
        return self.next


class StatefulSigner:
    """Faithful model of driver/src/counter.rs L216-241."""

    def __init__(self, store: FileCounterStore, capacity: int, policy: str = "FallBackToStateless") -> None:
        self.store = store
        self.capacity = capacity
        self.policy = policy

    def sign(self, msg: bytes, ctx: bytes = b"") -> str:
        if len(ctx) > 255:
            raise StoreError("ContextTooLong", str(len(ctx)))
        nxt = self.store.next_counter()
        if nxt < self.capacity:
            reserved = self.store.reserve()
            counter = reserved if reserved < self.capacity else None
        else:
            counter = None
        if counter is not None:
            return f"Stateful(leaf={counter})"
        if self.policy == "FallBackToStateless":
            return "Stateless(5777B)"
        raise StoreError("CounterExhausted", f"counter={nxt}, capacity={self.capacity}")


def read_disk_counter(path: Path) -> int:
    _, nxt = decode(path.read_text(encoding="utf-8"))
    return nxt


def run_all() -> None:
    print("=== Control: healthy writable store (U1, capacity=2, FallBackToStateless) ===")
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "key.counter"
        st = FileCounterStore.create_starting_at(p, DUMMY_PK_HEX, 0)
        signer = StatefulSigner(st, capacity=2)
        for i in range(1, 4):
            res = signer.sign(f"m{i}".encode())
            print(f"  call {i}: {res} | mem_next={st.next_counter()} | disk_next={read_disk_counter(p)}")
        st.close()

    print("\n=== Scenario 1: read-only dir (0555) on restart, writable .lock (U1, capacity=2, FallBackToStateless) ===")
    with tempfile.TemporaryDirectory() as td:
        d = Path(td) / "wallet"
        d.mkdir(mode=0o755)
        p = d / "key.counter"
        st = FileCounterStore.create_starting_at(p, DUMMY_PK_HEX, 0)
        st.close()
        # Simulate privilege separation / mid-chown: dir is read-only (0555) while .lock stays writable (0644)
        os.chmod(d, 0o555)
        try:
            st = FileCounterStore.open(p, DUMMY_PK_HEX)
            print(f"  open() SUCCEEDED under dir mode 0555: mem_next={st.next_counter()} | disk_next={read_disk_counter(p)}")
            signer = StatefulSigner(st, capacity=2, policy="FallBackToStateless")
            for i in range(1, 4):
                try:
                    res = f"Ok({signer.sign(f'm{i}'.encode())})"
                except StoreError as exc:
                    res = f"Err({exc})"
                print(f"  call {i}: {res} | mem_next={st.next_counter()} | disk_next={read_disk_counter(p)}")
            st.close()
            # Restart re-reads disk_next = 0
            st2 = FileCounterStore.open(p, DUMMY_PK_HEX)
            print(f"  after restart open(): mem_next={st2.next_counter()} | disk_next={read_disk_counter(p)}")
            st2.close()
        finally:
            os.chmod(d, 0o755)

    print("\n=== Scenario 2: transient read-only dir recovered after 1 failure (B3, capacity=8) ===")
    with tempfile.TemporaryDirectory() as td:
        d = Path(td) / "wallet"
        d.mkdir(mode=0o755)
        p = d / "key.counter"
        st = FileCounterStore.create_starting_at(p, DUMMY_PK_HEX, 0)
        signer = StatefulSigner(st, capacity=8)
        os.chmod(d, 0o555)
        try:
            try:
                signer.sign(b"m1")
            except StoreError as exc:
                print(f"  call 1 (dir 0555): Err({exc}) | mem_next={st.next_counter()} | disk_next={read_disk_counter(p)}")
        finally:
            os.chmod(d, 0o755)
        res = signer.sign(b"m2")
        print(f"  call 2 (dir 0755): Ok({res}) | mem_next={st.next_counter()} | disk_next={read_disk_counter(p)} (leaf 0 permanently burned)")
        st.close()

    print("\n=== Scenario 3: StoreReplaced / StoreSymlink / StoreHardLinked bypassed into Stateless (U1, capacity=2) ===")
    for fault in ("StoreReplaced", "StoreSymlink", "StoreHardLinked"):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            p = d / "key.counter"
            st = FileCounterStore.create_starting_at(p, DUMMY_PK_HEX, 0)
            signer = StatefulSigner(st, capacity=2, policy="FallBackToStateless")
            if fault == "StoreReplaced":
                other = d / "other.counter"
                other.write_bytes(p.read_bytes())
                os.replace(other, p)
            elif fault == "StoreSymlink":
                moved = d / "moved.counter"
                os.replace(p, moved)
                os.symlink(moved, p)
            elif fault == "StoreHardLinked":
                os.link(p, d / "hardlink.counter")
            outcomes = []
            for i in range(1, 4):
                try:
                    out = f"Ok({signer.sign(f'm{i}'.encode())})"
                except StoreError as exc:
                    out = f"Err({exc.kind})"
                outcomes.append(f"c{i}={out}(mem={st.next_counter()},disk={read_disk_counter(p)})")
            print(f"  [{fault}] " + " ; ".join(outcomes))
            st.close()

    print("\n=== Scenario 4: ExhaustionPolicy::Error misreports CounterExhausted after EACCES retries (U1, capacity=2) ===")
    with tempfile.TemporaryDirectory() as td:
        d = Path(td) / "wallet"
        d.mkdir(mode=0o755)
        p = d / "key.counter"
        st = FileCounterStore.create_starting_at(p, DUMMY_PK_HEX, 0)
        st.close()
        os.chmod(d, 0o555)
        try:
            st = FileCounterStore.open(p, DUMMY_PK_HEX)
            signer = StatefulSigner(st, capacity=2, policy="Error")
            for i in range(1, 4):
                try:
                    res = f"Ok({signer.sign(f'm{i}'.encode())})"
                except StoreError as exc:
                    res = f"Err({exc})"
                print(f"  call {i}: {res} | mem_next={st.next_counter()} | disk_next={read_disk_counter(p)}")
            st.close()
        finally:
            os.chmod(d, 0o755)

    print("\n=== Scenario 5: boundary check — read-only .lock (0444) rejected at open() ===")
    with tempfile.TemporaryDirectory() as td:
        d = Path(td) / "wallet"
        d.mkdir(mode=0o755)
        p = d / "key.counter"
        st = FileCounterStore.create_starting_at(p, DUMMY_PK_HEX, 0)
        st.close()
        lock = with_suffix(p, ".lock")
        os.chmod(lock, 0o444)
        try:
            try:
                FileCounterStore.open(p, DUMMY_PK_HEX)
                print("  UNEXPECTED: open() succeeded")
            except StoreError as exc:
                print(f"  open() rejected as expected: Err({exc})")
        finally:
            os.chmod(lock, 0o644)


if __name__ == "__main__":
    run_all()
