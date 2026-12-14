"""Check stateful.gsr build inputs from raw public bytes. Standard library only."""
import json
from pathlib import Path
import sys


def expected(raw, depth):
    width = depth // 8
    context = b"bitcoin-tx"
    prefix = bytes([0, len(context)]) + context + raw[16:32]
    ctr = 1 + 16 + width
    chains = ctr + 2
    auth = depth * 16
    return dict(PKS="0x" + raw[:16].hex(), SFR="0x" + raw[32:].hex(),
                PREFIX="0x" + prefix.hex(), SELECTOR="0x00570b222f03",
                LEVELS=depth, IDX=width, SIGLEN=chains + 32 * 16 + auth,
                HB=hex(255 - depth), PAD=(8 - width) * 8, CTR=ctr,
                CHAINS=chains, AUTH=auth)


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("repeated JSON field")
    return obj


def check(path):
    todo = {(depth, bytes(range(start, start + 48)).hex())
            for depth in range(8, 65, 8) for start in (0, 128)}
    samples = {}
    for line in path.read_text(encoding="ascii").splitlines():
        row = json.loads(line, object_pairs_hook=unique)
        if set(row) != {"public_hex", "depth", "params"}:
            raise ValueError("unexpected record fields")
        depth, key, params = row["depth"], row["public_hex"], row["params"]
        if type(depth) is not int or (depth, key) not in todo:
            raise ValueError("unknown or duplicate input")
        todo.remove((depth, key))
        raw = bytes.fromhex(key)
        want = expected(raw, depth)
        if set(params) != set(want):
            raise ValueError("expected twelve named parameters")
        for name, value in want.items():
            if type(params[name]) is not type(value) or params[name] != value:
                raise ValueError(f"depth {depth} input {key[:2]} field {name}")
        public = bytes.fromhex(params["PKS"][2:] + params["PREFIX"][-32:]
                               + params["SFR"][2:])
        samples.setdefault(depth, []).append((raw, public))
    if todo:
        raise ValueError(f"missing {len(todo)} inputs")

    tested = matched = 0
    for pair in samples.values():
        inputs, outputs = zip(*pair)
        copies = list(zip(*inputs))
        choices = copies + [(255 - a, 255 - b) for a, b in copies]
        choices.extend((c, c) for c in range(256))
        if len(set(choices)) != 352:
            raise ValueError("some sources are indistinguishable")
        for position, observed in enumerate(zip(*outputs)):
            hits = [i for i, candidate in enumerate(choices) if observed == candidate]
            tested += len(choices)
            matched += len(hits)
            if hits != [position]:
                raise ValueError(f"ambiguous or wrong source at {position}")
    print(f"{len(samples)} depths, 16 inputs, 192 fields")
    print(f"{tested} comparisons, {matched} matches, {tested - matched} excluded")


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit("usage: check.py [cases.jsonl]")
    check(Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).with_name("cases.jsonl"))
