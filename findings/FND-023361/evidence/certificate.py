"""Offline two-point traversal bounds. No dependencies beyond Python 3.10+."""
from itertools import combinations, combinations_with_replacement
from typing import NamedTuple


class Box(NamedTuple):
    m: int       # digests stored
    u: int       # bytes with no packet selected
    s: int       # maximum bytes for one packet
    p: int       # maximum bytes for one or two packets
    v: int       # work plus one with no packet selected
    t: int       # maximum work plus one for one packet
    w: int       # maximum work plus one for one or two packets


def leaf(keep):
    return Box(int(keep), 32 if keep else 33, 33, 33, 1 if keep else 2, 2, 2)


def join(x, y, keep):
    return Box(
        x.m + y.m + int(keep),
        32 if keep else x.u + y.u,
        max(x.s + y.u, x.u + y.s),
        max(x.s + y.s, x.p + y.u, x.u + y.p),
        1 if keep else x.v + y.v,
        max(x.t + y.v, x.v + y.t),
        max(x.t + y.t, x.w + y.v, x.v + y.w),
    )


def lower(x, y):
    return (x.m <= y.m and x.u <= y.u and x.s <= y.s and x.p <= y.p and
            x.v <= y.v and x.t <= y.t and x.w <= y.w)


def pareto(seq):
    out = []
    for x in sorted(set(seq)):
        if all(not lower(y, x) for y in out):
            out.append(x)
    return out


def fits(x, reads, work):
    return x.p <= reads and (work is None or x.w <= work)


def extend(layer, reads, work, span):
    group = []
    for x, y in combinations_with_replacement(layer, 2):
        a = join(x, y, False)
        if fits(a, reads, work):
            group.extend((a, join(x, y, True)))
    # Cover larger cache counts as if every read and operation were free.
    # This deliberately weakens the bound. The final check detects insufficiency.
    end = min(x.m for x in group) + span + 1
    return pareto([x for x in group if x.m < end] + [Box(end, 0, 0, 0, 0, 0, 0)])


def covered(z, top, reads, work):
    return not fits(z, reads, work) or any(lower(w, z) for w in top)


def adjacent(x, y, top, reads, work):
    return all(covered(join(x, y, b), top, reads, work) for b in (False, True))


def compress(layer, top, reads, work):
    # A componentwise minimum stands for both inputs. Allow the replacement
    # only if all of its new joins still pass, including with itself.
    while True:
        best = None
        for x, y in combinations(layer, 2):
            z = Box(*map(min, x, y))
            if not adjacent(z, z, top, reads, work):
                continue
            others = [t for t in layer if not lower(z, t)]
            rank = (len(others), z, others)
            if best is not None and rank >= best:
                continue
            if all(adjacent(z, t, top, reads, work) for t in others):
                best = rank
        if best is None:
            return layer
        layer = sorted([best[1], *best[2]])


def target(m, p=0, w=0):
    return Box(m, 0, 0, p, 0, 0, w)


PARAM = {
    'read': (66496, None, 6, [target(263172, 66496, 3070),
                             target(263175, 62496, 2945),
                             target(263176, 58432, 2818), target(263179)]),
    'joint': (71676, 4069, 4, [target(262664, 70720, 3202), target(262667)]),
}


def make(tag):
    reads, work, span, goal = PARAM[tag]
    layers = [[leaf(False), leaf(True)]]
    for _ in range(26):
        layers.append(extend(layers[-1], reads, work, span))
    layers.append(goal)
    for i in reversed(range(1, 27)):
        layers[i] = compress(layers[i], layers[i + 1], reads, work)
    check(layers, reads, work)
    return layers


def check(layers, reads, work):
    assert len(layers) == 28
    assert layers[0] == [leaf(False), leaf(True)]
    for i, group in enumerate(layers[:-1]):
        for x in group:
            for y in group:
                assert adjacent(x, y, layers[i+1], reads, work), (i, x, y)


def lean_box(x):
    return f'⟨{x.m}, ⟨{x.u}, {x.s}, {x.p}⟩, ⟨{x.v}, {x.t}, {x.w}⟩⟩'


def lean_row(xs):
    return '[' + ',\n    '.join(map(lean_box, xs)) + ']'


def lean_table(tag, rows):
    b, w, _, goal = PARAM[tag]
    unit = 'none' if w is None else f'some {w}'
    data = ',\n   '.join(lean_row(xs) for xs in rows[1:-1])
    return f"""def {tag}Cap : Cap := ⟨{b}, {unit}⟩

def {tag}Goal : Row :=
  {lean_row(goal)}

def {tag}Rows : List Row :=
  [{data}]

set_option maxRecDepth 4096 in
set_option maxHeartbeats 8000000 in
theorem {tag}_chain : chain {tag}Cap {tag}Goal start {tag}Rows = true := by
  decide +kernel

theorem {tag}_valid : Valid {tag}Cap 27 {tag}Goal :=
  chain_sound (valid_zero {tag}Cap) {tag}_chain
"""


def render():
    return '\n'.join(lean_table(label, make(label)) for label in PARAM)


if __name__ == '__main__':
    for label in PARAM:
        rows = make(label)
        print(label, list(map(len, rows)), sum(map(len, rows)), sum(len(x)**2 for x in rows[:-1]))
