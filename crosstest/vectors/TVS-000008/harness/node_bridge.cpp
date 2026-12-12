
#include <crypto/shrincs.h>
#include <cstddef>

extern "C" bool check_shrincs_signature(
    const unsigned char* message, std::size_t message_size,
    const unsigned char* signature, std::size_t signature_size,
    const unsigned char* context, std::size_t context_size,
    const unsigned char* public_key, std::size_t public_key_size)
{
    return shrincs::Verify(
        {message, message_size}, {signature, signature_size},
        {context, context_size}, {public_key, public_key_size});
}
