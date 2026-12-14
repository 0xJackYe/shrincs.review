#!/usr/bin/env python3
"""Clean-room POSIX reproduction for FND-020212 (TASK-025606).

Models shrincsnet/bdk-dev src/shrincs/state.rs FileStateStore::lock (L264-273),
read (L275-291), state (L322-324), reserve (L326-346), and mark_exhausted (L348-351)
at commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab.

Demonstrates that calling self.lock(key)? on L331 BEFORE self.read(key)? on L332
causes reserve() to fail with FileStateStoreError::Io on read-only (EROFS/EACCES)
or inode-exhausted (ENOSPC) directories, blocking stateless fallback (Ok(None))
even for unregistered keys and already-exhausted keys whose state() succeeds.
"""
import errno
import os
import stat
import tempfile


def _open_lock_excl(path: str) -> int:
    # Mirrors OpenOptions::new().write(true).create_new(true).open(&path) (L266)
    return os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)


class FileStateStoreModel:
    def __init__(self, directory: str, simulate_errno: int | None = None):
        self.dir = directory
        self.simulate_errno = simulate_errno

    def _path(self, key_hex: str, ext: str) -> str:
        return os.path.join(self.dir, f"{key_hex}.{ext}")

    def read(self, key_hex: str):
        p = self._path(key_hex, "state")
        try:
            with open(p, "r", encoding="utf-8") as f:
                content = f.read().rstrip()
        except FileNotFoundError:
            return None
        if content == "exhausted":
            return ("Exhausted", None)
        if content.startswith("next="):
            return ("Next", int(content[5:]))
        raise ValueError(f"Corrupt({p})")

    def state(self, key_hex: str):
        return self.read(key_hex)

    def lock(self, key_hex: str) -> str:
        p = self._path(key_hex, "lock")
        if self.simulate_errno is not None:
            raise OSError(self.simulate_errno, os.strerror(self.simulate_errno), p)
        fd = _open_lock_excl(p)
        os.close(fd)
        return p

    def reserve_current(self, key_hex: str, capacity: int):
        """Exact control flow of src/shrincs/state.rs L326-346."""
        lock_path = self.lock(key_hex)  # L331: runs BEFORE self.read(key)
        try:
            st = self.read(key_hex)     # L332
            if st is None:
                return None             # L333: stateless fallback
            kind, n = st
            if kind == "Exhausted":
                return None             # L337: stateless fallback
            if n < capacity:
                next_state = f"next={n + 1}\n" if n + 1 < capacity else "exhausted\n"
                counter = n
            else:
                next_state = "exhausted\n"
                counter = None
            tmp = self._path(key_hex, "tmp")
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(next_state)
            os.replace(tmp, self._path(key_hex, "state"))
            return counter
        finally:
            if os.path.exists(lock_path):
                os.unlink(lock_path)

    def reserve_fixed_fastpath(self, key_hex: str, capacity: int):
        """Read-before-lock fast path for unregistered and already-exhausted keys."""
        st = self.read(key_hex)
        if st is None or st[0] == "Exhausted":
            return None  # Zero disk writes required; safe stateless fallback
        return self.reserve_current(key_hex, capacity)


def main() -> None:
    unreg_key = "11" * 48
    exh_key = "22" * 48
    active_key = "33" * 48

    with tempfile.TemporaryDirectory(prefix="fnd020212_") as tmpdir:
        with open(os.path.join(tmpdir, f"{exh_key}.state"), "w") as f:
            f.write("exhausted\n")
        with open(os.path.join(tmpdir, f"{active_key}.state"), "w") as f:
            f.write("next=2\n")

        # 1. Real POSIX non-writable directory (chmod 0555 -> EACCES on O_CREAT|O_EXCL)
        os.chmod(tmpdir, 0o555)
        try:
            store = FileStateStoreModel(tmpdir)
            assert store.state(unreg_key) is None
            assert store.state(exh_key) == ("Exhausted", None)
            assert store.state(active_key) == ("Next", 2)

            for label, key in [("unregistered", unreg_key), ("exhausted", exh_key), ("active", active_key)]:
                try:
                    store.reserve_current(key, capacity=8)
                    raise AssertionError(f"expected OSError for {label}")
                except OSError as e:
                    print(f"[POSIX chmod 0555] {label:12s}: state()={store.state(key)} | reserve() -> Err(Io({errno.errorcode.get(e.errno, e.errno)}))")

            # Verify fast-path fix unblocks unregistered and exhausted keys with zero writes
            assert store.reserve_fixed_fastpath(unreg_key, 8) is None
            assert store.reserve_fixed_fastpath(exh_key, 8) is None
            print("[FIXED fast-path]  unregistered & exhausted -> Ok(None) (stateless fallback unblocked)")
        finally:
            os.chmod(tmpdir, 0o755)

        # 2. Simulated EROFS (read-only mount) and ENOSPC (inode exhaustion)
        for err_no in (errno.EROFS, errno.ENOSPC):
            store = FileStateStoreModel(tmpdir, simulate_errno=err_no)
            for label, key in [("unregistered", unreg_key), ("exhausted", exh_key)]:
                assert store.state(key) in (None, ("Exhausted", None))
                try:
                    store.reserve_current(key, capacity=8)
                    raise AssertionError("expected simulated OSError")
                except OSError as e:
                    assert e.errno == err_no
                    print(f"[Simulated {errno.errorcode[err_no]:6s}] {label:12s}: state()={store.state(key)} | reserve() -> Err(Io({errno.errorcode[e.errno]}))")

    print("REPRODUCED: FileStateStore::reserve blocks stateless fallback on read-only / inode-full filesystems.")


if __name__ == "__main__":
    main()
