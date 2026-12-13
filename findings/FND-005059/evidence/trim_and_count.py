#!/usr/bin/env python3
"""How the files under evidence/sandbox/ were prepared from the full sandbox output.

Python standard library only. It builds and runs nothing; it only copies text.

Usage: python -I trim_and_count.py <full-output-dir> <dest-dir>

For rows 2, 8, 19, 24 and 29 it copies out-<n>.txt. A file longer than 70
lines is cut to its first 60 and last 10 lines with one marker line between
them. Because the cut hides most compiler messages of rows 2 and 19, it also
writes error-kinds.txt: for each of the five rows, every distinct line of the
FULL output that starts with "error", with its count.
"""
import collections
import pathlib
import sys

ROWS = (2, 8, 19, 24, 29)
HEAD, TAIL = 60, 10


def main(src, dst):
    src, dst = pathlib.Path(src), pathlib.Path(dst)
    kinds = []
    for n in ROWS:
        lines = (src / f"out-{n}.txt").read_text(encoding="utf-8").splitlines()
        if len(lines) > HEAD + TAIL:
            cut = len(lines) - HEAD - TAIL
            kept = lines[:HEAD] + [
                f"# [... {cut} lines omitted here (lines {HEAD + 1}-{len(lines) - TAIL} of {len(lines)}); "
                f"the kinds of error they contain are counted in error-kinds.txt ...]"
            ] + lines[-TAIL:]
        else:
            kept = lines
        (dst / f"out-{n}.txt").write_text("\n".join(kept) + "\n", encoding="utf-8", newline="\n")
        count = collections.Counter(l for l in lines if l.startswith("error"))
        kinds.append(f"== out-{n}.txt: {len(lines)} lines in full, {len(kept)} kept; {lines[0]}")
        for text, c in sorted(count.items(), key=lambda kv: (-kv[1], kv[0])):
            kinds.append(f"{c:4d}  {text}")
        kinds.append("")
    (dst / "error-kinds.txt").write_text("\n".join(kinds), encoding="utf-8", newline="\n")
    print("\n".join(kinds))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
