#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct bn_st BIGNUM;
typedef struct bn_ctx_st BN_CTX;
typedef struct ec_group_st EC_GROUP;
typedef struct ec_point_st EC_POINT;

extern BIGNUM *BN_bin2bn(const unsigned char *, int, BIGNUM *);
extern int BN_num_bits(const BIGNUM *);
extern void BN_free(BIGNUM *);
extern BN_CTX *BN_CTX_new(void);
extern void BN_CTX_free(BN_CTX *);
extern EC_GROUP *EC_GROUP_new_by_curve_name(int);
extern void EC_GROUP_free(EC_GROUP *);
extern int EC_GROUP_get_degree(const EC_GROUP *);
extern int EC_GROUP_set_generator(EC_GROUP *, const EC_POINT *, const BIGNUM *, const BIGNUM *);
extern const EC_POINT *EC_GROUP_get0_generator(const EC_GROUP *);
extern EC_POINT *EC_POINT_new(const EC_GROUP *);
extern void EC_POINT_free(EC_POINT *);
extern int EC_POINT_copy(EC_POINT *, const EC_POINT *);
extern int EC_POINT_mul(const EC_GROUP *, EC_POINT *, const BIGNUM *, const EC_POINT *, const BIGNUM *, BN_CTX *);
extern int EC_POINT_dbl(const EC_GROUP *, EC_POINT *, const EC_POINT *, BN_CTX *);
extern int EC_POINT_add(const EC_GROUP *, EC_POINT *, const EC_POINT *, const EC_POINT *, BN_CTX *);
extern int EC_POINT_cmp(const EC_GROUP *, const EC_POINT *, const EC_POINT *, BN_CTX *);
extern int EC_POINT_is_at_infinity(const EC_GROUP *, const EC_POINT *);
extern const char *OpenSSL_version(int);

static void test_case(const char *label, const unsigned char order_be[66], int use_custom_order,
                      const unsigned char k_be[66], int k_low_add) {
    EC_GROUP *g = EC_GROUP_new_by_curve_name(716); /* NID_secp521r1 */
    BN_CTX *ctx = BN_CTX_new();
    const EC_POINT *G = EC_GROUP_get0_generator(g);
    int set_rc = -1;
    if (use_custom_order) {
        BIGNUM *ord = BN_bin2bn(order_be, 66, NULL);
        unsigned char one_b[1] = {1};
        BIGNUM *cof = BN_bin2bn(one_b, 1, NULL);
        set_rc = EC_GROUP_set_generator(g, G, ord, cof);
        BN_free(ord);
        BN_free(cof);
    }
    BIGNUM *k = BN_bin2bn(k_be, 66, NULL);
    EC_POINT *r_gen = EC_POINT_new(g);
    EC_POINT *r_pt = EC_POINT_new(g);
    int m_gen = EC_POINT_mul(g, r_gen, k, NULL, NULL, ctx);
    int m_pt = EC_POINT_mul(g, r_pt, NULL, G, k, ctx);

    /* Independent oracle for 2^521*G + k_low_add*G (or k_low_add*G) */
    EC_POINT *p521 = EC_POINT_new(g);
    EC_POINT_copy(p521, G);
    for (int i = 0; i < 521; i++) EC_POINT_dbl(g, p521, p521, ctx);
    EC_POINT *plow = EC_POINT_new(g);
    EC_POINT *acc = EC_POINT_new(g);
    unsigned char low_b[1] = {(unsigned char)k_low_add};
    BIGNUM *klow = BN_bin2bn(low_b, 1, NULL);
    EC_POINT_mul(g, plow, NULL, G, klow, ctx);
    EC_POINT_add(g, acc, p521, plow, ctx);

    int gen_eq_pt = (EC_POINT_cmp(g, r_gen, r_pt, ctx) == 0);
    int gen_eq_true = (EC_POINT_cmp(g, r_gen, acc, ctx) == 0);
    int pt_eq_true = (EC_POINT_cmp(g, r_pt, acc, ctx) == 0);
    int gen_eq_low = (EC_POINT_cmp(g, r_gen, plow, ctx) == 0);
    int gen_inf = EC_POINT_is_at_infinity(g, r_gen);
    printf("%-28s set_rc=%2d k_bits=%d m_gen=%d m_pt=%d gen==pt:%d gen==kG:%d pt==kG:%d gen==lowG:%d gen_inf:%d\n",
           label, set_rc, BN_num_bits(k), m_gen, m_pt, gen_eq_pt, gen_eq_true, pt_eq_true, gen_eq_low, gen_inf);

    BN_free(k); BN_free(klow);
    EC_POINT_free(r_gen); EC_POINT_free(r_pt); EC_POINT_free(p521); EC_POINT_free(plow); EC_POINT_free(acc);
    BN_CTX_free(ctx); EC_GROUP_free(g);
}

int main(void) {
    printf("openssl=%s\n", OpenSSL_version(0));
    unsigned char ord_521p1[66] = {0}, ord_522m1[66];
    ord_521p1[0] = 0x02; ord_521p1[65] = 0x01; /* 2^521 + 1 (within Hasse bound 2^521 + 2*sqrt(p)) */
    memset(ord_522m1, 0xFF, 66); ord_522m1[0] = 0x03; /* 2^522 - 1 (max accepted by ec_lib.c:392) */

    unsigned char k_521[66] = {0}, k_521p7[66] = {0};
    k_521[0] = 0x02; /* 2^521 */
    k_521p7[0] = 0x02; k_521p7[65] = 0x07; /* 2^521 + 7 */

    test_case("default_order_k=2^521",    ord_521p1, 0, k_521,   0);
    test_case("default_order_k=2^521+7",  ord_521p1, 0, k_521p7, 7);
    test_case("ord_2^521+1_k=2^521",      ord_521p1, 1, k_521,   0);
    test_case("ord_2^522-1_k=2^521",      ord_522m1, 1, k_521,   0);
    test_case("ord_2^522-1_k=2^521+7",    ord_522m1, 1, k_521p7, 7);
    return 0;
}
