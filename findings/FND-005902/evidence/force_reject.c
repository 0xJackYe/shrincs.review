/* Linked with -Wl,--wrap=shrincs_verify: every verification fails. Shows that the example's exit status does not
   depend on verification. */
#include <stdint.h>
typedef struct PublicKey PublicKey;
uint32_t __wrap_shrincs_verify(const uint8_t* message, uint32_t message_len, const uint8_t* sig, uint32_t sig_len, PublicKey* pk)
{
    (void)message; (void)message_len; (void)sig; (void)sig_len; (void)pk;
    return 0;
}
