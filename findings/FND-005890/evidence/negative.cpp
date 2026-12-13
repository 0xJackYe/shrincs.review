// Cases famB-cpp's verifier and stateful signer must refuse, which tests/tests.cpp does not offer:
// a valid stateful signature followed by 1 to 15 extra bytes, and stateful signing with the state restore returns.
#include <gtest/gtest.h>
#include <cstring>
#include <stdexcept>
#include "shrincs.h"

using namespace SHRINCS;

TEST(SHRINCSNegative, TrailingBytesAfterAStatefulSignatureAreRefused) {
    PublicKey pk = PublicKey();
    SecretKey sk = SecretKey();
    State state = State();
    shrincs_key_gen(pk, sk, state);
    std::vector<unsigned char> message(32, 7);
    state.q = 5;
    unsigned char* signature = shrincs_sign_stateful(message, sk, state);
    uint32_t len = WOTS_SIGN_LEN + state.q * N + N;
    EXPECT_TRUE(shrincs_verify(message, signature, len, pk));
    std::vector<unsigned char> longer(len + N, 0);
    std::memcpy(longer.data(), signature, len);
    for (uint32_t extra = 1; extra < N; extra++) {
        EXPECT_TRUE(!shrincs_verify(message, longer.data(), len + extra, pk));
    }
    delete[] signature;
}

TEST(SHRINCSNegative, StatefulSigningRefusesARestoredState) {
    unsigned char seed[3 * N];
    for (uint32_t i = 0; i < 3 * N; i++) seed[i] = (unsigned char)(i * 5 + 1);
    PublicKey pk = PublicKey();
    SecretKey sk = SecretKey();
    State state = State();
    shrincs_restore(seed, pk, sk, state);
    EXPECT_TRUE(!state.valid);
    std::vector<unsigned char> message(32, 9);
    bool threw = false;
    try {
        unsigned char* signature = shrincs_sign_stateful(message, sk, state);
        delete[] signature;
    } catch (const std::exception&) {
        threw = true;
    }
    EXPECT_TRUE(threw);
    EXPECT_EQ(state.q, 0u);
}
