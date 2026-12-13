"""Splits the merged rows of TVS-000026 into the two data files of the set, and puts them together again.

A file in this repository may have at most 262,144 bytes (policy/paths.yaml, max_file_bytes). The merged rows of this
set (for every vector: the R1 result, the entry-assertion trace, the annotation counts and the wallet and node
results, one JSON object per line) take 341,161 bytes. So the entry-assertion trace of each vector row is kept in a
file of its own.

  python3 -I split305.py merged.jsonl DIR
      writes DIR/vectors.jsonl and DIR/entry-assertions.jsonl, then joins them again and compares with merged.jsonl
  python3 -I split305.py --join DIR merged.jsonl
      writes the merged rows again from the two files in DIR

vectors.jsonl has every row of merged.jsonl, in the same order. Key rows ("kind": "key") are unchanged. In a vector
row, observed.r1_reference.entry_assertions is replaced, at the same place, by entry_assertions_summary:
  sites       number of assertion sites evaluated on the way
  evaluated   evaluations, summed over the sites
  fails       failures, summed over the sites
  min_margin  smallest numeric margin over the sites (null when no site has a numeric margin)
  file        "entry-assertions.jsonl"
entry-assertions.jsonl has one line per vector row, in the same order: {"id": ..., "entry_assertions": {...}}, the
object taken out of that row, unchanged.

It reads and writes JSON only and runs no SHRINCS code. Standard library only.
"""
import hashlib, json, os, sys

CAP = 262144  # policy/paths.yaml, max_file_bytes
MAIN = "vectors.jsonl"
SIDE = "entry-assertions.jsonl"


def load(path):
    text = open(path, "rb").read().decode("utf-8")
    assert text.endswith("\n"), path
    rows = [json.loads(line) for line in text.split("\n")[:-1]]
    assert dump(rows) == text, "%s does not re-serialise byte for byte" % path
    return text, rows


def dump(rows):
    return "".join(json.dumps(row) + "\n" for row in rows)


def summary(ea):
    margins = [e["min_margin"] for e in ea.values() if "min_margin" in e]
    return {"sites": len(ea),
            "evaluated": sum(e["evaluated"] for e in ea.values()),
            "fails": sum(e["fails"] for e in ea.values()),
            "min_margin": min(margins) if margins else None,
            "file": SIDE}


def swap(row, old_key, new_key, new_value):
    """A copy of a vector row with one key of observed.r1_reference replaced at the same place."""
    ref = {}
    for k, v in row["observed"]["r1_reference"].items():
        if k == old_key:
            ref[new_key] = new_value
        else:
            ref[k] = v
    assert new_key in ref, (row["id"], old_key)
    out = dict(row)
    out["observed"] = dict(row["observed"])
    out["observed"]["r1_reference"] = ref
    return out


def split(rows):
    main, side = [], []
    for row in rows:
        if row.get("kind") == "key":
            main.append(row)
            continue
        ea = row["observed"]["r1_reference"]["entry_assertions"]
        main.append(swap(row, "entry_assertions", "entry_assertions_summary", summary(ea)))
        side.append({"id": row["id"], "entry_assertions": ea})
    return main, side


def join(main, side):
    traces = {s["id"]: s["entry_assertions"] for s in side}
    assert len(traces) == len(side), "an id appears twice in " + SIDE
    rows = []
    for row in main:
        if row.get("kind") == "key":
            rows.append(row)
            continue
        ea = traces.pop(row["id"])
        assert row["observed"]["r1_reference"]["entry_assertions_summary"] == summary(ea), row["id"]
        rows.append(swap(row, "entry_assertions_summary", "entry_assertions", ea))
    assert not traces, "lines without a vector row in " + SIDE
    return rows


def main(argv):
    if argv[1:2] == ["--join"]:
        directory, merged_path = argv[2:]
        _, main_rows = load(os.path.join(directory, MAIN))
        _, side_rows = load(os.path.join(directory, SIDE))
        out = dump(join(main_rows, side_rows)).encode("utf-8")
        open(merged_path, "wb").write(out)
        print("%s: %d bytes, sha256 %s" % (merged_path, len(out), hashlib.sha256(out).hexdigest()))
        return
    merged_path, directory = argv[1:]
    text, rows = load(merged_path)
    print("%s: %d bytes, sha256 %s" % (merged_path, len(text.encode("utf-8")), hashlib.sha256(text.encode("utf-8")).hexdigest()))
    main_rows, side_rows = split(rows)
    for name, part in ((MAIN, main_rows), (SIDE, side_rows)):
        out = dump(part).encode("utf-8")
        assert len(out) <= CAP, (name, len(out))
        open(os.path.join(directory, name), "wb").write(out)
        print("%s: %d lines, %d bytes, sha256 %s" % (name, len(part), len(out), hashlib.sha256(out).hexdigest()))
    _, main_back = load(os.path.join(directory, MAIN))
    _, side_back = load(os.path.join(directory, SIDE))
    assert dump(join(main_back, side_back)) == text
    print("joined again: equal to %s byte for byte" % merged_path)


if __name__ == "__main__":
    main(sys.argv)
