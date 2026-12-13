"""Offline SHA-256 conformance checks on public test data. Run without -O."""
from hashlib import sha1, sha256, shake_256
from itertools import product
from pathlib import Path
import hmac
import json
import re
import sys

if not __debug__ or len(sys.argv) != 3:
    raise SystemExit("python -I check.py REVIEW/crosstest/vectors BIP/tools/gen_test_vectors.py")


def read(path, blob):
    data = Path(path).read_bytes().replace(b"\r\n", b"\n")
    assert sha1(b"blob %d\0" % len(data) + data).hexdigest() == blob, path
    return data.decode("utf-8")


def rows(n, blob):
    path = Path(sys.argv[1]) / f"TVS-{n:06}" / "vectors.jsonl"
    return [json.loads(line) for line in read(path, blob).splitlines()]


def digest(data):
    return sha256(data).digest()


def fixture(label):
    return shake_256(("TVS-000022/" + label).encode()).digest(48)


def mask(block, byte):
    assert len(block) == 64
    return bytes(x ^ byte for x in block)


def result(inner, outer, body):
    return digest(outer + digest(inner + body))[:16]


def pads(block):
    return mask(block, 0x36), mask(block, 0x5c)


def mac(key, body):
    return hmac.digest(key, body, "sha256")[:16]


kg = rows(21, "2ec007e9cd368d3665748fbf82bfbf69e8e26338")
signed = rows(22, "3344856a1a383a86fc72d43fa54cb023f24d1de8")
multi = rows(23, "1e17fc9f7d3016f8d0b26c240b96170fc29c7192")
src = read(sys.argv[2], "2dfbbec79496aa958a73889410961f10d1c263a5").splitlines()
assert (len(kg), len(signed), len(multi)) == (9, 19, 85)

# Read public test literals as text. Do not import or run the generator.
tags = re.findall('seed=b"([^"]+)"', "\n".join(src[25:33]))
assert len(tags) == 6 and tags == [r["input"]["tag"] for r in multi if r["op"] == "keygen"]
official = [digest((t+"1").encode()) + digest((t+"2").encode())[:16] for t in tags]
refs = [r["input"]["key"] for r in multi if r["op"] == "sign+verify"]
assert all(refs.count(f"keygen.csv row {i} ({t})") == 3 for i, t in enumerate(tags, 1))
sign_inputs = []
for j, line in enumerate(src):
    if line.strip() == "seckey=unhexlify(":
        chunks = re.findall('b"([0-9a-f]+)"', "".join(src[j+1:j+4]))
        sign_inputs.append(bytes.fromhex("".join(chunks)))
assert len(sign_inputs) == 6 and len(set(sign_inputs) - set(official)) == 1
extra = {bytes.fromhex(r["input"]["seed"]) for r in kg}
assert len(extra) == 2
seeds = set(official + sign_inputs) | extra | {fixture(t+"-test-seed") for t in ("compact", "balanced")}
assert all(len(s) == 48 for s in seeds)
assert len(seeds) == len({s[32:] for s in seeds}) == len({s[16:32] for s in seeds}) == 11

zero, ff = bytes(48), b"\xff" * 48
sf_count = 0
for row in signed:
    data = row["input"]
    sig, pk, ctx, msg = (bytes.fromhex(data[k]) for k in ("signature", "pubkey", "ctx", "message"))
    seed = fixture(("compact" if "compact" in row["id"] else "balanced") + "-test-seed")
    key, public = seed[16:32], seed[32:]
    assert public == pk[:16]
    prefix = bytes([0, len(ctx)]) + ctx
    sf = sig[0] != 255
    if sf:
        sf_count += 1
        leaf = sig[:1] + row["depth_index"][1].to_bytes(8, "big")
        body = public + leaf + prefix + pk[16:32] + msg
    else:
        body = fixture("stateless-test-randomness")[:16] + prefix + pk[32:] + msg
    inner, outer = pads(key + (ff if sf else zero))
    alt_i, alt_o = pads(key + (zero if sf else ff))
    want = sig[1:17]
    assert want == mac(key + (ff if sf else b""), body) == result(inner, outer, body)
    for pair in [(outer, inner), (alt_i, outer), (inner, alt_o), (alt_i, alt_o)]:
        assert result(*pair, body) != want
    assert all(mac(key + zero[:n], body) == mac(key, body) for n in range(49))
    if sf:
        assert all(mac(key + ff[:n], body) != want for n in range(48))
assert sf_count == 18

# Raw PRF inputs only. No signatures or signer state.
public = bytes(range(32, 48))
leaf = bytes([250]) + (5).to_bytes(8, "big")
message = bytes(range(30))
body = public + leaf + message
keys = (bytes(range(16)), bytes(range(15)) + b"\x0e")
assert len(body) == 55
tails = {a[:n] + b[n:] for a, b in [(zero, ff), (ff, zero)] for n in range(49)}
blocks = {mask(k+t, v) for k, t, v in product(keys, tails, (0x36, 0x5c))}
assert len(tails) == 96 and len(blocks) == 384
inside = [digest(i + body) for i in blocks]
assert len({digest(o + x)[:16] for o in blocks for x in inside}) == 147456

states = [(0, "sl"), (1, "sl"), (1, "sf"), (0, "sf")]
walk = [states[i] for i in (0, 1, 2, 3, 0, 3, 2, 1, 0)]
edges = {(a, b) for a, b in product(states, repeat=2) if (a[0] != b[0]) ^ (a[1] != b[1])}
assert set(zip(walk, walk[1:])) == edges and len(walk) == len(edges) + 1 == 9
previous = None
for step, (which, mode) in enumerate(walk):
    key = keys[which]
    sf = mode == "sf"
    inner, outer = pads(key + (ff if sf else zero))
    want = mac(key + (ff if sf else b""), body)
    assert want == result(inner, outer, body)
    row = dict(step=step, mode=mode, sk_prf=key.hex(), M=(message if sf else leaf+message).hex(),
               expected_R=want.hex(), swapped_R=result(outer, inner, body).hex(),
               previous_inner_R=None, previous_outer_R=None, previous_both_R=None)
    if sf:
        row.update(pk_seed=public.hex(), leaf_height=250, leaf_index=5)
    else:
        row.update(opt_rand=public.hex())
    if previous:
        i, o = previous
        row.update(previous_inner_R=result(i, outer, body).hex(),
                   previous_outer_R=result(inner, o, body).hex(),
                   previous_both_R=result(i, o, body).hex())
        assert len({v for k, v in row.items() if k.endswith("_R")}) == 5
    print(json.dumps(row, sort_keys=True, separators=(",", ":")))
    previous = inner, outer
