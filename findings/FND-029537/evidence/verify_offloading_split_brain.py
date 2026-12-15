#!/usr/bin/env python3
"""Clean-room stdlib simulation of docs/state.md Offloading split-brain hazard."""
import hashlib
import math


def H(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


class OffloadedTree:
    """Binary Merkle tree over N = 2**depth key counters per docs/state.md L59-108."""
    def __init__(self, counters: list[int]):
        assert len(counters) & (len(counters) - 1) == 0
        self.n = len(counters)
        self.depth = int(math.log2(self.n))
        self.counters = list(counters)
        self.layers = self._build()

    def _build(self) -> list[list[bytes]]:
        layer = [H(c.to_bytes(8, "big")) for c in self.counters]
        layers = [layer]
        while len(layer) > 1:
            layer = [H(layer[i] + layer[i + 1]) for i in range(0, len(layer), 2)]
            layers.append(layer)
        return layers

    @property
    def root(self) -> bytes:
        return self.layers[-1][0]

    def open_proof(self, key_idx: int) -> tuple[int, list[tuple[bytes, bool]]]:
        c = self.counters[key_idx]
        path = []
        idx = key_idx
        for d in range(self.depth):
            sib_idx = idx ^ 1
            is_right_sibling = (sib_idx > idx)
            path.append((self.layers[d][sib_idx], is_right_sibling))
            idx >>= 1
        return c, path

    def update(self, key_idx: int, new_c: int) -> None:
        self.counters[key_idx] = new_c
        self.layers = self._build()


class HardwareWalletOffloaded:
    """Hardware wallet retaining only the 32-byte root R per docs/state.md L65-73, L102-108."""
    def __init__(self, initial_root: bytes):
        self.R = initial_root

    @staticmethod
    def compute_root(c_val: int, path: list[tuple[bytes, bool]]) -> bytes:
        acc = H(c_val.to_bytes(8, "big"))
        for sib, is_right_sibling in path:
            acc = H(acc + sib) if is_right_sibling else H(sib + acc)
        return acc

    def sign_step4_to_step6(self, c_val: int, c_prime: int, path: list[tuple[bytes, bool]], fail_before_host_ack: bool = False):
        # Step 2-3 (L69-70, L104-105): Verify authentication path against internal 32-byte root R
        if self.compute_root(c_val, path) != self.R:
            return False, None
        # Step 4-5 (L71-72, L106-107): Update C -> C', compute R', commit R' to NVM BEFORE signing
        r_prime = self.compute_root(c_prime, path)
        self.R = r_prime
        if fail_before_host_ack:
            # Simulates USB disconnect / power drop / host crash / signing error before host persists C'
            raise ConnectionError("Interrupted after HWW Step 5 commit of R' before host Step 6 persistence")
        # Step 6 (L73, L108): Sign and return (sig, C')
        return True, c_prime


def main() -> None:
    N = 1024  # 1,024 wallet keys under one 32-byte HWW root
    host_primary = OffloadedTree([0] * N)
    # L158-161: Host replicates the offloaded Merkle tree across n=3 remote/local storage locations
    host_replicas = [OffloadedTree([0] * N) for _ in range(3)]
    hww = HardwareWalletOffloaded(host_primary.root)

    # 1. Normal spend on key 7 succeeds and updates host + replicas
    c7, path7 = host_primary.open_proof(7)
    ok, c7_new = hww.sign_step4_to_step6(c7, c7 + 1, path7, fail_before_host_ack=False)
    assert ok and c7_new == 1
    host_primary.update(7, c7_new)
    for rep in host_replicas:
        rep.update(7, c7_new)
    assert hww.R == host_primary.root == host_replicas[0].root

    # 2. Interrupted spend on key 42 after HWW Step 5 commits R', before host receives/persists C'
    r_before = hww.R
    c42, path42 = host_primary.open_proof(42)
    try:
        hww.sign_step4_to_step6(c42, c42 + 1, path42, fail_before_host_ack=True)
    except ConnectionError:
        pass
    r_after = hww.R
    assert r_after != r_before

    # 3. Verify EVERY replica (L158-161) holds stale root R != R'
    assert all(rep.root == r_before and rep.root != hww.R for rep in [host_primary, *host_replicas])

    # 4. Attempt stateful signing on ALL 1,024 keys (including 1,023 untouched keys k != 42): 0 / 1,024 succeed!
    accepted = 0
    for k in range(N):
        ck, pathk = host_primary.open_proof(k)
        ok_k, _ = hww.sign_step4_to_step6(ck, ck + 1, pathk, fail_before_host_ack=False)
        if ok_k:
            accepted += 1
    assert accepted == 0, f"Expected 0 keys usable, got {accepted}"

    # 5. Combinatorial blowup of blind recovery after d >= 2 interrupted retries across M = 10^6 keys
    M = 1_000_000
    combos_d2 = math.comb(M + 2 - 1, 2)
    combos_d3 = math.comb(M + 3 - 1, 3)

    print(f"Initial/post-key7 synced root : {r_before.hex()[:32]}...")
    print(f"HWW root R' after crash on k=42: {r_after.hex()[:32]}...")
    print(f"Host + 3 replicas root        : {host_primary.root.hex()[:32]}... (ALL stale)")
    print(f"Stateful keys usable post-crash: {accepted} / {N} (100.0% wallet-wide lockout)")
    print(f"Blind search space at N=10^6  : d=2 -> {combos_d2:,} (~2^{math.log2(combos_d2):.2f}), d=3 -> {combos_d3:,} (~2^{math.log2(combos_d3):.2f})")


if __name__ == "__main__":
    main()
