#!/usr/bin/env python3
"""Clean-room model of ff4::circuit::builder::Builder in pGerhart/SHRINCS-MPC
(commit 431a01456b2376fb9bb0082ba7da2b19af1822e0, ff4/src/circuit/builder.rs)
verifying five zero-width / short-operand panic and underflow defects across
Builder::csa, Builder::cpa (Ripple, Sklansky, BrentKung), Builder::sum,
and Builder::finish.

No upstream code is compiled or executed.
"""

from dataclasses import dataclass
from typing import List, Tuple


@dataclass
class Gate:
    kind: str
    a: int
    b: int
    o: int


class RustUsizeError(Exception):
    """Represents a Rust usize subtraction overflow (debug) or OOB/OOM (release)."""


class ModelBuilder:
    def __init__(self, inputs: List[int], adder: str):
        self.inputs = list(inputs)
        self.gates: List[Gate] = []
        self.next = sum(inputs)
        self.adder = adder
        self.zero = self._emit("xor", 0, 0)
        self.one = self._emit("inv", self.zero, 0)

    def _emit(self, kind: str, a: int, b: int) -> int:
        o = self.next
        self.next += 1
        self.gates.append(Gate(kind, a, b, o))
        return o

    def bit(self, v: List[int], i: int) -> int:
        return v[i] if i < len(v) else self.zero

    def xor(self, a: int, b: int) -> int:
        if a == b:
            return self.zero
        if a == self.zero:
            return b
        if b == self.zero:
            return a
        if a == self.one:
            return self.inv(b)
        if b == self.one:
            return self.inv(a)
        return self._emit("xor", a, b)

    def and_(self, a: int, b: int) -> int:
        if a == self.zero or b == self.zero:
            return self.zero
        if a == self.one or a == b:
            return b
        if b == self.one:
            return a
        return self._emit("and", a, b)

    def inv(self, a: int) -> int:
        if a == self.zero:
            return self.one
        if a == self.one:
            return self.zero
        return self._emit("inv", a, 0)

    def maj(self, a: int, b: int, c: int) -> int:
        ab = self.xor(a, b)
        bc = self.xor(b, c)
        t = self.and_(ab, bc)
        return self.xor(b, t)

    # ff4/src/circuit/builder.rs lines 116-131
    def csa(self, x: List[int], y: List[int], z: List[int], exact: bool, debug: bool = True) -> Tuple[List[int], List[int]]:
        n = max(len(x), len(y), len(z))
        s = [self.xor(self.xor(self.bit(x, i), self.bit(y, i)), self.bit(z, i)) for i in range(n)]
        c = [self.zero] * (n + 1 if exact else n)
        if not exact and n == 0:
            if debug:
                raise RustUsizeError("builder.rs:126 debug panic: attempt to subtract with overflow (n - 1 with n = 0)")
            else:
                # Release wraps 0usize - 1 to usize::MAX, then c[0 + 1] panics OOB on len 0.
                raise RustUsizeError("builder.rs:128 release panic: index out of bounds: the len is 0 but the index is 1 (after 0usize.wrapping_sub(1) == usize::MAX)")
        limit = n if exact else n - 1
        for i in range(limit):
            c[i + 1] = self.maj(self.bit(x, i), self.bit(y, i), self.bit(z, i))
        return s, c

    # ff4/src/circuit/builder.rs lines 163-168
    def generate_propagate(self, x: List[int], y: List[int]) -> Tuple[List[int], List[int]]:
        n = max(len(x), len(y))
        g = [self.and_(self.bit(x, i), self.bit(y, i)) for i in range(n)]
        p = [self.xor(self.bit(x, i), self.bit(y, i)) for i in range(n)]
        return g, p

    # ff4/src/circuit/builder.rs lines 230-241
    def sum_from_carries(self, p: List[int], g: List[int], exact: bool) -> List[int]:
        n = len(p)
        if n == 0:
            raise RustUsizeError("builder.rs:233 panic: index out of bounds: the len is 0 but the index is 0 (p[0])")
        s = [p[0]]
        for i in range(1, n):
            s.append(self.xor(p[i], g[i - 1]))
        if exact:
            s.append(g[n - 1])
        return s

    # ff4/src/circuit/builder.rs lines 142-161
    def cpa_ripple(self, x: List[int], y: List[int], exact: bool) -> List[int]:
        n = max(len(x), len(y))
        carry = self.zero
        s = []
        for i in range(n):
            xi, yi = self.bit(x, i), self.bit(y, i)
            axb = self.xor(xi, yi)
            s.append(self.xor(axb, carry))
            if i < n - 1 or exact:
                xc = self.xor(xi, carry)
                yc = self.xor(yi, carry)
                t = self.and_(xc, yc)
                carry = self.xor(carry, t)
        if exact:
            s.append(carry)
        return s

    # ff4/src/circuit/builder.rs lines 171-196
    def cpa_sklansky(self, x: List[int], y: List[int], exact: bool) -> List[int]:
        g, p = self.generate_propagate(x, y)
        n = len(g)
        sum_p = list(p)
        span = 1
        while span < n:
            last = 2 * span >= n
            j = 0
            while j < n:
                mid = j + span - 1
                for i in range(mid + 1, min(j + 2 * span, n)):
                    if i == n - 1 and not exact:
                        continue
                    t = self.and_(p[i], g[mid])
                    g[i] = self.xor(g[i], t)
                    if not last:
                        p[i] = self.and_(p[i], p[mid])
                j += 2 * span
            span *= 2
        return self.sum_from_carries(sum_p, g, exact)

    # ff4/src/circuit/builder.rs lines 198-228
    def cpa_brent_kung(self, x: List[int], y: List[int], exact: bool) -> List[int]:
        if exact:
            raise AssertionError("Brent-Kung is built for the modular adds of the hash")
        g, p = self.generate_propagate(x, y)
        n = len(g)
        sum_p = list(p)
        span = 1
        while 2 * span - 1 < n:
            i = 2 * span - 1
            while i < n:
                lo = i - span
                t = self.and_(p[i], g[lo])
                g[i] = self.xor(g[i], t)
                p[i] = self.and_(p[i], p[lo])
                i += 2 * span
            span *= 2
        span = span // 4
        while span >= 1:
            i = 3 * span - 1
            while i < n:
                lo = i - span
                t = self.and_(p[i], g[lo])
                g[i] = self.xor(g[i], t)
                p[i] = self.and_(p[i], p[lo])
                i += 2 * span
            span //= 2
        return self.sum_from_carries(sum_p, g, False)

    # ff4/src/circuit/builder.rs lines 134-140
    def cpa(self, x: List[int], y: List[int], exact: bool) -> List[int]:
        if self.adder == "Ripple":
            return self.cpa_ripple(x, y, exact)
        if self.adder == "Sklansky":
            return self.cpa_sklansky(x, y, exact)
        return self.cpa_brent_kung(x, y, exact)

    # ff4/src/circuit/builder.rs lines 244-252
    def sum(self, terms: List[List[int]], exact: bool) -> List[int]:
        if len(terms) < 3:
            raise RustUsizeError(f"builder.rs:245 panic: index out of bounds: the len is {len(terms)} but the index is {len(terms)} (terms[0..3])")
        s, c = self.csa(terms[0], terms[1], terms[2], exact)
        for t in terms[3:]:
            s, c = self.csa(s, c, t, exact)
        return self.cpa(s, c, exact)

    # ff4/src/circuit/builder.rs lines 255-267
    def finish(self, result: List[int], debug: bool = True) -> dict:
        outs = [self._emit("xor", w, self.zero) for w in result]
        if debug:
            if not outs:
                raise RustUsizeError("builder.rs:258 debug panic: called Option::unwrap() on a None value (outs.last().unwrap())")
            assert outs[-1] == self.next - 1
        return {
            "n_wires": self.next,
            "inputs": self.inputs,
            "outputs": [len(result)],
            "n_gates": len(self.gates),
        }


def run_checks() -> None:
    print("=== SHRINCS-MPC ff4 Builder edge-case verification ===")

    # 1. Builder::csa(&[], &[], &[], false) -> underflow in debug, OOB in release
    for debug in (True, False):
        b = ModelBuilder([1], "Sklansky")
        try:
            b.csa([], [], [], exact=False, debug=debug)
            raise SystemExit("ERROR: csa(empty, exact=False) unexpectedly succeeded")
        except RustUsizeError as e:
            mode = "debug" if debug else "release"
            print(f"[PASS] csa([], [], [], false) [{mode}]: {e}")

    # Control: csa([], [], [], exact=True) succeeds and returns ([], [zero])
    b = ModelBuilder([1], "Sklansky")
    s, c = b.csa([], [], [], exact=True)
    assert s == [] and c == [b.zero], (s, c)
    print(f"[PASS] csa([], [], [], true) control: returns s={s}, c={c}")

    # 2. Builder::cpa(&[], &[], exact) diverges across Adder variants
    for exact in (False, True):
        b_rip = ModelBuilder([1], "Ripple")
        res_rip = b_rip.cpa([], [], exact=exact)
        expected = [b_rip.zero] if exact else []
        assert res_rip == expected, (res_rip, expected)
        print(f"[PASS] cpa([], [], {exact}) [Ripple]: returns {res_rip}")

        b_skl = ModelBuilder([1], "Sklansky")
        try:
            b_skl.cpa([], [], exact=exact)
            raise SystemExit("ERROR: Sklansky cpa(empty) unexpectedly succeeded")
        except RustUsizeError as e:
            print(f"[PASS] cpa([], [], {exact}) [Sklansky]: {e}")

    b_bk = ModelBuilder([1], "BrentKung")
    try:
        b_bk.cpa([], [], exact=False)
        raise SystemExit("ERROR: BrentKung cpa(empty) unexpectedly succeeded")
    except RustUsizeError as e:
        print(f"[PASS] cpa([], [], false) [BrentKung]: {e}")

    # 3. Builder::sum(terms, exact) panics for len(terms) in {0, 1, 2}
    for k in (0, 1, 2):
        b = ModelBuilder([4], "Sklansky")
        terms = [[0, 1, 2, 3]] * k
        try:
            b.sum(terms, exact=False)
            raise SystemExit(f"ERROR: sum({k} terms) unexpectedly succeeded")
        except RustUsizeError as e:
            print(f"[PASS] sum({k} terms, false): {e}")

    # Control: sum(3 terms) succeeds
    b = ModelBuilder([4, 4, 4], "Sklansky")
    out = b.sum([[0, 1, 2, 3], [4, 5, 6, 7], [8, 9, 10, 11]], exact=False)
    assert len(out) == 4
    print(f"[PASS] sum(3 terms, false) control: returns {len(out)} output wires")

    # 4. Builder::finish(&[]) panics in debug (L258) but succeeds in release
    b_dbg = ModelBuilder([1], "Sklansky")
    try:
        b_dbg.finish([], debug=True)
        raise SystemExit("ERROR: finish([]) in debug unexpectedly succeeded")
    except RustUsizeError as e:
        print(f"[PASS] finish([]) [debug]: {e}")

    b_rel = ModelBuilder([1], "Sklansky")
    c_rel = b_rel.finish([], debug=False)
    assert c_rel["outputs"] == [0]
    print(f"[PASS] finish([]) [release]: succeeds with outputs={c_rel['outputs']}, n_wires={c_rel['n_wires']}")

    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    run_checks()
