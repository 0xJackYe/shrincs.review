// PORS+FP tests at the promoted-leaf boundary (leaf index 2s, s = T - 2^(h-1))
// and at the index range limit T. Build with tests/tests.cpp.
#include <gtest/gtest.h>
#include <cstring>
#include <vector>
#include <algorithm>
#include "pors_fp.h"

namespace PORS_FP {
    unsigned char* pors_auth_path(const unsigned char* sk_seed, SHA256_CTX hash_ctx, unsigned char* adrs, uint32_t* indices, uint32_t& A_len);
}
using namespace PORS_FP;

static SHA256_CTX base_ctx(unsigned char seed_byte) {
    unsigned char pk_seed[N];
    memset(pk_seed, seed_byte, N);
    unsigned char zero[32] = {0};
    SHA256_CTX ctx;
    SHA256_Init(&ctx);
    ctx = sha256_add_to_ctx(ctx, pk_seed, N);
    ctx = sha256_add_to_ctx(ctx, zero, 32);
    ctx = sha256_add_to_ctx(ctx, zero, 16);
    return ctx;
}

// Round trip: secrets and Octopus path from the signer side, root from
// pors_pk_from_sig, compared with the PORS_PK hash of pors_treehash(h, 0).
// The set includes index 1 and T - 1, so the path climbs to the full root.
TEST(PORSBoundaryTest, RoundTripAtPromotedBoundary) {
    uint32_t h = ceil(log2(T));
    uint32_t s = T - (1 << (h - 1));
    std::vector<uint32_t> cand = {2 * s - 1, 2 * s, 2 * s + 1, 2 * s + 2, 1, T - 1, 2 * s - 2, 2 * s + 3, 3, T - 2, s};
    cand.resize(K);
    std::sort(cand.begin(), cand.end());
    uint32_t indices[K];
    std::copy(cand.begin(), cand.end(), indices);

    unsigned char sk_seed[N];
    memset(sk_seed, 7, N);
    SHA256_CTX hash_ctx = base_ctx(9);
    unsigned char adrs[32] = {0};

    unsigned char* tree_root = pors_treehash(sk_seed, hash_ctx, adrs, h, 0);
    setTypeAndClear(adrs, PORS_PK);
    unsigned char expected[N];
    auto ctx = sha256_add_to_ctx(hash_ctx, adrs, 32);
    ctx = sha256_add_to_ctx(ctx, tree_root, N);
    sha256_finalize(ctx, expected);
    delete[] tree_root;

    std::vector<unsigned char> sig(PORS_SIGN_LEN, 0);
    uint32_t off = R_LEN;
    for (uint32_t i = 0; i < K; i++) {
        unsigned char* sk_i = pors_sk_gen(sk_seed, hash_ctx, adrs, indices[i]);
        memcpy(sig.data() + off, sk_i, N);
        delete[] sk_i;
        off += N;
    }
    uint32_t a_len = 0;
    unsigned char* auth = pors_auth_path(sk_seed, hash_ctx, adrs, indices, a_len);
    EXPECT_TRUE(a_len <= M_MAX);
    memcpy(sig.data() + off, auth, a_len * N);
    delete[] auth;

    unsigned char* got = pors_pk_from_sig(sig.data(), indices, hash_ctx, adrs);
    EXPECT_TRUE(memcmp(got, expected, N) == 0);
    delete[] got;
}

// pors_msg_to_indices must skip an XOF candidate equal to T. Search for a
// digest whose first XOF block yields T before K indices are collected.
TEST(PORSBoundaryTest, IndicesSkipT) {
    SHA256_CTX hash_ctx = base_ctx(3);
    unsigned char digest[32] = {0};
    for (uint64_t n = 0;; n++) {
        for (int b = 0; b < 8; b++) digest[b] = (unsigned char)(n >> (56 - 8 * b));
        unsigned char adrs[32] = {0};
        setTypeAndClear(adrs, PORS_XOF);
        auto ctx = sha256_add_to_ctx(hash_ctx, adrs, 32);
        ctx = sha256_add_to_ctx(ctx, digest, 32);
        unsigned char zero4[4] = {0};
        ctx = sha256_add_to_ctx(ctx, zero4, 4);
        unsigned char block[32];
        sha256_finalize_32(ctx, block);
        std::vector<uint32_t> seen;
        bool hit = false;
        for (uint32_t i = 0; i < c && seen.size() < K; i++) {
            uint32_t v = extract_bits(block, i * B, B);
            if (v == T) { hit = true; break; }
            if (v < T && std::find(seen.begin(), seen.end(), v) == seen.end()) seen.push_back(v);
        }
        if (hit) break;
    }
    unsigned char adrs[32] = {0};
    uint32_t indices[K];
    std::vector<unsigned char> xof(xof_block_idx * 32);
    pors_msg_to_indices(digest, adrs, hash_ctx, indices, xof.data());
    bool all_below = true;
    for (uint32_t i = 0; i < K; i++) all_below = all_below && indices[i] < T;
    EXPECT_TRUE(all_below);
}
