"""Print the deterministic public fixtures. No wallet or network inputs."""
import json

from wallet_model import R, DEPTH, N, Tree, fold, plain, intent


def fixtures():
    packet = 0x5555555
    path = Tree({packet ^ (1 << b): 257 ** b + 1 for b in range(DEPTH)}, DEPTH).path(packet)
    cases = []

    def add(name, word, x, i, outcome, *, position=packet, proof=path):
        d = {"name": name, "key": position * N + i, "word": word.hex(),
             "root": fold(x, packet, path, DEPTH).hex(),
             "expect": outcome}
        if proof != path:
            d["path"] = [h.hex() for h in proof]
        if outcome != "refuse":
            d["rank"] = plain(x).hex()
        if outcome == "reservable":
            d["next_slot"] = x // 257**i % 257
            d["prepared_word"] = intent(x, i).hex()
            d["proposed_root"] = fold(x + 257**i, packet, path, DEPTH).hex()
        cases.append(d)

    cap = R - 1
    last = cap - 257**31
    mid = 256 + 11 * 257**17 + 255 * 257**31
    add("canonical-zero", plain(0), 0, 0, "reservable")
    add("old-root", intent(mid, 17), mid, 17, "reservable")
    add("advanced-root", intent(mid, 17), mid + 257**17, 17, "reservable")
    add("different-selected-digit", intent(mid, 17), mid + 257**17, 31, "reservable")
    add("last-slot-before", intent(last, 31), last, 31, "reservable")
    add("last-slot-after", intent(last, 31), cap, 31, "exhausted")
    add("all-exhausted", plain(cap), cap, 0, "exhausted")
    add("stale-intent", intent(mid, 17), mid + 2*257**17, 17, "refuse")
    add("wrong-position", plain(mid), mid, 17, "refuse", position=packet ^ 1)
    add("past-exhaustion", (cap + R).to_bytes(33, "big"), cap, 0, "refuse")
    add("invalid-tag", (33 * R).to_bytes(33, "big"), 0, 0, "refuse")
    add("short-record", plain(mid)[1:], mid, 17, "refuse")
    add("short-proof", plain(mid), mid, 17, "refuse", proof=path[:-1])
    add("reversed-proof", plain(mid), mid, 17, "refuse", proof=path[::-1])
    return {"format": "old-rank-intent-v1", "depth": DEPTH,
            "path": [h.hex() for h in path], "cases": cases}


if __name__ == "__main__":
    print(json.dumps(fixtures(), indent=2))
