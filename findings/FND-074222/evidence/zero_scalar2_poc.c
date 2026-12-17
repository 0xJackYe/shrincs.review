/* Own PoC for FND-074222 against openssl/openssl ab056904 (static libcrypto, ASan+UBSan).
 * Calls the internal ossl_curve448_base_double_scalarmul_non_secret with scalar1 = 1, scalar2 = 0,
 * base2 = base point, and compares with the documented result scalar1*base + scalar2*base2 = base. */
#include <stdio.h>
#include <string.h>
#include "crypto/ec/curve448/point_448.h"
#include "crypto/ec/curve448/ed448.h"
static void enc(const char *tag, const curve448_point_t p){
    uint8_t out[57]; ossl_curve448_point_mul_by_ratio_and_encode_like_eddsa(out, p);
    printf("%s ", tag); for(int i=0;i<57;i++) printf("%02x", out[i]); printf("\n");
}
int main(void){
    curve448_scalar_t one, zero, s12345; curve448_point_t base, combo, expect, ref;
    unsigned char b[C448_SCALAR_BYTES]; memset(b,0,sizeof b);
    b[0]=1; ossl_curve448_scalar_decode(one,b);
    memset(b,0,sizeof b); ossl_curve448_scalar_decode(zero,b);
    memset(b,0,sizeof b); b[0]=0x39; b[1]=0x30; ossl_curve448_scalar_decode(s12345,b);
    ossl_curve448_precomputed_scalarmul(base, ossl_curve448_precomputed_base, one);
    ossl_curve448_base_double_scalarmul_non_secret(combo, one, base, zero);
    enc("expected(1*B+0*B)", base); enc("got", combo);
    printf("equal=%d identity=%d\n", (int)(ossl_curve448_point_eq(combo, base)!=0), (int)(ossl_curve448_point_eq(combo, ossl_curve448_point_identity)!=0));
    ossl_curve448_precomputed_scalarmul(ref, ossl_curve448_precomputed_base, s12345);
    ossl_curve448_base_double_scalarmul_non_secret(combo, s12345, base, zero);
    printf("scalar1=12345 scalar2=0: equal=%d identity=%d\n", (int)(ossl_curve448_point_eq(combo, ref)!=0), (int)(ossl_curve448_point_eq(combo, ossl_curve448_point_identity)!=0));
    ossl_curve448_base_double_scalarmul_non_secret(combo, one, base, one);
    ossl_curve448_point_double(expect, base);
    printf("scalar1=1 scalar2=1 (control, expect 2B): equal=%d\n", (int)(ossl_curve448_point_eq(combo, expect)!=0));
    return 0;
}
