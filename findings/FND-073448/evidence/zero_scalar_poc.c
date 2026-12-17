#include <goldilocks/point_448.h>
#include <stdio.h>

static void print_point(const char *label, const goldilocks_448_point_p point) {
    unsigned char encoded[GOLDILOCKS_448_SER_BYTES];
    goldilocks_448_point_encode(encoded, point);
    printf("%s=", label);
    for (int i = 0; i < GOLDILOCKS_448_SER_BYTES; i++) printf("%02x", encoded[i]);
    putchar('\n');
}

int main(void) {
    goldilocks_448_scalar_p one, zero;
    goldilocks_448_point_p got, expected;
    goldilocks_448_scalar_set_unsigned(one, 1);
    goldilocks_448_scalar_set_unsigned(zero, 0);

    /* Contract: got = 1*goldilocks_448_point_base + 0*goldilocks_448_point_base. */
    goldilocks_448_base_double_scalarmul_non_secret(
        got, one, goldilocks_448_point_base, zero);
    goldilocks_448_point_double_scalarmul(
        expected, goldilocks_448_point_base, one, goldilocks_448_point_base, zero);

    print_point("got", got);
    print_point("expected", expected);
    printf("equals_expected=%d equals_identity=%d\n",
           goldilocks_448_point_eq(got, expected),
           goldilocks_448_point_eq(got, goldilocks_448_point_identity));
    return goldilocks_448_point_eq(got, expected) ? 0 : 1;
}
