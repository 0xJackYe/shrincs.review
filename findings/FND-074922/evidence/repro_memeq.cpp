#include <cstdint>
#include <cstdio>
#include <cstring>
#include <vector>
#include <goldilocks/common.h>
#include <goldilocks/secure_buffer.hxx>

struct Word56 {
    uint8_t bytes[56];
};

int main() {
    // 1. SecureBuffer / std::vector<uint8_t> (sizeof(T) == 1): all 32 bytes compared
    goldilocks::SecureBuffer sb_a(32, 0x11), sb_b(32, 0x11), sb_c(32, 0x11);
    sb_c[31] ^= 0x01;
    std::printf("securebuf_eq=%d securebuf_diff_byte31=%d\n",
        (int)goldilocks::memeq(sb_a, sb_b),
        (int)goldilocks::memeq(sb_a, sb_c));

    // 2. std::vector<uint64_t> (4 elems = 32 B): only first 4 bytes compared (28/32 ignored)
    std::vector<uint64_t> u64_a = {
        0x0000000012345678ULL, 0x1111111111111111ULL,
        0x2222222222222222ULL, 0x3333333333333333ULL
    };
    std::vector<uint64_t> u64_b = {
        0xdeadbeef12345678ULL, 0x9999999999999999ULL,
        0xaaaaaaaaaaaaaaaaULL, 0xbbbbbbbbbbbbbbbbULL
    };
    std::vector<uint64_t> u64_c = u64_a;
    u64_c[0] ^= 0x01000000ULL; // byte 3 (within first 4 bytes)
    std::printf("u64_4elem_32B_diff_bytes4_31=%d u64_diff_byte3=%d\n",
        (int)goldilocks::memeq(u64_a, u64_b),
        (int)goldilocks::memeq(u64_a, u64_c));

    // 3. std::vector<uint32_t> (8 elems = 32 B): only first 8 bytes compared (24/32 ignored)
    std::vector<uint32_t> u32_a = {1u, 2u, 3u, 4u, 5u, 6u, 7u, 8u};
    std::vector<uint32_t> u32_b = {1u, 2u, 0xdead0001u, 0xdead0002u, 0xdead0003u, 0xdead0004u, 0xdead0005u, 0xdead0006u};
    std::printf("u32_8elem_32B_diff_bytes8_31=%d\n",
        (int)goldilocks::memeq(u32_a, u32_b));

    // 4. 56-byte elements (e.g. scalar-sized structs; 4 elems = 224 B): only 4/224 bytes compared
    std::vector<Word56> w_a(4), w_b(4);
    std::memset(w_a.data(), 0x42, 4 * sizeof(Word56));
    std::memset(w_b.data(), 0x99, 4 * sizeof(Word56));
    std::memcpy(w_b.data(), w_a.data(), 4);
    std::printf("w56_4elem_224B_diff_bytes4_223=%d\n",
        (int)goldilocks::memeq(w_a, w_b));

    // 5. Cross-type T != V: std::vector<uint8_t> (4 B) vs std::vector<uint64_t> (32 B)
    std::vector<uint8_t> u8_4(4);
    std::memcpy(u8_4.data(), u64_a.data(), 4);
    std::printf("cross_u8_4B_vs_u64_32B=%d\n",
        (int)goldilocks::memeq(u8_4, u64_a));

    // 6. Length mismatch early return
    goldilocks::SecureBuffer sb_short(31, 0x11);
    std::printf("len_mismatch=%d\n", (int)goldilocks::memeq(sb_a, sb_short));

    return 0;
}
