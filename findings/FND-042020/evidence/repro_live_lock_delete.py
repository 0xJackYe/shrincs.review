#!/usr/bin/env python3
"""Clean-room POSIX model of the FileStateStore live-lock-deletion schedule.

Models only the file operations in src/shrincs/state.rs at PIN-R1-net-wallet
commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab: exclusive-create lock file,
state file read/write via temp+fsync+rename+dir fsync, and pathname removal on
Lock::drop. No upstream code is imported or executed.
"""
import os
import tempfile


def lock(path):
    # OpenOptions::new().write(true).create_new(true).open(&path), File discarded.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666)
    os.close(fd)


def unlock(path):
    # Lock::drop: fs::remove_file(&self.0), error ignored.
    try:
        os.remove(path)
    except OSError:
        pass


def read_state(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            value = f.read().strip()
    except FileNotFoundError:
        return None
    if value == "exhausted":
        return "exhausted"
    if value.startswith("next="):
        return int(value.split("=", 1)[1])
    raise ValueError("corrupt state")


def write_state(dirpath, key, next_counter):
    tmp = os.path.join(dirpath, f"{key}.tmp")
    path = os.path.join(dirpath, f"{key}.state")
    with open(tmp, "wb") as f:
        f.write(f"next={next_counter}\n".encode())
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    dfd = os.open(dirpath, os.O_RDONLY)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)


def main():
    with tempfile.TemporaryDirectory() as d:
        key = "KEY"
        lock_path = os.path.join(d, f"{key}.lock")
        state_path = os.path.join(d, f"{key}.state")
        write_state(d, key, 0)

        # A: lock, read Next(0), pause before write.
        lock(lock_path)
        ino_a = os.stat(lock_path).st_ino
        state_a = read_state(state_path)
        counter_a = state_a
        next_a = state_a + 1

        # Operator: delete the lock by hand (no mark_exhausted).
        unlock(lock_path)

        # B: lock, read same Next(0), write Next(1), return Some(0), drop lock.
        lock(lock_path)
        ino_b = os.stat(lock_path).st_ino
        state_b = read_state(state_path)
        counter_b = state_b
        write_state(d, key, state_b + 1)
        unlock(lock_path)

        # A resumes: write same Next(1), return Some(0), drop lock (no-op).
        write_state(d, key, next_a)
        unlock(lock_path)

        final_state = read_state(state_path)
        assert ino_b != ino_a
        assert state_a == state_b == 0
        assert counter_a == counter_b == 0
        assert final_state == 1
        print(f"lock_inode_A={ino_a}")
        print(f"lock_inode_B={ino_b}")
        print(f"A=Some({counter_a})")
        print(f"B=Some({counter_b})")
        print(f"final_state=next={final_state}")
        print("duplicate_counter=0")


if __name__ == "__main__":
    main()
