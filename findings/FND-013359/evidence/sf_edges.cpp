// Stateful signing at q = HSF - 1, HSF and HSF + 1, and the PORS+FP zero
// padding check of stateless verification. Build with tests/tests.cpp.
#include <gtest/gtest.h>
#include <cstring>
#include <vector>
#include "shrincs.h"
using namespace SHRINCS;

static uint32_t sf_len(uint32_t q) { return N + WOTS_SIGN_LEN + (q > HSF ? q - 1 : q) * N; }

TEST(SFEdgeTest, SignAndVerifyAroundHSF) {
    PublicKey pk; SecretKey sk; State state;
    shrincs_key_gen(pk, sk, state);
    std::vector<unsigned char> message(32, 7);
    for (uint32_t q = HSF - 1; q <= HSF + 1; q++) {
        state.q = q - 1;
        unsigned char* sig = shrincs_sign_stateful(message, sk, state);
        EXPECT_EQ(state.q, q);
        EXPECT_TRUE(shrincs_verify(message, sig, sf_len(q), pk));
        // The same bytes read with one node more or less must not verify.
        EXPECT_TRUE(!shrincs_verify(message, sig, sf_len(q) - N, pk));
        delete[] sig;
    }
}

TEST(SFEdgeTest, StatelessPaddingMustBeZero) {
    PublicKey pk; SecretKey sk; State state;
    shrincs_key_gen(pk, sk, state);
    // Find a message whose signature has at least one zero padding slot.
    for (int t = 0; t < 64; t++) {
        std::vector<unsigned char> message(32, (unsigned char)t);
        unsigned char* sig = shrincs_sign_stateless(message, sk);
        unsigned char* last = sig + N + PORS_SIGN_LEN - N;
        bool padded = true;
        for (uint32_t b = 0; b < N; b++) padded = padded && last[b] == 0;
        if (!padded) { delete[] sig; continue; }
        EXPECT_TRUE(shrincs_verify(message, sig, SL_SIZE, pk));
        last[N - 1] = 1;
        EXPECT_TRUE(!shrincs_verify(message, sig, SL_SIZE, pk));
        delete[] sig;
        return;
    }
    EXPECT_TRUE(false); // no padded signature found
}
