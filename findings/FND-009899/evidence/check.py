"""Read ten exact public source blobs as data and print the expected class map."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import re
import sys

BLOBS = {
    "cpp/kat/kat_gen_fail.cpp": "e84eace85fc4cdd6c41d01597d5e59691a5aa374",
    "cpp/kat/kat_gen_pass.cpp": "99e8a706d6ae7a745db1e5a03f1897bc3fed2346",
    "cpp/include/constants.h": "1c095a51a8d1c67543d1efd0e556e5d46e09fe47",
    "ledger/test_shrincs.py": "9423200fa1cab604f959924a26dd25cb5d9f30f2",
    "lock/tests/src/tests.rs": "2f9cfaeb9434598266fe2343ac8dffef1428ba4f",
    "lock/tests/src/lib.rs": "9d761415f8026abe75cbd3d6a7f3caefd9ea916e",
    "lock/.github/workflows/ci.yml": "e37edaf9bd01981f6beeecbb13b6de3ff013a0ab",
    "lock/Makefile": "55ca94613461ef0bd8d5c955ad4a7abfc4c63367",
    "lock/tests/Cargo.toml": "3cdfefe5edbfda517f698c8568ea9c871a70c4a9",
    "lock/docs/shrincs-lock-spec.md": "686823c7a3b9bb5d22a9251bf327cb210c8563cc"
}
if not __debug__:
    raise SystemExit("Requires assertions")
root = Path(sys.argv[1])
texts = {}
for name, oid in BLOBS.items():
    data = (root / name).read_bytes()
    header = b"blob " + str(len(data)).encode() + b"\0"
    if hashlib.sha1(header + data).hexdigest() != oid:
        raise SystemExit("Unexpected source bytes in " + name)
    texts[name] = data.decode("utf8")

fail = texts["cpp/kat/kat_gen_fail.cpp"]
good = texts["cpp/kat/kat_gen_pass.cpp"]
constants = texts["cpp/include/constants.h"]
ledger = texts["ledger/test_shrincs.py"]
lock = texts["lock/tests/src/tests.rs"]

def line_numbers(s, pattern):
    return [n for n, line in enumerate(s.splitlines(), 1) if re.search(pattern, line)]

# Source-specific checks. The classification below is a review of these statements.
assert "run: make test" in texts["lock/.github/workflows/ci.yml"]
assert "cargo test --release" in texts["lock/Makefile"]
assert "mod tests;" in texts["lock/tests/src/lib.rs"]
assert 'package = "shrincs-rs"' in texts["lock/tests/Cargo.toml"]
assert "32 bytes long" in texts["lock/docs/shrincs-lock-spec.md"]
assert line_numbers(lock, r"^#\[test\]") == [179,244,311,387,404,423,442,464]
assert line_numbers(lock, r"\.verify_tx\(") == [236,301,379,420,439,461,483]
assert line_numbers(lock, r"verify_tx.*\.is_err\(") == [420,439,461,483]
assert line_numbers(lock, r"build_signed_tx\(") == [98,118,133,418,437]
assert line_numbers(lock, r"wrong_message,") == [416,435]
assert line_numbers(lock, r"serialize_pk\(&other_pk\)") == [455,477]
assert "InvalidState" in lock and "1..=3u32" in lock
assert line_numbers(ledger, r"^ +test_sign\(") == [73]
assert line_numbers(ledger, r"len\(response\) !=") == [64]
assert not re.search(r"\.rsp|kat_gen_fail", lock + ledger, re.I)
assert "HSF" in good and "advance_to(sk, st, target_q)" in good
assert line_numbers(fail, r"count\+\+") == [261,287,317,345,374,400,421,442,474]
assert line_numbers(fail, r"for \(int ci ") == [238,296,362,388]
assert "MAX_SF_SIZE" in fail.splitlines()[414]
assert "HSF + 1" in fail.splitlines()[457]
b_profile = constants.split("#if defined(SHRINCS_B)")[1].split("#elif")[0]
def number(s, key):
    return int(re.search(r"\b"+key+r"\s*=\s*(\d+)", s)[1])
assert number(b_profile, "HSF") == 141
assert number(b_profile, "SWN") == 2040 and number(b_profile, "M_MAX") == 91
n, randomness = [number(constants, k) for k in ("N", "R_LEN")]
chains, height, sl, layers, k, bound = [
    number(b_profile, key) for key in ("L", "HSF", "HSL", "D", "K", "M_MAX")]
wots = randomness + 4 + chains*n
sf = n + wots + height*n
stateless = n + randomness + (k+bound)*n + layers*(wots+sl//layers*n)
assert (n+wots+n, sf, stateless) == (324, 2564, 2568)
assert line_numbers(lock, r"\.lock\(Some\(Bytes::from\(signature\)") == [104]
assert line_numbers(lock, r"\bsign_(?:stateful|stateless)::<") == [117,132,399,416,435]
assert line_numbers(lock, r"let tx = sign_tx_") == [232,290,366,459,481]
assert line_numbers(fail, r"shrincs_verify\(msg, bad,") == [368,394]
assert line_numbers(fail, r"shrincs_verify\(msg, sig, MAX_SF_SIZE") == [415]
assert line_numbers(good, r"^\s*HSF,?$") == [136]
m = number(fail, "N_MSG")
r = number(fail, "N_CORRUPTIONS")
labels = re.findall(r'"SHRINCS-%s ((?:stateful|stateless|cross-type) [a-z-]+) ', fail)
assert len(labels) == len(set(labels)) == 9
# Indices into the zero-based record order, assuming each scheduled write occurs.
one = [0,1]*r + [2,3]*r + [4]*r + [5]*r + [6,7]
order = one*m + [8]
assert len(order) == 1551
# Separate formula check for each count.
for count, value in enumerate(order):
    j = count % 62
    want = (8 if count == 1550 else j%2 if j < 20 else
            2+j%2 if j < 40 else 4 if j < 50 else 5 if j < 60 else j-54)
    assert value == want

# Test names for category matches only. No imported response rows are asserted.
matches = {
    "stateful wrong-msg": "wrong_message_stateful",
    "stateless wrong-msg": "wrong_message_stateless",
    "stateful wrong-pk": "wrong_pubkey_stateful",
    "stateless wrong-pk": "wrong_pubkey_stateless",
    "stateful invalid-state": "stateful_invalid_state",
}
assert set(matches) <= set(labels)
rows = []
for i, label in enumerate(labels):
    test = None
    if label in matches:
        test = "test_shrincs_lock_" + matches[label]
        assert lock.count("fn " + test + "()") == 1
    rows.append(dict(label=label, operation="verify" if i < 7 else "sign",
                     lock_analogue=test, ledger_analogue=None,
                     count_ids=[n for n, v in enumerate(order) if v == i]))
assert Counter(n for row in rows for n in row["count_ids"]) == Counter(range(1551))
assert [len(row["count_ids"]) for row in rows] == [250]*6+[25,25,1]
missing = [row for row in rows if not row["lock_analogue"]]
assert [len(row["count_ids"]) for row in missing] == [250,250,25,1]
for row in rows:
    print(json.dumps(row, separators=(",", ":"), sort_keys=True))
