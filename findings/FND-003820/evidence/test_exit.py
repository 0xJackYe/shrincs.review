"""POSIX interruption checks using independent mock files and no real signing."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch

from test_model import raw
from wallet_model import Store, Tree, Exhausted, current, recover, reserve_and_observe

CUT, SPENT = 73, 74


def sync_directory(directory):
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def replace(path, data, label, stop):
    # Fixed temp names work because there is only one writer and it is
    # completely dead before any new process starts. Ignore orphan temps.
    tmp = path.with_suffix(".tmp")
    with tmp.open("wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    stop(label + "_synced")
    os.replace(tmp, path)
    stop(label + "_replaced")
    sync_directory(path.parent)
    stop(label + "_durable")


class Files(Store):
    def __init__(self, base, cut="none"):
        self.base = base
        self.cut = cut
        # A preceding process may have exited after a rename but before
        # directory sync. Stabilize both directories under the same exclusive
        # access before trusting a visible image. Any failure aborts startup.
        for name in ("host", "device"):
            sync_directory(base / name)
            self.stop("startup." + name)
        words = {i: (base / "host" / str(i)).read_bytes() for i in (0, 1)}
        super().__init__(words, (base / "device" / "root").read_bytes(), 1)

    def stop(self, point):
        if point == self.cut:
            os._exit(CUT)

    def packet_write(self, packet, data, operation):
        replace(self.base / "host" / str(packet), data, operation, self.stop)
        super().packet_write(packet, data, operation)

    def root_write(self, data):
        replace(self.base / "device" / "root", data, "root", self.stop)
        super().root_write(data)

    def event(self, name, pair=None):
        # The wallet never reads these observations.
        if pair is not None or name == "delivered":
            line = f"{pair[0]} {pair[1]}" if pair is not None else name
            with (self.base / "observer").open("a", encoding="ascii") as f:
                f.write(line + "\n")
                f.flush()
                os.fsync(f.fileno())
        self.stop(name)


def child(base, cut, key):
    try:
        reserve_and_observe(Files(base, cut), key)
    except Exhausted:
        return SPENT
    return 0


class ProcessTests(TestCase):
    def provision(self, base, x):
        (base / "host").mkdir()
        (base / "device").mkdir()
        (base / "observer").touch()
        store = Store({0: raw(x), 1: raw(8)}, Tree({0: x, 1: 8}, 1).root, 1)
        for idx, word in store.host.items():
            replace(base / "host" / str(idx), word, "init", lambda _: None)
        replace(base / "device" / "root", store.device, "init", lambda _: None)
        sync_directory(base)

    def attempt(self, base, cut="none", key=0, expected=CUT):
        cmd = [sys.executable, "-B", str(Path(__file__).resolve()), "child",
               str(base), cut, str(key)]
        self.assertEqual(subprocess.run(cmd, timeout=10).returncode, expected, cut)

    def read(self, base):
        s = Files(base)
        tree, _ = recover(s)
        return tuple(current(s, tree, i)[0] for i in (0, 1))

    def events(self, base):
        return (base / "observer").read_text(encoding="ascii").splitlines()

    def test_crash_and_fresh_retry(self):
        # These cuts are process deaths. A real power cut before directory
        # sync could expose the old entry as well, covered by the prior cut.
        early = ("before_prepare", "prepare_synced", "prepare_replaced",
                 "prepare_durable", "prepared", "root_synced")
        late = ("root_replaced", "root_durable", "acknowledged", "invoked", "delivered")
        for first in (254, 255):
            for cut in early + late:
                with self.subTest(slot=first, cut=cut), TemporaryDirectory() as td:
                    base = Path(td)
                    self.provision(base, first)
                    self.attempt(base, cut)
                    after = first + int(cut in late)
                    expected = [f"0 {first}"] if cut in ("invoked", "delivered") else []
                    if cut == "delivered":
                        expected.append("delivered")
                    self.assertEqual(self.events(base), expected)
                    self.assertEqual(self.read(base), (after, 8))
                    for slot in range(after, 256):
                        self.attempt(base, expected=0)
                        expected += [f"0 {slot}", "delivered"]
                    self.attempt(base, expected=SPENT)
                    self.assertEqual(self.events(base), expected)
                    self.assertEqual(self.read(base), (256, 8))

    def test_interrupted_cleanup_and_second_packet(self):
        for prior in ("prepared", "root_durable"):
            for cut in ("normalize_synced", "normalize_replaced", "normalize_durable",
                        "normalized"):
                with self.subTest(prior=prior, cut=cut), TemporaryDirectory() as td:
                    base = Path(td)
                    self.provision(base, 255)
                    self.attempt(base, prior)
                    after = 255 + int(prior == "root_durable")
                    self.attempt(base, "normalize_synced", key=32)
                    self.attempt(base, cut, key=32)
                    self.assertEqual(self.read(base), (after, 8))
                    self.assertEqual(self.events(base), [])
                    self.attempt(base, "root_durable", key=32)
                    self.assertEqual(self.read(base), (after, 9))
                    self.attempt(base, key=32, expected=0)
                    self.assertEqual(self.events(base), ["32 9", "delivered"])
                    self.assertEqual(self.read(base), (after, 10))

    def test_interrupted_restart(self):
        for prior in ("prepare_replaced", "root_replaced"):
            with self.subTest(prior=prior), TemporaryDirectory() as td:
                base = Path(td)
                self.provision(base, 254)
                self.attempt(base, prior)
                self.attempt(base, "startup.host", key=32)
                self.attempt(base, "startup.device", key=32)
                self.assertEqual(self.events(base), [])
                self.attempt(base, key=32, expected=0)
                self.attempt(base, key=0, expected=0)
                slot = 254 + int(prior == "root_replaced")
                self.assertEqual(self.events(base), ["32 8", "delivered",
                                                     f"0 {slot}", "delivered"])
                self.assertEqual(self.read(base), (slot + 1, 9))

    def test_startup_error_stops_before_any_new_write(self):
        for failure in ("host", "device"):
            with self.subTest(failure=failure), TemporaryDirectory() as td:
                base = Path(td)
                self.provision(base, 254)
                paths = (base / "host" / "0", base / "host" / "1", base / "device" / "root")
                before = [p.read_bytes() for p in paths]
                effects = [OSError("sync failed")]
                if failure == "device":
                    effects.insert(0, None)
                with patch.object(os, "fsync", side_effect=effects) as sync:
                    with self.assertRaisesRegex(OSError, "sync failed"):
                        child(base, "none", 0)
                    self.assertEqual(sync.call_count, len(effects))
                self.assertEqual([p.read_bytes() for p in paths], before)
                self.assertEqual(self.events(base), [])


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "child":
        sys.exit(child(Path(sys.argv[2]), sys.argv[3], int(sys.argv[4])))
    main(verbosity=2)
