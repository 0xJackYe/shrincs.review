#!/usr/bin/env python3
"""
Standalone POSIX syscall model reproducing FileStateStore symlink handling
from shrincsnet/bdk-dev src/shrincs/state.rs (commit 88a2202a, L253-352).

Models:
  - lock():  O_WRONLY | O_CREAT | O_EXCL  (OpenOptions::create_new(true))
  - read():  O_RDONLY                     (File::open, no O_NOFOLLOW)
  - write(): O_WRONLY | O_CREAT | O_TRUNC (File::create, no O_EXCL/O_NOFOLLOW)
             + fsync + rename(tmp, state) + dir fsync
"""
import errno
import os
import tempfile


def fs_lock(store_dir: str, key: str) -> str:
    p = os.path.join(store_dir, f"{key}.lock")
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666)
    os.close(fd)
    return p


def fs_read(store_dir: str, key: str):
    p = os.path.join(store_dir, f"{key}.state")
    try:
        with open(p, "r", encoding="utf-8") as f:
            return f.read().rstrip()
    except FileNotFoundError:
        return None


def fs_write(store_dir: str, key: str, text: str) -> None:
    tmp = os.path.join(store_dir, f"{key}.tmp")
    dst = os.path.join(store_dir, f"{key}.state")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o666)
    try:
        os.write(fd, text.encode("utf-8"))
        os.fsync(fd)
    finally:
        os.close(fd)
    os.rename(tmp, dst)
    dfd = os.open(store_dir, os.O_RDONLY)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)


def main() -> None:
    k1 = "11" * 48
    k2 = "22" * 48

    # Scenario A: Cross-key rollback (k1.tmp -> k2.state)
    with tempfile.TemporaryDirectory() as d:
        fs_write(d, k2, "next=5\n")
        assert fs_read(d, k2) == "next=5"
        os.symlink(os.path.join(d, f"{k2}.state"), os.path.join(d, f"{k1}.tmp"))
        # Simulate register(k1): lock(k1), read(k1) is None, write(k1, "next=0\n")
        lk = fs_lock(d, k1)
        try:
            assert fs_read(d, k1) is None
            fs_write(d, k1, "next=0\n")
        finally:
            os.unlink(lk)
        assert fs_read(d, k2) == "next=0", "Expected k2 rolled back to next=0"
        assert os.path.islink(os.path.join(d, f"{k1}.state"))
        print("PASS Scenario A: k2 rolled back from next=5 to next=0; k1.state is now symlink -> k2.state")

    # Scenario B: Persistent external-target hijack (k1.tmp -> external_file)
    with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as ext:
        ext_file = os.path.join(ext, "attacker.txt")
        with open(ext_file, "w", encoding="utf-8") as f:
            f.write("next=0\n")
        os.symlink(ext_file, os.path.join(d, f"{k1}.tmp"))
        fs_write(d, k1, "next=1\n")
        assert os.path.islink(os.path.join(d, f"{k1}.state"))
        assert os.readlink(os.path.join(d, f"{k1}.state")) == ext_file
        # Attacker later rewinds external file without touching store dir
        with open(ext_file, "w", encoding="utf-8") as f:
            f.write("next=0\n")
        assert fs_read(d, k1) == "next=0"
        print("PASS Scenario B: k1.state permanently redirected to external file; rewind returns next=0")

    # Scenario C: Self-symlink loop (k1.tmp -> k1.state)
    with tempfile.TemporaryDirectory() as d:
        fs_write(d, k1, "next=0\n")
        os.symlink(os.path.join(d, f"{k1}.state"), os.path.join(d, f"{k1}.tmp"))
        fs_write(d, k1, "next=1\n")  # succeeds and would return Ok(Some(0))
        try:
            fs_read(d, k1)
            raise AssertionError("Expected ELOOP")
        except OSError as e:
            assert e.errno == errno.ELOOP
        print("PASS Scenario C: k1.state replaced by self-symlink; subsequent read fails with ELOOP")

    # Scenario D: Pre-existing k1.state symlink (normal k1.tmp)
    with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as ext:
        ext_file = os.path.join(ext, "stale.txt")
        with open(ext_file, "w", encoding="utf-8") as f:
            f.write("next=0\n")
        os.symlink(ext_file, os.path.join(d, f"{k1}.state"))
        assert fs_read(d, k1) == "next=0"
        fs_write(d, k1, "next=1\n")
        assert not os.path.islink(os.path.join(d, f"{k1}.state"))
        assert fs_read(d, k1) == "next=1"
        print("PASS Scenario D: pre-existing k1.state symlink served stale next=0 once before rename replaced it")

    # Scenario E: Pre-existing dangling k1.lock symlink fails closed
    with tempfile.TemporaryDirectory() as d:
        os.symlink("/nonexistent_target", os.path.join(d, f"{k1}.lock"))
        try:
            fs_lock(d, k1)
            raise AssertionError("Expected FileExistsError")
        except FileExistsError:
            pass
        print("PASS Scenario E: dangling k1.lock symlink rejected with EEXIST (Locked)")


if __name__ == "__main__":
    main()
