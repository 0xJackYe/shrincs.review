"""Unit tests for shrincs-agent.py with injected fakes (no AWS, no podman, no root).

Run: python3 -I -m unittest discover -s infra/images/runner/agent -p 'test_agent.py'
(infra/tests/runner-agent.test.ts does this.)
"""

import copy
import importlib.util
import io
import json
import os
import shutil
import subprocess
import tarfile
import unittest
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("shrincs_agent", os.path.join(HERE, "shrincs-agent.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

HAVE_ZSTD = shutil.which("zstd") is not None
IID = "i-0123456789abcdef0"
RID = "AROAEXAMPLE123456789"
PREFIX = f"{RID}:{IID}"
GIB = 1024**3
# AWS documentation example key id, split so the repo secret scan (policy/security.test.ts) stays strict.
DOC_KEY_ID = "AKIA" + "IOSFODNN7EXAMPLE"

UD = {
    "job_type": "harness-untrusted", "role": "job", "timeout_minutes": 15, "memory_gib": 16, "cpus": 8, "swap": False,
    "container": {"pids_limit": 4096, "work_volume_gib": 4, "work_inodes": 200000, "tmpfs_size": "1g",
                  "log_max_size": "20m", "network": "none", "read_only_rootfs": True, "cap_drop": "ALL",
                  "no_new_privileges": True},
    "staging_bucket": "shrincs-staging", "results_bucket": "shrincs-results", "result_max_mib": 100,
    "mode": "quarantine", "runner_role_id": RID,
}
JOB = {"schema": "shrincs-job-1", "job_id": "harness-untrusted-12-" + "a" * 40, "instance_id": IID,
       "job_type": "harness-untrusted", "timeout_minutes": 15, "evidence_dirs": ["findings/FND-000123/evidence"],
       "test": None}


def zstd_d(b: bytes) -> bytes:
    return subprocess.run(["zstd", "-d", "-q", "-c"], input=b, stdout=subprocess.PIPE, check=True).stdout


def untar(b: bytes) -> dict:
    with tarfile.open(fileobj=io.BytesIO(b), mode="r:") as tf:
        out = {}
        for m in tf.getmembers():
            assert m.isreg(), m.name
            out[m.name] = tf.extractfile(m).read()
        return out


class FakeProc:
    def __init__(self, ops, chunks, rc=0, hang=False):
        self.ops, self.chunks, self.rc, self.hang = ops, list(chunks), rc, hang
        self.killed = False

    def _done(self):
        return not self.hang or self.ops.container_killed or self.killed

    def read(self, n, timeout):
        if self.chunks:
            return self.chunks.pop(0)[:n] if len(self.chunks[0]) <= n else self._split(n)
        if self._done():
            return b""
        self.ops.advance(timeout)
        return None

    def _split(self, n):
        head, self.chunks[0] = self.chunks[0][:n], self.chunks[0][n:]
        return head

    def poll(self):
        return self.wait(0)

    def wait(self, timeout):
        if self._done():
            return 137 if self.hang else self.rc
        self.ops.advance(timeout)
        return None

    def kill(self):
        self.killed = True


class FakeOps:
    def __init__(self, ud=None, job=None, *, job_raw=None, chunks=(b"hello\n",), rc=0, hang=False, mem_kb=16 * 1024 * 1024,
                 run_rc=None, have_job=True):
        self.ud = copy.deepcopy(UD) if ud is None else ud
        self.objects = {}
        if have_job:
            raw = job_raw if job_raw is not None else json.dumps(JOB if job is None else job).encode()
            self.objects[("shrincs-staging", f"jobs/{PREFIX}/job.json")] = raw
        self.objects[("shrincs-staging", f"jobs/{PREFIX}/input.tar.gz")] = b"\x1f\x8bnot-really-gzip"
        self.results = {}
        self.requests = []  # (method, host, path, headers)
        self.put_statuses = []
        self.runs = []
        self.spawned = []
        self.console_lines = []
        self.files = {}
        self.powered_off = 0
        self.sleeps = []
        self.t = 1_765_000_000.0
        self.mono = 1000.0
        self.chunks, self.rc, self.hang = chunks, rc, hang
        self.container_killed = False
        self.mem_kb = mem_kb
        self.run_rc = run_rc or {}

    def advance(self, s):
        self.mono += s
        self.t += s

    # -- http
    def http(self, method, host, path, headers, body=None, *, tls, out_path=None, max_bytes=0, timeout=0):
        if host == A.IMDS_HOST:
            assert not tls
            if method == "PUT":
                assert path == "/latest/api/token" and "X-aws-ec2-metadata-token-ttl-seconds" in headers
                return 200, b"TOKEN"
            assert headers.get("X-aws-ec2-metadata-token") == "TOKEN", "IMDSv1 call"
            exp = "2026-12-31T00:00:00Z"
            table = {
                "/latest/meta-data/instance-id": IID.encode(),
                "/latest/meta-data/placement/region": b"us-east-1",
                "/latest/user-data": json.dumps(self.ud).encode(),
                "/latest/meta-data/iam/security-credentials/": b"shrincs-runner-io",
                "/latest/meta-data/iam/security-credentials/shrincs-runner-io": json.dumps(
                    {"Code": "Success", "AccessKeyId": "ASIAFAKE", "SecretAccessKey": "s3cr3t", "Token": "tok",
                     "Expiration": exp}).encode(),
            }
            return (200, table[path]) if path in table else (404, b"")
        assert tls and host.endswith(".s3.us-east-1.amazonaws.com"), host
        self.requests.append((method, host, path, headers))
        bucket = host.split(".s3.")[0]
        key = urllib.parse.unquote(path[1:])
        if method == "GET":
            data = self.objects.get((bucket, key))
            if data is None:
                return 403, b"<Error>AccessDenied</Error>"
            if out_path:
                self.files[out_path] = data
                return 200, None
            return 200, data
        if method == "PUT":
            assert headers.get("if-none-match") == "*"
            st = 412 if (bucket, key) in self.results else 200
            if st == 200:
                self.results[(bucket, key)] = body
            self.put_statuses.append(st)
            return st, b""
        raise AssertionError(method)

    # -- processes
    def run(self, argv, *, input=None, timeout=0, cap=0):
        self.runs.append(argv)
        if "podman" in argv:
            sub = argv[argv.index("podman") + 1:]
            if sub[:1] == ["kill"]:
                self.container_killed = True
            if sub[:2] == ["container", "inspect"]:
                return 0, json.dumps([{"HostConfig": {"NetworkMode": "none", "ReadonlyRootfs": True,
                                                      "Memory": 1, "Privileged": False}}]).encode()
        return self.run_rc.get(os.path.basename(argv[0]), 0), b"suite output\nPASS x\n"

    def zstd(self, data):
        if HAVE_ZSTD:
            return subprocess.run(["zstd", "-q", "-c", "-3"], input=data, stdout=subprocess.PIPE, check=True).stdout
        return data

    def spawn(self, argv, cwd):
        self.spawned.append(argv)
        return FakeProc(self, self.chunks, self.rc, self.hang)

    def read_file(self, path, max_bytes=0):
        table = {
            A.IMAGE_MANIFEST: json.dumps({"harness": {"tag": "localhost/shrincs-harness:0123456789ab"}}).encode(),
            "/proc/meminfo": f"MemTotal:       {self.mem_kb} kB\nMemFree: 1 kB\n".encode(),
            "/etc/subuid": b"ubuntu:100000:65536\nrunner:165536:65536\n",
            "/etc/subgid": b"ubuntu:100000:65536\nrunner:231072:65536\n",
        }
        if path not in table:
            raise FileNotFoundError(path)
        return table[path]

    def write_file(self, path, data, mode=0o644):
        self.files[path] = data

    def makedirs(self, path, mode=0o755):
        pass

    def exists(self, path):
        return True

    def getpwnam(self, user):
        assert user == "runner"
        return 1001, 1001, "/home/runner"

    def statvfs(self, path):
        return {"bytes_free": 10 * GIB, "inodes_free": 1000}

    def cpu_count(self):
        return 8

    def time(self):
        return self.t

    def monotonic(self):
        return self.mono

    def sleep(self, s):
        self.sleeps.append(s)
        self.advance(s)

    def console(self, line):
        self.console_lines.append(line)

    def poweroff(self):
        self.powered_off += 1

    # -- helpers
    def events(self):
        out = []
        for line in self.console_lines:
            assert line.startswith("SHRINCS-AGENT ")
            out.append(json.loads(line[len("SHRINCS-AGENT "):]))
        return out

    def result(self):
        return self.results.get(("shrincs-results", f"results/{PREFIX}/result.tar.zst"))


def run_agent(**kw):
    ops = FakeOps(**kw)
    outcome = A.Agent(ops).run()
    return ops, outcome


def with_test(selftest=(), hold=0, scenario="ok"):
    j = copy.deepcopy(JOB)
    j["test"] = {"scenario": scenario, "selftest": list(selftest), "hold_seconds": hold}
    return j


class JobValidation(unittest.TestCase):
    def ok(self, j):
        return A.validate_job(j, A.validate_user_data(UD), IID)

    def bad(self, j, reason=None):
        with self.assertRaises(A.Refuse) as cm:
            self.ok(j)
        if reason:
            self.assertEqual(cm.exception.reason, reason)

    def test_valid(self):
        self.assertEqual(self.ok(copy.deepcopy(JOB))["job_id"], JOB["job_id"])
        self.ok(with_test(["host-isolation", "second-put"], 900))

    def test_rejections(self):
        def mod(**kv):
            j = copy.deepcopy(JOB)
            j.update(kv)
            return j
        self.bad({**JOB, "extra": 1}, "job-keys")
        j = copy.deepcopy(JOB)
        del j["test"]
        self.bad(j, "job-keys")
        self.bad(mod(schema="shrincs-job-2"), "job-schema")
        self.bad(mod(instance_id="i-0fffffffffffffff0"), "job-instance-id")
        self.bad(mod(job_type="crosstest"), "job-type")
        self.bad(mod(timeout_minutes=90), "job-timeout")
        self.bad(mod(timeout_minutes=15.0), "job-timeout")
        self.bad(mod(job_id="../../etc"), "job-id")
        self.bad(mod(evidence_dirs=["findings/FND-1/evidence/../../x"]), "job-evidence-dirs")
        self.bad(mod(evidence_dirs=["/findings/FND-1/evidence"]), "job-evidence-dirs")
        self.bad(mod(evidence_dirs=["findings/FND-2/evidence", "findings/FND-1/evidence"]), "job-evidence-dirs-order")
        self.bad(mod(evidence_dirs=["findings/FND-1/evidence"] * 2), "job-evidence-dirs-order")
        self.bad(mod(evidence_dirs=[f"findings/FND-{i:03d}/evidence" for i in range(51)]), "job-evidence-dirs")
        self.bad(with_test(["rm-rf"]), "job-test-selftest")
        self.bad(with_test(["second-put", "second-put"]), "job-test-selftest")
        self.bad(with_test(hold=901), "job-test-hold-seconds")
        self.bad(with_test(hold=True), "job-test-hold-seconds")
        self.bad(with_test(scenario="pwn"), "job-test-scenario")
        j = with_test()
        j["test"]["deadline_minutes"] = 5
        self.bad(j, "job-test-keys")

    def test_bytes(self):
        ud = A.validate_user_data(UD)
        with self.assertRaises(A.Refuse):
            A.parse_job_bytes(b"\xff", ud, IID)
        with self.assertRaises(A.Refuse):
            A.parse_job_bytes(b" " * (65 * 1024), ud, IID)


class UserDataValidation(unittest.TestCase):
    def test_valid_and_mode_default(self):
        self.assertEqual(A.validate_user_data(UD)["mode"], "quarantine")
        ud = copy.deepcopy(UD)
        del ud["mode"]
        self.assertEqual(A.validate_user_data(ud)["mode"], "live")

    def test_weaker_settings_refused(self):
        cases = [
            ("network", "host", "weaker-network"), ("network", "slirp4netns", "weaker-network"),
            ("read_only_rootfs", False, "weaker-read-only-rootfs"), ("read_only_rootfs", "true", "weaker-read-only-rootfs"),
            ("cap_drop", "NET_RAW", "weaker-cap-drop"), ("no_new_privileges", False, "weaker-no-new-privileges"),
            ("no_new_privileges", 1, "weaker-no-new-privileges"),
        ]
        for k, v, reason in cases:
            ud = copy.deepcopy(UD)
            ud["container"][k] = v
            with self.assertRaises(A.Refuse, msg=k) as cm:
                A.validate_user_data(ud)
            self.assertEqual(cm.exception.reason, reason)
        ud = copy.deepcopy(UD)
        ud["swap"] = True
        with self.assertRaises(A.Refuse):
            A.validate_user_data(ud)

    def test_other_rejections(self):
        for mut in [
            lambda u: u.update(extra=1), lambda u: u.pop("runner_role_id"), lambda u: u.update(runner_role_id="AIDAX"),
            lambda u: u.update(mode="debug"), lambda u: u.update(staging_bucket="a.b.c"),
            lambda u: u["container"].update(pids_limit=100000), lambda u: u["container"].update(tmpfs_size="1T"),
            lambda u: u["container"].pop("work_inodes"), lambda u: u.update(cpus=True), lambda u: u.update(result_max_mib=101),
        ]:
            ud = copy.deepcopy(UD)
            mut(ud)
            with self.assertRaises(A.Refuse):
                A.validate_user_data(ud)

    def test_weaker_user_data_runs_nothing(self):
        ud = copy.deepcopy(UD)
        ud["container"]["network"] = "host"
        ops, outcome = run_agent(ud=ud)
        self.assertEqual(outcome, "error")
        self.assertEqual(ops.requests, [])
        self.assertEqual(ops.spawned, [])
        self.assertEqual(ops.powered_off, 1)
        self.assertIn({"event": "error", "stage": "user-data", "reason": "weaker-network"}, ops.events())


class SigV4(unittest.TestCase):
    def test_aws_documented_s3_get_object(self):
        # AWS S3 docs, "Example: GET Object" (sig-v4-header-based-auth).
        h = A.sigv4_sign("GET", "examplebucket.s3.amazonaws.com", "/test.txt", {}, {"Range": "bytes=0-9"},
                         "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855", "us-east-1", "s3",
                         {"access_key": DOC_KEY_ID,
                          "secret": "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"}, 1369353600)
        self.assertEqual(h["authorization"],
                         f"AWS4-HMAC-SHA256 Credential={DOC_KEY_ID}/20130524/us-east-1/s3/aws4_request, "
                         "SignedHeaders=host;range;x-amz-content-sha256;x-amz-date, "
                         "Signature=f0e8bdb87c964420e857bd35b5d6ed310bd44f0170aba48dd91039c6036bdb41")

    def test_colon_in_key_is_percent_encoded(self):
        self.assertEqual(A.s3_path(f"jobs/{PREFIX}/job.json"), f"/jobs/{RID}%3A{IID}/job.json")
        self.assertEqual(A.uri_encode("a b/é~", encode_slash=False), "a%20b/%C3%A9~")

    def test_requests_use_encoded_keys_token_and_payload_hash(self):
        ops, _ = run_agent()
        paths = [p for _, _, p, _ in ops.requests]
        self.assertIn(f"/jobs/{RID}%3A{IID}/job.json", paths)
        self.assertIn(f"/jobs/{RID}%3A{IID}/input.tar.gz", paths)
        self.assertIn(f"/results/{RID}%3A{IID}/result.tar.zst", paths)
        for m, host, _, h in ops.requests:
            self.assertEqual(h["x-amz-security-token"], "tok")
            self.assertIn("x-amz-security-token", h["authorization"])
        put = next(r for r in ops.requests if r[0] == "PUT")
        self.assertEqual(put[1], "shrincs-results.s3.us-east-1.amazonaws.com")
        body = ops.result()
        self.assertEqual(put[3]["x-amz-content-sha256"], A._sha256_hex(body))
        self.assertIn("if-none-match", put[3]["authorization"].split("SignedHeaders=")[1].split(",")[0].split(";"))


class Podman(unittest.TestCase):
    def test_argv(self):
        ops, outcome = run_agent()
        self.assertEqual(outcome, "passed")
        argv = ops.spawned[0]
        self.assertEqual(argv[:6], ["runuser", "-u", "runner", "--", "env", "-i"])
        self.assertIn("XDG_RUNTIME_DIR=/run/user/1001", argv)
        self.assertIn("DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1001/bus", argv)
        p = argv[argv.index("podman"):]
        self.assertEqual(p[1], "run")

        def val(flag):
            return [p[i + 1] for i, x in enumerate(p) if x == flag]
        self.assertEqual(val("--network"), ["none"])
        self.assertIn("--read-only", p)
        self.assertEqual(val("--tmpfs"), ["/tmp:rw,noexec,nosuid,size=1g"])
        self.assertEqual(val("--cap-drop"), ["ALL"])
        self.assertEqual(val("--security-opt"), ["no-new-privileges"])
        self.assertEqual(val("--pids-limit"), ["4096"])
        self.assertEqual(val("--memory"), val("--memory-swap"))
        self.assertEqual(val("--cpus"), ["8"])
        self.assertEqual(val("--user"), ["1000:1000"])
        self.assertEqual(val("--log-opt"), ["max-size=20m"])
        vols = val("-v")
        self.assertIn(f"{A.INPUT_TARBALL}:/input/input.tar.gz:ro,nodev,nosuid,noexec", vols)
        self.assertIn(f"{A.JOB_FILE}:/input/job.json:ro,nodev,nosuid,noexec", vols)
        self.assertIn(f"{A.WORK_DIR}:/work:rw,nodev,nosuid", vols)
        self.assertIn(f"{A.HARNESS_DIR}:/harness:ro,nodev,nosuid", vols)
        self.assertEqual(p[-2:], ["localhost/shrincs-harness:0123456789ab", "/harness/run-harness.sh"])
        for forbidden in ("--privileged", "--network=host", "--net", "--cap-add", "--device", "--userns", "--pid",
                          "--ipc", "--uts", "--security-opt=seccomp=unconfined"):
            self.assertNotIn(forbidden, p)
        self.assertFalse(any("unconfined" in x or x.startswith("--privileged") for x in p))
        # job.json mounted is the validated re-serialisation, the tarball is stored raw and never unpacked.
        self.assertEqual(json.loads(ops.files[A.JOB_FILE]), JOB)
        self.assertEqual(ops.files[A.INPUT_TARBALL], b"\x1f\x8bnot-really-gzip")
        self.assertFalse(any(a[0] in ("tar", "gzip", "gunzip", "bsdtar") for a in ops.runs))

    def test_memory_clamp(self):
        ops, _ = run_agent(mem_kb=16 * 1024 * 1024 - 400 * 1024)  # ~15.6 GiB visible
        p = ops.spawned[0]
        mem = p[p.index("--memory") + 1]
        expect = (16 * 1024 * 1024 - 400 * 1024) * 1024 - A.MEM_HOST_RESERVE
        expect -= expect % (1024 * 1024)
        self.assertEqual(mem, f"{expect // (1024 * 1024)}m")
        ops, _ = run_agent(mem_kb=64 * 1024 * 1024)
        p = ops.spawned[0]
        self.assertEqual(p[p.index("--memory") + 1], "16384m")
        ops, outcome = run_agent(mem_kb=1024 * 1024)
        self.assertEqual(outcome, "agent-error")
        self.assertEqual(ops.spawned, [])

    def test_work_volume(self):
        ops, _ = run_agent()
        mkfs = next(a for a in ops.runs if a[0] == "mkfs.ext4")
        self.assertEqual(mkfs[mkfs.index("-N") + 1], "200000")
        self.assertEqual(mkfs[mkfs.index("-m") + 1], "0")
        # runner's subuid range starts at 165536: container uid 1000 -> 165536 + 999.
        self.assertIn("root_owner=166535:232071,nodiscard", mkfs)
        mount = next(a for a in ops.runs if a[0] == "mount")
        self.assertIn("loop,nodev,nosuid,noatime", mount)
        alloc = next(a for a in ops.runs if a[0] == "fallocate")
        self.assertEqual(alloc[1:3], ["-l", "4G"])

    def test_mapped_id(self):
        self.assertEqual(A.mapped_id("runner:100000:65536\n", "runner", 1000), 100999)
        with self.assertRaises(A.AgentError):
            A.mapped_id("runner:100000:500\n", "runner", 1000)
        with self.assertRaises(A.AgentError):
            A.mapped_id("other:100000:65536\n", "runner", 1000)

    def test_firewall_missing_refuses(self):
        ops, outcome = run_agent(run_rc={"nft": 1})
        self.assertEqual(outcome, "agent-error")
        self.assertEqual(ops.spawned, [])
        self.assertIsNotNone(ops.result())


class Lifecycle(unittest.TestCase):
    def manifest(self, ops):
        if not HAVE_ZSTD:
            self.skipTest("zstd CLI missing")
        files = untar(zstd_d(ops.result()))
        return json.loads(files["manifest.json"]), files.get("log.txt", b"")

    def test_passed_and_failed(self):
        ops, outcome = run_agent(chunks=[b"ok\n"], rc=0)
        m, log = self.manifest(ops)
        self.assertEqual((m["status"], m["exit_code"]), ("passed", 0))
        self.assertEqual(set(m), {"schema", "instance_id", "job_type", "status", "exit_code", "duration_s"})
        self.assertEqual(m["instance_id"], IID)
        self.assertIn(b"ok\n", log)
        ops, outcome = run_agent(rc=1)
        self.assertEqual(self.manifest(ops)[0]["status"], "failed")
        ops, outcome = run_agent(rc=6)
        self.assertEqual(self.manifest(ops)[0]["status"], "skipped")
        ops, outcome = run_agent(rc=3)
        self.assertEqual(self.manifest(ops)[0]["status"], "error")
        self.assertEqual(ops.powered_off, 1)
        ev = [e["event"] for e in ops.events()]
        self.assertEqual(ev, ["start", "job", "container-exit", "upload", "shutdown"])

    def test_timeout(self):
        ops, outcome = run_agent(hang=True, chunks=[b"spinning\n"])
        self.assertEqual(outcome, "error")
        self.assertTrue(any("kill" in a and "podman" in a for a in ops.runs))
        m, log = self.manifest(ops)
        self.assertEqual((m["status"], m["exit_code"]), ("error", -1))
        self.assertGreaterEqual(m["duration_s"], 15 * 60)
        self.assertIn(b"wall-clock timeout", log)
        self.assertEqual(ops.powered_off, 1)

    def test_log_cap(self):
        ud = copy.deepcopy(UD)
        ud["container"]["log_max_size"] = "64k"
        ops, _ = run_agent(ud=ud, chunks=[b"A" * 50000, b"B" * 50000, b"C" * 50000])
        ex = next(e for e in ops.events() if e["event"] == "container-exit")
        self.assertEqual(ex["log_bytes"], 64 * 1024)
        self.assertEqual(ex["log_dropped"], 150000 - 64 * 1024)
        _, log = self.manifest(ops)
        self.assertLessEqual(len(log), 64 * 1024)
        self.assertIn(b"log truncated", log)
        self.assertNotIn(b"C", log.split(b"container output follows")[1].split(b"shrincs-agent")[0])

    @unittest.skipUnless(HAVE_ZSTD, "zstd CLI missing")
    def test_result_shrinks_to_fit(self):
        ops = FakeOps()
        log = os.urandom(300_000)  # incompressible
        out, shrunk = A.build_result(ops, {"schema": "shrincs-result-1"}, log, 100_000, 0)
        self.assertTrue(shrunk)
        self.assertLessEqual(len(out), 100_000)
        files = untar(zstd_d(out))
        self.assertEqual(sorted(files), ["log.txt", "manifest.json"])
        self.assertTrue(files["log.txt"].endswith(A.TRUNC_MARK))

    def test_tar_format(self):
        b = A.build_tar({"a": 1}, b"x" * 700, 5)
        self.assertEqual(b[257:263], b"ustar\x00")
        with tarfile.open(fileobj=io.BytesIO(b)) as tf:
            ms = tf.getmembers()
        self.assertEqual([(m.name, m.type, m.size, m.mode) for m in ms],
                         [("manifest.json", tarfile.REGTYPE, 8, 0o644), ("log.txt", tarfile.REGTYPE, 700, 0o644)])
        with tarfile.open(fileobj=io.BytesIO(A.build_tar({"a": 1}, b"x", 5, b"h" * 3))) as tf:
            self.assertEqual([(m.name, m.size) for m in tf.getmembers()],
                             [("manifest.json", 8), ("log.txt", 1), ("host.txt", 3)])

    def test_no_job_powers_off_without_upload(self):
        ops, outcome = run_agent(have_job=False)
        self.assertEqual(outcome, "no-job")
        self.assertEqual(ops.results, {})
        self.assertEqual(ops.powered_off, 1)
        self.assertGreaterEqual(sum(ops.sleeps), A.JOB_POLL_MAX_S)

    def test_rejected_job_uploads_error(self):
        j = copy.deepcopy(JOB)
        j["instance_id"] = "i-0fffffffffffffff0"
        ops, outcome = run_agent(job=j)
        self.assertEqual(outcome, "job-rejected")
        self.assertEqual(ops.spawned, [])
        self.assertNotIn(A.INPUT_TARBALL, ops.files)
        m, log = self.manifest(ops)
        self.assertEqual((m["status"], m["exit_code"]), ("error", -1))
        self.assertIn(b"job-instance-id", log)

    def test_job_json_is_not_trusted_text(self):
        ops, outcome = run_agent(job_raw=b'{"schema": "\x1b]52;c;evil\x07"}')
        self.assertEqual(outcome, "job-rejected")
        self.assertFalse(any("evil" in line for line in ops.console_lines))


class Quarantine(unittest.TestCase):
    def test_second_put_expects_412(self):
        ops, outcome = run_agent(job=with_test(["second-put"]))
        self.assertEqual(outcome, "passed")
        self.assertEqual(ops.put_statuses, [200, 412])
        sp = next(e for e in ops.events() if e["event"] == "second-put")
        self.assertEqual(sp, {"event": "second-put", "status": 412, "ok": True})

    def test_hang_host(self):
        ops, outcome = run_agent(job=with_test(["hang-host", "second-put"]))
        self.assertEqual(outcome, "hang")
        self.assertEqual(ops.powered_off, 0)
        self.assertEqual(ops.spawned, [])
        self.assertEqual(ops.results, {})
        self.assertNotIn("shutdown", [e["event"] for e in ops.events()])
        self.assertIn("hang", [e["event"] for e in ops.events()])

    @unittest.skipUnless(HAVE_ZSTD, "zstd CLI missing")
    def test_host_report_isolation_and_hold(self):
        ops, outcome = run_agent(job=with_test(["host-isolation"], hold=120))
        self.assertIn([A.ISOLATION_SUITE, "--where", "host"], ops.runs)
        files = untar(zstd_d(ops.result()))
        self.assertEqual(sorted(files), ["host.txt", "log.txt", "manifest.json"])
        log, host = files["log.txt"], files["host.txt"]
        # Host sections live only in host.txt: nothing the container prints can precede them there.
        self.assertTrue(host.startswith(b"== host report ==\n"))
        self.assertIn(b"\nroot_fs_bytes_free_before=", host)
        self.assertIn(b"\nroot_fs_inodes_free_after=", host)
        self.assertIn(b"== host isolation ==\nsuite output", host)
        self.assertNotIn(b"== host report ==", log)
        self.assertNotIn(b"== host isolation ==", log)
        self.assertNotIn(b"suite output", log)
        st = next(e for e in ops.events() if e["event"] == "selftest")
        self.assertEqual((st["name"], st["ok"]), ("host-isolation", True))
        self.assertEqual(ops.sleeps[-1], 120)
        self.assertEqual(ops.powered_off, 1)

    def test_hold_is_clamped(self):
        ops, _ = run_agent(job=with_test(hold=900))
        self.assertEqual(ops.sleeps[-1], A.HOLD_MAX_S)
        self.assertEqual(A.HOLD_MAX_S, 300)
        self.assertNotIn(900, ops.sleeps)
        self.assertEqual(ops.powered_off, 1)

    @unittest.skipUnless(HAVE_ZSTD, "zstd CLI missing")
    def test_live_mode_ignores_test(self):
        ud = copy.deepcopy(UD)
        ud["mode"] = "live"
        ops, outcome = run_agent(ud=ud, job=with_test(["hang-host", "host-isolation", "second-put"], hold=900))
        self.assertEqual(outcome, "passed")
        self.assertEqual(ops.powered_off, 1)
        self.assertEqual(len(ops.spawned), 1)
        self.assertEqual(ops.put_statuses, [200])
        self.assertNotIn([A.ISOLATION_SUITE, "--where", "host"], ops.runs)
        self.assertNotIn(900, ops.sleeps)
        files = untar(zstd_d(ops.result()))
        self.assertNotIn("host.txt", files)
        self.assertNotIn(b"== host report ==", files["log.txt"])
        job_ev = next(e for e in ops.events() if e["event"] == "job")
        self.assertEqual((job_ev["test"], job_ev["test_ignored"]), (None, True))

    def test_no_test_no_selftests_in_quarantine(self):
        ops, _ = run_agent()
        self.assertEqual(ops.put_statuses, [200])
        self.assertNotIn([A.ISOLATION_SUITE, "--where", "host"], ops.runs)
        if HAVE_ZSTD:
            self.assertEqual(sorted(untar(zstd_d(ops.result()))), ["log.txt", "manifest.json"])


if __name__ == "__main__":
    unittest.main()
