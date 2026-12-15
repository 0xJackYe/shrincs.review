#!/usr/bin/env python3
"""Clean-room POSIX stdlib model of FileStateStore Lock::drop pathname-only unlink cascade."""
import os
import tempfile


def main() -> None:
    with tempfile.TemporaryDirectory() as d:
        state_p = os.path.join(d, "key.state")
        tmp_p = os.path.join(d, "key.tmp")
        lock_p = os.path.join(d, "key.lock")

        def write_state(val: str) -> None:
            with open(tmp_p, "w", encoding="utf-8") as f:
                f.write(val + "\n")
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp_p, state_p)

        def read_state() -> str:
            with open(state_p, "r", encoding="utf-8") as f:
                return f.read().strip()

        def acquire_lock() -> int:
            fd = os.open(lock_p, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            ino = os.fstat(fd).st_ino
            os.close(fd)
            return ino

        def drop_lock_by_path() -> None:
            try:
                os.remove(lock_p)
            except FileNotFoundError:
                pass

        write_state("next=0")
        ino_a = acquire_lock()
        assert read_state() == "next=0"

        # Operator follows documented Locked recovery: mark_exhausted, then delete lock file.
        write_state("exhausted")
        os.remove(lock_p)

        # Replacement holder B creates a new lock inode and pauses before reading state.
        ino_b = acquire_lock()
        assert ino_b != ino_a

        # Stalled holder A writes next=1 (undoing exhaustion), returns 0, and unlinks B's lock by pathname.
        write_state("next=1")
        ret_a = 0
        drop_lock_by_path()
        assert not os.path.exists(lock_p)

        # Holder C acquires a new lock concurrently with live holder B; both read next=1.
        ino_c = acquire_lock()
        assert ino_c != ino_b
        assert read_state() == "next=1"
        assert read_state() == "next=1"

        # B writes next=2, returns 1, and unlinks C's lock; C also writes next=2 and returns 1.
        write_state("next=2")
        ret_b = 1
        drop_lock_by_path()
        write_state("next=2")
        ret_c = 1
        drop_lock_by_path()

        print(f"Returned counters: A={ret_a}, B={ret_b}, C={ret_c}")
        assert ret_b == ret_c == 1


if __name__ == "__main__":
    main()
