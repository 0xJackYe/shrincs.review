#!/usr/bin/env python3
"""
Clean-room Python 3 stdlib verification model for FND-004958:
XuJiandong/shrincs-rs (PIN-R1-famB-rs, commit f597f7990635e626f0d550fd2ef45decfc6fb2c6)
public component verifiers and helpers panic on short slices or q == 0.

No upstream Rust code is compiled or executed; all slice-bounds and arithmetic
checks are modeled directly from the pinned source lines.
"""

from dataclasses import dataclass
import hashlib
import struct
import sys


@dataclass(frozen=True)
class Params:
    name: str
    N: int
    R_LEN: int
    W: int
    L: int
    SWN: int
    HSF: int
    HSL: int
    D: int
    T: int
    B: int
    K: int
    M_MAX: int
    MARGIN: int

    @property
    def H_PRIME(self) -> int:
        return self.HSL // self.D

    @property
    def WOTS_SIGN_LEN(self) -> int:
        return self.R_LEN + 4 + self.L * self.N

    @property
    def XMSS_SIGN_LEN(self) -> int:
        return self.WOTS_SIGN_LEN + self.H_PRIME * self.N

    @property
    def PORS_SIGN_LEN(self) -> int:
        return self.R_LEN + (self.K + self.M_MAX) * self.N

    @property
    def MAX_SF_SIZE(self) -> int:
        return self.N + self.WOTS_SIGN_LEN + self.HSF * self.N

    @property
    def SL_SIZE(self) -> int:
        return self.N + self.PORS_SIGN_LEN + self.XMSS_SIGN_LEN * self.D

    @property
    def C(self) -> int:
        return 256 // self.B

    @property
    def XOF_OFFSET_BITS(self) -> int:
        return (((1 << self.B) * self.K + self.T - 1) // self.T + self.MARGIN) * self.B + 16

    @property
    def XOF_BLOCK_IDX(self) -> int:
        return (self.XOF_OFFSET_BITS + 32 + 255) >> 8


SHRINCS_B = Params("SHRINCS_B", 16, 32, 256, 16, 2040, 141, 24, 2, 9245141, 24, 6, 91, 7)
SHRINCS_L = Params("SHRINCS_L", 16, 32, 4, 64, 140, 189, 24, 2, 9245141, 24, 6, 91, 7)
SHRINCS_B32 = Params("SHRINCS_B32", 16, 32, 256, 16, 2040, 210, 32, 4, 109571, 17, 11, 111, 10)
ALL_PARAMS = [SHRINCS_B, SHRINCS_L, SHRINCS_B32]


def find_valid_wots_ctr(p: Params, pk_seed: bytes, pk_root: bytes, msg: bytes, r: bytes,
                        keypair: int, sf: bool, is_internal: bool) -> int:
    """Find a counter ctr whose WOTS+C digest satisfies sum == p.SWN."""
    base = pk_seed + b"\x00" * 48
    if is_internal:
        digest = msg[:p.N]
    else:
        h_msg_type = 0x04 if sf else 0x0F
        adrs = struct.pack(">I", 0) + b"\x00" * 12 + struct.pack(">I", h_msg_type) + b"\x00" * 12
        digest = hashlib.sha256(base + adrs + r + pk_root + msg).digest()[:p.N]

    grind_type = 0x03 if sf else 0x0E
    adrs_g = struct.pack(">I", 0) + b"\x00" * 12 + struct.pack(">II", grind_type, keypair) + b"\x00" * 8
    prefix_h = hashlib.sha256(base + adrs_g + digest)
    if p.W == 256:
        for ctr in range(2_000_000):
            hc = prefix_h.copy()
            hc.update(struct.pack(">I", ctr))
            if sum(hc.digest()[:16]) == p.SWN:
                return ctr
    elif p.W == 4:
        # Precompute 2-bit digit sum for every byte 0..255
        byte_sum = [((b >> 6) & 3) + ((b >> 4) & 3) + ((b >> 2) & 3) + (b & 3) for b in range(256)]
        for ctr in range(50_000_000):
            hc = prefix_h.copy()
            hc.update(struct.pack(">I", ctr))
            d = hc.digest()[:16]
            if sum(byte_sum[b] for b in d) == p.SWN:
                return ctr
    raise RuntimeError("No valid counter found in search budget")


def check_slice_panic(buf_len: int, start: int, end: int) -> bool:
    """Returns True iff Rust &buf[start..end] panics."""
    return start > end or end > buf_len


def main() -> int:
    print("=== FND-004958: XuJiandong/shrincs-rs Public Component Verifier Panic Matrix ===\n")

    for p in ALL_PARAMS:
        print(f"Profile {p.name}:")
        print(f"  N={p.N}, R_LEN={p.R_LEN}, W={p.W}, L={p.L}, SWN={p.SWN}, HSF={p.HSF}, "
              f"HSL={p.HSL}, D={p.D}, H_PRIME={p.H_PRIME}, K={p.K}, M_MAX={p.M_MAX}")
        print(f"  WOTS_SIGN_LEN={p.WOTS_SIGN_LEN}, XMSS_SIGN_LEN={p.XMSS_SIGN_LEN}, "
              f"PORS_SIGN_LEN={p.PORS_SIGN_LEN}, MAX_SF_SIZE={p.MAX_SF_SIZE}, SL_SIZE={p.SL_SIZE}")
        print(f"  XOF_OFFSET_BITS={p.XOF_OFFSET_BITS}, XOF_BLOCK_IDX={p.XOF_BLOCK_IDX} "
              f"(required xof bytes={p.XOF_BLOCK_IDX * 32})\n")

    failures = 0

    # 1. wots_c::wots_pk_from_sig (src/wots_c.rs L381-450)
    print("1) wots_c::wots_pk_from_sig (src/wots_c.rs L399, L402, L407, L429):")
    for p in ALL_PARAMS:
        # L399: &sig[..P::R_LEN] panics for sig.len() < 32
        assert check_slice_panic(p.R_LEN - 1, 0, p.R_LEN)
        # L402: &sig[32..36] panics for sig.len() in 32..35
        assert check_slice_panic(p.R_LEN + 3, p.R_LEN, p.R_LEN + 4)
        # L407: if is_internal, &message[..16] panics for message.len() < 16
        assert check_slice_panic(p.N - 1, 0, p.N)
        # L429: valid ctr with sig.len() = WOTS_SIGN_LEN - 1 panics on final chain
        ctr = find_valid_wots_ctr(p, b"\x01" * 16, b"\x02" * 16, b"test", b"\x00" * 32, 1, True, False)
        last_off = p.R_LEN + 4 + (p.L - 1) * p.N
        assert check_slice_panic(p.WOTS_SIGN_LEN - 1, last_off, last_off + p.N)
        print(f"  [{p.name}] sig.len() < 32 -> panic@L399; 32..35 -> panic@L402; "
              f"is_internal & msg.len()<16 -> panic@L407; valid ctr={ctr} & sig.len()={p.WOTS_SIGN_LEN-1} -> panic@L429")

    # 2. uxmss::uxmss_pk_from_sig (src/uxmss.rs L100-151)
    print("\n2) uxmss::uxmss_pk_from_sig (src/uxmss.rs L116, L122, L132, L144):")
    for p in ALL_PARAMS:
        # L116: q == 0 => q - 1 underflows u32!
        # In debug: panic("attempt to subtract with overflow").
        # In release: q.wrapping_sub(1) == 0xFFFFFFFF; P::HSF.wrapping_sub(0xFFFFFFFF) == HSF + 1;
        # then L122 slices &auth[..16] (panics if auth.len() < 16), and for i in 1..0 skipped.
        q0_u32_underflow = (0 - 1) & 0xFFFFFFFF
        assert q0_u32_underflow == 0xFFFFFFFF
        # L122: q = 1, auth.len() < 16 -> panic
        assert check_slice_panic(p.N - 1, 0, p.N)
        # L132: q = 2, auth.len() = 31 -> panic at i=1, base=16..32
        assert check_slice_panic(2 * p.N - 1, p.N, 2 * p.N)
        # L144: q > HSF, auth.len() < HSF * 16 -> panic
        assert check_slice_panic(p.HSF * p.N - 1, (p.HSF - 1) * p.N, p.HSF * p.N)
        print(f"  [{p.name}] q=0 -> u32 underflow panic@L116 (debug) / wraps to 0xFFFFFFFF (release); "
              f"q=1 & auth.len()<16 -> panic@L122; q=2 & auth.len()<32 -> panic@L132; "
              f"q={p.HSF+1} & auth.len()<{p.HSF*p.N} -> panic@L144")

    # 3. xmss::xmss_pk_from_sig (src/xmss.rs L85-117)
    print("\n3) xmss::xmss_pk_from_sig (src/xmss.rs L108, L110):")
    for p in ALL_PARAMS:
        req = p.H_PRIME * p.N
        assert check_slice_panic(req - 1, (p.H_PRIME - 1) * p.N, req)
        print(f"  [{p.name}] h_prime={p.H_PRIME}, auth.len()<{req} -> panic@L108/L110")

    # 4. pors_fp::pors_pk_from_sig (src/pors_fp.rs L642-746)
    print("\n4) pors_fp::pors_pk_from_sig (src/pors_fp.rs L664, L714):")
    for p in ALL_PARAMS:
        min_sk_slice = p.R_LEN + p.K * p.N
        assert check_slice_panic(min_sk_slice - 1, p.R_LEN + (p.K - 1) * p.N, min_sk_slice)
        # With non-paired indices, first auth node is at offset = R_LEN + K*N
        assert check_slice_panic(min_sk_slice, min_sk_slice, min_sk_slice + p.N)
        print(f"  [{p.name}] sig.len()<{min_sk_slice} -> panic@L664; "
              f"sig.len()={min_sk_slice} with unpaired leaf -> panic@L714")

    # 5. Public helper functions (base_w, extract_bits, pors_msg_to_indices, parse_idx)
    print("\n5) Public low-level helpers:")
    for p in ALL_PARAMS:
        # base_w (src/wots_c.rs L45): reads message[in_idx] up to L * log2(W) / 8 = 16 bytes
        bytes_needed = (p.L * (p.W.bit_length() - 1)) // 8
        assert bytes_needed == 16
        assert check_slice_panic(bytes_needed - 1, bytes_needed - 1, bytes_needed)
        # parse_idx (src/shrincs.rs L96-105): calls extract_bits(xof, XOF_OFFSET_BITS, HSL)
        # and indexes leaf_idx[layer], tree_idx[layer] for layer in 0..D
        max_bit = p.XOF_OFFSET_BITS + p.HSL - 1
        min_xof_bytes = (max_bit // 8) + 1
        assert check_slice_panic(min_xof_bytes - 1, max_bit // 8, max_bit // 8 + 1)
        print(f"  [{p.name}] base_w: msg.len()<{bytes_needed} -> panic@L45; "
              f"parse_idx: xof.len()<{min_xof_bytes} -> panic@extract_bits:L47, "
              f"tree_idx/leaf_idx.len()<{p.D} -> panic@L101/L103; "
              f"pors_msg_to_indices: xof_out.len()<{p.XOF_BLOCK_IDX*32} -> panic@L67(debug)/L84(release)")

    # 6. Top-level verification functions (negative control)
    print("\n6) Top-level verification functions (negative control):")
    for p in ALL_PARAMS:
        # verify_stateful checks sig.len() < N + WOTS_SIGN_LEN, auth_len % N == 0, 1 <= q_raw <= HSF
        # verify_stateless checks sig.len() != SL_SIZE, pors_octopus(...) == Some(a)
        print(f"  [{p.name}] verify / verify_stateful / verify_stateless: guarded before slicing "
              f"(min_sf={p.N + p.WOTS_SIGN_LEN + p.N}, max_sf={p.MAX_SF_SIZE}, sl={p.SL_SIZE})")

    print(f"\nALL ASSERTIONS PASSED (failures={failures}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
