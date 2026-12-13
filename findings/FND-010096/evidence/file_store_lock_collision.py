#!/usr/bin/env python3
"""
Clean-room POSIX reproduction of Rigidity/rue-shrincs (fd732341)
driver/src/file_store.rs for ASK-000006 (TASK-901217 / FND-010096).

Uses Python 3 standard library only (no upstream Rust code compiled or run).
Mirrors the exact POSIX syscalls in FileCounterStore:
  - resolve / open_dir / with_suffix (L80-102)
  - acquire_lock via flock(LOCK_EX | LOCK_NB) on <path>.lock (L266-278)
  - create_starting_at / open (L116-186)
  - check_store_file / check_unchanged (L196-202, L231-243)
  - persist / reserve (L204-226, L250-258)

Demonstrates:
  1. Control: before B.reserve(), a second OS process calling open("w") fails
     with StoreLocked.
  2. Steps 1-4: B at "w.lock" calls reserve(), atomically renaming a new inode
     over "w.lock". While A1 still holds flock on the unlinked old inode, a
     second OS process calling open("w") succeeds instead of StoreLocked.
  3. Concurrent reserve() across two live OS processes on "w":
     (a) Exact L205-to-L222 TOCTOU interleaving where both live handles return
         counter 0 without error.
     (b) Uncoordinated multi-process barrier race trials (60 fresh trials, each
         handle calling reserve() in a 5-step loop) measuring exact outcome
         counts and duplicate counters returned by both live handles.
"""

from __future__ import annotations

import errno
import fcntl
import multiprocessing as mp
import os
import stat
import tempfile
from collections import Counter
from pathlib import Path
from typing import Callable, List, Optional, Tuple

MAGIC = "shrincs-counter-v1"
FileId = Tuple[int, int]


class StoreError(Exception):
    def __init__(self, kind: str, detail: str = "") -> None:
        super().__init__(f"{kind}: {detail}" if detail else kind)
        self.kind = kind
        self.detail = detail


def _file_id(st: os.stat_result) -> FileId:
    return (st.st_dev, st.st_ino)


def _with_suffix(path: Path, suffix: str) -> Path:
    return path.with_name(path.name + suffix)


def _resolve(path: Path) -> Tuple[Path, str]:
    name = path.name
    if not name:
        raise StoreError("InvalidStorePath", str(path))
    parent = path.parent if str(path.parent) else Path(".")
    return (Path(os.path.realpath(parent)), name)


def _open_dir(directory: Path) -> Tuple[int, FileId]:
    fd = os.open(str(directory), os.O_RDONLY)
    st = os.fstat(fd)
    return (fd, _file_id(st))


def _acquire_lock(path: Path) -> Tuple[int, FileId]:
    lock_path = _with_suffix(path, ".lock")
    fd = os.open(str(lock_path), os.O_RDWR | os.O_CREAT, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as exc:
        os.close(fd)
        if exc.errno in (errno.EAGAIN, errno.EWOULDBLOCK):
            raise StoreError("StoreLocked", str(path)) from exc
        raise StoreError("Io", errno.errorcode.get(exc.errno, str(exc.errno))) from exc
    return (fd, _file_id(os.fstat(fd)))


def _check_store_file(path: Path, expected: FileId) -> None:
    try:
        st = os.lstat(str(path))
    except OSError as exc:
        raise StoreError("Io", errno.errorcode.get(exc.errno, str(exc.errno))) from exc
    if stat.S_ISLNK(st.st_mode):
        raise StoreError("StoreSymlink", str(path))
    if not stat.S_ISREG(st.st_mode) or _file_id(st) != expected:
        raise StoreError("StoreReplaced", str(path))
    if st.st_nlink != 1:
        raise StoreError("StoreHardLinked", str(path))


def _encode(pk_hex: str, nxt: int) -> bytes:
    return f"{MAGIC}\n{pk_hex}\n{nxt}\n".encode("ascii")


def _decode(raw: str) -> Tuple[str, int]:
    lines = raw.splitlines()
    if len(lines) != 3 or lines[0] != MAGIC or not raw.endswith("\n"):
        raise StoreError("CorruptStore", "bad format")
    return (lines[1], int(lines[2]))


class FileCounterStoreModel:
    """Faithful POSIX syscall model of driver/src/file_store.rs."""

    def __init__(
        self,
        directory: Path,
        dir_fd: int,
        dir_id: FileId,
        path: Path,
        store_id: FileId,
        public_key: str,
        nxt: int,
        lock_fd: int,
        lock_id: FileId,
    ) -> None:
        self.dir = directory
        self.dir_fd = dir_fd
        self.dir_id = dir_id
        self.path = path
        self.store_id = store_id
        self.public_key = public_key
        self.next = nxt
        self.lock_fd = lock_fd
        self.lock_id = lock_id

    def close(self) -> None:
        if self.lock_fd >= 0:
            os.close(self.lock_fd)
            self.lock_fd = -1
        if self.dir_fd >= 0:
            os.close(self.dir_fd)
            self.dir_fd = -1

    @classmethod
    def create_starting_at(
        cls, path: Path, public_key: str, nxt: int
    ) -> "FileCounterStoreModel":
        directory, name = _resolve(path)
        dir_fd, dir_id = _open_dir(directory)
        full_path = directory / name
        try:
            lock_fd, lock_id = _acquire_lock(full_path)
        except Exception:
            os.close(dir_fd)
            raise
        try:
            fd = os.open(
                str(full_path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600
            )
        except OSError as exc:
            os.close(lock_fd)
            os.close(dir_fd)
            if exc.errno == errno.EEXIST:
                raise StoreError("StoreExists", str(full_path)) from exc
            raise StoreError("Io", errno.errorcode.get(exc.errno, str(exc.errno))) from exc
        try:
            os.write(fd, _encode(public_key, nxt))
            os.fsync(fd)
            store_id = _file_id(os.fstat(fd))
        finally:
            os.close(fd)
        os.fsync(dir_fd)
        return cls(
            directory, dir_fd, dir_id, full_path, store_id, public_key, nxt, lock_fd, lock_id
        )

    @classmethod
    def open(cls, path: Path, public_key: str) -> "FileCounterStoreModel":
        directory, name = _resolve(path)
        dir_fd, dir_id = _open_dir(directory)
        full_path = directory / name
        try:
            lock_fd, lock_id = _acquire_lock(full_path)
        except Exception:
            os.close(dir_fd)
            raise
        try:
            st = os.lstat(str(full_path))
            if stat.S_ISLNK(st.st_mode):
                raise StoreError("StoreSymlink", str(full_path))
            if not stat.S_ISREG(st.st_mode):
                raise StoreError("InvalidStorePath", str(full_path))
            fd = os.open(str(full_path), os.O_RDONLY)
            try:
                store_id = _file_id(os.fstat(fd))
                _check_store_file(full_path, store_id)
                raw = os.read(fd, 4096).decode("ascii")
            finally:
                os.close(fd)
            stored_key, nxt = _decode(raw)
            if stored_key != public_key:
                raise StoreError("StoreKeyMismatch")
        except Exception:
            os.close(lock_fd)
            os.close(dir_fd)
            raise
        return cls(
            directory, dir_fd, dir_id, full_path, store_id, public_key, nxt, lock_fd, lock_id
        )

    def check_unchanged(self) -> None:
        try:
            dir_now = _file_id(os.stat(str(self.dir)))
        except OSError:
            dir_now = None
        if dir_now != self.dir_id:
            raise StoreError("StoreReplaced", str(self.path))
        _check_store_file(self.path, self.store_id)

    def persist(
        self, nxt: int, after_check_hook: Optional[Callable[[], None]] = None
    ) -> None:
        self.check_unchanged()
        if after_check_hook is not None:
            after_check_hook()
        temp = _with_suffix(self.path, ".tmp")
        try:
            os.unlink(str(temp))
        except FileNotFoundError:
            pass
        except OSError as exc:
            raise StoreError("Io", errno.errorcode.get(exc.errno, str(exc.errno))) from exc
        try:
            fd = os.open(str(temp), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except OSError as exc:
            raise StoreError("Io", errno.errorcode.get(exc.errno, str(exc.errno))) from exc
        try:
            os.write(fd, _encode(self.public_key, nxt))
            os.fsync(fd)
            new_id = _file_id(os.fstat(fd))
        finally:
            os.close(fd)
        try:
            os.rename(str(temp), str(self.path))
        except OSError as exc:
            raise StoreError("Io", errno.errorcode.get(exc.errno, str(exc.errno))) from exc
        self.store_id = new_id
        os.fsync(self.dir_fd)

    def reserve(self, after_check_hook: Optional[Callable[[], None]] = None) -> int:
        counter = self.next
        nxt = counter + 1
        self.next = nxt
        self.persist(nxt, after_check_hook=after_check_hook)
        return counter


def _proc_try_open(path_str: str, pk: str, q: mp.Queue) -> None:
    try:
        store = FileCounterStoreModel.open(Path(path_str), pk)
        res = ("OK", store.next, store.store_id[1], store.lock_id[1])
        store.close()
        q.put(res)
    except StoreError as exc:
        q.put(("ERR", exc.kind, exc.detail))


def _proc_toctou_worker(
    path_str: str,
    pk: str,
    barrier: mp.Barrier,
    ev_checked: mp.Event,
    ev_renamed: mp.Event,
    q: mp.Queue,
) -> None:
    store = FileCounterStoreModel.open(Path(path_str), pk)
    try:
        barrier.wait()

        def hook_a2() -> None:
            ev_checked.set()
            ev_renamed.wait(timeout=5.0)

        c0 = store.reserve(after_check_hook=hook_a2)
        try:
            c1 = ("OK", store.reserve())
        except StoreError as exc:
            c1 = ("ERR", exc.kind)
        q.put(("OK", c0, c1))
    except StoreError as exc:
        q.put(("ERR", exc.kind, exc.detail))
    finally:
        store.close()


def _proc_loop_worker(
    path_str: str, pk: str, barrier: mp.Barrier, iterations: int, q: mp.Queue
) -> None:
    store = FileCounterStoreModel.open(Path(path_str), pk)
    reserved: List[int] = []
    first_err: Optional[str] = None
    try:
        barrier.wait()
        for _ in range(iterations):
            try:
                reserved.append(store.reserve())
            except StoreError as exc:
                first_err = f"{exc.kind}({exc.detail})" if exc.kind == "Io" else exc.kind
                break
        q.put((reserved, first_err))
    finally:
        store.close()


def run_demo() -> None:
    ctx = mp.get_context("spawn")
    pk_a = "aa" * 32
    pk_b = "bb" * 32

    print("=== Part 1: Steps 1-4 of ASK-000006 (two OS processes) ===")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        path_a = root / "w"
        path_b = root / "w.lock"

        store_b = FileCounterStoreModel.create_starting_at(path_b, pk_b, 0)
        store_a1 = FileCounterStoreModel.create_starting_at(path_a, pk_a, 0)
        ino_b_before = os.lstat(str(path_b)).st_ino
        print(
            f"Step 1-2: created B at w.lock (ino={ino_b_before}, lock_ino={store_b.lock_id[1]}) "
            f"and A1 at w (store_ino={store_a1.store_id[1]}, lock_ino={store_a1.lock_id[1]})"
        )
        assert store_a1.lock_id[1] == ino_b_before

        q_ctrl = ctx.Queue()
        p_ctrl = ctx.Process(target=_proc_try_open, args=(str(path_a), pk_a, q_ctrl))
        p_ctrl.start()
        p_ctrl.join(timeout=10)
        ctrl_res = q_ctrl.get()
        print(f"Control (before B.reserve()): process-2 open(w) -> {ctrl_res[0]}:{ctrl_res[1]}")
        assert ctrl_res[0] == "ERR" and ctrl_res[1] == "StoreLocked"

        c_b = store_b.reserve()
        ino_b_after = os.lstat(str(path_b)).st_ino
        print(
            f"Step 3: B.reserve() -> counter={c_b}; w.lock inode changed "
            f"{ino_b_before} -> {ino_b_after} (A1 still locks unlinked {store_a1.lock_id[1]})"
        )
        assert ino_b_after != ino_b_before

        q_step4 = ctx.Queue()
        p_step4 = ctx.Process(target=_proc_try_open, args=(str(path_a), pk_a, q_step4))
        p_step4.start()
        p_step4.join(timeout=10)
        step4_res = q_step4.get()
        print(
            f"Step 4 (while A1 still open): process-2 open(w) -> "
            f"OK(next={step4_res[1]}, store_ino={step4_res[2]}, lock_ino={step4_res[3]}) "
            f"[SUCCEEDED instead of StoreLocked]"
        )
        assert step4_res[0] == "OK" and step4_res[1] == 0 and step4_res[3] == ino_b_after

        store_a1.close()
        store_b.close()

    print("\n=== Part 2a: Exact L205-to-L222 TOCTOU race across two OS processes ===")
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        path_a = root / "w"
        path_b = root / "w.lock"
        store_b = FileCounterStoreModel.create_starting_at(path_b, pk_b, 0)
        store_a1 = FileCounterStoreModel.create_starting_at(path_a, pk_a, 0)
        store_b.reserve()

        barrier = ctx.Barrier(2)
        ev_checked = ctx.Event()
        ev_renamed = ctx.Event()
        q = ctx.Queue()
        p2 = ctx.Process(
            target=_proc_toctou_worker,
            args=(str(path_a), pk_a, barrier, ev_checked, ev_renamed, q),
        )
        p2.start()
        barrier.wait()
        ev_checked.wait(timeout=5.0)
        c_a1 = store_a1.reserve()
        ev_renamed.set()
        p2.join(timeout=10)
        status_a2, c_a2, next_a2 = q.get()
        try:
            next_a1 = ("OK", store_a1.reserve())
        except StoreError as exc:
            next_a1 = ("ERR", exc.kind)
        print(
            f"A1.reserve() -> OK({c_a1}), A2.reserve() -> {status_a2}({c_a2}) "
            f"[DUPLICATE_COUNTER={c_a1 == c_a2}]"
        )
        print(f"Follow-up reserve(): A1 -> {next_a1}, A2 -> {next_a2}")
        assert status_a2 == "OK" and c_a1 == 0 and c_a2 == 0
        assert next_a1 == ("ERR", "StoreReplaced") and next_a2 == ("OK", 1)
        store_a1.close()
        store_b.close()

    print("\n=== Part 2b: Uncoordinated multi-process loop race (60 trials x 5 reserves) ===")
    outcomes: Counter[str] = Counter()
    dup_trials = 0
    dup_counter_hist: Counter[int] = Counter()
    trials = 60
    iters = 5
    for _ in range(trials):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            path_a = root / "w"
            path_b = root / "w.lock"
            store_b = FileCounterStoreModel.create_starting_at(path_b, pk_b, 0)
            store_a1 = FileCounterStoreModel.create_starting_at(path_a, pk_a, 0)
            store_b.reserve()

            barrier = ctx.Barrier(2)
            q = ctx.Queue()
            p2 = ctx.Process(
                target=_proc_loop_worker,
                args=(str(path_a), pk_a, barrier, iters, q),
            )
            p2.start()
            barrier.wait()
            res1: List[int] = []
            err1: Optional[str] = None
            for _ in range(iters):
                try:
                    res1.append(store_a1.reserve())
                except StoreError as exc:
                    err1 = f"{exc.kind}({exc.detail})" if exc.kind == "Io" else exc.kind
                    break
            p2.join(timeout=10)
            res2, err2 = q.get()

            store_a1.close()
            store_b.close()

            overlap = sorted(set(res1) & set(res2))
            if overlap:
                dup_trials += 1
                for c in overlap:
                    dup_counter_hist[c] += 1
                tag = f"DUPLICATE({overlap}) errs={sorted([e for e in (err1, err2) if e])}"
            else:
                tag = f"NO_DUP errs={sorted([e for e in (err1, err2) if e])}"
            outcomes[tag] += 1

    print(f"Trials with duplicate counter returned by both live handles: {dup_trials}/{trials}")
    print(f"Duplicate counter histogram: {dict(sorted(dup_counter_hist.items()))}")
    print("Detailed outcome breakdown:")
    for tag, cnt in outcomes.most_common():
        print(f"  {cnt:2d}/{trials}: {tag}")


if __name__ == "__main__":
    run_demo()
