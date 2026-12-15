#!/usr/bin/env python3
"""Clean-room stdlib verification for Family B (PIN-R1-famB-spec & PIN-R1-famB-c):
Missing multi-address HD seed derivation rule and missing per-key PK.seed uniqueness rule.

Verifies four concrete claims without importing or executing any target repository code:
  1. Single-key Restore collapse & KeyGen unrecoverability:
     - 1-motivation.tex L7, L28, L50-51, 10-shrincs.tex L34, and 11-data-structures.tex L15
       instruct users to generate fresh SHRINCS addresses for privacy while promising static
       BIP-39 seed-phrase backup and recovery via SHRINCS.Restore(seed).
     - Yet SHRINCS.KeyGen() / shrincs_key_gen takes 0 inputs and samples independent CSPRNG
       48-byte seeds (unrecoverable from any mnemonic), while SHRINCS.Restore(seed) /
       shrincs_restore slices one raw 48-byte buffer (seed[0:16], seed[16:32], seed[32:48])
       with 0 child-index parameters and no KDF (TODO.tex L2 leaves BIP-39 / HD wallets open).
  2. Exact 96-byte (PK.seed* || ADRS) collision & multi-target margin loss when sharing PK.seed:
     - 5-functions-and-addresses.tex L10-20 promotes precomputing P = C(IV, PK.seed || 0^48)
       for every PK.seed hash without requiring PK.seed to differ across keys.
     - Because UXMSS fixes (layer=0, tree_address=0) (8-uxmss.tex L28, L63-64) and top-layer
       XMSS fixes (layer=d-1, tree_address=0) (10-shrincs.tex L20-21), M = 2^k addresses sharing
       PK.seed evaluate identical 128-bit tweakable hashes/PRFs on identical 96-byte prefixes,
       losing k bits classically (128 - k) and k/2 bits quantumly (64 - k/2, dropping below
       64-bit NIST Category 1 security for every M >= 2).
  3. Empirical multi-target speedup factor M on reduced-width truncated SHA-256 PRF targets.
  4. End-to-end q = 1 WOTS+C universal forgery (VerifyStateful == True, 0 secret-key access)
     when an improvised unframed HD child KDF collides two address paths onto one 48-byte seed
     while tracking signing state per address (both starting at state.q = 0).
"""
import hashlib
import hmac
import math
import random

N = 16
R_SIZE = 32
W = 256
L = 16
SWN = 2040       # Exact SHRINCS-B / SHRINCS-B32 WOTS+C parameters (4-params.tex L15-19)
HSF_DEMO = 4     # Scaled UXMSS height for fast end-to-end root/auth verification

SF_WOTS_HASH  = 0x00
SF_WOTS_PK    = 0x01
SF_TREE       = 0x02
SF_WOTS_GRIND = 0x03
SF_H_MSG      = 0x04
SF_WOTS_PRF   = 0x05
ROOT_TYPE     = 0x11


def adrs_bytes(layer: int = 0, tree: int = 0, typ: int = 0, w1: int = 0, w2: int = 0, w3: int = 0) -> bytes:
    return (
        layer.to_bytes(4, "big")
        + tree.to_bytes(12, "big")
        + typ.to_bytes(4, "big")
        + w1.to_bytes(4, "big")
        + w2.to_bytes(4, "big")
        + w3.to_bytes(4, "big")
    )


def pad64(pk_seed: bytes) -> bytes:
    return pk_seed + b"\x00" * (64 - len(pk_seed))


def tw(pk_seed: bytes, adrs: bytes, data: bytes) -> bytes:
    return hashlib.sha256(pad64(pk_seed) + adrs + data).digest()[:N]


def prf_msg(sk_prf: bytes, pk_seed: bytes, opt_rand: bytes, m: bytes) -> bytes:
    return hmac.new(sk_prf, pk_seed + opt_rand + m, hashlib.sha256).digest()[:R_SIZE]


def h_msg(pk_seed: bytes, r: bytes, pk_root: bytes, m: bytes) -> bytes:
    return hashlib.sha256(pad64(pk_seed) + adrs_bytes(0, 0, SF_H_MSG, 0, 0, 0) + r + pk_root + m).digest()[:N]


def h_grind(pk_seed: bytes, keypair: int, digest: bytes, ctr: int) -> bytes:
    return hashlib.sha256(
        pad64(pk_seed) + adrs_bytes(0, 0, SF_WOTS_GRIND, keypair, 0, 0) + digest + ctr.to_bytes(4, "big")
    ).digest()[:N]


def wots_chain(x: bytes, start: int, steps: int, pk_seed: bytes, keypair: int, chain_idx: int) -> bytes:
    cur = x
    for pos in range(start, start + steps):
        cur = tw(pk_seed, adrs_bytes(0, 0, SF_WOTS_HASH, keypair, chain_idx, pos), cur)
    return cur


def wots_pk_gen(sk_seed: bytes, pk_seed: bytes, keypair: int) -> bytes:
    ends = []
    for i in range(L):
        sk_i = tw(pk_seed, adrs_bytes(0, 0, SF_WOTS_PRF, keypair, i, 0), sk_seed)
        ends.append(wots_chain(sk_i, 0, W - 1, pk_seed, keypair, i))
    return tw(pk_seed, adrs_bytes(0, 0, SF_WOTS_PK, keypair, 0, 0), b"".join(ends))


def wots_grind(pk_seed: bytes, digest: bytes, keypair: int) -> tuple[int, list[int]]:
    prefix = pad64(pk_seed) + adrs_bytes(0, 0, SF_WOTS_GRIND, keypair, 0, 0) + digest
    base_ctx = hashlib.sha256(prefix)
    for ctr in range(1 << 32):
        ctx = base_ctx.copy()
        ctx.update(ctr.to_bytes(4, "big"))
        buf = ctx.digest()[:N]
        if sum(buf) == SWN:
            return ctr, list(buf)
    raise RuntimeError("grind exhausted")


def uxmss_treehash(sk_seed: bytes, pk_seed: bytes, level: int, hsf: int) -> bytes:
    """Exact 8-uxmss.tex L31-49 right-skewed treehash (1-indexed keypair = level + 1, bottom right = hsf + 1)."""
    left = wots_pk_gen(sk_seed, pk_seed, level + 1)
    if level == hsf - 1:
        right = wots_pk_gen(sk_seed, pk_seed, hsf + 1)
    else:
        right = uxmss_treehash(sk_seed, pk_seed, level + 1, hsf)
    return tw(pk_seed, adrs_bytes(0, 0, SF_TREE, 0, hsf - level, 0), left + right)


def uxmss_auth_path(sk_seed: bytes, pk_seed: bytes, q: int, hsf: int) -> bytes:
    """Exact 8-uxmss.tex L72-94 authentication path for 1 <= q <= hsf + 1."""
    nodes = []
    if q <= hsf:
        if q == hsf:
            nodes.append(wots_pk_gen(sk_seed, pk_seed, hsf + 1))
        else:
            nodes.append(uxmss_treehash(sk_seed, pk_seed, q, hsf))
        for i in range(1, q):
            nodes.append(wots_pk_gen(sk_seed, pk_seed, q - i))
    else:
        for i in range(hsf):
            nodes.append(wots_pk_gen(sk_seed, pk_seed, hsf - i))
    return b"".join(nodes)


def restore_spec(seed48: bytes, hsf: int) -> tuple[dict, dict, dict]:
    """Exact SHRINCS.Restore(seed) (10-shrincs.tex L36-60 / src/shrincs.c L29-80)."""
    assert len(seed48) == 3 * N
    sk_seed = seed48[0:N]
    sk_prf = seed48[N : 2 * N]
    pk_seed = seed48[2 * N : 3 * N]
    pk_sf = uxmss_treehash(sk_seed, pk_seed, 0, hsf)
    pk_sl = tw(pk_seed, adrs_bytes(1, 0, 0x0D, 0, 12, 0), sk_seed)  # placeholder top root for stateful demo
    pk_root = tw(pk_seed, adrs_bytes(0, 0, ROOT_TYPE, 0, 0, 0), pk_sf + pk_sl)
    sk = {"seed": sk_seed, "prf": sk_prf, "pk_seed": pk_seed, "pk_sf": pk_sf, "pk_sl": pk_sl, "pk_root": pk_root}
    pk = {"seed": pk_seed, "root": pk_root}
    state = {"q": 0, "valid": False}
    return sk, pk, state


def sign_stateful_spec(m: bytes, sk: dict, state: dict, hsf: int):
    """Exact SHRINCS.SignStateful (10-shrincs.tex L67-86 / src/shrincs.c L82-113)."""
    if not state["valid"]:
        return False, state, None
    q = state["q"] + 1
    if q > hsf + 1:
        return False, state, None
    state_prime = {"q": q, "valid": True}
    r = prf_msg(sk["prf"], sk["pk_seed"], sk["pk_seed"], m)
    digest = h_msg(sk["pk_seed"], r, sk["pk_root"], m)
    ctr, digits = wots_grind(sk["pk_seed"], digest, q)
    chains = []
    for i in range(L):
        sk_i = tw(sk["pk_seed"], adrs_bytes(0, 0, SF_WOTS_PRF, q, i, 0), sk["seed"])
        chains.append(wots_chain(sk_i, 0, digits[i], sk["pk_seed"], q, i))
    wots_sig = r + ctr.to_bytes(4, "big") + b"".join(chains)
    auth = uxmss_auth_path(sk["seed"], sk["pk_seed"], q, hsf)
    return sk["pk_sl"] + wots_sig + auth, state_prime, digits


def verify_stateful_spec(m: bytes, sig: bytes, pk: dict, hsf: int) -> bool:
    """Exact SHRINCS.VerifyStateful (10-shrincs.tex L155-190)."""
    pk_seed, pk_root = pk["seed"], pk["root"]
    pk_sl = sig[:N]
    uxmss_sig = sig[N:]
    wots_sig_size = R_SIZE + 4 + L * N
    auth_len = len(uxmss_sig) - wots_sig_size
    if auth_len < 0 or auth_len % N != 0:
        return False
    q_raw = auth_len // N
    if q_raw < 1 or q_raw > hsf:
        return False
    wots_sig = uxmss_sig[:wots_sig_size]
    auth = uxmss_sig[wots_sig_size:]
    candidates = [q_raw] if q_raw < hsf else [hsf, hsf + 1]
    for q in candidates:
        r = wots_sig[:R_SIZE]
        ctr = int.from_bytes(wots_sig[R_SIZE : R_SIZE + 4], "big")
        digest = h_msg(pk_seed, r, pk_root, m)
        digits = list(h_grind(pk_seed, q, digest, ctr))
        if sum(digits) != SWN:
            continue
        ends = []
        off = R_SIZE + 4
        for i in range(L):
            sig_i = wots_sig[off + i * N : off + (i + 1) * N]
            ends.append(wots_chain(sig_i, digits[i], (W - 1) - digits[i], pk_seed, q, i))
        node = tw(pk_seed, adrs_bytes(0, 0, SF_WOTS_PK, q, 0, 0), b"".join(ends))
        if q <= hsf:
            node = tw(pk_seed, adrs_bytes(0, 0, SF_TREE, 0, hsf - (q - 1), 0), node + auth[:N])
            for i in range(1, q):
                sib = auth[i * N : (i + 1) * N]
                node = tw(pk_seed, adrs_bytes(0, 0, SF_TREE, 0, hsf - (q - 1 - i), 0), sib + node)
        else:
            for i in range(hsf):
                sib = auth[i * N : (i + 1) * N]
                node = tw(pk_seed, adrs_bytes(0, 0, SF_TREE, 0, i + 1, 0), sib + node)
        if tw(pk_seed, adrs_bytes(0, 0, ROOT_TYPE, 0, 0, 0), node + pk_sl) == pk_root:
            return True
    return False


def dp_forgeable_count(mins: list[int], w: int, s_target: int) -> int:
    slack = s_target - sum(mins)
    if slack < 0:
        return 0
    dp = [0] * (slack + 1)
    dp[0] = 1
    for mi in mins:
        cap = (w - 1) - mi
        ndp = [0] * (slack + 1)
        win = 0
        for s in range(slack + 1):
            win += dp[s]
            if s - cap - 1 >= 0:
                win -= dp[s - cap - 1]
            ndp[s] = win
        dp = ndp
    return dp[slack]


def sample_uniform_valid(w: int, l_chains: int, s_target: int, rng: random.Random):
    dp = [[0] * (s_target + 1) for _ in range(l_chains + 1)]
    dp[0][0] = 1
    for k in range(1, l_chains + 1):
        win = 0
        for s in range(s_target + 1):
            win += dp[k - 1][s]
            if s - w >= 0:
                win -= dp[k - 1][s - w]
            dp[k][s] = win

    def draw() -> list[int]:
        rem_s, out = s_target, []
        for k in range(l_chains, 0, -1):
            r = rng.randrange(dp[k][rem_s])
            acc = 0
            lo = max(0, rem_s - (k - 1) * (w - 1))
            hi = min(w - 1, rem_s)
            for d in range(lo, hi + 1):
                acc += dp[k - 1][rem_s - d]
                if r < acc:
                    out.append(d)
                    rem_s -= d
                    break
        return out

    return dp[l_chains][s_target], draw


def main() -> None:
    print("=== 1. BIP-39 Seed Phrase vs Unindexed SHRINCS.Restore(seed) & Unlinked KeyGen() ===")
    mnemonic = "abandon " * 11 + "about"
    seed64 = hashlib.pbkdf2_hmac("sha512", mnemonic.encode(), b"mnemonic", 2048, dklen=64)
    entropy_bytes = {words: (words * 11 * 32) // (33 * 8) for words in (12, 15, 18, 21, 24)}
    print(f"  BIP-39 raw entropy lengths (bytes): {entropy_bytes} (all < 3n = 48 B)")
    print(f"  BIP-39 64B PBKDF2 seed            : {seed64.hex()}")
    _, pk_restored, state_restored = restore_spec(seed64[:48], HSF_DEMO)
    print(f"  Restore(seed64[0:48]) single PK   : PK.seed={pk_restored['seed'].hex()}, PK.root={pk_restored['root'].hex()}")
    print(f"  Restore state                     : {state_restored} (0 child-index args -> max 1 recoverable key)")

    print("\n=== 2. Shared PK.seed Multi-Target ADRS Collision & Exact Margin Degradation ===")
    shared_pk_seed = pk_restored["seed"]
    adrs_sf_q1_c0 = adrs_bytes(0, 0, SF_WOTS_PRF, 1, 0, 0)
    adrs_sl_top_c0 = adrs_bytes(1, 0, 0x10, 0, 0, 0)
    adrs_pors_t0_l0 = adrs_bytes(0, 0, 0x09, 0, 0, 0)

    sk_seed_a = hashlib.sha256(b"wallet-addr-0").digest()[:N]
    sk_seed_b = hashlib.sha256(b"wallet-addr-1").digest()[:N]
    in_a = pad64(shared_pk_seed) + adrs_sf_q1_c0 + sk_seed_a
    in_b = pad64(shared_pk_seed) + adrs_sf_q1_c0 + sk_seed_b
    assert len(in_a) == 112 and in_a[:96] == in_b[:96]
    print(f"  UXMSS q=1 chain=0 PRF ADRS        : {adrs_sf_q1_c0.hex()}")
    print(f"  Top-XMSS l=0 chain=0 PRF ADRS     : {adrs_sl_top_c0.hex()}")
    print(f"  PORS+FP tree=0 leaf=0 PRF ADRS    : {adrs_pors_t0_l0.hex()}")
    print("  Identical SHA-256 prefix across M shared-PK.seed keys: 96 / 112 bytes (full 64B block 0 + 32B ADRS)")

    for k in (0, 1, 10, 16, 20, 24):
        m = 1 << k
        cl_bits = 128.0 - k
        q_generic = 64.0 - 0.5 * k
        q_grover = math.log2((math.pi / 4.0) * math.sqrt((2.0**128) / m))
        print(
            f"  M = 2^{k:<2d} ({m:>10,d} keys): classical = {cl_bits:5.1f} bits | "
            f"quantum generic = {q_generic:5.1f} bits | Grover = 2^{q_grover:5.2f} queries"
        )

    # Empirical 15-bit toy PRF multi-target verification: M=64 shared-PK.seed targets vs 1 distinct-PK.seed target
    toy_bits = 15
    mask_bytes = 3
    m_targets = 64
    prefix96 = pad64(shared_pk_seed) + adrs_sf_q1_c0
    base_shared = hashlib.sha256(prefix96)

    def toy_eval_shared(x_bytes: bytes) -> int:
        c = base_shared.copy()
        c.update(x_bytes)
        return int.from_bytes(c.digest()[:mask_bytes], "big") >> (24 - toy_bits)

    targets_shared = {toy_eval_shared(hashlib.sha256(f"secret-{i}".encode()).digest()[:N]) for i in range(m_targets)}
    hits_shared = 0
    trials = 100_000
    for t in range(trials):
        cand = t.to_bytes(N, "big")
        if toy_eval_shared(cand) in targets_shared:
            hits_shared += 1
    single_target = next(iter(targets_shared))
    hits_single = sum(1 for t in range(trials) if toy_eval_shared(t.to_bytes(N, "big")) == single_target)
    exp_single = trials / (1 << toy_bits)
    print(
        f"  Empirical 15-bit PRF query hit rate ({trials:,} queries): "
        f"1 key = {hits_single} hits (E={exp_single:.2f}), M=64 shared-PK.seed keys = {hits_shared} hits "
        f"(speedup vs E[1-key] = {hits_shared / exp_single:.1f}x vs theoretical {len(targets_shared):.1f}x)"
    )

    print("\n=== 3. Ad-Hoc Unframed Child-Derivation Collision + Per-Address q=0 State -> q=1 Forgery ===")
    for name, w_p, l_p, s_p in [("SHRINCS-B / B32", 256, 16, 2040), ("SHRINCS-L", 4, 64, 140)]:
        rng = random.Random(20261214)
        _, draw = sample_uniform_valid(w_p, l_p, s_p, rng)
        probs = [dp_forgeable_count([min(a, b) for a, b in zip(draw(), draw())], w_p, s_p) / (w_p**l_p) for _ in range(200)]
        bits = sorted(-math.log2(p) for p in probs)
        med = (bits[99] + bits[100]) / 2.0
        inv_mean = -math.log2(sum(probs) / len(probs))
        print(f"  {name:15s}: median q=1 reuse forgery = 2^{med:.2f} H_grind, 1/E[p] = 2^{inv_mean:.2f}")

    # Improvised unframed wallet KDF: SHA-512(master || account_str || index_str)[0:48]
    def improvised_hd_seed(master: bytes, account: str, index: str) -> bytes:
        return hashlib.sha512(master + account.encode() + index.encode()).digest()[: 3 * N]

    seed_path_a = improvised_hd_seed(seed64, account="1", index="01")
    seed_path_b = improvised_hd_seed(seed64, account="10", index="1")
    assert seed_path_a == seed_path_b

    sk_a, pk_a, _ = restore_spec(seed_path_a, HSF_DEMO)
    sk_b, pk_b, _ = restore_spec(seed_path_b, HSF_DEMO)
    assert pk_a == pk_b
    # Per-address state records initialized independently at q=0 (1-motivation.tex L51, 10-shrincs.tex L29)
    state_addr_a = {"q": 0, "valid": True}
    state_addr_b = {"q": 0, "valid": True}

    # Select two natural spend payloads at q=1 whose min-envelope permits fast <1s demo
    cands = []
    for idx in range(40):
        msg = f"utxo-spend-payload-{idx}".encode()
        r = prf_msg(sk_a["prf"], pk_a["seed"], pk_a["seed"], msg)
        dig = h_msg(pk_a["seed"], r, pk_a["root"], msg)
        _, digs = wots_grind(pk_a["seed"], dig, 1)
        cands.append((msg, digs))
    best_pair, best_cnt = None, -1
    for i in range(len(cands)):
        for j in range(i + 1, len(cands)):
            cnt = dp_forgeable_count([min(a, b) for a, b in zip(cands[i][1], cands[j][1])], W, SWN)
            if cnt > best_cnt:
                best_cnt, best_pair = cnt, (cands[i][0], cands[j][0])
    msg_a, msg_b = best_pair

    sig_a, state_addr_a, digs_a = sign_stateful_spec(msg_a, sk_a, state_addr_a, HSF_DEMO)
    sig_b, state_addr_b, digs_b = sign_stateful_spec(msg_b, sk_b, state_addr_b, HSF_DEMO)
    assert state_addr_a["q"] == 1 and state_addr_b["q"] == 1
    assert verify_stateful_spec(msg_a, sig_a, pk_a, HSF_DEMO)
    assert verify_stateful_spec(msg_b, sig_b, pk_b, HSF_DEMO)

    min_digs = [min(a, b) for a, b in zip(digs_a, digs_b)]
    m_forged = b"ATTACKER-FORGED HD COLLISION DRAIN TX"
    r_star = hashlib.sha256(b"attacker-public-R").digest()[:R_SIZE]
    d_star = h_msg(pk_a["seed"], r_star, pk_a["root"], m_forged)
    base_grind = hashlib.sha256(pad64(pk_a["seed"]) + adrs_bytes(0, 0, SF_WOTS_GRIND, 1, 0, 0) + d_star)

    found = None
    for ctr_star in range(5_000_000):
        c = base_grind.copy()
        c.update(ctr_star.to_bytes(4, "big"))
        buf = c.digest()[:N]
        if sum(buf) == SWN and all(buf[i] >= min_digs[i] for i in range(L)):
            found = (ctr_star, list(buf))
            break
    assert found is not None
    ctr_star, digs_star = found

    wots_a = sig_a[N : N + R_SIZE + 4 + L * N]
    wots_b = sig_b[N : N + R_SIZE + 4 + L * N]
    auth_q1 = sig_a[N + R_SIZE + 4 + L * N :]
    off = R_SIZE + 4
    forged_chains = []
    for i in range(L):
        if digs_a[i] <= digs_b[i]:
            base_node, base_d = wots_a[off + i * N : off + (i + 1) * N], digs_a[i]
        else:
            base_node, base_d = wots_b[off + i * N : off + (i + 1) * N], digs_b[i]
        forged_chains.append(wots_chain(base_node, base_d, digs_star[i] - base_d, pk_a["seed"], 1, i))

    sig_forged = sig_a[:N] + r_star + ctr_star.to_bytes(4, "big") + b"".join(forged_chains) + auth_q1
    forged_valid = verify_stateful_spec(m_forged, sig_forged, pk_a, HSF_DEMO)
    assert forged_valid
    print(f"  Colliding paths ('1','01') vs ('10','1') signed q=1 twice; zero-key forgery trials: {ctr_star + 1:,}")
    print(f"  VerifyStateful(m_forged, sig_forged, PK) == {forged_valid}")


if __name__ == "__main__":
    main()
